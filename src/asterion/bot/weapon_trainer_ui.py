"""Telas do Treinador de Armas (Proficiências de Armas, spec v1.0.0)."""

from html import escape

from asterion.application.weapon_proficiency import (
    TRAINER_LOCATION,
    TrainerView,
    TrainingRejected,
)
from asterion.bot.asset_catalog import npc_key
from asterion.bot.creation_ui import Screen
from asterion.bot.ui_format import (
    back_home,
    blocks,
    button,
    field,
    keyboard,
    number,
    pairs,
)
from asterion.domain.weapon_proficiency import (
    FAMILY_LABELS,
    WEAPON_IDENTITIES,
    ProficiencyFamily,
    usable_identities,
)

REJECTION_TEXT = {
    TrainingRejected.UNKNOWN_FAMILY: "Essa Proficiência não existe.",
    TrainingRejected.NOT_LEARNABLE: "Sua Classe não pode aprender essa Proficiência.",
    TrainingRejected.LOCATION_REQUIRED: f"O Treinador de Armas fica no {TRAINER_LOCATION}.",
    TrainingRejected.NOT_ENOUGH_CROWNS: "Coroas insuficientes.",
}


def _weapons(view: TrainerView, family: ProficiencyFamily) -> str:
    """Armas da família que a Classe usa: "Espada" ou "Espada e Espada de Guerra"."""
    return _names(
        [
            WEAPON_IDENTITIES[identity].label
            for identity in usable_identities(view.character_class, family)
        ]
    )


# Bloco UI 1 §2 · Treinamento de Armas (apresentação de Darian).
FAMILY_EMOJI = {
    ProficiencyFamily.SWORDS: "🗡️",
    ProficiencyFamily.BLADES: "🔪",
    ProficiencyFamily.BLUNT: "🔨",
    ProficiencyFamily.AXES: "🪓",
    ProficiencyFamily.POLEARMS: "⚔️",
    ProficiencyFamily.BOWS: "🏹",
    ProficiencyFamily.CROSSBOWS: "🏹",
    ProficiencyFamily.ARCANE_FOCI: "🔮",
    ProficiencyFamily.SHIELD: "🛡️",
}
# Fase C2 (moldes aprovados 2026-12-04): conversa de Darian no lugar do texto de catálogo.
# Cada cena é (narração, fala). As 3 variantes entram na Fase D.
WEAPONS_SCENE = (
    "Darian caminha entre os suportes e passa a mão por cabos gastos, lâminas lascadas e "
    "cordas de arco ainda tensas. Cada arma ali já salvou alguém, e já deixou alguém cair.",
    "— Cada arma pede um corpo diferente. Escolha a que quer aprender e eu mostro onde a sua "
    "mão erra.",
)
WEAPONS_SOME_NARRATION = (
    "Darian observa você segurar uma das armas do suporte e assente uma vez, sem sorrir."
)
WEAPONS_SOME_SPEECH = (
    "— {families} você já segura do jeito certo. Não vou gastar seu tempo com o que já "
    "aprendeu. Vamos ao que ainda falta."
)
WEAPONS_ALL_SCENE = (
    "Darian pega uma lâmina do suporte e a estende para você pelo cabo. Desta vez não corrige "
    "nada: só observa a sua mão fechar em volta dela.",
    "— Não tenho mais nada para lhe ensinar com o aço. O resto quem ensina é a estrada. Volte "
    "inteiro, e de vez em quando venha me mostrar que não esqueceu.",
)
FAMILY_SCENES = {
    ProficiencyFamily.SWORDS: (
        "Darian pousa duas lâminas sobre a bancada e passa os dedos pelo fio, examinando o "
        "equilíbrio antes de olhar para você.",
        "— Espada não perdoa mão indecisa. Se vai aprender a usá-la, primeiro aprenda a "
        "controlar onde termina cada golpe.",
    ),
    ProficiencyFamily.BLADES: (
        "Darian gira uma adaga entre os dedos sem olhar para ela e a crava na bancada, a um "
        "palmo da sua mão.",
        "— Lâmina curta não ganha luta pela força. Ganha porque chega antes. Se for lento, "
        "ela não serve para nada.",
    ),
    ProficiencyFamily.BLUNT: (
        "Darian ergue uma maça pesada e deixa a cabeça de ferro cair sobre um escudo velho. "
        "O estrondo ecoa pelo pátio.",
        "— Contra armadura, fio não adianta. Isto aqui não corta: quebra. Aprenda a deixar o "
        "peso trabalhar por você.",
    ),
    ProficiencyFamily.AXES: (
        "Darian apoia um machado no ombro e mostra a lasca no fio, larga como um dedo.",
        "— Machado não pede delicadeza, pede compromisso. Depois que o golpe começa, não tem "
        "volta. Garanta que vale a pena.",
    ),
    ProficiencyFamily.POLEARMS: (
        "Darian segura uma lança pelo meio e varre o chão diante de você, sem deixar você dar "
        "um passo.",
        "— Quem segura a haste decide a distância da luta. Mantenha o inimigo onde ele não "
        "alcança, e ele nunca vai alcançar.",
    ),
    ProficiencyFamily.BOWS: (
        "Darian tensiona a corda de um arco até o rosto, segura, e solta sem flecha. O estalo "
        "seco corta o pátio.",
        "— O arco é paciência. Respire, espere o vento, e só solte quando tiver certeza. "
        "Flecha perdida não volta.",
    ),
    ProficiencyFamily.CROSSBOWS: (
        "Darian arma uma besta com a manivela, devagar, e a deixa apontada para o chão.",
        "— A besta faz o trabalho pesado antes da luta. Seu trabalho é escolher o tiro, porque "
        "recarregar custa caro no meio do combate.",
    ),
    ProficiencyFamily.ARCANE_FOCI: (
        "Darian empurra um cajado na sua direção com a ponta da bota, como quem prefere não "
        "tocar.",
        "— Disso eu não entendo a parte que brilha. Mas entendo de postura: quem canaliza de "
        "guarda aberta não termina o encanto.",
    ),
    ProficiencyFamily.SHIELD: (
        "Darian bate com o punho no centro de um escudo de madeira reforçada e o empurra "
        "contra o seu peito.",
        "— Escudo não é parede. É braço. Aprenda a movê-lo antes do golpe, e não depois.",
    ),
}

