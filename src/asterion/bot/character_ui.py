"""Menu de Personagem (Contrato Mestre de Telas UI v1.0.0 §6).

Personagem é só menu: identidade padrão e as entradas do personagem. Ofícios e
Caminho ficam no Refúgio do Ocaso; Legado e Passivas aparecem sempre.
"""

from __future__ import annotations

from decimal import Decimal

from asterion.application.character_surfaces import AttributesView, IdentityView
from asterion.application.side_missions import is_enabled as side_enabled
from asterion.application.story import is_enabled as story_enabled
from asterion.bot.creation_ui import Screen
from asterion.bot.time_left import time_left
from asterion.bot.ui_format import (
    VIGOR_FILL,
    XP_FILL,
    bar,
    blocks,
    button,
    home,
    identity,
    keyboard,
    mono,
    number,
    pairs,
)
from asterion.bot.world_ui import CLASS_EMOJI

# Legado I exige somente Nv.60 (SOURCE_AUTHORITY, override de 2026-11-20).
LEGACY_LEVEL = 60
# Decisão do autor 2026-11-26 §6: atributos aparecem na própria tela; os botões são
# Equipamentos/Inventário, Artes/Talentos, Doutrinas/Perfil e Cosméticos/Feitos.
# Especificação consolidada 2026-11-26, Parte IV §8: não existe mais tela Perfil;
# a entrada abre direto a História.
# Spec Recursos de Classe e Menu Passivas, 4.1: ordem fixa, em pares; Legado e Passivas
# aparecem sempre (Legado deixou de depender do Nv.60 ou de um Legado já feito).
LEGACY_BUTTON = ("🏛️ Legado", "legacy:root")
CHARACTER_BUTTONS = (
    ("⚔️ Equipamentos", "eq:r"),
    ("💼 Inventário", "inventory:root"),
    ("🧿 Artes", "character:arts"),
    ("🌳 Talentos", "character:talents"),
    LEGACY_BUTTON,
    ("🗂️ Doutrinas", "character:doctrines"),
    ("📜 Passivas", "character:passives"),
    ("🎨 Cosméticos", "character:cosmetics"),
    ("📖 História", "character:profile"),
    ("🏆 Feitos", "kb:a"),
    ("⚒️ Ofícios", "character:crafts"),
)
# Só com a história ligada (decisão do autor 2026-12-26: o Diário saiu do Oren).
DIARY_BUTTON = ("📖 Diário", "story:diary")


def legacy_applies(view: IdentityView | None) -> bool:
    """Elegibilidade ao Legado (Nv.60 ou Legado já feito); não esconde mais o botão."""
    return view is not None and (view.legacy_level > 0 or view.level >= LEGACY_LEVEL)


def _value(value) -> str:
    return number(int(value))


def _percent(value) -> str:
    text = f"{Decimal(value):f}"
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return f"{text.replace('.', ',')}%"


def resource_bars(hp, max_hp, vigor, max_vigor, xp, xp_required, life_label="HP") -> str:
    """HP, Vigor e XP com barras de 10 segmentos (valores reais, sem espaços extras)."""
    return "\n".join(
        (
            f"❤️ <b>{life_label}</b> · {mono(f'{_value(hp)}/{_value(max_hp)}')}",
            bar(hp, max_hp, "🟩"),
            f"⚡ <b>Vigor</b> · {mono(f'{vigor}/{max_vigor}')}",
            bar(vigor, max_vigor, VIGOR_FILL),
            f"✨ <b>XP</b> · {mono(f'{number(xp)}/{number(xp_required)}')}",
            bar(xp, xp_required, XP_FILL),
        )
    )


def _buff_value(value) -> str:
    return format(value.normalize(), "f").replace(".", ",")


def render_character(
    view: IdentityView | None = None, stats: AttributesView | None = None
) -> Screen:
    header = "👤 <b>Personagem</b>"
    parts: list[str | None] = [header]
    if view is not None:
        parts.append(
            identity(
                emoji=CLASS_EMOJI.get(view.character_class, "👤"),
                name=view.name,
                level=view.level,
                legacy_level=view.legacy_level,
                guild_tag=view.guild_tag,
                title=view.selected_title,
                title_id=view.selected_title_id,
                appearance_id=view.selected_appearance_id,
                frame_id=view.selected_frame_id,
            )
        )
    if stats is not None:
        # UI aprovada: Coroas junto da identidade; Vida na barra, HP nos atributos.
        parts.append(f"🪙 <b>Coroas</b> · {mono(number(stats.crowns))}")
        parts.extend(
            (
                resource_bars(
                    stats.hp, stats.max_hp, stats.vigor, stats.max_vigor,
                    stats.xp, stats.xp_required, life_label="Vida",
                ),
                # Especificação visual 2026-11-28: atributos um abaixo do outro.
                f"⚔️ <b>ATQ</b> · {mono(_value(stats.attack))}\n"
                f"💨 <b>AGI</b> · {mono(_value(stats.agility))}\n"
                f"🛡️ <b>DEF</b> · {mono(_value(stats.defense))}\n"
                f"❤️ <b>HP</b> · {mono(_value(stats.max_hp))}",
                f"💥 <b>Crítico</b> · {mono(_percent(stats.critical))}\n"
                f"⚡️ <b>Esquiva</b> · {mono(_percent(stats.evasion))}\n"
                f"💢 <b>Bloqueio</b> · {mono(_percent(stats.block))}\n"
                f"🎯 <b>Precisão</b> · {mono(_percent(stats.perception))}",
            )
        )  # fmt: skip
        if stats.buffs:
            lines = "\n".join(
                f"{emoji} <b>{label}</b> · {mono(f'+{_buff_value(value)}%')} "
                f"({time_left(expires)})"
                for emoji, label, value, expires in stats.buffs
            )
            parts.append(f"🧪 <b>Buffs Ativos</b>\n\n{lines}")
    rows = pairs(
        [
            button(label, callback)
            for label, callback in (
                *CHARACTER_BUTTONS,
                *((DIARY_BUTTON,) if story_enabled() or side_enabled() else ()),
            )
        ]
    )
    return Screen(blocks(*parts), "character", keyboard(*rows, home()), "HTML")
