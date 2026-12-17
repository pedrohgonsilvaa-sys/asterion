# ruff: noqa: E501
"""Narrações de variante e raridade das criaturas (v1.1), aprovadas pelo Pedro.

Cada texto fala "a criatura" e vale para qualquer criatura. O jogo sorteia 1 de 3 por
combate (sorteio estável pelo id do combate) e soma à narração de aparição normal.
Raridade Comum não tem texto. Fonte: narracoes_criaturas/NARRACOES_VARIANTES_E_RARIDADES_v1.md.
"""

VARIANT_NARRATIONS: dict[str, tuple[str, str, str]] = {
    "furious": (
        "Algo está errado com o olhar da criatura. Ela não mede o primeiro passo: avança com o corpo inteiro, como quem já decidiu que um dos dois não sai daqui.",
        "A criatura arranha o chão e solta um som rouco, mais fúria do que fome. Cada músculo dela treme, pronto para estourar.",
        "Espuma escura escorre da boca da criatura. Ela não recua, não rodeia, não espera. Vem direto, cega de raiva.",
    ),
    "agile": (
        "A criatura mal toca o chão. Num instante está à frente, no seguinte já mudou de lugar, e o seu olhar tem de correr para acompanhá-la.",
        "Passos leves, quase sem som. A criatura circula você em silêncio, sempre um pouco fora de alcance, procurando a brecha.",
        "Um vulto cruza a trilha rápido demais para os olhos. Quando para, a criatura já está de lado, esperando o seu erro.",
    ),
    "resistant": (
        "A criatura traz marcas de mil golpes antigos e nenhuma delas a fez ceder. Ela planta o corpo no chão como uma muralha viva.",
        "Couro grosso, cicatrizes duras, respiração lenta. A criatura nem se apressa: sabe que aguenta mais do que você bate.",
        "O corpo da criatura parece feito de pedra e cinza endurecida. Ela espera o primeiro golpe com calma, quase com desdém.",
    ),
    "hemorrhagic": (
        "Há um rastro vermelho atrás da criatura e feridas que nunca fecham. Mesmo assim ela avança, e o cheiro de sangue vem junto.",
        "A criatura sangra sem parar, e cada passo deixa uma poça escura na cinza. A dor parece alimentá-la.",
        "Cortes abertos cobrem o corpo da criatura. O sangue não coagula, e o ar em volta fica pesado de ferro.",
    ),
    "venomous": (
        "Um cheiro doce e azedo vem da criatura. As veias dela brilham num verde doentio, e a saliva queima o chão onde cai.",
        "A criatura chega envolta em um vapor fino. Tudo o que ela toca murcha, e até a cinza em volta escurece.",
        "Há gotas esverdeadas nas presas e garras da criatura. Um único arranhão dela e o veneno já corre.",
    ),
}

RARITY_NARRATIONS: dict[str, tuple[str, str, str]] = {
    "rare": (
        "Esta criatura não é como as outras que rondam o caminho. Há algo mais duro nos olhos dela, algo que já sobreviveu a muita coisa.",
        "A criatura se destaca da matilha, maior e mais atenta. Quem passa por aqui raramente a vê, e menos ainda a vê de novo.",
        "Uma criatura rara cruza o seu caminho. O ar muda quando ela chega, e a cinza parece se afastar.",
    ),
    "epic": (
        "O chão estremece com a criatura. Ela é grande demais para o lugar, e a sombra dela cobre a trilha antes de ela chegar.",
        "Os sons da cinza se calam quando a criatura aparece. Poucos viram algo assim e voltaram para contar.",
        "A criatura traz no corpo a marca de lendas pequenas, de lutas que viajantes só sussurram. Ela encara você como quem aceita o desafio.",
    ),
    "legendary": (
        "As histórias falavam disto e ninguém acreditava. A criatura que surge agora é a que as fogueiras lembram em voz baixa.",
        "O vento para. A criatura avança devagar, sem pressa e sem dúvida, como se o caminho sempre tivesse sido dela.",
        "Há nomes escritos para criaturas como esta, em cantos de muros esquecidos. Ela ergue a cabeça, e você entende por quê.",
    ),
    "mythic": (
        "Nada deveria existir assim. A criatura rompe a cinza como um erro do mundo, e até o céu parece recuar diante dela.",
        "O tempo hesita. A criatura é velha demais, grande demais, e carrega um peso que não pertence a este lugar. Poucos veem isso e vivem para descrever.",
        "Se os deuses ainda olham para Asterion, desviaram os olhos agora. A criatura mítica vem em silêncio, e o seu nome será lembrado, vença quem vencer.",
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
