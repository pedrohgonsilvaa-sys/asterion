"""Narração do aviso de cada Feito que dá Título, Aparência ou Moldura.

Tom aprovado pelo autor (2026-12-30): o que foi feito para conquistar, só com o que o jogo já
conta. O nome do jogador não entra na narração: vai na linha de baixo do aviso.
"""

# ruff: noqa: E501
NOTICE_LORE: dict[str, str] = {
    "feat.tdo.andarilho_das_cinzas": "Vila vazia após vila vazia, fogueira apagada após fogueira apagada, a jornada seguiu pelo Ocaso mesmo sem um destino claro. Não é quem se faz desistir com facilidade.",
    "feat.tdo.a_ultima_guarda": "O Vigia Partido ficou de pé por muito tempo, guardando um portão que já não abria. Cada golpe ecoou pelas ruínas até a armadura rachada tombar em silêncio.",
    "feat.tdo.cinzas_fraturadas": "A Cripta e as Galerias receberam os mesmos passos tantas vezes que se perdeu a conta. A cada descida, a pedra ganhou uma nova linha fina.",
    "feat.tdo.cacador_do_ocaso": "Noites inteiras observando o que espreita nas ruínas, cada ritmo e cada ponto fraco guardados na memória do corpo. Já não resta o que aprender sobre essas criaturas.",
    "feat.tdo.entre_aquilo_que_caca": "Formas estranhas surgiram em cantos onde já se tinha lutado antes. Cada variação foi reconhecida antes que pudesse reconhecer quem a caçava.",
    "feat.tdo.nomes_sob_a_cinza": "Pelas rotas dos Peregrinos restavam nomes riscados, cartas sem data e um mapa rasgado. Pedaço por pedaço, tudo foi reunido.",
    "feat.tdo.a_ordem_ainda_permanece": "Nos registros do Primeiro Selo, a Âncora aparece como algo que sustenta o mundo, mesmo partido. Entre as linhas, a ordem não desapareceu: só se escondeu.",
    "feat.tdo.terras_do_ocaso": "Da primeira cinza à última estrada, as Terras do Ocaso foram atravessadas de ponta a ponta. A jornada principal ali terminou.",
    "feat.nareth.andarilho_de_nareth": "Nareth foi percorrida de um lado a outro, um Braseiro aceso em cada parada. Cinco Locais ganharam nome na memória, cada um com seu próprio silêncio.",
    "feat.nareth.a_camara_se_cala": "Na câmara do Arconte Invertido, uma voz parecia vir de dentro de quem a ouvia. Rei, juiz ou prisioneiro, ele caiu, e o eco morreu aos poucos.",
    "feat.nareth.eixos_fraturados": "Descida após descida, o ranger de cada eixo de Nareth se tornou um som conhecido. Cada giro deixou uma rachadura nova.",
    "feat.nareth.cacador_de_nareth": "Por caminhos estreitos, campos abertos e águas paradas, as nove criaturas de Nareth foram seguidas. Nenhuma delas surpreende mais.",
    "feat.nareth.horizonte_sem_norte": "Onde o horizonte se perde, cinco formas diferentes surgiram. Cada uma com um detalhe a mais, um brilho estranho ou um passo fora do ritmo.",
    "feat.nareth.os_caminhos_que_nao_coincidem": "Cada rota de Nareth foi seguida até o ponto em que a estrada deixa de fazer sentido. Agora se sabe onde os caminhos se separam e onde voltam a se encontrar.",
    "feat.nareth.a_rede_mede_ainda": "De volta ao Observatório Afundado, cada registro entre as lentes foi ligado ao seguinte, como quem desenha uma constelação.",
    "feat.nareth.planicies_de_nareth": "Os cinco Locais das Planícies de Nareth foram descobertos um a um. Os caminhos longos ensinaram paciência; os curtos, cautela.",
    "feat.vde.o_berco_silencia": "Por caminhos úmidos, onde as raízes se fechavam atrás, a descida chegou à Matriarca das Raízes. Quando ela caiu, o berço silenciou pela primeira vez.",
    "feat.vde.raizes_fraturadas": "O Fosso e o Santuário foram atravessados tantas vezes que as raízes aprenderam um nome. Elas já não se fecham como antes.",
    "feat.vde.vales_dos_enforcados": "Passando por cordas que já não sustentavam nada, os cinco Locais dos Vales foram descobertos um a um, como velas acesas no escuro.",
    "feat.vde.a_rede_nao_dorme": "No Santuário, os segredos escondidos entre os nós não estavam em mapa algum. A cada um revelado, a rede de raízes tremia, como se acordasse.",
    "feat.vde.nomes_presos_madeira": "Nas árvores mortas dos Vales, letras quase gastas ainda podiam ser entendidas. Nome por nome, tudo foi lido sem pressa e sem medo.",
    "feat.varzeas.entre_os_diques": "Cada muro e cada comporta dos Diques Rubros foi percorrido, lendo as marcas de quem os ergueu. A água sempre encontra o seu caminho.",
    "feat.varzeas.o_pulso_sob_a_lama": "Sob a lama das Várzeas, algo pulsava devagar, como um coração. Quem desceu até lá ouviu até entender o ritmo, e viu o pulso se calar.",
    "feat.varzeas.nome_recuperado": "Entre cadernos molhados e placas de metal, os fragmentos de um projeto apagado foram reunidos. Hemaris voltou a existir no Códice.",
    "feat.varzeas.sem_paciente": "Macas, bandejas e fichas de nomes apagados em cada corredor da Enfermaria Afundada. Ela não estava vazia, estava esquecida.",
    "feat.varzeas.fluxo_contido": "Escadas úmidas levaram à sala onde a água girava em círculos, procurando uma saída. A Cisterna de Transferência foi contida.",
    "feat.varzeas.quarentena_encerrada": "Além da Porta de Quarentena havia um corredor que ainda respirava um ar estranho. A porta foi atravessada e fechada sem que nada escapasse.",
    "feat.varzeas.matriz_silenciada": "Cada escolha pesava mais que a anterior até a Matriz Rubra se silenciar. O chão vermelho pareceu respirar pela primeira vez.",
    "achievement.altos.colosso_silenciado": "Cada golpe fazia a cinza tremer, e cada pedra que caía contava um pedaço da história. Quando o Colosso Cinéreo tombou, o chão pareceu suspirar.",
    "achievement.altos.regiao": "Os seis Locais dos Altos Cinéreos foram descobertos com paciência e teimosia, do vento frio às pedras que rolam sozinhas.",
    "achievement.altos.pedreira_primeira": "Desviando de blocos prestes a cair, a Pedreira do Contrapeso foi vencida com firmeza e um pouco de sorte.",
    "achievement.altos.bastilha_primeira": "Salas e corredores estreitos da Bastilha de Carga foram vencidos sem pressa e sem atalhos, entre as marcas de quem tentou carregar demais.",
    "achievement.confins.primeira_marcha": "Onde o Véu afina, o frio entra pela pele e vozes distantes chamam pelo nome. A primeira marcha seguiu sem se virar.",
    "achievement.confins.avesso_nomeado": "No Avesso, formas que não deveriam existir esperavam. Dar nome ao que se viu era o único jeito de não se perder.",
    "achievement.confins.cadeia_ruptura": "Ruptura após ruptura, sem tempo para respirar, a Noite da Convergência foi atravessada. Ao fim dela, o céu estava diferente.",
    "achievement.confins.regente_primeira": "A batalha foi longa, e o chão se partia a cada movimento do Regente Fraturado. Quando ele caiu, as fendas pararam de se espalhar.",
    "achievement.confins.s36": "Depois da última ordem, os Confins ficaram estranhamente quietos. Cada rastro indicava uma escolha que alguém já tinha feito.",
    "achievement.confins.regiao": "Os seis Locais dos Confins do Véu foram percorridos um a um, entre o frio, a luz instável e as vozes que surgem do nada.",
}
