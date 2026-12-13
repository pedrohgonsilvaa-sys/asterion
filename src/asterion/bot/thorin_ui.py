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
    slot_cap,
)

THORIN_TITLE = "<b>⚒️ Thorin, o Mestre dos Ofícios</b>"
THORIN_IMAGE = npc_key("torren vhal")
RETURN = "↩️ Retornar"
MENU = "🏠 Menu Principal"
MENU_CALLBACK = "menu:back"
# Retornar da entrada de Ofícios volta para o Refúgio.
EXIT_CALLBACK = "refuge:local"
OFICIOS_TITLE = "<b>🔨 Ofícios</b>"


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


def _screen(title: str, texts: tuple[str, ...], rows, extra: tuple[str, ...] = ()) -> Screen:
    blocks = [title, *(_line(text) for text in texts), *extra]
    keyboard = InlineKeyboardMarkup(inline_keyboard=rows)
    return Screen("\n\n".join(blocks), THORIN_IMAGE, keyboard, parse_mode="HTML")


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

# Apresentação como Principal (seções 3 a 7 do fluxo): três ações/falas de Thorin.
PRIMARY_STORY: dict[str, tuple[str, ...]] = {
    "blacksmith": (
        "Thorin se aproxima da forja. O calor sobe lentamente enquanto ele segura uma peça de "
        "metal ainda marcada pelas pancadas do martelo. Ele ergue a peça contra a luz, examina "
        "as marcas e a coloca novamente sobre a bigorna.",
        "— É daqui que começa o trabalho de um Ferreiro. Metal bruto não serve para muita coisa "
        "até que alguém saiba como aquecê-lo, moldá-lo e dar a ele uma forma que possa suportar "
        "o uso.",
        "Thorin pega o martelo e dá uma única pancada precisa sobre a peça.",
        "— Você aprende a reconhecer o calor certo, a força de cada golpe e até o momento de "
        "parar. Se insistir demais, estraga o metal. Se trabalhar de menos, a peça não aguenta.",
        "Ele passa os dedos por uma espada inacabada sobre a bancada.",
        "— Uma arma precisa suportar o peso da batalha. Uma armadura precisa proteger sem "
        "impedir quem a veste de se mover. Por isso, um bom Ferreiro não trabalha apenas o "
        "metal. Ele precisa entender para quem aquela peça está sendo feita e o que ela "
        "precisará suportar.",
    ),
    "artificer": (
        "Thorin conduz você até uma bancada coberta por pequenas peças, ferramentas delicadas e "
        "placas marcadas por símbolos. Ele pega uma peça gravada com runas e aproxima o objeto "
        "da luz, mostrando os detalhes de cada símbolo.",
        "— Aqui, você precisa aprender a enxergar aquilo que quase ninguém percebe. Uma marca "
        "fora do lugar pode mudar completamente o resultado.",
        "Thorin passa o dedo cuidadosamente por uma das runas e vira a peça entre as mãos.",
        "— O Artífice trabalha com Runas e Encantamentos. Em vez de simplesmente substituir "
        "aquilo que já existe, ele procura uma maneira de aprimorar a peça e acrescentar algo "
        "novo a ela.",
        "Ele observa outra sequência de símbolos antes de colocar a peça de volta sobre a "
        "bancada.",
        "— Cada símbolo precisa estar no lugar certo. Cada alteração precisa ter um propósito. "
        "O Artífice não precisa criar tudo do zero. Às vezes, o trabalho mais difícil é olhar "
        "para algo que já existe e descobrir como torná-lo melhor.",
    ),
    "alchemist": (
        "Thorin conduz você até uma bancada cercada por frascos, recipientes de vidro e pequenas "
        "porções de reagentes. Ele pega dois recipientes e os aproxima, observando a reação entre "
        "os líquidos.",
        "— Aqui, um erro pequeno pode mudar tudo. Uma medida a mais, uma substância colocada "
        "cedo demais… e aquilo que deveria ajudar pode acabar fazendo exatamente o contrário.",
        "Ele mede cuidadosamente uma pequena quantidade de reagente e a coloca dentro de um "
        "frasco, observando o conteúdo mudar.",
        "— O Alquimista aprende a combinar reagentes e essências para preparar Consumíveis. São "
        "coisas que um aventureiro pode levar consigo quando sabe que a estrada não vai facilitar "
        "sua vida.",
        "Thorin fecha o frasco e o coloca diante de você.",
        "— Você precisa conhecer os materiais, entender como eles reagem e saber o que está "
        "tentando produzir antes de começar uma mistura. Nem tudo que mantém um aventureiro de "
        "pé precisa estar preso à sua cintura. Às vezes, a coisa mais importante que você carrega "
        "cabe dentro de um pequeno frasco.",
    ),
    "leatherworker": (
        "Thorin se aproxima de uma bancada onde peles e couros repousam em diferentes estágios de "
        "preparação. Ele pega uma das peças e dobra o material lentamente entre as mãos, "
        "verificando sua espessura e resistência.",
        "— Esse material parece simples agora. Mas, antes de chegar aqui, passou por um trabalho "
        "que muita gente nem percebe.",
        "Thorin estica o couro e observa como ele responde ao movimento.",
        "— O Curteiro precisa saber preparar o couro, tratar suas fibras e entender como cada "
        "peça vai ser usada. Um trabalho malfeito pode deixar o material rígido demais, fraco "
        "demais ou incapaz de acompanhar quem depende dele.",
        "Ele dobra novamente a peça e a deixa sobre a bancada.",
        "— É esse cuidado que permite transformar o couro em peças que acompanham o corpo sem "
        "tomar o lugar daquilo que precisa ser feito de metal. Resistentes o bastante para uma "
        "longa jornada, mas flexíveis o bastante para não atrapalhar quem precisa se mover.",
        "Thorin passa a mão sobre o couro uma última vez.",
        "— Couro mal preparado quebra quando você mais precisa dele. Um bom trabalho quase não "
        "chama atenção… até chegar a hora de confiar nele.",
    ),
    "jeweler": (
        "Thorin conduz você até uma bancada coberta por pequenas pedras e fragmentos de metais "
        "preciosos. Ele escolhe uma pedra e a aproxima da luz, girando-a lentamente entre os "
        "dedos.",
        "— Está vendo essa marca aqui? Um olhar distraído pode não perceber. Mas, para quem "
        "trabalha com isso, pode ser a diferença entre aproveitar uma pedra ou perder horas de "
        "trabalho.",
        "Thorin pega uma pequena ferramenta e toca cuidadosamente a superfície da pedra antes de "
        "colocá-la sobre o tecido escuro.",
        "— O Joalheiro trabalha com precisão. Cada corte, cada encaixe e cada acabamento precisa "
        "ser pensado antes de ser feito. É assim que pedras e metais podem ganhar forma e se "
        "tornar acessórios feitos para acompanhar quem os carrega.",
        "Ele observa a peça contra a luz e depois separa outro fragmento sobre a bancada.",
        "— E algumas dessas peças carregam um propósito maior. Um trabalho mais cuidadoso pode "
        "transformar materiais preciosos em artefatos, feitos para guardar algo além de sua "
        "própria beleza.",
        "Thorin fecha lentamente a mão sobre a pedra antes de devolvê-la à bancada.",
        "— Há coisas que não precisam ser grandes para serem valiosas. Às vezes, o detalhe é "
        "justamente aquilo que faz uma peça ser lembrada.",
    ),
}

