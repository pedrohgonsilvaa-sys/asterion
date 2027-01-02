"""Descrições dos itens exibidas no detalhe (em itálico, logo abaixo do título).

A descrição da Adaga é a aprovada pelo autor (2026-11-28); as demais vêm dos moldes
da Fase C1 (2026-12-03). Os Consumíveis terminam dizendo o que fazem.
A descrição própria de cada item
(``equipment_texts``, por nome) tem prioridade sobre o texto por forma de arma ou por
posição; depois dela vem o ``lore`` gravado no item.
Runas, Materiais e Consumíveis aprovados vêm de ``approved_texts``.
"""

from __future__ import annotations

import re

from asterion.domain.approved_texts import CONSUMABLE_TEXTS, MATERIAL_TEXTS, RUNE_TEXTS
from asterion.domain.elixirs import ELIXIRS
from asterion.domain.equipment_texts import equipment_description as _own_equipment_text

__all__ = [
    "CONSUMABLE_DESCRIPTIONS",
    "consumable_text",
    "CONSUMABLE_DESCRIPTIONS_MARKED",
    "EQUIPMENT_SLOT_DESCRIPTIONS",
    "RUNE_DESCRIPTION",
    "WEAPON_FORM_DESCRIPTIONS",
    "consumable_origin",
    "equipment_description",
    "material_description",
    "rune_description",
]

WEAPON_FORM_DESCRIPTIONS = {
    "Adaga": (
        "Uma lâmina curta e leve, feita para golpes rápidos e precisos. Seu equilíbrio "
        "favorece movimentos ágeis em combate."
    ),
    "Adaga de Arremesso": (
        "Uma lâmina curta com o peso na ponta, feita para deixar a mão. Quem a usa resolve "
        "a luta antes que o inimigo chegue perto."
    ),
    "Espada": (
        "Aço reto, com o peso bem dividido entre o fio e o punho. É a arma de quem encara "
        "o inimigo de frente e responde a cada golpe com outro."
    ),
    "Machado": (
        "Uma lâmina larga presa a um cabo grosso, feita para abrir escudos e costelas. "
        "Cada golpe carrega o peso do aço e a vontade de quem não pretende recuar."
    ),
    "Martelo": (
        "Uma cabeça de ferro maciço que não corta, esmaga. Quando desce, a postura do "
        "inimigo cede junto com o osso."
    ),
    "Lança": (
        "Uma haste longa com ponta de ferro, feita para manter a ameaça a um passo de "
        "distância. Quem a empunha escolhe onde a luta começa."
    ),
    "Arco": (
        "Madeira curvada e corda tensa, silenciosas como a respiração de quem mira. Cada "
        "flecha pede calma; a pressa só acerta o vento."
    ),
    "Besta": (
        "Um mecanismo de trava firme que dispara virotes curtos e pesados. Não exige braço "
        "forte, só olho frio e o momento certo de soltar."
    ),
    "Cajado": (
        "Uma haste de madeira escura, polida pelas mãos de quem veio antes. Na ponta, o "
        "veio se fecha num nó onde a vontade se acumula, e quem sabe escutar sente o "
        "cajado responder antes do gesto."
    ),
    "Chakram": (
        "Um aro de aço com o fio voltado para fora, feito para girar no ar e voltar à mão. "
        "O corte vem de onde o inimigo não espera."
    ),
    "Lâmina Dupla": (
        "Duas lâminas presas a um mesmo punho, uma em cada ponta. Exigem ritmo: quem para "
        "no meio do movimento abre a própria guarda."
    ),
    "Alabarda": (
        "Uma haste longa que termina em lâmina de machado e gancho. Mantém o inimigo longe "
        "e, quando o alcança, o derruba."
    ),
    "Azagaia": (
        "Uma lança curta, equilibrada para o arremesso. Voa reta e rápida, e a ferida que "
        "deixa costuma ser a primeira de muitas."
    ),
    "Cetro": (
        "Uma haste curta e ornada, mais antiga que o nome de quem a forjou. Concentra a "
        "vontade como uma lente concentra a luz."
    ),
    "Orbe": (
        "Uma esfera de pedra polida que guarda um brilho fraco por dentro. Responde ao "
        "foco de quem a segura e se agita quando a concentração vacila."
    ),
    "Escudo": (
        "Madeira reforçada com ferro, marcada por golpes que não chegaram ao corpo. É a "
        "parede que você carrega quando não há outra."
    ),
}



