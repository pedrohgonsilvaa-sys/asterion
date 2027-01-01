"""Telegram screens of the Prologue: road scenes, first combat, outcome and ending.

Every player-facing name comes from the persisted character; nothing here may
carry a fixed protagonist name.

Narração: cada etapa tem 3 variantes de texto. A variante é escolhida de forma
estável (mesma semente -> mesmo texto), para que a mesma tela não mude a cada toque.
"""

import re
import zlib
from decimal import Decimal
from functools import lru_cache
from html import escape

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.prologue import PURSE_CROWNS, VICTORY_CROWNS
from asterion.bot.creation_ui import Screen
from asterion.domain.prologue import REWARD_XP, prologue_enemy_for_name

SCENE_PREFIX = "pl:"
COMBAT_ENTRY = "prologue:continue"
FLAME_CALLBACK = "pl:chama"
ENDING_CALLBACK = "menu:back"
BAR_SEGMENTS = 10
ENCOUNTER_LOCATION = "tdo.location.estrada_das_cinzas"
ROAD_IMAGE_KEY = "local:Estrada das Cinzas"
# Image key of every Prologue state (resolved by asset_catalog.build_asset_images: a dedicated
# ``prologo_*`` file when it exists, otherwise the closest canonical art already shipped).
SCENE_IMAGE_PREFIX = "prologue."
OUTCOME_VICTORY_IMAGE = "prologue.vitoria"
OUTCOME_DEFEAT_IMAGE = "prologue.derrota"
BRAZIER_IMAGE = "brazier_estrada"
ENDING_IMAGE = "region.tdo"  # arte da região Terras do Ocaso (assets/maps/terras do ocaso)
NARRATIVE_VARIANTS = 3
_CONTINUE = "🛤️ Avançar"
PURSE_LINE = f"🪙 <code>{PURSE_CROWNS} Coroas</code>"
RESIDUE_LINE = "⚱️ <code>1 Resíduo do Ocaso</code>"
VICTORY_REWARD_LINES = (
    f"✨ <code>{REWARD_XP} XP</code>",
    f"🪙 <code>{VICTORY_CROWNS} {'Coroa' if VICTORY_CROWNS == 1 else 'Coroas'}</code>",
)
PURSE_NODE = "destrocos"


def pick_variant(variants: tuple[str, ...], key: str, seed: object = None) -> str:
    """Escolhe uma das variantes de forma estável para a mesma ``seed``.

    ``key`` separa as famílias de texto (cena, combate, braseiro...) para que a mesma
    semente não escolha sempre o mesmo índice em todas elas.
    """
    text_seed = "" if seed is None else str(seed)
    index = zlib.crc32(f"{key}:{text_seed}".encode()) % len(variants)
    return variants[index]


def italic_narration(text: str) -> str:
    """Cada parágrafo (separado por linha em branco) vira um bloco em itálico."""
    return "\n\n".join(f"<i>{part}</i>" for part in text.split("\n\n"))


