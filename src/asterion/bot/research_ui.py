"""Telas da Pesquisa de Receitas (Ofícios)."""

from html import escape

from asterion.application.recipe_research import ResearchOption, ResearchResult
from asterion.bot.creation_ui import Screen
from asterion.bot.thorin_ui import CHARACTER_IMAGE, _back, _button, _label, _menu, _screen
from asterion.bot.ui_format import field, number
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
        (field("📈", "Nível Atual", f"Nv. {level}"),
         field("🔓", "Nível Necessário", f"Nv. {needed}"))
    )
    how = (
        "<b>Como subir o Ofício</b>\n"
        "<i>Cada item que você fabrica dá XP de Ofício. Consiga Receitas comprando na loja ou "
        "de outros jogadores, ou como recompensa ao enfrentar inimigos, e junte os materiais "
        "para criar.</i>"
    )
    return _screen(
        _research_title(profession_id),
        (),
        rows,
        extra=(text, levels, how),
        image=CHARACTER_IMAGE,
    )


def render_research_preview(option: ResearchOption) -> Screen:
    """Grau escolhido: custo e o botão de pesquisar, numa tela só."""
    index = PROFESSION_IDS.index(option.profession_id)
    rows = [[_button("🔬 Pesquisar", f"prof:resok:{index}:{option.grade}")]]
    rows.extend(
        [_button(f"{GRADE_EMOJI[g]} Grau {g} ({_region(g)})", f"prof:res:{index}:{g}")]
        for g in option.grades
        if g != option.grade
    )
    rows.append(_back("prof:res"))
    rows.append(_menu())
    material = MATERIAL_NAMES.get(option.material_id, option.material_id)
    cost = "\n".join(
        (
            f"{GRADE_EMOJI[option.grade]} <b>{escape(_region(option.grade))}</b>",
            field("📜", "Grau", str(option.grade)),
            field("🪙", "Coroas", f"{number(option.owned_crowns)}/{number(option.crowns)}"),
            field(
                material_emoji(material),
                escape(material),
                f"{option.owned}/{option.materials}",
            ),
        )
    )
    return _screen(
        _research_title(option.profession_id),
        (GRADE_INTRO,),
        rows,
        extra=(cost,),
        image=CHARACTER_IMAGE,
    )


def render_research_result(result: ResearchResult) -> Screen:
    """Só o sucesso tem tela; os erros viram aviso (pop-up) no botão."""
    rows = [_back("prof:res"), _menu()]
    found = "\n".join(
        (
            f"{TIER_EMOJI.get(result.rarity, '📜')} <b>{escape(result.name)}</b>",
            field("📜", "Grau", str(result.grade)),
        )
    )
    done = (
        "<i>Pesquisa concluída! Suas anotações enfim fazem sentido. A Receita foi guardada na "
        "sua bolsa: use-a por lá para aprender.</i>"
    )
    return _screen(
        _research_title(result.profession_id),
        (INTRO,),
        rows,
        extra=(found, done),
        image=CHARACTER_IMAGE,
    )
