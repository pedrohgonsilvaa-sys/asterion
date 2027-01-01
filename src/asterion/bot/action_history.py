"""Linha do Histórico com a ação de cada jogador na rodada (Flagelo e Véu).

Mesmo texto nos dois combates: Atacar (com dano), Defender, Arte (nome e efeito) e
Consumível (nome). Só apresentação; os números vêm do motor.
"""

from __future__ import annotations

from collections.abc import Iterable
from html import escape

from asterion.domain import item_passives as passives
from asterion.domain.item_descriptions import DOT_NAMES
from asterion.domain.item_passives import PASSIVE_BY_ID

# Efeito de suporte medido pelo motor -> verbo no passado.
_EFFECT_TEXT = {
    "heal": "curou",
    "barrier": "ergueu barreira",
    "protection": "protegeu",
    "cleanse": "removeu um efeito",
    "dispel": "dissipou o inimigo",
    "ward": "ganhou resguardo",
}


def _fmt(value: int) -> str:
    return f"{value:,}".replace(",", ".")


def action_line(
    name: str, action: str, label: str, damage: int, effects: Iterable[str] = ()
) -> str | None:
    """``None`` para ação desconhecida."""
    who = escape(name) if name else "Um combatente"
    title = escape(label) if label else ""
    if action == "defend":
        return f"🛡️ {who} <b>defendeu</b>."
    if action == "attack":
        text = f"causou <b>{_fmt(damage)} de dano</b>" if damage > 0 else "não causou dano"
        return f"⚔️ {who} usou <b>Atacar</b> e {text}."
    if action == "art":
        parts = [_EFFECT_TEXT[kind] for kind in effects if kind in _EFFECT_TEXT]
        if damage > 0:
            parts.insert(0, f"causou {_fmt(damage)} de dano")
        effect = f" · {', '.join(parts)}" if parts else ""
        return f"✨ {who} usou <b>{title or 'uma Arte'}</b>{effect}."
    if action == "consumable":
        return f"🧪 {who} usou <b>{title or 'um Consumível'}</b>."
    return None


def passive_line(passive_id: str, who: str, amount, *, target: str = "") -> str:
    """Passiva de equipamento no Histórico. ``amount`` já formatado; ``target``: quem recebeu."""
    passive = PASSIVE_BY_ID[passive_id]
    if passive_id == passives.SEDE:
        return f"💚 {who} recuperou <b>{amount} HP</b> por {passive.name}."
    if passive_id == passives.VINCULO:
        return f"💚 {target} recuperou <b>{amount} HP</b> pelo {passive.name} de {who}."
    if passive_id == passives.ECO:
        return f"🔁 {who} não gastou a recarga da Arte por {passive.name}."
    # Sets: o 🧩 já diz de onde veio.
    if passive_id == passives.SET_VEU_4:
        return f"🧩 {who} ignorou um efeito negativo."
    if passive_id in {"conjunto_cripta_2", "conjunto_bastilha_4"}:
        return f"🧩 {who} recuperou <b>{amount} HP</b>."
    if passive.kind == passives.SET:
        if (dot := passives.DOT_OF.get(passive_id)) is not None:
            return f"🧩 {who} aplicou <b>{DOT_NAMES[dot]}</b>."
        return f"🧩 {who} recebeu <b>{amount} de Barreira</b>."
    if passive_id == passives.ESPINHOS:
        return f"🌵 {target} sofreu <b>{amount}</b> pelos {passive.name} de {who}."
    if passive_id == passives.ULTIMO_SUSPIRO:
        return (
            f"🌟 {who} resistiu com <b>1 HP</b> e recebeu <b>{amount} de Barreira</b> por "
            f"{passive.name}."
        )
    if (dot := passives.DOT_OF.get(passive_id)) is not None:
        return f"🌟 {who} aplicou <b>{DOT_NAMES[dot]}</b> por {passive.name}."
    return f"🔰 {who} recebeu <b>{amount} de Barreira</b> por {passive.name}."
