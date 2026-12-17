# ruff: noqa: E501
"""Narrações de variante e raridade das criaturas (v1.1), aprovadas pelo Pedro.

Cada texto fala "a criatura" e vale para qualquer criatura. O jogo sorteia 1 de 3 por
combate (sorteio estável pelo id do combate) e junta à narração de aparição no mesmo parágrafo (v1.x: um parágrafo só, sem rótulo).
Raridade Comum não tem texto. Fonte: narracoes_criaturas/NARRACOES_VARIANTES_E_RARIDADES_v1.md.
"""

VARIANT_NARRATIONS: dict[str, tuple[str, str, str]] = {
    "furious": (
        "Algo está errado no olhar da criatura: ela avança cega de fúria.",
        "A criatura arranha o chão, rouca, tremendo de raiva.",
        "Espuma escura escorre da boca dela, e ela não recua.",
    ),
    "agile": (
        "A criatura mal toca o chão, rápida demais para os olhos.",
        "Ela circula em silêncio, sempre um pouco fora de alcance.",
        "Um vulto veloz muda de lugar antes que você pisque.",
    ),
    "resistant": (
        "Marcas de mil golpes cobrem a criatura, e nenhuma a fez ceder.",
        "Couro grosso e cicatrizes duras: ela aguenta mais do que você bate.",
        "O corpo dela parece pedra e cinza endurecida.",
    ),
    "hemorrhagic": (
        "Feridas que nunca fecham deixam um rastro vermelho atrás dela.",
        "A criatura sangra sem parar, e a dor parece alimentá-la.",
        "O ar em volta pesa com cheiro de ferro e sangue.",
    ),
    "venomous": (
        "Um veneno verde escorre das presas dela e queima o chão.",
        "Tudo o que a criatura toca murcha, e a cinza escurece.",
        "As garras dela brilham em verde: um arranhão e o veneno corre.",
    ),
}

RARITY_NARRATIONS: dict[str, tuple[str, str, str]] = {
    "rare": (
        "Há algo mais duro nela, de quem já sobreviveu a muita coisa.",
        "Maior e mais atenta, ela se destaca das outras.",
        "O ar muda quando ela chega, e a cinza parece se afastar.",
    ),
    "epic": (
        "O chão estremece, e a sombra dela cobre a trilha antes de ela chegar.",
        "Os sons da cinza se calam: poucos viram algo assim e voltaram.",
        "Traz a marca de lutas que viajantes só sussurram.",
    ),
    "legendary": (
        "É a criatura que as fogueiras lembram em voz baixa.",
        "O vento para, e ela avança como se o caminho sempre fosse dela.",
        "Há nomes escritos para criaturas como esta, em muros esquecidos.",
    ),
    "mythic": (
        "Nada deveria existir assim, e até o céu parece recuar.",
        "O tempo hesita diante de um peso que não pertence a este lugar.",
        "Se os deuses ainda olham para Asterion, desviaram os olhos agora.",
    ),
}


def creature_trait_narrations(variant: str | None, rarity: str | None, seed: int) -> list[str]:
    """Textos extras da luta: primeiro a variante, depois a raridade."""
    lines: list[str] = []
    for table, key, shift in ((VARIANT_NARRATIONS, variant, 8), (RARITY_NARRATIONS, rarity, 16)):
        options = table.get(key or "")
        if options:
            lines.append(options[(seed >> shift) % len(options)])
    return lines
