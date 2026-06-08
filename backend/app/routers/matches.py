import uuid
from datetime import date, datetime, timezone
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import require_player, require_admin
from app.models.match import Match
from app.models.prediction import Prediction
from app.models.tournament import TournamentMember
from app.models.user import User
from app.schemas.match import (
    MatchCreate, MatchDay, MatchResponse, MatchResultInput, MatchUpdate, PredictionBrief
)
from app.services import scoring

router = APIRouter()


def _match_to_response(match: Match, my_pred: Prediction | None) -> MatchResponse:
    brief = None
    if my_pred:
        brief = PredictionBrief(
            predicted_home=my_pred.predicted_home,
            predicted_away=my_pred.predicted_away,
            points_awarded=my_pred.points_awarded,
        )
    return MatchResponse(
        id=str(match.id),
        api_football_id=match.api_football_id,
        home_team=match.home_team,
        away_team=match.away_team,
        kickoff_at=match.kickoff_at,
        match_date=match.match_date,
        stage=match.stage,
        home_score_ft=match.home_score_ft,
        away_score_ft=match.away_score_ft,
        status=match.status,
        my_prediction=brief,
    )


@router.get("/matches/days", response_model=list[MatchDay])
async def get_match_days(
    pair: Annotated[tuple, Depends(require_player)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    user, _ = pair
    result = await db.execute(
        select(
            Match.match_date,
            func.count(Match.id).label("match_count"),
        ).group_by(Match.match_date).order_by(Match.match_date)
    )
    days = result.all()

    # Count my predictions per day
    pred_result = await db.execute(
        select(Match.match_date, func.count(Prediction.id).label("cnt"))
        .join(Prediction, Prediction.match_id == Match.id)
        .where(Prediction.user_id == user.id)
        .group_by(Match.match_date)
    )
    pred_map = {row.match_date: row.cnt for row in pred_result.all()}

    return [
        MatchDay(
            date=d.match_date,
            match_count=d.match_count,
            my_predictions_count=pred_map.get(d.match_date, 0),
        )
        for d in days
    ]


@router.get("/matches", response_model=list[MatchResponse])
async def get_matches_by_date(
    match_date: date,
    pair: Annotated[tuple, Depends(require_player)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    user, _ = pair
    result = await db.execute(
        select(Match).where(Match.match_date == match_date).order_by(Match.kickoff_at)
    )
    matches = result.scalars().all()

    pred_result = await db.execute(
        select(Prediction).where(
            Prediction.user_id == user.id,
            Prediction.match_id.in_([m.id for m in matches]),
        )
    )
    pred_map = {p.match_id: p for p in pred_result.scalars().all()}

    return [_match_to_response(m, pred_map.get(m.id)) for m in matches]


@router.get("/matches/{match_id}", response_model=MatchResponse)
async def get_match(
    match_id: uuid.UUID,
    pair: Annotated[tuple, Depends(require_player)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    user, _ = pair
    result = await db.execute(select(Match).where(Match.id == match_id))
    match = result.scalar_one_or_none()
    if not match:
        raise HTTPException(404, "Match not found")

    pred_result = await db.execute(
        select(Prediction).where(
            Prediction.user_id == user.id, Prediction.match_id == match_id
        )
    )
    pred = pred_result.scalar_one_or_none()
    return _match_to_response(match, pred)


@router.post("/matches", response_model=MatchResponse, status_code=201)
async def create_match(
    body: MatchCreate,
    pair: Annotated[tuple, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    match = Match(
        id=uuid.uuid4(),
        api_football_id=body.api_football_id,
        match_date=body.match_date,
        kickoff_at=body.kickoff_at,
        stage=body.stage,
        home_team=body.home_team,
        away_team=body.away_team,
    )
    db.add(match)
    await db.commit()
    return _match_to_response(match, None)


@router.patch("/matches/{match_id}", response_model=MatchResponse)
async def update_match(
    match_id: uuid.UUID,
    body: MatchUpdate,
    pair: Annotated[tuple, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    result = await db.execute(select(Match).where(Match.id == match_id))
    match = result.scalar_one_or_none()
    if not match:
        raise HTTPException(404, "Match not found")

    for field, value in body.model_dump(exclude_none=True).items():
        setattr(match, field, value)
    await db.commit()
    return _match_to_response(match, None)


@router.post("/matches/{match_id}/result", response_model=MatchResponse)
async def set_match_result(
    match_id: uuid.UUID,
    body: MatchResultInput,
    pair: Annotated[tuple, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    result = await db.execute(select(Match).where(Match.id == match_id))
    match = result.scalar_one_or_none()
    if not match:
        raise HTTPException(404, "Match not found")

    match.home_score_ft = body.home_score_ft
    match.away_score_ft = body.away_score_ft
    match.status = "finished"
    await db.commit()

    await scoring.recalculate_match(db, match)
    return _match_to_response(match, None)
