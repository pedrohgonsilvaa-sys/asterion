"""Descrições dos Feitos: pequenas historinhas de 5 a 7 linhas (revisão de 2026-12-18).

Cada linha termina com quebra de linha ("\\n") para aparecer como linha separada no Telegram.
Sem números de jogo, sem códigos de missão e sem dificuldade.
"""

ACHIEVEMENT_DESCRIPTIONS: dict[str, str] = {
    "feat.tdo.cinzas_na_estrada": (
        "A estrada estava coberta de cinzas, e cada passo levantava um pouco mais delas.\n"
        "Entre as ruínas, algo se moveu antes que você visse o rosto de quem vinha.\n"
        "Você lutou, fugiu ou fez as duas coisas, e a jornada não parou ali.\n"
        "Quando o Prólogo se fechou, em vitória ou em derrota, o caminho já estava traçado.\n"
        "Foi ali que você acendeu o primeiro Braseiro e seguiu para o que viria depois."
    ),
    "feat.tdo.andarilho_das_cinzas": (
        "As primeiras cinzas ficaram para trás, presas à sua capa como lembrança.\n"
        "Você já não tinha um destino claro, só a certeza de que não podia parar.\n"
        "Cada vila vazia e cada fogueira apagada ensinaram você a caminhar sem olhar para trás.\n"
        "O Ocaso não tem fim à vista, e você aprendeu a seguir mesmo assim.\n"
        "Esse tipo de viajante é difícil de fazer desistir."
    ),
    "feat.tdo.sob_a_superficie": (
        "Você encontrou uma passagem atrás de uma parede de pedra que ninguém notava.\n"
        "A descida parecia não ter fundo, e o ar lá embaixo tinha gosto de metal.\n"
        "Sob as Terras do Ocaso, o chão guardava vozes que a superfície já esqueceu.\n"
        "Você viu o que as cinzas escondiam e não conseguiu fingir que não viu.\n"
        "Ao subir de volta, a luz pareceu mais fraca, como se o mundo tivesse mudado."
    ),
    "feat.tdo.a_ultima_guarda": (
        "O Vigia Partido ficou de pé por muito tempo, guardando um portão que já não abria.\n"
        "Ninguém sabia dizer quem o tinha quebrado, nem se havia alguém para lembrar disso.\n"
        "Você avançou até a armadura rachada, e cada golpe ecoou pelas ruínas.\n"
        "Quando ele caiu, o silêncio foi tão grande que você ouviu a própria respiração.\n"
        "Não havia mais ninguém para vigiar a estrada. A última guarda do Ocaso caiu."
    ),
    "feat.tdo.silencio_entre_os_nomes": (
        "A Cripta do Ocaso guardava nomes gravados em pedra, quase todos apagados.\n"
        "Os corredores eram longos e frios, e o silêncio parecia escutar seus passos.\n"
        "Você avançou por cada sala sem pressa, lendo o que ainda podia ser lido.\n"
        "No fim, percebeu que o silêncio não era vazio. Era uma espera.\n"
        "Você saiu com alguns desses nomes na memória, e isso bastou para seguir."
    ),
    "feat.tdo.a_ordem_interrompida": (
        "As Galerias do Vigia foram erguidas para manter uma ordem que já não existe.\n"
        "Os corredores repetiam os mesmos símbolos, como se alguém ainda tentasse lembrar.\n"
        "Você seguiu as marcas no chão até onde elas se interrompiam de repente.\n"
        "Ali, a ordem parou no meio de uma frase, e ninguém terminou de escrever.\n"
        "Ao chegar ao fim das galerias, a pergunta sobre o que viria depois ficou com você."
    ),
    "feat.tdo.cinzas_fraturadas": (
        "Você voltou à Cripta e às Galerias do Vigia tantas vezes que perdeu a conta.\n"
        "A cada descida, a pedra ganhava uma nova linha fina, como uma cicatriz.\n"
        "Logo, o som das suas botas já chegava antes de você.\n"
        "Agora a pedra racha sob os seus passos, como se já soubesse que você vai voltar.\n"
        "Cada descida deixou uma marca no chão, e cada marca conta uma parte da sua história."
    ),
    "feat.tdo.cacador_do_ocaso": (
        "Você passou muitas noites no Ocaso, observando as criaturas comuns das ruínas.\n"
        "Cada uma tinha seu jeito de atacar, seu ritmo e seu ponto fraco.\n"
        "Você anotou o que viu, não em um livro, mas na memória do corpo, a cada golpe.\n"
        "Quando nada mais restou para aprender, a caça virou conhecimento de sobrevivência.\n"
        "Agora você sabe o que espreita nas cinzas, e isso já é metade da luta."
    ),
    "feat.tdo.entre_aquilo_que_caca": (
        "Algumas criaturas do Ocaso não são exatamente o que parecem à primeira vista.\n"
        "Você viu formas estranhas surgirem em cantos onde já tinha lutado antes.\n"
        "A mesma criatura podia mudar de forma e de cor de uma sala para outra.\n"
        "Você aprendeu a reconhecer essas variações antes que elas reconhecessem você.\n"
        "Agora, quando algo se move entre as cinzas, você sabe que pode não ser o que parece."
    ),
    "feat.tdo.testemunha_dos_guardioes": (
        "Os guardiões do Ocaso não estavam ali por acaso. Cada um tinha um motivo para ficar.\n"
        "Você os encarou de perto e viu como eles se moviam, como se lembrassem de algo.\n"
        "Poucos registros falam deles. Só você e as cinzas sabem o que viram.\n"
        "Ao estudar cada guardião, você também aprendeu o que cada um protegia.\n"
        "Agora você é uma das poucas testemunhas do que eles guardam."
    ),
    "feat.tdo.nomes_sob_a_cinza": (
        "Os Peregrinos seguiram esta rota há muito tempo, e a maioria nunca chegou ao fim.\n"
        "Restaram fragmentos de registros: nomes riscados, cartas sem data, um mapa rasgado.\n"
        "Você juntou o que pôde, pedaço por pedaço, como quem remonta uma carta antiga.\n"
        "Cada nome encontrado tirou um pouco de esquecimento da estrada.\n"
        "Ao fim da coleta, você sabe que não é o último a caminhar por aqui."
    ),
    "feat.tdo.a_ordem_ainda_permanece": (
        "Ainda há uma ordem escondida no Ocaso, e ela deixou registros sobre o Primeiro Selo.\n"
        "A Âncora aparece nesses papéis como algo que sustenta o mundo, mesmo partido.\n"
        "Você leu os fragmentos com cuidado, sabendo que eles podem estar incompletos.\n"
        "Entre as linhas, a ordem não desapareceu. Só se escondeu.\n"
        "Você guardou esses registros. Um dia, eles podem mostrar o caminho de volta."
    ),
    "feat.tdo.terras_do_ocaso": (
        "Você atravessou as Terras do Ocaso de ponta a ponta, da primeira cinza à última.\n"
        "Cada região ensinou algo diferente: a paciência, o medo, o peso de cada passo.\n"
        "Os caminhos que pareciam não levar a lugar nenhum acabaram levando a você mesmo.\n"
        "Quando a última estrada se abriu, o Ocaso já não parecia tão distante.\n"
        "A jornada principal terminou, mas o escuro continua se espalhando lá fora."
    ),
    "feat.nareth.primeiro_meridiano": (
        "Por muito tempo, as linhas no horizonte pareciam apenas traços no céu.\n"
        "Você as seguiu até que elas se tornaram caminhos, e os caminhos, muralhas.\n"
        "Ao cruzar a última linha, Nareth se abriu diante de você como um livro aberto.\n"
        "Cada colina revelava um novo marco, e cada marco trazia uma nova dúvida.\n"
        "Você entrou em Nareth de cabeça erguida, pronto para ler o que ela tinha a dizer."
    ),
    "feat.nareth.andarilho_de_nareth": (
        "Você percorreu Nareth de um lado a outro, acendendo um Braseiro por onde passava.\n"
        "Cinco Locais ganharam nome na sua memória, cada um com um silêncio próprio.\n"
        "Os Braseiros ainda ardem, e servem de abrigo para quem vier depois.\n"
        "Você não se perdeu no caminho. Pelo contrário, ele ficou mais claro a cada passo.\n"
        "Nareth agora tem um andarilho que a conhece por inteiro."
    ),
    "feat.nareth.sob_o_mesmo_eixo": (
        "Abaixo de Nareth há galerias que seguem o mesmo eixo das linhas no horizonte.\n"
        "Você desceu por elas até encontrar o Observatório Afundado, quase engolido pela terra.\n"
        "Lá dentro, lentes partidas ainda pareciam observar um céu que já não existe.\n"
        "Entender a relação entre as galerias e o observatório levou tempo e paciência.\n"
        "O mesmo eixo que guia o céu também guia o caminho para baixo."
    ),
    "feat.nareth.a_camara_se_cala": (
        "O Arconte Invertido governava a câmara com uma voz que parecia vir de dentro de você.\n"
        "Você o enfrentou sem saber se ele era um rei, um juiz ou um prisioneiro.\n"
        "Quando ele caiu, o eco da voz morreu aos poucos, até restar apenas o silêncio.\n"
        "A câmara se calou pela primeira vez em muito tempo.\n"
        "Ficou o som da sua própria respiração e a certeza de que a vitória teve um preço."
    ),
    "feat.nareth.o_que_retorna": (
        "As Galerias do Meridiano parecem feitas para que tudo volte aos seus lugares.\n"
        "Você avançou pelos corredores, sentindo que alguém o seguia em silêncio.\n"
        "Cada curva trazia um eco do que já tinha passado por ali antes.\n"
        "Ao chegar ao fim, percebeu que nem tudo que entra nas galerias sai do mesmo jeito.\n"
        "Você saiu sabendo que algo voltou com você, e talvez não seja só a sua sombra."
    ),
    "feat.nareth.referencia_afundada": (
        "O Observatório Afundado guardava instrumentos que mediam estrelas já apagadas.\n"
        "Você atravessou cada sala com cuidado, porque o chão ainda cedia em alguns pontos.\n"
        "Nos registros, as medições pareciam se referir a um ponto que você não via.\n"
        "Ao sair pelo outro lado, entendeu que aquele lugar servia de referência para tudo.\n"
        "O observatório afunda aos poucos, mas as suas medidas ficam na memória."
    ),
    "feat.nareth.eixos_fraturados": (
        "Os eixos de Nareth foram feitos para girar sem fim, e agora rangem sob o seu peso.\n"
        "Você voltou a eles tantas vezes que já reconhece o som de cada ranger.\n"
        "Cada giro deixou uma rachadura nova, como se o eixo aprendesse a partir.\n"
        "Agora eles já não sabem se quebrar sem você por perto.\n"
        "Nareth não esquece quem a faz girar, e você entrou para essa lembrança."
    ),
    "feat.nareth.cacador_de_nareth": (
        "Nareth tem nove criaturas comuns, cada uma adaptada a um canto diferente do mundo.\n"
        "Você as seguiu por caminhos estreitos, campos abertos e águas paradas.\n"
        "Aprendeu a ler o movimento de cada uma antes mesmo de elas atacarem.\n"
        "Agora nenhuma criatura comum de Nareth consegue surpreender você.\n"
        "O conhecimento que você reuniu é o que mantém os viajantes de pé."
    ),
    "feat.nareth.horizonte_sem_norte": (
        "Nem toda criatura de Nareth é fiel ao que os registros dizem sobre ela.\n"
        "Você viu cinco formas diferentes surgindo onde o horizonte se perde.\n"
        "Cada variação tinha um detalhe a mais, um brilho estranho ou um passo fora do ritmo.\n"
        "Você ainda não sabe o nome de todas, mas já reconhece a diferença.\n"
        "Nareth parece mudar para quem a observa com atenção."
    ),
    "feat.nareth.a_medida_que_permanece": (
        "Os cinco guardiões de Nareth vigiam o que os mapas não conseguem medir.\n"
        "Você enfrentou cada um deles com a certeza de que não estava só observando.\n"
        "Cada guardião parecia marcar um limite, uma medida que ninguém devia ultrapassar.\n"
        "Ao estudá-los, você entendeu que a medida não era de distância, e sim de tempo.\n"
        "Os cinco seguem ali, medindo o que resta de Nareth."
    ),
    "feat.nareth.os_caminhos_que_nao_coincidem": (
        "As rotas de Nareth não batem umas com as outras, e os mapas discordam entre si.\n"
        "Você seguiu cada uma até o ponto em que a estrada deixa de fazer sentido.\n"
        "Anotou as diferenças, uma por uma, como quem monta um quebra-cabeça incompleto.\n"
        "Onde as linhas não coincidem, percebeu que a própria Nareth está em movimento.\n"
        "Agora você sabe onde os caminhos se separam e onde voltam a se encontrar."
    ),
    "feat.nareth.a_rede_mede_ainda": (
        "De volta ao Observatório Afundado, você já sabia o que procurar entre as lentes.\n"
        "A rede de registros parecia viva, ligada a pontos espalhados por toda Nareth.\n"
        "Você reuniu cada fragmento e os ligou como quem desenha uma constelação.\n"
        "A rede ainda está incompleta, mas cada conexão deixa a imagem mais clara.\n"
        "Você guardou o mapa do que a rede mede, e ele ainda vai crescer."
    ),
    "feat.nareth.planicies_de_nareth": (
        "Você percorreu as planícies de Nareth até conhecê-las de cor.\n"
        "Cada um dos cinco Locais guardava um pedaço da história que você foi reunindo.\n"
        "Os caminhos longos ensinaram paciência, e os curtos, cautela.\n"
        "Ao descobrir o último Local, a planície pareceu se abrir de vez para você.\n"
        "A jornada de Nareth terminou, mas o horizonte continua chamando."
    ),
    "feat.vde.o_berco_silencia": (
        "A Matriarca das Raízes guardava o berço de tudo que cresce sob a terra.\n"
        "Você desceu até ela por caminhos úmidos, onde as raízes se fechavam atrás de você.\n"
        "Ela lutou com a paciência de quem nunca precisou se apressar.\n"
        "Quando caiu, as raízes ao redor perderam o ritmo e se calaram.\n"
        "O berço silenciou pela primeira vez, e o chão ficou um pouco mais leve."
    ),
    "feat.vde.aquilo_que_pende": (
        "O Fosso das Raízes desce mais fundo do que os olhos conseguem ver.\n"
        "Algo pendia das paredes, e você aprendeu a não olhar para cima por tempo demais.\n"
        "Cada passo era uma escolha entre seguir em frente e voltar para a luz.\n"
        "Ao chegar ao fundo, viu as raízes entrelaçadas como cordas de um navio afundado.\n"
        "O que pendia do fosso ficou para trás, e o chão firmou sob os seus pés."
    ),
    "feat.vde.sob_as_raizes": (
        "Sob as raízes havia um fosso e, além dele, um santuário que ninguém tinha mapeado.\n"
        "Você desceu com cuidado, tocando cada parede antes de se apoiar.\n"
        "O santuário parecia velho demais para ter sido construído por mãos humanas.\n"
        "Ali, o silêncio tinha peso, e o ar era denso como terra molhada.\n"
        "Agora você conhece o caminho até o fundo da terra, e isso não é pouca coisa."
    ),
    "feat.vde.o_no_antigo": (
        "O Santuário do Nó Antigo é um emaranhado de raízes e pedras que pulsam devagar.\n"
        "Você atravessou cada câmara sem pressa, sentindo o chão responder ao seu peso.\n"
        "No centro do nó, algo muito antigo pareceu reconhecer os seus passos.\n"
        "Você saiu do outro lado sabendo que o nó não se desfaz à força, só com paciência.\n"
        "Ele continua ali, apertado, esperando alguém que volte para desatá-lo."
    ),
    "feat.vde.raizes_fraturadas": (
        "Você atravessou o Fosso e o Santuário tantas vezes que as raízes aprenderam o seu nome.\n"
        "Cada travessia deixou uma rachadura, fina como um fio de cabelo.\n"
        "Agora, ao ouvir seus passos, as raízes se partem devagar, como se cedessem.\n"
        "Elas já não se fecham como antes, e o caminho até o fundo ficou mais aberto.\n"
        "A terra guarda a memória de cada uma dessas idas, e você agora faz parte dela."
    ),
    "feat.vde.a_pedra_que_ainda_guarda": (
        "O Vigia Enraizado, o Custódio, o Prelado e o Guardião protegem a mesma terra.\n"
        "Cada um tinha uma forma própria de guardar e um jeito de falar com o silêncio.\n"
        "Você os estudou de perto, observando como se moviam e onde paravam.\n"
        "Ao reunir essas peças, o quadro dos guardiões ficou mais claro para você.\n"
        "A pedra continua guardando, e agora você sabe o que ela protege."
    ),
    "feat.vde.vales_dos_enforcados": (
        "Os Vales dos Enforcados guardam nomes que muitos preferiram esquecer.\n"
        "Você percorreu cada vale, passando por cordas que já não sustentavam nada.\n"
        "Os cinco Locais dos vales foram descobertos um a um, como velas acesas no escuro.\n"
        "Cada um tinha uma história triste, e você as ouviu até o fim.\n"
        "A jornada dos vales terminou, e alguma coisa ali parece mais leve agora."
    ),
    "feat.vde.a_rede_nao_dorme": (
        "O Santuário guardava uma rede de raízes que parecia pensar devagar.\n"
        "Você voltou até lá sabendo o que procurar entre os nós escondidos.\n"
        "A rede guardava segredos que não estavam em nenhum mapa.\n"
        "Cada segredo revelado fazia a rede tremer, como se estivesse acordando.\n"
        "Ela não dorme, e agora você sabe que ela também observa."
    ),
    "feat.vde.nomes_presos_madeira": (
        "Nos Vales dos Enforcados há nomes presos na madeira das árvores mortas.\n"
        "Os Vales tentaram apagar esses nomes, mas a madeira lembra o que a terra esqueceu.\n"
        "Você foi lendo cada nome com cuidado, sem pressa e sem medo.\n"
        "Algumas letras já estavam quase gastas, mas ainda era possível entendê-las.\n"
        "Agora os nomes que os Vales tentaram apagar têm onde ficar."
    ),
    "feat.varzeas.agua_de_ferro": (
        "As Águas de Ferro corriam lentas entre as margens, com cheiro de sangue antigo.\n"
        "Você seguiu o curso da água até os pontos onde ela parava e formava poças escuras.\n"
        "Cada margem guardava restos de equipamentos abandonados por quem tentou atravessar.\n"
        "Ao cruzar as águas, entendeu por que ninguém ficava muito tempo ali.\n"
        "Você saiu com a roupa molhada e a cabeça mais fria."
    ),
    "feat.varzeas.entre_os_diques": (
        "Os Diques Rubros seguram um rio que ninguém mais consegue controlar.\n"
        "Você percorreu cada muro e cada comporta, lendo as marcas de quem os construiu.\n"
        "Algumas portas estavam abertas, outras trancadas, e todas tinham uma história.\n"
        "Você descobriu tudo o que os diques tinham para mostrar, e isso não foi pouco.\n"
        "Entre um muro e outro, aprendeu que a água sempre encontra o seu caminho."
    ),
    "feat.varzeas.o_pulso_sob_a_lama": (
        "Sob a lama das várzeas, algo pulsa devagar, como um coração que não para.\n"
        "Você desceu até o pulso e sentiu o chão vibrar sob os pés.\n"
        "Cada batida parecia dizer algo, e só depois de muito ouvir você entendeu o ritmo.\n"
        "Quando você chegou até ele, o pulso ficou em silêncio.\n"
        "A lama guarda o pulso, e agora você também guarda o seu segredo."
    ),
    "feat.varzeas.hortos_vazios": (
        "Os Hortos Vazios um dia alimentaram muita gente, mas agora só há canteiros secos.\n"
        "Você atravessou as fileiras de plantas mortas sem saber o que tinha acontecido ali.\n"
        "Nas sombras, encontrou sinais de que alguém ainda tentou cultivar o lugar.\n"
        "Ao sair do horto, deixou uma semente no chão, por teimosia ou por esperança.\n"
        "Os hortos continuam vazios, mas você lembra que um dia já foram cheios."
    ),
    "feat.varzeas.nome_recuperado": (
        "Um projeto antigo, chamado Hemaris, foi apagado dos registros das várzeas.\n"
        "Você encontrou fragmentos dele em cadernos molhados e placas de metal.\n"
        "Juntou as partes até ler o nome completo, e isso mudou a forma como via o lugar.\n"
        "Hemaris voltou a existir no Códice, para que ninguém precise procurar do zero.\n"
        "Um nome recuperado é um pequeno ato de justiça nas várzeas."
    ),
    "feat.varzeas.transferencia": (
        "A Transferência era uma etapa que ninguém explicava direito, e você quis entender.\n"
        "Você seguiu as instruções dos painéis, uma a uma, até o fim.\n"
        "O processo pedia mais do que força: pedia atenção e uma calma difícil de sustentar.\n"
        "Ao concluí-la, algo mudou no ar, como se a várzea tivesse soltado a respiração.\n"
        "Você saiu com mais perguntas do que respostas, mas de pé."
    ),
    "feat.varzeas.sem_paciente": (
        "A Enfermaria Afundada ainda tem macas, bandejas e fichas com nomes apagados.\n"
        "Você atravessou cada corredor com a sensação de que alguém podia estar esperando.\n"
        "Ninguém estava ali para ser cuidado, mas a sala ainda parecia cheia de presença.\n"
        "Ao chegar ao fim, percebeu que a enfermaria não estava vazia, estava esquecida.\n"
        "Você saiu sem paciente, mas com a certeza de que ainda há quem precise de ajuda."
    ),
    "feat.varzeas.fluxo_contido": (
        "A Cisterna de Transferência guardava um fluxo que parecia querer escapar.\n"
        "Você desceu pelas escadas úmidas, medindo cada passo com cuidado.\n"
        "Na sala final, a água se movia em círculos, como se procurasse uma saída.\n"
        "Você conteve o fluxo com paciência, sem quebrar nada além do necessário.\n"
        "A cisterna continua contida, e isso já é uma pequena vitória nas várzeas."
    ),
    "feat.varzeas.persistencia_tem_preco": (
        "Continuar em frente tem um custo, e as várzeas fazem questão de lembrar disso.\n"
        "Você enfrentou obstáculos que cobravam mais do que paciência.\n"
        "Cada vitória deixava uma marca, pequena, mas visível no corpo e na mente.\n"
        "No fim, percebeu que persistir não é só sobreviver: é pagar o preço e seguir.\n"
        "Você pagou o custo da persistência e aprendeu quando ele vale a pena."
    ),
    "feat.varzeas.quarentena_encerrada": (
        "A Porta de Quarentena selava uma área que ninguém devia atravessar sem cuidado.\n"
        "Você se aproximou com cautela, lendo as placas e os avisos gastos pelo tempo.\n"
        "Do outro lado, havia um corredor que ainda respirava um ar estranho.\n"
        "Você atravessou a porta e a fechou atrás de si, sem deixar nada escapar.\n"
        "A quarentena encerrou ali, e as várzeas ficaram um pouco mais seguras."
    ),
    "feat.varzeas.matriz_silenciada": (
        "A Matriz Rubra era o coração de tudo que pulsava nas várzeas, e ela mandava.\n"
        "Você avançou até ela sabendo que cada escolha pesava mais que a anterior.\n"
        "A matriz reagiu com fúria, mas nenhum golpe foi em vão.\n"
        "Quando ela se silenciou, o chão vermelho pareceu respirar pela primeira vez.\n"
        "A Matriz Rubra caiu, e as várzeas começam a lembrar o que eram antes dela."
    ),
    "feat.varzeas.naturalista_das_varzeas": (
        "As várzeas têm nove criaturas comuns, cada uma com um jeito próprio de sobreviver.\n"
        "Você estudou cada uma de perto, observando hábitos e movimentos na lama.\n"
        "Algumas fogem, outras atacam sem aviso, e todas deixam pistas para quem sabe ver.\n"
        "Ao conhecer todas, você passou a andar pelas várzeas com um cuidado novo.\n"
        "Você sabe que cada criatura tem seu lugar naquele pântano."
    ),
    "feat.varzeas.cartografo_carmesim": (
        "As Várzeas Carmesins são um labirinto de canais, muros e lama vermelha.\n"
        "Você desenhou cada caminho, cada curva e cada ponto de perigo no seu mapa.\n"
        "Os segredos do desbravar foram aparecendo aos poucos, um a um.\n"
        "Ao descobrir o último deles, o mapa estava completo e ainda assim parecia incompleto.\n"
        "Agora o mapa das várzeas guarda a sua marca."
    ),
    "achievement.altos.ordens_emergencia": (
        "Nos Altos Cinéreos, ordens de emergência vinham de mensageiros que ninguém via partir.\n"
        "Você as seguiu à risca, sem saber para onde levavam.\n"
        "Cada instrução era curta e urgente, como se o tempo tivesse acabado antes de começar.\n"
        "Ao cumprir a última, percebeu que nenhuma delas era dirigida a você.\n"
        "Mesmo assim, você as cumpriu, e a emergência encontrou o seu caminho."
    ),
    "achievement.altos.continuidade_custo": (
        "Alguém decidiu que a continuidade valia qualquer custo, e você descobriu o preço.\n"
        "Você seguiu adiante mesmo quando cada passo parecia ser o último.\n"
        "Os Altos cobravam caro por cada vitória, e você pagou sem reclamar.\n"
        "Aos poucos, entendeu que continuar também é uma promessa feita a quem ficou.\n"
        "A continuidade seguiu viva, custasse o que custasse."
    ),
    "achievement.altos.desvelados": (
        "Os Desvelados são os que não conseguem dormir, e os Altos estão cheios deles.\n"
        "Você se aproximou com cuidado, e cada um tinha um olhar cansado e atento.\n"
        "Eles falavam pouco, mas o que diziam ficava na sua mente por dias.\n"
        "Ao conhecer suas histórias, entendeu que o sono não é descanso para todos.\n"
        "Os Desvelados seguem acordados, e agora você também sabe o que isso significa."
    ),
    "achievement.altos.cartas_emergencia": (
        "Pelos Altos Cinéreos circularam cartas de emergência, escritas às pressas.\n"
        "Você encontrou três trechos delas, rasgados e manchados, em lugares diferentes.\n"
        "Cada trecho parecia parte de uma conversa que ninguém terminou.\n"
        "Você os guardou com cuidado, juntando as frases como quem remonta um diálogo.\n"
        "As cartas ainda não contam tudo, mas os trechos já dizem o bastante."
    ),
    "achievement.altos.dissidencia": (
        "Nos Altos Cinéreos, houve quem disse não quando todos diziam sim.\n"
        "Você encontrou esses dissidentes escondidos, longe das ordens e do barulho.\n"
        "Eles tinham motivos sólidos e não estavam dispostos a ceder.\n"
        "Ao ouvir a recusa, você entendeu que negar também é uma forma de lutar.\n"
        "Os que disseram não ainda são lembrados, e agora você também se lembra deles."
    ),
    "achievement.altos.ordem_restou": (
        "Quando quase tudo caiu nos Altos, restou uma ordem, pequena e teimosa.\n"
        "Você a encontrou entre ruínas e documentos, sustentada por poucas pessoas.\n"
        "Ela já não tinha o poder de antes, mas ainda tinha propósito.\n"
        "Ao protegê-la por um tempo, você viu o que significa manter algo de pé.\n"
        "A ordem que restou segue existindo, e agora tem um aliado a mais."
    ),
    "achievement.altos.antes_convergencia": (
        "Antes da convergência, os Altos eram outra coisa, mais calmos e mais humanos.\n"
        "Você buscou vestígios dessa época em ruínas, cadernos e pedras gastas.\n"
        "Cada vestígio mostrava um mundo que parecia impossível de voltar.\n"
        "Você concluiu essa busca sabendo que o passado não se conserta, mas pode ser contado.\n"
        "Um pouco daquele tempo voltou com você."
    ),
    "achievement.altos.colosso_silenciado": (
        "O Colosso Cinéreo guardava os Altos como uma muralha viva, feita de cinza e pedra.\n"
        "Você se aproximou sem saber quanto tempo levaria para vencê-lo.\n"
        "Cada golpe fazia a cinza tremer, e cada pedra que caía contava um pedaço da história.\n"
        "Quando o colosso caiu, o chão inteiro pareceu suspirar.\n"
        "Os Altos ficaram em silêncio, e a jornada da região chegou ao fim."
    ),
    "achievement.altos.regiao": (
        "Você subiu os Altos Cinéreos de um lado a outro, pedra por pedra.\n"
        "Os seis Locais da região foram descobertos com paciência e teimosia.\n"
        "Cada um guardava um pedaço do peso que a montanha carrega.\n"
        "Você conheceu cada canto dos Altos, do vento frio às pedras que rolam sozinhas.\n"
        "A jornada terminou, e você leva na mente o peso da região inteira."
    ),
    "achievement.altos.cartografo_peso": (
        "Os Altos Cinéreos escondem segredos em cada fenda e em cada pedra.\n"
        "Você procurou cada um deles, anotando onde e como encontrá-los.\n"
        "Alguns estavam perto da trilha, outros exigiam subir onde nenhum mapa chegava.\n"
        "Ao descobrir o último segredo, o mapa dos Altos ganhou uma nova forma.\n"
        "Você é o cartógrafo do peso, e cada segredo agora tem seu lugar no mapa."
    ),
    "achievement.altos.pedreira_primeira": (
        "A Pedreira do Contrapeso é um lugar onde a pedra equilibra o que é pesado demais.\n"
        "Você a atravessou com cuidado, desviando de blocos que pareciam prestes a cair.\n"
        "Cada passagem exigia firmeza e um pouco de sorte.\n"
        "Ao sair do outro lado, sentiu o peso da pedra deixar as suas costas.\n"
        "A pedreira ficou para trás, mas o contrapeso ainda ecoa na sua memória."
    ),
    "achievement.altos.bastilha_primeira": (
        "A Bastilha de Carga foi construída para segurar um peso que ninguém queria carregar.\n"
        "Você atravessou as salas e os corredores estreitos sem pressa e sem atalhos.\n"
        "Em cada parede havia marcas de quem tentou carregar mais do que podia.\n"
        "Ao chegar ao fim, entendeu que a carga não estava nas pedras, e sim no que guardavam.\n"
        "A bastilha ficou para trás, e a carga que você leva agora é só lembrança."
    ),
    "achievement.confins.primeira_marcha": (
        "Nos Confins do Véu, o céu parece fino demais, como um pano prestes a rasgar.\n"
        "Você começou a marcha onde o véu afina, e cada passo parecia atravessar algo invisível.\n"
        "O frio entrava pela pele, e vozes distantes pareciam chamar pelo seu nome.\n"
        "Você seguiu adiante sem se virar, mesmo quando o véu ficava ainda mais fino.\n"
        "Onde o véu afina, você aprendeu a andar com cuidado e coragem."
    ),
    "achievement.confins.fratura_observada": (
        "Ninguém sabe ao certo quando a Fratura surgiu, mas todos sentem que ela está ali.\n"
        "Você se aproximou da linha que corta o mundo, sentindo o chão tremer sob os pés.\n"
        "Do outro lado havia luz e sombra ao mesmo tempo, e nenhuma das duas parecia sólida.\n"
        "Você observou a Fratura até entender como ela se abre e por que se fecha.\n"
        "A Fratura é uma ferida, e feridas sempre contam alguma história."
    ),
    "achievement.confins.avesso_nomeado": (
        "O Avesso é o outro lado do Véu, onde tudo parece estar de cabeça para baixo.\n"
        "Você atravessou esse lugar estranho e encontrou formas que não deveriam existir.\n"
        "Dar nome ao Avesso era o único jeito de não se perder nele.\n"
        "Você nomeou o que viu, e o nome manteve a sua cabeça no lugar.\n"
        "O Avesso continua existindo, e agora tem um nome para quem chegar depois."
    ),
    "achievement.confins.ancora_compreendida": (
        "No coração dos Confins há uma âncora que prende o mundo ao lugar onde ele está.\n"
        "Você se aproximou dela com cuidado, sentindo o peso de algo imenso e antigo.\n"
        "Cada pista revelava um pouco mais sobre por que a âncora nunca foi solta.\n"
        "Ao entender sua função, percebeu que nada ali acontecia por acaso.\n"
        "A âncora segue firme, e agora você sabe o que ela segura."
    ),
    "achievement.confins.cadeia_ruptura": (
        "A Noite da Convergência chegou como uma sequência de rupturas que ninguém previu.\n"
        "Você atravessou cada uma delas, uma após a outra, sem tempo para respirar.\n"
        "Cada ruptura parecia ligada à seguinte, como elos de uma corrente partida.\n"
        "Ao sair da última, o céu estava diferente, e o silêncio tinha outro peso.\n"
        "A noite passou, mas a convergência ainda pulsa no fundo do Véu."
    ),
    "achievement.confins.regente_primeira": (
        "O Regente Fraturado governava os Confins com um poder que rachava tudo ao redor.\n"
        "Você se aproximou dele sabendo que cada golpe podia abrir mais uma fenda.\n"
        "A batalha foi longa, e o chão se partiu a cada movimento dele.\n"
        "Quando o regente caiu, as fendas pararam de se espalhar.\n"
        "Pela primeira vez, o Véu respirou um pouco mais leve."
    ),
    "achievement.confins.s36": (
        "Depois da última ordem, os Confins ficaram estranhamente quietos.\n"
        "Você seguiu os rastros que restaram, sem saber o que encontraria no fim.\n"
        "Cada sinal indicava uma escolha que alguém já tinha feito antes de você.\n"
        "Ao concluir essa etapa, entendeu que a ordem não termina, só muda de mãos.\n"
        "Depois da última ordem, o caminho ficou livre e a escolha é sua."
    ),
    "achievement.confins.regiao": (
        "Você atravessou os Confins do Véu de um canto a outro, sentindo o vento mudar.\n"
        "Os seis Locais da região foram descobertos com cuidado, um de cada vez.\n"
        "Cada um parecia parte de um mesmo quebra-cabeça, cheio de frestas.\n"
        "Você conheceu o frio, a luz instável e as vozes que surgem do nada.\n"
        "A jornada terminou, e o véu, por ora, ficou um pouco mais firme."
    ),
    "achievement.confins.contradicoes_estavel": (
        "A Câmara das Contradições é um lugar onde cada afirmação encontra o seu contrário.\n"
        "Você a atravessou com a mente alerta, sem confiar em nada que via.\n"
        "Cada sala desafiava uma certeza sua, e algumas delas caíram pelo caminho.\n"
        "Ao chegar ao fim, percebeu que as contradições não eram armadilhas, e sim perguntas.\n"
        "Você saiu com menos certezas e um pouco mais de sabedoria."
    ),
    "feito_cr01_multidao": (
        "A Multidão Repetida surgiu de um mesmo rosto, copiado vezes demais.\n"
        "Você enfrentou cada um deles sem saber qual era o original.\n"
        "Os golpes se perdiam na multidão, que parecia ficar mais forte a cada batalha.\n"
        "Quando o último deles caiu, o eco do rosto repetido se calou.\n"
        "Agora você sabe que o original sempre existe, mesmo quando ninguém o procura."
    ),
    "feito_cr01_escriba": (
        "O Escriba Repetido escrevia a mesma frase sem parar, em todas as paredes.\n"
        "Você o enfrentou com a mente cheia de palavras e nenhuma pausa.\n"
        "Cada linha que ele escrevia tentava apagar a anterior, em uma disputa de tinta.\n"
        "Quando ele caiu, a última frase ficou na parede, legível pela primeira vez.\n"
        "Você leu o texto inteiro, e por um instante ele pareceu verdadeiro."
    ),
    "feito_cr01_mestre_de_turno": (
        "O Mestre de Turno comandava os guardas da crônica sem nunca sair do posto.\n"
        "Você se aproximou sabendo que a disciplina dele era a sua maior dificuldade.\n"
        "Cada golpe quebrava uma regra antiga, e ele ficava mais furioso a cada uma.\n"
        "Quando caiu, os guardas largaram as armas e foram embora sem olhar para trás.\n"
        "O turno da crônica finalmente acabou, e você foi quem o encerrou."
    ),
    "feito_cr01_aguarda_resposta": (
        "O Que Aguarda Resposta não fala, mas espera. Há séculos faz a mesma pergunta.\n"
        "Você se aproximou sem saber se havia uma resposta certa.\n"
        "O silêncio era pesado, e cada movimento seu parecia responder a algo sem palavras.\n"
        "Quando ele caiu, a pergunta ficou no ar, mas já sem quem a fizesse.\n"
        "A espera terminou, e a pergunta agora pertence a quem vier depois."
    ),
    "feito_cr01_respondeu_ao_eco": (
        "Na Resposta da Crônica I, o eco pergunta o que você escolheria e espera a sua voz.\n"
        "Você pensou por um momento, sabendo que qualquer escolha teria consequências.\n"
        "Deu o seu voto, e a crônica registrou a sua posição sem hesitar.\n"
        "O eco respondeu com um som baixo, como se aceitasse a sua escolha.\n"
        "Você respondeu ao eco, e agora a crônica também carrega a sua voz."
    ),
}
