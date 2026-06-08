import uuid

from sqlalchemy import String, Integer, Date, TIMESTAMP, SmallInteger
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.database import Base


class Match(Base):
    __tablename__ = "matches"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    api_football_id: Mapped[int | None] = mapped_column(Integer, unique=True, nullable=True)
    match_date: Mapped[object] = mapped_column(Date, nullable=False, index=True)
    kickoff_at: Mapped[object] = mapped_column(TIMESTAMP(timezone=True), nullable=False, index=True)
    stage: Mapped[str] = mapped_column(String(40), nullable=False)
    home_team: Mapped[str] = mapped_column(String(100), nullable=False)
    away_team: Mapped[str] = mapped_column(String(100), nullable=False)
    home_score_ft: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    away_score_ft: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="scheduled", nullable=False)
    updated_at: Mapped[object] = mapped_column(
        TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    predictions: Mapped[list["Prediction"]] = relationship(  # type: ignore[name-defined]
        "Prediction", back_populates="match", cascade="all, delete-orphan"
    )
