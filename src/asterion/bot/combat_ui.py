"""Combat HUD reconstructed exclusively from a persisted backend view."""

import base64
from dataclasses import replace
from decimal import Decimal, localcontext
from html import escape, unescape
from uuid import UUID

from aiogram.filters.callback_data import CallbackData
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.prologue import CombatView
from asterion.bot.asset_catalog import (
    with_boss_transformation_art,
    with_creature_art,
    with_dungeon_creature_art,
)
from asterion.bot.creation_ui import COPY, Screen
from asterion.bot.creature_trait_texts import creature_trait_narrations
from asterion.bot.item_lines import consumable_effect
from asterion.bot.prologue_ui import (
    _prologue_card,
    art_label,
    class_emoji,
)
from asterion.bot.road_combat_text import (
    fill_local,
    road_creature_text_for_name,
    road_narrations_for_name,
)
from asterion.domain.combat import (
    FLEE_ACTION,
    Combat,
    CombatConsumableOption,
    CombatEvent,
    action_target_ids,
    active_art_entries,
    active_player_key,
    allowed_actions,
    consumable_effect_options,
    contra_ataque_ready,
    player_actions_for,
    turn_seconds_left,
)
from asterion.domain.consumables import (
    BLINDING_ASH_ATTACK,
    BOSS_THROWN_FACTOR,
    CONSUMABLE_CATALOG,
    DUEL_GUARD,
    GAG_TURNS,
    GUARD_BREAK_DEFENSE,
    HUNT_OIL_BONUS,
    ConsumableFamily,
    definition,
    percent,
)
from asterion.domain.item_descriptions import DOT_NAMES
from asterion.domain.item_names import consumable_emoji, consumable_short_name
from asterion.domain.prologue import REWARD_XP
from asterion.domain.rounding import game_ceil


class CombatCallback(CallbackData, prefix="fight"):
    activity: str
    version: int
    action: str

    @property
    def activity_id(self) -> UUID:
        return UUID(hex=self.activity)


class TargetCombatCallback(CallbackData, prefix="gt"):
    """Luta em Grupo com vários inimigos: o botão leva o alvo."""

    activity: str
    version: int
    action: str
    target: int

    @property
    def activity_id(self) -> UUID:
        return UUID(hex=self.activity)


class PvpCombatCallback(CallbackData, prefix="pv"):
    activity: str
    version: str
    action: str
    target: str

    @classmethod
    def for_intent(cls, activity_id: UUID, version: int, action_index: int, target: str):
        return cls(
            activity=activity_id.hex,
            version=_base36(version),
            action=_base36(action_index),
            target=target,
        )

    @property
    def combat_version(self) -> int:
        return _from_base36(self.version)

    @property
    def action_index(self) -> int:
        return _from_base36(self.action)


class OathCombatCallback(PvpCombatCallback, prefix="oa"):
    pass


class ExpeditionCombatCallback(PvpCombatCallback, prefix="xa"):
    """Same payload as a PvP intent, for the Expedição boss."""


class WorldEventCombatCallback(PvpCombatCallback, prefix="we"):
    """Same payload as a PvP intent, for the Event router."""


class GuildBattleCombatCallback(PvpCombatCallback, prefix="gbf"):
    """Same payload as a PvP intent, for the Batalha de Guildas router."""


class CampaignCombatCallback(CallbackData, prefix="cc"):
    activity: str
    version: str
    action: str
    target: str

    @classmethod
    def for_intent(cls, activity_id: UUID, version: int, action_index: int, target: str):
        return cls(
            activity=activity_id.hex,
            version=_base36(version),
            action=_base36(action_index),
            target=target,
        )

    @property
    def activity_id(self) -> UUID:
        return UUID(hex=self.activity)

    @property
    def combat_version(self) -> int:
        return _from_base36(self.version)

    @property
    def action_index(self) -> int:
        return _from_base36(self.action)


class VarzeasSoloCombatCallback(CallbackData, prefix="vsc"):
    activity: str
    version: str
    action: str
    target: str

    @classmethod
    def for_intent(cls, activity_id: UUID, version: int, action_index: int, target: str):
        return cls(
            activity=activity_id.hex,
            version=_base36(version),
            action=_base36(action_index),
            target=target,
        )

    @property
    def activity_id(self) -> UUID:
        return UUID(hex=self.activity)

    @property
    def combat_version(self) -> int:
        return _from_base36(self.version)

    @property
    def action_index(self) -> int:
        return _from_base36(self.action)


class AltosSoloCombatCallback(CallbackData, prefix="asc"):
    activity: str
    version: str
    action: str
    target: str

    @classmethod
    def for_intent(cls, activity_id: UUID, version: int, action_index: int, target: str):
        return cls(
            activity=activity_id.hex,
            version=_base36(version),
            action=_base36(action_index),
            target=target,
        )

    @property
    def activity_id(self) -> UUID:
        return UUID(hex=self.activity)

    @property
    def combat_version(self) -> int:
        return _from_base36(self.version)

    @property
    def action_index(self) -> int:
        return _from_base36(self.action)


class ChronicleCombatCallback(CallbackData, prefix="crf"):
    activity: str
    version: int
    action: str

    @property
    def activity_id(self) -> UUID:
        return UUID(hex=self.activity)


class ChronicleIntentCallback(CampaignCombatCallback, prefix="cri"):
    """An Encontro with a target choice: a Chefe with its add, or a Group fight."""


class DungeonCombatCallback(CallbackData, prefix="df"):
    run: str
    activity: str
    version: str
    action: str
    target: str

    @classmethod
    def for_intent(
        cls, run_id: UUID, activity_id: UUID, version: int, action_index: int, target: str
    ):
        return cls(
            run=run_id.hex[:16],
            activity=_uuid_token(activity_id),
            version=_base36(version),
            action=_base36(action_index),
            target=target,
        )

    @property
    def activity_id(self) -> UUID:
        return _uuid_from_token(self.activity)

    @property
    def combat_version(self) -> int:
        return _from_base36(self.version)

    @property
    def action_index(self) -> int:
        return _from_base36(self.action)

    @property
    def target_index(self) -> int | None:
        if self.target in {"x", "s", "b"}:
            return None
        return _from_base36(self.target[1:] if self.target.startswith("d") else self.target)


class ClassTrialActionCallback(CallbackData, prefix="trialact"):
    attempt: str
    version: str
    action: str
    target: str

    @classmethod
    def for_intent(
        cls, attempt_id: UUID, version: int, action_index: int, target: str
    ):
        # Action/target indexes decode only against this persisted attempt/version.
        return cls(
            attempt=_uuid_token(attempt_id),
            version=_base36(version),
            action=_base36(action_index),
            target=target,
        )

    @property
    def attempt_id(self) -> UUID:
        return _uuid_from_token(self.attempt)

    @property
    def combat_version(self) -> int:
        return _from_base36(self.version)

    @property
    def action_index(self) -> int:
        return _from_base36(self.action)

    @property
    def target_index(self) -> int | None:
        if self.target in {"x", "s", "b"}:
            return None
        token = self.target[1:] if self.target.startswith("d") else self.target
        return _from_base36(token)

    @property
    def direct_target(self) -> bool:
        return self.target.startswith("d")


_CONSUMABLE_CALLBACK_KEYS = {
    "consumable.heal": "H",
    "consumable.purification": "P",
    "consumable.antidote.tdo.i": "A",
    "consumable.vigor.tdo.i": "V",
    "consumable.heal.vde.ii": "h",
    "consumable.purification.vde.ii": "p",
    "consumable.antidote.vde.ii": "a",
    "consumable.vigor.vde.ii": "v",
    "consumable.protection.vde.ii": "B",
    "consumable.dispeller.vde.ii": "D",
    "consumable.warding.nareth.iii": "R",
    # Regional healing/purification items are explicitly allowlisted too;
    # compact tokens keep Telegram callback payloads within its size limit.
    "consumable.heal.nareth.iii": "N",
    "consumable.purification.nareth.iii": "n",
    "consumable.heal.altos.v": "Z",
    "consumable.heal.confins.vi": "Y",
    "consumable.heal.varzeas.iv": "W",
    "consumable.purification.varzeas.iv": "w",
    "consumable.antidote.nareth.iii": "an",
    "consumable.protection.nareth.iii": "pn",
    "consumable.dispeller.nareth.iii": "dn",
    "consumable.antidote.varzeas.iv": "av",
    "consumable.protection.varzeas.iv": "pv",
    "consumable.dispeller.varzeas.iv": "dv",
    "consumable.warding.varzeas.iv": "rv",
    "consumable.purification.altos.v": "p5",
    "consumable.antidote.altos.v": "a5",
    "consumable.protection.altos.v": "b5",
    "consumable.dispeller.altos.v": "d5",
    "consumable.warding.altos.v": "r5",
    "consumable.purification.confins.vi": "p6",
    "consumable.antidote.confins.vi": "a6",
    "consumable.protection.confins.vi": "b6",
    "consumable.dispeller.confins.vi": "d6",
    "consumable.warding.confins.vi": "r6",
    # Misturas, óleos e arremessáveis: letra do tipo + número do Grau (``M1`` ... ``Z6``).
    **{
        f"consumable.{code}.{region}": f"{letter}{grade}"
        for letter, code in zip(
            "EFGIJKLMOQSTUXjkm",
            (
                "blood_stone",
                "dew",
                "war",
                "purity",
                "fury",
                "last_breath",
                "oil_bleed",
                "oil_poison",
                "oil_burn",
                "bomb_bleed",
                "bomb_poison",
                "bomb_burn",
                "guard_break",
                "blinding_ash",
                "hunt_oil",
                "duel",
                "gag",
            ),
            strict=True,
        )
        for grade, region in enumerate(
            ("tdo.i", "vde.ii", "nareth.iii", "varzeas.iv", "altos.v", "confins.vi"), start=1
        )
    },
    # Misturas de 2027-01-01 (Vento, Olhar e Muralha).
    **{
        f"consumable.{code}.{region}": f"{letter}{grade}"
        for letter, code in zip("nqsw", ("wind", "gaze", "wall", "colossus"), strict=True)
        for grade, region in enumerate(
            ("tdo.i", "vde.ii", "nareth.iii", "varzeas.iv", "altos.v", "confins.vi"), start=1
        )
    },
    # Grande Mistura: letra do par + número do Grau.
    **{
        item.id: f"{'ABCDHNPRVWYZce'[index % 14]}{item.grade}"
        for index, item in enumerate(item for item in CONSUMABLE_CATALOG.values() if item.parts)
    },
}
_CONSUMABLE_CALLBACK_IDS = {key: item_id for item_id, key in _CONSUMABLE_CALLBACK_KEYS.items()}


def _base36(value: int) -> str:
    digits = "0123456789abcdefghijklmnopqrstuvwxyz"
    if value == 0:
        return "0"
    result = ""
    while value:
        value, remainder = divmod(value, 36)
        result = digits[remainder] + result
    return result


def _from_base36(value: str) -> int:
    return int(value, 36)


def _uuid_token(value: UUID) -> str:
    return base64.urlsafe_b64encode(value.bytes).decode("ascii").rstrip("=")


def _uuid_from_token(value: str) -> UUID:
    return UUID(bytes=base64.urlsafe_b64decode(value + "=" * (-len(value) % 4)))


def _text_token(value: str) -> str:
    return base64.urlsafe_b64encode(value.encode("utf-8")).decode("ascii").rstrip("=")


def _text_from_token(value: str) -> str:
    return base64.urlsafe_b64decode(value + "=" * (-len(value) % 4)).decode("utf-8")


def class_trial_target_ids(
    state: Combat, action_id: str, *, actor_key: str | None = None
) -> tuple[str, ...]:
    actor_key = actor_key or active_player_key(state) or "player"
    action = player_actions_for(state, actor_key).get(action_id)
    if action is None or action.target_mode in {"self", "all_opponents", "all_allies"}:
        return ()
    return action_target_ids(state, action_id, actor_key=actor_key)


def _art_order(action_id: str) -> tuple[int, str]:
    """Ordem das Artes igual à do snapshot lido do banco (JSONB: tamanho, depois nome).

    O botão guarda o índice da Arte. Sem ordem fixa, o combate recém-criado e o relido
    do banco numeram diferente, e o toque usa outra Arte.
    """
    return len(action_id), action_id


def class_trial_action_ids(
    state: Combat, *, actor_key: str | None = None
) -> tuple[str, ...]:
    actor_key = actor_key or active_player_key(state) or "player"
    available = []
    for action_id in allowed_actions(state, actor_key):
        if action_id == "defend":
            available.append(action_id)
            continue
        action = player_actions_for(state, actor_key).get(action_id)
        if action is None:
            continue
        all_targets = action_target_ids(state, action_id, actor_key=actor_key)
        if all_targets:
            available.append(action_id)
    return tuple(sorted(available, key=_art_order))


