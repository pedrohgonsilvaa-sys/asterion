"""HUD do combate 1x1 (molde ASTERION_COMBATE_1X1_MOLDES_E_REGRAS_CLAUDE_v1.0).

Dois estados visuais:

* Estado A (pareamento): narrativa, combatente rival, combatente do jogador e botões.
  Sem Histórico, sem Turno e sem barra de efeitos.
* Estado B (depois da primeira ação resolvida): efeitos abaixo de cada barra de HP,
  cabeçalho ``📜 Histórico · 🌐 Turno N`` e as linhas de resolução.

O módulo só monta texto; as regras de combate continuam em ``domain/combat.py``.
"""

from __future__ import annotations

from collections.abc import Iterable
from html import escape

from asterion.domain.balance import contra_ataque_bonus
from asterion.domain.combat import (
    DOT_DURATIONS,
    REGENERATION_STAT,
    coated_oil,
    contra_ataque_ready,
    pure_against,
)

# Contextos 1x1 que usam este molde. ``road`` é o Desbravar PvE, ``pvpve`` é o
# PvP de Desbravar, ``pvp_arena`` é a Arena da Vigília e ``pvp_duel`` o Duelo Amistoso.
DUEL_CONTEXTS = frozenset({"road", "pvpve", "pvp_arena", "pvp_duel", "pvp_room"})
# Arena de Duelo (duelo privado, voluntário) usa as narrativas do Duelo Amistoso.
NARRATIVE_KEY = {"pvp_room": "pvp_duel"}

EFFECTS_PER_LINE = 4
HISTORY_EVENTS = 4  # mesma janela do Histórico anterior (últimas 4 resoluções)

STAT_EMOJI = {
    "defense": "🛡️",
    "attack": "⚔️",
    "agility": "💨",
    "precision": "🎯",
    "perception": "🎯",
    "crit": "💥",
    "critical": "💥",
    "evasion": "⚡️",
    "healing_received": "❤️‍🩹",
}
STAT_LABEL = {
    "attack": "ATQ",
    "defense": "DEF",
    "agility": "AGI",
    "perception": "PRE",
    "precision": "PRE",
}
DOT_EMOJI = {"poison": "☣️", "bleed": "🩸", "burn": "🔥"}
DOT_LABEL = {"poison": "Veneno", "bleed": "Sangramento", "burn": "Queimadura"}
DOT_CAUSE = {"poison": "veneno", "bleed": "sangramento", "burn": "queimadura"}

# Narrativas de pareamento (>= 3 variações por contexto). A primeira de cada lista é o
# texto fechado no MD. Escolha estável por combate (``choose_narrative``).
NARRATIVES: dict[str, tuple[str, ...]] = {
    "pve_fallback": (
        "⚔️ *Uma criatura surge na estrada, com os olhos fixos em você.*",
        "⚔️ *Algo se move entre as cinzas e bloqueia a passagem, atento a cada passo seu.*",
        "⚔️ *Um rosnado quebra o silêncio. A criatura se posta à sua frente, pronta para "
        "o confronto.*",
    ),
    "pvpve": (
        "⚔️ *Passos que não são seus estalam na fuligem, e param quando você para. Entre as "
        "pedras, outro aventureiro já tem a arma na mão. Os dois seguiam o mesmo rastro, e só "
        "um vai chegar ao fim dele.*",
        "⚔️ *A cinza baixa devagar e revela outro aventureiro na trilha. O olhar dele vai da sua "
        "arma para o rastro no chão, e do rastro para você. Nenhum dos dois recua.*",
        "⚔️ *Você contorna um muro caído e quase esbarra em outro aventureiro. "
        "Meio passo para trás, armas erguidas. Ninguém pergunta nomes quando a presa está tão "
        "perto.*",
    ),
    "pvp_arena": (
        "🏟️ *Os portões da Arena da Vigília se fecham atrás dos combatentes. O rugido da "
        "multidão cresce enquanto os dois se encaram no centro da arena.*",
        "🏟️ *A areia da Arena da Vigília ainda guarda as marcas de outros combates. A "
        "multidão se agita quando os dois combatentes entram.*",
        "🏟️ *Um clarim ressoa sobre a Arena da Vigília. Sob os olhares da multidão, os "
        "dois combatentes tomam suas posições.*",
    ),
    "pvp_duel": (
        "🤝 *Os dois combatentes se encontram para um duelo sem rancor. Não há "
        "hostilidade no olhar — apenas a vontade de testar suas habilidades.*",
        "🤝 *Sem pressa e sem ódio, os dois se posicionam frente a frente. É um duelo "
        "entre iguais, para medir força e técnica.*",
        "🤝 *Um aceno de respeito abre o duelo. Ninguém ali quer ferir de verdade; "
        "querem apenas descobrir quem tem a melhor guarda.*",
    ),
}

# Lutas em times (2x2 a 4x4).
NARRATIVES["pvp_team"] = (
    "🤝 *Os dois times tomam seus lados sob as tochas. Ninguém luta sozinho aqui: cada "
    "escolha pesa no destino de quem está ao seu lado.*",
    "🤝 *Ombro a ombro, os dois grupos se medem em silêncio. Vence quem souber golpear "
    "junto, proteger o companheiro e escolher bem o alvo.*",
    "🤝 *O sinal ecoa e os times avançam. Não há rancor, só a vontade de descobrir qual "
    "grupo se entende melhor no calor do combate.*",
)


# Começo do jogo: o Histórico ensina o que fazer com o golpe avisado.
WARNED_BLOW_TIP_LEVEL = 4
WARNED_BLOW_TIP = (
    "💡 <i>Golpe avisado: Defenda agora. Você corta o golpe e responde mais forte.</i>"
)


def choose_narrative(kind: str, seed) -> str:
    """Variação estável por combate (a mesma tela não troca de texto a cada clique)."""
    options = NARRATIVES[kind]
    return options[int(getattr(seed, "int", None) or hash(str(seed))) % len(options)]


