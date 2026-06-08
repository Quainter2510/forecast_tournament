import hashlib
import os
import secrets
import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from fastapi.responses import RedirectResponse
from passlib.context import CryptContext
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user, require_player
from app.models.tournament import Tournament, TournamentMember, TournamentRole
from app.models.user import OAuthAccount, OAuthProvider, SystemRole, User
from app.schemas.auth import (
    NicknameUpdate,
    TelegramAuthData,
    TournamentJoinRequest,
    TokenResponse,
    UserProfile,
)
from app.services import encryption
from app.services.jwt import (
    build_access_payload,
    create_access_token,
    create_refresh_token,
    decode_token,
)
from app.services.redis import (
    consume_oauth_state,
    set_oauth_state,
    blacklist_refresh_token,
    is_refresh_token_blacklisted,
)
import app.services.oauth.yandex as yandex_oauth
import app.services.oauth.vk as vk_oauth
import app.services.oauth.telegram as tg_oauth
from app.config import settings

router = APIRouter()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

REFRESH_COOKIE = "refresh_token"
REFRESH_TTL = settings.refresh_token_expire_days * 86400


def _set_refresh_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        REFRESH_COOKIE,
        token,
        max_age=REFRESH_TTL,
        httponly=True,
        secure=not settings.is_development,
        samesite="lax",
    )


async def _get_or_create_user(
    db: AsyncSession,
    provider: OAuthProvider,
    profile: dict,
    access_token: str | None = None,
    refresh_token: str | None = None,
) -> tuple[User, bool]:
    """Returns (user, is_new_user)."""
    provider_user_id = profile["provider_user_id"]

    result = await db.execute(
        select(OAuthAccount).where(
            OAuthAccount.provider == provider,
            OAuthAccount.provider_user_id == provider_user_id,
        )
    )
    oauth_account = result.scalar_one_or_none()

    if oauth_account:
        result = await db.execute(select(User).where(User.id == oauth_account.user_id))
        user = result.scalar_one()
        # Update tokens
        if access_token:
            oauth_account.access_token_enc = encryption.encrypt(access_token)
        if refresh_token:
            oauth_account.refresh_token_enc = encryption.encrypt(refresh_token)
        await db.commit()
        return user, False

    # New user
    display_name = profile.get("display_name", "")
    base_nickname = display_name[:24] if display_name else f"user_{secrets.token_hex(4)}"

    user = User(
        id=uuid.uuid4(),
        nickname=base_nickname,
        avatar_url=profile.get("avatar_url"),
        system_role=SystemRole.user,
    )
    db.add(user)
    await db.flush()

    oauth_account = OAuthAccount(
        id=uuid.uuid4(),
        user_id=user.id,
        provider=provider,
        provider_user_id=provider_user_id,
        access_token_enc=encryption.encrypt(access_token) if access_token else None,
        refresh_token_enc=encryption.encrypt(refresh_token) if refresh_token else None,
    )
    db.add(oauth_account)
    await db.commit()
    return user, True


async def _build_token_response(
    db: AsyncSession, user: User, response: Response, is_new_user: bool
) -> TokenResponse:
    result = await db.execute(
        select(TournamentMember).where(TournamentMember.user_id == user.id)
    )
    member = result.scalar_one_or_none()
    tournament_role = member.tournament_role.value if member else None

    access_token = create_access_token(
        build_access_payload(str(user.id), user.nickname, user.system_role.value, tournament_role)
    )
    refresh_token = create_refresh_token(str(user.id))
    _set_refresh_cookie(response, refresh_token)
    return TokenResponse(access_token=access_token, is_new_user=is_new_user)


# ── Yandex ─────────────────────────────────────────────────────────────────

@router.get("/yandex/login")
async def yandex_login():
    state = secrets.token_urlsafe(32)
    await set_oauth_state(state, "yandex")
    return RedirectResponse(yandex_oauth.get_authorize_url(state))


@router.get("/yandex/callback")
async def yandex_callback(
    code: str, state: str, response: Response, db: Annotated[AsyncSession, Depends(get_db)]
):
    provider = await consume_oauth_state(state)
    if provider != "yandex":
        raise HTTPException(400, "Invalid OAuth state")

    token_data = await yandex_oauth.exchange_code(code)
    access_token = token_data["access_token"]
    user_info = await yandex_oauth.get_user_info(access_token)
    profile = yandex_oauth.extract_profile(user_info)

    user, is_new = await _get_or_create_user(
        db, OAuthProvider.yandex, profile, access_token
    )
    return await _build_token_response(db, user, response, is_new)


# ── VK ──────────────────────────────────────────────────────────────────────

