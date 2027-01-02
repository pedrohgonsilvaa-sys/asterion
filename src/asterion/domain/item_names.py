"""Nomes exibidos de itens (Fase C1 da auditoria visual, aprovada em 2026-12-03).

Muda só o nome que aparece; o código interno de cada item continua o mesmo. Nomes já
gravados em registros antigos (por exemplo, a Runa encaixada num equipamento) passam
por ``display_name`` na hora de aparecer.
"""

from __future__ import annotations

from asterion.domain.approved_texts import MATERIAL_EMOJI_BY_NAME, RUNE_EMOJI_BY_NAME
from asterion.domain.elixirs import ELIXIRS
from asterion.domain.special_components import BY_FAMILY, BY_TITLE

# Atributo → nome da Runa por Grau (1 Terras do Ocaso, 2 Vales, 3 Nareth, 4 Várzeas,
# 5 Altos Cinéreos, 6 Confins do Véu).
_RUNES_BY_GRADE: dict[int, dict[str, tuple[str, str]]] = {
    1: {
        "Brasa": ("ATQ", "Ferrão de Brasa"),
        "Pedra": ("DEF", "Lápide Cinzenta"),
        "Caminhante": ("AGI", "Rastro do Andarilho"),
        "Fresta": ("PER", "Olho da Fresta"),
        "Presságio": ("CRIT", "Agouro Rubro"),
        "Persistência": ("HP", "Lume Teimoso"),
        "Desvio": ("Esquiva", "Sombra Esquiva"),
        "Guarda": ("Bloqueio", "Portão de Fuligem"),
    },
    2: {
        "Espinho": ("ATQ", "Acúleo"),
        "Casca": ("DEF", "Carapaça Velha"),
        "Copas": ("AGI", "Salto das Copas"),
        "Nó": ("PER", "Nó Certeiro"),
        "Caçada": ("CRIT", "Presa da Forca"),
        "Seiva": ("HP", "Seiva Negra"),
        "Névoa": ("Esquiva", "Bruma Funda"),
        "Raízes": ("Bloqueio", "Raiz Mestra"),
    },
    3: {
        "Meridiano": ("ATQ", "Lança do Meridiano"),
        "Prumo": ("DEF", "Prumo Firme"),
        "Horizonte": ("AGI", "Vento Aberto"),
        "Marco": ("PER", "Marco Zero"),
        "Distância": ("CRIT", "Estrela Distante"),
        "Abrigo": ("HP", "Tenda Antiga"),
        "Desvio": ("Esquiva", "Miragem"),
        "Referência": ("Bloqueio", "Muro de Eixo"),
    },
    4: {
        "Dique": ("ATQ", "Rompe-Dique"),
        "Contenção": ("DEF", "Comporta"),
        "Junco": ("AGI", "Junco Ligeiro"),
        "Triagem": ("PER", "Lanceta"),
        "Emergência": ("CRIT", "Sangria"),
        "Restituição": ("HP", "Sutura"),
        "Margem": ("Esquiva", "Correnteza"),
        "Válvula": ("Bloqueio", "Eclusa"),
    },
    # Graus V e VI: nomes de exibição aprovados pelo autor (as famílias seguem o nome da fonte
    # regional). Emoji e descrição em ``approved_texts.RUNE_TEXTS``.
    5: {
        "Contrapeso": ("ATQ", "Contrapeso Mudo"),
        "Contraforte": ("DEF", "Contraforte Velho"),
        "Cornija": ("AGI", "Cornija Estreita"),
        "Leitura": ("PER", "Leitura de Carga"),
        "Tensão": ("CRIT", "Cabo Tenso"),
        "Abrigo": ("HP", "Nicho do Peso"),
        "Vento": ("Esquiva", "Vento da Escarpa"),
        "Escora": ("Bloqueio", "Escora Firme"),
    },
    6: {
        "Marco": ("ATQ", "Marco Duplo"),
        "Resguardo": ("DEF", "Resguardo Conferido"),
        "Passagem": ("AGI", "Passo Verificado"),
        "Testemunha": ("PER", "Testemunha Dupla"),
        "Fenda": ("CRIT", "Fenda do Limiar"),
        "Permanência": ("HP", "Estado Mantido"),
        "Desvio": ("Esquiva", "Rota Ausente"),
        "Retorno": ("Bloqueio", "Volta Conferida"),
    },
}

