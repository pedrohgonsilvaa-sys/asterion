"""Telas de Doutrinas (especificação consolidada 2026-11-26, Parte II).

Doutrinas são builds salvas: Equipamentos, Artes Ativas e Talentos. Caminho não faz
parte da interface nesta versão (§10) e o termo "Slot" não aparece (§4). Tudo o que
é exibido vem dos dados salvos da Doutrina; nada aqui é exemplo fixo.
"""

from html import escape

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.doctrines import DoctrineCollectionView, DoctrineView
from asterion.bot.character_progression_ui import (
    ART_SLOT_NAMES,
    _art_emoji,
    _talent_description_html,
    art_detail_parts,
    talent_emoji,
)
from asterion.bot.character_surfaces_ui import CLASS_NAMES, PATH_LABELS
from asterion.bot.creation_ui import Screen
from asterion.bot.item_lines import rarity_emoji, stat_lines, stat_parts
from asterion.bot.ui_format import (
    KEYCAPS,
    back_home,
    blocks,
    column,
    first_word,
    mono,
    narrative,
    page_bounds,
    page_nav,
    pairs,
)
from asterion.bot.ui_format import (
    title as bold,
)
from asterion.domain.arts import ACTIVE_ART_IDS_BY_CLASS, active_art_definition
from asterion.domain.class_trials import class_player_actions
from asterion.domain.equipment import assignment_for_item_slot
from asterion.domain.talent_texts import TALENT_EMOJI, TALENT_TEXTS
from asterion.domain.talents import (
    IMPLEMENTED_TALENT_LEVELS,
    TALENT_DEFINITIONS,
    TALENTS_BY_CLASS,
    talent_points_at_level,
)

REASON_LABELS = {
    "wrong_path": "Configuração incompatível",
    "trial_required": "Requer Provação concluída",
    "invalid_equipment": "Equipamentos incompatíveis",
    "item_unavailable": "Item indisponível",
    "invalid_art": "Arte incompatível",
    "weapon_requirement": "Arma incompatível com uma Arte da Doutrina",
    "duplicate_art": "Arte repetida",
    "talent_points": "Pontos de Talento insuficientes",
    "invalid_talents": "Talentos incompatíveis",
    "foreground": "Configuração bloqueada durante atividade",
    "safe_location_required": "Requer o refúgio da Região",
    "insufficient_crowns": "Coroas insuficientes",
    "path_cannot_be_cleared": "Configuração incompatível",
    "weapon_unmapped": "Arma sem identidade registrada",
    "weapon_not_trained": "Requer Proficiência de uma arma",
    "weapon_class_forbidden": "Arma não permitida para a Classe",
}

