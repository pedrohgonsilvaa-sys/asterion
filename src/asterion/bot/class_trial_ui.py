from __future__ import annotations

from dataclasses import replace
from html import escape
from uuid import UUID

from aiogram.filters.callback_data import CallbackData
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.class_trials import TRIAL_CONSUMABLE_LIMIT, ClassTrialView
from asterion.application.prologue import CombatView
from asterion.bot import class_trial_scene_texts as scenes
from asterion.bot import class_trial_texts as texts
from asterion.bot.asset_catalog import npc_key
from asterion.bot.combat_ui import (
    ClassTrialActionCallback,
    class_trial_action_ids,
    class_trial_target_ids,
    dungeon_enemy_names,
    render_combat,
    trial_target_cards,
)
from asterion.bot.creation_ui import COPY, Screen
from asterion.bot.prologue_ui import art_label
from asterion.bot.ui_format import back_home, blocks
from asterion.domain.arts import (
    ERRANTE_ART_IDS,
    LUMINAR_ART_IDS,
    ORACULO_ART_IDS,
    SENTINEL_ART_IDS,
    TECELAO_ART_IDS,
    VIGIA_ART_IDS,
)
from asterion.domain.class_trials import class_player_actions
from asterion.domain.combat import Combat

VAEL_IMAGE = npc_key("vael orin")
CLASS_LABELS = {
    "sentinela": "SENTINELA",
    "errante": "ERRANTE",
    "vigia": "VIGIA",
    "tecelao": "TECELÃO",
    "oraculo": "ORÁCULO",
    "luminar": "LUMINAR",
}
CLASS_STAGES = {
    "sentinela": (
        ("Suportar", "Enfrente o impacto no momento certo."),
        ("Abrir a Guarda", "Encontre a abertura do Eco Blindado."),
        ("Guardar e Revidar", "Combine defesa e resposta."),
    ),
    "errante": (
        ("Primeiro Corte", "Aplique pressão com precisão."),
        ("Passo entre Golpes", "Responda à ameaça anunciada."),
        ("A Brecha", "Aproveite a abertura do Eco."),
    ),
    "vigia": (
        ("Marcar", "Observe o alvo e prepare sua resposta."),
        ("Três Disparos", "Enfrente as camadas de proteção."),
        ("O Momento do Tiro", "Escolha o momento do disparo."),
    ),
    "tecelao": (
        ("Acender", "Apresente a Chama Tecida à sequência."),
        ("Romper", "Enfrente os Ecos menores em conjunto."),
        ("Entrelaçar", "Alterne suas Artes e a defesa."),
    ),
    "oraculo": (
        ("O Sinal", "Observe o efeito do sinal no confronto."),
        ("Antes do Golpe", "Antecipe a ameaça anunciada."),
        ("O Futuro Possível", "Decida quando agir e quando se preservar."),
    ),
    "luminar": (
        ("Sustentar", "Mantenha o Eco Aliado em segurança."),
        ("Julgar", "Contenha a recuperação do Eco."),
        ("Escolha de Prioridade", "Decida como responder à pressão."),
    ),
}
_ROMAN = {1: "I", 2: "II", 3: "III"}


class ClassTrialPageCallback(CallbackData, prefix="trial"):
    action: str
    version: str

    @classmethod
    def for_action(cls, action: str, version: int):
        return cls(action=action, version=_base36(version))

    @property
    def state_version(self) -> int:
        return _from_base36(self.version)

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


def _class_icon(character_class: str) -> str:
    copy = COPY.get(f"class:{character_class}", "")
    return copy.split(" ", 1)[0] if copy else "🎭"


def _class_title(character_class: str) -> str:
    return CLASS_LABELS.get(character_class, "CLASSE")


def _stage(character_class: str, stage: int) -> tuple[str, str]:
    rows = CLASS_STAGES.get(character_class, ())
    if 1 <= stage <= len(rows):
        return rows[stage - 1]
    return "Etapa", "Observe o Eco e avance."


def _button(text: str, callback: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(text=text, callback_data=callback)


def _keyboard(rows: list[list[InlineKeyboardButton]]) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=rows)