# Apresentação como Secundário (seção 9). Só o Alquimista veio pronto do fluxo; os outros são
# rascunhos na mesma estrutura, para revisão do autor.
SECONDARY_STORY: dict[str, tuple[str, ...]] = {
    "blacksmith": (
        "Thorin passa o martelo de uma mão para a outra enquanto você se aproxima da forja. O "
        "calor ainda paira sobre a bigorna.",
        "— Você já tem um caminho principal. O Ferreiro, como segunda especialidade, não precisa "
        "tomar o lugar dele: serve para ajustar, reforçar e manter peças que sua mão já sabe usar.",
        "Ele aponta para uma lâmina riscada por um golpe mal dado.",
        "— Não é preciso forjar tudo do zero. Às vezes, o que você precisa é reconhecer o metal "
        "que não aguenta a próxima batalha.",
        "Thorin devolve o martelo à bancada e observa você por um instante.",
        "— Pense nele como uma ferramenta a mais. Útil justamente porque o seu caminho principal "
        "segue outra direção.",
    ),
    "artificer": (
        "Thorin acende a lâmpada sobre a bancada de runas e ajusta a lente de aumento.",
        "— Você já escolheu onde colocar a maior parte do seu esforço. O Artífice, como segunda "
        "especialidade, pode acompanhar esse caminho com pequenos ajustes que acrescentam algo à "
        "peça.",
        "Ele traça uma runa no ar, sem tocar em nada, como quem testa a linha antes de gravá-la.",
        "— Você não precisa dominar cada símbolo. Basta saber quando um deles faz diferença.",
        "Thorin guarda a placa de volta na gaveta.",
        "— Uma segunda mão para as runas. Nada além disso, e nada menos.",
    ),
    "alchemist": (
        "Thorin observa os frascos sobre a bancada enquanto você se aproxima. Alguns ainda "
        "guardam pequenas quantidades de reagentes, enquanto outros permanecem vazios. Ele pega "
        "um pequeno frasco e examina seu conteúdo contra a luz.",
        "— Você já escolheu onde pretende colocar a maior parte do seu esforço. O segundo Ofício "
        "não precisa disputar esse lugar.",
        "Thorin coloca o frasco sobre a bancada e separa alguns reagentes.",
        "— Como segunda especialidade, o Alquimista pode acompanhar o seu caminho. Você aprende a "
        "preparar aquilo que precisar, sem transformar esse conhecimento no centro da sua "
        "jornada.",
        "Ele olha novamente para você antes de devolver os reagentes à bancada.",
        "— Pense nele como mais uma ferramenta nas suas mãos. Uma ferramenta que pode ser útil "
        "justamente porque você decidiu seguir outro caminho como principal.",
    ),
    "leatherworker": (
        "Thorin passa um pedaço de couro entre os dedos e ajusta a tensão com um puxão leve.",
        "— Você já escolheu seu caminho principal. O Curteiro, como segunda especialidade, pode "
        "acompanhar sua jornada com peças de couro que protegem sem pesar.",
        "Ele dobra o couro em forma de luva e mostra a costura por dentro.",
        "— Não é um ofício para substituir o outro. É para que suas mãos tenham algo leve e "
        "resistente quando a estrada exigir.",
        "Thorin deixa a peça sobre a bancada, ainda marcada pela agulha.",
        "— Um trabalho discreto, mas que faz falta na hora de vestir a armadura certa.",
    ),
    "jeweler": (
        "Thorin rola uma pedra pequena sobre o tecido escuro, procurando a luz que atravessa a "
        "superfície.",
        "— Você já tem um caminho principal. O Joalheiro, como segunda especialidade, pode "
        "acompanhar esse caminho com acessórios que acompanham quem os usa.",
        "Ele encaixa um fragmento de metal em uma pequena moldura e ajusta a pinça.",
        "— Não é preciso lapidar todas as pedras da estrada. Basta reconhecer a que vale o "
        "trabalho.",
        "Thorin fecha a caixa de ferramentas com cuidado.",
        "— Um detalhe a mais para quem já tem seu caminho. Às vezes, é o que faz a peça ser "
        "lembrada.",
    ),
}

