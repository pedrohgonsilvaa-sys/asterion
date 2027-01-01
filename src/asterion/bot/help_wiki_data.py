"""Assuntos da Ajuda montados a partir dos catálogos do jogo.

Materiais, Poções, Sets, Raças e Classes: os nomes e os números saem do próprio código,
então a Ajuda acompanha o jogo quando um catálogo muda.
"""

from __future__ import annotations

from unicodedata import normalize

from asterion.application.dungeons import DUNGEON_FAMILIES, LAIR_FAMILIES
from asterion.bot.creation_ui import CLASS_CONTENT, RACE_CONTENT
from asterion.bot.passives_ui import resource_passive_paragraphs
from asterion.domain import arts, road
from asterion.domain.class_resources import CLASS_RESOURCES
from asterion.domain.conquest_shop import NUMBERS
from asterion.domain.consumables import CONSUMABLE_CATALOG, ConsumableFamily
from asterion.domain.content_sets import (
    DUNGEON_SET_OF_FAMILY,
    FLAGELO_SET_OF_REGION,
    SET_PIECE_CHANCE,
    SET_RECIPE_CHANCE,
)
from asterion.domain.contracts_config import BOARD_OFFERS, DAILY_ACCEPT_LIMIT
from asterion.domain.drop_table import (
    CATALYST_DROP_CHANCE,
    EQUIPMENT_DROP_CHANCE,
    EQUIPMENT_RARITY_BANDS,
    FRAGMENT_DROP_CHANCE,
    HEALING_POTION_DROP_CHANCE,
)
from asterion.domain.dungeons import DUNGEON_RULES
from asterion.domain.equipment_modifications import rune_names_by_family
from asterion.domain.flagelos import REGIONS as FLAGELO_REGIONS
from asterion.domain.guild_honor import (
    BATTLE_HONOR,
    BENEFITS,
    DUNGEON_HONOR,
    EXPEDITION_FAILURE_HONOR,
    EXPEDITION_SUCCESS_HONOR,
    FLAGELO_HONOR,
    GUILD_WEEKLY_CAP,
    LEVEL_THRESHOLDS,
    MEMBER_WEEKLY_CAP,
    OATH_HONOR_BY_TIER,
    RUPTURE_HONOR,
)
from asterion.domain.item_passives import SET_BONUSES, SET_NAMES, set_description
from asterion.domain.npc_shop import (
    DAILY_PURCHASE_LIMITS,
    EQUIPMENT_STOCK_MAXIMUM,
    SHOP_BASIC_MATERIAL_LIMIT,
    SHOP_BELT_UPGRADES,
    SHOP_FRAGMENT_LIMIT,
)
from asterion.domain.professions import MATERIAL_NAMES
from asterion.domain.region_hubs import REGION_HUBS

Blocks = tuple[tuple[str, str], ...]

# (prefixo do material, emoji, Região, níveis, Grau)
_REGIONS = (
    ("tdo", "🌘", "Terras do Ocaso", "1 a 10", "I"),
    ("vde", "🪢", "Vales dos Enforcados", "11 a 20", "II"),
    ("nareth", "🌾", "Planícies de Nareth", "21 a 30", "III"),
    ("varzeas", "🥀", "Várzeas Carmesins", "31 a 40", "IV"),
    ("altos", "🌋", "Altos Cinéreos", "41 a 50", "V"),
    ("confins", "🌫️", "Confins do Véu", "51 a 60", "VI"),
)


def _name(material_id: str) -> str:
    return MATERIAL_NAMES.get(material_id, material_id)


def _basic_sources(prefix: str) -> str:
    """Cada material básico da Região e as criaturas que o soltam."""
    sources: dict[str, list[str]] = {}
    for creature_id, pool in road.MATERIAL_POOLS.items():
        name = road.creature_for(creature_id).name
        for material_id, _weight in pool:
            region = material_id.split(".")[1]
            if region == prefix:
                sources.setdefault(material_id, []).append(name)
    return " ".join(
        f"{_name(material_id)}: {', '.join(names)}." for material_id, names in sources.items()
    )


