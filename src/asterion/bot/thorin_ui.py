"""Telas de Ofícios com Thorin, o Mestre dos Ofícios (ASTERION_FLUXO_COMPLETO_OFICIOS_THORIN.md).

Estilo das falas (decisão do autor 2026-12-02): título em negrito, narração em itálico e fala
(linha que começa com "— ") em texto normal. Botões seguem o texto simples do Telegram.
"""

from html import escape

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.professions import (
    ProfessionChangePreview,
    ProfessionHomeView,
    ProfessionProgress,
)
from asterion.bot.asset_catalog import npc_key
from asterion.bot.creation_ui import Screen
from asterion.bot.ui_format import XP_FILL, bar, field, number
from asterion.domain.professions import (
    PROFESSION_BY_ID,
    PROFESSION_IDS,
    ProfessionSlot,
    profession_perks,
    slot_cap,
)

THORIN_TITLE = "⚔️ <b>Darian, o Veterano</b>"
THORIN_IMAGE = npc_key("darian veyr")
CHARACTER_IMAGE = "character"
RETURN = "↩️ Retornar"
MENU = "🏠 Menu Principal"
MENU_CALLBACK = "menu:back"
# Sem Ofícios, a entrada vem do Darian; com Ofícios, só do menu Personagem.
EXIT_CALLBACK = "refuge:darian"
HUB_EXIT_CALLBACK = "character:root"
OFICIOS_TITLE = "🔨 <b>Ofícios</b>"


# --- Helpers ---------------------------------------------------------------------------------