EQUIPMENT_SLOT_DESCRIPTIONS = {
    "Cabeça": (
        "Uma proteção para a cabeça, feita para aguentar a pancada que você não viu "
        "chegar. Sob ela, o mundo fica mais estreito e mais seguro."
    ),
    "Torso": (
        "Uma peça que cobre o peito e as costas, onde os golpes mais pesados procuram "
        "abrigo. Pesa nos ombros, mas pesa menos que uma ferida aberta."
    ),
    "Mãos": (
        "Luvas grossas que firmam a empunhadura e guardam os dedos do fio alheio. Mãos "
        "protegidas não tremem quando a luta aperta."
    ),
    "Pés": (
        "Botas de sola grossa, feitas para estradas de pedra, lama e cinza. Quem tem os "
        "pés firmes não cai no primeiro empurrão."
    ),
    "Acessório": (
        "Um adorno pequeno, quase esquecido entre as roupas. Ainda assim, nos momentos que "
        "importam, ele pesa a seu favor."
    ),
    "Artefato": (
        "Um objeto antigo que guarda uma força própria, morna ao toque. Ninguém sabe ao "
        "certo quem o fez, só que ele ainda não terminou o que começou."
    ),
}



# De onde o item vem, no fim da descrição (decisão do autor, 2026-12-22: sem linha própria).
# Frase de origem no fim da narração (textos aprovados pelo autor em 2026-12-26).
_ORIGIN_PHRASES = {
    "tdo": "Na fuligem que não sai, ainda se reconhecem as Terras do Ocaso.",
    "vde": "O musgo nas frestas veio dos Vales dos Enforcados e não quer ir embora.",
    "nareth": "A poeira presa nos cantos é dos ventos longos das Planícies de Nareth.",
    "varzeas": "A mancha escura lembra as águas das Várzeas Carmesins.",
    "altos": "O frio que não passa é o da pedra dos Altos Cinéreos.",
    "confins": "A névoa dos Confins do Véu parece nunca ter largado o que saiu de lá.",
    "veu": "Algo da Ruptura do Véu ainda treme por dentro.",
    "vigilia": "O desgaste conta as lutas da Arena.",
    "estandarte": "A marca gravada é a de quem luta sob um estandarte de Guilda.",
    "vigia": "Ainda guarda a vigília do Vigia do Poente, que você encerrou.",
    "matriarca": "Ainda guarda a teimosia da Matriarca, que você venceu nos Vales.",
    "arconte": "Ainda guarda a mira do Arconte, que você venceu em Nareth.",
    "matriz": "Ainda pulsa como a Matriz, que você calou nas Várzeas.",
    "colosso": "Ainda carrega o peso do Colosso, que você derrubou nos Altos.",
    "regente": "Ainda espera a ordem do Regente, que você venceu nos Confins.",
}
_FLAGELO_PHRASE = "Ainda guarda o rastro do Flagelo de onde foi arrancado."
_DUNGEON_PHRASE = "Saiu da escuridão das Masmorras."
_REGION_KEYS = ("tdo", "vde", "nareth", "varzeas", "altos", "confins")


def _equipment_origin(name: str | None, template_id: str | None) -> str | None:
    from asterion.domain.flagelo_catalog import TEMPLATES_BY_ID
    from asterion.domain.professions import RECIPE_BY_ID
    from asterion.domain.regional_equipment import content_template, regional_template

    if (template := regional_template(template_id)) is not None:
        return _ORIGIN_PHRASES[template.region_key]
    if (piece := content_template(template_id)) is not None:
        return _ORIGIN_PHRASES.get(piece.region_key, _DUNGEON_PHRASE)  # set de Masmorra
    if TEMPLATES_BY_ID.get(template_id or "") is not None:
        return _FLAGELO_PHRASE
    if any(
        recipe.unlock_id and recipe.output_kind == "equipment" and recipe.output_name == name
        for recipe in RECIPE_BY_ID.values()
    ):
        return _DUNGEON_PHRASE
    return None


