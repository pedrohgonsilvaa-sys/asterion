"""Telas do encontro entre jogadores no Desbravar: busca, luta, vitória e derrota."""

from __future__ import annotations

from dataclasses import replace
from html import escape

from asterion.application.belt import CONSUMABLE_ACTION, FLASK_ACTION
from asterion.application.pvpve import SEARCH_STEPS
from asterion.application.road import BRAZIER_DETAILS, RoadView
from asterion.bot import combat_duel_hud as duel
from asterion.bot.asset_catalog import location_key
from asterion.bot.combat_ui import (
    HISTORY_HEADING,
    PvpCombatCallback,
    art_label,
    class_emoji,
)
from asterion.bot.creation_handlers import _caption_too_long
from asterion.bot.creation_ui import Screen
from asterion.bot.pvp_flask_ui import flask_label, render_flasks
from asterion.bot.region_result_texts import (
    REGIONAL_PLACE_EMOJI,
    REGIONAL_SEARCH_TEXTS,
    regional_result_texts,
)
from asterion.bot.tdo_hub_ui import _ICONS
from asterion.bot.ui_format import blocks, button, home, keyboard
from asterion.domain.combat import (
    action_target_ids,
    allowed_actions,
    choice_state,
    player_actions_for,
)


class PvpveCombatCallback(PvpCombatCallback, prefix="pvr"):
    """Mesmo formato do botão da Arena, para o roteador do PvPvE."""


