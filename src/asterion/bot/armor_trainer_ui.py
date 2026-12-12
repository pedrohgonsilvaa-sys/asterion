"""Aba "Armaduras" do Treinador (Proficiências de Armadura, spec Classes de Armadura v1.0.0)."""

from decimal import Decimal
from html import escape

from asterion.application.armor_proficiency import ArmorTrainerView, ArmorTrainingRejected
from asterion.application.weapon_proficiency import TRAINER_LOCATION
from asterion.bot.asset_catalog import npc_key
from asterion.bot.creation_ui import Screen
from asterion.bot.ui_format import back_home, blocks, button, column, field, keyboard, number
from asterion.domain.armor_proficiency import ARMOR_TERMS
from asterion.domain.regional_equipment import ARMOR_CLASS_BONUS

REJECTION_TEXT = {
    ArmorTrainingRejected.UNKNOWN_CLASS: "Essa Proficiência de Armadura não existe.",
    ArmorTrainingRejected.LOCATION_REQUIRED: f"O Treinador fica no {TRAINER_LOCATION}.",
    ArmorTrainingRejected.NOT_ENOUGH_CROWNS: "Coroas insuficientes.",
}
DARIAN_IMAGE = npc_key("darian veyr")
ACQUIRE_LABEL = "📜 Adquirir Proficiência"


def _percent(value: str) -> str:
    """``0.75`` -> ``0,75``; ``1.00`` -> ``1``."""
    return f"{Decimal(value).normalize():f}".replace(".", ",")


def _bonus_lines(armor_class: str) -> list[str]:
    """Esquiva e Bloqueio de cada peça (spec Classes de Armadura v1.0.0); 0 não aparece."""
    evasion, block = ARMOR_CLASS_BONUS[armor_class]
    lines = []
    if Decimal(evasion):
        lines.append(field("⚡️", "Esquiva", f"+{_percent(evasion)}%"))
    if Decimal(block):
        lines.append(field("💢", "Bloqueio", f"+{_percent(block)}%"))
    return lines


# Bloco UI 1 §2 · Treinamento de Armaduras (apresentação de Darian).
ARMOR_BUTTONS = {
    "veste": "👘 Vestes",
    "leve": "🥋 Leve",
    "media": "🦺 Média",
    "pesada": "⛑️ Pesada",
}
ARMOR_TRAINER_NARRATION = (
    "Darian atravessa a oficina entre couro, placas e peças ainda marcadas pela estrada. "
    "Ele ergue uma das proteções e pesa o material nas mãos antes de devolvê-la ao suporte."
)
ARMOR_TRAINER_SPEECH = (
    "— Armadura não existe para deixar você bonito. Existe para garantir que o golpe que "
    "deveria derrubar você não seja o último."
)
# Fase C2 (moldes aprovados 2026-12-04): cena de "ainda não aprendeu" por categoria; a
# categoria aprendida sai da lista, então as cenas de domínio saíram.
ARMOR_SCENES = {
    "veste": (
        "Darian puxa uma veste de linho grosso da prateleira e a deixa sobre a bancada. "
        "Não há placa nem couro aqui, só tecido costurado para não atrapalhar quem a veste.",
        "— Veste não impede golpe nenhum. Ela ensina o corpo a não se enrolar nas próprias "
        "roupas quando a luta começa. Aprenda isso antes de pensar em outra proteção.",
    ),
    "leve": (
        "Darian segura a peça de Armadura Leve diante de você e aponta para as correias "
        "e articulações.",
        "— Você ainda não aprendeu a lutar dentro dela. Antes de vestir uma armadura, "
        "precisa entender como ela acompanha seus movimentos, e onde começa a atrapalhá-los.",
    ),
    "media": (
        "Darian bate com os nós dos dedos numa placa de Armadura Média, reforçada com couro "
        "e malha, e espera o som antes de recolocá-la no suporte.",
        "— Média protege mais, mas cobra o movimento que tira de você. Antes de aceitá-la, "
        "descubra quanta agilidade pode perder sem perder a luta.",
    ),
    "pesada": (
        "Darian apoia uma Armadura Pesada num cavalete. As placas são grossas, e ele deixa a "
        "mão sobre o aço por um longo instante, como quem mede a carga antes de falar.",
        "— Pesada não é para quem quer correr. É para quem aguenta ficar de pé quando os "
        "outros caem. Sem treino, ela vira a sua sepultura.",
    ),
}
# Categoria aprendida: mesmo molde das Armas (narração + fala com o nome da categoria).
ARMOR_OWNED_NARRATION = (
    "Darian observa você ajustar as correias de uma das peças e assente uma vez, sem sorrir."
)
ARMOR_OWNED_SPEECH = (
    "— {name} você já usa sem perder o movimento. Não vou gastar seu tempo com o que já "
    "aprendeu. Vamos ao que ainda falta."
)
ARMOR_ALL_SCENE = (
    "Darian observa você ajustar as correias de uma placa sem precisar de ajuda e cruza os "
    "braços.",
    "— Do linho ao aço, você já sabe o peso de cada um. O que falta agora é escolher o que "
    "vestir a cada estrada, e isso nenhum mestre decide por você.",
)


