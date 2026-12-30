"""Telas das Marcas de Legado (spec Recursos de Classe e Menu Passivas, 4.6).

Só o visual segue a spec: as regras (1 vaga por Legado, ativar grátis, remover com custo,
Recarga e Braseiro permanente) continuam em ``domain/legacy_marks.py`` e no serviço.
Todo número mostrado vem das constantes desse módulo de domínio.
"""

from datetime import datetime
from html import escape

from aiogram.types import InlineKeyboardButton

from asterion.application.legacy_marks import (
    LegacyMarkEntry,
    LegacyMarkRejected,
    LegacyMarksView,
)
from asterion.bot.creation_ui import Screen
from asterion.bot.ui_format import back_home, blocks, field, home, keyboard, page_nav
from asterion.domain.legacy_marks import (
    DOCTRINE_BONUS,
    INVENTORY_BONUS,
    LISTING_SLOT_BONUS,
    PENDING_BONUS,
    PROMOTION_COOLDOWN_FACTOR_DENOMINATOR,
    PROMOTION_COOLDOWN_FACTOR_NUMERATOR,
    RESPEC_COOLDOWN,
    RESPEC_COST_CROWNS,
    WAREHOUSE_BONUS,
    LegacyMarkId,
)

REJECTION_TEXT = {
    LegacyMarkRejected.UNKNOWN: "Essa Marca não existe.",
    LegacyMarkRejected.UNAVAILABLE: "Essa Marca ainda não está disponível.",
    LegacyMarkRejected.ALREADY_ACTIVE: "Essa Marca já está ativa.",
    LegacyMarkRejected.NOT_ACTIVE: "Essa Marca não está ativa.",
    LegacyMarkRejected.NO_FREE_SLOT: "Não há vaga livre. Cada Ascensão concede uma vaga.",
    LegacyMarkRejected.SAFE_LOCATION_REQUIRED: "Redistribua junto a um Braseiro permanente.",
    LegacyMarkRejected.ACTIVITY_LOCKED: "Encerre a atividade atual antes de redistribuir.",
    LegacyMarkRejected.RESPEC_COOLDOWN: "A Recarga de Redistribuição ainda não terminou.",
    LegacyMarkRejected.NOT_ENOUGH_CROWNS: "Coroas insuficientes para redistribuir.",
    LegacyMarkRejected.INVENTORY_IN_USE: "Libere espaço no Inventário antes de remover.",
    LegacyMarkRejected.WAREHOUSE_IN_USE: "Libere espaço no Armazém antes de remover.",
    LegacyMarkRejected.PENDING_IN_USE: "Retire Entregas Pendentes antes de remover.",
    LegacyMarkRejected.LISTINGS_IN_USE: "Encerre ofertas do Mercado antes de remover.",
    LegacyMarkRejected.DOCTRINES_IN_USE: "Exclua uma Doutrina antes de remover.",
}

MARKS_PER_PAGE = 5
MARKS_TITLE = "🎗️ <b>Marcas de Legado</b>"
MARKS_TEXT = (
    "Cada Ascensão deixa um sinal no que você carrega para a próxima vida. As Marcas não "
    "te tornam mais forte em combate: elas tornam a jornada mais leve. Você ganha uma "
    "vaga a cada Legado."
)
# v1.4/1.5: o aviso de vaga vive na descrição, não numa linha à parte.
NO_SLOT_TEXT = "Cada Ascensão de Legado concede uma vaga de Marca."
IRREVERSIBLE_WARNING = "⚠️ Essa ação não pode ser desfeita."
EMPTY_SLOT = "🚫 Vazio"
BRAZIER_PLACE = "Braseiro permanente"