ROOT_TITLE = "🗂️ Doutrinas"
ROOT_TEXT = (
    "Ninguém enfrenta uma cripta como enfrenta a arena. Uma Doutrina guarda um jeito de "
    "lutar, com as armas, as Artes e os Talentos certos, pronta para quando a estrada pedir."
)
DETAIL_TEXT = (
    "Uma forma de lutar moldada para quando a estrada exigir. Ative-a para vestir toda a "
    "configuração de uma só vez ou ajuste cada peça ao seu gosto antes de entrar em combate."
)
ACTIVE_MARK, INACTIVE_MARK = "✅", "🚫"
# Detalhe e edição em 3 páginas: 1 Equipamentos, 2 Artes, 3 Talentos (molde C1 §7).
DETAIL_PAGES = {"d": 1, "dq": 2, "d3": 3}
EDITOR_PAGES = {"ed": 1, "e2": 2, "e3": 3}
DOCTRINE_PAGES = 3
MIN_TALENT_LINES = 3
EDIT_TITLE = "✏️ Editar Doutrina"
EDIT_TEXT = "Mude o que precisar. O que você escolher aqui fica guardado nesta Doutrina."
EQUIPMENT_TEXT = (
    "Monte aqui a armadura e as armas desta Doutrina, peça por peça. Toque numa posição para "
    "ver as peças da sua bolsa que cabem nela e que o seu Nível já alcança. Ao escolher, a peça "
    "fica guardada nesta Doutrina."
)
ARTS_TITLE = "🧿 Artes da Doutrina"
TALENTS_EMPTY_TEXT = (
    "Nenhum talento foi adquirido nesta Doutrina ainda. Conforme você avança pela estrada, "
    "poderá adquirir talentos para ela."
)
ARTS_TEXT = (
    "Só aparecem as Artes que você já desbloqueou. Escolha quais vão compor esta build: "
    "primeiro as da sua Classe, depois as do Caminho, se a Doutrina tiver um."
)
TALENTS_TITLE = "🌿 Talentos da Doutrina"
TALENTS_TEXT = (
    "Cada luta deixa uma marca no corpo: um reflexo mais rápido, uma pele mais resistente, um "
    "instinto que aprende a reconhecer o perigo antes que ele chegue. Talentos são essas marcas "
    "transformadas em habilidade — escolhas moldadas pela estrada que, uma vez adquiridas, "
    "deixam de ser apenas vantagens e passam a fazer parte de quem você é."
)
TALENTS_PER_PAGE = 6
TALENT_LOCKED, TALENT_AVAILABLE, TALENT_ACQUIRED = "🔒", "✨", "✅"
EQUIPMENT_SLOTS = (
    ("Principal", "✋"),
    ("Secundária", "🤚"),
    ("Cabeça", "🪖"),
    ("Torso", "🥋"),
    ("Mãos", "🧤"),
    ("Pés", "🥾"),
    ("Acessório", "💍"),
    ("Artefato", "🔮"),
)
EQUIPMENT_SLOT_LABELS = tuple(label for label, _ in EQUIPMENT_SLOTS)
ART_CHOICES_PER_PAGE = 4
EMPTY = "Vazio"


def b36(value: int) -> str:
    chars = "0123456789abcdefghijklmnopqrstuvwxyz"
    if value == 0:
        return "0"
    result = ""
    while value:
        value, digit = divmod(value, 36)
        result = chars[digit] + result
    return result


def _btn(text: str, callback: str) -> InlineKeyboardButton:
    if len(callback.encode("utf-8")) > 64:
        raise ValueError("Telegram callback exceeds 64 bytes")
    return InlineKeyboardButton(text=text, callback_data=callback)


def _markup(*rows) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[row for row in rows if row])


def _screen(*parts: str | None, rows) -> Screen:
    return Screen(blocks(*parts), "character", _markup(*rows), parse_mode="HTML")


def _keys(view: DoctrineCollectionView, doctrine: DoctrineView) -> str:
    """``<id>:<revisão>:<versão da configuração>`` usado pelos callbacks de edição."""
    return f"{doctrine.doctrine_id.hex}:{b36(doctrine.revision)}:{b36(view.configuration_version)}"


def art_name(view: DoctrineCollectionView, art_id: str) -> str:
    definition = active_art_definition(art_id)
    selected_path = definition.path_id if definition is not None else view.selected_path
    try:
        action = class_player_actions(view.character_class, (art_id,), selected_path).get(art_id)
    except ValueError:
        action = None
    if action is not None:
        return action.name
    return art_id.rsplit(".", 1)[-1].replace("_", " ").title()


def in_use_doctrine(view: DoctrineCollectionView) -> DoctrineView | None:
    """A Doutrina Ativada: a registrada no banco (no máximo uma por personagem)."""
    return next((item for item in view.doctrines if item.is_active), None)


def render_doctrine_root(view: DoctrineCollectionView) -> Screen:
    lines = []
    rows = []
    for item in view.doctrines:
        mark = ACTIVE_MARK if item.is_active else INACTIVE_MARK
        lines.append(f"{mark} {mono(item.name)}")
        rows.append(
            [_btn(f"{mark} {item.name}", f"doc:d:{item.doctrine_id.hex}:{b36(item.revision)}")]
        )
    return _screen(
        bold(ROOT_TITLE),
        narrative(ROOT_TEXT),
        f"📜 {bold('Lista de Doutrinas:')}\n\n" + "\n".join(lines) if lines else None,
        rows=[*rows, *back_home("character:root")],
    )


