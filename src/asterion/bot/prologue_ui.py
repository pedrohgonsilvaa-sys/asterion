"""Telegram screens of the Prologue: road scenes, first combat, outcome and ending.

Every player-facing name comes from the persisted character; nothing here may
carry a fixed protagonist name.

Narração: cada etapa tem 3 variantes de texto. A variante é escolhida de forma
estável (mesma semente -> mesmo texto), para que a mesma tela não mude a cada toque.
"""

import re
import zlib
from decimal import Decimal
from html import escape

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.bot.creation_ui import Screen
from asterion.domain.prologue import prologue_enemy_for_name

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
ENDING_IMAGE = "prologue.refugio"
NARRATIVE_VARIANTS = 3
_CONTINUE = "🛤️ Avançar"
PURSE_LINE = "🪙 <code>18 Coroas</code>"
RESIDUE_LINE = "💧 <code>1 Resíduo do Ocaso</code>"
VICTORY_REWARD_LINES = ("✨ <code>320 XP</code>", "🪙 <code>3 Coroas</code>")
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
            "algo que um dia foi um caminho seguro.\n\n"
            "Você reconhece essas ruínas, como se elas já tivessem feito parte da sua vida. Mas o "
            "seu nome não vem à memória. Adiante, entre a névoa e o silêncio, marcas recentes "
            "cortam a fuligem.",
            "O primeiro sinal é o frio, depois o cheiro de madeira queimada. Ao abrir os olhos, "
            "você vê a estrada se estender entre cinzas e pedras partidas. Não sabe como veio "
            "parar aqui, e, a cada tentativa de lembrar o próprio nome, a memória escorrega como "
            "fuligem entre os dedos.\n\n"
            "Alguém passou por este caminho antes de você. As marcas na fuligem apontam para a "
            "frente, e a estrada não oferece outra direção.",
            "Não há vento, nem pássaros, nem vozes. Você desperta deitado sobre a estrada, com a "
            "fuligem fina grudada no rosto. As ruínas ao redor parecem familiares, como lembranças "
            "pela metade. Quem você era? Não sabe. Só sabe que precisa seguir.\n\n"
            "Sob a névoa, a estrada se perde entre as pedras. Alguém passou por aqui não faz "
            "muito tempo, e talvez ainda esteja por perto.",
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
            "esquina.\n\n"
            "Você segue as marcas com a respiração presa. Cada passo levanta uma nuvem cinzenta, "
            "e o silêncio parece observar.",
            "Você se abaixa perto das pegadas. São recentes, mais fundas do que deveriam ser para "
            "um caminhante comum. Algo pesado passou por aqui, e não tinha pressa.\n\n"
            "Mesmo sem lembrar quem é, você entende que não deve se afastar do rastro.",
            "Os rastros somem e reaparecem entre as pedras, como uma trilha deixada de propósito. "
            "Você não sabe quem as deixou, mas sente que o caminho foi feito para ser visto.\n\n"
            "Ao seguir em frente, o ar fica mais pesado, e a estrada parece prender a respiração.",
        ),
        (),
        ((_CONTINUE, COMBAT_ENTRY),),
    ),
    "destrocos": (
        "🔎 Entre os Destroços",
        (
            "Uma carroça tombada jaz parcialmente coberta pela cinza. A madeira está quebrada e o "
            "ferro, retorcido. Entre as tábuas, algo pequeno e pesado ainda está preso sob uma das "
            "peças.\n\n"
            "Pode ser útil. Pode ser de alguém que nunca voltará para buscá-lo.",
            "Ninguém cuidou destes destroços desde o incêndio. Você vasculha a madeira com "
            "cuidado, e um tilintar abafado responde ao seu toque. Uma bolsa de couro está presa "
            "sob uma "
            "tábua, ainda fechada, como se esperasse por você.",
            "A carroça tombou com pressa, e quem a conduzia não teve tempo de levar o que trazia. "
            "Você afasta a cinza e encontra uma bolsa escondida sob a madeira partida.\n\n"
            "Talvez seja a última coisa que alguém quis manter a salvo.",
        ),
        (PURSE_LINE, RESIDUE_LINE),
        (("🔎 Examinar", "queimada"), (_CONTINUE, COMBAT_ENTRY)),
    ),
    "silencio": (
        "👂 O Silêncio",
        (
            "O vento some de repente, e a estrada fica imóvel entre as pedras e os destroços. Não "
            "há passos, vozes nem madeira rangendo ao longe.\n\n"
            "Então, um ruído baixo surge em algum ponto adiante, abafado pela fuligem e difícil de "
            "localizar. Você prende a respiração e escuta.",
            "Por um instante, nem a cinza se move. Parece que o próprio mundo parou para ouvir "
            "você. Depois, um som arrastado, quase um suspiro, atravessa a névoa vindo de algum "
            "lugar à frente.\n\n"
            "Você não sabe se é perigo ou apenas o vento voltando.",
            "O silêncio é tão completo que você ouve o próprio coração. Não há aves, não há vento. "
            "Então um ruído grave nasce entre as pedras, longe o bastante para você duvidar do que "
            "ouviu, perto o bastante para não ser imaginação.",
        ),
        (),
        (("🐾 Seguir", "pedras"), (_CONTINUE, COMBAT_ENTRY)),
    ),
    "queimada": (
        "🔎 A Estrada Queimada",
        (
            "Os destroços revelam apenas madeira quebrada, ferro retorcido e cinza acumulada. Não "
            "há nada mais escondido entre as peças queimadas.\n\n"
            "A estrada segue adiante entre as ruínas, silenciosa como antes.",
            "Você revira o que restou de um carro e de uma cerca. Só carvão, cinza e ferro torto. "
            "Quem passou por aqui levou tudo o que tinha algum valor.\n\n"
            "A estrada continua à frente, e você percebe que não há mais nada para encontrar aqui.",
            "Você vasculha cada peça queimada, mas só encontra carvão frio e metal retorcido. "
            "Nada mais se esconde entre as ruínas.\n\n"
            "A estrada se estende adiante, indiferente ao que ficou para trás.",
        ),
        (),
        ((_CONTINUE, COMBAT_ENTRY),),
    ),
    "pedras": (
        "🐾 Entre as Pedras",
        (
            "O som vem de mais perto. A fuligem se move entre as pedras quando um ruído baixo "
            "rompe o silêncio da estrada.\n\n"
            "Não há nada à vista, mas o som está próximo o bastante para deixar claro que algo "
            "espreita entre as sombras.",
            "Você dá mais um passo e as pedras parecem se fechar ao seu redor. Uma sombra se move "
            "num relance, e então o silêncio volta.\n\n"
            "Algo está escondido ali, observando cada um dos seus gestos.",
            "As pedras formam um corredor estreito, e o ar fica pesado de fuligem. Você sente a "
            "presença antes de vê-la: um olhar fixo e atento, que não piscou desde que você "
            "chegou.\n\n"
            "Ainda não há ataque, mas já não há como voltar.",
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
        parts.append("\n".join(("🎁 <b>Recompensas:</b>", *objects)))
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


def art_label(name: str, action_id: str = "") -> str:
    """Art button/history label: the Art's own emoji and name (Bloco UI 1 §7).

    The emoji comes from the Art's canonical name when it carries one, or from the
    first class Art of the same id; otherwise the generic ✨ of the Bloco UI 1 mold.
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
    return f"✨ {clean}"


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
                    f"{escape(art_label(action.name, event.action))} atinge {foe} "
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
        "🐺 Um cão de pelo cinza surge entre a fuligem, corpo baixo e olhos atentos.",
        "🐺 O cão de pelo cinza se ergue entre as pedras, o focinho quase colado ao chão. Ele "
        "observa você como quem já decidiu quem será a presa.",
        "🐺 Um cão magro e cinzento sai da névoa sem fazer barulho. Os olhos brilham na "
        "fuligem, e cada músculo do corpo está pronto para o salto.",
    ),
    "corvo_fuligem": (
        "🐦 O Corvo de Fuligem pousa entre as pedras, com as penas cobertas de fuligem. Os "
        "olhos acompanham cada movimento.",
        "🐦 Um corvo enorme pousa sobre uma pedra próxima, as penas sujas de cinza. Ele inclina "
        "a cabeça e acompanha cada um dos seus movimentos.",
        "🐦 Das sombras de um destroço, um corvo se ergue com um grasnado seco. Suas penas "
        "espalham fuligem no ar, e os olhos não deixam você escapar.",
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
HISTORY_HEADING = "<b>📜 Histórico</b>"


def _prologue_card(
    emoji: str, name: str, hp: Decimal, maximum: Decimal, color: str = "🟩"
) -> list[str]:
    from asterion.bot.combat_ui import number

    return [
        f"<b>{emoji} {escape(name)}</b>",
        f"❤️ <code>{number(hp)}/{number(maximum)}</code>",
        hp_bar9(hp, maximum, color),
    ]


def prologue_turn_text(turn: int, seconds_left: float | None = None) -> str:
    """``🌐 Turno 1`` numa única linha monoespaçada (sem contador visível)."""
    return f"<code>🌐 Turno {turn}</code>"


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
    lines.extend([f"<b>📜 Histórico</b> · 🌐 <code>Turno {turn}</code>", ""])
    lines.extend(history or [opening_line])
    return Screen(chr(10).join(lines), image_key, keyboard, "HTML")


VICTORY_NARRATIONS = (
    "Você desfere o último golpe e a criatura cai. Por alguns instantes, apenas o vento volta "
    "a ocupar a estrada.\n\n"
    "O confronto chega ao fim. À sua frente, a estrada permanece aberta, coberta de cinzas e "
    "silêncio.",
    "A criatura tomba entre as pedras, e o silêncio que se segue pesa mais do que a própria "
    "luta. Seu coração ainda bate forte.\n\n"
    "Quando o fôlego volta, a estrada segue adiante, livre de qualquer sombra por enquanto.",
    "Com o último golpe, a fera cede e some na fuligem. Você se mantém de pé, ofegante, enquanto "
    "as cinzas voltam a cair devagar.\n\n"
    "Por ora, o caminho é seu.",
)
DEFEAT_NARRATIONS = (
    "As forças se esgotam, e a estrada desaparece por alguns instantes atrás da fuligem.\n\n"
    "Quando a visão retorna, uma pequena chama permanece acesa entre as ruínas, iluminando o "
    "caminho adiante.",
    "Seu corpo cede antes que você perceba. O mundo escurece em cinza, e por um tempo não há "
    "nada além de silêncio.\n\n"
    "Quando volta a enxergar, uma chama fraca tremula entre os destroços, como se esperasse por "
    "você.",
    "O golpe final lança você contra as pedras, e a estrada some num borrão cinzento.\n\n"
    "Ao despertar, ainda ofegante, você vê uma chama baixa queimando entre as ruínas. Ela não "
    "promete nada, mas indica o caminho.",
)


def render_prologue_outcome(view) -> Screen:
    """Resultado do primeiro combate, sem o nome do personagem na narrativa."""
    if view.combat.result == "victory":
        narration = pick_variant(VICTORY_NARRATIONS, "victory", view.activity_id)
        text = (
            "<b>🏆 Caminho Aberto</b>\n\n"
            + italic_narration(narration)
            + "\n\n"
            + "\n".join(("🎁 <b>Recompensas:</b>", *VICTORY_REWARD_LINES))
        )
        return Screen(
            text, OUTCOME_VICTORY_IMAGE, _column([("🔥 Continuar", FLAME_CALLBACK)]), "HTML"
        )
    narration = pick_variant(DEFEAT_NARRATIONS, "defeat", view.activity_id)
    text = "<b>🩸 O Caminho Interrompido</b>\n\n" + italic_narration(narration)
    return Screen(
        text, OUTCOME_DEFEAT_IMAGE, _column([("🔥 Seguir até a chama", FLAME_CALLBACK)]), "HTML"
    )


BRAZIER_NARRATIONS = (
    "O fogo permanece aceso entre as pedras. O calor atravessa o corpo, enquanto a estrada "
    "permanece à frente, pronta para ser seguida.",
    "Você se aproxima das chamas e sente o frio da cinza se afastar do corpo. O braseiro crepita "
    "baixo, como se estivesse ali à sua espera, e a estrada aguarda o próximo passo.",
    "Um braseiro de ferro, quase apagado, ainda guarda brasas vivas. Você se senta ao lado dele, "
    "e por um instante o mundo parece menos hostil.",
)


def render_brazier(name: str, hp: Decimal, max_hp: Decimal) -> Screen:
    """First brazier. Shows the HP the character arrives with; resting is what refills it.

    ``name`` só escolhe a variante de narração (o nome nunca aparece no texto).
    """
    from asterion.bot.combat_ui import number

    narration = pick_variant(BRAZIER_NARRATIONS, "brazier", name)
    lines = [
        "<b>🔥 Braseiro da Estrada</b>",
        "",
        f"<i>{narration}</i>",
        "",
        f"❤️ <code>{number(hp)}/{number(max_hp)}</code>",
        hp_bar9(hp, max_hp),
    ]
    return Screen(
        "\n".join(lines).rstrip(),
        BRAZIER_IMAGE,
        _column([("🔥 Descansar", "world:rest")]),
        "HTML",
    )


ENDING_NARRATIONS = (
    "As chamas diminuem lentamente enquanto a estrada continua entre ruínas e campos de cinza. "
    "O primeiro trecho da jornada ficou para trás, mas o caminho adiante permanece aberto, "
    "levando para além da estrada recém-atravessada.",
    "As chamas do braseiro diminuem enquanto você se afasta. Ao longe, as luzes de um refúgio de "
    "pedra e madeira surgem entre a cinza. O primeiro trecho ficou para trás, e a estrada segue, "
    "cada vez mais longe de onde você acordou.",
    "Você chega a um refúgio erguido contra o vento de cinzas. Lá dentro, o fogo é baixo, mas "
    "acolhedor. O primeiro trecho da jornada está completo.\n\n"
    "Ainda não se lembra de quem era, mas agora tem um lugar para voltar.",
)


def render_prologue_ending(seed: object = None) -> Screen:
    """Fim do Prólogo, sem o nome do personagem na narrativa (Prólogo §11).

    ``seed`` (por exemplo, o ID de quem joga) escolhe uma das variantes de narração.
    """
    narration = pick_variant(ENDING_NARRATIONS, "ending", seed)
    text = "<b>🏠 O Refúgio do Ocaso</b>\n\n" + italic_narration(narration)
    return Screen(text, ENDING_IMAGE, _column([("🛤️ Continuar", ENDING_CALLBACK)]), "HTML")
