"""Variantes extras das narrações das Masmorras fora de combate (v1.25).

Cada Masmorra já tinha 1 texto de Entrada, Braseiro, Derrota final, Expiração, Abandono e
Conclusão (``dungeon_texts_data``). Aqui ficam mais 2 variantes de cada, escritas uma vez e
montadas para Solo e Grupo trocando as marcas entre chaves:

``{vc}`` você / o grupo; ``{Vc}`` Você / O grupo; ``{de}`` de você / do grupo;
``{a}`` a você / ao grupo; ``{por}`` por você / pelo grupo; ``{Cai}`` Você cai / O último do
grupo cai; ``{cada}`` com você / com cada um; ``{fim}`` fecho do Abandono (no Grupo, a
expedição dos demais continua).
"""

# ruff: noqa: E501

from __future__ import annotations

_SOLO = {
    "vc": "você",
    "Vc": "Você",
    "de": "de você",
    "a": "a você",
    "por": "por você",
    "Cai": "Você cai",
    "cada": "com você",
    "fim": "esta incursão se encerra",
}
_GROUP = {
    "vc": "o grupo",
    "Vc": "O grupo",
    "de": "do grupo",
    "a": "ao grupo",
    "por": "pelo grupo",
    "Cai": "O último do grupo cai",
    "cada": "com cada um",
    "fim": "a sua incursão se encerra, e a expedição dos demais continua sem você",
}

# Fecho comum da Derrota final (a perda das recompensas provisórias é regra atual).
_DEFEAT_TAIL = (
    " O que a incursão tinha rendido até ali se perde. O que foi visto e aprendido fica {cada}."
)

