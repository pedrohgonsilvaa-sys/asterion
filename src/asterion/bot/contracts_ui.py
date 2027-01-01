"""Telas de Telegram dos Contratos Regionais (Documento B §22 a §27).

Quem entrega os contratos é o líder do refúgio: Alda no Ocaso e o NPC equivalente nas outras
Regiões (decisão do autor 2026-12-25). Botoes carregam ids
empacotados e a versao vista; nunca autoridade. O backend revalida tudo (ContractService).
Nenhuma tela passa de MAX_BUTTONS botoes.
"""

from __future__ import annotations

from html import escape

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.contracts import (
    CLAIMED,
    COMPLETED,
    BoardView,
    ContractSighting,
    ContractView,
    hunting_grounds,
)
from asterion.bot.asset_catalog import npc_key
from asterion.bot.creation_ui import Screen
from asterion.bot.guilds_ui import pack
from asterion.bot.region_npcs import REFUGES
from asterion.bot.road_combat_text import creature_emoji_for_name
from asterion.bot.ui_format import back_home, blocks, column, field, mono, narrative, number
from asterion.domain import contracts_config as cfg
from asterion.domain import story
from asterion.domain.contracts_catalog import ContractDefinition, creature_plural
from asterion.domain.contracts_config import MAX_BUTTONS, REGION_NAMES
from asterion.domain.flagelos import REGIONS_BY_CONTRACT
from asterion.domain.region_hubs import NpcRole
from asterion.domain.road import creature_for

IMAGE_KEY = "adventure"

BOARD_TEXT = (
    "Os pedidos se amontoam no mural, presos uns sobre os outros. Alguns ainda têm lama, outros "
    "têm sangue. Escolha uma caçada para ler o que pedem. Às 06h, novos pedidos tomam o lugar "
    "destes."
)
BOARD_EMPTY_TEXT = (
    "O mural está vazio. Restam só os pregos e a marca clara dos papéis arrancados. Novos "
    "pedidos chegam às 06h."
)
MINE_TEXT = (
    "Os papéis que você tirou do mural, dobrados no bolso. Cada um ainda espera um fim. Escolha "
    "um contrato para reler o pedido."
)
MINE_EMPTY_TEXT = (
    "O bolso está vazio. Hoje você ainda não tirou nenhum pedido do mural, e lá fora alguém "
    "continua esperando."
)
ABANDONED_TEXT = "Contrato abandonado."
CLAIMED_TEXT = "Recompensas recebidas."

ERROR_MESSAGES = {
    "disabled": "Os Contratos ainda não estão disponíveis.",
    "character_missing": "Crie um personagem antes de abrir o Quadro.",
    "market_locked": "O Quadro abre quando o Prólogo terminar.",
    "not_found": "Este Contrato não existe mais.",
    "stale": "Esta tela está desatualizada. Abra o Quadro de novo.",
    "state_changed": "Este Contrato mudou de estado. Abra o Quadro de novo.",
    "expired": "Este Contrato expirou.",
    "limit": "Você já aceitou os 3 Contratos de hoje. O Quadro renova às 06h.",
    "already_held": "Você já aceitou este Contrato hoje.",
    "no_region": "Não foi possível saber sua região.",
    "limit_caca_elite": (
        "Você já aceitou o Contrato de Elite de hoje. É só 1 por dia, somando as Regiões. "
        "O Quadro renova às 06h."
    ),
    "limit_caca_regiao": (
        "Você já aceitou hoje um Contrato de criaturas quaisquer. É só 1 por dia, somando as "
        "Regiões. O Quadro renova às 06h."
    ),
}
# O "Continuar" das cenas volta à Aventura, como nas cenas da história.
CB_ADVENTURE = "adv:hub"
CONTINUE_LABEL = "👣 Continuar"
ERROR_FALLBACK = "Não foi possível concluir essa ação."


def error_text(code: str) -> str:
    if code.startswith("far_away:"):
        return f"Este pedido continua em {REGION_NAMES[code.split(':')[1]]}."
    return ERROR_MESSAGES.get(code, ERROR_FALLBACK)


