"""Telas de Ofícios: Edran, o Mestre das Mãos (ASTERION_OFICIOS_FLUXO_COMPLETO.md).

Os textos, botões e emojis seguem o arquivo de fluxo aprovado. Bloqueios (local, atividade,
Coroas, Receita indisponível) não ganham linha na tela: viram pop-up ao tocar o botão.
"""

from html import escape

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.crafting import (
    CraftPreviewView,
    IngredientPreview,
    RecipeView,
)
from asterion.application.professions import (
    ProfessionChangePreview,
    ProfessionHomeView,
    ProfessionProgress,
)
from asterion.bot.asset_catalog import npc_key
from asterion.bot.creation_ui import Screen
from asterion.bot.inventory_ui import page_buttons, page_slice
from asterion.domain.consumables import definition as consumable_definition
from asterion.domain.professions import (
    PROFESSION_BY_ID,
    PROFESSION_IDS,
    RECIPE_DEFINITIONS,
    ProfessionSlot,
    RecipeDefinition,
    slot_cap,
)
from asterion.domain.road import rune_potency

EDRAN = "⚒️ Edran, o Mestre das Mãos"
EDRAN_NAME = "Edran, o Mestre das Mãos"
RETURN = "↩️ Retornar"
# Ofícios fica no Refúgio do Ocaso (Contrato Mestre de Telas UI v1.0.0 §7).
EXIT_CALLBACK = "refuge:local"

# Frase do detalhe de cada Ofício. Ferreiro e Artífice vêm do arquivo de fluxo;
# Alquimista, Curteiro e Joalheiro foram aprovados pelo autor em 2026-11-29.
PROFESSION_DESCRIPTIONS = {
    "blacksmith": (
        "O Ferreiro trabalha o metal para transformar materiais brutos em armas e armaduras "
        "capazes de acompanhar uma longa jornada."
    ),
    "artificer": (
        "O Artífice trabalha com técnicas de precisão, criando e manipulando Runas e "
        "Encantamentos para aprimorar aquilo que já existe."
    ),
    "alchemist": (
        "O Alquimista combina reagentes e essências para preparar Consumíveis capazes de "
        "sustentar o aventureiro nos momentos mais difíceis da jornada."
    ),
    "leatherworker": (
        "O Curteiro trabalha couro e fibras para confeccionar Armaduras leves, resistentes o "
        "bastante para acompanhar longas marchas."
    ),
    "jeweler": (
        "O Joalheiro lapida pedras e metais preciosos para criar Acessórios que reforçam aquilo "
        "que o aventureiro já carrega consigo."
    ),
}

# Ícone da Receita na lista e no detalhe. ⚔️/🛡️/🧤/🧶 vêm do arquivo de fluxo; os demais
# seguem os ícones de slot do Inventário.
_RECIPE_SLOT_ICON = {
    "Principal": "⚔️",
    "2H": "⚔️",
    "Secundária": "⚔️",
    "Torso": "🛡️",
    "Mãos": "🧤",
    "Cabeça": "🪖",
    "Pés": "🥾",
    "Acessório": "💍",
    "Artefato": "🧿",
}
_RECIPE_KIND_ICON = {"enchantment": "🧶", "rune": "🔷", "consumable": "🧪"}

# Filtros da lista de Receitas: "all" ou o índice do Ofício em PROFESSION_IDS.
FILTER_ALL = "all"


def _button(label: str, callback: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(text=label, callback_data=callback)


def _markup(rows: list[list[InlineKeyboardButton]]) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=rows)


def _money(value: int) -> str:
    return f"{value:,}".replace(",", ".")


def _code(value: str) -> str:
    return f"<code>{escape(value)}</code>"


def _profession_label(profession_id: str) -> str:
    item = PROFESSION_BY_ID[profession_id]
    return f"{item.emoji} {item.name}"


def _npc_line(line: str) -> str:
    """Decisão do autor 2026-11-29: título de Edran em negrito e fala em itálico."""
    if line == EDRAN:
        return f"<b>{line}</b>"
    if line.startswith("— "):
        return f"<i>{line}</i>"
    return line


def _screen(lines: list[str], rows, image_key: str = "character") -> Screen:
    text = "\n".join(_npc_line(line) for line in lines)
    if image_key == "character" and EDRAN_NAME in text:
        image_key = npc_key("edran vhalor")
    return Screen(text, image_key, _markup(rows), parse_mode="HTML")