# node -> (title, narration variants, objects shown inside the scene, buttons[(label, target)]).
# A target of COMBAT_ENTRY starts the first combat directly.
# Cada narração tem dois parágrafos separados por linha em branco.
SCENES: dict[str, tuple[str, tuple[str, ...], tuple[str, ...], tuple[tuple[str, str], ...]]] = {
    "cinzas": (
        "🔥 Cinzas na Estrada",
        (
            "Você abre os olhos sobre uma estrada coberta de cinzas, sem saber onde está nem como "
            "chegou até ali. Um céu sem cor pesa sobre pedras, árvores retorcidas e os restos de "
            "algo que um dia foi um caminho seguro. O ar tem gosto de ferro e fumaça, e cada "
            "respiração arranha a garganta.\n\n"
            "Você reconhece essas ruínas, como se elas já tivessem feito parte da sua vida. Ao "
            "olhar em volta, vê os contornos de uma torre desmoronada, de um muro baixo e de um "
            "portão partido. Mas o seu nome não vem à memória. Adiante, entre a névoa e o "
            "silêncio, marcas recentes cortam a fuligem.",
            "O primeiro sinal é o frio, depois o cheiro de madeira queimada. Ao abrir os olhos, "
            "você vê a estrada se estender entre cinzas e pedras partidas. Não sabe como veio "
            "parar aqui, e, a cada tentativa de lembrar o próprio nome, a memória escorrega como "
            "fuligem entre os dedos. Um zumbido distante parece vir de muito longe.\n\n"
            "Alguém passou por este caminho antes de você. As marcas na fuligem apontam para a "
            "frente, e a estrada não oferece outra direção. Ao seu redor, o vento levanta "
            "espirais de cinza que dançam sobre os destroços, como se a própria terra estivesse "
            "de luto.",
            "Não há vento, nem pássaros, nem vozes. Você desperta deitado sobre a estrada, com a "
            "fuligem fina grudada no rosto e nas mãos. As ruínas ao redor parecem familiares, como "
            "lembranças pela metade. Quem você era? Não sabe. Só sabe que precisa seguir. Ao se "
            "levantar, as pernas tremem, como se estivessem paradas por muito tempo.\n\n"
            "Sob a névoa, a estrada se perde entre as pedras. Alguém passou por aqui não faz muito "
            "tempo, e talvez ainda esteja por perto. O céu parece mais baixo a cada passo, e as "
            "sombras se alongam sem motivo aparente.",
        ),
        (),
        (
            ("🦶 Seguir", "rastros"),
            ("🔎 Examinar", "destrocos"),
            ("👂 Ouvir", "silencio"),
        ),
    ),
    "rastros": (
        "👣 Seguindo os Rastros",
        (
            "As pegadas atravessam a estrada, duas marcas estreitas entre as pedras. A fuligem "
            "ainda guarda o calor da passagem, como se quem as deixou tivesse acabado de virar a "
            "esquina. Pequenos fragmentos de osso e pelo ficam presos nas bordas das marcas.\n\n"
            "Você segue as marcas com a respiração presa. Cada passo levanta uma nuvem cinzenta, "
            "e o silêncio parece observar cada movimento seu. Sob a palma das mãos, o chão ainda "
            "está morno.",
            "Você se abaixa perto das pegadas. São recentes, mais fundas do que deveriam ser para "
            "um caminhante comum. Algo pesado passou por aqui, e não tinha pressa. Uma trilha de "
            "arranhões se estende sobre a pedra, como se algo tivesse arrastado as garras ao longo "
            "do caminho.\n\n"
            "Mesmo sem lembrar quem é, você entende que não deve se afastar do rastro. Seguir "
            "essas "
            "marcas pode levar a uma resposta, ou a algo que não quer ser encontrado.",
            "Os rastros somem e reaparecem entre as pedras, como uma trilha deixada de propósito. "
            "Você não sabe quem as deixou, mas sente que o caminho foi feito para ser visto. Em "
            "cada pedra marcada há um risco de carvão, como um sinal.\n\n"
            "Ao seguir em frente, o ar fica mais pesado, e a estrada parece prender a respiração. "
            "Lá longe, um farfalhar de asas corta o silêncio e some de novo na névoa.",
        ),
        (),
        ((_CONTINUE, COMBAT_ENTRY),),
    ),
    "destrocos": (
        "🔎 Entre os Destroços",
        (
            "Uma carroça tombada jaz parcialmente coberta pela cinza. A madeira está quebrada, e o "
            "ferro, retorcido. Um cheiro de óleo queimado ainda paira no ar. Entre as tábuas, algo "
            "pequeno e pesado está preso sob uma das peças.\n\n"
            "Pode ser útil. Pode ser de alguém que nunca voltará para buscá-lo. Antes de decidir, "
            "você observa o interior da carroça, onde ainda restam cordas soltas e um cobertor "
            "rasgado.",
            "Ninguém cuidou destes destroços desde o incêndio. Você vasculha a madeira com "
            "cuidado, e um tilintar abafado responde ao seu toque. Uma bolsa de couro está presa "
            "sob uma tábua, ainda fechada, como se esperasse por você. Os dedos ficam sujos de "
            "carvão ao tocá-la.\n\n"
            "Ao puxá-la, a cinza cai em nuvem sobre o seu rosto. Você tosse, mas segura firme, "
            "decidido a não deixar a bolsa para trás.",
            "A carroça tombou com pressa, e quem a conduzia não teve tempo de levar o que trazia. "
            "Você afasta a cinza e encontra uma bolsa escondida sob a madeira partida. Há "
            "marcas de "
            "dedos no couro, como se alguém a tivesse apertado com medo.\n\n"
            "Talvez seja a última coisa que alguém quis manter a salvo. Ao guardá-la, você sente o "
            "peso de uma decisão que não lembra ter tomado.",
        ),
        (PURSE_LINE, RESIDUE_LINE),
        (("🔎 Examinar", "queimada"), (_CONTINUE, COMBAT_ENTRY)),
    ),
    "silencio": (
        "👂 O Silêncio",
        (
            "O vento some de repente, e a estrada fica imóvel entre as pedras e os destroços. Não "
            "há passos, vozes nem madeira rangendo ao longe. Até a cinza parece ter parado de cair "
            "no ar.\n\n"
            "Então, um ruído baixo surge em algum ponto adiante, abafado pela fuligem e difícil de "
            "localizar. Você prende a respiração e escuta, tentando separar o som do próprio "
            "coração, que bate forte no peito.",
            "Por um instante, nem a cinza se move. Parece que o próprio mundo parou para ouvir "
            "você. Depois, um som arrastado, quase um suspiro, atravessa a névoa vindo de algum "
            "lugar à frente. As pedras ecoam o som como se fossem feitas de madeira oca.\n\n"
            "Você não sabe se é perigo ou apenas o vento voltando. Mas algo na sua postura, "
            "tensa e "
            "alerta, diz que é melhor não ficar parado por muito tempo.",
            "O silêncio é tão completo que você ouve o próprio coração. Não há aves, não há vento. "
            "Então um ruído grave nasce entre as pedras, longe o bastante para você duvidar do que "
            "ouviu, perto o bastante para não ser imaginação. O ar fica mais frio de repente.\n\n"
            "Você recua meio passo, sem tirar os olhos da névoa. Cada músculo do corpo parece "
            "saber "
            "o que fazer antes de você decidir.",
        ),
        (),
        (("🐾 Seguir", "pedras"), (_CONTINUE, COMBAT_ENTRY)),
    ),
    "queimada": (
        "🔎 A Estrada Queimada",
        (
            "Os destroços revelam apenas madeira quebrada, ferro retorcido e cinza acumulada. Não "
            "há nada mais escondido entre as peças queimadas. Uma roda de carroça, presa sob um "
            "tronco, range de leve quando o vento passa.\n\n"
            "A estrada segue adiante entre as ruínas, silenciosa como antes. Você olha para trás "
            "uma última vez antes de seguir em frente.",
            "Você revira o que restou de um carro e de uma cerca. Só carvão, cinza e ferro torto. "
            "Quem passou por aqui levou tudo o que tinha algum valor. Entre os escombros, um "
            "fio de "
            "lã tingido de vermelho escuro se prende a um prego.\n\n"
            "A estrada continua à frente, e você percebe que não há mais nada para encontrar aqui. "
            "A marca de uma vida que existiu neste lugar fica registrada apenas nos seus restos.",
            "Você vasculha cada peça queimada, mas só encontra carvão frio e metal retorcido. Nada "
            "mais se esconde entre as ruínas. Em um canto, a cinza forma um desenho quase humano, "
            "desfeito pelo vento assim que você o nota.\n\n"
            "A estrada se estende adiante, indiferente ao que ficou para trás. Você sente que cada "
            "passo a partir daqui é uma escolha só sua.",
        ),
        (),
        ((_CONTINUE, COMBAT_ENTRY),),
    ),
    "pedras": (
        "🐾 Entre as Pedras",
        (
            "O som vem de mais perto. A fuligem se move entre as pedras quando um ruído baixo "
            "rompe o silêncio da estrada. Um cheiro forte de fumaça úmida sobe no ar, misturado à "
            "poeira.\n\n"
            "Não há nada à vista, mas o som está próximo o bastante para deixar claro que algo "
            "espreita entre as sombras. Você sente o coração acelerar, e a mão procura algo "
            "para se "
            "defender.",
            "Você dá mais um passo e as pedras parecem se fechar ao seu redor. Uma sombra se move "
            "num relance, e então o silêncio volta. O chão de cinza mostra marcas recentes de "
            "patas "
            "e garras, cada uma mais perto da outra.\n\n"
            "Algo está escondido ali, observando cada um dos seus gestos. Você sabe que não pode "
            "fugir sem antes entender com o que está lidando.",
            "As pedras formam um corredor estreito, e o ar fica pesado de fuligem. Você sente a "
            "presença antes de vê-la: um olhar fixo e atento, que não piscou desde que você "
            "chegou. Uma pedra solta rola pelo caminho, e o eco se perde na névoa.\n\n"
            "Ainda não há ataque, mas já não há como voltar. Você firma os pés na pedra e encara a "
            "escuridão entre as rochas.",
        ),
        (),
        ((_CONTINUE, COMBAT_ENTRY),),
    ),
}
SCENE_IDS = frozenset(SCENES)