def _scene(narration: str, *speeches: str) -> str:
    return blocks(f"<i>{escape(narration)}</i>", *(escape(speech) for speech in speeches))


def _label(armor_class: str) -> str:
    """``Leve``, sem emoji (nome usado na fala e em Proficiências)."""
    return ARMOR_BUTTONS[armor_class].split(" ", 1)[1]


def render_armor_trainer(view: ArmorTrainerView, notice: str | None = None) -> Screen:
    """Categorias ainda não dominadas; a Proficiência dominada não ganha botão."""
    owned = [_label(e.terms.armor_class) for e in view.entries if e.owned]
    missing = [e.terms.armor_class for e in view.entries if not e.owned]
    heading = "🥋 <b>Treinamento de Armaduras</b>"
    if not owned:
        text = blocks(heading, _scene(ARMOR_TRAINER_NARRATION, ARMOR_TRAINER_SPEECH))
    elif not missing:
        text = blocks(heading, _scene(*ARMOR_ALL_SCENE))
    else:
        # Proficiência fica na tela da categoria (decisão do autor 2026-12-04).
        text = blocks(heading, _scene(ARMOR_TRAINER_NARRATION, ARMOR_TRAINER_SPEECH))
    if notice:
        text += f"\n\n{escape(notice)}"
    buttons = [
        button(ARMOR_BUTTONS[e.terms.armor_class], f"apt:c:{e.terms.armor_class}")
        for e in view.entries
        if not e.owned
    ]
    # Uma categoria por linha (decisão do autor 2026-12-11).
    return Screen(
        text,
        DARIAN_IMAGE,
        keyboard(*column(*buttons), *back_home("refuge:darian")),
        "HTML",
    )


def render_armor_class(
    view: ArmorTrainerView, armor_class: str, notice: str | None = None
) -> Screen:
    """Categoria: cena de Darian, bônus de cada peça e Custo (sem Nível)."""
    terms = ARMOR_TERMS[armor_class]
    owned = any(e.owned and e.terms.armor_class == armor_class for e in view.entries)
    if owned:
        body = _scene(
            ARMOR_OWNED_NARRATION, ARMOR_OWNED_SPEECH.format(name=_label(armor_class))
        )
        details = field("📜", "Proficiência", "Dominada")
        rows = []
    else:
        body = _scene(*ARMOR_SCENES[armor_class])
        details = "\n".join(
            (
                *_bonus_lines(armor_class),
                field("🪙", "Custo", f"{number(terms.cost_crowns)} Coroas"),
            )
        )
        rows = [[button(ACQUIRE_LABEL, f"apt:ok:{armor_class}")]] if view.at_trainer else []
    emoji, name = ARMOR_BUTTONS[armor_class].split(" ", 1)
    text = blocks(f"{emoji} <b>{name}</b>", body, details)
    if notice:
        text += f"\n\n{escape(notice)}"
    return Screen(
        text, DARIAN_IMAGE, keyboard(*rows, *back_home("apt:root")), "HTML"
    )
