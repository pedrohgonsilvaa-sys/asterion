import re
from pathlib import Path

from asterion.application.road import BRAZIER_DETAILS
from asterion.bot.asset_catalog import build_asset_images
from asterion.bot.media import resolve_asset_file


def _touch(root: Path, rel: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"x")


def test_catalog_maps_creation_and_brazier_and_draws_a_variant(tmp_path):
    for n in (1, 2, 3):
        _touch(tmp_path, f"creation/cc.raca.v0{n}.png")
        _touch(tmp_path, f"bonfire/terras do ocaso/braseiro_estrada.v0{n}.png")
    images = build_asset_images(tuple(BRAZIER_DETAILS), tmp_path)
    assert images["race"] == "file:creation/cc.raca.v*.png"
    assert images["brazier_estrada"] == images["tdo.brazier.estrada"]
    assert "gender" not in images
    drawn = {resolve_asset_file(images["race"], tmp_path).name for _ in range(80)}
    assert drawn == {"cc.raca.v01.png", "cc.raca.v02.png", "cc.raca.v03.png"}


def test_wildcard_cannot_escape_assets_root(tmp_path):
    root = tmp_path / "assets"
    _touch(tmp_path, "secret.v01.png")
    root.mkdir()
    assert resolve_asset_file("file:../secret.v*.png", root) is None
    assert resolve_asset_file("file:*/x.v*.png", root) is None


def test_every_real_brazier_has_art_when_assets_exist():
    import pytest

    from asterion.bot.media import assets_root

    if not (assets_root() / "bonfire").is_dir():
        pytest.skip("assets/ not present")
    images = build_asset_images(tuple(BRAZIER_DETAILS))
    assert sorted(set(BRAZIER_DETAILS) - set(images)) == []
    assert {"name", "gender", "race", "class", "confirm"} <= set(images)


def test_mission_and_location_keys(tmp_path):
    from dataclasses import replace

    from asterion.application.road import ROAD
    from asterion.bot.asset_catalog import location_key, with_mission_art
    from asterion.bot.creation_ui import Screen

    _touch(tmp_path, "missions/altos cinereos/p26_ordens_de_emergencia.v01.png")
    _touch(tmp_path, "missions/altos cinereos/p26_ordens_de_emergencia.v02.png")
    _touch(tmp_path, "maps/terras do ocaso/estrada.v01.png")
    images = build_asset_images((), tmp_path)
    assert images["p26"].startswith("file:missions/altos cinereos/p26_")
    assert images["p26_detail"] == images["p26"]
    assert location_key(ROAD) in images
    screen = Screen("t", "missions", None)
    assert with_mission_art(screen, "P26").image_key == "p26"
    other = replace(screen, image_key="map")
    assert with_mission_art(other, "P26").image_key == "map"


def test_real_assets_cover_quests_and_locations():
    import pytest

    from asterion.bot.asset_catalog import _MAP_LOCATIONS, location_key
    from asterion.bot.media import assets_root

    if not (assets_root() / "missions").is_dir():
        pytest.skip("assets/ not present")
    images = build_asset_images(tuple(BRAZIER_DETAILS))
    for quest in [f"p{n}" for n in range(1, 37)] + [f"s{n}" for n in range(1, 37)]:
        assert quest in images, quest
    assert [loc for loc in _MAP_LOCATIONS if location_key(loc) not in images] == []
    for ref in images.values():
        assert resolve_asset_file(ref) is not None, ref


def test_npc_dungeon_region_and_character_keys():
    import pytest

    from asterion.bot.asset_catalog import npc_key, npc_key_from_text
    from asterion.bot.media import assets_root

    assert npc_key_from_text("✒️ Oren, o Cronista das Cinzas\nRefúgio") == "npc.oren_cal"
    assert npc_key_from_text("✒️ Oren, o Cronista das Cinzas · Refúgio\nx") == "npc.oren_cal"
    assert npc_key_from_text("📜 Missões") is None
    if not (assets_root() / "npcs").is_dir():
        pytest.skip("assets/ not present")
    images = build_asset_images(tuple(BRAZIER_DETAILS))
    # Esperado = um NPC por arquivo presente em assets/npcs (qualquer região).
    # Assim o teste passa tanto no checkout limpo (origin/main) quanto com
    # arquivos locais não rastreados no Git.
    expected_npcs = {
        npc_key(file.stem.replace("_", " "))
        for file in (assets_root() / "npcs").glob("*/*")
        if file.suffix.lower() in {".jpg", ".jpeg", ".png"}
    }
    npcs = [k for k in images if k.startswith("npc.")]
    assert len(npcs) == len(expected_npcs)
    assert set(npcs) == expected_npcs
    assert len([k for k in images if k.startswith("region.")]) == 6
    assert len([k for k in images if k.startswith("dungeon.")]) == 12
    assert len([k for k in images if k.startswith("char.")]) == 70
    assert "char.velado.feminino.errante" in images
    for ref in images.values():
        assert resolve_asset_file(ref) is not None, ref