def _button(text: str, data: str) -> InlineKeyboardButton:
    assert len(data.encode("utf-8")) <= 64, data
    return InlineKeyboardButton(text=text, callback_data=data)


def _image(region: str | None) -> str:
    if region not in REGIONS_BY_CONTRACT:
        return IMAGE_KEY
    refuge = REFUGES.get(REGIONS_BY_CONTRACT[region].region_id)
    if refuge is None:
        return npc_key("alda veyr")
    return npc_key(refuge.npc(NpcRole.LEADER).portrait)


def _screen(
    text: str, rows: list[list[InlineKeyboardButton]], region: str | None = None
) -> Screen:
    if sum(len(row) for row in rows) > MAX_BUTTONS:
        raise ValueError("contract screen exceeds the button limit")
    return Screen(
        text,
        f"menu.contratos.{region}",
        InlineKeyboardMarkup(inline_keyboard=rows),
        "HTML",
        fallback_image_key=_image(region),
    )


def _ref(view: ContractView) -> str:
    return f"{pack(view.instance_id)}:{view.version}"


def _emoji(view: ContractView) -> str:
    """Emoji do contrato; na Caça, o da criatura (o mesmo do combate e do Bestiário)."""
    if view.definition.emoji:
        return view.definition.emoji
    return creature_emoji_for_name(view.definition.creature_name) or "🐾"


def contract_heading(view: ContractView) -> str:
    return f"{_emoji(view)} <b>{escape(view.definition.name)}</b>"


def _status(view: ContractView) -> str:
    if view.state == CLAIMED:
        return f"✅ {mono('Contrato Finalizado')}"
    if view.state == COMPLETED:
        return f"🎁 {mono('Conclua o Contrato')}"
    return f"⬜️ {mono('Contrato em Andamento')}"


def region_line(view: ContractView) -> str:
    region = view.definition.region
    emoji = story.ACTS[int(region[1:])].region_emoji  # "R1".."R6"
    return f"{emoji} {escape(REGION_NAMES[region])}"


def entry_button(view: ContractView, action: str, origin: str = "") -> InlineKeyboardButton:
    """Botão que abre o contrato; ``origin`` diz ao detalhe para onde o Retornar volta."""
    data = f"ctr:{action}:{_ref(view)}{origin}"
    return _button(f"{_emoji(view)} {view.definition.name}", data)


def _rewards(view: ContractView) -> str:
    return (
        "🎁 <b>Recompensas:</b>\n\n"
        f"✨ {mono(f'{number(view.xp)} XP')}\n🪙 {mono(f'{number(view.crowns)} Coroas')}"
    )


# Preposição pelo começo do nome do Local ("na Estrada das Cinzas").
_PLACE_PREPOSITIONS = {
    "na": ("Estrada", "Charneca", "Garganta", "Mata", "Bastilha", "Escarpa", "Marcha"),
    "no": ("Bosque", "Claustro", "Observatório", "Nó"),
    "nas": ("Ruínas", "Campinas", "Galerias", "Pontes", "Pedreiras", "Estradas", "Fraturas"),
    "nos": ("Baixios", "Canais", "Campos", "Diques", "Brejos", "Hortos"),
}
_REGION_PREPOSITIONS = {
    "R1": "nas",
    "R2": "nos",
    "R3": "nas",
    "R4": "nas",
    "R5": "nos",
    "R6": "nos",
}


def _place(label: str) -> str:
    first = label.split()[0]
    preposition = next(key for key, words in _PLACE_PREPOSITIONS.items() if first in words)
    return f"{preposition} {label}"