def to_html(text: str) -> str:
    """Markdown do molde (``**x**``, ```x```, ``*x*``) para o HTML do Telegram."""
    out: list[str] = []
    i = 0
    while i < len(text):
        if text.startswith("**", i):
            end = text.find("**", i + 2)
            if end != -1:
                out.append(f"<b>{text[i + 2:end]}</b>")
                i = end + 2
                continue
        if text[i] == "`":
            end = text.find("`", i + 1)
            if end != -1:
                out.append(f"<code>{text[i + 1:end]}</code>")
                i = end + 1
                continue
        if text[i] == "*":
            end = text.find("*", i + 1)
            if end != -1:
                out.append(f"<i>{text[i + 1:end]}</i>")
                i = end + 1
                continue
        out.append(text[i])
        i += 1
    return "".join(out)


def turns_text(count: int) -> str:
    return "<b>1 turno</b>" if count == 1 else f"{count} turnos"  # Bloco 4: 1 turno em negrito


def turns_paren(count: int) -> str:
    """Duração no Histórico: só o número entre parênteses, ex.: ``(3)``. 1 turno em negrito."""
    return "<b>(1)</b>" if count == 1 else f"({count})"


def percent(value) -> str:
    """Número compacto, sem casas inúteis (``12``, ``7.5``); o ``%`` é posto por quem chama."""
    from asterion.bot.combat_ui import number

    return number(value)


def chunk_effects(tokens: Iterable[str]) -> list[str]:
    tokens = list(tokens)
    return [
        " ".join(tokens[i : i + EFFECTS_PER_LINE])
        for i in range(0, len(tokens), EFFECTS_PER_LINE)
    ]


def effect_tokens(state, fighter, class_tokens: list[str]) -> list[str]:
    """Efeitos ativos no formato ``ícone valor (turnos restantes)``."""
    tokens: list[str] = []
    if fighter.barrier > 0 and fighter.barrier_remaining != 0:
        positive = [layer.remaining for layer in fighter.barriers if layer.remaining > 0]
        value = percent(fighter.barrier)
        tokens.append(f"🔰 {value} ({min(positive)})" if positive else f"🔰 {value}")
    # Efeitos iguais (mesmo atributo e tipo) de fontes diferentes se multiplicam no motor;
    # o HUD mostra um só ícone com o total e o maior prazo restante.
    merged: dict[tuple[str, str], list] = {}
    order: list[tuple[str, str] | object] = []
    for effect in fighter.effects:
        if effect.stat == "interpor_next_direct" and effect.remaining > 0:
            order.append(f"🧱 1 ({effect.remaining})")
            continue
        if effect.stat == REGENERATION_STAT and effect.remaining > 0:
            order.append(f"💧 +{percent(effect.magnitude * 100)}% ({effect.remaining})")
            continue
        emoji = STAT_EMOJI.get(effect.stat)
        if emoji is None or effect.remaining <= 0:
            continue
        if effect.stat_modifier_mode == "percentage_points":
            sign = "-" if effect.kind == "debuff" else "+"
            order.append(
                f"{emoji} {sign}{percent(abs(effect.magnitude))}% ({effect.remaining})"
            )
            continue
        group = (effect.stat, effect.kind)
        if group not in merged:
            merged[group] = []
            order.append(group)
        merged[group].append(effect)
    for item in order:
        if isinstance(item, str):
            tokens.append(item)
            continue
        effects = merged[item]
        stat, kind = item
        factor = 1.0
        for effect in effects:
            step = 1 - float(effect.magnitude) if kind == "debuff" else 1 + float(effect.magnitude)
            factor *= step ** max(1, effect.stacks) if len(effects) > 1 else 1
        if len(effects) == 1:
            total = abs(effects[0].magnitude) * 100
        else:
            total = abs(1 - factor) * 100
        sign = "-" if kind == "debuff" else "+"
        remaining = max(effect.remaining for effect in effects)
        tokens.append(f"{STAT_EMOJI[stat]} {sign}{percent(round(total, 1))}% ({remaining})")
    by_kind: dict[str, list] = {}
    for dot in state.dot_states.get(fighter.id, ()):
        by_kind.setdefault(dot.kind, []).append(dot)
    for kind, dots in by_kind.items():
        emoji = DOT_EMOJI.get(kind)
        if emoji is not None:
            tokens.append(
                f"{emoji} {sum(d.stacks for d in dots)} ({max(d.remaining for d in dots)})"
            )
    tokens.extend(_aura_tokens(state, fighter))
    tokens.extend(class_tokens)
    return tokens


def _aura_tokens(state, fighter) -> list[str]:
    """Bônus que vêm de aliados vivos (Fragmentos e Condutores de Guarda), sem turnos.

    Mostra no HUD o que antes era invisível: ``🧩 -10%`` (dano recebido) ou ``🛡️ +20%`` (DEF).
    """
    key = next((k for k, value in state.fighters.items() if value is fighter), None)
    if key is None:
        return []

    def alive(source_keys) -> int:
        return sum(
            1
            for source in source_keys
            if source in state.fighters and state.fighters[source].hp > 0
        )

    tokens: list[str] = []
    for aura in getattr(state, "damage_auras", ()):
        if key in aura.target_fighter_keys and aura.reduction_per_source > 0:
            count = alive(aura.source_fighter_keys)
            if count:
                times = 1 if aura.reduction_mode == "any_source" else count
                value = aura.reduction_per_source * times
                tokens.append(f"🧩 -{percent(value * 100)}%")
    for aura in getattr(state, "stat_auras", ()):
        if key in aura.target_fighter_keys:
            count = alive(aura.source_fighter_keys)
            if count:
                emoji = STAT_EMOJI.get(aura.stat, "✨")
                tokens.append(f"{emoji} +{percent(aura.multiplier_per_source * count * 100)}%")
    return tokens