def _class_path_screen(view: ClassTrialView) -> Screen:
    rows: list[list[InlineKeyboardButton]] = []
    lines = ["🎭 Caminho", ""]
    if view.kind == "completed" or view.status == "completed":
        lines.extend(
            [
                "✅ Provação · Concluída",
                "✨ Escolha de Caminho · Pendente",
                "",
                "ℹ️ A primeira Arte do Caminho será desbloqueada no Nv.12.",
            ]
        )
    elif view.kind == "active":
        stage = view.current_stage or 1
        lines.extend(
            [
                "🔄 Provação · Em Andamento",
                f"Etapa {_ROMAN.get(stage, stage)}/III",
            ]
        )
        rows.append(
            [
                _button(
                    "Retomar Provação",
                    ClassTrialPageCallback.for_action("resume", view.state_version).pack(),
                )
            ]
        )
    elif view.status == "ready":
        stage = view.current_stage or 1
        lines.extend(
            [
                "🔄 Provação · Em Andamento",
                f"Etapa {_ROMAN.get(stage, stage)}/III",
            ]
        )
        rows.append(
            [
                _button(
                    "Retomar Provação",
                    ClassTrialPageCallback.for_action("resume", view.state_version).pack(),
                )
            ]
        )
    elif view.kind == "available":
        lines.append("✨ Provação de Classe · Disponível")
        rows.append(
            [
                _button(
                    "Iniciar Provação",
                    ClassTrialPageCallback.for_action("begin", view.state_version).pack(),
                )
            ]
        )
    elif view.blocker == "level" or view.level < 10:
        lines.append("🔒 Provação de Classe · Nv.10")
    elif view.blocker == "location":
        lines.append("🔒 Provação de Classe")
        lines.append("A Provação aguarda no refúgio da Região.")
    elif view.blocker == "foreground":
        lines.append("🔒 Provação de Classe")
        lines.append("Conclua a atividade em andamento para acessar.")
    else:
        lines.append("🔒 Provação de Classe · Indisponível")

    rows.append([_button("← Personagem", "character:root")])
    return Screen("\n".join(lines), "class_trial", _keyboard(rows))


def _trial_screen(
    title: str,
    narration: str,
    speech: str,
    rows: list[list[InlineKeyboardButton]],
    *extra: str,
    back: str = "character:path",
) -> Screen:
    """Molde das Provações: título, narração em itálico, fala de Vael e botões."""
    text = blocks(title, f"<i>{escape(narration)}</i>", escape(speech), *extra)
    return Screen(text, VAEL_IMAGE, _keyboard([*rows, *back_home(back)]), "HTML")


def _trial_button(label: str, action: str, version: int) -> list[list[InlineKeyboardButton]]:
    return [[_button(label, ClassTrialPageCallback.for_action(action, version).pack())]]


def render_trial_intro(rows, status: str = "") -> Screen:
    return _trial_screen(
        "🎖️ <b>Provações de Classe</b>",
        texts.INTRO_NARRATION,
        texts.INTRO_SPEECH,
        rows,
        status,
        back="refuge:darian",
    )


def render_trial_resume(view: ClassTrialView) -> Screen:
    stage = view.current_stage or 1
    narration, speech = scenes.RESUME[view.character_class][stage]
    return _trial_screen(
        "🎖️ <b>Provação de Classe</b>",
        narration,
        speech,
        _trial_button("⚔️ Retomar Provação", "resume", view.state_version),
        back="refuge:darian",
    )


def render_trial_completed(character_class: str, choose_path: bool = True) -> Screen:
    rows = [[_button("🎭 Escolher Caminho", "path:choose")]] if choose_path else []
    narration, speech = scenes.COMPLETED[character_class]
    return _trial_screen(
        "🎖️ <b>Provação Concluída</b>",
        narration,
        speech,
        rows,
        back="refuge:darian",
    )


_STAGE_TITLES = {1: "Primeira", 2: "Segunda", 3: "Terceira"}


def render_stage_won(view: ClassTrialView) -> Screen:
    previous = max(view.completed_stages)
    return _trial_screen(
        f"🏆 <b>{_STAGE_TITLES[previous]} Etapa Concluída</b>",
        *scenes.WON[view.character_class][previous],
        _trial_button("⚔️ Próxima Etapa", "stage", view.state_version),
    )


