"""Telas de Cosméticos (especificação consolidada 2026-11-26, Parte IV §2–§5).

Aparência, Títulos e Molduras. Cada item abre primeiro a tela de detalhes, com
``✨ Raridade`` e ``🌐 Origem`` quando a Fonte os define, e a ação ``✅ Usar``.
O personagem começa sem Moldura: não existe Moldura Padrão.
"""

from html import escape

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.cosmetic_catalog import (
    COSMETIC_TYPES,
    COSMETIC_USE_BUTTONS,
    COSMETICS_BY_ID,
    INITIAL_APPEARANCE,
    INITIAL_TITLE,
    RARITY_EMOJI,
    InitialCosmetic,
)
from asterion.application.cosmetics import CosmeticCategoryView, CosmeticsView
from asterion.application.knowledge_catalog import ACHIEVEMENT_BY_ID
from asterion.bot.creation_ui import Screen
from asterion.bot.ui_format import (
    INITIAL_APPEARANCE_EMOJI,
    INITIAL_TITLE_EMOJI,
    back_home,
    page_bounds,
    page_nav,
)

TYPE_CODES = {kind: str(index) for index, kind in enumerate(COSMETIC_TYPES)}
TYPE_BY_CODE = {value: key for key, value in TYPE_CODES.items()}
# Aparência inicial e Título inicial: valem quando nada está selecionado.
DEFAULT_CODE = "x"
INITIAL_TITLE_CODE = "t"
DEFAULT_CODES = {DEFAULT_CODE: "appearance", INITIAL_TITLE_CODE: "title"}
ITEMS_PER_PAGE = 8

ROOT_TITLE = "🎨 Cosméticos"
ROOT_INTRO = (
    "Antes que alguém conheça seu nome, verá suas vestes. Antes de ouvir sua história, ouvirá "
    "o que dizem sobre você. Escolha como Asterion reconhecerá sua presença na estrada: o traje "
    "que veste, o título que carrega e a moldura que dará forma ao seu retrato."
)
CATEGORY_EMOJI = {"appearance": "👘", "title": "🎖️", "frame": "🖼️"}
# (título, texto da tela)
CATEGORY_HEADERS = {
    "appearance": (
        "👘 Aparências",
        "O que você veste carrega marcas da estrada e revela, antes mesmo das palavras, por "
        "onde você já passou. Escolha o traje que irá acompanhar seu personagem pelos caminhos "
        "de Asterion — e que contará ao mundo um pouco da história que você ainda vai escrever.",
    ),
    "title": (
        "🎖️ Títulos",
        "Alguns nomes são recebidos ao nascer. Outros precisam ser conquistados na estrada. "
        "Escolha o título que acompanhará seu nome por Asterion — a marca da sua jornada que "
        "será lembrada antes mesmo de sua história ser contada.",
    ),
    "frame": (
        "🖼️ Molduras",
        "Uma moldura acompanha seu perfil e dá forma à maneira como outros aventureiros "
        "enxergam sua jornada. As molduras conquistadas permanecem disponíveis para serem "
        "usadas quando desejar.",
    ),
}
# Estados (MD §13): Aparência no feminino, Título e Moldura no masculino.
STATUS_LABELS = {
    "appearance": ("Equipada", "Desbloqueada"),
    "title": ("Equipado", "Desbloqueado"),
    "frame": ("Equipado", "Desbloqueado"),
}
FRAMES_EMPTY = (
    "Seu retrato ainda não carrega nenhuma Moldura. Elas não se compram com pressa: "
    "cada uma é a lembrança de um feito que a estrada reconheceu como seu."
)
COSMETIC_INDEX = {}
COSMETIC_BY_INDEX = {}


def _initialize_catalog():
    from asterion.application.cosmetic_catalog import COSMETICS

    global COSMETIC_INDEX, COSMETIC_BY_INDEX
    COSMETIC_INDEX = {item.cosmetic_id: index for index, item in enumerate(COSMETICS)}
    COSMETIC_BY_INDEX = {index: item.cosmetic_id for index, item in enumerate(COSMETICS)}


_initialize_catalog()