def _button(label: str, callback: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(text=label, callback_data=callback)


def _code(value: str) -> str:
    return f"<code>{escape(value)}</code>"


def _index(profession_id: str) -> int:
    return PROFESSION_IDS.index(profession_id)


def _label(profession_id: str) -> str:
    item = PROFESSION_BY_ID[profession_id]
    return f"{item.emoji} {item.name}"


def _line(text: str) -> str:
    """Fala (começa com "— ") em texto normal; narração em itálico."""
    if text.startswith("— "):
        return escape(text)
    return f"<i>{escape(text)}</i>"


def _screen(
    title: str,
    texts: tuple[str, ...],
    rows,
    extra: tuple[str, ...] = (),
    image: str = THORIN_IMAGE,
) -> Screen:
    blocks = [title, *(_line(text) for text in texts), *extra]
    keyboard = InlineKeyboardMarkup(inline_keyboard=rows)
    return Screen("\n\n".join(blocks), image, keyboard, parse_mode="HTML")


def _back(callback: str) -> list[InlineKeyboardButton]:
    return [_button(RETURN, callback)]


def _menu() -> list[InlineKeyboardButton]:
    return [_button(MENU, MENU_CALLBACK)]


def _grid(buttons: list[InlineKeyboardButton]) -> list[list[InlineKeyboardButton]]:
    """Quatro opções em grade 2 × 2; nos demais casos, uma abaixo da outra."""
    if len(buttons) == 4:
        return [buttons[0:2], buttons[2:4]]
    return [[button] for button in buttons]


# --- Textos por Ofício (aprovados no fluxo) --------------------------------------------------

# Apresentação como Principal (seções 3 a 7 do fluxo), encurtada pelo autor em 2027-01-01:
# uma narração e uma fala, para a legenda não empurrar a imagem.
PRIMARY_STORY: dict[str, tuple[str, ...]] = {
    "blacksmith": (
        "Darian ergue uma peça ainda marcada pelo martelo e a examina contra a luz. O fole "
        "ainda sopra, e o cheiro de ferro quente toma a oficina.",
        "— O Ferreiro aquece, molda e reforça o metal. Daqui saem armas e armaduras que "
        "aguentam a batalha.",
    ),
    "artificer": (
        "Darian aproxima da luz uma placa gravada e segue o traço de uma runa com o dedo. A "
        "bancada ao redor está coberta de buris, placas e restos de cera.",
        "— O Artífice trabalha com Runas e Encantamentos. Ele não refaz a peça: ensina a ela "
        "algo novo.",
    ),
    "alchemist": (
        "Darian mede um reagente com cuidado e vê o líquido mudar de cor. Em volta dele, "
        "frascos rotulados à mão esperam sobre panos manchados.",
        "— O Alquimista prepara os frascos que você leva no cinto. Uma medida errada e o "
        "remédio vira veneno.",
    ),
    "leatherworker": (
        "Darian dobra um couro entre as mãos e testa sua resistência. Peles secam nas vigas, "
        "e o cheiro de curtume fica na roupa.",
        "— O Curteiro transforma peles em peças firmes e leves, que protegem sem prender quem "
        "as veste.",
    ),
    "jeweler": (
        "Darian gira uma pequena pedra contra a luz, procurando o defeito. Na bancada, pinças "
        "e lixas finas esperam alinhadas sobre um pano escuro.",
        "— O Joalheiro lapida e encaixa. Dele saem acessórios e artefatos que guardam algo "
        "além da beleza.",
    ),
}

# Apresentação como Secundário (seção 9), no mesmo formato curto do Principal.
SECONDARY_STORY: dict[str, tuple[str, ...]] = {
    "blacksmith": (
        "Darian passa o martelo de uma mão para a outra. Depois aponta para uma lâmina "
        "riscada, esquecida sobre a bigorna.",
        "— Como segundo Ofício, o Ferreiro ajuda a reforçar as peças que sua mão já sabe "
        "usar.",
    ),
    "artificer": (
        "Darian acende a lâmpada sobre a bancada de runas. A lente amplia marcas antigas numa "
        "placa gasta.",
        "— Como segundo Ofício, o Artífice acrescenta pequenos ajustes ao seu caminho "
        "principal.",
    ),
    "alchemist": (
        "Darian separa alguns reagentes sobre a bancada. Um frasco ainda morno solta um fio "
        "de vapor.",
        "— Como segundo Ofício, o Alquimista prepara o que a estrada pedir, sem tomar seu "
        "tempo todo.",
    ),
    "leatherworker": (
        "Darian puxa de leve um pedaço de couro para testar a tensão. O couro estala de leve "
        "e volta à forma.",
        "— Como segundo Ofício, o Curteiro lhe dá peças leves e resistentes para a jornada.",
    ),
    "jeweler": (
        "Darian rola uma pedra sobre o tecido escuro. A pedra devolve um ponto de luz antes "
        "de parar.",
        "— Como segundo Ofício, o Joalheiro acrescenta um detalhe valioso ao seu caminho.",
    ),
}

# Seção 1: Darian sem Ofícios.
INTRO_TEXTS = (
    "Darian interrompe o trabalho e mede você em silêncio, entre metais, frascos e couro.",
    "— Nem todo saber nasce de uma espada. Suas mãos também podem aprender. Decida o que fazer "
    "com elas.",
)

# Seção 2: primeira entrada em Ofícios (lista dos cinco).
CHOOSE_TEXTS = (
    "Darian caminha pela oficina, passando os dedos pelas ferramentas.",
    "— Há muitas formas de trabalhar em Asterion: metal, runas, misturas, couro ou pedras "
    "preciosas.",
    "Ele para diante das bancadas antes de voltar os olhos para você.",
    "— Comece pelo caminho que pretende dominar como principal. Depois, escolha uma "
    "segunda especialidade para acompanhar sua jornada.",
)

# Seção 8: seleção do Secundário (sem o Principal).
SECONDARY_CHOICE_TEXTS = (
    "Darian observa sua escolha e aponta para as outras bancadas.",
    "— Agora o segundo Ofício. O principal é o que você vai dominar; o secundário completa "
    "o que ele não alcança.",
)

# Seção 10: resumo antes da confirmação (falas com os nomes escolhidos).
SUMMARY_TEXTS = (
    "Darian olha para uma bancada, depois para a outra.",
    "— {primary} como principal e {secondary} como secundário. Se é esse o caminho, podemos "
    "começar.",
)

HUB_TEXT = "Suas ferramentas esperam sobre a bancada, cada uma no lugar de sempre."
# Emoji de cada vantagem, pelo nível em que ela abre.
PERKS_INTRO = (
    "Cada nível do Ofício abre algo novo na sua bancada. Continue fabricando para ganhar XP "
    "e liberar as próximas."
)
PERK_EMOJI = {
    8: "♻️", 12: "🪙", 15: "🧩",  # Secundário
    16: "🧩", 18: "♻️", 20: "🪙", 22: "🟠", 25: "✍️", 28: "🔴", 30: "👑",
}

# Tela de cada Ofício: narração curta (1 base; as 3 variantes entram na Fase D).
WORKBENCH_TEXT = {
    "blacksmith": "O metal espera na bigorna, ainda escuro. O fole sopra, a brasa responde, e o "
    "martelo pesa certo na sua mão.",
    "artificer": "Sob a lente, as runas parecem maiores do que são. Um traço fora do lugar muda "
    "tudo, e a sua mão já sabe ficar parada.",
    "alchemist": "Os frascos tilintam quando você puxa o banco. O cheiro de ervas e de coisas "
    "mais estranhas sobe da bancada, e cada medida pede atenção.",
    "leatherworker": "O couro cede devagar sob os seus dedos. A agulha atravessa a peça com um "
    "estalo seco, e a costura segue firme, ponto a ponto.",
    "jeweler": "A pedra gira entre a pinça e a luz até mostrar o defeito escondido. Um corte "
    "errado e ela vira pó; um corte certo e ela guarda a luz para sempre.",
}
SECONDARY_CAP_WARNING = (
    "O Ofício Secundário vai no máximo até o Nv. {cap}; níveis acima disso se perdem na "
    "troca."
)
CHANGE_TEXT = (
    "Mãos que aprenderam um trabalho podem aprender outro. Escolha qual Ofício deixar "
    "para trás e pense bem: recomeçar custa caro."
)


# --- Entrada ---------------------------------------------------------------------------------


def slot_options(view: ProfessionHomeView, slot: str) -> tuple[str, ...]:
    """Ofícios que podem ocupar a posição: todos, menos o que já está nela.

    Escolher o Ofício da outra posição vira troca de posições (swap), sem tela extra.
    """
    current = view.primary if slot == ProfessionSlot.PRIMARY.value else view.secondary
    if current is None:
        return tuple(PROFESSION_IDS)
    return tuple(item for item in PROFESSION_IDS if item != current.profession_id)


def render_profession_home(view: ProfessionHomeView) -> Screen:
    if view.configured and view.primary is not None and view.secondary is not None:
        return render_professions_hub(view.primary, view.secondary)
    return render_thorin_intro()


def render_thorin_intro() -> Screen:
    rows = [
        [_button("🔨 Escolher Ofícios", "prof:init")],
        _back(EXIT_CALLBACK),
        _menu(),
    ]
    return _screen(THORIN_TITLE, INTRO_TEXTS, rows)


def render_choose_primary() -> Screen:
    rows = [[_button(_label(item), f"prof:ip:{_index(item)}")] for item in PROFESSION_IDS]
    rows.append(_back("prof:root"))
    rows.append(_menu())
    return _screen(OFICIOS_TITLE, CHOOSE_TEXTS, rows)


def render_primary_detail(primary_index: int) -> Screen:
    profession_id = PROFESSION_IDS[primary_index]
    item = PROFESSION_BY_ID[profession_id]
    rows = [
        [_button("✅ Escolher Principal", f"prof:p:{primary_index}")],
        _back("prof:init"),
        _menu(),
    ]
    return _screen(
        f"<b>{item.emoji} {escape(item.name)}</b>", PRIMARY_STORY[profession_id], rows
    )


def render_choose_secondary(primary_index: int) -> Screen:
    options = tuple(item for index, item in enumerate(PROFESSION_IDS) if index != primary_index)
    rows = [
        [_button(_label(item), f"prof:is:{primary_index}:{_index(item)}")] for item in options
    ]
    rows.append([_button("↩️ Voltar", f"prof:ip:{primary_index}")])
    return _screen(OFICIOS_TITLE, SECONDARY_CHOICE_TEXTS, rows)


def render_secondary_detail(primary_index: int, secondary_index: int) -> Screen:
    profession_id = PROFESSION_IDS[secondary_index]
    item = PROFESSION_BY_ID[profession_id]
    rows = [
        [_button("✅ Escolher Secundário", f"prof:s:{primary_index}:{secondary_index}")],
        _back(f"prof:p:{primary_index}"),
        _menu(),
    ]
    return _screen(
        f"<b>{item.emoji} {escape(item.name)}</b>", SECONDARY_STORY[profession_id], rows
    )


def render_confirm_initial(primary_index: int, secondary_index: int) -> Screen:
    primary = PROFESSION_BY_ID[PROFESSION_IDS[primary_index]]
    secondary = PROFESSION_BY_ID[PROFESSION_IDS[secondary_index]]
    texts = tuple(
        text.format(primary=primary.name, secondary=secondary.name) for text in SUMMARY_TEXTS
    )
    rows = [
        [_button("✅ Confirmar Escolha", f"prof:c:{primary_index}:{secondary_index}")],
        _back(f"prof:is:{primary_index}:{secondary_index}"),
        _menu(),
    ]
    return _screen(OFICIOS_TITLE, texts, rows)


# --- Ofícios já escolhidos (menu Personagem, sem NPC) -----------------------------------------


def render_professions_hub(primary: ProfessionProgress, secondary: ProfessionProgress) -> Screen:
    """Ofícios no menu Personagem: retrato do jogador, sem Darian (decisão 2026-12-26)."""
    # Um botão por linha, do Ofício Principal ao Secundário (decisão do autor 2026-12-11).
    rows = [
        [_button(_label(primary.profession_id), f"prof:own:{_index(primary.profession_id)}")],
        [_button(_label(secondary.profession_id), f"prof:own:{_index(secondary.profession_id)}")],
        [_button("🔬 Pesquisa de Receitas", "prof:res")],
        [_button("🔄 Trocar Ofícios", "prof:change")],
        _back(HUB_EXIT_CALLBACK),
        _menu(),
    ]
    summary = tuple(
        f"{_title(progress.profession_id)} · {role}\n{_progress_lines(progress)}"
        for progress, role in ((primary, "Principal"), (secondary, "Secundário"))
    )
    return _screen(OFICIOS_TITLE, (HUB_TEXT,), rows, extra=summary, image=CHARACTER_IMAGE)


def _title(profession_id: str) -> str:
    item = PROFESSION_BY_ID[profession_id]
    return f"{item.emoji} <b>{escape(item.name)}</b>"


def _progress_lines(progress: ProfessionProgress) -> str:
    """Nível, XP e barra de XP padrão; no teto da posição, ``Máximo`` e barra cheia."""
    if progress.next_level_pxp is None:
        xp, filled = "Máximo", bar(1, 1, XP_FILL)
    else:
        xp = f"{number(progress.pxp)}/{number(progress.next_level_pxp)}"
        filled = bar(progress.pxp, progress.next_level_pxp, XP_FILL)
    return "\n".join(
        (field("📈", "Nível", f"Nv. {progress.level}"), field("✨", "XP", xp), filled)
    )


def _perk_lines(progress: ProfessionProgress, *, primary: bool) -> tuple[str, ...]:
    """Vantagens da posição: 🔒 as que faltam, ✅ as que já valem."""
    blocks = [f"🏅 <b>Vantagens do Ofício</b>\n\n<i>{escape(PERKS_INTRO)}</i>"]
    slot = "primary" if primary else "secondary"
    for level, text in profession_perks(progress.profession_id, slot):
        emoji = PERK_EMOJI[level]
        if progress.profession_id == "alchemist" and level == 25:
            emoji = "🧪"
        mark = "✅" if progress.level >= level else "🔒"
        blocks.append(f"{mark} <b>Nv. {level}</b>\n{emoji} {escape(text)}.")
    return tuple(blocks)


def render_owned_detail(progress: ProfessionProgress, *, primary: bool) -> Screen:
    """Tela do Ofício (molde da Forja): narração curta, Nível, XP e Criar.

    Os botões de Forja de cada Ofício (Aprimorar, Rerrolar, Runas...) entram na Fase E2.
    """
    profession_id = progress.profession_id
    rows = [
        [_button("🛠️ Receitas", f"craft:list:{_index(profession_id)}:0")],
        _back("prof:root"),
        _menu(),
    ]
    text = "\n\n".join(
        (
            _title(profession_id),
            _line(WORKBENCH_TEXT[profession_id]),
            _progress_lines(progress),
            *_perk_lines(progress, primary=primary),
        )
    )
    keyboard = InlineKeyboardMarkup(inline_keyboard=rows)
    return Screen(text, CHARACTER_IMAGE, keyboard, parse_mode="HTML")


def render_change_root(primary: ProfessionProgress, secondary: ProfessionProgress) -> Screen:
    first = PROFESSION_BY_ID[primary.profession_id]
    second = PROFESSION_BY_ID[secondary.profession_id]
    extra = (
        f"{field(first.emoji, first.name, 'Principal')}\n{_progress_lines(primary)}",
        f"{field(second.emoji, second.name, 'Secundário')}\n{_progress_lines(secondary)}",
        f"<i>{escape(SECONDARY_CAP_WARNING.format(cap=slot_cap(ProfessionSlot.SECONDARY)))}</i>",
    )
    rows = [
        [_button("🔄 Alterar Principal", "prof:slot:p")],
        [_button("🔄 Alterar Secundário", "prof:slot:s")],
        _back("prof:root"),
        _menu(),
    ]
    return _screen(
        "🔄 <b>Trocar Ofícios</b>", (), rows,
        extra=(f"<i>{CHANGE_TEXT}</i>", *extra), image=CHARACTER_IMAGE,
    )


def render_replace_profession(slot: str, options: tuple[str, ...]) -> Screen:
    code = "p" if slot == ProfessionSlot.PRIMARY.value else "s"
    title = "🔄 <b>Alterar Principal</b>" if code == "p" else "🔄 <b>Alterar Secundário</b>"
    rows = _grid(
        [_button(_label(item), f"prof:replace:{code}:{_index(item)}") for item in options]
    )
    rows.append(_back("prof:change"))
    rows.append(_menu())
    return _screen(title, (), rows, image=CHARACTER_IMAGE)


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
    details = "\n".join(
        (
            field(old.emoji, "Ofício Atual", f"{old.name} · Nv. {current.level}"),
            field(new.emoji, f"Novo {label}", f"{new.name} · Nv. 1"),
            field("🪙", "Custo", f"{number(view.cost)} Coroas"),
        )
    )
    extra = (details, escape(f"⚠️ O progresso do {old.name} será perdido."))
    index = _index(view.profession_id)
    rows = [
        [_button("✅ Confirmar", f"prof:ok:r:{code}:{index}:{view.token}")],
        _back(f"prof:slot:{code}"),
        _menu(),
    ]
    return _screen("🔄 <b>Confirmar Troca</b>", (), rows, extra=extra, image=CHARACTER_IMAGE)


def _render_swap_preview(view: ProfessionChangePreview) -> Screen:
    assert view.primary is not None and view.secondary is not None
    primary = PROFESSION_BY_ID[view.primary.profession_id]
    secondary = PROFESSION_BY_ID[view.secondary.profession_id]
    secondary_cap = slot_cap(ProfessionSlot.SECONDARY)
    demoted_level = min(view.primary.level, secondary_cap)
    details = "\n".join(
        (
            field(secondary.emoji, secondary.name, f"Nv. {view.secondary.level} → Principal"),
            field(primary.emoji, primary.name, f"Nv. {view.primary.level} → Nv. {demoted_level}"),
            field("🪙", "Custo", f"{number(view.cost)} Coroas"),
        )
    )
    extra: tuple[str, ...] = (details,)
    if view.lost_level or view.lost_pxp:
        extra += (
            escape(f"⚠️ O {primary.name} perde o progresso acima do Nv. {secondary_cap}."),
        )
    rows = [
        [_button("✅ Confirmar", f"prof:ok:s:{view.token}")],
        _back("prof:change"),
        _menu(),
    ]
    return _screen("🔄 <b>Trocar Posições</b>", (), rows, extra=extra, image=CHARACTER_IMAGE)
