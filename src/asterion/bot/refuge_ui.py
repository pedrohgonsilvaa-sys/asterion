"""Telas locais do Refúgio do Ocaso (Contrato Mestre de Telas UI v1.0.0 §7–§14).

Refúgio-local, Braseiro do Refúgio e os NPCs do abrigo. O HUD principal fica em
``world_ui.refuge_hud_text``. Regras (descanso, Proficiências) seguem nos
serviços existentes; aqui só há apresentação.
"""

from __future__ import annotations

from decimal import Decimal
from html import escape

from asterion.bot.armor_trainer_ui import ARMOR_ALL_SCENE
from asterion.bot.asset_catalog import location_key, npc_key
from asterion.bot.creation_ui import Screen
from asterion.bot.region_npcs import REFUGES, RegionNpc, localize_text
from asterion.bot.ui_format import (
    HP_FILL,
    back,
    back_home,
    bar,
    blocks,
    button,
    column,
    keyboard,
    mono,
    narrative,
    number,
    pairs_last_alone,
)
from asterion.bot.weapon_trainer_ui import SHIELD_OWNED_SCENE, WEAPONS_ALL_SCENE
from asterion.domain import story
from asterion.domain.region_hubs import REGION_HUBS, NpcRole
from asterion.domain.tdo_hub import REFUGE_LABEL

# Bloco UI 1 §8 item 1: o Refúgio usa a arte do Refúgio, nunca a do Braseiro.
REFUGE_IMAGE_KEY = location_key(REFUGE_LABEL)

CB_LOCAL = "refuge:local"
CB_BRAZIER = "refuge:brazier"
CB_REST = "refuge:rest"
CB_DARIAN = "refuge:darian"
CB_ALDA = "refuge:alda"
CB_OREN = "refuge:oren"
CB_VAEL = "refuge:vael"
CB_SILA = "refuge:sila"
CB_SHOP = "shop:root"
CB_HUD = "menu:back"
CB_ADVENTURE = "adv:hub"
CB_PROFESSIONS = "character:professions"
CB_PATH = "character:path"
CB_FORGE = "forge:root"
CB_WAREHOUSE = "warehouse:root:refuge"

REFUGE_TEXT = (
    "Muros remendados com pedra de ruína seguram o vento e a cinza do lado de fora. No "
    "centro, o braseiro nunca se apaga, e à volta dele o abrigo trabalha sem pressa: o "
    "martelo de Thorin, a pena de Oren, o tilintar dos frascos de Sila.\n\n"
    "Aqui ninguém pergunta de onde você veio, só se pretende voltar para a estrada. "
    "Há quem durma sentado, de armas ao colo, e quem encare o fogo em silêncio, contando "
    "os que não voltaram. O Refúgio não promete nada além de calor, pedra firme e uma "
    "noite sem sobressaltos."
)
# Molde 23 (texto copiado sem alteração).
BRAZIER_TEXT = (
    "Entre pedras antigas, o fogo permanece aceso, lançando sua luz sobre o abrigo e mantendo "
    "as sombras da estrada à distância. Aqui, o mundo parece silenciar por um instante.\n\nO corpo "
    "encontra descanso, as feridas podem ser cuidadas e o cansaço, enfim, cede. Mas o abrigo é "
    "apenas uma pausa — cedo ou tarde, as chamas ficarão para trás e a estrada chamará por você "
    "outra vez."
)
BRAZIER_RECOVERED_TEXT = (
    "Depois de algum tempo junto às brasas, o calor devolve suas forças. As feridas se fecham "
    "devagar e o cansaço se desfaz como cinza ao vento. Você está pronto para seguir de novo."
)
# Decisão do autor 2026-11-29: título em negrito. Botões levam só o primeiro nome.
# Decisão do autor 2026-12-02: narração em itálico e fala em texto normal.
DARIAN = "⚔️ Darian, o Mestre de Armas"
ALDA = "🧭 Alda, a Guardiã do Refúgio"
OREN = "🖋️ Oren, o Cronista das Cinzas"
SILA = "🧪 Sila, a Alquimista"
VAEL = "🎖️ Vael, o Veterano"