def class_tokens(state, fighter_key: str, viewer_key: str) -> list[str]:
    """Estados de classe no formato compacto, com a mesma visibilidade do HUD antigo."""
    from asterion.bot.combat_ui import _fighter_side

    fighter = state.fighters[fighter_key]
    viewer_side = _fighter_side(state, viewer_key)
    same_side = _fighter_side(state, fighter_key) == viewer_side
    tokens: list[str] = []
    if same_side:
        if contra_ataque_ready(fighter):
            tokens.append(f"💢 +{percent(contra_ataque_bonus(state.pvp_mode) * 100)}%")
        if fighter.character_class == "sentinela" and fighter.retaliation_charges > 0:
            tokens.append(f"🗡️ {fighter.retaliation_charges} ({fighter.retaliation_remaining})")
        trama = fighter.path_state.get("trama_state")
        if (
            fighter.character_class == "tecelao"
            and isinstance(trama, dict)
            and int(trama.get("remaining", 0)) > 0
        ):
            tokens.append(f"🪄 1 ({int(trama['remaining'])})")
        chain = getattr(fighter, "action_chains", {}).get("trama_encadeada")
        if fighter.character_class == "tecelao" and chain:
            # Provação do Tecelão: a Trama preparada fica na corrente de ações do lutador.
            tokens.append(f"🪄 1 ({int(chain.get('remaining', 1))})")
        luminar = fighter.path_state.get("luminar_state")
        if (
            fighter.character_class == "luminar"
            and isinstance(luminar, dict)
            and int(luminar.get("remaining", 0)) > 0
        ):
            icon = {"fulgor": "☀️", "julgamento": "⚖️"}.get(luminar.get("kind"))
            if icon:
                tokens.append(f"{icon} 1 ({int(luminar['remaining'])})")
        for owner_key, owner in state.fighters.items():
            if (
                fighter.hp <= 0
                or owner.hp <= 0
                or owner.character_class != "oraculo"
                or _fighter_side(state, owner_key) != viewer_side
            ):
                continue
            marks = owner.path_state.get("omen_defensive", {})
            omen = marks.get(fighter.id) if isinstance(marks, dict) else None
            if isinstance(omen, dict) and int(omen.get("remaining", 0)) > 0:
                tokens.append(f"🔮 DF ({int(omen['remaining'])})")
        if fighter.ward_charges > 0 and fighter.ward_remaining > 0:
            tokens.append(f"🧿 {fighter.ward_charges} ({fighter.ward_remaining})")
        if (oil := coated_oil(fighter)) is not None:
            # Óleo na arma: o dano contínuo que ele leva e os golpes que restam.
            tokens.append(f"🗡️{DOT_EMOJI.get(oil[0], '')} {oil[1]}")
        if (immunity := pure_against(fighter)) is not None:
            tokens.append(f"🕊️ ({immunity[1]})")
    else:
        for owner_key, owner in state.fighters.items():
            if owner.hp <= 0 or _fighter_side(state, owner_key) != viewer_side:
                continue
            if owner.character_class == "vigia":
                aim_from = fighter.path_state.get("aim_from", {})
                aim = aim_from.get(owner.id) if isinstance(aim_from, dict) else None
                if isinstance(aim, dict) and int(aim.get("remaining", 0)) > 0:
                    maximum = (
                        4
                        if owner.selected_path == "atirador"
                        else 2
                        if owner.selected_path == "rastreador"
                        else 3
                    )
                    tokens.append(
                        f"🎯 {int(aim.get('stacks', 0))}/{maximum} ({int(aim['remaining'])})"
                    )
            if owner.character_class == "oraculo":
                for key, label in (("omen_offensive", "OF"), ("omen_defensive", "DF")):
                    marks = owner.path_state.get(key, {})
                    omen = marks.get(fighter.id) if isinstance(marks, dict) else None
                    if isinstance(omen, dict) and int(omen.get("remaining", 0)) > 0:
                        tokens.append(f"🔮 {label} ({int(omen['remaining'])})")
            if owner.character_class == "errante":
                brecha = owner.path_state.get("errante_brecha")
                if (
                    isinstance(brecha, dict)
                    and brecha.get("target_id") == fighter.id
                    and int(brecha.get("remaining", 0)) > 0
                ):
                    tokens.append(f"🔪 1 ({int(brecha['remaining'])})")
    return tokens


def fighter_card(state, key: str, viewer_key: str, *, icon: str, with_effects: bool) -> list[str]:
    from asterion.bot.combat_ui import hp_bar, number

    fighter = state.fighters[key]
    lines = [
        f"{icon} <b>{escape(fighter.name)}</b>",
        f"❤️ <code>{number(fighter.hp)}/{number(fighter.stats.hp)}</code>",
        hp_bar(fighter.hp, fighter.stats.hp, barrier=fighter.barrier),
    ]
    if with_effects:
        lines.extend(
            chunk_effects(effect_tokens(state, fighter, class_tokens(state, key, viewer_key)))
        )
    return lines


def has_resolved_action(state) -> bool:
    """Estado B começa na primeira ação resolvida (evento visível no histórico)."""
    return any(not event.internal for event in state.events)


def _name(state, identifier) -> str:
    from asterion.bot.combat_ui import _fighter_for_event

    fighter = _fighter_for_event(state, identifier)
    return escape(fighter.name) if fighter is not None else ""


def _entity_key(state, identifier) -> str | None:
    for key, fighter in state.fighters.items():
        if identifier in {key, fighter.id}:
            return key
    return None