# Nomes antigos das Runas, como ficaram gravados ("Runa da Desvio" era a do Ocaso).
_OLD_RUNE_NAMES: dict[str, str] = {
    "Runa da Brasa": "Ferrão de Brasa",
    "Runa da Pedra": "Lápide Cinzenta",
    "Runa da Caminhante": "Rastro do Andarilho",
    "Runa do Caminhante": "Rastro do Andarilho",
    "Runa da Fresta": "Olho da Fresta",
    "Runa da Presságio": "Agouro Rubro",
    "Runa do Presságio": "Agouro Rubro",
    "Runa da Persistência": "Lume Teimoso",
    "Runa da Desvio": "Sombra Esquiva",
    "Runa da Guarda": "Portão de Fuligem",
    "Runa do Espinho": "Acúleo",
    "Runa da Casca": "Carapaça Velha",
    "Runa das Copas": "Salto das Copas",
    "Runa do Nó": "Nó Certeiro",
    "Runa da Caçada": "Presa da Forca",
    "Runa da Seiva": "Seiva Negra",
    "Runa da Névoa": "Bruma Funda",
    "Runa das Raízes": "Raiz Mestra",
    "Runa do Meridiano": "Lança do Meridiano",
    "Runa do Prumo": "Prumo Firme",
    "Runa do Horizonte": "Vento Aberto",
    "Runa do Marco": "Marco Zero",
    "Runa da Distância": "Estrela Distante",
    "Runa do Abrigo": "Tenda Antiga",
    "Runa do Desvio": "Miragem",
    "Runa da Referência": "Muro de Eixo",
    "Runa do Dique": "Rompe-Dique",
    "Runa da Contenção": "Comporta",
    "Runa do Junco": "Junco Ligeiro",
    "Runa da Triagem": "Lanceta",
    "Runa da Emergência": "Sangria",
    "Runa da Restituição": "Sutura",
    "Runa da Margem": "Correnteza",
    "Runa da Válvula": "Eclusa",
}

# Núcleos, materiais do Flagelo e Pó de Têmpera (antigo Fragmento de Aprimoramento).
_OLD_MATERIAL_NAMES: dict[str, str] = {
    "Núcleo da Cripta do Ocaso": "Brasa Sepulcral",
    "Núcleo das Galerias do Vigia": "Lanterna Morta",
    "Núcleo do Vigia Partido": "Olho Partido",
    "Núcleo da Matriarca das Raízes": "Semente Mãe",
    "Núcleo do Fosso das Raízes": "Raiz Funda",
    "Núcleo do Nó Antigo": "Nó Vivo",
    "Núcleo das Galerias do Meridiano": "Agulha Cega",
    "Núcleo do Observatório Afundado": "Lente Submersa",
    "Núcleo do Arconte Invertido": "Coroa Invertida",
    "Núcleo da Enfermaria Afundada": "Febre Afogada",
    "Núcleo da Cisterna de Transferência": "Gota Turva",
    "Núcleo da Matriz Rubra": "Pulso Rubro",
    "Núcleo do Colosso Cinéreo": "Peito do Colosso",
    "Núcleo da Pedreira do Contrapeso": "Pedra-Lastro",
    "Núcleo da Bastilha Profunda": "Chave Funda",
    "Núcleo do Arquivo do Retorno": "Folha do Retorno",
    "Núcleo da Câmara das Contradições": "Eco Contrário",
    "Fragmento de Cinza Condensada": "Cinza Densa",
    "Fibra do Laço Morto": "Laço Morto",
    "Marco do Meridiano Partido": "Marco Partido",
    "Coágulo de Salmoura Rubra": "Coágulo Rubro",
    "Fragmento de Leitura Incompatível": "Leitura Avessa",
}
_OLD_PREFIXES = (("Fragmento de Aprimoramento", "Pó de Têmpera"),)


