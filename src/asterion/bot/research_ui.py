"""Telas da Pesquisa de Receitas (Ofícios)."""

from html import escape

from asterion.application.recipe_research import ResearchOption, ResearchResult
from asterion.bot.creation_ui import Screen
from asterion.bot.inventory_ui import page_slice
from asterion.bot.thorin_ui import CHARACTER_IMAGE, _back, _button, _label, _menu, _screen
from asterion.bot.ui_format import field, number, page_nav
from asterion.domain.item_names import material_emoji
from asterion.domain.npc_shop import REGION_ORDER
from asterion.domain.professions import MATERIAL_NAMES, PROFESSION_BY_ID, PROFESSION_IDS
from asterion.domain.recipe_gate import RESEARCH_CHANCE
from asterion.domain.region_passage import REGION_NAMES

TITLE = "🔬 <b>Pesquisa de Receitas</b>"
INTRO = (
    "Entre anotações, amostras e muita tentativa, você mistura o que sabe com o que a estrada "
    "deixou, até surgir uma Receita que nenhuma loja vende."
)
GRADE_INTRO = (
    "Você espalha anotações e amostras sobre a bancada. Escolha o Grau: cada um guarda as "
    "Receitas de uma Região, e o sorteio decide qual delas você descobre."
)
RULES = (
    "Uma pesquisa por dia; a contagem renova às 06:00. A Receita sorteada pode ser uma que "
    "você já conhece."
)
TIER_EMOJI = {"Comum": "⚪️", "Raro": "🔵", "Épico": "🟣", "Lendário": "🟠"}
GRADE_EMOJI = {1: "🌘", 2: "🌲", 3: "🌾", 4: "🩸", 5: "⛰️", 6: "🌀"}
POSSIBLE_PAGE_SIZE = 6
ERRORS = {
    "daily": "Você já pesquisou hoje. Volte depois das 06:00.",
    "nothing": "Não há Receita a descobrir nesse Grau.",
    "crowns": "Coroas insuficientes.",
    "materials": "Material insuficiente.",
}


def _region(grade: int) -> str:
    return REGION_NAMES[REGION_ORDER[grade - 1]]


def render_research_professions(profession_ids: tuple[str, ...]) -> Screen:
    rows = [
        [_button(_label(item), f"prof:res:{PROFESSION_IDS.index(item)}")]
        for item in profession_ids
    ]
    rows.append(_back("prof:root"))
    rows.append(_menu())
    odds = "\n".join(
        field(TIER_EMOJI.get(tier, "📜"), tier, f"{chance}%")
        for tier, chance in RESEARCH_CHANCE.items()
    )
    return _screen(TITLE, (INTRO,), rows, extra=(odds, f"<i>{RULES}</i>"), image=CHARACTER_IMAGE)


def _research_title(profession_id: str) -> str:
    return f"🔬 <b>Pesquisa de Receitas de {PROFESSION_BY_ID[profession_id].name}</b>"


def render_research_empty(profession_id: str, level: int, needed: int) -> Screen:
    """``needed``: nível do Ofício da primeira Receita que a pesquisa pode achar."""
    index = PROFESSION_IDS.index(profession_id)
    rows = [
        [_button("🛠️ Ver Receitas do Ofício", f"craft:list:{index}:0")],
        _back("prof:res"),
        _menu(),
    ]
    text = (
        "<i>Suas anotações ainda não levam a nenhuma Receita nova. A pesquisa começa a dar "
        "resultado quando o Ofício alcança o nível necessário.</i>"
    )
    levels = "\n".join(
        (field("📈", "Seu nível", f"Nv. {level}"), field("🔓", "Necessário", f"Nv. {needed}"))
    )
    how = (
        "<b>Como subir o Ofício</b>\n"
        "🛠️ Fabrique as Receitas que você já conhece: cada criação dá XP de Ofício."
    )
    return _screen(
        _research_title(profession_id),
        (),
        rows,
        extra=(text, levels, how),
        image=CHARACTER_IMAGE,
    )


def render_research_preview(option: ResearchOption, page: int = 0) -> Screen:
    """Grau escolhido: custo, o que pode sair e o botão de pesquisar, numa tela só."""
    index = PROFESSION_IDS.index(option.profession_id)
    page, pages, _start, visible = page_slice(option.recipes, page, POSSIBLE_PAGE_SIZE)
    rows = [[_button("🔬 Pesquisar", f"prof:resok:{index}:{option.grade}")]]
    grades = [
        _button(f"{GRADE_EMOJI[g]} Grau {g} · {_region(g)}", f"prof:res:{index}:{g}")
        for g in option.grades
        if g != option.grade
    ]
    rows.extend(grades[start : start + 2] for start in range(0, len(grades), 2))
    if nav := page_nav(page, pages, lambda p: f"prof:res:{index}:{option.grade}:{p}"):
        rows.append(nav)
    rows.append(_back("prof:res"))
    rows.append(_menu())
    material = MATERIAL_NAMES.get(option.material_id, option.material_id)
    cost = "\n".join(
        (
            field(GRADE_EMOJI[option.grade], "Grau", f"{option.grade} · {_region(option.grade)}"),
            field("🪙", "Coroas", f"{number(option.owned_crowns)}/{number(option.crowns)}"),
            field(
                material_emoji(material),
                escape(material),
                f"{option.owned}/{option.materials}",
            ),
        )
    )
    head = "📜 <b>Podem sair</b>" + (f" · <code>{page + 1}/{pages}</code>" if pages > 1 else "")
    found = "\n".join(
        [head, *(f"{TIER_EMOJI.get(tier, '📜')} {escape(name)}" for name, tier in visible)]
    )
    return _screen(
        _research_title(option.profession_id),
        (GRADE_INTRO,),
        rows,
        extra=(cost, found),
        image=CHARACTER_IMAGE,
    )


def render_research_result(result: ResearchResult) -> Screen:
    rows = [_back("prof:res"), _menu()]
    if result.error:
        text = ERRORS[result.error]
    else:
        text = f"📜 <b>{escape(result.title)}</b>\nA Receita está na sua bolsa."
    return _screen(TITLE, (INTRO,), rows, extra=(text,), image=CHARACTER_IMAGE)
