"""Gera ``docs/CATALOGO_DE_ITENS.html``: todos os itens do jogo, lidos do próprio código.

Uso: ``python scripts/lista_itens.py``. Nada é digitado à mão; rode de novo após mudar itens.
"""

from __future__ import annotations

import sys
from collections import defaultdict
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from asterion.application.knowledge_catalog import MATERIAL_LABELS  # noqa: E402
from asterion.bot.inventory_ui import material_region  # noqa: E402
from asterion.domain import flagelos as fl  # noqa: E402
from asterion.domain import professions as pf  # noqa: E402
from asterion.domain.approved_texts import CONSUMABLE_TEXTS, MATERIAL_TEXTS  # noqa: E402
from asterion.domain.consumables import CONSUMABLE_CATALOG  # noqa: E402
from asterion.domain.equipment_modifications import (  # noqa: E402
    ENCHANTMENT_FAMILIES,
    RUNE_RARITIES,
    enchantment_potency_for,
    rune_family_attribute,
    rune_potency_for,
)
from asterion.domain.flagelo_catalog import TEMPLATES as FLAGELO_TEMPLATES  # noqa: E402
from asterion.domain.item_descriptions import (  # noqa: E402
    consumable_origin,
    enchantment_description,
    equipment_description,
    material_description,
    rune_description,
)
from asterion.domain.item_names import rune_title  # noqa: E402
from asterion.domain.regional_equipment import CONTENT_TEMPLATES, REGIONAL_TEMPLATES  # noqa: E402
from asterion.domain.weapon_metadata import weapon_definition  # noqa: E402

OUTPUT = ROOT / "docs" / "CATALOGO_DE_ITENS.html"
REGIONS = {
    "tdo": "Terras do Ocaso",
    "vde": "Vales dos Enforcados",
    "nareth": "Planícies de Nareth",
    "varzeas": "Várzeas Carmesins",
    "altos": "Altos Cinéreos",
    "confins": "Confins do Véu",
}
KEYS = tuple(REGIONS)
SETS = {
    "veu": ("Conjunto do Véu", "Ruptura do Véu, sempre Épico"),
    "estandarte": ("Conjunto do Estandarte", "Loja da Guilda, sempre Épico"),
    "vigilia": ("Conjunto da Vigília", "Loja da Arena, sempre Épico"),
}
ARMOR = {"veste": "Veste", "leve": "Leve", "media": "Média", "pesada": "Pesada"}
RARITY_ORDER = (
    "Comum", "Incomum", "Raro", "Rara", "Épico", "Épica",
    "Lendário", "Lendária", "Mítico", "Mítica",
)  # fmt: skip
MATERIALS = {**MATERIAL_LABELS, **pf.MATERIAL_NAMES}

warnings: dict[str, list[str]] = defaultdict(list)
names: dict[str, set[str]] = defaultdict(set)


def text(value: str | None, name: str) -> str:
    if not value:
        warnings["Sem descrição"].append(name)
    return (value or "—").replace("**", "")


def material(key: str) -> str:
    if key in MATERIALS:
        return MATERIALS[key]
    name = pf.ingredient_name(key)
    if name == key:
        warnings["Material sem nome"].append(key)
    return name


def cost(recipe) -> str:
    level = 10 * recipe.grade  # custo no nível máximo da Região
    parts = [f"{m.quantity} {material(m.material_id)}" for m in pf.recipe_materials(recipe, level)]
    return " + ".join([*parts, f"{pf.recipe_crown_cost(recipe, level)} Coroas"])


def recipes_cell(recipes) -> str:
    if not recipes:
        return "—"
    ordered = sorted(recipes, key=lambda r: RARITY_ORDER.index(r.rarity) if r.rarity else 0)
    maker = pf.profession_name(ordered[0].profession_id)
    rows = "".join(
        f"<li><b>{escape(r.rarity or 'Receita')}</b> (Ofício Nv. {r.required_level}): "
        f"{escape(cost(r))}</li>"
        for r in ordered
    )
    return f"<details><summary>{escape(maker)}</summary><ul>{rows}</ul></details>"


def table(headers, rows) -> str:
    head = "".join(f"<th>{escape(h)}</th>" for h in headers)
    body = "".join("<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>" for row in rows)
    return f'<div class="scroll"><table><tr>{head}</tr>{body}</table></div>'


def block(title: str, rows: list, headers, note: str = "") -> str:
    note = f"<p>{escape(note)}</p>" if note else ""
    return f"<h3>{escape(title)} <small>({len(rows)})</small></h3>{note}{table(headers, rows)}"


def slot_kind(template) -> tuple[str, str]:
    """Tipo da peça e onde ela é usada (arma: em quantas mãos)."""
    if weapon := weapon_definition(getattr(template, "weapon_type_id", None)):
        if weapon.form_label == "Escudo":
            return "Escudo", "Uma mão (Secundária)"
        two = weapon.persisted_item_slot == "2H"
        return weapon.form_label, "Duas mãos" if two else "Uma mão"
    armor = getattr(template, "armor_class", None)
    return template.slot, f"Armadura {ARMOR.get(armor, armor)}" if armor else "Joia"


