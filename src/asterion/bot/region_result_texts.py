"""Narrações do Desbravar e do encontro PvPvE nas Regiões 2 a 6.

As Terras do Ocaso têm as suas em ``road_ui`` e ``pvpve_ui``, cheias de cinza e fuligem. Aqui
cada Região usa o próprio chão, conforme Ambientes, Locais e Masmorras v1.0.
"""

from __future__ import annotations

REGIONAL_PLACE_EMOJI = {
    "Garganta dos Laços": "🪢",
    "Mata Suspensa": "🌳",
    "Baixios Enredados": "🌿",
    "Claustro das Raízes": "🏚️",
    "Campinas do Meridiano": "🌾",
    "Canais Secos": "🪨",
    "Campos Invertidos": "🧭",
    "Observatório do Eixo": "🏛️",
    "Diques Rubros": "🌊",
    "Brejos do Pulso": "🫧",
    "Hortos Hemaris": "🌺",
    "Galerias de Transferência": "🏺",
    "Escarpa da Cinza": "⛰️",
    "Pontes de Fuligem": "🌉",
    "Pedreiras Suspensas": "⛏️",
    "Bastilha de Carga": "🏰",
    "Marcha Nebulosa": "🌫️",
    "Estradas Ausentes": "🛤️",
    "Fraturas do Limiar": "🌀",
    "Nó Central": "🕸️",
}