def equipment_description(name: str | None, template_id: str | None = None) -> str | None:
    """Texto próprio do Equipamento e, no fim, de onde ele vem.

    Peça regional sem texto próprio usa o texto da forma da arma ou da posição. ``None``
    quando não há texto próprio nem origem conhecida.
    """
    from asterion.domain.flagelo_catalog import TEMPLATES_BY_ID
    from asterion.domain.regional_equipment import content_template, regional_template
    from asterion.domain.weapon_metadata import weapon_definition

    plain = re.sub(r"\s\+\d+$", "", name.strip()) if name else None
    text = _own_equipment_text(plain, template_id)
    template = (
        regional_template(template_id)
        or content_template(template_id)
        or TEMPLATES_BY_ID.get(template_id or "")
    )
    if template is not None:
        text = _own_equipment_text(template.source_name, template_id) or text
        if text is None:
            weapon_type_id = getattr(template, "weapon_type_id", None)
            text = (
                WEAPON_FORM_DESCRIPTIONS.get(weapon_definition(weapon_type_id).form_label)
                if weapon_type_id
                else EQUIPMENT_SLOT_DESCRIPTIONS.get(template.slot)
            )
    if text is None:
        return None
    origin = _equipment_origin(plain, template_id)
    return f"{text} {origin}" if origin else text


def consumable_origin(consumable_id: str | None) -> str | None:
    """Região de onde vem o Consumível."""
    from asterion.domain.consumables import definition
    from asterion.domain.regional_equipment import REGION_KEY_BY_DISPLAY

    item = definition(consumable_id or "")
    region_key = REGION_KEY_BY_DISPLAY.get(item.region or "") if item else None
    if item is None or region_key is None:
        return None
    return _ORIGIN_PHRASES[region_key]