def _index(profession_id: str) -> int:
    return PROFESSION_IDS.index(profession_id)


def _choice_rows(options: tuple[str, ...], callback) -> list[list[InlineKeyboardButton]]:
    """4 opções em grade 2 × 2; nos demais casos, uma abaixo da outra."""
    buttons = [_button(_profession_label(item), callback(item)) for item in options]
    if len(buttons) == 4:
        return [buttons[0:2], buttons[2:4]]
    return [[button] for button in buttons]


# --- Entrada -------------------------------------------------------------------------------


def render_profession_home(view: ProfessionHomeView) -> Screen:
    """Primeiro acesso mostra a conversa de Edran; depois, o Hub direto."""
    if view.configured and view.primary is not None and view.secondary is not None:
        return render_profession_hub(view.primary, view.secondary)
    return render_edran_intro()


def render_edran_intro() -> Screen:
    lines = [
        EDRAN,
        "",
        "O homem ergue os olhos quando você se aproxima. Suas mãos carregam as marcas de anos "
        "trabalhando metal, couro, pedra e ferramentas.",
        "",
        "— Vejo que chegou até aqui com as próprias mãos. Isso já é alguma coisa.",
        "",
        "Edran apoia uma ferramenta sobre a bancada e observa você por alguns instantes.",
        "",
        "— Mas um aventureiro logo aprende que nem tudo se resolve com uma espada. Há quem "
        "transforme ferro em armas, quem trabalhe com runas, quem prepare misturas… Cada ofício "
        "exige paciência, prática e mãos dispostas a aprender.",
        "",
        "Ele aponta para as ferramentas espalhadas pela oficina.",
        "",
        "— Então, antes de colocar suas mãos no trabalho, escolha aquilo que deseja aprender.",
    ]
    rows = [
        [_button("📜 Escolher Ofícios", "prof:init")],
        [_button(RETURN, EXIT_CALLBACK)],
    ]
    return _screen(lines, rows)


# --- Primeiro acesso: escolha ----------------------------------------------------------------


def render_choose_primary() -> Screen:
    lines = [
        EDRAN,
        "",
        "— Em Asterion, você pode escolher um caminho para dominar e outro para acompanhar sua "
        "jornada. O primeiro será sua especialidade principal. O segundo, uma habilidade "
        "complementar.",
        "",
        "Edran caminha lentamente pela oficina, passando os dedos pelas ferramentas enquanto "
        "observa cada uma delas.",
        "",
        "— Comecemos pelo principal. Este será o ofício que você terá mais tempo para dominar.",
    ]
    rows = [
        [_button(_profession_label(item), f"prof:ip:{_index(item)}")] for item in PROFESSION_IDS
    ]
    rows.append([_button(RETURN, "prof:root")])
    return _screen(lines, rows)


def _detail_lines(profession_id: str, cap_label: str, cap: int) -> list[str]:
    item = PROFESSION_BY_ID[profession_id]
    return [
        f"<b>{item.emoji} {escape(item.name)}</b>",
        "",
        f"<i>{escape(PROFESSION_DESCRIPTIONS[profession_id])}</i>",
        "",
        f"{item.emoji} <b>Especialidade</b> · {_code(item.descriptor)}",
        f"📈 <b>Inicial</b> · {_code('Nv. 1')}",
        f"🏅 <b>{cap_label}</b> · {_code(f'Nv. {cap}')}",
    ]


def render_primary_detail(primary_index: int) -> Screen:
    profession_id = PROFESSION_IDS[primary_index]
    lines = _detail_lines(profession_id, "Limite Principal", slot_cap(ProfessionSlot.PRIMARY))
    rows = [
        [_button("✅ Escolher Principal", f"prof:p:{primary_index}")],
        [_button(RETURN, "prof:init")],
    ]
    return _screen(lines, rows)


def render_choose_secondary(primary_index: int) -> Screen:
    lines = [
        EDRAN,
        "",
        "— Uma boa escolha. Mas não precisa limitar suas mãos a um único caminho. Escolha agora "
        "uma segunda especialidade. Ela poderá acompanhar sua jornada e complementar aquilo que "
        "você aprenderá como principal.",
    ]
    options = tuple(item for index, item in enumerate(PROFESSION_IDS) if index != primary_index)
    rows = _choice_rows(options, lambda item: f"prof:is:{primary_index}:{_index(item)}")
    rows.append([_button("↩️ Voltar", f"prof:ip:{primary_index}")])
    return _screen(lines, rows)