def rune_title(family: str, grade: int | None = None) -> str:
    """Nome exibido da Runa pela família e, quando houver, pelo Grau.

    O Encantamento guardado na bolsa usa o nome da própria família (v1.4).
    """
    if is_enchantment_name(family):
        return family
    from asterion.domain.recipe_items import is_recipe_item_family, recipe_item_title

    if is_recipe_item_family(family):
        return recipe_item_title(family)
    if "+" in family:  # Runa Dupla
        return " e ".join(rune_title(part, grade) for part in family.split("+"))
    if family in BY_FAMILY:
        return BY_FAMILY[family].title
    if grade is not None and (entry := _RUNES_BY_GRADE.get(int(grade), {}).get(family)):
        return entry[1]
    for runes in _RUNES_BY_GRADE.values():
        if family in runes:
            return runes[family][1]
    return f"Runa de {family}"


def rune_names_by_family(grade: int) -> dict[str, tuple[str, str]]:
    """``família → (atributo, nome)`` das Runas de um Grau."""
    return dict(_RUNES_BY_GRADE[grade])


def display_name(name: str) -> str:
    """Troca um nome antigo gravado pelo nome exibido atual; os demais ficam iguais."""
    if name in _OLD_RUNE_NAMES:
        return _OLD_RUNE_NAMES[name]
    if name in _OLD_MATERIAL_NAMES:
        return _OLD_MATERIAL_NAMES[name]
    for old, new in _OLD_PREFIXES:
        if name.startswith(old):
            return new + name[len(old) :]
    return name


# Emoji próprio de cada Material (lista aprovada pelo autor, ``approved_texts``): cada
# Catalisador de Elite e cada Pó de Têmpera tem o seu, por Grau. O 🧱 fica só no filtro
# Materiais.
_MATERIAL_EMOJI: dict[str, str] = dict(MATERIAL_EMOJI_BY_NAME)
_MATERIAL_FAMILY_EMOJI = (("Catalisador de Elite", "⚗️"), ("Pó de Têmpera", "🪨"))


def material_emoji(name: str, default: str = "🧱") -> str:
    """Emoji do Material pelo nome exibido (aceita nomes antigos gravados)."""
    name = display_name(name)
    if name in _MATERIAL_EMOJI:
        return _MATERIAL_EMOJI[name]
    for prefix, emoji in _MATERIAL_FAMILY_EMOJI:
        if name.startswith(prefix):
            return emoji
    return default


def rune_emoji(name: str, default: str = "🔷") -> str:
    """Emoji próprio da Runa pelo nome exibido (aceita nomes antigos gravados)."""
    return RUNE_EMOJI_BY_NAME.get(display_name(name), default)


def consumable_emoji(name: str) -> str:
    """Emoji próprio do Consumível (um por item); sem emoji próprio, o da família."""
    from asterion.domain.consumables import CONSUMABLE_CATALOG

    if name in _CONSUMABLE_EMOJI_BY_NAME:
        return _CONSUMABLE_EMOJI_BY_NAME[name]
    for elixir in ELIXIRS.values():
        if elixir.name == name:
            return elixir.emoji
    for item in CONSUMABLE_CATALOG.values():
        if item.name == name:
            kind = f"{item.family.value}.{item.dot_kind}" if item.dot_kind else item.family.value
            return _CONSUMABLE_EMOJI_BY_FAMILY.get(kind, "🧪")
    return "❤️‍🩹" if name.startswith("Poção de Cura") else "🧪"


def is_enchantment_name(name: str) -> bool:
    """O Encantamento é guardado como pilha de Runa, com o nome da família (v1.4)."""
    from asterion.domain.equipment_modifications import ENCHANTMENT_FAMILIES

    return name in ENCHANTMENT_FAMILIES