def _consumable_duel_line(state, event, actor_name: str, target_name: str, number) -> str:
    """Poção no molde novo: quem usou, qual poção e o que ela fez."""
    from asterion.bot.combat_ui import _effect_label, flask_clause, flask_weakening, grand_clause
    from asterion.domain.consumables import ConsumableFamily, definition
    from asterion.domain.item_names import consumable_emoji

    item_id = event.action.removeprefix("consumable:")
    item = definition(item_id)
    name = escape(item.name if item is not None else item_id)
    emoji = consumable_emoji(name)
    head = f"{emoji} {target_name}"
    family = item.family if item is not None else None
    if family == ConsumableFamily.HEALING:
        return f"{head} recuperou <b>{number(event.healed)} HP</b>."
    if family == ConsumableFamily.LAST_BREATH:
        return f"{head} recuperou <b>{number(event.healed)} HP</b>."
    if family == ConsumableFamily.BLOOD_STONE:
        return (
            f"{head} recuperou <b>{number(event.healed)} HP</b> e recebeu "
            f"<b>Barreira {number(event.barrier_value)}</b> (2)."
        )
    if (both := grand_clause(state, event, item)) is not None:
        return f"{head} {both}."
    if family == ConsumableFamily.PURITY:
        effect = _effect_label(state, event.effect_id, target_id=event.target)
        return f"{head} perdeu <b>{effect}</b> e está imune a ele (3)."
    if (own := flask_clause(item)) is not None:
        return f"{head} {own}."
    if family == ConsumableFamily.BOMB:
        return (
            f"{head} sofreu <b>{number(event.effective_damage)}</b> e recebeu "
            f"<b>2 de {DOT_LABEL[item.dot_kind]}</b>."
        )
    victim = state.fighters.get(_entity_key(state, event.target))
    if (weakening := flask_weakening(item, victim is not None and victim.boss)) is not None:
        return f"{head} recebeu {weakening}."
    if family in {ConsumableFamily.PROTECTION, ConsumableFamily.COLOSSUS}:
        turns = event.barrier_duration or 2
        return f"{head} recebeu <b>Barreira {number(event.barrier_value)}</b> ({turns})."
    if family == ConsumableFamily.WARDING:
        return f"{head} recebeu <b>Resguardo</b> (2T)."
    if family in {
        ConsumableFamily.DISPELLER,
        ConsumableFamily.ANTIDOTE,
        ConsumableFamily.PURIFICATION,
    }:
        effect = _effect_label(state, event.effect_id, target_id=event.target)
        if family == ConsumableFamily.DISPELLER:
            what = (
                f"1 acúmulo de <b>{effect}</b>"
                if event.effect_removal_kind == "stack"
                else f"<b>{effect}</b>"
            )
            return f"{head} perdeu {what}."
        return f"{head} perdeu <b>{effect}</b>."
    return f"{emoji} {actor_name} usou <b>{name}</b>."


def _dot_tick_line(state, tick, number) -> str | None:
    """Tick de DoT: evento próprio, com o dano real, nunca como novo ataque da criatura."""
    emoji = DOT_EMOJI.get(tick.dot_kind)
    victim = _name(state, tick.target)
    if tick.action.startswith("regeneration:") and victim and tick.healed > 0:
        return f"💧 {victim} recuperou <b>{number(tick.healed)} HP</b> por Orvalho."
    if not (emoji and victim and tick.damage > 0):
        return None
    # DoT sempre mostra o alvo, também no 1v1 (sem ele "Veneno causou 30 de dano" fica vago).
    # v1.85: a origem do dano aparece ("por Veneno"), como pedido pelo Pedro.
    label = DOT_LABEL.get(tick.dot_kind, "dano contínuo")
    return f"{emoji} {victim} sofreu <b>{number(tick.damage)}</b> por {label}."


def _passive_lines(state, event, shown, number) -> list[str]:
    """As passivas de equipamento que agiram neste evento, uma linha cada."""
    from asterion.bot.action_history import passive_line

    lines = []
    for mechanic in state.mechanic_events:
        if not mechanic.action.startswith("passive:"):
            continue
        opening = mechanic.anchor < 0 and event.sequence == 0
        late = event is shown[-1] and mechanic.anchor > event.sequence
        if mechanic.anchor != event.sequence and not opening and not late:
            continue
        amount = mechanic.damage or mechanic.healed or mechanic.barrier_value
        lines.append(
            passive_line(
                mechanic.action.removeprefix("passive:"),
                _name(state, mechanic.actor_entity_id),
                number(amount),
                target=_name(state, mechanic.target),
            )
        )
    return lines


def _dot_recoil_line(state, tick, number) -> str | None:
    victim = _name(state, tick.target)
    if not victim or tick.damage <= 0:
        return None
    # v1.85: o recuo do Sangramento também diz a origem.
    return f"🩸 {victim} sofreu <b>{number(tick.damage)}</b> por Sangramento ao agir."


# Provações de Classe: camadas de proteção do Eco e estados em que ele fica Vulnerável.
TRIAL_PROTECTION_LAYERS = 3
TRIAL_VULNERABLE_TAGS = frozenset({"vigia.exposto", "oracle.offensive_window"})
_TRIAL_EXPOSE_ACTION = "trial.errante.exposto"


def _trial_state_lines(state, event) -> list[str]:
    """Histórico da Provação: Eco que acabou de ficar Vulnerável."""
    from asterion.bot.combat_ui import _fighter_for_event, fighter_label

    lines: list[str] = []
    actor_fighter = _fighter_for_event(state, event.actor_entity_id or event.actor)
    in_trial = any(
        str(fighter.id).startswith("trial_entity.") for fighter in state.fighters.values()
    )
    if in_trial and getattr(actor_fighter, "character_class", "") == "tecelao":
        # Mesmo formato do Desbravar: só o ganho, com os turnos; o gasto não é repetido.
        if getattr(event, "chain_state_after", "") == "ready":
            chain = actor_fighter.action_chains.get("trama_encadeada") or {}
            name = fighter_label(state, actor_fighter)
            turns = turns_paren(int(chain.get("remaining", 2)))
            lines.append(f"🪄 {name} recebeu <b>Trama</b> {turns}.")
    action = getattr(state, "enemy_actions", {}).get(event.action)
    tags = getattr(action, "self_state_tags_after", None) or ()
    if event.action == _TRIAL_EXPOSE_ACTION or TRIAL_VULNERABLE_TAGS.intersection(tags):
        actor = fighter_label(
            state, _fighter_for_event(state, event.actor_entity_id or event.actor)
        )
        lines.append(f"💢 {actor} ficou <b>Vulnerável</b> (1).")
    return lines