def _column(buttons: list[tuple[str, str]]) -> InlineKeyboardMarkup:
    """Always one button per row."""
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text=t, callback_data=c)] for t, c in buttons]
    )


def render_scene(node_id: str, *, show_objects: bool = False, seed: object = None) -> Screen:
    """Objects are shown only when they were really credited by this very visit.

    ``seed`` (por exemplo, o ID de quem joga) escolhe uma das variantes de narração.
    """
    title, narrations, objects, buttons = SCENES[node_id]
    narration = pick_variant(narrations, f"scene:{node_id}", seed)
    parts = [f"<b>{title}</b>", italic_narration(narration)]
    if objects and show_objects:
        parts.append("\n".join(("🎁 <b>Recompensas:</b>", "", *objects)))
    keyboard = _column(
        [
            (label, target if target == COMBAT_ENTRY else f"{SCENE_PREFIX}{target}")
            for label, target in buttons
        ]
    )
    # Bloco UI 1 §8 item 10: "Cinzas na Estrada" usa a arte da Estrada; cada outra cena tem a
    # sua própria chave contextual (nunca uma imagem genérica única para todas).
    image = ROAD_IMAGE_KEY if node_id == "cinzas" else f"{SCENE_IMAGE_PREFIX}{node_id}"
    return Screen("\n\n".join(parts), image, keyboard, "HTML")