def mission_text(definition: ContractDefinition) -> str:
    """O pedido em uma frase, no modelo de cada tipo (catálogo aprovado em 2026-12-27)."""
    region = escape(f"{_REGION_PREPOSITIONS[definition.region]} {REGION_NAMES[definition.region]}")
    kind = definition.contract_type
    if kind == cfg.PAIR:
        first, second = (creature_plural(creature_for(key).name) for key in definition.creatures)
        return (
            f"Desbrave e derrote {definition.target} criaturas entre {escape(first)} e "
            f"{escape(second)}, {region}."
        )
    if kind == cfg.FREE:
        return f"Desbrave e derrote {definition.target} criaturas quaisquer {region}."
    if kind == cfg.SEARCH:
        return f"Desbrave {region} até encontrar {escape(definition.objective)}."
    if kind == cfg.STORY:
        return f"Desbrave {region} até encontrar quem fez o pedido, ou o sinal dele."
    places = [_place(label) for label in hunting_grounds(definition)]
    where = places[0] if len(places) == 1 else f"{', '.join(places[:-1])} ou {places[-1]}"
    return (
        f"Desbrave e derrote {definition.target} {escape(definition.target_name)} "
        f"{escape(where)}, {region}."
    )


BOARD_FULL_TEXT = (
    "Você já pegou todos os contratos de hoje, e não sobrou papel seu no mural. Volte "
    "depois das 06h, quando chegam pedidos novos."
)
# Busca e Narrativo têm o mesmo objetivo na tela (decisão do Pedro em 30/12/2026).
SEARCH_GOAL = "Encontrar o Alvo"


def _goals(definition: ContractDefinition) -> tuple[str, ...]:
    """Linhas curtas do Quadro: um alvo por linha."""
    if definition.contract_type == cfg.PAIR:
        return tuple(
            f"{cfg.PAIR_TARGET_EACH} {creature_plural(creature_for(key).name)}"
            for key in definition.creatures
        )
    if definition.contract_type in (cfg.SEARCH, cfg.STORY):
        return (SEARCH_GOAL,)
    return (f"{definition.target} {definition.target_name}",)


def goal_lines(view: ContractView) -> str:
    """O que o contrato pede: a linha do mural."""
    return "\n".join(f"🎯 {mono(goal)}" for goal in _goals(view.definition))


def _offer(view: ContractView) -> str:
    return f"{contract_heading(view)}\n{goal_lines(view)}"


def progress_lines(view: ContractView) -> str:
    """Progresso do contrato (Meus Contratos e Diário). A Caça mista tem uma linha por espécie."""
    definition = view.definition
    name = (
        SEARCH_GOAL
        if definition.contract_type in (cfg.SEARCH, cfg.STORY)
        else definition.creature_name
    )
    rows = view.counts or ((name, view.progress, view.target),)
    return "\n".join(
        f"🎯 <b>{escape(name)}</b> · {mono(f'{done}/{target}')}" for name, done, target in rows
    )


def render_board(board: BoardView) -> Screen:
    """Mesmo molde em todas as Regiões (molde do autor, 2026-12-24)."""
    accepted = field("🔖", "Aceitos Hoje", f"{board.accepted_today}/{board.daily_limit}")
    # Limite do dia já usado: o mural fica vazio em todas as Regiões.
    full = board.accepted_today >= board.daily_limit
    offers = () if full else board.offers
    empty = BOARD_FULL_TEXT if full else BOARD_EMPTY_TEXT
    text = blocks(
        "📜 <b>Contratos</b>",
        narrative(BOARD_TEXT if offers else empty),
        None if full else accepted,
        *(_offer(offer) for offer in offers),
    )
    return _screen(
        text,
        [
            *([entry_button(offer, "d")] for offer in offers),
            [_button("📜 Meus Contratos", "ctr:m")],
            *back_home("refuge:alda"),
        ],
        board.region,
    )


def _contract_screen(
    view: ContractView, *actions: InlineKeyboardButton, back: str = "ctr:b"
) -> Screen:
    definition = view.definition
    cap = cfg.DAILY_TYPE_LIMIT.get(definition.contract_type)
    text = blocks(
        f"📜 <b>{escape(definition.name)}</b>",
        f"<i>{escape(definition.description)}</i>",
        f"<i>{mission_text(definition)}</i>",
        f"<i>Limite de {cap} por dia.</i>" if cap else None,
        _rewards(view),
    )
    return _screen(text, [*column(*actions), *back_home(back)], definition.region)