def _area_in_screen_order(state, events: list) -> list:
    """Golpe em área lista os alvos na mesma ordem dos cartões (o mais forte primeiro)."""
    by_id = {fighter.id: fighter for fighter in state.fighters.values()}

    def rank(event):
        fighter = state.fighters.get(event.target) or by_id.get(event.target)
        return (-fighter.stats.hp, fighter.id) if fighter is not None else (0, "")

    ordered: list = []
    block: list = []
    for event in events:
        key = getattr(event, "action_instance_id", None)
        if block and (not key or key != getattr(block[0], "action_instance_id", None)):
            ordered.extend(sorted(block, key=rank))
            block = []
        block.append(event)
    ordered.extend(sorted(block, key=rank))
    return ordered


def history_lines(state, viewer_key: str, *, limit: int = HISTORY_EVENTS) -> list[str]:
    """Linhas do Histórico do último turno, na convenção do molde.

    Cada tick de DoT (e o dano extra do Sangramento ao agir) aparece uma única vez, logo
    depois do último evento do afetado na mesma rodada, e não mais agrupado no topo.
    """
    from asterion.bot.combat_ui import event_line, number

    visible = [event for event in state.events if not event.internal]
    if not visible:
        return []
    # Histórico mostra só o último Turno resolvido (rodada), nunca os anteriores.
    last_round = visible[-1].round
    shown = [event for event in visible if event.round == last_round]
    # Se o último Turno não tem ação do jogador, mostra também a última ação dele (dano
    # causado) de um Turno anterior, para o jogador ver o próprio golpe ao lado da resposta.
    if not any(event.actor == viewer_key for event in shown):
        earlier_player = [
            event for event in visible if event.round < last_round and event.actor == viewer_key
        ]
        if earlier_player:
            player_round = earlier_player[-1].round
            shown = [
                event
                for event in visible
                if event.round == player_round and event.actor == viewer_key
            ] + shown
    # Arte em área gera um evento por alvo: o corte do Histórico nunca esconde um deles.
    own = {
        getattr(event, "action_instance_id", None)
        for event in shown
        if event.actor == viewer_key
    } - {None, ""}
    start = len(shown) - limit
    shown = [
        event
        for index, event in enumerate(shown)
        if index >= start or getattr(event, "action_instance_id", None) in own
    ]
    shown = _area_in_screen_order(state, shown)
    first_round = shown[0].round
    ticks = [
        tick
        for tick in state.mechanic_events
        if tick.round >= first_round and tick.action.startswith(("dot:", "regeneration:"))
    ]
    lines: list[str] = []
    placed: set[int] = set()

    def flush_ticks(after_event, *, last: bool):
        for tick in ticks:
            if tick.sequence in placed or not tick.action.endswith(":tick"):
                continue
            same_actor = (
                after_event is not None
                and tick.round == after_event.round
                and _entity_key(state, tick.target)
                == _entity_key(state, after_event.actor_entity_id or after_event.actor)
            )
            if same_actor or (last and tick.round >= (after_event.round if after_event else 0)):
                line = _dot_tick_line(state, tick, number)
                placed.add(tick.sequence)
                if line:
                    lines.append(line)

    previous = None
    for event in shown:
        # Iniciativa recalculada pela Agilidade a cada Turno: o mesmo combatente pode agir
        # no fim de um Turno e no começo do seguinte. São duas oportunidades legítimas;
        # o Histórico explica a causa para não parecer um ataque duplicado.
        if (
            previous is not None
            and event.round > previous.round
            and _entity_key(state, event.actor_entity_id or event.actor)
            == _entity_key(state, previous.actor_entity_id or previous.actor)
        ):
            fast = _name(state, event.actor_entity_id or event.actor)
            if fast:
                lines.append(
                    f"💨 {fast} agiu primeiro no <code>Turno {event.round}</code> "
                    "por ter mais Agilidade."
                )
        previous = event
        for tick in ticks:
            if (
                tick.action.endswith(":recoil")
                and tick.sequence not in placed
                and tick.round == event.round
                and _entity_key(state, tick.target)
                == _entity_key(state, event.actor_entity_id or event.actor)
            ):
                placed.add(tick.sequence)
                line = _dot_recoil_line(state, tick, number)
                if line:
                    lines.append(line)
        if event.action != _TRIAL_EXPOSE_ACTION:
            lines.extend(_event_lines(state, event, viewer_key, event_line, number))
        lines.extend(_passive_lines(state, event, shown, number))
        lines.extend(
            line for line in _trial_state_lines(state, event) if line not in lines[-6:]
        )
        flush_ticks(event, last=event is shown[-1])
        last_of_round = not any(
            later.round == event.round for later in shown[shown.index(event) + 1 :]
        )
        if last_of_round:
            lines.extend(_phase_turn_lines(state, event.round))
            lines.extend(_aura_turn_lines(state, event.round))
    viewer = state.fighters.get(viewer_key)
    if (
        state.prepared_action
        and not state.result
        and viewer is not None
        and viewer.level <= WARNED_BLOW_TIP_LEVEL
        and viewer.last_action != "defend"  # não dá para Defender duas vezes seguidas
    ):
        lines.append(WARNED_BLOW_TIP)
    return [line for line in lines if line]


def _phase_turn_lines(state, round_number: int) -> list[str]:
    """v1.27: a virada de fase do chefe aparece no Histórico em uma linha curta, com o
    emoji do chefe, em negrito e itálico (é narração, mas com destaque). A descrição longa
    fica só na narração do topo."""
    from asterion.bot.boss_phase_texts import SHORT_LOG_TEXTS

    lines: list[str] = []
    for mechanic in state.mechanic_events:
        if mechanic.round != round_number or not mechanic.action.startswith("phase:"):
            continue
        text = SHORT_LOG_TEXTS.get(mechanic.action.removeprefix("phase:"))
        if text is None:
            continue
        lines.append(f"{_boss_icon(state)} <b><i>{text}</i></b>")
    return lines


