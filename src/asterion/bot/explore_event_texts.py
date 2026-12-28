"""Narração dos eventos do Desbravar que só tinham uma linha de registro (2026-12-28).

Só troca o texto na tela: sorteio, recompensa e o texto gravado na tentativa não mudam.
"""

EVENT_TEXTS: dict[str, str] = {
    "explore.vde.garganta.marco_dos_lacos": (
        "Uma pedra alta, coberta de cordas tão velhas que viraram casca. Os nós seguem uma "
        "ordem, de baixo para cima, e nenhum se parece com os de hoje. Havia uma estrada aqui "
        "antes das passarelas, e alguém fazia questão de que ela fosse encontrada."
    ),
    "explore.vde.garganta.sinos_sem_maos": (
        "Sinos pequenos pendem dos galhos, cada um numa altura. O vento parou faz tempo, mas "
        "eles tocam, um depois do outro, na direção de onde você veio. Quando o último silencia, "
        "o primeiro recomeça."
    ),
    "explore.vde.mata.braseiro_das_copas": (
        "Lá no alto, entre as copas, uma luz alaranjada não balança com os galhos. Você sobe por "
        "degraus de raiz até uma plataforma de pedra. O Braseiro das Copas Suspensas arde ali, "
        "longe da lama e de quase tudo que morde."
    ),
    "explore.vde.mata.entrada_fosso_raizes": (
        "As raízes se abrem em torno de um buraco como dedos ao redor de um copo. O ar que sobe "
        "é morno e cheira a terra molhada. Você encontrou a entrada do Fosso das Raízes, e algo "
        "lá embaixo parou de se mexer."
    ),
    "explore.vde.mata.passarela_partida": (
        "A passarela termina no meio do vão. As tábuas não quebraram: foram puxadas, uma a uma, "
        "e as cordas ainda guardam a torção. Do outro lado, uma raiz grossa enrola o que falta "
        "do caminho."
    ),
    "explore.vde.baixios.braseiro_turfa_fria": (
        "A névoa dos Baixios recua em volta de um círculo de pedras secas. O Braseiro da Turfa "
        "Fria queima baixo, quase sem fumaça, e a água ao redor não chega perto. É o primeiro "
        "chão firme em muito tempo."
    ),
    "explore.vde.baixios.galeria_afogada": (
        "Seu pé encontra um degrau debaixo da água, depois outro. Uma galeria inteira dorme "
        "afogada sob os Baixios, com o teto intacto e as portas abertas. Quem a construiu não "
        "contava com o lago."
    ),
    "explore.vde.baixios.marcas_sob_a_agua": (
        "A água clareia por um instante e mostra riscos no fundo, retos demais para serem de "
        "bicho. Marcam distâncias. Você copia três deles antes que a turfa turve tudo outra vez."
    ),
    "explore.vde.claustro.braseiro_pedras_enlacadas": (
        "Quatro pedras inclinadas se apoiam umas nas outras, seguras por raízes que parecem ter "
        "sido trançadas. No centro, o Braseiro das Pedras Enlaçadas mantém uma chama pequena e "
        "reta, protegida de todo vento."
    ),
    "explore.vde.claustro.entrada_santuario_no_antigo": (
        "Atrás de uma cortina de raízes, a parede tem emenda. Você empurra, e a pedra cede com "
        "um suspiro de pó. É a entrada do Santuário do Nó Antigo. O corredor desce, e o chão "
        "está limpo demais."
    ),
    "explore.vde.claustro.tracado_do_no": (
        "Um desenho ocupa o chão inteiro do Claustro: uma linha só, que se cruza sem nunca se "
        "partir. Você anda sobre ela para copiá-la e termina no ponto exato em que começou."
    ),
    "explore.nareth.campinas.marco_primeiro_meridiano": (
        "O marco sai do capim até a altura do seu peito, gasto, mas ainda no prumo. Outro igual "
        "aparece adiante, e outro depois dele, sempre com o mesmo número de passos entre si. A "
        "velha estrada inteira foi medida a partir daqui."
    ),
    "explore.nareth.campinas.duas_medidas_mesma_estrada": (
        "Dois números foram gravados na mesma pedra, para a mesma estrada, e não combinam. A "
        "letra é igual. Quem mediu voltou, mediu de novo, encontrou outra distância e teve a "
        "honestidade de não apagar a primeira."
    ),
    "explore.nareth.canais.braseiro_canal_alto": (
        "Entre duas comportas secas, onde a água já não chega, alguém empilhou pedras com "
        "cuidado. O Braseiro do Canal Alto ainda guarda brasa. O calor sobe pelo leito vazio "
        "como a corrente subia antes."
    ),
    "explore.nareth.canais.entrada_galerias_meridiano": (
        "O fundo do canal soa oco sob a bota. Você afasta o limo seco e acha uma grade, e "
        "debaixo dela, degraus. As Galerias do Meridiano começam aqui, e o ar que vem de baixo "
        "ainda é úmido."
    ),
    "explore.nareth.canais.comporta_sem_agua": (
        "A comporta está erguida para uma água que não vem. No batente há riscos de medição, um "
        "para cada estação, cada vez mais baixos. O último foi feito rente ao chão, e ninguém "
        "riscou mais nada."
    ),
    "explore.nareth.canais.pedra_raspada": (
        "Uma pedra na beira do canal tem o topo liso e fundo, gasto por gente que se ajoelhava "
        "sempre no mesmo lugar. Dali se enxerga o leito inteiro. Talvez viessem ver se a água "
        "tinha voltado."
    ),
    "explore.nareth.campos.braseiro_linha_quebrada": (
        "Uma fileira de marcos atravessa os Campos e se interrompe de repente. No lugar do marco "
        "que falta há um círculo de pedras e uma chama. É o Braseiro da Linha Quebrada, e de "
        "perto dele o horizonte parece mais quieto."
    ),
    "explore.nareth.campos.linha_que_nao_fecha": (
        "Você segue uma linha de pinos de bronze que deveria formar um círculo. Ela dá a volta "
        "no campo e, no fim, passa ao lado do começo, a um palmo de distância. Você confere duas "
        "vezes. O palmo continua lá."
    ),
    "explore.nareth.campos.sombras_que_discordam": (
        "Três postes, um sol, três sombras, e cada uma aponta para um lado. Você fica parado "
        "entre elas até reparar na sua. Ela escolheu uma quarta direção."
    ),
    "explore.nareth.observatorio.braseiro_do_eixo": (
        "No centro exato da plataforma, onde deveria haver um instrumento, há uma chama. O "
        "Braseiro do Eixo aquece os metais em volta, e as engrenagens mais próximas estalam "
        "baixinho, como quem acorda."
    ),
    "explore.nareth.observatorio.entrada_observatorio_afundado": (
        "Uma escada em espiral desce por dentro da plataforma e continua descendo além do que o "
        "morro permitiria. Você encontrou a entrada do Observatório Afundado. Lá embaixo, alguma "
        "coisa ainda gira."
    ),
    "explore.nareth.observatorio.prumo_fora_do_centro": (
        "O prumo pende do teto e não aponta para o centro gravado no chão. Você o empurra. Ele "
        "balança, desacelera e para no mesmo lugar errado, como se o errado fosse o chão."
    ),
    "explore.varzeas.diques.comporta_primeiro_dique": (
        "A comporta do primeiro dique tem mais remendo que ferro. De cada lado, marcas de nível "
        "contam cheias antigas, e ao lado delas há iniciais. Cada remendo foi assinado por quem "
        "não deixou a água passar."
    ),
    "explore.varzeas.diques.agua_sobe_sem_chuva": (
        "O céu está limpo há dias, e a água sobe. Devagar, sem onda, cobrindo um degrau do dique "
        "e depois outro. Na margem, um pescador puxa o barco mais para cima sem parecer surpreso."
    ),
    "explore.varzeas.brejos.braseiro_juncos_baixos": (
        "Os juncos se inclinam todos para o mesmo lado, e você segue a direção deles por "
        "passarelas alagadas. No fim há uma ilhota seca e o Braseiro dos Juncos Baixos, aceso, "
        "com um banco para uma pessoa só."
    ),
    "explore.varzeas.brejos.entrada_enfermaria_afundada": (
        "A lama cedeu e deixou à mostra o alto de uma porta. Na viga, meio apagado, um símbolo "
        "de cuidado que toda a gente das Várzeas reconhece. É a Enfermaria Afundada, e a porta "
        "foi trancada por fora."
    ),
    "explore.varzeas.brejos.pulso_de_pressao": (
        "Você finca uma vara na turfa e espera. A água sobe um dedo, desce, sobe outra vez, "
        "sempre no mesmo compasso. Sem perceber, você começou a respirar no ritmo dela."
    ),
    "explore.varzeas.hortos.braseiro_horto_seco": (
        "Entre canteiros abandonados e canais de cultivo sem água, um círculo de pedra foi "
        "mantido limpo. O Braseiro do Horto Seco arde ali, e ao redor dele, só ao redor dele, "
        "ainda nasce alguma coisa verde."
    ),
    "explore.varzeas.hortos.estufa_restituicao": (
        "Os vidros estão opacos, mas inteiros. Lá dentro, fileiras de vasos numerados, tubos "
        "finos levando água a cada um e um caderno de regas com a última linha pela metade. "
        "Ninguém plantou isto por beleza."
    ),
    "explore.varzeas.hortos.canteiro_dupla_funcao": (
        "Metade do canteiro é comida. A outra metade é remédio, e as raízes das duas foram "
        "cultivadas juntas, de propósito. Uma etiqueta de barro traz duas colunas de anotações e "
        "nenhum nome."
    ),
    "explore.varzeas.galerias.braseiro_valvulas": (
        "O vapor escapa das válvulas em sopros curtos e se abre diante de uma luz firme. O "
        "Braseiro das Válvulas queima entre os reservatórios, e o metal em volta está quente o "
        "bastante para secar suas roupas."
    ),
    "explore.varzeas.galerias.entrada_cisterna_transferencia": (
        "A passagem termina numa porta redonda, larga como uma carroça, com a roda de abertura "
        "soldada pela ferrugem. Atrás dela, muita água. Você encontrou a entrada da Cisterna de "
        "Transferência, que por ora guarda o que tem."
    ),
    "explore.varzeas.galerias.linha_retorno": (
        "Todos os canos levam para longe, menos um. Você o acompanha com a mão pela parede e "
        "percebe a inclinação: por ele, alguma coisa voltava. O metal desse cano é mais grosso "
        "que o dos outros."
    ),
    "explore.altos.escarpa.mirante_escoras": (
        "Do alto do mirante, a Escarpa mostra o que esconde de quem anda nela: centenas de "
        "escoras, cada uma segurando a seguinte. Tire uma com os olhos e você entende o que "
        "cairia. Quem construiu isto pensava em fila."
    ),
    "explore.altos.pontes.braseiro_ponte_alta": (
        "No meio da travessia, onde os cabos se encontram, há uma plataforma abrigada do vento. "
        "O Braseiro da Ponte Alta queima ali, sobre pedra e corrente, com o abismo dos dois "
        "lados e nenhum balanço."
    ),
    "explore.altos.pontes.plataforma_contrapeso": (
        "Uma plataforma pende para fora da ponte, carregada de blocos numerados. Não serve para "
        "ninguém passar. Serve para que os outros passem: sem o peso dela, o vão inteiro estaria "
        "no fundo."
    ),
    "explore.altos.pontes.livro_prioridades": (
        "O livro está preso ao posto por uma corrente. Em colunas, quem atravessa primeiro, quem "
        "espera e quem não atravessa. A letra é bonita, sem pressa. A coluna da espera é a mais "
        "comprida."
    ),
    "explore.altos.pedreiras.braseiro_pedreira_velha": (
        "Entre lajes penduradas por correntes, um canto da pedreira ficou sem cortar. É ali que "
        "arde o Braseiro da Pedreira Velha, cercado de bancos baixos e canecas de lata viradas "
        "para baixo."
    ),
    "explore.altos.pedreiras.entrada_contrapeso": (
        "O corte na rocha é fundo demais para ser só pedreira. Trilhos entram nele e somem no "
        "escuro, e um bloco enorme sobe e desce lá dentro, sem ninguém que o mande. É a Entrada "
        "da Pedreira do Contrapeso."
    ),
    "explore.altos.bastilha.braseiro_externo": (
        "Do lado de fora da muralha, onde os guardas trocavam de turno, um braseiro largo ainda "
        "aquece a pedra. O Braseiro da Bastilha Externa foi feito para quem ficava do lado de "
        "fora, e continua servindo."
    ),
    "explore.altos.bastilha.entrada_profunda": (
        "O portão menor, atrás do grande, está entreaberto. A rampa desce em voltas largas, "
        "feita para carga pesada. Você encontrou a Entrada da Bastilha Profunda, e o chão vibra "
        "de leve sob os pés."
    ),
    "explore.altos.bastilha.tabela_validade": (
        "Uma tabela de metal lista ordens e até quando cada uma vale. Quase todas venceram há "
        "muito tempo. Numa delas, no lugar da data, alguém gravou apenas: até nova ordem."
    ),
    "explore.confins.marcha.duas_balizas": (
        "Duas balizas de ferro marcam a mesma estrada, cada uma num lugar. Você para diante da "
        "primeira e está na estrada. Anda até a segunda e também está. Entre as duas, por alguns "
        "passos, não há certeza de nada."
    ),
    "explore.confins.marcha.caderno_marcha": (
        "O Caderno de Ida e Volta está numa caixa, para quem passar. Numa página, a rota de "
        "alguém que foi. Na outra, a mesma rota na volta, com uma curva a mais. As duas "
        "assinaturas são da mesma pessoa."
    ),
    "explore.confins.marcha.giz_apagado": (
        "Há marcas de giz nas pedras da beira, apagadas pela metade. Quem as fez voltou e passou "
        "a manga por cima, com cuidado, deixando só o suficiente para saber que ali houve uma "
        "indicação."
    ),
    "explore.confins.marcha.recurso": (
        "A névoa se abre sobre um trecho revirado da Marcha, e nele há material que serve. Você "
        "recolhe depressa. Quando se vira para conferir o buraco que deixou, o chão já está liso."
    ),
    "explore.confins.estradas.braseiro_conferida": (
        "Num trecho curto, a estrada tem os dois lados, começo e fim. Alguém conferiu cada pedra "
        "e acendeu fogo no meio. Perto do Braseiro da Estrada Conferida, os seus passos voltam a "
        "fazer barulho."
    ),
    "explore.confins.estradas.arquivo_retorno": (
        "Uma porta baixa, no barranco de uma estrada que não está no mapa. Dentro, prateleiras e "
        "o cheiro de papel guardado. É o Arquivo do Retorno. Na mesa da entrada, há uma ficha em "
        "branco e uma pena ainda molhada."
    ),
    "explore.confins.estradas.memoria_fundacao": (
        "O alicerce está ali, com a soleira gasta e o lugar do fogão escurecido. A casa, não. No "
        "registro ao lado, dois funcionários anotaram no mesmo dia o que viram, e só um deles "
        "viu paredes."
    ),
    "explore.confins.estradas.estacas_alternadas": (
        "Estacas escuras e claras se alternam na beira da estrada. Você conta enquanto anda, "
        "para não perder o rumo. Na volta do olhar, a primeira que contou já não é da cor que "
        "você lembrava."
    ),
    "explore.confins.estradas.recurso": (
        "Onde a estrada falta, o barranco ficou exposto, e há material bom ali. Você enche a mão "
        "e segue pelo pedaço que ainda existe, sem olhar demais para o que não existe."
    ),
    "explore.confins.fraturas.braseiro_limiar": (
        "O chão das Fraturas nunca parece inteiro, menos aqui. O Braseiro do Limiar Firme arde "
        "sobre uma laje que não treme, e em volta dela muitos pés deixaram a pedra lisa."
    ),
    "explore.confins.fraturas.corte_referencia": (
        "Um corte fino atravessa a rocha, a grama e um tronco caído, e nada se encaixa de um "
        "lado para o outro. Falta uma fatia do lugar, não mais larga que dois dedos. Você passa "
        "por cima sem pisar nela."
    ),
    "explore.confins.fraturas.linhas_gastas": (
        "Linhas pintadas no chão indicavam por onde andar. Estão gastas de um lado só, o de "
        "dentro. Quem passou por aqui preferiu não caminhar rente à borda, e você faz o mesmo."
    ),
    "explore.confins.fraturas.recurso": (
        "A Fratura empurrou para fora o que estava enterrado. Você recolhe o que consegue "
        "alcançar sem se debruçar, e deixa o resto para quem confiar mais no chão."
    ),
    "explore.confins.no.braseiro_retorno": (
        "Todas as trilhas do Nó Central passam por este ponto, e todas voltam a ele. O Braseiro "
        "do Nó de Retorno queima no meio, sem sombra definida. Aqui, pelo menos, chegar duas "
        "vezes ao mesmo lugar é normal."
    ),
    "explore.confins.no.camara_contradicoes": (
        "Duas portas iguais, lado a lado, com a mesma placa. Você abre uma e ouve a outra se "
        "abrir. É a Câmara das Contradições, e as duas entradas dão no mesmo corredor."
    ),
    "explore.confins.no.rede_incompleta": (
        "O diagrama cobre a parede inteira: pontos, linhas e os nomes das Regiões que você "
        "conhece. Num canto, as linhas param no meio da pedra. Não foi apagado. Quem desenhava "
        "não terminou."
    ),
    "explore.confins.no.junta_marco": (
        "Uma peça de metal une dois pedaços de um marco que nunca foram um só. O encaixe é "
        "perfeito mesmo assim. Você passa o dedo na junta e não sente onde um acaba e o outro "
        "começa."
    ),
    "explore.confins.no.recurso": (
        "Entre as peças caídas do Nó há material que ainda presta. Você separa o que pesa certo "
        "na mão e deixa o que pesa menos do que deveria."
    ),
}
