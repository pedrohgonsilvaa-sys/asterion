"""Telegram presentation for public Crafting Services (GDD v1.6.0 §27.3).

Services live inside the artisan's Personal Shop: there is no global directory
or search. Buttons carry packed ids, never authority; CraftServiceService
revalidates owner, revision, price, Ofício and materials on every click.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from datetime import datetime
from html import escape

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.craft_service_works import WorkOption, WorkPiece, WorkPreview
from asterion.application.craft_services import (
    MyServicesView,
    OfferableRecipe,
    OfferView,
    OrderPreview,
    OrderResult,
    ShopServicesView,
)
from asterion.bot.creation_ui import Screen
from asterion.bot.guilds_ui import pack
from asterion.bot.item_lines import rarity_emoji, rarity_name
from asterion.bot.ui_format import (
    back_home,
    column,
    field,
    narrative,
    page_bounds,
    page_nav,
    roman,
)
from asterion.domain.craft_services import (
    ENCHANT,
    ENHANCE,
    PIECE_WORKS,
    REROLL,
    SERVICE_SLOTS,
    TRANSMUTABLE,
    TRANSMUTE,
    TRANSMUTE_RATIO,
    WORKS,
)
from asterion.domain.item_names import consumable_emoji, material_emoji, rune_title
from asterion.domain.professions import (
    MATERIAL_NAMES,
    PROFESSION_BY_ID,
    PROFESSION_IDS,
    RECIPE_DEFINITIONS,
    RecipeDefinition,
)
from asterion.domain.region_passage import REGION_NAMES
from asterion.domain.weapon_metadata import weapon_definition, weapon_type_id_for_recipe

IMAGE_KEY = "menu.oficios"

ERROR_MESSAGES = {
    "character_missing": "Crie um personagem antes de abrir o Mercado.",
    "market_locked": "O Mercado abre quando o Prólogo terminar.",
    "foreground_locked": "Termine a atividade em andamento antes de pedir um Serviço.",
    "shop_unavailable": "Loja indisponível.",
    "unknown_profession": "Ofício desconhecido.",
    "recipe_unavailable": "Esta Receita não pode ser oferecida como Serviço.",
    "recipe_not_known": "Você não conhece esta Receita.",
    "profession_inactive": "Este Ofício não está ativo.",
    "profession_level": "Seu nível de Ofício não atende esta Receita.",
    "service_slots_full": f"Sua Loja já tem {SERVICE_SLOTS} Serviços ativos.",
    "offer_unavailable": "Este Serviço não está mais disponível.",
    "not_offer_owner": "Este Serviço não é da sua Loja.",
    "own_service": "Você não pode contratar o próprio Serviço. Use a Criação normal.",
    "artisan_unavailable": "O artesão não atende mais esta Receita agora.",
    "offer_updated": "O Serviço mudou. Confira o valor atual antes de pedir.",
    "order_stale": "Seus materiais mudaram. Abra o Serviço de novo.",
    "order_unavailable": "Este pedido não está mais disponível.",
    "preview_expired": "Esta confirmação expirou. Abra o Serviço de novo.",
    "not_enough_crowns": "Você não tem Coroas suficientes.",
    "artisan_wallet_limit": "A carteira do artesão não pode receber este valor agora.",
    "client_level": "Seu nível não atende o Grau desta Receita.",
    "materials": "Você não tem os materiais desta Receita.",
    "wrong_location": "Peça Serviços num local seguro de Criação.",
    "delivery_blocked": "Resolva suas Entregas Pendentes antes.",
    "inventory_full": "Sua bolsa não tem espaço para o resultado.",
    "invalid_price": "O preço precisa ser de pelo menos 1 Coroa.",
    "price_out_of_range": "Esse valor não pode ser registrado.",
    "price_unchanged": "O Serviço já tem esse preço.",
    "piece_unavailable": "Esta peça ou este item não está mais disponível.",
    "incompatible": "Esta combinação não serve nesta peça.",
    "no_rune": "Esta peça não tem Runa para remover.",
    "same_rune": "A peça já tem esta Runa.",
    "artisan_level": "O nível do artesão não alcança este trabalho.",
    "maxed": "Esta peça não pode mais receber este trabalho.",
    "fragments": "Você não tem os Fragmentos necessários.",
    "no_secondary": "Este atributo não pode ser trocado.",
}
ERROR_FALLBACK = "Não foi possível concluir esta ação."

_SUSPENDED = {
    "recipe_changed": "Receita alterada por atualização",
    "recipe_not_known": "Receita desconhecida",
    "profession_inactive": "Ofício inativo",
    "profession_level": "Nível de Ofício insuficiente",
    "recipe_unavailable": "Receita indisponível",
}


def error_text(code: str) -> str:
    return ERROR_MESSAGES.get(code, ERROR_FALLBACK)


def _button(text: str, data: str) -> InlineKeyboardButton:
    assert len(data.encode("utf-8")) <= 64, data
    return InlineKeyboardButton(text=text, callback_data=data)


def _keyboard(*rows: Sequence[InlineKeyboardButton]) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[list(row) for row in rows if row])


def _crowns(value: int) -> str:
    text = f"{value:,}".replace(",", ".")
    return f"{text} Coroa" if value == 1 else f"{text} Coroas"


def _html(*parts: str | None) -> str:
    return "\n\n".join(part for part in parts if part)


def _warning(text: str | None) -> str | None:
    return f"<i>{escape(text)}</i>" if text else None


SERVICE_KINDS = {
    "enchantment": ("✨", "Encantamento"),
    "equipment": ("⚒️", "Equipamento"),
    "rune": ("🔷", "Runa"),
    "consumable": ("🧪", "Consumível"),
    "material": ("🧩", "Componente"),
}
SERVICES_TEXT = (
    "Aqui você vende o seu ofício, não os seus itens. O cliente paga o seu preço; você trabalha "
    "sem sair do lugar e recebe as Coroas."
)
# v1.35: avisos de lista vazia em itálico e sem emoji.
NO_SERVICES = (
    "Você ainda não oferece nenhum Serviço. Escolha uma Receita que conhece e defina o preço "
    "do seu trabalho."
)
NO_SHOP_SERVICES = "Nenhum Serviço disponível nesta Loja."
OFFER_SERVICE_EMOJI = "📝"
PICK_PROFESSION_TEXT = (
    "Suas mãos aprenderam um ofício que outros aventureiros não dominam, e eles pagam por isso. "
    "Escolha qual Ofício vai pôr a serviço: em seguida você verá os trabalhos que o seu nível "
    "permite oferecer e define o preço de cada um."
)
OFFERABLE_TEXT = (
    "Escolha a Receita que vai oferecer. O cliente vê o mesmo item que você faria para si."
)
SET_PRICE_TEXT = (
    "Defina quanto cobra pelo seu trabalho. A taxa da Receita não entra neste preço: o cliente "
    "paga à parte."
)
EDIT_PRICE_TEXT = (
    "O novo preço vale na hora. Quem estava prestes a contratar pelo preço antigo precisa abrir "
    "o Serviço de novo."
)
PRICE_PROMPT = (
    "<i>Todo serviço precisa de um preço justo, que faça valer o trabalho sem afastar quem "
    "procura o seu ofício. Envie no chat o preço em Coroas que você deseja cobrar por este "
    "serviço, usando apenas números.</i>"
)
# Um só parágrafo, mais enxuto, no pedido de preço de um novo Serviço.
OFFER_PRICE_PROMPT = (
    "Defina quanto cobra pelo seu trabalho. A taxa da Receita não entra neste preço: o cliente "
    "paga à parte. Envie no chat o preço em Coroas que você deseja cobrar por este serviço, "
    "usando apenas números."
)
EDIT_PRICE_PROMPT = (
    "<i>O valor do seu trabalho pode mudar com o tempo. Envie no chat o novo preço em "
    "Coroas, usando apenas números, e ele passará a valer para os próximos clientes.</i>"
)
PUBLIC_SERVICES_TEXT = (
    "Cada trabalho aqui leva a mão de quem domina o ofício. Escolha o que precisa, traga a peça "
    "ou os materiais pedidos e pague o preço do artesão; o que é seu volta com você."
)
KIND_ARTIFICER_TEXT = (
    "A bancada está pronta. Você pode fabricar uma Receita ou um Componente com os materiais do "
    "cliente, ou trabalhar direto no equipamento dele: instalar uma Runa, retirar a que já "
    "existe ou gravar um Encantamento. Escolha o trabalho que vai anunciar na sua Loja."
)
KIND_MAKER_TEXT = (
    "A forja está acesa. Você pode fabricar uma Receita ou um Componente com os materiais do "
    "cliente, ou trabalhar numa peça que seja do seu Ofício: aprimorar, trocar um atributo "
    "secundário ou elevar a raridade. Escolha o trabalho que vai anunciar na sua Loja."
)
KIND_ALCHEMIST_TEXT = (
    "Os frascos estão no fogo. Você pode fabricar uma Receita ou um Componente com os materiais "
    "do cliente, ou transmutar um material dele em outro do mesmo Grau. Escolha o trabalho que "
    "vai anunciar na sua Loja."
)
KIND_TEXT = (
    "A bancada está pronta. Você pode fabricar uma Receita com os materiais do cliente ou "
    "preparar um Componente para ele. Escolha o trabalho que vai anunciar na sua Loja."
)
COMPONENT_TEXT = (
    "Componentes são preparos que outros Ofícios pedem nas Receitas mais avançadas. O cliente "
    "entrega os materiais, você faz o preparo e ele leva o Componente pronto. Escolha qual vai "
    "oferecer."
)
WORK_PRICE_TEXT = {
    "work.rune_install": "O cliente traz a peça e a Runa.",
    "work.rune_remove": "O cliente traz a peça com a Runa que quer retirar.",
    "work.enchant": (
        "O cliente traz a peça e o Encantamento, ou os materiais para você criar um na hora."
    ),
    "work.enhance": "O cliente traz a peça e os Fragmentos.",
    "work.reroll": "O cliente traz a peça e escolhe o atributo secundário que quer trocar.",
    "work.elevate": "O cliente traz a peça e os materiais da elevação.",
}
PIECE_TEXT = (
    "Escolha a peça que vai receber o trabalho. Ela continua com você; o artesão cobra só pelo "
    "serviço."
)


def recipe_emoji(recipe: RecipeDefinition | None, title: str = "") -> str:
    """Emoji do item da Receita: raridade; Consumível usa o emoji próprio."""
    if recipe is None:
        return "🛠️"
    if recipe.output_kind == "consumable":
        return consumable_emoji(recipe.output_name or title or recipe.name)
    if recipe.rarity:
        return rarity_emoji(recipe.rarity)
    return SERVICE_KINDS.get(recipe.output_kind, ("🛠️", ""))[0]


def recipe_type(recipe: RecipeDefinition | None, work=None) -> tuple[str, str]:
    """``(emoji, Tipo)``: forma da arma, parte do corpo da armadura ou tipo do item.

    v1.78: o emoji de Tipo é 🏷️, como na Loja, em Serviços e em todos os ofícios.
    """
    if work is not None:
        return "🏷️", work.type_label
    if recipe is None:
        return "🏷️", "Serviço"
    if recipe.output_kind == "equipment":
        weapon = weapon_definition(weapon_type_id_for_recipe(recipe.recipe_id))
        if weapon is not None:
            return "🏷️", weapon.form_label
        return "🏷️", recipe.output_slot or "Equipamento"
    return "🏷️", SERVICE_KINDS.get(recipe.output_kind, ("🛠️", "Serviço"))[1]


def service_emoji(row: OfferView) -> str:
    if row.work is not None:
        return row.work.emoji
    return recipe_emoji(row.recipe, row.title)


def _suspended_line(row: OfferView) -> str | None:
    if row.suspended_reason is None:
        return None
    reason = _SUSPENDED.get(row.suspended_reason, row.suspended_reason)
    return field("⏸️", "Suspenso", reason)


def service_block(row: OfferView, position: int | None = None) -> str:
    """Formato do Serviço (Fase C3 §10.4): item, Tipo, Preço e, se houver, Suspenso.

    ``position`` numera o Serviço na lista (``#1 ⚪️ **Nome**``), como o Inventário (v1.35).
    """
    type_emoji, type_label = recipe_type(row.recipe, row.work)
    number = f"#{position} " if position else ""
    lines = [
        f"{number}{service_emoji(row)} <b>{escape(row.title)}</b>",
        field(type_emoji, "Tipo", type_label),
        *_profession_lines(row.recipe, row.work, row.profession_id),
        field("🪙", "Preço", _crowns(row.price)),
    ]
    if suspended := _suspended_line(row):
        lines.append(suspended)
    return "\n".join(lines)


def public_service_block(row: OfferView) -> str:
    """Serviço na Loja de outro aventureiro (Fase C3, alterações 2 §1)."""
    type_emoji, type_label = recipe_type(row.recipe, row.work)
    emoji = service_emoji(row) if row.work is not None else "🛠️"
    lines = [f"{emoji} <b>{escape(row.title)}</b>"]
    rarity = rarity_name(row.recipe.rarity) if row.recipe is not None else None
    if rarity:
        lines.append(field(rarity_emoji(rarity), "Raridade", rarity))
    lines += [
        field(type_emoji, "Tipo", type_label),
        *_profession_lines(row.recipe, row.work, row.profession_id),
        field("🪙", "Preço", _crowns(row.price)),
    ]
    return "\n".join(lines)


def _profession_lines(
    recipe: RecipeDefinition | None, work=None, profession_id: str = "artificer"
) -> list[str]:
    """v1.47: ``📜 Ofício · Ferreiro``, para o cliente ver que o item é um Serviço."""
    if work is not None:
        return [field("📜", "Ofício", PROFESSION_BY_ID[profession_id].name)]
    if recipe is None or recipe.profession_id not in PROFESSION_BY_ID:
        return []
    return [field("📜", "Ofício", PROFESSION_BY_ID[recipe.profession_id].name)]


def days_left(moment: datetime) -> str:
    """``7 Dias``: dias restantes, arredondados para cima (mínimo 1)."""
    seconds = (moment - datetime.now(moment.tzinfo)).total_seconds()
    days = max(1, math.ceil(seconds / 86400))
    return f"{days} Dia" if days == 1 else f"{days} Dias"


def recipe_token(row: OfferableRecipe | OrderPreview) -> int:
    return RECIPE_DEFINITIONS.index(row.recipe)


def render_my_services(view: MyServicesView, notice: str | None = None) -> Screen:
    """Serviços (Fase C3 §10): uma linha ``[item] [✏️] [🚫]`` por Serviço."""
    rows = []
    for position, row in enumerate(view.offers, start=1):
        token = pack(row.offer_id)
        rows.append(
            [
                _button(f"#{position} {service_emoji(row)}", f"svc:own:{token}"),
                _button("✏️", f"svc:eprice:{token}"),
                _button("🚫", f"svc:x:{token}"),
            ]
        )
    rows += [
        [_button(f"🔁 Republicar {row.title}", f"svc:rep:{pack(row.offer_id)}")]
        for row in view.expired
    ]
    if len(view.offers) < SERVICE_SLOTS and view.professions:
        rows.append([_button(f"{OFFER_SERVICE_EMOJI} Oferecer Serviço", "svc:new")])
    blocks = "\n\n".join(
        service_block(row, position) for position, row in enumerate(view.offers, start=1)
    )
    return Screen(
        _html(
            "🛠️ <b>Serviços</b>",
            narrative(SERVICES_TEXT),
            field("🛠️", "Serviços", f"{len(view.offers)}/{SERVICE_SLOTS}"),
            blocks or narrative(NO_SERVICES),
            _warning(notice),
        ),
        IMAGE_KEY,
        _keyboard(*rows, *back_home("mkt:mine")),
        "HTML",
    )


def render_pick_profession(view: MyServicesView) -> Screen:
    """Oferecer Serviço, escolha do Ofício (Fase C3 §10.1)."""
    buttons = [
        _button(
            f"{PROFESSION_BY_ID[item].emoji} {PROFESSION_BY_ID[item].name}",
            f"svc:prof:{PROFESSION_IDS.index(item)}",
        )
        for item in view.professions
    ]
    return Screen(
        _html("🛠️ <b>Serviços</b>", narrative(PICK_PROFESSION_TEXT)),
        IMAGE_KEY,
        _keyboard(*column(*buttons), *back_home("mkt:mine")),
        "HTML",
    )


OFFERABLE_PAGE_SIZE = 8


def _recipe_preview(recipe: RecipeDefinition) -> str:
    """Prévia da Receita na lista: nome, Tipo e Grau, como a lista de Receitas dos Ofícios."""
    from asterion.bot.professions_ui import recipe_level_line

    type_emoji, type_label = recipe_type(recipe)
    return "\n".join(
        (
            f"{recipe_emoji(recipe)} <b>{escape(recipe.output_name or recipe.name)}</b>",
            field(type_emoji, "Tipo", type_label),
            *([level] if (level := recipe_level_line(recipe)) else []),
            field("✨", "Grau", roman(recipe.grade)),
        )
    )


def render_offerable(
    profession_id: str,
    recipes: Sequence[OfferableRecipe],
    page: int = 0,
    grade: int = 0,
    component: bool = False,
) -> Screen:
    """Tela do Ofício (Fase C3 §10.2): Receitas que podem virar Serviço, 8 por página (v1.35)."""
    profession = PROFESSION_BY_ID[profession_id]
    offerable = [
        row
        for row in recipes
        if row.reason is None and (row.recipe.output_kind == "material") == component
    ]
    action = "comp" if component else "recs"
    grades = sorted({row.recipe.grade for row in offerable})
    available = [row for row in offerable if not grade or row.recipe.grade == grade]
    available.sort(key=lambda row: row.recipe.grade)
    page, pages, start = page_bounds(len(available), page, OFFERABLE_PAGE_SIZE)
    visible = available[start : start + OFFERABLE_PAGE_SIZE]
    prof_index = PROFESSION_IDS.index(profession_id)
    rows = [
        [
            _button(
                f"{recipe_emoji(row.recipe)} {row.recipe.output_name or row.recipe.name}",
                f"svc:rec:{recipe_token(row)}",
            )
        ]
        for row in visible
    ]
    suffix = f":{grade}" if grade else ""
    rows.append(page_nav(page, pages, lambda target: f"svc:{action}:{prof_index}:{target}{suffix}"))
    if len(grades) > 1:
        labels = tuple(REGION_NAMES.values())
        regions = [
            _button(f"🗺️ {labels[item - 1]}", f"svc:{action}:{prof_index}:0:{item}")
            for item in grades
            if item != grade
        ]
        if grade:
            regions.append(_button("🗺️ Todas as Regiões", f"svc:{action}:{prof_index}:0"))
        rows.extend(regions[start : start + 2] for start in range(0, len(regions), 2))
    if not available:
        listing = narrative("Nenhuma Receita disponível no seu nível de Ofício.")
    else:
        listing = "\n\n".join(_recipe_preview(row.recipe) for row in visible)
    return Screen(
        _html(
            f"{profession.emoji} <b>{escape(profession.name)}</b>",
            narrative(COMPONENT_TEXT if component else OFFERABLE_TEXT),
            field("📄", "Página", f"{page + 1}/{pages}") if pages > 1 else None,
            listing,
        ),
        IMAGE_KEY,
        _keyboard(*rows, *back_home(f"svc:prof:{prof_index}")),
        "HTML",
    )


def render_work_kind(profession_id: str) -> Screen:
    """Oferecer Serviço, escolha do tipo de trabalho."""
    profession = PROFESSION_BY_ID[profession_id]
    index = PROFESSION_IDS.index(profession_id)
    buttons = [
        _button("📜 Fabricar Receita", f"svc:recs:{index}"),
        _button("🧩 Componente", f"svc:comp:{index}"),
    ]
    buttons += [
        _button(f"{work.emoji} {work.title}", f"svc:work:{work.work_id}:{index}")
        for work in WORKS.values()
        if profession_id in work.professions
    ]
    text = {
        "artificer": KIND_ARTIFICER_TEXT,
        "alchemist": KIND_ALCHEMIST_TEXT,
        "blacksmith": KIND_MAKER_TEXT,
        "leatherworker": KIND_MAKER_TEXT,
        "jeweler": KIND_MAKER_TEXT,
    }.get(profession_id, KIND_TEXT)
    return Screen(
        _html(f"{profession.emoji} <b>{escape(profession.name)}</b>", narrative(text)),
        IMAGE_KEY,
        _keyboard(*column(*buttons), *back_home("svc:new")),
        "HTML",
    )


def render_work_price(
    work_id: str, profession_id: str, *, error: str | None = None
) -> Screen:
    work = WORKS[work_id]
    request = (
        f"{WORK_PRICE_TEXT[work_id]} Você atende todo Grau que o seu nível de Ofício alcança. "
        "Envie no chat o preço em Coroas que deseja cobrar, usando apenas números."
    )
    if work == TRANSMUTE:
        request = (
            f"O cliente traz {TRANSMUTE_RATIO} materiais e recebe 1 de outro tipo, do mesmo Grau. "
            "Envie no chat o preço em Coroas por cada material criado, usando apenas números."
        )
    return Screen(
        _html(f"{work.emoji} <b>{escape(work.title)}</b>", narrative(request), _warning(error)),
        IMAGE_KEY,
        _keyboard(*back_home(f"svc:prof:{PROFESSION_IDS.index(profession_id)}")),
        "HTML",
    )


MAKER_PIECE_TEXT = (
    "Escolha a peça que vai receber o trabalho. Ela continua com você; só aparecem as que este "
    "artesão sabe trabalhar."
)


def _piece_block(piece: WorkPiece) -> str:
    from asterion.bot.equipment_modification_ui import _forge_item_block

    return _forge_item_block(piece.view)


def render_work_pieces(offer: OfferView, pieces: Sequence[WorkPiece], page: int = 0) -> Screen:
    token = pack(offer.offer_id)
    page, pages, start = page_bounds(len(pieces), page, OFFERABLE_PAGE_SIZE)
    visible = pieces[start : start + OFFERABLE_PAGE_SIZE]
    rows = [
        [
            _button(
                f"{rarity_emoji(p.view.rarity)} {p.view.name}",
                f"svc:wp:{token}:{pack(p.item_id)}",
            )
        ]
        for p in visible
    ]
    rows.append(page_nav(page, pages, lambda target: f"svc:wi:{token}:{target}"))
    return Screen(
        _html(
            f"{offer.work.emoji} <b>{escape(offer.title)}</b>",
            narrative(MAKER_PIECE_TEXT if offer.work in PIECE_WORKS else PIECE_TEXT),
            field("📄", "Página", f"{page + 1}/{pages}") if pages > 1 else None,
            "\n\n".join(_piece_block(p) for p in visible)
            or narrative("Nenhum equipamento disponível para este trabalho."),
        ),
        IMAGE_KEY,
        _keyboard(*rows, *back_home(f"svc:shop:{pack(offer.shop_id)}")),
        "HTML",
    )


def render_remove_affinity(offer: OfferView, piece: WorkPiece) -> Screen:
    """Peça de 2 mãos com duas Runas: o cliente diz qual sai."""
    token, item = pack(offer.offer_id), pack(piece.item_id)
    rows = [
        [_button(f"🔮 {rune_title(family)}", f"svc:wx:{token}:{item}:{affinity}")]
        for affinity, family in piece.runes.items()
    ]
    return Screen(
        _html(
            "🔮 <b>Remover Runa</b>",
            narrative("Esta peça tem duas Runas. Escolha qual o artesão vai retirar."),
            _piece_block(piece),
        ),
        IMAGE_KEY,
        _keyboard(*rows, *back_home(f"svc:wi:{token}:0")),
        "HTML",
    )


def render_reroll_pick(offer: OfferView, piece: WorkPiece) -> Screen:
    token, item = pack(offer.offer_id), pack(piece.item_id)
    buttons = [
        _button(f"🎲 {name}", f"svc:wk:{token}:{item}:{index}")
        for index, (name, _value) in enumerate(piece.view.secondaries)
    ]
    return Screen(
        _html(
            "🎲 <b>Reroll</b>",
            narrative(
                "Escolha o atributo que o artesão vai trocar. O novo é sorteado entre os que "
                "combinam com a peça."
            ),
            _piece_block(piece),
        ),
        IMAGE_KEY,
        _keyboard(*column(*buttons), *back_home(f"svc:wi:{token}:0")),
        "HTML",
    )


def render_transmute_sources(offer: OfferView, sources, page: int = 0) -> Screen:
    token = pack(offer.offer_id)
    page, pages, start = page_bounds(len(sources), page, OFFERABLE_PAGE_SIZE)
    visible = sources[start : start + OFFERABLE_PAGE_SIZE]
    rows = [
        [_button(f"{material_emoji(name)} {name}", f"svc:wm:{token}:{position}")]
        for position, name, _owned in visible
    ]
    rows.append(page_nav(page, pages, lambda target: f"svc:wt:{token}:{target}"))
    listing = "\n".join(
        _named(material_emoji(name), name, str(owned)) for _p, name, owned in visible
    )
    return Screen(
        _html(
            "♻️ <b>Transmutar</b>",
            narrative(
                f"Escolha o material que você vai entregar. São {TRANSMUTE_RATIO} para cada 1 "
                "criado."
            ),
            listing or narrative("Você não tem materiais que este artesão possa transmutar."),
        ),
        IMAGE_KEY,
        _keyboard(*rows, *back_home(f"svc:shop:{pack(offer.shop_id)}")),
        "HTML",
    )


def render_transmute_targets(offer: OfferView, source: int) -> Screen:
    token = pack(offer.offer_id)
    grade, material_id = TRANSMUTABLE[source]
    name = MATERIAL_NAMES[material_id]
    buttons = [
        _button(
            f"{material_emoji(MATERIAL_NAMES[other])} {MATERIAL_NAMES[other]}",
            f"svc:wn:{token}:{source}:{position}",
        )
        for position, (other_grade, other) in enumerate(TRANSMUTABLE)
        if other_grade == grade and position != source
    ]
    return Screen(
        _html(
            "♻️ <b>Transmutar</b>",
            narrative(
                "Agora escolha o que o artesão vai criar. Só aparecem materiais do mesmo Grau."
            ),
            _named("🧱", "Entrega", name),
        ),
        IMAGE_KEY,
        _keyboard(*column(*buttons), *back_home(f"svc:wt:{token}:0")),
        "HTML",
    )


def render_transmute_quantity(offer: OfferView, source: int, target: int) -> Screen:
    token = pack(offer.offer_id)
    base = f"svc:wq:{token}:{source}:{target}"
    given = MATERIAL_NAMES[TRANSMUTABLE[source][1]]
    got = MATERIAL_NAMES[TRANSMUTABLE[target][1]]
    return Screen(
        _html(
            "♻️ <b>Transmutar</b>",
            narrative("Escolha quantos quer receber."),
            "\n".join(
                (
                    _named("🧱", "Entrega", f"{TRANSMUTE_RATIO} {given} por 1"),
                    _named("🟫", "Recebe", got),
                )
            ),
        ),
        IMAGE_KEY,
        _keyboard(
            [_button("1", f"{base}:1"), _button("5", f"{base}:5"), _button("Tudo", f"{base}:a")],
            *back_home(f"svc:wm:{token}:{source}"),
        ),
        "HTML",
    )


def render_enchant_mode(offer: OfferView, piece: WorkPiece) -> Screen:
    token, item = pack(offer.offer_id), pack(piece.item_id)
    return Screen(
        _html(
            "✨ <b>Encantar</b>",
            narrative(
                "Você pode aplicar um Encantamento que já carrega, ou pedir que o artesão crie um "
                "com os seus materiais e aplique na hora."
            ),
            "\n".join(
                (
                    _piece_block(piece),
                    field("✨", "Encantamento Atual", piece.enchantment or "Nenhum"),
                )
            ),
        ),
        IMAGE_KEY,
        _keyboard(
            [_button("🎒 Usar da bolsa", f"svc:wb:{token}:{item}")],
            [_button("📜 Criar e aplicar", f"svc:wc:{token}:{item}")],
            *back_home(f"svc:wi:{token}:0"),
        ),
        "HTML",
    )


def render_work_options(
    offer: OfferView,
    piece: WorkPiece,
    options: Sequence[WorkOption],
    *,
    create: bool = False,
    affinity: str = "A",
    page: int = 0,
) -> Screen:
    token, item = pack(offer.offer_id), pack(piece.item_id)
    work = offer.work
    enchanting = work == ENCHANT
    if not enchanting:
        text = (
            "Estas são as Runas da sua bolsa que se encaixam nesta peça. Escolha qual o artesão "
            "vai instalar."
        )
        head = field(
            "🔮",
            "Runa Instalada",
            rune_title(piece.runes[affinity]) if affinity in piece.runes else "Nenhuma",
        )
        empty = "Você não carrega nenhuma Runa que este artesão possa instalar nesta peça."
    else:
        text = (
            "Estes são os Encantamentos que o artesão consegue criar para esta peça. Escolha um: "
            "os materiais saem da sua bolsa."
            if create
            else "Estes são os Encantamentos da sua bolsa que o artesão pode aplicar nesta peça."
        )
        head = field("✨", "Encantamento Atual", piece.enchantment or "Nenhum")
        empty = "Nenhum Encantamento disponível para esta peça com este artesão."
    page, pages, start = page_bounds(len(options), page, OFFERABLE_PAGE_SIZE)
    rows = []
    for index, option in enumerate(options[start : start + OFFERABLE_PAGE_SIZE], start=start):
        name = option.family if enchanting else rune_title(option.family)
        if not enchanting:
            data = f"svc:wr:{token}:{item}:{affinity}:{index}"
        else:
            data = f"svc:{'wcp' if create else 'wbp'}:{token}:{item}:{index}"
        rows.append(
            [_button(f"{rarity_emoji(option.rarity)} {name} · {roman(option.grade)}", data)]
        )
    if not enchanting:
        nav = lambda target: f"svc:wa:{token}:{item}:{affinity}:{target}"  # noqa: E731
    else:
        nav = lambda target: f"svc:{'wc' if create else 'wb'}:{token}:{item}:{target}"  # noqa: E731
    rows.append(page_nav(page, pages, nav))
    if not enchanting and len(piece.affinities) > 1:
        other = "B" if affinity == "A" else "A"
        rows.append([_button(f"Afinidade {other}", f"svc:wa:{token}:{item}:{other}:0")])
    return Screen(
        _html(
            f"{work.emoji} <b>{escape(work.title)}</b>",
            narrative(text),
            "\n".join((_piece_block(piece), head)),
            None if options else narrative(empty),
        ),
        IMAGE_KEY,
        _keyboard(
            *rows, *back_home(f"svc:wp:{token}:{item}" if enchanting else f"svc:wi:{token}:0")
        ),
        "HTML",
    )


def _provider(artisan_class, guild_tag, name, profession_id, level) -> str:
    """``🪄 **Nome** · `Prestador``` e ``⚙️ **Artífice** · `Nv. 12```."""
    from asterion.bot.world_ui import CLASS_EMOJI

    profession = PROFESSION_BY_ID[profession_id]
    shown = f"[{guild_tag}] {name}" if guild_tag else name
    first = f"{CLASS_EMOJI.get(artisan_class or '', '👤')} <b>{escape(shown)}</b> · "
    first += "<code>Prestador</code>"
    second = f"{profession.emoji} <b>{escape(profession.name)}</b>"
    if level is not None:
        second += f" · <code>Nv. {level}</code>"
    return f"{first}\n{second}"


def _named(emoji: str, name: str, value: str) -> str:
    return f"{emoji} <b>{escape(name)}</b> · <code>{escape(value)}</code>"


def _materials_block(ingredients) -> str:
    lines = "\n".join(
        _named(material_emoji(item.name), item.name, str(item.required)) for item in ingredients
    )
    return f"📦 <b>Materiais Necessários</b>\n\n{lines}"


_WORK_HIRE_TEXT = {
    "bag_rune": (
        "Você está contratando um Serviço oferecido por outro aventureiro. Confira o prestador e "
        "o trabalho antes de confirmar. A peça e o pagamento serão validados novamente no momento "
        "da contratação."
    ),
    "remove": (
        "A Runa sai da peça e volta para a sua bolsa. Confira o prestador e o trabalho antes de "
        "confirmar."
    ),
    "bag": "Confira o Encantamento antes de confirmar. Se a peça já tiver um, ele será destruído.",
    "create": (
        "O artesão cria o Encantamento com os seus materiais e aplica na peça. Se a peça já tiver "
        "um, ele será destruído."
    ),
}


def render_work_preview(preview: WorkPreview) -> Screen:
    if preview.lines:
        return _render_upgrade_preview(preview)
    enchanting = preview.work == ENCHANT
    key = "bag_rune" if preview.mode == "bag" and not enchanting else preview.mode
    grade = f"Grau {roman(preview.thing_grade)}"
    offer = [
        _named("⚒️", preview.piece_name, f"Nv. {preview.piece_level}"),
        _named("✨" if enchanting else "🔮", preview.thing_name, grade),
        _named("🪙", "Preço", _crowns(preview.price)),
    ]
    if preview.mode == "create":
        offer.append(_named("🪙", "Taxa da Receita", _crowns(preview.recipe_cost)))
    return Screen(
        _html(
            "✨ <b>Contratar Serviço</b>",
            narrative(_WORK_HIRE_TEXT[key]),
            _provider(
                preview.artisan_class,
                preview.artisan_guild_tag,
                preview.artisan_name,
                preview.profession_id,
                preview.profession_level,
            ),
            "\n".join(offer),
            _materials_block(preview.ingredients) if preview.ingredients else None,
        ),
        IMAGE_KEY,
        _keyboard(
            [_button("✅ Contratar", f"svc:cf:{pack(preview.order_id)}")],
            *back_home(f"svc:shop:{pack(preview.shop_id)}"),
        ),
        "HTML",
    )


_UPGRADE_HIRE_TEXT = {
    "enhance": (
        "O artesão sobe a peça em uma etapa, sempre com sucesso. Os Fragmentos saem da sua bolsa."
    ),
    "reroll": (
        "O atributo escolhido sai da peça e outro entra no lugar. Depois de confirmar não há volta."
    ),
    "elevate": (
        "A peça sobe de raridade, ganha 1 atributo secundário e mantém o que já tinha. Sempre dá "
        "certo."
    ),
    "transmute": "Os materiais entregues são consumidos e não voltam.",
}


def _render_upgrade_preview(preview: WorkPreview) -> Screen:
    profession_id = preview.profession_id
    offer = []
    if preview.mode != "transmute":
        offer.append(_named("⚒️", preview.piece_name, f"Nv. {preview.piece_level}"))
    offer += [_named(emoji, name, value) for emoji, name, value in preview.lines]
    if preview.mode != "transmute":
        offer.append(_named("🪙", "Taxa da Forja", _crowns(preview.recipe_cost)))
    offer.append(_named("🪙", "Preço", _crowns(preview.price)))
    materials = None
    if preview.materials:
        materials = "📦 <b>Materiais Necessários</b>\n\n" + "\n".join(
            _named(material_emoji(name), name, str(quantity))
            for name, quantity in preview.materials
        )
    return Screen(
        _html(
            "✨ <b>Contratar Serviço</b>",
            narrative(_UPGRADE_HIRE_TEXT[preview.mode]),
            _provider(
                preview.artisan_class,
                preview.artisan_guild_tag,
                preview.artisan_name,
                profession_id,
                preview.profession_level,
            ),
            "\n".join(offer),
            materials,
        ),
        IMAGE_KEY,
        _keyboard(
            [_button("✅ Contratar", f"svc:cf:{pack(preview.order_id)}")],
            *back_home(f"svc:shop:{pack(preview.shop_id)}"),
        ),
        "HTML",
    )


def recipe_card(recipe: RecipeDefinition) -> list[str | None]:
    """Ficha do item da Receita no padrão da Mochila (v1.35): título, descrição em itálico e
    dados. Atributos numéricos não aparecem: nascem só quando o item é criado."""
    from asterion.bot.professions_ui import _own_description, recipe_level_line
    from asterion.bot.recipe_texts import RECIPE_TEXTS
    from asterion.domain.weapon_proficiency import weapon_proficiency_label

    description, _tipo = RECIPE_TEXTS.get(recipe.name, ("", ""))
    description = _own_description(recipe) or description
    level = recipe_level_line(recipe)
    facts = [*([level] if level else []), field("✨", "Grau", roman(recipe.grade))]
    if rarity := rarity_name(recipe.rarity):
        facts.append(field(rarity_emoji(rarity), "Raridade", rarity))
    facts.append(field("📦", "Quantidade", "1"))
    if recipe.output_kind == "equipment":
        weapon = weapon_definition(weapon_type_id_for_recipe(recipe.recipe_id))
        if weapon is not None:
            hands = {"1 mão": "1 Mão", "2 mãos": "2 Mãos"}.get(
                weapon.handedness_label, weapon.handedness_label
            )
            facts.append(field("✋", "Empunhadura", hands))
            if proficiency := weapon_proficiency_label(weapon):
                facts.append(field("🎓", "Proficiência", proficiency.split(" · ")[-1]))
    else:
        facts.append(field("🏷️", "Tipo", recipe_type(recipe)[1]))
    return [
        f"{recipe_emoji(recipe)} <b>{escape(recipe.output_name or recipe.name)}</b>",
        narrative(description) if description else None,
        "\n".join(facts),
    ]


def render_recipe_offer(recipe_index: int, *, error: str | None = None) -> Screen:
    """Receita escolhida: abre direto o preço (v1.35), com a ficha do item e as instruções
    em itálico. O erro de preço substitui o pedido."""
    recipe = RECIPE_DEFINITIONS[recipe_index]
    request = (
        (narrative(SET_PRICE_TEXT), _warning(error)) if error else (narrative(OFFER_PRICE_PROMPT),)
    )
    return Screen(
        _html(*recipe_card(recipe), *request),
        IMAGE_KEY,
        _keyboard(*back_home(f"svc:prof:{PROFESSION_IDS.index(recipe.profession_id)}")),
        "HTML",
    )


def render_price_request(
    recipe_index: int | None = None,
    row: OfferView | None = None,
    *,
    error: str | None = None,
) -> Screen:
    """Pede o preço na própria tela: Editar Preço (com ``row``) ou novo Serviço."""
    if row is None:
        return render_recipe_offer(recipe_index, error=error)
    return Screen(
        _html(
            "✏️ <b>Editar Preço</b>",
            narrative(EDIT_PRICE_TEXT),
            service_block(row),
            _warning(error) or EDIT_PRICE_PROMPT,
        ),
        IMAGE_KEY,
        _keyboard(*back_home("svc:mine")),
        "HTML",
    )


def render_own_offer(row: OfferView) -> Screen:
    """Detalhe de um Serviço seu: o mesmo bloco que o cliente vê."""
    return Screen(
        _html(
            f"🛠️ <b>{escape(row.title)}</b>",
            narrative(PUBLIC_SERVICES_TEXT),
            service_block(row),
        ),
        IMAGE_KEY,
        _keyboard(*back_home("svc:mine")),
        "HTML",
    )


def render_confirm_cancel(row: OfferView) -> Screen:
    """Remover Serviço: mesma forma do Remover Anúncio."""
    token = pack(row.offer_id)
    return Screen(
        _html(
            "🚫 <b>Remover Serviço</b>",
            service_block(row),
            "⚠️ Para mudar a Receita, remova o Serviço e ofereça outro.",
        ),
        IMAGE_KEY,
        _keyboard(
            [_button("✅ Remover", f"svc:xok:{token}"), _button("❌ Cancelar", "svc:mine")],
            *back_home("svc:mine"),
        ),
        "HTML",
    )


def render_shop_services(view: ShopServicesView, notice: str | None = None) -> Screen:
    """Serviços de outra Loja, visão do cliente (Fase C3 §11)."""
    offers = () if view.is_owner else view.offers
    rows = [
        [_button(f"{service_emoji(row)} {row.title}", f"svc:o:{pack(row.offer_id)}")]
        for row in offers
    ]
    blocks = "\n\n".join(service_block(row) for row in offers)
    return Screen(
        _html(
            f"🛠️ <b>Serviços de {escape(view.shop_name)}</b>",
            narrative(PUBLIC_SERVICES_TEXT),
            blocks or narrative(NO_SHOP_SERVICES),
            _warning(notice),
        ),
        IMAGE_KEY,
        _keyboard(*rows, *back_home(f"mkt:shop:{pack(view.shop_id)}")),
        "HTML",
    )


HIRE_TEXT = (
    "Você está contratando um Serviço oferecido por outro aventureiro. Confira o prestador, o "
    "Ofício, o nível e os requisitos da oferta antes de confirmar. Os materiais e o pagamento "
    "serão validados novamente no momento da contratação."
)


def render_order_preview(preview: OrderPreview) -> Screen:
    """Contratar Serviço (MD §7): prestador, Ofício, oferta e materiais necessários."""
    recipe = preview.recipe
    kind_emoji, kind_label = SERVICE_KINDS.get(recipe.output_kind, ("🛠️", "Serviço"))
    offer = [
        _named(kind_emoji, preview.title, kind_label),
        _named("🪙", "Preço", _crowns(preview.price)),
        _named("🪙", "Taxa da Receita", _crowns(preview.recipe_cost)),
    ]
    if preview.offer_expires_at is not None:
        offer.append(_named("⏳", "Duração", days_left(preview.offer_expires_at)))
    back = f"svc:shop:{pack(preview.shop_id)}" if preview.shop_id else "mkt:root"
    return Screen(
        _html(
            "✨ <b>Contratar Serviço</b>",
            narrative(HIRE_TEXT),
            _provider(
                preview.artisan_class,
                preview.artisan_guild_tag,
                preview.artisan_name,
                recipe.profession_id,
                preview.profession_level,
            ),
            "\n".join(offer),
            _materials_block(preview.ingredients),
        ),
        IMAGE_KEY,
        _keyboard(
            [_button("✅ Contratar", f"svc:cf:{pack(preview.order_id)}")],
            *back_home(back),
        ),
        "HTML",
    )


def _done_text(result: OrderResult) -> str:
    payload = result.output_payload
    thing, piece = payload.get("thing_name", ""), payload.get("piece_name", "")
    if result.work is None:
        if result.recipe.output_kind == "material":
            return (
                f"O preparo ficou pronto: {result.title} saiu da bancada do artesão direto para "
                "a sua bolsa."
            )
        return f"O trabalho está pronto: {result.title} saiu da bancada do artesão para você."
    if result.work == ENHANCE:
        return (
            f"O artesão temperou {piece} até {thing} e devolveu a peça mais firme do que recebeu."
        )
    if result.work == REROLL:
        new = payload.get("new_attribute", "")
        return f"O artesão reforjou o detalhe de {piece}. Onde havia {thing} agora há {new}."
    if result.work.work_id == "work.elevate":
        return (
            f"{piece} saiu da bigorna como peça de raridade {thing}, com as Runas e o "
            "Encantamento no lugar."
        )
    if result.work == TRANSMUTE:
        return f"O artesão desfez a matéria e a refez: {thing} já está na sua bolsa."
    if result.work.work_id == "work.rune_install":
        return (
            f"O artesão assentou {thing} em {piece} e devolveu a peça às suas mãos. A Runa já "
            "responde a partir de agora."
        )
    if result.work.work_id == "work.rune_remove":
        return (
            f"O artesão soltou {thing} de {piece} sem quebrar a marca. A peça continua sua e a "
            "Runa voltou para a bolsa."
        )
    return (
        f"{thing} agora percorre {piece}. O artesão terminou a gravação e devolveu o equipamento "
        "a você."
    )


def render_order_done(result: OrderResult) -> Screen:
    facts = []
    if result.item_level is not None and result.work is None:
        facts.append(_named("⭐", "Nível", str(result.item_level)))
    facts.append(_named("🪙", "Total Pago", _crowns(result.price + result.recipe_cost)))
    if result.work == REROLL:
        facts.insert(
            0, _named("🎯", "Novo Atributo", result.output_payload.get("new_attribute", ""))
        )
    if result.work is None or result.work in (TRANSMUTE, WORKS["work.rune_remove"]):
        facts.append(_named("🎒", "Destino", result.delivery))
    return Screen(
        _html("✅ <b>Serviço Concluído</b>", narrative(_done_text(result)), "\n".join(facts)),
        IMAGE_KEY,
        _keyboard(*back_home("mkt:mine")),
        "HTML",
    )


def service_notice(result: OrderResult) -> str:
    if result.work is None:
        done = f"Fabricou {result.title}"
    else:
        verb = {
            "work.rune_install": "Instalou Runa",
            "work.rune_remove": "Removeu Runa",
            "work.enchant": "Encantou uma peça",
            "work.enhance": "Aprimorou uma peça",
            "work.reroll": "Fez Reroll",
            "work.elevate": "Elevou uma peça",
            "work.transmute": "Transmutou materiais",
        }[result.work.work_id]
        done = verb
    return (
        f"🛠️ {done} para {result.client_name}. Recebeu {_crowns(result.net)} "
        f"(taxa {_crowns(result.fee)})"
    )
