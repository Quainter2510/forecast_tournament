import json
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import require_player
from app.models.tournament import TournamentMember
from app.models.user import User
from app.schemas.leaderboard import LeaderboardEntry, LeaderboardResponse, MyStanding
from app.services.redis import cache_leaderboard, get_cached_leaderboard

router = APIRouter()


async def _build_leaderboard(db: AsyncSession, current_user_id: str) -> LeaderboardResponse:
    result = await db.execute(
        select(TournamentMember, User)
        .join(User, User.id == TournamentMember.user_id)
        .order_by(
            TournamentMember.total_points.desc(),
            TournamentMember.exact_scores_count.desc(),
            User.nickname.asc(),
        )
    )
    rows = result.all()

    entries = []
    place = 0
    prev_points = None
    prev_exact = None

    for i, (member, user) in enumerate(rows):
        # Tiebreak: same place for equal total_points + exact_scores_count
        if member.total_points != prev_points or member.exact_scores_count != prev_exact:
            place = i + 1
            prev_points = member.total_points
            prev_exact = member.exact_scores_count

        entries.append(
            LeaderboardEntry(
                place=place,
                user_id=str(user.id),
                nickname=user.nickname,
                avatar_url=user.avatar_url,
                total_points=member.total_points,
                exact_scores_count=member.exact_scores_count,
                is_me=(str(user.id) == current_user_id),
            )
        )

    return LeaderboardResponse(entries=entries)


@router.get("/leaderboard", response_model=LeaderboardResponse)
async def get_leaderboard(
    pair: Annotated[tuple, Depends(require_player)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    user, _ = pair
    cached = await get_cached_leaderboard()
    if cached:
        data = LeaderboardResponse.model_validate_json(cached)
        # Mark is_me correctly per request
        for entry in data.entries:
            entry.is_me = entry.user_id == str(user.id)
        return data

    board = await _build_leaderboard(db, str(user.id))
    # Cache without is_me so any user can use it
    cache_copy = board.model_copy(deep=True)
    for entry in cache_copy.entries:
        entry.is_me = False
    await cache_leaderboard(cache_copy.model_dump_json())
    return board


@router.get("/leaderboard/me", response_model=MyStanding)
async def get_my_standing(
    pair: Annotated[tuple, Depends(require_player)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    user, _ = pair
    board = await _build_leaderboard(db, str(user.id))
    for entry in board.entries:
        if entry.is_me:
            return MyStanding(
                place=entry.place,
                total_points=entry.total_points,
                exact_scores_count=entry.exact_scores_count,
            )
    return MyStanding(place=0, total_points=0, exact_scores_count=0)
