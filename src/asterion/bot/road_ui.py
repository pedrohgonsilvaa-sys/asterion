"""Player-facing screens for the Estrada loop."""
# ruff: noqa: E501

from datetime import UTC, datetime
from html import escape

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.prologue import CombatView
from asterion.application.road import (
    ALTOS_ABRIGO_LABEL,
    ALTOS_BASTILHA_LABEL,
    ALTOS_CORACAO_LABEL,
    ALTOS_ESCARPA_LABEL,
    ALTOS_PEDREIRAS_LABEL,
    ALTOS_PONTES_LABEL,
    ALTOS_REGION_LABEL,
    BOSQUE,
    CAMARA,
    CHARNECA,
    CONFINS_CAMARA_REGENCIA_LABEL,
    CONFINS_ESTRADAS_AUSENTES_LABEL,
    CONFINS_FRATURAS_LIMIAR_LABEL,
    CONFINS_MARCHA_LABEL,
    CONFINS_NO_CENTRAL_LABEL,
    CONFINS_REGION_LABEL,
    CONFINS_ULTIMO_REFUGIO_LABEL,
    HUB_DESTINATION_LABELS,
    NARETH_CAMARA_LABEL,
    NARETH_CAMPINAS,
    NARETH_CAMPOS,
    NARETH_CANAIS,
    NARETH_OBSERVATORIO,
    NARETH_POSTO,
    NARETH_REGION,
    REFUGE,
    ROAD,
    RUINS,
    TRAVEL_LOCATIONS,
    VARZEAS_BREJOS,
    VARZEAS_CAMARA_LABEL,
    VARZEAS_DIQUES,
    VARZEAS_GALERIAS,
    VARZEAS_HORTOS,
    VARZEAS_PORTO,
    VARZEAS_REGION,
    VDE_BAIXIOS,
    VDE_BERCO,
    VDE_CLAUSTRO,
    VDE_GARGANTA,
    VDE_MATA,
    VDE_REGION,
    VDE_VIGILIA,
    RoadView,
)
from asterion.bot.asset_catalog import location_key, with_creature_art
from asterion.bot.combat_ui import render_combat
from asterion.bot.creation_ui import Screen
from asterion.bot.tdo_hub_ui import BACK_TO_REFUGE, refuge_hub_rows, render_camara
from asterion.domain.road import LOCATION_LEVEL_BANDS


def _round_token(view) -> str:
    round_id = getattr(view, "round_id", None)
    return round_id.hex if round_id is not None else ""


def _round_consumable_state(view) -> str:
    active = []
    if view.prepared_heal:
        active.append("Cura")
    if view.prepared_purify:
        active.append("Purificação")
    return " + ".join(active) if active else "Nenhum"


def _round_timer(view) -> str:
    if view.next_resolution_at is None:
        return "00:00"
    remaining = max(0, int((view.next_resolution_at - datetime.now(UTC)).total_seconds()))
    minutes, seconds = divmod(remaining, 60)
    return f"{minutes:02d}:{seconds:02d}"


def _reward_block(view) -> str:
    if not view.reward_lines:
        return ""
    return "\n\n🎁 Recompensas\n\n" + "\n".join(view.reward_lines)


def _location_copy(location: str) -> tuple[str, str]:
    if location not in TRAVEL_LOCATIONS:
        return "📍 Local indisponível", "Estado da jornada indisponível"
    icon = {
        CHARNECA: "🌑",
        BOSQUE: "🌲",
        RUINS: "🪨",
        VDE_GARGANTA: "🪢",
        VDE_VIGILIA: "🌫️",
        VDE_MATA: "🌿",
        VDE_BAIXIOS: "🌫️",
        VDE_CLAUSTRO: "🪨",
        NARETH_CAMPINAS: "🌾",
        NARETH_POSTO: "🏘️",
        NARETH_CANAIS: "〰️",
        NARETH_CAMPOS: "🌾",
        NARETH_OBSERVATORIO: "🧭",
        VARZEAS_DIQUES: "🧱",
        VARZEAS_PORTO: "⚓",
        VARZEAS_BREJOS: "🌫️",
        VARZEAS_HORTOS: "🌱",
        VARZEAS_GALERIAS: "🧱",
        ALTOS_ESCARPA_LABEL: "⛰️",
        ALTOS_ABRIGO_LABEL: "🏘️",
        ALTOS_PONTES_LABEL: "🌉",
        ALTOS_PEDREIRAS_LABEL: "⛏️",
        ALTOS_BASTILHA_LABEL: "🏰",
        ALTOS_CORACAO_LABEL: "🌋",
        CONFINS_MARCHA_LABEL: "🌫️",
        CONFINS_ULTIMO_REFUGIO_LABEL: "🏚️",
        CONFINS_ESTRADAS_AUSENTES_LABEL: "🧭",
        CONFINS_FRATURAS_LIMIAR_LABEL: "🌫️",
        CONFINS_NO_CENTRAL_LABEL: "🧭",
        CONFINS_CAMARA_REGENCIA_LABEL: "🏛️",
    }.get(location, "🔥")
    if location == VDE_BERCO:
        return f"🌿 {location}", f"{VDE_REGION} · Local de clímax"
    if location == VARZEAS_CAMARA_LABEL:
        return f"🏛️ {location}", f"{VARZEAS_REGION} · Local de clímax"
    low, high = LOCATION_LEVEL_BANDS.get(location, (1, 10))
    region = (
        NARETH_REGION
        if location in {NARETH_CAMPINAS, NARETH_POSTO, NARETH_CANAIS, NARETH_CAMPOS, NARETH_OBSERVATORIO, NARETH_CAMARA_LABEL}
        else ALTOS_REGION_LABEL
        if location in {ALTOS_ESCARPA_LABEL, ALTOS_ABRIGO_LABEL, ALTOS_PONTES_LABEL, ALTOS_PEDREIRAS_LABEL, ALTOS_BASTILHA_LABEL, ALTOS_CORACAO_LABEL}
        else CONFINS_REGION_LABEL
        if location in {CONFINS_MARCHA_LABEL, CONFINS_ULTIMO_REFUGIO_LABEL, CONFINS_ESTRADAS_AUSENTES_LABEL, CONFINS_FRATURAS_LIMIAR_LABEL, CONFINS_NO_CENTRAL_LABEL, CONFINS_CAMARA_REGENCIA_LABEL}
        else VARZEAS_REGION
        if location in {VARZEAS_DIQUES, VARZEAS_PORTO, VARZEAS_BREJOS, VARZEAS_HORTOS, VARZEAS_GALERIAS}
        else VDE_REGION
        if location in {VDE_GARGANTA, VDE_VIGILIA, VDE_MATA, VDE_BAIXIOS, VDE_CLAUSTRO}
        else "Terras do Ocaso"
    )
    return f"{icon} {location}", f"{region} · Nv. {low}–{high}"


def _recovery_route(view) -> InlineKeyboardButton | None:
    attempt_suffix = (
        f":{view.attempt_id.hex}"
        if view.kind == "exploration" and view.attempt_id is not None
        else ""
    )
    if not view.route_available:
        return None
    # v1.0.18 (33.1): só o Refúgio liga a um Local; recuperado em outro Local, o
    # caminho de volta passa pelo hub (Voltar ao Refúgio).
    label = {
        CHARNECA: "Retornar à Charneca",
        BOSQUE: "Retornar ao Bosque",
        RUINS: "Retornar às Ruínas",
    }.get(view.location)
    if label is not None and view.recovery_location == REFUGE:
        return InlineKeyboardButton(
            text=label,
            callback_data=f"road:route:{_route_key(view.location)}{attempt_suffix}",
        )
    return None


