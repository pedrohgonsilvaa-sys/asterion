"""Bloco UI 1 v1.1.0: HUD/Refúgio, Explorar, Caçadas, Masmorras, Missões e Prólogo."""

from __future__ import annotations

from decimal import Decimal
from uuid import uuid4

from asterion.application.road import REFUGE, RoadView
from asterion.application.tdo_explore import ExploreResult
from asterion.application.world import WorldView
from asterion.bot import refuge_ui
from asterion.bot.asset_catalog import location_key
from asterion.bot.creation_ui import COPY
from asterion.bot.prologue_ui import (
    VICTORY_REWARD_LINES,
    art_label,
    render_scene,
)
from asterion.bot.road_ui import render_road
from asterion.bot.tdo_hub_ui import render_explore_entry, render_explore_result
from asterion.bot.ui_format import bar, reward_html, rewards
from asterion.bot.world_ui import render_refuge_dashboard


def _view(**overrides) -> WorldView:
    data = dict(
        kind="menu",
        character_id=uuid4(),
        name="Ornn",
        race="remanescente",
        character_class="vigia",
        hp=Decimal("631"),
        max_hp=Decimal("631"),
        vigor=100,
        max_vigor=100,
        xp=320,
        region="Terras do Ocaso",
        location=REFUGE,
        xp_required=4800,
        crowns=1250,
    )
    data.update(overrides)
    return WorldView(**data)


def _labels(screen) -> list[list[str]]:
    return [[button.text for button in row] for row in screen.keyboard.inline_keyboard]


def _callbacks(screen) -> list[str]:
    return [button.callback_data for row in screen.keyboard.inline_keyboard for button in row]


# ---- §1 padrão global ----------------------------------------------------------------


def test_bars_have_ten_segments():
    assert bar(320, 4800, "🟦") == "🟦" + "⬜" * 9
    assert bar(631, 631, "🟥") == "🟥" * 10
    assert len(bar(0, 100, "🟨")) == 10


def test_rewards_block_has_blank_line_and_no_plus_or_multiplier():
    block = rewards(["✨ <code>320 XP</code>", "🪙 <code>3 Coroas</code>"])
    assert block == "🎁 <b>Recompensas:</b>\n\n✨ <code>320 XP</code>\n🪙 <code>3 Coroas</code>"
    assert reward_html("✨ XP · 1.234") == "✨ <code>1.234 XP</code>"
    assert reward_html("🪙 Coroas · 80") == "🪙 <code>80 Coroas</code>"
    assert reward_html("📦 Ferro de Fuligem · 3") == "🧲 <code>3 Ferro de Fuligem</code>"
    for line in VICTORY_REWARD_LINES:
        assert "+" not in line and "x3" not in line.lower()


# ---- §2 HUD e Refúgio -----------------------------------------------------------------


def test_hud_layout_and_menu_order():
    screen = render_refuge_dashboard(_view(legacy_level=1))
    blocks = screen.text.split("\n\n")
    assert blocks[0] == "<b>🌘 Terras do Ocaso</b>"
    assert blocks[1].splitlines() == [
        "🏹 <b>Ornn</b> · <code>Nv. 1</code> · <code>Legado I</code>",
        "🎖️ <code>Caminhante das Cinzas</code>",
        "👘 <code>Viajante de Asterion</code>",
        "🪙 <b>Coroas</b> · <code>1.250</code>",
    ]
    assert blocks[2].splitlines() == [
        "❤️ <b>Vida</b> · <code>631/631</code>",
        "🟩" * 10,
        "⚡ <b>Vigor</b> · <code>100/100</code>",
        "🟨" * 10,
        "✨ <b>XP</b> · <code>320/4.800</code>",
        "🟦" + "⬜" * 9,
    ]
    assert len(blocks) == 3
    assert _labels(screen) == [
        ["⛰️ Aventura", "🗺️ Mapa"],
        ["👤 Personagem", "🏪 Mercado"],
        ["🏟️ Arena", "🏰 Guilda"],
        ["🤝 Social", "📅 Calendário"],
        ["🌌 Eventos", "📖 Códice"],
        ["🏆 Classificação", "🎁 Benefícios"],
        ["🌐 Comunidade", "⚙️ Configurações"],
    ]


def test_hud_daily_gift_is_full_width_first_row():
    from asterion.bot.refuge_hud import RefugeHud

    screen = render_refuge_dashboard(_view(), hud=RefugeHud(gift_available=True))
    assert _labels(screen)[0] == ["🎁 Resgatar Dádiva Diária"]
    assert _labels(screen)[1] == ["⛰️ Aventura", "🗺️ Mapa"]


