import uuid
from datetime import datetime, timezone
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import require_player, require_admin
from app.models.match import Match
from app.models.prediction import Prediction
from app.models.user import User
from app.schemas.prediction import (
    MyPrediction,
    ParticipantPrediction,
    PredictionBatchRequest,
    PredictionBatchResponse,
    PredictionResult,
    TourPoints,
)

router = APIRouter()


@router.post("/predictions/batch", response_model=PredictionBatchResponse)
async def save_predictions_batch(
    body: PredictionBatchRequest,
    pair: Annotated[tuple, Depends(require_player)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    user, _ = pair
    now = datetime.now(timezone.utc)
    results = []

    for item in body.predictions:
        match_id = uuid.UUID(item.match_id)

        match_result = await db.execute(select(Match).where(Match.id == match_id))
        match = match_result.scalar_one_or_none()

        if not match:
            results.append(PredictionResult(match_id=item.match_id, status="rejected", reason="match not found"))
            continue

        if match.kickoff_at.replace(tzinfo=timezone.utc) <= now:
            results.append(PredictionResult(match_id=item.match_id, status="rejected", reason="deadline passed"))
            continue

        pred_result = await db.execute(
            select(Prediction).where(
                Prediction.user_id == user.id,
                Prediction.match_id == match_id,
            )
        )
        pred = pred_result.scalar_one_or_none()

        if pred:
            pred.predicted_home = item.home
            pred.predicted_away = item.away
        else:
            pred = Prediction(
                id=uuid.uuid4(),
                user_id=user.id,
                match_id=match_id,
                predicted_home=item.home,
                predicted_away=item.away,
            )
            db.add(pred)

        results.append(PredictionResult(match_id=item.match_id, status="saved"))

    await db.commit()
    return PredictionBatchResponse(results=results)


@router.get("/predictions/my", response_model=list[MyPrediction])
async def get_my_predictions(
    pair: Annotated[tuple, Depends(require_player)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    user, _ = pair
    result = await db.execute(
        select(Prediction).where(Prediction.user_id == user.id).order_by(Prediction.created_at)
    )
    return [
        MyPrediction(
            id=str(p.id),
            match_id=str(p.match_id),
            predicted_home=p.predicted_home,
            predicted_away=p.predicted_away,
            points_awarded=p.points_awarded,
            is_exact=p.is_exact,
        )
        for p in result.scalars().all()
    ]


@router.get("/predictions/tour/{tour_date}", response_model=TourPoints)
async def get_tour_points(
    tour_date: str,
    pair: Annotated[tuple, Depends(require_player)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    from datetime import date as Date
    user, _ = pair
    d = Date.fromisoformat(tour_date)

    result = await db.execute(
        select(
            func.coalesce(func.sum(Prediction.points_awarded), 0).label("total"),
            func.count(Prediction.id).filter(Prediction.is_exact == True).label("exact"),
        )
        .join(Match, Match.id == Prediction.match_id)
        .where(Match.match_date == d, Prediction.user_id == user.id)
    )
    row = result.one()
    return TourPoints(date=tour_date, points=row.total, exact_count=row.exact)


@router.get("/matches/{match_id}/predictions", response_model=list[ParticipantPrediction])
async def get_match_predictions(
    match_id: uuid.UUID,
    pair: Annotated[tuple, Depends(require_player)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    user, member = pair
    from app.models.user import SystemRole
    from app.models.tournament import TournamentRole

    match_result = await db.execute(select(Match).where(Match.id == match_id))
    match = match_result.scalar_one_or_none()
    if not match:
        raise HTTPException(404, "Match not found")

    is_admin = (
        user.system_role == SystemRole.superadmin
        or (member and member.tournament_role == TournamentRole.admin)
    )
    now = datetime.now(timezone.utc)
    kickoff = match.kickoff_at
    if hasattr(kickoff, "tzinfo") and kickoff.tzinfo is None:
        from datetime import timezone as tz
        kickoff = kickoff.replace(tzinfo=tz.utc)

    if not is_admin and kickoff > now:
        raise HTTPException(403, "Predictions visible only after kickoff")

    result = await db.execute(
        select(Prediction, User)
        .join(User, User.id == Prediction.user_id)
        .where(Prediction.match_id == match_id)
        .order_by(User.nickname)
    )
    rows = result.all()

    return [
        ParticipantPrediction(
            user_id=str(pred.user_id),
            nickname=u.nickname,
            avatar_url=u.avatar_url,
            predicted_home=pred.predicted_home,
            predicted_away=pred.predicted_away,
            points_awarded=pred.points_awarded,
            is_me=(pred.user_id == user.id),
        )
        for pred, u in rows
    ]