# Mesmo molde do Ocaso: lugar, ação e um sinal de que algo vem aí. A última frase não diz se
# é outro aventureiro ou uma criatura.
REGIONAL_SEARCH_TEXTS: dict[str, tuple[str, ...]] = {
    "Garganta dos Laços": (
        "Na Garganta dos Laços, a estrada se espreme entre paredões, e raízes grossas cruzam de "
        "um lado ao outro, bem acima da sua cabeça."
        "\n\nVocê testa uma corda presa na pedra, puxa duas vezes e sente a fibra ranger. Alguém "
        "a amarrou há pouco tempo. O nó ainda está úmido."
        "\n\nA corda estica sozinha na sua mão. Do outro lado, algo puxou de volta.",
    ),
    "Mata Suspensa": (
        "A Mata Suspensa cresce entre pedras que as raízes ergueram do chão. A luz chega aos "
        "pedaços, e as passarelas antigas balançam sem vento."
        "\n\nVocê sobe num tronco caído e avança agachado, afastando folhas largas com o "
        "antebraço. Para no meio, prende a respiração e escuta a água pingar lá embaixo."
        "\n\nUma passarela range acima de você. Os pingos param por um instante.",
    ),
    "Baixios Enredados": (
        "Nos Baixios Enredados, a lama esconde canais fundos sob uma pele de folhas. Cada passo "
        "precisa ser negociado com o chão."
        "\n\nVocê enfia um galho na água para medir o fundo, erra, tenta mais adiante. A bota "
        "afunda até o tornozelo e sai com um estalo longo."
        "\n\nPouco além, outro estalo responde. Bolhas sobem em linha, vindo na sua direção.",
    ),
    "Claustro das Raízes": (
        "As paredes do Claustro das Raízes ainda estão de pé porque as raízes não deixam que "
        "caiam. Elas entram por janelas e saem por altares."
        "\n\nVocê passa os dedos por uma inscrição gasta e limpa o musgo com a unha. Falta metade "
        "das palavras. Encosta o ouvido na pedra, sem saber bem por quê."
        "\n\nLá dentro, alguma coisa raspa. E então raspa deste lado.",
    ),
    "Campinas do Meridiano": (
        "Nas Campinas do Meridiano, o capim alto se deita para o mesmo lado, e os marcos de pedra "
        "somem ao longe numa linha reta demais."
        "\n\nVocê conta os passos entre dois marcos, erra a conta e volta ao primeiro. Agacha, "
        "arranca um punhado de capim e deixa o vento dizer a direção."
        "\n\nO vento vem do sul. Uma faixa de capim, adiante, se dobra para o norte.",
    ),
    "Canais Secos": (
        "As valas dos Canais Secos são mais fundas do que parecem de cima. O leito rachado guarda "
        "o calor do dia, e as comportas pendem abertas."
        "\n\nVocê desce apoiando as costas na parede de pedra e segue pelo fundo, devagar, "
        "tocando as marcas antigas da água. Um punhado de terra escorre atrás de você."
        "\n\nVocê não encostou naquele lado. A terra continua caindo.",
    ),
    "Campos Invertidos": (
        "Nos Campos Invertidos, um declive que devia descer cansa as pernas como subida, e dois "
        "marcos apontam para direções que não combinam."
        "\n\nVocê crava uma estaca, anda vinte passos e olha para trás. Ela está à esquerda de "
        "onde deveria. Volta, confere, anda de novo."
        "\n\nDesta vez há duas marcas no chão ao lado da estaca. Uma é sua.",
    ),
    "Observatório do Eixo": (
        "O Observatório do Eixo se estende baixo e largo, com linhas gravadas no piso e braços de "
        "metal parados no meio de um movimento."
        "\n\nVocê segue uma das linhas com a ponta da bota até ela sumir sob uma armação caída. "
        "Empurra o metal com o ombro. Ele cede um dedo e trava."
        "\n\nDo outro lado do salão, um braço de metal gira meio palmo e para.",
    ),
    "Diques Rubros": (
        "A água dos Diques Rubros corre da cor de ferrugem entre comportas antigas. As passarelas "
        "são estreitas, e o limo cobre metade das tábuas."
        "\n\nVocê se ajoelha na beira e afasta os juncos com a lâmina, procurando onde a corrente "
        "carrega menos. O fundo é um borrão vermelho."
        "\n\nA passarela afunda um pouco sob um peso novo. O seu não mudou de lugar.",
    ),
    "Brejos do Pulso": (
        "Nos Brejos do Pulso, a água rasa sobe e desce devagar, empurrada por canos que ninguém "
        "vê. Bolsas de gás estouram entre os juncos."
        "\n\nVocê espera a água baixar, salta para uma elevação de turfa e firma os joelhos. "
        "Conta o tempo até a próxima subida, para não ser pego no meio."
        "\n\nEla sobe antes da hora. Alguma coisa entrou na água.",
    ),
    "Hortos Hemaris": (
        "As estufas dos Hortos Hemaris perderam os vidros, mas não as plantas. Elas passam pelas "
        "treliças, cobrem os canteiros e seguem para o pântano."
        "\n\nVocê caminha entre dois canteiros altos, com cuidado para não quebrar os talos. "
        "Recolhe do chão uma etiqueta de cerâmica e limpa o nome com o polegar."
        "\n\nMais adiante, talos se partem um depois do outro, sem cuidado nenhum.",
    ),
    "Galerias de Transferência": (
        "Tubos de metal e cerâmica cobrem as paredes das Galerias de Transferência. Alguns ainda "
        "pingam, e cada gota ecoa mais de uma vez."
        "\n\nVocê encosta a palma num dos canos e sente um tremor fraco. Segue o tubo até uma "
        "válvula travada, força com as duas mãos e desiste."
        "\n\nO tremor aumenta. São passos, e o metal os traz até você.",
    ),
    "Escarpa da Cinza": (
        "A Escarpa da Cinza deixa espaço para um corpo de cada vez. De um lado, a rocha; do "
        "outro, vento e nada."
        "\n\nVocê passa a corda por um poste de amarração, confere o nó e avança de lado, com o "
        "peito colado à pedra. Cinza fina entra nos olhos."
        "\n\nPedrinhas rolam pela trilha, vindas de cima. Você não pisou em nenhuma.",
    ),
    "Pontes de Fuligem": (
        "As Pontes de Fuligem se cruzam sobre o desfiladeiro, umas por cima das outras. Os cabos "
        "antigos cantam baixo quando o vento passa."
        "\n\nVocê atravessa contando as tábuas, uma mão no cabo, os olhos na próxima viga. No meio "
        "do vão, para e espera o balanço acalmar."
        "\n\nEle não acalma. Alguém pisou na outra ponta.",
    ),
    "Pedreiras Suspensas": (
        "Nas Pedreiras Suspensas, blocos cortados ainda pendem das correntes, à espera de "
        "trabalhadores que não voltaram."
        "\n\nVocê desce por uma plataforma, testa cada apoio com o calcanhar e se agacha junto a "
        "um guincho. A graxa no eixo está fresca."
        "\n\nUma corrente começa a correr, elo por elo, no andar de cima.",
    ),
    "Bastilha de Carga": (
        "Os muros da Bastilha de Carga foram feitos para aguentar a montanha. Lá dentro, os "
        "corredores são largos, e as travas têm o tamanho de um homem."
        "\n\nVocê passa por baixo de uma porta que parou no meio da descida, rolando o ombro no "
        "chão frio. Levanta devagar e procura outra saída, por hábito."
        "\n\nAtrás de você, a porta desce mais um palmo. Algo passou por ela.",
    ),
    "Marcha Nebulosa": (
        "Na Marcha Nebulosa, os marcos surgem da névoa a poucos passos e somem assim que ficam "
        "para trás."
        "\n\nVocê amarra um fio no último marco e segue com o novelo na mão, soltando aos poucos. "
        "Quando a linha acaba, puxa de leve para sentir se continua presa."
        "\n\nEla continua. Só que agora puxa para o lado errado.",
    ),
    "Estradas Ausentes": (
        "O calçamento das Estradas Ausentes termina no meio de um passo, como se a estrada "
        "tivesse sido esquecida ali."
        "\n\nVocê se ajoelha na última pedra e tateia a terra adiante. Não há corte nem ruína, só "
        "chão que nunca foi pisado. Risca uma seta para não se perder."
        "\n\nQuando se levanta, há outra seta ao lado. Aponta para você.",
    ),
    "Fraturas do Limiar": (
        "Nas Fraturas do Limiar, as bordas das coisas não combinam. Uma pedra continua um palmo "
        "ao lado de onde termina."
        "\n\nVocê estende o braço devagar e vê a sombra dele chegar antes. Recua, muda o ângulo, "
        "procura um trecho em que o chão concorde consigo mesmo."
        "\n\nA sua sombra para. Há outra, e ela ainda anda.",
    ),
    "Nó Central": (
        "No Nó Central, caminhos demais chegam ao mesmo lugar. Placas se sobrepõem nas paredes, "
        "cada uma com uma ordem diferente."
        "\n\nVocê segue a mais legível com o dedo, até a linha se dividir em três. Marca a do meio "
        "com carvão e dá um passo para trás, para enxergar o conjunto."
        "\n\nNum dos corredores, uma placa cai. O som vem se aproximando.",
    ),
}