def _route_key(location: str) -> str:
    return {
        REFUGE: "refuge",
        ROAD: "road",
        CAMARA: "camara",
        CHARNECA: "charneca",
        BOSQUE: "bosque",
        RUINS: "ruinas",
        ALTOS_ESCARPA_LABEL: "altos_escarpa",
        ALTOS_ABRIGO_LABEL: "altos_abrigo",
        ALTOS_PONTES_LABEL: "altos_pontes",
        ALTOS_PEDREIRAS_LABEL: "altos_pedreiras",
        ALTOS_BASTILHA_LABEL: "altos_bastilha",
        ALTOS_CORACAO_LABEL: "altos_coracao",
        CONFINS_MARCHA_LABEL: "confins_marcha",
        CONFINS_ULTIMO_REFUGIO_LABEL: "confins_ultimo_refugio",
        CONFINS_ESTRADAS_AUSENTES_LABEL: "confins_estradas_ausentes",
        CONFINS_FRATURAS_LIMIAR_LABEL: "confins_fraturas_limiar",
        CONFINS_NO_CENTRAL_LABEL: "confins_no_central",
        CONFINS_CAMARA_REGENCIA_LABEL: "confins_camara_regencia",
    }[location]


_TDO_DESBRAVAR_LOCALS = frozenset({ROAD, CHARNECA, BOSQUE, RUINS, CAMARA})


def _local_return(location: str, attempt_id=None) -> InlineKeyboardButton:
    callback_data = (
        f"road:local:{attempt_id.hex}"
        if attempt_id is not None
        else "road:local"
    )
    return InlineKeyboardButton(
        text=f"← {location}", callback_data=callback_data
    )


def _round_screen(view) -> Screen | None:
    if not getattr(view, "kind", "").startswith("round_"):
        return None
    if view.kind == "round_select":
        return render_round_selection(view)
    token = _round_token(view)
    if view.location == VDE_GARGANTA:
        place = "Garganta dos Laços\nVales dos Enforcados · Nv. 11–14"
        local_line = "Garganta dos Laços · Vales dos Enforcados"
    elif view.location == VDE_MATA:
        place = "Mata Suspensa\nVales dos Enforcados · Nv. 13–17"
        local_line = "Mata Suspensa · Vales dos Enforcados"
    elif view.location == VDE_BAIXIOS:
        place = "Baixios Enredados\nVales dos Enforcados · Nv. 15–18"
        local_line = "Baixios Enredados · Vales dos Enforcados"
    elif view.location == VDE_CLAUSTRO:
        place = "Claustro das Raízes\nVales dos Enforcados · Nv. 18–20"
        local_line = "Claustro das Raízes · Vales dos Enforcados"
    elif view.location == CHARNECA:
        place = "🌑 Charneca da Fuligem\nTerras do Ocaso · Nv. 3–5"
        local_line = "Charneca da Fuligem · Terras do Ocaso"
    elif view.location == BOSQUE:
        place = "🌲 Bosque Calcinado\nTerras do Ocaso · Nv. 5–8"
        local_line = "Bosque Calcinado · Terras do Ocaso"
    elif view.location == RUINS:
        place = "🪨 Ruínas do Vigia\nTerras do Ocaso · Nv. 8–10"
        local_line = "Ruínas do Vigia · Terras do Ocaso"
    else:
        # Preserve the established Estrada copy while using the Round snapshot.
        place = "Estrada das Cinzas\nTerras do Ocaso · Nv. 1–10"
        local_line = "Estrada das Cinzas · Terras do Ocaso"
    if view.kind == "round_prepare":
        text = (
            "🏕️ Ronda de Caça\n"
            f"{place}\n\n"
            f"❤️ HP · <code>{view.hp}/{view.max_hp}</code>\n"
            f"⚡ Vigor · <code>{view.vigor}/{view.max_vigor}</code>\n\n"
            f"🎯 Ronda · {view.batch_size} Encontros\n"
            "⏱️ Cadência · 3 min por Encontro\n"
            f"🧪 Consumíveis · {_round_consumable_state(view)}"
        )
        keyboard = [
            [
                InlineKeyboardButton(
                    text="Consumíveis",
                    callback_data=f"road:round:cons:{token}:{view.state_version}",
                )
            ],
            [
                InlineKeyboardButton(
                    text="Iniciar Ronda",
                    callback_data=f"road:round:start:{token}:{view.state_version}",
                )
            ],
            [InlineKeyboardButton(text=f"← {view.location}", callback_data=f"road:round:back:{token}")],
        ]
        return Screen(
            text,
            "road_round_prepare",
            InlineKeyboardMarkup(inline_keyboard=keyboard),
            parse_mode="HTML",
        )
    if view.kind == "round_consumables":
        lines = [
            "🧪 Consumíveis da Ronda",
            f"{view.location} · Terras do Ocaso",
            "",
        ]
        buttons = []
        if view.heal_quantity > 0 or view.purify_quantity > 0:
            lines.append("🎒 Consumíveis Elegíveis")
            lines.append("")
            if view.heal_quantity > 0:
                lines.extend(
                    [
                        f"1 🧪 Poção de Cura · {view.heal_quantity}",
                        (
                            "🟢 Uso Automático · Ativo"
                            if view.prepared_heal
                            else "⚪ Uso Automático · Inativo"
                        ),
                        "",
                    ]
                )
                buttons.append(
                    InlineKeyboardButton(
                        text="1",
                        callback_data=(
                            f"road:round:toggle:h:{token}:{view.state_version}"
                        ),
                    )
                )
            if view.purify_quantity > 0:
                lines.extend(
                    [
                        f"2 🧪 Preparado de Purificação · {view.purify_quantity}",
                        (
                            "🟢 Uso Automático · Ativo"
                            if view.prepared_purify
                            else "⚪ Uso Automático · Inativo"
                        ),
                        "",
                    ]
                )
                buttons.append(
                    InlineKeyboardButton(
                        text="2",
                        callback_data=(
                            f"road:round:toggle:p:{token}:{view.state_version}"
                        ),
                    )
                )
            lines.append(
                "⚠️ Somente Consumíveis com Uso Automático ativo poderão ser utilizados durante este lote."
            )
        else:
            lines.append(
                "⚠️ Nenhum Consumível elegível está disponível no Inventário para esta Ronda."
            )
        keyboard = []
        if buttons:
            keyboard.append(buttons)
        keyboard.append(
            [
                InlineKeyboardButton(
                    text="← Ronda",
                    callback_data=f"road:round:prepare:view:{token}:{view.state_version}",
                )
            ]
        )
        return Screen(
            "\n".join(lines),
            "road_round_consumables",
            InlineKeyboardMarkup(inline_keyboard=keyboard),
        )
    if view.kind == "round_active":
        text = (
            "🏕️ Ronda de Caça · Andamento\n"
            f"{local_line}\n\n"
            f"⚔️ Encontros · {view.completed_encounters}/{view.batch_size}\n\n"
            f"❤️ HP · {view.hp}\n"
            f"⚡ Vigor · {view.vigor}\n\n"
            f"⏱️ Próximo Encontro · {_round_timer(view)}"
        )
        if view.cancel_requested:
            text += "\n\n⏳ Cancelamento · Após o Encontro Atual"
            keyboard = []
        else:
            keyboard = [
                [
                    InlineKeyboardButton(
                        text="Cancelar Ronda",
                        callback_data=f"road:round:cancel:{token}:{view.state_version}",
                    )
                ]
            ]
        return Screen(
            text,
            "road_round_active",
            InlineKeyboardMarkup(inline_keyboard=keyboard) if keyboard else None,
        )
    if view.kind == "round_interrupted":
        creature = escape(view.creature or "Elite")
        flavor = f"\n\n{escape(view.result_text)}" if view.result_text else ""
        text = (
            "🏕️ Ronda de Caça · Interrompida\n"
            f"{local_line}\n\n"
            f"⚔️ Encontros · {view.completed_encounters}/{view.batch_size}\n"
            "⚠️ Motivo · Elite Encontrado\n\n"
            f"🐺 {creature} · Nv. {view.enemy_level}"
            f"{flavor}"
        )
        keyboard = [[
            InlineKeyboardButton(
                text="Enfrentar Elite",
                callback_data=f"road:round:elite:{token}:{view.state_version}",
            )
        ]]
        return Screen(
            text,
            "road_round_elite",
            InlineKeyboardMarkup(inline_keyboard=keyboard),
            parse_mode="HTML",
        )
    if view.kind == "round_completed":
        text = (
            "🏆 Ronda de Caça · Concluída\n"
            f"{view.location} · Terras do Ocaso\n\n"
            f"⚔️ Encontros · {view.completed_encounters}/{view.batch_size}"
            f"{_reward_block(view)}"
        )
        return Screen(
            text,
            "road_round_result",
            InlineKeyboardMarkup(
                inline_keyboard=[
                    [
                        InlineKeyboardButton(text=f"← {view.location}", callback_data=f"road:round:back:{token}")
                    ]
                ]
            ),
        )
    if view.kind == "round_cancelled":
        text = (
            "🏕️ Ronda de Caça · Cancelada\n"
            f"{view.location} · Terras do Ocaso\n\n"
            f"⚔️ Encontros · {view.completed_encounters}/{view.batch_size}\n\n"
            "✅ A Ronda foi encerrada. Os encontros já concluídos permanecem registrados."
            f"{_reward_block(view)}"
        )
        return Screen(
            text,
            "road_round_result",
            InlineKeyboardMarkup(
                inline_keyboard=[
                    [
                        InlineKeyboardButton(text=f"← {view.location}", callback_data=f"road:round:back:{token}")
                    ]
                ]
            ),
        )
    if view.kind == "round_defeated":
        recovery = (
            f"🔥 {view.recovery_brazier}\n"
            f"{view.recovery_location} · Terras do Ocaso\n\n"
            if view.recovery_brazier and view.recovery_location
            else "🔥 Braseiro da Estrada\nEstrada das Cinzas · Terras do Ocaso\n\n"
        )
        text = (
            "💀 Ronda de Caça · Derrota\n\n"
            f"{recovery}"
            f"{'⚔️ PvPvE · Derrota\n' if view.end_reason == 'pvpve_defeat' else ''}"
            f"⚔️ Encontros · {view.completed_encounters}/{view.batch_size}\n"
            "❤️ HP · Restaurado"
            f"{_reward_block(view)}"
        )
        keyboard = []
        route_button = _recovery_route(view)
        if route_button is not None:
            keyboard.append([route_button])
        keyboard.append([InlineKeyboardButton(text=f"← {view.recovery_location or view.location}", callback_data=f"road:round:back:{token}")])
        return Screen(
            text,
            "brazier_estrada" if view.recovery_location in {None, ROAD} else "road_defeat",
            InlineKeyboardMarkup(inline_keyboard=keyboard),
        )
    if view.kind == "round_ended":
        reason = ""
        if view.end_reason == "hp":
            reason = "❤️ HP · Abaixo do Limite Seguro"
        elif view.end_reason == "vigor":
            reason = "⚡ Vigor · Insuficiente"
        elif view.end_reason == "pvpve_context_changed":
            reason = "⚠️ Contexto da busca por rival indisponível"
        elif view.end_reason in {"inventory", "pending", "inventory_pending"}:
            parts = []
            if view.inventory_blocked:
                parts.append("🎒 Inventário · Espaço Insuficiente")
            if view.pending_blocked:
                parts.append("📦 Entregas Pendentes · Limite Atingido")
            reason = "\n".join(parts)
        text = (
            "🏕️ Ronda de Caça · Encerrada\n"
            f"{view.location} · Terras do Ocaso\n\n"
            f"⚔️ Encontros · {view.completed_encounters}/{view.batch_size}\n\n"
            f"{reason}"
            f"{_reward_block(view)}"
        )
        keyboard = []
        corrective = []
        if view.inventory_blocked:
            corrective.append(
                InlineKeyboardButton(text="Inventário", callback_data="inventory:root")
            )
        if view.pending_blocked:
            corrective.append(
                InlineKeyboardButton(
                    text="Entregas Pendentes", callback_data="pending:root"
                )
            )
        if corrective:
            keyboard.append(corrective)
        keyboard.append(
            [InlineKeyboardButton(text=f"← {view.location}", callback_data=f"road:round:back:{token}")]
        )
        return Screen(
            text,
            "road_round_result",
            InlineKeyboardMarkup(inline_keyboard=keyboard),
        )
    return None


