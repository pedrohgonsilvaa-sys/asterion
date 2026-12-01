"""Textos das lutas do Desbravar, no molde do Prólogo.

Cada criatura tem um emoji (cartão do inimigo), uma narração fixa que fica durante todo
o combate, e a primeira linha do Histórico (quando ainda não houve golpe).
"""

from typing import NamedTuple

from asterion.domain.road import CREATURE_CATALOG


class RoadCreatureText(NamedTuple):
    emoji: str
    narration: str
    opening: str


_FALLBACK = RoadCreatureText(
    "⚔️",
    "Uma criatura surge na estrada, com os olhos fixos em você.",
    "A criatura avança em sua direção.",
)

ROAD_CREATURE_TEXT: dict[str, RoadCreatureText] = {
    # Estrada das Cinzas, Charneca, Bosque, Ruínas (Terras do Ocaso)
    "dog_cinereo": RoadCreatureText(
        "🐺",
        "O Cão Cinéreo surge entre a fuligem, corpo baixo e olhos atentos.",
        "O Cão Cinéreo avança alguns passos, testa a distância e baixa o corpo, pronto "
        "para atacar.",
    ),
    "corvo_fuligem": RoadCreatureText(
        "🐦",
        "O Corvo de Fuligem pousa entre as pedras, com as penas cobertas de fuligem. Os "
        "olhos acompanham cada movimento.",
        "O Corvo de Fuligem abre as asas por um instante, deslocando a fuligem ao redor "
        "antes de se preparar para avançar.",
    ),
    "alfa_cinereo": RoadCreatureText(
        "🐺",
        "O Alfa Cinéreo surge à frente do bando, maior e mais atento que os outros. Ele "
        "não rosna: apenas observa.",
        "O Alfa Cinéreo ergue a cabeça, reconhece o perigo e avança com o corpo baixo.",
    ),
    "peregrino_calcinado": RoadCreatureText(
        "🧍",
        "O Peregrino Calcinado bloqueia a passagem, com a pele queimada e os passos lentos.",
        "O Peregrino Calcinado ergue o cajado e avança, sem dizer uma palavra.",
    ),
    "aranha_cinza": RoadCreatureText(
        "🕷️",
        "A Aranha de Cinza desce dos galhos, deixando um fio cinzento que balança no ar.",
        "A Aranha de Cinza se firma nas patas e prepara o bote sobre a estrada.",
    ),
    "cervo_escoriado": RoadCreatureText(
        "🦌",
        "O Cervo Escoriado surge entre as raízes, com a pele arranhada e a cabeça baixa.",
        "O Cervo Escoriado bate as patas no chão e avança com os chifres baixos.",
    ),
    "carnical_fuligem": RoadCreatureText(
        "🦴",
        "O Carniçal de Fuligem se arrasta pelo caminho, coberto de cinza e com cheiro de "
        "carne queimada.",
        "O Carniçal de Fuligem cambaleia em sua direção, sem hesitar.",
    ),
    "mariposa_brasa": RoadCreatureText(
        "🦋",
        "A Mariposa de Brasa se aproxima, com as asas que brilham como carvão aceso.",
        "A Mariposa de Brasa bate as asas e espalha fagulhas ao avançar.",
    ),
    "vigia_rachado": RoadCreatureText(
        "🗿",
        "O Vigia Rachado bloqueia o caminho, com o corpo de pedra cheio de fendas.",
        "O Vigia Rachado ergue o braço rachado e avança devagar, mas firme.",
    ),
    "custodio_sem_rosto": RoadCreatureText(
        "🕯️",
        "O Custódio Sem Rosto se aproxima devagar, com um capuz vazio e passos firmes.",
        "O Custódio Sem Rosto ergue a arma e avança sem emitir som.",
    ),
    "custodio_poente": RoadCreatureText(
        "🕯️",
        "O Custódio do Poente aparece na luz vermelha do fim de tarde, com a armadura "
        "riscada pelo sol.",
        "O Custódio do Poente firma a lança e avança na direção do caminho.",
    ),
    "viuva_fuligem": RoadCreatureText(
        "🕷️",
        "A Viúva da Fuligem desce pelo fio de cinza, com as patas finas tocando o chão "
        "sem pressa.",
        "A Viúva da Fuligem se move de lado e avança com o bote.",
    ),
    # Várzeas e Nareth (região Brejos, Campinas, Campos, Canais e Observatório)
    "abutre_marco": RoadCreatureText(
        "🦅",
        "O Abutre de Marco desce em círculos sobre a estrada, acompanhando cada movimento "
        "seu com o olhar.",
        "O Abutre de Marco dobra as asas e mergulha de uma vez, sem dar tempo de reação.",
    ),
    "alfa_horizonte": RoadCreatureText(
        "🐺",
        "O Alfa do Horizonte aparece na linha do campo, com o pelo pálido e os passos "
        "calculados.",
        "O Alfa do Horizonte firma as patas e mede a distância antes do primeiro ataque.",
    ),
    "alfa_salmoura": RoadCreatureText(
        "🐺",
        "O Alfa de Salmoura emerge da água rasa, com o pelo encharcado e os olhos fixos "
        "em você.",
        "O Alfa de Salmoura sacode a água do corpo e avança pelo lodo.",
    ),
    "aranha_junco": RoadCreatureText(
        "🕷️",
        "A Aranha de Junco se esconde entre os caules secos, movendo-se sem fazer barulho.",
        "A Aranha de Junco surge do meio dos juncos, pronta para o bote.",
    ),
    "cao_salmoura": RoadCreatureText(
        "🐺",
        "O Cão de Salmoura surge da lama com o focinho manchado de sal e um rosnado grave.",
        "O Cão de Salmoura baixa o corpo e avança, deixando um rastro de água suja.",
    ),
    "cervo_ferrugem": RoadCreatureText(
        "🦌",
        "O Cervo Ferrugem aparece entre os juncos, com a pelagem coberta de ferrugem.",
        "O Cervo Ferrugem baixa a cabeça e se prepara para investir.",
    ),
    "coletor_hematico": RoadCreatureText(
        "🩸",
        "O Coletor Hemático caminha entre os tubos da várzea, carregando recipientes "
        "manchados.",
        "O Coletor Hemático estende as mãos com as ferramentas de coleta e avança.",
    ),
    "enxerto_horto": RoadCreatureText(
        "🌱",
        "O Enxerto de Horto cresce entre as mudas, com raízes que se esticam em sua direção.",
        "O Enxerto de Horto estende os galhos e avança arrastando raízes pelo chão.",
    ),
    "errante_valas": RoadCreatureText(
        "🚶",
        "A Errante das Valas caminha pelo fundo do canal, com a roupa encharcada e o passo "
        "arrastado.",
        "A Errante das Valas ergue os braços e avança pela lama.",
    ),
    "escaravelho_canal": RoadCreatureText(
        "🪲",
        "O Escaravelho de Canal rasteja pela margem, com a carapaça molhada brilhando.",
        "O Escaravelho de Canal se ergue nas patas traseiras e avança.",
    ),
    "galgo_meridiano": RoadCreatureText(
        "🐺",
        "O Galgo do Meridiano surge correndo pela linha do campo, veloz e sem pausa.",
        "O Galgo do Meridiano freia de repente e se lança sobre você.",
    ),
    "garca_ferruginosa": RoadCreatureText(
        "🦩",
        "A Garça Ferruginosa levanta voo entre os juncos, com as penas enferrujadas.",
        "A Garça Ferruginosa abre o bico e mergulha em sua direção.",
    ),
    "lampreia_varzea": RoadCreatureText(
        "🪱",
        "A Lampreia de Várzea se arrasta pela água com a boca circular aberta.",
        "A Lampreia de Várzea se enrola e avança, buscando se prender a você.",
    ),
    "mariposa_breu_verde": RoadCreatureText(
        "🦋",
        "A Mariposa do Breu Verde pousa no tronco, com as asas escuras e um brilho esverdeado.",
        "A Mariposa do Breu Verde se solta do tronco e avança em voo rasante.",
    ),
    "mariposa_eixo": RoadCreatureText(
        "🦋",
        "A Mariposa do Eixo gira em torno de um ponto invisível, marcando o campo com o voo.",
        "A Mariposa do Eixo muda de direção e avança de repente.",
    ),
    "mariposa_soro": RoadCreatureText(
        "🦋",
        "A Mariposa de Soro flutua sobre a poça, deixando gotas pálidas no ar.",
        "A Mariposa de Soro desce em espiral e avança sobre você.",
    ),
    "portador_rubro": RoadCreatureText(
        "🏺",
        "O Portador Rubro carrega um recipiente vermelho que escorre pelas mãos.",
        "O Portador Rubro ergue o recipiente e avança, deixando um rastro vermelho.",
    ),
    "carrasco_casca": RoadCreatureText(
        "🪓",
        "O Carrasco de Casca surge entre as árvores, com uma carapaça rachada e o corpo tenso.",
        "O Carrasco de Casca ergue a carapaça e se prepara para golpear.",
    ),
    "serpe_campinas": RoadCreatureText(
        "🐍",
        "A Serpe das Campinas se levanta da grama alta, com o corpo longo e as escamas "
        "empoeiradas.",
        "A Serpe das Campinas arqueia o pescoço e ataca em um bote rápido.",
    ),
    "serpe_eixo": RoadCreatureText(
        "🐍",
        "A Serpe do Eixo desliza em linha reta pelo campo, sem desviar o olhar de você.",
        "A Serpe do Eixo se enrola e ataca num bote certeiro.",
    ),
    "vigia_meridiano": RoadCreatureText(
        "🗿",
        "O Vigia do Meridiano observa a linha do horizonte, sem piscar.",
        "O Vigia do Meridiano gira o corpo e avança em sua direção.",
    ),
    "vigia_hemaris": RoadCreatureText(
        "🗿",
        "O Vigia Hemaris está de guarda entre as galerias, com marcas de sangue seco no corpo.",
        "O Vigia Hemaris dá um passo à frente e ergue a guarda.",
    ),
    "viuva_rubra": RoadCreatureText(
        "🕷️",
        "A Viúva Rubra se esconde sob as folhas, com o abdômen vermelho à mostra.",
        "A Viúva Rubra salta de sob as folhas e avança.",
    ),
    "cervo_horizonte": RoadCreatureText(
        "🦌",
        "O Cervo do Horizonte surge no limite do campo, quase transparente contra o céu.",
        "O Cervo do Horizonte se move devagar e então investe de repente.",
    ),
    "casca_errante": RoadCreatureText(
        "🪵",
        "A Casca Errante avança pela estrada como um tronco vivo, rangendo a cada passo.",
        "A Casca Errante range e se inclina, pronta para atacar.",
    ),
    "casco_invertido": RoadCreatureText(
        "🐴",
        "O Casco Invertido surge do campo com a cabeça virada para trás e um passo estranho.",
        "O Casco Invertido fica parado por um instante e avança com passos invertidos.",
    ),
    "custodio_invertido": RoadCreatureText(
        "🕯️",
        "O Custódio Invertido surge de costas, carregando uma lanterna apagada.",
        "O Custódio Invertido gira a lanterna e avança sem olhar para trás.",
    ),
    # Vale do Escoadouro (VDE): Garganta, Mata, Baixios, Claustro
    "gralha_vale": RoadCreatureText(
        "🐦",
        "A Gralha do Vale cruza a névoa com um grasnado agudo, observando cada passo seu.",
        "A Gralha do Vale desce sobre a estrada e ataca com as garras.",
    ),
    "lobo_musgoso": RoadCreatureText(
        "🐺",
        "O Lobo Musgoso surge entre as raízes, com o pelo coberto de musgo e os olhos "
        "fixos em você.",
        "O Lobo Musgoso rosna baixo, abaixa o corpo e avança.",
    ),
    "peregrino_enredado": RoadCreatureText(
        "🧍",
        "O Peregrino Enredado bloqueia a passagem, preso em cipós que se mexem a cada passo.",
        "O Peregrino Enredado puxa os cipós e avança em sua direção.",
    ),
    "aranha_cipo": RoadCreatureText(
        "🕷️",
        "A Aranha de Cipó desliza entre as trepadeiras, com as patas presas em fios verdes.",
        "A Aranha de Cipó solta um fio e se lança em sua direção.",
    ),
    "cervo_no": RoadCreatureText(
        "🦌",
        "O Cervo do Nó aparece com a galhada entrelaçada por cipós.",
        "O Cervo do Nó sacode a cabeça e avança com a galhada à frente.",
    ),
    "no_feroz": RoadCreatureText(
        "🌿",
        "O Nó-Feroz se enrola na trilha, com os nós tensos, prontos para se desfazer em golpe.",
        "O Nó-Feroz se desenrola de uma vez e avança.",
    ),
    "sanguessuga_turfa": RoadCreatureText(
        "🪱",
        "A Sanguessuga de Turfa se ergue da lama, com a boca circular cheia de pequenos dentes.",
        "A Sanguessuga de Turfa se lança do chão e tenta se prender a você.",
    ),
    "viuva_cipos": RoadCreatureText(
        "🕷️",
        "A Viúva dos Cipós tece fios entre as trepadeiras, esperando sua aproximação.",
        "A Viúva dos Cipós se solta do fio e avança em sua direção.",
    ),
    "vigia_enraizado": RoadCreatureText(
        "🗿",
        "O Vigia Enraizado permanece imóvel no centro do claustro, com as raízes presas ao chão.",
        "O Vigia Enraizado solta as raízes do chão e avança.",
    ),
    # Altos do Crânio: Escarpa, Pontes, Pedreiras, Bastilha
    "creature.altos.abutre_fuligem": RoadCreatureText(
        "🦅",
        "O Abutre da Fuligem desce das torres de cinza, batendo as asas contra o vento da escarpa.",
        "O Abutre da Fuligem fecha as asas e mergulha sobre você.",
    ),
    "creature.altos.carcaca_mineral": RoadCreatureText(
        "🪨",
        "A Carcaça Mineral se levanta dos escombros, com placas de rocha soltas a cada passo.",
        "A Carcaça Mineral range e avança, arrastando pedaços de rocha.",
    ),
    "creature.altos.carneiro_peso": RoadCreatureText(
        "🐏",
        "O Carneiro do Peso aparece na encosta, com a cabeça pesada e os olhos firmes.",
        "O Carneiro do Peso baixa a cabeça e investe com toda a força.",
    ),
    "creature.altos.escaravelho_basalto": RoadCreatureText(
        "🪲",
        "O Escaravelho de Basalto rasteja pelas pedras negras, com a carapaça dura como rocha.",
        "O Escaravelho de Basalto se ergue e avança com as patas firmes.",
    ),
    "creature.altos.lagarto_escoria": RoadCreatureText(
        "🦎",
        "O Lagarto de Escória se aquece sobre as pedras, com o corpo coberto de resíduo.",
        "O Lagarto de Escória se impulsiona e avança com a cauda batendo no chão.",
    ),
    "creature.altos.lobo_escarpa": RoadCreatureText(
        "🐺",
        "O Lobo de Escarpa surge na beira do penhasco, com o pelo cinzento e o olhar atento.",
        "O Lobo de Escarpa rosna e avança pela trilha estreita.",
    ),
    "creature.altos.morcego_chamine": RoadCreatureText(
        "🦇",
        "O Morcego de Chaminé desce da fumaça, com as asas cheias de fuligem.",
        "O Morcego de Chaminé mergulha em voo rápido sobre você.",
    ),
    "creature.altos.quebra_cabos": RoadCreatureText(
        "⛓️",
        "O Quebra-Cabos aparece entre os cabos de ferro, puxando correntes que rangem.",
        "O Quebra-Cabos arranca um cabo do chão e avança contra você.",
    ),
    "creature.altos.vigia_carga": RoadCreatureText(
        "🗿",
        "O Vigia de Carga permanece de guarda junto aos fardos, com o olhar fixo na estrada.",
        "O Vigia de Carga ergue a lança e avança sem pressa.",
    ),
    "elite.altos.devorador_escoria": RoadCreatureText(
        "👹",
        "O Devorador de Escória emerge do monte de rejeitos, com as mandíbulas cobertas "
        "de resíduo.",
        "O Devorador de Escória abre a boca e avança, arrastando pedaços de escória.",
    ),
    "elite.altos.quebra_escarpas": RoadCreatureText(
        "🪨",
        "O Quebra-Escarpas desce a encosta batendo pedras no chão a cada passo.",
        "O Quebra-Escarpas levanta um bloco de pedra e se lança contra você.",
    ),
    "elite.altos.supervisor_carga": RoadCreatureText(
        "🦺",
        "O Supervisor de Carga aparece com um bastão de ferro e o olhar de quem cobra cada passo.",
        "O Supervisor de Carga bate o bastão no chão e avança para cima de você.",
    ),
    # Confins do Ocaso: Marcha, Estradas Ausentes, Fraturas do Limiar, Nó Central
    "creature.confins.andarilho_repetido": RoadCreatureText(
        "🚶",
        "O Andarilho Repetido aparece no mesmo ponto da estrada, de novo e de novo.",
        "O Andarilho Repetido para, vira-se devagar e avança em sua direção.",
    ),
    "creature.confins.aranha_limiar": RoadCreatureText(
        "🕷️",
        "A Aranha de Limiar surge na fronteira entre a estrada e a névoa, com fios que brilham.",
        "A Aranha de Limiar atravessa o fio num salto e ataca.",
    ),
    "creature.confins.cao_nevoa": RoadCreatureText(
        "🐺",
        "O Cão de Névoa surge das brumas com o corpo quase invisível e os olhos brilhando.",
        "O Cão de Névoa se dissolve por um instante e reaparece ao seu lado, pronto para atacar.",
    ),
    "creature.confins.casca_reflexo": RoadCreatureText(
        "🪵",
        "A Casca de Reflexo se move no espelho da poça, como se tivesse duas imagens.",
        "A Casca de Reflexo gira e avança, com a imagem refletida se movendo antes dela.",
    ),
    "creature.confins.cervo_passo_duplo": RoadCreatureText(
        "🦌",
        "O Cervo de Passo Duplo deixa pegadas em dois tempos, como se caminhasse duas vezes.",
        "O Cervo de Passo Duplo dá dois passos e investe antes que você reaja.",
    ),
    "creature.confins.gralha_duas_sombras": RoadCreatureText(
        "🐦",
        "A Gralha de Duas Sombras pousa na estrada, projetando duas sombras no chão.",
        "A Gralha de Duas Sombras levanta voo e ataca em rasante.",
    ),
    "creature.confins.mariposa_sem_horizonte": RoadCreatureText(
        "🦋",
        "A Mariposa sem Horizonte voa em círculos que não parecem ter fim.",
        "A Mariposa sem Horizonte muda de direção e avança sobre você.",
    ),
    "creature.confins.sanguessuga_palida": RoadCreatureText(
        "🪱",
        "A Sanguessuga Pálida se arrasta pelo chão úmido, deixando um rastro claro.",
        "A Sanguessuga Pálida se ergue e tenta se prender a você.",
    ),
    "creature.confins.vigia_desfasado": RoadCreatureText(
        "🗿",
        "O Vigia Desfasado aparece num ponto da estrada e logo em outro, sem se mover de fato.",
        "O Vigia Desfasado surge à sua frente e avança com a guarda erguida.",
    ),
    "elite.confins.custodio_desfasado": RoadCreatureText(
        "🕯️",
        "O Custódio Desfasado se move um instante atrás da própria sombra, como se o tempo "
        "o tivesse separado.",
        "O Custódio Desfasado surge à sua frente e ataca antes que você perceba o movimento.",
    ),
    "elite.confins.predador_duas_pegadas": RoadCreatureText(
        "🐾",
        "O Predador de Duas Pegadas deixa marcas que parecem de dois animais ao mesmo tempo.",
        "O Predador de Duas Pegadas salta de dois lugares ao mesmo tempo e ataca.",
    ),
    "elite.confins.viuva_intervalo": RoadCreatureText(
        "🕷️",
        "A Viúva de Intervalo tece fios entre dois instantes, e cada pausa parece durar mais.",
        "A Viúva de Intervalo se contrai e lança um fio em sua direção.",
    ),
}