def described(name: str, description: str | None, where: str) -> str:
    names[name].add(where)
    return f"<b>{escape(name)}</b><br><small>{escape(text(description, name))}</small>"


by_output = defaultdict(list)
for recipe in pf.RECIPE_DEFINITIONS:
    if recipe.creation_enabled:
        by_output[recipe.output_id].append(recipe)
used: set[str] = set()


def equipment_rows(templates, where: str) -> list:
    rows = []
    for item in templates:
        name = getattr(item, "display_name", None) or item.name
        slot, kind = slot_kind(item)
        recipes = by_output.get(item.template_id, [])
        used.update(r.recipe_id for r in recipes)
        rows.append(
            (
                described(name, equipment_description(name, item.template_id), where),
                escape(slot),
                escape(kind),
                recipes_cell(recipes),
            )
        )
    return rows


def component_rows(kind: str, grade: int, where: str) -> list:
    families = defaultdict(list)
    for recipe in pf.RECIPE_DEFINITIONS:
        if (
            recipe.creation_enabled
            and recipe.output_kind == kind
            and recipe.grade == grade
            and not pf.is_mastery(recipe)
        ):
            families[recipe.output_family].append(recipe)
            if kind == "enchantment" and recipe.name != recipe.output_family:
                warnings["Receita com nome diferente do que ela entrega"].append(
                    f"{recipe.name} entrega {recipe.output_family} ({where})"
                )
    rows = []
    for family, recipes in families.items():
        used.update(r.recipe_id for r in recipes)
        if kind == "rune":
            name, attribute = rune_title(family, grade), rune_family_attribute(family, grade)
            potency, rarities = rune_potency_for, RUNE_RARITIES
            description = rune_description(name)
        else:
            name, attribute = family, ENCHANTMENT_FAMILIES[family]
            potency = enchantment_potency_for
            rarities = tuple(sorted({r.rarity for r in recipes}, key=RARITY_ORDER.index))
            description = enchantment_description(name)
        values = "<br>".join(
            f"{r}: {potency(family, r, grade)}".replace(" p.p.", "%").replace(".", ",")
            for r in rarities
        )
        rows.append(
            (
                described(name, description, where),
                escape("PRE" if attribute == "PER" else attribute),
                values,
                recipes_cell(recipes),
            )
        )
    return rows


def material_rows(where: str, region: str | None) -> list:
    rows = []
    for key in sorted(set(MATERIALS) | set(MATERIAL_TEXTS)):
        found = material_region(key)
        # Núcleos dos Altos e dos Confins: ``material.special.<região>.core.<nome>``.
        special = key.removeprefix("material.special.").split(".")[0]
        place = found[1] if found else REGIONS.get(special)
        if place != region or not key.startswith("material."):
            continue
        name = material(key)
        users = sum(
            any(m.material_id == key for m in pf.recipe_materials(r, 10 * r.grade))
            for r in pf.RECIPE_DEFINITIONS
            if r.creation_enabled
        )
        rows.append(
            (
                described(name, material_description(key), where),
                f"{users} receitas" if users else "nenhuma receita",
                f"<code>{escape(key)}</code>",
            )
        )
    return rows


GEAR = ("Nome e descrição", "Tipo", "Uso", "Receita (abra para ver o custo)")
COMPONENT = ("Nome e descrição", "Atributo", "Valor em combate", "Receita")
MATERIAL = ("Nome e descrição", "Usado em", "Código")
sections: list[tuple[str, str, str]] = []

for index, (key, region) in enumerate(REGIONS.items(), start=1):
    out = []
    regional = [t for t in REGIONAL_TEMPLATES if t.region_key == key]
    out.append(
        block("Equipamentos da Região", equipment_rows(regional, f"Equipamento: {region}"), GEAR)
    )
    flagelo_region = next(r for r in fl.REGIONS if r.region == region)
    flagelo = [t for t in FLAGELO_TEMPLATES if t.region == key]
    rows = []
    for item, row in zip(flagelo, equipment_rows(flagelo, f"Flagelo: {region}"), strict=True):
        rows.append((*row[:3], escape("Raro a " + item.craft_rarities[-1]), row[3]))
    out.append(
        block(
            f"Set do Flagelo {flagelo_region.flagelo.short_name}",
            rows,
            ("Nome e descrição", "Tipo", "Uso", "Raridade", "Receita especial"),
            "1 item por queda, sorteado entre quem participou.",
        )
    )
    special = [
        r
        for r in pf.RECIPE_DEFINITIONS
        if r.unlock_id
        and r.creation_enabled
        and r.output_kind == "equipment"
        and r.grade == index
        and not r.recipe_id.startswith("recipe.flagelo.")
    ]
    rows = []
    for r in special:
        used.add(r.recipe_id)
        name = r.output_name or r.name
        rows.append(
            (
                described(
                    name, equipment_description(name, r.output_id), f"Receita especial: {region}"
                ),
                escape(r.output_slot or "—"),
                escape(r.rarity or "—"),
                recipes_cell([r]),
            )
        )
    if rows:
        out.append(
            block(
                "Equipamentos de Receita especial",
                rows,
                ("Nome e descrição", "Posição", "Raridade", "Receita"),
                "A Receita é achada em Masmorra ou Chefe.",
            )
        )
    out.append(block("Runas", component_rows("rune", index, f"Runa: {region}"), COMPONENT))
    out.append(
        block("Encantamentos", component_rows("enchantment", index, f"Encantamento: {region}"),
              COMPONENT)
    )  # fmt: skip
    rows = []
    for item in CONSUMABLE_CATALOG.values():
        if item.region != region:
            continue
        recipes = by_output.get(item.id, [])
        used.update(r.recipe_id for r in recipes)
        description = CONSUMABLE_TEXTS.get(item.family.value, ("", ""))[1]
        rows.append(
            (
                described(item.name, description, f"Consumível: {region}"),
                escape(consumable_origin(item.id) or "—"),
                recipes_cell(recipes),
            )
        )
    out.append(block("Consumíveis", rows, ("Nome e descrição", "Origem", "Receita")))
    out.append(block("Materiais", material_rows(f"Material: {region}", region), MATERIAL))
    sections.append((key, region, "".join(out)))