# Textos aprovados pelo autor (família → descrição); o emoji vem de ``item_names``.
CONSUMABLE_DESCRIPTIONS_MARKED = {
    family: description for family, (_, description) in CONSUMABLE_TEXTS.items()
}
# Misturas, óleos, arremessáveis e melhorias (etapa 2, 2026-12-28). Os números entre chaves vêm
# do próprio item, em ``consumable_text``.
MIXTURE_TEXTS = {
    "blood_stone": "Sangue de bicho e pó de pedra, batidos até virarem uma coisa só. Desce "
    "pesado e assenta no peito como lastro. A ferida fecha por baixo da casca. Em combate, "
    "**recupera {heal} do seu HP Máximo e cria uma Barreira de {barrier} por 2 turnos**.",
    "dew": "Água colhida antes do sol, guardada no escuro. Não cura de uma vez: trabalha "
    "devagar, gole a gole, enquanto você ainda luta. Em combate, **recupera {regeneration} do "
    "seu HP Máximo por turno, durante 3 turnos**.",
    "wind": "Cheira a chuva chegando. Os pés quase não tocam o chão. Em combate, **aumenta sua "
    "AGI em {first} e sua Esquiva em {second} por 3 turnos**. Só uma mistura de atributo age "
    "por vez: a nova tira a antiga.",
    "gaze": "Arde nos olhos e depois tudo fica nítido. Em combate, **aumenta seu Crítico e sua "
    "Precisão em {first} por 3 turnos**. Só uma mistura de atributo age por vez: a nova tira a "
    "antiga.",
    "wall": "Pesa no estômago como pedra assentada. Em combate, **aumenta seu Bloqueio em "
    "{first} e sua DEF em {second} por 3 turnos**. Só uma mistura de atributo age por vez: a "
    "nova tira a antiga.",
    "colossus": "Grossa e morna, como se a pele ganhasse outra por cima. Em combate, **cria uma "
    "Barreira de {barrier} do HP Máximo por 3 turnos**.",
    "war": "Quem bebe isto não treme. A mão fica firme e o corpo aprende a receber o golpe sem "
    "recuar. Em combate, **aumenta seu ATQ e sua DEF em {attack} por 3 turnos**. Só uma mistura "
    "de ataque ou defesa age por vez: a nova tira a antiga.",
    "purity": "Transparente como vidro lavado. Leva embora o mal e fica de guarda na porta por "
    "onde ele entrou. Em combate, **remove de você 1 efeito negativo escolhido, inteiro, e "
    "impede que o mesmo tipo volte por 3 turnos**.",
    "fury": "Vermelho-escuro, morno mesmo no inverno. O medo some, e com ele o cuidado. Em "
    "combate, **aumenta seu ATQ em {attack} e reduz sua DEF em 15%, por 3 turnos**. Só uma "
    "mistura de ataque ou defesa age por vez: a nova tira a antiga.",
    "last_breath": "Um gole só, para a hora em que não há outra. Os velhos dizem que ele não dá "
    "vida: pega emprestada. Em combate, **recupera {heal} do seu HP Máximo**. Só pode ser "
    "bebido com menos de 30% do HP.",
    "grand": "Duas misturas no mesmo vidro, sem que uma estrague a outra. Poucas mãos em Asterion "
    "conseguem. Em combate, **faz de uma vez o que as duas fazem, cada uma com 75% da força**: "
    "{parts}. Só cabe 1 no Cinto.",
    "oil": "Óleo grosso, passado na lâmina, na ponta ou no punho antes do golpe. O que ele "
    "carrega entra junto com o ferro. Em combate, **seus próximos 3 golpes que acertarem "
    "aplicam, cada um, 1 Acúmulo de {dot}**. Um óleo novo tira o antigo.",
    "bomb": "Vidro fino, feito para quebrar. O que está dentro não gosta de ficar preso. Em "
    "combate, você joga em 1 inimigo: **causa 50% do seu ATQ e aplica 2 Acúmulos de {dot}**.",
    "guard_break": "Um pó que corrói costuras, fivelas e juntas. A defesa continua ali, mas já "
    "não segura. Em combate, **reduz a DEF de 1 inimigo em 15% por 3 turnos**. Em Chefes, vale "
    "metade.",
    "blinding_ash": "Cinza fina, soprada nos olhos. O inimigo ainda bate, só não sabe bem onde. "
    "Em combate, **reduz o ATQ de 1 inimigo em 12% por 3 turnos**. Em Chefes, vale metade.",
    "hunt_oil": "Gordura escura que deixa a lâmina pesada contra couro grosso. Em combate, "
    "**os próximos 3 golpes causam 15% mais dano em Elite e Chefe**.",
    "duel": "Um gole amargo que os duelistas tomam antes de cruzar o ferro. Entre jogadores, "
    "**reduz o dano sofrido em 10% por 3 turnos**.",
    "gag": "Um frasco de pó grosso que fecha a garganta e prende as mãos no cinto. Entre "
    "jogadores, **o rival fica sem usar frascos por 2 turnos**.",
    "belt_upgrade": "Vidro temperado, fivela nova e uma tira de couro que aguenta o peso. Preso "
    "ao Cinto, não sai mais. Fora de combate, **abre o {step}º espaço do seu Cinto, para "
    "sempre**. Os espaços abrem em ordem.",
    "vigor_upgrade": "Um odre de couro curtido, com marcas riscadas para medir o gole. Quem "
    "sabe a medida bebe mais sem passar mal. Fora de combate, **permite {step} Poções de Vigor "
    "por dia, para sempre**. As melhorias abrem em ordem.",
}
DOT_NAMES = {"bleed": "Sangramento", "poison": "Veneno", "burn": "Queimadura"}
# Mesmo texto sem as marcas ``**`` (telas que não destacam o efeito).
CONSUMABLE_DESCRIPTIONS = {
    family: description.replace("**", "")
    for family, description in CONSUMABLE_DESCRIPTIONS_MARKED.items()
}


_PART_TEXTS = {
    "blood_stone": "recupera {heal} do HP Máximo com Barreira de {barrier} por 2 turnos",
    "dew": "recupera {regeneration} do HP Máximo por turno, durante 3 turnos",
    "war": "aumenta ATQ e DEF em {attack} por 3 turnos",
    "colossus": "cria uma Barreira de {barrier} do HP Máximo por 3 turnos",
    "wind": "aumenta AGI em {first} e Esquiva em {second} por 3 turnos",
    "gaze": "aumenta Crítico e Precisão em {first} por 3 turnos",
    "wall": "aumenta Bloqueio em {first} e DEF em {second} por 3 turnos",
    "purity": "remove 1 efeito negativo e impede o mesmo tipo por {turns} turnos",
    "fury": "aumenta o ATQ em {attack} e reduz a DEF em {defense} por 3 turnos",
    "last_breath": "recupera {heal} do HP Máximo, só abaixo de 30% do HP",
}