def render_secondary_detail(primary_index: int, secondary_index: int) -> Screen:
    profession_id = PROFESSION_IDS[secondary_index]
    lines = _detail_lines(profession_id, "Limite Secundário", slot_cap(ProfessionSlot.SECONDARY))
    rows = [
        [_button("✅ Escolher Secundário", f"prof:s:{primary_index}:{secondary_index}")],
        [_button(RETURN, f"prof:p:{primary_index}")],
    ]
    return _screen(lines, rows)


def render_confirm_initial(primary_index: int, secondary_index: int) -> Screen:
    primary = PROFESSION_BY_ID[PROFESSION_IDS[primary_index]]
    secondary = PROFESSION_BY_ID[PROFESSION_IDS[secondary_index]]
    lines = [
        "<b>⚒️ Ofícios</b>",
        "",
        "— Você está prestes a iniciar seu caminho entre os artesãos de Asterion. A escolha "
        "inicial não possui custo.",
        "",
        f"{primary.emoji} Ofício Principal · {escape(primary.name)}",
        f"📈 {escape(primary.descriptor)} · Nv. 1",
        "",
        f"{secondary.emoji} Ofício Secundário · {escape(secondary.name)}",
        f"📈 {escape(secondary.descriptor)} · Nv. 1",
    ]
    rows = [
        [_button("✅ Confirmar Escolha", f"prof:c:{primary_index}:{secondary_index}")],
        [_button(RETURN, f"prof:is:{primary_index}:{secondary_index}")],
    ]
    return _screen(lines, rows)


def _hub_rows() -> list[list[InlineKeyboardButton]]:
    return [
        [
            _button("📚 Receitas", f"craft:list:{FILTER_ALL}:0"),
            _button("🔄 Trocar Ofícios", "prof:change"),
        ],
        [_button(RETURN, EXIT_CALLBACK)],
    ]


def render_after_initial_choice() -> Screen:
    lines = [
        EDRAN,
        "",
        "— Então está decidido. Cuide bem das suas ferramentas e não tenha pressa para dominar "
        "aquilo que escolheu.",
        "",
        "Edran pega novamente a ferramenta que havia deixado sobre a bancada e volta ao "
        "trabalho, golpeando o metal com movimentos firmes e precisos.",
        "",
        "— Quando quiser aprender algo novo ou mudar seu caminho, sabe onde me encontrar.",
    ]
    return _screen(lines, _hub_rows())


# --- Hub -------------------------------------------------------------------------------------


def render_profession_hub(primary: ProfessionProgress, secondary: ProfessionProgress) -> Screen:
    first = PROFESSION_BY_ID[primary.profession_id]
    second = PROFESSION_BY_ID[secondary.profession_id]
    lines = [
        f"<b>{EDRAN}</b>",
        "",
        "<i>Os caminhos de Asterion são cheios de coisas que precisam ser feitas, reparadas e "
        "transformadas. Continue aprimorando seus Ofícios, descubra novas Receitas ou escolha "
        "um novo caminho quando chegar o momento.</i>",
        "",
        f"{first.emoji} <b>Ofício Principal</b> · {_code(first.name)}",
        f"📈 {escape(first.descriptor)} · {_code(f'Nv. {primary.level}')}",
        "",
        f"{second.emoji} <b>Ofício Secundário</b> · {_code(second.name)}",
        f"📈 {escape(second.descriptor)} · {_code(f'Nv. {secondary.level}')}",
    ]
    return _screen(lines, _hub_rows())


# --- Receitas --------------------------------------------------------------------------------


def recipe_icon(recipe: RecipeDefinition) -> str:
    if recipe.output_kind == "equipment":
        return _RECIPE_SLOT_ICON.get(recipe.output_slot or "", "⚔️")
    return _RECIPE_KIND_ICON.get(recipe.output_kind, "📜")


def filter_label(active_filter: str) -> str:
    if active_filter == FILTER_ALL:
        return "Todos"
    return PROFESSION_BY_ID[PROFESSION_IDS[int(active_filter)]].name


