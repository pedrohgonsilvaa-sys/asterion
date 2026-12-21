"""Classificação (auditoria visual, Fase C3 §24, seção O e 2ª revisão §7).

Só o molde visual; a regra completa entra na Fase E4. Entram as listas que já têm dados
no jogo: Nível, Classe, Raça e Elo (Classificação da Vigília). Guildas, Abates,
Flagelos e Masmorras ainda não têm fonte de dados e ficam de fora até a Fase E4.
"""

from __future__ import annotations

from html import escape

from asterion.application.pvp import RankingView
from asterion.application.ranking import LevelBoardView
from asterion.bot.creation_ui import RACE_CONTENT, Screen
from asterion.bot.ui_format import (
    back_home,
    blocks,
    button,
    field,
    home,
    keyboard,
    mono,
    narrative,
    number,
    options,
    page_nav,
    pairs,
)
from asterion.bot.world_ui import CLASS_EMOJI, CLASS_LABEL, RACE_LABEL
from asterion.domain.creation import CLASSES, RACES

IMAGE = "menu.classificacao"
ROOT_TITLE = "🏆 Classificação"
ROOT_TEXT = (
    "Asterion lembra de quem deixa marca. Aqui ficam os nomes que mais se destacaram: os "
    "que foram mais longe, os que mais venceram e os que enfrentaram o que ninguém mais "
    "ousou encarar. Escolha uma lista e descubra onde o seu nome está."
)
# Molde 24: Legado em algarismos romanos (Legado I a V).
_ROMAN = ("", "I", "II", "III", "IV", "V")
# Molde 25: listas sem dados ainda; cada uma mostra o texto do molde, em itálico.
EMPTY_CATEGORIES = {
    "m": ("🗝️", "Masmorras"),
    "f": ("🐉", "Flagelos"),
    "a": ("⚔️", "Abates"),
    "g": ("🏰", "Guildas"),
}
EMPTY_CATEGORY_TEXT = (
    "Nenhum aventureiro ainda chegou até aqui. O ranking permanece vazio, aguardando os "
    "primeiros feitos que darão nome aos seus lugares."
)
# Emoji de "Raça" do menu de criação (🕯️ Raça) e de cada Raça, vindos do mesmo catálogo.
RACE_EMOJI = "🕯️"


def _race_emoji(key: str) -> str:
    return RACE_CONTENT[key]["emoji"]
LEVEL_TITLE = "📈 Classificação de Nível"
LEVEL_TEXT = (
    "Os aventureiros que mais longe chegaram na estrada. Cada nível aqui custou noites mal "
    "dormidas, feridas mal fechadas e muita cinza no caminho. Os nomes do topo são os que o "
    "Refúgio mais ouve contar."
)
ELO_TITLE = "🔥 Classificação de Elo"
ELO_TEXT = (
    "Os nomes mais temidos da Arena da Vigília. Aqui não conta quanto tempo você passou na "
    "estrada, só quantas vezes saiu de pé diante de outro aventureiro."
)
# Classe/Raça → (título no plural, descrição), 2ª revisão §7.2.
CLASS_BOARDS = {
    "sentinela": (
        "Classificação dos Sentinelas",
        "Os Sentinelas que mais longe chegaram na estrada. Ficaram de pé quando tudo à volta "
        "caiu, e cada nível foi pago com o escudo erguido.",
    ),
    "errante": (
        "Classificação dos Errantes",
        "Os Errantes que mais longe chegaram na estrada. Ninguém sabe ao certo de onde "
        "vieram, mas todos sabem até onde chegaram.",
    ),
    "vigia": (
        "Classificação dos Vigias",
        "Os Vigias que mais longe chegaram na estrada. Viram o perigo antes de todos e "
        "acertaram antes que ele chegasse perto.",
    ),
    "tecelao": (
        "Classificação dos Tecelões",
        "Os Tecelões que mais longe chegaram na estrada. Puxaram os fios certos nas horas "
        "certas e ainda estão de pé para contar.",
    ),
    "oraculo": (
        "Classificação dos Oráculos",
        "Os Oráculos que mais longe chegaram na estrada. Leram os sinais antes dos outros e "
        "seguiram por onde poucos enxergavam caminho.",
    ),
    "luminar": (
        "Classificação dos Luminares",
        "Os Luminares que mais longe chegaram na estrada. Levaram a luz mais longe do que "
        "qualquer outro, mesmo quando a escuridão apertava.",
    ),
}
RACE_BOARDS = {
    "remanescente": (
        "Classificação dos Remanescentes",
        "Os Remanescentes que mais longe chegaram na estrada. O povo que sobreviveu a tudo "
        "continua provando que ainda não acabou.",
    ),
    "velado": (
        "Classificação dos Velados",
        "Os Velados que mais longe chegaram na estrada. Carregam o Véu no sangue e o levaram "
        "mais fundo que qualquer outro povo.",
    ),
    "cinereo": (
        "Classificação dos Cinéreos",
        "Os Cinéreos que mais longe chegaram na estrada. Nasceram das cinzas e não têm medo "
        "de voltar a elas.",
    ),
    "hemario": (
        "Classificação dos Hemários",
        "Os Hemários que mais longe chegaram na estrada. A fome que os move não diminuiu com "
        "os níveis: só ficou mais paciente.",
    ),
    "alvorano": (
        "Classificação dos Alvoranos",
        "Os Alvoranos que mais longe chegaram na estrada. Trazem consigo o primeiro clarão do "
        "dia, e ninguém ainda conseguiu apagá-lo.",
    ),
}
EMPTY = "🚫 Nenhum aventureiro classificado ainda."