def scene_id_from_callback(data: str) -> str | None:
    node = data.removeprefix(SCENE_PREFIX) if data.startswith(SCENE_PREFIX) else None
    return node if node in SCENE_IDS else None


def hp_bar9(current: Decimal, maximum: Decimal, color: str = "🟩") -> str:
    filled = min(BAR_SEGMENTS, max(0, int(current * BAR_SEGMENTS / maximum))) if maximum else 0
    return color * filled + "⬜" * (BAR_SEGMENTS - filled)


def class_emoji(character_class: str | None) -> str:
    from asterion.bot.world_ui import CLASS_EMOJI

    return CLASS_EMOJI.get(character_class or "", "👤")


def _hud(emoji: str, name: str, hp: Decimal, maximum: Decimal) -> list[str]:
    from asterion.bot.combat_ui import number

    return [
        f"{emoji} <b>{escape(name)}</b>",
        f"❤️ <code>{number(hp)}/{number(maximum)}</code>",
        hp_bar9(hp, maximum),
        "",
    ]


def turn_line(turn: int, seconds_left: float | None = None) -> str:
    """Global turn line: ``🌐 Turno N``. The 10 s turn rule is enforced by the engine's
    deadline and resolved by the silent watch in ``combat_timer``; no countdown is shown.
    """
    return f"🌐 <b>Turno {turn}</b>"