@router.get("/vk/login")
async def vk_login(request: Request):
    state = secrets.token_urlsafe(32)
    # PKCE
    code_verifier = secrets.token_urlsafe(64)
    code_challenge = (
        hashlib.sha256(code_verifier.encode()).digest().hex()
    )
    await set_oauth_state(state, f"vk:{code_verifier}")
    # device_id can be any stable client id; we use a fresh one per session
    device_id = secrets.token_hex(16)
    return RedirectResponse(vk_oauth.get_authorize_url(state, code_challenge))


@router.get("/vk/callback")
async def vk_callback(
    code: str, state: str, device_id: str, response: Response, db: Annotated[AsyncSession, Depends(get_db)]
):
    stored = await consume_oauth_state(state)
    if not stored or not stored.startswith("vk:"):
        raise HTTPException(400, "Invalid OAuth state")
    code_verifier = stored.removeprefix("vk:")

    token_data = await vk_oauth.exchange_code(code, code_verifier, device_id)
    access_token = token_data["access_token"]
    user_info = await vk_oauth.get_user_info(access_token)
    profile = vk_oauth.extract_profile(user_info)

    user, is_new = await _get_or_create_user(
        db, OAuthProvider.vk, profile, access_token
    )
    return await _build_token_response(db, user, response, is_new)


# ── Telegram ────────────────────────────────────────────────────────────────

@router.post("/telegram/verify")
async def telegram_verify(
    data: TelegramAuthData, response: Response, db: Annotated[AsyncSession, Depends(get_db)]
):
    if not tg_oauth.verify_telegram_widget(data.model_dump()):
        raise HTTPException(401, "Telegram auth verification failed")

    profile = tg_oauth.extract_profile(data.model_dump())
    user, is_new = await _get_or_create_user(db, OAuthProvider.telegram, profile)
    return await _build_token_response(db, user, response, is_new)


# ── Common auth endpoints ────────────────────────────────────────────────────

@router.post("/refresh")
async def refresh_token(
    request: Request, response: Response, db: Annotated[AsyncSession, Depends(get_db)]
):
    token = request.cookies.get(REFRESH_COOKIE)
    if not token:
        raise HTTPException(401, "No refresh token")

    if await is_refresh_token_blacklisted(token):
        raise HTTPException(401, "Token revoked")

    try:
        payload = decode_token(token)
        if payload.get("type") != "refresh":
            raise HTTPException(401, "Invalid token type")
        user_id = payload["sub"]
    except Exception:
        raise HTTPException(401, "Invalid refresh token")

    result = await db.execute(select(User).where(User.id == uuid.UUID(user_id), User.is_active == True))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(401, "User not found")

    await blacklist_refresh_token(token, REFRESH_TTL)
    return await _build_token_response(db, user, response, False)


@router.post("/logout")
async def logout(
    request: Request,
    response: Response,
    user: Annotated[User, Depends(get_current_user)],
):
    token = request.cookies.get(REFRESH_COOKIE)
    if token:
        await blacklist_refresh_token(token, REFRESH_TTL)
    response.delete_cookie(REFRESH_COOKIE)
    return {"detail": "Logged out"}


@router.get("/me", response_model=UserProfile)
async def get_me(
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    result = await db.execute(
        select(TournamentMember).where(TournamentMember.user_id == user.id)
    )
    member = result.scalar_one_or_none()
    return UserProfile(
        id=str(user.id),
        nickname=user.nickname,
        avatar_url=user.avatar_url,
        system_role=user.system_role.value,
        tournament_role=member.tournament_role.value if member else None,
    )


@router.patch("/me", response_model=UserProfile)
async def update_me(
    body: NicknameUpdate,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    result = await db.execute(
        select(User).where(User.nickname == body.nickname, User.id != user.id)
    )
    if result.scalar_one_or_none():
        raise HTTPException(400, "Nickname already taken")

    user.nickname = body.nickname
    await db.commit()

    result = await db.execute(
        select(TournamentMember).where(TournamentMember.user_id == user.id)
    )
    member = result.scalar_one_or_none()
    return UserProfile(
        id=str(user.id),
        nickname=user.nickname,
        avatar_url=user.avatar_url,
        system_role=user.system_role.value,
        tournament_role=member.tournament_role.value if member else None,
    )


@router.post("/tournament-join")
async def tournament_join(
    body: TournamentJoinRequest,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    result = await db.execute(select(Tournament).where(Tournament.is_active == True))
    tournament = result.scalar_one_or_none()
    if not tournament:
        raise HTTPException(404, "No active tournament")

    if not pwd_context.verify(body.password, tournament.password_hash):
        raise HTTPException(401, "Wrong tournament password")

    result = await db.execute(
        select(TournamentMember).where(TournamentMember.user_id == user.id)
    )
    if result.scalar_one_or_none():
        return {"detail": "Already a member"}

    member = TournamentMember(
        user_id=user.id,
        tournament_id=tournament.id,
        tournament_role=TournamentRole.player,
    )
    db.add(member)
    await db.commit()
    return {"detail": "Joined tournament"}