def road_creature_text(creature_id: str | None) -> RoadCreatureText:
    """Textos da criatura; criatura sem texto cai num texto genérico (nunca quebra a tela)."""
    return ROAD_CREATURE_TEXT.get(creature_id or "", _FALLBACK)


_CREATURE_ID_BY_NAME = {creature.name: creature.creature_id for creature in CREATURE_CATALOG}


def road_creature_text_for_name(name: str | None) -> RoadCreatureText:
    """Acha o texto pelo nome exibido no combate (o inimigo do Desbravar chega como ``enemy``)."""
    return road_creature_text(_CREATURE_ID_BY_NAME.get(name or ""))


def creature_emoji_for_name(name: str | None) -> str | None:
    """Emoji próprio da criatura pelo nome exibido; ``None`` se ela não tem texto."""
    creature_id = _CREATURE_ID_BY_NAME.get(name or "")
    if creature_id is None or creature_id not in ROAD_CREATURE_TEXT:
        return None
    return ROAD_CREATURE_TEXT[creature_id].emoji


def road_narrations_for_name(name: str | None) -> tuple[str, ...] | None:
    """As 3 narrações de pareamento da criatura (``None`` se não há texto próprio)."""
    from asterion.bot.road_narrative_variants import EXTRA_NARRATIONS

    creature_id = _CREATURE_ID_BY_NAME.get(name or "")
    if creature_id is None or creature_id not in ROAD_CREATURE_TEXT:
        return None
    return (
        ROAD_CREATURE_TEXT[creature_id].narration,
        *EXTRA_NARRATIONS.get(creature_id, ()),
    )