def _equipment_lines(doctrine: DoctrineView) -> str:
    """Mesmo molde da tela de Equipamentos: peça com raridade e atributos, ou ``Vazio``."""
    saved = doctrine.configuration["equipment"]
    details = {line.slot: line for line in doctrine.equipment_lines}
    blocks_ = []
    for label, emoji in EQUIPMENT_SLOTS:
        head = f"{emoji} {bold(label + ':')}"
        if label not in saved:
            blocks_.append(f"{head}\n🚫 {EMPTY}")
            continue
        line = details.get(label)
        if line is None or not line.name:
            blocks_.append(f"{head}\n⚠️ Indisponível")
            continue
        text = [head, f"{rarity_emoji(line.rarity)} {escape(line.name)}"]
        parts = (
            [
                f"{icon} {mono(f'{value} {name}')}"
                for icon, name, value in stat_parts(line.contribution, attack_icon="🗡️")
            ]
            if line.contribution is not None
            else []
        )
        text.extend(" · ".join(parts[index : index + 2]) for index in range(0, len(parts), 2))
        blocks_.append("\n".join(text))
    return "\n\n".join(blocks_)


def art_label(view: DoctrineCollectionView, art_id: str) -> str:
    """``🗡️ Golpe de Guarda``: emoji próprio da Arte e o nome."""
    definition = active_art_definition(art_id)
    selected_path = definition.path_id if definition is not None else view.selected_path
    try:
        action = class_player_actions(view.character_class, (art_id,), selected_path).get(art_id)
    except ValueError:
        action = None
    emoji = _art_emoji(action) if action is not None else "⚔️"
    return f"{emoji} {escape(art_name(view, art_id))}"


def _art_slot_line(label: str) -> str:
    """``🗡️ Golpe``: o emoji fica fora do monoespaçado, só o nome fica nele."""
    emoji, _, name = label.partition(" ")
    return f"{emoji} <code>{name}</code>"


def _art_lines(view: DoctrineCollectionView, doctrine: DoctrineView) -> str:
    arts = doctrine.configuration["arts"]
    # v1.69: Artes Equipadas em monoespaçado, também na Doutrina.
    return "\n".join(
        _art_slot_line(art_label(view, arts[str(slot)]))
        if str(slot) in arts
        else f"🚫 <code>{EMPTY}</code>"
        for slot in (1, 2, 3)
    )


def _talent_lines(doctrine: DoctrineView) -> str:
    """Distribuição completa salva (até 12 no Nv.60); com menos de 3, completa com Vazio."""
    talents = sorted(doctrine.configuration["talents"], key=lambda item: item["point_slot"])
    lines = []
    for item in talents:
        definition = TALENT_DEFINITIONS.get(item["talent_id"])
        if definition is None:
            lines.append("⚠️ <code>Indisponível</code>")
            continue
        # v1.69: Talentos Adquiridos em monoespaçado.
        lines.append(
            f"{TALENT_EMOJI.get(definition.talent_id, '🌿')} <code>{escape(definition.name)}</code>"
        )
    lines.extend(f"🚫 <code>{EMPTY}</code>" for _ in range(max(0, MIN_TALENT_LINES - len(lines))))
    return "\n".join(lines)


def _doctrine_page(
    view: DoctrineCollectionView, doctrine: DoctrineView, page: int, *, editing: bool
) -> list[str]:
    status = (
        f"{ACTIVE_MARK} {bold('Status')} · {mono('Ativada')}"
        if doctrine.is_active
        else f"{INACTIVE_MARK} {bold('Status')} · {mono('Inativa')}"
    )
    # Molde: Página primeiro, uma linha em branco, depois o Status (só fora da edição).
    header = [f"📄 {bold('Página')} · {mono(f'{page}/{DOCTRINE_PAGES}')}"]
    if not editing:
        header.append(status)
    if page == 1:
        body = [f"🛡️ {bold('Equipamentos:')}\n\n{_equipment_lines(doctrine)}"]
    elif page == 2:
        body = [f"📜 {bold('Artes Equipadas:')}\n\n{_art_lines(view, doctrine)}"]
    else:
        body = [f"📜 {bold('Talentos Adquiridos:')}\n\n{_talent_lines(doctrine)}"]
    return ["\n\n".join(header), *body]