class CombatConsumableCallback(CallbackData, prefix="cu"):
    activity: str
    version: str
    item: str
    target: str
    effect: str

    @classmethod
    def for_option(cls, activity_id: UUID, version: int, option: CombatConsumableOption):
        item = _CONSUMABLE_CALLBACK_KEYS[option.item_id]
        return cls(
            activity=_uuid_token(activity_id),
            version=_base36(version),
            item=item,
            target=_text_token(option.target_id),
            effect=option.effect_id or "-",
        )

    @property
    def activity_id(self) -> UUID:
        return _uuid_from_token(self.activity)

    @property
    def state_version(self) -> int:
        return _from_base36(self.version)

    @property
    def item_id(self) -> str:
        return _CONSUMABLE_CALLBACK_IDS[self.item]

    @property
    def target_id(self) -> str:
        return _text_from_token(self.target)

    @property
    def effect_id(self) -> str | None:
        return None if self.effect == "-" else self.effect


class CombatConsumableFlowCallback(CallbackData, prefix="cf"):
    activity: str
    version: str
    step: str
    item: str
    target: str
    effect: str
    parent: str

    @classmethod
    def for_step(
        cls,
        activity_id: UUID,
        version: int,
        step: str,
        *,
        item_id: str | None = None,
        target_id: str | None = None,
        effect_id: str | None = None,
        parent: str | None = None,
    ):
        return cls(
            activity=_uuid_token(activity_id),
            version=_base36(version),
            step=step,
            item=_CONSUMABLE_CALLBACK_KEYS[item_id] if item_id is not None else "-",
            target=_text_token(target_id) if target_id is not None else "-",
            effect=_text_token(effect_id) if effect_id is not None else "-",
            parent={"combat": "c", "items": "i", "targets": "t"}.get(parent, "-"),
        )

    @property
    def activity_id(self) -> UUID:
        return _uuid_from_token(self.activity)

    @property
    def state_version(self) -> int:
        return _from_base36(self.version)

    @property
    def item_id(self) -> str | None:
        return _CONSUMABLE_CALLBACK_IDS.get(self.item)

    @property
    def target_id(self) -> str | None:
        return None if self.target == "-" else _text_from_token(self.target)

    @property
    def effect_id(self) -> str | None:
        return None if self.effect == "-" else _text_from_token(self.effect)

    @property
    def parent_screen(self) -> str | None:
        return {"c": "combat", "i": "items", "t": "targets"}.get(self.parent)


CONSUMABLES_PER_PAGE = 5
HISTORY_HEADING = "📜 <b>Histórico</b>"


def number(value: Decimal | int) -> str:
    return (
        format(value, "f").rstrip("0").rstrip(".")
        if isinstance(value, Decimal) and value % 1
        else str(int(value))
    )


def with_barrier(bar: str, barrier: Decimal | int, maximum: Decimal) -> str:
    """Barreira em 🟦 da direita para a esquerda: cobre primeiro a Vida que falta."""
    if barrier <= 0 or not maximum:
        return bar
    length = len(bar.replace("\ufe0f", ""))
    blue = min(length, max(1, game_ceil(Decimal(barrier) * length / Decimal(maximum))))
    return bar.replace("\ufe0f", "")[: length - int(blue)] + "🟦" * int(blue)


def hp_bar(
    current: Decimal, maximum: Decimal, *, color: str = "🟩", barrier: Decimal | int = 0
) -> str:
    with localcontext() as ctx:
        ctx.prec = 50
        filled = min(10, max(0, int(current * 10 / maximum))) if maximum else 0
        return with_barrier(color * filled + "⬜" * (10 - filled), barrier, maximum)


def _consumable_item_ids(view: CombatView) -> tuple[str, ...]:
    available = {option.item_id for option in view.consumable_options}
    return tuple(item_id for item_id in CONSUMABLE_CATALOG if item_id in available)


def _consumable_summary(item_id: str) -> str:
    item = definition(item_id)
    if item is None:
        return ""
    heal = percent(item.heal_fraction)
    dispels, wards = item.dispel_count, item.ward_charges
    return {
        ConsumableFamily.HEALING: f"❤️ Recupera {heal} do HP Máximo",
        ConsumableFamily.PURIFICATION: f"✨ Remove 1 Efeito Negativo e cura {heal}",
        ConsumableFamily.ANTIDOTE: f"☣️ Remove 1 DoT inteiro e cura {heal}",
        ConsumableFamily.PROTECTION: (
            f"🔰 Barreira {percent(item.barrier_fraction)} do HP Máximo (2T)"
        ),
        ConsumableFamily.COLOSSUS: (
            f"🗿 Barreira {percent(item.barrier_fraction)} do HP Máximo (3T)"
        ),
        ConsumableFamily.DISPELLER: (
            f"💨 Remove até {dispels} Efeitos Positivos do inimigo"
            if dispels > 1
            else "💨 Remove 1 Efeito Positivo do inimigo"
        ),
        ConsumableFamily.WARDING: (
            f"🛡️ Bloqueia {wards} Efeitos Negativos (2T)"
            if wards > 1
            else "🛡️ Bloqueia 1º Efeito Negativo (2T)"
        ),
    }.get(item.family) or " ".join(consumable_effect(item_id))


def consumable_block(item_id: str, name: str, quantity: int) -> str:
    """Item da lista: emoji + nome curto, efeito e quantidade (como o Pedro definiu)."""
    emoji = consumable_emoji(name)
    return "\n".join(
        part
        for part in (
            f"{emoji} <b>{escape(consumable_short_name(name))}</b>",
            _consumable_summary(item_id),
            f"🎒 <b>Cinto</b> · <code>{quantity}</code>",
        )
        if part
    )


# Resumo de uma linha por Consumível (o Flagelo usa o mesmo texto do Desbravar).
consumable_summary = _consumable_summary


def _numeric_rows(buttons: list[InlineKeyboardButton]) -> list[list[InlineKeyboardButton]]:
    return [[button] for button in buttons]


def _choice_name_and_state(
    state: Combat, item_id: str, target_id: str, effect_id: str
) -> tuple[str, str]:
    selections = dict(
        consumable_effect_options(state, item_id, target_id=target_id)
    )
    selection = selections.get(effect_id, "")
    name = _effect_display_name(state, target_id, selection)
    if selection.startswith("dot:"):
        dots = state.dot_states.get(target_id, ())
        selected = next(
            (
                dot
                for index, dot in enumerate(dots)
                if (dot.instance_id or f"d{index + 1:x}") == effect_id
            ),
            None,
        )
        if selected is not None and selected.stacks > 1:
            return name, f"{selected.stacks} Acúmulos · {selected.remaining}T"
        return name, f"{selected.remaining}T" if selected is not None else ""
    fighter = state.fighters.get(target_id)
    effects = fighter.effects if fighter is not None else ()
    selected = next(
        (
            effect
            for index, effect in enumerate(effects)
            if (effect.instance_id or f"e{index + 1:x}") == effect_id
        ),
        None,
    )
    if selected is None:
        return name, ""
    if selected.stackable and selected.stacks > 1:
        return name, f"{selected.stacks} Acúmulos · {selected.remaining}T"
    return name, f"{selected.remaining}T"


def consumable_choice_name(state: Combat, item_id: str, target_id: str, effect_id: str) -> str:
    """Nome do efeito que o frasco vai tirar, sem marcação (vai no texto de um botão)."""
    return unescape(_choice_name_and_state(state, item_id, target_id, effect_id)[0])


# Efeitos deixados por frascos (não vêm de nenhuma Arte).
_FLASK_EFFECT_NAMES = {
    "consumable.mistura.attack": "ATQ da Mistura",
    "consumable.mistura.defense": "DEF da Mistura",
    "consumable.orvalho": "Orvalho",
    "consumable.quebra_guarda": "Quebra-Guarda",
    "consumable.cinza_cegante": "Cinza Cegante",
    "consumable.tonico_duelo": "Tônico de Duelo",
    "consumable.mordaca": "Mordaça",
}


def _effect_display_name(state: Combat, target_id: str, selection: str) -> str:
    if selection.startswith("dot:"):
        return escape(
            {
                "dot:poison": "Veneno",
                "dot:bleed": "Sangramento",
                "dot:burn": "Queimadura",
            }.get(selection, "Dano ao Longo do Tempo")
        )
    effect_id = selection.removeprefix("effect:")
    if effect_id in _FLASK_EFFECT_NAMES:
        return _FLASK_EFFECT_NAMES[effect_id]
    actions = state.enemy_actions if target_id != "player" else state.player_actions
    action = actions.get(effect_id)
    if action is None and state.pvp_mode:
        # Entre jogadores o efeito pode vir das Artes de qualquer lutador.
        action = next(
            (
                found
                for key in state.fighters
                if (found := player_actions_for(state, key).get(effect_id)) is not None
            ),
            None,
        )
    return escape(action.name if action is not None else "Efeito")


