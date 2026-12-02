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
    "dog_cinereo": RoadCreatureText(
        "🐺",
        (
        "Em {local}, um rosnado grave vem da fuligem. Um cão de pelo cinza, costelas"
        "à mostra e focinho sujo, avança sem pressa, farejando o ar como quem já"
        "conhece o seu cheiro."
    ),
        (
        "O animal avança alguns passos, testa a distância e baixa o corpo, pronto"
        "para atacar."
    ),
    ),
    "corvo_fuligem": RoadCreatureText(
        "🐦",
        (
        "Em {local}, um corvo de penas acinzentadas inclina a cabeça e te observa com"
        "um olho só, como quem calcula o peso da sua mochila."
    ),
        "O pássaro abre as asas, espalhando fuligem, e se prepara para avançar.",
    ),
    "alfa_cinereo": RoadCreatureText(
        "🐺",
        (
        "Em {local}, o bando inteiro se cala ao mesmo tempo. Entre os vultos, um cão"
        "maior sai da fumaça, com cicatrizes brancas cruzando o focinho, e se"
        "posiciona no meio da estrada sem nenhum rosnado. Ele já sabe que vai vencer."
    ),
        "O líder ergue a cabeça, reconhece o perigo e avança com o corpo baixo.",
    ),
    "peregrino_calcinado": RoadCreatureText(
        "🧍",
        (
        "Em {local}, um homem de pele queimada arrasta o cajado pela estrada. Ele não"
        "olha para você; murmura uma prece rouca, como se você fosse parte de um"
        "castigo que já viu chegar."
    ),
        "A figura ergue o cajado e avança, sem dizer uma palavra.",
    ),
    "aranha_cinza": RoadCreatureText(
        "🕷️",
        (
        "Em {local}, um fio cinzento cruza o caminho, balançando no vento. Logo as"
        "patas finas aparecem nos galhos, uma a uma, medindo o espaço entre você e a"
        "estrada."
    ),
        "A aranha firma as patas e prepara o bote sobre a estrada.",
    ),
    "cervo_escoriado": RoadCreatureText(
        "🦌",
        (
        "Em {local}, entre as raízes, a pelagem arranhada de um cervo aparece coberta"
        "de cortes e sangue seco. Ele não foge: baixa a cabeça e mostra os chifres,"
        "como quem já lutou muito hoje."
    ),
        "O cervo bate as patas no chão e avança com os chifres baixos.",
    ),
    "carnical_fuligem": RoadCreatureText(
        "🦴",
        (
        "Em {local}, um corpo quase sem pelos se arrasta pela cinza, deixando um"
        "rastro de pó. Ele levanta a cabeça devagar, com um estalo seco no pescoço, e"
        "fareja o ar em sua direção."
    ),
        "A criatura cambaleia em sua direção, sem hesitar.",
    ),
    "mariposa_brasa": RoadCreatureText(
        "🦋",
        (
        "Em {local}, uma mariposa pousa à sua frente, e as asas pulsam em um brilho"
        "que lembra brasa soprada. Cada batida espalha fagulhas que caem sobre a"
        "estrada e somem na cinza."
    ),
        "A mariposa bate as asas e espalha fagulhas ao avançar.",
    ),
    "vigia_rachado": RoadCreatureText(
        "🗿",
        (
        "Em {local}, uma estátua de pedra se move com um rangido longo. Poeira cai"
        "das fendas do corpo enquanto ela vira a cabeça lentamente em sua direção,"
        "como se tivesse esperado por você desde antes da estrada existir."
    ),
        "A pedra estala quando a criatura ergue o braço e avança devagar, mas firme.",
    ),
    "custodio_sem_rosto": RoadCreatureText(
        "🕯️",
        (
        "Em {local}, um capuz vazio se volta para você, sem nenhum rosto por trás. O"
        "guardião não respira nem emite som; apenas se posiciona no caminho, com a"
        "mão erguida como um aviso."
    ),
        "O guardião de capuz ergue a arma e avança sem emitir som.",
    ),
    "custodio_poente": RoadCreatureText(
        "🕯️",
        (
        "Em {local}, a luz do fim de tarde escorre pela armadura de um guardião alto,"
        "que avança contra o sol como se o próprio poente fosse seu inimigo. A cada"
        "passo, a placa de metal solta um clarão vermelho que cega por um instante."
        "Ele não ergue a voz: basta a lança se firmar no chão para você entender que"
        "não há como passar sem lutar."
    ),
        "O guardião firma a lança e avança na direção do caminho.",
    ),
    "viuva_fuligem": RoadCreatureText(
        "🕷️",
        (
        "Em {local}, um fio cinzento pende na sua frente, balançando devagar. Ao"
        "final dele, uma aranha de patas finas gira o corpo para você, paciente, como"
        "quem já sabe que a rede está pronta."
    ),
        "A aranha se move de lado e avança com o bote.",
    ),
    "abutre_marco": RoadCreatureText(
        "🦅",
        (
        "Em {local}, um abutre pousa sobre o marco de pedra da estrada e abre as asas"
        "devagar, avaliando você de cima a baixo. Ele não tem pressa: sabe que a"
        "estrada sempre leva a alguém que vai cair."
    ),
        "O abutre dobra as asas e mergulha de uma vez, sem dar tempo de reação.",
    ),
    "alfa_horizonte": RoadCreatureText(
        "🐺",
        (
        "Em {local}, no alto da colina, uma silhueta pálida se destaca contra o céu."
        "Ela desce devagar, e cada passo deixa uma marca firme no capim, como se o"
        "campo inteiro reconhecesse quem comanda aquela caçada."
    ),
        "O líder firma as patas e mede a distância antes do primeiro ataque.",
    ),
    "alfa_salmoura": RoadCreatureText(
        "🐺",
        (
        "Em {local}, a água da várzea se agita, e um animal enorme se ergue com o"
        "pelo encharcado de sal e lama. Ele sacode o corpo sem pressa, espalhando"
        "gotas que ardem nos olhos, e rosna baixo, sem tirar o olhar de você."
    ),
        "O líder sacode a água do corpo e avança pelo lodo.",
    ),
    "aranha_junco": RoadCreatureText(
        "🕷️",
        (
        "Em {local}, os juncos se abrem sem barulho, e uma aranha de patas longas"
        "aparece entre os caules, quieta, quase transparente contra o verde do"
        "pântano."
    ),
        "A aranha surge do meio dos juncos, pronta para o bote.",
    ),
    "cao_salmoura": RoadCreatureText(
        "🐺",
        (
        "Em {local}, um latido rouco ecoa pela várzea. Um cão encharcado surge da"
        "lama, com os dentes manchados de sal e o pelo colado ao corpo, furioso e sem"
        "hesitar."
    ),
        "O cão baixa o corpo e avança, deixando um rastro de água suja.",
    ),
    "cervo_ferrugem": RoadCreatureText(
        "🦌",
        (
        "Em {local}, entre os juncos, um cervo ergue a cabeça devagar. A pelagem"
        "range como metal velho a cada movimento, e a galhada desce gotejando"
        "ferrugem sobre a água."
    ),
        "O cervo baixa a cabeça e se prepara para investir.",
    ),
    "coletor_hematico": RoadCreatureText(
        "🩸",
        (
        "Em {local}, entre os tubos da várzea, uma figura de vestes manchadas para"
        "junto aos recipientes e vira o rosto devagar. Ela carrega o vermelho seco"
        "das mãos como quem coleta algo há muito tempo, e agora o olhar recai sobre"
        "você, com a calma de quem já decidiu que você será a próxima amostra."
    ),
        "O coletor estende as ferramentas de coleta e avança.",
    ),
    "enxerto_horto": RoadCreatureText(
        "🌱",
        (
        "Em {local}, as mudas se agitam nos canteiros, e uma massa de raízes se"
        "levanta do chão. Os galhos se esticam em sua direção, devagar, como braços"
        "que aprenderam a caminhar."
    ),
        "A criatura estende os galhos e avança arrastando raízes pelo chão.",
    ),
    "errante_valas": RoadCreatureText(
        "🚶",
        (
        "Em {local}, uma figura encharcada sobe do canal, pingando água suja. Ela"
        "para na estrada, em silêncio, e ergue o rosto como quem reconhece você de"
        "algum lugar, ou de algum afogamento."
    ),
        "A figura ergue os braços e avança pela lama.",
    ),
    "escaravelho_canal": RoadCreatureText(
        "🪲",
        (
        "Em {local}, uma carapaça molhada sobe pela margem, brilhando sob a luz"
        "fraca. O besouro para, mede você com as antenas e prepara as patas"
        "dianteiras, pronto para investir."
    ),
        "O escaravelho se ergue nas patas traseiras e avança.",
    ),
    "galgo_meridiano": RoadCreatureText(
        "🐺",
        (
        "Em {local}, uma sombra veloz corta o campo em linha reta. Ela para de"
        "repente, a poucos passos de você, levantando poeira, e a silhueta magra de"
        "um galgo se mostra, com os músculos tensos."
    ),
        "O galgo freia de repente e se lança sobre você.",
    ),
    "garca_ferruginosa": RoadCreatureText(
        "🦩",
        (
        "Em {local}, a garça pousa nos juncos com o bico longo e enferrujado apontado"
        "para você. As penas rangem ao vento, e ela fixa o olhar, imóvel, como uma"
        "lança esperando a hora certa."
    ),
        "A garça abre o bico e mergulha em sua direção.",
    ),
    "lampreia_varzea": RoadCreatureText(
        "🪱",
        (
        "Em {local}, algo se ergue da água turva: uma boca circular, aberta e cheia"
        "de dentes miúdos, que se fecha e se abre devagar, buscando o calor da sua"
        "pele."
    ),
        "A criatura se enrola e avança, buscando se prender a você.",
    ),
    "mariposa_breu_verde": RoadCreatureText(
        "🦋",
        (
        "Em {local}, uma mariposa de asas escuras bate devagar no tronco, e um brilho"
        "esverdeado paira no ar em volta dela. O ar fica pesado de cheiro doce e"
        "resina."
    ),
        "A mariposa se solta do tronco e avança em voo rasante.",
    ),
    "mariposa_eixo": RoadCreatureText(
        "🦋",
        (
        "Em {local}, a mariposa traça círculos cada vez mais fechados ao seu redor,"
        "como se desenhasse no ar uma marca que só ela consegue ler. O zumbido vai"
        "ficando mais próximo."
    ),
        "A mariposa muda de direção e avança de repente.",
    ),
    "mariposa_soro": RoadCreatureText(
        "🦋",
        (
        "Em {local}, a mariposa paira sobre a poça, e gotas pálidas escorrem das asas"
        "finas. Ao tocar o chão, deixam um rastro claro que cheira a sal e a algo"
        "azedo."
    ),
        "A mariposa desce em espiral e avança sobre você.",
    ),
    "portador_rubro": RoadCreatureText(
        "🏺",
        (
        "Em {local}, um homem de mãos tingidas de vermelho segura um recipiente junto"
        "ao peito e avança, pingando a cada passo. O cheiro de ferro chega antes"
        "dele, denso e doce."
    ),
        "O portador ergue o recipiente e avança, deixando um rastro vermelho.",
    ),
    "carrasco_casca": RoadCreatureText(
        "🪓",
        (
        "Em {local}, um golpe seco ecoa na mata. Da sombra de um tronco sai uma"
        "figura de carapaça rachada, que range a cada movimento. Ela se posiciona à"
        "sua frente de ombros tensos, e o silêncio que se segue é pior que qualquer"
        "grito."
    ),
        "A criatura ergue a carapaça e se prepara para golpear.",
    ),
    "serpe_campinas": RoadCreatureText(
        "🐍",
        (
        "Em {local}, a grama alta se abre em linha e uma serpe longa desliza entre os"
        "caules, deixando um rastro de poeira. O corpo se move sem ruído, com a"
        "cabeça sempre baixa, perto do chão."
    ),
        "A serpe arqueia o pescoço e ataca em um bote rápido.",
    ),
    "serpe_eixo": RoadCreatureText(
        "🐍",
        (
        "Em {local}, a serpe avança sem curvas, em linha reta, como se a estrada"
        "inteira tivesse sido traçada para ela. Quando para a poucos passos de você,"
        "a língua bifurcada corta o ar e o silêncio fica pesado como chumbo."
    ),
        "A serpe se enrola e ataca num bote certeiro.",
    ),
    "vigia_meridiano": RoadCreatureText(
        "🗿",
        (
        "Em {local}, uma figura de pedra gira devagar o corpo, com um rangido longo,"
        "e passa a mirar você. A linha do horizonte atrás dela parece ter sido feita"
        "para emoldurar o seu fim."
    ),
        "A estátua gira o corpo e avança em sua direção.",
    ),
    "vigia_hemaris": RoadCreatureText(
        "🗿",
        (
        "Em {local}, um guardião de pedra se desprende da parede da galeria, com"
        "marcas de sangue seco escorrendo pelo corpo. Ele dá um passo à frente, e o"
        "estalo ecoa por todo o corredor."
    ),
        "O guardião dá um passo à frente e ergue a guarda.",
    ),
    "viuva_rubra": RoadCreatureText(
        "🕷️",
        (
        "Em {local}, uma pata afasta as folhas com cuidado, e um abdômen vermelho"
        "vivo aparece no meio da sombra. A aranha se ergue em alerta, e cada pelo do"
        "corpo parece vibrar com a intenção de atacar."
    ),
        "A aranha salta de sob as folhas e avança.",
    ),
    "cervo_horizonte": RoadCreatureText(
        "🦌",
        (
        "Em {local}, o cervo cruza o campo quase sem peso, e o contorno some contra o"
        "céu. Você só o nota quando ele se move, e então ele já está parado diante de"
        "você, como se sempre tivesse estado ali."
    ),
        "O cervo se move devagar e então investe de repente.",
    ),
    "casca_errante": RoadCreatureText(
        "🪵",
        (
        "Em {local}, a casca range e se endireita na estrada, como um tronco que"
        "decidiu caminhar. A madeira estala a cada passo, e cada nó do corpo parece"
        "um olho antigo fixo em você."
    ),
        "A casca range e se inclina, pronta para atacar.",
    ),
    "casco_invertido": RoadCreatureText(
        "🐴",
        (
        "Em {local}, o casco bate no chão com a cabeça virada para trás, e o animal"
        "avança de lado, num trote que não deveria existir. Cada passo é estranho,"
        "como se o corpo tivesse sido montado ao contrário."
    ),
        "A criatura fica parada por um instante e avança com passos invertidos.",
    ),
    "custodio_invertido": RoadCreatureText(
        "🕯️",
        (
        "Em {local}, uma figura caminha de costas na sua direção, balançando uma"
        "lanterna apagada. Cada passo é firme e sem hesitação, e ela só para quando a"
        "sombra dela cobre seus pés."
    ),
        "O guardião gira a lanterna e avança sem olhar para trás.",
    ),
    "gralha_vale": RoadCreatureText(
        "🐦",
        (
        "Em {local}, um grasnado agudo corta a névoa, e a gralha desce até um galho"
        "baixo, de olho em cada gesto seu. As penas ficam úmidas, e o bico se abre"
        "como quem já sabe o que quer."
    ),
        "A gralha desce sobre a estrada e ataca com as garras.",
    ),
    "lobo_musgoso": RoadCreatureText(
        "🐺",
        (
        "Em {local}, o lobo se ergue entre as raízes, e o musgo escorre do pelo a"
        "cada passo. Ele fixa os olhos em você sem pressa, como um caçador que"
        "cresceu junto com a própria mata."
    ),
        "O lobo rosna baixo, abaixa o corpo e avança.",
    ),
    "peregrino_enredado": RoadCreatureText(
        "🧍",
        (
        "Em {local}, o peregrino se debate contra os cipós e, mesmo preso, avança"
        "para você, arrastando o corpo pela trilha. Cada passo é uma luta, mas o"
        "olhar não se afasta do seu."
    ),
        "O peregrino puxa os cipós e avança em sua direção.",
    ),
    "aranha_cipo": RoadCreatureText(
        "🕷️",
        (
        "Em {local}, a aranha se solta de uma trepadeira e cai no caminho, com as"
        "patas verdes abertas como uma armadilha. Ela se firma no chão e fica imóvel,"
        "esperando."
    ),
        "A aranha solta um fio e se lança em sua direção.",
    ),
    "cervo_no": RoadCreatureText(
        "🦌",
        (
        "Em {local}, os cipós se movem sem vento, e o cervo sai da mata com a galhada"
        "entrelaçada e cheia de nós. Ele avança puxando cipós atrás de si, de cabeça"
        "baixa."
    ),
        "O cervo sacode a cabeça e avança com a galhada à frente.",
    ),
    "no_feroz": RoadCreatureText(
        "🌿",
        (
        "Em {local}, a trilha parece se enrolar sobre si mesma, e cada nó da"
        "vegetação aperta um pouco mais ao redor do caminho. A criatura se ergue no"
        "centro, tensa como uma corda prestes a arrebentar, e cada movimento seu faz"
        "os nós estalarem."
    ),
        "A criatura se desenrola de uma vez e avança.",
    ),
    "sanguessuga_turfa": RoadCreatureText(
        "🪱",
        (
        "Em {local}, uma massa escura sai da lama com um estalo molhado e se vira"
        "para você. A boca circular se abre, cheia de dentes miúdos, e o corpo se"
        "estica em sua direção."
    ),
        "A criatura se lança do chão e tenta se prender a você.",
    ),
    "viuva_cipos": RoadCreatureText(
        "🕷️",
        (
        "Em {local}, a aranha desce por um fio verde e para diante de você,"
        "balançando no ar com as patas longas e curvas. Ela não se apressa: a teia"
        "inteira já é território dela, e cada vibração denuncia a sua presença."
    ),
        "A aranha se solta do fio e avança em sua direção.",
    ),
    "vigia_enraizado": RoadCreatureText(
        "🗿",
        (
        "Em {local}, um braço de pedra se ergue no centro do claustro, e as raízes do"
        "chão estalam ao redor. A estátua desperta devagar e fecha a passagem com a"
        "calma de quem nunca precisou correr."
    ),
        "A estátua solta as raízes do chão e avança.",
    ),
    "creature.altos.abutre_fuligem": RoadCreatureText(
        "🦅",
        (
        "Em {local}, o abutre pousa na escarpa, sacudindo as asas cobertas de cinza."
        "Ele fixa o olhar no alto da encosta, e cada batida de asa levanta uma nuvem"
        "que cobre a trilha."
    ),
        "O abutre fecha as asas e mergulha sobre você.",
    ),
    "creature.altos.carcaca_mineral": RoadCreatureText(
        "🪨",
        (
        "Em {local}, a carcaça se levanta entre os escombros com um estalo de pedra."
        "Placas de rocha se ajeitam sobre o corpo, e cada passo faz o chão tremer."
    ),
        "A carcaça range e avança, arrastando pedaços de rocha.",
    ),
    "creature.altos.carneiro_peso": RoadCreatureText(
        "🐏",
        (
        "Em {local}, o carneiro baixa a cabeça pesada e crava as patas na encosta. O"
        "pelo cinzento parece feito de pedra, e os olhos fixam você com uma calma que"
        "não é de paz."
    ),
        "O carneiro baixa a cabeça e investe com toda a força.",
    ),
    "creature.altos.escaravelho_basalto": RoadCreatureText(
        "🪲",
        (
        "Em {local}, o escaravelho estala a carapaça negra e avança por entre as"
        "pedras. Cada passo ecoa como uma batida de martelo, duro e silencioso."
    ),
        "O escaravelho se ergue e avança com as patas firmes.",
    ),
    "creature.altos.lagarto_escoria": RoadCreatureText(
        "🦎",
        (
        "Em {local}, o lagarto se ergue das pedras mornas, soltando fagulhas de"
        "resíduo a cada movimento. A pele coberta de escória raspa a rocha, e o olhar"
        "é de quem já sentiu o calor antes de você."
    ),
        "O lagarto se impulsiona e avança com a cauda batendo no chão.",
    ),
    "creature.altos.lobo_escarpa": RoadCreatureText(
        "🐺",
        (
        "Em {local}, o lobo desce pelas pedras soltas, sem tirar os olhos de você. O"
        "pelo cinza se mistura à poeira da escarpa, e cada passo é firme, como quem"
        "conhece cada pedra do caminho."
    ),
        "O lobo rosna e avança pela trilha estreita.",
    ),
    "creature.altos.morcego_chamine": RoadCreatureText(
        "🦇",
        (
        "Em {local}, o morcego cai da fumaça, batendo asas sujas de fuligem. Um"
        "guincho agudo ecoa, e ele se lança em direção ao seu rosto com a precisão de"
        "quem já voou em chaminés."
    ),
        "O morcego mergulha em voo rápido sobre você.",
    ),
    "creature.altos.quebra_cabos": RoadCreatureText(
        "⛓️",
        (
        "Em {local}, as correntes rangem e a criatura se posta entre os cabos de"
        "ferro, arrastando elos soltos. O metal geme sob seu peso, e cada passo faz"
        "um estalo metálico na escarpa."
    ),
        "A criatura arranca um cabo do chão e avança contra você.",
    ),
    "creature.altos.vigia_carga": RoadCreatureText(
        "🗿",
        (
        "Em {local}, a figura ergue o olhar dos fardos e se vira, devagar, para você."
        "A postura é de quem passou horas de guarda e não tem paciência para visitas."
    ),
        "O guarda ergue a lança e avança sem pressa.",
    ),
    "elite.altos.devorador_escoria": RoadCreatureText(
        "👹",
        (
        "Em {local}, os rejeitos do monte começam a se mover sozinhos. Uma massa"
        "enorme se levanta do lixo de metal e pedra, pingando resíduo das mandíbulas,"
        "e a fome que emana dela faz a escarpa inteira ficar em silêncio. Ela não tem"
        "pressa: sabe que tudo que cai ali acaba sendo devorado."
    ),
        "A criatura abre a boca e avança, arrastando pedaços de escória.",
    ),
    "elite.altos.quebra_escarpas": RoadCreatureText(
        "🪨",
        (
        "Em {local}, duas pedras batem uma na outra, e o estrondo faz a encosta"
        "tremer. A criatura se ergue no meio dos rolamentos, com braços de rocha que"
        "se fecham como um torno, e avança sem pressa, abrindo caminho."
    ),
        "A criatura levanta um bloco de pedra e se lança contra você.",
    ),
    "elite.altos.supervisor_carga": RoadCreatureText(
        "🦺",
        (
        "Em {local}, o bastão de ferro bate na palma da mão a cada passo, marcando um"
        "ritmo que parece cobrar cada movimento seu. A figura se aproxima com a"
        "postura de quem já anotou tudo no livro de carga."
    ),
        "O supervisor bate o bastão no chão e avança para cima de você.",
    ),
    "creature.confins.andarilho_repetido": RoadCreatureText(
        "🚶",
        (
        "Em {local}, ele surge de novo, com o mesmo passo, na mesma curva da estrada."
        "O corpo parece idêntico ao de antes, e ainda assim você sente que ele nunca"
        "esteve tão perto."
    ),
        "O andarilho para, vira-se devagar e avança em sua direção.",
    ),
    "creature.confins.aranha_limiar": RoadCreatureText(
        "🕷️",
        (
        "Em {local}, os fios brilham na fronteira entre a estrada e a névoa. A aranha"
        "se firma no meio deles, quieta e atenta, medindo o limite entre os dois"
        "mundos."
    ),
        "A aranha atravessa o fio num salto e ataca.",
    ),
    "creature.confins.cao_nevoa": RoadCreatureText(
        "🐺",
        (
        "Em {local}, o cão se desenha aos poucos na névoa, e só os olhos brilhantes"
        "denunciam o corpo. Cada passo parece levá-lo para longe, e ainda assim ele"
        "está ao seu lado."
    ),
        (
        "O cão se dissolve por um instante e reaparece ao seu lado, pronto para"
        "atacar."
    ),
    ),
    "creature.confins.casca_reflexo": RoadCreatureText(
        "🪵",
        (
        "Em {local}, a casca se move na poça, e a imagem dela chega antes do corpo."
        "Você vê o reflexo se mexer, e só depois a madeira real se levanta, devagar."
    ),
        "A casca gira e avança, com a imagem refletida se movendo antes dela.",
    ),
    "creature.confins.cervo_passo_duplo": RoadCreatureText(
        "🦌",
        (
        "Em {local}, o cervo caminha, e as pegadas aparecem duas vezes, uma atrás da"
        "outra. Ele se move em dois tempos, como se cada passo fosse dado em dois"
        "lugares ao mesmo tempo."
    ),
        "O cervo dá dois passos e investe antes que você reaja.",
    ),
    "creature.confins.gralha_duas_sombras": RoadCreatureText(
        "🐦",
        (
        "Em {local}, a gralha grasna, e cada sombra no chão se move por conta"
        "própria. A ave pousa entre as duas e observa você com olhos que não parecem"
        "obedecer à luz."
    ),
        "A gralha levanta voo e ataca em rasante.",
    ),
    "creature.confins.mariposa_sem_horizonte": RoadCreatureText(
        "🦋",
        (
        "Em {local}, a mariposa voa em círculos que não parecem ter fim. Ao redor"
        "dela, o ar não tem limite, e de repente ela passa a voar em sua direção."
    ),
        "A mariposa muda de direção e avança sobre você.",
    ),
    "creature.confins.sanguessuga_palida": RoadCreatureText(
        "🪱",
        (
        "Em {local}, um rastro claro surge na terra molhada, e a sanguessuga rasteja"
        "em sua direção, com o corpo mole se contraindo a cada passo. Ela não tem"
        "pressa, e a terra parece reconhecer o seu peso."
    ),
        "A sanguessuga se ergue e tenta se prender a você.",
    ),
    "creature.confins.vigia_desfasado": RoadCreatureText(
        "🗿",
        (
        "Em {local}, a figura aparece diante de você e, no mesmo instante, atrás de"
        "você. Dois pares de olhos vazios se fixam no seu corpo, e a estrada parece"
        "ter se dobrado em torno de vocês."
    ),
        "A figura surge à sua frente e avança com a guarda erguida.",
    ),
    "elite.confins.custodio_desfasado": RoadCreatureText(
        "🕯️",
        (
        "Em {local}, o guardião avança, e a sombra dele chega um instante depois do"
        "corpo. O tempo parece se partir ao meio, e cada passo ecoa em dois momentos"
        "diferentes, como se ele caminhasse em dois dias ao mesmo tempo."
    ),
        "O guardião surge à sua frente e ataca antes que você perceba o movimento.",
    ),
    "elite.confins.predador_duas_pegadas": RoadCreatureText(
        "🐾",
        (
        "Em {local}, um rosnado baixo chega de dois lugares ao mesmo tempo. Marcas"
        "duplas surgem na terra, e o predador se mostra enorme e calmo, como se a"
        "estrada inteira fosse o território dele e você apenas um visitante."
    ),
        "O predador salta de dois lugares ao mesmo tempo e ataca.",
    ),
    "elite.confins.viuva_intervalo": RoadCreatureText(
        "🕷️",
        (
        "Em {local}, a aranha estica um fio de uma pausa a outra e desce por ele,"
        "devagar, como se o intervalo entre dois instantes fosse uma teia. Cada"
        "respiração sua parece alongar o tempo em volta dela."
    ),
        "A aranha se contrai e lança um fio em sua direção.",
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


def fill_local(text: str, location: str) -> str:
    """Troca o ``{local}`` do texto pelo nome do local da luta."""
    return text.replace("{local}", location)


def road_narrations_for_name(name: str | None, location: str) -> tuple[str, ...] | None:
    """As 3 narrações de pareamento da criatura, com o local (``None`` sem texto próprio)."""
    from asterion.bot.road_narrative_variants import EXTRA_NARRATIONS

    creature_id = _CREATURE_ID_BY_NAME.get(name or "")
    if creature_id is None or creature_id not in ROAD_CREATURE_TEXT:
        return None
    return tuple(
        fill_local(text, location)
        for text in (
            ROAD_CREATURE_TEXT[creature_id].narration,
            *EXTRA_NARRATIONS.get(creature_id, ()),
        )
    )
