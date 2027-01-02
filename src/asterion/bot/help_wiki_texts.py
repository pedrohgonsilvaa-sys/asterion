"""Textos aprovados da Ajuda (wiki, seção T): 21 assuntos, páginas e blocos.

Fonte: docs/auditoria_visual/WIKI_TEXTOS_SECAO_T.md. Cada página é uma tupla de
blocos (subtítulo, texto); o primeiro bloco da página 1 não tem subtítulo.
"""

HELP_TOPICS = (
    ("survive", "🩹", "Como Sobreviver",
     "As poucas regras que decidem se você volta inteiro."),
    ("start", "🌒", "Tutorial",
     "O começo da jornada, do nome do personagem até a primeira fogueira, e as "
     "ferramentas que você usa para continuar vivo."),
    ("combat", "⚔️", "Combate",
     "O combate de Asterion é por turnos: você age, o inimigo age, e quem lê melhor "
     "o que o outro faz sobrevive."),
    ("explore", "⛰️", "Desbravar",
     "Desbravar é ir além da trilha conhecida. Cada tentativa sorteia o que o "
     "terreno guarda: muitas vezes uma luta, às vezes um achado."),
    ("dungeon", "⛓️", "Masmorras",
     "Câmaras antigas que guardam o que a superfície esqueceu. Cada Região tem duas."),
    ("character", "🧍", "Personagem",
     "Tudo o que define quem você é em Asterion."),
    ("attributes", "📊", "Atributos",
     "Quatro números definem o seu corpo em combate."),
    ("equipment", "🛡️", "Equipamentos",
     "O que você veste decide o quanto aguenta e o quanto machuca."),
    ("arts", "✨", "Artes",
     "Artes são os seus golpes treinados. Cada Classe tem as suas."),
    ("talents", "🌿", "Talentos",
     "Pequenos ajustes permanentes que moldam a sua build."),
    ("path", "🧭", "Caminho",
     "A Classe diz o que você é. O Caminho diz como você luta."),
    ("proficiencies", "🪖", "Proficiências",
     "Saber usar o que você segura e veste."),
    ("professions", "🔨", "Ofícios",
     "Quem faz o que o mundo usa. Cinco Ofícios, dois ativos por vez."),
    ("market", "🏪", "Mercado",
     "O Mercado é feito pelos jogadores. Você vende itens na sua Loja, oferece o seu"
     " Ofício como Serviço e troca itens direto com outro aventureiro."),
    ("guild", "🏰", "Guilda",
     "Ninguém atravessa as Terras do Ocaso sozinho por muito tempo. Uma Guilda junta"
     " aventureiros sob um nome e um brasão."),
    ("arena", "🏟️", "Arena",
     "Na Arena não há criatura para culpar: do outro lado está alguém que treinou "
     "tanto quanto você. A Vigília mede o seu nome em lutas que contam para a "
     "Classificação; as Salas reúnem amigos e rivais sem nada em jogo além do "
     "orgulho."),
    ("events", "🌌", "Eventos",
     "Há dias em que Asterion não espera por ninguém."),
    ("group", "👥", "Grupo",
     "Aliados para atravessar o que sozinho seria longo demais."),
    ("benefits", "🎁", "Benefícios",
     "Pequenos gestos do mundo para quem volta e para quem traz alguém."),
    ("codex", "📖", "Códice",
     "O que Asterion sabe, e o que você já descobriu."),
    ("account", "👤", "Conta",
     "Aqui você cuida da identidade do personagem: o nome pelo qual Asterion o "
     "conhece e, se for o caso, o fim da sua jornada."),
)