prologue_turn_line = turn_line


def _art_name(name: str) -> str:
    return re.sub(r"^[^\w]+", "", name).strip()


@lru_cache(maxsize=1)
def _art_emoji_by_name() -> dict[str, str]:
    """Emoji próprio de cada Arte ativa pelo nome, para telas que só guardam o nome."""
    from asterion.bot.character_progression_ui import ART_EMOJI
    from asterion.domain.arts import ACTIVE_ART_DEFINITIONS
    from asterion.domain.class_trials import class_player_actions

    return {
        _art_name(
            class_player_actions(art.character_class, (art_id,), art.path_id)[art_id].name
        ): ART_EMOJI[art_id]
        for art_id, art in ACTIVE_ART_DEFINITIONS.items()
        if art_id in ART_EMOJI
    }


def art_label(name: str, action_id: str = "", action=None) -> str:
    """Art button/history label: the Art's own emoji and name (Bloco UI 1 §7).

    The emoji comes from the Art's canonical name when it carries one, or from the
    first class Art of the same id; then from the Art itself or its name (``ART_EMOJI``);
    otherwise the generic ✨ of the Bloco UI 1 mold.
    """
    clean = _art_name(name)
    lead = name.strip()[: len(name.strip()) - len(clean)].strip() if clean else ""
    if lead and lead != "🎴":
        return f"{lead} {clean}"
    from asterion.domain.arts import FIRST_CLASS_ART_IDS
    from asterion.domain.prologue import FIRST_ARTS

    for character_class, art_id in FIRST_CLASS_ART_IDS.items():
        first_name = FIRST_ARTS[character_class][0]
        if action_id == art_id or _art_name(first_name) == clean:
            return f"{first_name.split(' ', 1)[0]} {clean}"
    if action is not None:
        # v2.12: mesmo emoji da tela de Artes (por tipo da Arte), não mais o ✨ genérico.
        from asterion.bot.character_progression_ui import _art_emoji

        try:
            return f"{_art_emoji(action)} {clean}"
        except AttributeError:
            pass
    return f"{_art_emoji_by_name().get(clean, '✨')} {clean}"


def _damage(value) -> str:
    """Damage is the one value highlighted in the history (Bloco UI 1 §7)."""
    from asterion.bot.combat_ui import number

    return f"<b>{number(value)} de dano</b>"


def _history_lines(combat, player, enemy, enemy_emoji: str) -> list[str]:
    """Plain-text history of the last round, without the character's name."""
    visible = [event for event in combat.events if not event.internal]
    if not visible:
        return []
    last_round = max(event.round for event in visible)
    foe = f"o {escape(enemy.name)}"
    lines: list[str] = []
    for event in visible:
        if event.round != last_round:
            continue
        if event.actor == "player":
            if event.action == "hold":
                lines.append("⏱️ O turno terminou sem ação.")
                continue
            if event.action == "defend":
                lines.append("🛡️ Defender foi usado.")
                continue
            action = combat.player_actions.get(event.action)
            if event.dodged:
                lines.append(f"💨 {foe[0].upper()}{foe[1:]} esquiva do ataque.")
            elif event.action == "attack" or action is None:
                lines.append(f"⚔️ O golpe atinge {foe} e causa {_damage(event.damage)}.")
            else:
                lines.append(
                    f"{escape(art_label(action.name, event.action, action))} atinge {foe} "
                    f"e causa {_damage(event.damage)}."
                )
        else:
            if event.dodged:
                lines.append(f"💨 O ataque d{foe} é evitado.")
            else:
                lines.append(
                    f"{enemy_emoji} O {escape(enemy.name)} ataca e causa {_damage(event.damage)}."
                )
    return lines