def rune_attribute(name: str) -> str | None:
    """Atributo que a Runa ou o Encantamento reforça (``ATQ``, ``DEF``…), pelo nome."""
    from asterion.domain.equipment_modifications import ENCHANTMENT_FAMILIES

    if name in ENCHANTMENT_FAMILIES:
        return ENCHANTMENT_FAMILIES[name]
    if name in BY_TITLE:
        return BY_TITLE[name].effect_id
    first, _, second = name.partition(" e ")
    if second and rune_attribute(second):
        name = first  # Runa Dupla: o atributo principal é o da primeira
    shown = display_name(name)
    for runes in _RUNES_BY_GRADE.values():
        for attribute, rune_name in runes.values():
            if rune_name == shown:
                return attribute
    return None


def rune_family_of(name: str, grade: int) -> str | None:
    """Família da Runa pelo nome exibido; na Dupla, as duas (``"Brasa+Pedra"``).

    Runas antigas têm nome de uma Região e Grau de outra: sem par no Grau, vale qualquer um.
    """
    if name in BY_TITLE and BY_TITLE[name].kind == "rune":
        return BY_TITLE[name].family
    tables = [_RUNES_BY_GRADE.get(grade, {}), *_RUNES_BY_GRADE.values()]
    families = [
        next((f for table in tables for f, row in table.items() if row[1] == part), None)
        for part in display_name(name).split(" e ")
    ]
    return None if None in families else "+".join(families)


# Cada Consumível tem o seu emoji (decisão do autor, v1.4).
_CONSUMABLE_EMOJI_BY_NAME = {
    "Poção de Cura": "❤️‍🩹",
    "Poção de Cura do Vale": "🍃",
    "Poção de Cura de Nareth": "🌾",
    "Poção de Cura da Salmoura": "🧂",
    "Poção de Cura da Cinza": "🌋",
    "Poção de Cura do Limiar": "🚪",
    "Preparado de Purificação": "🍶",
    "Preparado de Purificação Enredada": "🪢",
    "Preparado de Purificação do Eixo": "⚙️",
    "Preparado de Purificação dos Juncos": "🎋",
    "Antídoto Cinzento": "🍵",
    "Antídoto de Turfa": "🍂",
    "Antídoto das Campinas": "🌼",
    "Antídoto Ferruginoso": "🧫",
    "Poção de Vigor": "🥤",
    "Poção de Vigor dos Laços": "🧵",
    "Poção de Vigor do Meridiano": "🧭",
    "Poção de Vigor do Porto": "⚓",
    "Preparado de Proteção Enredada": "🕸️",
    "Preparado de Proteção do Prumo": "📐",
    "Preparado de Proteção do Dique": "🧱",
    "Dissipador": "🫗",
    "Dissipador de Referência": "📍",
    "Dissipador Hemaris": "🩸",
    "Preparado de Resguardo": "🪻",
    "Preparado de Resguardo Clínico": "🩹",
    "Purificação do Contraforte": "🏛️",
    "Antídoto da Pedreira": "⛏️",
    "Vigor do Abrigo": "🏕️",
    "Proteção da Ponte": "🌉",
    "Dissipador de Carga": "🏋️",
    "Resguardo da Bastilha": "🏰",
    "Purificação da Referência": "🔍",
    "Antídoto do Limiar": "🍄",
    "Vigor do Refúgio": "🔥",
    "Proteção da Baliza": "🚩",
    "Dissipador de Ordem": "📜",
    "Resguardo do Véu": "🔮",
}
# Nomes curtos, só para as telas de Consumíveis do combate (o nome completo segue no catálogo).
_CONSUMABLE_SHORT_NAMES = {
    "Poção de Cura do Vale": "Poção do Vale",
    "Poção de Cura de Nareth": "Poção de Nareth",
    "Poção de Cura da Salmoura": "Poção da Salmoura",
    "Poção de Cura da Cinza": "Poção da Cinza",
    "Poção de Cura do Limiar": "Poção do Limiar",
    "Preparado de Purificação": "Frasco Purificador",
    "Preparado de Purificação Enredada": "Frasco Enredado",
    "Preparado de Purificação do Eixo": "Frasco do Eixo",
    "Preparado de Purificação dos Juncos": "Frasco dos Juncos",
    "Poção de Vigor dos Laços": "Poção dos Laços",
    "Poção de Vigor do Meridiano": "Poção do Meridiano",
    "Poção de Vigor do Porto": "Poção do Porto",
    "Preparado de Proteção Enredada": "Preparado Enredado",
    "Preparado de Proteção do Prumo": "Preparado do Prumo",
    "Preparado de Proteção do Dique": "Preparado do Dique",
    "Preparado de Resguardo Clínico": "Resguardo Clínico",
}


