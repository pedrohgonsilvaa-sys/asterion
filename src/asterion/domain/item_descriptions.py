"""Descrições dos itens exibidas no detalhe (em itálico, logo abaixo do título).

A descrição da Adaga é a aprovada pelo autor (2026-11-28); as demais vêm dos moldes
da Fase C1 (2026-12-03). Os Consumíveis terminam dizendo o que fazem.
Uma descrição própria do item (``lore``)
sempre tem prioridade sobre estas.
"""

from __future__ import annotations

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
    "Maça": (
        "Ferro reforçado com rebites, feito para amassar armaduras por dentro. Mesmo "
        "protegido, quem recebe a pancada sente o eco dela nos ossos."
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



CONSUMABLE_DESCRIPTIONS = {
    "healing": (
        "Um frasco de vidro grosso, selado com cera escura. O líquido é vermelho e "
        "espesso, cheira a ferro e erva amarga; desce queimando e, por um instante, a "
        "carne aberta lembra como se fechar. Recupera 22% do seu HP Máximo."
    ),
    "purification": (
        "Uma essência clara que dissolve males que ainda se agarram ao corpo. Limpa o "
        "organismo de maldições passageiras. Remove 1 efeito negativo de você."
    ),
    "antidote": (
        "Um preparo amargo que combate venenos e queimaduras persistentes. Interrompe o "
        "mal antes que ele consuma quem o sofre. Remove 1 efeito de dano contínuo (Veneno, "
        "Sangramento ou Queimadura) de você."
    ),
    "vigor": (
        "Uma infusão forte que devolve fôlego a quem já cansou de caminhar. Renova a "
        "disposição para a jornada. Recupera 25% do seu Vigor máximo; só pode ser usado "
        "fora de combate e com o Vigor abaixo da metade."
    ),
    "protection": (
        "Um tônico que endurece o corpo por instantes, formando uma camada de proteção "
        "contra o próximo golpe. Cria em você uma Barreira de 12% do seu HP Máximo por 2 "
        "turnos."
    ),
    "dispeller": (
        "Um pó volátil lançado contra o inimigo, capaz de desfazer proteções e "
        "fortalecimentos que ele sustenta. Remove 1 efeito positivo removível do inimigo; "
        "se o efeito acumular, ele perde 1 Acúmulo."
    ),
    "warding": (
        "Um amuleto de uso único que guarda o portador contra a primeira influência hostil "
        "que o alcançar. Por 2 turnos, bloqueia o primeiro efeito negativo removível que "
        "tentar atingir você; o dano do golpe continua normalmente."
    ),
}



RUNE_DESCRIPTION = (
    "Um fragmento gravado com símbolos antigos, feito para ser encaixado em equipamentos. "
    "Sua marca reforça o objeto que a recebe."
)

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
    """Descrição por família do Material (``material.<região>.<nome>``)."""
    stem = key.rsplit(".", 1)[-1]
    return next((text for prefix, text in _MATERIAL_FAMILIES if stem.startswith(prefix)), None)
