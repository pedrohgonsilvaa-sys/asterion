"""Molduras e aparências com arte (v1.72): os arquivos existem e são desenhados."""

from pathlib import Path

from PIL import Image

from asterion.application.cosmetic_catalog import COSMETICS_BY_ID
from asterion.bot.asset_catalog import build_asset_images
from asterion.bot.frame_art import FRAME_ART, framed_portrait
from asterion.domain.creation import CLASSES, GENDERS, RACES
from asterion.domain.visuals import VISUALS, visual_art_key

ROOT = Path(__file__).resolve().parents[1] / "assets"


def test_every_frame_points_to_a_real_frame_cosmetic_and_file():
    for cosmetic_id, rel in FRAME_ART.items():
        assert cosmetic_id in COSMETICS_BY_ID, cosmetic_id
        assert (ROOT / rel).is_file(), rel


def test_frame_is_drawn_over_the_portrait(tmp_path):
    base_path = tmp_path / "retrato.jpg"
    Image.new("RGB", (64, 64), (200, 10, 10)).save(base_path, "JPEG")
    drawn = framed_portrait(base_path, "cosmetic.frame.altos.contrapeso_partido", ROOT)
    assert drawn is not None and drawn.is_file()
    assert drawn.parent == ROOT / ".framed" / "cosmetic_frame_altos_contrapeso_partido"
    picture = Image.open(drawn).convert("RGB")
    assert picture.size == (64, 64)
    # Canto da moldura é metal escuro, não o vermelho do retrato.
    assert sum(picture.getpixel((2, 2))) < 300


def test_unknown_frame_draws_nothing(tmp_path):
    base_path = tmp_path / "retrato.jpg"
    Image.new("RGB", (8, 8)).save(base_path, "JPEG")
    assert framed_portrait(base_path, "cosmetic.frame.nao.existe", ROOT) is None


def test_every_appearance_has_art_for_every_character():
    images = build_asset_images((), ROOT)
    for visual in VISUALS:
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