# Seção 1: Thorin sem Ofícios.
INTRO_TEXTS = (
    "Thorin interrompe o trabalho por um instante quando percebe sua presença. As mãos carregam "
    "marcas do tempo e dos materiais que passaram por elas. Sobre as bancadas, ferramentas, "
    "metais, tecidos, frascos e pedras repousam lado a lado, enquanto ele observa você como quem "
    "tenta entender que tipo de caminho trouxe aquele aventureiro até ali.",
    "— Em Asterion, nem todo conhecimento nasce de uma espada. Algumas coisas precisam ser "
    "forjadas. Outras precisam ser preparadas, talhadas, costuradas ou transformadas com "
    "paciência.",
    "Thorin cruza os braços e encara você por alguns segundos, deixando o olhar percorrer as "
    "diferentes bancadas antes de voltar para você.",
    "— Suas mãos também podem aprender. A questão é decidir o que você pretende fazer com elas.",
)

# Seção 2: primeira entrada em Ofícios (lista dos cinco).
CHOOSE_TEXTS = (
    "Thorin caminha lentamente pela oficina, passando os dedos pelas ferramentas. O som distante "
    "de metal sendo trabalhado se mistura ao cheiro de couro, óleo e ervas que permanece no ar.",
    "— Há muitas formas de trabalhar em Asterion. Alguns transformam metal em armas e armaduras. "
    "Outros trabalham com runas, misturas, couro ou pedras preciosas.",
    "Ele para diante das bancadas e observa cada uma delas antes de voltar os olhos para você.",
    "— Cada Ofício exige um tipo diferente de conhecimento. Com o tempo, suas mãos aprendem "
    "aquilo que sua escolha determinar. Comece pelo caminho que pretende dominar como principal; "
    "depois, poderá aprender uma segunda especialidade para acompanhar sua jornada.",
)