# Uma narração por busca, do Local sorteado: lugar, ação e um sinal de que algo vem aí. A
# última frase não diz se é outro aventureiro ou uma criatura.
SEARCH_TEXTS: dict[str, tuple[str, ...]] = {
    "Estrada das Cinzas": (
        "A Estrada das Cinzas corre torta entre ruínas, sob um céu cor de ferrugem. A cada "
        "passo a fuligem cede e guarda o desenho da sua sola."
        "\n\nVocê se agacha à beira de dois sulcos estreitos e passa os dedos pelas bordas. "
        "Segue o rastro das rodas até onde as pedras apertam o caminho, pisando de leve para "
        "não levantar pó."
        "\n\nUma pisada fresca corta os sulcos. A cinza ainda escorre para dentro.",
        "Carroças sem rodas apodrecem à beira da Estrada das Cinzas. Entre dois muros caídos, "
        "um círculo de pedras guarda o que sobrou de uma fogueira."
        "\n\nVocê se ajoelha e enfia os dedos no carvão. Frio em cima, frio no meio. Revira os "
        "tições, esfrega o pó entre o polegar e o indicador, cava um pouco mais."
        "\n\nLá no fundo, o carvão ainda está morno. Atrás de você, uma tábua estala.",
        "O vento varre a Estrada das Cinzas e arrasta pedaços de vozes, tão gastas que "
        "nenhuma palavra chega inteira."
        "\n\nVocê para diante de um muro tombado e limpa a fuligem com a manga, tentando ler um "
        "nome riscado na pedra. Falta metade das letras. Então inclina a cabeça, fecha os "
        "olhos e tenta separar um murmúrio do outro."
        "\n\nO vento morre. Na trilha, um dos murmúrios continua.",
    ),
    "Charneca da Fuligem": (
        "A Charneca da Fuligem se abre quase sem abrigo até o horizonte, sob um crepúsculo de "
        "ferrugem que não aquece nada. Aqui a fuligem é fria como terra de cova."
        "\n\nVocê se abaixa atrás de uma pedra negra, apoia o ombro nela e espia por cima. Em "
        "volta, só capim baixo e cinza. Você conta a própria respiração até o peito sossegar."
        "\n\nEntão um vulto se destaca no descampado. Vem na sua direção.",
        "Na Charneca da Fuligem a cinza nunca assenta: fica suspensa na altura do peito, "
        "girando devagar."
        "\n\nVocê puxa a gola sobre o nariz e avança com o corpo baixo, abrindo caminho com o "
        "braço enquanto o capim queimado estala nos joelhos. Os olhos ardem. Atrás de você "
        "fica um corredor limpo, recortado na cinza."
        "\n\nÀ sua frente há outro corredor. Ele ainda está se fechando.",
        "Nenhum pássaro canta na Charneca da Fuligem. Sem vento, o capim coberto de cinza "
        "parece esculpido, e o estalo de cada talo sob a bota vai longe demais."
        "\n\nVocê contorna um monte de pedras, examina a palha amassada, esfrega um talo "
        "partido para ver se a seiva ainda gruda nos dedos. Gruda."
        "\n\nO ar continua parado. Mesmo assim, um cheiro de couro molhado se aproxima.",
    ),
    "Bosque Calcinado": (
        "No Bosque Calcinado, a névoa fria se enrola em troncos que o fogo esvaziou há muito "
        "tempo. Raízes negras engolem a trilha."
        "\n\nVocê enfia o braço até o ombro num tronco oco e tateia às cegas entre casca solta "
        "e carvão. Os dedos só encontram fuligem. Bate duas vezes na madeira para soltar o "
        "resto."
        "\n\nAdiante, na névoa, soam duas batidas. Iguais às suas.",
        "Pouca luz atravessa os galhos mortos do Bosque Calcinado. Só de longe em longe uma "
        "brasa antiga respira sob a casca, como se o incêndio não aceitasse acabar."
        "\n\nVocê arranca uma lasca do tronco, sopra de leve a brasa e protege o brilho com a "
        "mão em concha, procurando no chão por onde seguir."
        "\n\nEntre as árvores, uma brasa distante se apaga. Depois outra, mais perto.",
        "No Bosque Calcinado, o chão é fofo de cinza velha e cada raiz negra parece esperar "
        "um tornozelo."
        "\n\nVocê prende o pé, cai de joelho e puxa a perna com as duas mãos. A raiz não solta. "
        "Cava em volta, parte as pontas secas, torce a bota de um lado para o outro até se "
        "livrar."
        "\n\nO último estalo se espalha pela névoa. Mais adiante, outro responde.",
    ),
    "Ruínas do Vigia": (
        "As muralhas das Ruínas do Vigia sobem retas, pedra encaixada sem folga, e o portão "
        "de ferro continua de pé, como se o turno não tivesse acabado."
        "\n\nVocê encosta o ombro numa porta lateral e empurra. O metal velho geme e não cede. "
        "Os pés escorregam no pó, você firma o calcanhar, força de novo e desiste, ofegante."
        "\n\nEntão outro som corta o eco. São passos na trilha.",
        "Nas Ruínas do Vigia, canais secos riscam o pátio e se perdem sob as muralhas. Uma "
        "estátua sem rosto ainda encara a entrada."
        "\n\nVocê se agacha e segue um dos canais, afastando entulho, até ele mergulhar sob a "
        "muralha. Enfia a mão na fenda e só encontra pó e ferrugem."
        "\n\nUm fio de pó cai no seu ombro. Depois outro, mais adiante. Alguma coisa está "
        "descendo para a trilha.",
        "As Ruínas do Vigia foram feitas para que nada passasse sem ser notado. Até o seu "
        "menor passo bate nas muralhas e volta."
        "\n\nVocê deita a orelha na laje, tapa o outro ouvido e escuta. Pedra fria contra o "
        "rosto, gosto de ferrugem no ar. Longe, surgem passos lentos e regulares, num "
        "compasso de sentinela."
        "\n\nOs passos crescem até soarem na trilha. E param.",
    ),
}
SEARCH_FALLBACK = (
    "Você deixa a trilha conhecida e entra em {place}, onde a cinza ainda está lisa e cada "
    "passo parece alto demais."
    "\n\nLogo adiante, ela já não está lisa. Há marcas frescas no chão, e nenhuma delas é sua.",
)
FALLEN_TEXT = "<i>Você caiu. Acompanhe o seu grupo.</i>"
VICTORY_TEXTS = (
    "{rival} ainda tenta erguer a arma, mas os dedos já não obedecem. O metal bate na pedra, "
    "e o som corre longe pelas Terras do Ocaso. Você continua de pé, com o sangue martelando "
    "nos ouvidos.\n\nO rastro que os dois disputavam segue adiante, mais fresco do que antes. "
    "A fera está perto e ouviu tudo. Dar as costas agora é deixá-la para trás.",
    "O último golpe atravessa a guarda de {rival}, e a luta acaba no meio de um movimento. Por "
    "um instante, só a cinza se mexe, descendo devagar sobre os dois.\n\nVocê limpa a lâmina e "
    "olha para o chão. As marcas da presa passam a poucos passos daqui. Agora ninguém mais as "
    "segue além de você, e elas não vão durar muito.",
    "{rival} cai de joelhos e encara você, sem ódio, como quem reconhece uma dívida paga. Você "
    "sustenta o olhar até ele se apagar. Cada corte no seu corpo escolhe essa hora para arder."
    "\n\nEntão algo rosna além das pedras. A fera que trouxe os dois até aqui esperou a luta "
    "terminar, e já escolheu quem sobrou.",
)
DEFEAT_TEXTS = (
    "Você vê o golpe de {rival} antes de senti-lo, e já sabe que a guarda não vai chegar a "
    "tempo. O chão vem depressa. A última coisa que escuta são passos seguindo, sem pressa, "
    "pelo rastro que era seu.\n\nO frio chega primeiro. Depois, um calor teimoso puxa você de "
    "volta: as chamas {brazier}. O corpo inteiro dói, e isso quer dizer que ainda é seu.",
    "Um passo em falso na cinza, e {rival} não perdoa. O impacto rouba o ar do seu peito, a "
    "arma escapa, e o céu vermelho das Terras do Ocaso gira até escurecer.\n\nQuando você abre "
    "os olhos, o céu deu lugar ao fogo {brazier}. Alguém fechou suas feridas o bastante para "
    "você não morrer. O resto é por sua conta.",
    "Você e {rival} avançam juntos, e só um continua andando. O gosto de ferro enche a sua "
    "boca enquanto as forças escorrem para a fuligem, e a presa fica para quem venceu."
    "\n\nNo escuro, uma luz pequena se recusa a apagar. Você se arrasta até ela e reconhece o "
    "calor {brazier}. Ele não pergunta como você perdeu. Só pede que descanse.",
)


