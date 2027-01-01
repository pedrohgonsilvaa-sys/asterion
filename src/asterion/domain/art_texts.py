"""Descrições das 84 Artes (Fase C1 da auditoria visual, aprovada em 2026-12-03).

A descrição conta como o golpe acontece e termina dizendo o que ele faz, com os números.
Só apresentação: a mecânica fica nas ações de combate.
"""

ART_DESCRIPTIONS: dict[str, str] = {
    'class_art.sentinela.golpe_de_guarda': (
        'Você firma o escudo à frente e avança com o peso do corpo atrás da lâmina. O '
        'golpe sai direto, sem floreio, e acerta o inimigo antes que ele saia da sua '
        'guarda. Causa 130% do ATQ.'
    ),
    'class_art.sentinela.quebra_postura': (
        'Você mira o ponto onde a armadura do inimigo se apoia e golpeia de lado. A peça '
        'cede, e por alguns turnos ele fica mais exposto aos golpes que vêm depois. Causa '
        '110% do ATQ e aplica −10% DEF por 2 turnos.'
    ),
    'class_art.sentinela.muralha_breve': (
        'Você planta os pés e fecha a guarda como uma porta de ferro. Uma barreira se '
        'forma à sua frente e segura os próximos golpes antes que alcancem o corpo. Cria '
        'em você uma Barreira de 70% do ATQ por 2 turnos.'
    ),
    'class_art.sentinela.impacto_resoluto': (
        'Você recua meio passo só para ganhar impulso e desce a arma com tudo. É um golpe '
        'pesado e honesto, feito para machucar fundo. Causa 155% do ATQ.'
    ),
    'class_art.sentinela.firmeza': (
        'Você respira fundo, crava os pés no chão e endurece o corpo inteiro. Por alguns '
        'turnos, os golpes do inimigo encontram mais resistência do que esperavam. Concede '
        'a você +12% DEF por 2 turnos.'
    ),
    'class_art.sentinela.golpe_de_rechaco': (
        'Você devolve o impacto que acabou de receber com a força guardada nele. Se a sua '
        'Retaliação estiver pronta, o golpe encontra a brecha com ainda mais precisão. '
        'Causa 165% do ATQ. Com Retaliação ativa, ganha +10% de Precisão.'
    ),
    'path_art.sentinela.bastiao.escudo_de_cinzas': (
        'Você ergue a guarda e a fuligem ao redor se fecha sobre você como uma segunda '
        'armadura. A barreira absorve os golpes até se desfazer em cinza. Cria em você uma '
        'Barreira de 95% do ATQ por 2 turnos.'
    ),
    'path_art.sentinela.bastiao.interpor': (
        'Você se coloca entre o golpe e quem precisa de proteção, seja você mesmo ou um '
        'aliado. O próximo golpe que chegar ali perde parte da força. Reduz em 25% o '
        'próximo Dano Direto recebido por você ou por um aliado, por até 2 turnos.'
    ),
    'path_art.sentinela.bastiao.contra_golpe': (
        'Você espera o inimigo se comprometer e responde no mesmo instante. Se a sua '
        'Retaliação estiver pronta, o golpe também enfraquece os ataques dele por alguns '
        'turnos. Causa 140% do ATQ. Com Retaliação ativa, também aplica −10% ATQ por 2 '
        'turnos.'
    ),
    'path_art.sentinela.bastiao.ultima_muralha': (
        'Você bate a arma no escudo e o som chama todos para trás de você. Uma barreira se '
        'ergue sobre o grupo inteiro e segura a próxima onda de golpes. Cria em todos os '
        'aliados uma Barreira de 65% do ATQ por 2 turnos.'
    ),
    'path_art.sentinela.devastador.ariete': (
        'Você avança de ombro, como um tronco contra um portão. O impacto chega com uma '
        'precisão difícil de desviar. Causa 155% do ATQ, com +10% de Precisão.'
    ),
    'path_art.sentinela.devastador.golpe_de_ruptura': (
        'Você gira a arma num arco largo e a desce sobre o inimigo sem pressa. O golpe é '
        'feito para quebrar, não para cortar. Causa 145% do ATQ.'
    ),
    'path_art.sentinela.devastador.abalo': (
        'Você golpeia o chão com toda a força e o tremor corre por baixo dos inimigos. '
        'Todos são atingidos e ficam com a defesa abalada por alguns turnos. Causa 105% do '
        'ATQ em todos os inimigos e aplica −8% DEF por 2 turnos.'
    ),
    'path_art.sentinela.devastador.ruptor': (
        'Você junta tudo o que resta num só golpe, o mais pesado que sabe dar. Quanto mais '
        'ferido você está, mais força ele carrega. Causa 190% do ATQ. Com o seu HP abaixo '
        'de 50%, o golpe ganha +10% de potência.'
    ),
    'class_art.errante.corte_veloz': (
        'Você avança num passo curto e a lâmina sai antes que o corpo termine o movimento. '
        'Um corte rápido e limpo, na abertura que o inimigo nem percebeu. Causa 135% do '
        'ATQ.'
    ),
    'class_art.errante.ferida_profunda': (
        'Você corta fundo e puxa a lâmina devagar, abrindo a carne. O inimigo começa a '
        'sangrar e perde vida a cada turno. Causa 110% do ATQ e aplica Sangramento.'
    ),
    'class_art.errante.passo_velado': (
        'Você some num movimento de lado, rápido demais para o olho acompanhar. No turno '
        'seguinte os golpes quase não encontram você, e o seu próximo ataque tem mais '
        'chance de crítico. Você ganha +25% de Esquiva por 2 turnos, e o seu '
        'próximo Dano Direto, em até 2 turnos, ganha +25% de Crítico.'
    ),
    'class_art.errante.golpe_oportuno': (
        'Você espera o inimigo vacilar e golpeia exatamente ali. Contra um alvo já '
        'enfraquecido, o golpe tem muito mais chance de crítico. Causa 145% do ATQ. Contra '
        'alvo com Debuff, ganha +15% de Crítico.'
    ),
    'class_art.errante.corte_duplo': (
        'Você corta uma vez para abrir e outra para ferir, antes que o inimigo feche a '
        'guarda. São dois golpes seguidos no mesmo alvo. Acerta 2 vezes, causando 70% do '
        'ATQ em cada golpe.'
    ),
    'class_art.errante.brecha_mortal': (
        'Você procura a ferida que já está aberta e enfia a lâmina nela. Se o inimigo '
        'estiver sangrando, envenenado ou enfraquecido, o golpe acerta com mais precisão. '
        'Causa 150% do ATQ. Contra alvo com DoT ou Debuff, ganha +10% de Precisão.'
    ),
    'path_art.errante.carrasco.corte_de_execucao': (
        'Você golpeia como quem cumpre uma sentença, sem pressa e sem dúvida. O corte '
        'deixa a Marca da Morte, e a sua próxima Arte de Carrasco contra esse inimigo bate '
        'mais forte. Causa 155% do ATQ e deixa a Marca da Morte, e a sua próxima Arte direta '
        'de Carrasco, em até 2 turnos, causa +12%.'
    ),
    'path_art.errante.carrasco.hemorragia': (
        'Você abre um corte que não fecha e deixa o sangue fazer o resto. O inimigo começa '
        'a sangrar e recebe a Marca da Morte. Causa 115% do ATQ, aplica Sangramento e deixa '
        'a Marca da Morte, e a sua próxima Arte direta de Carrasco, em até 2 turnos, causa '
        '+12%.'
    ),
    'path_art.errante.carrasco.marca_da_morte': (
        'Você risca o inimigo com a ponta da lâmina, quase com cuidado. O corte é fundo, '
        'e a marca fica, e a sua próxima Arte de Carrasco contra ele bate mais forte. '
        'Causa 165% do ATQ e deixa a Marca da Morte, e a sua próxima Arte direta de Carrasco, '
        'em até 2 turnos, causa +12%.'
    ),
    'path_art.errante.carrasco.ceifa': (
        'Você golpeia num arco baixo, como quem colhe o que já estava maduro. Contra um '
        'inimigo muito ferido, o corte tem mais chance de crítico, e ainda deixa a Marca '
        'da Morte. Causa 185% do ATQ. Contra alvo com HP em 40% ou menos, ganha +10% de '
        'Crítico. Também deixa a Marca da Morte (+12% na próxima Arte direta de Carrasco, '
        'em até 2 turnos).'
    ),
    'path_art.errante.sabotador.veneno_velado': (
        'Você roça o inimigo com uma lâmina untada que ele mal sente. O veneno entra e '
        'corrói a vida dele turno após turno. Causa 105% do ATQ e aplica Veneno.'
    ),
    'path_art.errante.sabotador.fio_cortado': (
        'Você corta tendões e correias com um golpe preciso. O braço do inimigo perde '
        'firmeza, e os ataques dele ficam mais fracos por alguns turnos. Causa 115% do ATQ '
        'e aplica −12% ATQ por 2 turnos.'
    ),
    'path_art.errante.sabotador.trava_de_passos': (
        'Você mira as pernas e golpeia onde o passo se apoia. O inimigo fica mais lento '
        'por alguns turnos. Causa 100% do ATQ e aplica −18% AGI por 2 turnos.'
    ),
    'path_art.errante.sabotador.colapso_preparado': (
        'Você espera o trabalho sujo fazer efeito e só então dá o golpe final. Cada mal '
        'diferente que o inimigo carrega deixa o golpe mais forte. Causa 140% do ATQ, com '
        '+10% de potência para cada tipo diferente de DoT ou Debuff no alvo, até +30%.'
    ),
    'class_art.vigia.disparo_preciso': (
        'Você puxa a corda até o rosto, prende a respiração e solta. A flecha vai reta, '
        'sem pressa, direto ao alvo. Causa 135% do ATQ.'
    ),
    'class_art.vigia.marca_da_presa': (
        'Você acerta um ponto que a armadura não cobre bem e deixa a presa marcada. A '
        'defesa dela cai por alguns turnos. Causa 105% do ATQ e aplica −8% DEF por 2 '
        'turnos.'
    ),
    'class_art.vigia.saraivada': (
        'Você solta três flechas tão rápido que parecem uma só. Todas buscam o mesmo alvo. '
        'Acerta 3 vezes, causando 47% do ATQ em cada disparo.'
    ),
    'class_art.vigia.olho_da_vigilia': (
        'Você para, respira e enxerga o campo inteiro com calma. Por alguns turnos, seus '
        'disparos ficam mais precisos e com mais chance de crítico. Concede a você +12% de '
        'Precisão e +8% de Crítico por 2 turnos.'
    ),
    'class_art.vigia.tiro_calculado': (
        'Você mede a distância, o vento e o passo do inimigo antes de soltar. Se o alvo já '
        'estiver bem marcado pela sua Mira, o tiro tem mais chance de crítico. Causa 145% '
        'do ATQ. Com 2 ou mais Miras no alvo, ganha +10% de Crítico.'
    ),
    'class_art.vigia.voleio': (
        'Você aponta para o alto e solta uma chuva de flechas sobre o grupo inimigo. '
        'Ninguém escapa inteiro. Causa 96% do ATQ em todos os inimigos, ou 156% se '
        'houver um só. No Caminho do Atirador, contra um só monstro, causa 160%.'
    ),
    'path_art.vigia.atirador.tiro_perfurante': (
        'Você solta uma flecha de ponta pesada, feita para atravessar couro e placa. Ela '
        'acerta com uma precisão difícil de evitar. Causa 150% do ATQ, com +10% de '
        'Precisão.'
    ),
    'path_art.vigia.atirador.fixar_alvo': (
        'Você escolhe um inimigo e não tira mais os olhos dele. O disparo acerta firme e o '
        'deixa preso na sua Mira. Causa 150% do ATQ e gera 1 Mira a mais.'
    ),
    'path_art.vigia.atirador.rajada_controlada': (
        'Você dispara três vezes no mesmo ritmo, sem perder a linha. Cada flecha cai perto '
        'da anterior. Acerta 3 vezes, causando 52% do ATQ em cada disparo.'
    ),
    'path_art.vigia.atirador.disparo_terminal': (
        'Você espera o alvo estar todo marcado e dá o tiro que encerra a caçada. Com a '
        'Mira cheia, o disparo tem mais chance de crítico e consome as marcas. Causa 195% '
        'do ATQ. Com 4 ou mais Miras no alvo, ganha +15% de Crítico e consome 4 Miras '
        'depois do disparo.'
    ),
    'path_art.vigia.rastreador.flecha_serrilhada': (
        'Você solta uma flecha de lâmina dentada que rasga ao entrar e ao sair. O inimigo '
        'começa a sangrar. Causa 110% do ATQ e aplica Sangramento.'
    ),
    'path_art.vigia.rastreador.laco_de_caca': (
        'Você acerta as pernas da presa com um disparo baixo e certeiro. Ela fica bem mais '
        'lenta por alguns turnos. Causa 100% do ATQ e aplica −20% AGI por 2 turnos.'
    ),
    'path_art.vigia.rastreador.chuva_de_rastros': (
        'Você dispara sobre o caminho que os inimigos vão pisar. As flechas caem sobre '
        'todos eles. Causa 85% do ATQ em todos os inimigos.'
    ),
    'path_art.vigia.rastreador.predacao_persistente': (
        'Você segue a presa ferida até ela não ter para onde ir. Cada mal diferente que '
        'ela carrega deixa o disparo mais forte. Causa 155% do ATQ, com +8% de potência '
        'para cada tipo diferente de DoT ou Debuff no alvo, até +16%.'
    ),
    'class_art.tecelao.fio_cortante': (
        'Você puxa um fio invisível da trama e o estica como uma lâmina contra o inimigo. '
        'O corte prepara a Trama, ou a consome se ela já estiver pronta. Causa 140% do ATQ '
        'e prepara a Trama, ou a consome se ela já estiver pronta.'
    ),
    'class_art.tecelao.chama_tecida': (
        'Você trança faíscas num fio de fogo e o prende ao inimigo. Ele começa a queimar, '
        'e a Trama é preparada ou consumida. Causa 105% do ATQ, aplica Queimadura e prepara '
        'ou consome a Trama.'
    ),
    'class_art.tecelao.ruptura_da_trama': (
        'Você rasga a trama ao redor e o rasgo atinge todos os inimigos de uma vez. A '
        'Trama é preparada ou consumida. Causa 96% do ATQ em todos os inimigos, ou 144% '
        'se houver um só, e prepara ou consome a Trama.'
    ),
    'class_art.tecelao.veu_entrelacado': (
        'Você costura fios no ar à sua frente até formarem um véu firme. A barreira '
        'protege você, e a Trama é preparada ou consumida. Cria em você uma Barreira de '
        '90% do ATQ por 2 turnos e prepara ou consome a Trama.'
    ),
    'class_art.tecelao.geada_tecida': (
        'Você tece um fio de frio e o enrola nas pernas do inimigo. Ele fica mais lento '
        'por alguns turnos, e a Trama é preparada ou consumida. Causa 125% do ATQ, aplica '
        '−20% AGI por 2 turnos e prepara ou consome a Trama.'
    ),
    'class_art.tecelao.surto_do_veu': (
        'Você puxa a trama inteira de uma vez e a solta contra um único inimigo. O golpe é '
        'forte, e a Trama é preparada ou consumida. Causa 165% do ATQ e prepara ou consome '
        'a Trama.'
    ),
    'path_art.tecelao.conjurador.estilhaco_do_veu': (
        'Você quebra um pedaço do Véu e o arremessa como vidro afiado. O estilhaço atinge '
        'um inimigo com força. Causa 160% do ATQ.'
    ),
    'path_art.tecelao.conjurador.incendio_trancado': (
        'Você espalha fios de fogo pelo chão e os fecha sobre os inimigos. Todos são '
        'atingidos e começam a queimar. Causa 90% do ATQ em todos os inimigos e aplica '
        'Queimadura.'
    ),
    'path_art.tecelao.conjurador.convergencia_arcana': (
        'Você reúne três correntes de energia e as solta em sequência contra o mesmo alvo. '
        'São três golpes seguidos. Acerta 3 vezes, causando 57% do ATQ em cada golpe.'
    ),
    'path_art.tecelao.conjurador.rasgo_conjurado': (
        'Você abre um rasgo no ar e deixa passar a força que vive do outro lado. Ela '
        'atinge todos os inimigos de uma vez. Causa 140% do ATQ em todos os inimigos.'
    ),
    'path_art.tecelao.runico.runa_de_guarda': (
        'Você traça uma runa de proteção no ar e a prende a você ou a um aliado. Ela se '
        'torna uma barreira firme contra os próximos golpes. Cria em você ou em um aliado '
        'uma Barreira de 105% do ATQ por 2 turnos.'
    ),
    'path_art.tecelao.runico.runa_de_ruptura': (
        'Você grava uma runa de quebra no inimigo com um golpe. A defesa dele cede por '
        'alguns turnos. Causa 110% do ATQ e aplica −10% DEF por 2 turnos.'
    ),
    'path_art.tecelao.runico.runa_de_retorno': (
        'Você desenha uma runa que puxa de volta o que foi perdido. Ela cura você ou um '
        'aliado. Cura você ou um aliado em 70% do ATQ.'
    ),
    'path_art.tecelao.runico.circulo_runico': (
        'Você fecha um círculo de runas ao redor do grupo inteiro. Uma barreira cobre '
        'todos os aliados. Cria em todos os aliados uma Barreira de 60% do ATQ por 2 '
        'turnos.'
    ),
    'class_art.oraculo.sinal_funesto': (
        'Você aponta para o inimigo e diz em voz baixa o que vai acontecer com ele. O '
        'golpe acerta, e o medo deixa os ataques dele mais fracos por alguns turnos. Causa '
        '125% do ATQ e aplica −8% ATQ por 2 turnos.'
    ),
    'class_art.oraculo.vislumbre': (
        'Você vê o próximo movimento um instante antes de ele acontecer e avisa. Você ou '
        'um aliado fica mais ágil por alguns turnos. Concede a você ou a um aliado +10% '
        'AGI por 2 turnos.'
    ),
    'class_art.oraculo.ruina_predita': (
        'Você já viu este golpe acontecer antes, em sonho. Agora só falta repeti-lo, e ele '
        'acerta em cheio. Causa 140% do ATQ.'
    ),
    'class_art.oraculo.veu_premonitorio': (
        'Você ergue um véu feito do que ainda não aconteceu. A barreira protege você e '
        'enfraquece os males que tentarem atravessá-la. Cria em você uma Barreira de 70% '
        'do ATQ por 2 turnos. Enquanto ela durar, os Debuffs que você receber ficam 10% '
        'mais fracos.'
    ),
    'class_art.oraculo.augurio_favoravel': (
        'Você lê um bom sinal no ar e o entrega a quem precisa. Você ou um aliado ataca '
        'com mais força por alguns turnos. Concede a você ou a um aliado +10% ATQ por 2 '
        'turnos.'
    ),
    'class_art.oraculo.selo_da_queda': (
        'Você marca o inimigo com o selo de quem vai cair. O golpe acerta, e a defesa dele '
        'cede por alguns turnos. Causa 120% do ATQ e aplica −10% DEF por 2 turnos.'
    ),
    'path_art.oraculo.agoureiro.mau_agouro': (
        'Você anuncia a desgraça do inimigo e ela começa a se cumprir. Os ataques dele '
        'enfraquecem, e a sua próxima Arte de Agoureiro fica mais forte. Causa 115% do ATQ '
        'e aplica −10% ATQ por 2 turnos. A sua próxima Arte de Agoureiro, em até 2 turnos, '
        'causa +20%.'
    ),
    'path_art.oraculo.agoureiro.destino_lento': (
        'Você prende os passos do inimigo ao destino que já viu para ele. Ele fica bem '
        'mais lento, e a sua próxima Arte de Agoureiro fica mais forte. Causa 90% do ATQ e '
        'aplica −18% AGI por 2 turnos. A sua próxima Arte de Agoureiro, em até 2 turnos, '
        'causa +20%.'
    ),
    'path_art.oraculo.agoureiro.condenacao': (
        'Você pronuncia a sentença sem levantar a voz. O golpe é leve, mas prepara a sua '
        'próxima Arte de Agoureiro para bater mais forte. Causa 100% do ATQ. A sua próxima '
        'Arte de Agoureiro, em até 2 turnos, causa +20%.'
    ),
    'path_art.oraculo.agoureiro.eclipse_previsto': (
        'Você apaga a luz que ainda restava ao inimigo. O golpe é pesado e, se consumir um '
        'Presságio Ofensivo, o inimigo passa a receber menos cura por alguns turnos. Causa '
        '170% do ATQ. Se consumir o Presságio Ofensivo do alvo, aplica −15% de Cura '
        'recebida por 2 turnos. A sua próxima Arte de Agoureiro, em até 2 turnos, causa '
        '+20%.'
    ),
    'path_art.oraculo.invocador.lobo': (
        'Você chama o lobo dos sonhos e ele salta sobre o inimigo. A mordida acerta em '
        'cheio. Causa 145% do ATQ.'
    ),
    'path_art.oraculo.invocador.coruja': (
        'Você chama a coruja, que desce em silêncio e acerta as costas do inimigo. Ele '
        'fica mais lento por alguns turnos. Causa 105% do ATQ e aplica −15% AGI por 2 '
        'turnos.'
    ),
    'path_art.oraculo.invocador.urso': (
        'Você chama o urso, que se ergue à sua frente como um muro de pelo e osso. Ele '
        'protege você com uma barreira. Cria em você uma Barreira de 100% do ATQ por 2 '
        'turnos.'
    ),
    'path_art.oraculo.invocador.triade_encarnada': (
        'Você chama de volta a última fera que respondeu ao seu chamado, agora inteira e '
        'mais forte. O lobo morde com fúria, a coruja fere e prende os passos, ou o urso '
        'protege com uma barreira maior. Repete a última fera chamada, mais forte. O Lobo '
        'causa 155% do ATQ; a Coruja causa 95% do ATQ e aplica −20% AGI por 2 turnos; o '
        'Urso cria uma Barreira de 120% do ATQ por 2 turnos.'
    ),
    'class_art.luminar.fulgor': (
        'Você ergue a mão e um clarão corta o ar até o inimigo. A luz fere como lâmina. '
        'Causa 130% do ATQ.'
    ),
    'class_art.luminar.renovacao': (
        'Você toca a ferida e a luz a fecha devagar. Você ou um aliado recupera vida. Cura '
        'você ou um aliado em 85% do ATQ.'
    ),
    'class_art.luminar.egide_solar': (
        'Você ergue um escudo de luz quente sobre você ou um aliado. Ele segura os '
        'próximos golpes. Cria em você ou em um aliado uma Barreira de 90% do ATQ por 2 '
        'turnos.'
    ),
    'class_art.luminar.julgamento': (
        'Você aponta e a luz desce como sentença sobre o inimigo. O golpe é forte, e por '
        'alguns turnos ele recebe menos cura. Causa 150% do ATQ e aplica −15% de Cura '
        'recebida por 2 turnos.'
    ),
    'class_art.luminar.luz_restauradora': (
        'Você derrama luz sobre a ferida até ela fechar. Você ou um aliado recupera vida e '
        'ganha uma barreira leve. Cura você ou um aliado em 70% do ATQ e cria uma Barreira '
        'de 35% do ATQ por 2 turnos.'
    ),
    'class_art.luminar.explosao_solar': (
        'Você deixa a luz explodir de dentro para fora. Todos os inimigos são atingidos. '
        'Causa 100% do ATQ em todos os inimigos.'
    ),
    'path_art.luminar.guardiao.cura_solar': (
        'Você chama o sol para dentro da ferida. Você ou um aliado recupera bastante vida. '
        'Cura você ou um aliado em 100% do ATQ.'
    ),
    'path_art.luminar.guardiao.egide_compartilhada': (
        'Você divide a sua égide em dois escudos de luz. As duas barreiras seguram os '
        'golpes que viriam a seguir. Cria duas Barreiras por 2 turnos, uma de 90% do ATQ '
        'no aliado escolhido e outra de 45% do ATQ em você.'
    ),
    'path_art.luminar.guardiao.purgacao_luminosa': (
        'Você queima com luz o que corrompe o corpo. Você ou um aliado recupera vida. Cura '
        'você ou um aliado em 65% do ATQ.'
    ),
    'path_art.luminar.guardiao.aurora_guardia': (
        'Você chama uma aurora sobre o grupo inteiro. Todos os aliados recuperam vida. '
        'Cura todos os aliados em 55% do ATQ.'
    ),
    'path_art.luminar.inquisidor.lanca_de_luz': (
        'Você condensa a luz numa lança e a arremessa. Ela atravessa o inimigo com força. '
        'Causa 155% do ATQ.'
    ),
    'path_art.luminar.inquisidor.selo_da_penitencia': (
        'Você marca o inimigo com o selo da penitência. O golpe acerta, e por alguns '
        'turnos ele recebe bem menos cura. Causa 145% do ATQ e aplica −20% de Cura '
        'recebida por 2 turnos.'
    ),
    'path_art.luminar.inquisidor.purga_ardente': (
        'Você deixa a luz arder sobre o inimigo até não restar sombra. O golpe é pesado e '
        'sem piedade. Causa 140% do ATQ.'
    ),
    'path_art.luminar.inquisidor.veredito': (
        'Você pronuncia o veredito e desce a luz inteira de uma vez. Contra um inimigo já '
        'enfraquecido, o golpe tem mais chance de crítico. Causa 190% do ATQ. Contra alvo '
        'com Debuff, ganha +10% de Crítico.'
    ),
}