# Seção 8: seleção do Secundário (sem o Principal).
SECONDARY_CHOICE_TEXTS = (
    "Thorin observa sua escolha antes de voltar os olhos para as demais bancadas. Há um breve "
    "silêncio enquanto ele considera o caminho que você acabou de assumir.",
    "— Esse será o caminho principal que você vai aprender e desenvolver ao longo da jornada.",
    "Ele então aponta para as outras ferramentas espalhadas pela oficina e começa a caminhar "
    "entre elas.",
    "— Mas isso não significa que suas mãos precisem se limitar a uma única especialidade. Você "
    "pode aprender um segundo Ofício para acompanhar sua jornada, complementar aquilo que já sabe "
    "e abrir possibilidades que o caminho principal sozinho não alcançaria.",
    "Thorin para diante de você e olha novamente para as bancadas.",
    "— Mas não confunda uma segunda especialidade com domínio. Ninguém se torna mestre em tudo. "
    "O principal será aquilo que você terá mais tempo para aperfeiçoar; o secundário estará ao "
    "seu lado como uma segunda ferramenta.",
)

# Seção 10: resumo antes da confirmação (falas com os nomes escolhidos).
SUMMARY_TEXTS = (
    "Thorin observa suas escolhas por alguns instantes. Depois, olha primeiro para uma bancada e "
    "em seguida para a outra, como se já conseguisse imaginar o trabalho que aquelas duas "
    "especialidades poderiam produzir juntas.",
    "— Então… {primary} como principal e {secondary} como secundário.",
    "Ele faz um pequeno aceno, satisfeito com a combinação.",
    "— Boas escolhas. {primary} vai dar às suas mãos um caminho para dominar, e {secondary} pode "
    "acompanhar essa jornada com aquilo que você precisar preparar antes de enfrentar a estrada.",
    "Thorin volta os olhos para você e deixa a decisão repousar por alguns segundos.",
    "— Um será o caminho que você terá mais tempo para dominar. O outro estará ao seu lado para "
    "complementar aquilo que aprender.",
    "Ele finalmente estende a mão em direção às duas bancadas, como quem encerra a escolha.",
    "— Se é esse o caminho que deseja seguir, então podemos começar.",
)

