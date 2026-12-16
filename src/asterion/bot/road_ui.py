"""Player-facing screens for the Estrada loop."""
# ruff: noqa: E501

import re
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
from asterion.bot.ui_format import blocks
from asterion.domain.item_names import material_emoji, pluralize_item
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
    """A Ronda de Caça saiu do jogo (decisão do autor 2026-11-29, Entrega 2).

    Uma Ronda que ainda estava aberta termina sozinha na próxima fronteira; a tela só
    avisa e leva ao Menu Principal.
    """
    if not getattr(view, "kind", "").startswith("round_"):
        return None
    return Screen(
        "🔄 A Ronda de Caça não existe mais. A luta agora acontece pelo ⚔️ Desbravar.",
        "road",
        InlineKeyboardMarkup(
            inline_keyboard=[[InlineKeyboardButton(text="← Menu", callback_data="menu:back")]]
        ),
    )


def _receipt_with_material_emoji(receipt: str) -> str:
    """Recibo em texto simples (eventos genéricos): 📦 vira o emoji do Material, como no Inventário."""
    lines = []
    for raw in receipt.split("\n"):
        item = _RECEIPT_ITEM.fullmatch(raw.strip())
        if item is not None:
            lines.append(f"{material_emoji(item.group(1), '📦')} {escape(item.group(1))} · {item.group(2)}")
        else:
            lines.append(escape(raw))
    return "\n".join(lines)


# v2.14 (decisão do Pedro, 2026-12-15): todo evento do Desbravar usa o molde padrão
# (arte do Local, título em negrito, narração em itálico, 🎁 Recompensas, botões do molde).
_EVENT_TITLES = {
    "resource": "⛏️ <b>Recurso</b>",
    "knowledge": "📖 <b>Conhecimento</b>",
    "great_discovery": "🔍 <b>Grande Descoberta</b>",
    "narrative": "🧭 <b>Acontecimento</b>",
}
BESTIARY_UPDATED_LINE = "<code>📖 Códice Atualizado</code>"
# Toda atualização do Códice aparece assim, em qualquer tela (decisão do autor 2026-12-15).
CODEX_UPDATED_LINE = "<code>📖 Códice Atualizado</code>"


def _is_codex_receipt(line: str) -> bool:
    return line.startswith("📖 Códice")


_RECEIPT_REWARD_START = ("✨", "🪙", "📦", "📖", "🌌", "🧭 Trilha", "🔥", "🗝️", "<b>", "<code>")
_RECEIPT_XP_LINE = re.compile(r"✨ XP · ([\d.]+)")
_RECEIPT_CROWNS_LINE = re.compile(r"🪙 Coroas · ([\d.]+)")