def consumable_short_name(name: str) -> str:
    return _CONSUMABLE_SHORT_NAMES.get(name, name)


_CONSUMABLE_EMOJI_BY_FAMILY = {
    "healing": "❤️‍🩹",
    "purification": "🍶",
    "antidote": "🍵",
    "vigor": "🥤",
    "protection": "🥛",
    "dispeller": "🫗",
    "warding": "🪻",
    # Misturas, óleos, arremessáveis e melhorias: um emoji por tipo, igual em toda Região.
    "blood_stone": "🫀",
    "dew": "💧",
    "war": "🐺",
    "wind": "🌬️",
    "gaze": "👁️",
    "wall": "🏯",
    "colossus": "🗿",
    "purity": "🕊️",
    "grand": "🌟",
    "fury": "👹",
    "last_breath": "🫁",
    "oil.bleed": "🗡️",
    "oil.poison": "🐍",
    "oil.burn": "🕯️",
    "bomb.bleed": "💉",
    "bomb.poison": "☠️",
    "bomb.burn": "💣",
    "guard_break": "🔨",
    "blinding_ash": "🌫️",
    "hunt_oil": "🏹",
    "duel": "🥃",
    "gag": "🤐",
    "belt_upgrade": "🎗️",
    "vigor_upgrade": "🏺",
}


_PLURAL_STOP = frozenset({"de", "do", "da", "dos", "das", "e", "em", "a", "o", "no", "na"})


def _plural_word(word: str) -> str:
    lower = word.lower()
    if lower.endswith("ão"):
        return word[:-2] + "ões"
    if lower.endswith("al"):
        return word[:-2] + "ais"
    if lower.endswith("m"):
        return word[:-1] + "ns"
    if lower.endswith(("r", "z")):
        return word + "es"
    if lower.endswith("s"):
        return word
    return word + "s"


def pluralize_item(name: str, quantity: int) -> str:
    """Nome do item no plural quando a quantidade passa de 1 ("2 Ferros de Fuligem").

    Flexiona o substantivo e os adjetivos que vêm antes da primeira preposição; o resto
    (``de Fuligem``, ``I``) fica como está.
    """
    if quantity <= 1:
        return name
    words = name.split(" ")
    out = []
    for index, word in enumerate(words):
        if word.lower() in _PLURAL_STOP:
            out.extend(words[index:])
            break
        out.append(_plural_word(word))
    return " ".join(out)


_RECIPE_RARITY_EMOJI = {"Com": "⚪️", "Rar": "🔵", "Épi": "🟣", "Len": "🟠", "Mít": "🔴"}


def recipe_drop_line(name: str, rarity: str | None = None) -> str:
    """Receita nas Recompensas: ``<code>(emoji da raridade) Nome (Receita)</code>``.

    Sem ``rarity``, vale a da Receita com esse nome ou a do consumível que ela fabrica.
    """
    from html import escape

    from asterion.domain.professions import RECIPE_BY_ID

    if rarity is None:
        rarity = next(
            (row.rarity for row in RECIPE_BY_ID.values() if row.name == name and row.rarity), None
        )
    if rarity is None:
        from asterion.domain.consumables import CONSUMABLE_CATALOG

        rarity = next(
            (item.rarity for item in CONSUMABLE_CATALOG.values() if item.name == name), None
        )
    emoji = _RECIPE_RARITY_EMOJI.get((rarity or "")[:3]) or consumable_emoji(name)
    return f"<code>{emoji} {escape(name, quote=False)} (Receita)</code>"


def recipe_before_codex(lines):
    """Recompensas: a Receita é a penúltima; o Códice fecha a lista (decisão do autor)."""
    return sorted(
        lines,
        key=lambda line: 2
        if "Códice Atualizado" in line
        else 1
        if line.endswith("(Receita)</code>")
        else 0,
    )
