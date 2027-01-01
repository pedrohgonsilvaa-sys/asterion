"""Regiões 2 a 6 no molde das Terras do Ocaso (decisão do autor 2026-12-24)."""

from datetime import date
from decimal import Decimal
from uuid import uuid4

import pytest

from asterion.application import contracts
from asterion.application.npc_shop import ShopView, shop_equipment_payload
from asterion.application.road import (
    _DESBRAVAR_LOCAL_IDS,
    BRAZIER_DETAILS,
    BRAZIER_FOR_LOCATION,
    HUB_DESBRAVAR_DELEGATES,
    MAP_REGION_HUBS,
    RoadView,
    _location_label,
    is_region_place,
    region_key_of,
)
from asterion.bot import npc_shop_ui, refuge_ui, thorin_ui
from asterion.bot.armor_trainer_ui import ARMOR_SCENES, ARMOR_TRAINER_NARRATION
from asterion.bot.asset_catalog import npc_key
from asterion.bot.map_ui import LOCKED_NOTICE, render_map
from asterion.bot.pvpve_ui import render_rival_defeat, render_rival_victory
from asterion.bot.region_npcs import REFUGES, localize, localize_text
from asterion.bot.region_result_texts import (
    REGIONAL_PLACE_EMOJI,
    REGIONAL_SEARCH_TEXTS,
    regional_result_texts,
)
from asterion.bot.weapon_trainer_ui import FAMILY_SCENES
from asterion.bot.world_ui import render_adventure
from asterion.domain.npc_shop import SHOP_REGIONS, shop_consumables, shop_equipment
from asterion.domain.region_hubs import HUB_LABELS, REGION_HUBS, NpcRole

OTHERS = ("vde", "nareth", "varzeas", "altos", "confins")
DAY = date(2026, 12, 24)


def _buttons(screen):
    return {b.text: b.callback_data for row in screen.keyboard.inline_keyboard for b in row}


def _shop(region_key):
    return ShopView(5000, True, {}, (), equipment_day=DAY, region_key=region_key)


def test_hub_sheet_matches_the_world_catalog():
    assert set(REGION_HUBS) == set(MAP_REGION_HUBS)
    for key, hub in REGION_HUBS.items():
        assert MAP_REGION_HUBS[key] == hub.hub
        assert BRAZIER_FOR_LOCATION[hub.hub] == hub.brazier_id
        assert hub.brazier_id in BRAZIER_DETAILS
        assert region_key_of(hub.hub) == key
        if key in REFUGES:
            assert REFUGES[key].npc(NpcRole.MERCHANT).first_name == hub.merchant


def test_map_puts_the_lock_before_the_emoji_and_does_not_say_how():
    rows = [(h.region, h.key, h.emoji) for h in REGION_HUBS.values()]
    buttons = _buttons(render_map(rows, locked=frozenset(OTHERS)))
    assert buttons["🌘 Terras do Ocaso"] == "world:map:go:tdo"
    assert buttons["🔒🪢 Vales dos Enforcados"] == "world:map:go:vde"
    assert sum(text.startswith("🔒") for text in buttons) == 5
    assert "caminho" in LOCKED_NOTICE
    assert not any(w in LOCKED_NOTICE.lower() for w in ("miss", "desbrav", "passagem"))


@pytest.mark.parametrize("key", OTHERS)
def test_every_refuge_offers_what_ocaso_offers(key, monkeypatch):
    monkeypatch.setattr(contracts, "is_enabled", lambda: True)
    hub = REGION_HUBS[key]
    adventure = _buttons(render_adventure(key))
    assert adventure[f"{hub.emoji} {hub.hub}"] == "refuge:local"
    assert "refuge:brazier" not in adventure.values()
    local = refuge_ui.render_refuge_local(key)
    assert hub.hub in local.text and len(local.text) <= 1024
    callbacks = set(_buttons(local).values())
    assert "adv:hub" in callbacks and "character:professions" not in callbacks
    # Decisão do autor 2026-12-25: o Braseiro fica no refúgio.
    assert _buttons(local)[f"🔥 {BRAZIER_DETAILS[hub.brazier_id][1]}"] == "refuge:brazier"
    assert all(len(row) == 1 for row in local.keyboard.inline_keyboard)
    found = set()
    for callback in callbacks:
        if callback in {"adv:hub", "menu:back", "refuge:brazier"}:
            continue
        screen = refuge_ui.render_region_npc(key, NpcRole(callback.removeprefix("refuge:")))
        assert len(screen.text) <= 1024, (key, callback, len(screen.text))
        found |= set(_buttons(screen).values())
    # Armas, armaduras e escudos ficam no submenu de Proficiências (autor, 2027-01-01).
    assert "refuge:proficiency" in found
    found |= set(_buttons(refuge_ui.render_proficiency(region_key=key)).values())
    trainer = {"wpt:root", "apt:root", "wpt:shield", "character:path"}
    assert {"shop:root", "ctr:root"} | trainer <= found
    brazier = refuge_ui.render_refuge_brazier(
        "Ornn", Decimal(1), Decimal(9), emoji="🏹", region_key=key
    )
    assert brazier.image_key == hub.brazier_id
    assert BRAZIER_DETAILS[hub.brazier_id][1] in brazier.text
    assert "refuge:local" in _buttons(brazier).values()


