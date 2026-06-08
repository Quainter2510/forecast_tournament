"""APScheduler: polls API-Football every 5 min on match days."""
from datetime import datetime, timezone

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger

_scheduler: AsyncIOScheduler | None = None


async def _sync_live_matches():
    """Called every 5 minutes to update live match scores."""
    from sqlalchemy import select
    from app.database import AsyncSessionLocal
    from app.models.match import Match
    from app.services import football_api
    from app.services.scoring import recalculate_match

    now = datetime.now(timezone.utc)

    async with AsyncSessionLocal() as db:
        # Only run on days that have matches
        result = await db.execute(
            select(Match).where(
                Match.match_date == now.date(),
                Match.status.in_(["scheduled", "live"]),
            )
        )
        today_matches = result.scalars().all()

        if not today_matches:
            return

        for match in today_matches:
            if not match.api_football_id:
                continue
            try:
                fixture = await football_api.fetch_fixture(match.api_football_id)
                if not fixture:
                    continue
                parsed = football_api.parse_fixture(fixture)

                changed = False
                if parsed["status"] != match.status:
                    match.status = parsed["status"]
                    changed = True

                if parsed["status"] == "finished" and match.home_score_ft is None:
                    match.home_score_ft = parsed["home_score_ft"]
                    match.away_score_ft = parsed["away_score_ft"]
                    changed = True

                if changed:
                    await db.commit()
                    if match.status == "finished":
                        await recalculate_match(db, match)
            except Exception:
                pass  # silent failure — admin can sync manually


async def _daily_check():
    """Once a day: check for new fixtures / schedule updates."""
    from app.database import AsyncSessionLocal
    from app.services.football_api import fetch_fixtures, parse_fixture
    from app.models.match import Match
    from sqlalchemy import select
    import uuid
    from datetime import date

    async with AsyncSessionLocal() as db:
        fixtures = await fetch_fixtures()
        for fixture in fixtures:
            parsed = parse_fixture(fixture)
            result = await db.execute(
                select(Match).where(Match.api_football_id == parsed["api_football_id"])
            )
            match = result.scalar_one_or_none()
            if not match:
                kickoff = datetime.fromisoformat(parsed["kickoff_at"])
                match = Match(
                    id=uuid.uuid4(),
                    api_football_id=parsed["api_football_id"],
                    kickoff_at=kickoff,
                    match_date=kickoff.date(),
                    home_team=parsed["home_team"],
                    away_team=parsed["away_team"],
                    stage=parsed["stage"],
                    status="scheduled",
                )
                db.add(match)
        await db.commit()


def start_scheduler():
    global _scheduler
    _scheduler = AsyncIOScheduler()
    _scheduler.add_job(_sync_live_matches, IntervalTrigger(minutes=5), id="sync_live")
    _scheduler.add_job(_daily_check, IntervalTrigger(hours=24), id="daily_sync")
    _scheduler.start()


def stop_scheduler():
    global _scheduler
    if _scheduler and _scheduler.running:
        _scheduler.shutdown(wait=False)
