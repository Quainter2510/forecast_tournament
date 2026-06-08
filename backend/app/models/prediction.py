import uuid

from sqlalchemy import ForeignKey, SmallInteger, Boolean, String, Text, Integer, TIMESTAMP, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.database import Base


class Prediction(Base):
    __tablename__ = "predictions"

    __table_args__ = (
        UniqueConstraint("user_id", "match_id", name="uq_user_match_prediction"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True
    )
    match_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("matches.id"), nullable=False, index=True
    )
    predicted_home: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    predicted_away: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    created_at: Mapped[object] = mapped_column(
        TIMESTAMP(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[object] = mapped_column(
        TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )
    points_awarded: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    is_exact: Mapped[bool | None] = mapped_column(Boolean, nullable=True)

    user: Mapped["User"] = relationship("User", back_populates="predictions")  # type: ignore[name-defined]
    match: Mapped["Match"] = relationship("Match", back_populates="predictions")  # type: ignore[name-defined]


class SpecialPrediction(Base):
    __tablename__ = "special_predictions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), unique=True, nullable=False
    )
    champion_team: Mapped[str | None] = mapped_column(String(100), nullable=True)
    top_scorer_name: Mapped[str | None] = mapped_column(String(150), nullable=True)
    top_scorer_api_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[object] = mapped_column(
        TIMESTAMP(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[object] = mapped_column(
        TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )
    locked_at: Mapped[object | None] = mapped_column(TIMESTAMP(timezone=True), nullable=True)
    champion_points: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    scorer_points: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)

    user: Mapped["User"] = relationship("User", back_populates="special_prediction")  # type: ignore[name-defined]
