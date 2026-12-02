"""Variações de narração do Desbravar (PvE): 2 extras por criatura.

A narração principal de cada criatura fica em ``road_combat_text.ROAD_CREATURE_TEXT``.
O texto pode conter ``{local}``, preenchido pelo nome do local da luta.
"""

EXTRA_NARRATIONS: dict[str, tuple[str, str]] = {
    "dog_cinereo": (
        (
        "Em {local}, o vento vira e leva a fumaça para longe, revelando um vulto"
        "baixo e atento, de olhos fixos em você. Ele não late. Espera."
    ),
        (
        "Em {local}, patas silenciosas sobre a cinza. O animal ergue o focinho, mede"
        "a distância com calma e encolhe o corpo, como quem já decidiu que você é a"
        "próxima refeição."
    ),
    ),
    "corvo_fuligem": (
        (
        "Em {local}, algo bate asas num galho seco. Quando você se vira, há um corvo"
        "coberto de fuligem, com o bico aberto, pronto para decidir se você é carniça"
        "ou ameaça."
    ),
        (
        "Em {local}, um grasnado seco rompe o silêncio da estrada. As penas soltam"
        "cinza a cada movimento, e o pássaro desce devagar, como quem anuncia algo."
    ),
    ),
    "alfa_cinereo": (
        (
        "Em {local}, não há latido nem rosnado. O líder do bando cruza a estrada"
        "devagar, cabeça alta, e cada passo levanta cinza como se marcasse território"
        "com o próprio corpo. Os outros recuam para deixá-lo passar."
    ),
        (
        "Em {local}, entre as cinzas, dois olhos âmbar se acendem, e então o resto do"
        "corpo se revela: um animal enorme, de pelo sujo e cicatrizes antigas. Ele"
        "olha para você como quem avalia uma presa que já sabe que não vai escapar."
    ),
    ),
    "peregrino_calcinado": (
        (
        "Em {local}, os passos são lentos e ritmados. Do capuz esfarrapado saem"
        "palavras sem fôlego, e as mãos, marcadas por queimaduras antigas, se fecham"
        "em volta do cajado."
    ),
        (
        "Em {local}, a cinza se levanta em volta de uma figura curvada. Ela ergue o"
        "rosto, e por um instante você vê a pele em carne viva antes que ela volte a"
        "encarar o chão."
    ),
    ),
    "aranha_cinza": (
        (
        "Em {local}, a aranha desce devagar pela própria linha de seda, e a cinza cai"
        "dela como poeira de um livro velho. Ela não tem pressa: o chão inteiro já é"
        "teia."
    ),
        (
        "Em {local}, algo se move na copa da árvore. Um corpo cinzento e magro se"
        "firma nas patas e se deixa cair, rente ao chão, com a calma de quem espera o"
        "inseto certo."
    ),
    ),
    "cervo_escoriado": (
        (
        "Em {local}, um estalo de galho seco e o cervo se revela, com a pele riscada"
        "por espinhos e um olhar que não pede piedade. Ele bate o casco no chão, uma"
        "vez, e não recua."
    ),
        (
        "Em {local}, o cheiro de terra molhada se mistura ao de carne ferida. O"
        "animal surge das raízes, manco mas firme, e encara você com a teimosia de"
        "quem já sobreviveu a muita coisa."
    ),
    ),
    "carnical_fuligem": (
        (
        "Em {local}, o cheiro de carne queimada chega antes da criatura. Ela se põe"
        "de pé entre os ossos espalhados na estrada e avança com a cabeça pendendo"
        "para o lado."
    ),
        (
        "Em {local}, algo se move debaixo de uma pilha de cinza. Dedos longos e secos"
        "se apoiam no chão, e a criatura se ergue, faminta, sem nenhum som além do"
        "ranger das juntas."
    ),
    ),
    "mariposa_brasa": (
        (
        "Em {local}, o ar esquenta de repente. Entre as faíscas, um inseto grande e"
        "brilhante se aproxima, com as asas abertas como um carvão que ainda respira."
    ),
        (
        "Em {local}, pequenas brasas flutuam no ar, e no meio delas surge a mariposa,"
        "trêmula e luminosa. O calor da asa queima a poeira de perto, e ela se"
        "aproxima como se quisesse ver o seu rosto."
    ),
    ),
    "vigia_rachado": (
        (
        "Em {local}, a pedra racha em cada articulação quando a criatura dá o"
        "primeiro passo. Ela ergue um braço rachado e bloqueia a passagem, sem pressa"
        "e sem hesitação."
    ),
        (
        "Em {local}, fendas se abrem no torso de pedra, e lá dentro algo brilha,"
        "fraco. A figura imóvel estala o pescoço e se volta para você, como uma"
        "sentinela que nunca foi dispensada do posto."
    ),
    ),
    "custodio_sem_rosto": (
        (
        "Em {local}, a armadura range baixinho enquanto a figura se aproxima. Sob o"
        "capuz não há olhos, mas você sente o peso do olhar, e a passagem se fecha"
        "sem uma palavra."
    ),
        (
        "Em {local}, ninguém ouviu o passo. Quando você nota, o guardião de capuz já"
        "está ali, firme, de mão estendida, como quem cobra uma passagem que você"
        "ainda não sabe que deve."
    ),
    ),
    "custodio_poente": (
        (
        "Em {local}, a sombra dele chega à estrada antes do corpo. Quando a armadura"
        "reflete o último sol, o guardião surge por inteiro, marcado de cicatrizes do"
        "que parece ter sido uma longa vigília. Ele ergue a lança com calma: quem"
        "guardou o fim do dia não aceita ser contornado."
    ),
        (
        "Em {local}, o som de metal arrastado sobre pedra anuncia a chegada. Um"
        "guardião de armadura riscada pelo sol bloqueia a estrada, o rosto escondido"
        "na sombra do elmo. Por trás da viseira, nada se mexe além do brilho do"
        "poente, que parece pulsar a cada respiração dele."
    ),
    ),
    "viuva_fuligem": (
        (
        "Em {local}, a cinza desce em espiral pelo ar, e uma aranha magra se deixa"
        "descer até o chão. Ela pousa sem fazer barulho e começa a arrastar as patas,"
        "uma a uma, em sua direção."
    ),
        (
        "Em {local}, algo se move no ar cinza, e um fio se estica até a sua altura."
        "Na ponta dele, o corpo escuro e delicado da aranha se revela, imóvel, com as"
        "patas dianteiras já armadas para o bote."
    ),
    ),
    "abutre_marco": (
        (
        "Em {local}, uma sombra passa pelo chão, e o abutre desce em círculos, cada"
        "volta mais baixa. O bico se abre num grasnado seco, e as penas cinzentas se"
        "erguem como quem se prepara para receber o que restar."
    ),
        (
        "Em {local}, o chão esfria sob a sombra de asas largas. Um abutre desce do"
        "marco com calma calculada, o pescoço nu esticado para frente, e fixa os"
        "olhos em você como quem já sabe o que vai acontecer."
    ),
    ),
    "alfa_horizonte": (
        (
        "Em {local}, o campo se cala de uma vez. Um lobo de pelagem clara e postura"
        "de líder caminha em sua direção, firme e silencioso, com a cabeça baixa e os"
        "olhos fixos em você. Não há rosnado; há um peso que faz a grama curvar."
    ),
        (
        "Em {local}, o vento para. Quando a criatura aparece no horizonte, o campo"
        "inteiro parece prender a respiração. O líder se aproxima com passos medidos,"
        "sabendo que aquela não será uma luta pequena, e você sente que ele já a"
        "contou nos próprios passos."
    ),
    ),
    "alfa_salmoura": (
        (
        "Em {local}, da lama rasa surge o líder do bando, a pelagem escura pingando"
        "sal e ferrugem. Ele se arrasta para a margem com a cabeça alta, e o cheiro"
        "de água estagnada chega antes dele, denso e amargo."
    ),
        (
        "Em {local}, a várzea silencia. Quando o animal se levanta, a lama escorre"
        "pelo peito largo e pelas costas marcadas por cicatrizes de sal. Ele não"
        "ataca de imediato: caminha em círculos, medindo você com a calma de quem"
        "conhece cada poça do terreno."
    ),
    ),
    "aranha_junco": (
        (
        "Em {local}, um caule seco balança, e a aranha desce dele com uma lentidão"
        "quase elegante. Ao tocar a lama, firma as patas e avança, pronta para o"
        "bote, sem fazer nenhum som."
    ),
        (
        "Em {local}, você só percebe o movimento quando a teia já está esticada entre"
        "os juncos. A aranha se mostra em silêncio, e o corpo longo se move como se a"
        "água fosse apenas mais um caminho."
    ),
    ),
    "cao_salmoura": (
        (
        "Em {local}, o cão arrasta as patas na água suja e mostra os dentes"
        "amarelados pelo sal. Seu rosnado é grave, cheio de raiva antiga, e cada"
        "passo deixa um rastro de água escura."
    ),
        (
        "Em {local}, algo surge da névoa do charco: um cão de pelo ensopado, orelhas"
        "baixas e olhar cortante. Ele não late mais; apenas se aproxima, rente à"
        "lama, como quem já aprendeu que a presa não foge."
    ),
    ),
    "cervo_ferrugem": (
        (
        "Em {local}, o som é de metal sendo dobrado: o cervo se move entre as hastes"
        "secas, o corpo rangendo a cada passo. Quando vira o rosto para você, a"
        "galhada raspa o ar e deixa um cheiro forte de ferro."
    ),
        (
        "Em {local}, a água rasa se agita. Um cervo de pelagem enferrujada se mostra"
        "entre os caules, parado, com olhos apagados que, mesmo assim, se fixam em"
        "você como lâminas sem fio."
    ),
    ),
    "coletor_hematico": (
        (
        "Em {local}, o som de vidro batendo anuncia a chegada. Um coletor de passos"
        "metódicos avança com as ferramentas erguidas, e o líquido nos frascos"
        "escorre pelas bordas. Ele não desvia o olhar nem para piscar: a coleta é o"
        "único propósito que ainda o move."
    ),
        (
        "Em {local}, frascos tilintam na escuridão, e uma silhueta de tronco curvado"
        "se revela, com as mãos manchadas de sangue seco e um sorriso que não chega"
        "aos olhos. Ele não grita. Apenas estende os instrumentos e avança, como quem"
        "mede o seu valor em cada gota que pode tirar de você."
    ),
    ),
    "enxerto_horto": (
        (
        "Em {local}, um estalo de madeira seca: uma rede de raízes se desenrola entre"
        "os canteiros, abrindo caminho pela terra revolvida. Cada ponta busca você,"
        "lenta e teimosa."
    ),
        (
        "Em {local}, o cheiro de terra úmida fica mais forte. Do meio das mudas, uma"
        "forma de galhos entrelaçados se ergue, e as raízes arrastadas pelo chão"
        "apontam para você como dedos famintos."
    ),
    ),
    "errante_valas": (
        (
        "Em {local}, passos arrastados ecoam no fundo da vala. A roupa colada ao"
        "corpo escorre lodo a cada movimento, e a figura avança sem pressa, com os"
        "braços pendendo ao lado."
    ),
        (
        "Em {local}, o canal ainda goteja quando ela aparece. Os cabelos molhados"
        "caem sobre o rosto, e por baixo deles um olhar parado acompanha cada passo"
        "seu, como se houvesse esperado muito tempo por alguém vivo."
    ),
    ),
    "escaravelho_canal": (
        (
        "Em {local}, um estalo seco vem da água, e o escaravelho surge com o corpo"
        "arqueado, espalhando lama pela margem. Ele não recua; avança empurrando o"
        "barro à frente."
    ),
        (
        "Em {local}, a superfície do canal se fecha sobre si mesma e, em seguida, a"
        "carapaça negra emerge, cheia de limo. O inseto se ergue nas patas traseiras,"
        "o corpo tenso, pronto para o primeiro golpe."
    ),
    ),
    "galgo_meridiano": (
        (
        "Em {local}, o campo treme sob passos rápidos. O animal dá a volta em um arco"
        "perfeito e se posiciona, o peito baixo e a cabeça erguida, sem desviar o"
        "olhar de você."
    ),
        (
        "Em {local}, um vulto passa rente ao chão, rápido demais para ser seguido."
        "Quando se detém, o galgo se mostra inteiro, ofegante e impaciente, esperando"
        "apenas o momento de disparar de novo."
    ),
    ),
    "garca_ferruginosa": (
        (
        "Em {local}, um bater de asas pesado quebra o silêncio dos juncos. A garça"
        "levanta voo, as penas soltando ferrugem no ar, e mergulha em sua direção com"
        "o bico à frente."
    ),
        (
        "Em {local}, você vê primeiro a sombra na água. Depois, o pássaro se revela"
        "entre os caules, de pescoço curvado e bico metálico, pronto para atacar sem"
        "pressa."
    ),
    ),
    "lampreia_varzea": (
        (
        "Em {local}, a lama escorrega pela margem e uma massa escura se enrola na"
        "água. A criatura avança com o corpo mole e a boca redonda, procurando onde"
        "se prender."
    ),
        (
        "Em {local}, o som de sucção vem da água rasa. A lampreia se ergue inteira,"
        "guiada apenas pelo cheiro, e se estica em sua direção com uma paciência que"
        "embrulha o estômago."
    ),
    ),
    "mariposa_breu_verde": (
        (
        "Em {local}, do tronco, um brilho verde se solta e se aproxima sem ruído. A"
        "mariposa avança em voo baixo, as asas escuras quase invisíveis contra a"
        "mata."
    ),
        (
        "Em {local}, o breu da mata engole o som. Só o brilho verde se move, e depois"
        "a mariposa se revela, grande e silenciosa, voando em linha direta até você."
    ),
    ),
    "mariposa_eixo": (
        (
        "Em {local}, o ar vibra e a criatura surge girando, com as asas batendo em um"
        "ritmo que parece um relógio. Cada volta a aproxima mais de você."
    ),
        (
        "Em {local}, você percebe o padrão só depois: a mariposa gira em torno de um"
        "ponto invisível, e esse ponto é você. Quando ela se solta do círculo, o voo"
        "fica rápido e direto."
    ),
    ),
    "mariposa_soro": (
        (
        "Em {local}, um bater leve e úmido. A mariposa desce até a sua altura,"
        "espalhando um líquido claro que brilha sob a luz fraca, e se aproxima sem"
        "hesitar."
    ),
        (
        "Em {local}, no meio da névoa, as asas pálidas se mostram gotejando. O inseto"
        "desce em espiral, como se fosse deixar uma marca em você antes do primeiro"
        "toque."
    ),
    ),
    "portador_rubro": (
        (
        "Em {local}, ele não olha para a estrada: olha para o frasco vermelho que"
        "aperta contra o corpo, como quem leva algo sagrado. Quando finalmente ergue"
        "os olhos para você, o líquido escorre pelo pulso."
    ),
        (
        "Em {local}, passos molhados ecoam na várzea. O portador surge com as mãos"
        "vermelhas e o rosto sereno, e avança devagar, como quem leva uma oferenda e"
        "já escolheu quem vai receber."
    ),
    ),
    "carrasco_casca": (
        (
        "Em {local}, a casca estala quando a criatura se levanta do tronco, com as"
        "placas se abrindo como uma armadura mal fechada. Ela não ataca de imediato:"
        "gira o corpo devagar, testando a distância, e a madeira ao redor parece se"
        "encolher."
    ),
        (
        "Em {local}, uma figura de carapaça espessa, marcada por golpes antigos, se"
        "mostra entre as árvores, com o corpo inteiro pronto para descer sobre você."
        "Cada rachadura da casca parece registrar uma execução anterior, e ela avança"
        "como quem já sabe exatamente onde bater."
    ),
    ),
    "serpe_campinas": (
        (
        "Em {local}, o capim se curva à sua frente e, depois, uma cabeça se ergue"
        "entre as hastes, sibilando baixo. As escamas empoeiradas refletem a luz"
        "pálida do campo."
    ),
        (
        "Em {local}, você sente antes de ver: a grama vibra sob um peso comprido que"
        "se move em zigue-zague. Quando a serpe se mostra, arqueia o pescoço e encara"
        "você, pronta para o bote."
    ),
    ),
    "serpe_eixo": (
        (
        "Em {local}, uma linha reta se marca na terra, e a serpe termina nela, longa"
        "e imóvel, com o corpo tenso sob as escamas. Ela não precisa se mexer para"
        "deixar claro que já escolheu o ponto exato onde vai atacar."
    ),
        (
        "Em {local}, o campo se abre em um corredor de poeira, e no fim dele a serpe"
        "se ergue, imensa e silenciosa. Os olhos frios se fixam em você, e cada"
        "músculo do corpo longo parece calcular o momento certo de se soltar."
    ),
    ),
    "vigia_meridiano": (
        (
        "Em {local}, no limite do campo, uma estátua se destaca contra o céu. Sem"
        "piscar, ela dá um passo de pedra e começa a girar, até encarar você de"
        "frente."
    ),
        (
        "Em {local}, a pedra vibra e o corpo dela se volta lentamente, poeira caindo"
        "dos ombros. Seus olhos vazios encontram os seus, e você entende que foi"
        "observado desde o início da estrada."
    ),
    ),
    "vigia_hemaris": (
        (
        "Em {local}, o sangue seco estala sobre a pedra enquanto a figura se move."
        "Ela ergue a guarda de braços abertos e bloqueia a passagem entre as"
        "galerias, sem uma palavra."
    ),
        (
        "Em {local}, entre as sombras, algo se solta da parede. Uma forma de pedra e"
        "sangue dá um passo, depois outro, e para diante de você com a postura de"
        "quem nunca deixou ninguém passar."
    ),
    ),
    "viuva_rubra": (
        (
        "Em {local}, um vermelho intenso brilha sob as folhas. A aranha se arma"
        "devagar, as patas se encolhendo em volta do corpo, pronta para saltar com a"
        "precisão de quem já pegou presas maiores."
    ),
        (
        "Em {local}, a folhagem se mexe, e de dentro dela sai uma aranha de corpo"
        "vermelho e pernas longas. Ela não se apressa: gira devagar a cabeça e fixa"
        "em você olhos pequenos e cruéis, enquanto a teia brilha sob a luz."
    ),
    ),
    "cervo_horizonte": (
        (
        "Em {local}, uma silhueta pálida atravessa o limite do campo. Ao se"
        "aproximar, o cervo parece mais transparente do que deveria, e seus olhos"
        "brilham como duas brasas frias."
    ),
        (
        "Em {local}, o vento sopra e o cervo se desfaz na luz, depois reaparece a"
        "poucos passos, de cabeça erguida. Ele não parece real por completo, mas o"
        "peso das patas afunda no capim."
    ),
    ),
    "casca_errante": (
        (
        "Em {local}, madeira estalando, passos pesados. A criatura se ergue da beira"
        "da estrada, com raízes arrastando pelo chão, e bloqueia o caminho como uma"
        "árvore que não aceita ser ultrapassada."
    ),
        (
        "Em {local}, um rumor de folhas secas anuncia a aproximação. Quando o tronco"
        "se move, a casca racha em linhas finas, e você percebe que ele já andou"
        "muito e agora se cansou de esperar."
    ),
    ),
    "casco_invertido": (
        (
        "Em {local}, um trote esquisito ecoa no campo. A criatura se aproxima com a"
        "cabeça torcida, olhos no seu rosto e corpo de lado, sem perder a firmeza das"
        "patas."
    ),
        (
        "Em {local}, a poeira sobe em um ritmo errado. O cavalo avança de costas para"
        "o próprio destino, cabeça girada para você, e para a poucos passos com um"
        "relincho baixo e seco."
    ),
    ),
    "custodio_invertido": (
        (
        "Em {local}, sem virar o rosto, o guardião para a poucos passos e ergue a"
        "lanterna morta, como se ela ainda pudesse iluminar algo. O vazio da luz"
        "parece pesar mais do que qualquer armadura."
    ),
        (
        "Em {local}, a lanterna sem chama oscila no ar, e o guardião surge de costas,"
        "com a postura de quem vigia algo que está atrás de você. Quando finalmente"
        "se vira, o rosto é o que você menos esperava ver."
    ),
    ),
    "gralha_vale": (
        (
        "Em {local}, um bater de asas cruza o vale, e a gralha pousa, inclinando a"
        "cabeça para estudar você. Ela não pia nem se mexe: só observa, e espera o"
        "momento de atacar."
    ),
        (
        "Em {local}, a névoa se rasga com um som áspero. A gralha desce sobre a"
        "estrada com garras abertas, e ao tocar o chão encara você com uma"
        "inteligência inquietante."
    ),
    ),
    "lobo_musgoso": (
        (
        "Em {local}, um rosnado úmido vem do mato. O lobo surge coberto de musgo e"
        "lama, o corpo baixo e a respiração pesada, avançando em silêncio pela"
        "trilha."
    ),
        (
        "Em {local}, a floresta fica quieta de repente. Entre as folhas, um animal"
        "coberto de verde se mostra, com os olhos fixos em você e o pelo pingando de"
        "umidade, pronto para o bote."
    ),
    ),
    "peregrino_enredado": (
        (
        "Em {local}, os cipós se mexem antes dele, puxando seus braços e pernas."
        "Ainda assim, ele se aproxima devagar, com a determinação de quem já não tem"
        "mais nada a perder."
    ),
        (
        "Em {local}, a mata se agita em volta de uma figura presa em teias verdes."
        "Ele ergue a cabeça e, mesmo com os cipós apertando, dá mais um passo na sua"
        "direção."
    ),
    ),
    "aranha_cipo": (
        (
        "Em {local}, entre as folhas, fios verdes se esticam sem vento. A aranha"
        "mostra o corpo, de patas longas e brilhantes, e começa a se aproximar pelos"
        "cipós."
    ),
        (
        "Em {local}, um fio se estica do alto e a aranha desce até o chão, lenta e"
        "precisa. Cada perna toca a terra com cuidado, como se estivesse medindo o"
        "espaço para o bote."
    ),
    ),
    "cervo_no": (
        (
        "Em {local}, o cervo balança a galhada e uma rede de plantas se arrasta junto"
        "com ele. Os olhos dele são calmos, quase tristes, e os passos fazem a trilha"
        "vibrar."
    ),
        (
        "Em {local}, na clareira, o cervo ergue a cabeça e os cipós caem dele em"
        "cascata. A galhada presa por nós avança em sua direção, pesada e sem"
        "hesitação."
    ),
    ),
    "no_feroz": (
        (
        "Em {local}, o chão se contorce em nós verdes. Uma massa de cipós e raízes se"
        "ergue com um rangido seco, e o centro dela pulsa como um coração apertado."
        "Antes do golpe, a trilha inteira se fecha em volta de você."
    ),
        (
        "Em {local}, você sente a trilha se fechar antes de ver a criatura. Quando"
        "ela se mostra, é um emaranhado de nós firmes, que se desfazem de uma vez"
        "para atacar. Cada volta de cipó parece saber exatamente onde o seu corpo vai"
        "ceder."
    ),
    ),
    "sanguessuga_turfa": (
        (
        "Em {local}, do charco, a criatura se estica devagar, com o corpo coberto de"
        "turfa. Ela sente o calor da sua pele e se inclina para o seu lado, pronta"
        "para se prender."
    ),
        (
        "Em {local}, a lama borbulha e a sanguessuga surge, inchada e viscosa, com"
        "uma boca que se fecha e se abre sem parar. Ela avança rente ao chão,"
        "buscando onde morder."
    ),
    ),
    "viuva_cipos": (
        (
        "Em {local}, as trepadeiras vibram, e no centro de uma teia verde surge a"
        "aranha. O corpo é grande, as patas se abrem devagar, e ela encara você como"
        "quem já sabe que a presa não consegue escapar dos fios."
    ),
        (
        "Em {local}, a mata inteira parece ter se fechado em torno de uma única"
        "criatura. A aranha se mostra no meio da teia, paciente, com o corpo imóvel e"
        "olhos que brilham a cada movimento que você faz para tentar fugir."
    ),
    ),
    "vigia_enraizado": (
        (
        "Em {local}, no silêncio do claustro, uma figura de pedra se solta do chão."
        "As raízes se levantam como veias, e o corpo rígido gira para bloquear o"
        "caminho."
    ),
        (
        "Em {local}, algo estala sob seus pés. A estátua, presa ao chão por raízes"
        "grossas, se solta com um rangido longo e encara você, firme, como se tivesse"
        "esperado séculos por alguém que chegasse até ali."
    ),
    ),
    "creature.altos.abutre_fuligem": (
        (
        "Em {local}, um grasnado baixo ecoa pela pedra. O abutre desce das torres de"
        "fuligem com as asas abertas, avaliando você antes de se decidir."
    ),
        (
        "Em {local}, o vento da encosta traz um cheiro de queimado. Um abutre de"
        "penas sujas mergulha sobre a trilha e para diante de você, com o bico pronto"
        "e a cabeça baixa."
    ),
    ),
    "creature.altos.carcaca_mineral": (
        (
        "Em {local}, entre os escombros, a carcaça se põe de pé, arrastando pedra"
        "contra pedra. Ela gira a cabeça lentamente, procurando algo para destruir."
    ),
        (
        "Em {local}, um ranger longo ecoa pela escarpa. A carcaça se desprende do"
        "monte de pedras, e o corpo de minerais partidos avança com um peso que"
        "parece vindo do centro da montanha."
    ),
    ),
    "creature.altos.carneiro_peso": (
        (
        "Em {local}, um passo firme sobre a pedra e o carneiro encara você, pronto"
        "para investir. A cabeça grande oscila de leve, medindo o espaço entre vocês."
    ),
        (
        "Em {local}, a encosta vibra sob um peso que não cabe no corpo do animal. O"
        "carneiro se ergue, os chifres curvados em direção a você, e espera o momento"
        "de avançar."
    ),
    ),
    "creature.altos.escaravelho_basalto": (
        (
        "Em {local}, das rochas escuras, um inseto de casco brilhante se ergue, com"
        "patas firmes e olhos que refletem a luz do penhasco. Ele se move sem nenhum"
        "som além do raspar da carapaça."
    ),
        (
        "Em {local}, a pedra se abre em uma fenda e o escaravelho surge, tão escuro"
        "quanto o basalto que o cerca. Ele avança devagar, como uma pedra que"
        "aprendeu a caminhar."
    ),
    ),
    "creature.altos.lagarto_escoria": (
        (
        "Em {local}, um raspar de garras sobre a escória anuncia o lagarto. Ele se"
        "impulsiona e avança com a cauda batendo no chão, fazendo pedras rolarem pela"
        "encosta."
    ),
        (
        "Em {local}, o calor sobe do chão e o lagarto aparece, com o corpo coberto de"
        "fuligem quente. Ele encara você imóvel por um instante, antes de se lançar"
        "com a força de quem vive sobre brasas."
    ),
    ),
    "creature.altos.lobo_escarpa": (
        (
        "Em {local}, um uivo curto ecoa no penhasco e o lobo surge na trilha, de"
        "pelagem cinzenta e olhar atento. Ele não rosna; apenas se posiciona, como"
        "quem já escolheu o lugar do ataque."
    ),
        (
        "Em {local}, pedras rolam pela encosta antes de o lobo aparecer. Ele para na"
        "beirada, o corpo tenso, e observa você com a paciência de um caçador que"
        "sabe que a montanha não tem saída."
    ),
    ),
    "creature.altos.morcego_chamine": (
        (
        "Em {local}, uma sombra desce da chaminé, e o ar se enche de poeira. O"
        "morcego avança em voo rápido, com as asas sujas batendo contra o vento da"
        "escarpa."
    ),
        (
        "Em {local}, você escuta o guincho antes de ver a criatura. O morcego"
        "mergulha da fumaça com as asas cobertas de cinza e para no ar, pronto para"
        "atacar."
    ),
    ),
    "creature.altos.quebra_cabos": (
        (
        "Em {local}, um rangido longo anuncia a chegada. Entre os cabos, um corpo de"
        "ferro e correntes se ergue e avança, puxando um cabo solto que corta o ar."
    ),
        (
        "Em {local}, o metal range sobre a escarpa e a criatura aparece, coberta de"
        "correntes que se enrolam em seus braços de ferro. Ela não fala: apenas"
        "arrasta o peso do que sustentava, e avança."
    ),
    ),
    "creature.altos.vigia_carga": (
        (
        "Em {local}, junto à carga, o guarda ajeita a postura e fecha a passagem sem"
        "uma palavra. Seus olhos vão do seu rosto à sua mochila, medindo cada item."
    ),
        (
        "Em {local}, o guarda dos fardos para com a mão sobre a lança e avalia você"
        "em silêncio. Cada movimento dele parece ter sido treinado para evitar"
        "qualquer surpresa."
    ),
    ),
    "elite.altos.devorador_escoria": (
        (
        "Em {local}, o som de algo mastigando pedras vem do monte. A criatura se"
        "ergue devagar, o corpo inchado de rejeitos, e os olhos pequenos se fixam em"
        "você como se você fosse o próximo pedaço da carga. Cada passo espalha"
        "escória quente pelo chão."
    ),
        (
        "Em {local}, o cheiro de metal queimado chega antes da criatura. Quando o"
        "monte se abre, ela surge enorme e faminta, com as mandíbulas cobertas de"
        "resíduo e um rugido baixo que parece vir das entranhas da escarpa."
    ),
    ),
    "elite.altos.quebra_escarpas": (
        (
        "Em {local}, a escarpa rola pedras antes mesmo de a criatura aparecer. Quando"
        "surge, o corpo é um bloco de rocha rachada, e cada passo abre uma fenda na"
        "trilha. Ela não grita; a própria encosta faz o barulho por ela."
    ),
        (
        "Em {local}, pedras batem no chão com um som de trovão, e o caminho treme. A"
        "criatura se mostra, larga e pesada, com os punhos de pedra erguidos, e desce"
        "a encosta como se o penhasco inteiro estivesse sendo empurrado sobre você."
    ),
    ),
    "elite.altos.supervisor_carga": (
        (
        "Em {local}, o som do ferro contra a pedra anuncia a chegada. O supervisor"
        "avança com o bastão em riste e um olhar de quem cobra cada passo, cada peso,"
        "cada atraso. Ele não diz nada: o silêncio é a ordem."
    ),
        (
        "Em {local}, uma figura de colete pesado e passo firme aparece com o bastão"
        "de ferro erguido, e o eco da pedra acompanha cada batida. Ele para diante de"
        "você como um fiscal que já sabe que o seu tempo acabou, e avança para cobrar"
        "a dívida."
    ),
    ),
    "creature.confins.andarilho_repetido": (
        (
        "Em {local}, você já viu esse vulto. Ele para diante de você, pela segunda"
        "vez, ou pela décima, com o mesmo gesto de cabeça e o mesmo passo arrastado."
        "A estrada não muda, mas ele sim."
    ),
        (
        "Em {local}, a curva se repete como um eco. O andarilho aparece de novo no"
        "mesmo lugar, o mesmo olhar cansado no rosto, e avança com a certeza de quem"
        "já passou por tudo isso antes."
    ),
    ),
    "creature.confins.aranha_limiar": (
        (
        "Em {local}, a aranha tece um fio entre a estrada e a névoa e se firma nele."
        "Ao sentir sua presença, desce com um salto, cortando o ar com as patas."
    ),
        (
        "Em {local}, os fios vibram sem vento, e a aranha aparece no limiar, com o"
        "corpo meio na névoa e meio na estrada. Ela não parece saber de que lado"
        "está, mas sabe exatamente onde você está."
    ),
    ),
    "creature.confins.cao_nevoa": (
        (
        "Em {local}, a bruma se parte num rosnado, e o cão surge à sua frente, quase"
        "transparente. O pelo parece feito de neblina, e o olhar é firme, sem nenhuma"
        "névoa na intenção."
    ),
        (
        "Em {local}, você sente o cheiro de terra molhada e vê o contorno de um cão"
        "que se desfaz e se refaz. Ele se aproxima com a calma de quem nunca soube"
        "ser visto de verdade."
    ),
    ),
    "creature.confins.casca_reflexo": (
        (
        "Em {local}, no espelho d'água, a casca aparece duas vezes. A criatura de"
        "madeira se ergue da poça e avança, com a imagem refletida se mexendo um"
        "instante antes dela."
    ),
        (
        "Em {local}, duas formas se levantam do espelho da água, e você não sabe qual"
        "é a verdadeira. A casca se desprende do fundo e avança, como quem escolhe o"
        "lado certo do mundo."
    ),
    ),
    "creature.confins.cervo_passo_duplo": (
        (
        "Em {local}, um trote em dois tempos ecoa na estrada. O cervo surge, e o chão"
        "mostra marcas duplicadas, como se houvesse dois animais ali. Ele dá dois"
        "passos e investe antes que você reaja."
    ),
        (
        "Em {local}, você vê o cervo parado e, no instante seguinte, ele já está do"
        "outro lado do caminho. As pegadas se multiplicam na poeira, e o animal"
        "avança como se não estivesse preso a um só lugar."
    ),
    ),
    "creature.confins.gralha_duas_sombras": (
        (
        "Em {local}, duas sombras caem sobre a estrada, e a gralha pousa entre elas."
        "Quando ela levanta voo, as sombras continuam paradas, como se esperassem que"
        "ela voltasse."
    ),
        (
        "Em {local}, a luz fica estranha e você percebe duas sombras para cada ave. A"
        "gralha desce em rasante, e cada sombra parece atacar um pouco antes dela."
    ),
    ),
    "creature.confins.mariposa_sem_horizonte": (
        (
        "Em {local}, o ar parece não ter fim ao redor da criatura: a mariposa desce"
        "devagar, sem que você veja onde começa e onde termina o voo. Ao tocar o"
        "chão, ela se aproxima em linha reta."
    ),
        (
        "Em {local}, você tenta acompanhar as asas e perde o rumo. Quando a mariposa"
        "finalmente pousa à sua frente, o céu atrás dela parece continuar sem fim, e"
        "ela avança com a calma de quem nunca precisou chegar a lugar algum."
    ),
    ),
    "creature.confins.sanguessuga_palida": (
        (
        "Em {local}, a criatura se arrasta pelo chão úmido, deixando marcas pálidas."
        "Ao sentir o calor da sua pele, ergue o corpo e se enrola na direção da sua"
        "perna."
    ),
        (
        "Em {local}, um cheiro frio de água parada sobe da terra. A sanguessuga se"
        "ergue devagar, o corpo mole se alongando, e procura um lugar para se"
        "prender."
    ),
    ),
    "creature.confins.vigia_desfasado": (
        (
        "Em {local}, a pedra surge num ponto da estrada e logo em outro, sem se mover"
        "de fato. Quando o corpo se estabiliza, ele avança com a guarda erguida, como"
        "quem já estava ali antes de você chegar."
    ),
        (
        "Em {local}, a estátua ocupa a estrada em dois lugares de uma vez. Um de seus"
        "braços aponta para a frente, o outro para trás, e nenhum dos dois parece"
        "indicar a saída."
    ),
    ),
    "elite.confins.custodio_desfasado": (
        (
        "Em {local}, um movimento de armadura, um instante de atraso, e o guardião já"
        "está a poucos passos de você, com a lança pronta. A cada golpe, a sombra"
        "permanece onde ele estava, como se a própria luz tivesse se atrasado para"
        "segui-lo."
    ),
        (
        "Em {local}, o tempo se parte ao meio, e o guardião surge entre as duas"
        "metades, metálico e silencioso. Ele não cruza a estrada: atravessa o"
        "instante. Quando finalmente ataca, você sente que já foi atingido antes de"
        "se mover."
    ),
    ),
    "elite.confins.predador_duas_pegadas": (
        (
        "Em {local}, pegadas se multiplicam na poeira, e o som de cada passo parece"
        "vir de dois animais. O predador avança com a cabeça baixa, e os olhos"
        "parecem olhar para você de dois pontos diferentes."
    ),
        (
        "Em {local}, a estrada inteira treme sob um peso que parece dividido em dois."
        "O predador se revela, imenso e paciente, e ataca de um ponto que você não"
        "consegue prever, porque cada pegada mostra um caminho diferente."
    ),
    ),
    "elite.confins.viuva_intervalo": (
        (
        "Em {local}, o instante se alonga, e a aranha surge no meio dele, com as"
        "patas armadas e os olhos fixos em você. Cada pausa do combate parece durar"
        "mais, e ela sabe usar cada uma delas para tecer o próximo golpe."
    ),
        (
        "Em {local}, o tempo fica preso no fio, e a aranha aparece no centro de uma"
        "pausa que parece eterna. Ela avança sem pressa, e você percebe que cada"
        "movimento seu já foi calculado dentro da teia que ela teceu entre um"
        "instante e outro."
    ),
    ),
}