def _page_nav(page: int, prefix: dict[str, int], suffix: str) -> list[InlineKeyboardButton]:
    """``◀️ Anterior`` e ``▶️ Próxima`` entre as 3 páginas da Doutrina."""
    actions = {number: action for action, number in prefix.items()}
    row = []
    if page > 1:
        row.append(_btn("◀️ Anterior", f"doc:{actions[page - 1]}:{suffix}"))
    if page < DOCTRINE_PAGES:
        row.append(_btn("▶️ Próxima", f"doc:{actions[page + 1]}:{suffix}"))
    return row


def render_doctrine_detail(
    view: DoctrineCollectionView, doctrine: DoctrineView, page: int = 1
) -> Screen:
    """Doutrina em 3 páginas: Equipamentos, Artes e Talentos."""
    keys = _keys(view, doctrine)
    identity = f"{doctrine.doctrine_id.hex}:{b36(doctrine.revision)}"
    page = min(max(page, 1), DOCTRINE_PAGES)
    edit = _btn("✏️ Editar", f"doc:ed:{keys}")
    if doctrine.is_active:
        activate = [_btn("🚫 Desativar", f"doc:ud:{keys}")]
    else:
        activate = [_btn("✅ Ativar", f"doc:u:{keys}")]
    return _screen(
        f"🗂️ {bold(doctrine.name)}",
        narrative(DETAIL_TEXT),
        *_doctrine_page(view, doctrine, page, editing=False),
        rows=[[*activate, edit], _page_nav(page, DETAIL_PAGES, identity), *back_home("doc:r")],
    )


def _editor_section_rows(page: int, keys: str) -> list[list[InlineKeyboardButton]]:
    """Só o botão da página atual: 1 Equipamentos, 2 Artes, 3 Talentos."""
    sections = {
        1: _btn("🛡️ Equipamentos", f"doc:es:{keys}"),
        2: _btn("🧿 Artes", f"doc:as:{keys}"),
        3: _btn("🌳 Talentos", f"doc:ts:{keys}:0"),
    }
    return [[sections[page]]]


def render_editor(view: DoctrineCollectionView, doctrine: DoctrineView, page: int = 1) -> Screen:
    keys = _keys(view, doctrine)
    page = min(max(page, 1), DOCTRINE_PAGES)
    return _screen(
        f"✏️ {bold(f'Editar {doctrine.name}')}",
        narrative(EDIT_TEXT),
        *_doctrine_page(view, doctrine, page, editing=True),
        rows=[
            *_editor_section_rows(page, keys),
            _page_nav(page, EDITOR_PAGES, keys),
            *back_home(f"doc:d:{doctrine.doctrine_id.hex}:{b36(doctrine.revision)}"),
        ],
    )


EQUIPMENT_SLOTS_PER_PAGE = 4
CHOICES_PER_PAGE = 6
ART_PAGE_SIZE = 6


def _page_line(page: int, pages: int) -> str | None:
    return f"📄 {bold('Página')} · {mono(f'{page + 1}/{pages}')}" if pages > 1 else None


def _item_block(rarity, name: str, contribution, full=None) -> str:
    """Mesmo molde do menu Equipamentos: raridade e nome, depois os atributos em pares."""
    text = [f"{rarity_emoji(rarity)} {bold(name)}"]
    # Mesmo molde único do menu Equipamentos: primários lado a lado, subatributos sozinhos.
    text.extend(stat_lines(contribution, attack_icon="🗡️", full=full))
    return "\n".join(text)


def _choice_block(item, label: str) -> str:
    off = item[7] if label == "Secundária" and len(item) > 7 else None
    if off is None or off == item[5]:
        return _item_block(item[4], item[1], item[5])
    return _item_block(item[4], item[1], off, item[5])


def _slot_block(doctrine: DoctrineView, label: str, emoji: str) -> str:
    head = f"{emoji} {bold(label + ':')}"
    if label not in doctrine.configuration["equipment"]:
        return f"{head}\n🚫 {EMPTY}"
    line = next((item for item in doctrine.equipment_lines if item.slot == label), None)
    if line is None or not line.name:
        return f"{head}\n⚠️ Indisponível"
    block = _item_block(line.rarity, line.name, line.contribution, line.full_contribution)
    return f"{head}\n{block}"