def render_detail(view: ContractView) -> Screen:
    return _contract_screen(view, _button("✍️ Aceitar Missão", f"ctr:a:{_ref(view)}"))


def action_buttons(view: ContractView) -> list[InlineKeyboardButton]:
    """Concluir ou Abandonar um contrato aceito; depois de pago, nenhum."""
    if view.state == COMPLETED:
        return [_button("✅ Concluir", f"ctr:c:{_ref(view)}")]
    if view.state == CLAIMED:
        return []
    return [_button("❌ Abandonar", f"ctr:x:{_ref(view)}")]


def render_contract(view: ContractView, back: str | None = None) -> Screen:
    if view.state in (COMPLETED, CLAIMED):
        text = blocks(
            contract_heading(view), narrative(view.definition.description), _rewards(view)
        )
        return _screen(
            text,
            [*column(*action_buttons(view)), *back_home(back or "ctr:m")],
            view.definition.region,
        )
    return _contract_screen(view, *action_buttons(view), back=back or "ctr:b")


def render_mine(views: tuple[ContractView, ...], page: int = 0) -> Screen:
    # Os 3 do dia cabem numa mensagem só; pagina apenas se sobrarem muitos de dias anteriores.
    paged = len(views) > cfg.MINE_PAGE_SIZE
    size = cfg.MINE_PAGE_SIZE if paged else max(len(views), 1)
    pages = max(1, -(-len(views) // size))
    page = min(max(page, 0), pages - 1)
    shown = views[page * size : (page + 1) * size]
    turn = []
    if page > 0:
        turn.append(_button("⬅️ Anterior", f"ctr:m:{page - 1}"))
    if page < pages - 1:
        turn.append(_button("➡️ Próxima", f"ctr:m:{page + 1}"))
    text = blocks(
        "📜 <b>Meus Contratos</b>",
        field("📄", "Página", f"{page + 1}/{pages}") if paged else None,
        narrative(MINE_TEXT if views else MINE_EMPTY_TEXT),
        *(
            f"{contract_heading(view)}\n{region_line(view)}\n{progress_lines(view)}\n{_status(view)}"
            for view in shown
        ),
    )
    return _screen(
        text,
        [
            *([entry_button(view, "o")] for view in shown),
            *([turn] if turn else []),
            *back_home("ctr:b"),
        ],
        shown[0].definition.region if shown else None,
    )


def _italic(text: str) -> str:
    return f"<i>{escape(text, quote=False)}</i>"


def render_sighting(sighting: ContractSighting) -> Screen:
    """Cena, resposta pendente ou achado encontrado no Desbravar."""
    view = sighting.view
    definition = view.definition
    if sighting.kind == "answer":
        return render_answer(view)
    if sighting.kind == "find":
        line = "📜 Contrato Concluído"
        if view.state not in (COMPLETED, CLAIMED):
            line = f"📜 {view.progress}/{view.target}"
        text = blocks(
            f"<b>{escape(definition.find_title)}</b>", _italic(definition.find_text), line
        )
        rows = [[_button(CONTINUE_LABEL, CB_ADVENTURE)]]
        return _screen(text, rows, definition.region)
    text = blocks(
        f"<b>{escape(definition.emoji)} {escape(definition.name)}</b>",
        _italic(definition.scene_text),
        escape(definition.scene_speech, quote=False),
    )
    rows = [
        [_button(definition.answers[index].button, f"ctr:s:{_ref(view)}:{index}")]
        for index in sighting.order
    ]
    return _screen(text, rows, definition.region)


def render_answer(view: ContractView) -> Screen:
    answer = view.definition.answers[view.choice]
    done = view.state in (COMPLETED, CLAIMED)
    target = f"ctr:f:{_ref(view)}" if answer.fight and not done else CB_ADVENTURE
    text = blocks(
        f"<b>{escape(answer.title)}</b>",
        _italic(answer.text),
        "📜 Contrato Concluído" if done else None,
    )
    return _screen(text, [[_button(CONTINUE_LABEL, target)]], view.definition.region)
