"""Textos das lutas do Desbravar, no molde do Prólogo.

Cada criatura tem um emoji (cartão do inimigo), uma narração fixa que fica durante todo
o combate, e a primeira linha do Histórico (quando ainda não houve golpe).
"""

from typing import NamedTuple

from asterion.bot.road_creature_variants import ROAD_CREATURE_VARIANTS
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
    "dog_cinereo": RoadCreatureText(
        "🐺",
        (
            "Um rosnado grave sobe da fuligem. Das cinzas de {local} sai um cão magro, de pelo "
            "cinza e focinho sujo de brasa. Ele fareja o ar, sem pressa de atacar."
        ),
        "O animal avança alguns passos, testa a distância e baixa o corpo, pronto para atacar.",
    ),
    "corvo_fuligem": RoadCreatureText(
        "🐦",
        (
            "Um corvo de penas acinzentadas pousa a poucos passos e inclina a cabeça. Ele observa "
            "você com um olho só, sem pressa, calculando quanto ainda aguenta."
        ),
        "O pássaro abre as asas, espalhando fuligem, e se prepara para avançar.",
    ),
    "alfa_cinereo": RoadCreatureText(
        "🐺",
        (
            "O bando inteiro se cala. Da fumaça de {local} sai um cão maior que os outros, com "
            "cicatrizes brancas no focinho. Ele para sem rosnar: já sabe como isso termina."
        ),
        "O líder ergue a cabeça, reconhece o perigo e avança com o corpo baixo.",
    ),
    "peregrino_calcinado": RoadCreatureText(
        "🧍",
        (
            "Um homem de pele queimada arrasta o cajado pela cinza, murmurando uma prece "
            "rouca. Ele "
            "não olha para você: reza como se você fosse um castigo antigo."
        ),
        "A figura ergue o cajado e avança, sem dizer uma palavra.",
    ),
    "aranha_cinza": RoadCreatureText(
        "🕷️",
        (
            "Um fio cinzento cruza o caminho e balança no vento. Depois descem as patas finas, uma "
            "a uma, medindo em silêncio o espaço entre você e a saída."
        ),
        "A aranha firma as patas e prepara o bote sobre a estrada.",
    ),
    "cervo_escoriado": RoadCreatureText(
        "🦌",
        (
            "Entre as raízes, a pelagem de um cervo aparece coberta de cortes e sangue seco. Ele "
            "não foge: baixa a cabeça e mostra os chifres, cansado demais para recuar."
        ),
        "O cervo bate as patas no chão e avança com os chifres baixos.",
    ),
    "carnical_fuligem": RoadCreatureText(
        "🦴",
        (
            "Um corpo quase sem pelos se arrasta pela cinza, deixando um rastro de pó. O pescoço "
            "estala quando a cabeça se ergue, e as narinas se abrem na sua direção."
        ),
        "A criatura cambaleia em sua direção, sem hesitar.",
    ),
    "mariposa_brasa": RoadCreatureText(
        "🦋",
        (
            "Uma mariposa pousa à sua frente, e as asas pulsam como brasa soprada. A cada batida, "
            "fagulhas caem sobre {local} e morrem na cinza antes de tocar o chão."
        ),
        "A mariposa bate as asas e espalha fagulhas ao avançar.",
    ),
    "vigia_rachado": RoadCreatureText(
        "🗿",
        (
            "Uma estátua de pedra se move com um rangido longo. Poeira escorre das fendas enquanto "
            "a cabeça gira para você, como se esperasse desde antes de existir estrada."
        ),
        "A pedra estala quando a criatura ergue o braço e avança devagar, mas firme.",
    ),
    "custodio_sem_rosto": RoadCreatureText(
        "🕯️",
        (
            "Um capuz se volta para você, e não há rosto por trás dele. O guardião não respira nem "
            "faz som; apenas fecha o caminho e ergue a mão, como um último aviso."
        ),
        "O guardião de capuz ergue a arma e avança sem emitir som.",
    ),
    "custodio_poente": RoadCreatureText(
        "🕯️",
        (
            "A luz do fim de tarde escorre pela armadura de um guardião alto, que avança contra o "
            "sol. As placas soltam um clarão vermelho a cada passo. Não há passagem sem luta."
        ),
        "O guardião firma a lança e avança na direção do caminho.",
    ),
    "viuva_fuligem": RoadCreatureText(
        "🕷️",
        (
            "Um fio cinzento pende diante do seu rosto, balançando. Na ponta dele, uma aranha de "
            "patas finas gira o corpo para você, paciente: a teia já está pronta."
        ),
        "A aranha se move de lado e avança com o bote.",
    ),
    "abutre_marco": RoadCreatureText(
        "🦅",
        (
            "Um abutre pousa sobre o marco de pedra e abre as asas devagar, medindo você de cima a "
            "baixo. Ele não tem pressa. A estrada sempre traz alguém que cai."
        ),
        "O abutre dobra as asas e mergulha de uma vez, sem dar tempo de reação.",
    ),
    "alfa_horizonte": RoadCreatureText(
        "🐺",
        (
            "Uma silhueta pálida se destaca contra o céu, no alto da colina. Ela desce sem pressa, "
            "e o capim se curva a cada passo, como se o campo soubesse quem caça aqui."
        ),
        "O líder firma as patas e mede a distância antes do primeiro ataque.",
    ),
    "alfa_salmoura": RoadCreatureText(
        "🐺",
        (
            "A água da várzea se agita, e um animal enorme se ergue, o pelo encharcado de sal e "
            "lama. Ele sacode o corpo e rosna baixo, sem desviar o olhar."
        ),
        "O líder sacode a água do corpo e avança pelo lodo.",
    ),
    "aranha_junco": RoadCreatureText(
        "🕷️",
        (
            "Os juncos se abrem sem ruído. Entre os caules, uma aranha de patas longas espera, "
            "quieta, quase transparente contra o verde do pântano."
        ),
        "A aranha surge do meio dos juncos, pronta para o bote.",
    ),
    "cao_salmoura": RoadCreatureText(
        "🐺",
        (
            "Um latido rouco atravessa a várzea. Da lama surge um cão encharcado, dentes manchados "
            "de sal e pelo colado ao corpo, e ele vem direto, sem hesitar."
        ),
        "O cão baixa o corpo e avança, deixando um rastro de água suja.",
    ),
    "cervo_ferrugem": RoadCreatureText(
        "🦌",
        (
            "Entre os juncos de {local}, um cervo ergue a cabeça devagar. A pelagem range como "
            "metal velho, e a galhada pinga ferrugem sobre a água parada."
        ),
        "O cervo baixa a cabeça e se prepara para investir.",
    ),
    "coletor_hematico": RoadCreatureText(
        "🩸",
        (
            "Entre os tubos da várzea, uma figura de vestes manchadas vira o rosto. Suas mãos "
            "guardam o vermelho seco de muitas coletas, e ela já escolheu a próxima amostra."
        ),
        "O coletor estende as ferramentas de coleta e avança.",
    ),
    "enxerto_horto": RoadCreatureText(
        "🌱",
        (
            "As mudas se agitam nos canteiros, e uma massa de raízes se levanta do chão. Os galhos "
            "se esticam na sua direção, como braços que aprenderam a andar há pouco."
        ),
        "A criatura estende os galhos e avança arrastando raízes pelo chão.",
    ),
    "errante_valas": RoadCreatureText(
        "🚶",
        (
            "Uma figura encharcada sobe do canal, pingando água suja. Ela para no caminho e ergue "
            "o rosto como quem reconhece você de algum lugar. Ou de algum afogamento."
        ),
        "A figura ergue os braços e avança pela lama.",
    ),
    "escaravelho_canal": RoadCreatureText(
        "🪲",
        (
            "Uma carapaça molhada sobe pela margem, brilhando sob a luz fraca. O besouro mede você "
            "com as antenas e firma as patas dianteiras, pronto para investir."
        ),
        "O escaravelho se ergue nas patas traseiras e avança.",
    ),
    "galgo_meridiano": RoadCreatureText(
        "🐺",
        (
            "Uma sombra veloz corta o campo em linha reta e para de repente, a poucos passos. É um "
            "galgo magro, de músculos tensos, à espera do seu primeiro movimento."
        ),
        "O galgo freia de repente e se lança sobre você.",
    ),
    "garca_ferruginosa": RoadCreatureText(
        "🦩",
        (
            "Uma garça pousa nos juncos com o bico longo e enferrujado apontado para você. As "
            "penas rangem ao vento. Ela fica imóvel, como uma lança à espera da hora certa."
        ),
        "A garça abre o bico e mergulha em sua direção.",
    ),
    "lampreia_varzea": RoadCreatureText(
        "🪱",
        (
            "Algo se ergue da água turva: uma boca redonda, cheia de dentes miúdos, que se abre e "
            "se fecha devagar. Ela procura o calor da sua pele."
        ),
        "A criatura se enrola e avança, buscando se prender a você.",
    ),
    "mariposa_breu_verde": RoadCreatureText(
        "🦋",
        (
            "Uma mariposa de asas escuras bate devagar contra um tronco, envolta num brilho "
            "esverdeado. O ar fica pesado, com cheiro doce de resina."
        ),
        "A mariposa se solta do tronco e avança em voo rasante.",
    ),
    "mariposa_eixo": RoadCreatureText(
        "🦋",
        (
            "A mariposa traça círculos cada vez mais fechados ao seu redor, como se desenhasse no "
            "ar uma marca que só ela sabe ler. O zumbido chega mais perto a cada volta."
        ),
        "A mariposa muda de direção e avança de repente.",
    ),
    "mariposa_soro": RoadCreatureText(
        "🦋",
        (
            "Uma mariposa paira sobre a poça, e gotas pálidas escorrem das asas finas. Onde tocam "
            "o chão, deixam um rastro claro que cheira a sal e a algo azedo."
        ),
        "A mariposa desce em espiral e avança sobre você.",
    ),
    "portador_rubro": RoadCreatureText(
        "🏺",
        (
            "O cheiro de ferro chega antes dele, denso e doce. Um homem de mãos tingidas de "
            "vermelho aperta um recipiente contra o peito e avança, pingando a cada passo."
        ),
        "O portador ergue o recipiente e avança, deixando um rastro vermelho.",
    ),
    "carrasco_casca": RoadCreatureText(
        "🪓",
        (
            "Um golpe seco ecoa pela mata. Da sombra de um tronco sai uma figura de carapaça "
            "rachada, que range a cada passo. O silêncio que ela traz pesa mais que um grito."
        ),
        "A criatura ergue a carapaça e se prepara para golpear.",
    ),
    "serpe_campinas": RoadCreatureText(
        "🐍",
        (
            "A grama alta se abre em linha reta. Uma serpe longa desliza entre os caules, a cabeça "
            "sempre baixa, rente ao chão, sem fazer nenhum ruído."
        ),
        "A serpe arqueia o pescoço e ataca em um bote rápido.",
    ),
    "serpe_eixo": RoadCreatureText(
        "🐍",
        (
            "A serpe avança sem uma curva, como se o caminho tivesse sido traçado para ela. Para a "
            "poucos passos, a língua corta o ar, e o silêncio pesa como chumbo."
        ),
        "A serpe se enrola e ataca num bote certeiro.",
    ),
    "vigia_meridiano": RoadCreatureText(
        "🗿",
        (
            "Uma figura de pedra gira o corpo com um rangido longo e passa a mirar você. Atrás "
            "dela, o horizonte de {local} parece feito para emoldurar o seu fim."
        ),
        "A estátua gira o corpo e avança em sua direção.",
    ),
    "vigia_hemaris": RoadCreatureText(
        "🗿",
        (
            "Um guardião de pedra se solta da parede, com marcas de sangue seco escorrendo pelo "
            "corpo. Ele dá um passo à frente, e o estalo ecoa longe."
        ),
        "O guardião dá um passo à frente e ergue a guarda.",
    ),
    "viuva_rubra": RoadCreatureText(
        "🕷️",
        (
            "Uma pata afasta as folhas com cuidado, e um abdômen vermelho-vivo surge na sombra. A "
            "aranha se ergue em alerta, cada pelo vibrando de vontade de atacar."
        ),
        "A aranha salta de sob as folhas e avança.",
    ),
    "cervo_horizonte": RoadCreatureText(
        "🦌",
        (
            "Um cervo cruza o campo quase sem peso, e o contorno some contra o céu. Quando você o "
            "encontra de novo, ele já está diante de você, parado."
        ),
        "O cervo se move devagar e então investe de repente.",
    ),
    "casca_errante": RoadCreatureText(
        "🪵",
        (
            "Um tronco range e se endireita no meio do caminho, como se tivesse decidido andar. A "
            "madeira estala a cada passo, e cada nó parece um olho fixo em você."
        ),
        "A casca range e se inclina, pronta para atacar.",
    ),
    "casco_invertido": RoadCreatureText(
        "🐴",
        (
            "Cascos batem no chão, e o animal avança de lado, com a cabeça virada para trás. É um "
            "trote que não deveria existir, como um corpo montado ao contrário."
        ),
        "A criatura fica parada por um instante e avança com passos invertidos.",
    ),
    "custodio_invertido": RoadCreatureText(
        "🕯️",
        (
            "Uma figura caminha de costas na sua direção, balançando uma lanterna apagada. Os "
            "passos são firmes, e ela só para quando a sombra cobre os seus pés."
        ),
        "O guardião gira a lanterna e avança sem olhar para trás.",
    ),
    "gralha_vale": RoadCreatureText(
        "🐦",
        (
            "Um grasnado agudo corta a névoa. Uma gralha de penas úmidas desce até um galho baixo "
            "e acompanha cada gesto seu com o bico entreaberto."
        ),
        "A gralha desce sobre a estrada e ataca com as garras.",
    ),
    "lobo_musgoso": RoadCreatureText(
        "🐺",
        (
            "Um lobo se ergue entre as raízes de {local}, e o musgo escorre do pelo a cada passo. "
            "Ele fixa os olhos em você, como um caçador criado junto com a mata."
        ),
        "O lobo rosna baixo, abaixa o corpo e avança.",
    ),
    "peregrino_enredado": RoadCreatureText(
        "🧍",
        (
            "Um peregrino se debate contra os cipós e, mesmo preso, avança arrastando o corpo pela "
            "trilha. Cada passo é uma luta, mas o olhar não se desvia do seu."
        ),
        "O peregrino puxa os cipós e avança em sua direção.",
    ),
    "aranha_cipo": RoadCreatureText(
        "🕷️",
        (
            "Uma aranha se solta de uma trepadeira e cai no caminho, as patas verdes abertas como "
            "uma armadilha. Ela se firma no chão e fica imóvel, esperando."
        ),
        "A aranha solta um fio e se lança em sua direção.",
    ),
    "cervo_no": RoadCreatureText(
        "🦌",
        (
            "Os cipós se movem sem vento. Da mata sai um cervo de galhada entrelaçada e cheia de "
            "nós, arrastando trepadeiras atrás de si, de cabeça baixa."
        ),
        "O cervo sacode a cabeça e avança com a galhada à frente.",
    ),
    "no_feroz": RoadCreatureText(
        "🌿",
        (
            "A trilha parece se enrolar sobre si mesma, e cada nó da vegetação aperta o "
            "caminho. No "
            "centro, a criatura se ergue, tensa como corda prestes a arrebentar."
        ),
        "A criatura se desenrola de uma vez e avança.",
    ),
    "sanguessuga_turfa": RoadCreatureText(
        "🪱",
        (
            "Uma massa escura sai da lama com um estalo molhado e se vira para você. A boca "
            "redonda se abre, cheia de dentes miúdos, e o corpo se estica na sua direção."
        ),
        "A criatura se lança do chão e tenta se prender a você.",
    ),
    "viuva_cipos": RoadCreatureText(
        "🕷️",
        (
            "Uma aranha desce por um fio verde e para diante de você, balançando no ar. Ela não se "
            "apressa: a teia inteira é dela, e cada vibração revela onde você está."
        ),
        "A aranha se solta do fio e avança em sua direção.",
    ),
    "vigia_enraizado": RoadCreatureText(
        "🗿",
        (
            "Um braço de pedra se ergue no centro do claustro, e as raízes do chão estalam em "
            "volta. A estátua desperta devagar e fecha a passagem, sem pressa."
        ),
        "A estátua solta as raízes do chão e avança.",
    ),
    "creature.altos.abutre_fuligem": RoadCreatureText(
        "🦅",
        (
            "Um abutre pousa na escarpa e sacode as asas cobertas de cinza. A nuvem que se levanta "
            "engole a trilha, e quando ela baixa, ele ainda está olhando para você."
        ),
        "O abutre fecha as asas e mergulha sobre você.",
    ),
    "creature.altos.carcaca_mineral": RoadCreatureText(
        "🪨",
        (
            "Entre os escombros, algo se levanta com um estalo de pedra. Placas de rocha se "
            "ajeitam sobre o corpo da carcaça, e cada passo dela faz o chão tremer."
        ),
        "A carcaça range e avança, arrastando pedaços de rocha.",
    ),
    "creature.altos.carneiro_peso": RoadCreatureText(
        "🐏",
        (
            "Um carneiro baixa a cabeça pesada e crava as patas na encosta. O pelo cinzento parece "
            "feito de pedra, e os olhos fixos em você têm uma calma que não é de paz."
        ),
        "O carneiro baixa a cabeça e investe com toda a força.",
    ),
    "creature.altos.escaravelho_basalto": RoadCreatureText(
        "🪲",
        (
            "Uma carapaça negra estala entre as pedras. O escaravelho avança, e cada passo soa "
            "como uma batida de martelo, dura e compassada."
        ),
        "O escaravelho se ergue e avança com as patas firmes.",
    ),
    "creature.altos.lagarto_escoria": RoadCreatureText(
        "🦎",
        (
            "Um lagarto se ergue das pedras mornas, soltando fagulhas de resíduo a cada movimento. "
            "A pele coberta de escória raspa a rocha. Ele conhece o calor muito antes de você."
        ),
        "O lagarto se impulsiona e avança com a cauda batendo no chão.",
    ),
    "creature.altos.lobo_escarpa": RoadCreatureText(
        "🐺",
        (
            "Um lobo desce pelas pedras soltas de {local} sem tirar os olhos de você. O pelo cinza "
            "se confunde com a poeira, e cada passo é firme, de quem conhece cada pedra do "
            "caminho."
        ),
        "O lobo rosna e avança pela trilha estreita.",
    ),
    "creature.altos.morcego_chamine": RoadCreatureText(
        "🦇",
        (
            "Um morcego cai da fumaça, batendo asas sujas de fuligem. O guincho agudo ecoa nas "
            "pedras, e ele mergulha na direção do seu rosto."
        ),
        "O morcego mergulha em voo rápido sobre você.",
    ),
    "creature.altos.quebra_cabos": RoadCreatureText(
        "⛓️",
        (
            "Correntes rangem entre os cabos de ferro. A criatura surge arrastando elos soltos, e "
            "o metal geme sob o peso dela a cada passo."
        ),
        "A criatura arranca um cabo do chão e avança contra você.",
    ),
    "creature.altos.vigia_carga": RoadCreatureText(
        "🗿",
        (
            "Uma figura ergue os olhos dos fardos e se vira, devagar, para você. Tem a postura de "
            "quem passou horas de guarda e não tem paciência para visitas."
        ),
        "O guarda ergue a lança e avança sem pressa.",
    ),
    "elite.altos.devorador_escoria": RoadCreatureText(
        "👹",
        (
            "Os rejeitos do monte começam a se mover sozinhos. Uma massa enorme de metal e pedra "
            "se levanta do lixo, pingando resíduo das mandíbulas, e a escarpa inteira se cala. Ela "
            "não tem pressa: tudo que cai ali acaba devorado."
        ),
        "A criatura abre a boca e avança, arrastando pedaços de escória.",
    ),
    "elite.altos.quebra_escarpas": RoadCreatureText(
        "🪨",
        (
            "Duas pedras se chocam, e o estrondo faz a encosta tremer. A criatura se ergue entre "
            "os rolamentos, com braços de rocha que se fecham como um torno, e avança abrindo "
            "caminho."
        ),
        "A criatura levanta um bloco de pedra e se lança contra você.",
    ),
    "elite.altos.supervisor_carga": RoadCreatureText(
        "🦺",
        (
            "Um bastão de ferro bate na palma da mão a cada passo, num ritmo que parece cobrar "
            "cada movimento seu. A figura se aproxima com a postura de quem já anotou tudo no "
            "livro de carga, inclusive você."
        ),
        "O supervisor bate o bastão no chão e avança para cima de você.",
    ),
    "creature.confins.andarilho_repetido": RoadCreatureText(
        "🚶",
        (
            "Ele surge de novo, com o mesmo passo, na mesma curva do caminho. O corpo é idêntico "
            "ao de antes. Ainda assim, nunca esteve tão perto."
        ),
        "O andarilho para, vira-se devagar e avança em sua direção.",
    ),
    "creature.confins.aranha_limiar": RoadCreatureText(
        "🕷️",
        (
            "Fios brilham na fronteira entre a trilha e a névoa. A aranha se firma no meio deles, "
            "quieta e atenta, medindo o limite entre os dois lados."
        ),
        "A aranha atravessa o fio num salto e ataca.",
    ),
    "creature.confins.cao_nevoa": RoadCreatureText(
        "🐺",
        (
            "Um cão se desenha aos poucos na névoa, e só os olhos acesos denunciam o corpo. Cada "
            "passo parece levá-lo para longe. Ainda assim, ele está ao seu lado."
        ),
        "O cão se dissolve por um instante e reaparece ao seu lado, pronto para atacar.",
    ),
    "creature.confins.casca_reflexo": RoadCreatureText(
        "🪵",
        (
            "A imagem chega antes do corpo: na poça, o reflexo de uma casca de madeira se mexe. Só "
            "depois a madeira de verdade se levanta, devagar, ao seu lado."
        ),
        "A casca gira e avança, com a imagem refletida se movendo antes dela.",
    ),
    "creature.confins.cervo_passo_duplo": RoadCreatureText(
        "🦌",
        (
            "Um cervo caminha, e cada pegada aparece duas vezes, uma atrás da outra. Ele se move "
            "em dois tempos, como se pisasse em dois lugares ao mesmo tempo."
        ),
        "O cervo dá dois passos e investe antes que você reaja.",
    ),
    "creature.confins.gralha_duas_sombras": RoadCreatureText(
        "🐦",
        (
            "Uma gralha grasna, e as duas sombras dela no chão se movem cada uma por conta "
            "própria. A ave pousa entre elas e encara você com olhos que não obedecem à luz."
        ),
        "A gralha levanta voo e ataca em rasante.",
    ),
    "creature.confins.mariposa_sem_horizonte": RoadCreatureText(
        "🦋",
        (
            "Uma mariposa voa em círculos que não parecem ter fim. À volta dela, o ar perde o "
            "limite, e de repente o voo muda de rumo: vem na sua direção."
        ),
        "A mariposa muda de direção e avança sobre você.",
    ),
    "creature.confins.sanguessuga_palida": RoadCreatureText(
        "🪱",
        (
            "Um rastro claro surge na terra molhada. A sanguessuga se arrasta na sua direção, o "
            "corpo mole se contraindo a cada avanço, sem nenhuma pressa."
        ),
        "A sanguessuga se ergue e tenta se prender a você.",
    ),
    "creature.confins.vigia_desfasado": RoadCreatureText(
        "🗿",
        (
            "A figura aparece diante de você e, no mesmo instante, atrás de você. Dois pares de "
            "olhos vazios se fixam no seu corpo, e o caminho parece ter se dobrado em volta de "
            "vocês."
        ),
        "A figura surge à sua frente e avança com a guarda erguida.",
    ),
    "elite.confins.custodio_desfasado": RoadCreatureText(
        "🕯️",
        (
            "O guardião avança, e a sombra dele chega um instante depois do corpo. Cada passo ecoa "
            "em dois momentos diferentes, como se ele caminhasse em dois dias de uma vez."
        ),
        "O guardião surge à sua frente e ataca antes que você perceba o movimento.",
    ),
    "elite.confins.predador_duas_pegadas": RoadCreatureText(
        "🐾",
        (
            "Um rosnado baixo chega de dois lugares ao mesmo tempo. Marcas duplas surgem na terra, "
            "e o predador se mostra, enorme e calmo, como se cada palmo de {local} pertencesse a "
            "ele."
        ),
        "O predador salta de dois lugares ao mesmo tempo e ataca.",
    ),
    "elite.confins.viuva_intervalo": RoadCreatureText(
        "🕷️",
        (
            "A aranha estica um fio de um instante ao outro e desce por ele, devagar, como se a "
            "pausa entre dois momentos fosse uma teia. Cada respiração sua parece alongar o tempo "
            "em volta dela."
        ),
        "A aranha se contrai e lança um fio em sua direção.",
    ),
    # Criaturas de entrada dos Locais do Desbravar que ficavam vazios. TEXTO PROVISÓRIO: o
    # autor ainda não aprovou a narração (só os nomes e os números foram aprovados).
    "roedor_escombro": RoadCreatureText(
        "🐀",
        (
            "Pedras soltas rolam num canto de {local}. Do entulho sai um roedor magro, de costelas "
            "à mostra, farejando o ar com a pressa de quem não come há dias."
        ),
        "O roedor mostra os dentes e avança entre os escombros.",
    ),
    "lesma_turfa": RoadCreatureText(
        "🐌",
        (
            "A turfa se mexe em {local}, e algo escuro se solta dela. Uma lesma grossa como um "
            "braço se arrasta na sua direção, deixando um rastro de lodo frio."
        ),
        "A lesma ergue o corpo mole e avança devagar.",
    ),
    "broto_estrangulador": RoadCreatureText(
        "🌿",
        (
            "Um broto de raiz se desenrola numa coluna de {local}, devagar, como um dedo à procura "
            "de apoio. Ao sentir você, ele se vira e começa a se esticar."
        ),
        "O broto se estica e avança para enlaçar você.",
    ),
    "lebre_marco_torto": RoadCreatureText(
        "🐇",
        (
            "Uma lebre para junto de um marco torto em {local} e encara você, imóvel. Os olhos não "
            "piscam. Só quando as patas se firmam você entende: ela não vai fugir."
        ),
        "A lebre bate as patas no chão e avança.",
    ),
    "aferidor_solto": RoadCreatureText(
        "⚙️",
        (
            "Um aferidor solto se arrasta pela plataforma de {local}, as peças rangendo a cada "
            "passo. Ele para e aponta o mecanismo para você, como quem mede o que resta."
        ),
        "O aferidor gira as peças soltas e avança.",
    ),
    "caramujo_horto": RoadCreatureText(
        "🐌",
        (
            "Um caramujo de casca pálida sobe por um canteiro de {local}, deixando um rastro "
            "úmido. "
            "Ao sentir você, recolhe os cornos e vira a casca como escudo."
        ),
        "O caramujo recolhe os chifres e avança.",
    ),
    "enguia_tubo": RoadCreatureText(
        "🐍",
        (
            "Algo escorrega por uma tubulação aberta em {local}. Uma enguia comprida desce até o "
            "chão, luzidia de limo, e se ergue diante de você, de boca aberta."
        ),
        "A enguia se enrola e avança num bote curto.",
    ),
    "creature.altos.pombo_selo": RoadCreatureText(
        "🕊️",
        (
            "Um pombo pousa sobre uma carga lacrada em {local}, bicando o selo, e vira a "
            "cabeça para você."
        ),
        "O pombo bate as asas e mergulha sobre você.",
    ),
    "creature.confins.lebre_dobra": RoadCreatureText(
        "🐇",
        (
            "Uma lebre salta de uma dobra do terreno em {local}, e por um instante há duas "
            "dela no mesmo lugar."
        ),
        "A lebre salta e avança antes que você reaja.",
    ),
    "creature.confins.caranguejo_referencia": RoadCreatureText(
        "🦀",
        (
            "Um caranguejo anda de lado por {local}, as pinças erguidas, medindo a distância "
            "até você."
        ),
        "O caranguejo abre as pinças e avança de lado.",
    ),
}


