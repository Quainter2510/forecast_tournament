import uuid
from typing import Annotated

from fastapi import Depends, HTTPException, status, Cookie
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import User, SystemRole
from app.models.tournament import TournamentMember, TournamentRole
from app.services.jwt import decode_token

bearer_scheme = HTTPBearer(auto_error=False)

CREDENTIALS_EXCEPTION = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Could not validate credentials",
    headers={"WWW-Authenticate": "Bearer"},
)


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> User:
    if not credentials:
        raise CREDENTIALS_EXCEPTION
    try:
        payload = decode_token(credentials.credentials)
        if payload.get("type") != "access":
            raise CREDENTIALS_EXCEPTION
        user_id: str = payload.get("sub")
        if not user_id:
            raise CREDENTIALS_EXCEPTION
    except JWTError:
        raise CREDENTIALS_EXCEPTION

    result = await db.execute(select(User).where(User.id == uuid.UUID(user_id), User.is_active == True))
    user = result.scalar_one_or_none()
    if not user:
        raise CREDENTIALS_EXCEPTION
    return user


async def get_current_member(
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> tuple[User, TournamentMember]:
    """Returns (user, member). 403 if not joined a tournament."""
    result = await db.execute(
        select(TournamentMember).where(TournamentMember.user_id == user.id)
    )
    member = result.scalar_one_or_none()
    if not member and user.system_role != SystemRole.superadmin:
        raise HTTPException(status_code=403, detail="Not a tournament member")
    return user, member


async def require_player(
    pair: Annotated[tuple[User, TournamentMember], Depends(get_current_member)],
) -> tuple[User, TournamentMember]:
    """Any tournament member (player, admin, superadmin)."""
    return pair


async def require_admin(
    pair: Annotated[tuple[User, TournamentMember], Depends(get_current_member)],
) -> tuple[User, TournamentMember]:
    """Requires tournament admin role or superadmin."""
    user, member = pair
    if user.system_role == SystemRole.superadmin:
        return pair
    if member and member.tournament_role == TournamentRole.admin:
        return pair
    raise HTTPException(status_code=403, detail="Admin access required")


async def require_superadmin(
    user: Annotated[User, Depends(get_current_user)],
) -> User:
    if user.system_role != SystemRole.superadmin:
        raise HTTPException(status_code=403, detail="Superadmin access required")
    return user
