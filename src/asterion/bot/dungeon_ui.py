"""Telas de Masmorras (ASTERION_MASMORRAS_VISUAL_E_DECISOES_v1.0)."""

from dataclasses import replace
from decimal import Decimal
from html import escape

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.dungeons import DUNGEON_FAMILIES, DungeonView
from asterion.bot.asset_catalog import with_dungeon_art, with_dungeon_creature_art
from asterion.bot.combat_ui import (
    DungeonCombatCallback,
    class_trial_action_ids,
    dungeon_enemy_cards,
    dungeon_enemy_icon,
    hp_bar,
    render_combat,
)
from asterion.bot.creation_ui import Screen
from asterion.bot.dungeon_texts import (
    combat_narration,
    defeat_brazier_text,
    family_text,
    is_solo,
)
from asterion.bot.tdo_navigation_labels import MAIN_MENU_CALLBACK, MAIN_MENU_LABEL
from asterion.bot.ui_format import (
    back,
    blocks,
    button,
    column,
    mono,
    narrative,
    reward_html,
    rewards,
)
from asterion.bot.ui_format import (
    keyboard as _kb,
)
from asterion.bot.world_ui import CLASS_EMOJI
from asterion.domain.combat import action_target_ids
from asterion.domain.item_names import material_emoji