def _buff_texts(item) -> tuple[str, str]:
    """Os dois valores das misturas do Vento, do Olhar e da Muralha, já com ``%``."""
    from asterion.domain.consumables import percent

    values = [percent(value / 100 if points else value) for _, value, points in item.stat_buffs]
    return tuple((values + ["", ""])[:2])


def _part_text(part) -> str:
    from asterion.domain.consumables import percent

    first, second = _buff_texts(part)
    return _PART_TEXTS[part.family.value].format(
        first=first,
        second=second,
        heal=percent(part.heal_fraction),
        barrier=percent(part.barrier_fraction),
        regeneration=percent(part.regeneration_fraction),
        attack=percent(part.attack_bonus),
        defense=percent(-part.defense_change),
        turns=part.mixture_turns,
    )


_ELIXIR_FLAVOR = {
    "attack": "O gosto é de ferro, e o braço chega mais pesado no golpe.",
    "defense": "Desce grosso como barro, e a pele parece aguentar mais.",
    "hp": "Um calor demorado se espalha pelo peito e fica.",
    "agility": "As pernas ficam leves, como se o chão empurrasse.",
    "crit": "A vista encontra a fresta antes de a mão decidir.",
    "per": "O tremor some, e o alvo fica parado tempo bastante.",
    "evasion": "O corpo começa a sair do caminho antes do aviso.",
    "block": "Os ombros endurecem e o escudo sobe sozinho.",
}


def _elixir_text(elixir) -> str:
    value = f"{format(elixir.value.normalize(), 'f').replace('.', ',')}%"
    return (
        f"{_ELIXIR_FLAVOR[elixir.stat]} Aumenta o **{elixir.label} em {value}** por "
        "**1 hora**, metade contra jogadores."
    )


def consumable_text(consumable_id: str | None, *, marked: bool = False) -> str | None:
    """Descrição aprovada da família com os valores do próprio item (a força vem do Grau).

    ``marked`` mantém as marcas ``**`` do efeito, para as telas que o destacam.
    """
    from asterion.domain.consumables import ConsumableFamily, definition, percent

    item = definition(consumable_id or "")
    if item is None:
        return None
    if item.family is ConsumableFamily.ELIXIR:
        text = _elixir_text(ELIXIRS[item.id])
        return text if marked else text.replace("**", "")
    if item.family.value in MIXTURE_TEXTS:
        first, second = _buff_texts(item)
        text = MIXTURE_TEXTS[item.family.value].format(
            first=first,
            second=second,
            heal=percent(item.heal_fraction),
            barrier=percent(item.barrier_fraction),
            regeneration=percent(item.regeneration_fraction),
            attack=percent(item.attack_bonus),
            dot=DOT_NAMES.get(item.dot_kind or "", ""),
            step=item.step,
            parts="; ".join(_part_text(part) for part in item.parts),
        )
        return text if marked else text.replace("**", "")
    text = CONSUMABLE_DESCRIPTIONS_MARKED.get(item.family.value)
    if text is None:
        return None
    if item.family is ConsumableFamily.HEALING:
        text = text.replace("22%", percent(item.heal_fraction))
    elif item.family in {ConsumableFamily.PURIFICATION, ConsumableFamily.ANTIDOTE}:
        text = text.replace("10%", percent(item.heal_fraction))
    elif item.family is ConsumableFamily.PROTECTION:
        text = text.replace("20%", percent(item.barrier_fraction))
    elif item.family is ConsumableFamily.DISPELLER and item.dispel_count > 1:
        text = text.replace(
            "remove 1 efeito positivo removível de 1 inimigo",
            f"remove até {item.dispel_count} efeitos positivos removíveis de 1 inimigo",
        )
    elif item.family is ConsumableFamily.WARDING and item.ward_charges > 1:
        text = text.replace(
            "bloqueia 1 efeito negativo removível que tentaria atingir você",
            f"bloqueia os {item.ward_charges} primeiros efeitos negativos removíveis que "
            "tentariam atingir você",
        )
    return text if marked else text.replace("**", "")