# Narração persistente (fica durante todo o combate) e primeira linha do Histórico de
# cada criatura do primeiro combate. Três variantes cada; a escolhida fica a mesma
# durante todo o combate (semente = ID da atividade).
PERSISTENT_NARRATION: dict[str, tuple[str, ...]] = {
    "dog_cinereo": (
        "🐺 Um cão de pelo cinza surge entre a fuligem, corpo baixo e olhos atentos. O focinho "
        "se move devagar, farejando o ar carregado de cinza.",
        "🐺 O cão de pelo cinza se ergue entre as pedras, o focinho quase colado ao chão. Ele "
        "observa você como quem já decidiu quem será a presa, e os músculos do dorso se contraem "
        "devagar.",
        "🐺 Um cão magro e cinzento sai da névoa sem fazer barulho. Os olhos brilham na fuligem, e "
        "cada músculo do corpo está pronto para o salto. Uma respiração curta e ofegante denuncia "
        "que ele está faminto.",
    ),
    "corvo_fuligem": (
        "🐦 O Corvo de Fuligem pousa entre as pedras, com as penas cobertas de fuligem. Os olhos "
        "acompanham cada movimento, e ele inclina a cabeça de um lado para o outro, medindo você.",
        "🐦 Um corvo enorme pousa sobre uma pedra próxima, as penas sujas de cinza. Ele inclina a "
        "cabeça e acompanha cada um dos seus movimentos, sem piscar. Quando abre as asas, o ar se "
        "enche de fuligem.",
        "🐦 Das sombras de um destroço, um corvo se ergue com um grasnado seco. As penas espalham "
        "fuligem no ar, e os olhos não deixam você escapar. Ele dá um passo para a frente, como "
        "quem anuncia o início da luta.",
    ),
}
OPENING_HISTORY: dict[str, tuple[str, ...]] = {
    "dog_cinereo": (
        "🐺 <i>O animal avança alguns passos, testa a distância e baixa o corpo, pronto "
        "para atacar.</i>",
        "🐺 <i>O cão rosna baixo, dá a volta em você sem pressa e se posiciona para o primeiro "
        "bote.</i>",
        "🐺 <i>O cão recua meio passo, como se medisse a sua coragem, e então se lança com as "
        "patas firmes.</i>",
    ),
    "corvo_fuligem": (
        "🐦 <i>O Corvo de Fuligem abre as asas por um instante, deslocando a fuligem ao redor "
        "antes de se preparar para avançar.</i>",
        "🐦 <i>O Corvo de Fuligem bate as asas e levanta uma nuvem cinza antes de mergulhar "
        "em sua direção.</i>",
        "🐦 <i>O Corvo de Fuligem solta um grasnado curto e se ajeita sobre a pedra, pronto para "
        "o primeiro golpe.</i>",
    ),
}
HISTORY_HEADING = "📜 <b>Histórico</b>"


def _prologue_card(
    emoji: str, name: str, hp: Decimal, maximum: Decimal, color: str = "🟩",
    barrier: Decimal | int = 0,
) -> list[str]:
    from asterion.bot.combat_ui import number, with_barrier

    return [
        f"<b>{emoji} {escape(name)}</b>",
        f"❤️ <code>{number(hp)}/{number(maximum)}</code>",
        with_barrier(hp_bar9(hp, maximum, color), barrier, maximum),
    ]


def prologue_turn_text(turn: int, seconds_left: float | None = None) -> str:
    """``🌐 Turno 1`` numa única linha monoespaçada (sem contador visível)."""
    return f"🌐 <code>Turno {turn}</code>"