def test_refuge_local_uses_refuge_art_and_lists_services():
    screen = refuge_ui.render_refuge_local()
    assert screen.image_key == location_key(REFUGE)
    assert screen.image_key != refuge_ui.REFUGE_BRAZIER_ID
    assert _labels(screen) == [
        ["🧭 Alda", "🖋️ Oren"],
        ["⚔️ Darian", "⚒️ Thorin"],
        ["🧪 Sila", "🎖️ Vael"],
        ["🔥 Braseiro do Refúgio"],
        ["↩️ Retornar"],
        ["🏠 Menu Principal"],
    ]
    # Fase C2: o Refúgio volta à ⛰️ Aventura (antes disparava um Desbravar).
    # Decisão do autor 2026-12-02: Thorin substitui Edran e Torren; Corvin sai.
    assert _callbacks(screen) == [
        "refuge:alda", "refuge:oren", "refuge:darian", "character:professions",
        "refuge:sila", "refuge:vael", "refuge:brazier", "adv:hub", "menu:back",
    ]
    assert "Dádiva" not in screen.text and "Travessia" not in screen.text


def test_brazier_shows_only_hp_and_hides_recover_when_full():
    hurt = refuge_ui.render_refuge_brazier(
        "Ornn", Decimal(420), Decimal(631), emoji="🏹", guild_tag="CIN"
    )
    assert "<b>🏹 [CIN] Ornn</b>\n❤️ <b>HP</b> · <code>420/631</code>\n" in hurt.text
    assert "Vigor" not in hurt.text
    assert _labels(hurt) == [["🔥 Descansar"], ["↩️ Retornar"]]
    full = refuge_ui.render_refuge_brazier("Ornn", Decimal(631), Decimal(631), emoji="🏹")
    assert _labels(full) == [["↩️ Retornar"]]
    recovered = refuge_ui.render_refuge_brazier(
        "Ornn", Decimal(631), Decimal(631), emoji="🏹", recovered=True
    )
    assert "o calor devolve suas forças" in recovered.text
    assert "Ornn" not in recovered.text.split("\n\n")[1]



# ---- §3 Explorar ----------------------------------------------------------------------


def test_explore_entry_has_three_paths_status_without_name_and_back():
    screen = render_explore_entry(_view(xp=1240), remaining=2)
    assert "Ornn" not in screen.text and "Vigia" not in screen.text
    assert "✨ <code>1.240/4.800</code>\n" + "🟦" * 2 + "⬜" * 8 in screen.text
    assert _labels(screen) == [
        ["👣 Seguir pela estrada"],
        ["🌲 Seguir pela trilha"],
        ["🪨 Explorar os arredores"],
        ["↩️ Retornar"],
    ]
    assert set(_callbacks(screen)[:3]) == {"tdo:explore:go"}
    assert _callbacks(screen)[-1] == "menu:back"
    empty = render_explore_entry(_view(), remaining=0)
    assert "Não há mais o que explorar por aqui." in empty.text
    assert _labels(empty) == [["↩️ Retornar"]]


def test_explore_discovery_mold():
    screen = render_explore_result(
        ExploreResult("discovered", label="Charneca da Fuligem", xp=120)
    )
    assert screen.text.startswith("🌫️ <b>Charneca da Fuligem</b>\n\n<i>Depois de atravessar")
    assert (
        "🎁 <b>Recompensas:</b>\n\n🗺️ <b>Descoberta da Charneca da Fuligem</b>\n"
        "✨ <code>120 XP</code>"
    ) in screen.text
    assert screen.image_key == location_key("Charneca da Fuligem")
    assert _labels(screen) == [["🧭 Continuar explorando"], ["↩️ Retornar"]]


# ---- §4 Caçadas -----------------------------------------------------------------------


def test_hunt_victory_and_defeat_molds():
    victory = render_road(
        RoadView(
            "hunt_victory",
            uuid4(),
            "Charneca da Fuligem",
            activity_id=uuid4(),
            reward_lines=("✨ <code>120 XP</code>", "🪙 <code>80 Coroas</code>"),
        )
    )
    assert victory.text.startswith("🏆 <b>Vitória</b>\n\n<i>")
    assert "🎁 <b>Recompensas:</b>\n\n✨ <code>120 XP</code>\n🪙 <code>80 Coroas</code>" in (
        victory.text
    )
    assert _labels(victory) == [["⚔️ Desbravar"], ["↩️ Retornar"], ["🏠 Menu Principal"]]
    defeat = render_road(
        RoadView("hunt_defeat", uuid4(), REFUGE, recovery_location=REFUGE)
    )
    assert defeat.text.startswith("💀 <b>Derrota</b>")
    assert "Recompensas" not in defeat.text
    # Shell aprovado: a recuperação (já feita no serviço) vai na narração imersiva.
    assert "<i>" in defeat.text and "Desbravar" not in defeat.text
    assert _labels(defeat) == [["🏠 Menu Principal"]]