def _materials() -> Blocks:
    blocks: list[tuple[str, str]] = [
        (
            "📦 Como Caem",
            "Materiais básicos caem das criaturas da própria Região, no Desbravar e na Caçada: "
            "criatura comum, 1 (80% de chance); incomum, 1 ou 2; Elite, 3 ou 4. Sem Vigor, "
            f"vale a metade. Cada conclusão de Masmorra dá {DUNGEON_RULES.basic_materials} "
            "básicos da Região. O Flagelo, a Ruptura, a Dádiva Diária e o Mercado entre "
            "jogadores também dão ou vendem materiais.",
        ),
        (
            "🛒 Outras Fontes",
            "A loja de cada Região vende os básicos e o Pó de Têmpera dela, caro e com "
            f"limite por dia: {SHOP_BASIC_MATERIAL_LIMIT} de cada básico e {SHOP_FRAGMENT_LIMIT} "
            "de Pó. O Encontro do Mercador também vende básicos. Desmontar equipamento "
            "devolve materiais: Raro ou melhor dá Pó, Épico ou melhor dá Catalisador.",
        )
    ]
    for prefix, emoji, region, levels, _grade in _REGIONS:
        blocks.append((f"{emoji} {region} (Nv. {levels})", _basic_sources(prefix)))
    blocks.append(
        (
            "✨ Pó de Têmpera e Catalisador",
            "Usados no Aprimoramento e nas Receitas. O Catalisador de Elite cai de Elite "
            f"(sempre) e incomum ({CATALYST_DROP_CHANCE['uncommon']}%). O Pó de Têmpera cai de "
            f"Elite ({FRAGMENT_DROP_CHANCE['elite']}%), incomum "
            f"({FRAGMENT_DROP_CHANCE['uncommon']}%) e comum "
            f"({FRAGMENT_DROP_CHANCE['common']}%). Os dois também vêm das "
            f"Masmorras ({DUNGEON_RULES.catalysts} Catalisadores e {DUNGEON_RULES.fragments} "
            "Pós por conclusão). O Grau segue o nível da criatura: I no Nv. 1 a 10, II no 11 "
            "a 20, III no 21 a 30, IV no 31 a 40, V no 41 a 50 e VI no 51 a 60.",
        )
    )
    dungeons = " ".join(
        f"{_name(family.core_id)}: {family.name} ({family.region_display})."
        for family in DUNGEON_FAMILIES.values()
    )
    blocks.append(("🏰 Núcleos de Masmorra", f"Um por conclusão da Masmorra. {dungeons}"))
    lairs = " ".join(
        f"{_name(family.core_id)}: {family.name} ({family.region_display})."
        for family in LAIR_FAMILIES.values()
    )
    blocks.append(("👑 Núcleos da História", f"Vêm do Chefe de cada Ato. {lairs}"))
    flagelos = " ".join(
        f"{region.flagelo.fragment_name}: {region.flagelo.name}."
        for region in FLAGELO_REGIONS
    )
    blocks.append(("🔥 Fragmentos de Flagelo", flagelos))
    blocks.append(
        (
            "🔩 Componentes de Ofício",
            "Não caem de criatura: são fabricados por um Ofício no Nv. 16 ou mais e usados por "
            "outro (ver a página Ofícios). Dá para comprar de outro jogador no Mercado.",
        )
    )
    return tuple(blocks)