# Descrição genérica: só para Runa sem texto próprio.
RUNE_DESCRIPTION = (
    "Um fragmento gravado com símbolos antigos, feito para ser encaixado em equipamentos. "
    "Sua marca reforça o objeto que a recebe."
)


ENCHANTMENT_DESCRIPTION = (
    "Uma marca de ofício gravada para ser aplicada a um equipamento. Cada peça aceita só 1 "
    "Encantamento: um novo substitui e destrói o anterior."
)


# v3.0: o Encantamento ganha uma descrição pelo atributo que reforça, com a regra ao fim.
_ENCHANTMENT_RULE = "Cada peça aceita só 1 Encantamento: um novo substitui e destrói o anterior."
ENCHANTMENT_ATTRIBUTE_TEXTS = {
    "ATQ": (
        "Uma marca de ofício gravada no gume da peça, que afia o golpe de quem a empunha e faz cada ferida pesar mais."  # noqa: E501
    ),  # noqa: E501
    "DEF": (
        "Uma marca de ofício gravada na face da peça, que endurece o que a cobre e faz o corpo ceder menos ao que o atinge."  # noqa: E501
    ),  # noqa: E501
    "AGI": (
        "Uma marca de ofício gravada nas juntas da peça, que aliviam o passo de quem a veste e adiantam o primeiro movimento."  # noqa: E501
    ),  # noqa: E501
    "PER": (
        "Uma marca de ofício gravada onde a vista alcança, que firma a mira de quem a porta e leva o golpe ao ponto fraco."  # noqa: E501
    ),  # noqa: E501
    "CRIT": (
        "Uma marca de ofício gravada no fio da peça, que guarda o instante certo e faz o golpe cair onde o dano é maior."  # noqa: E501
    ),  # noqa: E501
    "HP": (
        "Uma marca de ofício gravada junto ao corpo, que reforça a reserva de vida de quem a veste e adia o fim."  # noqa: E501
    ),  # noqa: E501
    "Esquiva": (
        "Uma marca de ofício gravada na borda da peça, que torna o corpo mais difícil de alcançar e faz o golpe errar o alvo."  # noqa: E501
    ),  # noqa: E501
    "Bloqueio": (
        "Uma marca de ofício gravada na guarda da peça, que firma o braço de quem a segura e faz o golpe morrer no escudo."  # noqa: E501
    ),  # noqa: E501
}


def enchantment_description(name: str | None) -> str:
    """Descrição do Encantamento pelo atributo da família, mais a regra de 1 por peça."""
    from asterion.domain.equipment_modifications import ENCHANTMENT_FAMILIES
    from asterion.domain.special_components import BY_FAMILY

    if name in BY_FAMILY:
        return f"{BY_FAMILY[name].text} {_ENCHANTMENT_RULE}"
    attribute = ENCHANTMENT_FAMILIES.get(name or "")
    text = ENCHANTMENT_ATTRIBUTE_TEXTS.get(attribute or "")
    description = f"{text} {_ENCHANTMENT_RULE}" if text else ENCHANTMENT_DESCRIPTION
    origin = _enchantment_origin(name)
    return f"{description} {origin}" if origin else description


def _enchantment_origin(name: str | None) -> str | None:
    from asterion.domain.professions import RECIPE_BY_ID

    for recipe in RECIPE_BY_ID.values():
        if recipe.output_kind == "enchantment" and recipe.name == name:
            return _ORIGIN_PHRASES[_REGION_KEYS[recipe.grade - 1]]
    return None



RECIPE_ITEM_DESCRIPTION = (
    "Um registro de ofício, escrito por quem já sabia fazer. Ao usar, você aprende a Receita "
    "e o registro se desfaz. Antes disso, ele pode ser vendido ou trocado."
)


DOUBLE_RUNE_DESCRIPTION = (
    "Duas Runas fundidas num só banho, sem que uma apague a outra. Só um Artífice no fim do "
    "ofício consegue. A primeira age por inteiro; a segunda, pela metade."
)