# ---- §6 Missões -----------------------------------------------------------------------




# ---- §7/§8 Combate e Prólogo ----------------------------------------------------------


def test_art_button_uses_the_real_art_emoji_and_name():
    assert art_label("🏹 Disparo Preciso", "art") == "🏹 Disparo Preciso"
    assert art_label("Golpe de Guarda", "class_art.sentinela.golpe_de_guarda") == (
        "🗡️ Golpe de Guarda"
    )
    assert art_label("Quebra-Postura", "class_art.sentinela.quebra_postura") == (
        "✨ Quebra-Postura"
    )


def test_prologue_specific_corrections():
    cinzas = render_scene("cinzas")
    assert cinzas.image_key == location_key("Estrada das Cinzas")
    assert [row[0].text for row in cinzas.keyboard.inline_keyboard] == [
        "🦶 Seguir",
        "🔎 Examinar",
        "👂 Ouvir",
    ]
    assert "…" not in render_scene("rastros").text
    purse = render_scene("destrocos", show_objects=True)
    assert "🎁 <b>Recompensas:</b>\n\n🪙 <code>2 Coroas</code>" in purse.text


def test_creation_review_and_class_texts_are_objective():
    # O texto de revisão aprovado (UI §1.2) abre com "Seu personagem": só a Classe é objetiva.
    for key in ("class",):
        text = COPY[key]
        assert "Seu " not in text and "Sua " not in text and "seu " not in text


# ---- §2 Darian: treinamentos ---------------------------------------------------


def test_weapon_training_lists_class_families_and_family_shows_canonical_terms():
    from asterion.application.weapon_proficiency import TrainerEntry, TrainerView
    from asterion.bot.weapon_trainer_ui import render_weapon_family, render_weapon_trainer
    from asterion.domain.weapon_proficiency import ProficiencyFamily, acquisition_terms

    terms = acquisition_terms(2)
    view = TrainerView(
        "vigia",
        10,
        1500,
        True,
        terms,
        (
            TrainerEntry(ProficiencyFamily.BOWS, True),
            TrainerEntry(ProficiencyFamily.SWORDS, False),
            TrainerEntry(ProficiencyFamily.SHIELD, False),
        ),
    )
    root = render_weapon_trainer(view)
    # Só famílias que a Classe pode aprender e ainda não tem; a dominada (Arcos) não aparece.
    assert _labels(root) == [
        ["🗡️ Espadas"],
        ["↩️ Retornar"],
        ["🏠 Menu Principal"],
    ]
    assert "Coroas" not in root.text
    assert "Proficiências" not in root.text
    family = render_weapon_family(view, ProficiencyFamily.SWORDS)
    assert "⭐" not in family.text and "Nível" not in family.text
    assert "Darian pousa duas lâminas" in family.text
    assert "🪙 <b>Custo</b> · <code>" in family.text and "1.500" not in family.text
    assert "⚔️ <b>Armas</b> · <code>Espada</code>" in family.text
    assert _labels(family) == [["📜 Adquirir Proficiência"], ["↩️ Retornar"], ["🏠 Menu Principal"]]
    owned = render_weapon_family(view, ProficiencyFamily.BOWS)
    assert "📜 <b>Proficiência</b> · <code>Dominada</code>" in owned.text
    assert _labels(owned) == [["↩️ Retornar"], ["🏠 Menu Principal"]]
    refused = render_weapon_family(view, ProficiencyFamily.ARCANE_FOCI)
    assert "Darian olha para o cajado" in refused.text and "Custo" not in refused.text
    assert _labels(refused) == [["↩️ Retornar"], ["🏠 Menu Principal"]]
    shield = render_weapon_family(view, ProficiencyFamily.SHIELD)
    assert shield.text.startswith("🛡️ <b>Treinamento de Escudos</b>")
    assert _labels(shield)[0] == ["📜 Adquirir Proficiência"]


