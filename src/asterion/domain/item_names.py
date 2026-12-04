"""Nomes exibidos de itens (Fase C1 da auditoria visual, aprovada em 2026-12-03).

Muda só o nome que aparece; o código interno de cada item continua o mesmo. Nomes já
gravados em registros antigos (por exemplo, a Runa encaixada num equipamento) passam
por ``display_name`` na hora de aparecer.
"""

from __future__ import annotations

# Atributo → nome da Runa por Grau (1 Terras do Ocaso, 2 Vales, 3 Nareth, 4 Várzeas).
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
    """Nome exibido da Runa pela família e, quando houver, pelo Grau."""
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


# Emoji próprio de cada Material (Fase C1 §12). Catalisador de Elite e Pó de Têmpera
# mantêm um emoji por família; o Grau os diferencia. O 🧱 fica só no filtro Materiais.
_MATERIAL_EMOJI: dict[str, str] = {
    "Ferro de Fuligem": "⛓️",
    "Couro Escoriado": "🐗",
    "Erva Cinzenta": "🌾",
    "Resíduo do Ocaso": "🌫️",
    "Ferro Enredado": "🪝",
    "Couro Musgoso": "🦌",
    "Erva de Turfa": "🍂",
    "Resina Enredada": "🍯",
    "Bronze de Marco": "🔔",
    "Couro de Horizonte": "🐎",
    "Erva de Vento": "🍃",
    "Pó de Eixo": "🧭",
    "Ferro de Salmoura": "🧂",
    "Couro de Várzea": "🐊",
    "Junco Ferruginoso": "🎋",
    "Soro Antigo": "🫗",
    "Ferro de Contrapeso": "⚖️",
    "Couro de Escarpa": "🐐",
    "Líquen de Pedreira": "🍄",
    "Cinza de Basalto": "🌋",
    "Ferro de Baliza": "📍",
    "Couro de Marcha": "🥾",
    "Musgo de Limiar": "🌿",
    "Pó de Referência": "✨",
    "Brasa Sepulcral": "⚰️",
    "Lanterna Morta": "🏮",
    "Olho Partido": "👁️",
    "Semente Mãe": "🌳",
    "Raiz Funda": "🕳️",
    "Nó Vivo": "🪢",
    "Agulha Cega": "🗺️",
    "Lente Submersa": "🔭",
    "Coroa Invertida": "🔻",
    "Febre Afogada": "⚕️",
    "Gota Turva": "🫙",
    "Pulso Rubro": "🫀",
    "Peito do Colosso": "🗿",
    "Pedra-Lastro": "⛏️",
    "Chave Funda": "🏰",
    "Folha do Retorno": "📚",
    "Eco Contrário": "🌀",
    "Cinza Densa": "♨️",
    "Laço Morto": "🧵",
    "Marco Partido": "🪦",
    "Coágulo Rubro": "🩸",
    "Peso Fraturado": "⚓",
    "Leitura Avessa": "📜",
}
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


def consumable_emoji(name: str) -> str:
    """Poção de Cura usa ❤️‍🩹 em todo lugar (Fase B); os demais Consumíveis, 🧪."""
    return "❤️‍🩹" if name.startswith("Poção de Cura") else "🧪"
