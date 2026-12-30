"""Molduras e aparências com arte (v1.72): os arquivos existem e são desenhados."""

from pathlib import Path

from PIL import Image

from asterion.application.cosmetic_catalog import COSMETICS_BY_ID
from asterion.bot.asset_catalog import PENDING_VISUALS, build_asset_images
from asterion.bot.frame_art import FRAME_ART, PENDING_ART, framed_portrait
from asterion.domain.creation import CLASSES, GENDERS, RACES
from asterion.domain.visuals import VISUALS, visual_art_key

ROOT = Path(__file__).resolve().parents[1] / "assets"


def test_every_frame_points_to_a_real_frame_cosmetic_and_file():
    for cosmetic_id, rel in FRAME_ART.items():
        assert cosmetic_id in COSMETICS_BY_ID, cosmetic_id
        assert cosmetic_id in PENDING_ART or (ROOT / rel).is_file(), rel


def test_frame_is_drawn_over_the_portrait(tmp_path):
    base_path = tmp_path / "retrato.jpg"
    Image.new("RGB", (64, 64), (200, 10, 10)).save(base_path, "JPEG")
    cache = tmp_path / "cache"
    drawn = framed_portrait(base_path, "cosmetic.frame.altos.contrapeso_partido", ROOT, cache)
    assert drawn is not None and drawn.is_file()
    assert drawn.parent == cache / "cosmetic_frame_altos_contrapeso_partido"
    picture = Image.open(drawn).convert("RGB")
    assert picture.size == (64, 64)
    # Canto da moldura é metal escuro, não o vermelho do retrato.
    assert sum(picture.getpixel((2, 2))) < 300


def test_frame_cache_is_outside_the_read_only_assets_folder(tmp_path, monkeypatch):
    """Em produção ``assets/`` é somente leitura: o cache não pode morar lá."""
    from asterion.bot.frame_art import framed_cache_dir

    monkeypatch.setenv("ASTERION_FRAMED_DIR", str(tmp_path / "framed"))
    assert framed_cache_dir() == (tmp_path / "framed").resolve()
    base_path = tmp_path / "retrato.jpg"
    Image.new("RGB", (16, 16), (10, 10, 200)).save(base_path, "JPEG")
    drawn = framed_portrait(base_path, "cosmetic.frame.patrono.luz_do_refugio", ROOT)
    assert drawn is not None
    assert (tmp_path / "framed").resolve() in drawn.parents
    assert ROOT not in drawn.parents


def test_unknown_frame_draws_nothing(tmp_path):
    base_path = tmp_path / "retrato.jpg"
    Image.new("RGB", (8, 8)).save(base_path, "JPEG")
    assert framed_portrait(base_path, "cosmetic.frame.nao.existe", ROOT) is None


def test_every_appearance_has_art_for_every_character():
    images = build_asset_images((), ROOT)
    for visual in VISUALS:
        if visual.visual_id in PENDING_VISUALS:
            continue
        for race in RACES:
            for gender in GENDERS:
                for klass in CLASSES:
                    key = visual_art_key(visual.visual_id, race, gender, klass)
                    assert key in images, key


def test_ruptura_creatures_have_art_in_the_confins_folder():
    from asterion.domain.veu_bestiary import VEU_CREATURES

    images = build_asset_images((), ROOT)
    for creature in VEU_CREATURES:
        assert f"creature:{creature.creature_id}" in images, creature.creature_id


def test_marcos_do_veu_frame_is_a_real_catalog_frame():
    assert "cosmetic.frame.confins.marcos_do_veu" in FRAME_ART
    assert (ROOT / FRAME_ART["cosmetic.frame.confins.marcos_do_veu"]).is_file()


async def test_frame_preview_draws_the_chosen_frame_not_the_equipped_one(tmp_path, monkeypatch):
    """Tela de molduras: o retrato sai com a moldura da tela, mesmo sem ela equipada."""
    from asterion.bot import creation_handlers

    monkeypatch.setenv("ASTERION_FRAMED_DIR", str(tmp_path / "framed"))
    monkeypatch.setenv("ASTERION_ASSETS_DIR", str(ROOT))
    images = {
        "char.remanescente.masculino.errante": "file:characters/default classes/rem-m-errante.jpg"
    }

    async def identity(telegram_id):
        return ("remanescente", "masculino", "errante")

    async def choices(telegram_id):
        return {}

    creation_handlers.set_character_art_lookup(identity)
    creation_handlers.set_cosmetic_choice_lookup(choices)
    try:
        pick = creation_handlers._player_character_image
        assert await pick(images, 1) == images[next(iter(images))]
        drawn = await pick(images, 1, "cosmetic.frame.patrono.luz_do_refugio")
        assert isinstance(drawn, Path) and drawn.is_file()
        assert (tmp_path / "framed").resolve() in drawn.parents
    finally:
        creation_handlers.set_character_art_lookup(None)
        creation_handlers.set_cosmetic_choice_lookup(None)


async def test_group_history_photo_carries_the_owners_frame(tmp_path, monkeypatch):
    """História enviada ao grupo: o retrato do dono sai com a moldura equipada."""
    from aiogram.types import Chat

    from asterion.bot import creation_handlers
    from asterion.bot.creation_ui import Screen

    monkeypatch.setenv("ASTERION_FRAMED_DIR", str(tmp_path / "framed"))
    monkeypatch.setenv("ASTERION_ASSETS_DIR", str(ROOT))
    key = "char.remanescente.masculino.errante"
    images = {key: "file:characters/default classes/rem-m-errante.jpg"}

    async def identity(telegram_id):
        return ("remanescente", "masculino", "errante")

    async def choices(telegram_id):
        return {"frame": "cosmetic.frame.patrono.luz_do_refugio"}

    creation_handlers.set_character_art_lookup(identity)
    creation_handlers.set_cosmetic_choice_lookup(choices)
    try:
        group = Chat(id=-100123, type="supergroup")
        screen = Screen("História", "character", None, portrait_owner=7)
        media, _, path = await creation_handlers._screen_media(screen, images, group)
        assert path is not None and (tmp_path / "framed").resolve() in path.parents
    finally:
        creation_handlers.set_character_art_lookup(None)
        creation_handlers.set_cosmetic_choice_lookup(None)
