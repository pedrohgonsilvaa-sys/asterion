"""Telas da Pesquisa de Receitas (Ofícios)."""

from html import escape

from asterion.application.recipe_research import ResearchOption, ResearchResult
from asterion.bot.creation_ui import Screen
from asterion.bot.thorin_ui import CHARACTER_IMAGE, _back, _button, _label, _menu, _screen
from asterion.bot.ui_format import field, number
from asterion.domain.npc_shop import REGION_ORDER
from asterion.domain.professions import MATERIAL_NAMES, PROFESSION_IDS
from asterion.domain.recipe_gate import RESEARCH_CHANCE
from asterion.domain.region_passage import REGION_NAMES

TITLE = "🔎 <b>Pesquisa de Receitas</b>"
INTRO = (
    "Uma vez por dia (vira às 06:00), gaste Coroas e material para descobrir uma Receita "
    "que a loja não vende. Pode vir uma que você já sabe."
)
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
    odds = " · ".join(f"{tier} {chance}%" for tier, chance in RESEARCH_CHANCE.items())
    return _screen(TITLE, (INTRO, odds), rows, image=CHARACTER_IMAGE)


def render_research_grades(profession_id: str, grades: tuple[int, ...]) -> Screen:
    index = PROFESSION_IDS.index(profession_id)
    rows = [
        [_button(f"Grau {grade} · {_region(grade)}", f"prof:res:{index}:{grade}")]
        for grade in grades
    ]
    rows.append(_back("prof:res"))
    rows.append(_menu())
    text = "Escolha o Grau da Receita." if grades else "Não há Receita a descobrir agora."
    return _screen(TITLE, (_label(profession_id), text), rows, image=CHARACTER_IMAGE)


def render_research_preview(option: ResearchOption) -> Screen:
    index = PROFESSION_IDS.index(option.profession_id)
    rows = [
        [_button("🔎 Pesquisar", f"prof:resok:{index}:{option.grade}")],
        _back(f"prof:res:{index}"),
        _menu(),
    ]
    body = "\n".join(
        (
            field("📜", "Grau", f"{option.grade} · {_region(option.grade)}"),
            field("🪙", "Coroas", f"{number(option.crowns)} (tem {number(option.owned_crowns)})"),
            field(
                "🧱",
                escape(MATERIAL_NAMES.get(option.material_id, option.material_id)),
                f"{option.materials} (tem {option.owned})",
            ),
        )
    )
    return _screen(TITLE, (_label(option.profession_id), body), rows, image=CHARACTER_IMAGE)


def render_research_result(result: ResearchResult) -> Screen:
    rows = [_back("prof:res"), _menu()]
    if result.error:
        text = ERRORS[result.error]
    else:
        text = f"📜 <code>{escape(result.title)}</code>\nO item está na sua bolsa."
    return _screen(TITLE, (text,), rows, image=CHARACTER_IMAGE)