def road_creature_text(creature_id: str | None) -> RoadCreatureText:
    """Textos da criatura; criatura sem texto cai num texto genérico (nunca quebra a tela)."""
    return ROAD_CREATURE_TEXT.get(creature_id or "", _FALLBACK)


_CREATURE_ID_BY_NAME = {creature.name: creature.creature_id for creature in CREATURE_CATALOG}


def road_creature_text_for_name(name: str | None) -> RoadCreatureText:
    """Acha o texto pelo nome exibido no combate (o inimigo do Desbravar chega como ``enemy``)."""
    return road_creature_text(_CREATURE_ID_BY_NAME.get(name or ""))


# Chefes sem texto de Desbravar e sem emoji de Masmorra: sem isto caíam no 🐺 genérico.
_BOSS_EMOJI = {
    "guardiao_ultimo_rastro": "👣",
    "vigia_partido": "🗿",
    "matriarca_raizes": "🌳",
    "custodio_sem_norte": "🧭",
    "arconte_invertido": "👑",
    "matriz_rubra": "🩸",
    "custodio_quarentena": "☣️",
    "boss.altos.colosso_cinereo": "⛰️",
    "boss.altos.s30.custodio_ultimo_turno": "⏳",
    "boss.confins.regente_fraturado": "📑",
    "boss.confins.s36.verificador_sem_testemunhas": "🔍",
    "boss.cr01.mestre_de_turno": "🔔",
    "boss.cr01.o_que_aguarda_resposta": "✉️",
    "boss_evento.cr01.o_compasso": "📐",
}


