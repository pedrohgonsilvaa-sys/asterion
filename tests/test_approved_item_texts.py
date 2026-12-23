"""Textos aprovados pelo autor: Equipamentos, Runas, Materiais e Consumíveis (sem banco)."""

import re

from asterion.application.inventory import MATERIAL_LABELS, InventoryEntry
from asterion.bot.inventory_ui import render_material_detail, render_rune_detail
from asterion.bot.recipe_texts import RECIPE_TEXTS
from asterion.domain.approved_texts import CONSUMABLE_TEXTS, MATERIAL_TEXTS, RUNE_TEXTS
from asterion.domain.equipment_texts import EQUIPMENT_DESCRIPTIONS, equipment_description
from asterion.domain.item_descriptions import (
    CONSUMABLE_DESCRIPTIONS,
    RUNE_DESCRIPTION,
    RUNE_ORIGIN,
    material_description,
    rune_description,
)
from asterion.domain.item_names import (
    consumable_emoji,
    display_name,
    material_emoji,
    rune_emoji,
    rune_names_by_family,
    rune_title,
)
from asterion.domain.professions import MATERIAL_NAMES

GUARDAS = ("Guarda do Caminhante", "Guarda do Nó Antigo", "Guarda das Duas Versões")
_FORBIDDEN = re.compile(r"\b(escudo|disco)\b", re.IGNORECASE)


def test_equipment_description_ignores_the_enhancement_suffix():
    base = equipment_description("Arma do Caminhante")
    assert base and base.startswith("Aço reto e sem ornamento")
    assert equipment_description("Arma do Caminhante +3") == base
    assert equipment_description("Adaga") is None
    assert equipment_description(None) is None


def test_every_item_has_a_non_empty_description():
    assert len(EQUIPMENT_DESCRIPTIONS) >= 200
    assert all(text.strip() for text in EQUIPMENT_DESCRIPTIONS.values())
    # Armas sem Receita (arquivo de textos faltantes) também têm descrição.
    for name in ("Guarda da Câmara Invertida", "Arco do Retorno", "Escudo da Última Vigília"):
        assert equipment_description(name)


def test_guardas_do_not_mention_escudo_or_disco():
    for name in GUARDAS:
        assert not _FORBIDDEN.search(EQUIPMENT_DESCRIPTIONS[name]), name
        assert not _FORBIDDEN.search(RECIPE_TEXTS[name][0]), name
    # Os Tipos das Receitas não foram alterados.
    assert RECIPE_TEXTS["Guarda do Caminhante"][1] == "Adaga"
    assert RECIPE_TEXTS["Guarda do Nó Antigo"][1] == "Espada"


def test_rune_texts_cover_grades_one_to_four_with_the_approved_adjustments():
    names = {
        name for grade in (1, 2, 3, 4) for _, name in rune_names_by_family(grade).values()
    }
    assert names <= set(RUNE_TEXTS)
    assert "nem abrigo" in RUNE_TEXTS["Vento Aberto"][1]
    assert "nem sombra" not in RUNE_TEXTS["Vento Aberto"][1]
    assert "as linhas de Nareth deixam de concordar" in RUNE_TEXTS["Prumo Firme"][1]
    assert "chão de Nareth treme" not in RUNE_TEXTS["Prumo Firme"][1]
    assert RUNE_TEXTS["Sangria"][1].startswith("O corte de emergência")
    assert "as Várzeas conhecem bem" not in RUNE_TEXTS["Sangria"][1]


def test_rune_description_and_emoji_fall_back_for_unknown_runes():
    assert rune_description("Olho da Fresta") == (
        f"{RUNE_TEXTS['Olho da Fresta'][1]} {RUNE_ORIGIN}"
    )
    assert rune_emoji("Olho da Fresta") == "👁️"
    assert rune_emoji("Runa da Fresta") == "👁️"  # nome antigo gravado
    assert rune_description("Runa Cinérea") == RUNE_DESCRIPTION
    assert rune_emoji("Runa Cinérea") == "🔷"