def render_recipe_list(
    active_professions: tuple[str, ...],
    recipes: tuple[RecipeDefinition, ...],
    active_filter: str,
    page: int,
) -> Screen:
    """Lista única de Receitas conhecidas, com filtro por Ofício como no Inventário."""
    if active_filter != FILTER_ALL:
        profession_id = PROFESSION_IDS[int(active_filter)]
        recipes = tuple(item for item in recipes if item.profession_id == profession_id)
    page, pages, _start, visible = page_slice(recipes, page)
    lines = [
        "📚 Receitas",
        "",
        "Consulte as Receitas que você descobriu e produza os itens que estiverem disponíveis "
        "para seus Ofícios.",
        "",
        f"🔎 Filtro · {filter_label(active_filter)}",
        f"📄 Página · {page + 1}/{pages}",
    ]
    if visible:
        lines.append("")
        lines.extend(f"{recipe_icon(item)} {escape(item.name)}" for item in visible)
    rows = [
        [
            _button(
                f"{recipe_icon(item)} {item.name}",
                f"craft:r:{RECIPE_DEFINITIONS.index(item)}:{active_filter}:{page}",
            )
        ]
        for item in visible
    ]
    rows.extend(page_buttons(page, pages, f"craft:list:{active_filter}"))
    # Mesma lógica do Inventário: o filtro ativo não tem botão; os demais em duas colunas.
    filters = [
        (str(_index(item)), _profession_label(item)) for item in active_professions
    ] + [(FILTER_ALL, "📚 Todos")]
    buttons = [
        _button(label, f"craft:list:{key}:0") for key, label in filters if key != active_filter
    ]
    rows.extend(buttons[start : start + 2] for start in range(0, len(buttons), 2))
    rows.append([_button(RETURN, "prof:root")])
    return _screen(lines, rows, "crafting")


def _material_lines(ingredients: tuple[IngredientPreview, ...]) -> list[str]:
    return [f"🧱 {escape(item.name)} · {item.owned}/{item.required}" for item in ingredients]


def render_recipe_detail(view: RecipeView, active_filter: str, page: int) -> Screen:
    recipe = view.recipe
    profession = PROFESSION_BY_ID[recipe.profession_id]
    recipe_index = RECIPE_DEFINITIONS.index(recipe)
    lines = [
        f"{recipe_icon(recipe)} {escape(recipe.name)}",
        "",
        escape(recipe.description),
        "",
        f"{profession.emoji} Ofício · {escape(profession.name)}",
        f"🔓 Requisito · Nv. {recipe.required_level}",
        "",
        "📜 Materiais Necessários",
        "",
        *_material_lines(view.ingredients),
    ]
    rows = [
        [_button("🛠️ Criar", f"craft:pv:{recipe_index}:{active_filter}:{page}")],
        [_button(RETURN, f"craft:list:{active_filter}:{page}")],
    ]
    return _screen(lines, rows, "crafting")


def craft_block_reason(reason: str | None) -> str:
    """Motivo do pop-up quando a Receita não pode ser criada agora."""
    return {
        "profession_inactive": "Ofício Inativo",
        "profession_level": "Requisito de Ofício",
        "character_level": "Requisito de Nível",
        "wrong_location": "Local Inapropriado",
        "foreground": "Indisponível durante a atividade",
        "delivery_blocked": "Entregas pendentes",
        "inventory_full": "Inventário Cheio",
        "materials": "Materiais Insuficientes",
        "crowns": "Coroas Insuficientes",
        "requires_equipment": "Aplicação pelo detalhe do Equipamento",
    }.get(reason or "", "Receita indisponível")


def _ingredient_lines(ingredients: tuple[IngredientPreview, ...]) -> list[str]:
    lines = []
    for ingredient in ingredients:
        lines.append(f"{escape(ingredient.name)} · {ingredient.owned}/{ingredient.required}")
        if ingredient.consumed_stacks:
            consumption = []
            for stack_id, quantity, bound in ingredient.consumed_stacks:
                suffix = " · Vinculado" if bound else " · Negociável"
                location = "Armazém" if stack_id.startswith("warehouse:") else "Inventário"
                consumption.append(f"{quantity} · {location}{suffix}")
            lines.append("  Consumir · " + ", ".join(consumption))
    return lines