SHIELD_OWNED_SCENE = (
    "Darian empurra o escudo contra o seu braço e você o ergue sem pensar, no ângulo certo.",
    "— Esse você já leva como parte do corpo. Não tenho o que corrigir.",
)
# Família que a Classe não pode aprender: Darian recusa com um motivo, sem termo de jogo.
REFUSAL_SCENES = {
    ProficiencyFamily.SWORDS: (
        "Darian tira a espada do suporte antes que você a alcance e a devolve ao lugar.",
        "— Não é esse o aço que o seu caminho pede. Eu podia ensinar, mas você ia passar a vida "
        "lutando contra o próprio corpo a cada golpe.",
    ),
    ProficiencyFamily.BLADES: (
        "Darian vira a adaga na mão e a guarda na bainha, sem oferecê-la a você.",
        "— Lâmina curta pede um jeito de se mover que não é o seu. Quem aprende contra a própria "
        "natureza morre tentando chegar perto demais.",
    ),
    ProficiencyFamily.BLUNT: (
        "Darian apoia a maça no chão e cruza as mãos sobre o cabo, sem passá-la adiante.",
        "— Peso assim não combina com o que você carrega por dentro. Eu não ensino a ninguém um "
        "golpe que vai trair a própria mão.",
    ),
    ProficiencyFamily.AXES: (
        "Darian pendura o machado de volta no gancho e balança a cabeça.",
        "— Machado exige um tipo de fúria que o seu caminho não pede. Procure a força onde ela "
        "já mora em você.",
    ),
    ProficiencyFamily.POLEARMS: (
        "Darian encosta a lança na parede, fora do seu alcance.",
        "— A haste pede quem segura a linha e não sai dela. Não é a sua forma de lutar, e eu "
        "não vou fingir que é.",
    ),
    ProficiencyFamily.BOWS: (
        "Darian afrouxa a corda do arco e o deixa sobre a bancada.",
        "— Arco pede quem luta de longe e espera. O seu caminho não ensina essa paciência, e "
        "corda mal puxada só denuncia onde você está.",
    ),
    ProficiencyFamily.CROSSBOWS: (
        "Darian desarma a besta e tira o virote do sulco.",
        "— A besta não foi feita para as suas mãos. Há armas que servem melhor a quem anda "
        "pelo seu caminho.",
    ),
    ProficiencyFamily.ARCANE_FOCI: (
        "Darian olha para o cajado e depois para você, e o deixa onde está.",
        "— Isso aí não se aprende com treino de pátio. Ou o chamado já está em você, ou não "
        "está. E em você, não está.",
    ),
    ProficiencyFamily.SHIELD: (
        "Darian segura o escudo diante do peito e não o solta.",
        "— Escudo é para quem segura a linha enquanto os outros recuam. O seu caminho luta de "
        "outro jeito, e eu não vou atrapalhar isso.",
    ),
}
ACQUIRE_LABEL = "📜 Adquirir Proficiência"
WEAPON_FAMILIES = tuple(
    family for family in ProficiencyFamily if family != ProficiencyFamily.SHIELD
)
DARIAN_IMAGE = npc_key("darian veyr")