# Cada fala é (narração, fala): narração em texto normal, fala em itálico.
DARIAN_LINES = (
    (
        "Darian ergue os olhos da lâmina que afiava. O som da pedra contra o aço para de "
        "repente, e ele mede você dos pés à cabeça, como quem avalia uma arma recém-chegada."
    ),
    "— Postura torta, punho fraco. A estrada cobra caro de quem confia só na coragem.",
    "Ele apoia a espada na bancada e aponta para os suportes de armas e armaduras.",
    (
        "— Aqui se aprende a segurar o aço do jeito certo. Escolha o que quer treinar, e "
        "não me faça repetir a mesma correção duas vezes."
    ),
)
ALDA_LINES = (
    (
        "Alda fecha um livro de contas e afasta a lamparina para enxergar melhor quem chega. "
        "Há cinza nas botas dela, como em quem ainda faz a ronda dos muros pessoalmente."
    ),
    "— Mais um rosto vindo da estrada. Ótimo. Ainda há gente viva lá fora, então.",
    "Ela cruza os braços e olha na direção do portão.",
    (
        "— Enquanto o braseiro estiver aceso, este lugar se mantém de pé. Se precisar de "
        "abrigo, há abrigo. Se trouxer problemas, venha falar comigo antes que eles cheguem "
        "aos muros."
    ),
)
OREN_LINES = (
    (
        "Oren não ergue a pena de imediato. Termina a linha que escrevia, sopra a tinta e só "
        "então olha para você, por cima de uma pilha de registros amarelados. Atrás dele, no "
        "mural de madeira, pedidos de socorro e recompensas disputam espaço com nomes riscados."
    ),
    "— Todo viajante que passa por aquela porta vira uma linha nestes livros. E o que a estrada "
    "pede agora, eu também anoto no mural.",
    "Ele vira algumas páginas, marcadas por nomes riscados e datas que ninguém mais lembra.",
    (
        "— Alguns viram capítulos. Outros, só uma nota à margem. Se quiser saber o que ainda "
        "precisa ser feito lá fora, as missões estão aqui. Volte inteiro e eu me certifico de que "
        "a sua história não se perca nas cinzas."
    ),
)
SILA_LINES = (
    (
        "Sila confere o rótulo de um frasco contra a luz da lamparina e o devolve à "
        "prateleira, entre dezenas de outros. Poções vermelhas, tinturas turvas e pós de cor "
        "estranha se alinham do chão ao teto, e o cheiro de ervas secas toma o abrigo inteiro."
    ),
    (
        "— Cada frasco aqui tem um nome e um preço. Diga onde dói, ou o que pretende "
        "enfrentar, e eu digo qual deles volta para casa com você. Remédio errado mata mais "
        "que a ferida. Por isso, aqui, quem escolhe sou eu."
    ),
)
VAEL_LINES = (
    (
        "Vael observa o pátio de treino sem se virar quando você chega. O bastão simples "
        "repousa no ombro, e as cicatrizes discretas no antebraço mostram anos de prática."
    ),
    "— Você veio ver o que sabe fazer, ou o que acha que sabe? Dá na mesma para mim.",
    "Ele aponta com o queixo para o círculo de terra batida no centro do pátio.",
    (
        "— Cada classe tem a sua disciplina, mas o fundamento é o mesmo. Quando estiver "
        "pronto para ser avaliado, fale comigo. Eu corrijo só o essencial."
    ),
)



def npc_text(title: str, lines: tuple[str, ...]) -> str:
    """Título em negrito; narração em itálico; fala (``— ...``) em texto normal."""
    parts = [f"<b>{escape(title)}</b>"]
    parts.extend(
        escape(line) if line.startswith("— ") else f"<i>{escape(line)}</i>" for line in lines
    )
    return blocks(*parts)


def _regional_refuge(region_key: str, visitor: tuple[str, int] | None = None) -> Screen:
    """Refúgio das Regiões 2 a 6, no molde do Refúgio do Ocaso."""
    refuge, hub = REFUGES[region_key], REGION_HUBS[region_key]
    # Mesma ordem do Ocaso: coordenação, registro, treino, Ofícios, loja e Mentor.
    order = (NpcRole.LEADER, NpcRole.REGISTRAR, NpcRole.TRAINER)
    people = [
        *(npc for role in order for npc in refuge.npcs if npc.role is role),
        refuge.artisan,
        *(npc for npc in refuge.npcs if npc.role not in order),
    ]
    rows = pairs_last_alone(
        [
            button(
                person.button,
                f"refuge:{person.role.value}"
                if isinstance(person, RegionNpc)
                else CB_PROFESSIONS,
            )
            for person in people
        ]
    )
    if visitor is not None:
        # Botão provisório da história: quem espera para abrir um ato novo.
        label, act = visitor
        rows = [[button(label, f"story:begin:{act}")], *rows]
    return Screen(
        blocks(f"{hub.emoji} <b>{escape(hub.hub)}</b>", narrative(refuge.refuge_text)),
        location_key(hub.hub),
        keyboard(*rows, *back_home(CB_ADVENTURE)),
        "HTML",
    )