def render_prologue_combat(view, keyboard: InlineKeyboardMarkup | None) -> Screen:
    """Molde 1x1: Estado A (limpo) e Estado B (efeitos + Histórico com Turno)."""
    from asterion.bot import combat_duel_hud as duel

    combat = view.combat
    enemy = combat.fighters["enemy"]
    creature = prologue_enemy_for_name(enemy.name)
    resolved = duel.has_resolved_action(combat)
    player = combat.fighters["player"]
    narration = pick_variant(
        PERSISTENT_NARRATION[creature.creature_id], "combat", view.activity_id
    )
    lines = [
        f"<i>{escape(narration)}</i>",
        "",
        *duel.fighter_card(combat, "enemy", "player", icon=creature.emoji, with_effects=resolved),
        "",
        *duel.fighter_card(
            combat,
            "player",
            "player",
            icon=class_emoji(player.character_class),
            with_effects=resolved,
        ),
    ]
    if resolved:
        lines.extend(
            [
                "",
                f"{HISTORY_HEADING} · 🌐 <code>Turno {max(1, player.opportunity)}</code>",
                "",
                *duel.history_lines(combat, "player"),
            ]
        )
    return Screen("\n".join(lines), "prologue", keyboard, "HTML")


def render_standard_hud(
    title: str,
    enemy_emoji: str,
    enemy,
    player,
    turn: int,
    seconds_left: float | None,
    history: list[str],
    opening_line: str,
    keyboard: InlineKeyboardMarkup | None,
    image_key: str = "prologue",
) -> Screen:
    """The shared combat HUD: title, turn+timer, both cards, then the history.

    Uma linha em branco separa o cabeçalho do Histórico do primeiro evento.
    """
    lines = [f"<b>{title}</b>", ""]
    lines += _hud(enemy_emoji, enemy.name, enemy.hp, enemy.stats.hp)
    lines += _hud(class_emoji(player.character_class), player.name, player.hp, player.stats.hp)
    lines.extend([f"📜 <b>Histórico</b> · 🌐 <code>Turno {turn}</code>", ""])
    lines.extend(history or [opening_line])
    return Screen(chr(10).join(lines), image_key, keyboard, "HTML")


VICTORY_NARRATIONS = (
    "Você desfere o último golpe e a criatura cai. Por alguns instantes, apenas o vento volta "
    "a ocupar a estrada. Suas mãos tremem, e o corpo pesa como se tivesse carregado as cinzas "
    "do caminho inteiro.\n\n"
    "O confronto chega ao fim. À sua frente, a estrada permanece aberta, coberta de cinzas e "
    "silêncio. Ao longe, o céu escurece sobre as terras que se estendem adiante.",
    "A criatura tomba entre as pedras, e o silêncio que se segue pesa mais do que a própria "
    "luta. Seu coração ainda bate forte, e o gosto de ferro na boca não some. Você demora a "
    "perceber que sobreviveu.\n\n"
    "Quando o fôlego volta, a estrada segue adiante, livre de qualquer sombra por enquanto. "
    "Você limpa as mãos na cinza e segue em frente.",
    "Com o último golpe, a fera cede e some na fuligem. Você se mantém de pé, ofegante, enquanto "
    "as cinzas voltam a cair devagar. Em cada respiração, o ar parece um pouco mais leve.\n\n"
    "Por ora, o caminho é seu. Ainda não se sabe o que virá depois, mas a estrada não parece mais "
    "tão vazia.",
)
DEFEAT_NARRATIONS = (
    "As forças se esgotam, e a estrada desaparece por alguns instantes atrás da fuligem. Os "
    "joelhos cedem, e o mundo se afunda em um silêncio pesado.\n\n"
    "Quando a visão retorna, uma pequena chama permanece acesa entre as ruínas, iluminando o "
    "caminho adiante. Você se arrasta em direção a ela, sem saber se ela é real.",
    "Seu corpo cede antes que você perceba. O mundo escurece em cinza, e por um tempo não há "
    "nada além de silêncio. Você sente gosto de sangue e poeira na boca.\n\n"
    "Quando volta a enxergar, uma chama fraca tremula entre os destroços, como se esperasse por "
    "você. Cada músculo dói, mas há calor naquela luz.",
    "O golpe final lança você contra as pedras, e a estrada some num borrão cinzento. O ar sai "
    "dos pulmões de uma vez, e a cabeça gira.\n\n"
    "Ao despertar, ainda ofegante, você vê uma chama baixa queimando entre as ruínas. Ela não "
    "promete nada, mas indica o caminho. Você entende que ainda pode seguir.",
)