def _stage_screen(view: ClassTrialView) -> Screen:
    stage = view.current_stage or 1
    if view.retry_available:
        rows = _trial_button("⚔️ Lutar Novamente", "retry", view.state_version)
        if view.stalled:
            return _trial_screen(
                "🌀 <b>Círculo Estagnado</b>",
                scenes.STALLED_NARRATION[view.character_class][stage],
                texts.STALLED_SPEECH[view.character_class][stage],
                rows,
            )
        return _trial_screen(
            "💀 <b>Caiu no Círculo</b>", *scenes.DEFEAT[view.character_class][stage], rows
        )
    narration, speech = texts.BEFORE_STAGE[view.character_class][stage]
    return _trial_screen(
        "🎖️ <b>Provação de Classe</b>",
        narration,
        speech,
        _trial_button("⚔️ Lutar", "start", view.state_version),
    )


# Artes que a etapa exige: cada grupo pede pelo menos uma das Artes listadas.
_S, _E, _V = SENTINEL_ART_IDS, ERRANTE_ART_IDS, VIGIA_ART_IDS
_T, _O, _L = TECELAO_ART_IDS, ORACULO_ART_IDS, LUMINAR_ART_IDS
REQUIRED_ARTS: dict[str, dict[int, tuple[tuple[str, ...], ...]]] = {
    "sentinela": {2: ((_S["quebra_postura"],),), 3: ((_S["impacto_resoluto"],),)},
    "errante": {
        1: ((_E["ferida_profunda"],),),
        2: ((_E["passo_velado"],),),
        3: ((_E["golpe_oportuno"],),),
    },
    "vigia": {
        1: ((_V["marca_da_presa"],),),
        3: (
            (_V["olho_da_vigilia"],),
            (_V["disparo_preciso"], _V["marca_da_presa"], _V["saraivada"]),
        ),
    },
    "tecelao": {
        1: ((_T["chama_tecida"],),),
        2: ((_T["ruptura_da_trama"],),),
        3: (
            (_T["veu_entrelacado"],),
            (_T["fio_cortante"], _T["chama_tecida"], _T["ruptura_da_trama"]),
        ),
    },
    "oraculo": {1: ((_O["sinal_funesto"],),), 3: ((_O["ruina_predita"],),)},
    "luminar": {
        1: ((_L["renovacao"], _L["egide_solar"]),),
        2: ((_L["julgamento"],),),
        3: ((_L["renovacao"], _L["egide_solar"], _L["julgamento"], _L["fulgor"]),),
    },
}


def required_art_status(
    character_class: str, stage: int, equipped: tuple[str, ...]
) -> list[tuple[bool, str]]:
    """(tem, nome) para cada exigência da etapa; alternativas aparecem com "ou"."""
    rows = []
    for group in REQUIRED_ARTS.get(character_class, {}).get(stage, ()):
        actions = class_player_actions(character_class, group)
        names = [art_label(actions[art].name, art, actions[art]) for art in group]
        owned = [name for art, name in zip(group, names, strict=True) if art in equipped]
        rows.append((bool(owned), owned[0] if owned else " ou ".join(names)))
    return rows


def arts_to_equip(character_class: str, equipped: tuple[str, ...]) -> tuple[str, ...]:
    """Artes que atendem às três etapas, aproveitando as que o jogador já usa."""
    chosen: list[str] = []
    stages = REQUIRED_ARTS.get(character_class, {})
    for stage in sorted(stages):
        for group in stages[stage]:
            if any(art in chosen for art in group):
                continue
            chosen.append(next((art for art in group if art in equipped), group[0]))
    return tuple(chosen)


def render_missing_arts(view: ClassTrialView) -> Screen:
    stage = view.current_stage or 1
    return _trial_screen(
        "🎖️ <b>Provação de Classe</b>",
        scenes.MISSING_ARTS_NARRATION[view.character_class][stage],
        texts.MISSING_ARTS_SPEECH,
        _trial_button("🧿 Atualizar Artes", "equip", view.state_version),
    )


def render_arts_ready(view: ClassTrialView) -> Screen:
    narration, speech = scenes.ARTS_READY[view.character_class][view.current_stage or 1]
    return _trial_screen(
        "🎖️ <b>Provação de Classe</b>",
        narration,
        speech,
        _trial_button("⚔️ Lutar", "start", view.state_version),
    )