def render_generic_event(view: RoadView) -> Screen:
    """Evento do Desbravar sem molde próprio (Recurso, Conhecimento, descobertas, Crônica)."""
    from asterion.bot.ui_format import rewards

    lines = [line.strip() for line in (view.result_text or "").split("\n") if line.strip()]
    narration = [line for line in lines if not line.startswith(_RECEIPT_REWARD_START)]
    reward_lines = []
    for line in lines:
        if line in narration:
            continue
        if (xp := _RECEIPT_XP_LINE.fullmatch(line)) is not None:
            reward_lines.append(f"✨ <code>{xp.group(1)} XP</code>")
        elif (crowns := _RECEIPT_CROWNS_LINE.fullmatch(line)) is not None:
            reward_lines.append(f"🪙 <code>{crowns.group(1)} Coroas</code>")
        elif (item := _RECEIPT_ITEM.fullmatch(line)) is not None:
            emoji = material_emoji(item.group(1), "📦")
            reward_lines.append(f"{emoji} <code>{item.group(2)} {escape(item.group(1))}</code>")
        elif _is_codex_receipt(line):
            if CODEX_UPDATED_LINE not in reward_lines:
                reward_lines.append(CODEX_UPDATED_LINE)
        elif line.startswith(("<b>", "<code>")):
            reward_lines.append(line)
        else:
            reward_lines.append(escape(line))
    is_chronicle = any(line.startswith("🌌") for line in lines)
    title = "🌌 <b>Crônica</b>" if is_chronicle else _EVENT_TITLES.get(
        view.exploration_category or "", "🧭 <b>Acontecimento</b>"
    )
    # Recurso: cada linha da narração vira um parágrafo (itálico por parágrafo); os outros eventos seguem numa linha só.
    if narration and view.exploration_category == "resource":
        narration_text = "\n\n".join(f"<i>{escape(line)}</i>" for line in narration)
    else:
        narration_text = f"<i>{escape(' '.join(narration))}</i>" if narration else None
    parts = [title, narration_text]
    only_updates = bool(reward_lines) and all(
        line in {CODEX_UPDATED_LINE, BESTIARY_UPDATED_LINE} for line in reward_lines
    )
    # Só "Atualizado" (Códice/Bestiário): as linhas aparecem soltas, sem o cabeçalho.
    parts.append("\n".join(reward_lines) if only_updates else rewards(reward_lines) or None)
    keyboard = _discovery_keyboard(view)
    if view.attempt_id is not None:
        # Retornar confirma este resultado em particular (clique antigo não confirma outro).
        rows = [list(row) for row in keyboard.inline_keyboard]
        rows[1] = [
            InlineKeyboardButton(
                text="↩️ Retornar",
                callback_data=f"{DESBRAVAR_RETURN_PREFIX}{view.attempt_id.hex}",
            )
        ]
        keyboard = InlineKeyboardMarkup(inline_keyboard=rows)
    return Screen(
        blocks(*parts),
        location_key(view.location),
        keyboard,
        parse_mode="HTML",
    )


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
            # O Desbravar não usa mais fila visível; só a Caçada manual chega aqui.
            else "🦌 Caçada · Trilha Aberta ao PvPvE"
        )
        text = (
            f"{heading}\n\n"
            f"{_location_copy(view.location)[0]} · Terras do Ocaso\n\n"
            f"{escape(view.result_text or 'Procurando um grupo compatível…')}\n\n"
            "Sem rival compatível, a jornada segue para a presa PvE.\n"
            "⚡ Vigor · 1 por encontro"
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
                            text="Cancelar",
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
                location=view.location,
                combat_actor_key=view.combat_actor_key,
                consumable_options=view.consumable_options,
                consumable_screen=view.consumable_screen,
                consumable_page=view.consumable_page,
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
    if view.kind == "hunt_fled":
        return render_tdo_hunt_fled(view)
    if view.kind in {"hunt_victory", "hunt_defeat"} and _is_tdo_hunt(view):
        return render_tdo_hunt_result(view)
    if view.kind == "hunt_defeat":
        heading = (
            "💀 PvPvE · Derrota"
            if view.combat_context == "pvpve"
            else "💀 Derrota"
        )
        result_line = f"\n\n{escape(view.result_text)}" if view.result_text else ""
        if view.recovery_brazier and view.recovery_location:
            text = (
                f"{heading}\n\n"
                f"🔥 {view.recovery_brazier}\n"
                f"{view.recovery_location} · Terras do Ocaso\n\n"
                f"❤️ HP · Restaurado{_damage_line(view)}{result_line}"
            )
            keyboard = []
            route_button = _recovery_route(view)
            if route_button is not None:
                keyboard.append([route_button])
            keyboard.append([InlineKeyboardButton(text=f"← {view.recovery_location}", callback_data="road:local")])
        else:
            text = (
                f"{heading}\n\n🔥 Braseiro da Estrada\nEstrada das Cinzas · Terras do Ocaso\n\n"
                f"❤️ HP · Restaurado{_damage_line(view)}{result_line}"
            )
            keyboard = [[_local_return(ROAD)]]
        return Screen(text, "road_defeat", InlineKeyboardMarkup(inline_keyboard=keyboard), parse_mode="HTML")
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
        keyboard = [[back_to_hunt]]
        return Screen(text, "road_victory", InlineKeyboardMarkup(inline_keyboard=keyboard), parse_mode="HTML")
    if view.kind == "exploration" and _is_tdo_desbravar_result(view):
        if view.recovery_brazier and view.recovery_location:
            # Derrota no Desbravar: molde do Prólogo com a arte do braseiro e Descansar.
            from asterion.application.road import BRAZIER_FOR_LOCATION

            brazier_id = BRAZIER_FOR_LOCATION.get(view.recovery_location)
            rest_row = (
                [InlineKeyboardButton(text="🔥 Descansar", callback_data=f"world:rest:{brazier_id}")]
                if brazier_id
                else None
            )
            return Screen(
                blocks(
                    "💀 <b>Derrota</b>",
                    f"<i>{_defeat_narration(view)}</i>",
                    _hp_line(view),
                ),
                brazier_id or location_key(view.location or view.recovery_location),
                _defeat_keyboard(rest_row),
                parse_mode="HTML",
            )
        if (view.result_id or "").startswith("explore.passage."):
            return render_passage_discovery(view)
        if (view.result_id or "").startswith("explore.hub."):
            return render_hub_discovery(view)
        if view.exploration_category == "combat" and view.result_text:
            # Vitória de luta do Desbravar: molde global (arte do Local, Recompensas).
            return _desbravar_combat_victory(view)
        if view.result_id in DISCOVERY_MOLDES:
            return render_crypt_discovery(view)
        if view.result_id in BRAZIER_DISCOVERY:
            return render_brazier_discovery(view)
        if view.exploration_category != "combat":
            return render_generic_event(view)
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
            text = f"🧭 Desbravar\n\n{title}\n{subtitle}\n\n{_receipt_with_material_emoji(view.result_text or '')}"
            if view.result_id == "explore.tdo.charneca.braseiro":
                text += "\n\n🔥 Braseiro do Vento Morto · Descoberto"
            elif view.result_id == "explore.tdo.charneca.cripta":
                text += "\n\n🏰 Cripta do Ocaso · Descoberta\n🧭 Caminho Conhecido"
            elif view.result_id == "explore.tdo.bosque.braseiro":
                text += "\n\n🔥 Braseiro dos Galhos Mortos · Descoberto"
            elif view.result_id == "explore.tdo.bosque.estrutura_enterrada":
                text += "\n\n📖 Códice Atualizado"
        buttons = []
        if _is_tdo_desbravar_result(view):
            # Decisão do autor 2026-11-29 (Entregas 2 e 2c): todo resultado do Desbravar
            # (luta, evento ou descoberta) volta direto ao menu ⛰️ Aventura, sem Local Atual.
            buttons.append(
                [
                    InlineKeyboardButton(
                        text="← Aventura",
                        callback_data=f"{DESBRAVAR_RETURN_PREFIX}{view.attempt_id.hex}",
                    )
                ]
            )
            return Screen(
                text,
                "exploration",
                InlineKeyboardMarkup(inline_keyboard=buttons),
                parse_mode="HTML",
            )
        route_button = _recovery_route(view)
        if route_button is not None:
            buttons.append([route_button])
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


def _hub_desbravar(lines, keyboard, explore_state, explore_message) -> None:
    """Desbravar nas vilas: o botão aparece quando o Desbravar está liberado."""
    if explore_state == "available":
        keyboard.append(
            [InlineKeyboardButton(text="Desbravar", callback_data="road:explore:start")]
        )
    else:
        lines.append("🚫 Desbravar · Indisponível neste Local")


def render_current_local(
    view: RoadView,
    *,
    explore_state: str | None = None,
    explore_message: str | None = None,
    dungeon: tuple[str, str] | None = None,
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
    if view.location in {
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
        # Decisão do autor 2026-11-29 (Entrega 2): Caçada e Ronda saíram do jogo; a luta
        # só acontece pelo Desbravar. A Caçada em Grupo segue com a tela própria.
        if view.hunt_enabled:
            keyboard.append([InlineKeyboardButton(text="Grupo", callback_data="group:root")])
        if not view.explore_enabled:
            lines.append("🔒 Desbravar · Indisponível no momento")
        elif explore_state == "available":
            keyboard.append(
                [InlineKeyboardButton(text="Desbravar", callback_data="road:explore:start")]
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
    elif view.location == VDE_VIGILIA:
        lines.extend(["", "🏘️ Hub seguro"])
        _hub_desbravar(lines, keyboard, explore_state, explore_message)
        for destination in view.route_destinations:
            route_key, label = {
                (VDE_VIGILIA, VDE_GARGANTA): ("vde_garganta", "Retornar à Garganta dos Laços"),
                (VDE_VIGILIA, VDE_MATA): ("vde_mata", "Seguir para a Mata Suspensa"),
            }.get((view.location, destination), (None, None))
            if route_key is not None:
                keyboard.append([InlineKeyboardButton(text=label, callback_data=f"road:route:{route_key}")])
        if view.brazier_label:
            lines.append(f"🔥 {escape(view.brazier_label)} · Descoberto")
    elif view.location == VDE_BERCO:
        lines.extend(["", "Local de clímax · Acesso aberto pela Campanha."])
        for destination in view.route_destinations:
            if destination == VDE_CLAUSTRO:
                keyboard.append(
                    [InlineKeyboardButton(text="Retornar ao Claustro das Raízes", callback_data="road:route:vde_claustro")]
                )
    elif view.location == NARETH_CAMARA_LABEL:
        lines.extend(["", "Local de clímax · Acesso aberto pela Campanha."])
        for destination in view.route_destinations:
            if destination == NARETH_OBSERVATORIO:
                keyboard.append(
                    [InlineKeyboardButton(text="Retornar ao Observatório do Eixo", callback_data="road:route:nareth_observatorio")]
                )
            elif destination == VARZEAS_DIQUES:
                keyboard.append([InlineKeyboardButton(text="Atravessar para os Diques Rubros", callback_data="road:route:varzeas_diques")])
    elif view.location == VARZEAS_CAMARA_LABEL:
        lines.extend(["", "Local de clímax · Acesso aberto pela Campanha. Sem Desbravar ou Braseiro permanente."])
        for destination in view.route_destinations:
            if destination == VARZEAS_GALERIAS:
                keyboard.append(
                    [InlineKeyboardButton(text="Retornar às Galerias de Transferência", callback_data="road:route:varzeas_galerias")]
                )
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
    elif view.location == VARZEAS_PORTO:
        lines.extend(["", "⚓ Hub seguro · Porto da Salmoura"])
        _hub_desbravar(lines, keyboard, explore_state, explore_message)
        if VARZEAS_DIQUES in view.route_destinations:
            keyboard.append([InlineKeyboardButton(text="Retornar aos Diques Rubros", callback_data="road:route:varzeas_diques")])
        if VARZEAS_BREJOS in view.route_destinations:
            keyboard.append([InlineKeyboardButton(text="Seguir aos Brejos do Pulso", callback_data="road:route:varzeas_brejos")])
        if view.brazier_label:
            lines.append(f"🔥 {escape(view.brazier_label)} · Descoberto")
    elif view.location == VARZEAS_BREJOS:
        for destination in view.route_destinations:
            if destination == VARZEAS_PORTO:
                keyboard.append([InlineKeyboardButton(text="Retornar ao Porto da Salmoura", callback_data="road:route:varzeas_porto")])
        if view.brazier_label:
            lines.append(f"🔥 {escape(view.brazier_label)} · Descoberto")
    elif view.location == ALTOS_ABRIGO_LABEL:
        lines.extend(["", "🏘️ Hub seguro · Abrigo do Peso"])
        _hub_desbravar(lines, keyboard, explore_state, explore_message)
        if ALTOS_ESCARPA_LABEL in view.route_destinations:
            keyboard.append([InlineKeyboardButton(text="Retornar à Escarpa da Cinza", callback_data="road:route:altos_escarpa")])
        if ALTOS_PONTES_LABEL in view.route_destinations:
            keyboard.append([InlineKeyboardButton(text="Seguir para Pontes de Fuligem", callback_data="road:route:altos_pontes")])
        if view.brazier_label:
            lines.append(f"🔥 {escape(view.brazier_label)} · Descoberto")
    elif view.location == ALTOS_ESCARPA_LABEL:
        for destination in view.route_destinations:
            if destination == ALTOS_ABRIGO_LABEL:
                keyboard.append([InlineKeyboardButton(text="Seguir para o Abrigo do Peso", callback_data="road:route:altos_abrigo")])
            elif destination == VARZEAS_CAMARA_LABEL:
                keyboard.append([InlineKeyboardButton(text="Retornar à Câmara da Matriz", callback_data="road:route:varzeas_camara")])
        if view.brazier_label:
            lines.append(f"🔥 {escape(view.brazier_label)} · Descoberto")
    elif view.location == ALTOS_PONTES_LABEL:
        lines.extend(["", "🌉 Pontes de Fuligem · Altos Cinéreos"])
        if ALTOS_ABRIGO_LABEL in view.route_destinations:
            keyboard.append([InlineKeyboardButton(text="Retornar ao Abrigo do Peso", callback_data="road:route:altos_abrigo")])
        if view.brazier_label:
            lines.append(f"🔥 {escape(view.brazier_label)} · Descoberto")
    elif view.location == ALTOS_PEDREIRAS_LABEL:
        lines.extend(["", "⛏️ Pedreiras Suspensas · Altos Cinéreos"])
        if ALTOS_PONTES_LABEL in view.route_destinations:
            keyboard.append([InlineKeyboardButton(text="Retornar a Pontes de Fuligem", callback_data="road:route:altos_pontes")])
        if view.brazier_label:
            lines.append(f"🔥 {escape(view.brazier_label)} · Descoberto")
        elif ALTOS_PEDREIRAS_LABEL in view.route_destinations:
            lines.append("🔥 Braseiro da Pedreira Velha · Ainda não descoberto")
    elif view.location == ALTOS_BASTILHA_LABEL:
        lines.extend(["", "🏰 Bastilha de Carga · Altos Cinéreos"])
        if ALTOS_PEDREIRAS_LABEL in view.route_destinations:
            keyboard.append([InlineKeyboardButton(text="Retornar a Pedreiras Suspensas", callback_data="road:route:altos_pedreiras")])
        if view.brazier_label:
            lines.append(f"🔥 {escape(view.brazier_label)} · Descoberto")
        elif ALTOS_BASTILHA_LABEL in view.route_destinations:
            lines.append("🔥 Braseiro da Bastilha Externa · Ainda não descoberto")
    elif view.location == CONFINS_MARCHA_LABEL:
        lines.extend(["", "🌫️ Marcha Nebulosa · Confins do Véu"])
        if view.brazier_label:
            lines.append(f"🔥 {escape(view.brazier_label)} · Descoberto")
    elif view.location == CONFINS_ULTIMO_REFUGIO_LABEL:
        lines.extend(["", "🏚️ Hub seguro · Último Refúgio"])
        _hub_desbravar(lines, keyboard, explore_state, explore_message)
        if view.brazier_label:
            lines.append(f"🔥 {escape(view.brazier_label)} · Descoberto")
    elif view.location == CONFINS_ESTRADAS_AUSENTES_LABEL:
        lines.extend(["", "🧭 Estradas Ausentes · Confins do Véu"])
        if view.brazier_label:
            lines.append(f"🔥 {escape(view.brazier_label)} · Descoberto")
    elif view.location == CONFINS_FRATURAS_LIMIAR_LABEL:
        lines.extend(["", "🌫️ Fraturas do Limiar · Confins do Véu"])
        if view.brazier_label:
            lines.append(f"🔥 {escape(view.brazier_label)} · Descoberto")
    elif view.location == CONFINS_NO_CENTRAL_LABEL:
        lines.extend(["", "🧭 Nó Central · Confins do Véu"])
        if view.brazier_label:
            lines.append(f"🔥 {escape(view.brazier_label)} · Descoberto")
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
            keyboard.extend(
                [
                    [InlineKeyboardButton(text="Alda", callback_data="refuge:alda")],
                    [InlineKeyboardButton(text="Oren", callback_data="world:oren")],
                    [
                        InlineKeyboardButton(
                            text="Treinador de Armas", callback_data="wpt:root"
                        )
                    ],
                ]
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


DESBRAVAR_RETURN_PREFIX = "tdo:explore:ack:"


def _is_tdo_desbravar_result(view: RoadView) -> bool:
    """Resultado do Desbravar num Local das Terras do Ocaso (luta, evento ou descoberta)."""
    from asterion.domain.tdo_hub import HUB_LOCATION_LABELS

    return (
        view.attempt_id is not None
        and view.location in HUB_LOCATION_LABELS
    )


def _is_tdo_hunt(view: RoadView) -> bool:
    """Combate do Desbravar nas Terras do Ocaso (PvE e o encontro PvPvE da Região).

    Todo resultado de combate originado pelo Desbravar usa o mesmo molde global; o Grupo
    mantém a tela própria.
    """
    from asterion.domain.tdo_hub import HUB_LOCATION_LABELS

    if view.combat_context not in {"road", "pvpve"}:
        return False
    return (view.recovery_location or view.location) in HUB_LOCATION_LABELS


def _result_variant(view: RoadView, options: tuple[str, ...]) -> str:
    """Variação estável (mesma atividade, mesmo texto) para as narrações de resultado."""
    seed = view.activity_id.int if view.activity_id is not None else len(view.location)
    return options[seed % len(options)]


def _victory_narration(view: RoadView) -> str:
    creature = escape(view.creature) if view.creature else "a criatura"
    place = escape(view.location)
    options = (
        f"O último golpe encontra o alvo e {creature} tomba entre as cinzas de {place}. "
        "O silêncio que se segue pesa mais do que o rumor da luta: só o vento morno arrasta "
        "a fuligem sobre o que restou do embate.\n\nVocê recupera o fôlego, confere as marcas "
        "deixadas no corpo e na armadura e segue adiante com a certeza de que, por ora, o "
        "caminho está livre.",
        f"{creature} cede, enfim, e o terreno de {place} volta a respirar. Entre o cheiro "
        "de cinza e metal, cada músculo lembra o custo do confronto, mas a trilha à frente "
        "já não parece tão hostil.\n\nVocê limpa a lâmina, observa os vestígios da luta e guarda "
        "o que a batalha deixou, ciente de que o Ocaso nunca cede por muito tempo.",
        f"O corpo de {creature} se desfaz em quietude, e o eco do combate morre devagar "
        f"entre as ruínas de {place}. Resta apenas o som da própria respiração e o brilho "
        "fraco das brasas ao longe.\n\nA vitória é pequena diante da vastidão da região, mas "
        "basta para que cada passo seguinte seja dado com mais firmeza.",
    )
    return _result_variant(view, options)


def _flee_narration(view: RoadView) -> str:
    creature = escape(view.creature) if view.creature else "a criatura"
    place = escape(view.location)
    options = (
        f"{creature} avança uma última vez, e você já não está mais lá. A fuligem de {place} "
        "se levanta atrás de seus passos e cobre a retirada. O ferro rasga o ar vazio onde "
        "você estava há um instante.\n\n"
        "Você corre sem olhar para trás, com o peito em brasa e a respiração falhando. "
        "Não há glória em fugir, só a chance de tentar de novo. O Ocaso, por ora, deixa você ir. "
        "Sem vitória, não há recompensa.",
        f"Você vê a brecha e vira as costas para {creature}, que ainda tem fôlego para um "
        f"último golpe. A trilha de {place} engole seus passos, e o rumor da perseguição "
        "morre entre as cinzas.\n\n"
        "Quando enfim para, apoia as mãos nos joelhos e conta o que ainda lhe pertence: "
        "a vida, e mais nada. O Ocaso guarda a dívida para outro dia. "
        "Sem vitória, não há recompensa.",
        f"Recuar não é covardia quando o chão de {place} já escolheu o vencedor. "
        f"Você solta a guarda, aceita o último golpe de {creature} e corre, com a armadura "
        "pesando e o fôlego queimando.\n\n"
        "A luta fica para trás, inacabada, com o gosto amargo de quem ainda tem contas a "
        "acertar. Cada passo seguinte é um juramento de voltar mais forte. "
        "Sem vitória, não há recompensa.",
    )
    return _result_variant(view, options)


def render_tdo_hunt_fled(view: RoadView) -> Screen:
    """Fuga do combate solo do Desbravar: sem recompensa, sem perda de XP, sem Braseiro."""
    from asterion.bot.ui_format import blocks, button, keyboard

    text = blocks(
        "🏃 <b>Fuga</b>",
        f"<i>{_flee_narration(view)}</i>",
    )
    image = location_key(view.location) if view.location else "road_defeat"
    return Screen(
        text,
        image,
        keyboard(
            [button("⚔️ Desbravar", "tdo:explore")],
            [button("↩️ Retornar", DESBRAVAR_BACK)],
            [button("🏠 Menu Principal", "menu:back")],
        ),
        parse_mode="HTML",
    )


def _defeat_narration(view: RoadView) -> str:
    """Narração base da Derrota (as 3 variantes novas entram na Fase D)."""
    brazier = (
        f"do {escape(view.recovery_brazier)}"
        if view.recovery_brazier
        else "de um braseiro da região"
    )
    return (
        "O último golpe chega antes que a guarda se refaça, e o chão sobe ao encontro do seu "
        "rosto. A luta se apaga num gosto de cinza e ferro.\n\nQuando os olhos voltam a abrir, é o "
        f"calor {brazier} que devolve o ar aos pulmões; o corpo está inteiro, mas a queda "
        "ainda pesa em cada respiração."
    )


CRYPT_DISCOVERY_TEXT = (
    "Entre pedras úmidas e corredores onde a fuligem parece ter sido enterrada junto com "
    "os mortos, uma abertura esquecida surge sob as ruínas. O ar que escapa da passagem é "
    "frio e antigo, carregando a sensação de que aquele lugar permaneceu oculto por muito "
    "tempo."
)
MARCO_DISCOVERY_TEXT = (
    "Sob a cinza, uma pedra fincada na beira da estrada traz marcas de mãos que passaram por "
    "ali há muito tempo. Entre os entalhes quase apagados, ainda se lê uma seta apontando "
    "para dentro da névoa, como se outros viajantes tivessem seguido por esse caminho antes "
    "de você."
)
LUZES_DISCOVERY_TEXT = (
    "Ao longe, na beira da estrada, uma luz pálida pisca entre a fuligem. Não há fogo que a "
    "explique, nem sombra de quem a acendeu. Ela some quando você se aproxima e reaparece "
    "logo atrás."
)
PEDRA_DISCOVERY_TEXT = (
    "Uma pedra chata, no meio da fuligem, traz sulcos feitos por mãos que não deixaram nome. "
    "O padrão não se decifra à primeira vista, mas você tem a sensação de já tê-lo visto em "
    "algum lugar."
)
ESTRUTURA_DISCOVERY_TEXT = (
    "Sob as raízes, a terra cede e revela o contorno de uma construção de pedra coberta de "
    "fuligem. Símbolos gastos cobrem as paredes, e o silêncio ao redor faz parecer que a "
    "estrutura espera por alguém capaz de lê-los."
)
CAMINHO_OCIDENTAL_DISCOVERY_TEXT = (
    "Entre troncos tortos, marcas de passos antigos formam uma trilha quase apagada. Ninguém "
    "a usa há anos, mas quem souber onde olhar ainda consegue segui-la pelo emaranhado de "
    "galhos.\n"
    "Uma trilha a oeste do Bosque foi registrada. Ela ainda não abre nenhum acesso novo: é "
    "conhecimento do mundo, guardado para o futuro."
)
GALERIAS_DISCOVERY_TEXT = (
    "Uma fenda se abre entre as pedras das ruínas, e de dentro dela sobe um ar pesado, "
    "carregado de cinza e silêncio. Degraus desgastados descem até uma escuridão que parece "
    "guardada há muito tempo."
)
# Descobertas com o molde da Cripta: result_id -> (título, texto, arte, nome da Descoberta).
DISCOVERY_MOLDES: dict[str, tuple[str, str, str | None, str]] = {
    "explore.tdo.charneca.cripta": (
        "🏰 <b>Cripta do Ocaso</b>",
        CRYPT_DISCOVERY_TEXT,
        "dungeon.tdo.cripta_ocaso",
        "Cripta do Ocaso",
    ),
    "explore.tdo.ruinas.galerias": (
        "🕳️ <b>Galerias do Vigia</b>",
        GALERIAS_DISCOVERY_TEXT,
        "dungeon.tdo.galerias_vigia",
        "Galerias do Vigia",
    ),
    "explore.tdo.bosque.caminho_ocidental": (
        "🧭 <b>Caminho Ocidental</b>",
        CAMINHO_OCIDENTAL_DISCOVERY_TEXT,
        None,  # sem arte própria: usa a arte do local da luta
        "Caminho Ocidental",
    ),
    "explore.tdo.estrada.marco_viajantes": (
        "🛣️ <b>Marco dos Viajantes</b>",
        MARCO_DISCOVERY_TEXT,
        None,
        "Marco dos Viajantes",
    ),
    "explore.tdo.estrada.luzes": (
        "🌫️ <b>Luzes na Estrada</b>",
        LUZES_DISCOVERY_TEXT,
        None,
        "Luzes na Estrada",
    ),
    "explore.tdo.charneca.pedra_marcada": (
        "🪨 <b>Pedra Marcada</b>",
        PEDRA_DISCOVERY_TEXT,
        None,
        "Pedra Marcada",
    ),
    "explore.tdo.bosque.estrutura_enterrada": (
        "🏚️ <b>Estrutura Enterrada</b>",
        ESTRUTURA_DISCOVERY_TEXT,
        None,
        "Estrutura Enterrada",
    ),
}
# Linha extra de recompensa, quando a descoberta também atualiza algo além da Descoberta.
EXTRA_REWARD_LINES = {
    "explore.tdo.estrada.marco_viajantes": CODEX_UPDATED_LINE,
    "explore.tdo.estrada.luzes": CODEX_UPDATED_LINE,
    "explore.tdo.charneca.pedra_marcada": CODEX_UPDATED_LINE,
    "explore.tdo.bosque.estrutura_enterrada": CODEX_UPDATED_LINE,
    "explore.tdo.bosque.caminho_ocidental": CODEX_UPDATED_LINE,
}
# Descobertas de puro conhecimento: sem a linha "Descoberta" (nada foi desbloqueado).
_NO_DISCOVERY_LINE = frozenset({"explore.tdo.bosque.caminho_ocidental"})
_XP_IN_RECEIPT = re.compile(r"✨ XP · ([\d.]+)")


def render_crypt_discovery(view: RoadView) -> Screen:
    """Descoberta com o molde da Cripta: só apresentação; gates e registro não mudam."""
    from asterion.bot.dungeon_ui import FAMILY_EMOJI
    from asterion.bot.ui_format import blocks

    title, body, image, discovery_name = DISCOVERY_MOLDES[view.result_id]
    image = image or location_key(view.location)
    if image in FAMILY_EMOJI:
        title = f"{FAMILY_EMOJI[image]} <b>{discovery_name}</b>"
    xp = _XP_IN_RECEIPT.search(view.result_text or "")
    reward_lines = []
    if xp:
        reward_lines.append(f"✨ <code>{xp.group(1)} XP</code>")
    if view.result_id not in _NO_DISCOVERY_LINE:
        reward_lines.append(f"🗝️ <code>{discovery_name}</code>")
    if view.result_id in EXTRA_REWARD_LINES:
        reward_lines.append(EXTRA_REWARD_LINES[view.result_id])
    text = blocks(
        title,
        f"<i>{body}</i>",
        "\n".join(["🎁 <b>Recompensas:</b>", "", *reward_lines]),
    )
    return Screen(text, image, _discovery_keyboard(view), parse_mode="HTML")


# Braseiros encontrados no Desbravar: molde do Prólogo (HP, Descansar e narrativa).
# Repetíveis: só a primeira descoberta dá XP; depois o Braseiro fica disponível para Descansar.
BRAZIER_DISCOVERY: dict[str, tuple[str, str, str]] = {
    "explore.tdo.charneca.braseiro": (
        "Braseiro do Vento Morto",
        "tdo.brazier.vento_morto",
        "No meio da charneca, o vento para por um instante. Entre as pedras, restos de uma "
        "fogueira ainda guardam brasa sob a cinza, como se alguém tivesse deixado o calor "
        "aceso à espera de quem voltasse.",
    ),
    "explore.tdo.bosque.braseiro": (
        "Braseiro dos Galhos Mortos",
        "tdo.brazier.galhos_mortos",
        "Entre os galhos secos, uma brasa ainda respira sob a casca escurecida. O calor é "
        "pequeno, mas constante, e parece ter sido mantido vivo por muito tempo, mesmo sem "
        "ninguém por perto.",
    ),
    "explore.tdo.ruinas.braseiro": (
        "Braseiro do Poente",
        "tdo.brazier.poente",
        "Entre as colunas partidas, o último sol da tarde incide sobre um braseiro de pedra "
        "que nunca se apagou. O brilho avermelhado sobe pelas paredes e marca o caminho de "
        "quem chega às Ruínas.",
    ),
}


REGION_EMOJI = {
    "tdo": "🌘",
    "vde": "🪢",
    "nareth": "🌾",
    "varzeas": "🥀",
    "altos": "🌋",
    "confins": "🌫️",
}


def render_passage_discovery(view: RoadView) -> Screen:
    """Passagem para outra Região: molde da descoberta, com a arte da Região de destino."""
    from asterion.application.road import BRAZIER_DETAILS
    from asterion.bot.ui_format import blocks
    from asterion.domain.region_passage import PASSAGE_BRAZIER, REGION_NAMES

    region_key = view.result_id.removeprefix("explore.passage.")
    region_name = REGION_NAMES[region_key]
    brazier_name = BRAZIER_DETAILS[PASSAGE_BRAZIER[region_key]][1]
    body = (
        "Entre pedras caídas e troncos secos, uma trilha que o mapa nunca registrou se abre "
        "diante de você. O chão guarda marcas de quem tentou seguir por ela e não voltou. "
        f"Do outro lado, {region_name} espera, e não promete misericórdia. Agora o caminho "
        "é seu, e o Mapa o levará até lá quando você quiser."
    )
    emoji = REGION_EMOJI.get(region_key, "🗺️")
    text = blocks(
        "<b>🗺️ Passagem</b>",
        f"<i>{body}</i>",
        "\n".join(
            [
                "🎁 <b>Recompensas:</b>", "",
                f"{emoji} <code>{region_name}</code>",
                f"🔥 <code>{brazier_name}</code>",
            ]
        ),
    )
    return Screen(
        text,
        f"region.{region_key}",
        _discovery_keyboard(view),
        parse_mode="HTML",
    )


# v2.12: texto de cada Masmorra achada no Desbravar (vista de fora, ao encontrar a entrada).
# Só usa o que os textos de entrada de cada Masmorra já dizem; nenhum número novo.
HUB_DUNGEON_DISCOVERY_TEXT: dict[str, str] = {
    "dungeon.tdo.cripta_ocaso": CRYPT_DISCOVERY_TEXT,
    "dungeon.tdo.galerias_vigia": GALERIAS_DISCOVERY_TEXT,
    "dungeon.vde.fosso_raizes": (
        "Sob a Mata Suspensa, uma passarela de tábuas velhas se perde no vazio. Raízes cruzam o "
        "fosso como cordas esticadas, e em cada nó amarrado alguém deixou uma marca de passagem. "
        "Lá embaixo, a escuridão não mostra fundo."
    ),
    "dungeon.vde.santuario_no_antigo": (
        "No fim do Claustro das Raízes, uma escada de pedra lavrada desce entre raízes vivas que "
        "atravessam as paredes. O lugar é bem mais velho do que o nome que lhe deram, e algo ainda "
        "protege o que as raízes apertam."
    ),
    "dungeon.nareth.galerias_meridiano": (
        "Nos Canais Secos, uma comporta antiga se abre para tubos e trilhos que correm em linhas "
        "retas demais. A rede de manutenção continua no lugar, e seus corredores parecem voltar "
        "sempre ao ponto de onde saíram."
    ),
    "dungeon.nareth.observatorio_afundado": (
        "Do Observatório do Eixo, uma escada inclinada leva ao setor soterrado, onde a pedra "
        "perdeu o prumo. As marcas de medição ainda estão nas paredes, e nenhuma concorda com a "
        "outra."
    ),
    "dungeon.varzeas.enfermaria_afundada": (
        "Nos Brejos do Pulso, uma porta baixa mal sai da água. Do outro lado, leitos de pedra "
        "emergem alinhados, e a marca da triagem ainda cobre as paredes. Nenhuma alta foi dada a "
        "ninguém."
    ),
    "dungeon.varzeas.cisterna_transferencia": (
        "Nas Galerias de Transferência, um duto largo desce até tanques e canais cheios de um "
        "líquido rubro e parado. Dentro das paredes, as bombas ainda estalam, como as de um "
        "sistema que nunca foi desligado."
    ),
    "dungeon.altos.pedreira_contrapeso": (
        "Nas Pedreiras Suspensas, uma rampa de arrasto desce para o corte da pedra. Guindastes "
        "antigos pendem no alto, e cabos grossos cruzam o ar. Os ciclos continuam, mesmo sem "
        "ninguém para pedir."
    ),
    "dungeon.altos.bastilha_profunda": (
        "Na Bastilha de Carga, uma escada fria desce até placas de ordem escritas por prioridade. "
        "Algumas mandam abrir a passagem, outras mandam fechá-la, e nenhuma foi revogada."
    ),
    "dungeon.confins.arquivo_retorno": (
        "Nas Estradas Ausentes, uma porta de registro guarda placas de entrada e de saída "
        "intactas, lado a lado. Algumas se repetem, com o mesmo nome e a mesma marca."
    ),
    "dungeon.confins.camara_contradicoes": (
        "Do Nó Central parte um corredor de referência até uma câmara onde as paredes guardam "
        "duas versões do mesmo registro. Cada placa afirma uma coisa, e a vizinha afirma o "
        "oposto."
    ),
}


def _brazier_found_line(line: str) -> str:
    """Linha de recompensa do Braseiro achado: nome e XP em monoespaçado."""
    match = _XP_IN_RECEIPT.search(line)
    if match:
        return f"✨ <code>{match.group(1)} XP</code>"
    if line.startswith("🔥 "):
        name = line.removeprefix("🔥 ").strip().removesuffix("descoberto.").strip()
        return f"🔥 <code>{escape(name)}</code>"
    return escape(line)


def _hub_brazier_has_xp(found: list[str]) -> bool:
    return any(_XP_IN_RECEIPT.search(line) for line in found)


# Narração do Braseiro achado pelo sorteio do Desbravar, quando não há texto próprio do Local.
HUB_BRAZIER_FOUND_TEXT = (
    "Entre a cinza e a pedra fria, uma brasa teima em respirar. Alguém manteve este fogo "
    "vivo para quem viesse depois, e o calor que sobe dele é o primeiro sinal de abrigo que "
    "você encontra por aqui. Agora você sabe o caminho até ele."
)
HUB_BRAZIER_ESTRADA_TEXT = (
    "À margem da Estrada, meio coberto de fuligem, um círculo de pedras guarda uma brasa "
    "que ninguém apagou. O calor é pouco, mas basta para marcar o lugar: viajantes passaram "
    "por aqui, descansaram e deixaram o fogo esperando por quem viesse atrás."
)


def _hub_brazier_text(found: list[str], brazier_id: str = "") -> str:
    if _hub_brazier_has_xp(found):
        for _name, known_id, body in BRAZIER_DISCOVERY.values():
            if known_id == brazier_id:
                return body
        if brazier_id == "tdo.brazier.estrada":
            return HUB_BRAZIER_ESTRADA_TEXT
        return HUB_BRAZIER_FOUND_TEXT
    if brazier_id in BRAZIER_REVISIT_TEXT:
        return BRAZIER_REVISIT_TEXT[brazier_id]
    return (
        "Você reconhece o caminho pelo cheiro de cinza e brasa. O braseiro continua aceso, "
        "paciente, esperando por quem sempre volta."
    )


def _hub_brazier_block(found: list[str]) -> str:
    # XP primeiro e depois o Braseiro; sem XP (já conhecido), só o Braseiro, sem recompensas.
    xp_lines = [_brazier_found_line(line) for line in found if _XP_IN_RECEIPT.search(line)]
    other = [_brazier_found_line(line) for line in found if not _XP_IN_RECEIPT.search(line)]
    if not xp_lines:
        return "\n".join(other)
    return "\n".join(["🎁 <b>Recompensas:</b>", "", *xp_lines, *other])


def render_hub_discovery(view: RoadView) -> Screen:
    """Braseiro e/ou Masmorra achados no Desbravar do hub (decisão do autor 2026-12-02)."""
    from asterion.application.dungeons import DUNGEON_FAMILIES
    from asterion.application.road import BRAZIER_DETAILS
    from asterion.bot.dungeon_ui import FAMILY_EMOJI
    from asterion.bot.ui_format import blocks

    kind = view.result_id.split(".")[2]
    found = [line for line in (view.result_text or "").split("\n") if line.strip()]
    rows = list(_discovery_keyboard(view).inline_keyboard)
    if kind == "dungeon":
        # Mesmo molde da Cripta: arte da Masmorra, narração própria e Recompensas (XP e nome).
        family_id = view.result_id.removeprefix("explore.hub.dungeon.")
        family = DUNGEON_FAMILIES[family_id]
        emoji = FAMILY_EMOJI.get(family_id, "🗝️")
        body = HUB_DUNGEON_DISCOVERY_TEXT.get(family_id, GALERIAS_DISCOVERY_TEXT)
        reward_lines = []
        xp = _XP_IN_RECEIPT.search(view.result_text or "")
        if xp:
            reward_lines.append(f"✨ <code>{xp.group(1)} XP</code>")
        reward_lines.append(f"🗝️ <code>{escape(family.name)}</code>")
        parts = [
            f"{emoji} <b>{escape(family.name)}</b>",
            f"<i>{escape(body)}</i>",
            "\n".join(["🎁 <b>Recompensas:</b>", "", *reward_lines]),
        ]
        return Screen(
            blocks(*parts),
            family_id,
            InlineKeyboardMarkup(inline_keyboard=rows),
            parse_mode="HTML",
        )
    brazier_id = view.result_id.removeprefix("explore.hub.brazier.")
    brazier_name = BRAZIER_DETAILS[brazier_id][1] if brazier_id in BRAZIER_DETAILS else "Braseiro"
    title = f"<b>🔥 {escape(brazier_name)}</b>"
    parts = [
        title,
        f"<i>{_hub_brazier_text(found, brazier_id)}</i>",
        _hp_line(view),
        _hub_brazier_block(found),
    ]
    if brazier_id in BRAZIER_DETAILS:
        rows.insert(
            0,
            [InlineKeyboardButton(text="🔥 Descansar", callback_data=f"world:rest:{brazier_id}")],
        )
    return Screen(
        blocks(*parts),
        brazier_id if brazier_id in BRAZIER_DETAILS else location_key(view.location),
        InlineKeyboardMarkup(inline_keyboard=rows),
        parse_mode="HTML",
    )


def _hp_bar(hp, max_hp) -> str:
    filled = int(round(10 * hp / max_hp)) if max_hp else 0
    filled = max(0, min(10, filled))
    return "🟩" * filled + "⬜" * (10 - filled)


# Quando o Braseiro já era conhecido: sem recompensas, só o reencontro (decisão do autor).
BRAZIER_REVISIT_TEXT: dict[str, str] = {
    "tdo.brazier.vento_morto": (
        "Você reconhece o desenho das pedras antes mesmo de vê-las. A fogueira do Vento Morto "
        "ainda respira sob a cinza, fiel como um cão que esperou o dono voltar."
    ),
    "tdo.brazier.galhos_mortos": (
        "O cheiro de resina queimada guia seus passos de volta. Entre os galhos secos, a brasa "
        "continua ali, pequena e teimosa, guardando o lugar que você já conhece."
    ),
    "tdo.brazier.poente": (
        "As colunas partidas surgem contra o último sol, e o braseiro de pedra ainda arde como "
        "se nunca tivesse sido esquecido. Você já conhece este abrigo, e ele conhece você."
    ),
}


def render_brazier_discovery(view: RoadView) -> Screen:
    """Braseiro do Desbravar com o molde do Prólogo: HP, Descansar e narrativa.

    Primeira vez: ✨ XP e depois o Braseiro, em "Recompensas". Nas seguintes, só o Braseiro
    (sem recompensas) e uma narração de reencontro.
    """
    from asterion.bot.ui_format import blocks

    name, brazier_id, body = BRAZIER_DISCOVERY[view.result_id]
    xp = _XP_IN_RECEIPT.search(view.result_text or "")
    brazier_line = f"🔥 <code>{name}</code>"
    if xp:
        reward_block = "\n".join(
            ["🎁 <b>Recompensas:</b>", "", f"✨ <code>{xp.group(1)} XP</code>", brazier_line]
        )
    else:
        body = BRAZIER_REVISIT_TEXT.get(brazier_id, body)
        reward_block = brazier_line
    text = blocks(
        f"<b>🔥 {name}</b>",
        f"<i>{body}</i>",
        f"❤️ <code>{view.hp}/{view.max_hp}</code>\n{_hp_bar(view.hp, view.max_hp)}",
        reward_block,
    )
    rest_row = [InlineKeyboardButton(text="🔥 Descansar", callback_data=f"world:rest:{brazier_id}")]
    rows = [rest_row, *_discovery_keyboard(view).inline_keyboard]
    # A arte é a do próprio Braseiro, não a do Local onde ele foi achado.
    return Screen(text, brazier_id, InlineKeyboardMarkup(inline_keyboard=rows), parse_mode="HTML")


# ↩️ Retornar dos resultados do Desbravar: confirma o resultado e abre a ⚔️ Aventura.
DESBRAVAR_BACK = "tdo:explore:back"


def _discovery_keyboard(view: RoadView):
    """Botões do molde: Desbravar, Retornar (volta ao ⛰️ Aventura) e Menu Principal."""
    from asterion.bot.ui_format import button

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [button("⚔️ Desbravar", "tdo:explore")],
            [
                InlineKeyboardButton(text="↩️ Retornar", callback_data=DESBRAVAR_BACK)
            ],
            [button("🏠 Menu Principal", "menu:back")],
        ]
    )


def _hp_line(view) -> str:
    """HP abaixo da narração: número e barra."""
    return (
        f"❤️ <code>{view.hp}/{view.max_hp}</code>\n"
        f"{_hp_bar(view.hp, view.max_hp)}"
    )


def _defeat_keyboard(rest_row=None):
    """Derrota: só Descansar (no Braseiro usado) e Menu Principal."""
    from asterion.bot.ui_format import button, keyboard

    return keyboard(rest_row, [button("🏠 Menu Principal", "menu:back")])


def _result_keyboard(rest_row=None):
    from asterion.bot.ui_format import button, keyboard

    # Molde global dos resultados do Desbravar: Descansar (só na Derrota, no braseiro),
    # Continuar Desbravando segue para outro evento sem passar pela Aventura; Retornar
    # leva à Aventura; Menu Principal abaixo.
    return keyboard(
        rest_row,
        [button("⚔️ Desbravar", "tdo:explore")],
        [button("↩️ Retornar", DESBRAVAR_BACK)],
        [button("🏠 Menu Principal", "menu:back")],
    )


_RECEIPT_XP = re.compile(r"✨ XP · ([\d.]+)")
_RECEIPT_COROAS = re.compile(r"🪙 Coroas · ([\d.]+)")
_RECEIPT_ITEM = re.compile(r"📦 (.+?) · (\d+)$")
_RECEIPT_CREATURE = re.compile(r"Combate · (.+)")
_RECEIPT_DAMAGE = re.compile(r"⚔️ Dano causado · ([\d.]+)")



def _desbravar_combat_victory(view: RoadView) -> Screen:
    """Vitória de luta do Desbravar no molde do Prólogo: arte do Local, narração e Recompensas."""
    from dataclasses import replace

    from asterion.bot.ui_format import rewards

    receipt = view.result_text or ""
    creature = _RECEIPT_CREATURE.search(receipt)
    reward_lines: list = []
    stacked: dict[str, int] = {}
    for raw in receipt.splitlines():
        line = raw.strip()
        if (xp := _RECEIPT_XP.fullmatch(line)) is not None:
            reward_lines.append(f"✨ <code>{xp.group(1)} XP</code>")
        elif (coroas := _RECEIPT_COROAS.fullmatch(line)) is not None:
            reward_lines.append(f"🪙 <code>{coroas.group(1)} Coroas</code>")
        elif (item := _RECEIPT_ITEM.fullmatch(line)) is not None:
            # Itens iguais ficam empilhados numa linha só ("2 Ferro de Fuligem").
            name, quantity = item.group(1), int(item.group(2))
            if name in stacked:
                stacked[name] += quantity
                continue
            stacked[name] = quantity
            reward_lines.append(("item", name))
        elif (dealt := _RECEIPT_DAMAGE.fullmatch(line)) is not None:
            reward_lines.append(f"⚔️ <code>{dealt.group(1)} de dano causado</code>")
        elif _is_codex_receipt(line):
            if CODEX_UPDATED_LINE not in reward_lines:
                reward_lines.append(CODEX_UPDATED_LINE)
        elif line.startswith("📖 "):
            reward_lines.append(escape(line))
        elif line.startswith("<code>📖 Códice Atualizado"):
            reward_lines.append(BESTIARY_UPDATED_LINE)  # linha fixa em negrito (decisão do autor)
    reward_lines = [
        f"{material_emoji(line[1], '📦')} "
        f"<code>{stacked[line[1]]} {escape(pluralize_item(line[1], stacked[line[1]]))}</code>"
        if isinstance(line, tuple)
        else line
        for line in reward_lines
    ]
    named = replace(view, creature=creature.group(1).strip() if creature else view.creature)
    text = blocks(
        "🏆 <b>Vitória</b>",
        f"<i>{_victory_narration(named)}</i>",
        rewards(reward_lines),
    )
    return Screen(
        text,
        location_key(view.location),
        _result_keyboard(),
        parse_mode="HTML",
    )


def _damage_line(view: RoadView) -> str:
    """Linha de dano causado nas Derrotas (vazia quando o jogador não causou dano)."""
    dealt = view.damage_dealt
    if not dealt:
        return ""
    value = f"{dealt:,}".replace(",", ".")
    return f"\n⚔️ <code>{value} de dano causado</code>"


def render_tdo_hunt_result(view: RoadView) -> Screen:
    """Vitória/Derrota do Desbravar: imagem, título, narração, Recompensas e botões."""
    from asterion.bot.ui_format import blocks, rewards

    # Vitória mostra a arte do local onde a luta aconteceu.
    image = location_key(view.location) if view.location else "road_victory"
    if view.kind == "hunt_victory":
        text = blocks(
            "🏆 <b>Vitória</b>",
            f"<i>{_victory_narration(view)}</i>",
            rewards(view.reward_lines),
        )
        return Screen(text, image, _result_keyboard(), parse_mode="HTML")
    text = blocks(
        "💀 <b>Derrota</b>",
        f"<i>{_defeat_narration(view)}</i>",
        _hp_line(view),
    )
    # Derrota mostra a arte do Braseiro usado e oferece Descansar primeiro.
    from asterion.application.road import BRAZIER_DETAILS

    brazier_id = next(
        (key for key, (_loc, label) in BRAZIER_DETAILS.items() if label == view.recovery_brazier),
        None,
    )
    if brazier_id is None:
        return Screen(text, image, _defeat_keyboard(), parse_mode="HTML")
    rest_row = [InlineKeyboardButton(text="🔥 Descansar", callback_data=f"world:rest:{brazier_id}")]
    return Screen(text, brazier_id, _defeat_keyboard(rest_row), parse_mode="HTML")