def _render_consumable_selection(view: CombatView) -> Screen:
    state = view.combat
    screen = view.consumable_screen
    rows: list[list[InlineKeyboardButton]] = []
    lines: list[str] = []

    if screen == "items":
        item_ids = _consumable_item_ids(view)
        # 5 itens por página; sem o campo de página (outros contextos), mostra todos.
        paged = hasattr(view, "consumable_page")
        pages = max(1, -(-len(item_ids) // CONSUMABLES_PER_PAGE)) if paged else 1
        page = min(max(int(getattr(view, "consumable_page", 0) or 0), 0), pages - 1)
        if paged:
            item_ids = item_ids[page * CONSUMABLES_PER_PAGE : (page + 1) * CONSUMABLES_PER_PAGE]
        lines = [
            "🧪 <b>Consumíveis</b>",
            "",
            "<i>Escolha o frasco que vai usar agora. Cada um gasta a sua ação, e só vale o "
            "que está no seu Cinto.</i>",
            "",
            *([f"📄 <b>Página</b> · <code>{page + 1}/{pages}</code>", ""] if pages > 1 else []),
        ]
        if view.consumable_notice:
            lines.extend([escape(view.consumable_notice), ""])
        quantities = dict(view.consumable_quantities)
        for item_id in item_ids:
            item = definition(item_id)
            assert item is not None
            emoji = consumable_emoji(item.name)
            lines.extend([consumable_block(item_id, item.name, quantities.get(item_id, 0)), ""])
            # Um botão por linha, com o nome completo e o emoji do item.
            rows.append(
                [
                    InlineKeyboardButton(
                        text=f"{emoji} {consumable_short_name(item.name)}",
                        callback_data=CombatConsumableFlowCallback.for_step(
                            view.activity_id,
                            state.version,
                            "i",
                            item_id=item_id,
                        ).pack(),
                    )
                ]
            )
        if pages > 1:
            nav = []
            if page > 0:
                nav.append(
                    InlineKeyboardButton(
                        text="⬅️ Anterior",
                        callback_data=CombatConsumableFlowCallback.for_step(
                            view.activity_id, state.version, "o", effect_id=str(page - 1)
                        ).pack(),
                    )
                )
            if page < pages - 1:
                nav.append(
                    InlineKeyboardButton(
                        text="Próxima ➡️",
                        callback_data=CombatConsumableFlowCallback.for_step(
                            view.activity_id, state.version, "o", effect_id=str(page + 1)
                        ).pack(),
                    )
                )
            rows.append(nav)
        rows.append(
            [
                InlineKeyboardButton(
                    text="↩️ Retornar",
                    callback_data=CombatConsumableFlowCallback.for_step(
                        view.activity_id, state.version, "b", parent="combat"
                    ).pack(),
                )
            ]
        )
    elif screen == "targets":
        item_id = view.selected_consumable_id or ""
        item = definition(item_id)
        item_name = escape(item.name if item is not None else "Dissipador")
        dispels = item is None or item.family == ConsumableFamily.DISPELLER
        lines = [
            f"✨ <i>O {item_name} pulsa na sua mão, pronto para desfazer. Escolha em quem "
            "os efeitos serão arrancados.</i>"
            if dispels
            else f"{consumable_emoji(item.name)} <i>Você tira {item_name} do cinto e mede a "
            "distância. Escolha em quem ele vai quebrar.</i>",
            "",
        ]
        target_counts: dict[str, int] = {}
        for option in view.consumable_options:
            if option.item_id == item_id:
                target_counts[option.target_id] = target_counts.get(option.target_id, 0) + 1
        target_buttons = []
        for target_id, count in target_counts.items():
            target = state.fighters.get(target_id)
            if target is None:
                continue
            if dispels:
                lines.extend(
                    [
                        f"🐺 {escape(target.name)}",
                        f"Efeitos Removíveis · {count}",
                        "",
                    ]
                )
            else:
                from asterion.bot import combat_duel_hud as duel

                viewer = active_player_key(state) or "player"
                lines.extend(
                    [
                        *duel.fighter_card(state, target_id, viewer, icon="🐺", with_effects=True),
                        "",
                    ]
                )
            target_buttons.append(
                InlineKeyboardButton(
                    text=target.name,
                    callback_data=CombatConsumableFlowCallback.for_step(
                        view.activity_id,
                        state.version,
                        "t",
                        item_id=item_id,
                        target_id=target_id,
                    ).pack(),
                )
            )
        rows.extend(_numeric_rows(target_buttons))
        rows.append(
            [
                InlineKeyboardButton(
                    text="← Consumíveis",
                    callback_data=CombatConsumableFlowCallback.for_step(
                        view.activity_id,
                        state.version,
                        "b",
                        item_id=item_id,
                        parent="items",
                    ).pack(),
                )
            ]
        )
    else:
        item_id = view.selected_consumable_id or ""
        target_id = view.selected_target_id or "player"
        item = definition(item_id)
        family = item.family if item is not None else None
        title = (
            "✨ Dissipador · Escolha o Efeito"
            if family == ConsumableFamily.DISPELLER
            else "☣️ Antídoto · Escolha o DoT"
            if family == ConsumableFamily.ANTIDOTE
            else "🕊️ Mistura de Pureza · Escolha o Efeito Negativo"
            if family == ConsumableFamily.PURITY
            else "✨ Purificação · Escolha o Efeito Negativo"
        )
        lines = [title, ""]
        target = state.fighters.get(target_id)
        if family == ConsumableFamily.DISPELLER and target is not None:
            lines.extend([f"🐺 {escape(target.name)}", ""])
        choices = []
        for option in view.consumable_options:
            if (
                option.item_id == item_id
                and option.target_id == target_id
                and option.effect_id is not None
            ):
                if all(existing.effect_id != option.effect_id for existing in choices):
                    choices.append(option)
        effect_buttons = []
        for option in choices:
            effect_name, state_label = _choice_name_and_state(
                state, item_id, target_id, option.effect_id or ""
            )
            icon = "🟢" if family == ConsumableFamily.DISPELLER else "🔻"
            detail = f" · {state_label}" if state_label else ""
            lines.extend([f"{icon} {effect_name}{detail}", ""])
            effect_buttons.append(
                InlineKeyboardButton(
                    text=effect_name,
                    callback_data=CombatConsumableFlowCallback.for_step(
                        view.activity_id,
                        state.version,
                        "e",
                        item_id=item_id,
                        target_id=target_id,
                        effect_id=option.effect_id,
                        parent=view.selection_parent,
                    ).pack(),
                )
            )
        rows.extend(_numeric_rows(effect_buttons))
        back_to_targets = view.selection_parent == "targets"
        rows.append(
            [
                InlineKeyboardButton(
                    text="← Alvos" if back_to_targets else "← Consumíveis",
                    callback_data=CombatConsumableFlowCallback.for_step(
                        view.activity_id,
                        state.version,
                        "b",
                        item_id=item_id,
                        target_id=target_id if back_to_targets else None,
                        parent="targets" if back_to_targets else "items",
                    ).pack(),
                )
            ]
        )
    keyboard = InlineKeyboardMarkup(inline_keyboard=rows)
    return Screen("\n".join(lines).rstrip(), view.context, keyboard, "HTML")


def _fighter_for_event(state: Combat, identifier: str | None):
    if not identifier:
        return None
    if identifier in state.fighters:
        return state.fighters[identifier]
    return next(
        (fighter for fighter in state.fighters.values() if fighter.id == identifier),
        None,
    )


def _class_resource_update_line(
    state: Combat,
    event: CombatEvent,
    viewer_key: str | None,
) -> str:
    """v1.23: sempre vazio. O gasto de Trama, Mira, Presságio etc. já aparece nos stacks
    do topo da tela, então o Histórico não repete ("Trama: 1 instância(s) consumida(s)")
    em nenhum combate. Mantida para os chamadores não mudarem."""
    return ""


def _enemy_acted_before(state: Combat, event: CombatEvent, side: str) -> bool:
    """True se alguém do outro lado já agiu (golpe, habilidade) antes deste evento, na
    mesma rodada. Espera do motor e eventos internos não contam."""
    for other in state.events:
        if (
            other.round != event.round
            or other.sequence >= event.sequence
            or other.internal
            or other.action in {"hold", "defend"}
            or other.action.startswith("dot:")
        ):
            continue
        key = next(
            (
                k
                for k, fighter in state.fighters.items()
                if fighter.id == (other.actor_entity_id or other.actor) or k == other.actor
            ),
            None,
        )
        if key is not None and _fighter_side(state, key) != side:
            return True
    return False


def _defend_outcome(state: Combat, event: CombatEvent, actor, side: str) -> str | None:
    """O que a defesa virou no log.

    Um número (texto): dano evitado pelo golpe que a defesa já pegou (a defesa foi usada).
    ``"enemy_acted_first"``: o inimigo já agiu antes na rodada e ainda não bateu de novo,
    então a defesa vale para a próxima ação dele.
    ``"waiting"``: o inimigo ainda não agiu depois da defesa.
    """
    mine = {actor.id} | {k for k, f in state.fighters.items() if f is actor}
    for later in state.events:
        if later.sequence <= event.sequence or later.internal:
            continue
        if later.target in mine and later.target_defending:
            return str(later.defender_prevented_damage)
    if _enemy_acted_before(state, event, side):
        return "enemy_acted_first"
    return "waiting"


def event_line(
    state: Combat,
    event: CombatEvent,
    *,
    viewer_key: str | None = None,
    compact: bool = False,
) -> str:
    """Linha do Histórico. ``compact`` (molde 1x1) deixa efeitos/barreira/cura para as
    linhas próprias do HUD 1x1 e não repete anotações de classe no fim da linha."""
    actor = _fighter_for_event(
        state, event.actor_entity_id or event.actor
    )
    if actor is None:
        return "O combate continua."
    actor_key = next(
        (
            key
            for key, fighter in state.fighters.items()
            if fighter.id == (event.actor_entity_id or event.actor)
        ),
        event.actor,
    )
    actor_name = fighter_label(state, actor)
    if event.action.startswith("prepare:"):
        # Só existe evento de preparação quando o domínio guardou a Ação Preparada
        # (alvo, janela de resposta e resolução posterior). O nome da Arte não é exposto
        # em nenhum Histórico (nem nas telas de missão/chefe).
        target = _fighter_for_event(state, event.target)
        # Só mostra o alvo quando há mais de um lutador possível (1x1 não mostra).
        target_part = (
            f" contra {fighter_label(state, target)}"
            if target is not None and len(state.fighters) > 2
            else ""
        )
        from asterion.bot.dungeon_texts import creature_own_emoji

        own = creature_own_emoji(actor)
        art = state.enemy_actions.get(event.action.removeprefix("prepare:"))
        if own and art is not None and getattr(art, "name", ""):
            # v1.22: a criatura usa o próprio emoji e o Histórico cita a habilidade.
            return f"{own} {actor_name} prepara um golpe pesado{target_part}."
        return f"☄️ {actor_name} prepara um golpe pesado{target_part}."
    if event.action == "defend":
        # O inimigo já agiu nesta rodada (era mais rápido): a defesa não pegou esse golpe e
        # vale só para a próxima ação dele, até o começo do próximo turno do jogador.
        outcome = _defend_outcome(state, event, actor, _fighter_side(state, actor_key))
        if outcome == "enemy_acted_first":
            return f"🛡️ {actor_name} vai se defender até o próximo turno."
        if outcome != "waiting":
            # O dano evitado aparece no golpe do inimigo; aqui só diz que defendeu.
            return f"🛡️ {actor_name} se defendeu."
        return f"🛡️ {actor_name} vai se defender até o próximo turno."
    if event.action == "hold":
        side = _fighter_side(state, actor_key) if actor_key else event.actor
        if side != "player":
            # Espera do motor sem consequência mecânica: não vira ruído no Histórico
            # (nada de "aguarda" opaco).
            return ""
        return f"⏳ {actor_name} perdeu a oportunidade."
    if event.action == "resguardo:block":
        effect = _effect_label(state, event.effect_id, target_id=event.target)
        target = _fighter_for_event(state, event.target)
        target_name = fighter_label(state, target or actor)
        return f"🛡️ {target_name} bloqueou <b>{effect}</b> com Resguardo."
    if event.action.startswith("consumable:"):
        return _consumable_event_line(state, event, actor_name, compact=compact)
    actions = state.player_actions if event.actor == "player" else state.enemy_actions
    action = actions.get(event.action)
    if action is None:
        if event.action.startswith("dot:"):
            dot = {
                "dot:poison": "Veneno",
                "dot:bleed": "Sangramento",
                "dot:burn": "Queimadura",
            }.get(event.action, "Dano contínuo")
            line = f"☣️ {actor_name} sofre <b>{dot}</b>."
        else:
            line = f"✨ {actor_name} age no combate."
        removal = _action_effect_removal_line(state, event)
        return f"{line}{' ' + removal if removal else ''}"
    target = _fighter_for_event(state, event.target) or actor
    target_name = fighter_label(state, target)
    if event.dodged:
        # Vários alvos: diz de quem era o golpe (o 1x1 usa a linha do HUD, sem nome).
        return f"⚡️ {target_name} esquivou do golpe de {actor_name}."
    if event.barrier_value and compact:
        return ""  # a Barreira tem linha própria no Histórico (sem o nome da Arte)
    if event.barrier_value:
        duration = (
            action.target_barrier_duration
            if action.target_barrier_coefficient
            and action.target_barrier_duration
            and (target.id != actor.id or action.target_mode in {"ally", "ally_or_self"})
            else action.self_barrier_duration
        )
        # O Histórico mostra o resultado, nunca o nome da Arte.
        if action.heal_coefficient:
            line = (
                f"✨ {actor_name} cura {target_name}. Cura efetiva · "
                f"<code>{number(event.effective_healing)}</code> HP. Barreira · "
                f"<code>{number(event.barrier_value)}</code> · ({duration})."
            )
        else:
            line = (
                f"🛡️ {actor_name} ergue uma Barreira "
                f"em {target_name}. Barreira · "
                f"<code>{number(event.barrier_value)}</code> · ({duration})."
            )
        update = _class_resource_update_line(state, event, viewer_key)
        return f"{line}{' ' + update if update else ''}"
    emoji = (
        "⚔️"
        if event.actor == "player" and event.action == "attack"
        else "🎴"
        if event.actor == "player"
        else "🐺"
    )
    if event.actor == "player" and event.action == "attack":
        if event.critical:
            line = f"💥 {actor_name} causou crítico <b>{number(event.damage)}!</b>"
        else:
            line = (
                f"⚔️ {actor_name} causou "
                f"<b>{number(event.damage)} de dano.</b>"
            )
    elif action.heal_coefficient and event.healed and compact:
        return ""  # a cura tem linha própria no Histórico
    elif action.heal_coefficient and event.healed:
        line = (
            f"❤️ {target_name} recuperou <b>{number(event.healed)} de HP</b>."
        )
    elif action.target_effects and not action.coefficient and compact:
        return ""  # os efeitos têm linhas próprias no Histórico
    elif action.target_effects and not action.coefficient:
        line = (
            f"✨ {actor_name} aplicou um efeito em {target_name} "
            "."
        )
    elif event.critical and compact:
        line = f"💥 {actor_name} causou crítico <b>{number(event.damage)}!</b>"
    elif event.critical:
        line = (
            f"💥 {actor_name} causou crítico <b>{number(event.damage)}</b> "
            f"em {target_name}!"
        )
    elif compact:
        line = f"{emoji} {actor_name} causou <b>{number(event.damage)} de dano.</b>"
    else:
        line = (
            f"{emoji} {actor_name} causou <b>{number(event.damage)} de dano</b> "
            f"em {target_name}."
        )
    # Golpes com dano já saíram como "causou crítico"; aqui sobra o que não tem dano.
    if event.critical and line and "causou crítico" not in line:
        line = "💥 " + line.split(" ", 1)[1]  # só o emoji marca o crítico
    if event.healed and not action.heal_coefficient:
        line += f" Cura <code>{number(event.healed)}</code>."
    if event.effect_id and not compact:
        effect_stat = event.applied_effect_stat or action.effect_stat or "attack"
        if event.applied_effect_stat:
            stat_label = {"attack": "ATQ", "defense": "DEF", "agility": "AGI"}.get(
                effect_stat, effect_stat.upper()
            )
            magnitude = event.applied_effect_magnitude
            duration = event.applied_effect_duration
            sign = "+" if event.applied_effect_kind == "buff" else "−"
            line += " " + _one_turn_bold(
                f"{target_name} recebe {sign}<code>{number(magnitude * 100)}% "
                f"{stat_label}</code> ({duration}).",
                duration,
            )
        elif action.attack_debuff:
            stat_label = {"attack": "ATQ", "defense": "DEF", "agility": "AGI"}.get(
                effect_stat, effect_stat.upper()
            )
            line += " " + _one_turn_bold(
                f"{target_name} recebe −<code>{number(action.attack_debuff * 100)}% "
                f"{stat_label}</code> ({action.duration}).",
                action.duration,
            )
        else:
            line += f" {target_name} recebe um efeito."
    if event.actor_effect_id and compact:
        if action.self_effect_kind == "buff":
            return ""  # o buff próprio tem linha própria no Histórico
    elif event.actor_effect_id:
        stat_label = {"attack": "ATQ", "defense": "DEF", "agility": "AGI"}.get(
            action.self_effect_stat or "attack",
            action.self_effect_stat or "ATQ",
        )
        magnitude = number(action.self_effect_magnitude * 100)
        duration = f"({action.self_effect_duration})"
        if action.self_effect_kind == "buff":
            line = _one_turn_bold(
                f"✨ {actor_name} eleva a própria "
                f"{stat_label} em <code>{magnitude}%</code> {duration}.",
                action.self_effect_duration,
            )
        else:
            line += (
                f" {actor_name} reduz a própria {stat_label} em "
                f"<code>{magnitude}%</code> {duration}."
            )
    if event.path_per_bonus > 0 and not compact:
        owner_key = next(
            (
                key
                for key, fighter in state.fighters.items()
                if fighter.id == (event.actor_entity_id or event.actor)
            ),
            None,
        )
        viewer_can_see = viewer_key is None or (
            owner_key is not None
            and viewer_key in state.fighters
            and _fighter_side(state, owner_key) == _fighter_side(state, viewer_key)
        )
        if viewer_can_see:
            line += f" PRE da ação · +{number(event.path_per_bonus)}%"
    if event.barrier_absorbed:
        line += f" Barreira absorve <code>{number(event.barrier_absorbed)}</code>."
    removal = _action_effect_removal_line(state, event)
    if removal:
        line += f" {removal}"
    update = _class_resource_update_line(state, event, viewer_key)
    if update:
        line += f" {update}"
    if (
        not compact
        and "luminar.fulgor_gerado" in event.path_triggers
        and viewer_key in state.fighters
        and _fighter_side(state, actor_key) == _fighter_side(state, viewer_key)
    ):
        luminar = actor.path_state.get("luminar_state")
        if (
            isinstance(luminar, dict)
            and luminar.get("kind") == "fulgor"
            and int(luminar.get("remaining", 0)) > 0
        ):
            line += (
                " ☀️ Fulgor gerado/renovado · "
                f"({int(luminar['remaining'])})."
            )
    if (
        not compact
        and "tecelao.trama_gerada" in event.path_triggers
        and viewer_key in state.fighters
    ):
        owner_key = next(
            (
                key
                for key, fighter in state.fighters.items()
                if fighter.id == (event.actor_entity_id or event.actor)
            ),
            None,
        )
        if (
            owner_key is not None
            and _fighter_side(state, owner_key) == _fighter_side(state, viewer_key)
        ):
                        line += " 🪄 <b>Trama</b> gerada."
    if (
        not compact
        and "errante.brecha_gerada" in event.path_triggers
        and viewer_key in state.fighters
    ):
        owner_key = next(
            (
                key
                for key, fighter in state.fighters.items()
                if fighter.id == (event.actor_entity_id or event.actor)
            ),
            None,
        )
        target = _fighter_for_event(state, event.target)
        if (
            owner_key is not None
            and target is not None
            and _fighter_side(state, owner_key) == _fighter_side(state, viewer_key)
        ):
            brecha = state.fighters[owner_key].path_state.get("errante_brecha")
            if isinstance(brecha, dict) and int(brecha.get("remaining", 0)) > 0:
                line += (
                    f" 🔪 Brecha aberta em {escape(target.name)} "
                    f"· ({int(brecha['remaining'])})."
                )
    if (
        not compact
        and "oraculo.pressagio_offensive_criado" in event.path_triggers
        and viewer_key in state.fighters
    ):
        owner_key = next(
            (
                key
                for key, fighter in state.fighters.items()
                if fighter.id == (event.actor_entity_id or event.actor)
            ),
            None,
        )
        target = _fighter_for_event(state, event.target)
        if (
            owner_key is not None
            and target is not None
            and _fighter_side(state, owner_key) == _fighter_side(state, viewer_key)
        ):
            marks = state.fighters[owner_key].path_state.get("omen_offensive", {})
            mark = marks.get(target.id) if isinstance(marks, dict) else None
            if isinstance(mark, dict) and int(mark.get("remaining", 0)) > 0:
                line += (
                    f" 🔮 Presságio Ofensivo gerado em {escape(target.name)} "
                    f"· ({int(mark['remaining'])})."
                )
    if (
        not compact
        and "oraculo.pressagio_defensive_criado" in event.path_triggers
        and viewer_key in state.fighters
    ):
        owner_key = next(
            (
                key
                for key, fighter in state.fighters.items()
                if fighter.id == (event.actor_entity_id or event.actor)
            ),
            None,
        )
        target = _fighter_for_event(state, event.target)
        if (
            owner_key is not None
            and target is not None
            and _fighter_side(state, owner_key) == _fighter_side(state, viewer_key)
        ):
            marks = state.fighters[owner_key].path_state.get("omen_defensive", {})
            mark = marks.get(target.id) if isinstance(marks, dict) else None
            if isinstance(mark, dict) and int(mark.get("remaining", 0)) > 0:
                line += (
                    f" 🔮 Presságio Defensivo gerado em {escape(target.name)} "
                    f"· ({int(mark['remaining'])})."
                )
    return line

_DOT_NAMES_PT = {"poison": "Veneno", "bleed": "Sangramento", "burn": "Queimadura"}


def _effect_label(state: Combat, effect_id: str, *, target_id: str) -> str:
    if effect_id.startswith("dot:"):
        return escape(
            {
                "dot:poison": "Veneno",
                "dot:bleed": "Sangramento",
                "dot:burn": "Queimadura",
            }.get(effect_id, "DoT")
        )
    if effect_id in _DOT_NAMES_PT:
        return _DOT_NAMES_PT[effect_id]
    if effect_id in _FLASK_EFFECT_NAMES:
        return _FLASK_EFFECT_NAMES[effect_id]
    action = state.enemy_actions.get(effect_id) or state.player_actions.get(effect_id)
    if action is not None:
        return escape(action.name)
    if effect_id.startswith("effect:"):
        return escape(effect_id.removeprefix("effect:"))
    if effect_id:
        return escape(effect_id)
    fallback = "Efeito Negativo" if target_id == "player" else "Efeito Positivo"
    return escape(fallback)


def _action_effect_removal_line(state: Combat, event: CombatEvent) -> str:
    component = event.effect_removal_component
    if component is None:
        return ""
    label = "Purificação" if component == "purification" else "Dispel"
    if event.effect_removal_result == "missed":
        return f"✨ {label} não aplicado: o ataque não atingiu o alvo."
    if not event.removed_effect_ids:
        return f"✨ {label}: nenhum efeito elegível foi removido."
    target = _fighter_for_event(state, event.target)
    target_name = escape(target.name if target is not None else event.target)
    removed = []
    for index, effect_id in enumerate(event.removed_effect_ids):
        kind = (
            event.effect_removal_kinds[index]
            if index < len(event.effect_removal_kinds)
            else event.effect_removal_kind
        )
        if kind == "stack":
            remaining = (
                event.remaining_effect_stacks[index]
                if index < len(event.remaining_effect_stacks)
                else 0
            )
            detail = f"1 acúmulo removido · Restam {remaining}"
        else:
            detail = "Removido"
        removed.append(
            f"<b>{_effect_label(state, effect_id, target_id=event.target)}</b> · {detail}"
        )
    return f"✨ {label} em {target_name}: " + ", ".join(removed) + "."


def flask_clause(item) -> str | None:
    """O que uma mistura ou óleo deu a quem usou, em uma linha do Histórico."""
    family = item.family if item is not None else None
    if family == ConsumableFamily.WAR:
        return f"recebeu <b>+{percent(item.attack_bonus)} ATQ e DEF</b> (3)"
    if family == ConsumableFamily.FURY:
        attack, defense = percent(item.attack_bonus), percent(-item.defense_change)
        return f"recebeu <b>+{attack} ATQ e -{defense} DEF</b> (3)"
    if item is not None and item.stat_buffs:
        names = {"agility": "AGI", "evasion": "Esquiva", "crit": "Crítico", "per": "Precisão",
                 "block": "Bloqueio", "defense": "DEF"}
        done = " e ".join(
            f"+{percent(value / 100 if points else value)} {names[stat]}"
            for stat, value, points in item.stat_buffs
        )
        return f"recebeu <b>{done}</b> (3)"
    if family == ConsumableFamily.DEW:
        return f"vai recuperar <b>{percent(item.regeneration_fraction)} do HP</b> por turno (3)"
    if family == ConsumableFamily.OIL:
        return f"passou <b>{DOT_NAMES[item.dot_kind]}</b> na arma (3 golpes)"
    if family == ConsumableFamily.HUNT_OIL:
        return f"ganhou <b>+{percent(HUNT_OIL_BONUS)} de dano em Elite e Chefe</b> (3 golpes)"
    if family == ConsumableFamily.DUEL:
        return f"sofre <b>-{percent(DUEL_GUARD)} de dano de jogador</b> (3)"
    return None


def grand_clause(state: Combat, event: CombatEvent, item) -> str | None:
    """O que a Grande Mistura fez, em uma linha: a cura e a Barreira somadas, depois o resto."""
    if item is None or not item.parts:
        return None
    done = []
    if event.healed > 0:
        done.append(f"recuperou <b>{number(event.healed)} de HP</b>")
    if event.barrier_value > 0:
        done.append(f"recebeu <b>{number(event.barrier_value)} de Barreira</b> (2)")
    for part in item.parts:
        if (own := flask_clause(part)) is not None:
            done.append(own)
        elif part.family == ConsumableFamily.PURITY and event.effect_id:
            effect = _effect_label(state, event.effect_id, target_id=event.target)
            done.append(f"removeu <b>{effect}</b> e está imune a ele ({part.mixture_turns})")
    return "; ".join(done)


def flask_weakening(item, boss: bool) -> str | None:
    """Quebra-Guarda e Cinza Cegante: o que o inimigo perdeu (Chefe perde metade)."""
    family = item.family if item is not None else None
    if family == ConsumableFamily.GAG:
        return f"<b>Mordaça</b>, sem frascos ({GAG_TURNS})"
    if family == ConsumableFamily.GUARD_BREAK:
        amount, label = GUARD_BREAK_DEFENSE, "DEF"
    elif family == ConsumableFamily.BLINDING_ASH:
        amount, label = BLINDING_ASH_ATTACK, "ATQ"
    else:
        return None
    return f"<b>-{percent(amount * (BOSS_THROWN_FACTOR if boss else 1))} {label}</b> (3)"


def _consumable_event_line(
    state: Combat, event: CombatEvent, actor_name: str, *, compact: bool = False
) -> str:
    item_id = event.action.removeprefix("consumable:")
    item = definition(item_id)
    target_name = escape(state.fighters[event.target].name)
    family = item.family if item is not None else None
    item_name = escape(item.name if item is not None else item_id)
    used = f"{consumable_emoji(item_name)} {actor_name} usou <b>{item_name}</b> e"
    if family == ConsumableFamily.HEALING:
        heal = f"<b>{number(event.healed)} de HP</b>"
        if state.fighters[event.target].name == actor_name or compact:
            return f"{used} recuperou {heal}."
        return f"{used} curou {target_name} em {heal}."
    if family == ConsumableFamily.LAST_BREATH:
        return f"{used} recuperou <b>{number(event.healed)} de HP</b>."
    if family == ConsumableFamily.BLOOD_STONE:
        return (
            f"{used} recuperou <b>{number(event.healed)} de HP</b> e recebeu "
            f"<b>{number(event.barrier_value)} de Barreira</b> (2)."
        )
    if (both := grand_clause(state, event, item)) is not None:
        return f"{used} {both}."
    if family == ConsumableFamily.PURITY:
        effect = _effect_label(state, event.effect_id, target_id=event.target)
        return f"{used} removeu <b>{effect}</b> e está imune a ele (3)."
    if (own := flask_clause(item)) is not None:
        return f"{used} {own}."
    if family == ConsumableFamily.BOMB:
        dealt = f"causou <b>{number(event.effective_damage)}</b> em {target_name}"
        return f"{used} {dealt} e aplicou <b>2 de {DOT_NAMES[item.dot_kind]}</b>."
    if (weakening := flask_weakening(item, state.fighters[event.target].boss)) is not None:
        return f"{used} aplicou {weakening} em {target_name}."
    if family in {ConsumableFamily.PROTECTION, ConsumableFamily.COLOSSUS}:
        barrier = f"<b>{number(event.barrier_value)} de Barreira</b>"
        return f"{used} recebeu {barrier} ({event.barrier_duration or 2})."
    if family == ConsumableFamily.WARDING:
        return f"{used} recebeu <b>Resguardo</b> (2)."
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
            return f"{used} removeu {what} de {target_name}."
        return f"{used} removeu <b>{effect}</b>."
    return f"{consumable_emoji(item_name)} {actor_name} usou {item_name}."


def _removed_effect_summary(event: CombatEvent) -> str:
    if event.effect_removal_kind == "stack":
        return "1 Acúmulo Removido"
    # Legacy snapshots have no removal metadata. Use the existing neutral
    # player-facing wording without consulting the target's current effects.
    return "Removido"


def _fighter_side(state: Combat, key: str) -> str:
    fighter = state.fighters[key]
    return fighter.side or ("player" if key == "player" else "enemy")


def _has_normal_negative_effect(state: Combat, fighter) -> bool:
    return any(
        effect.kind == "debuff"
        and not effect.fixed_mechanic
        and effect.remaining > 0
        and effect.stacks > 0
        for effect in fighter.effects
    ) or any(
        not dot.fixed_mechanic and dot.remaining > 0 and dot.stacks > 0
        for dot in state.dot_states.get(fighter.id, ())
    )


def _class_mechanic_status_lines(
    state: Combat, fighter_key: str, viewer_key: str
) -> list[str]:
    """Show the viewer's team resources and its own target marks."""
    fighter = state.fighters.get(fighter_key)
    viewer = state.fighters.get(viewer_key)
    if fighter is None or viewer is None:
        return []

    viewer_side = _fighter_side(state, viewer_key)
    fighter_side = _fighter_side(state, fighter_key)
    same_side = fighter_side == viewer_side
    lines: list[str] = []

    if same_side:
        if contra_ataque_ready(fighter):
            lines.append("💢 Contra-ataque · <code>próximo golpe</code>")
        if fighter.character_class == "sentinela" and fighter.retaliation_charges > 0:
            lines.append(
                f"🛡️ Retaliação · <code>{fighter.retaliation_remaining}T</code>"
            )
        trama = fighter.path_state.get("trama_state")
        if (
            fighter.character_class == "tecelao"
            and isinstance(trama, dict)
            and int(trama.get("remaining", 0)) > 0
        ):
            origin_id = str(trama.get("origin_art", ""))
            origin_action = player_actions_for(state, fighter_key).get(origin_id)
            origin_name = (
                origin_action.name if origin_action is not None else "Arte de Tecelão"
            )
            lines.append(
                f"🪄 Trama · <code>{int(trama['remaining'])}T · "
                f"{escape(origin_name)}</code>"
            )
        luminar = fighter.path_state.get("luminar_state")
        if (
            fighter.character_class == "luminar"
            and isinstance(luminar, dict)
            and int(luminar.get("remaining", 0)) > 0
        ):
            kind = luminar.get("kind")
            label = "Fulgor" if kind == "fulgor" else "Julgamento" if kind == "julgamento" else None
            if label:
                icon = "☀️" if kind == "fulgor" else "⚖️"
                lines.append(f"{icon} {label} · <code>{int(luminar['remaining'])}T</code>")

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
                lines.append(
                    f"🔮 Presságio Defensivo · <code>{int(omen['remaining'])}T</code>"
                )

    # Internal marks are shown only when a living character on the viewer's
    # side applied them. This keeps an opponent's private class state hidden.
    if not same_side:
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
                    lines.append(
                        f"🎯 Mira · {int(aim.get('stacks', 0))}/{maximum} · "
                        f"<code>{int(aim['remaining'])}T</code>"
                    )
            if owner.character_class == "oraculo":
                for key, label in (
                    ("omen_offensive", "Presságio Ofensivo"),
                    ("omen_defensive", "Presságio Defensivo"),
                ):
                    marks = owner.path_state.get(key, {})
                    omen = marks.get(fighter.id) if isinstance(marks, dict) else None
                    if isinstance(omen, dict) and int(omen.get("remaining", 0)) > 0:
                        lines.append(
                            f"🔮 {label} · <code>{int(omen['remaining'])}T</code>"
                        )
            if owner.character_class == "errante":
                brecha = owner.path_state.get("errante_brecha")
                if (
                    isinstance(brecha, dict)
                    and brecha.get("target_id") == fighter.id
                    and int(brecha.get("remaining", 0)) > 0
                ):
                    lines.append(
                        f"🔪 Brecha · <code>{int(brecha['remaining'])}T</code>"
                    )
        if (
            any(
                owner.hp > 0
                and owner.character_class == "errante"
                and _fighter_side(state, owner_key) == viewer_side
                for owner_key, owner in state.fighters.items()
            )
            and _has_normal_negative_effect(state, fighter)
        ):
            lines.append("🗡️ Oportunismo · elegível")

    return lines


def _class_resource_label(resource: str, state_kind: str | None = None) -> str:
    if resource == "luminar_state":
        return "Fulgor" if state_kind == "fulgor" else "Julgamento"
    return {
        "retaliation": "Retaliação",
        "aim": "Mira",
        "trama": "Trama",
        "omen_offensive": "Presságio Ofensivo",
        "omen_defensive": "Presságio Defensivo",
    }.get(resource, "Recurso de Classe")


def _class_resource_count_for_ui(
    state: Combat,
    actor_key: str,
    resource: str,
    *,
    target_id: str | None = None,
    state_kind: str | None = None,
) -> int:
    actor = state.fighters[actor_key]
    if resource == "retaliation":
        return int(actor.retaliation_charges > 0 and actor.retaliation_remaining > 0)
    if resource == "trama":
        value = actor.path_state.get("trama_state")
        return (
            int(value.get("remaining", 0))
            if isinstance(value, dict) and int(value.get("remaining", 0)) > 0
            else 0
        )
    if resource == "luminar_state":
        value = actor.path_state.get("luminar_state")
        return int(
            isinstance(value, dict)
            and int(value.get("remaining", 0)) > 0
            and value.get("kind") == state_kind
        )
    if target_id is None:
        return 0
    target = next(
        (fighter for fighter in state.fighters.values() if fighter.id == target_id),
        None,
    )
    if target is None:
        return 0
    if resource == "aim":
        entries = target.path_state.get("aim_from", {})
        value = entries.get(actor.id) if isinstance(entries, dict) else None
        return int(value.get("stacks", 0)) if isinstance(value, dict) else 0
    if resource in {"omen_offensive", "omen_defensive"}:
        entries = actor.path_state.get(resource, {})
        value = entries.get(target.id) if isinstance(entries, dict) else None
        return int(value.get("remaining", 0)) if isinstance(value, dict) else 0
    return 0


def _action_resource_hints(
    state: Combat,
    actor_key: str,
    action_id: str,
    action,
) -> list[str]:
    actor = state.fighters.get(actor_key)
    if actor is None:
        return []
    targets = action_target_ids(state, action_id, actor_key=actor_key)
    hints: list[str] = []
    for use in action.resource_uses:
        label = _class_resource_label(use.resource, use.state_kind)
        if use.target_selector == "actor":
            available = _class_resource_count_for_ui(
                state, actor_key, use.resource, state_kind=use.state_kind
            )
            verb = "Exige" if use.required else "Disponível"
            hints.append(
                f"{verb} {label}: <code>{available}/{max(use.minimum, use.consume)}</code>"
            )
            continue
        candidates = targets if use.target_selector == "each_target" else targets[:4]
        if not candidates:
            hints.append(f"{label}: selecione um alvo elegível")
            continue
        values = []
        for target_id in candidates:
            available = _class_resource_count_for_ui(
                state,
                actor_key,
                use.resource,
                target_id=target_id,
                state_kind=use.state_kind,
            )
            target = next(
                (fighter for fighter in state.fighters.values() if fighter.id == target_id),
                None,
            )
            if target is not None:
                values.append(f"{escape(target.name)} {available}")
        requirement = "Exige" if use.required else "Usa"
        count = max(use.minimum, use.consume)
        if use.target_selector == "primary_target":
            hints.append(
                f"{requirement} {label} <code>{count}</code> no alvo principal "
                f"(disponível: {', '.join(values)})"
            )
        else:
            hints.append(f"{label} por alvo (disponível: {', '.join(values)})")
    for modifier in action.conditional_modifiers:
        condition = modifier.condition
        if condition.kind == "actor_hp_fraction_below":
            description = (
                f"HP próprio abaixo de {number(condition.threshold * 100)}%"
            )
        elif condition.kind == "target_hp_fraction_at_most":
            description = (
                f"alvo com HP até {number(condition.threshold * 100)}%"
            )
        elif condition.kind == "target_has_normal_negative_effect":
            if modifier.component == "precision_bonus":
                description = (
                    "alvo com DoT ou Debuff normal válido no início da ação"
                    f" · +{number(modifier.magnitude)}% PRE"
                )
            elif modifier.component == "final_damage_bonus":
                description = (
                    "alvo com DoT ou Debuff normal válido no início da ação"
                    f" · +{number(modifier.magnitude * 100)}% Dano Final"
                )
            else:
                description = "alvo com Debuff comum no início da ação"
        elif condition.kind == "class_resource_at_least":
            if (
                condition.resource == "aim"
                and modifier.component == "crit_bonus"
            ):
                description = (
                    f"alvo com {condition.minimum}+ Miras no início da ação · "
                    f"+{number(modifier.magnitude)}% CRIT"
                )
            elif (
                condition.resource == "retaliation"
                and modifier.component == "precision_bonus"
            ):
                description = (
                    "Retaliação ativa no início da ação · "
                    f"+{number(modifier.magnitude)}% PRE"
                )
            else:
                description = (
                    f"{_class_resource_label(condition.resource or '', condition.state_kind)} "
                    f"≥ {condition.minimum}"
                )
        else:
            description = "condição da ação"
        hints.append(f"Bônus condicional · {description}")
    return hints


def _status_lines(
    state: Combat,
    fighter,
    *,
    player: bool = False,
    viewer_key: str = "player",
) -> list[str]:
    name = escape(fighter.name)
    lines: list[str] = []
    if fighter.barrier > 0 and fighter.barrier_remaining != 0:
        icon = "🔰" if player else "🛡️"
        duration = _barrier_duration_summary(fighter)
        lines.append(
            f"{icon} Barreira de {name} · <code>{number(fighter.barrier)}</code> · "
            f"{duration}"
        )
    for effect in fighter.effects:
        stat = {
            "attack": "ATQ",
            "defense": "DEF",
            "agility": "AGI",
            "perception": "PRE",
            "precision": "PRE",
        }.get(effect.stat, effect.stat.upper())
        sign = "−" if effect.kind == "debuff" else "+"
        lines.append(
            f"{'🔻' if effect.kind == 'debuff' else '✨'} {name} · {stat} "
            f"{sign}<code>{number(abs(effect.magnitude) * 100)}%</code> · "
            f"<code>{effect.remaining}T</code>"
        )
    dots = state.dot_states.get(fighter.id, ())
    for dot in dots:
        label = {
            "poison": "Veneno",
            "bleed": "Sangramento",
            "burn": "Queimadura",
        }.get(dot.kind, "Efeito contínuo")
        lines.append(
            f"☣️ {name} · {label} · {dot.stacks} · <code>{dot.remaining}T</code>"
        )
    if player and fighter.ward_charges > 0 and fighter.ward_remaining > 0:
        lines.append(
            f"🛡️ Resguardo · <code>{fighter.ward_remaining}T</code> · "
            f"<code>{fighter.ward_charges} Carga(s)</code>"
        )
    class_lines = _class_mechanic_status_lines(state, fighter.id, viewer_key)
    if class_lines:
        if lines:
            lines.append("")
        lines.extend(class_lines)
    return lines


def _one_turn_bold(text: str, duration: int) -> str:
    """Efeito de buff/debuff com duração de 1 turno vai em negrito (Bloco 4)."""
    return f"<b>{text}</b>" if duration == 1 else text


def _barrier_duration_summary(fighter) -> str:
    durations = [
        "até absorvida" if layer.remaining < 0 else f"{layer.remaining}T"
        for layer in fighter.barriers
    ]
    return f"<code>{' + '.join(durations)}</code>"


def _trial_fighter_card(
    state: Combat, key: str, *, icon: str, viewer_key: str
) -> list[str]:
    fighter = state.fighters[key]
    name = escape(fighter.name)
    lines = [
        f"{icon} <b>{name}</b>",
        f"❤️ <code>{number(fighter.hp)}/{number(fighter.stats.hp)}</code>",
        hp_bar(fighter.hp, fighter.stats.hp, barrier=fighter.barrier),
    ]
    lines.extend(
        _status_lines(
            state,
            fighter,
            player=(_fighter_side(state, key) == _fighter_side(state, viewer_key)),
            viewer_key=viewer_key,
        )
    )
    lines.append("")
    return lines


def _turn_line(state: Combat, turn: int) -> str:
    from asterion.bot.prologue_ui import turn_line

    return turn_line(turn, turn_seconds_left(state))


def art_cooldown_notice(state: Combat, action: str) -> str | None:
    """Aviso do clique numa Arte em recarga (``a1``..``a3``); ``None`` se ela pode agir.

    Só informa: quem executa (ou recusa) a Arte continua sendo o domínio.
    """
    if state.result:
        return None
    if action == "defend":
        player = state.fighters.get("player")
        if player is None or player.last_action != "defend":
            return None
        return "Defender está em tempo de recarga, falta 1 turno."
    # No Prólogo a Arte da Classe ainda não ocupa um espaço: a ação é a própria "art".
    if action != "art" and (not action.startswith("a") or action[1:] not in {"1", "2", "3"}):
        return None
    active = (
        state.configuration_snapshot.get("active_arts", ())
        if isinstance(state.configuration_snapshot, dict)
        else ()
    )
    art_id = next(
        (
            entry.get("art_id")
            for entry in active
            if isinstance(entry, dict) and str(entry.get("slot")) == action[1:]
        ),
        None,
    )
    if action == "art":
        art_id = action
    player = state.fighters.get("player")
    if art_id is None or player is None:
        return None
    remaining = player.cooldowns.get(art_id, 0) - player.opportunity
    if remaining <= 0:
        return None
    definition = player_actions_for(state, "player").get(art_id)
    name = art_label(definition.name, art_id, definition) if definition is not None else "Arte"
    faltam = "falta 1 turno" if remaining == 1 else f"faltam {remaining} turnos"
    return f"{name} está em tempo de recarga, {faltam}."


def _duel_hud_lines(view: CombatView, state: Combat, player_key: str, player) -> list[str] | None:
    """Molde 1x1 (Estado A limpo / Estado B com efeitos e Histórico); ``None`` fora dele."""
    from asterion.bot import combat_duel_hud as duel

    if view.context not in duel.DUEL_CONTEXTS or len(state.fighters) != 2:
        return None
    rival_key = next((key for key in state.fighters if key != player_key), None)
    if rival_key is None:
        return None
    pve = view.context == "road"
    if pve:
        enemy = state.fighters[rival_key]
        road_text = road_creature_text_for_name(enemy.name)
        variants = road_narrations_for_name(enemy.name, view.location or "")
        if variants is None:
            narrative = duel.to_html(duel.choose_narrative("pve_fallback", state.id))
        else:
            chosen = variants[state.id.int % len(variants)]
            narrative = f"{road_text.emoji} <i>{escape(chosen)}</i>"
        rival_icon = road_text.emoji
        extras = creature_trait_narrations(state.variant, state.rarity, state.id.int)
        if extras:
            # Um parágrafo só: a raridade aparece nas molduras, não em texto.
            base = escape(chosen) if variants is not None else None
            if base is not None:
                narrative = f"{road_text.emoji} <i>{base} {escape(' '.join(extras))}</i>"
            else:
                narrative += f" <i>{escape(' '.join(extras))}</i>"
    else:
        narrative = duel.to_html(duel.choose_narrative(
                duel.NARRATIVE_KEY.get(view.context, view.context), state.id
            ))
        rival_icon = class_emoji(state.fighters[rival_key].character_class)
    resolved = duel.has_resolved_action(state)
    lines = [
        narrative,
        "",
        *duel.fighter_card(state, rival_key, player_key, icon=rival_icon, with_effects=resolved),
        "",
        *duel.fighter_card(
            state,
            player_key,
            player_key,
            icon=class_emoji(player.character_class),
            with_effects=resolved,
        ),
        "",
    ]
    if resolved:
        lines.extend(
            [
                f"{HISTORY_HEADING} · 🌐 <code>Turno {max(1, state.round)}</code>",
                "",
                *duel.history_lines(state, player_key),
                "",
            ]
        )
    return lines


def _dungeon_card(
    state: Combat,
    key: str,
    viewer_key: str,
    *,
    icon: str,
    color: str,
    with_effects: bool,
    name: str | None = None,
) -> list[str]:
    from asterion.bot import combat_duel_hud as duel

    fighter = state.fighters[key]
    lines = [
        f"{icon} <b>{escape(name or fighter.name)}</b>",
        f"❤️ <code>{number(fighter.hp)}/{number(fighter.stats.hp)}</code>",
        hp_bar(fighter.hp, fighter.stats.hp, color=color, barrier=fighter.barrier),
    ]
    if with_effects:
        lines.extend(
            duel.chunk_effects(
                duel.effect_tokens(state, fighter, duel.class_tokens(state, key, viewer_key))
            )
        )
    return lines


def _dungeon_living_enemy_keys(state: Combat) -> list[str]:
    return sorted(
        (
            key
            for key in state.fighters
            if _fighter_side(state, key) == "enemy"
            and not state.fighters[key].encounter_hidden
            and state.fighters[key].hp > 0
        ),
        # O inimigo mais forte (maior HP máximo) vem primeiro; os demais por id.
        key=lambda key: (-state.fighters[key].stats.hp, state.fighters[key].id, key),
    )


def dungeon_enemy_names(state: Combat) -> dict[str, str]:
    """Nome de exibição de cada inimigo; nomes repetidos ganham ``(1)``, ``(2)``..."""
    keys = [key for key in state.fighters if _fighter_side(state, key) == "enemy"]
    keys.sort(key=lambda key: (state.fighters[key].id, key))
    totals: dict[str, int] = {}
    for key in keys:
        name = state.fighters[key].name
        totals[name] = totals.get(name, 0) + 1
    seen: dict[str, int] = {}
    names: dict[str, str] = {}
    for key in keys:
        name = state.fighters[key].name
        if totals[name] > 1:
            seen[name] = seen.get(name, 0) + 1
            names[key] = f"{name} ({seen[name]})"
        else:
            names[key] = name
    return names


def fighter_label(state: Combat, fighter) -> str:
    """Nome do lutador pronto para o Histórico (já escapado). Inimigos com nome repetido
    levam ``(1)``, ``(2)``, igual ao HUD, em todos os combates."""
    if fighter is None:
        return ""
    key = next((k for k, value in state.fighters.items() if value is fighter), None)
    try:
        name = dungeon_enemy_names(state).get(key) if key is not None else None
    except AttributeError:  # lutador sem lado definido (dublê de teste): usa o nome puro
        name = None
    return escape(name or fighter.name)


def dungeon_narration_with_emoji(narration: str, state: Combat, family_id: str | None) -> str:
    """Emoji do monstro principal no início da narração (Masmorra)."""
    if not narration:
        return narration
    keys = _dungeon_living_enemy_keys(state)
    if not keys:
        return narration
    fighter = state.fighters[keys[0]]
    return f"{dungeon_enemy_icon(fighter, family_id)} {narration}"


def dungeon_enemy_cards(
    state: Combat,
    viewer_key: str,
    *,
    with_effects: bool,
    keys: list[str] | None = None,
    family_id: str | None = None,
) -> list[str]:
    """Cartões 🟥 dos inimigos vivos, separados por linha em branco (combate e alvos)."""
    prepared_source = _fighter_for_event(state, state.prepared_source)
    display_names = dungeon_enemy_names(state)
    lines: list[str] = []
    for key in _dungeon_living_enemy_keys(state) if keys is None else keys:
        fighter = state.fighters[key]
        lines.extend(
            _dungeon_card(
                state,
                key,
                viewer_key,
                icon=dungeon_enemy_icon(
                    fighter, family_id, prepared=prepared_source is fighter
                ),
                color="🟥",
                with_effects=with_effects,
                name=display_names.get(key),
            )
        )
        lines.append("")
    return lines


def dungeon_enemy_icon(fighter, family_id: str | None = None, *, prepared: bool = False) -> str:
    from asterion.bot.dungeon_texts import enemy_emoji

    return enemy_emoji(fighter, family_id, prepared=prepared)


def _dungeon_hud_lines(
    view: CombatView, state: Combat, player_key: str, active_key: str | None
) -> list[str]:
    """Molde do Desbravar para a Masmorra: narração, inimigos, jogador(es) e Histórico."""
    from asterion.bot import combat_duel_hud as duel
    from asterion.bot.dungeon_texts import combat_narration

    resolved = duel.has_resolved_action(state)
    narration = dungeon_narration_with_emoji(
        combat_narration(view), state, getattr(view, "family_id", None)
    )
    lines: list[str] = [narration, ""] if narration else []
    if getattr(view, "member_status", None) == "defeated":
        lines.extend(
            [
                "💀 Você foi derrotado neste encontro. "
                "A expedição continua em modo de observação.",
                "",
            ]
        )
    lines.extend(
        dungeon_enemy_cards(
            state,
            player_key,
            with_effects=resolved,
            family_id=getattr(view, "family_id", None),
        )
    )
    if state.prepared_action:
        prepared = state.enemy_actions.get(state.prepared_action)
        source = _fighter_for_event(state, state.prepared_source)
        if prepared is not None and source is not None:
            # Estado preparado visível: emoji da criatura e nome da habilidade (v1.22).
            from asterion.bot.dungeon_texts import creature_own_emoji

            own = creature_own_emoji(source, getattr(view, "family_id", None))
            if own and getattr(prepared, "name", ""):
                lines.extend(
                    [
                        f"{own} <b>{escape(source.name)}</b> reúne forças para "
                        f"<b>{escape(prepared.name)}</b>.",
                        "",
                    ]
                )
            else:
                lines.extend([f"☄️ <b>{escape(source.name)}</b> prepara um golpe pesado.", ""])
    allies = sorted(
        (key for key in state.fighters if _fighter_side(state, key) == "player"),
        key=lambda key: (state.fighters[key].id, key),
    )
    # Solo: só o cartão do jogador. Grupo: o seu primeiro, depois os aliados.
    viewer = getattr(view, "combat_actor_key", None)
    if viewer not in state.fighters:
        viewer = player_key
    allies.sort(key=lambda key: key != viewer)
    group = len(allies) > 1
    for key in allies:
        fighter = state.fighters[key]
        class_icon = class_emoji(fighter.character_class)
        icon = (
            f"👉 {class_icon}"
            if group and key == active_key
            else "✨"
            if group
            else class_icon
        )
        lines.extend(
            _dungeon_card(state, key, player_key, icon=icon, color="🟩", with_effects=resolved)
        )
        lines.append("")
    recent = duel.history_lines(state, player_key)
    # Sem Histórico vazio: o nome da sala (opening_log) era do código antigo e não aparece.
    if recent:
        lines.extend(
            [
                f"{HISTORY_HEADING} · 🌐 <code>Turno {max(1, state.round)}</code>",
                "",
                "\n".join(recent),
                "",
            ]
        )
    return lines


def trial_target_cards(state: Combat, keys: list[str], viewer_key: str) -> list[str]:
    """Cartões da tela de alvo: os mesmos do painel, com vida e marcações atuais."""
    from asterion.bot import combat_duel_hud as duel

    names = dungeon_enemy_names(state)
    lines: list[str] = []
    for key in keys:
        ally = _fighter_side(state, key) == "player"
        lines.extend(
            _dungeon_card(
                state,
                key,
                viewer_key,
                icon="✨" if ally else "👻",
                color="🟩" if ally else "🟥",
                with_effects=ally,
                name=None if ally else names.get(key),
            )
        )
        if not ally:
            lines.extend(duel.chunk_effects(_trial_enemy_tokens(state, key, viewer_key)))
        lines.append("")
    return lines


def _trial_hud_lines(view: CombatView, state: Combat, player_key: str) -> list[str]:
    """Provação no molde do Desbravar: cena, inimigos, jogador e Histórico simplificado."""
    from asterion.bot import combat_duel_hud as duel

    lines: list[str] = []
    if view.trial_stage_caption:
        lines.extend([f"👻 <i>{escape(view.trial_stage_caption)}</i>", ""])
    enemies = _dungeon_living_enemy_keys(state)
    names = dungeon_enemy_names(state)
    prepared_source = _fighter_for_event(state, state.prepared_source)
    for key in enemies:
        fighter = state.fighters[key]
        icon = "☄️" if prepared_source is fighter else "👻"
        lines.extend(
            _dungeon_card(
                state,
                key,
                player_key,
                icon=icon,
                color="🟥",
                with_effects=False,
                name=names.get(key),
            )
        )
        lines.extend(duel.chunk_effects(_trial_enemy_tokens(state, key, player_key)))
        lines.append("")
    allies = sorted(
        (key for key in state.fighters if _fighter_side(state, key) == "player"),
        key=lambda key: (key != player_key, state.fighters[key].id),
    )
    for key in allies:
        fighter = state.fighters[key]
        icon = class_emoji(fighter.character_class) if key == player_key else "✨"
        lines.extend(
            _dungeon_card(state, key, player_key, icon=icon, color="🟩", with_effects=True)
        )
        lines.append("")
    # No Histórico da Provação o Eco usa o mesmo emoji do cartão, não o de criatura.
    recent = [
        f"👻 {line.removeprefix('🐺 ')}" if line.startswith("🐺 ") else line
        for line in duel.history_lines(state, player_key)
    ]
    if not recent:
        # Antes da primeira ação, o Histórico conta que o Eco entrou protegido; depois, a
        # contagem fica só na marcação do cartão (🔷 3/3, 2/3...).
        recent = [
            f"🔷 {fighter_label(state, state.fighters[key])} recebeu "
            f"<b>{state.fighters[key].protection_layers} Proteções</b>."
            for key in enemies
            if state.fighters[key].protection_layers > 0
        ]
    # O golpe anunciado aparece só no Histórico, inclusive quando ainda não há outra linha.
    if (
        state.prepared_action
        and prepared_source is not None
        and not any("prepara um golpe" in line for line in recent)
    ):
        recent.append(f"☄️ {escape(prepared_source.name)} prepara um golpe pesado.")
    if recent:
        lines.extend(
            [
                f"{HISTORY_HEADING} · 🌐 <code>Turno {max(1, state.round)}</code>",
                "",
                *recent,
                "",
            ]
        )
    return lines


def _trial_enemy_tokens(state: Combat, key: str, viewer_key: str) -> list[str]:
    """Marcações do Eco, na mesma linha e no mesmo padrão das demais de batalha."""
    from asterion.bot import combat_duel_hud as duel

    fighter = state.fighters[key]
    tokens = duel.effect_tokens(state, fighter, duel.class_tokens(state, key, viewer_key))
    # O "Exposto" do Errante é um efeito de -0% DEF: mostra o estado, não o número vazio.
    tokens = [token for token in tokens if "-0%" not in token]
    if fighter.protection_layers > 0:
        tokens.append(f"🔷 {fighter.protection_layers}/{duel.TRIAL_PROTECTION_LAYERS}")
    if duel.TRIAL_VULNERABLE_TAGS.intersection(fighter.training_state_tags) or any(
        effect.id == "errante.exposto" for effect in fighter.effects
    ):
        tokens.append("💢 (1)")
    return tokens

# Contextos em que Arte/Defender em recarga continuam como botão (⏳ + número).
_COOLDOWN_BUTTON_CONTEXTS = frozenset(
    {"road", "prologue", "dungeon", "class_trial", "chronicle"}
)


_ROAD_CONTEXTS = frozenset({"road", "pvpve", "group_hunt"})


def _render_combat(view: CombatView) -> Screen:
    state = view.combat
    is_trial = view.context == "class_trial"
    is_dungeon = view.context == "dungeon"
    is_pvp_match = view.context in {"pvp_arena", "pvp_duel", "pvp_room"}
    is_world_event = view.context == "world_event"
    # O chefe da Expedição usa a mesma luta simultânea do Juramento.
    is_oath = view.context in {"oath_trial", "expedition"}
    is_guild_battle = view.context == "guild_battle"
    is_pvpve = view.context == "pvpve" or is_pvp_match or is_guild_battle
    is_party_combat = is_trial or is_dungeon or state.party_mode
    view_campaign_shared = getattr(view, "campaign_shared", None)
    if is_dungeon:
        campaign_shared = False
    elif view_campaign_shared is None:
        campaign_shared = state.party_mode
    else:
        campaign_shared = view_campaign_shared
    is_campaign_party = campaign_shared and not is_trial and not is_dungeon
    is_varzeas_solo_campaign = (
        view.context == "varzeas"
        and campaign_shared is False
        and state.party_mode
        and not is_trial
        and not is_dungeon
    )
    is_altos_solo_campaign = (
        view.context == "altos"
        and campaign_shared is False
        and state.party_mode
        and not is_trial
        and not is_dungeon
    )
    is_chronicle_intent = view.context == "chronicle" and (
        state.party_mode
        or sum(1 for fighter in state.fighters.values() if fighter.side == "enemy") > 1
    )
    actor_bound_party = (
        is_campaign_party or view.context == "group_hunt" or is_oath or is_guild_battle
    )
    if view.consumable_screen is not None:
        return _render_consumable_selection(view)
    active_key = active_player_key(state)
    requested_actor_key = getattr(view, "combat_actor_key", None)
    action_actor_key = (
        requested_actor_key
        if requested_actor_key == active_key
        else active_key
        if not is_dungeon and not actor_bound_party
        else None
    )
    # A PvP match always renders from the viewer's side: the rival's private
    # state must not appear while it is the rival's turn (Section 59).
    player_key = (
        requested_actor_key if is_pvp_match or is_guild_battle else None
    ) or active_key or requested_actor_key or "player"
    player = state.fighters.get(player_key, state.fighters.get("player"))
    if player is None:
        return Screen("⚔️ Combate indisponível.", view.context)
    player_actions = player_actions_for(state, action_actor_key or player_key)
    icon = COPY[f"class:{player.character_class}"].split(" ", 1)[0]
    recent = [state.opening_log] + [
        event_line(state, event, viewer_key=player_key) for event in state.events
    ]
    duel_lines = _duel_hud_lines(view, state, player_key, player)
    if duel_lines is not None:
        lines = duel_lines
        if view.consumable_notice:
            lines[2:2] = [escape(view.consumable_notice), ""]
    elif is_dungeon:
        lines = _dungeon_hud_lines(view, state, player_key, active_key)
    elif is_trial:
        lines = _trial_hud_lines(view, state, player_key)
    elif is_party_combat:
        lines = []
        if is_pvp_match:
            title = {"pvp_arena": "Arena da Vigília", "pvp_room": "Arena de Duelo"}.get(
                view.context, "Duelo"
            )
            lines.extend([f"⚔️ {title}", ""])
        elif is_guild_battle:
            lines.extend(["🛡️ Batalha de Guildas", ""])
        elif is_pvpve:
            lines.extend(["⚔️ Confronto PvPvE · Disputa pelo Rastro", ""])
        elif is_dungeon:
            lines.extend([f"⛓️ Masmorra · {escape(view.environment)}", ""])
            if getattr(view, "member_status", None) == "defeated":
                lines.extend(
                    [
                        "💀 Você foi derrotado neste encontro. "
                        "A expedição continua em modo de observação.",
                        "",
                    ]
                )
        lines.extend(
            [
                f"<b>{escape(player.name)}</b>",
                "",
            ]
        )
        viewer_side = _fighter_side(state, player_key) if is_pvpve else "player"
        enemies = sorted(
            (
                key
                for key in state.fighters
                if _fighter_side(state, key) != viewer_side
                and (is_pvpve or _fighter_side(state, key) == "enemy")
                and not state.fighters[key].encounter_hidden
                and state.fighters[key].hp > 0
            ),
            key=lambda key: (state.fighters[key].id, key),
        )
        allies = sorted(
            (
                key
                for key in state.fighters
                if _fighter_side(state, key) == viewer_side
                and (is_pvpve or _fighter_side(state, key) == "player")
            ),
            key=lambda key: (state.fighters[key].id, key),
        )
        for key in enemies:
            prepared_source = _fighter_for_event(state, state.prepared_source)
            marker = (
                f"⚔️ {COPY[f'class:{state.fighters[key].character_class}'].split(' ', 1)[0]}"
                if is_pvpve
                else "☄️"
                if prepared_source is state.fighters[key]
                else ("🐺" if state.fighters[key].takes_turn else "🐾")
            )
            lines.extend(
                _trial_fighter_card(state, key, icon=marker, viewer_key=player_key)
            )
        if state.prepared_action:
            prepared = state.enemy_actions.get(state.prepared_action)
            source = _fighter_for_event(state, state.prepared_source)
            if prepared is not None and source is not None:
                # Estado preparado visível, sem o nome da Arte.
                lines.extend(
                    [f"☄️ <b>{escape(source.name)}</b> prepara um golpe pesado.", ""]
                )
        if state.flavor:
            lines.extend([escape(state.flavor), ""])
        for key in allies:
            fighter_icon = (
                f"👉 {COPY[f'class:{state.fighters[key].character_class}'].split(' ', 1)[0]}"
                if key == active_key
                else "✨"
            )
            lines.extend(
                _trial_fighter_card(state, key, icon=fighter_icon, viewer_key=player_key)
            )
        lines.extend(
            [
                f"{HISTORY_HEADING} · 🌐 <code>Turno {max(1, state.round)}</code>",
                "",
                "\n".join(recent[-4:]),
                "",
            ]
        )
    else:
        enemy = state.fighters["enemy"]
        road_text = (
            road_creature_text_for_name(enemy.name)
            if view.context == "road"
            else None
        )
        if road_text is not None:
            # Molde do Prólogo: narração fixa, cartão do inimigo, cartão do personagem,
            # turno e histórico (sem marcador de turno nem texto de cena do Desbravar).
            lines = [
                f"<i>{escape(fill_local(road_text.narration, view.location or ''))}</i>",
                "",
                *_prologue_card(
                    road_text.emoji, enemy.name, enemy.hp, enemy.stats.hp, color="🟥",
                    barrier=enemy.barrier,
                ),
                "",
            ]
            enemy_class_lines = _class_mechanic_status_lines(state, "enemy", player_key)
            if enemy_class_lines:
                lines.extend([*enemy_class_lines, ""])
            from asterion.bot import combat_duel_hud as duel

            lines.extend(
                [
                    *_prologue_card(
                        class_emoji(player.character_class),
                        player.name,
                        player.hp,
                        player.stats.hp,
                        barrier=player.barrier,
                    ),
                    "",
                ]
            )
            # Decisão do autor: sem Histórico até a primeira ação; depois mostra o último turno.
            if duel.has_resolved_action(state):
                history_heading = (
                    f"📜 <b>Histórico</b> · 🌐 <code>Turno {max(1, state.round)}</code>"
                )
                lines.extend([history_heading, "", "\n".join(recent[-4:]), ""])
            else:
                history_heading = None
        else:
            lines = [
                f"🐺 <b>{escape(enemy.name)}</b>",
                f"❤️ <code>{number(enemy.hp)}/{number(enemy.stats.hp)}</code>",
                hp_bar(enemy.hp, enemy.stats.hp, color="🟥", barrier=enemy.barrier),
            ]
            enemy_class_lines = _class_mechanic_status_lines(state, "enemy", player_key)
            if enemy_class_lines:
                lines.extend(enemy_class_lines)
            lines.extend(
                [
                    "",
                    state.flavor,
                    "",
                    f"👉 {icon} <b>{escape(player.name)}</b>",
                    f"❤️ <code>{number(player.hp)}/{number(player.stats.hp)}</code>",
                    hp_bar(player.hp, player.stats.hp, barrier=player.barrier),
                ]
            )
            lines.extend(
                [
                    "",
                    f"{HISTORY_HEADING} · 🌐 <code>Turno {max(1, state.round)}</code>",
                    "",
                    "\n".join(recent[-4:]),
                    "",
                ]
            )
            history_heading = (
                f"{HISTORY_HEADING} · 🌐 <code>Turno {max(1, state.round)}</code>"
            )
        status_lines: list[str] = []
        if enemy.barrier > 0 and enemy.barrier_remaining != 0:
            duration = _barrier_duration_summary(enemy)
            status_lines.append(
                f"🛡️ Barreira de {escape(enemy.name)} · "
                f"<code>{number(enemy.barrier)}</code> · {duration}"
            )
        if player.barrier > 0 and player.barrier_remaining != 0:
            duration = _barrier_duration_summary(player)
            status_lines.append(
                f"🔰 Barreira · <code>{number(player.barrier)}</code> · "
                f"{duration}"
            )
        if player.ward_charges > 0 and player.ward_remaining > 0:
            status_lines.append(
                f"🛡️ Resguardo · <code>{player.ward_remaining}T</code> · <code>1 Carga</code>"
            )
        for effect in player.effects:
            if effect.kind != "buff" or effect.remaining <= 0:
                continue
            stat = {
                "attack": "ATQ",
                "defense": "DEF",
                "agility": "AGI",
                "perception": "PRE",
                "precision": "PRE",
            }.get(effect.stat, effect.stat.upper())
            amount = (
                f"{number(effect.magnitude)}%"
                if effect.stat_modifier_mode == "percentage_points"
                else f"{number(effect.magnitude * 100)}%"
            )
            effect_name = (
                "Firmeza" if effect.id == "sentinel.firmeza" else escape(effect.id)
            )
            status_lines.append(
                f"✨ {effect_name} · {stat} +<code>{amount}</code> · "
                f"<code>{effect.remaining}T</code>"
            )
        player_class_lines = _class_mechanic_status_lines(state, player_key, player_key)
        if player_class_lines:
            if status_lines:
                status_lines.append("")
            status_lines.extend(player_class_lines)
        active_art_cooldowns = []
        for action_id, action in player_actions.items():
            if not action_id.startswith(("class_art.", "path_art.")):
                continue
            remaining = max(
                0,
                player.cooldowns.get(action_id, 0) - player.opportunity,
            )
            # Combate da estrada (Desbravar): a Arte em recarga fica no botão, sem CD no texto.
            if remaining and view.context not in {"road", "prologue"}:
                active_art_cooldowns.append(
                    f"⏳ {escape(action.name)} · CD<code>{remaining}</code>"
                )
        if active_art_cooldowns:
            if status_lines:
                status_lines.append("")
            status_lines.extend(active_art_cooldowns)
        if status_lines:
            insert_at = lines.index(history_heading) if history_heading else len(lines)
            lines[insert_at:insert_at] = status_lines
        if view.consumable_notice:
            lines[8:8] = [escape(view.consumable_notice), ""]

    available = (
        class_trial_action_ids(state, actor_key=action_actor_key)
        if is_party_combat and action_actor_key is not None
        else allowed_actions(state, action_actor_key)
        if action_actor_key is not None
        else ()
    )
    buttons = []
    target_button_rows = []
    # O Desbravar escolhe a Arte pelo espaço (a1, a2, a3), não pelo índice: fica como está.
    art_position = (lambda key: ()) if view.context == "road" else _art_order
    # Prólogo §12: Atacar, Defender e depois as Artes, uma por linha.
    basics_first = {"attack": 0, "defend": 1}
    if view.context in _COOLDOWN_BUTTON_CONTEXTS and available:
        # Arte em recarga continua como botão, na mesma posição; o clique é barrado no
        # handler com um aviso (a validação de recarga do domínio segue valendo).
        arts_in_cooldown = [
            key
            for key in player_actions
            if (key == "art" or key.startswith(("class_art.", "path_art.")))
            and key not in available
            and player.cooldowns.get(key, 0) > player.opportunity
        ]
        order = {key: index for index, key in enumerate(sorted(player_actions, key=art_position))}
        # Defender usado na oportunidade anterior: continua visível como recarga (1).
        defend_cooldown = (
            ["defend"] if "defend" not in available and player.last_action == "defend" else []
        )
        available = sorted(
            [*available, *arts_in_cooldown, *defend_cooldown],
            key=lambda key: (basics_first.get(key, 2), order.get(key, len(order))),
        )
    else:
        available = sorted(
            available, key=lambda key: (basics_first.get(key, 2), art_position(key))
        )
    for action in available:
        if action == "attack":
            label, hint = "⚔️ Atacar", ""
        elif action == "defend":
            label, hint = "🛡️ Defender", ""
            if view.context in _COOLDOWN_BUTTON_CONTEXTS and player.last_action == "defend":
                label = "⏳🛡️ Defender (1)"
        else:
            art = player_actions[action]
            clean = art.name.removeprefix("🎴 ").strip().removeprefix("🗡️ ")
            # Bloco UI 1 §7: the button is the character's real Art, emoji + name.
            label = art_label(art.name, action, art)
            # Arte em recarga: o nome do botão mostra quantos turnos faltam.
            remaining_turns = player.cooldowns.get(action, 0) - player.opportunity
            if remaining_turns > 0:
                label = (
                    f"⏳{label} ({remaining_turns})"
                    if duel_lines is not None
                    or is_dungeon
                    or is_trial
                    or view.context == "prologue"
                    else f"{label} · ⏳ {remaining_turns}T"
                )
            hint = clean
        if not is_trial and not is_dungeon and hint and duel_lines is None:
            lines.append(hint)
        if (
            not is_trial
            and not is_dungeon
            and duel_lines is None
            and action not in {"attack", "defend"}
        ):
                lines.extend(
                    _action_resource_hints(
                        state, player_key, action, player_actions[action]
                    )
                )
        if is_trial and action not in class_trial_action_ids(
            state, actor_key=action_actor_key
        ):
            # Em recarga: botão visível; o clique ("b") só redesenha a tela.
            callback = ClassTrialActionCallback.for_intent(
                view.activity_id, state.version, 0, "b"
            ).pack()
        elif is_trial:
            action_ids = class_trial_action_ids(state, actor_key=action_actor_key)
            action_index = action_ids.index(action)
            targets = class_trial_target_ids(state, action, actor_key=action_actor_key)
            target_code = "s" if len(targets) > 1 else "d0" if len(targets) == 1 else "x"
            callback = ClassTrialActionCallback.for_intent(
                view.activity_id, state.version, action_index, target_code
            ).pack()
        elif is_dungeon and action not in class_trial_action_ids(
            state, actor_key=action_actor_key
        ):
            # Em recarga: botão visível; o clique ("b") só redesenha a tela.
            callback = DungeonCombatCallback.for_intent(
                view.run_id, view.activity_id, state.version, 0, "b"
            ).pack()
        elif is_dungeon:
            action_ids = class_trial_action_ids(state, actor_key=action_actor_key)
            action_index = action_ids.index(action)
            definition = player_actions.get(action)
            targets = (
                ()
                if definition is None
                or definition.target_mode in {"self", "all_opponents", "all_allies"}
                else action_target_ids(state, action, actor_key=action_actor_key or "player")
            )
            target_code = "s" if len(targets) > 1 else "d0" if targets else "x"
            callback = DungeonCombatCallback.for_intent(
                view.run_id, view.activity_id, state.version, action_index, target_code
            ).pack()
        elif (
            is_chronicle_intent
            # Caçada, PvPvE e Desbravar em grupo respondem por "fight:" e "gt:".
            or (is_campaign_party and view.context not in _ROAD_CONTEXTS)
            or is_varzeas_solo_campaign
            or is_altos_solo_campaign
            or is_world_event
            or is_oath
            or is_guild_battle
        ):
            intent_callback = (
                ChronicleIntentCallback
                if is_chronicle_intent
                else GuildBattleCombatCallback
                if is_guild_battle
                else WorldEventCombatCallback
                if is_world_event
                else ExpeditionCombatCallback
                if view.context == "expedition"
                else OathCombatCallback
                if is_oath
                else PvpCombatCallback
                if is_pvp_match
                else CampaignCombatCallback
                if is_campaign_party
                else AltosSoloCombatCallback
                if is_altos_solo_campaign
                else VarzeasSoloCombatCallback
            )
            action_ids = class_trial_action_ids(state, actor_key=action_actor_key)
            action_index = action_ids.index(action)
            definition = player_actions.get(action)
            targets = (
                ()
                if definition is None
                or definition.target_mode in {"self", "all_opponents", "all_allies"}
                else action_target_ids(state, action, actor_key=action_actor_key or "player")
            )
            # O Juramento abre a tela de alvo padrão (alvo "s"); os demais listam os botões.
            if len(targets) > 1 and not is_oath:
                for target_index, target_id in enumerate(targets):
                    target = next(
                        (
                            fighter
                            for fighter in state.fighters.values()
                            if fighter.id == target_id
                        ),
                        None,
                    )
                    target_name = target.name if target is not None else "Oponente"
                    target_button_rows.append(
                        [
                            InlineKeyboardButton(
                                text=f"{label} · {target_name[:16]}",
                                callback_data=intent_callback.for_intent(
                                    view.activity_id,
                                    state.version,
                                    action_index,
                                    f"d{target_index}",
                                ).pack(),
                            )
                        ]
                    )
                continue
            target_code = "s" if len(targets) > 1 else "d0" if targets else "x"
            callback = intent_callback.for_intent(
                view.activity_id, state.version, action_index, target_code
            ).pack()
        else:
            callback_action = action
            if action.startswith(("class_art.", "path_art.")):
                slot = next(
                    (
                        entry.get("slot")
                        for entry in active_art_entries(state, action_actor_key)
                        if entry.get("art_id") == action
                    ),
                    None,
                )
                if slot in {1, 2, 3}:
                    callback_action = f"a{slot}"
            definition = player_actions.get(action)
            targets = (
                ()
                if view.context == "chronicle"
                or definition is None
                or definition.target_mode in {"self", "all_opponents", "all_allies"}
                else action_target_ids(state, action, actor_key=action_actor_key)
            )
            if len(targets) > 1:
                # Sem alvo o domínio ignora a ação: um botão por alvo.
                names = {fighter.id: fighter.name for fighter in state.fighters.values()}
                target_button_rows.extend(
                    [
                        InlineKeyboardButton(
                            text=f"{label} · {names.get(target_id, 'Oponente')[:24]}",
                            callback_data=TargetCombatCallback(
                                activity=view.activity_id.hex,
                                version=state.version,
                                action=callback_action,
                                target=index,
                            ).pack(),
                        )
                    ]
                    for index, target_id in enumerate(targets)
                )
                continue
            callback = (
                ChronicleCombatCallback
                if view.context == "chronicle"
                else CombatCallback
            )(
                activity=view.activity_id.hex,
                version=state.version,
                action=callback_action,
            ).pack()
        buttons.append(InlineKeyboardButton(text=label, callback_data=callback))

    if not is_trial and not is_dungeon and state.tutorial_stage == "normal" and not state.result:
        remaining = max(0, player.cooldowns.get("art", 0) - player.opportunity)
        if remaining:
            art = player_actions.get("art")
            if art is not None:
                lines.append(f"{art.name} · CD{remaining}")
    if state.result == "victory" and view.context == "prologue":
        lines.append(f"{REWARD_XP} XP")
    # Bloco UI 1 §7: Atacar, Defender and the Art, one per row.
    keyboard_rows = [[button] for button in buttons]
    keyboard_rows.extend(target_button_rows)
    consumable_on_cooldown = (
        not view.consumable_options
        and bool(view.consumable_quantities)
        and not state.result
        and state.tutorial_stage == "normal"
        and state.external_consumables_allowed
        and player.cooldowns.get("consumable", 0) > player.opportunity
    )
    if consumable_on_cooldown:
        # v1.23: como o Defender, o botão não some durante a recarga de 1 turno.
        keyboard_rows.append(
            [
                InlineKeyboardButton(
                    text="⏳🧪 Consumível (1)",
                    callback_data=CombatConsumableFlowCallback.for_step(
                        view.activity_id, state.version, "o"
                    ).pack(),
                )
            ]
        )
    elif view.consumable_options:
        keyboard_rows.append(
            [
                InlineKeyboardButton(
                    text="🧪 Consumível",
                    callback_data=CombatConsumableFlowCallback.for_step(
                        view.activity_id, state.version, "o"
                    ).pack(),
                )
            ]
        )
    if (
        ((view.context == "road" and not state.party_mode) or view.context == "group_hunt")
        and not state.result
        and buttons
        and view.consumable_screen is None
    ):
        # Fugir (spec Penalidade de Morte §6): Desbravar e Caçada, solo ou em grupo, quando
        # o jogador pode agir. Os outros modos põem o próprio botão; PvP não tem.
        keyboard_rows.append(
            [
                InlineKeyboardButton(
                    text="🏃 Fugir",
                    callback_data=CombatCallback(
                        activity=view.activity_id.hex,
                        version=state.version,
                        action=FLEE_ACTION,
                    ).pack(),
                )
            ]
        )
    if is_world_event and not state.result and view.consumable_screen is None:
        keyboard_rows.append(
            [
                InlineKeyboardButton(
                    text="🏃 Fugir", callback_data=f"wev:flee:{view.activity_id.hex}"
                )
            ]
        )
    keyboard = InlineKeyboardMarkup(inline_keyboard=keyboard_rows) if keyboard_rows else None
    return Screen("\n".join(lines).rstrip(), view.context, keyboard, parse_mode="HTML")


def render_combat(view: CombatView) -> Screen:
    """Render combat and replace its image when a boss changes phase."""
    base = _render_combat(view)
    if view.context == "prologue" and view.consumable_screen is None:
        from asterion.bot.prologue_ui import (
            ENCOUNTER_LOCATION,
            render_prologue_combat,
            render_prologue_outcome,
        )

        if view.combat.result in {"victory", "defeat"}:
            return render_prologue_outcome(view)
        # Cão and Corvo resolve their picture through the same creature-art lookup.
        base = with_creature_art(
            render_prologue_combat(view, base.keyboard), view.combat, ENCOUNTER_LOCATION
        )
    if view.context == "dungeon" and view.consumable_screen is None:
        base = with_dungeon_creature_art(base, view.combat, getattr(view, "family_id", ""))
    screen = with_boss_transformation_art(base, view.combat)
    if view.encounter_id is not None:
        screen = replace(screen, media_seed=f"encounter:{view.encounter_id}")
    return with_turn_timer(screen, view.context, view.activity_id, view.combat)


def with_turn_timer(screen: Screen, context: str, activity_id, combat: Combat) -> Screen:
    """Mark a screen whose open player turn has a deadline (Bloco UI 1 §7)."""
    if combat.result or combat.turn_deadline is None or activity_id is None:
        return screen
    return replace(screen, timer=f"{context}:{activity_id.hex}")