def _drops() -> Blocks:
    labels = {"common": "Comum", "uncommon": "Incomum", "elite": "Elite", "boss": "Chefe"}
    chances = " ".join(
        f"{label}: equipamento {EQUIPMENT_DROP_CHANCE[key]}%, Poção de Cura "
        f"{HEALING_POTION_DROP_CHANCE[key]}%."
        for key, label in labels.items()
    )
    rarities = []
    for key, label in labels.items():
        previous = 0.0
        parts = []
        for limit, rarity in EQUIPMENT_RARITY_BANDS[key]:
            parts.append(f"{rarity} {round(limit - previous, 1):g}%".replace(".", ","))
            previous = limit
        rarities.append(f"{label}: {', '.join(parts)}.")
    return (
        (
            "🎲 O Que a Criatura Solta",
            f"A chance depende da categoria da criatura, igual nas 6 Regiões. {chances} O item "
            "vem da Região onde foi a luta.",
        ),
        ("💠 Raridade do Equipamento", " ".join(rarities)),
    )


def _potions() -> Blocks:
    blocks: list[tuple[str, str]] = [
        (
            "🧪 Onde Conseguir",
            "Poção de Cura cai de criaturas (ver a página Drops). O Alquimista fabrica poções, "
            "preparados, misturas, óleos e frascos de jogar, e o Mercado entre jogadores "
            "vende. Frasco de Região mais alta é mais forte e exige mais nível. Como usar na "
            "luta: ver a página Combate.",
        )
    ]
    by_level: dict[int, list[str]] = {}
    for item in CONSUMABLE_CATALOG.values():
        name = item.name
        if name.startswith(("Poção", "Preparado", "Antídoto", "Dissipador", "Purificação",
                            "Vigor", "Proteção", "Resguardo")):
            by_level.setdefault(item.required_level, []).append(name)
    for level, names in sorted(by_level.items()):
        blocks.append((f"🎚️ Nv. {level}", ", ".join(dict.fromkeys(names)) + "."))
    return tuple(blocks)


def _sets() -> Blocks:
    veu = NUMBERS.veu_equipment_chance
    sources = {
        "estandarte": "Onde: Loja da Guilda, paga com Insígnias ganhas na Batalha de Guildas.",
        "vigilia": "Onde: Loja da Arena, paga com Marcas ganhas nas partidas da Vigília.",
        "veu": (
            f"Onde: Ruptura do Véu, {veu}% de chance de 1 peça Épica ou {SET_RECIPE_CHANCE}% "
            "da Receita, para quem participou."
        ),
    }
    for key in FLAGELO_SET_OF_REGION.values():
        sources[key] = f"Onde: Flagelo {key.capitalize()}, pela queda ou pela Receita da peça."
    for key in DUNGEON_SET_OF_FAMILY.values():
        sources[key] = (
            f"Onde: concluindo a Masmorra, {SET_PIECE_CHANCE}% de chance da peça ou "
            f"{SET_RECIPE_CHANCE}% da Receita."
        )
    blocks: list[tuple[str, str]] = [
        (
            "🧩 Como Funcionam",
            "Cada set dá um bônus com 2 peças e outro com 4. Arma de duas mãos conta 1 peça. "
            "Contra outros jogadores os bônus valem metade.",
        )
    ]
    for key in SET_BONUSES:
        blocks.append((f"🛡️ {SET_NAMES[key]}", f"{set_description(key)} {sources[key]}"))
    return tuple(blocks)


def _plain(text: str) -> str:
    return text.replace("**", "").replace("_", "")


def _races() -> Blocks:
    blocks: list[tuple[str, str]] = [
        (
            "🧬 A Escolha",
            "A Raça é escolhida na criação e não muda depois. O efeito é pequeno e nenhuma "
            "Raça é obrigatória para nenhuma Classe.",
        )
    ]
    for race in RACE_CONTENT.values():
        passive = race["passive"]
        blocks.append(
            (
                f"{race['emoji']} {race['name']}",
                f"{_plain(race['description'])} {passive['name']}: "
                f"{_plain(passive['description'])}",
            )
        )
    return tuple(blocks)


def _ascii(text: str) -> str:
    return normalize("NFKD", text).encode("ascii", "ignore").decode().lower()