def render_road(view: RoadView) -> Screen:
    if view.kind == "invalid_location":
        return Screen(
            "⚠️ Local indisponível\n\n"
            "Não foi possível reconstruir este Local com o estado atual da jornada.",
            "local_invalid",
            InlineKeyboardMarkup(
                inline_keyboard=[
                    [InlineKeyboardButton(text="← Menu", callback_data="menu:back")]
                ]
            ),
        )
    round_screen = _round_screen(view)
    if round_screen is not None:
        return round_screen
    if view.kind == "hunt_queue":
        heading = (
            "🛡️ Ronda · Exposta ao PvPvE"
            if view.pvpve_round_queue
            else "🦌 Caçada · Exposta ao PvPvE"
        )
        text = (
            f"{heading}\n\n"
            f"{_location_copy(view.location)[0]} · Terras do Ocaso\n\n"
            f"{escape(view.result_text or 'Procurando um grupo compatível…')}\n\n"
            "Sem rival compatível, a jornada segue para a presa PvE.\n"
            "⚡ Vigor · Será verificado ao formar o encontro"
        )
        keyboard = InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text="Buscar Rival",
                        callback_data=f"road:pvpve:refresh:q:{view.pvpve_queue_id.hex}",
                    )
                ],
                [
                    InlineKeyboardButton(
                        text="Continuar sem Rival",
                        callback_data=f"road:pvpve:continue:q:{view.pvpve_queue_id.hex}",
                    )
                ],
                *(
                    []
                    if view.pvpve_round_queue
                    else [[
                        InlineKeyboardButton(
                            text="Cancelar Caçada",
                            callback_data=f"road:pvpve:cancel:q:{view.pvpve_queue_id.hex}",
                        )
                    ]]
                ),
            ]
        )
        return Screen(text, "hunt_queue", keyboard, parse_mode="HTML")
    if view.kind == "combat" and view.combat is not None:
        screen = render_combat(
            CombatView(
                view.activity_id,
                view.encounter_id,
                view.character_id,
                view.combat,
                "road",
                0,
                context=view.combat_context,
                combat_actor_key=view.combat_actor_key,
                consumable_options=view.consumable_options,
                consumable_screen=view.consumable_screen,
                selected_consumable_id=view.selected_consumable_id,
                selected_target_id=view.selected_target_id,
                selection_parent=view.selection_parent,
                consumable_notice=view.consumable_notice,
                consumable_quantities=view.consumable_quantities,
                consumable_budget_limit=view.consumable_budget_limit,
                ready_consumable_option=view.ready_consumable_option,
            )
        )
        screen = with_creature_art(screen, view.combat, view.location, view.variant)
        if view.pvpve_round_ai:
            keyboard = InlineKeyboardMarkup(
                inline_keyboard=[
                    [
                        InlineKeyboardButton(
                            text="Assumir Combate",
                            callback_data=f"road:pvpve:takeover:{view.activity_id.hex}",
                        )
                    ]
                ]
            )
            return Screen(
                f"{screen.text}\n\n🤖 A Ronda está sob controle automático.",
                screen.image_key,
                keyboard,
                screen.parse_mode,
                screen.media_seed,
            )
        if view.pvpve_round_takeover:
            return Screen(
                f"{screen.text}\n\n✅ Controle assumido · você agirá na próxima oportunidade.",
                screen.image_key,
                screen.keyboard,
                screen.parse_mode,
                screen.media_seed,
            )
        return screen
    if view.kind in {"hunt_victory", "hunt_defeat"} and _is_tdo_hunt(view):
        return render_tdo_hunt_result(view)
    if view.kind == "hunt_defeat":
        heading = (
            "💀 PvPvE · Derrota"
            if view.combat_context == "pvpve"
            else "💀 Caçada · Derrota"
        )
        result_line = f"\n\n{escape(view.result_text)}" if view.result_text else ""
        if view.recovery_brazier and view.recovery_location:
            text = (
                f"{heading}\n\n"
                f"🔥 {view.recovery_brazier}\n"
                f"{view.recovery_location} · Terras do Ocaso\n\n"
                f"❤️ HP · Restaurado{result_line}"
            )
            keyboard = []
            route_button = _recovery_route(view)
            if route_button is not None:
                keyboard.append([route_button])
            keyboard.append([InlineKeyboardButton(text=f"← {view.recovery_location}", callback_data="road:local")])
        else:
            text = (
                f"{heading}\n\n🔥 Braseiro da Estrada\nEstrada das Cinzas · Terras do Ocaso\n\n"
                f"❤️ HP · Restaurado{result_line}"
            )
            keyboard = [[_local_return(ROAD)]]
        return Screen(text, "road_defeat", InlineKeyboardMarkup(inline_keyboard=keyboard))
    if view.kind == "hunt_prepare":
        title, subtitle = _location_copy(view.location)
        local_block = f"{title} · Local Atual\n{subtitle}"
        text = (
            "🦌 Caçada\n\n"
            f"{local_block}\n\n"
            f"👤 {escape(view.name or 'Personagem')}\n❤️ <code>{view.hp}/{view.max_hp}</code>\n"
            f"⚡ Vigor · <code>{view.vigor}/{view.max_vigor}</code>"
        )
        keyboard = [
            [InlineKeyboardButton(text="Caçar", callback_data="road:hunt")],
            [InlineKeyboardButton(text="Grupo", callback_data="group:root")],
            [_local_return(view.location)],
        ]
        return Screen(text, "hunt_prepare", InlineKeyboardMarkup(inline_keyboard=keyboard), parse_mode="HTML")
    if view.kind == "hunt_victory":
        # UI v1.6.2, 47.3: Vitória · Criatura, Local · Região, Recompensas e [← Caçada].
        # Sem Flavor Text canônico para a Caçada, a linha não é criada.
        region = _location_copy(view.location)[1].split(" · ")[0]
        heading = "🏆 Vitória" + (f" · {escape(view.creature)}" if view.creature else "")
        text = f"{heading}\n{escape(view.location)} · {region}"
        if view.reward_lines:
            text += "\n\n🎁 Recompensas\n\n" + "\n".join(view.reward_lines)
        back_to_hunt = (
            InlineKeyboardButton(
                text="← Caçada", callback_data=f"road:hunt_screen:{view.activity_id.hex}"
            )
            if view.activity_id is not None
            else _local_return(view.location)
        )
        keyboard = [
            *(
                [[InlineKeyboardButton(text="Caçar Novamente", callback_data=f"road:repeat:{view.activity_id.hex}")]]
                if view.activity_id is not None and view.combat_context != "group_hunt"
                else []
            ),
            [back_to_hunt],
        ]
        return Screen(text, "road_victory", InlineKeyboardMarkup(inline_keyboard=keyboard), parse_mode="HTML")
    if view.kind == "exploration":
        title, subtitle = _location_copy(view.location)
        if view.recovery_brazier and view.recovery_location:
            text = (
                "💀 Desbravar · Derrota\n\n"
                f"🔥 {view.recovery_brazier}\n"
                f"{view.recovery_location} · Terras do Ocaso\n"
                "❤️ HP · Restaurado\n\n"
                f"{escape(view.result_text or 'A exploração foi interrompida.')}"
            )
        else:
            text = f"🧭 Desbravar\n\n{title}\n{subtitle}\n\n{escape(view.result_text or '')}"
            if view.result_id == "explore.tdo.charneca.braseiro":
                text += "\n\n🔥 Braseiro do Vento Morto · Descoberto"
            elif view.result_id == "explore.tdo.charneca.cripta":
                text += "\n\n🏰 Cripta do Ocaso · Descoberta\n🧭 Caminho Conhecido"
            elif view.result_id == "explore.tdo.bosque.braseiro":
                text += "\n\n🔥 Braseiro dos Galhos Mortos · Descoberto"
            elif view.result_id == "explore.tdo.bosque.estrutura_enterrada":
                text += "\n\n📖 Códice · Antigos Asterianos atualizado"
        buttons = []
        route_button = _recovery_route(view)
        if route_button is not None:
            buttons.append([route_button])
        if view.location in _TDO_DESBRAVAR_LOCALS:
            # Decisão do autor 2026-11-29: o resultado do Desbravar volta ao menu Desbravar.
            buttons.append([InlineKeyboardButton(text="↩️ Retornar", callback_data="tdo:explore")])
        else:
            buttons.append(
                [
                    _local_return(
                        view.recovery_location or view.location, view.attempt_id
                    )
                ]
            )
        return Screen(
            text, "exploration", InlineKeyboardMarkup(inline_keyboard=buttons), parse_mode="HTML"
        )
    if view.kind == "explore_prepare":
        title, subtitle = _location_copy(view.location)
        text = (
            "🧭 Desbravar\n\n"
            f"{title} · Local Atual\n{subtitle}\n\n👤 Solo\n"
            f"❤️ <code>{view.hp}/{view.max_hp}</code>\n"
            f"⚡ Vigor · <code>{view.vigor}/{view.max_vigor}</code>"
        )
        keyboard = [
            [InlineKeyboardButton(text="Desbravar", callback_data="road:explore:start")],
            [_local_return(view.location)],
        ]
        return Screen(text, "explore_prepare", InlineKeyboardMarkup(inline_keyboard=keyboard), parse_mode="HTML")
    if view.kind == "explore_cooldown":
        location_line = f"{_location_copy(view.location)[0]}\n\n" if view.location != ROAD else ""
        text = (
            f"🧭 Desbravar\n\n{location_line}"
            "⏳ Desbravar · Disponível em "
            f"<code>{escape(view.result_text or '00:00')}</code>"
        )
        return Screen(
            text,
            "explore_cooldown",
            InlineKeyboardMarkup(inline_keyboard=[[_local_return(view.location)]]),
            parse_mode="HTML",
        )
    if view.kind == "explore_throttle":
        return Screen(
            "Aguarde um instante.",
            "explore_cooldown",
            InlineKeyboardMarkup(inline_keyboard=[[_local_return(view.location)]]),
        )
    if view.kind == "explore_limit":
        location_line = f"{_location_copy(view.location)[0]}\n\n" if view.location != ROAD else ""
        text = (
            f"🧭 Desbravar\n\n{location_line}"
            "🔒 Desbravar · Limite recente atingido\n"
            f"⏳ Disponível em · <code>{escape(view.result_text or '00:00')}</code>"
        )
        return Screen(
            text,
            "explore_limit",
            InlineKeyboardMarkup(inline_keyboard=[[_local_return(view.location)]]),
            parse_mode="HTML",
        )
    if view.kind in {
        "road", "refuge", "charneca", "bosque", "ruinas",
        "vde_garganta", "vde_vigilia", "vde_mata", "vde_baixios", "vde_claustro", "vde_berco",
        "nareth_campinas", "nareth_posto",
    }:
        return render_current_local(
            view,
            explore_state="available" if view.explore_available else None,
        )
    return Screen(
        "Local indisponível.",
        "road",
        InlineKeyboardMarkup(
            inline_keyboard=[[InlineKeyboardButton(text="← Menu", callback_data="menu:back")]]
        ),
    )