def _boss_icon(state) -> str:
    """Emoji do chefe em combate (o inimigo da luta); ⚠️ quando não há como saber."""
    from asterion.bot.dungeon_texts import creature_own_emoji
    from asterion.bot.road_combat_text import creature_emoji_for_name

    for fighter in getattr(state, "fighters", {}).values():
        if getattr(fighter, "character_class", ""):
            continue
        icon = creature_emoji_for_name(fighter.name) or creature_own_emoji(fighter)
        if icon:
            return icon
    return "⚠️"


def actor_icon(state, actor, actor_key: str) -> str:
    """Emoji oficial do ator no Histórico: criatura usa o próprio emoji; personagem
    (jogador ou rival), o emoji da classe. Nunca a espada genérica."""
    from asterion.bot.combat_ui import class_emoji
    from asterion.bot.road_combat_text import creature_emoji_for_name

    if getattr(actor, "character_class", ""):
        return class_emoji(actor.character_class)
    from asterion.bot.dungeon_texts import creature_own_emoji

    return creature_emoji_for_name(actor.name) or creature_own_emoji(actor) or "🐺"


def _join(clauses: list[str]) -> str:
    if len(clauses) <= 1:
        return "".join(clauses)
    return ", ".join(clauses[:-1]) + " e " + clauses[-1]


def _dot_turns(count: int | None) -> str:
    """' por N turnos' do DoT aplicado ('' se a duração não for conhecida)."""
    return f" {turns_paren(count)}" if count else ""


def _target_suffix(target_name: str) -> str:
    """ ' em <alvo>' quando o alvo deve aparecer ('' no 1v1, onde não há dúvida de quem é)."""
    return f" em {target_name}" if target_name else ""


def _effect_clauses(
    event,
    target_name: str,
    number,
    *,
    on_self: bool = False,
    show_target: bool = True,
    basic: bool = False,
) -> list[str]:
    """Efeitos de uma mesma ação, como orações de uma única linha do Histórico.

    ``show_target`` False (1v1) omite o alvo só nos buffs/debuffs de atributo; o DoT
    aplicado sempre mostra o alvo.
    """
    clauses: list[str] = []
    stat = event.applied_effect_stat
    if stat and STAT_EMOJI.get(stat) and event.applied_effect_duration > 0:
        sign = "+" if event.applied_effect_kind == "buff" else "-"
        label = STAT_LABEL.get(stat, stat.upper())
        amount = f"<b>{sign}{number(abs(event.applied_effect_magnitude) * 100)}% {label}</b>"
        duration = turns_paren(event.applied_effect_duration)
        clauses.append(
            f"recebeu {amount} {duration}"
            if on_self
            else f"aplicou {amount} {duration} em {target_name}"
        )
    if (
        event.dot_kind
        and event.dot_application_event_id
        and not event.action.startswith("dot:")
        and DOT_LABEL.get(event.dot_kind)
    ):
        dot_turns = DOT_DURATIONS.get(event.dot_kind)
        applied = f"aplicou <b>{DOT_LABEL[event.dot_kind]}</b>"
        # No 1v1 o alvo é óbvio e não é citado; em batalha em grupo o alvo aparece.
        suffix = _target_suffix(target_name) if show_target and target_name else ""
        # Pedido do Pedro: sem "com o ataque" no golpe comum; só a duração entre parênteses.
        clauses.append(f"{applied}{_dot_turns(dot_turns)}{suffix}")
    stat = event.actor_applied_effect_stat
    if stat and STAT_EMOJI.get(stat) and event.actor_applied_effect_duration > 0:
        sign = "+" if event.actor_applied_effect_kind == "buff" else "-"
        label = STAT_LABEL.get(stat, stat.upper())
        clauses.append(
            f"recebeu <b>{sign}{number(abs(event.actor_applied_effect_magnitude) * 100)}% "
            f"{label}</b> {turns_paren(event.actor_applied_effect_duration)}"
        )
    return clauses


def _revived_name(state, event, actor) -> str:
    """Nome de quem foi reerguido por esta ação ('' se a ação não reergueu ninguém)."""
    for mechanic in reversed(state.mechanic_events):
        if mechanic.round != event.round:
            break
        if mechanic.action.startswith("revive:") and mechanic.actor_entity_id == actor.id:
            revived = state.fighters.get(mechanic.action.removeprefix("revive:"))
            if revived is not None:
                return escape(revived.name)
    return ""


_AURA_LOG = {
    "galleries.fragments.boss_damage_reduction": (
        "🧩 {target} recebeu <b>-{value}%</b> de dano recebido dos Fragmentos de Guarda."
    ),
    "galleries.conductors.preceptor_defense": (
        "⚙️ {target} recebeu <b>+{value}% DEF</b> dos Condutores de Guarda."
    ),
    "crypt.tombstones.defense": (
        "⚰️ As Lápides sem Nome concedem <b>+{value}% DEF</b> a {target}."
    ),
}
_FRAGMENT_PHASES = {"galleries.order_of_containment", "galleries.last_order"}


def _aura_turn_lines(state, round_number: int) -> list[str]:
    """Quando Fragmentos/Condutores surgem (ou voltam), o bônus entra no Histórico como uma
    habilidade usada; o valor fica também na pilha de efeitos abaixo do chefe."""
    from asterion.bot.combat_ui import fighter_label

    mechanics = [m for m in getattr(state, "mechanic_events", ()) if m.round == round_number]
    phases = {m.action.removeprefix("phase:") for m in mechanics if m.action.startswith("phase:")}
    revived = {
        m.action.removeprefix("revive:") for m in mechanics if m.action.startswith("revive:")
    }
    lines: list[str] = []
    for aura in (*getattr(state, "damage_auras", ()), *getattr(state, "stat_auras", ())):
        template = _AURA_LOG.get(aura.aura_id)
        if template is None:
            continue
        fragments = aura.aura_id.startswith("galleries.fragments")
        appeared = (
            bool(phases & _FRAGMENT_PHASES)
            if fragments
            else round_number == 1 or bool(revived & set(aura.source_fighter_keys))
        )
        living = [
            k
            for k in aura.source_fighter_keys
            if k in state.fighters and state.fighters[k].hp > 0
        ]
        targets = [
            state.fighters[k]
            for k in aura.target_fighter_keys
            if k in state.fighters and state.fighters[k].hp > 0
        ]
        if not appeared or not living or not targets:
            continue
        per = getattr(aura, "reduction_per_source", None) or aura.multiplier_per_source
        value = percent(per * len(living) * 100)
        # Um aviso por alvo, com o nome numerado igual ao HUD ("Profanador Calcinado (1)").
        for target in targets:
            lines.append(template.format(value=value, target=fighter_label(state, target)))
    return lines