# Ordem e emoji das Marcas na tela (spec 4.6).
MARK_ORDER = (
    LegacyMarkId.BOLSA_FUNDA,
    LegacyMarkId.ARMAZEM_AMPLO,
    LegacyMarkId.ENTREGAS_GUARDADAS,
    LegacyMarkId.BANCA_EXTRA,
    LegacyMarkId.PREGAO_CONSTANTE,
    LegacyMarkId.SEXTA_DOUTRINA,
    LegacyMarkId.CHAMADO_DO_BRASEIRO,
    LegacyMarkId.VIGIA_DO_VIGOR,
    LegacyMarkId.MENSAGEIRO,
    LegacyMarkId.LEMBRETE_DE_RECARGAS,
)
MARK_EMOJI = {
    LegacyMarkId.BOLSA_FUNDA: "🎒",
    LegacyMarkId.ARMAZEM_AMPLO: "📦",
    LegacyMarkId.ENTREGAS_GUARDADAS: "📮",
    LegacyMarkId.BANCA_EXTRA: "🏪",
    LegacyMarkId.PREGAO_CONSTANTE: "📣",
    LegacyMarkId.SEXTA_DOUTRINA: "🗂️",
    LegacyMarkId.CHAMADO_DO_BRASEIRO: "🔥",
    LegacyMarkId.VIGIA_DO_VIGOR: "⚡",
    LegacyMarkId.MENSAGEIRO: "🕊️",
    LegacyMarkId.LEMBRETE_DE_RECARGAS: "⏰",
}
_PROMOTION_REDUCTION = 100 - 100 * PROMOTION_COOLDOWN_FACTOR_NUMERATOR // (
    PROMOTION_COOLDOWN_FACTOR_DENOMINATOR
)
# Linha "Efeito" curta (números das constantes do domínio).
MARK_EFFECT_LABEL = {
    LegacyMarkId.BOLSA_FUNDA: f"Inventário +{INVENTORY_BONUS}",
    LegacyMarkId.ARMAZEM_AMPLO: f"Armazém +{WAREHOUSE_BONUS}",
    LegacyMarkId.ENTREGAS_GUARDADAS: f"Entregas Pendentes +{PENDING_BONUS}",
    LegacyMarkId.BANCA_EXTRA: f"+{LISTING_SLOT_BONUS} Ofertas na Loja",
    LegacyMarkId.PREGAO_CONSTANTE: f"Recarga de Divulgar −{_PROMOTION_REDUCTION}%",
    LegacyMarkId.SEXTA_DOUTRINA: f"+{DOCTRINE_BONUS} Doutrina",
    LegacyMarkId.CHAMADO_DO_BRASEIRO: "1 Viagem grátis por dia",
    LegacyMarkId.VIGIA_DO_VIGOR: "Aviso de Vigor máximo",
    LegacyMarkId.MENSAGEIRO: "Aviso de oferta vendida ou expirada",
    LegacyMarkId.LEMBRETE_DE_RECARGAS: "Aviso de Recarga terminada",
}
# Itálico de cada Marca: as frases com número usam as constantes do domínio.
MARK_DESCRIPTION = {
    LegacyMarkId.BOLSA_FUNDA: (
        "Quem já recomeçou tantas vezes aprende a carregar mais com menos. A bolsa parece "
        f"a mesma, mas sempre cabe mais uma coisa. Inventário +{INVENTORY_BONUS} espaços."
    ),
    LegacyMarkId.ARMAZEM_AMPLO: (
        "Cada vida deixa algo guardado para a próxima. O seu depósito ganha prateleiras "
        f"que antes não existiam. Armazém +{WAREHOUSE_BONUS} espaços."
    ),
    LegacyMarkId.ENTREGAS_GUARDADAS: (
        "Os mensageiros passam a reconhecer o seu nome e seguram por mais tempo o que é "
        f"seu. Entregas Pendentes +{PENDING_BONUS} espaços."
    ),
    LegacyMarkId.BANCA_EXTRA: (
        "Um comerciante de muitas vidas aprende a ocupar o espaço que outros deixam "
        "vazio. Sua barraca no Mercado cresce, e mais mercadorias ficam à vista ao mesmo "
        f"tempo. +{LISTING_SLOT_BONUS} vagas de oferta na sua Loja."
    ),
    LegacyMarkId.PREGAO_CONSTANTE: (
        "Sua voz já é conhecida nas praças. Basta um chamado para que os compradores "
        f"voltem a olhar. Recarga de Divulgar {_PROMOTION_REDUCTION}% menor."
    ),
    LegacyMarkId.SEXTA_DOUTRINA: (
        "Tantas vidas ensinam mais de um jeito de lutar. Você guarda mais uma forma "
        f"pronta para quando precisar. +{DOCTRINE_BONUS} Doutrina."
    ),
    LegacyMarkId.CHAMADO_DO_BRASEIRO: (
        "O fogo de um Braseiro conhecido nunca esquece quem já se aqueceu nele. Uma vez "
        "por dia, ele chama você de volta. 1 viagem grátis por dia a um Braseiro "
        "permanente já descoberto."
    ),
    LegacyMarkId.VIGIA_DO_VIGOR: (
        "O corpo aprende a avisar quando está pronto de novo. Você recebe um aviso quando "
        "o Vigor chega ao máximo."
    ),
    LegacyMarkId.MENSAGEIRO: (
        "Uma ave conhece o caminho até você. Ela traz a notícia quando uma oferta do "
        "Mercado é vendida ou expira."
    ),
    LegacyMarkId.LEMBRETE_DE_RECARGAS: (
        "Nenhuma espera passa despercebida. Você recebe um aviso quando a Recarga de "
        "Divulgar ou de Redistribuição termina."
    ),
}
REMOVAL_TEXT = (
    "A vaga fica livre, e você pode ativar outra Marca sem pagar nada. A próxima troca só "
    "fica disponível depois da Recarga."
)