def render_prologue_outcome(view) -> Screen:
    """Resultado do primeiro combate, sem o nome do personagem na narrativa."""
    if view.combat.result == "victory":
        narration = pick_variant(VICTORY_NARRATIONS, "victory", view.activity_id)
        text = (
            "🏆 <b>Caminho Aberto</b>\n\n"
            + italic_narration(narration)
            + "\n\n"
            + "\n".join(("🎁 <b>Recompensas:</b>", "", *VICTORY_REWARD_LINES))
        )
        return Screen(
            text, OUTCOME_VICTORY_IMAGE, _column([("🔥 Continuar", FLAME_CALLBACK)]), "HTML"
        )
    narration = pick_variant(DEFEAT_NARRATIONS, "defeat", view.activity_id)
    text = "🩸 <b>Caminho Interrompido</b>\n\n" + italic_narration(narration)
    return Screen(text, OUTCOME_DEFEAT_IMAGE, _column([("🔥 Seguir", FLAME_CALLBACK)]), "HTML")


BRAZIER_NARRATIONS = (
    "Um braseiro de ferro, quase apagado, guarda brasas vivas à beira da estrada. A cinza ao "
    "redor ainda está morna, como se alguém tivesse acabado de sair.\n\nJunto dele, o mundo parece "
    "menos hostil por um instante.",
)


def render_brazier(
    name: str,
    hp: Decimal,
    max_hp: Decimal,
    *,
    character_class: str | None = None,
    guild_tag: str | None = None,
) -> Screen:
    """First brazier. Shows the HP the character arrives with; resting is what refills it.

    O bloco de status é o mesmo dos outros Braseiros (autor, 2026-12-24).
    """
    from asterion.bot.refuge_ui import brazier_status

    narration = pick_variant(BRAZIER_NARRATIONS, "brazier", name)
    lines = [
        "🔥 <b>Braseiro da Estrada</b>",
        "",
        f"<i>{narration}</i>",
        "",
        brazier_status(
            name, hp, max_hp, emoji=class_emoji(character_class), guild_tag=guild_tag
        ),
    ]
    return Screen(
        "\n".join(lines),
        BRAZIER_IMAGE,
        _column([("🔥 Descansar", "world:rest")]),
        "HTML",
    )


ENDING_NARRATIONS = (
    "As chamas diminuem lentamente, e você ergue os olhos para o horizonte. Diante de você se "
    "estendem as Terras do Ocaso: campos de cinza, ruínas silenciosas e um céu sem cor que parece "
    "engolir a luz.\n\n"
    "O primeiro trecho da jornada ficou para trás. Ainda não sabe quem era, mas o caminho adiante "
    "permanece aberto, levando para além da estrada recém-atravessada.",
    "Você se afasta do braseiro e olha para trás. Ao longe, a névoa cobre os vales, e as Terras "
    "do Ocaso se mostram em toda a sua imensidão: montes escuros, árvores queimadas e estradas "
    "que se perdem no cinza.\n\n"
    "O primeiro trecho ficou para trás, e a estrada segue, cada vez mais longe de onde você "
    "acordou.",
    "Quando a névoa finalmente se abre, você vê as Terras do Ocaso pela primeira vez. Há ruínas, "
    "campos de cinza e torres distantes que parecem antigas demais para pertencer ao presente.\n\n"
    "O primeiro trecho da jornada está completo. Ainda não se lembra de quem era, mas agora tem "
    "um mundo inteiro para descobrir.",
)


def render_prologue_ending(seed: object = None) -> Screen:
    """Fim do Prólogo, sem o nome do personagem na narrativa (Prólogo §11).

    ``seed`` (por exemplo, o ID de quem joga) escolhe uma das variantes de narração.
    """
    narration = pick_variant(ENDING_NARRATIONS, "ending", seed)
    text = "🌘 <b>Terras do Ocaso</b>\n\n" + italic_narration(narration)
    return Screen(text, ENDING_IMAGE, _column([("🛤️ Continuar", ENDING_CALLBACK)]), "HTML")