def test_grades_five_and_six_use_the_approved_display_names():
    assert rune_title("Contrapeso", 5) == "Contrapeso Mudo"
    assert rune_title("Escora", 5) == "Escora Firme"
    assert rune_title("Resguardo", 6) == "Resguardo Conferido"
    assert rune_title("Retorno", 6) == "Volta Conferida"
    # Famílias de nome repetido entre Graus seguem o Grau pedido.
    assert rune_title("Abrigo", 5) == "Nicho do Peso"
    assert rune_title("Abrigo", 3) == "Tenda Antiga"
    assert rune_title("Desvio", 6) == "Rota Ausente"
    assert rune_title("Desvio", 3) == "Miragem"


def test_old_rune_names_only_map_to_grade_three_and_never_swap_grades_five_and_six():
    # Os nomes antigos eram só do Grau III; as runas dos Graus V e VI nasceram com nome novo.
    assert display_name("Runa do Marco") == "Marco Zero"
    assert display_name("Runa do Abrigo") == "Tenda Antiga"
    assert display_name("Runa do Desvio") == "Miragem"
    # Os nomes atuais dos Graus V e VI passam intactos por display_name().
    for grade in (5, 6):
        for _, name in rune_names_by_family(grade).values():
            assert display_name(name) == name, name
    assert display_name("Nicho do Peso") == "Nicho do Peso"
    assert display_name("Rota Ausente") == "Rota Ausente"
    assert display_name("Marco Duplo") == "Marco Duplo"
    # Nenhum nome antigo gravado coincide com um nome atual de runa dos Graus V e VI.
    from asterion.domain.item_names import _OLD_RUNE_NAMES

    current_56 = {
        name for grade in (5, 6) for _, name in rune_names_by_family(grade).values()
    }
    assert not (set(_OLD_RUNE_NAMES) & current_56)
    assert not (set(_OLD_RUNE_NAMES.values()) & current_56)


def test_rune_detail_uses_the_own_emoji_and_description():
    entry = InventoryEntry(kind="rune", key="k", title="Sangria", rarity="Rara", grade=4)
    screen = render_rune_detail(entry)
    # v1.4: o emoji da Runa é o da raridade (Rara = 🔵), com o valor da raridade em ATQ... CRIT.
    assert screen.text.startswith("🔵 <b>Sangria</b>\n\n<i>O corte de emergência")
    assert "💥 <b>Crítico</b> · <code>+0,50%</code>" in screen.text
    assert "0,35%" not in screen.text and "Só cabe" not in screen.text


def test_material_texts_match_the_catalog_names_and_resolve_descriptions():
    assert len(MATERIAL_TEXTS) == 60
    for key, (name, emoji, description) in MATERIAL_TEXTS.items():
        assert MATERIAL_NAMES[key] == name, key
        assert MATERIAL_LABELS.get(key, name) == name, key
        assert material_description(key) == description
        assert material_emoji(name) == emoji


def test_flagelo_materials_and_cores_carry_their_origin():
    cinza = material_description("material.flagelo.fragmento_cinza_condensada")
    assert cinza and "Varkhenn" in cinza
    colosso = material_description("material.special.altos.core.colosso_cinereo")
    assert colosso and "Um por personagem." in colosso


def test_regente_fraturado_core_has_the_approved_name_and_emoji():
    key = "material.special.confins.core.regente_fraturado"
    assert MATERIAL_NAMES[key] == "Registro Sobreposto"
    assert MATERIAL_LABELS[key] == "Registro Sobreposto"
    assert material_emoji("Registro Sobreposto") == "📑"
    entry = InventoryEntry(
        kind="material", key=key, title="Registro Sobreposto", quantity=1,
        payload={"warehouse_source_id": "0f0f0f0f-0000-0000-0000-000000000003"},
    )  # fmt: skip
    text = render_material_detail(entry).text
    assert text.startswith("📑 <b>Registro Sobreposto</b>\n\n<i>Uma massa fina de folhas")
    assert "Câmara da Regência" in text


def test_consumable_texts_and_antidote_removes_all_stacks():
    assert set(CONSUMABLE_DESCRIPTIONS) == set(CONSUMABLE_TEXTS)
    assert "com todos os seus Acúmulos" in CONSUMABLE_DESCRIPTIONS["antidote"]
    assert consumable_emoji("Poção de Cura") == "❤️‍🩹"
    assert consumable_emoji("Antídoto Cinzento") == "🍵"
    assert CONSUMABLE_TEXTS["healing"][0] == "❤️‍🩹"
