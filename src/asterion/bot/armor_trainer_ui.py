"""Aba "Armaduras" do Treinador (Proficiências de Armadura, spec Classes de Armadura v1.0.0)."""

from html import escape

from aiogram.types import InlineKeyboardButton

from asterion.application.armor_proficiency import ArmorTrainerView, ArmorTrainingRejected
from asterion.application.weapon_proficiency import TRAINER_LOCATION
from asterion.bot.creation_ui import Screen
from asterion.bot.tdo_navigation_labels import MAIN_MENU_CALLBACK, MAIN_MENU_LABEL
from asterion.bot.ui_format import back, blocks, button, field, keyboard, narrative, number, pairs
from asterion.domain.armor_proficiency import ARMOR_TERMS
from asterion.domain.regional_equipment import ARMOR_CLASS_BONUS

REJECTION_TEXT = {
    ArmorTrainingRejected.UNKNOWN_CLASS: "Essa Proficiência de Armadura não existe.",
    ArmorTrainingRejected.LOCATION_REQUIRED: f"O Treinador fica no {TRAINER_LOCATION}.",
    ArmorTrainingRejected.NOT_ENOUGH_CROWNS: "Coroas insuficientes.",
}


def _number(value: int) -> str:
    return f"{value:,}".replace(",", ".")


def _button(text: str, callback: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(text=text, callback_data=callback)


def _main_menu() -> list[InlineKeyboardButton]:
    return [button(MAIN_MENU_LABEL, MAIN_MENU_CALLBACK)]


def _bonus(armor_class: str) -> str:
    evasion, block = ARMOR_CLASS_BONUS[armor_class]
    parts = []
    if float(evasion):
        parts.append(f"Esquiva +{evasion.replace('.', ',')}")
    if float(block):
        parts.append(f"Bloqueio +{block.replace('.', ',')}")
    return " · ".join(parts)


# Bloco UI 1 §2 · Treinamento de Armaduras (apresentação de Darian Veyr).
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
# Cena por categoria: (narração, fala). ``domain`` = personagem tem a Proficiência;
# ``training`` = ainda não tem. Cada categoria tem texto próprio, nunca só o nome trocado.
ARMOR_SCENES = {
    "veste": {
        "training": (
            "Darian puxa uma veste de linho grosso da prateleira e a deixa sobre a bancada. "
            "Não há placa nem couro aqui, só tecido costurado para não atrapalhar quem a veste.",
            "— Veste não impede golpe nenhum. Ela ensina o corpo a não se enrolar nas próprias "
            "roupas quando a luta começa. Aprenda isso antes de pensar em outra proteção.",
        ),
        "domain": (
            "Darian observa você vestir a peça sem olhar para as costuras. Ele não comenta o "
            "gesto; apenas assente uma vez, como quem registra algo que já sabia.",
            "— Você já sabe vestir sem perder o movimento. Isso poupa tempo, e tempo costuma "
            "ser a única coisa que a veste lhe dá.",
        ),
    },
    "leve": {
        "training": (
            "Darian segura a peça de Armadura Leve diante de você e aponta para as correias "
            "e articulações.",
            "— Você ainda não aprendeu a lutar dentro dela. Antes de vestir uma armadura, "
            "precisa entender como ela acompanha seus movimentos — e onde começa a atrapalhá-los.",
        ),
        "domain": (
            "Darian observa o jeito como você toca o couro e ajusta as correias sem hesitar. "
            "Um breve aceno confirma que ele percebeu a familiaridade.",
            "— Essa você já conhece. Leveza não é falta de proteção; é saber quanto movimento "
            "ainda sobra depois que o aço deixa de pesar.",
        ),
    },
    "media": {
        "training": (
            "Darian bate com os nós dos dedos numa placa de Armadura Média, reforçada com couro "
            "e malha, e espera o som antes de recolocá-la no suporte.",
            "— Média protege mais, mas cobra o movimento que tira de você. Antes de aceitá-la, "
            "descubra quanta agilidade pode perder sem perder a luta.",
        ),
        "domain": (
            "Darian nota como você encaixa o peitoral e ajusta a malha sem perder o equilíbrio. "
            "Ele não elogia; apenas aponta a próxima peça da bancada.",
            "— Você já entende o peso que aceita carregar. Agora a pergunta é outra: quando "
            "precisar correr, o que ainda consegue fazer com essa proteção?",
        ),
    },
    "pesada": {
        "training": (
            "Darian apoia uma Armadura Pesada num cavalete. As placas são grossas, e ele deixa a "
            "mão sobre o aço por um longo instante, como quem mede a carga antes de falar.",
            "— Pesada não é para quem quer correr. É para quem aguenta ficar de pé quando os "
            "outros caem. Sem treino, ela vira a sua sepultura.",
        ),
        "domain": (
            "Darian percebe que você já prende as placas sem que se soltem no meio do movimento. "
            "Ele assente, devagar, e volta a olhar para o aço.",
            "— Você já carrega esse peso sem deixar que ele vença você. Continue assim: o aço "
            "protege só enquanto quem o veste sabe onde ele termina.",
        ),
    },
}


def _scene(narration: str, speech: str) -> str:
    return f"{narrative(narration)}\n\n{escape(speech)}"


def render_armor_trainer(view: ArmorTrainerView, notice: str | None = None) -> Screen:
    text = blocks(
        "🥋 <b>Treinamento de Armaduras</b>",
        _scene(ARMOR_TRAINER_NARRATION, ARMOR_TRAINER_SPEECH),
    )
    if notice:
        text += f"\n\n{escape(notice)}"
    options = [
        button(ARMOR_BUTTONS[entry.terms.armor_class], f"apt:c:{entry.terms.armor_class}")
        for entry in view.entries
    ]
    return Screen(
        text,
        "menu",
        keyboard(*pairs(options), back("refuge:darian"), _main_menu()),
        "HTML",
    )


def render_armor_class(
    view: ArmorTrainerView, armor_class: str, notice: str | None = None
) -> Screen:
    """Categoria: cena de Darian (com ou sem Proficiência) e só o Custo (sem Nível)."""
    terms = ARMOR_TERMS[armor_class]
    owned = any(e.owned and e.terms.armor_class == armor_class for e in view.entries)
    if owned:
        details = field("📜", "Proficiência", "Adquirida")
        rows = []
        scene = ARMOR_SCENES[armor_class]["domain"]
    else:
        details = field("💰", "Custo", f"{number(terms.cost_crowns)} Coroas")
        rows = (
            [[button("🥋 Adquirir Proficiência", f"apt:ok:{armor_class}")]]
            if view.at_trainer
            else []
        )
        scene = ARMOR_SCENES[armor_class]["training"]
    text = blocks(f"<b>{ARMOR_BUTTONS[armor_class]}</b>", _scene(*scene), details)
    if notice:
        text += f"\n\n{escape(notice)}"
    return Screen(
        text, "menu", keyboard(*rows, back("apt:root"), _main_menu()), "HTML"
    )
