"""Arte inicial: a primeira Arte da Classe entra no slot 1 do combate.

Decisão do autor 2026-12-04 (Bloco 4). Novos personagens já recebem a arte na criação
(`seed_starting_loadout`). Este passo cobre os personagens antigos que ainda não têm
nenhuma Arte equipada. Quem já tem qualquer slot preenchido não é mexido.

Revision ID: 20261204_0070
Revises: 20261130_0069
Create Date: 2026-12-04 00:00:00
"""

from collections.abc import Sequence

from alembic import op

revision: str = "20261204_0070"
down_revision: str | None = "20261130_0069"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# Mesmo mapa de asterion.domain.arts.FIRST_CLASS_ART_IDS.
_FIRST_ART = {
    "sentinela": "class_art.sentinela.golpe_de_guarda",
    "errante": "class_art.errante.corte_veloz",
    "vigia": "class_art.vigia.disparo_preciso",
    "tecelao": "class_art.tecelao.fio_cortante",
    "oraculo": "class_art.oraculo.sinal_funesto",
    "luminar": "class_art.luminar.fulgor",
}


def upgrade() -> None:
    cases = " ".join(f"WHEN '{cls}' THEN '{art}'" for cls, art in _FIRST_ART.items())
    op.execute(
        f"""
        INSERT INTO character_active_art_slots (character_id, slot, art_id)
        SELECT c.id, 1, CASE c.character_class {cases} END
        FROM characters c
        WHERE c.character_class IN ({", ".join(f"'{cls}'" for cls in _FIRST_ART)})
          AND NOT EXISTS (
              SELECT 1 FROM character_active_art_slots s WHERE s.character_id = c.id
          )
        ON CONFLICT DO NOTHING
        """
    )


def downgrade() -> None:
    # Remove só o slot 1 que esta migração criou: personagem com a Arte inicial como
    # único slot. Quem tem outro slot preenchido não é mexido.
    cases = " ".join(f"WHEN '{cls}' THEN '{art}'" for cls, art in _FIRST_ART.items())
    op.execute(
        f"""
        DELETE FROM character_active_art_slots s
        USING characters c
        WHERE c.id = s.character_id
          AND s.slot = 1
          AND s.art_id = CASE c.character_class {cases} END
          AND NOT EXISTS (
              SELECT 1 FROM character_active_art_slots o
              WHERE o.character_id = s.character_id AND o.slot <> 1
          )
        """
    )