def _family_label(family: ProficiencyFamily) -> str:
    return f"{FAMILY_EMOJI[family]} {FAMILY_LABELS[family]}"


def _scene(narration: str, speech: str) -> str:
    return f"<i>{escape(narration)}</i>\n\n{escape(speech)}"


def _names(labels: list[str]) -> str:
    """"A", "A e B", "A, B e C"."""
    if len(labels) <= 1:
        return "".join(labels)
    return f"{', '.join(labels[:-1])} e {labels[-1]}"


def _with_notice(text: str, notice: str | None) -> str:
    return f"{text}\n\n{escape(notice)}" if notice else text


def render_weapon_trainer(view: TrainerView, notice: str | None = None) -> Screen:
    """Famílias que a Classe pode aprender e ainda não tem (Escudo tem tela própria).

    Família que a Classe nunca aprende, ou já dominada, não ganha botão. Sem nenhuma
    família restante, Darian diz que não tem mais nada para ensinar com o aço.
    """
    entries = [entry for entry in view.entries if entry.family != ProficiencyFamily.SHIELD]
    owned = [FAMILY_LABELS[entry.family] for entry in entries if entry.owned]
    missing = [entry.family for entry in entries if not entry.owned]
    heading = "⚔️ <b>Treinamento de Armas</b>"
    if not owned:
        text = blocks(heading, _scene(*WEAPONS_SCENE))
    elif not missing:
        text = blocks(heading, _scene(*WEAPONS_ALL_SCENE))
    else:
        # Proficiências e o comentário de Darian sobre o que já foi aprendido ficam na tela
        # da família (decisão do autor 2026-12-04).
        text = blocks(heading, _scene(*WEAPONS_SCENE))
    buttons = [
        button(_family_label(family), f"wpt:c:{family.value}") for family in missing
    ]
    return Screen(
        _with_notice(text, notice),
        DARIAN_IMAGE,
        keyboard(*pairs(buttons), *back_home("refuge:darian")),
        "HTML",
    )


def render_weapon_family(
    view: TrainerView, family: ProficiencyFamily, notice: str | None = None
) -> Screen:
    """Família: cena de Darian, armas da Classe e Custo (spec v1.0.0), ``Dominada`` ou recusa."""
    entry = next((entry for entry in view.entries if entry.family == family), None)
    if family == ProficiencyFamily.SHIELD:
        heading, back_to = "🛡️ <b>Treinamento de Escudos</b>", "refuge:darian"
    else:
        heading = f"{FAMILY_EMOJI[family]} <b>{FAMILY_LABELS[family]}</b>"
        back_to = "wpt:root"
    rows = []
    if entry is None:
        text = blocks(heading, _scene(*REFUSAL_SCENES[family]))
    elif entry.owned:
        if family == ProficiencyFamily.SHIELD:
            scene = SHIELD_OWNED_SCENE
        else:
            speech = WEAPONS_SOME_SPEECH.format(families=FAMILY_LABELS[family])
            scene = (WEAPONS_SOME_NARRATION, speech)
        text = blocks(heading, _scene(*scene), field("📜", "Proficiência", "Dominada"))
    else:
        weapons_emoji = "🛡️" if family == ProficiencyFamily.SHIELD else "⚔️"
        weapons = _weapons(view, family)
        details = "\n".join(
            line
            for line in (
                field(weapons_emoji, "Armas", weapons) if weapons else None,
                field("🪙", "Custo", f"{number(view.next_terms.cost_crowns)} Coroas"),
            )
            if line
        )
        text = blocks(heading, _scene(*FAMILY_SCENES[family]), details)
        if view.at_trainer:
            rows = [[button(ACQUIRE_LABEL, f"wpt:ok:{family.value}")]]
    return Screen(
        _with_notice(text, notice),
        DARIAN_IMAGE,
        keyboard(*rows, *back_home(back_to)),
        "HTML",
    )