def brazier_label(region_key: str) -> str:
    """Nome do Braseiro do refúgio da Região."""
    from asterion.application.road import BRAZIER_DETAILS

    return BRAZIER_DETAILS[REGION_HUBS[region_key].brazier_id][1]


def render_refuge_local(
    region_key: str = "tdo", visitor: tuple[str, int] | None = None
) -> Screen:
    """Refúgio-local (Contrato Mestre de Telas UI v1.0.0 §7): serviços e pessoas do abrigo.

    Sem Travessia (deslocamento regional é pelo Mapa); Ofícios,
    Caminho e Armazém abrem os sistemas existentes.
    """
    if region_key in REFUGES:
        return _regional_refuge(region_key, visitor)
    text = blocks("🌘 <b>Refúgio do Ocaso</b>", narrative(REFUGE_TEXT))
    # Fase C2: 6 NPCs em pares. O Braseiro do Refúgio fica no menu ⛰️ Aventura (decisão do
    # autor 2026-12-24). Retornar volta à ⛰️ Aventura (antes chamava ``tdo:explore`` e
    # disparava um Desbravar).
    rows = pairs_last_alone(
        [
            button("🧭 Alda", CB_ALDA),
            button("🖋️ Oren", CB_OREN),
            button("⚔️ Darian", CB_DARIAN),
            button("⚒️ Thorin", CB_PROFESSIONS),
            button("🧪 Sila", CB_SILA),
            button("🎖️ Vael", CB_VAEL),
        ]
    )
    return Screen(
        text,
        REFUGE_IMAGE_KEY,
        keyboard(*rows, *back_home(CB_ADVENTURE)),
        "HTML",
    )


def brazier_status(
    name: str, hp: Decimal | int, max_hp: Decimal | int, *, emoji: str, guild_tag: str | None
) -> str:
    """Bloco de status do Braseiro: só identidade, HP e barra (sem Vigor)."""
    tag = f"[{escape(guild_tag)}] " if guild_tag else ""
    return "\n".join(
        (
            f"<b>{emoji} {tag}{escape(name)}</b>",
            f"❤️ {mono(f'{number(int(hp))}/{number(int(max_hp))}')}",
            bar(hp, max_hp, HP_FILL),
        )
    )


def render_refuge_brazier(
    name: str,
    hp: Decimal | int,
    max_hp: Decimal | int,
    *,
    emoji: str,
    guild_tag: str | None = None,
    recovered: bool = False,
    region_key: str = "tdo",
) -> Screen:
    """Braseiro do Refúgio; ``Recuperar-se`` só aparece com HP abaixo do máximo."""
    text = blocks(
        f"🔥 <b>{brazier_label(region_key)}</b>",
        narrative(BRAZIER_RECOVERED_TEXT if recovered else BRAZIER_TEXT),
        brazier_status(name, hp, max_hp, emoji=emoji, guild_tag=guild_tag),
    )
    rows = [] if hp >= max_hp else column(button("🔥 Descansar", CB_REST))
    brazier_id = REGION_HUBS[region_key].brazier_id
    return Screen(text, brazier_id, keyboard(*rows, back(CB_ADVENTURE)), "HTML")


# Falas de "nada para ensinar" (Bloco 4): uma por categoria já esgotada, e uma quando as três
# estão prontas. As de categoria reaproveitam a fala de cada treinador.
DARIAN_ALL_DONE_SCENE = (
    "Darian não corrige mais nenhum golpe. Ele pendura cada arma, cada peça e cada escudo "
    "no lugar, sem pressa.",
    "— Você já aprendeu tudo que eu tinha para lhe ensinar: lâmina, couro e escudo. O resto "
    "quem ensina é a estrada. Volte inteiro.",
)
DARIAN_CATEGORY_SCENES = {
    "weapons": WEAPONS_ALL_SCENE,
    "armor": ARMOR_ALL_SCENE,
    "shield": SHIELD_OWNED_SCENE,
}