def render_current_local(
    view: RoadView,
    *,
    explore_state: str | None = None,
    explore_message: str | None = None,
    dungeon: tuple[str, str] | None = None,
    mission_available: bool = False,
    explore_remaining: int | None = None,
) -> Screen:
    """Render the current Local as the sole entry point for local activities."""
    if view.kind == "invalid_location":
        return Screen(
            "⚠️ Local indisponível\n\n"
            "Não foi possível reconstruir este Local com o estado atual da jornada.",
            "local_invalid",
            InlineKeyboardMarkup(
                inline_keyboard=[
                    [InlineKeyboardButton(text="← Menu", callback_data="menu:back")]
                ]
            ),
        )
    if view.location == CAMARA:
        # v1.0.18 (66.3): tela própria, texto pré/pós P6 de quem vê.
        return render_camara(view.camara_p6_completed)
    title, subtitle = _location_copy(view.location)
    def bar(current, maximum, fill: str) -> str:
        value = min(10, max(0, int(current * 10 / maximum))) if maximum else 0
        return fill * value + "⬜" * (10 - value)

    lines = [
        "📍 Local Atual",
        title,
        subtitle,
        "",
        f"👤 {escape(view.name or 'Personagem')}",
        f"❤️ HP · {view.hp}/{view.max_hp}",
        bar(view.hp, view.max_hp, "🟩"),
        f"⚡ Vigor · {view.vigor}/{view.max_vigor}",
        bar(view.vigor, view.max_vigor, "🟨"),
    ]
    keyboard: list[list[InlineKeyboardButton]] = []
    if view.brazier_id is not None and view.brazier_label is not None:
        lines.extend(["", "❤️ Descansar · Restaura HP"])
        keyboard.append(
            [
                InlineKeyboardButton(
                    text="Descansar",
                    callback_data=f"world:rest:{view.brazier_id}",
                )
            ]
        )
    if not view.activities_hidden and view.location in {
        ROAD, CHARNECA, BOSQUE, RUINS, VDE_GARGANTA, VDE_MATA, VDE_BAIXIOS,
        VDE_CLAUSTRO, NARETH_CAMPINAS, NARETH_CANAIS, NARETH_CAMPOS,
        NARETH_OBSERVATORIO, VARZEAS_DIQUES, VARZEAS_BREJOS, VARZEAS_HORTOS, VARZEAS_GALERIAS,
        ALTOS_ESCARPA_LABEL,
        ALTOS_PEDREIRAS_LABEL,
        ALTOS_BASTILHA_LABEL,
        CONFINS_MARCHA_LABEL,
        CONFINS_ESTRADAS_AUSENTES_LABEL,
        CONFINS_FRATURAS_LIMIAR_LABEL,
        CONFINS_NO_CENTRAL_LABEL,
        CONFINS_CAMARA_REGENCIA_LABEL,
    }:
        lines.append("")
        if view.hunt_enabled:
            lines.append("🦌 Caçada · Disponível")
            keyboard.append([InlineKeyboardButton(text="Caçar", callback_data="road:hunt")])
            keyboard.append([InlineKeyboardButton(text="Grupo", callback_data="group:root")])
        else:
            lines.append("🔒 Caçada · Indisponível no momento")
        if view.familiar and view.hunt_enabled:
            lines.append("🏕️ Ronda de Caça · Disponível")
            keyboard.append([InlineKeyboardButton(text="Ronda", callback_data="world:round")])
        elif view.hunt_enabled:
            lines.append("🔒 Ronda de Caça · Vença uma Caçada neste Local")
        if not view.explore_enabled:
            lines.append("🔒 Desbravar · Indisponível no momento")
        elif explore_state == "available":
            lines.append("🧭 Desbravar · Disponível")
            keyboard.append(
                [InlineKeyboardButton(text="Desbravar", callback_data="road:explore:start")]
            )
        elif explore_state == "cooldown":
            lines.append(
                "⏳ Desbravar · Em recarga"
                + (f" · {escape(explore_message)}" if explore_message else "")
            )
        elif explore_state == "limit":
            lines.append(
                "🔒 Desbravar · Limite recente atingido"
                + (f" · {escape(explore_message)}" if explore_message else "")
            )
        else:
            lines.append("🚫 Desbravar · Indisponível neste Local")
    if view.location in {
        VDE_GARGANTA, VDE_MATA, VDE_BAIXIOS, VDE_CLAUSTRO,
        NARETH_CAMPINAS, NARETH_POSTO, NARETH_CANAIS, NARETH_CAMPOS,
        NARETH_OBSERVATORIO,
        NARETH_CAMARA_LABEL,
        VARZEAS_DIQUES,
        VARZEAS_BREJOS,
        VARZEAS_HORTOS,
        VARZEAS_GALERIAS,
        VARZEAS_CAMARA_LABEL,
        ALTOS_ESCARPA_LABEL,
        ALTOS_ABRIGO_LABEL,
        ALTOS_PONTES_LABEL,
        ALTOS_PEDREIRAS_LABEL,
        ALTOS_BASTILHA_LABEL,
        ALTOS_CORACAO_LABEL,
        CONFINS_MARCHA_LABEL,
        CONFINS_ULTIMO_REFUGIO_LABEL,
        CONFINS_ESTRADAS_AUSENTES_LABEL,
        CONFINS_FRATURAS_LIMIAR_LABEL,
        CONFINS_NO_CENTRAL_LABEL,
        CONFINS_CAMARA_REGENCIA_LABEL,
    }:
        for destination in view.route_destinations:
            route_key, label = {
                (VDE_GARGANTA, VDE_VIGILIA): ("vde_vigilia", "Seguir para a Vigília do Vale"),
                (VDE_VIGILIA, VDE_GARGANTA): ("vde_garganta", "Retornar à Garganta dos Laços"),
                (VDE_VIGILIA, VDE_MATA): ("vde_mata", "Seguir para a Mata Suspensa"),
                (VDE_MATA, VDE_VIGILIA): ("vde_vigilia", "Retornar à Vigília do Vale"),
                (VDE_MATA, VDE_BAIXIOS): ("vde_baixios", "Descer aos Baixios Enredados"),
                (VDE_BAIXIOS, VDE_MATA): ("vde_mata", "Retornar à Mata Suspensa"),
                (VDE_BAIXIOS, VDE_CLAUSTRO): ("vde_claustro", "Seguir para o Claustro das Raízes"),
                (VDE_CLAUSTRO, VDE_BAIXIOS): ("vde_baixios", "Retornar aos Baixios Enredados"),
                (VDE_CLAUSTRO, VDE_BERCO): ("vde_berco", "Seguir para o Berço da Matriarca"),
                (VDE_BERCO, VDE_CLAUSTRO): ("vde_claustro", "Retornar ao Claustro das Raízes"),
                (VDE_BERCO, NARETH_CAMPINAS): ("nareth_campinas", "Atravessar às Campinas do Meridiano"),
                (NARETH_CAMPINAS, VDE_BERCO): ("vde_berco", "Retornar aos Vales dos Enforcados"),
                (NARETH_CAMPINAS, NARETH_POSTO): ("nareth_posto", "Seguir para o Posto de Nareth"),
                (NARETH_POSTO, NARETH_CAMPINAS): ("nareth_campinas", "Retornar às Campinas do Meridiano"),
                (NARETH_POSTO, NARETH_CANAIS): ("nareth_canais", "Seguir para os Canais Secos"),
                (NARETH_CANAIS, NARETH_POSTO): ("nareth_posto", "Retornar ao Posto de Nareth"),
                (NARETH_CANAIS, NARETH_CAMPOS): ("nareth_campos", "Seguir para os Campos Invertidos"),
                (NARETH_CAMPOS, NARETH_CANAIS): ("nareth_canais", "Retornar aos Canais Secos"),
                (NARETH_CAMPOS, NARETH_OBSERVATORIO): ("nareth_observatorio", "Seguir para o Observatório do Eixo"),
                (NARETH_OBSERVATORIO, NARETH_CAMPOS): ("nareth_campos", "Retornar aos Campos Invertidos"),
                (NARETH_OBSERVATORIO, NARETH_CAMARA_LABEL): ("nareth_camara", "Entrar na Câmara do Arconte"),
                (NARETH_CAMARA_LABEL, NARETH_OBSERVATORIO): ("nareth_observatorio", "Retornar ao Observatório do Eixo"),
                (NARETH_CAMARA_LABEL, VARZEAS_DIQUES): ("varzeas_diques", "Atravessar para os Diques Rubros"),
                (VARZEAS_DIQUES, NARETH_CAMARA_LABEL): ("nareth_camara", "Retornar à Câmara do Arconte"),
                (VARZEAS_DIQUES, VARZEAS_PORTO): ("varzeas_porto", "Seguir para o Porto da Salmoura"),
                (VARZEAS_PORTO, VARZEAS_DIQUES): ("varzeas_diques", "Retornar aos Diques Rubros"),
                (VARZEAS_PORTO, VARZEAS_BREJOS): ("varzeas_brejos", "Seguir aos Brejos do Pulso"),
                (VARZEAS_BREJOS, VARZEAS_PORTO): ("varzeas_porto", "Retornar ao Porto da Salmoura"),
                (VARZEAS_BREJOS, VARZEAS_HORTOS): ("varzeas_hortos", "Seguir aos Hortos Hemaris"),
                (VARZEAS_HORTOS, VARZEAS_BREJOS): ("varzeas_brejos", "Retornar aos Brejos do Pulso"),
                (VARZEAS_HORTOS, VARZEAS_GALERIAS): ("varzeas_galerias", "Seguir às Galerias de Transferência"),
                (VARZEAS_GALERIAS, VARZEAS_HORTOS): ("varzeas_hortos", "Retornar aos Hortos Hemaris"),
                (VARZEAS_GALERIAS, VARZEAS_CAMARA_LABEL): ("varzeas_camara", "Seguir à Câmara da Matriz"),
                (VARZEAS_CAMARA_LABEL, VARZEAS_GALERIAS): ("varzeas_galerias", "Retornar às Galerias de Transferência"),
                (VARZEAS_CAMARA_LABEL, ALTOS_ESCARPA_LABEL): ("altos_escarpa", "Atravessar para a Escarpa da Cinza"),
                (ALTOS_ESCARPA_LABEL, VARZEAS_CAMARA_LABEL): ("varzeas_camara", "Retornar à Câmara da Matriz"),
                (ALTOS_ESCARPA_LABEL, ALTOS_ABRIGO_LABEL): ("altos_abrigo", "Seguir para o Abrigo do Peso"),
                (ALTOS_ABRIGO_LABEL, ALTOS_ESCARPA_LABEL): ("altos_escarpa", "Retornar à Escarpa da Cinza"),
                (ALTOS_ABRIGO_LABEL, ALTOS_PONTES_LABEL): ("altos_pontes", "Seguir para Pontes de Fuligem"),
                (ALTOS_PONTES_LABEL, ALTOS_ABRIGO_LABEL): ("altos_abrigo", "Retornar ao Abrigo do Peso"),
                (ALTOS_PONTES_LABEL, ALTOS_PEDREIRAS_LABEL): ("altos_pedreiras", "Seguir para Pedreiras Suspensas"),
                (ALTOS_PEDREIRAS_LABEL, ALTOS_PONTES_LABEL): ("altos_pontes", "Retornar a Pontes de Fuligem"),
                (ALTOS_PEDREIRAS_LABEL, ALTOS_BASTILHA_LABEL): ("altos_bastilha", "Seguir para Bastilha de Carga"),
                (ALTOS_BASTILHA_LABEL, ALTOS_PEDREIRAS_LABEL): ("altos_pedreiras", "Retornar a Pedreiras Suspensas"),
                (ALTOS_BASTILHA_LABEL, ALTOS_CORACAO_LABEL): ("altos_coracao", "Abrir rota ao Coração do Colosso"),
                (ALTOS_CORACAO_LABEL, ALTOS_BASTILHA_LABEL): ("altos_bastilha", "Retornar à Bastilha de Carga"),
                (ALTOS_CORACAO_LABEL, CONFINS_MARCHA_LABEL): ("confins_marcha", "Atravessar aos Confins do Véu"),
                (CONFINS_MARCHA_LABEL, ALTOS_CORACAO_LABEL): ("altos_coracao", "Retornar ao Coração do Colosso"),
                (CONFINS_MARCHA_LABEL, CONFINS_ULTIMO_REFUGIO_LABEL): ("confins_ultimo_refugio", "Seguir para o Último Refúgio"),
                (CONFINS_ULTIMO_REFUGIO_LABEL, CONFINS_MARCHA_LABEL): ("confins_marcha", "Retornar à Marcha Nebulosa"),
                (CONFINS_ULTIMO_REFUGIO_LABEL, CONFINS_ESTRADAS_AUSENTES_LABEL): ("confins_estradas_ausentes", "Seguir para Estradas Ausentes"),
                (CONFINS_ESTRADAS_AUSENTES_LABEL, CONFINS_ULTIMO_REFUGIO_LABEL): ("confins_ultimo_refugio", "Retornar ao Último Refúgio"),
                (CONFINS_ESTRADAS_AUSENTES_LABEL, CONFINS_FRATURAS_LIMIAR_LABEL): ("confins_fraturas_limiar", "Seguir para Fraturas do Limiar"),
                (CONFINS_FRATURAS_LIMIAR_LABEL, CONFINS_ESTRADAS_AUSENTES_LABEL): ("confins_estradas_ausentes", "Retornar às Estradas Ausentes"),
                (CONFINS_FRATURAS_LIMIAR_LABEL, CONFINS_NO_CENTRAL_LABEL): ("confins_no_central", "Seguir para o Nó Central"),
                (CONFINS_NO_CENTRAL_LABEL, CONFINS_FRATURAS_LIMIAR_LABEL): ("confins_fraturas_limiar", "Retornar às Fraturas do Limiar"),
                (CONFINS_NO_CENTRAL_LABEL, CONFINS_CAMARA_REGENCIA_LABEL): ("confins_camara_regencia", "Seguir para a Câmara da Regência"),
                (CONFINS_CAMARA_REGENCIA_LABEL, CONFINS_NO_CENTRAL_LABEL): ("confins_no_central", "Retornar ao Nó Central"),
            }.get((view.location, destination), (None, None))
            if route_key is not None:
                keyboard.append([InlineKeyboardButton(text=label, callback_data=f"road:route:{route_key}")])
        if view.location not in {VDE_BERCO, NARETH_CAMARA_LABEL, VARZEAS_CAMARA_LABEL, CONFINS_CAMARA_REGENCIA_LABEL}:
            if view.brazier_label:
                lines.append(f"🔥 {escape(view.brazier_label)} · Descoberto")
            elif view.location != ROAD:
                lines.append("🔥 Braseiro · Não descoberto")
        if dungeon is not None:
            dungeon_name, dungeon_callback = dungeon
            lines.append(f"⛓️ {escape(dungeon_name)} · Conhecida")
            keyboard.append(
                [InlineKeyboardButton(text=dungeon_name, callback_data=dungeon_callback)]
            )
        if mission_available:
            lines.append("📜 Missões · Acompanhar objetivos")
            keyboard.append(
                [InlineKeyboardButton(text="Missões", callback_data="world:missions")]
            )
    elif view.location == VDE_VIGILIA:
        lines.extend(["", "🏘️ Hub seguro", "🚫 Caçadas · Indisponíveis neste Local"])
        for destination in view.route_destinations:
            route_key, label = {
                (VDE_VIGILIA, VDE_GARGANTA): ("vde_garganta", "Retornar à Garganta dos Laços"),
                (VDE_VIGILIA, VDE_MATA): ("vde_mata", "Seguir para a Mata Suspensa"),
            }.get((view.location, destination), (None, None))
            if route_key is not None:
                keyboard.append([InlineKeyboardButton(text=label, callback_data=f"road:route:{route_key}")])
        if view.brazier_label:
            lines.append(f"🔥 {escape(view.brazier_label)} · Descoberto")
        if mission_available:
            keyboard.append([InlineKeyboardButton(text="Missões", callback_data="world:missions")])
    elif view.location == VDE_BERCO:
        lines.extend(["", "Local de clímax · Acesso aberto pela Campanha."])
        for destination in view.route_destinations:
            if destination == VDE_CLAUSTRO:
                keyboard.append(
                    [InlineKeyboardButton(text="Retornar ao Claustro das Raízes", callback_data="road:route:vde_claustro")]
                )
        if mission_available:
            keyboard.append([InlineKeyboardButton(text="Missões", callback_data="world:missions")])
    elif view.location == NARETH_CAMARA_LABEL:
        lines.extend(["", "Local de clímax · Acesso aberto pela Campanha."])
        for destination in view.route_destinations:
            if destination == NARETH_OBSERVATORIO:
                keyboard.append(
                    [InlineKeyboardButton(text="Retornar ao Observatório do Eixo", callback_data="road:route:nareth_observatorio")]
                )
            elif destination == VARZEAS_DIQUES:
                keyboard.append([InlineKeyboardButton(text="Atravessar para os Diques Rubros", callback_data="road:route:varzeas_diques")])
        if mission_available:
            keyboard.append([InlineKeyboardButton(text="Missões", callback_data="world:missions")])
    elif view.location == VARZEAS_CAMARA_LABEL:
        lines.extend(["", "Local de clímax · Acesso aberto pela Campanha. Sem Caçada, Ronda ou Braseiro permanente."])
        for destination in view.route_destinations:
            if destination == VARZEAS_GALERIAS:
                keyboard.append(
                    [InlineKeyboardButton(text="Retornar às Galerias de Transferência", callback_data="road:route:varzeas_galerias")]
                )
        if mission_available:
            keyboard.append([InlineKeyboardButton(text="Missões", callback_data="world:missions")])
    elif view.location == NARETH_POSTO:
        lines.extend(["", "🏘️ Posto seguro · Hub de Nareth"])
        for destination in view.route_destinations:
            if destination == NARETH_CAMPINAS:
                keyboard.append(
                    [InlineKeyboardButton(text="Retornar às Campinas do Meridiano", callback_data="road:route:nareth_campinas")]
                )
            elif destination == NARETH_CANAIS:
                keyboard.append(
                    [InlineKeyboardButton(text="Seguir para os Canais Secos", callback_data="road:route:nareth_canais")]
                )
        if view.brazier_label:
            lines.append(f"🔥 {escape(view.brazier_label)} · Descoberto")
        if mission_available:
            keyboard.append([InlineKeyboardButton(text="Missões", callback_data="world:missions")])
    elif view.location == VARZEAS_PORTO:
        lines.extend(["", "⚓ Hub seguro · Porto da Salmoura", "🚫 Caçada, Ronda e Desbravar · Indisponíveis neste Local"])
        if VARZEAS_DIQUES in view.route_destinations:
            keyboard.append([InlineKeyboardButton(text="Retornar aos Diques Rubros", callback_data="road:route:varzeas_diques")])
        if VARZEAS_BREJOS in view.route_destinations:
            keyboard.append([InlineKeyboardButton(text="Seguir aos Brejos do Pulso", callback_data="road:route:varzeas_brejos")])
        if view.brazier_label:
            lines.append(f"🔥 {escape(view.brazier_label)} · Descoberto")
        if mission_available:
            keyboard.append([InlineKeyboardButton(text="Missões", callback_data="world:missions")])
    elif view.location == VARZEAS_BREJOS:
        for destination in view.route_destinations:
            if destination == VARZEAS_PORTO:
                keyboard.append([InlineKeyboardButton(text="Retornar ao Porto da Salmoura", callback_data="road:route:varzeas_porto")])
        if view.brazier_label:
            lines.append(f"🔥 {escape(view.brazier_label)} · Descoberto")
        if mission_available:
            keyboard.append([InlineKeyboardButton(text="Missões", callback_data="world:missions")])
    elif view.location == ALTOS_ABRIGO_LABEL:
        lines.extend(["", "🏘️ Hub seguro · Abrigo do Peso", "🚫 Caçada e Desbravar · Indisponíveis neste Local"])
        if ALTOS_ESCARPA_LABEL in view.route_destinations:
            keyboard.append([InlineKeyboardButton(text="Retornar à Escarpa da Cinza", callback_data="road:route:altos_escarpa")])
        if ALTOS_PONTES_LABEL in view.route_destinations:
            keyboard.append([InlineKeyboardButton(text="Seguir para Pontes de Fuligem", callback_data="road:route:altos_pontes")])
        if view.brazier_label:
            lines.append(f"🔥 {escape(view.brazier_label)} · Descoberto")
        keyboard.append([InlineKeyboardButton(text="Hesa Tor", callback_data="s26:hesa")])
        keyboard.append([InlineKeyboardButton(text="Maro Keln", callback_data="s28:maro")])
        keyboard.append([InlineKeyboardButton(text="Os que Disseram Não", callback_data="s29:maro")])
        if mission_available:
            keyboard.append([InlineKeyboardButton(text="Missões", callback_data="world:missions")])
    elif view.location == ALTOS_ESCARPA_LABEL:
        for destination in view.route_destinations:
            if destination == ALTOS_ABRIGO_LABEL:
                keyboard.append([InlineKeyboardButton(text="Seguir para o Abrigo do Peso", callback_data="road:route:altos_abrigo")])
            elif destination == VARZEAS_CAMARA_LABEL:
                keyboard.append([InlineKeyboardButton(text="Retornar à Câmara da Matriz", callback_data="road:route:varzeas_camara")])
        if view.brazier_label:
            lines.append(f"🔥 {escape(view.brazier_label)} · Descoberto")
        keyboard.append([InlineKeyboardButton(text="Doren Vask", callback_data="s25:doren")])
        if mission_available:
            keyboard.append([InlineKeyboardButton(text="Missões", callback_data="world:missions")])
    elif view.location == ALTOS_PONTES_LABEL:
        lines.extend(["", "🌉 Pontes de Fuligem · Altos Cinéreos"])
        if ALTOS_ABRIGO_LABEL in view.route_destinations:
            keyboard.append([InlineKeyboardButton(text="Retornar ao Abrigo do Peso", callback_data="road:route:altos_abrigo")])
        if view.brazier_label:
            lines.append(f"🔥 {escape(view.brazier_label)} · Descoberto")
        keyboard.append([InlineKeyboardButton(text="Hesa Tor", callback_data="s26:hesa")])
        if mission_available:
            keyboard.append([InlineKeyboardButton(text="Missões", callback_data="world:missions")])
    elif view.location == ALTOS_PEDREIRAS_LABEL:
        lines.extend(["", "⛏️ Pedreiras Suspensas · Altos Cinéreos"])
        if ALTOS_PONTES_LABEL in view.route_destinations:
            keyboard.append([InlineKeyboardButton(text="Retornar a Pontes de Fuligem", callback_data="road:route:altos_pontes")])
        if view.brazier_label:
            lines.append(f"🔥 {escape(view.brazier_label)} · Descoberto")
        elif ALTOS_PEDREIRAS_LABEL in view.route_destinations:
            lines.append("🔥 Braseiro da Pedreira Velha · Ainda não descoberto")
        keyboard.append([InlineKeyboardButton(text="Doren Vask", callback_data="s27:doren")])
        if mission_available:
            keyboard.append([InlineKeyboardButton(text="Missões", callback_data="world:missions")])
    elif view.location == ALTOS_BASTILHA_LABEL:
        lines.extend(["", "🏰 Bastilha de Carga · Altos Cinéreos"])
        if ALTOS_PEDREIRAS_LABEL in view.route_destinations:
            keyboard.append([InlineKeyboardButton(text="Retornar a Pedreiras Suspensas", callback_data="road:route:altos_pedreiras")])
        if view.brazier_label:
            lines.append(f"🔥 {escape(view.brazier_label)} · Descoberto")
        elif ALTOS_BASTILHA_LABEL in view.route_destinations:
            lines.append("🔥 Braseiro da Bastilha Externa · Ainda não descoberto")
        keyboard.append([InlineKeyboardButton(text="Maro Keln", callback_data="s28:maro")])
        keyboard.append([InlineKeyboardButton(text="Os que Disseram Não", callback_data="s29:maro")])
        if mission_available:
            keyboard.append([InlineKeyboardButton(text="Missões", callback_data="world:missions")])
    elif view.location == CONFINS_MARCHA_LABEL:
        lines.extend(["", "🌫️ Marcha Nebulosa · Confins do Véu"])
        if view.brazier_label:
            lines.append(f"🔥 {escape(view.brazier_label)} · Descoberto")
        if mission_available:
            keyboard.append([InlineKeyboardButton(text="Missões", callback_data="world:missions")])
    elif view.location == CONFINS_ULTIMO_REFUGIO_LABEL:
        lines.extend(["", "🏚️ Hub seguro · Último Refúgio", "🚫 Caçada, Desbravar e Ronda · Indisponíveis neste Local"])
        if view.brazier_label:
            lines.append(f"🔥 {escape(view.brazier_label)} · Descoberto")
        if mission_available:
            keyboard.append([InlineKeyboardButton(text="Missões", callback_data="world:missions")])
    elif view.location == CONFINS_ESTRADAS_AUSENTES_LABEL:
        lines.extend(["", "🧭 Estradas Ausentes · Confins do Véu"])
        if view.brazier_label:
            lines.append(f"🔥 {escape(view.brazier_label)} · Descoberto")
        if mission_available:
            keyboard.append([InlineKeyboardButton(text="Missões", callback_data="world:missions")])
    elif view.location == CONFINS_FRATURAS_LIMIAR_LABEL:
        lines.extend(["", "🌫️ Fraturas do Limiar · Confins do Véu"])
        if view.brazier_label:
            lines.append(f"🔥 {escape(view.brazier_label)} · Descoberto")
        if mission_available:
            keyboard.append([InlineKeyboardButton(text="Missões", callback_data="world:missions")])
    elif view.location == CONFINS_NO_CENTRAL_LABEL:
        lines.extend(["", "🧭 Nó Central · Confins do Véu"])
        if view.brazier_label:
            lines.append(f"🔥 {escape(view.brazier_label)} · Descoberto")
        if mission_available:
            keyboard.append([InlineKeyboardButton(text="Missões", callback_data="world:missions")])
    else:
        lines.extend(["", "Local narrativo seguro."])
        if view.brazier_label:
            lines.append(f"🔥 {escape(view.brazier_label)} · Descoberto")
        if view.location == REFUGE:
            hub_lines, hub_rows = refuge_hub_rows(
                view.route_destinations, explore_remaining=explore_remaining
            )
            lines.extend(["", *hub_lines])
            keyboard.extend(hub_rows)
            if mission_available:
                keyboard.append(
                    [InlineKeyboardButton(text="Missões", callback_data="world:missions")]
                )
            keyboard.extend(
                [
                    [InlineKeyboardButton(text="Alda Veyr", callback_data="p2:alda")],
                    [InlineKeyboardButton(text="Oren Cal", callback_data="world:oren")],
                    [
                        InlineKeyboardButton(
                            text="Treinador de Armas", callback_data="wpt:root"
                        )
                    ],
                ]
            )
        elif mission_available:
            keyboard.append(
                [InlineKeyboardButton(text="Missão Atual", callback_data="world:missions")]
            )
    is_tdo_location = view.location in {ROAD, REFUGE, CHARNECA, BOSQUE, RUINS, CAMARA}
    if view.location not in HUB_DESTINATION_LABELS:
        keyboard.append([InlineKeyboardButton(text="Viajar", callback_data="world:map:fromlocal")])
    if is_tdo_location:
        keyboard.append(
            [InlineKeyboardButton(text=BACK_TO_REFUGE, callback_data="road:route:refuge")]
        )
    else:
        keyboard.append([InlineKeyboardButton(text="← Campanha", callback_data="world:adventure")])
    return Screen(
        "\n".join(lines),
        # Standing at a Brazier shows that Brazier's art (see asset_catalog).
        view.brazier_id
        if view.brazier_id and view.brazier_label
        else location_key(view.location),
        InlineKeyboardMarkup(inline_keyboard=keyboard),
        parse_mode="HTML",
    )