def test_armor_training_uses_canonical_terms():
    from asterion.application.armor_proficiency import ArmorTrainerEntry, ArmorTrainerView
    from asterion.bot.armor_trainer_ui import render_armor_class, render_armor_trainer
    from asterion.domain.armor_proficiency import ARMOR_TERMS

    view = ArmorTrainerView(
        12,
        900,
        True,
        tuple(ArmorTrainerEntry(t, t.armor_class == "veste") for t in ARMOR_TERMS.values()),
    )
    # Veste dominada não ganha botão; 3 restantes, um abaixo do outro, depois Retornar/Menu.
    assert _labels(render_armor_trainer(view)) == [
        ["🥋 Leve"], ["🦺 Média"], ["⛑️ Pesada"], ["↩️ Retornar"], ["🏠 Menu Principal"]
    ]
    media = render_armor_class(view, "media")
    assert "<b>Nível</b>" not in media.text  # override 2026-12-01: no level gate shown
    assert "🪙 <b>Custo</b> · <code>400 Coroas</code>" in media.text
    assert "⚡️ <b>Esquiva</b> · <code>+0,5%</code>" in media.text
    assert "💢 <b>Bloqueio</b> · <code>+0,5%</code>" in media.text
    assert "Dominada" in render_armor_class(view, "veste").text


def test_trainers_hide_every_family_button_once_all_are_owned():
    from asterion.application.armor_proficiency import ArmorTrainerEntry, ArmorTrainerView
    from asterion.application.weapon_proficiency import TrainerEntry, TrainerView
    from asterion.bot.armor_trainer_ui import render_armor_trainer
    from asterion.bot.weapon_trainer_ui import render_weapon_trainer
    from asterion.domain.armor_proficiency import ARMOR_TERMS
    from asterion.domain.weapon_proficiency import ProficiencyFamily, acquisition_terms

    weapons = TrainerView(
        "vigia", 10, 1500, True, acquisition_terms(2),
        (TrainerEntry(ProficiencyFamily.BOWS, True), TrainerEntry(ProficiencyFamily.SWORDS, True)),
    )
    root = render_weapon_trainer(weapons)
    assert _labels(root) == [["↩️ Retornar"], ["🏠 Menu Principal"]]
    assert "Não tenho mais nada para lhe ensinar com o aço" in root.text

    armors = ArmorTrainerView(
        12, 900, True, tuple(ArmorTrainerEntry(t, True) for t in ARMOR_TERMS.values())
    )
    armor = render_armor_trainer(armors)
    assert _labels(armor) == [["↩️ Retornar"], ["🏠 Menu Principal"]]
    assert "Do linho ao aço" in armor.text


# ---- §5 Masmorras -------------------------------------------------------------------


def test_dungeon_screens_follow_the_mold_with_canonical_values():
    from asterion.application.dungeons import DungeonView
    from asterion.bot.dungeon_ui import render_dungeons

    base = dict(
        character_id=uuid4(),
        character_name="Ornn",
        level=5,
        location="Charneca da Fuligem",
        hp=Decimal(631),
        max_hp=Decimal(631),
        vigor=100,
        max_vigor=100,
        family_id="dungeon.tdo.cripta_ocaso",
        dungeon_name="Cripta do Ocaso",
        difficulty_gates=(("stable", "available"), ("fractured", "first_stable")),
    )
    known = render_dungeons(
        DungeonView(
            "known",
            known_dungeons=(
                ("dungeon.tdo.cripta_ocaso", "Cripta do Ocaso", "Nv.4–7", "Charneca", "TDO"),
                ("dungeon.tdo.galerias_vigia", "Galerias do Vigia", "Nv.8–10", "Ruínas", "TDO"),
            ),
            **base,
        )
    )
    # Fase C2: 2 Masmorras (par) lado a lado.
    assert _labels(known) == [
        ["⛓️ Cripta do Ocaso", "🏛️ Galerias do Vigia"],
        ["↩️ Retornar"],
        ["🏠 Menu Principal"],
    ]
    intro = render_dungeons(DungeonView("detail", **base))
    assert _labels(intro) == [["👤 Solo", "👥 Grupo"], ["↩️ Retornar"], ["🏠 Menu Principal"]]
    done = render_dungeons(
        DungeonView("completed", reward_lines=("✨ XP · 1.200", "🪙 Coroas · 300"), **base)
    )
    assert "🎁 <b>Recompensas:</b>\n\n✨ <code>1.200 XP</code>\n🪙 <code>300 Coroas</code>" in (
        done.text
    )
    # Recompensas só na conclusão: nenhum encontro intermediário mostra recompensa.
    for ordinal in range(1, 6):
        ready = render_dungeons(
            DungeonView("ready", run_id=uuid4(), ordinal=ordinal, environment="x", **base)
        )
        assert "Recompensas" not in ready.text and "XP" not in ready.text
    failed = render_dungeons(DungeonView("failed", **base))
    assert failed.text.startswith("💀 <b>Masmorra Fracassada</b>")
    assert "Tentar" not in str(_labels(failed))
