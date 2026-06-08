import uuid
from enum import Enum as PyEnum

from sqlalchemy import String, Boolean, Integer, Text, Enum, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
from sqlalchemy import TIMESTAMP

from app.database import Base


class SystemRole(str, PyEnum):
    superadmin = "superadmin"
    user = "user"


class OAuthProvider(str, PyEnum):
    vk = "vk"
    telegram = "telegram"
    yandex = "yandex"


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    nickname: Mapped[str] = mapped_column(String(24), unique=True, nullable=False)
    avatar_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    system_role: Mapped[SystemRole] = mapped_column(
        Enum(SystemRole, name="system_role_enum"), default=SystemRole.user, nullable=False
    )
    exact_scores_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    created_at: Mapped[object] = mapped_column(
        TIMESTAMP(timezone=True), server_default=func.now(), nullable=False
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    oauth_accounts: Mapped[list["OAuthAccount"]] = relationship(
        "OAuthAccount", back_populates="user", cascade="all, delete-orphan"
    )
    tournament_member: Mapped["TournamentMember | None"] = relationship(  # type: ignore[name-defined]
        "TournamentMember", back_populates="user", uselist=False
    )
    predictions: Mapped[list["Prediction"]] = relationship(  # type: ignore[name-defined]
        "Prediction", back_populates="user"
    )
    special_prediction: Mapped["SpecialPrediction | None"] = relationship(  # type: ignore[name-defined]
        "SpecialPrediction", back_populates="user", uselist=False
    )


class OAuthAccount(Base):
    __tablename__ = "oauth_accounts"

    __table_args__ = (
        UniqueConstraint("provider", "provider_user_id", name="uq_provider_user"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    provider: Mapped[OAuthProvider] = mapped_column(
        Enum(OAuthProvider, name="oauth_provider_enum"), nullable=False
    )
    provider_user_id: Mapped[str] = mapped_column(String(100), nullable=False)
    access_token_enc: Mapped[str | None] = mapped_column(Text, nullable=True)
    refresh_token_enc: Mapped[str | None] = mapped_column(Text, nullable=True)
    expires_at: Mapped[object | None] = mapped_column(TIMESTAMP(timezone=True), nullable=True)

    user: Mapped[User] = relationship("User", back_populates="oauth_accounts")