def _button(label: str, callback: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(text=label, callback_data=callback)


# Callback de cada Masmorra: ``dungeon:m:{chave}`` (uma letra, cabe nos 64 bytes).
FAMILY_KEYS = {
    "dungeon.tdo.cripta_ocaso": "c",
    "dungeon.tdo.galerias_vigia": "g",
    "dungeon.vde.fosso_raizes": "f",
    "dungeon.vde.santuario_no_antigo": "s",
    "dungeon.nareth.galerias_meridiano": "n",
    "dungeon.nareth.observatorio_afundado": "o",
    "dungeon.varzeas.enfermaria_afundada": "i",
    "dungeon.varzeas.cisterna_transferencia": "t",
    "dungeon.altos.pedreira_contrapeso": "p",
    "dungeon.altos.bastilha_profunda": "b",
    "dungeon.confins.arquivo_retorno": "a",
    "dungeon.confins.camara_contradicoes": "v",
}
FAMILY_BY_KEY = {key: family for family, key in FAMILY_KEYS.items()}
FAMILY_CALLBACKS = {family: f"dungeon:m:{key}" for family, key in FAMILY_KEYS.items()}
FAMILY_EMOJI = {"dungeon.tdo.cripta_ocaso": "⛓️", "dungeon.tdo.galerias_vigia": "🏛️"}
DUNGEONS_TITLE = "⛓️ <b>Masmorras</b>"
DUNGEONS_TEXT = (
    "Alguns caminhos não foram feitos para serem encontrados. Entre ruínas esquecidas e "
    "estruturas consumidas pelo tempo, antigas entradas ainda conduzem às profundezas do Ocaso."
)
DUNGEON_INTRO_TEXT = (
    "Uma passagem esquecida conduz para além das trilhas conhecidas. O ar muda à medida que "
    "avança. As paredes guardam marcas de quem esteve aqui antes — e nem todas parecem ter "
    "partido."
)
# Feito de primeira conclusão de cada Masmorra (knowledge_catalog). Sem Feito: sem linha.
FIRST_CLEAR_FEATS = {
    "dungeon.tdo.cripta_ocaso": "Silêncio entre os Nomes",
    "dungeon.tdo.galerias_vigia": "A Ordem Interrompida",
    "dungeon.vde.fosso_raizes": "Aquilo que Pende",
    "dungeon.vde.santuario_no_antigo": "O Nó Antigo",
    "dungeon.nareth.galerias_meridiano": "O Que Retorna",
    "dungeon.nareth.observatorio_afundado": "Referência Afundada",
    "dungeon.varzeas.enfermaria_afundada": "Sem Paciente",
    "dungeon.varzeas.cisterna_transferencia": "Fluxo Contido",
}
EXIT_LABEL = "🚪 Sair da Masmorra"
ABANDON_LABEL = "🚪 Abandonar"
LOBBY_STATUS = {"joined": "No grupo", "confirmed": "Confirmado", "invited": "Convidado"}


def _main_menu() -> list[InlineKeyboardButton]:
    return [button(MAIN_MENU_LABEL, MAIN_MENU_CALLBACK)]


def _emoji(family_id: str) -> str:
    return FAMILY_EMOJI.get(family_id, "🗝️")


def _dungeon_title(view: DungeonView) -> str:
    return f"{_emoji(view.family_id)} <b>{escape(view.dungeon_name)}</b>"


def _notice(view: DungeonView) -> str | None:
    if view.reason == "foreground":
        return "🔒 Atividade · Conclua o primeiro plano atual"
    return None


def _members(view: DungeonView) -> str | None:
    """Membros da run: classe, [TAG] Nome, ❤️ e barra; derrotado com 💀 e barra vazia."""
    lines = []
    for index, (name, _level, hp, max_hp, _vigor, status) in enumerate(view.party_members):
        character_class, tag = (
            view.party_identity[index] if index < len(view.party_identity) else ("", None)
        )
        defeated = status != "active"
        emoji = "💀" if defeated else CLASS_EMOJI.get(character_class, "👤")
        label = f"[{tag}] {name}" if tag else name
        current = Decimal(0) if defeated else Decimal(hp)
        lines.append(
            f"{emoji} <b>{escape(label)}</b>\n"
            f"❤️ {mono(f'{_number(current)}/{_number(Decimal(max_hp))}')}\n"
            f"{hp_bar(current, Decimal(max_hp))}"
        )
    return "\n\n".join(lines) or None


def _number(value: Decimal) -> str:
    return str(int(value))


def _reward(line: str, view: DungeonView) -> str:
    family = DUNGEON_FAMILIES.get(view.family_id)
    if family is not None and line.startswith(f"📦 {family.core_name} · "):
        quantity = line.rsplit("· ", 1)[-1]
        return f"{material_emoji(family.core_name)} {mono(f'{quantity} {family.core_name}')}"
    if line.startswith("📜 Receita · "):
        name = line.removeprefix("📜 Receita · ").removesuffix(" · Revelada")
        return f"📜 {mono(f'1 Receita · {name}')}"
    return reward_html(line)


def _list(view: DungeonView) -> Screen:
    options = [
        button(f"{_emoji(family_id)} {name}", FAMILY_CALLBACKS.get(family_id, "dungeon:known"))
        for family_id, name, *_ in view.known_dungeons
        if family_id in FAMILY_CALLBACKS
    ]
    return Screen(
        blocks(DUNGEONS_TITLE, narrative(DUNGEONS_TEXT)),
        "dungeon_crypt",
        _kb(*column(*options), back("adv:hub"), _main_menu()),
        "HTML",
    )


def _lobby(view: DungeonView) -> Screen:
    lines = []
    for index, (name, level, hp, max_hp, vigor, status) in enumerate(
        view.party_members, start=1
    ):
        leader = " 👑" if index == 1 else ""
        lines.append(
            f"{index}. {escape(name)}{leader} · Nv.{level} · ❤️ {hp}/{max_hp} · "
            f"⚡ {vigor} · {escape(LOBBY_STATUS.get(status, status))}"
        )
    text = (
        f"👥 Grupo\n{escape(view.dungeon_name)}\n\n"
        f"Grupo · {len(view.party_members)}/4\n" + "\n".join(lines)
    )
    if view.reason and view.reason.startswith("invited:"):
        text += f"\n\n✅ Convite enviado para {escape(view.reason.removeprefix('invited:'))}."
    elif view.reason == "use_command":
        text += "\n\nConvide por nome exato enviando:\n/dungeon_invite Nome do Personagem"
    elif view.lobby_leader:
        text += "\n\nConvide por nome exato:\n/dungeon_invite Nome do Personagem"
    rows = []
    if view.lobby_id is not None:
        lobby = f"{view.lobby_id.hex}:{view.lobby_version}"
        if view.lobby_member_status != "confirmed":
            rows.append([_button("✅ Confirmar", f"dungeon:conf:{lobby}")])
        rows.append([_button("Sair do Grupo", f"dungeon:cancel:{lobby}")])
    rows.append(back("dungeon:known"))
    return Screen(text, "dungeon_lobby", InlineKeyboardMarkup(inline_keyboard=rows))


def _story(view: DungeonView, key: str) -> str:
    """Texto da Masmorra (já em HTML itálico) na variante Solo/Grupo da run."""
    return family_text(view.family_id, key, solo=is_solo(view))


def _closed(view: DungeonView, title: str, key: str) -> Screen:
    return Screen(
        blocks(title, _story(view, key)),
        "dungeon_crypt",
        _kb([button(EXIT_LABEL, "dungeon:known")], _main_menu()),
        "HTML",
    )


def _render_dungeons(view: DungeonView) -> Screen:
    if view.kind == "known":
        return _list(view)
    if view.kind in {"empty", "hidden"}:
        return Screen(
            blocks(DUNGEONS_TITLE, "Nenhuma Masmorra conhecida."),
            "dungeon_crypt",
            _kb(back("adv:hub"), _main_menu()),
            "HTML",
        )
    if view.kind == "detail":
        key = FAMILY_KEYS.get(view.family_id)
        if key is None:
            return Screen(
                "⛓️ Masmorra indisponível\n\nEsta Masmorra não está disponível.",
                "dungeon_crypt",
                _kb(back("dungeon:known")),
            )
        return Screen(
            blocks(_dungeon_title(view), narrative(DUNGEON_INTRO_TEXT), _notice(view)),
            "dungeon_crypt",
            _kb(
                [
                    button("👤 Solo", f"dungeon:solo:{key}"),
                    button("👥 Grupo", f"dungeon:group:{key}"),
                ],
                back("dungeon:known"),
                _main_menu(),
            ),
            "HTML",
        )
    if view.kind == "invite":
        callback_id = view.invite_id.hex if view.invite_id else ""
        rows = [
            [
                _button("Aceitar", f"dungeon:inv:{callback_id}:y"),
                _button("Recusar", f"dungeon:inv:{callback_id}:n"),
            ]
        ]
        return Screen(
            f"👥 Convite de Masmorra\n{escape(view.dungeon_name)}",
            "dungeon_lobby",
            InlineKeyboardMarkup(inline_keyboard=rows),
        )
    if view.kind == "lobby":
        return _lobby(view)
    if view.kind in {"invite_declined", "cancelled"} or (
        view.kind == "expired" and view.run_id is None
    ):
        return Screen(
            f"👥 Grupo\n{escape(view.dungeon_name)}\n\nA formação foi encerrada.",
            "dungeon_lobby",
            _kb(back("dungeon:known")),
        )
    run = f"{view.run_id.hex}:{view.state_version}" if view.run_id is not None else ""
    if view.kind == "combat" and view.combat is not None:
        screen = render_combat(view)
        if (
            view.consumable_screen is None
            and view.member_status == "active"
            and run
        ):
            abandon_row = [button(ABANDON_LABEL, f"dungeon:confirm:{run}")]
            rows = [*(screen.keyboard.inline_keyboard if screen.keyboard else []), abandon_row]
            screen = replace(screen, keyboard=InlineKeyboardMarkup(inline_keyboard=rows))
        return screen
    active = view.member_status == "active"
    abandon = [button("❌ Abandonar Masmorra", f"dungeon:confirm:{run}")] if active else []
    if view.kind == "brazier":
        text = blocks(
            "🔥 <b>Braseiro da Masmorra</b>",
            _story(view, "brazier"),
            _members(view),
        )
        rows = (
            [
                [button("🔥 Descansar", f"dungeon:b:{run}")],
                [button("⚔️ Prosseguir", f"dungeon:p:{run}")],
            ]
            if view.run_leader
            else []
        )
        return Screen(text, "dungeon_crypt", _kb(*rows, abandon), "HTML")
    if view.kind == "retry":
        # Derrota com Braseiro ativo: a incursão continua no mesmo run_id.
        text = blocks(
            "💀 <b>Derrota</b>",
            defeat_brazier_text(view.family_id, view.brazier_defeats, solo=is_solo(view)),
            _members(view),
        )
        rows = [[button("🔄 Retornar ao Braseiro", f"dungeon:r:{run}")]] if view.run_leader else []
        return Screen(text, "dungeon_crypt", _kb(*rows, abandon), "HTML")
    if view.kind == "ready":
        story = _story(view, "entry") if view.ordinal <= 1 else combat_narration(view)
        rows = [[button("⚔️ Avançar", f"dungeon:e:{run}")]] if view.run_leader else []
        return Screen(
            blocks(_dungeon_title(view), story or None, _members(view)),
            "dungeon_crypt",
            _kb(*rows, abandon),
            "HTML",
        )
    if view.kind == "failed":
        return _closed(view, "💀 <b>Masmorra Fracassada</b>", "defeat_final")
    if view.kind == "expired":
        return _closed(view, "⌛ <b>Masmorra Expirada</b>", "expired")
    if view.kind == "completed":
        feat = FIRST_CLEAR_FEATS.get(view.family_id) if view.first_clear else None
        text = blocks(
            "🏆 <b>Masmorra Concluída</b>",
            _story(view, "completed"),
            rewards(_reward(line, view) for line in view.reward_lines),
            f"✅ <b>Feito Desbloqueado</b> · {mono(feat)}" if feat else None,
        )
        return Screen(
            text,
            "dungeon_crypt",
            _kb([button("🗝️ Masmorras", "dungeon:known")], _main_menu()),
            "HTML",
        )
    if view.kind == "confirm_abandon" and view.run_id is not None:
        return Screen(
            blocks(_dungeon_title(view), _story(view, "abandon")),
            "dungeon_crypt",
            _kb(
                [button("❌ Abandonar Masmorra", f"dungeon:a:{run}")],
                [button("↩️ Retornar", f"dungeon:back:{run}")],
            ),
            "HTML",
        )
    text = f"⛓️ {escape(view.dungeon_name)}\n\nA execução atual não está disponível."
    return Screen(text, "dungeon_crypt", _kb(back("dungeon:known"), _main_menu()))


def render_dungeon_targets(view: DungeonView, action_index: int) -> Screen:
    state = view.combat
    actor_key = view.combat_actor_key
    actions = class_trial_action_ids(state, actor_key=actor_key)
    if not 0 <= action_index < len(actions):
        return render_combat(view)
    action_id = actions[action_index]
    targets = action_target_ids(state, action_id, actor_key=actor_key or "player")
    if not targets:
        return render_combat(view)
    # action_target_ids returns canonical entity IDs (fighter.id), while
    # Combat.fighters is keyed by internal resolver keys such as "spider".
    # Keep those identities distinct: multiple instances of one creature must
    # remain individually selectable by the callback's versioned target index.
    fighters_by_id = {fighter.id: fighter for fighter in state.fighters.values()}
    target_fighters = [fighters_by_id.get(target_id) for target_id in targets]
    if (
        len(fighters_by_id) != len(state.fighters)
        or len(set(targets)) != len(targets)
        or any(fighter is None or fighter.hp <= 0 for fighter in target_fighters)
    ):
        return Screen(
            "🎯 A lista de alvos ficou indisponível. Atualize o combate antes de escolher.",
            "dungeon",
            InlineKeyboardMarkup(
                inline_keyboard=[
                    [
                        _button(
                            "← Combate",
                            DungeonCombatCallback.for_intent(
                                view.run_id,
                                view.activity_id,
                                state.version,
                                action_index,
                                "b",
                            ).pack(),
                        )
                    ]
                ]
            ),
        )
    key_by_id = {fighter.id: key for key, fighter in state.fighters.items()}
    target_keys = [key_by_id[target_id] for target_id in targets]
    viewer = actor_key if actor_key in state.fighters else "player"
    rows = []
    for index, fighter in enumerate(target_fighters):
        callback = DungeonCombatCallback.for_intent(
            view.run_id, view.activity_id, state.version, action_index, f"d{index:x}"
        ).pack()
        icon = dungeon_enemy_icon(fighter, view.family_id) if fighter.side == "enemy" else "✨"
        rows.append([_button(f"{icon} {fighter.name}", callback)])
    rows.append(
        [
            _button(
                "↩️ Retornar",
                DungeonCombatCallback.for_intent(
                    view.run_id, view.activity_id, state.version, action_index, "b"
                ).pack(),
            )
        ]
    )
    narration = combat_narration(view)
    cards = dungeon_enemy_cards(
        state, viewer, with_effects=False, keys=target_keys, family_id=view.family_id
    )
    text = "\n".join(
        [
            "🎯 <b>Escolha o Alvo</b>",
            "",
            *([narration, ""] if narration else []),
            *cards,
        ]
    ).rstrip()
    screen = Screen(text, "dungeon", InlineKeyboardMarkup(inline_keyboard=rows), "HTML")
    return with_dungeon_creature_art(screen, state, view.family_id)


def render_dungeons(view: DungeonView) -> Screen:
    """Dungeon screen with the art of its family (see asset_catalog)."""
    return with_dungeon_art(_render_dungeons(view), view.family_id)
