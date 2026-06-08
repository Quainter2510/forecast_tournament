import uuid
from enum import Enum as PyEnum

from sqlalchemy import String, Boolean, Integer, Text, Enum, ForeignKey, TIMESTAMP
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.database import Base


class TournamentRole(str, PyEnum):
    admin = "admin"
    player = "player"


class Tournament(Base):
    __tablename__ = "tournament"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    password_hash: Mapped[str] = mapped_column(Text, nullable=False)
    first_match_at: Mapped[object] = mapped_column(TIMESTAMP(timezone=True), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    members: Mapped[list["TournamentMember"]] = relationship(
        "TournamentMember", back_populates="tournament", cascade="all, delete-orphan"
    )


class TournamentMember(Base):
    __tablename__ = "tournament_members"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), primary_key=True
    )
    tournament_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("tournament.id"), nullable=False
    )
    tournament_role: Mapped[TournamentRole] = mapped_column(
        Enum(TournamentRole, name="tournament_role_enum"), nullable=False
    )
    joined_at: Mapped[object] = mapped_column(
        TIMESTAMP(timezone=True), server_default=func.now(), nullable=False
    )
    total_points: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    exact_scores_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    user: Mapped["User"] = relationship("User", back_populates="tournament_member")  # type: ignore[name-defined]
    tournament: Mapped[Tournament] = relationship("Tournament", back_populates="members")