def render_invalid_location_menu() -> Screen:
    return Screen(
        "🌑 Asterion\n\n"
        "O Menu está disponível em modo seguro. O Local atual não pôde ser reconstruído.",
        "menu_invalid_location",
        InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(text="Personagem", callback_data="character:root"),
                    InlineKeyboardButton(text="Códice", callback_data="knowledge:codex"),
                ],
                [InlineKeyboardButton(text="Configurações", callback_data="settings:root")],
                [InlineKeyboardButton(text="Campanha", callback_data="world:adventure")],
            ]
        ),
    )


HUNT_VICTORY_TEXT = (
    "O confronto chega ao fim com a criatura derrotada. Por alguns instantes, o local "
    "volta ao silêncio enquanto os vestígios do combate permanecem espalhados pela área.",
    "O resultado da caçada é registrado e as recompensas correspondentes são concedidas.",
)
HUNT_DEFEAT_TEXT = (
    "O confronto termina antes que a ameaça seja derrotada. Sem condições para continuar "
    "a caçada, o personagem é retirado do encontro.",
    "Nenhuma recompensa de vitória é concedida. Uma nova tentativa poderá ser iniciada "
    "quando houver condições para um novo confronto.",
)
HUNT_MANUAL_CALLBACK = "tdo:hunt:manual"
HUNT_ENTRY_CALLBACK = "tdo:hunt"