for key, (title, origin) in SETS.items():
    rows = [row[:3] for row in equipment_rows(CONTENT_TEMPLATES[key], title)]
    sections.append((key, title, block("Peças", rows, GEAR[:3], origin)))
if others := material_rows("Material especial", None):
    sections.append(
        ("outros", "Materiais sem Região no jogo", block("Materiais", others, MATERIAL))
    )

active = [r for r in pf.RECIPE_DEFINITIONS if r.creation_enabled]
missing = [
    r.recipe_id
    for r in active
    if r.recipe_id not in used and r.output_kind != "material" and not pf.is_mastery(r)
]
warnings["Receita ativa fora desta lista"].extend(missing)
for name, places in sorted(names.items()):
    if len(places) > 1:
        warnings["Mesmo nome em lugares diferentes"].append(f"{name} ({'; '.join(sorted(places))})")
checks = "".join(
    f"<h3>{escape(title)} <small>({len(set(items))})</small></h3><ul>"
    + "".join(f"<li>{escape(item)}</li>" for item in sorted(set(items)))
    + "</ul>"
    for title, items in warnings.items()
    if items
)
disabled = len(pf.RECIPE_DEFINITIONS) - len(active)
counts = [
    ("Equipamentos regionais", len(REGIONAL_TEMPLATES)),
    ("Itens de Flagelo", len(FLAGELO_TEMPLATES)),
    ("Peças do Véu, Estandarte e Vigília", sum(map(len, CONTENT_TEMPLATES.values()))),
    ("Consumíveis", len(CONSUMABLE_CATALOG)),
    ("Receitas ativas", len(active)),
    ("Receitas antigas desligadas (fora da lista)", disabled),
]
summary = table(("Tipo", "Quantidade"), [(escape(a), str(b)) for a, b in counts])
nav = "".join(f'<a href="#{key}">{escape(title)}</a>' for key, title, _ in sections)
body = "".join(
    f'<section id="{key}"><h2>{escape(title)}</h2>{html}</section>' for key, title, html in sections
)
CSS = """
:root{color-scheme:light dark}
body{font:16px/1.5 system-ui,sans-serif;max-width:1100px;margin:auto;padding:16px}
nav{display:flex;flex-wrap:wrap;gap:8px 16px;margin:16px 0}
input{font:inherit;width:100%;box-sizing:border-box;padding:10px;position:sticky;top:8px;z-index:1}
.scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;min-width:560px}
td,th{border-bottom:1px solid #8886;padding:8px;text-align:left;vertical-align:top}
td:first-child{width:45%}h2{margin-top:48px;border-bottom:2px solid}small{opacity:.75}
ul{margin:4px 0;padding-left:18px}[hidden]{display:none}
"""
JS = """
const q=document.getElementById('q');
q.oninput=()=>{const t=q.value.toLowerCase();
for(const r of document.querySelectorAll('section tr'))
 if(r.querySelector('td'))r.hidden=!r.textContent.toLowerCase().includes(t)}
"""
OUTPUT.write_text(
    '<!DOCTYPE html><html lang="pt-BR"><meta charset="utf-8">'
    '<meta name="viewport" content="width=device-width"><title>Itens de Asterion</title>'
    f"<style>{CSS}</style><h1>Itens de Asterion</h1>"
    "<p>Gerado do código do jogo. O custo das receitas é o do nível máximo de cada Região.</p>"
    f'{summary}<nav><a href="#conferir">Pontos para conferir</a>{nav}</nav>'
    '<input id="q" type="search" placeholder="Buscar item, material ou atributo">'
    f'<div id="conferir"><h2>Pontos para conferir</h2>{checks or "<p>Nenhum.</p>"}</div>'
    f"{body}<script>{JS}</script></html>\n",
    encoding="utf-8",
)
print(OUTPUT, counts)
for title, items in warnings.items():
    print(title, len(set(items)), sorted(set(items))[:40])
