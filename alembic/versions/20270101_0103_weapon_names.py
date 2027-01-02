"""Armas "Guarda ..." passam a se chamar pelo tipo (decisão do autor, 2027-01-01).

Renomeia o que os jogadores já têm: Inventário, Armazém, pendências, anúncios, trocas,
comprovantes e encomendas de fabricação. Só muda o texto do nome.

Revision ID: 20270101_0103
Revises: 20270101_0102
"""

from sqlalchemy import text

from alembic import op

revision = "20270101_0103"
down_revision = "20270101_0102"
branch_labels = None
depends_on = None

RENAMES = (
    ("Guarda do Caminhante", "Adaga do Caminhante"),
    ("Guarda do Primeiro Selo", "Martelo do Primeiro Selo"),
    ("Guarda Enredada", "Adaga de Raiz Enredada"),
    ("Guarda do Nó Antigo", "Espada do Nó Antigo"),
    ("Guarda de Marco", "Adaga de Fronteira"),
    ("Guarda da Câmara Invertida", "Espada da Câmara Invertida"),
    ("Guarda da Referência", "Martelo da Referência"),
    ("Guarda de Salmoura", "Adaga de Salmoura"),
    ("Guarda de Transferência", "Espada de Transferência"),
    ("Guarda de Escora", "Machado da Viga"),
    ("Guarda do Contraforte Final", "Martelo do Contraforte Final"),
    ("Guarda da Ordem Profunda", "Espada da Ordem Profunda"),
    ("Guarda do Último Protocolo", "Martelo das Regras Finais"),
    ("Guarda das Duas Versões", "Espada das Duas Versões"),
    ("Guarda da Marcha", "Adaga da Longa Marcha"),
)

# (tabela, coluna): nomes em texto e nomes dentro de JSON.
TEXT_COLUMNS = (
    ("equipment_items", "item_name"),
    ("warehouse_equipment_items", "item_name"),
    ("market_listings", "title"),
    ("trade_items", "title"),
    ("craft_orders", "title"),
)
JSON_COLUMNS = (
    ("equipment_items", "payload"),
    ("warehouse_equipment_items", "payload"),
    ("pending_items", "payload"),
    ("market_listings", "item_snapshot"),
    ("trade_items", "item_snapshot"),
    ("crafting_receipts", "output_payload"),
    ("craft_service_orders", "output_payload"),
    ("reward_components", "payload"),
    ("craft_orders", "data"),
)


def _rename(pairs) -> None:
    for old, new in pairs:
        values = {"old": old, "new": new, "like": f"%{old}%"}
        for table, column in TEXT_COLUMNS:
            op.execute(
                text(
                    f"UPDATE {table} SET {column} = replace({column}, :old, :new) "
                    f"WHERE {column} LIKE :like"
                ).bindparams(**values)
            )
        for table, column in JSON_COLUMNS:
            op.execute(
                text(
                    f"UPDATE {table} SET {column} = replace({column}::text, :old, :new)::jsonb "
                    f"WHERE {column}::text LIKE :like"
                ).bindparams(**values)
            )


def upgrade() -> None:
    _rename(RENAMES)


def downgrade() -> None:
    _rename((new, old) for old, new in RENAMES)