def render_craft_preview(view: CraftPreviewView, active_filter: str, page: int) -> Screen:
    """Prévia já existente da Criação (GDD §27.2): stacks consumidos, custo, destino e bind."""
    recipe = view.recipe
    recipe_index = RECIPE_DEFINITIONS.index(recipe)
    item_name = recipe.output_name or recipe.name
    lines = ["🛠️ Criação · Preview", "", escape(item_name)]
    if recipe.rarity:
        output_label = {
            "equipment": recipe.output_slot or "Equipamento",
            "rune": "Runa",
            "enchantment": "Encantamento",
        }.get(recipe.output_kind, "Consumível")
        lines.append(f"{recipe.rarity} · {escape(output_label)}")
    if view.item_level is not None:
        lines.append(f"📈 Nível do Item · {view.item_level}")
    if recipe.output_kind == "rune":
        potency = rune_potency(recipe.output_family or "Brasa", recipe.rarity or "Rara")
        lines.append(
            f"🔷 Família · {escape(recipe.output_family or '')} · Grau I · {escape(potency)}"
        )
    elif recipe.output_kind == "consumable":
        item = consumable_definition(recipe.output_id or "")
        if item is not None:
            lines.append(f"🧪 Grau {item.grade}")
    lines.extend(["", "🧱 Materiais", *_ingredient_lines(view.ingredients)])
    lines.extend(
        [
            f"🪙 Coroas · {_money(view.crown_cost)}",
            f"🎒 Destino · {escape(view.delivery)}",
        ]
    )
    if recipe.output_kind in {"equipment", "rune"}:
        lines.append("🔗 Vinculado" if view.result_bound else "🔓 Negociável")
    if recipe.output_kind == "equipment":
        lines.append("✨ Secundários · Gerados uma vez ao confirmar")
    rows = [
        [_button("Criar", f"craft:cf:{view.receipt_id.hex}:{active_filter}:{page}")],
        [_button(RETURN, f"craft:r:{recipe_index}:{active_filter}:{page}")],
    ]
    return _screen(lines, rows, "crafting")


def render_craft_result(view: CraftPreviewView, active_filter: str, page: int) -> Screen:
    payload = view.output_payload or {}
    lines = ["✅ Criação concluída", "", escape(view.recipe.output_name or view.recipe.name)]
    if view.item_level is not None:
        lines.append(f"{view.recipe.rarity} · Nv.{view.item_level}")
    elif view.recipe.output_kind == "rune":
        rune = payload.get("rune", {})
        lines.append(
            f"{escape(str(rune.get('rarity', view.recipe.rarity)))} · "
            f"Grau {rune.get('grade', view.recipe.grade)}"
        )
        lines.append("🔗 Vinculado" if rune.get("bound") else "🔓 Negociável")
    if view.recipe.output_kind == "consumable":
        item = consumable_definition(view.recipe.output_id or "")
        if item is not None:
            lines.append(f"🧪 {item.name} · +1")
    lines.append(f"🎒 Destino · {escape(str(payload.get('delivery', view.delivery)))}")
    if view.pxp_gained:
        lines.append(f"📈 PXP · +{view.pxp_gained}")
    if view.new_profession_level and view.new_profession_level > view.profession_level:
        lines.append(f"✨ Ofício · Nv.{view.new_profession_level}")
    recipe_index = RECIPE_DEFINITIONS.index(view.recipe)
    rows = [[_button(RETURN, f"craft:r:{recipe_index}:{active_filter}:{page}")]]
    return _screen(lines, rows, "crafting")


# --- Trocar Ofícios --------------------------------------------------------------------------


def render_change_root(primary: ProfessionProgress, secondary: ProfessionProgress) -> Screen:
    lines = [
        "🔄 Trocar Ofícios",
        "",
        "Escolha qual parte da sua configuração de Ofícios deseja alterar. Algumas mudanças "
        "podem reduzir seu nível ou remover progresso.",
        "",
        f"{PROFESSION_BY_ID[primary.profession_id].emoji} Principal · "
        f"{escape(PROFESSION_BY_ID[primary.profession_id].name)}",
        f"📈 Nível Atual · {primary.level}",
        "",
        f"{PROFESSION_BY_ID[secondary.profession_id].emoji} Secundário · "
        f"{escape(PROFESSION_BY_ID[secondary.profession_id].name)}",
        f"📈 Nível Atual · {secondary.level}",
    ]
    rows = [
        [_button("🔄 Alterar Principal", "prof:slot:p")],
        [_button("🔄 Alterar Secundário", "prof:slot:s")],
        [_button("↕️ Inverter Ofícios", "prof:swap")],
        [_button(RETURN, "prof:root")],
    ]
    return _screen(lines, rows)


