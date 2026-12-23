"""Textos das Masmorras (TEXTOS_MASMORRAS_v2): cobertura das 12 famílias, Solo x Grupo."""

import re
from types import SimpleNamespace

import pytest

from asterion.application.dungeons import DUNGEON_FAMILIES
from asterion.bot.dungeon_texts import (
    TEXT_KEYS,
    combat_opening,
    defeat_brazier_text,
    enemy_emoji,
    family_text,
    family_texts,
)
from asterion.bot.dungeon_texts_data import CREATURE_EMOJI, FAMILY_TEXTS

FAMILIES = tuple(DUNGEON_FAMILIES)


def _plain(html: str) -> str:
    return re.sub(r"<[^>]+>", "", html)


def test_all_twelve_families_have_texts():
    assert len(FAMILIES) == 12
    assert set(FAMILY_TEXTS) == set(FAMILIES)
    assert set(CREATURE_EMOJI) == set(FAMILIES)


@pytest.mark.parametrize("family_id", FAMILIES)
def test_every_key_and_variant_has_text(family_id):
    for key in TEXT_KEYS:
        for solo in (True, False):
            text = family_text(family_id, key, solo=solo)
            assert text.startswith("<i>") and text.endswith("</i>"), (family_id, key, solo)
    for solo in (True, False):
        variants = {defeat_brazier_text(family_id, n, solo=solo) for n in (1, 2, 3)}
        assert len(variants) == 3 and all(variants)
        for ordinal in range(1, 6):
            openings = {
                combat_opening(family_id, ordinal, solo=solo),
            }
            assert all(openings)
            mode = "solo" if solo else "group"
            # v1.23: o chefe (encontro 5) tem 4 variantes de cerca de 5 linhas.
            expected = 4 if ordinal == 5 else 3
            assert len(FAMILY_TEXTS[family_id]["openings"][ordinal][mode]) == expected


@pytest.mark.parametrize("family_id", FAMILIES)
def test_solo_never_says_group_and_group_differs(family_id):
    data = FAMILY_TEXTS[family_id]
    solo_texts = []
    group_texts = []
    for key in TEXT_KEYS:
        solo_texts.append(data[key]["solo"])
        group_texts.append(data[key]["group"])
    solo_texts += list(data["defeat_brazier"]["solo"])
    group_texts += list(data["defeat_brazier"]["group"])
    for opening in data["openings"].values():
        solo_texts += list(opening["solo"])
        group_texts += list(opening["group"])
    for text in solo_texts:
        assert "grupo" not in _plain(text).lower(), (family_id, text)
    assert len(solo_texts) == len(group_texts)
    differing = sum(1 for a, b in zip(solo_texts, group_texts, strict=True) if a != b)
    assert differing >= len(solo_texts) - 2
    assert "grupo" in " ".join(group_texts).lower()


def test_variants_rotate_by_position_not_by_chance():
    family_id = FAMILIES[0]
    first = defeat_brazier_text(family_id, 1, solo=True)
    assert defeat_brazier_text(family_id, 4, solo=True) == first
    assert defeat_brazier_text(family_id, 2, solo=True) != first
    # Mesmo combate, mesma abertura (combate e "Escolha o Alvo" derivam da mesma função).
    assert combat_opening(family_id, 3, solo=True) == combat_opening(family_id, 3, solo=True)


def test_html_is_escaped():
    for data in FAMILY_TEXTS.values():
        for key in TEXT_KEYS:
            for text in data[key].values():
                inner = text.removeprefix("<i>").removesuffix("</i>")
                assert "<" not in inner and ">" not in inner


def test_enemy_emoji_prefers_game_then_document():
    def fighter(name, takes_turn=True):
        return SimpleNamespace(name=name, takes_turn=takes_turn)

    cripta = "dungeon.tdo.cripta_ocaso"
    assert enemy_emoji(fighter("Peso sem Fim"), "dungeon.altos.pedreira_contrapeso") == "⚓"
    assert enemy_emoji(fighter("Fragmento de Guarda"), "dungeon.tdo.galerias_vigia") == "🧩"
    contradicoes = "dungeon.confins.camara_contradicoes"
    assert enemy_emoji(fighter("Placa de Afirmação A"), contradicoes) == "🪧"
    assert enemy_emoji(fighter("Desconhecido"), cripta) == "🐺"
    assert enemy_emoji(fighter("Desconhecido", takes_turn=False), cripta) == "🐾"


@pytest.mark.parametrize("family_id", FAMILIES)
def test_boss_openings_have_four_variants_and_real_depth(family_id):
    """v1.23: o chefe tem 4 variantes de cerca de 5 linhas do Telegram (100 a 190 caracteres)."""
    for mode in ("solo", "group"):
        variants = FAMILY_TEXTS[family_id]["openings"][5][mode]
        assert len(set(variants)) == 4
        assert all(100 <= len(_plain(text)) <= 190 for text in variants), (family_id, mode)


def test_opening_variant_changes_between_runs_but_not_inside_one():
    family_id = FAMILIES[0]
    seen = {combat_opening(family_id, 5, solo=True, salt=salt) for salt in range(4)}
    assert len(seen) == 4
    assert combat_opening(family_id, 5, solo=True, salt=7) == combat_opening(
        family_id, 5, solo=True, salt=7
    )


@pytest.mark.parametrize("family_id", FAMILIES)
def test_v125_out_of_combat_texts_have_three_distinct_variants(family_id):
    for key in TEXT_KEYS:
        for solo in (True, False):
            options = family_texts(family_id, key, solo=solo)
            assert len(options) == 3 and len(set(options)) == 3, (family_id, key, solo)
            for text in options:
                assert text.startswith("<i>") and text.endswith("</i>")
                inner = text.removeprefix("<i>").removesuffix("</i>")
                assert "<" not in inner and ">" not in inner and "{" not in inner
                if solo:
                    assert "grupo" not in _plain(text).lower(), (family_id, key, text)
            if key == "defeat_final":
                assert all("perd" in text for text in options)
            if key == "abandon" and not solo:
                assert all("demais" in text for text in options)


def test_v125_variant_follows_run_salt_and_stays_fixed_in_a_run():
    family_id = FAMILIES[0]
    picks = [family_text(family_id, "entry", solo=True, salt=salt) for salt in range(3)]
    assert len(set(picks)) == 3
    assert family_text(family_id, "entry", solo=True, salt=7) == family_text(
        family_id, "entry", solo=True, salt=7
    )
    # Sem salt (sem incursão), mostra o texto original.
    assert family_text(family_id, "entry", solo=True) == FAMILY_TEXTS[family_id]["entry"]["solo"]