def rune_description(name: str | None) -> str:
    """Descrição própria da Runa pelo nome exibido; sem texto próprio, a genérica."""
    if name:
        from asterion.domain.item_names import display_name, is_enchantment_name

        if is_enchantment_name(name):
            return enchantment_description(name)
        from asterion.domain.recipe_items import is_recipe_item_title
        from asterion.domain.special_components import BY_TITLE

        if name in BY_TITLE:
            return BY_TITLE[name].text

        if is_recipe_item_title(name):
            return RECIPE_ITEM_DESCRIPTION

        first, _, second = name.partition(" e ")
        if second and first in RUNE_TEXTS and second in RUNE_TEXTS:
            return DOUBLE_RUNE_DESCRIPTION
        entry = RUNE_TEXTS.get(display_name(name))
        if entry is not None:
            return entry[1]
    return RUNE_DESCRIPTION


# Famílias de Material, na ordem em que o prefixo do nome é testado.
_MATERIAL_FAMILIES: tuple[tuple[str, str], ...] = (
    (
        "fragmento_aprimoramento",
        "Uma lasca de poder condensado, usada para reforçar equipamentos durante o "
        "Aprimoramento.",
    ),
    (
        "catalisador_elite",
        "Um componente raro, extraído de criaturas formidáveis. Serve de catalisador em "
        "trabalhos de Forja avançados.",
    ),
    (
        "nucleo_",
        "Um núcleo denso, retirado de um adversário poderoso. Guarda a energia que mantinha "
        "a criatura de pé.",
    ),
    (
        "ferro_",
        "Um ferro bruto, marcado pelo ambiente de onde foi recolhido. Ainda serve para "
        "trabalhos de forja.",
    ),
    (
        "bronze_",
        "Um bronze resistente, recolhido de estruturas antigas. Pode ser fundido para "
        "trabalhos de forja.",
    ),
    (
        "couro_",
        "Um couro curtido pelo uso e pelo tempo. Conserva resistência suficiente para "
        "trabalhos de couro.",
    ),
    (
        "erva_",
        "Uma erva colhida em terrenos difíceis. Seus usos vão do preparo de remédios ao "
        "ofício de alquimia.",
    ),
    (
        "musgo_",
        "Um musgo recolhido em locais úmidos e sombrios. Serve de base para preparos de "
        "alquimia.",
    ),
    (
        "liquen_",
        "Um líquen áspero, arrancado das pedras. Pode ser aproveitado em preparos de "
        "alquimia.",
    ),
    (
        "junco_",
        "Um junco fibroso, colhido em terrenos encharcados. Serve a diferentes trabalhos "
        "artesanais.",
    ),
    (
        "fibra_",
        "Uma fibra resistente e flexível, útil em trabalhos que pedem amarração e "
        "firmeza.",
    ),
    (
        "resina_",
        "Uma resina espessa, colhida de plantas retorcidas. Pode ser usada em preparos e "
        "acabamentos.",
    ),
    (
        "soro_",
        "Um líquido espesso, guardado há muito tempo. Pode ser aproveitado em preparos de "
        "alquimia.",
    ),
    (
        "coagulo_",
        "Um coágulo endurecido de coloração escura. Serve de ingrediente em preparos de "
        "alquimia.",
    ),
    (
        "cinza_",
        "Uma cinza fina, recolhida de terrenos marcados pelo fogo e pela pedra. Serve a "
        "diferentes ofícios.",
    ),
    (
        "po_",
        "Um pó fino, recolhido de ruínas e estruturas antigas. Pode ser aproveitado em "
        "trabalhos de ofício.",
    ),
    (
        "residuo_",
        "Um resíduo condensado das forças que atravessam as regiões de Asterion.",
    ),
    (
        "peso_",
        "Uma peça pesada de metal, marcada por rachaduras. Ainda pode ser reaproveitada em "
        "trabalhos de forja.",
    ),
    (
        "marco_",
        "Um fragmento de marco antigo, desgastado pelo tempo. Guarda ainda parte da "
        "estrutura original.",
    ),
    (
        "fragmento_",
        "Um fragmento recolhido durante a jornada. Seu uso depende do ofício de quem o "
        "examina.",
    ),
)


def material_description(key: str) -> str | None:
    """Descrição do Material: a própria (aprovada) primeiro, depois a da família."""
    if (entry := MATERIAL_TEXTS.get(key)) is not None:
        return entry[2]
    stem = key.rsplit(".", 1)[-1]
    return next((text for prefix, text in _MATERIAL_FAMILIES if stem.startswith(prefix)), None)