def _is_tdo_hunt(view: RoadView) -> bool:
    """Caçada solo das Terras do Ocaso (Bloco UI 1 §4); PvPvE e Grupo mantêm a tela própria."""
    from asterion.domain.tdo_hub import HUB_LOCATION_LABELS

    if view.combat_context != "road":
        return False
    return (view.recovery_location or view.location) in HUB_LOCATION_LABELS


def render_tdo_hunt_result(view: RoadView) -> Screen:
    """Vitória ou Derrota de Caçada: título → narrativa → Recompensas → próxima etapa."""
    from asterion.bot.ui_format import back, blocks, button, keyboard, narrative, rewards

    victory = view.kind == "hunt_victory"
    first, second = HUNT_VICTORY_TEXT if victory else HUNT_DEFEAT_TEXT
    # Derrota: a recuperação no Braseiro já aconteceu no serviço; a tela só a mostra.
    recovery = None
    if not victory:
        brazier = view.recovery_brazier or "Braseiro da Estrada"
        recovery = f"🔥 <b>{escape(brazier)}</b> · ❤️ HP restaurado"
    text = blocks(
        "🏆 <b>Vitória</b>" if victory else "💀 <b>Derrota</b>",
        narrative(first),
        narrative(second),
        rewards(view.reward_lines) if victory else recovery,
    )
    again = "🎯 Caçar novamente" if victory else "🎯 Tentar novamente"
    return Screen(
        text,
        "road_victory" if victory else "road_defeat",
        keyboard([button(again, HUNT_MANUAL_CALLBACK)], back(HUNT_ENTRY_CALLBACK)),
        parse_mode="HTML",
    )