def _art_list(character_class: str) -> str:
    lines: dict[str | None, list[str]] = {}
    for art_id in arts.ACTIVE_ART_IDS_BY_CLASS[character_class]:
        definition = arts.ACTIVE_ART_DEFINITIONS[art_id]
        actions = road.class_player_actions(character_class, (art_id,), definition.path_id)
        action = actions.get(art_id)
        if action is not None:
            lines.setdefault(definition.path_id, []).append(
                f"{action.name} (Nv. {definition.min_level})"
            )
    path_names = {
        _ascii(path["name"]): path["name"]
        for path in CLASS_CONTENT[character_class].get("paths", ())
    }
    return " ".join(
        f"{'Da Classe' if path is None else path_names[_ascii(path.rsplit('.', 1)[-1])]}: "
        f"{', '.join(names)}."
        for path, names in lines.items()
    )


def _classes() -> Blocks:
    blocks: list[tuple[str, str]] = []
    for key, entry in CLASS_CONTENT.items():
        paths = " ".join(
            f"{path['name']} {path['description']}." for path in entry.get("paths", ())
        )
        resource = CLASS_RESOURCES[key]
        passive = " ".join(resource_passive_paragraphs(key, resource))
        blocks.append(
            (
                f"{entry['emoji']} {entry['name']}",
                f"{_plain(entry['description'])} Caminhos (Nv. 10): {paths}",
            )
        )
        blocks.append((f"{resource.emoji} {entry['name']}: {resource.name}", passive))
        blocks.append((f"✨ {entry['name']}: Artes", _art_list(key)))
    return tuple(blocks)


def _runes() -> Blocks:
    blocks: list[tuple[str, str]] = [
        (
            "🔮 Onde Conseguir Runas",
            "Caem de criaturas no Desbravar e na Caçada: comum 0,5%, incomum 1,5% e Elite 5%. "
            f"Cada conclusão de Masmorra tem {DUNGEON_RULES.rune_chance}% de chance de Runa ou "
            "Encantamento (metade para cada); o Flagelo derrotado, 12%, e a Ruptura do Véu, 8%, "
            "para quem for premiado. Mítica é muito rara. Do Épico para cima podem vir os de "
            "efeito: Caçador, Sede, Duelista, Couraça, Fôlego, Antídoto, Execução e Revide. O "
            "Artífice fabrica Runas de todas as raridades, e outros jogadores vendem no Mercado. "
            "A Runa "
            "entra e sai do equipamento, e o Grau dela não pode passar o do item.",
        )
    ]
    for grade, (_prefix, emoji, region, _levels, roman) in enumerate(_REGIONS, 1):
        names = ", ".join(
            f"{name} ({attribute})" for attribute, name in rune_names_by_family(grade).values()
        )
        blocks.append((f"{emoji} Grau {roman} · {region}", f"{names}."))
    blocks.append(
        (
            "🪄 Encantamentos",
            "São feitos pelo Artífice e aplicados direto no item. Cada item aceita 1, e um novo "
            "substitui o anterior. Os encantamentos de Chefe de Ato usam o Núcleo da História "
            "(ver a página Materiais).",
        )
    )
    return tuple(blocks)


def _missions() -> Blocks:
    return (
        (
            "📜 História",
            "A história principal tem 6 Atos. O Chefe de cada Ato entrega o Núcleo da História "
            "usado nos encantamentos dele.",
        ),
        ("🪶 Missões Secundárias", "São 3 por Região e cada uma é feita uma vez."),
        (
            "🎯 Contratos",
            f"O quadro mostra até {BOARD_OFFERS} contratos por dia na Região, e você aceita no "
            f"máximo {DAILY_ACCEPT_LIMIT} por dia. O dia vira às 06h de Brasília. Não há nível "
            "mínimo. Com contrato de caça ativo, metade das lutas do Desbravar traz a criatura "
            "pedida. A recompensa é XP e Coroas, paga na conclusão.",
        ),
    )


