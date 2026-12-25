"""Palavra de cada tipo de peça, igual em todos os conjuntos (Região, Flagelo e conteúdo).

Decisão do autor (2026-12-22): "peça + origem", no modelo "Espada do Ocaso" ou "Espada de
Varkhenn". Este módulo não importa nada do jogo, para o catálogo dos Flagelos poder usá-lo.
"""

from __future__ import annotations

import unicodedata

WEAPON_NOUNS = {
    "espada": "Espada",
    "espada_de_guerra": "Montante",
    "adaga": "Adaga",
    "adaga_de_arremesso": "Adaga de Arremesso",
    "chakram": "Chakram",
    "lamina_dupla": "Lâmina",
    "maca": "Martelo",
    "martelo_de_guerra": "Marreta",
    "machado": "Machado",
    "machado_de_guerra": "Bardiche",
    "lanca": "Lança",
    "alabarda": "Alabarda",
    "azagaia": "Azagaia",
    "arco": "Arco",
    "besta_de_mao": "Besta",
    "besta_pesada": "Balestra",
    "cetro": "Cetro",
    "orbe": "Orbe",
    "cajado": "Cajado",
    "escudo": "Escudo",
}
# Mesma ordem de ``_ARMOR_NAMES``: Veste, Leve, Média, Pesada × Cabeça, Torso, Mãos, Pés.
ARMOR_NOUNS = (
    "Capuz", "Veste", "Luvas", "Botas",
    "Coifa", "Gibão", "Braçais", "Perneiras",
    "Elmo", "Cota", "Manoplas", "Grevas",
    "Bacinete", "Couraça", "Guantes", "Escarpes",
)  # fmt: skip
ACCESSORY_NOUNS = ("Selo", "Anel", "Sinete")
ARTIFACT_NOUNS = ("Relicário", "Cofre", "Urna")


def slug(name: str) -> str:
    plain = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    return "_".join(plain.lower().split())