def _event_lines(state, event, viewer_key, event_line, number) -> list[str]:
    from asterion.bot.combat_ui import (
        _class_resource_update_line,
        _fighter_for_event,
        fighter_label,
        player_actions_for,
    )

    actor = _fighter_for_event(state, event.actor_entity_id or event.actor)
    if actor is None:
        return [event_line(state, event, viewer_key=viewer_key, compact=True)]
    actor_name = fighter_label(state, actor)
    target = _fighter_for_event(state, event.target) or actor
    target_name = fighter_label(state, target)
    actor_key = next(key for key, value in state.fighters.items() if value is actor)
    action = state.enemy_actions.get(event.action) or player_actions_for(
        state, actor_key
    ).get(event.action)
    # Ataque básico: "attack" (jogador/rival) ou golpe de criatura (ação do inimigo).
    # Artes (qualquer id) nunca entram aqui.
    basic = event.action == "attack" or event.action in state.enemy_actions
    plain_attack = (
        action is not None
        and basic
        and not event.dodged
        and not action.heal_coefficient
        and not event.barrier_value
        and not event.action.startswith(("prepare:", "consumable:", "dot:", "resguardo:"))
        and event.action not in {"defend", "hold"}
    )
    is_art = (
        action is not None
        and not basic
        and not event.dodged
        and not event.action.startswith(("prepare:", "consumable:", "dot:", "resguardo:"))
        and event.action not in {"defend", "hold"}
    )
    # No PvP os dois lados são heróis: as linhas saem como as do jogador no Desbravar.
    hero = event.actor == "player" or all(
        getattr(fighter, "character_class", "") for fighter in state.fighters.values()
    )
    lines: list[str] = []
    barrier_done = False
    heal_done = False
    icon = actor_icon(state, actor, actor_key)
    if plain_attack and event.action == "attack" and getattr(actor, "character_class", ""):
        icon = "⚔️"  # ataque normal = emoji do botão "Atacar", não o da classe
    # v1.14: o Histórico diz o que foi usado (emoji + nome da Arte, ou a ação da criatura).
    action_name = getattr(action, "name", "") if action is not None else ""
    used = ""
    if is_art and action_name and hero:
        # Arte: só o emoji dela abre a linha; o nome não aparece no Histórico.
        from asterion.bot.character_progression_ui import _art_emoji

        first, _, rest = action_name.partition(" ")
        icon = first if rest and not first[:1].isalnum() else _art_emoji(action)
    # Nomes de Arte e de habilidade de criatura saem do Histórico (padrão do Pedro, v1.28).
    # Uma ação = uma linha: dano, efeitos no alvo, DoT aplicado e efeito em si mesmo
    # entram juntos, com a origem (habilidade / ação preparada) quando não há dano.
    clauses = _effect_clauses(
        event,
        target_name,
        number,
        on_self=target is actor,
        show_target=len(state.fighters) > 2,
        basic=plain_attack and not used,
    )
    prepared = event.prepared_resolution
    origin = (
        " com o golpe poderoso preparado"
        if prepared
        else ""
        if is_art
        else ""
    )
    if event.dodged and not event.action.startswith(("prepare:", "consumable:", "dot:")):
        origin_part = f" de {actor_name}" if len(state.fighters) > 2 else ""
        lines.append(f"⚡️ {target_name} esquivou do golpe{origin_part}.")
    elif (is_art or plain_attack) and event.damage > 0 and not (
        action is not None and action.heal_coefficient
    ):
        suffix = " com o golpe poderoso preparado" if prepared else ""
        crit = event.critical
        end = "!" if crit else "."
        # Com mais de um alvo possível (2+ inimigos ou grupo), o golpe diz em quem acertou.
        where = ""
        if len(state.fighters) > 2 and target is not actor:
            where = f" em {target_name}"
            clauses = _effect_clauses(
                event,
                target_name,
                number,
                on_self=False,
                show_target=False,
                basic=plain_attack and not used,
            )
        bare = not clauses and not suffix and not where
        # Só o dano: o ponto/exclamação fica dentro do negrito (convenção do molde).
        if plain_attack and not clauses and not where and not suffix:
            # Ataque comum: linha curta, só com o dano (padrão do Pedro).
            if crit:
                lines.append(f"💥 {actor_name} causou crítico <b>{number(event.damage)}!</b>")
            elif hero:
                lines.append(f"⚔️ {actor_name} atacou <b>{number(event.damage)}.</b>")
            else:
                lines.append(f"{icon} {actor_name} causou <b>{number(event.damage)}.</b>")
            body = None
        elif used and clauses:
            # "usou X, causou N de dano e aplicou Veneno por 3 turnos."
            body = _join([f"causou <b>{number(event.damage)}</b>{where}", *clauses])
        else:
            tail = (" e " + _join(clauses)) if clauses else ""
            body = (
                f"causou <b>{number(event.damage)}.</b>{where}"
                if bare
                else f"causou <b>{number(event.damage)}</b>{where}{tail}"
            )
        tail_end = "" if bare else end
        if body is None:
            pass
        elif crit:
            # Mesmo molde do golpe simples: "causou crítico N", com "!" no fim.
            body = body.replace("causou <b>", "causou crítico <b>", 1)
            if bare:
                body = body.replace(".</b>", "!</b>", 1)
            lines.append(f"💥 {actor_name} {body}{suffix}{tail_end}")
        else:
            lines.append(f"{icon} {actor_name} {body}{suffix}{tail_end}")
        if is_art:
            spent = _class_resource_update_line(state, event, viewer_key)
            if spent:
                lines.append(spent)
    elif is_art or plain_attack:
        # Arte/golpe sem dano: o que foi usado e o efeito (Barreira, cura, efeitos).
        extra = list(clauses)
        if is_art and event.barrier_value and event.barrier_duration:
            barrier = f"<b>{number(event.barrier_value)} de Barreira</b>"
            when = turns_paren(event.barrier_duration)
            extra.append(
                f"recebeu {barrier} {when}"
                if target is actor
                else f"concedeu {barrier} {when} a {target_name}"
            )
            barrier_done = True
        if is_art and event.effective_healing and action.heal_coefficient:
            heal = f"<b>{number(event.effective_healing)} de HP</b>"
            extra.append(
                f"recuperou {heal}" if target is actor else f"curou {target_name} em {heal}"
            )
            heal_done = True
        lead = "☄️" if prepared else icon
        if extra:
            first = used if used else ""
            lines.append(f"{lead} {actor_name} {first}{_join(extra)}{origin if not used else ''}.")
        elif used:
            revived = _revived_name(state, event, actor)
            if revived:
                lines.append(
                    f"{lead} {actor_name} usou <b>{escape(action_name)}</b> e reergueu "
                    f"<b>{revived}</b>."
                )
            else:
                lines.append(f"{lead} {actor_name} usou <b>{escape(action_name)}</b>.")
        if is_art:
            spent = _class_resource_update_line(state, event, viewer_key)
            if spent:
                lines.append(spent)
    elif event.action.startswith("consumable:"):
        consumable = _consumable_duel_line(state, event, actor_name, target_name, number)
        lines.append(consumable)
        barrier_done = True
    else:
        lines.append(event_line(state, event, viewer_key=viewer_key, compact=True))
        if clauses:
            lines.append(f"✨ {actor_name} {_join(clauses)}{origin}.")
    if (
        event.barrier_value
        and event.barrier_duration
        and not barrier_done
        and not event.action.startswith("consumable:")
    ):
        lines.append(
            f"🔰 {target_name} recebeu <b>{number(event.barrier_value)} de Barreira</b> "
            f"{turns_paren(event.barrier_duration)}."
        )
    # Vampirismo (Fome Hemária e ações de criatura): a cura vem junto do golpe.
    stolen = event.healed - event.effective_healing
    if (is_art or plain_attack) and stolen > 0:
        lines.append(f"🩸 {actor_name} recuperou <b>{number(stolen)} de HP</b>.")
    if (
        event.effective_healing
        and action is not None
        and action.heal_coefficient
        and not heal_done
    ):
        lines.append(
            f"❤️‍🩹 {target_name} recuperou <b>{number(event.effective_healing)} de HP</b>."
        )
    if event.aim_gained > 0 and (
        "vigia.mira_gerada" in event.path_triggers
        or "rastreador.mira_gerada" in event.path_triggers
    ):
        noun = "carga" if event.aim_gained == 1 else "cargas"
        lines.append(f"🎯 {actor_name} ganhou <b>{event.aim_gained} {noun} de Mira</b>.")
    if "tecelao.trama_gerada" in event.path_triggers:
        trama = actor.path_state.get("trama_state")
        if isinstance(trama, dict) and int(trama.get("remaining", 0)) > 0:
            lines.append(
                f"🪄 {actor_name} recebeu <b>Trama</b> {turns_paren(int(trama['remaining']))}."
            )
    if "errante.brecha_gerada" in event.path_triggers:
        brecha = actor.path_state.get("errante_brecha")
        if isinstance(brecha, dict) and int(brecha.get("remaining", 0)) > 0:
            lines.append(
                f"🔪 {actor_name} abriu uma <b>Brecha</b> em {target_name} "
                f"{turns_paren(int(brecha['remaining']))}."
            )
    if "luminar.fulgor_gerado" in event.path_triggers:
        luminar = actor.path_state.get("luminar_state")
        if isinstance(luminar, dict) and int(luminar.get("remaining", 0)) > 0:
            lines.append(
                f"☀️ {actor_name} recebeu <b>Fulgor</b> {turns_paren(int(luminar['remaining']))}."
            )
    for trigger, key, label in (
        ("oraculo.pressagio_offensive_criado", "omen_offensive", "Presságio Ofensivo"),
        ("oraculo.pressagio_defensive_criado", "omen_defensive", "Presságio Defensivo"),
    ):
        if trigger in event.path_triggers:
            marks = actor.path_state.get(key, {})
            mark = marks.get(target.id) if isinstance(marks, dict) else None
            if isinstance(mark, dict) and int(mark.get("remaining", 0)) > 0:
                lines.append(
                    f"🔮 {actor_name} recebeu <b>{label}</b> "
                    f"{turns_paren(int(mark['remaining']))}."
                )
    if (
        event.action == "defend"
        and actor.character_class == "sentinela"
        and actor.retaliation_charges > 0
        and actor.retaliation_remaining > 0
    ):
        lines.append(
            f"🗡️ {actor_name} recebeu <b>Retaliação</b> "
            f"{turns_paren(actor.retaliation_remaining)}."
        )
    # Golpe avisado: abre ao Defender. Golpe comum: abre quando Defender o segura.
    opened = None
    if event.action == "defend" and event.response_to_prepared_action_instance_id:
        opened = actor_name
    elif (
        event.defender_prevented_damage > 0
        and not event.prepared_resolution
        and target.character_class
        and target.hp > 0
    ):
        opened = target_name
    if opened is not None:
        lines.append(
            f"💢 {opened} abriu um <b>Contra-ataque</b>: o próximo golpe sai "
            f"{percent(contra_ataque_bonus(state.pvp_mode) * 100)}% mais forte."
        )
    return lines
