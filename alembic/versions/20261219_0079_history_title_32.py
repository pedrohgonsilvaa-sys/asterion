"""Título da História: de 16 para 32 caracteres (só amplia; nenhum dado muda)."""

from __future__ import annotations

import sqlalchemy as sa

from alembic import op

revision: str = "20261219_0079"
down_revision: str | None = "20261214_0078"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.drop_constraint(
        "ck_character_profile_history_title_draft_length", "character_profiles", type_="check"
    )
    op.drop_constraint(
        "ck_character_profile_history_title_length", "character_profiles", type_="check"
    )
    op.alter_column(
        "character_profiles", "history_title", type_=sa.String(32), existing_type=sa.String(16)
    )
    op.alter_column(
        "character_profiles",
        "history_title_draft",
        type_=sa.String(32),
        existing_type=sa.String(16),
    )
    op.create_check_constraint(
        "ck_character_profile_history_title_length",
        "character_profiles",
        "history_title IS NULL OR char_length(history_title) BETWEEN 5 AND 32",
    )
    op.create_check_constraint(
        "ck_character_profile_history_title_draft_length",
        "character_profiles",
        "history_title_draft IS NULL OR char_length(history_title_draft) BETWEEN 5 AND 32",
    )


def downgrade() -> None:
    # Só seguro se nenhum título tiver mais de 16 caracteres.
    op.drop_constraint(
        "ck_character_profile_history_title_draft_length", "character_profiles", type_="check"
    )
    op.drop_constraint(
        "ck_character_profile_history_title_length", "character_profiles", type_="check"
    )
    op.alter_column(
        "character_profiles", "history_title", type_=sa.String(16), existing_type=sa.String(32)
    )
    op.alter_column(
        "character_profiles",
        "history_title_draft",
        type_=sa.String(16),
        existing_type=sa.String(32),
    )
    op.create_check_constraint(
        "ck_character_profile_history_title_length",
        "character_profiles",
        "history_title IS NULL OR char_length(history_title) BETWEEN 5 AND 16",
    )
    op.create_check_constraint(
        "ck_character_profile_history_title_draft_length",
        "character_profiles",
        "history_title_draft IS NULL OR char_length(history_title_draft) BETWEEN 5 AND 16",
    )