# família -> chave -> (variante 2, variante 3). A variante 1 é o texto original.
_TEMPLATES: dict[str, dict[str, tuple[str, str]]] = {
    "dungeon.tdo.cripta_ocaso": {
        "entry": (
            "A cinza chega antes de {vc}, solta no ar como um aviso. Atrás, as portas de pedra se fecham sem pressa. Nos nichos, no lugar dos nomes, restam sulcos de raspagem. Do fundo escuro vem o arranhar de algo que ainda cava.",
            "Cripta do Ocaso. O frio daqui não é de inverno, é de coisa guardada. A fuligem cobre cada degrau, e o luto parece pesar nas paredes. Nenhuma lápide está inteira. Adiante, a cinza se mexe, e {vc} avança.",
        ),
        "brazier": (
            "Entre duas lápides partidas, uma brasa teima em viver. A fuligem não a sufoca, e o luto da Cripta recua um passo. O calor chega devagar, pedra por pedra. Aqui {vc} pode descansar.",
            "Alguém acendeu este fogo e deixou só o calor para trás, sem nome nenhum. A cinza ao redor se aquieta, e o ar volta a ter fôlego. Por um momento, a Cripta esquece de pesar. Aqui {vc} pode descansar.",
        ),
        "defeat_final": (
            "{Cai}, e a cinza se fecha por cima como uma tampa. Sem um Braseiro aceso, nenhum fogo responde ao chamado. As portas da Cripta ficam mudas, e a fuligem apaga o que sobrou.",
            "{Cai}, e o escuro da Cripta fecha o corredor. Nenhum Braseiro está aceso para chamar de volta. A cinza assenta sobre tudo, inclusive sobre o rastro.",
        ),
        "expired": (
            "O tempo da Cripta passou sem pedir licença. A cinza cobriu os degraus, e as portas voltaram ao lugar. Nos nichos, os sulcos de raspagem seguem iguais. Dos passos {de}, só ficou o eco, que já se desfaz.",
            "Ninguém voltou pelo corredor, e a Cripta fechou o que tinha aberto. A fuligem assentou sobre o caminho inteiro, até a última pegada {de}. As lápides partidas guardaram o silêncio de sempre.",
        ),
        "abandon": (
            "Ainda dá para voltar. A Cripta não chama ninguém de volta, e a cinza apaga o caminho atrás de quem sai. Se sair agora, {fim}.",
            "Ainda dá para voltar. Mas a fuligem já esconde os degraus que você desceu, e a Cripta não guarda lugar para quem parte. Se sair agora, {fim}.",
        ),
        "completed": (
            "A figura da última câmara se desfaz em cinza solta. O peso que enchia os corredores vai embora de uma vez, e as lápides partidas voltam a ser só pedra. Nenhum nome voltou, mas a saída está livre. {Vc} atravessou o Ocaso.",
            "A última câmara fica quieta. A fuligem para de subir, e o ar volta a ser ar. Nada foi devolvido aos nichos, mas nada mais raspa a pedra. {Vc} deixa a Cripta com o que veio buscar.",
        ),
    },
    "dungeon.tdo.galerias_vigia": {
        "entry": (
            "A porta se fecha sem ruído, e o ar das Galerias é seco como papel guardado. Cada corredor segue alinhado, cada degrau no seu lugar. Nenhuma lâmpada acende, mas tudo parece contado. {Vc} entra num turno que ninguém encerrou.",
            "Abaixo das Ruínas, as Galerias do Vigia mantêm a ordem de sempre. Sem poeira, sem pegadas, sem desvio. A ronda segue o seu ritmo, e {vc} entra no meio dele. Ninguém pede nome nem motivo.",
        ),
        "brazier": (
            "Num canto seco, um fogo pequeno arde fora do registro. A ronda passa longe, e nenhuma ordem o menciona. A luz treme sem cadência alguma, e é isso que a torna viva. Aqui {vc} pode descansar.",
            "O protocolo das Galerias não traz instrução para esta chama. Ela arde torta no meio de corredores retos, e o calor basta. A rotina parece suspensa por um instante. Aqui {vc} pode descansar.",
        ),
        "defeat_final": (
            "{Cai}, e a ronda segue pelo corredor no mesmo passo. Sem um Braseiro aceso, não há chamado. As portas das Galerias se alinham de novo, uma depois da outra.",
            "{Cai}, e o corredor retoma a rotina como se nada tivesse acontecido. Nenhum Braseiro aceso responde. O registro das Galerias continua sem uma linha sobre o ocorrido.",
        ),
        "expired": (
            "As Galerias cumpriram o turno inteiro sem {vc}. As passagens se fecharam na ordem prevista, uma a uma. A poeira voltou aos corredores, alinhada como antes. Do caminho {de}, nenhum registro.",
            "O turno terminou, e o seguinte começou no mesmo ponto. As portas das Galerias se alinharam sobre a passagem aberta. Sobrou o corredor limpo, como se ninguém tivesse entrado.",
        ),
        "abandon": (
            "Ainda dá para voltar. Mas as Galerias fecham o posto de quem sai, e a ronda não se atrasa por isso. Se sair agora, {fim}.",
            "Ainda dá para voltar. A ordem das Galerias não prevê quem parte no meio do turno, e a porta se alinha de novo atrás de você. Se sair agora, {fim}.",
        ),
        "completed": (
            "O Custódio do Primeiro Selo cede, e a ronda não recomeça. Os corredores seguem alinhados, mas agora só por inércia. Nenhuma ordem manda {vc} ficar. As Galerias voltam ao silêncio de antes.",
            "O último comando das Galerias se perde sem resposta. O Custódio do Primeiro Selo para, e a rotina se desfaz no corredor. O ar parado volta a ser só ar. {Vc} sai com o que veio buscar.",
        ),
    },
    "dungeon.vde.fosso_raizes": {
        "entry": (
            "A passarela balança sob {vc}, e o Fosso das Raízes se abre sem fundo. As raízes se estendem de um lado a outro como cordas tensas. Em cada nó há uma marca deixada por quem passou antes. Nenhuma diz se esse alguém voltou.",
            "Abaixo da Mata Suspensa, o Fosso engole a luz antes do primeiro degrau. O caminho é de raiz trançada, e cada passo o faz estalar. Os nós carregam marcas velhas de passagem. Lá embaixo, o escuro espera.",
        ),
        "brazier": (
            "Num nó de raízes secas, um fogo pequeno estala. A escuridão do Fosso fica um pouco mais longe. As cordas deixam de balançar, e o vazio abaixo parece menos faminto. Aqui {vc} pode descansar.",
            "Entre duas raízes grossas, a brasa encontrou onde se firmar. O calor sobe pela madeira velha, e a passarela para de ranger. Por um instante, nada puxa para baixo. Aqui {vc} pode descansar.",
        ),
        "defeat_final": (
            "{Cai}, e as raízes não se movem para segurar. Sem um Braseiro aceso, o Fosso guarda o que recebe. A passarela se refaz sobre o vazio, intacta.",
            "{Cai}, e o escuro do Fosso se fecha por cima. Nenhuma corda se estica, nenhum fogo chama de volta. Os nós se apertam sobre o rastro, um a um.",
        ),
        "expired": (
            "O Fosso esperou até as raízes se cansarem de esperar. Os nós se apertaram sobre o caminho, e a passarela voltou a ser só vão. No último nó, a marca de passagem {de} é a única coisa que ficou.",
            "As raízes cresceram sobre a passarela enquanto o tempo corria. Cada corda tomou o lugar de um degrau. O Fosso voltou ao que era antes, fundo e quieto. Da passagem {de}, resta um nó mais apertado.",
        ),
        "abandon": (
            "Ainda dá para subir. Mas as raízes não esperam quem se solta delas, e os nós se apertam atrás, um depois do outro. Se sair agora, {fim}.",
            "Ainda dá para subir pela passarela. O Fosso, porém, não guarda a marca de quem desiste, e a corda que você largar se refaz sozinha. Se sair agora, {fim}.",
        ),
        "completed": (
            "O Que Pende cede de uma vez só. As cordas do Fosso amolecem e se recolhem para as paredes. O vão volta a ser altura e escuro, sem ninguém dentro. A Mata Suspensa respira lá em cima, e {vc} sobe com o que veio buscar.",
            "A tensão deixa as raízes, uma corda depois da outra. O Que Pende já não pende. A passarela firma sob os pés, e o vazio abaixo é apenas vazio. {Vc} sobe do Fosso com o que veio buscar.",
        ),
    },
    "dungeon.vde.santuario_no_antigo": {
        "entry": (
            "A descida termina no Santuário do Nó Antigo, e o nome é mais novo que a pedra. Raízes atravessam as paredes lavradas como veias. Pedra e raiz dividem o espaço sem ceder uma à outra. Algo adiante ainda guarda o que o nó aperta.",
            "Do Claustro das Raízes, {vc} desce até um salão de pedra e madeira viva. As raízes entram pelo teto e saem pelo chão, sem pressa. Nenhum som, só o estalo de fibra que se estica. O Nó Antigo espera mais fundo.",
        ),
        "brazier": (
            "Entre duas raízes grossas, um fogo baixo se firma. A pedra velha guarda o calor sem cobrar nada. O nó continua apertado lá adiante, mas aqui o ar solta. Aqui {vc} pode descansar.",
            "Uma brasa pequena arde onde a raiz e a pedra se separam um palmo. O calor entra devagar, e o estalo das fibras diminui. Por um momento, o Santuário só existe. Aqui {vc} pode descansar.",
        ),
        "defeat_final": (
            "{Cai}, e as raízes avançam sobre o corredor sem pressa. Sem um Braseiro aceso, nenhum calor alcança o que ficou. O Santuário volta ao próprio peso, pedra apertada por raiz.",
            "{Cai}, e o silêncio de pedra e raiz se fecha. Nenhum fogo está aceso para responder. As fibras cobrem o chão onde tudo aconteceu.",
        ),
        "expired": (
            "O Santuário esperou, e as raízes seguiram crescendo no vagar delas. O corredor estreitou, palmo a palmo, até quase sumir. Pedra e fibra se apertaram de novo uma contra a outra. Da passagem {de}, ficou só uma depressão no musgo.",
            "As raízes fecharam o caminho enquanto o tempo corria. A pedra lavrada voltou a ficar sozinha com a madeira viva. O nó apertou um pouco mais. Nada ali diz que {vc} esteve aqui.",
        ),
        "abandon": (
            "Ainda dá para voltar ao Claustro. Mas as raízes se fecham sobre o caminho de quem parte, e o que foi aberto aqui não fica aberto. Se sair agora, {fim}.",
            "Ainda dá para subir. O Santuário não segura ninguém, e também não guarda a passagem. As fibras já se movem atrás de você. Se sair agora, {fim}.",
        ),
        "completed": (
            "O Guardião do Nó Antigo cede, e o nó afrouxa uma volta inteira. As raízes recuam da pedra, devagar, e o Santuário respira. A estrutura continua de pé, sem dono. {Vc} deixa o Nó Antigo com o que veio buscar.",
            "O Nó Antigo se desfaz sem ruído. As raízes soltam a pedra, e a pedra solta as raízes. O Santuário fica quieto, só estrutura, só peso. {Vc} sai com o que veio buscar.",
        ),
    },
    "dungeon.nareth.galerias_meridiano": {
        "entry": (
            "A comporta se abre para as Galerias do Meridiano, e o ar tem cheiro de metal frio. Tubos e trilhos correm retos e depois voltam ao mesmo eixo. São redes de manutenção, ainda no lugar. {Vc} entra num circuito que sempre fecha em si.",
            "Abaixo da planície de Nareth, as Galerias do Meridiano seguem os seus trilhos. Cada curva devolve ao ponto de onde saiu. Nenhuma placa indica a saída, só a próxima junção. {Vc} avança pelo circuito.",
        ),
        "brazier": (
            "Na junção onde os trilhos se cruzam, um fogo baixo ocupa o lugar de uma lâmpada morta. O zumbido dos tubos se afasta. O circuito, por um instante, deixa de pedir passagem. Aqui {vc} pode descansar.",
            "Uma brasa pequena arde ao lado de uma calha seca. Nenhuma ronda de manutenção passa por aqui. O calor não segue trilho nenhum, e por isso acolhe. Aqui {vc} pode descansar.",
        ),
        "defeat_final": (
            "{Cai}, e os trilhos seguem o traçado sem desvio. Sem um Braseiro aceso, o circuito não tem para onde devolver. As comportas se fecham em sequência, uma atrás da outra.",
            "{Cai}, e o circuito completa a curva como se nada houvesse. Nenhum fogo aceso chama de volta. A poeira da calha cobre o rastro.",
        ),
        "expired": (
            "O circuito deu mais uma volta enquanto {vc} não voltava. Os trilhos retornaram ao ponto de partida, e a comporta se fechou. Do corredor de serviço restou só o eco. Da passagem {de}, apenas poeira na calha.",
            "As Galerias completaram o percurso e começaram outro. A comporta voltou ao lugar, e a calha seguiu seca. Nada nos trilhos lembra quem passou. Só a poeira guarda a direção que {vc} tomou.",
        ),
        "abandon": (
            "Ainda dá para voltar. Mas o circuito não se desvia por quem sai, e os trilhos seguem, iguais, depois da partida. Se sair agora, {fim}.",
            "Ainda dá para voltar pela comporta. As Galerias fecham a curva atrás de quem parte, e nada nelas pede que alguém fique. Se sair agora, {fim}.",
        ),
        "completed": (
            "O Que Retorna não retorna mais. O último circuito se rompe, e os trilhos ficam sem sentido. As Galerias do Meridiano silenciam, sem a volta de sempre. A comporta se abre para a luz seca de Nareth, e {vc} sai.",
            "O eixo se solta do traçado, e os tubos perdem o compasso. Nada mais volta ao ponto de partida. A comporta cede sem esforço. {Vc} deixa o Meridiano com o que veio buscar.",
        ),
    },
    "dungeon.nareth.observatorio_afundado": {
        "entry": (
            "A escada inclinada leva ao Observatório Afundado, e o chão não acerta com a parede. Marcas de medida cobrem a pedra, cada uma em desacordo com a vizinha. Aqui se comparavam referências, e nenhuma sobreviveu inteira. {Vc} desce conferindo cada passo.",
            "O Observatório Afundado ficou torto sob o solo, como pedra que perdeu o prumo. Nas paredes, linhas de medida se cruzam sem concordar. A descida não tem nível firme. {Vc} avança com cuidado.",
        ),
        "brazier": (
            "Num canto que ainda mantém o prumo, uma brasa arde sem referência a nada. As linhas de medida ao redor perdem a nitidez. O calor não se compara com outro, e basta. Aqui {vc} pode descansar.",
            "Um fogo baixo se equilibra numa quina reta, a única que sobrou. As marcas das paredes parecem esperar. Por um instante, nada precisa conferir com nada. Aqui {vc} pode descansar.",
        ),
        "defeat_final": (
            "{Cai}, e o Observatório não toma nota. Sem um Braseiro aceso, não há ponto fixo para onde voltar. A inclinação aperta o corredor, e a escada se perde da medida.",
            "{Cai}, e as linhas de medida seguem discordando, sem testemunha. Nenhum fogo aceso marca onde retornar. O solo torto cobre o lugar da queda.",
        ),
        "expired": (
            "O Observatório esperou, e a medida se desfez outra vez. As linhas voltaram a discordar, e a escada tombou mais um pouco. A descida aberta {por} ficou soterrada. Nenhuma referência guardou a passagem.",
            "A pedra tombou mais um grau enquanto ninguém media. O Observatório esqueceu a descida que estava aberta. Nas paredes, as marcas seguem em desacordo, e nenhuma registra a passagem {de}.",
        ),
        "abandon": (
            "Ainda dá para subir. Mas o Observatório não guarda a medida de quem parte, e a escada se inclina de novo atrás de você. Se sair agora, {fim}.",
            "Ainda dá para subir a escada. A pedra torta não guarda lugar para quem sai, nem marca onde se esteve. Se sair agora, {fim}.",
        ),
        "completed": (
            "O Guardião da Referência perde o ponto zero, e as linhas de medida se soltam da pedra. Nada mais compara com nada. O Observatório Afundado se cala, torto e imóvel. A escada, por fim, sobe reta, e {vc} sai com o que veio buscar.",
            "Sem o Guardião da Referência, as marcas deixam de discordar: simplesmente se apagam. O Observatório fica parado no ângulo em que caiu. A subida é curta e firme. {Vc} deixa o lugar com o que veio buscar.",
        ),
    },
    "dungeon.varzeas.enfermaria_afundada": {
        "entry": (
            "A porta baixa abre para a Enfermaria Afundada, e a água fria sobe até o tornozelo. Os leitos de pedra seguem alinhados, cada um com a sua marca de triagem. O cheiro de remédio antigo ainda paira no ar. Nenhuma alta foi dada, e nenhuma foi negada.",
            "Nos Brejos do Pulso, uma porta baixa dá para a Enfermaria. A água cobre o chão e ondula em torno dos leitos. Aqui se decidia quem podia esperar e quem não podia. {Vc} entra numa rotina de cuidado que perdeu o fim.",
        ),
        "brazier": (
            "Sobre um leito seco, um fogo baixo cuida do que pode. A água fica junto à parede, sem alcançá-lo. O cheiro de remédio velho se dissolve na fumaça. Aqui {vc} pode descansar.",
            "Num canto longe da água, uma brasa firma o calor sobre a pedra do leito. O ritmo da Enfermaria afrouxa. Por um instante, ninguém é examinado. Aqui {vc} pode descansar.",
        ),
        "defeat_final": (
            "{Cai}, e a Enfermaria anota o caso sem concluir. Sem um Braseiro aceso, nenhum leito seco espera. A água sobe sobre o corredor e leva as marcas.",
            "{Cai}, e a triagem passa adiante, sem pausa. Nenhum Braseiro aceso chama de volta. A água cobre o piso e o que ficou nele.",
        ),
        "expired": (
            "A Enfermaria esperou, e a água continuou subindo. Os leitos afundaram mais um pouco, e a porta baixa se fechou sobre o corredor. Nenhum prontuário guarda o caso. Da passagem {de}, restou só uma marca na pedra molhada.",
            "A água subiu até a porta baixa sumir de vista. A Enfermaria seguiu o seu procedimento sem ninguém para receber. Os leitos ficaram em fila, vazios. Nenhum registro diz que {vc} esteve ali.",
        ),
        "abandon": (
            "Ainda dá para sair. Mas a Enfermaria não libera quem vai embora no meio do procedimento, e a água fecha a porta aos poucos. Se sair agora, {fim}.",
            "Ainda dá para sair pela porta baixa. A Enfermaria não registra alta de quem deixa a fila, e a água sobe atrás de você. Se sair agora, {fim}.",
        ),
        "completed": (
            "O Persistente interrompe o procedimento. A água para de se mexer, e a Enfermaria enfim encerra o que não sabia encerrar. Os leitos ficam em fila, quietos. A porta baixa se abre para os Brejos, e {vc} sai com o que veio buscar.",
            "O Persistente para, e o cuidado sem fim termina. A água assenta, clara pela primeira vez. A Enfermaria Afundada não pede mais nada. {Vc} deixa o lugar com o que veio buscar.",
        ),
    },
    "dungeon.varzeas.cisterna_transferencia": {
        "entry": (
            "O duto largo termina na Cisterna de Transferência. Tanques e canais cruzam o espaço, cheios de um líquido rubro quase parado. Dentro das paredes, as bombas estalam sem parar. {Vc} entra num sistema que ninguém desligou.",
            "Na Cisterna, o ar tem um zumbido baixo que não vem de lugar nenhum. O líquido rubro corre devagar entre os tanques, sempre rumo a algum destino. Aqui se armazenava e se redistribuía o que a Região precisava. As válvulas ainda obedecem a alguma ordem.",
        ),
        "brazier": (
            "Ao lado de um tanque seco, um fogo baixo estala. O líquido rubro se afasta das paredes, e a pressão dos canais cede. O zumbido das bombas fica longe. Aqui {vc} pode descansar.",
            "Numa válvula fechada, uma brasa pequena se acomoda. O fluxo em volta desacelera. O calor é o único movimento que não leva a lugar nenhum. Aqui {vc} pode descansar.",
        ),
        "defeat_final": (
            "{Cai}, e a Cisterna fecha uma válvula sobre o corredor. Sem um Braseiro aceso, nenhum canal devolve o que levou. O líquido rubro sobe e cobre o duto da entrada.",
            "{Cai}, e o fluxo segue sem notar. Nenhum Braseiro aceso responde. As bombas mantêm o compasso, e o líquido rubro cobre o piso.",
        ),
        "expired": (
            "A Cisterna esperou, e o fluxo não parou. As válvulas se fecharam em sequência, e o duto voltou a encher. O líquido rubro cobriu os degraus da entrada. A passagem {de} foi redistribuída com o resto.",
            "As bombas bateram o compasso de sempre enquanto ninguém voltava. O duto se encheu, e a entrada afundou no rubro. Nada na Cisterna indica que {vc} passou por ela.",
        ),
        "abandon": (
            "Ainda dá para voltar pelo duto largo. O fluxo não muda por quem parte, e a entrada se fecha logo atrás. Se sair agora, {fim}.",
            "Ainda dá para voltar. A Cisterna segue bombeando, com ou sem ninguém dentro, e o duto se enche aos poucos atrás de você. Se sair agora, {fim}.",
        ),
        "completed": (
            "O Coração de Transferência perde a pressão. Os canais esvaziam devagar, até o último estalo de bomba. A Cisterna fica sem fluxo, pela primeira vez. {Vc} sai pelo duto seco, com o que veio buscar.",
            "O líquido rubro estaciona nos tanques, e o zumbido se apaga. Nenhuma válvula abre ou fecha. A Cisterna, enfim, para de redistribuir. {Vc} sai com o que veio buscar.",
        ),
    },
    "dungeon.altos.pedreira_contrapeso": {
        "entry": (
            "A rampa de arrasto desce até o corte da Pedreira do Contrapeso. Guindastes velhos pendem sobre o vazio, e cabos grossos cruzam o ar. A pedra ainda é movida em ciclos, sem que alguém peça. {Vc} entra num trabalho sem fim marcado.",
            "Na Pedreira, o ranger dos cabos marca o ritmo. Blocos de basalto sobem e descem sozinhos, cada um no seu ciclo. Ninguém mandou parar, e ninguém manda seguir. O pó cobre {vc} aos poucos.",
        ),
        "brazier": (
            "Junto a um trilho abandonado, um fogo baixo arde sem carga alguma. Os cabos deixam de ranger, e o pó assenta. Lá fora, os ciclos seguem sem pressa. Aqui {vc} pode descansar.",
            "Num recanto do corte, uma brasa pequena se firma entre blocos parados. Nada sobe, nada desce, por um instante. O pó de basalto assenta em volta. Aqui {vc} pode descansar.",
        ),
        "defeat_final": (
            "{Cai}, e um guindaste completa o ciclo sem interrupção. Sem um Braseiro aceso, nenhum trilho leva de volta. O pó de basalto cobre a rampa.",
            "{Cai}, e a pedreira conta mais uma carga movida. Nenhum Braseiro aceso responde. Os cabos seguem esticados sobre o corte.",
        ),
        "expired": (
            "A Pedreira esperou, e os guindastes completaram mais uma volta. A rampa de arrasto ficou coberta de pó. O corte se fechou sem ruído. Da passagem {de}, só restou um risco no chão.",
            "Os ciclos não pararam, e o tempo foi movido junto com a pedra. O pó cobriu a entrada, e os cabos rangeram sobre o corte vazio. Nada na Pedreira indica que {vc} passou.",
        ),
        "abandon": (
            "Ainda dá para subir a rampa. Mas a pedreira não interrompe o ciclo por quem sai, e os guindastes seguem, iguais, depois da partida. Se sair agora, {fim}.",
            "Ainda dá para subir. O corte não cobra ninguém por partir, mas também não espera, e o pó já cobre a rampa atrás de você. Se sair agora, {fim}.",
        ),
        "completed": (
            "O Peso sem Fim chega ao chão, e os cabos soltam. Os guindastes param no meio do movimento. A Pedreira fica imóvel, sem ciclo, pela primeira vez. O pó de basalto assenta sobre o corte, e {vc} sai com o que veio buscar.",
            "O último bloco encosta no fundo, e nada o levanta de novo. Os cabos ficam frouxos, e o ranger some. A Pedreira do Contrapeso é só pedra e ferro. {Vc} sobe a rampa com o que veio buscar.",
        ),
    },
    "dungeon.altos.bastilha_profunda": {
        "entry": (
            "A escada fria desce até a Bastilha Profunda. Placas de ordem cobrem as paredes, escritas por prioridade. Uma manda abrir, a seguinte manda fechar, e nenhuma foi revogada. {Vc} entra onde as ordens ainda disputam o comando.",
            "Na Bastilha Profunda, cada porta tem duas ordens, e elas não concordam. As placas se acumulam até o teto, cada uma com a sua prioridade. O ar tem o peso de uma decisão adiada. {Vc} avança entre instruções que se contradizem.",
        ),
        "brazier": (
            "Numa sala sem placas, um fogo baixo arde sem prioridade. As ordens da Bastilha ficam do lado de fora, mudas. O calor não manda nada. Aqui {vc} pode descansar.",
            "Um fogo pequeno ocupa o canto aonde nenhuma instrução chegou. Por um instante, a disputa das ordens fica abafada. O ar é só ar, sem comando. Aqui {vc} pode descansar.",
        ),
        "defeat_final": (
            "{Cai}, e a Bastilha arquiva o caso sem decidir. Sem um Braseiro aceso, nenhuma ordem manda voltar. Uma porta se fecha por prioridade antiga.",
            "{Cai}, e duas ordens discordam sobre o que fazer. Nenhuma delas chama de volta, e nenhum Braseiro aceso responde. A porta mais antiga prevalece e se fecha.",
        ),
        "expired": (
            "A Bastilha esperou, e uma ordem mais velha tomou o lugar da que abriu a passagem. As portas se fecharam por prioridade. O arquivo voltou ao estado anterior. Nenhum registro cita {vc}.",
            "As placas disputaram o comando enquanto o tempo corria, e a mais antiga venceu. A passagem aberta foi selada. A Bastilha segue como estava, sem mencionar quem passou.",
        ),
        "abandon": (
            "Ainda dá para voltar. Mas a Bastilha não revoga a ordem de quem parte. A saída é anotada sem ser aprovada, e a incursão fica arquivada. Se sair agora, {fim}.",
            "Ainda dá para voltar. Nenhuma placa da Bastilha autoriza ou proíbe a saída, e por isso a porta obedece à mais antiga. Se sair agora, {fim}.",
        ),
        "completed": (
            "O Guardião do Contrapeso cede, e a disputa das ordens esvazia. Nenhuma prevaleceu, nenhuma foi revogada. As placas continuam nas paredes, sem voz. A decisão que ninguém tomou fica guardada na Bastilha. {Vc} sai com o que veio buscar.",
            "As portas da Bastilha param de obedecer. O Guardião do Contrapeso cai, e as instruções perdem a prioridade. Cada placa vira só uma placa. {Vc} sai da Bastilha com o que veio buscar.",
        ),
    },
    "dungeon.confins.arquivo_retorno": {
        "entry": (
            "A porta de registro abre para o Arquivo do Retorno. Aqui se anotava quem partia e quem voltava, lado a lado, em placas de pedra. Algumas se repetem, com o mesmo nome e a mesma marca. {Vc} procura o próprio lugar entre elas.",
            "O Arquivo do Retorno guarda placas de saída e placas de retorno, alinhadas em fileiras longas. Algumas estão duplicadas, exatamente iguais. O ar cheira a pedra de registro. {Vc} avança e confere os nomes, um por um.",
        ),
        "brazier": (
            "Numa estante de pedra sem placas, um fogo baixo faz as vezes de registro. Nada ali consta, nada é cobrado. A fumaça leva o cheiro de pedra velha. Aqui {vc} pode descansar.",
            "Entre duas fileiras de placas, um fogo pequeno arde num vão sem nome. O silêncio do Arquivo suspende a contagem. Por um instante, ninguém entra nem sai. Aqui {vc} pode descansar.",
        ),
        "defeat_final": (
            "{Cai}, e o Arquivo anota a saída em silêncio. Nenhum Braseiro aceso escreve o retorno. A página fica aberta sobre a mesa de pedra.",
            "{Cai}, e uma placa nova é gravada com a marca da saída. A linha do retorno permanece em branco. Sem um Braseiro aceso, nada a preenche.",
        ),
        "expired": (
            "O Arquivo esperou, e a página foi fechada com a saída ainda em aberto. A porta de registro voltou a ser só uma porta. Nenhuma placa guarda o registro da passagem {de}.",
            "A fila de placas ganhou mais uma saída sem retorno. A porta de registro se fechou sobre o corredor. O Arquivo não anotou o fim da passagem {de}.",
        ),
        "abandon": (
            "Ainda dá para voltar. Mas o Arquivo anota a saída, e o que se anota permanece. Uma placa de saída será gravada sem a de retorno. Se sair agora, {fim}.",
            "Ainda dá para voltar. O Arquivo grava a saída de quem parte e não grava o retorno que não houve. A página fica aberta. Se sair agora, {fim}.",
        ),
        "completed": (
            "O Arquivo do Retorno completa a última linha. Entrada e saída coincidem num único traço. As placas repetidas ficam em silêncio, sem mais cópias. {Vc} deixa o Arquivo com o que veio buscar.",
            "A fila de placas termina onde devia terminar. O Que Chega Antes não se anuncia mais à porta. Cada nome consta uma vez só, e a página se fecha. {Vc} sai com o que veio buscar.",
        ),
    },
    "dungeon.confins.camara_contradicoes": {
        "entry": (
            "O corredor de referência termina na Câmara das Contradições. As placas dizem uma coisa, e a vizinha diz o oposto, sem se anularem. Nenhuma ordem de leitura as concilia. {Vc} entra sem saber qual versão vale.",
            "Na Câmara, cada parede guarda duas leituras do mesmo fato. As duas persistem, lado a lado, sem ceder. O ar tem o peso de uma discussão antiga. {Vc} avança sem ter com quem concordar.",
        ),
        "brazier": (
            "Num pátio onde só existe uma versão, um fogo baixo arde sem contestação. As placas ao redor estão em branco. O calor não afirma nem nega. Aqui {vc} pode descansar.",
            "Uma brasa pequena ocupa o espaço entre duas placas que não se tocam. Por um instante, nenhuma contradiz a outra. Só o calor é certo. Aqui {vc} pode descansar.",
        ),
        "defeat_final": (
            "{Cai}, e a Câmara guarda duas versões da queda. Sem um Braseiro aceso, nenhuma delas chama de volta. As placas se calam, uma depois da outra.",
            "{Cai}, e uma placa afirma que foi assim, e outra afirma que não foi. Nenhum Braseiro aceso desempata. As portas se fecham sem escolher.",
        ),
        "expired": (
            "A Câmara esperou, e as placas passaram a discordar também sobre isso. Numa, {vc} atravessou. Noutra, nem chegou a entrar. A porta se fechou sem corrigir nenhuma.",
            "O tempo da Câmara não decidiu nada. As placas afirmam que {vc} ficou, e afirmam que partiu. Nenhuma cede, e a porta se fecha.",
        ),
        "abandon": (
            "Ainda dá para voltar. A Câmara aceita as duas versões da sua saída, e nenhuma é a correta. A porta se abre, e as placas continuam discordando. Se sair agora, {fim}.",
            "Ainda dá para voltar. Uma placa diz que sair é fugir, e a vizinha diz que sair é se pôr a salvo. A Câmara não escolhe entre elas. Se sair agora, {fim}.",
        ),
        "completed": (
            "A Testemunha Impossível cala as duas versões ao mesmo tempo. As placas esvaziam, e nada mais contradiz nada. A Câmara das Contradições fica sem nada a afirmar. {Vc} sai com o que veio buscar.",
            "A última placa perde a afirmação, e a vizinha perde a negação. Não restou versão nenhuma, nem a certa nem a errada. A Câmara é só uma sala. {Vc} sai com o que veio buscar.",
        ),
    },
}


def _build(template: str, key: str, marks: dict[str, str]) -> str:
    text = template + (_DEFEAT_TAIL if key == "defeat_final" else "")
    return "<i>" + text.format(**marks) + "</i>"


EXTRA_TEXTS: dict[str, dict[str, dict[str, tuple[str, ...]]]] = {
    family: {
        key: {
            "solo": tuple(_build(t, key, _SOLO) for t in variants),
            "group": tuple(_build(t, key, _GROUP) for t in variants),
        }
        for key, variants in keys.items()
    }
    for family, keys in _TEMPLATES.items()
}