async def test_character_screens_use_the_players_own_art(tmp_path):
    from asterion.bot import creation_handlers

    _touch(tmp_path, "characters/default races/rem-m.png")
    _touch(tmp_path, "characters/default classes/rem-m-sentinela.png")
    images = build_asset_images(tuple(BRAZIER_DETAILS), tmp_path)

    async def lookup(telegram_id):
        players = {
            1: ("remanescente", "masculino", "sentinela"),
            2: ("remanescente", "masculino", "vigia"),
        }
        return players.get(telegram_id)

    creation_handlers.set_character_art_lookup(lookup)
    try:
        pick = creation_handlers._player_character_image
        assert await pick(images, 1) == "file:characters/default classes/rem-m-sentinela.png"
        assert await pick(images, 2) == "file:characters/default races/rem-m.png"
        assert await pick(images, 3) is None
    finally:
        creation_handlers.set_character_art_lookup(None)


# Telas já ligadas cuja arte o autor ainda vai gerar (docs/PROMPTS_ARTES_MIDJOURNEY.md).
_PENDING_MENU_ART = {
    f"menu.{name}"
    for name in (
        "oficios aventura batalha_guildas juramento grupo pvp cronica armazem "
        "eventos_mundiais contratos.R1 contratos.R2 contratos.R3 contratos.R4 contratos.R5 "
        "contratos.R6"
    ).split()
}


def test_optional_art_is_linked_when_the_file_exists(tmp_path, monkeypatch):
    from asterion.bot.asset_catalog import build_asset_images, story_art_key

    monkeypatch.setenv("ASTERION_ASSETS_DIR", str(tmp_path))
    assert story_art_key(1, "2.3A") is None
    for name in ("missions/terras do ocaso/a1_t2_3a.v01.jpg", "menu/menu_pvp.v01.jpg",
                 "missions/terras do ocaso/a1_t1_4a.v01.jpg",
                 "missions/varzeas carmesins/a4_t1_3a.v01.jpg"):
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_bytes(b"x")

    images = build_asset_images((), tmp_path)

    assert story_art_key(1, "2.3A") == "story:1:2.3A"
    assert images["story:1:2.3A"] == "file:missions/terras do ocaso/a1_t2_3a.v*.jpg"
    assert images["menu.pvp"] == "file:menu/menu_pvp.v*.jpg"
    # Tela que já tem arte compartilhada pelo grupo também aceita a própria.
    assert images["story:4:1.3A"] == "file:missions/varzeas carmesins/a4_t1_3a.v*.jpg"


def test_main_menu_button_art_links_each_screen_key():
    """Arte dos botões em assets/menu liga cada chave de tela ao seu arquivo otimizado."""
    from asterion.bot.asset_catalog import _MENU_ART, build_asset_images

    images = build_asset_images(())
    for key, stem in _MENU_ART.items():
        ref = images.get(key)
        if ref is None and key in _PENDING_MENU_ART:
            continue
        assert ref, key
        assert ref.startswith("file:menu/") and stem in ref, (key, ref)


def test_every_encounter_scene_has_its_own_art():
    import pytest
    from PIL import Image

    from asterion.bot.asset_catalog import encounter_key
    from asterion.bot.media import assets_root

    folder = assets_root() / "encontros"
    if not folder.is_dir():
        pytest.skip("assets/ not present")
    docs = Path(__file__).parents[1] / "docs/specs/encontros"
    first = (docs / "PROMPTS_MIDJOURNEY_V9.md").read_text(encoding="utf-8")
    second = (docs / "PROMPTS_MIDJOURNEY_V9_PARTE2.md").read_text(encoding="utf-8")
    scenes = re.findall(r"Arquivo: `(\w+)\.v01\.jpg`", first)
    scenes += re.findall(r"Salvar como: `(\w+)\.v01`", second)
    assert len(set(scenes)) == 120
    # Arte ainda não gerada: a cena mostra a imagem do lugar.
    scenes.remove("vde_memoria_2")
    images = build_asset_images(())
    used = set()
    for scene in scenes:
        region, kind, number = scene.split("_")
        ref = images[encounter_key(f"{region}.{kind}.{number}")]
        assert ref == f"file:encontros/{scene}.v*.jpg"
        used |= set(folder.glob(f"{scene}.v[0-9][0-9].jpg"))
    assert used == set(folder.iterdir())
    for path in used:
        with Image.open(path) as art:
            art.load()
            assert (art.size, art.mode) == ((1232, 928), "RGB"), path.name