@pytest.mark.parametrize("key", OTHERS)
def test_shared_screens_speak_with_the_local_npc(key):
    merchant = REFUGES[key].npc(NpcRole.MERCHANT)
    shop = localize(npc_shop_ui.render_shop_root(_shop(key)), key)
    assert merchant.first_name in shop.text and "Sila" not in shop.text
    assert shop.image_key == npc_key(merchant.portrait)
    texts = [
        *thorin_ui.INTRO_TEXTS, *thorin_ui.CHOOSE_TEXTS, *thorin_ui.SECONDARY_CHOICE_TEXTS,
        *thorin_ui.SUMMARY_TEXTS,
        *(t for rows in thorin_ui.PRIMARY_STORY.values() for t in rows),
        *(t for rows in thorin_ui.SECONDARY_STORY.values() for t in rows),
        ARMOR_TRAINER_NARRATION, *(rows[0] for rows in ARMOR_SCENES.values()),
        *(rows[0] for rows in FAMILY_SCENES.values()),
    ]
    for text in texts:
        out = localize_text(thorin_ui._line(text), key)
        assert not any(name in out for name in ("Darian", "Sila"))
        assert not any(bad in out for bad in ("de O artesão", "a O artesão", ", O artesão"))
    assert localize_text("<i>Darian. Ele</i>", "tdo") == "<i>Darian. Ele</i>"


@pytest.mark.parametrize("key", tuple(REGION_HUBS))
def test_shop_sells_only_the_items_of_its_region(key):
    assert key in SHOP_REGIONS
    entry = shop_equipment(key)[0]
    assert shop_equipment_payload(entry, key, DAY)
    names = _buttons(npc_shop_ui.render_shop_consumables(_shop(key)))
    assert all(f"shop:bc:{e.consumable_id}" in names.values() for e in shop_consumables(key)[:8])
    detail = npc_shop_ui.render_shop_equipment_detail(_shop(key), 0)
    assert entry.display_name in detail.text


def test_desbravar_places_have_pvpve_and_their_own_words():
    labels = {
        _location_label(local_id): region_key_of(hub)
        for hub, delegates in HUB_DESBRAVAR_DELEGATES.items()
        for local_id, _ in delegates
    }
    assert len(_DESBRAVAR_LOCAL_IDS) == 24
    others = {label for label, key in labels.items() if key != "tdo"}
    assert others == set(REGIONAL_SEARCH_TEXTS) == set(REGIONAL_PLACE_EMOJI)
    assert all(is_region_place(label) for label in (*labels, *HUB_LABELS))
    assert not is_region_place("Lugar Nenhum")
    for label in others:
        for kind in ("victory", "codex", "fled", "defeat", "rival_victory", "rival_defeat"):
            for text in regional_result_texts(label, kind):
                shown = text.format(creature="X", place=label, brazier="do Y", rival="Z")
                assert "Ocaso" not in shown and "{" not in shown
        view = RoadView(
            "pvpve_victory", None, label, rival_name="Rival", activity_id=uuid4()
        )
        assert "Ocaso" not in render_rival_victory(view).text + render_rival_defeat(view).text


def test_story_mission_stays_with_the_act_leader_and_diary_is_in_every_refuge():
    """Só as Regiões com ato de história mostram a missão no líder."""

    for key in REGION_HUBS:
        leader = refuge_ui.render_region_npc(key, NpcRole.LEADER, mission="Missão")
        assert ("story:talk" in _buttons(leader).values()) is (
            key in ("tdo", "vde", "nareth", "varzeas", "altos", "confins")
        )
        assert "character:path" in _buttons(leader).values()
        plain = refuge_ui.render_region_npc(key, NpcRole.REGISTRAR)
        assert "story:diary" not in _buttons(plain).values()
        assert "story:diary" not in _buttons(render_adventure(key)).values()