def render_equipment_slots(
    view: DoctrineCollectionView, doctrine: DoctrineView, page: int = 0
) -> Screen:
    keys = _keys(view, doctrine)
    pages = -(-len(EQUIPMENT_SLOTS) // EQUIPMENT_SLOTS_PER_PAGE)
    page = min(max(page, 0), pages - 1)
    start = page * EQUIPMENT_SLOTS_PER_PAGE
    shown = list(enumerate(EQUIPMENT_SLOTS))[start : start + EQUIPMENT_SLOTS_PER_PAGE]
    buttons = [
        _btn(f"{emoji} {label}", f"doc:eq:{keys}:{index}") for index, (label, emoji) in shown
    ]
    return _screen(
        "🛡️ " + bold("Equipamentos"),
        narrative(EQUIPMENT_TEXT),
        _page_line(page, pages),
        "\n\n".join(_slot_block(doctrine, label, emoji) for _, (label, emoji) in shown),
        rows=[
            *pairs(buttons),
            page_nav(page, pages, lambda target: f"doc:es:{keys}:{b36(target)}"),
            *back_home(f"doc:ed:{keys}"),
        ],
    )


def principal_is_two_handed(doctrine: DoctrineView, owned) -> bool:
    """Arma Principal de duas mãos na Doutrina: bloqueia a Secundária, como no menu Equipamentos."""
    item_id = doctrine.configuration["equipment"].get("Principal")
    if item_id is None:
        return False
    for item in owned:
        if str(item[0]) == str(item_id):
            assignment = assignment_for_item_slot(item[2])
            return bool(assignment and assignment.two_handed)
    return False


def equipment_candidates(
    candidates,
    slot_index: int,
    level: int | None = None,
    blocked: bool = False,
    in_use: frozenset[str] = frozenset(),
) -> list[tuple]:
    """Equipamentos que cabem na posição, com as regras do menu Equipamentos.

    ``candidates`` são tuplas ``(id, nome, slot, nível, raridade, contribuição, posições)``. O
    item não pode passar do Nv. do personagem, a Secundária fica vazia com Arma de duas mãos e a
    mesma peça não vai nas duas mãos (``in_use``).
    """
    slot = EQUIPMENT_SLOT_LABELS[slot_index]
    if blocked and slot == "Secundária":
        return []
    result = []
    for item in candidates:
        assignment = assignment_for_item_slot(item[2])
        if not assignment or str(item[0]) in in_use:
            continue
        # Sem a lista de posições, vale só a do próprio item.
        if slot not in (item[6] if len(item) > 6 else (assignment.slot.value,)):
            continue
        if level is not None and item[3] > level:
            continue
        result.append(item)
    return result


def doctrine_equipment_choices(view, doctrine, owned, slot_index: int) -> list[tuple]:
    """A lista que a tela de escolha mostra; a rota ``ei`` usa a mesma lista para o índice."""
    slot = EQUIPMENT_SLOT_LABELS[slot_index]
    in_use = frozenset(
        str(item_id)
        for other, item_id in doctrine.configuration["equipment"].items()
        if other != slot
    )
    return equipment_candidates(
        owned, slot_index, view.level, principal_is_two_handed(doctrine, owned), in_use
    )


def render_equipment_choices(view, doctrine, slot_index: int, candidates, page: int = 0) -> Screen:
    keys = _keys(view, doctrine)
    label, emoji = EQUIPMENT_SLOTS[slot_index]
    compatible = doctrine_equipment_choices(view, doctrine, candidates, slot_index)
    pages = max(1, -(-len(compatible) // CHOICES_PER_PAGE))
    page = min(max(page, 0), pages - 1)
    start = page * CHOICES_PER_PAGE
    shown = list(enumerate(compatible))[start : start + CHOICES_PER_PAGE]
    if not compatible and label == "Secundária" and principal_is_two_handed(doctrine, candidates):
        empty = "🚫 Bloqueada: a Principal desta Doutrina é de duas mãos."
    else:
        empty = "🚫 Nenhum Equipamento disponível para esta posição."
    buttons = [
        _btn(
            f"{rarity_emoji(item[4])} {item[1]}",
            f"doc:ei:{keys}:{slot_index}:{b36(index)}",
        )
        for index, item in shown
    ]
    current = label in doctrine.configuration["equipment"]
    return _screen(
        f"{emoji} {bold(label)}",
        _page_line(page, pages),
        "\n\n".join(_choice_block(item, label) for _, item in shown) or empty,
        rows=[
            *column(*buttons),
            page_nav(page, pages, lambda target: f"doc:ep:{keys}:{slot_index}:{b36(target)}"),
            [_btn("❌ Desequipar", f"doc:ei:{keys}:{slot_index}:x")] if current else [],
            *back_home(f"doc:es:{keys}"),
        ],
    )


def doctrine_art_ids(view, doctrine) -> tuple[str, ...]:
    """Artes implementadas e liberadas pelo nível que esta Doutrina pode usar."""
    selected_path = doctrine.configuration.get("path")
    return tuple(
        art_id
        for art_id in ACTIVE_ART_IDS_BY_CLASS[view.character_class]
        if (definition := active_art_definition(art_id)) is not None
        and view.level >= definition.min_level
        and (definition.path_id is None or definition.path_id == selected_path)
    )


def _art_icon(view, art_id: str) -> str:
    definition = active_art_definition(art_id)
    selected_path = definition.path_id if definition is not None else view.selected_path
    try:
        action = class_player_actions(view.character_class, (art_id,), selected_path).get(art_id)
    except ValueError:
        action = None
    return _art_emoji(action) if action is not None else "⚔️"


def unlocked_art_pages(view, doctrine) -> list[tuple[str, str, tuple[str, ...]]]:
    """Páginas das Artes liberadas: (tipo, nome, ids). Classe primeiro, depois Caminho.

    Cada seção vira páginas de 6. Caminho só aparece se a Doutrina tiver um.
    """
    unlocked = doctrine_art_ids(view, doctrine)
    class_ids = tuple(
        art_id
        for art_id in unlocked
        if (definition := active_art_definition(art_id)) is not None and definition.path_id is None
    )
    sections = [("Classe", CLASS_NAMES.get(view.character_class, view.character_class), class_ids)]
    path = doctrine.configuration.get("path")
    if path:
        path_ids = tuple(art_id for art_id in unlocked if art_id not in class_ids)
        sections.append(("Caminho", PATH_LABELS.get(path, "Caminho"), path_ids))
    pages = []
    for kind, name, ids in sections:
        chunks = [ids[i : i + ART_PAGE_SIZE] for i in range(0, len(ids), ART_PAGE_SIZE)] or [()]
        pages.extend((kind, name, chunk) for chunk in chunks)
    return pages


def _art_card(view, art_id: str) -> str:
    definition = active_art_definition(art_id)
    level = definition.min_level if definition is not None else 1
    return "\n".join(
        [
            f"{_art_icon(view, art_id)} {bold(art_name(view, art_id))}",
            f"📊 {mono(f'Nv. {level}')}",
            f"{ACTIVE_MARK} {bold('Status')} · {mono('Desbloqueada')}",
        ]
    )


def render_art_slots(view: DoctrineCollectionView, doctrine: DoctrineView, page: int = 0) -> Screen:
    keys = _keys(view, doctrine)
    pages = unlocked_art_pages(view, doctrine)
    page, total, _ = page_bounds(len(pages), page, 1)
    kind, name, art_ids = pages[page]
    ordered = doctrine_art_ids(view, doctrine)
    heading = "Artes da Classe" if kind == "Classe" else "Artes do Caminho"
    buttons = [
        _btn(
            f"{_art_icon(view, art_id)} {art_name(view, art_id)}",
            f"doc:ad:{keys}:{b36(ordered.index(art_id))}",
        )
        for art_id in art_ids
    ]
    cards = "\n\n".join(_art_card(view, art_id) for art_id in art_ids)
    # O nome da Classe ou do Caminho (ex.: Tecelão) fica em monoespaçado, sem negrito.
    section = f"🪄 {bold(heading)} · {mono(name)}\n\n" + (cards if cards else f"🚫 {EMPTY}")
    return _screen(
        bold(ARTS_TITLE),
        narrative(ARTS_TEXT),
        _page_line(page, total),
        section,
        f"📜 {bold('Artes Equipadas:')}\n\n{_art_lines(view, doctrine)}",
        rows=[
            *column(*buttons),
            page_nav(page, total, lambda target: f"doc:as:{keys}:{b36(target)}"),
            *back_home(f"doc:ed:{keys}"),
        ],
    )


def render_art_detail(view: DoctrineCollectionView, doctrine: DoctrineView, index: int) -> Screen:
    """Detalhe da Arte igual ao da tela de Artes; só os botões de Doutrina mudam."""
    keys = _keys(view, doctrine)
    ordered = doctrine_art_ids(view, doctrine)
    if index >= len(ordered):
        raise ValueError
    art_id = ordered[index]
    definition = active_art_definition(art_id)
    selected_path = definition.path_id if definition is not None else None
    try:
        action = class_player_actions(view.character_class, (art_id,), selected_path).get(art_id)
    except ValueError:
        action = None
    if action is not None:
        parts = art_detail_parts(action, art_id, True, view.character_class, selected_path)
    else:
        parts = [bold(art_name(view, art_id))]
    equipped = next(
        (int(slot) for slot, value in doctrine.configuration["arts"].items() if value == art_id),
        None,
    )
    rows = []
    for slot in (1, 2, 3):
        if slot == equipped:
            rows.append(
                [_btn(f"❌ Desequipar da {ART_SLOT_NAMES[slot]}", f"doc:ai:{keys}:{slot}:x")]
            )
        else:
            rows.append(
                [
                    _btn(
                        f"{KEYCAPS[slot - 1]} Equipar na {ART_SLOT_NAMES[slot]}",
                        f"doc:ai:{keys}:{slot}:{b36(index)}",
                    )
                ]
            )
    page = next(
        (
            number
            for number, (_, _, ids) in enumerate(unlocked_art_pages(view, doctrine))
            if art_id in ids
        ),
        0,
    )
    return _screen(*parts, rows=[*rows, *back_home(f"doc:as:{keys}:{b36(page)}")])


def render_art_choices(view, doctrine, slot: int, page: int = 0) -> Screen:
    keys = _keys(view, doctrine)
    arts = doctrine_art_ids(view, doctrine)
    page, pages, start = page_bounds(len(arts), page, ART_CHOICES_PER_PAGE)
    shown = list(enumerate(arts))[start : start + ART_CHOICES_PER_PAGE]
    lines = [f"⚔️ {mono(art_name(view, art_id))}" for _, art_id in shown]
    buttons = [
        _btn(f"⚔️ {first_word(art_name(view, art_id))}", f"doc:ai:{keys}:{slot}:{b36(index)}")
        for index, art_id in shown
    ]
    current = str(slot) in doctrine.configuration["arts"]
    return _screen(
        f"🧿 {bold(f'Arte {slot}')}",
        "\n".join(lines) if lines else None,
        rows=[
            *pairs(buttons),
            page_nav(page, pages, lambda target: f"doc:al:{keys}:{slot}:{target}"),
            [_btn("❌ Remover", f"doc:ai:{keys}:{slot}:x")] if current else [],
            *back_home(f"doc:as:{keys}"),
        ],
    )


def talent_state(view: DoctrineCollectionView, doctrine: DoctrineView, talent) -> str:
    """🔒 requisito não atendido · ✨ disponível para aquisição · ✅ adquirido (§5)."""
    chosen = {item["talent_id"] for item in doctrine.configuration["talents"]}
    if talent.talent_id in chosen:
        return TALENT_ACQUIRED
    if talent.level not in IMPLEMENTED_TALENT_LEVELS or talent.level > view.level:
        return TALENT_LOCKED
    return TALENT_AVAILABLE


def available_talent_points(view: DoctrineCollectionView, doctrine: DoctrineView) -> int:
    return max(0, talent_points_at_level(view.level) - len(doctrine.configuration["talents"]))


def eligible_talents(view: DoctrineCollectionView, doctrine: DoctrineView) -> list[tuple]:
    """Talentos da Classe que estão adquiridos ou elegíveis: ``(índice, talento, estado)``.

    Os bloqueados (Nv. acima do personagem ou sem implementação) não aparecem.
    """
    result = []
    for index, talent in enumerate(TALENTS_BY_CLASS[view.character_class]):
        state = talent_state(view, doctrine, talent)
        if state != TALENT_LOCKED:
            result.append((index, talent, state))
    return sorted(result, key=lambda item: (item[1].level, item[0]))


def _talent_card(talent, state: str) -> str:
    emoji = TALENT_EMOJI.get(talent.talent_id, "🌿")
    status = "Adquirido" if state == TALENT_ACQUIRED else "Desbloqueado"
    return "\n".join(
        [
            f"{emoji} {bold(talent.name)}",
            f"📊 {mono(f'Nv. {talent.level}')}",
            f"{state} {bold('Status')} · {mono(status)}",
        ]
    )


def render_talent_page(view: DoctrineCollectionView, doctrine: DoctrineView, page: int) -> Screen:
    keys = _keys(view, doctrine)
    eligible = eligible_talents(view, doctrine)
    pages = max(1, -(-len(eligible) // TALENTS_PER_PAGE))
    page = min(max(page, 0), pages - 1)
    shown = eligible[page * TALENTS_PER_PAGE : (page + 1) * TALENTS_PER_PAGE]
    cards = "\n\n".join(_talent_card(talent, state) for _, talent, state in shown)
    buttons = [
        _btn(
            f"{state} {TALENT_EMOJI.get(talent.talent_id, '🌿')} {talent.name}",
            f"doc:td:{keys}:{b36(index)}",
        )
        for index, talent, state in shown
    ]
    # Sem nenhum Talento adquirido, um texto narrativo explica o que acontece a seguir.
    no_talent_yet = narrative(TALENTS_EMPTY_TEXT) if not doctrine.configuration["talents"] else None
    return _screen(
        bold(TALENTS_TITLE),
        narrative(TALENTS_TEXT),
        _page_line(page, pages),
        f"🌿 {bold('Pontos de Talento')} · {mono(str(available_talent_points(view, doctrine)))}",
        no_talent_yet,
        f"📜 {bold('Talentos Adquiridos:')}\n\n{_talent_lines(doctrine)}",
        cards if cards else f"🚫 {EMPTY}",
        rows=[
            *column(*buttons),
            page_nav(page, pages, lambda target: f"doc:ts:{keys}:{b36(target)}"),
            *back_home(f"doc:ed:{keys}"),
        ],
    )


def render_talent_detail(
    view: DoctrineCollectionView, doctrine: DoctrineView, index: int
) -> Screen:
    """Detalhe do Talento igual ao da tela de Talentos; só os botões são da Doutrina."""
    keys = _keys(view, doctrine)
    options = TALENTS_BY_CLASS[view.character_class]
    if index >= len(options):
        raise ValueError
    talent = options[index]
    state = talent_state(view, doctrine, talent)
    if state == TALENT_LOCKED:
        raise ValueError
    acquired = state == TALENT_ACQUIRED
    eligible = eligible_talents(view, doctrine)
    position = next((number for number, (item, _, _) in enumerate(eligible) if item == index), 0)
    effect, description = TALENT_TEXTS.get(talent.talent_id, (talent.description, ""))
    return _screen(
        f"{talent_emoji(talent)} {bold(talent.name)}",
        _talent_description_html(effect, description),
        f"📂 {bold('Categoria')} · {mono(talent.category)}",
        # Dentro da Doutrina, o Status mostra se o Talento já está escolhido nela.
        f"🏷️ {bold('Status')} · {mono('Adquirido' if acquired else 'Desbloqueada')}",
        f"🔓 {bold('Desbloqueio')} · {mono(f'Nv. {talent.level}')}",
        rows=[
            [
                _btn(
                    "❌ Remover talento" if acquired else "✅ Ativar talento",
                    f"doc:tt:{keys}:{b36(index)}",
                )
            ],
            *back_home(f"doc:ts:{keys}:{b36(position // TALENTS_PER_PAGE)}"),
        ],
    )