def creature_emoji_for_name(name: str | None) -> str | None:
    """Emoji próprio da criatura pelo nome exibido; ``None`` se ela não tem."""
    creature_id = _CREATURE_ID_BY_NAME.get(name or "")
    if creature_id in _BOSS_EMOJI:
        return _BOSS_EMOJI[creature_id]
    if creature_id is None or creature_id not in ROAD_CREATURE_TEXT:
        return None
    return ROAD_CREATURE_TEXT[creature_id].emoji


def fill_local(text: str, location: str) -> str:
    """Troca o ``{local}`` do texto pelo nome do local da luta."""
    return text.replace("{local}", location)


def road_narrations_for_name(name: str | None, location: str) -> tuple[str, ...] | None:
    """Narrações de pareamento da criatura, com o local (``None`` sem texto próprio).

    A primeira é a narração base; as outras vêm de ``ROAD_CREATURE_VARIANTS`` (v1.24).
    """
    creature_id = _CREATURE_ID_BY_NAME.get(name or "")
    if creature_id is None or creature_id not in ROAD_CREATURE_TEXT:
        return None
    texts = (
        ROAD_CREATURE_TEXT[creature_id].narration,
        *ROAD_CREATURE_VARIANTS.get(creature_id, ()),
    )
    return tuple(fill_local(text, location) for text in texts)
