"""Quem já tinha nível de Ofício continua sabendo as Receitas que o nível liberava."""

from uuid import uuid4

import sqlalchemy as sa

from alembic import op

revision = "20261231_0097"
down_revision = "20261231_0096"
branch_labels = None
depends_on = None


def upgrade() -> None:
    from asterion.domain.professions import RECIPE_DEFINITIONS
    from asterion.domain.recipe_gate import needs_learning

    gated = [recipe for recipe in RECIPE_DEFINITIONS if needs_learning(recipe)]
    bind = op.get_bind()
    insert = sa.text(
        "INSERT INTO unlocks (id, character_id, unlock_id) "
        "VALUES (:id, :character_id, :unlock_id) "
        "ON CONFLICT ON CONSTRAINT uq_character_unlock DO NOTHING"
    )
    rows = bind.execute(
        sa.text("SELECT character_id, profession_id, level FROM character_professions")
    ).all()
    for character_id, profession_id, level in rows:
        known = [
            {"id": uuid4(), "character_id": character_id, "unlock_id": recipe.recipe_id}
            for recipe in gated
            if recipe.profession_id == profession_id and recipe.required_level <= level
        ]
        if known:
            bind.execute(insert, known)


def downgrade() -> None:
    """Os ``Unlock`` a mais não atrapalham o código antigo: nada a desfazer."""