def _pick(options, view: RoadView):
    """Mesma atividade, mesmo texto: a tela não muda de história a cada leitura."""
    return options[view.activity_id.int % len(options)] if view.activity_id else options[0]


def _italic(text: str) -> str:
    """Itálico por parágrafo (o Telegram não aceita a marca atravessando blocos)."""
    return "\n\n".join(f"<i>{part}</i>" for part in text.split("\n\n"))


def _timer(view: RoadView) -> str | None:
    return f"pvpve:{view.activity_id.hex}" if view.activity_id else None


def render_search(view: RoadView) -> Screen:
    """Busca: a barra anda sozinha enquanto o jogo procura um rival."""
    options = SEARCH_TEXTS.get(view.location) or REGIONAL_SEARCH_TEXTS.get(view.location)
    text = _pick(options or SEARCH_FALLBACK, view)
    text = text.format(place=escape(view.location))
    progress = "🟦" * view.pvpve_step + "⬜" * (SEARCH_STEPS - view.pvpve_step)
    emoji = _ICONS.get(view.location) or REGIONAL_PLACE_EMOJI.get(view.location, "🗺️")
    cancel = f"road:pvpve:cancel:q:{view.pvpve_queue_id.hex}"
    return Screen(
        blocks(f"{emoji} <b>{escape(view.location)}</b>", _italic(text), progress),
        location_key(view.location),
        keyboard([button("↩️ Retornar", cancel)]),
        "HTML",
        timer=_timer(view),
    )


def _action_label(action: str, definition) -> str:
    if action == "attack":
        return "⚔️ Atacar"
    if action == "defend":
        return "🛡️ Defender"
    return art_label(definition.name, action, definition)


def _action_rows(view: RoadView, key: str) -> list:
    """Um botão por linha; Arte em recarga continua na tela e só avisa no clique."""
    state = view.combat
    preview = choice_state(state, key)
    actions = player_actions_for(preview, key)
    allowed = allowed_actions(preview, key)
    usable = [
        action
        for action in allowed
        if action == "defend"
        or (actions.get(action) and action_target_ids(preview, action, actor_key=key))
    ]
    fighter = preview.fighters[key]
    names = {row.id: row.name for row in state.fighters.values()}
    rows = []

    chosen, chosen_target = (*view.pvpve_choice, None, None)[:2]

    def add(label: str, index: int, target: str) -> None:
        callback = PvpveCombatCallback.for_intent(
            view.activity_id, state.version, index, target
        )
        rows.append([button(label, callback.pack())])

    for action in ["attack", "defend", *(a for a in actions if a not in {"attack", "defend"})]:
        definition = actions.get(action)
        if action != "defend" and definition is None:
            continue
        label = _action_label(action, definition)
        mark = " ✅" if action == chosen else ""
        if action not in usable:
            left = max(1, fighter.cooldowns.get(action, 0) - fighter.opportunity)
            add(f"⏳{label} ({left})", 0, "b")
            continue
        index = usable.index(action)
        if action == "defend" or definition.target_mode in {
            "self",
            "all_opponents",
            "all_allies",
        }:
            add(label + mark, index, "x")
            continue
        targets = action_target_ids(preview, action, actor_key=key)
        for position, target in enumerate(targets):
            suffix = f" · {names[target]}" if len(targets) > 1 else ""
            picked = mark if len(targets) == 1 or target == chosen_target else ""
            add(f"{label}{suffix}{picked}", index, f"d{position}")
    flask = " ✅" if str(chosen or "").startswith(CONSUMABLE_ACTION) else ""
    label, waiting = flask_label(state, key)
    add(label + flask, 0 if waiting else FLASK_ACTION, "b" if waiting else "s")
    return rows