def _button(label: str, callback: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(text=label, callback_data=callback)


def _screen(*parts: str | None, rows, frame_preview: str | None = None) -> Screen:
    return Screen(
        "\n\n".join(part for part in parts if part),
        "character",
        InlineKeyboardMarkup(inline_keyboard=[row for row in rows if row]),
        parse_mode="HTML",
        frame_preview=frame_preview,
    )


def _bold(text: str) -> str:
    return f"<b>{escape(text)}</b>"


def _italic(text: str) -> str:
    return f"<i>{escape(text)}</i>"


def _origin(cosmetic_id: str) -> str | None:
    """Origem curta mostrada ao jogador; ``None`` quando a Fonte não define nenhuma."""
    definition = COSMETICS_BY_ID[cosmetic_id]
    if definition.origin_label:
        return definition.origin_label
    achievement = ACHIEVEMENT_BY_ID.get(definition.achievement_id)
    return achievement.name if achievement else None


def _category(view: CosmeticsView, kind: str) -> CosmeticCategoryView:
    return next(item for item in view.categories if item.cosmetic_type == kind)


def _owned(category: CosmeticCategoryView) -> list:
    """Itens adquiridos na ordem do catálogo, o selecionado incluído."""
    items = [*category.items, *([category.selected] if category.selected else [])]
    return sorted(items, key=lambda item: COSMETIC_INDEX[item.cosmetic_id])


def _initial_title(view: CosmeticsView) -> str:
    return view.initial_title or INITIAL_TITLE.name


def _entries(view: CosmeticsView, kind: str) -> list[tuple[str, str, str, str | None, bool]]:
    """(emoji, nome, código do detalhe, raridade, equipado) de cada item da categoria."""
    selected = _category(view, kind).selected
    entries = []
    if kind == "appearance":
        entries.append(
            (
                INITIAL_APPEARANCE_EMOJI,
                INITIAL_APPEARANCE.name,
                DEFAULT_CODE,
                INITIAL_APPEARANCE.rarity,
                selected is None,
            )
        )
    elif kind == "title":
        name = _initial_title(view)
        rarity = INITIAL_TITLE.rarity if name == INITIAL_TITLE.name else None
        entries.append(
            (
                INITIAL_TITLE_EMOJI if name == INITIAL_TITLE.name else CATEGORY_EMOJI["title"],
                name,
                INITIAL_TITLE_CODE,
                rarity,
                selected is None,
            )
        )
    for item in _owned(_category(view, kind)):
        definition = COSMETICS_BY_ID[item.cosmetic_id]
        entries.append(
            (
                definition.emoji or CATEGORY_EMOJI[kind],
                item.name,
                str(COSMETIC_INDEX[item.cosmetic_id]),
                definition.rarity,
                selected is not None and selected.cosmetic_id == item.cosmetic_id,
            )
        )
    return entries


def _current_line(view: CosmeticsView, kind: str, label: str) -> str:
    """v1.76: rótulo em negrito, linha em branco, emoji + nome em monoespaçado e a raridade."""
    current = next((entry for entry in _entries(view, kind) if entry[4]), None)
    head = f"{CATEGORY_EMOJI[kind]} {_bold(label + ':')}"
    if current is None:
        return f"{head}\n🚫 {_bold('Nenhuma')}"
    emoji, name, _, rarity, _ = current
    lines = [head, f"{emoji} <code>{escape(name)}</code>"]
    if rarity in RARITY_EMOJI:
        lines.append(f"{RARITY_EMOJI[rarity]} <b>Raridade</b> · <code>{escape(rarity)}</code>")
    return "\n".join(lines)


def render_cosmetics_root(view: CosmeticsView) -> Screen:
    status = "\n\n".join(
        (
            _current_line(view, "appearance", "Aparência"),
            _current_line(view, "title", "Título"),
            _current_line(view, "frame", "Moldura"),
        )
    )
    return _screen(
        _bold(ROOT_TITLE),
        _italic(ROOT_INTRO),
        status,
        rows=[
            [_button("👘 Aparências", "cos:c:0")],
            [_button("🎖️ Títulos", "cos:c:1")],
            [_button("🖼️ Molduras", "cos:c:2")],
            *back_home("character:root"),
        ],
    )


def render_cosmetic_category(
    category: CosmeticCategoryView, view: CosmeticsView | None = None, page: int = 0
) -> Screen:
    kind = category.cosmetic_type
    if view is None:
        view = CosmeticsView("", (category,))
    title, intro = CATEGORY_HEADERS[kind]
    entries = _entries(view, kind)
    page, pages, start = page_bounds(len(entries), page, ITEMS_PER_PAGE)
    shown = entries[start : start + ITEMS_PER_PAGE]
    # v1.76: molde da lista. Linha 1: emoji + nome em negrito (✅ colado quando equipado).
    # Linha 2: emoji da raridade, "Raridade" em negrito e a palavra da raridade em código.
    lines = [
        "\n".join(
            part
            for part in (
                f"{emoji} <code>{escape(name)}</code>{' (✅)' if equipped else ''}",
                (
                    f"{RARITY_EMOJI[rarity]} <b>Raridade</b> · <code>{escape(rarity)}</code>"
                    if rarity in RARITY_EMOJI
                    else None
                ),
            )
            if part
        )
        for emoji, name, _, rarity, equipped in shown
    ]
    # Sem Moldura conquistada: só o estado vazio, sem botão de seleção.
    listing = "\n\n".join(lines) if lines else (_italic(FRAMES_EMPTY) if kind == "frame" else None)
    buttons = [[_button(f"{entry[0]} {entry[1]}", f"cos:d:{entry[2]}")] for entry in shown]
    code = TYPE_CODES[kind]
    return _screen(
        _bold(title),
        _italic(intro),
        f"📄 <b>Página</b> · <code>{page + 1}/{pages}</code>" if pages > 1 else None,
        listing,
        rows=[
            *buttons,
            page_nav(page, pages, lambda target: f"cos:c:{code}:{target}"),
            *back_home("cos:r"),
        ],
    )


def _page_of(view: CosmeticsView, kind: str, code: str) -> int:
    codes = [entry[2] for entry in _entries(view, kind)]
    return codes.index(code) // ITEMS_PER_PAGE if code in codes else 0


def _detail(
    view: CosmeticsView,
    kind: str,
    code: str,
    name: str,
    *,
    emoji: str,
    description: str | None,
    rarity: str | None,
    origin: str | None,
    use_callback: str,
    frame_preview: str | None = None,
) -> Screen:
    equipped = next((entry[4] for entry in _entries(view, kind) if entry[2] == code), False)
    equipped_label, owned_label = STATUS_LABELS[kind]
    fields = []
    if rarity in RARITY_EMOJI:
        fields.append(
            f"{RARITY_EMOJI[rarity]} <b>Raridade</b> · <code>{escape(rarity)}</code>"
        )
    if origin:
        fields.append(f"🌐 <b>Origem</b> · <code>{escape(origin)}</code>")
    off_label = owned_label.replace("Desbloquead", "Desequipad")
    fields.append(
        f"✅ <b>Status</b> · <code>{equipped_label}</code>"
        if equipped
        else f"🚫 <b>Status</b> · <code>{off_label}</code>"
    )
    page = _page_of(view, kind, code)
    back = f"cos:c:{TYPE_CODES[kind]}" + (f":{page}" if page else "")
    rows = [] if equipped else [[_button(COSMETIC_USE_BUTTONS[kind], use_callback)]]
    rows.extend(back_home(back))
    return _screen(
        f"{emoji} <code>{escape(name)}</code>",
        _italic(description) if description else None,
        "\n".join(fields),
        rows=rows,
        frame_preview=frame_preview,
    )


def _initial_detail(view: CosmeticsView, code: str) -> Screen:
    kind = DEFAULT_CODES[code]
    initial: InitialCosmetic = INITIAL_APPEARANCE if kind == "appearance" else INITIAL_TITLE
    name = initial.name if kind == "appearance" else _initial_title(view)
    known = name == initial.name
    selected = _category(view, kind).selected
    return _detail(
        view,
        kind,
        code,
        name,
        emoji=(
            INITIAL_APPEARANCE_EMOJI
            if kind == "appearance"
            else INITIAL_TITLE_EMOJI if known else CATEGORY_EMOJI[kind]
        ),
        description=initial.description if known else None,
        rarity=initial.rarity if known else None,
        origin=initial.origin if known else None,
        use_callback=f"cos:u:{code}:{_selected_token(selected.cosmetic_id if selected else None)}",
    )


def render_cosmetic_default_appearance(view: CosmeticsView) -> Screen:
    return _initial_detail(view, DEFAULT_CODE)


def render_cosmetic_initial(view: CosmeticsView, code: str) -> Screen:
    return _initial_detail(view, code)


# Detalhes já aprovados: Sobrevivente de Nareth abre com o próprio emoji; os demais, com o
# emoji do tipo (ex.: 🎖️ Andarilho de Nareth, 🖼️ Eixo Fraturado).
DETAIL_OWN_EMOJI = {"cosmetic.appearance.nareth.sobrevivente_de_nareth"}


def _detail_emoji(definition) -> str:
    # Molde C1 §9: o detalhe abre com o emoji próprio do cosmético, o mesmo da lista.
    return definition.emoji or CATEGORY_EMOJI[definition.cosmetic_type]


def render_cosmetic_detail(view: CosmeticsView, item_index: int) -> Screen:
    from asterion.application.cosmetic_catalog import COSMETICS

    if not 0 <= item_index < len(COSMETICS):
        return render_cosmetics_root(view)
    definition = COSMETICS[item_index]
    kind = definition.cosmetic_type
    category = _category(view, kind)
    if definition.cosmetic_id not in {item.cosmetic_id for item in _owned(category)}:
        return render_cosmetic_category(category, view)
    selected_id = category.selected.cosmetic_id if category.selected else None
    return _detail(
        view,
        kind,
        str(item_index),
        definition.name,
        emoji=_detail_emoji(definition),
        description=definition.description,
        rarity=definition.rarity,
        origin=_origin(definition.cosmetic_id),
        use_callback=f"cos:u:{item_index}:{_selected_token(selected_id)}",
        # Molduras: o retrato do jogador aparece com a moldura desta tela, para ver antes de usar.
        frame_preview=definition.cosmetic_id if kind == "frame" else None,
    )


def _selected_token(cosmetic_id: str | None) -> str:
    return "0" if cosmetic_id is None else str(COSMETIC_INDEX[cosmetic_id] + 1)