def replacement_options(view: ProfessionHomeView) -> tuple[str, ...]:
    """Somente Ofícios elegíveis: Principal e Secundário atuais nunca aparecem."""
    active = {item.profession_id for item in (view.primary, view.secondary) if item is not None}
    return tuple(item for item in PROFESSION_IDS if item not in active)


def render_replace_profession(slot: str, options: tuple[str, ...]) -> Screen:
    code = "p" if slot == ProfessionSlot.PRIMARY.value else "s"
    label = "Principal" if code == "p" else "Secundário"
    lines = [
        f"🔄 Ofício {label}",
        "",
        f"Escolha um novo Ofício {label}. Seu Ofício atual será substituído e o custo da troca "
        "será calculado com base no nível atual.",
    ]
    rows = _choice_rows(options, lambda item: f"prof:replace:{code}:{_index(item)}")
    rows.append([_button(RETURN, "prof:change")])
    return _screen(lines, rows)


def render_change_preview(view: ProfessionChangePreview) -> Screen:
    if view.operation == "swap":
        return _render_swap_preview(view)
    return _render_replace_preview(view)


def _render_replace_preview(view: ProfessionChangePreview) -> Screen:
    assert view.slot is not None and view.profession_id is not None
    code = "p" if view.slot == ProfessionSlot.PRIMARY.value else "s"
    label = "Principal" if code == "p" else "Secundário"
    current = view.primary if code == "p" else view.secondary
    assert current is not None
    old = PROFESSION_BY_ID[current.profession_id]
    new = PROFESSION_BY_ID[view.profession_id]
    lines = [
        "🔄 Confirmar Troca",
        "",
        f"Você está substituindo seu Ofício {label}. Confira a nova configuração e o custo antes "
        "de confirmar. O progresso do Ofício atual será perdido ao abandoná-lo.",
        "",
        f"{old.emoji} Ofício Atual · {escape(old.name)}",
        f"📈 Nível · {current.level}",
        "",
        f"{new.emoji} Novo {label} · {escape(new.name)}",
        "📈 Nível · 1",
        "",
        f"🪙 Custo · {_money(view.cost)} Coroas",
    ]
    index = _index(view.profession_id)
    rows = [
        [
            _button("✅ Confirmar", f"prof:ok:r:{code}:{index}:{view.token}"),
            _button("❌ Cancelar", f"prof:slot:{code}"),
        ],
        [_button(RETURN, f"prof:slot:{code}")],
    ]
    return _screen(lines, rows)


def _render_swap_preview(view: ProfessionChangePreview) -> Screen:
    assert view.primary is not None and view.secondary is not None
    primary = PROFESSION_BY_ID[view.primary.profession_id]
    secondary = PROFESSION_BY_ID[view.secondary.profession_id]
    secondary_cap = slot_cap(ProfessionSlot.SECONDARY)
    demoted_level = min(view.primary.level, secondary_cap)
    lines = [
        "↕️ Inverter Ofícios",
        "",
        "Você está prestes a trocar as posições dos seus Ofícios. O Ofício Secundário manterá "
        "seu nível atual ao se tornar Principal.",
        "",
        f"{primary.emoji} {escape(primary.name)} · Nv. {view.primary.level}",
        f"{secondary.emoji} {escape(secondary.name)} · Nv. {view.secondary.level}",
        "",
        f"{secondary.emoji} {escape(secondary.name)} · Nv. {view.secondary.level}",
        f"{primary.emoji} {escape(primary.name)} · Nv. {demoted_level}",
        "",
        f"🪙 Custo · {_money(view.cost)} Coroas",
    ]
    if view.lost_level or view.lost_pxp:
        lines.extend(
            [
                "",
                f"⚠️ O {escape(primary.name)} excede o limite do nível do Ofício Secundário. "
                f"O progresso acima do nível {secondary_cap} será perdido.",
            ]
        )
    rows = [
        [
            _button("✅ Confirmar", f"prof:ok:s:{view.token}"),
            _button("❌ Cancelar", "prof:change"),
        ],
        [_button(RETURN, "prof:change")],
    ]
    return _screen(lines, rows)


def change_block_reason(reason: str | None) -> str:
    """Motivo do pop-up quando a troca não pode ser confirmada."""
    return {
        "wrong_location": "Local Inapropriado",
        "foreground": "Indisponível durante a atividade",
        "insufficient_crowns": "Coroas Insuficientes",
    }.get(reason or "", "A confirmação ficou desatualizada; revise a configuração.")
