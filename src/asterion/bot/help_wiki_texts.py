"""Textos aprovados da Ajuda (wiki, seção T): 20 assuntos, páginas e blocos.

Fonte: docs/auditoria_visual/WIKI_TEXTOS_SECAO_T.md. Cada página é uma tupla de
blocos (subtítulo, texto); o primeiro bloco da página 1 não tem subtítulo.
"""

HELP_TOPICS = (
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

HELP_PAGES: dict[str, tuple[tuple[tuple[str, str], ...], ...]] = {
    "start": (
        (
            ("",
             "O começo da jornada, do nome do personagem até a primeira fogueira, e as "
             "ferramentas que você usa para continuar vivo."),
            ("👤 Criação",
             "Você escolhe, nesta ordem, Nome, Gênero, Raça e Classe, e confirma tudo antes "
             "de partir. O nome tem de 3 a 16 letras de A a Z, sem acentos, números nem "
             "espaços, e é único no servidor. Classe e Raça não mudam depois; o Caminho, sim"
             " (ver a página Caminho). Cada conta do Telegram tem um personagem por "
             "servidor, e abrir o jogo em vários aparelhos continua sendo o mesmo "
             "personagem."),
            ("🐺 Cinzas na Estrada",
             "O Prólogo é um único combate, feito para ensinar o básico. O inimigo é "
             "sorteado entre o Cão Cinéreo e o Corvo de Fuligem; você não escolhe. Atacar, "
             "Defender e a primeira Arte da sua Classe ficam disponíveis desde o primeiro "
             "turno. Vencer rende 320 XP e 3 Coroas, e a bolsa dos destroços traz mais 18 "
             "Coroas e 1 Resíduo do Ocaso, uma vez por personagem. Perder também encerra o "
             "Prólogo, só sem os 320 XP. Nada disso gasta Vigor."),
            ("🎒 Equipamentos Iniciais",
             "Todo personagem nasce com a arma da Classe equipada, uma armadura completa de "
             "4 peças (Cabeça, Torso, Mãos e Pés), todas Comuns, +0 e Grau I, e 3 Poções de "
             "Cura. Sentinela leva Espada e armadura Pesada; Errante, Adaga e Leve; Vigia, "
             "Arco e Leve; Tecelão, Cajado e Veste; Oráculo, Orbe e Veste; Luminar, Cetro e "
             "Média. Tudo é vinculado a você e não pode ser vendido. Não há Arma Secundária;"
             " Acessório e Artefato começam vazios. Isso acontece uma única vez, na criação,"
             " e o Legado não repete."),
            ("🔥 Braseiro",
             "Braseiros são fogueiras seguras. Descansar num Braseiro restaura o HP por "
             "completo e remove os estados comuns de combate, mas não devolve Vigor. O "
             "primeiro é o Braseiro da Estrada, no fim do Prólogo. Quando você é derrotado, "
             "é nele, ou no Braseiro mais próximo, que o caminho recomeça."),
            ("⚡ Vigor",
             "Vigor é o fôlego que o jogo cobra para você entrar em uma luta. Ele é gasto "
             "uma vez, na entrada, e não a cada turno nem a cada golpe. Entrar em um combate"
             " do Desbravar, numa Masmorra, num Flagelo, numa partida de PvP ou na Ruptura "
             "custa 1 Vigor. O máximo depende da Classe e do nível: entre 31 e 34 no Nv. 1, "
             "e entre 123 e 135 no Nv. 60. Você recupera 1 Vigor a cada 10 minutos, e subir "
             "de nível recalcula o máximo. Se o Vigor estiver em 0, a luta não é bloqueada, "
             "mas rende metade do XP, metade das Coroas e metade da chance de materiais e "
             "drops. Deslocar-se entre Locais não custa Vigor, e o Braseiro não o restaura."),
        ),
        (
            ("🧪 Poções e Preparados",
             "O Alquimista faz sete tipos de consumíveis. Todos os de combate compartilham a"
             " mesma espera de 2 turnos e gastam a sua ação do turno. Só valem em combate "
             "contra criaturas (nunca em PvP), e só se estiverem no seu Inventário na hora."),
            ("❤️‍🩹 Poção de Cura",
             "Recupera 22% do HP máximo de quem a usa. É a única que você já tem na criação."),
            ("🌀 Preparado de Purificação",
             "Remove 1 efeito negativo de você."),
            ("🧫 Antídoto",
             "Remove todos os acúmulos de 1 efeito de dano contínuo (como Veneno ou "
             "Sangramento) de você."),
            ("⚡ Poção de Vigor",
             "Devolve 25% do Vigor máximo, arredondado para cima, mas só quando o seu Vigor "
             "está abaixo de 50% do máximo. Usa-se fora de combate, 1 vez por dia (o dia "
             "reinicia às 06:00 de Brasília), e nunca passa do máximo. Não é vendida por "
             "dinheiro real."),
            ("🛡️ Preparado de Proteção",
             "Dá uma Barreira de 12% do seu HP máximo por 2 turnos. Não soma consigo mesmo: "
             "usar de novo troca o valor pelo novo e reinicia a duração. Exige Alquimista "
             "Nv. 5 e Grau II ou mais."),
            ("💨 Dissipador",
             "Remove 1 efeito positivo de 1 inimigo (se o efeito acumula, tira o acúmulo "
             "mais antigo). Não funciona contra fases, mecânicas fixas e efeitos protegidos "
             "de Chefe. Exige Alquimista Nv. 10 e Grau III ou mais."),
            ("🔰 Preparado de Resguardo",
             "Por 2 turnos, bloqueia por inteiro a primeira aplicação de um efeito negativo "
             "que teria sucesso em você (o dano da ação continua). Guarda só 1 carga. Não "
             "bloqueia atordoamento. Exige Alquimista Nv. 12 e Grau IV ou mais."),
            ("📍 Versões das Regiões",
             "Cada Região tem as suas versões, por exemplo Poção de Cura do Vale e Poção de "
             "Cura de Nareth. O efeito de cada tipo é o mesmo; muda o Grau e os materiais da"
             " Receita. O limite de usos por luta está na página Combate."),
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
             "100%). A DEF do alvo reduz esse valor por DEF / (DEF + 100 + 5 × nível de quem"
             " ataca). Exemplo: ATQ 200, golpe de 100%, DEF 100 e atacante Nv. 10. A redução"
             " é 100 / (100 + 150) = 40%, e o golpe causa 120 de dano. O valor final é "
             "arredondado para baixo, e todo golpe que acerta causa pelo menos 1."),
            ("💥 Crítico, Esquiva e Bloqueio",
             "A chance de crítico base é 5% e o crítico causa 150% do dano. Esquiva e "
             "Bloqueio começam em 0%. Um Bloqueio válido reduz o dano em 35%. Depois de 2 "
             "Esquivas seguidas contra o mesmo alvo, o próximo ataque direto não pode ser "
             "esquivado. No PvP os tetos são 40% de crítico, 200% de dano crítico, 25% de "
             "Esquiva e 30% de Bloqueio. Dano contínuo e Cura não critam."),
        ),
        (
            ("🛡️ Defender",
             "Defender reduz em 45% o dano direto que você recebe até o seu próximo turno. "
             "Não dá para Defender em dois turnos seguidos. Cinéreos defendem melhor (52%). "
             "Todas as reduções ativas somadas nunca passam de 65%, à parte a redução "
             "natural da DEF. Defender não impede o efeito de uma Ação Preparada: se a "
             "proteção estiver ativa quando o golpe preparado cair, ela vale."),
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
        ),
        (
            ("🧪 Consumíveis em Combate",
             "Os consumíveis (ver a página Tutorial) gastam 1 ação e 1 unidade, e cada luta "
             "tem um limite de usos por jogador: Comum 1, Incomum 1, Elite 2 e Chefe 3 por "
             "encontro; 2 em Evento Mundial; 3 por Provação do Juramento; e nenhum em PvP. "
             "Na Masmorra o limite é por run (ver a página Masmorras). O botão Consumíveis "
             "fica indisponível quando você não tem nenhum utilizável ou já esgotou o "
             "limite."),
            ("💀 Derrota",
             "Ao ser derrotado, você volta ao Braseiro e precisa descansar para recuperar o "
             "HP. Em combate contra criaturas, perder não apaga o que você já tem. Na "
             "Masmorra, a derrota segue as regras da run."),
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
             "Você pode desbravar no Refúgio do Ocaso e nos hubs de cada Região. A tentativa"
             " acontece no Local escolhido e não depende de nenhuma missão. O resultado é "
             "sorteado uma única vez e gravado: reabrir a tela, repetir o toque ou trocar de"
             " aparelho não sorteia de novo, e enquanto uma tentativa está aberta você não "
             "começa outra."),
            ("🎲 O Que Pode Acontecer",
             "Cerca de 70% das tentativas são combate. O restante se divide entre achados: "
             "conhecimento sobre a região (cerca de 9%), cenas narrativas (6%), cenas de "
             "atmosfera (8%), pequenos recursos como ferro, couro, erva e resíduo (4%) e "
             "grandes descobertas (cerca de 3%). O mesmo resultado não aparece duas vezes "
             "seguidas, e quem apareceu entre os três últimos perde força no sorteio."),
            ("⚡ Custo",
             "Cada tentativa custa 1 Vigor, cobrado ao começar. Sem Vigor você ainda pode "
             "desbravar, mas XP, Coroas e chance de materiais valem metade. Há só um "
             "intervalo curto de 3 segundos entre tentativas, para evitar toques repetidos, "
             "e não existe limite por hora."),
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
             " de 0,10 a 0,25 vezes C, conforme o resultado; C é 120 no Nv. 1, 550 no Nv. 30"
             " e 1.000 no Nv. 60."),
            ("🤝 Outros Aventureiros",
             "Em metade das lutas do Desbravar, a trilha pode se cruzar com a de outro "
             "aventureiro da mesma Região e a luta vira um encontro entre jogadores (PvPvE)."
             " Os encontros têm esperas: 2 minutos entre confrontos, 5 minutos para repetir "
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
             "Grupo de até 4. Não há papel obrigatório. Hoje existe uma única dificuldade, a"
             " Estável."),
            ("⚡ Vigor",
             "Entrar custa 1 Vigor, cobrado na entrada e nunca devolvido, mesmo se você "
             "abandonar, for derrotado ou a run expirar. Sem Vigor você entra do mesmo "
             "jeito, mas XP, Coroas e a chance de materiais e drops valem metade."),
            ("⚔️ Encontros",
             "Uma run tem 5 encontros: introdutório, misto, Elite ou minichefe, mecânico ou "
             "Elite, e o Chefe final. Você avança um de cada vez com o botão Avançar; o "
             "combate nunca começa sozinho. O HP persiste entre os encontros, mas Recargas e"
             " efeitos comuns recomeçam a cada um."),
            ("🔥 Braseiro de Masmorra",
             "Algumas runs têm um Braseiro depois do 3º encontro (70% de chance na "
             "dificuldade Estável). Ele existe ou não desde o início, e você só descobre ao "
             "chegar. Prosseguir não cura; Descansar cura. Se você cai e há Braseiro, pode "
             "tentar de novo sem perder a run. Se não há, a run fracassa."),
        ),
        (
            ("🔒 Travas",
             "A sua Configuração de Combate fica travada durante a run inteira, inclusive "
             "entre encontros. Consumíveis têm um limite de usos por jogador e por run, que "
             "não zera após derrota, Retry nem Braseiro: 6 usos na dificuldade Estável. Ter "
             "mais unidades no Inventário não dá mais usos."),
            ("⏳ Tempo",
             "Uma run inativa por 4 horas ou aberta por 24 horas expira. Sair da tela, "
             "navegar por outro menu ou trocar de aparelho não tira você da run: ao voltar, "
             "ela retoma no mesmo ponto."),
            ("👥 Grupo",
             "O líder convida pelo nome; só aparecem personagens que cumprem o nível. Cada "
             "membro, líder incluído, toca em Confirmar, e a run começa quando todos "
             "confirmam (mínimo de 2). Entrar ou sair de alguém zera as confirmações. A "
             "dificuldade fica travada no tamanho inicial do Grupo, e não há reposição de "
             "membro no meio da run. Se o líder abandonar, a liderança passa ao próximo "
             "membro ativo."),
            ("🏃 Abandonar",
             "Abandonar tira só você da run. Os demais seguem. O Vigor gasto não volta."),
            ("🎁 Recompensa",
             "A dificuldade Estável paga 0,80 vezes C em Coroas, além de materiais e saque, "
             "divididos por jogador. A primeira conclusão desbloqueia um Feito."),
        ),
    ),
    "character": (
        (
            ("",
             "Tudo o que define quem você é em Asterion."),
            ("📈 Nível e XP",
             "O nível máximo é 60. Subir do Nv. 1 para o Nv. 2 exige 4.800 XP, e cada nível "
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
             "Legado I custa 0 Coroas; os seguintes custam 10.000, 20.000, 40.000 e 80.000. "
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
             " AGI define quem age primeiro. Todos fecham em número inteiro, arredondado "
             "para cima a partir de 0,5, depois de somar todas as fontes."),
            ("📈 Crescimento",
             "Cada Classe tem valores próprios, que crescem cerca de 2,38% por nível. No Nv."
             " 1 você tem 25% do valor do Nv. 60. HP / ATQ / DEF / AGI no Nv. 1 e no Nv. 60:"
             " Sentinela 702 / 92 / 81 / 69 e 2.808 / 368 / 324 / 276; Errante 618 / 106 / "
             "71 / 83 e 2.470 / 424 / 282 / 330; Vigia 631 / 105 / 72 / 80 e 2.522 / 420 / "
             "288 / 321; Tecelão 605 / 109 / 68 / 75 e 2.418 / 436 / 273 / 300; Oráculo 644 "
             "/ 100 / 73 / 77 e 2.574 / 400 / 291 / 309; Luminar 670 / 96 / 77 / 72 e 2.678 "
             "/ 384 / 309 / 288."),
            ("🧮 Como Tudo Se Soma",
             "Ordem: Classe, ajuste do Caminho, Talentos, equipamento, secundários, "
             "Aprimoramento, Runas, Encantamentos, Raça e, por fim, efeitos temporários de "
             "combate. O ajuste do Caminho só incide sobre a parte da Classe, nunca sobre o "
             "equipamento. Se o HP máximo mudar fora de combate, o seu HP atual mantém a "
             "mesma proporção, sem cair abaixo de 1."),
            ("🌘 Raças",
             "Remanescentes: +1,5% em HP, ATQ, DEF e AGI. Velados: 25% de chance de estender"
             " um buff em 1T e de encurtar um debuff em 1T. Cinéreos: Defender sobe de 45% "
             "para 52%. Hemários: com HP em 40% ou menos, ganham 12% de Vampirismo, com cura"
             " máxima de 3% do HP por ação. Alvoranos: +5% de AGI e debuffs numéricos 12% "
             "mais fracos."),
            ("🎯 PER e Outros Números",
             "PER ignora parte da DEF do alvo: base 0%, teto 30%. Crítico, Esquiva e "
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
             "pode passar o Grau do equipamento. O Artífice é o Ofício dos Encantamentos."),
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
             "Retaliação, Errante usa Oportunismo, Vigia usa Mira, Tecelão usa Trama, "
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
             "atual (2.000 Coroas no Nv. 60). Não há espera entre uma refeita e outra. Uma "
             "Doutrina guarda a distribuição que você quer, mas não dá refeita grátis."),
            ("🌀 Legado",
             "Após um Legado, só ficam ativos os pontos que o seu nível atual comporta. Os "
             "demais voltam conforme você sobe de novo."),
            ("📖 Exemplos",
             "Sentinela, Nv. 5: Aço Desperto (+1% ATQ), Carne de Pedra (+1% HP) ou Ritmo de "
             "Guarda (+5% AGI após Retaliação). Errante, Nv. 5: Fio Afiado, Passo Prudente "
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
             "Você troca de Caminho num local seguro por 1,5 vez C do nível atual (1.500 "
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
             "As outras se aprendem com o Treinador do Refúgio do Ocaso, e ficam para "
             "sempre, também depois do Legado. A 2ª exige Nv. 10 e custa 1.000 Coroas, a 3ª "
             "Nv. 20 e 2.500, a 4ª Nv. 30 e 5.000, a 5ª Nv. 40 e 10.000 e a 6ª em diante Nv."
             " 50 e 20.000. Não há desconto, troca nem custo em XP."),
        ),
        (
            ("🦺 Armaduras",
             "Cabeça, Torso, Mãos e Pés têm uma classe de armadura: Veste, Leve, Média ou "
             "Pesada. Cada peça equipada soma Esquiva e Bloqueio: Veste +1,00 de Esquiva; "
             "Leve +0,75 de Esquiva e +0,25 de Bloqueio; Média +0,50 e +0,50; Pesada +1,00 "
             "de Bloqueio. Não há bônus nem penalidade por misturar classes."),
            ("🎓 Aprender",
             "Cada Classe começa com a Proficiência de Armadura do seu kit: Sentinela "
             "Pesada, Errante e Vigia Leve, Luminar Média, Tecelão e Oráculo Veste. As "
             "outras vêm do Treinador, sem nível mínimo: Leve 1.000 Coroas, Média 4.000 e "
             "Pesada 10.000. Veste custa 500 Coroas para Sentinela, Errante e Luminar. "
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
             "Cada fabricação dá PXP, a experiência de Ofício: 80 mais 20 vezes o nível "
             "exigido pela Receita. Receita um Grau abaixo do seu rende metade, dois abaixo "
             "rende 20% e três ou mais não rendem. Subir ao Nv. 15 pede 8.540 PXP no total, "
             "e ao Nv. 30, 54.300."),
        ),
        (
            ("🧪 Fabricar",
             "Fabricar é imediato, sem espera. Primeiro vem a prévia, que mostra os "
             "materiais gastos e o vínculo do resultado; depois você confirma, e a partir "
             "daí a fabricação aconteceu. Em local seguro, os materiais saem do Inventário e"
             " do Armazém. O equipamento sai sempre +0, sem chance de falha, e o nível dele "
             "acompanha o seu, dentro da faixa do Grau da Receita."),
            ("📜 Receitas",
             "Receitas vêm de progresso, exploração, Chefes, Masmorras, eventos e Crônicas. "
             "Conhecer uma Receita não exige o Ofício, mas usá-la exige Ofício ativo e "
             "nível. O Grau pede nível de Ofício: I no 1, II no 3, III no 6, IV no 9, V no "
             "12 e VI no 15."),
            ("💰 Custo",
             "Além dos materiais, a fabricação cobra uma taxa em Coroas, que cresce com o "
             "seu nível, o espaço do item e a raridade. Comum, Raro, Épico e Lendário "
             "exigem, respectivamente, nível de Ofício 1, 5, 10 e 16."),
            ("🛠️ Serviços",
             "Um Serviço é a sua Receita vendida como trabalho, na sua Loja (ver a página "
             "Mercado). O cliente traz os materiais e paga o preço; você ganha as Coroas e a"
             " experiência."),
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
             "Cada Loja oferece até 3 Serviços, cada um válido por 7 dias. Um Serviço é uma "
             "Receita que você conhece, vendida como trabalho: o cliente traz os materiais e"
             " paga o seu preço mais a taxa da Receita, e você ganha as Coroas e a "
             "experiência de Ofício. Se o seu nível de Ofício cair abaixo do exigido, o "
             "Serviço fica suspenso até você voltar a atender. Você não pode contratar o "
             "próprio Serviço."),
            ("🔑 Loja e Código",
             "Toda Loja tem um Código único, que você passa a quem quiser. Quem tem o Código"
             " encontra a Loja pela busca Lojas. Você pode dar um nome à Loja (até 36 "
             "caracteres) e uma descrição (até 240, sem links), e divulgá-la em Anúncios. "
             "Não existe lista geral de Lojas: o Código e a divulgação levam o comprador até"
             " você."),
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
             "Fundar custa 5.000 Coroas, cobradas só na confirmação, depois de escolher "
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
             " ao mesmo tempo. Cada Obra tem 5 níveis, que custam 20.000, 35.000, 60.000, "
             "100.000 e 160.000 Coroas, e levam 6, 12, 24, 48 e 72 horas. Alojamentos sobe a"
             " capacidade para 7, 9, 10, 11 e 12 membros."),
            ("⚔️ Batalha de Guildas",
             "Acontece às quartas e domingos, às 21:00 de Brasília. Há duas frentes, 2 "
             "contra 2 e 3 contra 3, cada uma vale 1 ponto. Em caso de empate geral, um "
             "Campeão decide em 1 contra 1. A Guilda precisa ter 5 combatentes. Não há "
             "requisito de nível. A inscrição abre 24 horas antes e fecha às 20:30. Vitória "
             "vale 3 pontos, empate 1. Para a recompensa final, são necessárias 10 batalhas "
             "reais."),
            ("🧭 Juramento e Expedição",
             "O Juramento corre de sexta às 18:00 até domingo às 18:00: cada personagem "
             "enfrenta até 3 Provações, e as faixas coletivas liberam recompensas para a "
             "Guilda e para quem participou. A Expedição vai de segunda às 18:00 até quinta "
             "às 18:00, com 3 estágios de 24 horas e 3 a 6 membros. As duas rendem Coroas, "
             "materiais e Tesouraria."),
            ("🔚 Dissolver e Suceder",
             "Só o Líder dissolve, e só quando é o único membro. A dissolução é imediata e "
             "definitiva, e encerra Tesouraria e Obras. Batalha, Juramento ou Expedição em "
             "andamento a impedem. Se o Líder ficar 7 dias sem aparecer, a liderança passa "
             "ao Oficial mais antigo no cargo."),
            ("✏️ Mudar Nome ou TAG",
             "Custa 15.000 Coroas da Tesouraria e tem espera de 30 dias. Uma operação pode "
             "mudar o nome, a TAG ou os dois."),
        ),
    ),
    "arena": (
        (
            ("",
             "Na Arena não há criatura para culpar: do outro lado está alguém que treinou "
             "tanto quanto você. A Vigília mede o seu nome em lutas que contam para a "
             "Classificação; as Salas reúnem amigos e rivais sem nada em jogo além do "
             "orgulho."),
            ("🔥 Poder Real",
             "Nenhum modo PvP equaliza atributos. Nível, equipamento e Talentos valem como "
             "são. Não há Consumíveis em PvP. Cada partida custa 1 Vigor. A sua Configuração"
             " de Combate trava ao entrar na fila e só solta no fim; ver o adversário nunca "
             "abre brecha para trocar. Não há nível mínimo para entrar na Arena."),
            ("🏆 Arena da Vigília",
             "É a Arena ranqueada, 1 contra 1. Abre em duas janelas por dia, das 12:00 às "
             "13:00 e das 19:00 às 20:00 (Brasília). Quando a janela fecha, ninguém entra, "
             "as partidas formadas continuam e a fila é liberada sem punição. O adversário "
             "só aparece quando os dois aceitam."),
            ("⭐ Renome e Elo",
             "Cada vitória soma Renome e cada derrota tira. Os Elos, do menor ao maior, são "
             "Brasa, Chama, Forjado, Ascendente, Arauto (cada um com divisões III, II e I) e"
             " Regente, no topo, a partir de 3.000. Cada divisão vale 200 de Renome: Brasa "
             "III vai de 0 a 199, Chama III começa em 600, Forjado III em 1.200, Ascendente "
             "III em 1.800 e Arauto III em 2.400. Sua posição e suas estatísticas aparecem "
             "na tela da Vigília."),
        ),
        (
            ("🎯 Primeiras Partidas",
             "As 5 primeiras partidas decidem o seu ponto de partida: 0 vitórias dão 0 de "
             "Renome, 1 dá 600, 2 dão 800, 3 dão 1.000, 4 dão 1.200 e 5 dão 1.400. Depois, o"
             " ganho ou a perda depende da diferença entre você e o adversário."),
            ("🧮 Pareamento",
             "O jogo procura alguém de MMR (um valor oculto) e nível próximos, e vai "
             "ampliando a busca aos poucos, até 15 níveis de diferença. Sair da fila ou não "
             "aparecer repetidas vezes gera espera: a 1ª vez não custa nada, a 2ª 5 minutos,"
             " a 3ª 15 minutos e a 4ª em diante 30 minutos."),
            ("⏱️ Turnos e Fim",
             "O turno dura 90 segundos. Dois atrasos seguidos, ou três no total, valem "
             "derrota por ausência. Você pode se render a partir da 5ª rodada. Morte "
             "simultânea é empate."),
            ("🥵 Exaustão",
             "Lutas longas esfriam a Cura e a Barreira: 100% até a rodada 19, caindo a cada "
             "rodada até 35% da 25ª em diante. Na 25ª rodada, Defender fica em 30% "
             "(Cinéreos, 37%). Da 26ª em diante, o dano de todos sobe 10% por rodada."),
            ("📉 Decaimento",
             "De Arauto III para cima, 7 dias sem jogar tiram 50 de Renome toda segunda-"
             "feira às 06:00, sem cair abaixo de 2.399."),
            ("⚔️ Salas PvP",
             "Nas Salas, amigos e rivais se enfrentam por times. O formato pode ser 1x1, "
             "2x2, 3x3 ou 4x4, e o 1x1 substitui o antigo Duelo. Quem cria a sala recebe um "
             "código de 6 caracteres, os outros entram por ele e cada um escolhe um lado. "
             "Quando os dois times estão cheios, o líder da sala inicia o combate. Uma sala "
             "sem uso expira em 10 minutos. Não há nível mínimo."),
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
            ("📈 Flagelo Abandonado",
             "Enquanto ninguém luta contra ele, a cada 15 minutos completos o Flagelo ganha "
             "8% de HP máximo e 3% de ATQ, até 80% de HP e 30% de ATQ. DEF e AGI não mudam, "
             "e ele não se cura. Esse reforço só some quando o Flagelo morre."),
            ("⚔️ Enfrentar",
             "Enfrentar custa 1 Vigor por entrada, não por golpe. Cabem até 200 "
             "aventureiros, e quem cai pode voltar depois de 2 minutos. Você tem 10 segundos"
             " para agir em cada turno; 3 turnos sem agir tiram você da luta. Para ganhar "
             "recompensa, você precisa somar 3 pontos de participação."),
            ("🎁 Recompensa",
             "Cada participante ganha 0,50 vez C em Coroas, XP, 3 materiais básicos da "
             "Região e 1 Fragmento do Flagelo. O ranking premia os 3 melhores em Ofensivo, "
             "Defensivo e Suporte: o 1º recebe 3 Fragmentos e 3 materiais, o 2º 2 e 2, o 3º "
             "1 e 1. Cada morte pode revelar uma Receita do Flagelo (25% de chance, no "
             "máximo uma por morte), e os equipamentos dessas Receitas são vinculados ao "
             "Adquirir."),
        ),
        (
            ("🕳️ Ruptura do Véu",
             "Em horas marcadas, o Véu se rasga e criaturas atravessam a fenda. A Ruptura "
             "acontece às terças, quintas e sábados, às 12:00 e às 20:00 (Brasília), em 3 "
             "fases de 30 a 45 minutos no total. Dá para entrar nos primeiros 15 minutos ou "
             "até a fase final. Quem cai pode voltar depois de 2 minutos. Os valores vêm do "
             "código e podem mudar no próximo patch."),
            ("🏅 Participar",
             "Dar um golpe e sair não basta. Você precisa estar em 2 das 3 fases e fazer 8 "
             "ações significativas. A recompensa por participação é 0,40 vez C em Coroas, 2 "
             "materiais básicos e 1 Fragmento, além de XP. Custa 1 Vigor."),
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
             "Um presente por dia de login, em ciclos de 7: dia 1, 100 Coroas; dia 2, 2 "
             "materiais básicos; dia 3, 1 Fragmento; dia 4, 150 Coroas; dia 5, 4 materiais "
             "básicos; dia 6, 2 Fragmentos; dia 7, 250 Coroas e 2 Fragmentos. O ciclo todo "
             "rende 500 Coroas, 6 materiais básicos e 5 Fragmentos, todos vinculados."),
            ("📣 Chamado de Asterion",
             "Você pode convidar alguém para Asterion com o seu código de Chamado. O vínculo"
             " vale até 72 horas depois que o novato cria o personagem e antes de ele chegar"
             " ao Nv. 10. Quem convida precisa ter pelo menos Nv. 10. Vincular não dá nada. "
             "Quando o novato chega aos Nv. 10, 30 e 60, os dois ganham 100, 200 e 300 "
             "Coroas. Quem convida recebe isso pelos primeiros 10 recrutas válidos por "
             "servidor, até 6.000 Coroas."),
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
             "marco, a tela de recompensa mostra Bestiário Atualizado."),
            ("📚 Códice de Asterion",
             "Registra o que você descobre do mundo, a partir de achados e eventos. Alguns "
             "trechos pedem mais de uma evidência: 2 para uma corroboração simples, 3 para "
             "uma leitura profunda e 4 para um segredo maior. Quando são 3 ou 4, as "
             "evidências precisam vir de pelo menos 2 tipos de fonte diferentes. Certos "
             "achados se revelam de uma vez."),
            ("🏆 Feitos e Títulos",
             "Feitos registram marcos da jornada, em categorias como Exploração, Combate, "
             "Guilda, Arena e Eventos, entre outras. Cada Feito diz como foi desbloqueado. "
             "Alguns concedem um Título, que você escolhe exibir."),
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
             "Trocar de nome custa 2.500 Coroas e tem espera de 30 dias até a próxima troca."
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