def render_darian(
    done: frozenset[str] = frozenset(),
    all_done: bool = False,
    *,
    shield: bool = True,
    region_key: str = "tdo",
) -> Screen:
    """Darian: treinamento de armas, armaduras e escudos.

    ``done`` traz as categorias já esgotadas (``weapons``, ``armor``, ``shield``); ``all_done``
    liga a fala das três juntas, que substitui as falas de categoria. ``shield=False`` (a
    Classe não aprende escudo) tira o botão de Escudos: a tela não aparece para ela.
    """
    trainings = [
        button("⚔️ Treinamento de Armas", "wpt:root"),
        button("🥋 Treinamento de Armaduras", "apt:root"),
    ]
    if shield:
        trainings.append(button("🛡️ Treinamento de Escudos", "wpt:shield"))
    if all_done:
        extra = DARIAN_ALL_DONE_SCENE
    else:
        extra = tuple(
            line
            for key in ("weapons", "armor", "shield")
            if key in done
            for line in DARIAN_CATEGORY_SCENES[key]
        )
    if region_key in REFUGES:
        trainer = REFUGES[region_key].npc(NpcRole.TRAINER)
        if REFUGES[region_key].npc(NpcRole.MENTOR) is trainer:
            trainings.append(button("🎖️ Provações de Classe", CB_PATH))
        # As cenas de Darian passam para a voz do treinador da Região.
        scene = tuple(
            localize_text(line if line.startswith("— ") else f"<i>{line}</i>", region_key)
            .removeprefix("<i>")
            .removesuffix("</i>")
            for line in extra
        )
        return _npc(
            trainer.title, trainer.lines + scene, npc_key(trainer.portrait), *trainings
        )
    return Screen(
        npc_text(DARIAN, DARIAN_LINES + extra),
        npc_key("darian veyr"),
        keyboard(*column(*trainings), *back_home(CB_LOCAL)),
        "HTML",
    )


def _npc(title: str, lines: tuple[str, ...], image: str, *buttons) -> Screen:
    return Screen(
        npc_text(title, lines),
        image,
        keyboard(*column(*buttons), *back_home(CB_LOCAL)),
        "HTML",
    )


def render_region_npc(
    region_key: str, role: NpcRole, *, mission: str | None = None, diary: bool = False
) -> Screen:
    """NPC de refúgio pela função, em qualquer Região (treinador: ``render_darian``).

    ``mission``: missão da história, no líder da Região do ato (Alda, Dara). ``diary``: botão
    do Diário de Missões no registrador de qualquer Região.
    """
    from asterion.application.contracts import is_enabled

    if region_key not in REFUGES:
        if role is NpcRole.LEADER:
            return render_alda(mission)
        if role is NpcRole.REGISTRAR:
            return render_oren(diary=diary)
        return {
            NpcRole.TRAINER: render_darian,
            NpcRole.MERCHANT: render_sila,
            NpcRole.MENTOR: render_vael,
        }[role]()
    npc = REFUGES[region_key].npc(role)
    if npc.role is NpcRole.TRAINER:
        return render_darian(region_key=region_key)
    buttons = {
        NpcRole.REGISTRAR: [
            *([button("📖 Diário de Missões", "story:diary")] if diary else []),
            *([button("📜 Contratos", "ctr:root")] if is_enabled() else []),
        ],
        NpcRole.MERCHANT: [button("🛒 Loja de Suprimentos", CB_SHOP)],
        NpcRole.MENTOR: [button("🎖️ Provações de Classe", CB_PATH)],
        NpcRole.LEADER: (
            [button(mission, "story:talk")]
            if mission and story.act_of_region(region_key)
            else []
        ),
    }.get(npc.role, [])
    return _npc(npc.title, npc.lines, npc_key(npc.portrait), *buttons)


def render_alda(mission: str | None = None) -> Screen:
    """``mission``: nome da missão da história, só quando há o que receber ou entregar."""
    buttons = [button(mission, "story:talk")] if mission else []
    return _npc(ALDA, ALDA_LINES, npc_key("alda veyr"), *buttons)


def render_oren(*, diary: bool = False) -> Screen:
    """Oren entrega os Contratos das Terras do Ocaso (decisão do autor 2026-12-23).

    ``diary``: botão do Diário de Missões, com a história em 6 atos ligada.
    """
    from asterion.application.contracts import is_enabled

    buttons = [
        *([button("📖 Diário de Missões", "story:diary")] if diary else []),
        *([button("📜 Contratos", "ctr:root")] if is_enabled() else []),
    ]
    return _npc(OREN, OREN_LINES, npc_key("oren cal"), *buttons)




def render_sila() -> Screen:
    """Sila, Alquimista: fala e entrada da loja (telas em ``npc_shop_ui``)."""
    return _npc(SILA, SILA_LINES, npc_key("sila renn"), button("🛒 Loja de Suprimentos", CB_SHOP))


def render_vael() -> Screen:
    """Vael conduz as Provações de Classe (Bíblia v4.0.7), que ficam no Caminho."""
    return _npc(VAEL, VAEL_LINES, npc_key("vael orin"), button("🎖️ Provações de Classe", CB_PATH))


