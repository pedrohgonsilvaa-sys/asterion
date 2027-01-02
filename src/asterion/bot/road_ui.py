"""Player-facing screens for the Estrada loop."""
# ruff: noqa: E501

import re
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
    LEVEL_UP_PREFIX,
    NARETH_CAMARA_LABEL,
    NARETH_CAMPINAS,
    NARETH_CAMPOS,
    NARETH_CANAIS,
    NARETH_OBSERVATORIO,
    NARETH_POSTO,
    NARETH_REGION,
    RECOVERED_XP_PREFIX,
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
from asterion.bot.explore_event_texts import EVENT_TEXTS
from asterion.bot.region_result_texts import regional_result_texts
from asterion.bot.tdo_hub_ui import render_camara
from asterion.bot.ui_format import (
    blocks,
    fallen_xp_notice,
    level_up_line,
    recovered_xp_line,
)
from asterion.domain.chronicle import OBJECTIVES_BY_ID
from asterion.domain.chronicle_content import DESBRAVAR_OBJECTIVES
from asterion.domain.chronicle_flow import scenes
from asterion.domain.hub_discovery import is_wounded
from asterion.domain.item_names import material_emoji, pluralize_item, recipe_before_codex
from asterion.domain.road import EXPLORATION_PROFILES, LOCATION_LEVEL_BANDS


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
    "resource": "⛏️ <b>Recursos Encontrados</b>",
    "knowledge": "📖 <b>Conhecimento</b>",
    "great_discovery": "🔍 <b>Grande Descoberta</b>",
    "narrative": "🧭 <b>Acontecimento</b>",
}
BESTIARY_UPDATED_LINE = "📖 <code>Códice Atualizado</code>"
# Toda atualização do Códice aparece assim, em qualquer tela (decisão do autor 2026-12-15).
CODEX_UPDATED_LINE = "📖 <code>Códice Atualizado</code>"


def _victory_codex(lines):
    """Vitória: a linha do Códice Atualizado é só monoespaçada (igual em todas as telas)."""
    lines = [
        CODEX_UPDATED_LINE if line in {CODEX_UPDATED_LINE, BESTIARY_UPDATED_LINE} else line
        for line in lines
    ]
    # O Códice fecha a lista: o contrato vem sempre em cima (decisão do autor 2026-12-26).
    return recipe_before_codex(lines)


def _is_codex_receipt(line: str) -> bool:
    return line.startswith(("📖 Códice", "📖 <code>Códice"))


_RECEIPT_REWARD_START = ("✨", "🪙", "📦", "📖", "🌌", "🧭 Trilha", "🔥", "🗝️", "<b>", "<code>")
_RECEIPT_XP_LINE = re.compile(r"✨ XP · ([\d.]+)")
_RECEIPT_CROWNS_LINE = re.compile(r"🪙 Coroas · ([\d.]+)")


def _two_paragraphs(text: str) -> list[str]:
    """Divide o texto em 2 parágrafos no limite de frase que deixa os tamanhos mais parecidos."""
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    if len(sentences) < 2:
        return [text.strip()]
    best = min(
        range(1, len(sentences)),
        key=lambda cut: abs(len(" ".join(sentences[:cut])) - len(" ".join(sentences[cut:]))),
    )
    return [" ".join(sentences[:best]), " ".join(sentences[best:])]


# O texto de registro de cada evento que ganhou narração própria.
_RECORD_TEXTS = {
    item.result_id: item.text
    for profile in EXPLORATION_PROFILES.values()
    for item in profile.results
    if item.result_id in EVENT_TEXTS
}


def _chronicle_chapter(result_id: str | None) -> int | None:
    """O capítulo cuja descoberta é este resultado do Desbravar."""
    objective_id = DESBRAVAR_OBJECTIVES.get(result_id or "")
    return None if objective_id is None else OBJECTIVES_BY_ID[objective_id].chapter