def _screen(text: str, rows) -> Screen:
    return Screen(text, IMAGE, keyboard(*rows), "HTML")


def render_ranking_root() -> Screen:
    """Tela inicial: só as listas que já têm dados no jogo (regra par/ímpar)."""
    buttons = [
        button("📈 Nível", "rk:lv"),
        button("🛡️ Classe", "rk:c"),
        button(f"{RACE_EMOJI} Raça", "rk:r"),
        button("🔥 Elo", "rk:e"),
        button("🗝️ Masmorras", "rk:m"),
        button("🐉 Flagelos", "rk:f"),
        button("⚔️ Abates", "rk:a"),
        button("🏰 Guildas", "rk:g"),
    ]
    # Molde 25: a tela da Classificação só tem 🏠 Menu Principal, sem Retornar.
    return _screen(
        blocks(f"<b>{escape(ROOT_TITLE)}</b>", narrative(ROOT_TEXT)),
        [*options(buttons), home()],
    )


def render_class_picker() -> Screen:
    buttons = [
        button(f"{CLASS_EMOJI[key]} {CLASS_LABEL[key]}", f"rk:c:{key}") for key in CLASSES
    ]
    return _screen(
        blocks("🛡️ <b>Classificação por Classe</b>", narrative(ROOT_TEXT)),
        [*pairs(buttons), *back_home("rk:root")],
    )


def render_race_picker() -> Screen:
    buttons = [
        button(f"{_race_emoji(key)} {RACE_LABEL[key]}", f"rk:r:{key}") for key in RACES
    ]
    return _screen(
        blocks(f"<b>{RACE_EMOJI} Classificação por Raça</b>", narrative(ROOT_TEXT)),
        [*options(buttons), *back_home("rk:root")],
    )


def _roman(value: int) -> str:
    return _ROMAN[value] if 0 <= value < len(_ROMAN) else str(value)


def render_empty_category(key: str) -> Screen:
    emoji, label = EMPTY_CATEGORIES[key]
    return _screen(
        blocks(f"<b>{emoji} Classificação de {label}</b>", narrative(EMPTY_CATEGORY_TEXT)),
        [*back_home("rk:root")],
    )


def _page_line(page: int, pages: int) -> str | None:
    return field("📄", "Página", f"{page + 1}/{pages}") if pages > 1 else None


def _name_line(position: int, emoji: str, name: str, tag: str | None) -> str:
    shown = f"[{tag}] {name}" if tag else name
    return f"<b>#{position} · {emoji} {escape(shown)}</b>"


def render_level_board(
    view: LevelBoardView, *, character_class: str | None = None, race: str | None = None
) -> Screen:
    """Nível geral, de uma Classe ou de uma Raça: um bloco por aventureiro."""
    if character_class is not None:
        title, text = CLASS_BOARDS[character_class]
        heading = f"{CLASS_EMOJI[character_class]} {title}"
        callback, parent = f"rk:c:{character_class}", "rk:c"
    elif race is not None:
        title, text = RACE_BOARDS[race]
        heading = f"{_race_emoji(race)} {title}"
        callback, parent = f"rk:r:{race}", "rk:r"
    else:
        heading, text, callback, parent = LEVEL_TITLE, LEVEL_TEXT, "rk:lv", "rk:root"
    listing = [
        "\n".join(
            (
                _name_line(
                    row.position,
                    CLASS_EMOJI.get(row.character_class, "👤"),
                    row.name,
                    row.guild_tag,
                ),
                # Molde 24: a linha do Legado só aparece para quem já tem Legado.
                *([f"⭐ {mono(f'Legado {_roman(row.legacy_level)}')}"] if row.legacy_level else []),
                f"📈 {mono(f'Nv. {row.level}')}",
                f"✨ {mono(f'{number(row.total_xp)} XP')}",
            )
        )
        for row in view.rows
    ]
    page_info = _page_line(view.page, view.pages)
    position_info = (
        field("📍", "Sua Posição", f"#{view.own_position}") if view.own_position else None
    )
    nav = page_nav(view.page, view.pages, lambda page: f"{callback}:{page}")
    return _screen(
        blocks(
            f"<b>{escape(heading)}</b>",
            narrative(text),
            page_info,
            position_info,
            "\n\n".join(listing) if listing else EMPTY,
        ),
        [nav, *back_home(parent)],
    )


def render_elo_board(view: RankingView) -> Screen:
    """Elo: os dados da Classificação da Vigília, no molde das outras listas."""
    from asterion.bot.pvp_ui import elo_emoji

    listing = [
        "\n".join(
            (
                _name_line(
                    row.position,
                    CLASS_EMOJI.get(row.character_class, "👤"),
                    row.name,
                    row.guild_tag,
                ),
                f"{elo_emoji(row.elo) or '🔥'} {mono(row.elo)}",
                f"⭐ {mono(f'{number(row.renome)} Renome')}",
            )
        )
        for row in view.highlights
    ]
    info = "\n".join(
        line
        for line in (
            _page_line(view.page, view.pages),
            field("📍", "Sua Posição", f"#{view.own.position}") if view.own else None,
        )
        if line
    )
    nav = page_nav(view.page, view.pages, lambda page: f"rk:e:{page}")
    return _screen(
        blocks(
            f"<b>{escape(ELO_TITLE)}</b>",
            narrative(ELO_TEXT),
            info,
            "\n\n".join(listing) if listing else EMPTY,
        ),
        [nav, *back_home("rk:root")],
    )
