"""initial schema

Revision ID: 001
Revises:
Create Date: 2026-06-08

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Enums
    op.execute("CREATE TYPE system_role_enum AS ENUM ('superadmin', 'user')")
    op.execute("CREATE TYPE oauth_provider_enum AS ENUM ('vk', 'telegram', 'yandex')")
    op.execute("CREATE TYPE tournament_role_enum AS ENUM ('admin', 'player')")

    # users
    op.create_table(
        "users",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("nickname", sa.String(24), nullable=False),
        sa.Column("avatar_url", sa.Text, nullable=True),
        sa.Column(
            "system_role",
            sa.Enum("superadmin", "user", name="system_role_enum", create_type=False),
            nullable=False,
            server_default="user",
        ),
        sa.Column("exact_scores_count", sa.Integer, nullable=False, server_default="0"),
        sa.Column(
            "created_at",
            sa.TIMESTAMP(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default="true"),
    )
    op.create_index("ix_users_nickname", "users", ["nickname"], unique=True)

    # oauth_accounts
    op.create_table(
        "oauth_accounts",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column(
            "provider",
            sa.Enum("vk", "telegram", "yandex", name="oauth_provider_enum", create_type=False),
            nullable=False,
        ),
        sa.Column("provider_user_id", sa.String(100), nullable=False),
        sa.Column("access_token_enc", sa.Text, nullable=True),
        sa.Column("refresh_token_enc", sa.Text, nullable=True),
        sa.Column("expires_at", sa.TIMESTAMP(timezone=True), nullable=True),
    )
    op.create_unique_constraint(
        "uq_provider_user", "oauth_accounts", ["provider", "provider_user_id"]
    )
    op.create_index("ix_oauth_accounts_user_id", "oauth_accounts", ["user_id"])

    # tournament
    op.create_table(
        "tournament",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("password_hash", sa.Text, nullable=False),
        sa.Column("first_match_at", sa.TIMESTAMP(timezone=True), nullable=False),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default="true"),
    )

    # tournament_members
    op.create_table(
        "tournament_members",
        sa.Column("user_id", UUID(as_uuid=True), sa.ForeignKey("users.id"), primary_key=True),
        sa.Column("tournament_id", UUID(as_uuid=True), sa.ForeignKey("tournament.id"), nullable=False),
        sa.Column(
            "tournament_role",
            sa.Enum("admin", "player", name="tournament_role_enum", create_type=False),
            nullable=False,
        ),
        sa.Column(
            "joined_at",
            sa.TIMESTAMP(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column("total_points", sa.Integer, nullable=False, server_default="0"),
        sa.Column("exact_scores_count", sa.Integer, nullable=False, server_default="0"),
    )
    op.create_index(
        "ix_tournament_members_leaderboard",
        "tournament_members",
        ["total_points", "exact_scores_count"],
    )

    # matches
    op.create_table(
        "matches",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("api_football_id", sa.Integer, unique=True, nullable=True),
        sa.Column("match_date", sa.Date, nullable=False),
        sa.Column("kickoff_at", sa.TIMESTAMP(timezone=True), nullable=False),
        sa.Column("stage", sa.String(40), nullable=False),
        sa.Column("home_team", sa.String(100), nullable=False),
        sa.Column("away_team", sa.String(100), nullable=False),
        sa.Column("home_score_ft", sa.SmallInteger, nullable=True),
        sa.Column("away_score_ft", sa.SmallInteger, nullable=True),
        sa.Column("status", sa.String(20), nullable=False, server_default="scheduled"),
        sa.Column(
            "updated_at",
            sa.TIMESTAMP(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
    )
    op.create_index("ix_matches_match_date", "matches", ["match_date"])
    op.create_index("ix_matches_kickoff_at", "matches", ["kickoff_at"])

    # predictions
    op.create_table(
        "predictions",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("match_id", UUID(as_uuid=True), sa.ForeignKey("matches.id"), nullable=False),
        sa.Column("predicted_home", sa.SmallInteger, nullable=False),
        sa.Column("predicted_away", sa.SmallInteger, nullable=False),
        sa.Column(
            "created_at",
            sa.TIMESTAMP(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "updated_at",
            sa.TIMESTAMP(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column("points_awarded", sa.SmallInteger, nullable=True),
        sa.Column("is_exact", sa.Boolean, nullable=True),
    )
    op.create_unique_constraint(
        "uq_user_match_prediction", "predictions", ["user_id", "match_id"]
    )
    op.create_index("ix_predictions_user_id", "predictions", ["user_id"])
    op.create_index("ix_predictions_match_id", "predictions", ["match_id"])

    # special_predictions
    op.create_table(
        "special_predictions",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "user_id",
            UUID(as_uuid=True),
            sa.ForeignKey("users.id"),
            unique=True,
            nullable=False,
        ),
        sa.Column("champion_team", sa.String(100), nullable=True),
        sa.Column("top_scorer_name", sa.String(150), nullable=True),
        sa.Column("top_scorer_api_id", sa.Integer, nullable=True),
        sa.Column(
            "created_at",
            sa.TIMESTAMP(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "updated_at",
            sa.TIMESTAMP(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column("locked_at", sa.TIMESTAMP(timezone=True), nullable=True),
        sa.Column("champion_points", sa.SmallInteger, nullable=True),
        sa.Column("scorer_points", sa.SmallInteger, nullable=True),
    )


def downgrade() -> None:
    op.drop_table("special_predictions")
    op.drop_table("predictions")
    op.drop_table("matches")
    op.drop_table("tournament_members")
    op.drop_table("tournament")
    op.drop_table("oauth_accounts")
    op.drop_table("users")
    op.execute("DROP TYPE IF EXISTS tournament_role_enum")
    op.execute("DROP TYPE IF EXISTS oauth_provider_enum")
    op.execute("DROP TYPE IF EXISTS system_role_enum")