PAGE_INTRO: dict[str, str] = {
    "arena": (
        "Na Arena não há criatura para culpar: do outro lado está alguém que treinou "
        "tanto quanto você. A Vigília mede o seu nome em lutas que contam para a "
        "Classificação; as Salas reúnem amigos e rivais sem nada em jogo além do orgulho."
    ),
    "start": (
        "O primeiro passo da jornada: do nome que você escolhe à primeira fogueira que "
        "encontrar. Aqui começa sua história — com as ferramentas que carrega, os recursos "
        "que aprende a usar e tudo aquilo de que precisará para permanecer vivo enquanto a "
        "estrada se abre diante de você."
    ),
}
HELP_PAGES: dict[str, tuple[tuple[tuple[str, str], ...], ...]] = {
    "survive": (
        (
            ("🔥 Descanse antes de lutar",
             "A vida não volta sozinha depois da luta. Descansar num Braseiro cura tudo, de "
             "graça. Ferido, com menos da metade da vida, o Desbravar também passa a levar você "
             "a um Braseiro: a chance é de 25% e sobe 25% a cada tentativa."),
            ("✨ Use a Arte sempre que puder",
             "A Arte inicial bate bem mais que o Ataque Básico e recarrega em poucos turnos: "
             "use, ataque enquanto espera, e use de novo."),
            ("🧪 Beba Poção abaixo da metade da vida",
             "Beber não gasta o seu turno: beba e ataque na mesma vez."),
            ("🛡️ Defenda o golpe avisado",
             "Quando o inimigo prepara um golpe pesado, Defenda. Você corta 60% do dano e o seu "
             "próximo golpe sai 60% mais forte."),
            ("🏃 Fuja se for cair",
             "Fugir nunca tira XP. Do Nv. 5 em diante, perder a luta tira 10% do XP do nível, "
             "que volta na próxima vitória no mesmo lugar."),
        ),
    ),
    "start": (
        (
            ("👤 Criação",
             "Você escolhe, nesta ordem, Nome, Gênero, Raça e Classe, e confirma tudo antes "
             "de partir. O nome tem de 3 a 16 letras de A a Z, sem acentos, números nem "
             "espaços, e é único no servidor. Classe e Raça não mudam depois; o Caminho, sim "
             "(ver a página Caminho). Cada conta do Telegram tem um personagem por servidor, "
             "e abrir o jogo em vários aparelhos continua sendo o mesmo personagem."),
        ),
        (
            ("🐺 Prólogo",
             "O Prólogo é um único combate, feito para ensinar o básico. O inimigo é "
             "sorteado entre o Cão Cinéreo e o Corvo de Fuligem; você não escolhe. Atacar, "
             "Defender e a primeira Arte da sua Classe ficam disponíveis desde o primeiro "
             "turno. Vencer rende 8 XP e 1 Coroa, e a bolsa dos destroços traz mais 2 "
             "Coroas e 1 Resíduo do Ocaso, uma vez por personagem. Perder também encerra o "
             "Prólogo, só sem os 8 XP. Nada disso gasta Vigor."),
        ),
        (
            ("🎒 Equipamentos Iniciais",
             "Todo personagem nasce com a arma da Classe equipada, uma armadura completa de "
             "4 peças (Cabeça, Torso, Mãos e Pés), todas Comuns, +0 e Grau I, e 3 Poções de "
             "Cura. Sentinela leva Espada e armadura Pesada; Errante, Adaga e Leve; Vigia, "
             "Arco e Leve; Tecelão, Cajado e Veste; Oráculo, Orbe e Veste; Luminar, Cetro e "
             "Média. Tudo é vinculado a você e não pode ser vendido. Não há Arma Secundária; "
             "Acessório e Artefato começam vazios. Isso acontece uma única vez, na criação, "
             "e o Legado não repete."),
        ),
        (
            ("🔥 Braseiros",
             "Braseiros são fogueiras seguras. Descansar num Braseiro restaura o HP por "
             "completo e remove os estados comuns de combate, mas não devolve Vigor. O "
             "primeiro é o Braseiro da Estrada, no fim do Prólogo. Quando você é derrotado, "
             "é nele, ou no Braseiro mais próximo, que o caminho recomeça."),
        ),
        (
            ("⚡ Vigor",
             "Vigor é o fôlego que o jogo cobra para você entrar em uma luta. Ele é gasto "
             "uma vez, na entrada, e não a cada turno nem a cada golpe. Entrar em um combate "
             "do Desbravar, numa Masmorra, num Flagelo, numa partida de PvP ou na Ruptura "
             "custa 1 Vigor. O máximo depende da Classe e do nível: entre 31 e 34 no Nv. 1, "
             "e entre 123 e 135 no Nv. 60. Você recupera 1 Vigor a cada 10 minutos, e subir "
             "de nível recalcula o máximo, sem encher o Vigor. Com o Vigor em 0, nada é "
             "bloqueado, mas o que se repete rende 15% do XP, metade das Coroas e metade "
             "da chance de materiais e drops. O XP de recompensas únicas (missões, "
             "Feitos, descobertas) vem inteiro. Deslocar-se entre Locais não custa Vigor, "
             "e o Braseiro não o restaura."),
        ),
    ),
    "combat": (
        (
            ("",
             "O combate de Asterion é por turnos: você age, o inimigo age, e quem lê melhor "
             "o que o outro faz sobrevive."),
            ("⏱️ Turnos",
             "Cada rodada começa pela ordem de AGI, do maior para o menor. Se a AGI mudar no"
             " meio da luta, a nova ordem só vale na rodada seguinte. Em empate, uma ordem "
             "sorteada no início do combate se mantém até o fim. Não há posição nem "
             "distância: Corpo a Corpo e À Distância são só identidades de golpe, e não "
             "existe fogo amigo. Num combate solo contra criatura, 30 minutos sem agir "
             "contam como abandono."),
            ("🗡️ Dano",
             "O dano bruto é o seu ATQ vezes o coeficiente do golpe (o Ataque Básico vale "
             "100%). A DEF do alvo reduz esse valor por DEF / (DEF + N), e N cresce com o "
             "nível de quem ataca: cerca de 75 no Nv. 1, 114 no Nv. 10, 293 no Nv. 30 e 1.200 no "
             "Nv. 60. Exemplo: ATQ 1.500, golpe de 100%, DEF 800 e atacante Nv. 60. A redução é "
             "800 / (800 + 1.200) = 40%, e o golpe causa 900 de dano. O valor final é arredondado "
             "para cima, e todo golpe que acerta causa pelo menos 1."),
            ("💥 Crítico, Esquiva e Bloqueio",
             "A chance de crítico base é 5% e o crítico causa 150% do dano. Esquiva e "
             "Bloqueio começam em 0%. Um Bloqueio válido reduz o dano em 35%. Depois de 2 "
             "Esquivas seguidas contra o mesmo alvo, o próximo ataque direto não pode ser "
             "esquivado. Em todo combate, o Bloqueio vai até 30% e a Precisão até 30%. No PvP, "
             "o crítico vai até 40% e a Esquiva até 25%. Dano contínuo e Cura não critam."),
        ),
        (
            ("🛡️ Defender",
             "Contra monstros, Defender corta 60% do dano direto até o seu próximo turno. Quem "
             "segura um golpe abre um Contra-ataque: o próximo golpe, logo no turno seguinte, sai "
             "60% mais forte. Contra um golpe preparado, o Contra-ataque abre na hora. Contra "
             "jogadores é leitura: corta 60% de uma Arte e 45% de um Ataque Básico, e o "
             "Contra-ataque é de 40%. Se ninguém bater em você, o turno foi perdido. Não dá para "
             "Defender em dois turnos seguidos. Cinéreos cortam 7% a mais. Defender e Bloqueio "
             "somados nunca passam de 70%, à parte a redução natural da DEF. Defender também "
             "adianta em 1 turno a Recarga das suas Artes. Nos Flagelos e na Ruptura do Véu, "
             "Defender corta 60%, sem Contra-ataque e sem adiantar Recarga."),
            ("⏳ Duração e Recarga",
             "Efeitos duram em T, as suas próximas oportunidades de agir. Se você aplica o "
             "efeito no próprio turno, esse turno não conta. Artes têm Recarga: uma Arte de "
             "Recarga 2 usada no turno 1 fica indisponível no 2 e volta no 3. Atordoar "
             "consome o turno, mas Recargas e durações continuam andando. Um mesmo efeito "
             "não acumula além do limite próprio; a versão mais forte substitui a mais "
             "fraca."),
            ("🩸 Dano Contínuo",
             "Veneno causa 12% do ATQ por acúmulo a cada tick, dura 3T e acumula até 3 "
             "vezes. Sangramento causa 10%, dura 2T, acumula até 3 vezes, e cada ação "
             "agressiva do afetado causa mais 3% por acúmulo. Queimadura causa 15%, dura 2T,"
             " acumula até 2 vezes e reduz em 5% a Cura recebida por acúmulo. Dano contínuo "
             "usa só metade da DEF do alvo, não gera Vampirismo e é absorvido por Barreira."),
            ("🔰 Cura e Barreira",
             "Cura usa o seu ATQ vezes o coeficiente da Arte. Barreira é HP temporário: "
             "absorve dano antes do HP e também dano contínuo. Cura além do HP máximo se "
             "perde e não vira Barreira. Barreiras de fontes diferentes podem coexistir; a "
             "da mesma fonte substitui a anterior. Vampirismo cura com base só no dano "
             "direto que realmente tirou HP. Não existe ressurreição em combate."),
            ("⚠️ Ações Preparadas",
             "Algumas criaturas anunciam um golpe forte antes de executá-lo: o aviso aparece"
             " num turno e o golpe cai depois que você teve pelo menos uma oportunidade "
             "normal de agir. Use esse turno para Defender, curar ou se afastar do pior."),
            ("👑 Chefes e Equipamento",
             "Em Covil, Juramento, Expedição e Masmorra, o Chefe e os inimigos ficam mais "
             "fortes conforme o equipamento do grupo: passivas, Runas, Encantamentos, mais de "
             "3 frascos no Cinto e misturas. Vale a média do grupo, contada no começo da luta. "
             "Seu equipamento continua valendo a pena: você ganha mais do que o Chefe. Grupo "
             "sem nada disso enfrenta o Chefe normal."),
        ),
        (
            ("🧪 Consumíveis em Combate",
             "Usar um consumível NÃO gasta o seu turno: beba ou jogue o frasco e, no mesmo "
             "turno, ainda Ataque, Defenda ou use uma Arte. Vale contra criaturas e contra "
             "jogadores. Cada uso gasta 1 unidade, só cabe 1 por turno e não há uso em dois "
             "turnos seguidos. Na luta só vale o que está no seu Cinto. Nas lutas por rodada, "
             "o frasco vale antes ou depois de escolher a ação, enquanto a rodada não fecha."),
            ("👝 Cinto",
             "O Cinto fica no Inventário e começa com 3 espaços: 1 frasco em cada, do jeito "
             "que você quiser. Monte uma vez. Quando a luta termina, e também no Descansar, "
             "ele se enche de novo com o que há no Inventário; durante a luta, nunca. Se "
             "faltar um frasco, o espaço fica vazio e a tela avisa. Sem montagem sua, ele usa "
             "as Poções de Cura mais fortes que você tem. Frascos de Regiões mais altas são "
             "mais fortes e exigem mais nível."),
            ("🎗️ Frasco Reforçado e Odre de Vigor",
             "Cada Frasco Reforçado abre mais 1 espaço no Cinto, até 10. O 4º e o 5º também "
             "são vendidos nas lojas das duas primeiras Regiões (Níveis 5 e 11); "
             "os outros, só o Alquimista faz. "
             "O Odre de Vigor libera mais Poções de Vigor por dia, até 10. Use pelo Inventário, "
             "em ordem: a melhoria fica para sempre."),
            ("🧪 Misturas, Óleos e Frascos de Jogar",
             "Feitos pelo Alquimista. As misturas curam, protegem ou deixam você mais forte por "
             "alguns turnos; só uma mistura de ataque ou defesa age por vez. O óleo vale nos "
             "seus próximos 3 golpes que acertarem. Os de jogar pedem um alvo: causam dano, "
             "quebram a DEF ou baixam o ATQ. Em Chefes, baixar DEF e ATQ vale metade."),
            ("⚔️ Frascos entre Jogadores",
             "Contra outros jogadores valem até 3 frascos por luta, de qualquer tipo. A cura e "
             "a Barreira valem a metade. O frasco usado é gasto, inclusive na Arena."),
            ("💀 Derrota",
             "Ao ser derrotado, você volta ao Braseiro e precisa descansar para recuperar o "
             "HP. Equipamentos, Coroas e materiais ficam com você. O que cai é uma parte "
             "pequena do XP, explicada logo abaixo."),
            ("🔻 XP Perdido",
             "Do Nv. 5 em diante, perder uma luta contra criaturas derruba 10% do XP que "
             "você juntou no nível atual. Antes disso, a derrota não tira XP. Você nunca volta "
             "de nível, e a tela da Derrota mostra quanto caiu e onde. "
             "Luta contra outro jogador, Provação de Classe e Juramento não tiram XP."),
            ("🏃 Fugir",
             "Está quase caindo? Fuja: você sai da luta com o HP que restar e não perde XP. "
             "Também não ganha nada, e o que gastou fica gasto. Se o inimigo for mais ágil, "
             "ele ainda acerta um golpe fraco, que nunca derruba você. Em grupo, os outros "
             "continuam lutando. No Flagelo e nos Eventos, espere a recarga para voltar. Na "
             "Masmorra, fugir encerra a sua incursão."),
            ("🔁 Como Recuperar",
             "Vença uma luta no mesmo lugar e todo o XP perdido volta. Caiu num Desbravar das "
             "Terras do Ocaso? Vença um Desbravar nas Terras do Ocaso. Na Masmorra, vença uma "
             "luta na mesma Masmorra. No Flagelo e nos Eventos, só a primeira queda tira XP, e "
             "ele volta se o grupo vencer e você tiver ajudado. Cuidado: se cair de novo antes "
             "de recuperar, o XP perdido antes se vai de vez."),
            ("⬆️ Subir de Nível",
             "Ao subir de nível, você recupera todo o HP na hora. O Vigor não enche."),
            ("🔒 Configuração Travada",
             "Ao começar um combate, a sua Configuração de Combate (equipamentos, Runas, "
             "Encantamentos, Caminho, Talentos e Artes) fica travada até o fim da luta. "
             "Fechar o jogo ou abrir em outro aparelho retoma a mesma luta com a mesma "
             "configuração, sem sortear de novo o inimigo."),
        ),
    ),
    "explore": (
        (
            ("",
             "Desbravar é ir além da trilha conhecida. Cada tentativa sorteia o que o "
             "terreno guarda: muitas vezes uma luta, às vezes um achado."),
            ("🧭 Onde",
             "Você pode desbravar a partir do refúgio de cada Região. A tentativa"
             " acontece no Local escolhido e não depende de nenhuma missão. O resultado é "
             "sorteado uma única vez e gravado: reabrir a tela, repetir o toque ou trocar de"
             " aparelho não sorteia de novo, e enquanto uma tentativa está aberta você não "
             "começa outra."),
            ("🎲 O Que Pode Acontecer",
             "A maior parte das tentativas é luta. No resto, você acha Encontros, "
             "conhecimento sobre a Região, acontecimentos, pequenos recursos e grandes "
             "descobertas. O mesmo resultado não aparece duas vezes seguidas, e quem apareceu "
             "entre os três últimos perde força no sorteio."),
            ("🎭 Encontros",
             "Quem desbrava sozinho tem 15% de chance de achar um Encontro: viajante, tesouro, "
             "perigo, memória, mercador ou algo raro. Depois de 9 tentativas seguidas sem "
             "nenhum, o próximo é garantido. São 20 em cada Região."),
            ("👁️ Preste Atenção",
             "Cada Encontro tem três escolhas, e a narração sempre traz um detalhe que ajuda a "
             "decidir. Ele não vem marcado: leia com calma antes de tocar. O mesmo Encontro "
             "pode voltar com outro detalhe, e então a melhor escolha muda. Escolher bem rende XP, "
             "Coroas, materiais e, às vezes, equipamento. Escolher mal pode custar algumas "
             "Coroas, um pouco de HP ou começar uma luta. Você nunca perde item, e o Encontro "
             "nunca derruba você. Memórias e raros acontecem uma vez só, e quem você ajudou "
             "pode aparecer de novo."),
            ("⚡ Custo",
             "Cada tentativa custa 1 Vigor, cobrado ao começar. Sem Vigor você ainda pode "
             "desbravar, mas XP, Coroas e chance de materiais valem metade. Não "
             "existe limite por hora."),
            ("🔥 Braseiros",
             "Vento Morto, Galhos Mortos e Poente são Braseiros que o Desbravar pode "
             "revelar. Eles podem aparecer de novo quantas vezes o sorteio os trouxer, e "
             "você pode descansar neles sempre que quiser. Só a primeira descoberta de cada "
             "um rende XP."),
        ),
        (
            ("⚔️ Lutas",
             "Depois de uma vitória, você pode desbravar de novo ou voltar. Depois de uma "
             "derrota só resta Descansar, que leva você de volta ao Braseiro. Encontrar e "
             "vencer criaturas também alimenta o Bestiário. As Coroas de um resultado variam"
             " de 0,10 a 0,25 vezes C, conforme o resultado; C é 11,5 no Nv. 1, 55 no Nv. 30"
             " e 100 no Nv. 60."),
            ("🤝 Outros Aventureiros",
             "Em metade das lutas do Desbravar, a trilha pode se cruzar com a de outro "
             "aventureiro da mesma Região e a luta vira um encontro entre jogadores (PvPvE)."
             " Isso vale em todas as Regiões. Se houver alguém "
             "por perto, a busca dura até 10 segundos; "
             "se não houver, a luta começa na hora. Os dois lados escolhem ao mesmo "
             "tempo, com 30 segundos por rodada; quem some da luta perde. O vencedor ainda "
             "enfrenta a fera no fim do rastro. "
             "Os encontros têm esperas: 2 minutos entre confrontos, 5 minutos para repetir "
             "o mesmo par e 15 minutos antes de o mesmo par poder disputar o Domínio de "
             "novo. Quem conquista o Domínio ganha um bônus de 5% de C do nível de "
             "referência do encontro, em Coroas, mais 1 material, e só com Vigor cheio."),
            ("🚪 Passagem",
             "A cada tentativa há 5% de chance de achar a Passagem para a Região seguinte."),
        ),
    ),
    "dungeon": (
        (
            ("",
             "Câmaras antigas que guardam o que a superfície esqueceu. Cada Região tem duas."),
            ("🗝️ Entrada",
             "A Masmorra aparece na lista depois que você a descobre, e então fica sempre "
             "disponível, desde que cumpra o nível mínimo (por exemplo, Nv. 4 para a Cripta "
             "do Ocaso e Nv. 8 para as Galerias do Vigia). Você pode entrar sozinho ou em "
             "Grupo de até 4. Não há papel obrigatório."),
            ("⚡ Vigor",
             "Entrar custa 1 Vigor, cobrado na entrada e nunca devolvido, mesmo se você "
             "abandonar, for derrotado ou a run expirar. Sem Vigor você entra do mesmo "
             "jeito, mas o XP vale 15% (a primeira conclusão vem inteira) e as Coroas e a "
             "chance de materiais e drops valem metade."),
            ("🗝 Chave da Masmorra",
             "Cada entrada gasta 1 Chave, inclusive a primeira, e em Grupo cada um gasta a "
             "sua. A mesma Chave abre qualquer Masmorra. Ela cai em 3% das lutas vencidas "
             "no Desbravar e é vendida na tela da Masmorra, até 5 por dia. As 2 primeiras "
             "custam de 10 a 52 Coroas conforme o seu nível; depois o preço dobra a cada "
             "compra. O Covil da história não pede Chave."),
            ("⚔️ Encontros",
             "Uma run tem 5 encontros: introdutório, misto, Elite ou minichefe, mecânico ou "
             "Elite, e o Chefe final. Você avança um de cada vez com o botão Avançar; o "
             "combate nunca começa sozinho. O HP persiste entre os encontros, mas Recargas e"
             " efeitos comuns recomeçam a cada um. Contra alguns Chefes de Masmorra e da "
             "história, uma luta longa demais deixa os golpes deles mais fortes."),
            ("🔥 Braseiro de Masmorra",
             "Algumas runs têm um Braseiro depois do 3º encontro (70% de "
             "chance). Ele existe ou não desde o início, e você só descobre ao "
             "chegar. Prosseguir não cura; Descansar cura. Se você cai e há Braseiro, pode "
             "tentar de novo sem perder a run. Se não há, a run fracassa."),
        ),
        (
            ("🔒 Travas",
             "A sua Configuração de Combate fica travada durante a run inteira, inclusive "
             "entre encontros. O Cinto também: ele só se enche de novo "
             "entre uma luta e outra, com os frascos do seu Inventário."),
            ("⏳ Tempo",
             "Uma run inativa por 4 horas ou aberta por 24 horas expira. Sair da tela, "
             "navegar por outro menu ou trocar de aparelho não tira você da run: ao voltar, "
             "ela retoma no mesmo ponto."),
            ("👥 Grupo",
             "O líder convida pelo nome; só aparecem personagens que cumprem o nível. Cada "
             "membro, líder incluído, toca em Confirmar, e a run começa quando todos "
             "confirmam (mínimo de 2). Entrar ou sair de alguém zera as confirmações. A "
             "força dos inimigos fica travada no tamanho inicial do Grupo, e não há reposição de "
             "membro no meio da run. Se o líder abandonar, a liderança passa ao próximo "
             "membro ativo."),
            ("🏃 Abandonar",
             "Abandonar tira só você da run. Os demais seguem. O Vigor gasto não volta."),
            ("🎁 Recompensa",
             "A conclusão paga 0,80 vezes C em Coroas, além de materiais e saque, "
             "divididos por jogador. A primeira conclusão desbloqueia um Feito."),
        ),
    ),
    "character": (
        (
            ("",
             "Tudo o que define quem você é em Asterion."),
            ("📈 Nível e XP",
             "O nível máximo é 60. Subir do Nv. 1 para o Nv. 2 exige 300 XP, e cada nível "
             "seguinte pede mais. O XP que passa do Nv. 60 se perde, e não fica guardado "
             "para o Legado. O nível só muda ao fim do combate, nunca no meio dele."),
            ("🧬 Classe e Raça",
             "Há seis Classes (Sentinela, Errante, Vigia, Tecelão, Oráculo e Luminar) e "
             "cinco Raças (Remanescentes, Velados, Cinéreos, Hemários e Alvoranos). As duas "
             "são permanentes. A Raça dá um impacto pequeno, em torno de 3 a 5%, e nunca "
             "cria combinação obrigatória. O Caminho é a especialização da Classe e pode ser"
             " trocado."),
            ("🔁 Legado",
             "No Nv. 60, você pode ascender: o nível volta a 1 e o XP passa a render mais. "
             "Legado I rende 1,75 vez o XP, II rende 2,00, III 2,25, IV 2,50 e V 2,75. O "
             "Legado I custa 0 Coroas; os seguintes custam 125, 250, 500 e 1.000. "
             "Cada um exige o anterior concluído e o Nv. 60. Você só ascende num local "
             "seguro, fora de combate, Masmorra, fila ou Batalha de Guildas."),
        ),
        (
            ("🧳 O Que Fica Depois do Legado",
             "Você mantém Classe, Caminho, Provação, equipamentos, Inventário, Armazém, "
             "Coroas, Ofícios, Guilda, Mercado, mapa, Locais descobertos, Braseiros "
             "permanentes, Códice, Bestiário, Feitos, Títulos e cosméticos. Artes e Talentos"
             " voltam conforme o nível. Equipamento acima do nível novo é desequipado, não "
             "destruído. Você reaparece no Refúgio do Ocaso e pode viajar a qualquer Local "
             "já descoberto."),
            ("📜 Doutrinas",
             "Cada personagem tem até 5 Doutrinas, grátis e com nome livre. Uma Doutrina "
             "guarda o Caminho, os 8 equipamentos, as 3 Artes e a distribuição de Talentos. "
             "Runas e Encantamentos ficam no item, não na Doutrina. Se faltar um item ou "
             "requisito, a Doutrina fica Incompleta; ela nunca recria nada nem pula uma "
             "regra. Aplicar é tudo ou nada. Se a troca cobrar Coroas, o jogo pede "
             "confirmação antes."),
            ("🎭 Cosméticos",
             "Aparência, Título e Moldura mudam só o visual. Não dão atributo nem vantagem. "
             "Raridade e descrição só aparecem quando a fonte define uma."),
            ("📖 História",
             "Você pode escrever a história do seu personagem, com até 1.200 caracteres. "
             "Outros jogadores podem lê-la."),
        ),
    ),
    "attributes": (
        (
            ("",
             "Quatro números definem o seu corpo em combate."),
            ("❤️ HP, ATQ, DEF e AGI",
             "HP é a vida. ATQ multiplica o dano e a Cura. DEF reduz o dano que você recebe."
             " AGI define quem age primeiro e, contra monstros, também a força do golpe que você "
             "recebe: mais ágil que o normal do seu nível, até 12% menos dano; mais lento, até "
             "6% a mais. Todos fecham em número inteiro, arredondado para cima, "
             "depois de somar todas as fontes."),
            ("📈 Crescimento",
             "Cada Classe tem valores próprios, que crescem cerca de 4,8% por nível. No Nv."
             " 1 você tem um dezesseis avos do valor do Nv. 60. HP / ATQ / DEF / AGI no Nv. "
             "1 e no Nv. 60: Sentinela 437 / 69 / 56 / 46 e 6.980 / 1.090 / 890 / 730; "
             "Errante 384 / 79 / 49 / 55 e 6.140 / 1.260 / 770 / 870; Vigia 392 / 79 / 50 / 54 e "
             "6.270 / 1.250 / 790 / 850; Tecelão 376 / 82 / 47 / 50 e 6.010 / 1.300 / 750 / 790; "
             "Oráculo 400 / 75 / 50 / 52 e 6.390 / 1.190 / 800 / 820; Luminar 416 / 72 / 53 / 48 "
             "e 6.650 / 1.140 / 840 / 760."),
            ("🧮 Como Tudo Se Soma",
             "Ordem: Classe, ajuste do Caminho, Talentos, equipamento, secundários, "
             "Aprimoramento, Runas, Encantamentos, Raça e, por fim, efeitos temporários de "
             "combate. O ajuste do Caminho só incide sobre a parte da Classe, nunca sobre o "
             "equipamento. Se o HP máximo mudar fora de combate, o seu HP atual mantém a "
             "mesma proporção, sem cair abaixo de 1."),
            ("🌘 Raças",
             "Remanescentes: +1% em HP, ATQ, DEF e AGI. Velados: +2% de Esquiva e 25% de "
             "chance de estender um buff em 1T e de encurtar um debuff em 1T. Cinéreos: +3% "
             "de DEF, e Defender corta 7% a mais. Hemários: com HP em 40% ou menos, "
             "ganham 10% de Vampirismo, com cura máxima de 2,5% do HP por ação. Alvoranos: "
             "+5% de AGI e debuffs numéricos 12% mais fracos."),
            ("🎯 PRE e Outros Números",
             "PRE ignora parte da DEF do alvo: base 0%, teto 30%. Crítico, Esquiva e "
             "Bloqueio vêm de equipamento, Talentos e Artes e respeitam os tetos do combate."
             " A Raça e o equipamento nunca somam Peso: não existe carga nem limite de peso."),
        ),
    ),
    "equipment": (
        (
            ("",
             "O que você veste decide o quanto aguenta e o quanto machuca."),
            ("🎽 Os 8 Espaços",
             "Arma Principal, Arma Secundária, Cabeça, Torso, Mãos, Pés, Acessório e "
             "Artefato. Há um só Acessório. Arma de duas mãos ocupa a Principal e bloqueia a"
             " Secundária. Escudo só vai na Secundária e não convive com arma de duas mãos. "
             "Arma de uma mão pode ir na Principal ou na Secundária. Arma da Principal usada na "
             "Secundária conta metade do ATQ e parte dos secundários; a passiva vale inteira. "
             "Não existe peso, carga nem durabilidade."),
            ("📈 Nível, Grau e Raridade",
             "Para equipar, o seu nível precisa ser igual ou maior que o do item. Você pode "
             "guardar item de nível mais alto, só não equipa. O Grau vem do nível do item: I"
             " vai do Nv. 1 ao 10, II do 11 ao 20, III do 21 ao 30, IV do 31 ao 40, V do 41 "
             "ao 50 e VI do 51 ao 60. As raridades são Comum, Raro, Épico, Lendário e "
             "Mítico, e só 1 Mítico pode ficar equipado."),
            ("✨ Secundários",
             "A raridade define quantos atributos secundários o item tem: Comum 0, Raro 1, "
             "Épico 2, Lendário 3 e Mítico 4. Os secundários são sorteados uma vez, quando o"
             " item nasce, sem repetição. Nenhum sorteio leva em conta a sua Classe ou o que"
             " você precisa."),
            ("🌟 Passivas",
             "Armas e armaduras Lendárias e Míticas têm 1 passiva; Acessórios e Artefatos, a "
             "partir do Épico. A mesma passiva em duas peças não soma, e contra jogadores ela "
             "vale metade. O item de Missão Principal já tem o próprio efeito."),
            ("🧩 Sets Especiais",
             "Peças do Estandarte (Guilda), da Vigília (Arena) e do Véu (Ruptura) dão bônus "
             "com 2 e com 4 peças. Arma de duas mãos conta 1. Contra jogadores valem metade, "
             "e o de 4 peças do Véu não vale lá."),
            ("🌟 Elevar Raridade",
             "Na Forja, a peça sobe um degrau: Comum, Rara, Épica, Lendária e Mítica. Pede "
             "o Ofício que fabrica a peça (Nv. 5, 12, 22 ou 28), os materiais de fabricar "
             "e Núcleos de Masmorra. "
             "Sempre dá certo e a peça mantém o que já tinha."),
            ("🔨 Aprimoramento",
             "De +0 a +10, sempre com sucesso: não há falha, destruição nem queda. O bônus "
             "cresce até 1,25 vez no +10. O custo sobe a cada etapa e depende do Grau, da "
             "raridade e do espaço, e as etapas também pedem Fragmentos."),
        ),
        (
            ("🔮 Runas e Encantamentos",
             "Uma Runa é um componente que entra e sai do equipamento e guarda a própria "
             "identidade. Um Encantamento é uma modificação do item: cada item aceita 1, e "
             "um novo substitui e destrói o anterior, com aviso. O Grau do componente não "
             "pode passar o Grau do equipamento. O Artífice é o Ofício dos Encantamentos. Na "
             "Forja Pública, instalar ou remover uma Runa e aplicar um Encantamento custam "
             "Coroas, conforme o nível da peça; o Serviço de um Artífice é a alternativa. "
             "Aprimorar e Reroll na Forja custam 3 vezes o que custam por Serviço."),
            ("🔗 Vínculo",
             "Vinculado ao Adquirir prende o item a você assim que o recebe. Vinculado ao "
             "Equipar prende no primeiro uso. Item vinculado não pode ser vendido nem "
             "trocado. Runa vinculada dentro de um equipamento também o prende."),
            ("🎒 Bolsas",
             "O Inventário guarda 60 itens, o Armazém 100 e as Entregas Pendentes 20. "
             "Materiais empilham até 999 e Consumíveis até 99. Item no Armazém não equipa, "
             "não usa e não vende: traga-o para o Inventário antes. Entrega Pendente guarda "
             "o que não coube na bolsa e não pode ser usada até você liberar espaço."),
            ("⭐ Favorito e Trava",
             "Favorito ⭐ marca o item. Travado 🔒 impede venda, desmontagem, consumo e troca,"
             " até você destravar. Itens Míticos pedem confirmação dupla."),
            ("🧰 Desmontagem",
             "Destrói um equipamento e devolve materiais, nunca Coroas. Não tem falha. "
             "Favorito e travado não são desmontados, e material tirado de item vinculado "
             "continua restrito."),
            ("🎲 Reroll",
             "Você pode rerrolar um secundário escolhido do item, e só aquele. O custo é "
             "0,50, 0,75, 1,00, 1,50 e 2,00 vezes C do nível do item, do 1º ao 5º reroll em "
             "diante, e o contador não zera ao trocar de dono ou de espaço."),
        ),
    ),
    "arts": (
        (
            ("",
             "Artes são os seus golpes treinados. Cada Classe tem as suas."),
            ("📚 Como Se Aprende",
             "Você ganha Artes sozinho, ao subir de nível. Não há moeda de pontos. As Artes "
             "de Classe chegam nos níveis 1, 4, 7, 9, 18 e 34. As do Caminho chegam nos "
             "níveis 12, 22, 38 e 52. No Nv. 60 você conhece 10: 6 da Classe e 4 do Caminho."),
            ("🎛️ Equipar",
             "Você leva 3 Artes Ativas ao combate. Ataque Básico, Defender, passivas e "
             "Talentos não ocupam esses espaços. Mudar as Artes equipadas é parte da "
             "Configuração de Combate e fica travado durante lutas, Masmorras e filas."),
            ("⏳ Recarga",
             "Quase toda Arte tem Recarga de 2 a 5 turnos, contada em oportunidades suas. "
             "Uma Arte forte não é uma Ultimate: só pede mais espera. Atordoar não para a "
             "Recarga."),
            ("🧩 Recurso de Classe",
             "Cada Classe tem uma mecânica própria que as Artes alimentam: Sentinela usa "
             "Retaliação, Errante usa Brecha, Vigia usa Mira, Tecelão usa Trama, "
             "Oráculo usa Presságio e Luminar usa Fulgor e Julgamento. Elas aparecem na sua "
             "tela de combate."),
            ("🐺 Invocador",
             "As manifestações do Invocador (Lobo, Coruja e Urso) são efeitos do Oráculo. "
             "Não têm HP, turno nem iniciativa própria."),
            ("📋 Exemplos do Nv. 1",
             "Sentinela: Golpe de Guarda, 110%, Recarga 2. Errante: Corte Veloz, 115%, "
             "Recarga 2. Vigia: Disparo Preciso, 115%, Recarga 2. Tecelão: Fio Cortante, "
             "120%, Recarga 2. Oráculo: Sinal Funesto, 105% e menos 8% de ATQ no alvo por "
             "2T, Recarga 2. Luminar: Fulgor, 110%, Recarga 2."),
        ),
    ),
    "talents": (
        (
            ("",
             "Pequenos ajustes permanentes que moldam a sua build."),
            ("🔢 Pontos",
             "Você ganha 1 ponto de Talento a cada 5 níveis: 12 pontos no total, no Nv. 60."),
            ("🗂️ A Árvore",
             "Cada Classe tem 18 Talentos em três linhas, Pressão, Resistência e Técnica, e "
             "6 degraus (Nv. 5, 15, 25, 35, 45 e 55). Não há pré-requisitos. No Nv. 60 você "
             "escolhe 12 dos 18."),
            ("⚖️ Força",
             "Os Talentos somam, em média, entre 9% e 11% de poder, e nunca passam de cerca "
             "de 12%. Eles não reduzem Recarga, não dão turno extra, não dão bônus de XP, "
             "drop ou Vigor, e não têm efeito só de PvP."),
            ("🔁 Refazer",
             "Você refaz todos os Talentos num local seguro, pagando 2 vezes C do seu nível "
             "atual (200 Coroas no Nv. 60). Não há espera entre uma refeita e outra. Uma "
             "Doutrina guarda a distribuição que você quer, mas não dá refeita grátis."),
            ("🌀 Legado",
             "Após um Legado, só ficam ativos os pontos que o seu nível atual comporta. Os "
             "demais voltam conforme você sobe de novo."),
            ("📖 Exemplos",
             "Sentinela, Nv. 5: Aço Desperto (+3% ATQ), Carne de Pedra (+4% HP) ou Ritmo de "
             "Guarda (+4% AGI, e +10% após Retaliação). Errante, Nv. 5: Fio Afiado, Passo Prudente "
             "ou Instinto Rápido. Vigia, Nv. 5: Mão Firme, Sobrevivente das Trilhas ou Passo"
             " do Caçador."),
        ),
    ),
    "path": (
        (
            ("",
             "A Classe diz o que você é. O Caminho diz como você luta."),
            ("🏔️ Provação",
             "No Nv. 10, cada Classe tem uma Provação. Concluí-la libera os dois Caminhos da"
             " Classe, e você escolhe um. A Provação nunca se repete, nem após o Legado."),
            ("🛡️ Os Caminhos",
             "Sentinela: Bastião ou Devastador. Errante: Carrasco ou Sabotador. Vigia: "
             "Atirador ou Rastreador. Tecelão: Conjurador ou Rúnico. Oráculo: Agoureiro ou "
             "Invocador. Luminar: Guardião ou Inquisidor."),
            ("📈 O Que Muda",
             "Cada Caminho altera um pouco os atributos da Classe (por exemplo, Bastião: HP "
             "+5%, ATQ −5%, DEF +7%, AGI −2%), dá uma passiva e 4 Artes novas, que chegam "
             "nos níveis 12, 22, 38 e 52. O ajuste só incide sobre a parte da Classe, não "
             "sobre o equipamento."),
            ("🔁 Trocar",
             "Você troca de Caminho num local seguro por 1,5 vez C do nível atual (150 "
             "Coroas no Nv. 60). Não é preciso refazer a Provação. A troca respeita a "
             "Configuração de Combate travada."),
        ),
    ),
    "proficiencies": (
        (
            ("",
             "Saber usar o que você segura e veste."),
            ("⚔️ Armas",
             "Uma Proficiência de Arma autoriza equipar uma família de armas permitida à sua"
             " Classe. Ela não dá dano nem bônus. As famílias são Espadas, Lâminas, "
             "Contundentes, Machados, Hastes, Arcos, Bestas e Focos Arcanos, mais o Escudo. "
             "Cada Classe tem uma lista própria de armas: a família não a amplia (o Errante "
             "aprende Espadas e equipa Espada, mas não Espada de Guerra)."),
            ("🎁 Inicial",
             "Você nasce com uma, de graça. Sentinela: Espadas. Errante: Lâminas. Vigia: "
             "Arcos. Tecelão, Oráculo e Luminar: Focos Arcanos."),
            ("🏫 Treinador",
             "As outras se aprendem com o Treinador do refúgio de cada Região e ficam para "
             "sempre, também depois do Legado. A 2ª exige Nv. 10 e custa 100 Coroas, a 3ª "
             "Nv. 20 e 250, a 4ª Nv. 30 e 500, a 5ª Nv. 40 e 750 e a 6ª em diante Nv."
             " 50 e 1.000. Não há desconto, troca nem custo em XP."),
        ),
        (
            ("🦺 Armaduras",
             "Cabeça, Torso, Mãos e Pés têm uma classe de armadura: Veste, Leve, Média ou "
             "Pesada. Cada peça equipada soma Esquiva e Bloqueio: Veste +1,00 de Esquiva; "
             "Leve +0,75 de Esquiva e +0,75 de Bloqueio; Média +0,50 e +1,50; Pesada +3,00 "
             "de Bloqueio. Não há bônus nem penalidade por misturar classes."),
            ("🎓 Aprender",
             "Cada Classe começa com a Proficiência de Armadura do seu kit: Sentinela "
             "Pesada, Errante e Vigia Leve, Luminar Média, Tecelão e Oráculo Veste. As "
             "outras vêm do Treinador, sem nível mínimo: Leve 100 Coroas, Média 400 e "
             "Pesada 1.000. Veste custa 50 Coroas para Sentinela, Errante e Luminar. "
             "Qualquer Classe pode usar qualquer classe de armadura, se tiver a "
             "Proficiência."),
            ("🚫 Quando Recusa",
             "Se faltar Proficiência, nível ou espaço, o item não é equipado e a tela diz o "
             "motivo. Arma sem identidade registrada também é recusada."),
        ),
    ),
    "professions": (
        (
            ("",
             "Quem faz o que o mundo usa. Cinco Ofícios, dois ativos por vez."),
            ("⚒️ Os Cinco",
             "Ferreiro faz armas e peças de Cabeça, Torso, Mãos e Pés de metal. Curteiro faz"
             " Cabeça, Torso, Mãos e Pés de couro. Joalheiro faz Acessórios e Artefatos. "
             "Artífice faz Runas e Encantamentos. Alquimista faz as Poções e os Preparados "
             "(ver a página Tutorial)."),
            ("📊 Principal e Secundário",
             "Você mantém 1 Ofício Principal, até o Nv. 30, e 1 Secundário, até o Nv. 15. A "
             "escolha inicial é de graça. Inverter os dois custa 0,50 vez C do seu nível. "
             "Substituir um Ofício custa 1,00 vez C. Não há espera."),
            ("⚠️ Rebaixar e Abandonar",
             "Ao mover o Principal para Secundário, o que passar do Nv. 15 se perde. "
             "Abandonar um Ofício zera o nível dele; as Receitas já descobertas continuam "
             "suas, mas só servem quando o Ofício voltar a estar ativo."),
            ("📈 Experiência",
             "Cada fabricação dá PXP, a experiência de Ofício: 8 mais 2 vezes o nível "
             "exigido pela Receita. Receita um Grau abaixo do seu rende metade, dois abaixo "
             "rende 20% e três ou mais não rendem. Subir ao Nv. 15 pede 861 PXP no total, "
             "e ao Nv. 30, 5.445."),
            ("🏅 Do Nv. 16 ao 30",
             "Todo Ofício ganha: no 16, fabrica um componente que outro Ofício usa; no 18, "
             "10% de chance de não gastar os materiais básicos; no 20, taxa em Coroas 10% "
             "menor; no 22, itens Lendários; no 25, o equipamento mostra Feito por e o seu "
             "nome; no 28, itens Míticos. No 30, o Artífice faz a Runa Dupla; o Alquimista, a "
             "Grande Mistura; e o Ferreiro, o Curteiro e o Joalheiro escolhem 1 de 3 passivas "
             "nas peças que fabricam."),
            ("🔩 Componentes",
             "Receita de Ofício 18 ou mais pede 1 componente. O Ferreiro faz Liga Temperada "
             "para o Joalheiro; o Joalheiro, Vidro Lapidado para o Alquimista; o Alquimista, "
             "Banho Alquímico para o Artífice; o Artífice, Selo Rúnico para o Curteiro; o "
             "Curteiro, Tira Curtida para o Ferreiro."),
        ),
        (
            ("🧪 Fabricar",
             "Fabricar é imediato, sem espera. Primeiro vem a prévia, que mostra os "
             "materiais gastos; depois você confirma, e a partir "
             "daí a fabricação aconteceu. Em local seguro, os materiais saem do Inventário e"
             " do Armazém. O equipamento sai sempre +0, sem chance de falha, e o nível dele "
             "acompanha o seu, dentro da faixa do Grau da Receita. O que você fabrica sai "
             "livre para venda, mesmo com material vinculado."),
            ("📜 Receitas",
             "Receitas vêm de progresso, exploração, Chefes, Masmorras, eventos e Crônicas. "
             "A Receita Lendária de uma peça da Região cai em Masmorras (8%) e Chefes de "
             "Região (2%), e pode ser vendida. "
             "Conhecer uma Receita não exige o Ofício, mas usá-la exige Ofício ativo e "
             "nível. O Grau pede nível de Ofício: I no 1, II no 3, III no 6, IV no 9, V no "
             "12 e VI no 15."),
            ("💰 Custo",
             "Além dos materiais, a fabricação cobra uma taxa em Coroas, que cresce com o "
             "seu nível, o espaço do item e a raridade; nas Receitas de Grau I, a taxa de "
             "Comum e Raro é menor. Comum, Raro, Épico, Lendário "
             "e Mítico exigem, respectivamente, nível de Ofício 1, 5, 12, 22 e 28."),
            ("🛠️ Serviços",
             "Um Serviço é o seu trabalho vendido na sua Loja (ver a página Mercado): uma "
             "Receita, um Componente, um trabalho na peça do cliente ou, no Alquimista, "
             "transmutar materiais."),
            ("🧪 Elixires",
             "Tomados fora da luta, duram 1 hora e contam em toda luta; contra jogadores, "
             "valem metade. Tomar o mesmo soma tempo, não força, e um Grau maior substitui o "
             "menor. Vêm do Alquimista, da loja do Refúgio, das lojas de Guilda e Arena e do "
             "Mercador."),
            ("♻️ Desmontagem",
             "Destruir um equipamento devolve materiais, nunca Coroas. Ver a página "
             "Equipamentos."),
        ),
    ),
    "market": (
        (
            ("",
             "O Mercado é feito pelos jogadores. Você vende itens na sua Loja, oferece o seu"
             " Ofício como Serviço e troca itens direto com outro aventureiro."),
            ("📦 Anúncios",
             "Cada Loja tem até 6 anúncios ao mesmo tempo, cada um válido por 7 dias. Ao "
             "anunciar, você escolhe quantas unidades vender e o preço de cada uma; essa "
             "quantidade sai da sua bolsa e fica guardada na Loja. O comprador pode levar só"
             " uma parte. Você pode mudar o preço quando quiser, e quem estava prestes a "
             "comprar pelo preço antigo precisa abrir o item de novo. Para mudar a "
             "quantidade, remova o anúncio e crie outro: o que não foi vendido volta para a "
             "bolsa, ou para Entregas Pendentes se a bolsa estiver cheia. Itens equipados, "
             "vinculados ou travados não podem ser anunciados."),
            ("🛠️ Serviços",
             "Cada Loja oferece até 3 Serviços, cada um válido por 7 dias. Numa Receita ou "
             "Componente, o cliente traz os materiais e paga o seu preço mais a taxa da "
             "Receita. O Artífice também instala Runa, remove Runa e encanta a peça do "
             "cliente, até o Grau que o nível dele alcança: o cliente paga só o seu preço, "
             "mais a taxa da Receita quando o Encantamento é criado na hora. Ferreiro, "
             "Curtidor e Joalheiro aprimoram, fazem Reroll e elevam peças do próprio Ofício: "
             "o cliente paga o custo da operação mais o seu preço. O Alquimista transmuta 3 "
             "materiais em 1 de outro tipo do mesmo Grau (ferro, couro e erva). Fabricar dá "
             "experiência de Ofício; instalar, remover e aplicar o que o cliente já tem, não. "
             "Se o seu nível de Ofício cair abaixo do exigido, o Serviço fica suspenso. Você "
             "não pode contratar o próprio Serviço."),
            ("📜 Encomendas",
             "Você publica o que precisa e o pagamento fica guardado. Numa Fabricação, os "
             "materiais e a taxa da Receita também ficam, e um artesão com nível fabrica na "
             "hora. Num pedido de Item, quem tiver o item sem vínculo entrega. Até 3 abertas "
             "por vez; depois de 7 dias ou ao cancelar, o que estava guardado volta para você."),
            ("🔑 Loja e Código",
             "Toda Loja tem um Código único, que você passa a quem quiser. Quem tem o Código"
             " encontra a Loja pela busca Lojas. Para divulgá-la, use o botão Divulgar "
             "da Loja Pessoal. Não existe lista geral de Lojas: o Código e a divulgação levam "
             "o comprador até você."),
            ("💸 Taxa de Venda",
             "Cada venda cobra 5% do valor, pago pelo vendedor e descontado do que ele "
             "recebe. Numa venda de 200 Coroas, o vendedor recebe 190. O comprador paga só o"
             " preço anunciado. Não há taxa para anunciar nem para remover. As Coroas chegam"
             " à carteira do vendedor na hora, mesmo que ele esteja offline."),
            ("🤝 Negociação",
             "A troca direta acontece entre dois aventureiros, só com itens: Coroas não "
             "entram. O convite fica aberto por 5 minutos. Cada lado põe os seus itens na "
             "mesa e a troca só acontece quando os dois confirmarem a mesma proposta; "
             "qualquer mudança obriga a confirmar de novo. Se faltar espaço na bolsa de um "
             "dos dois, a troca espera até que ele libere espaço."),
        ),
    ),
    "guild": (
        (
            ("",
             "Ninguém atravessa as Terras do Ocaso sozinho por muito tempo. Uma Guilda junta"
             " aventureiros sob um nome e um brasão."),
            ("📛 Nome e Brasão",
             "O nome da Guilda tem de 3 a 16 letras e é único no servidor. A TAG tem "
             "exatamente 3 letras de A a Z. Na fundação você ainda escolhe um Símbolo, entre"
             " 20 emojis. Você só pode estar em uma Guilda por servidor."),
            ("💰 Fundação",
             "Fundar custa 500 Coroas, cobradas só na confirmação, depois de escolher "
             "nome, acrônimo e Símbolo. Você vira o Líder, e a Guilda nasce com capacidade "
             "para 5 membros."),
            ("👑 Cargos",
             "Líder, Oficial e Membro. O Líder tem controle total. O Oficial cuida do dia a "
             "dia (convites, inscrições, recrutamento), mas não dissolve a Guilda nem passa "
             "a liderança. Todos os cargos são conferidos de novo no momento da ação."),
            ("🚪 Entrar",
             "Há dois caminhos: Convite do Líder ou do Oficial, e Inscrição, quando o "
             "recrutamento está Aberto. Fechar o recrutamento barra novas Inscrições, mas "
             "ainda deixa convidar. Você pode ter até 3 Inscrições pendentes, enviar no "
             "máximo 6 em 60 minutos e 1 para a mesma Guilda a cada 10 minutos. Recusadas "
             "ficam visíveis por 7 dias. Trocar de Guilda tem espera de 12 horas."),
        ),
        (
            ("🏛️ Tesouraria e Obras",
             "A Tesouraria é da Guilda, não tem saque livre, e as contribuições não são "
             "devolvidas. As Obras são 7: Alojamentos, Forja, Altar do Véu, Tesouraria, "
             "Arquivo do Véu, Posto dos Caçadores e Salão de Guerra. Duas podem ser erguidas"
             " ao mesmo tempo. Cada Obra tem 5 níveis, que custam 200, 350, 600, "
             "1.000 e 1.600 Coroas, e levam 6, 12, 24, 48 e 72 horas. Alojamentos sobe a"
             " capacidade para 7, 9, 10, 11 e 12 membros."),
            ("⚔️ Batalha de Guildas",
             "Acontece às quartas e domingos, às 21:00 de Brasília. Há duas frentes, 2 "
             "contra 2 e 3 contra 3, cada uma vale 1 ponto. Todos da frente escolhem a ação "
             "ao mesmo tempo, em até 30 segundos por turno. Em caso de empate geral, um "
             "Campeão decide em 1 contra 1. A Guilda precisa ter 5 combatentes. Não há "
             "requisito de nível. A inscrição abre às 20:30 e fecha às 21:00, quando as "
             "guildas são pareadas e a batalha começa. Com número ímpar, três guildas formam um "
             "Trio: todas lutam contra todas, uma batalha por vez, e cada uma vale metade dos "
             "pontos. Vitória "
             "vale 3 pontos, empate 1. Para a recompensa final, são necessárias 10 batalhas "
             "reais."),
            ("🧭 Juramento e Expedição",
             "O Juramento corre de sexta às 18:00 até domingo às 18:00: cada personagem "
             "enfrenta até 3 Provações, e as faixas coletivas liberam recompensas para a "
             "Guilda e para quem participou. A Expedição vai de segunda às 18:00 até quinta "
             "às 18:00, com 3 estágios de 24 horas e 3 a 6 membros, e termina na quinta às "
             "20:00, com uma luta em que o grupo inteiro age no mesmo turno de 30 segundos. As "
             "duas rendem Coroas, materiais e Tesouraria, e vencer a luta da Expedição rende "
             "XP."),
            ("🔚 Dissolver e Suceder",
             "Só o Líder dissolve, e só quando é o único membro. A dissolução é imediata e "
             "definitiva, e encerra Tesouraria e Obras. Batalha, Juramento ou Expedição em "
             "andamento a impedem. Se o Líder ficar 7 dias sem aparecer, a liderança passa "
             "ao Oficial mais antigo no cargo."),
            ("✏️ Mudar Nome ou TAG",
             "Custa 500 Coroas da Tesouraria, ou 250 com a Honra no nível 6, e tem espera "
             "de 30 dias. Uma operação pode mudar o nome, a TAG ou os dois."),
        ),
    ),
    "arena": (
        (
            ("🔥 Poder Real",
             "Nenhum modo PvP equaliza atributos. Nível, equipamento e Talentos valem "
             "como são. Frascos do Cinto são permitidos: até 3 por luta, e valem a "
             "metade. Cada partida custa 1 Vigor. A sua "
             "Configuração de Combate trava ao entrar na fila e só solta no fim; ver o "
             "adversário nunca abre brecha para trocar. Não há nível mínimo para entrar "
             "na Arena."),
            ("🏆 Arena da Vigília",
             "É a Arena ranqueada, 1 contra 1. Abre em duas janelas por dia, das 11:00 às "
             "12:00 e das 19:00 às 20:00 (Brasília). Quando a janela fecha, ninguém "
             "entra, as partidas formadas continuam e a fila é liberada sem punição. A "
             "luta começa assim que o adversário é encontrado."),
        ),
        (
            ("⭐ Renome e Elo",
             "Cada vitória soma Renome e cada derrota tira. Os Elos, do menor ao maior, "
             "são Brasa, Chama, Forjado, Ascendente, Arauto (cada um com divisões III, II "
             "e I) e Regente, no topo, a partir de 3.000. Cada divisão vale 200 de "
             "Renome: Brasa III vai de 0 a 199, Chama III começa em 600, Forjado III em "
             "1.200, Ascendente III em 1.800 e Arauto III em 2.400. Sua posição e suas "
             "estatísticas aparecem na tela da Vigília."),
            ("🎯 Primeiras Partidas",
             "As 5 primeiras partidas decidem o seu ponto de partida: 0 vitórias dão 0 de "
             "Renome, 1 dá 600, 2 dão 800, 3 dão 1.000, 4 dão 1.200 e 5 dão 1.400. "
             "Depois, o ganho ou a perda depende da diferença entre você e o adversário."),
        ),
        (
            ("🧮 Pareamento",
             "O jogo procura alguém de MMR (um valor oculto) e nível próximos, e vai "
             "ampliando a busca aos poucos, até 15 níveis de diferença. Sair da fila é "
             "livre, sem espera nem punição."),
            ("⏱️ Turnos e Fim",
             "Os turnos são simultâneos: todos têm 30 segundos para escolher, e a rodada "
             "acontece de uma vez, do mais ágil ao menos ágil. Quem cai antes da própria "
             "vez não age. Sem escolha, a vez é perdida; dois atrasos seguidos, ou três "
             "no total, valem derrota por ausência. Você pode se render a partir da 5ª "
             "rodada. Se os dois lados caem juntos, é empate. Em luta por times, quem se "
             "rende ou se ausenta sai sozinho e os companheiros continuam."),
        ),
        (
            ("🥵 Exaustão",
             "Lutas longas esfriam a Cura e a Barreira: 100% até a rodada 19, caindo a "
             "cada rodada até 35% da 25ª em diante. Na 25ª rodada, Defender fica em 30% "
             "(Cinéreos, 37%). Da 26ª em diante, o dano de todos sobe 10% por rodada."),
            ("📉 Decaimento",
             "De Arauto III para cima, 7 dias sem jogar tiram 50 de Renome toda "
             "segunda-feira às 06:00, sem cair abaixo de 2.399."),
        ),
        (
            ("⚔️ Salas PvP",
             "Nas Salas, amigos e rivais se enfrentam por times. O formato pode ser 1x1, "
             "2x2, 3x3 ou 4x4, e o 1x1 substitui o antigo Duelo. Quem cria a sala recebe "
             "um código de 6 caracteres, os outros entram por ele e cada um escolhe um "
             "lado. Quando os dois times estão cheios, o líder da sala inicia o combate. "
             "Uma sala sem uso expira em 10 minutos. Não há nível mínimo."),
            ("🎁 Recompensa",
             "A Arena não dá Coroas em quantidade nem item negociável. O foco é Renome, "
             "histórico, marcos e prestígio. O Legado não apaga o seu Renome."),
        ),
    ),
    "events": (
        (
            ("",
             "Há dias em que Asterion não espera por ninguém."),
            ("🔥 Despertar dos Flagelos",
             "Cada Região tem Flagelos que dormem sob ela. Cada ação válida dos aventureiros"
             " na Região enche a barra do Flagelo: Desbravar vale 1 ponto, Contrato Regional"
             " 2 e Masmorra 6. Quando a barra chega a 500, o Flagelo desperta e só cai se "
             "muitos o enfrentarem. Ele não some com o tempo: fica até ser derrotado. Os "
             "valores vêm do código e podem mudar no próximo patch."),
            ("⚔️ Enfrentar",
             "Enfrentar custa 1 Vigor por entrada, não por golpe. Cabem até 200 "
             "aventureiros, e quem cai pode voltar depois de 1 minuto. Você tem 30 segundos"
             " para agir em cada turno; 3 turnos sem agir tiram você da luta. Para ganhar "
             "recompensa, basta 1 resultado seu na luta: causar dano, curar, proteger ou "
             "aplicar um efeito."),
            ("🎁 Recompensa",
             "Cada participante ganha 0,50 vez C em Coroas, XP, 3 materiais básicos da "
             "Região e 1 Fragmento do Flagelo. O ranking premia os 3 melhores em Ofensivo, "
             "Defensivo e Suporte: o 1º recebe 3 Fragmentos e 3 materiais, o 2º 2 e 2, o 3º "
             "1 e 1. A cada morte, cada participante tem 8% de chance de uma peça do Flagelo "
             "ou 15% de chance de uma Receita (pode vir repetida). As peças fabricadas "
             "saem livres para venda; a peça que cai é vinculada ao Adquirir."),
            ("💠 Raridade",
             "O equipamento que cai sai Raro (20%), Épico (60%), Lendário (19%) ou Mítico (1%). "
             "A Receita do Flagelo fabrica Épico, Lendário (Ofício Nv. 22) e Mítico (Ofício "
             "Nv. 28). Peça de peito não tem versão Mítica."),
        ),
        (
            ("🕳️ Ruptura do Véu",
             "Em horas marcadas, o Véu se rasga e criaturas atravessam a fenda. A Ruptura "
             "acontece às terças, quintas e sábados, às 12:00 e às 20:00 (Brasília), em 3 "
             "fases. A fenda fica aberta por 1 hora, e dá para entrar a qualquer momento "
             "enquanto ela durar. Quem cai pode voltar depois de 1 minuto. Quem está "
             "abaixo do Nv. 30 luta amparado pelo Véu: causa mais dano e recebe menos, até "
             "alcançar os outros. Os valores vêm do código e podem mudar no próximo patch."),
            ("🏅 Participar",
             "Para ganhar a recompensa, lute em pelo menos 1 das 3 Fases e junte 8 pontos. "
             "Cada turno em que você causa dano, cura ou protege alguém vale 1 ponto. Derrubar "
             "um inimigo vale 4 pontos a mais. Depois de chegar a 8, a recompensa é a mesma "
             "para todos: 0,40 vez C em Coroas, 2 materiais básicos, 1 Fragmento e XP. Custa "
             "1 Vigor."),
            ("🌫️ Sintonização do Véu",
             "Em eventos antigos de Regiões inferiores, o Véu reduz o seu poder para perto "
             "do nível do evento, sem apagar as suas Artes, Talentos e equipamentos. Não "
             "vale para Desbravar, Masmorras, Arena nem Batalha de Guildas."),
            ("📅 Calendário",
             "Reúne os horários da Ruptura, da Arena da Vigília e da Batalha de Guildas, em "
             "horário de Brasília. O Despertar dos Flagelos não tem horário fixo."),
            ("🔒 Configuração",
             "Ao entrar numa luta de evento, a sua Configuração de Combate fica travada na "
             "participação inteira. Sair para destravar encerra também o seu direito de "
             "voltar naquela ocorrência."),
        ),
    ),
    "group": (
        (
            ("",
             "Aliados para atravessar o que sozinho seria longo demais."),
            ("🤝 Formar",
             "Um Grupo tem até 4 personagens e continua depois de cada atividade. O convite "
             "vale 10 minutos e precisa de aceite ou recusa. Os membros podem estar em "
             "Locais diferentes ou offline: nenhum deles sai do Grupo por isso."),
            ("🚪 Entrar Numa Atividade",
             "Qualquer membro pode propor uma atividade. A lista dos que vão lutar é só dos "
             "que estão online, elegíveis e confirmam. A Confirmação de Entrada dura 60 "
             "segundos e cada um responde por si. Se alguém recusa, expira ou não é "
             "elegível, nada começa e ninguém perde Vigor. Depois que a luta começa, a lista"
             " fica fixa."),
            ("⚖️ Elegibilidade",
             "Grupo nunca ignora requisitos individuais. Quem não cumpre o nível ou o "
             "desbloqueio não aparece como opção de convite e não entra na fila."),
            ("🎁 Recompensas",
             "O loot é individual. O líder não controla recompensa nem escolhas narrativas "
             "de ninguém. A contribuição não é só dano: conta Cura efetiva, Barreira "
             "absorvida, mitigação, efeitos úteis e presença. Quem fica parado, sem agir, "
             "não ganha crédito."),
            ("👑 Liderança",
             "O líder administra o Grupo, mas não gasta o Vigor nem a tentativa de ninguém "
             "sem o consentimento de cada um. Se o líder sai, a liderança passa ao membro "
             "ativo mais antigo."),
            ("🚫 Sair e Expulsar",
             "Expulsar ou sair do Grupo não funciona como fuga: durante uma luta "
             "compartilhada, a própria atividade decide o que acontece (abandono, derrota ou"
             " reconexão)."),
            ("⚔️ Em Combate",
             "Em Grupo, derrotado sai dos turnos e os demais continuam. Se todos caem, a "
             "luta termina. Chefes aceitam Grupo de 1 a 4, e o HP e o ATQ do Chefe sobem "
             "conforme o tamanho: com 2, 3 e 4 aliados, o HP vira 1,55, 2,10 e 2,65 vezes e "
             "o ATQ, 1,04, 1,08 e 1,12 vezes. DEF e AGI não mudam."),
        ),
    ),
    # PENDENTE: preço do Patrono (autor revisa no lançamento). O texto não cita valor;
    # a tela de apoio mostra o preço configurado.
    "benefits": (
        (
            ("",
             "Pequenos gestos do mundo para quem volta e para quem traz alguém."),
            ("📅 Dádiva Diária",
             "Um presente por dia de login, em ciclos de 7: dia 1, 10 Coroas; dia 2, 2 "
             "materiais básicos; dia 3, 1 Fragmento; dia 4, 15 Coroas; dia 5, 4 materiais "
             "básicos; dia 6, 2 Fragmentos; dia 7, 25 Coroas e 2 Fragmentos. O ciclo todo "
             "rende 50 Coroas, 6 materiais básicos e 5 Fragmentos, todos vinculados."),
            ("📣 Chamado de Asterion",
             "Você pode convidar alguém para Asterion com o seu código de Chamado. O vínculo"
             " vale até 72 horas depois que o novato cria o personagem e antes de ele chegar"
             " ao Nv. 10. Quem convida precisa ter pelo menos Nv. 10. Ao usar o "
             "código, o novato ganha 2 Poções de Cura. "
             "Quando o novato chega a cada marco, os dois ganham: no Nv. 10, 10 Coroas e 2 "
             "Ferros de Fuligem; no Nv. 20, 15 Coroas e 2 Pós de Têmpera I; no Nv. 30, 20 "
             "Coroas e 2 Pós de Têmpera I; no Nv. 60, 30 Coroas e 3 Pós de Têmpera I. Quem "
             "convida recebe isso pelos primeiros 10 recrutas válidos por servidor, até 750 "
             "Coroas."),
            ("🏅 Prestígio",
             "Quantos recrutas chegam longe também dá cosméticos: 1 recruta no Nv. 10, o "
             "Título Guia da Estrada; 3 no Nv. 30, o Título Voz que Reúne; 5 no Nv. 60, a "
             "Moldura Laço das Cinzas; 10 no Nv. 60, a Moldura Círculo dos Caminhantes; e 20"
             " no Nv. 60, a Aparência Arauto de Asterion."),
        ),
        (
            ("🔤 Códigos de Asterion",
             "Códigos promocionais têm de 6 a 24 caracteres (A a Z, 0 a 9 e hífen) e, em "
             "geral, 1 resgate por conta. Expiram em 30 dias, se nada for dito. O limite é 5"
             " tentativas por minuto e 20 por hora. Um Código nunca dá Vigor, XP, "
             "equipamento, Runa, Núcleo, Catalisador, Renome, Talento nem Legado."),
            ("🕯️ Patrono de Asterion",
             "Apoiar o jogo dá 30 dias de Patrono por compra, somados aos anteriores. "
             "Enquanto ativo, você ganha o Título Patrono das Cinzas e a Moldura Vigília do "
             "Patrono, ambos temporários. Apoio acumulado rende prestígio permanente: 30 "
             "dias, Título Aliado do Refúgio; 90, Título Guardião da Chama; 180, Moldura Luz"
             " do Refúgio; 270, Moldura Chama Perene; 360, Aparência Manto do Patrono. O "
             "Patrono não dá vantagem de combate, economia, fila, Vigor, saque nem "
             "progressão. O preço aparece na tela de apoio, conforme o configurado."),
        ),
    ),
    "codex": (
        (
            ("",
             "O que Asterion sabe, e o que você já descobriu."),
            ("🐾 Bestiário",
             "Cada criatura passa por quatro estágios: Observado, Conhecido, Estudado e "
             "Dominado. Você avança encontrando, enfrentando e vencendo a criatura, "
             "aprendendo os golpes dela e conhecendo o lugar onde vive. O progresso exato é "
             "oculto: o jogo mostra o estágio, não a conta. Ao ganhar um estágio ou um "
             "marco, a tela de recompensa mostra Códice Atualizado."),
            ("📚 Códice de Asterion",
             "Registra o que você descobre do mundo, a partir de achados e eventos. Alguns "
             "trechos pedem mais de uma evidência: 2 para uma corroboração simples, 3 para "
             "uma leitura profunda e 4 para um segredo maior. Quando são 3 ou 4, as "
             "evidências precisam vir de pelo menos 2 tipos de fonte diferentes. Certos "
             "achados se revelam de uma vez."),
            ("🏆 Feitos e Títulos",
             "Feitos registram marcos da jornada, em categorias como Exploração, Combate, "
             "Guilda, Arena e Eventos, entre outras. Cada Feito diz como foi desbloqueado. "
             "Alguns concedem um Título, que você escolhe exibir. Feito conquistado fica em "
             "Concluir Feitos, e a recompensa só chega quando você o conclui."),
            ("🎭 Cosméticos",
             "Aparência, Título e Moldura são só visuais. Raridade e descrição só aparecem "
             "quando a fonte define uma."),
            ("🔒 O Que É Seu",
             "Bestiário, Códice e Feitos são pessoais e continuam depois do Legado. Em "
             "Grupo, uma descoberta compartilhada pode registrar conhecimento para quem "
             "estava presente."),
        ),
    ),
    "account": (
        (
            ("",
             "Aqui você cuida da identidade do personagem: o nome pelo qual Asterion o "
             "conhece e, se for o caso, o fim da sua jornada."),
            ("✏️ Renomear",
             "Trocar de nome custa 250 Coroas e tem espera de 30 dias até a próxima troca."
             " O nome tem de 3 a 16 letras de A a Z, sem acentos, números nem espaços, e não"
             " pode estar em uso. O nome antigo é liberado na hora e outro jogador pode usá-"
             "lo. O seu histórico continua com você, mas os outros passam a ler o nome novo."),
            ("🗑️ Apagar Personagem",
             "Apagar encerra a jornada. Por 7 dias a exclusão fica pendente e você pode "
             "cancelar e ter o mesmo personagem de volta. Passado esse prazo, tudo se perde:"
             " itens, Coroas, Guilda e progresso. Mercado, Serviços, trocas e filas em "
             "aberto são resolvidos no processo. O nome do personagem apagado é liberado na "
             "hora. Compras pagas ligadas à conta continuam valendo."),
            ("📱 Vários Aparelhos",
             "Sua conta é um só personagem, mesmo que você abra o jogo em vários aparelhos. "
             "Mensagens antigas falham com segurança e nunca refazem uma ação."),
            ("🔔 Notificações",
             "Em Configurações, você escolhe quais avisos Asterion manda no privado: "
             "Eventos, Competitivo, Guilda, Mercado e Crônica. Avisos de algo que você mesmo"
             " começou sempre chegam."),
        ),
    ),
}