def _number(value: int) -> str:
    return f"{value:,}".replace(",", ".")


def _when(moment: datetime) -> str:
    return moment.strftime("%d/%m/%Y %H:%M UTC")


def _button(text: str, data: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(text=text, callback_data=data)


def _entry(view: LegacyMarksView, mark_id: str) -> LegacyMarkEntry | None:
    return next((row for row in view.entries if row.mark.id.value == mark_id), None)


def _ordered(view: LegacyMarksView) -> list[LegacyMarkEntry]:
    by_id = {row.mark.id: row for row in view.entries}
    ordered = [by_id[mark_id] for mark_id in MARK_ORDER if mark_id in by_id]
    ordered.extend(row for row in view.entries if row.mark.id not in MARK_ORDER)
    return ordered


def _page_of(view: LegacyMarksView, mark_id: str) -> int:
    for index, row in enumerate(_ordered(view)):
        if row.mark.id.value == mark_id:
            return index // MARKS_PER_PAGE
    return 0


def _list_callback(page: int) -> str:
    return "lmk:root" if page == 0 else f"lmk:p:{page}"


def _notice_line(notice: str) -> str:
    refusal = notice in REJECTION_TEXT.values()
    return f"{'⚠️' if refusal else '✅'} {escape(notice)}"


def render_legacy_marks(
    view: LegacyMarksView, notice: str | None = None, page: int = 0
) -> Screen:
    entries = _ordered(view)
    pages = max(1, -(-len(entries) // MARKS_PER_PAGE))
    page = min(max(page, 0), pages - 1)
    visible = entries[page * MARKS_PER_PAGE : (page + 1) * MARKS_PER_PAGE]
    active_lines = [
        f"{MARK_EMOJI.get(row.mark.id, '🎗️')} {escape(row.mark.name)}"
        for row in entries
        if row.active
    ]
    active_lines.extend([EMPTY_SLOT] * view.free_slots)
    if not active_lines:
        active_lines = [EMPTY_SLOT]
    text = blocks(
        _notice_line(notice) if notice else None,
        MARKS_TITLE,
        f"<i>{escape(MARKS_TEXT)}{' ' + escape(NO_SLOT_TEXT) if view.slots == 0 else ''}</i>",
        field("📄", "Página", f"{page + 1}/{pages}") if pages > 1 else None,
        field("🎗️", "Vagas", f"{view.active_count}/{view.slots}"),
        "📜 <b>Marcas Ativas:</b>\n\n" + "\n".join(active_lines),
    )
    rows = []
    for row in visible:
        mark = row.mark
        if not mark.available:
            prefix = "⏳"
        else:
            prefix = MARK_EMOJI.get(mark.id, "🎗️")
        rows.append([_button(f"{prefix} {mark.name}", f"lmk:d:{mark.id}")])
    nav = page_nav(page, pages, _list_callback)
    if nav:
        rows.append(nav)
    rows.extend(back_home("legacy:root"))
    return Screen(text, "character", keyboard(*rows), "HTML")


def render_legacy_mark_detail(
    view: LegacyMarksView, mark_id: str, notice: str | None = None
) -> Screen:
    entry = _entry(view, mark_id)
    if entry is None:
        return render_legacy_marks(view, REJECTION_TEXT[LegacyMarkRejected.UNKNOWN])
    mark = entry.mark
    emoji = MARK_EMOJI.get(mark.id, "🎗️")
    lines = [field("⚔️", "Efeito", MARK_EFFECT_LABEL.get(mark.id, mark.effect))]
    rows: list[list[InlineKeyboardButton]] = []
    warning: str | None = None
    if entry.active:
        lines.extend(
            (
                field("⏳", "Recarga", f"{RESPEC_COOLDOWN.days} dias para trocar"),
                field("🎋", "Tipo", mark.descriptor),
                field("🪙", "Remover", f"{_number(RESPEC_COST_CROWNS)} Coroas"),
                field("🔥", "Local", BRAZIER_PLACE),
            )
        )
        if view.respec_available_at is not None:
            lines.append(field("⏳", "Disponível em", _when(view.respec_available_at)))
        else:
            rows.append([_button("❌ Remover Marca", f"lmk:off:{mark.id}")])
        status = field("✅", "Status", "Ativa")
    elif not mark.available:
        lines.append(field("🎋", "Tipo", mark.descriptor))
        status = field("⏳", "Status", "Em breve")
    else:
        lines.extend((field("🎋", "Tipo", mark.descriptor), field("🪙", "Custo", "Grátis")))
        if view.free_slots > 0:
            rows.append([_button("✅ Ativar Marca", f"lmk:on:{mark.id}")])
            status = field("✨", "Status", "Disponível")
        else:
            status = field("✨", "Status", "Sem vaga")
            warning = NO_SLOT_TEXT
    text = blocks(
        _notice_line(notice) if notice else None,
        f"{emoji} <b>{escape(mark.name)}</b>",
        "<i>"
        + escape(MARK_DESCRIPTION.get(mark.id, mark.effect))
        + (f" {escape(warning)}" if warning else "")
        + "</i>",
        "\n".join(lines),
        status,
    )
    page = _page_of(view, mark_id)
    rows.extend(back_home(_list_callback(page)))
    return Screen(text, "character", keyboard(*rows), "HTML")


def render_legacy_mark_removal(view: LegacyMarksView, mark_id: str) -> Screen:
    entry = _entry(view, mark_id)
    if entry is None:
        return render_legacy_marks(view, REJECTION_TEXT[LegacyMarkRejected.UNKNOWN])
    mark = entry.mark
    text = blocks(
        f"❌ <b>Remover {escape(mark.name)}</b>",
        f"<i>{escape(REMOVAL_TEXT)}</i>",
        "\n".join(
            (
                field("🪙", "Custo", f"{_number(RESPEC_COST_CROWNS)} Coroas"),
                field("⏳", "Recarga", f"{RESPEC_COOLDOWN.days} dias"),
                field("🔥", "Local", view.location or BRAZIER_PLACE),
                field("👛", "Suas Coroas", _number(view.crowns)),
            )
        ),
        IRREVERSIBLE_WARNING,
    )
    rows = [
        [
            _button("✅ Confirmar", f"lmk:offok:{mark.id}"),
            _button("❌ Cancelar", f"lmk:d:{mark.id}"),
        ],
        home(),
    ]
    return Screen(text, "character", keyboard(*rows), "HTML")
