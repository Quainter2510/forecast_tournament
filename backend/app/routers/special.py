import uuid
from datetime import datetime, timezone
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import require_player, require_admin
from app.models.prediction import SpecialPrediction
from app.models.tournament import Tournament, TournamentRole
from app.models.user import User, SystemRole
from app.schemas.prediction import (
    SpecialPredictionRequest,
    SpecialPredictionResponse,
    ScorerResultRequest,
)
from app.services import football_api

router = APIRouter()


def _sp_to_response(sp: SpecialPrediction, tournament: Tournament) -> SpecialPredictionResponse:
    now = datetime.now(timezone.utc)
    deadline = tournament.first_match_at
    if hasattr(deadline, "tzinfo") and deadline.tzinfo is None:
        deadline = deadline.replace(tzinfo=timezone.utc)
    return SpecialPredictionResponse(
        id=str(sp.id),
        user_id=str(sp.user_id),
        champion_team=sp.champion_team,
        top_scorer_name=sp.top_scorer_name,
        top_scorer_api_id=sp.top_scorer_api_id,
        champion_points=sp.champion_points,
        scorer_points=sp.scorer_points,
        is_locked=now >= deadline,
    )


async def _get_tournament(db: AsyncSession) -> Tournament:
    result = await db.execute(select(Tournament).where(Tournament.is_active == True))
    t = result.scalar_one_or_none()
    if not t:
        raise HTTPException(404, "No active tournament")
    return t


@router.get("/special-prediction/my", response_model=SpecialPredictionResponse | None)
async def get_my_special(
    pair: Annotated[tuple, Depends(require_player)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    user, _ = pair
    t = await _get_tournament(db)
    result = await db.execute(
        select(SpecialPrediction).where(SpecialPrediction.user_id == user.id)
    )
    sp = result.scalar_one_or_none()
    if not sp:
        return None
    return _sp_to_response(sp, t)


@router.put("/special-prediction", response_model=SpecialPredictionResponse)
async def upsert_special(
    body: SpecialPredictionRequest,
    pair: Annotated[tuple, Depends(require_player)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    user, _ = pair
    t = await _get_tournament(db)

    now = datetime.now(timezone.utc)
    deadline = t.first_match_at
    if hasattr(deadline, "tzinfo") and deadline.tzinfo is None:
        deadline = deadline.replace(tzinfo=timezone.utc)

    if now >= deadline:
        raise HTTPException(403, "Deadline passed for special predictions")

    result = await db.execute(
        select(SpecialPrediction).where(SpecialPrediction.user_id == user.id)
    )
    sp = result.scalar_one_or_none()

    if sp:
        if body.champion_team is not None:
            sp.champion_team = body.champion_team
        if body.top_scorer_name is not None:
            sp.top_scorer_name = body.top_scorer_name
        if body.top_scorer_api_id is not None:
            sp.top_scorer_api_id = body.top_scorer_api_id
    else:
        sp = SpecialPrediction(
            id=uuid.uuid4(),
            user_id=user.id,
            champion_team=body.champion_team,
            top_scorer_name=body.top_scorer_name,
            top_scorer_api_id=body.top_scorer_api_id,
        )
        db.add(sp)

    await db.commit()
    return _sp_to_response(sp, t)


@router.get("/special-prediction/all", response_model=list[SpecialPredictionResponse])
async def get_all_special(
    pair: Annotated[tuple, Depends(require_player)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    user, member = pair
    t = await _get_tournament(db)

    now = datetime.now(timezone.utc)
    deadline = t.first_match_at
    if hasattr(deadline, "tzinfo") and deadline.tzinfo is None:
        deadline = deadline.replace(tzinfo=timezone.utc)

    is_admin = (
        user.system_role == SystemRole.superadmin
        or (member and member.tournament_role == TournamentRole.admin)
    )

    if not is_admin and now < deadline:
        raise HTTPException(403, "Special predictions visible only after deadline")

    result = await db.execute(select(SpecialPrediction))
    return [_sp_to_response(sp, t) for sp in result.scalars().all()]


@router.get("/players/search")
async def search_players(q: str):
    if len(q) < 2:
        return []
    try:
        players = await football_api.search_players(q)
        return [
            {
                "id": p["player"]["id"],
                "name": p["player"]["name"],
                "photo": p["player"]["photo"],
                "team": p["statistics"][0]["team"]["name"] if p.get("statistics") else None,
            }
            for p in players[:10]
        ]
    except Exception:
        return []