def _shops() -> Blocks:
    merchants = " ".join(
        f"{hub.region}: {hub.merchant}, {hub.hub}." for hub in REGION_HUBS.values()
    )
    belts = " ".join(
        f"{CONSUMABLE_CATALOG[item].name} na loja de {REGION_HUBS[region].region} por "
        f"{crowns} Coroas."
        for region, (item, crowns) in SHOP_BELT_UPGRADES.items()
    )
    return (
        ("🏪 Onde Ficam", f"Cada refúgio tem a sua loja. {merchants}"),
        (
            "🛒 O Que Vendem",
            "Equipamentos e Poções de Cura, Antídotos e Purificações da Região. "
            f"Limite diário: {DAILY_PURCHASE_LIMITS[ConsumableFamily.HEALING]} Curas, "
            f"{DAILY_PURCHASE_LIMITS[ConsumableFamily.ANTIDOTE]} Antídotos e "
            f"{DAILY_PURCHASE_LIMITS[ConsumableFamily.PURIFICATION]} Purificações, renovado às "
            f"06h. De cada equipamento há {EQUIPMENT_STOCK_MAXIMUM} unidades por dia. {belts}",
        ),
        (
            "💰 Vender para a Loja",
            "A loja compra equipamentos, materiais e Runas por 25% do preço de referência. Para "
            "vender por mais, use o Mercado entre jogadores.",
        ),
    )


def _honor() -> Blocks:
    low, *_, high = OATH_HONOR_BY_TIER
    levels = " ".join(
        f"Nv. {level} ({needed}): {benefit}."
        for level, (needed, benefit) in enumerate(zip(LEVEL_THRESHOLDS, BENEFITS, strict=True), 1)
    )
    return (
        (
            "🎖️ Como Ganhar",
            f"Masmorra {DUNGEON_HONOR}, Flagelo {FLAGELO_HONOR}, Ruptura {RUPTURE_HONOR}. "
            f"Essas três têm teto semanal de {MEMBER_WEEKLY_CAP} por membro e "
            f"{GUILD_WEEKLY_CAP} por Guilda. Batalha de Guildas: {BATTLE_HONOR['win']} na "
            f"vitória, {BATTLE_HONOR['draw']} no empate e {BATTLE_HONOR['loss']} na derrota. "
            f"Expedição: {EXPEDITION_SUCCESS_HONOR} se vencer e {EXPEDITION_FAILURE_HONOR} se "
            f"falhar. Juramento: de {low} a {high}, pela faixa alcançada.",
        ),
        ("🏰 Níveis e Benefícios", levels),
    )


DATA_TOPICS = (
    ("races", "🧬", "Raças", "Cinco povos, cada um com a sua passiva."),
    ("classes", "⚜️", "Classes", "Seis maneiras de lutar, com as suas Artes e Caminhos."),
    ("materials", "📦", "Materiais", "O que cada material é e onde cai."),
    ("drops", "🎲", "Drops", "Chances de equipamento e de poção."),
    ("potions", "🧪", "Poções", "As poções e preparados de cada nível."),
    ("sets", "🧩", "Sets", "Os conjuntos especiais: bônus e onde conseguir."),
    ("runes", "🔮", "Runas", "Onde conseguir Runas e Encantamentos."),
    ("missions", "📜", "Missões", "História, Secundárias e Contratos."),
    ("shops", "🛒", "Lojas", "As lojas dos refúgios."),
    ("honor", "🎖️", "Honra", "Como a Guilda ganha Honra e o que ela libera."),
)


def data_pages() -> dict[str, tuple[Blocks, ...]]:
    builders = {
        "races": _races,
        "classes": _classes,
        "materials": _materials,
        "drops": _drops,
        "potions": _potions,
        "sets": _sets,
        "runes": _runes,
        "missions": _missions,
        "shops": _shops,
        "honor": _honor,
    }
    return {key: (build(),) for key, build in builders.items()}