def render_hunt_entry() -> Screen:
    """Entrada de Caçadas (Bloco UI 1 §4): Manual e Ronda, sem escolher Local."""
    from asterion.bot.ui_format import back, blocks, button, column, keyboard, narrative
    from asterion.domain.tdo_hub import REFUGE_LABEL

    text = blocks(
        "🐺 <b>Caçadas</b>",
        narrative(
            "As Terras do Ocaso se estendem entre cinzas, florestas queimadas e ruínas "
            "deixadas por tempos antigos. Por essas terras, criaturas se escondem entre a "
            "vegetação, os caminhos abandonados e os vestígios de antigas construções."
        ),
        narrative(
            "Cada região guarda seus próprios perigos e sinais de vida, tornando as caçadas "
            "diferentes conforme os caminhos já conhecidos."
        ),
    )
    rows = column(
        button("🎯 Caçada Manual", HUNT_MANUAL_CALLBACK),
        button("🔄 Ronda de Caça", "tdo:hunt:round"),
    )
    return Screen(
        text, location_key(REFUGE_LABEL), keyboard(*rows, back("menu:back")), parse_mode="HTML"
    )


def render_round_selection(view: RoadView) -> Screen:
    if not view.familiar:
        text = (
            "🏕️ Ronda de Caça\n\n"
            f"{escape(view.location)}\n\n"
            "🔒 Vença uma Caçada manual neste Local para liberar a Ronda."
        )
        keyboard = [[InlineKeyboardButton(text=f"← {view.location}", callback_data="world:local")]]
    else:
        text = (
            f"🏕️ Ronda de Caça\n{escape(view.location)} · Terras do Ocaso\n\n"
            "Escolha o tamanho do lote.\n\n"
            "1 · 5 Encontros\n2 · 10 Encontros\n3 · 20 Encontros"
        )
        keyboard = [
            [
                InlineKeyboardButton(text="1", callback_data="road:round:new:5"),
                InlineKeyboardButton(text="2", callback_data="road:round:new:10"),
                InlineKeyboardButton(text="3", callback_data="road:round:new:20"),
            ],
            [InlineKeyboardButton(text=f"← {view.location}", callback_data="world:local")],
        ]
    return Screen(
        text,
        "round_selection",
        InlineKeyboardMarkup(inline_keyboard=keyboard),
    )