def rival_portrait(view: RoadView) -> int | None:
    """Retrato da tela: o adversário. Em grupo, um por turno, em rodízio."""
    ids = view.pvpve_rival_ids
    return ids[view.combat.round % len(ids)] if ids else None


def render_fight_flasks(view: RoadView, options, quantities) -> Screen:
    screen = render_flasks(
        view.combat,
        options,
        quantities,
        lambda index, target: PvpveCombatCallback.for_intent(
            view.activity_id, view.combat.version, index, target
        ).pack(),
        image_key="pvpve",
    )
    owner = rival_portrait(view)
    return replace(screen, image_key="character", portrait_owner=owner) if owner else screen


def _turn_mark(view: RoadView, key: str) -> str:
    """✅ já escolheu nesta rodada, ⏳ ainda não; quem caiu fica sem marca."""
    if view.combat.fighters[key].hp <= 0:
        return ""
    return "✅" if key in view.pvpve_ready else "⏳"


def render_fight(view: RoadView) -> Screen:
    """A luta, sempre pelo lado de quem está olhando. Os dois escolhem ao mesmo tempo."""
    state = view.combat
    me = view.combat_actor_key
    side = state.fighters[me].side
    rivals = sorted(key for key, row in state.fighters.items() if row.side != side)
    allies = sorted(
        key for key, row in state.fighters.items() if row.side == side and key != me
    )
    resolved = duel.has_resolved_action(state)
    cards = []
    for key in (*rivals, *allies, me):
        cards.extend(
            [
                *duel.fighter_card(
                    state,
                    key,
                    me,
                    icon=_turn_mark(view, key) + class_emoji(state.fighters[key].character_class),
                    with_effects=resolved,
                ),
                "",
            ]
        )
    narrative = [duel.to_html(duel.choose_narrative("pvpve", state.id)), ""]
    history = duel.history_lines(state, me) if resolved else []
    rows = []
    fallen = []
    if state.fighters[me].hp <= 0:
        fallen = [FALLEN_TEXT]
    else:
        rows = _action_rows(view, me)
    owner = rival_portrait(view)

    def build() -> Screen:
        past = []
        if history:
            turn = f"{HISTORY_HEADING} · 🌐 <code>Turno {max(1, state.round)}</code>"
            past = [turn, "", *history, ""]
        return Screen(
            "\n".join([*narrative, *cards, *past, *fallen]).rstrip(),
            "character" if owner else "pvpve",
            keyboard(*rows),
            "HTML",
            timer=_timer(view),
            fallback_image_key=location_key(view.location),
            portrait_owner=owner,
        )

    # A foto só vai com legenda de até 1024 caracteres: sai a narração, depois o mais antigo.
    screen = build()
    while _caption_too_long(screen) and (narrative or history):
        if narrative:
            narrative = []
        else:
            history = history[1:]
        screen = build()
    return screen


def render_rival_victory(view: RoadView) -> Screen:
    """Venceu o jogador; a presa só aparece quando ele segue o rastro."""
    rival = escape(view.rival_name or "O rival")
    return Screen(
        blocks(
            "🏆 <b>Rival Derrotado</b>",
            _italic(
                _pick(
                    regional_result_texts(view.location, "rival_victory") or VICTORY_TEXTS, view
                ).format(rival=rival)
            ),
        ),
        location_key(view.location),
        keyboard(
            [button("👣 Seguir o Rastro", f"road:pvpve:prey:{view.activity_id.hex}")],
            [button("↩️ Retornar", "tdo:explore:back")],
            home(),
        ),
        "HTML",
    )


def render_rival_defeat(view: RoadView) -> Screen:
    rival = escape(view.rival_name or "o rival")
    brazier_id = next(
        (key for key, (_loc, label) in BRAZIER_DETAILS.items() if label == view.recovery_brazier),
        None,
    )
    brazier = (
        f"do {escape(view.recovery_brazier)}" if view.recovery_brazier else "de um braseiro"
    )
    options = regional_result_texts(view.recovery_location or view.location, "rival_defeat")
    text = _pick(options or DEFEAT_TEXTS, view).format(rival=rival, brazier=brazier)
    return Screen(
        blocks("💀 <b>Derrota</b>", _italic(text)),
        brazier_id or location_key(view.location),
        keyboard(
            [button("🔥 Descansar", f"world:rest:{brazier_id}")] if brazier_id else [],
            home(),
        ),
        "HTML",
    )


def render_pvpve(view: RoadView) -> Screen:
    if view.kind == "pvpve_search":
        return render_search(view)
    if view.kind == "pvpve_victory":
        return render_rival_victory(view)
    if view.kind == "hunt_defeat":
        return render_rival_defeat(view)
    return render_fight(view)
