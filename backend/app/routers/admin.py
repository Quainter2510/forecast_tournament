import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from passlib.context import CryptContext
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import require_admin, require_superadmin
from app.models.tournament import Tournament, TournamentMember, TournamentRole
from app.models.user import User
from app.schemas.prediction import ScorerResultRequest
from app.services import football_api, scoring

router = APIRouter()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# ── Sync & Recalculate ──────────────────────────────────────────────────────

@router.post("/sync")
async def sync_with_api_football(
    pair: Annotated[tuple, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    from app.models.match import Match
    from datetime import datetime

    fixtures = await football_api.fetch_fixtures()
    updated = 0
    created = 0

    for fixture in fixtures:
        parsed = football_api.parse_fixture(fixture)
        result = await db.execute(
            select(Match).where(Match.api_football_id == parsed["api_football_id"])
        )
        match = result.scalar_one_or_none()

        if match:
            match.status = parsed["status"]
            if parsed["home_score_ft"] is not None:
                match.home_score_ft = parsed["home_score_ft"]
            if parsed["away_score_ft"] is not None:
                match.away_score_ft = parsed["away_score_ft"]
            updated += 1
        else:
            kickoff = datetime.fromisoformat(parsed["kickoff_at"])
            match = Match(
                id=uuid.uuid4(),
                api_football_id=parsed["api_football_id"],
                kickoff_at=kickoff,
                match_date=kickoff.date(),
                home_team=parsed["home_team"],
                away_team=parsed["away_team"],
                stage=parsed["stage"],
                status=parsed["status"],
            )
            db.add(match)
            created += 1

    await db.commit()
    return {"updated": updated, "created": created}


@router.post("/recalculate")
async def recalculate_all(
    pair: Annotated[tuple, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    await scoring.recalculate_all(db)
    return {"detail": "Recalculation complete"}


# ── Special predictions — scorer result ────────────────────────────────────

@router.post("/scorer-result")
async def set_scorer_result(
    body: ScorerResultRequest,
    pair: Annotated[tuple, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    count = await scoring.award_top_scorer(db, body.player_api_id)
    return {"awarded_count": count, "player_name": body.player_name}


# ── Members management ──────────────────────────────────────────────────────

@router.get("/members")
async def list_members(
    pair: Annotated[tuple, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    result = await db.execute(
        select(TournamentMember, User)
        .join(User, User.id == TournamentMember.user_id)
        .order_by(User.nickname)
    )
    return [
        {
            "user_id": str(u.id),
            "nickname": u.nickname,
            "avatar_url": u.avatar_url,
            "tournament_role": m.tournament_role.value,
            "total_points": m.total_points,
            "joined_at": m.joined_at,
        }
        for m, u in result.all()
    ]


@router.patch("/members/{user_id}/role")
async def update_member_role(
    user_id: uuid.UUID,
    role: dict,  # {"role": "admin" | "player"}
    pair: Annotated[tuple, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    new_role = role.get("role")
    if new_role not in ("admin", "player"):
        raise HTTPException(400, "Invalid role")

    result = await db.execute(
        select(TournamentMember).where(TournamentMember.user_id == user_id)
    )
    member = result.scalar_one_or_none()
    if not member:
        raise HTTPException(404, "Member not found")

    member.tournament_role = TournamentRole(new_role)
    await db.commit()
    return {"detail": "Role updated"}


@router.delete("/members/{user_id}")
async def remove_member(
    user_id: uuid.UUID,
    pair: Annotated[tuple, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    result = await db.execute(
        select(TournamentMember).where(TournamentMember.user_id == user_id)
    )
    member = result.scalar_one_or_none()
    if not member:
        raise HTTPException(404, "Member not found")

    await db.delete(member)
    await db.commit()
    return {"detail": "Member removed"}


# ── Tournament password ──────────────────────────────────────────────────────

@router.patch("/tournament/password")
async def change_tournament_password(
    body: dict,  # {"new_password": "..."}
    pair: Annotated[tuple, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    new_password = body.get("new_password", "").strip()
    if len(new_password) < 4:
        raise HTTPException(400, "Password too short")

    result = await db.execute(select(Tournament).where(Tournament.is_active == True))
    tournament = result.scalar_one_or_none()
    if not tournament:
        raise HTTPException(404, "No active tournament")

    tournament.password_hash = pwd_context.hash(new_password)
    await db.commit()
    return {"detail": "Password updated"}