def render_generic_event(view: RoadView) -> Screen:
    """Evento do Desbravar sem molde próprio (Recurso, Conhecimento, descobertas, Crônica)."""
    from asterion.bot.ui_format import rewards

    lines = [line.strip() for line in (view.result_text or "").split("\n") if line.strip()]
    narration = [line for line in lines if not line.startswith(_RECEIPT_REWARD_START)]
    told = set(narration)
    if narration and narration[0] == _RECORD_TEXTS.get(view.result_id or ""):
        narration[0] = EVENT_TEXTS[view.result_id]
    reward_lines = []
    for line in lines:
        if line in told:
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
    is_chronicle = any(line.startswith("🔔") for line in lines)
    title = "🔔 <b>Crônica</b>" if is_chronicle else _EVENT_TITLES.get(
        view.exploration_category or "", "🧭 <b>Acontecimento</b>"
    )
    # Recurso: cada linha da narração vira um parágrafo (itálico por parágrafo); os outros eventos seguem numa linha só.
    if narration and view.exploration_category == "knowledge":
        # Conhecimento: texto dividido em 2 parágrafos de tamanho parecido.
        narration_text = "\n\n".join(
            f"<i>{escape(part)}</i>" for part in _two_paragraphs(" ".join(narration))
        )
    elif narration and view.exploration_category == "resource":
        narration_text = "\n\n".join(f"<i>{escape(line)}</i>" for line in narration)
    else:
        narration_text = f"<i>{escape(' '.join(narration))}</i>" if narration else None
    chapter = _chronicle_chapter(view.result_id)
    if chapter is not None:
        found = scenes()[chapter]["discovery"]
        title = f"{found['emoji']} <b>{escape(found['title'])}</b>"
        narration_text = "\n\n".join(f"<i>{escape(line)}</i>" for line in narration) or None
    parts = [title, narration_text]
    parts.append(rewards(reward_lines) or None)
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
    if chapter is not None:
        choices = [
            [InlineKeyboardButton(text=label, callback_data=f"cr:choose:{chapter}:{index}")]
            for index, label in enumerate(scenes()[chapter]["discovery"]["choices"])
        ]
        keyboard = InlineKeyboardMarkup(inline_keyboard=[*choices, *keyboard.inline_keyboard])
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
    if view.kind.startswith("pvpve_") or view.combat_context == "pvpve":
        from asterion.bot.pvpve_ui import render_pvpve

        return render_pvpve(view)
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
                ready_consumable_option=view.ready_consumable_option,
            )
        )
        screen = with_creature_art(screen, view.combat, view.location, view.variant)
        return screen
    if view.kind == "hunt_fled":
        return render_tdo_hunt_fled(view)
    if view.kind in {"hunt_victory", "hunt_defeat"} and _is_tdo_hunt(view):
        return render_tdo_hunt_result(view)
    if view.kind == "hunt_defeat":
        heading = "💀 Derrota"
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
        return Screen(text, "road_defeat", InlineKeyboardMarkup(inline_keyboard=keyboard), parse_mode="HTML")
    if view.kind == "hunt_victory":
        # UI v1.6.2, 47.3: Vitória · Criatura, Local · Região, Recompensas e [← Local].
        region = _location_copy(view.location)[1].split(" · ")[0]
        heading = "🏆 Vitória" + (f" · {escape(view.creature)}" if view.creature else "")
        text = f"{heading}\n{escape(view.location)} · {region}"
        if view.reward_lines:
            text += "\n\n🎁 Recompensas\n\n" + "\n".join(view.reward_lines)
        keyboard = [[_local_return(view.location)]]
        return Screen(text, "road_victory", InlineKeyboardMarkup(inline_keyboard=keyboard), parse_mode="HTML")
    if view.kind == "exploration" and _is_tdo_desbravar_result(view):
        if view.combat_outcome == "fled":
            return render_tdo_hunt_fled(view)
        if view.combat_outcome == "defeat" or (view.recovery_brazier and view.recovery_location):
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
                    fallen_xp_notice(view.fallen_xp, view.fallen_xp_place),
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
        "nareth_campinas", "nareth_posto", "camara",
    }:
        # Decisão do autor 2026-12-16: a tela "Local Atual" não existe mais.
        if view.location == CAMARA:
            return render_camara(view.camara_p6_completed)
        from asterion.application.road import region_key_of
        from asterion.bot.world_ui import render_adventure

        return render_adventure(region_key_of(view.location))
    return Screen(
        "Local indisponível.",
        "road",
        InlineKeyboardMarkup(
            inline_keyboard=[[InlineKeyboardButton(text="← Menu", callback_data="menu:back")]]
        ),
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
    """Resultado do Desbravar num Local de Região (luta, evento ou descoberta)."""
    from asterion.application.road import is_region_place

    return (
        view.attempt_id is not None
        and is_region_place(view.location)
    )


def _is_tdo_hunt(view: RoadView) -> bool:
    """Combate do Desbravar em qualquer Região (PvE e o encontro PvPvE).

    Todo resultado de combate originado pelo Desbravar usa o mesmo molde global, também
    em Grupo (decisão do autor 2026-12-23: a luta em Grupo nasce do Desbravar).
    """
    from asterion.application.road import is_region_place

    if view.combat_context not in {"road", "pvpve", "group_hunt"}:
        return False
    return is_region_place(view.recovery_location or view.location)


def _result_variant(view: RoadView, options: tuple[str, ...]) -> str:
    """Variação estável (mesma atividade, mesmo texto) para as narrações de resultado."""
    seed = view.activity_id.int if view.activity_id is not None else len(view.location)
    return options[seed % len(options)]


def _capitalized(text: str) -> str:
    """Maiúscula inicial: sem o nome da criatura a frase começa em "a criatura"."""
    return text[:1].upper() + text[1:]


def _victory_narration(view: RoadView, *, codex: bool = False) -> str:
    """v1.26: no máximo 2 parágrafos curtos. Com o Códice atualizado, o 2º conta o que o
    personagem aprendeu (sem termos do sistema)."""
    creature = escape(view.creature) if view.creature else "a criatura"
    place = escape(view.location)
    regional = regional_result_texts(view.location, "codex" if codex else "victory")
    if regional:
        return _capitalized(_result_variant(view, regional).format(creature=creature, place=place))
    if codex:
        options = (
            f"{creature} tomba, e {place} se cala de repente. O último estertor se perde "
            "entre as cinzas, e você ainda ouve o compasso dos golpes martelando a cabeça.\n\n"
            f"Algo do que viu fica gravado: como {creature} media a distância, onde "
            "descarregava o peso e o instante exato em que baixava a guarda. "
            "Esse saber custou caro, mas agora é seu.",
            f"O último golpe encontra o alvo, e {creature} cede entre as cinzas de {place}. "
            "O corpo pesa, a lâmina treme, e o silêncio demora a voltar.\n\n"
            "Durante a luta você aprendeu a ler seus movimentos, um a um, "
            "até antecipar cada investida. Na próxima vez, saberá o que esperar.",
            f"O silêncio volta a {place}, e {creature} já não se move. "
            "A fuligem se levanta devagar, e só então você sente o peso de cada golpe trocado.\n\n"
            "Você repassa cada investida e entende de onde partia o ataque, "
            "e o que vinha logo depois dele. Esse saber agora é seu.",
            f"{creature} desaba, e a fuligem de {place} cobre o que restou da luta. "
            "O ar morno carrega o cheiro de ferro e cinza.\n\n"
            f"A batalha ensinou mais do que feriu: você já conhece o ritmo de {creature}, "
            "o ponto onde cede e o que desperta sua fúria. "
            "Da próxima vez, isso fará toda a diferença.",
            f"{creature} cai de joelhos e se apaga, e o rumor da luta se dissolve nas "
            f"ruínas de {place}. Suas mãos ainda formigam do último impacto.\n\n"
            "Só agora você percebe o que os olhos guardaram: o modo como atacava, o "
            "momento de recuar e o vazio logo depois do golpe. Não é pouca coisa.",
            f"Nas cinzas de {place}, {creature} dá o último suspiro. Você apoia a lâmina "
            "no chão e deixa o corpo descansar por um instante.\n\n"
            "A luta foi uma lição cruel e eficaz. Você leu os sinais, entendeu o padrão "
            "e guardou tudo. Quando voltar a encontrar algo assim, não será pego de surpresa.",
            f"O embate termina como começou, em silêncio, com {creature} caído e a poeira "
            f"de {place} subindo devagar. O fôlego volta aos poucos.\n\n"
            "Cada golpe trocado deixou uma pista: o tempo entre investidas, o ponto fraco "
            "na postura, a hora certa de resistir. Você leva esse conhecimento consigo.",
        )
    else:
        options = (
            f"{creature} tomba entre as cinzas de {place}, e o silêncio que se segue pesa "
            "mais do que o rumor da luta. Só o vento morno arrasta a fuligem sobre o que restou.\n\n"
            "Você recupera o fôlego e confere as marcas deixadas no corpo. "
            "Segue adiante, ciente de que o Ocaso nunca cede por muito tempo.",
            f"O último golpe encontra o alvo, e {creature} cede. O terreno de {place} volta a "
            "respirar, e o cheiro de cinza e metal paira no ar.\n\n"
            "Você limpa a lâmina e confere as marcas no corpo, sentindo o custo do confronto "
            "em cada músculo. O caminho, por ora, está livre.",
            f"{creature} se desfaz em quietude, e o eco do combate morre devagar entre as "
            f"ruínas de {place}. Nada mais se move além da fuligem.\n\n"
            "Resta só a própria respiração e o brilho fraco das brasas ao longe. "
            "A vitória é pequena, mas basta para o próximo passo.",
            f"A fuligem assenta sobre {creature}, e {place} fica em silêncio. "
            "Por um instante, nem o vento ousa se mover.\n\n"
            "Cada músculo lembra o custo da luta, e a armadura pesa como nunca. "
            "Ainda assim, o próximo passo vem mais firme.",
            f"{creature} dá o último suspiro, e {place} volta ao seu murmúrio de cinzas. "
            "O sangue pulsa nos ouvidos, e o corpo pede descanso.\n\n"
            "Você ajeita a armadura e olha o horizonte escuro. A estrada continua, "
            "e o Ocaso ainda espera por quem tiver a coragem de seguir.",
            f"O golpe final cala {creature}, e o vento de {place} leva embora o último "
            "rastro do confronto. Nada resta além de ferro frio e fuligem.\n\n"
            "Você respira fundo, guarda a arma e dá o primeiro passo de volta à trilha, "
            "com as marcas da luta como prova de que ainda está de pé.",
            f"Quando {creature} enfim tomba, o chão de {place} parece aliviado. "
            "As brasas ao longe tremulam como se nada tivesse acontecido.\n\n"
            "Você enxuga o suor e confere o que a batalha lhe custou. Não foi pouco, "
            "mas o caminho segue aberto, e é por ele que você vai.",
        )
    return _capitalized(_result_variant(view, options))


def _flee_narration(view: RoadView) -> str:
    creature = escape(view.creature) if view.creature else "a criatura"
    place = escape(view.location)
    regional = regional_result_texts(view.location, "fled")
    if regional:
        return _capitalized(_result_variant(view, regional).format(creature=creature, place=place))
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
    return _capitalized(_result_variant(view, options))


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
    regional = regional_result_texts(view.recovery_location or view.location, "defeat")
    if regional:
        return _result_variant(view, regional).format(brazier=brazier)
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
    "Sob as raízes do Bosque, a terra cede e revela o contorno de uma construção de pedra "
    "coberta de fuligem. Os blocos se encaixam sem argamassa, e os símbolos gastos nas "
    "paredes pertencem aos Antigos Asterianos, que ergueram aqui algo muito antes de a cinza "
    "cair. O silêncio ao redor parece esperar por alguém capaz de lê-los."
)
CAMINHO_OCIDENTAL_DISCOVERY_TEXT = (
    "Entre troncos tortos, marcas de passos antigos formam uma trilha quase apagada, que "
    "segue para o oeste. Ninguém a usa há anos, e os galhos já a engoliram em quase toda "
    "parte, mas quem souber onde olhar ainda consegue acompanhá-la.\n"
    "Você grava cada curva na memória, sem saber aonde ela leva nem se alguém ainda espera "
    "no fim."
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
_NO_DISCOVERY_LINE = frozenset(
    {
        "explore.tdo.bosque.caminho_ocidental",
        "explore.tdo.bosque.estrutura_enterrada",
        "explore.tdo.charneca.pedra_marcada",
        "explore.tdo.estrada.luzes",
        "explore.tdo.estrada.marco_viajantes",
    }
)
DUNGEON_FOUND_LINE = "🗝️ <code>Masmorra Descoberta</code>"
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
    if image in FAMILY_EMOJI:
        reward_lines.append(DUNGEON_FOUND_LINE)
    elif view.result_id not in _NO_DISCOVERY_LINE:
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


def render_passage_discovery(view: RoadView) -> Screen:
    """Passagem para outra Região: molde da descoberta, com a arte da Região de destino."""
    from asterion.bot.ui_format import blocks
    from asterion.domain.region_hubs import REGION_HUBS
    from asterion.domain.region_passage import REGION_NAMES

    region_key = view.result_id.removeprefix("explore.passage.")
    region_name = REGION_NAMES[region_key]
    hub = REGION_HUBS[region_key]
    first = (
        "Entre pedras caídas e troncos secos, uma trilha que o mapa nunca registrou se abre "
        "diante de você. O mato a engoliu pelas bordas, mas o chão ainda guarda marcas de "
        "quem tentou seguir por ela e não voltou. Você avança devagar, medindo cada passo, "
        "enquanto a terra que conhece vai ficando para trás."
    )
    second = (
        f"Do outro lado, {region_name} espera, e não promete misericórdia. Ao longe, um "
        f"fio de fumaça marca {hub.hub}, onde alguém ainda mantém o fogo aceso. Agora o "
        "caminho é seu, e o Mapa o levará até lá quando você quiser."
    )
    xp = sum(int(v.replace(".", "")) for v in _XP_IN_RECEIPT.findall(view.result_text or ""))
    text = blocks(
        "🗺️ <b>Passagem</b>",
        f"<i>{first}</i>",
        f"<i>{second}</i>",
        "\n".join(
            [
                "🎁 <b>Recompensas:</b>", "",
                *([f"✨ <code>{xp} XP</code>"] if xp else []),
                f"{hub.emoji} <code>{region_name}</code>",
                f"🏕️ <code>{hub.hub}</code>",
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
        return ""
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
        reward_lines.append(DUNGEON_FOUND_LINE)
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
    title = f"🔥 <b>{escape(brazier_name)}</b>"
    parts = [
        title,
        f"<i>{_hub_brazier_text(found, brazier_id)}</i>",
        _brazier_status(view),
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
        reward_block = None
    text = blocks(
        f"🔥 <b>{name}</b>",
        f"<i>{body}</i>",
        _brazier_status(view),
        reward_block,
    )
    rest_row = [InlineKeyboardButton(text="🔥 Descansar", callback_data=f"world:rest:{brazier_id}")]
    rows = [rest_row, *_discovery_keyboard(view).inline_keyboard]
    # A arte é a do próprio Braseiro, não a do Local onde ele foi achado.
    return Screen(text, brazier_id, InlineKeyboardMarkup(inline_keyboard=rows), parse_mode="HTML")


def is_brazier_result(view) -> bool:
    """Resultado do Desbravar que é um Braseiro achado (da tabela do Local ou do sorteio)."""
    result_id = getattr(view, "result_id", None) or ""
    return result_id in BRAZIER_DISCOVERY or result_id.startswith("explore.hub.brazier.")


def render_brazier_rested(brazier_id: str, view) -> Screen:
    """Depois de Descansar num Braseiro achado no Desbravar: texto de descanso e HP cheio."""
    from asterion.application.road import BRAZIER_DETAILS
    from asterion.bot.refuge_ui import BRAZIER_RECOVERED_TEXT
    from asterion.bot.ui_format import blocks

    name = BRAZIER_DETAILS[brazier_id][1] if brazier_id in BRAZIER_DETAILS else "Braseiro"
    text = blocks(
        f"🔥 <b>{escape(name)}</b>",
        f"<i>{escape(BRAZIER_RECOVERED_TEXT)}</i>",
        _brazier_status(view),
    )
    return Screen(text, brazier_id, _discovery_keyboard(view), parse_mode="HTML")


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


def _brazier_status(view) -> str:
    """Bloco de status dos Braseiros, igual ao do Refúgio: emoji, [TAG], nome, HP e barra."""
    from asterion.bot.refuge_ui import brazier_status
    from asterion.bot.world_ui import CLASS_EMOJI

    return brazier_status(
        view.name,
        view.hp,
        view.max_hp,
        emoji=CLASS_EMOJI.get(view.character_class, "👤"),
        guild_tag=view.guild_tag,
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
_CONTRACT_RECEIPT = re.compile(r"📜 (?:\d+/\d+ .+|Contrato Concluído)")
_RECEIPT_DAMAGE = re.compile(r"⚔️ Dano causado · ([\d.]+)")

# Pop-up ao concluir no Desbravar: o jogador segue lá e recebe a recompensa depois.
CONTRACT_DONE_NOTICE = "📜 Contrato concluído! Receba a recompensa no mural de Contratos."
MISSION_DONE_NOTICE = "📜 Missão concluída! Receba a recompensa com quem fez o pedido."


def completion_notice(view) -> str | None:
    """Aviso de Contrato ou Missão concluídos por este resultado."""
    text = getattr(view, "result_text", None) or ""
    if "📜 Contrato Concluído" in text:
        return CONTRACT_DONE_NOTICE
    return MISSION_DONE_NOTICE if "📜 Missão Concluída" in text else None



LOW_HP_NOTICE = (
    "🩸 <b>Vida baixa.</b> A vida não volta sozinha: descanse antes da próxima luta. Ferido, "
    "você também tem mais chance de achar um Braseiro ao Desbravar."
)


def _wounded_rest_row(view: RoadView):
    """Descansar na Vitória, quando sobrou menos da metade da vida."""
    from asterion.application.road import BRAZIER_FOR_LOCATION, MAP_REGION_HUBS, region_key_of
    from asterion.bot.ui_format import button

    if view.story_fight or view.side_fight or not view.max_hp:
        return None
    region_key = region_key_of(view.location)
    if not is_wounded(view.hp, view.max_hp) or region_key not in MAP_REGION_HUBS:
        return None
    brazier_id = BRAZIER_FOR_LOCATION[MAP_REGION_HUBS[region_key]]
    return [button("🔥 Descansar", f"world:rest:{brazier_id}")]


def _desbravar_combat_victory(view: RoadView) -> Screen:
    """Vitória de luta do Desbravar no molde do Prólogo: arte do Local, narração e Recompensas."""
    from dataclasses import replace

    from asterion.bot.ui_format import rewards

    receipt = view.result_text or ""
    creature = _RECEIPT_CREATURE.search(receipt)
    reward_lines: list = []
    level_up = None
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
        elif _RECEIPT_DAMAGE.fullmatch(line) is not None:
            continue  # v1.26: dano causado nunca aparece
        elif line.startswith(RECOVERED_XP_PREFIX):
            amount = int(line.removeprefix(RECOVERED_XP_PREFIX))
            reward_lines.append(recovered_xp_line(amount))
        elif line.startswith(LEVEL_UP_PREFIX):
            level_up = line.removeprefix(LEVEL_UP_PREFIX)
        elif _is_codex_receipt(line):
            if CODEX_UPDATED_LINE not in reward_lines:
                reward_lines.append(CODEX_UPDATED_LINE)
        elif _CONTRACT_RECEIPT.fullmatch(line) is not None:
            reward_lines.append(f"📜 <code>{escape(line.removeprefix('📜 '))}</code>")
        elif line.startswith("🧭 Primeiro Passo"):
            reward_lines.append(f"<b>{escape(line)}</b>")
        elif line.startswith(("📖 ", "📜 ")):
            reward_lines.append(escape(line))
        elif line.startswith("📖 <code>Códice Atualizado"):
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
        f"<i>{_victory_narration(named, codex=CODEX_UPDATED_LINE in reward_lines)}</i>",
        rewards([*_victory_codex(reward_lines), level_up_line(level_up) if level_up else ""]),
        LOW_HP_NOTICE if _wounded_rest_row(view) else None,
    )
    keyboard = _result_keyboard(_wounded_rest_row(view))
    if view.story_fight or view.side_fight:
        # Luta de uma cena: Continuar abre a próxima tela da história ou da Secundária.
        target = "story:next" if view.story_fight else "side:next"
        follow = InlineKeyboardButton(text="👣 Continuar", callback_data=target)
        keyboard = InlineKeyboardMarkup(inline_keyboard=[[follow], *keyboard.inline_keyboard])
    return Screen(
        text,
        location_key(view.location),
        keyboard,
        parse_mode="HTML",
    )


def render_tdo_hunt_result(view: RoadView) -> Screen:
    """Vitória/Derrota do Desbravar: imagem, título, narração, Recompensas e botões."""
    from asterion.bot.ui_format import blocks, rewards

    # Vitória mostra a arte do local onde a luta aconteceu.
    image = location_key(view.location) if view.location else "road_victory"
    if view.kind == "hunt_victory":
        text = blocks(
            "🏆 <b>Vitória</b>",
            f"<i>{_victory_narration(view, codex=any(_is_codex_receipt(line) for line in view.reward_lines))}</i>",
            rewards(_victory_codex(view.reward_lines)),
        )
        return Screen(text, image, _result_keyboard(), parse_mode="HTML")
    text = blocks(
        "💀 <b>Derrota</b>",
        f"<i>{_defeat_narration(view)}</i>",
        fallen_xp_notice(view.fallen_xp, view.fallen_xp_place),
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


