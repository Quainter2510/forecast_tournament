"""Pure scoring functions + DB recalculation."""
from typing import Optional


def score_match_prediction(
    predicted_home: int,
    predicted_away: int,
    real_home: int,
    real_away: int,
) -> tuple[int, bool]:
    """Returns (points, is_exact)."""
    if predicted_home == real_home and predicted_away == real_away:
        return 5, True

    pred_diff = predicted_home - predicted_away
    real_diff = real_home - real_away

    if pred_diff == real_diff:
        # Same goal difference AND same winner/draw — guaranteed by equal diff
        return 2, False

    def sign(x: int) -> int:
        return 1 if x > 0 else (-1 if x < 0 else 0)

    if sign(pred_diff) == sign(real_diff):
        return 1, False

    return 0, False


async def recalculate_match(db, match) -> None:
    """Score all unawarded predictions for a finished match."""
    from sqlalchemy import select
    from app.models.prediction import Prediction
    from app.models.tournament import TournamentMember
    from app.services.redis import invalidate_leaderboard

    if match.home_score_ft is None or match.away_score_ft is None:
        return

    result = await db.execute(
        select(Prediction).where(
            Prediction.match_id == match.id,
            Prediction.points_awarded.is_(None),
        )
    )
    predictions = result.scalars().all()

    for pred in predictions:
        points, is_exact = score_match_prediction(
            pred.predicted_home,
            pred.predicted_away,
            match.home_score_ft,
            match.away_score_ft,
        )
        pred.points_awarded = points
        pred.is_exact = is_exact

        # Update tournament_members aggregate
        member_result = await db.execute(
            select(TournamentMember).where(TournamentMember.user_id == pred.user_id)
        )
        member = member_result.scalar_one_or_none()
        if member:
            member.total_points += points
            if is_exact:
                member.exact_scores_count += 1

    await db.commit()
    await invalidate_leaderboard()


async def recalculate_all(db) -> None:
    """Recalculate all predictions where points_awarded IS NULL and match is finished."""
    from sqlalchemy import select
    from app.models.match import Match

    result = await db.execute(
        select(Match).where(
            Match.status == "finished",
            Match.home_score_ft.is_not(None),
        )
    )
    finished_matches = result.scalars().all()

    for match in finished_matches:
        await recalculate_match(db, match)


async def award_champion(db, champion_team: str) -> int:
    """Award 10 points to predictions with matching champion_team. Returns count awarded."""
    from sqlalchemy import select
    from app.models.prediction import SpecialPrediction
    from app.models.tournament import TournamentMember
    from app.services.redis import invalidate_leaderboard

    result = await db.execute(
        select(SpecialPrediction).where(SpecialPrediction.champion_points.is_(None))
    )
    all_special = result.scalars().all()

    count = 0
    for sp in all_special:
        if sp.champion_team == champion_team:
            sp.champion_points = 10
            member_result = await db.execute(
                select(TournamentMember).where(TournamentMember.user_id == sp.user_id)
            )
            member = member_result.scalar_one_or_none()
            if member:
                member.total_points += 10
            count += 1
        else:
            sp.champion_points = 0

    await db.commit()
    await invalidate_leaderboard()
    return count


async def award_top_scorer(db, player_api_id: int) -> int:
    """Award 10 points to predictions with matching top scorer. Returns count awarded."""
    from sqlalchemy import select
    from app.models.prediction import SpecialPrediction
    from app.models.tournament import TournamentMember
    from app.services.redis import invalidate_leaderboard

    result = await db.execute(
        select(SpecialPrediction).where(SpecialPrediction.scorer_points.is_(None))
    )
    all_special = result.scalars().all()

    count = 0
    for sp in all_special:
        if sp.top_scorer_api_id == player_api_id:
            sp.scorer_points = 10
            member_result = await db.execute(
                select(TournamentMember).where(TournamentMember.user_id == sp.user_id)
            )
            member = member_result.scalar_one_or_none()
            if member:
                member.total_points += 10
            count += 1
        else:
            sp.scorer_points = 0

    await db.commit()
    await invalidate_leaderboard()
    return count