def render_class_trial(view: ClassTrialView) -> Screen:
    if view.kind in {"ready", "between_attempts"}:
        return _stage_screen(view)
    if view.kind == "completed":
        return render_trial_completed(view.character_class)
    return _class_path_screen(view)

def render_class_path(view: ClassTrialView) -> Screen:
    """Render the Character → Path overview, independently of the stage view."""
    return _class_path_screen(view)


def render_trial_combat(
    view: ClassTrialView, combat: Combat, consumables: dict | None = None
) -> Screen:
    stage = view.current_stage or 1
    # Na luta, a cena da etapa substitui o título e dá a pista do que fazer.
    caption = texts.COMBAT_NARRATION[view.character_class][stage]
    combat_view = CombatView(
        activity_id=view.attempt_id or UUID(int=0),
        encounter_id=view.encounter_id or UUID(int=0),
        character_id=view.character_id,
        combat=combat,
        stage="combat",
        xp=0,
        context="class_trial",
        trial_stage_caption=caption,
        **(consumables or {}),
    )
    return _with_echo_art(view, render_combat(combat_view))


def _with_echo_art(view: ClassTrialView, screen: Screen) -> Screen:
    """Imagem do Eco da etapa. A semente é o encontro: a variante é escolhida ao entrar
    na luta e não muda a cada turno (trocar a foto pesaria o combate)."""
    return replace(
        screen,
        image_key=f"class_trial_echo.{view.character_class}.{view.current_stage or 1}",
        media_seed=f"encounter:{view.encounter_id or view.attempt_id}",
    )


async def trial_consumable_fields(service, actor: int, combat: Combat) -> dict:
    options, quantities = await service.consumables(actor, combat)
    return {
        "consumable_options": options,
        "consumable_quantities": quantities,
        "consumable_budget_limit": max(0, TRIAL_CONSUMABLE_LIMIT - combat.consumable_uses),
    }


async def render_class_trial_view(service, actor: int, view: ClassTrialView) -> Screen:
    if view.kind == "active" and view.attempt_id is not None:
        combat = await service.combat(actor, view.attempt_id)
        if combat is not None:
            fields = await trial_consumable_fields(service, actor, combat)
            return render_trial_combat(view, combat, fields)
    return render_class_trial(view)


def render_trial_targets(
    view: ClassTrialView, combat: Combat, action_index: int
) -> Screen:
    actions = class_trial_action_ids(combat)
    if not 0 <= action_index < len(actions):
        return render_trial_combat(view, combat)
    action_id = actions[action_index]
    targets = class_trial_target_ids(combat, action_id)
    names = dungeon_enemy_names(combat)
    buttons: list[InlineKeyboardButton] = []
    keys: list[str] = []
    by_id = {item.id: item for item in combat.fighters.values()}
    # Mesma ordem do painel (o mais forte primeiro); o índice do botão segue o do alvo.
    ordered = sorted(
        enumerate(targets),
        key=lambda pair: (-by_id[pair[1]].stats.hp, pair[1]) if pair[1] in by_id else (0, pair[1]),
    )
    for index, target_id in ordered:
        key = next(
            (key for key, item in combat.fighters.items() if item.id == target_id), None
        )
        if key is None or combat.fighters[key].hp <= 0:
            continue
        fighter = combat.fighters[key]
        ally = fighter.side == "player" or fighter.id == "player"
        keys.append(key)
        buttons.append(
            _button(
                f"✨ {fighter.name}" if ally else f"👻 {names.get(key, fighter.name)}",
                ClassTrialActionCallback.for_intent(
                    view.attempt_id,
                    combat.version,
                    action_index,
                    _base36(index),
                ).pack(),
            )
        )
    if not buttons:
        return render_trial_combat(view, combat)
    rows = [[button] for button in buttons]
    rows.append(
        [
            _button(
                "↩️ Retornar",
                ClassTrialActionCallback.for_intent(
                    view.attempt_id,
                    combat.version,
                    action_index,
                    "b",
                ).pack(),
            )
        ]
    )
    narration = scenes.TARGET_NARRATION[view.character_class][view.current_stage or 1]
    lines = [f"👻 <i>{escape(narration)}</i>", ""]
    lines.extend(trial_target_cards(combat, keys, "player"))
    screen = Screen("\n".join(lines).rstrip(), "class_trial", _keyboard(rows), "HTML")
    return _with_echo_art(view, screen)