# Região -> peças da narração. ``ground``: o que se mexe depois da luta; ``far``: o horizonte;
# ``pelos``/``da``: contrações do nome da Região.
_SCENE = {
    "vde": {
        "ground": "A água escura volta a correr sob as raízes",
        "far": "Uma corda range em algum ponto acima",
        "trail": "a lama fecha as suas pegadas",
        "land": "Os Vales",
        "hold": "guardam",
        "pelos": "pelos Vales dos Enforcados",
        "taste": "lama e ferro",
    },
    "nareth": {
        "ground": "O vento volta a deitar o capim, todo para o mesmo lado",
        "far": "Um marco de pedra aponta para longe, indiferente",
        "trail": "a poeira se fecha sobre o seu rastro",
        "land": "A planície",
        "hold": "guarda",
        "pelos": "pelas Planícies de Nareth",
        "taste": "poeira e ferro",
    },
    "varzeas": {
        "ground": "A água vermelha se acalma, círculo por círculo",
        "far": "Um cano estala ao longe, sob a turfa",
        "trail": "os juncos se fecham às suas costas",
        "land": "As Várzeas",
        "hold": "guardam",
        "pelos": "pelas Várzeas Carmesins",
        "taste": "ferrugem e sal",
    },
    "altos": {
        "ground": "Um resto de pedra solta rola até a beira e some",
        "far": "Os cabos antigos gemem com o vento",
        "trail": "o vento apaga o som dos seus passos",
        "land": "Os Altos",
        "hold": "guardam",
        "pelos": "pelos Altos Cinéreos",
        "taste": "pedra e ferro",
    },
    "confins": {
        "ground": "A névoa ocupa devagar o espaço que a luta abriu",
        "far": "Um sino toca ao longe, uma vez só",
        "trail": "a névoa engole o caminho atrás de você",
        "land": "Os Confins",
        "hold": "guardam",
        "pelos": "pelos Confins do Véu",
        "taste": "névoa e ferro",
    },
}

