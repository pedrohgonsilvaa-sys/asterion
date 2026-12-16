"""Variantes extras das narrações de aparição das criaturas do Desbravar (v1.24).

A narração original de cada criatura fica em ``road_combat_text.ROAD_CREATURE_TEXT``; aqui
entram mais 2 variantes por criatura (3 no total), no mesmo tamanho e tom. ``{local}`` vira o
nome do local da luta. A variante de cada luta é escolhida pelo sorteio estável do combate.
"""

ROAD_CREATURE_VARIANTS: dict[str, tuple[str, str]] = {
    "dog_cinereo": (
        "Algo se arrasta entre as cinzas de {local}. Um cão de costelas marcadas ergue a "
        "cabeça, com brasa nos dentes, e para de farejar quando sente o seu cheiro.",
        "O vento de {local} traz cheiro de pelo queimado. Um cão cinza surge baixo e quieto, "
        "com os olhos fixos em você, medindo o primeiro passo.",
    ),
    "corvo_fuligem": (
        "Um grasnado seco quebra o silêncio. Um corvo de penas sujas de fuligem desce até um "
        "galho próximo e sustenta o seu olhar, como quem já viu o fim da estrada.",
        "Penas cinzentas caem sobre o caminho. O corvo pousa a um passo de você, bica a "
        "cinza com calma e levanta a cabeça, sem sinal de medo.",
    ),
    "alfa_cinereo": (
        "Os cães recuam abrindo espaço. Da fuligem de {local} avança o maior deles, de "
        "focinho riscado por cicatrizes brancas, e olha para você sem pressa.",
        "Nenhum latido, nenhum rosnado. O líder do bando sai da fumaça, cicatrizado e "
        "enorme, e para onde a cinza ainda guarda o rastro dos outros.",
    ),
    "peregrino_calcinado": (
        "Passos arrastados e uma prece rouca vêm da cinza. O peregrino de pele queimada "
        "ergue o cajado sem erguer os olhos, como quem reza por alguém que ainda não caiu.",
        "Um vulto negro de brasa segue pela trilha, apoiado num cajado torto. Ele murmura "
        "palavras gastas e só para quando a sua sombra cobre a dele.",
    ),
    "aranha_cinza": (
        "Algo roça o seu pescoço, fino como um fio de cinza. Uma aranha desce devagar, as "
        "patas dobradas, e para diante de você, sem pressa de dar o bote.",
        "A teia treme no vento, e uma aranha cinzenta sai do meio dela, pata por pata. "
        "Ela não corre: já sabe por onde você precisa passar.",
    ),
    "cervo_escoriado": (
        "Um cervo de pelo rasgado surge entre as árvores, o flanco coberto de sangue seco. "
        "Ele respira fundo, firma as patas e abaixa os chifres, sem recuar.",
        "Folhas secas estalam, e um cervo ferido barra a trilha. Os cortes ainda "
        "doem nele, mas os olhos dizem que não vai ceder o caminho.",
    ),
    "carnical_fuligem": (
        "Um corpo magro e sem pelos sai da cinza, ofegando baixo. A cabeça se vira num "
        "estalo, e as narinas procuram o calor da sua pele.",
        "Algo escuro se arrasta pelo pó, deixando sulcos fundos. Ao sentir você, o carnical "
        "ergue o focinho descarnado e solta um chiado seco.",
    ),
    "mariposa_brasa": (
        "Fagulhas flutuam sobre {local}. Uma mariposa de asas incandescentes pousa perto, "
        "pulsando devagar, e a cinza em volta escurece sob o brilho dela.",
        "Uma luz baixa vem tremendo pelo ar. A mariposa bate as asas rubras, e cada "
        "batida deixa uma brasa pequena caindo sobre o caminho.",
    ),
    "vigia_rachado": (
        "Um estalo de pedra rompe o silêncio. O vigia endireita o corpo cheio de rachaduras, "
        "solta poeira dos ombros e vira o rosto liso na sua direção.",
        "A estátua que parecia caída se ergue, rangendo. As fendas do corpo deixam passar "
        "uma luz fraca, e ela dá o primeiro passo sem desviar de você.",
    ),
    "custodio_sem_rosto": (
        "Uma figura encapuzada espera no meio do caminho. Quando o capuz se ergue, não há "
        "ninguém lá dentro, e ainda assim algo observa você.",
        "O guardião não faz som. Sem rosto, sem respiração, ele estende a mão para barrar "
        "a passagem, e o ar em volta fica frio.",
    ),
    "custodio_poente": (
        "O sol baixo acende uma armadura alta no fim da trilha. O guardião avança com passos "
        "pesados, e o brilho rubro das placas corta a sua sombra ao meio.",
        "Um clarão vermelho ofusca a estrada. Dentro dele marcha o guardião do poente, "
        "firme e sem pressa, fechando cada brecha por onde você poderia passar.",
    ),
    "viuva_fuligem": (
        "Uma teia cinzenta cobre o caminho, e uma aranha de patas longas já espera no "
        "centro. Ela vira o corpo devagar, sentindo cada vibração sua.",
        "Fios finos roçam o seu rosto. Do alto, a viúva desce sem barulho, e a cinza "
        "gruda nos pelos dela como uma segunda pele.",
    ),
    "abutre_marco": (
        "Asas largas batem sobre o marco de pedra. O abutre pousa, ajeita as penas e olha "
        "para você, na paciência de quem sabe como as estradas terminam.",
        "Uma sombra circula no alto e desce de vez. O abutre se firma no marco, abre o bico "
        "devagar e fica, esperando você dar o primeiro passo em falso.",
    ),
    "alfa_horizonte": (
        "O capim se deita em uma linha reta. No alto da colina, uma forma pálida se firma "
        "contra o céu e começa a descer, pronta para o campo inteiro.",
        "Um uivo longo cruza a planície e morre. Da linha do horizonte vem o alfa, de "
        "pelo claro e passo lento, certo de que o campo é dele.",
    ),
    "alfa_salmoura": (
        "A lama estala, e do charco sobe um animal imenso, o pelo duro de sal. Ele "
        "balança a cabeça, solta água suja pelos dentes e te mede em silêncio.",
        "O cheiro de sal e carniça precede a fera. O alfa da várzea sai da água turva, "
        "pesado e calmo, e cada pata sua afunda o chão.",
    ),
    "aranha_junco": (
        "Os juncos balançam sem vento. No meio deles, uma aranha de patas compridas se "
        "move devagar, quase invisível, e já está mais perto do que parecia.",
        "Uma gota cai da ponta de um caule, e a aranha do pântano se desloca com ela. "
        "O corpo claro some e reaparece, sempre voltado para você.",
    ),
    "cao_salmoura": (
        "A lama da várzea se abre, e um cão molhado e magro rosna com os dentes brancos de "
        "sal. Ele afunda as patas e corre na sua direção.",
        "Um latido seco ecoa sobre a água parada. O cão da várzea sacode o pelo "
        "encharcado e avança sem desviar os olhos de você.",
    ),
    "cervo_ferrugem": (
        "Um rangido de metal velho corta o ar de {local}. O cervo mostra a galhada coberta "
        "de ferrugem, e gotas vermelhas escorrem sobre a lama.",
        "Entre os juncos, a pelagem de um cervo brilha como ferro gasto. Ele dá um passo "
        "e o corpo inteiro range, mas os olhos continuam firmes em você.",
    ),
    "coletor_hematico": (
        "Frascos tilintam ao longo do tubo. O coletor de vestes manchadas se vira "
        "devagar, limpa as mãos num pano rubro e olha para você como quem avalia uma amostra.",
        "Passos úmidos vêm da névoa da várzea. Uma figura de mãos vermelhas ergue um "
        "instrumento fino, e o cheiro de ferro enche o caminho.",
    ),
    "enxerto_horto": (
        "Uma raiz grossa rompe o canteiro, e outras a seguem. A massa de galhos se "
        "levanta torta, ainda aprendendo a andar, e se inclina para você.",
        "As folhas tremem no horto, e um corpo de talos e terra se ergue do solo. "
        "Os braços de ramos se abrem como se quisessem abraçar, ou prender.",
    ),
    "errante_valas": (
        "A água do canal se mexe, e uma figura sobe pela margem, escorrendo lama. Ela "
        "para com a cabeça baixa e sussurra algo que o vento não leva.",
        "Passos molhados vêm da vala. O errante ergue o rosto inchado de água e fica "
        "parado, como se esperasse que você dissesse o nome dele.",
    ),
    "escaravelho_canal": (
        "A margem do canal estala, e um escaravelho de carapaça lisa e molhada sobe o "
        "barranco, as pinças abertas, sem tirar as antenas de você.",
        "Um brilho escuro se arrasta sobre a pedra úmida. O besouro do canal para, "
        "levanta o corpo pesado e tamborila as patas, pronto para investir.",
    ),
    "galgo_meridiano": (
        "Uma linha de poeira corta o campo, e o galgo magro para de súbito diante de você. "
        "Os músculos tremem de tensão, e os olhos não perdem nenhum gesto.",
        "O vento muda, e o galgo já está lá, de flancos fundos e patas finas. Ele baixa "
        "o corpo, esperando o menor sinal para saltar.",
    ),
    "garca_ferruginosa": (
        "Uma garça de penas cor de ferrugem se firma entre os juncos, imóvel sobre uma "
        "perna. O bico longo aponta para o seu peito como uma lança.",
        "A água mal se mexe, e a garça enferrujada já está perto, o pescoço dobrado. Ela "
        "espera o instante exato em que você baixar a guarda.",
    ),
    "lampreia_varzea": (
        "A água turva se agita sem causa. Uma lampreia sobe à superfície, abre a boca "
        "redonda cheia de dentes e se estica na direção do seu calor.",
        "Um corpo mole e escuro desliza pelo lodo. A lampreia levanta a cabeça da água, "
        "e a boca em anel começa a abrir e fechar, faminta.",
    ),
    "mariposa_breu_verde": (
        "Um brilho esverdeado tremula entre os troncos. A mariposa de asas escuras bate "
        "devagar, e o ar se enche de um cheiro adocicado de resina.",
        "Uma poeira verde cai sobre o musgo. A mariposa do breu pousa perto, "
        "recolhe as asas lentamente e vira os olhos grandes para você.",
    ),
    "mariposa_eixo": (
        "A mariposa gira ao seu redor, sempre no mesmo sentido, e a cada volta o zumbido "
        "fica mais agudo. O ar parece apertar o seu peito.",
        "Um risco pálido marca o ar onde a mariposa passa. Ela traça um círculo fechado, "
        "depois outro, e de repente o rumo dela é você.",
    ),
    "mariposa_soro": (
        "Gotas claras caem das asas de uma mariposa que paira sobre a poça. Onde pingam, "
        "o chão fica branco de sal, e o cheiro azedo se espalha.",
        "Um bater úmido e fraco vem do alto. A mariposa do soro desce, pingando um líquido "
        "pálido, e pousa perto o bastante para você ouvir o chiado.",
    ),
    "portador_rubro": (
        "O cheiro de ferro vem antes do homem. Ele surge de mãos tingidas, abraçado a um "
        "recipiente que pinga, e caminha sem desviar o rosto do seu.",
        "Passos pesados e um pingar constante marcam o caminho. O portador aperta o "
        "vaso contra o peito e olha para você como se visse o que falta nele.",
    ),
    "carrasco_casca": (
        "Um estalo seco ecoa entre as árvores. O carrasco de carapaça rachada sai da "
        "sombra, arrastando o corpo, e o silêncio em volta fica pesado.",
        "Cascas se soltam do tronco ao seu lado. Uma figura endurecida avança, a carapaça "
        "rangendo a cada passo, e para a uma lâmina de distância.",
    ),
    "serpe_campinas": (
        "O capim se abre em uma linha estreita. A serpe das campinas desliza rente ao chão, "
        "a cabeça baixa e a língua provando o ar, sem fazer um ruído.",
        "Uma ondulação corre pela grama alta e para diante de você. A serpe ergue "
        "a cabeça devagar, e os olhos frios não piscam.",
    ),
    "serpe_eixo": (
        "A trilha parece ter sido traçada a régua, e a serpe a segue sem uma curva. Ela "
        "para perto de você, e a língua corta o ar uma vez.",
        "Um sibilo reto atravessa o silêncio. A serpe do eixo avança sem torcer o "
        "corpo, como se o caminho fosse só dela.",
    ),
    "vigia_meridiano": (
        "Uma estátua gira devagar sobre o próprio eixo, e a pedra range até o rosto "
        "liso se fixar em você. O horizonte de {local} se cala ao redor.",
        "Poeira de pedra cai dos ombros do vigia. Ele ergue a cabeça, e a luz do "
        "meio-dia desenha uma sombra longa que já alcança os seus pés.",
    ),
    "vigia_hemaris": (
        "Algo se desprende da parede com um estalo. O guardião de pedra avança, e o "
        "sangue seco que cobre o corpo dele racha a cada passo.",
        "Um rangido longo sai das ruínas. O vigia de Hemaris se levanta, manchado de "
        "vermelho antigo, e o chão vibra sob o peso do primeiro passo.",
    ),
    "viuva_rubra": (
        "Folhas se movem sem vento. A viúva rubra sai da sombra devagar, o abdômen "
        "vermelho brilhando como uma ferida, e ergue as patas da frente.",
        "Um fio cor de sangue desce do alto. A aranha se balança nele, para diante do seu "
        "rosto e abre as presas, vibrando de pressa.",
    ),
    "cervo_horizonte": (
        "Um cervo cruza o campo sem tocar o capim, claro contra o céu. Quando você pisca, "
        "ele já está a um passo, imóvel, olhando em você.",
        "O vulto de um cervo se desenha na linha do horizonte. Ele não corre nem foge: "
        "apenas chega, leve e silencioso, até onde você está.",
    ),
    "casca_errante": (
        "Um tronco oco estala e se levanta do chão, ainda cheirando a seiva velha. Cada "
        "nó da madeira gira devagar, e todos olham para você.",
        "A casca de uma árvore morta se desprende e anda. Ela range, solta farpas e "
        "para no meio do caminho, bloqueando a trilha.",
    ),
    "casco_invertido": (
        "Cascos batem fora de compasso. O animal vem de lado, a cabeça torcida para "
        "trás, e cada passo parece desfazer o anterior.",
        "Um trote estranho sobe da neblina. A criatura avança com o corpo virado ao "
        "contrário e para perto de você, bufando pelo lado errado.",
    ),
    "custodio_invertido": (
        "Uma lanterna apagada balança na névoa. O guardião vem de costas, sem hesitar, e "
        "só se detém quando as sombras de vocês se tocam.",
        "Passos firmes soam atrás do que deveria ser a frente. O custódio invertido "
        "se aproxima de costas, e a lanterna vazia gira sozinha na mão dele.",
    ),
    "gralha_vale": (
        "Uma gralha de penas molhadas pousa num galho baixo e solta um grasnado "
        "fino. O bico fica entreaberto, e os olhos seguem cada movimento seu.",
        "A névoa do vale se parte, e a gralha desce sem fazer barulho. Ela inclina a "
        "cabeça de um lado e do outro, estudando você.",
    ),
    "lobo_musgoso": (
        "O musgo se mexe entre as raízes de {local}, e um lobo sai dele, ainda pingando "
        "umidade. Ele baixa as orelhas e avança sem uma única pressa.",
        "Um lobo coberto de limo verde surge entre os troncos, como se a mata o "
        "tivesse criado. Os olhos amarelos prendem os seus e não largam.",
    ),
    "peregrino_enredado": (
        "Cipós grossos prendem as pernas do peregrino, mas ele não para. Arrasta o "
        "corpo pela trilha, murmurando um nome que você não conhece.",
        "Um homem sufocado de trepadeiras se debate no meio do caminho. Mesmo preso, "
        "ele levanta a cabeça e vem na sua direção, passo a passo.",
    ),
    "aranha_cipo": (
        "Um cipó balança, e uma aranha de patas verdes cai no caminho sem barulho. Ela "
        "se achata contra o chão e fica quieta, esperando você se mexer.",
        "A folhagem se fecha acima de você. Uma aranha da cor das folhas desce por "
        "um fio fino e para na altura dos seus olhos.",
    ),
    "cervo_no": (
        "Os cipós se afastam, e um cervo de galhada cheia de nós sai da mata. "
        "Trepadeiras se arrastam atrás dele, e a cabeça baixa mira você.",
        "Um estalo de ramos secos, e o cervo emaranhado surge entre os troncos. A "
        "galhada parece uma teia de raízes, e cada passo dele aperta o ar.",
    ),
    "no_feroz": (
        "A trilha se enovela diante de você, raiz sobre raiz. No meio do emaranhado, a "
        "criatura se endireita, apertada como uma corda prestes a estalar.",
        "As trepadeiras se contorcem e formam um corpo duro de nós. Ele se ergue "
        "devagar, estalando, e se vira para você sem olhos.",
    ),
    "sanguessuga_turfa": (
        "A lama borbulha, e uma sanguessuga escura se solta dela com um som molhado. A "
        "boca redonda se abre, cheia de dentes miúdos, e procura você.",
        "Algo grosso e negro se arrasta para fora da turfa. A sanguessuga ergue a ponta "
        "do corpo, trêmula, e se vira na direção do seu calor.",
    ),
    "viuva_cipos": (
        "Um fio verde desce da copa, e a viúva desliza por ele sem pressa. Ela para "
        "diante de você, balançando, sentindo cada vibração do chão.",
        "Entre as trepadeiras, uma teia brilha de orvalho. A viúva sai do centro dela "
        "devagar, sabendo que você já está dentro.",
    ),
    "vigia_enraizado": (
        "As raízes estalam em volta do claustro, e um braço de pedra se ergue do chão. "
        "O vigia desperta devagar e se coloca na única saída.",
        "Terra solta cai das fendas da estátua. O vigia enraizado puxa um pé de pedra do "
        "chão, e as raízes arrastam junto, rangendo.",
    ),
    "creature.altos.abutre_fuligem": (
        "Cinza voa da escarpa quando o abutre pousa. As penas sujas se abrem, e o bico "
        "curvo aparece no meio da nuvem, apontando para você.",
        "Uma sombra negra desce das pedras. O abutre sacode a fuligem das asas, vira o "
        "pescoço pelado e espera, sem pressa, que você fraqueje.",
    ),
    "creature.altos.carcaca_mineral": (
        "Pedras se encaixam sobre uma carcaça no meio do entulho. A criatura se levanta "
        "com um estalo seco, e o chão treme sob o corpo de rocha.",
        "O escombro se mexe, e uma carcaça coberta de placas minerais se ergue. Cada "
        "passo solta lascas de pedra, e ela vem em linha reta.",
    ),
    "creature.altos.carneiro_peso": (
        "Um carneiro de pelo cinza como rocha baixa a cabeça maciça e cava a encosta com "
        "as patas. Os olhos calmos dizem que ele vai investir.",
        "O vento da encosta traz o bufar grave de um carneiro. Ele crava os cascos "
        "na pedra, firme como um bloco, e espera você chegar perto.",
    ),
    "creature.altos.escaravelho_basalto": (
        "A carapaça negra reluz entre as pedras. O escaravelho de basalto avança num "
        "ritmo duro, e cada passo dele ecoa como um martelo na rocha.",
        "Pedras rolam, e um besouro grande como um escudo sai delas. Ele levanta as "
        "pinças, e o estalo seco da carapaça corta o ar.",
    ),
    "creature.altos.lagarto_escoria": (
        "O calor sobe da pedra, e um lagarto de pele coberta de escória se arrasta até "
        "a luz. A cada movimento, fagulhas pequenas saltam do corpo dele.",
        "Resíduo quente escorre de uma fenda. O lagarto sai dali, raspando a rocha com o "
        "ventre, e abre a boca num chiado de brasa velha.",
    ),
    "creature.altos.lobo_escarpa": (
        "Pedrinhas rolam pela encosta de {local}. Um lobo de pelo cor de poeira desce em "
        "silêncio, sem tropeçar, e para onde o caminho se estreita.",
        "O uivo vem de cima, e o lobo já está a poucos passos. Magro e firme nas "
        "pedras soltas, ele conhece a escarpa melhor que você.",
    ),
    "creature.altos.morcego_chamine": (
        "A fumaça da chaminé se parte, e um morcego cai dela de asas sujas. O guincho "
        "agudo ecoa nas pedras, e ele já vem na direção do seu rosto.",
        "Fuligem cai do alto. Um morcego enegrecido se solta do teto, bate as asas "
        "duas vezes e mergulha em você, guinchando.",
    ),
    "creature.altos.quebra_cabos": (
        "Elos de ferro raspam a pedra. A criatura vem arrastando correntes soltas, e o "
        "metal geme a cada passo, como se carregasse mais do que aguenta.",
        "Os cabos tremem, e o quebra-cabos aparece entre eles, enrolado em ferro "
        "velho. O som das correntes anuncia o golpe antes dele.",
    ),
    "creature.altos.vigia_carga": (
        "Um vigia ergue o rosto de cima dos fardos e se levanta devagar. O jeito é o de "
        "quem passou muitas horas de guarda e já não tolera visita.",
        "Uma figura cansada se vira para você ao lado das cargas. Ela segura a arma "
        "com firmeza e não diz uma palavra, só bloqueia o caminho.",
    ),
    "elite.altos.devorador_escoria": (
        "O monte de rejeitos se mexe, e metal velho desliza dele. Uma massa enorme de "
        "pedra e escória se levanta, pingando resíduo, e engole o ruído da escarpa.",
        "O chão de entulho afunda sob uma sombra grande demais. O devorador se ergue "
        "do lixo, de mandíbulas abertas, como se tudo ali já fosse dele.",
    ),
    "elite.altos.quebra_escarpas": (
        "A encosta treme, e duas pedras se chocam com um estrondo. O quebra-escarpas sai "
        "do desabamento, braços de rocha abertos, e avança abrindo caminho.",
        "Lascas voam pelo ar. Uma criatura de pedra bruta se levanta entre os "
        "rolamentos e fecha os punhos pesados, medindo você como um muro a derrubar.",
    ),
    "elite.altos.supervisor_carga": (
        "Um bastão de ferro bate na palma da mão num ritmo certo. O supervisor se "
        "aproxima com ar de quem já anotou tudo, inclusive o que você deve.",
        "O estalo seco do bastão anuncia a figura. O supervisor da carga para na sua "
        "frente, de olhar frio, e mede você de cima a baixo.",
    ),
    "creature.confins.andarilho_repetido": (
        "Ele vem de novo pela mesma curva, no mesmo passo, com o mesmo rosto. Mas desta "
        "vez a distância entre vocês é menor do que deveria ser.",
        "O andarilho aparece como se já tivesse chegado antes. Repete o gesto, o passo "
        "e o olhar, e só então você nota que ele sabe o que vem.",
    ),
    "creature.confins.aranha_limiar": (
        "Fios claros dividem a trilha da névoa. A aranha do limiar fica no meio, "
        "imóvel, medindo o ponto exato em que você passa de um lado ao outro.",
        "Uma teia fina brilha no ar sem prender nada. A aranha espera no centro, calma, "
        "e as patas dela tocam mais fios do que a vista alcança.",
    ),
    "creature.confins.cao_nevoa": (
        "A névoa se adensa e toma a forma de um cão. Os olhos acesos aparecem primeiro, "
        "depois o corpo, que parece dar um passo sem se aproximar nem se afastar.",
        "Um cão de pelo de bruma sai do nada e para ao seu lado, sem rosnar. A "
        "respiração dele é fria, e a névoa o cobre a cada passo.",
    ),
    "creature.confins.casca_reflexo": (
        "Na poça, uma casca de madeira se levanta antes de a de verdade se mexer. Só "
        "depois o tronco range e ergue o corpo ao seu lado.",
        "O reflexo anda primeiro. A casca real o segue com atraso, estalando, e para "
        "perto de você, imitando cada um dos seus gestos.",
    ),
    "creature.confins.cervo_passo_duplo": (
        "Pegadas duplas se marcam no chão úmido. O cervo anda em dois tempos, e o vulto "
        "de um passo parece seguir o do outro, sem se alcançarem.",
        "Um cervo caminha, e o eco do seu corpo cai um instante depois. Ele para entre "
        "uma pegada e outra, e as duas olham para você.",
    ),
    "creature.confins.gralha_duas_sombras": (
        "A gralha pousa, e duas sombras se espalham pelo chão, cada uma indo para um "
        "lado. A ave grasna entre elas e fixa um olho em você.",
        "Um grasnado dobrado ecoa na névoa. A gralha das duas sombras abre as asas, e a "
        "luz não consegue decidir de onde vem.",
    ),
    "creature.confins.mariposa_sem_horizonte": (
        "Uma mariposa voa em círculos largos, e o ar em volta dela perde a forma. De "
        "repente, os círculos se fecham e o voo vem para você.",
        "O fundo do mundo parece afundar atrás da mariposa. Ela bate as asas pálidas "
        "sem sair do lugar, e o espaço entre vocês encolhe.",
    ),
    "creature.confins.sanguessuga_palida": (
        "A terra molhada brilha com um rastro pálido. A sanguessuga se arrasta até você, "
        "mole e silenciosa, contraindo o corpo a cada avanço.",
        "Um corpo claro se desprende do barro, sem pressa e sem som. A sanguessuga "
        "ergue a ponta redonda e a boca se abre, cheia de dentes finos.",
    ),
    "creature.confins.vigia_desfasado": (
        "O vigia está à sua frente, e também às suas costas. Dois pares de olhos vazios "
        "pesam sobre você, e a trilha parece ter se dobrado ao redor de vocês.",
        "Um passo de pedra soa duas vezes, em dois lugares. O vigia desfasado se "
        "ergue, inteiro e dobrado, e fecha o caminho de ambos os lados.",
    ),
    "elite.confins.custodio_desfasado": (
        "O guardião avança, e a sombra dele chega só depois. Os passos ressoam duas "
        "vezes, como se caminhasse em dois dias ao mesmo tempo.",
        "Um clarão frio demarca o caminho. O custódio desfasado ergue o escudo, e o "
        "gesto parece acontecer antes e depois de ele se mover.",
    ),
    "elite.confins.predador_duas_pegadas": (
        "Um rosnado baixo vem de dois lugares ao mesmo tempo. O predador sai da névoa, "
        "enorme, deixando pegadas duplas em {local}, e olha para você com calma.",
        "A terra marca duas pegadas para cada passo. O predador se mostra devagar, "
        "pesado e tranquilo, sabendo que a presa já está onde ele a quer.",
    ),
    "elite.confins.viuva_intervalo": (
        "A aranha desce por um fio esticado entre dois instantes. Cada respiração "
        "sua parece demorar mais, e ela se aproxima, devagar, no meio da pausa.",
        "Um fio brilha onde não deveria haver nada. A viúva do intervalo se "
        "move por ele sem pressa, e o tempo em volta se estica como teia.",
    ),
    "roedor_escombro": (
        "Uma pedra solta rola em {local}, e um roedor magro surge do entulho. Os dentes "
        "estão à mostra, e ele fareja o ar, faminto, sem medo de você.",
        "Um guincho fino vem dos escombros de {local}. O roedor sai das frestas, de "
        "costelas aparentes, e para a um passo de você, tremendo de fome.",
    ),
    "lesma_turfa": (
        "A turfa de {local} se abre, e uma lesma escura, grossa como um braço, se "
        "arrasta para fora, deixando um rastro frio e brilhante.",
        "Um som molhado sobe do chão de {local}. A lesma ergue a ponta do corpo lodoso e "
        "avança na sua direção, devagar, sem se desviar de nada.",
    ),
    "broto_estrangulador": (
        "Uma raiz fina desce da coluna de {local} e balança, procurando apoio. Ao tocar "
        "o seu cheiro, o broto se estica e começa a se enrolar.",
        "O broto se solta da pedra em {local}, estalando devagar. Ele se curva como "
        "um dedo no ar e se vira para você, faminto de onde se agarrar.",
    ),
    "lebre_marco_torto": (
        "Uma lebre espera junto a um marco torto de {local}. Não pisca, não foge, e as "
        "orelhas erguidas seguem cada ruído que você faz.",
        "Algo imóvel junto ao marco chama sua atenção em {local}: uma lebre, de olhos "
        "fixos e patas firmes. Ela não parece ter medo.",
    ),
    "aferidor_solto": (
        "Engrenagens rangem na plataforma de {local}. O aferidor se arrasta, solto de "
        "seu posto, e aponta o mecanismo para você como se contasse o que sobrou.",
        "Um tique-taque falho sobe de {local}. O aferidor se levanta com peças soltas "
        "e estende o braço de ferro, medindo você de uma ponta a outra.",
    ),
    "caramujo_horto": (
        "Um caramujo pálido para sobre um canteiro de {local}. Ao sentir você, encolhe "
        "os cornos e vira a casca como um escudo, deixando o rastro úmido para trás.",
        "A casca clara se mexe entre as folhas de {local}. O caramujo avança "
        "devagar, firme e silencioso, e para onde o seu passo termina.",
    ),
    "enguia_tubo": (
        "Um corpo escorregadio sai do tubo aberto em {local}. A enguia desliza até o "
        "chão, brilhando de limo, e levanta a cabeça com a boca aberta.",
        "A tubulação de {local} range, e algo comprido cai dela. A enguia se "
        "enrola, depois se ergue, e mostra os dentes finos em silêncio.",
    ),
    "creature.altos.pombo_selo": (
        "Um pombo cinzento bica um selo de cera sobre uma carga fechada em {local}. "
        "Depois vira a cabeça e olha para você, sem se mover.",
        "Penas caem sobre a carga lacrada em {local}. O pombo ergue o bico, solta um "
        "arrulho seco e fixa os olhos redondos em você.",
    ),
    "creature.confins.lebre_dobra": (
        "A terra se dobra em {local}, e uma lebre salta de dentro da dobra. Por um "
        "instante, ela está em dois lugares, e os dois olham para você.",
        "Uma lebre aparece onde o terreno parece se curvar em {local}. Ela para, treme o "
        "focinho e repete o gesto, como um eco.",
    ),
    "creature.confins.caranguejo_referencia": (
        "Um caranguejo anda de lado por {local}, e as pinças erguidas medem a distância "
        "entre vocês. Depois de cada passo, ele ajusta o corpo.",
        "Um estalo seco soa na areia de {local}. O caranguejo vira o casco para você, "
        "abre as pinças como um compasso e recua um passo para calcular.",
    ),
}