# Trocar Ofícios e Alterar (molde aprovado de Thorin).
# Fase C2 (moldes aprovados 2026-12-04): falas sem termos de jogo; o risco vira aviso ⚠️.
CHANGE_ROOT_TEXTS = (
    "Thorin afasta as ferramentas de uma das bancadas e limpa o tampo com a manga, abrindo "
    "espaço.",
    "— Toda mão pode mudar de rumo. Mas o que se aprende na bancada principal não cabe inteiro "
    "na outra. Pense no que quer dominar, e no que aceita deixar pela metade.",
)
REPLACE_PRIMARY_TEXTS = (
    "Thorin percorre as bancadas com o olhar, uma por uma, e para diante de você.",
    "— Então quer outro ofício à frente de todos. Diga qual deles vai ocupar suas mãos de "
    "verdade daqui em diante.",
)
REPLACE_SECONDARY_TEXTS = (
    "Thorin bate os dedos na bancada menor, a que fica ao lado da principal.",
    "— Uma segunda arte, para quando a primeira não bastar. Escolha qual vai ficar ao alcance "
    "da mão.",
)
HUB_TEXTS = (
    "Thorin não para o martelo quando você entra. Termina o golpe, confere a peça contra a luz "
    "do braseiro e só então a deixa esfriar na bancada.",
    "— Mãos que já aprenderam um ofício nunca mais ficam paradas. Escolha em que bancada vai "
    "trabalhar hoje.",
)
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
# Ferreiro e Curteiro trabalham na Forja; os demais usam o retrato de Thorin.
FORGE_IMAGE = "menu.forja"
FORGE_PROFESSIONS = frozenset({"blacksmith", "leatherworker"})
SECONDARY_CAP_WARNING = (
    "⚠️ O Ofício Secundário vai no máximo até o Nv. {cap}; níveis acima disso se perdem na "
    "troca."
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
        return render_thorin_hub(view.primary, view.secondary)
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
    rows = _grid(
        [_button(_label(item), f"prof:is:{primary_index}:{_index(item)}") for item in options]
    )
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


# --- Thorin com Ofícios ----------------------------------------------------------------------


def render_thorin_hub(primary: ProfessionProgress, secondary: ProfessionProgress) -> Screen:
    """Tela de Thorin para quem já possui os dois Ofícios (molde aprovado)."""
    # Um botão por linha, do Ofício Principal ao Secundário (decisão do autor 2026-12-11).
    rows = [
        [_button(_label(primary.profession_id), f"prof:own:{_index(primary.profession_id)}")],
        [_button(_label(secondary.profession_id), f"prof:own:{_index(secondary.profession_id)}")],
        [_button("🔄 Trocar Ofícios", "prof:change")],
        _back(EXIT_CALLBACK),
        _menu(),
    ]
    return _screen(THORIN_TITLE, HUB_TEXTS, rows)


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


def render_owned_detail(progress: ProfessionProgress, *, primary: bool) -> Screen:
    """Tela do Ofício (molde da Forja): narração curta, Nível, XP e Criar.

    Os botões de Forja de cada Ofício (Aprimorar, Rerrolar, Runas...) entram na Fase E2.
    """
    profession_id = progress.profession_id
    item = PROFESSION_BY_ID[profession_id]
    rows = [
        [_button("🛠️ Receitas", f"craft:list:{_index(profession_id)}:0")],
        _back("prof:root"),
        _menu(),
    ]
    text = "\n\n".join(
        (
            f"{item.emoji} <b>{escape(item.name)}</b>",
            _line(WORKBENCH_TEXT[profession_id]),
            _progress_lines(progress),
        )
    )
    image = FORGE_IMAGE if profession_id in FORGE_PROFESSIONS else THORIN_IMAGE
    return Screen(text, image, InlineKeyboardMarkup(inline_keyboard=rows), parse_mode="HTML")


def render_change_root(primary: ProfessionProgress, secondary: ProfessionProgress) -> Screen:
    first = PROFESSION_BY_ID[primary.profession_id]
    second = PROFESSION_BY_ID[secondary.profession_id]
    extra = (
        f"{field(first.emoji, first.name, 'Principal')}\n{_progress_lines(primary)}",
        f"{field(second.emoji, second.name, 'Secundário')}\n{_progress_lines(secondary)}",
        escape(SECONDARY_CAP_WARNING.format(cap=slot_cap(ProfessionSlot.SECONDARY))),
    )
    rows = [
        [
            _button("🔄 Alterar Principal", "prof:slot:p"),
            _button("🔄 Alterar Secundário", "prof:slot:s"),
        ],
        _back("prof:root"),
        _menu(),
    ]
    return _screen("🔄 <b>Trocar Ofícios</b>", CHANGE_ROOT_TEXTS, rows, extra=extra)


def render_replace_profession(slot: str, options: tuple[str, ...]) -> Screen:
    code = "p" if slot == ProfessionSlot.PRIMARY.value else "s"
    texts = REPLACE_PRIMARY_TEXTS if code == "p" else REPLACE_SECONDARY_TEXTS
    title = "🔄 <b>Alterar Principal</b>" if code == "p" else "🔄 <b>Alterar Secundário</b>"
    rows = _grid(
        [_button(_label(item), f"prof:replace:{code}:{_index(item)}") for item in options]
    )
    rows.append(_back("prof:change"))
    rows.append(_menu())
    return _screen(title, texts, rows)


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
    texts = (
        "Thorin passa o dedo pela ferramenta do ofício antigo, como quem se despede de uma velha "
        "conhecida.",
        "— Largar um ofício é largar o que suas mãos sabiam dele. Tem certeza?",
    )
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
    return _screen("🔄 <b>Confirmar Troca</b>", texts, rows, extra=extra)


def _render_swap_preview(view: ProfessionChangePreview) -> Screen:
    assert view.primary is not None and view.secondary is not None
    primary = PROFESSION_BY_ID[view.primary.profession_id]
    secondary = PROFESSION_BY_ID[view.secondary.profession_id]
    secondary_cap = slot_cap(ProfessionSlot.SECONDARY)
    demoted_level = min(view.primary.level, secondary_cap)
    texts = (
        "Thorin troca as duas bancadas de lugar com um empurrão firme, e as ferramentas "
        "tilintam.",
        "— O que estava à frente vai para o lado, e o que estava ao lado vem para a frente.",
    )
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
    return _screen("🔄 <b>Trocar Posições</b>", texts, rows, extra=extra)
