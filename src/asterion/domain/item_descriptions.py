"""Descrições dos itens exibidas no detalhe (em itálico, logo abaixo do título).

A descrição da Adaga é a aprovada pelo autor (2026-11-28); as demais vêm dos moldes
da Fase C1 (2026-12-03). Os Consumíveis terminam dizendo o que fazem.
A descrição própria de cada item
(``equipment_texts``, por nome) tem prioridade sobre o texto por forma de arma ou por
posição; depois dela vem o ``lore`` gravado no item.
Runas, Materiais e Consumíveis aprovados vêm de ``approved_texts``.
"""

from __future__ import annotations

from asterion.domain.approved_texts import CONSUMABLE_TEXTS, MATERIAL_TEXTS, RUNE_TEXTS
from asterion.domain.equipment_texts import equipment_description

__all__ = [
    "CONSUMABLE_DESCRIPTIONS",
    "CONSUMABLE_DESCRIPTIONS_MARKED",
    "EQUIPMENT_SLOT_DESCRIPTIONS",
    "RUNE_DESCRIPTION",
    "WEAPON_FORM_DESCRIPTIONS",
    "equipment_description",
    "material_description",
    "rune_description",
]

WEAPON_FORM_DESCRIPTIONS = {
    "Adaga": (
        "Uma lâmina curta e leve, feita para golpes rápidos e precisos. Seu equilíbrio "
        "favorece movimentos ágeis em combate."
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



# Textos aprovados pelo autor (família → descrição); o emoji vem de ``item_names``.
CONSUMABLE_DESCRIPTIONS_MARKED = {
    family: description for family, (_, description) in CONSUMABLE_TEXTS.items()
}
# Mesmo texto sem as marcas ``**`` (telas que não destacam o efeito).
CONSUMABLE_DESCRIPTIONS = {
    family: description.replace("**", "")
    for family, description in CONSUMABLE_DESCRIPTIONS_MARKED.items()
}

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

    attribute = ENCHANTMENT_FAMILIES.get(name or "")
    text = ENCHANTMENT_ATTRIBUTE_TEXTS.get(attribute or "")
    return f"{text} {_ENCHANTMENT_RULE}" if text else ENCHANTMENT_DESCRIPTION


RECIPE_ITEM_DESCRIPTION = (
    "Um registro de ofício, escrito por quem já sabia fazer. Ao usar, você aprende a Receita "
    "e o registro se desfaz. Antes disso, ele pode ser vendido ou trocado."
)


def rune_description(name: str | None) -> str:
    """Descrição própria da Runa pelo nome exibido; sem texto próprio, a genérica."""
    if name:
        from asterion.domain.item_names import display_name, is_enchantment_name

        if is_enchantment_name(name):
            return enchantment_description(name)
        from asterion.domain.recipe_items import is_recipe_item_title

        if is_recipe_item_title(name):
            return RECIPE_ITEM_DESCRIPTION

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
