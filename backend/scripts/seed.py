"""
Seed script: creates superadmin user + initial tournament record.
Run once after first migration:
    docker compose exec api python scripts/seed.py
"""
import asyncio
import os
import sys
import uuid

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import datetime, timezone
from passlib.context import CryptContext
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy import select

from app.config import settings
from app.models.user import User, SystemRole
from app.models.tournament import Tournament, TournamentMember, TournamentRole

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# WC 2026 first match: June 11 2026 00:00 UTC (adjust to actual kickoff time)
FIRST_MATCH_AT = datetime(2026, 6, 11, 0, 0, 0, tzinfo=timezone.utc)
TOURNAMENT_PASSWORD = os.getenv("TOURNAMENT_PASSWORD", "changeme123")


async def seed():
    engine = create_async_engine(settings.database_url, echo=False)
    SessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with SessionLocal() as session:
        # Check if superadmin exists
        result = await session.execute(
            select(User).where(User.system_role == SystemRole.superadmin)
        )
        superadmin = result.scalar_one_or_none()

        if not superadmin:
            superadmin = User(
                id=uuid.uuid4(),
                nickname=settings.superadmin_nickname,
                system_role=SystemRole.superadmin,
            )
            session.add(superadmin)
            await session.flush()
            print(f"Created superadmin: {superadmin.nickname} ({superadmin.id})")
        else:
            print(f"Superadmin already exists: {superadmin.nickname}")

        # Check if tournament exists
        result = await session.execute(select(Tournament).where(Tournament.is_active == True))
        tournament = result.scalar_one_or_none()

        if not tournament:
            password_hash = pwd_context.hash(TOURNAMENT_PASSWORD)
            tournament = Tournament(
                id=uuid.uuid4(),
                name=settings.tournament_name,
                password_hash=password_hash,
                first_match_at=FIRST_MATCH_AT,
            )
            session.add(tournament)
            await session.flush()
            print(f"Created tournament: {tournament.name} ({tournament.id})")
            print(f"Tournament password: {TOURNAMENT_PASSWORD}")
        else:
            print(f"Tournament already exists: {tournament.name}")

        # Add superadmin as tournament admin member (if not already)
        result = await session.execute(
            select(TournamentMember).where(TournamentMember.user_id == superadmin.id)
        )
        member = result.scalar_one_or_none()

        if not member:
            member = TournamentMember(
                user_id=superadmin.id,
                tournament_id=tournament.id,
                tournament_role=TournamentRole.admin,
            )
            session.add(member)
            print("Added superadmin as tournament admin")
        else:
            print("Superadmin already a tournament member")

        await session.commit()
        print("Seed complete.")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed())