_TEMPLATES: dict[str, tuple[str, ...]] = {
    "victory": (
        "{{creature}} tomba, e o silêncio em {{place}} pesa mais do que o rumor da luta. "
        "{ground}.\n\nVocê recupera o fôlego e confere as marcas no corpo. Não foi pouco, mas o "
        "caminho segue aberto, e é por ele que você vai.",
        "O último golpe encontra o alvo, e {{creature}} cede. {far}.\n\nVocê limpa a lâmina e "
        "sente o custo do confronto em cada músculo. A vitória é pequena, mas basta para o "
        "próximo passo.",
        "{{creature}} dá o último suspiro, e {{place}} volta aos próprios ruídos. {ground}."
        "\n\nVocê ajeita a armadura e espera as mãos pararem de tremer. Só então escolhe para "
        "onde ir.",
    ),
    "codex": (
        "{{creature}} tomba, e {{place}} se cala de repente. {ground}.\n\nAlgo do que viu fica "
        "gravado: a distância que a criatura media, onde descarregava o peso e o instante em que "
        "baixava a guarda. Esse saber custou caro, mas agora é seu.",
        "O embate termina, com {{creature}} no chão. {far}.\n\nCada golpe trocado deixou uma "
        "pista: o tempo entre investidas, o ponto fraco na postura, a hora certa de resistir. "
        "Você leva esse conhecimento consigo.",
    ),
    "fled": (
        "{{creature}} avança uma última vez, e você já não está mais lá. Você deixa {{place}} "
        "sem olhar para os lados, enquanto {trail}.\n\nO peito arde, e a respiração falha. Não "
        "há glória em fugir, só a chance de tentar de novo. Sem vitória, não há recompensa.",
        "Você vê a brecha e vira as costas para {{creature}}, que ainda tem fôlego para um "
        "último golpe. Corre até {{place}} ficar para trás.\n\nQuando enfim para, apoia as mãos "
        "nos joelhos e conta o que ainda lhe pertence: a vida, e mais nada. {land} {hold} a "
        "dívida para outro dia. Sem vitória, não há recompensa.",
    ),
    "defeat": (
        "O último golpe chega antes que a guarda se refaça, e o chão sobe ao encontro do seu "
        "rosto. A luta se apaga num gosto de {taste}.\n\nQuando os olhos voltam a abrir, é o "
        "calor {{brazier}} que devolve o ar aos pulmões. O corpo está inteiro, mas a queda ainda "
        "pesa em cada respiração.",
    ),
    "rival_victory": (
        "{{rival}} ainda tenta erguer a arma, mas os dedos já não obedecem. O metal bate no "
        "chão, e o som corre longe {pelos}. Você continua de pé, com o sangue martelando nos "
        "ouvidos.\n\nO rastro que os dois disputavam segue adiante, mais fresco do que antes. A "
        "fera está perto e ouviu tudo. Dar as costas agora é deixá-la para trás.",
        "O último golpe atravessa a guarda de {{rival}}, e a luta acaba no meio de um movimento. "
        "{ground}.\n\nVocê limpa a lâmina e procura as marcas da presa. Passam a poucos passos "
        "daqui. Agora ninguém mais as segue além de você, e elas não vão durar muito.",
    ),
    "rival_defeat": (
        "Você vê o golpe de {{rival}} antes de senti-lo, e já sabe que a guarda não vai chegar a "
        "tempo. A última coisa que escuta são passos seguindo, sem pressa, pelo rastro que era "
        "seu.\n\nO frio chega primeiro. Depois, um calor teimoso puxa você de volta: as chamas "
        "{{brazier}}. O corpo inteiro dói, e isso quer dizer que ainda é seu.",
        "Um passo em falso, e {{rival}} não perdoa. O impacto rouba o ar do seu peito, e tudo "
        "vira um gosto de {taste}.\n\nQuando você abre os olhos, há fogo por perto, o calor "
        "{{brazier}}. Alguém fechou suas feridas o bastante para você não morrer. O resto é por "
        "sua conta.",
    ),
}


def regional_result_texts(location: str | None, kind: str) -> tuple[str, ...]:
    """Variações da narração na Região do Local; vazio no Ocaso, que tem textos próprios."""
    from asterion.application.road import region_key_of

    scene = _SCENE.get(region_key_of(location or ""))
    if scene is None:
        return ()
    return tuple(text.format(**scene) for text in _TEMPLATES[kind])
