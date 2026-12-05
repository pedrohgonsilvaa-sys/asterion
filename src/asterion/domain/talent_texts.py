"""Textos de apresentação dos Talentos (ASTERION_TALENTOS_FLUXO_E_ESPECIFICACAO_COMPLETA §6).

Efeito, emoji e descrição são só apresentação; a mecânica fica em ``talents.py``.
Fase C1 (2026-12-03): a descrição termina dizendo o que o Talento faz, e cada Talento
tem um emoji próprio (lista, detalhe, botões e Doutrinas).
"""

TALENT_TEXTS: dict[str, tuple[str, str]] = {
    'talent.sentinela.aco_desperto': (
        '+1% ATQ',
        (
            'A experiência de combate desperta uma força que já estava presente no corpo. '
            'O Sentinela transforma firmeza e presença em golpes mais seguros e pesados. '
            'Concede +1% ATQ.'
        ),
    ),
    'talent.sentinela.carne_de_pedra': (
        '+1% HP',
        (
            'O Sentinela aprende a suportar o impacto sem ceder. Cada confronto endurece o '
            'corpo e torna mais difícil derrubá-lo. Concede +1% HP.'
        ),
    ),
    'talent.sentinela.ritmo_de_guarda': (
        'Retaliação → +5% AGI até o fim do próximo turno',
        (
            'Depois de receber um impacto e responder a ele, o Sentinela encontra um ritmo '
            'próprio. A guarda passa a conduzir o próximo movimento. Ao usar a Retaliação, '
            'você ganha +5% AGI até o fim do próximo turno.'
        ),
    ),
    'talent.sentinela.ponta_revidada': (
        'ação com Retaliação → +4% PER',
        (
            'Quando o adversário abre uma brecha ao atacar, o Sentinela responde no '
            'instante em que a defesa se transforma em oportunidade. Ações feitas com '
            'Retaliação ganham +4% de Precisão.'
        ),
    ),
    'talent.sentinela.placas_internas': (
        '+2% DEF',
        (
            'A proteção deixa de depender apenas da armadura visível. Postura, encaixe e '
            'experiência fazem o corpo absorver melhor aquilo que não pode evitar. Concede '
            '+2% DEF.'
        ),
    ),
    'talent.sentinela.guarda_preparada': (
        'após Defender reduzir Dano Direto, próxima Barreira em 2T recebe +6%',
        (
            'Uma defesa bem executada prepara o corpo para o impacto seguinte. O Sentinela '
            'transforma o tempo ganho ao se proteger em uma reserva de segurança. Quando '
            'Defender reduz um Dano Direto, a sua próxima Barreira, em até 2 turnos, fica '
            '6% mais forte.'
        ),
    ),
    'talent.sentinela.pressao_de_fissuras': (
        '+3% Dano Direto contra alvo com −DEF',
        (
            'O Sentinela reconhece quando uma defesa já começou a ceder. Nessas fissuras, '
            'cada golpe encontra menos resistência. Causa +3% de Dano Direto contra alvos '
            'com DEF reduzida.'
        ),
    ),
    'talent.sentinela.firme_sob_impacto': (
        'ação inimiga que remove ≥8% HP → +5% DEF 1T',
        (
            'Grandes impactos não fazem o Sentinela recuar. Quando um golpe realmente '
            'pesa, o corpo se fecha ainda mais para suportar o que vier depois. Quando uma '
            'ação inimiga tira 8% ou mais do seu HP, você ganha +5% DEF por 1 turno.'
        ),
    ),
    'talent.sentinela.retaliacao_persistente': (
        '+1T de duração da Retaliação, sem carga extra',
        (
            'Uma oportunidade de resposta não desaparece imediatamente. O Sentinela '
            'conserva a tensão da guarda até que o momento certo apareça. A Retaliação '
            'dura 1 turno a mais, sem carga extra.'
        ),
    ),
    'talent.sentinela.olho_de_combate': (
        '+2% CRIT',
        (
            'Depois de tantos confrontos, certos movimentos se tornam previsíveis. O '
            'Sentinela reconhece o instante em que um golpe pode encontrar um ponto '
            'decisivo. Concede +2% de Crítico.'
        ),
    ),
    'talent.sentinela.barreira_densa': (
        'Barreiras recebidas +5%',
        (
            'Quando uma proteção se forma ao redor do Sentinela, ela encontra uma base '
            'mais estável. O corpo sustenta a defesa em vez de simplesmente depender dela. '
            'As Barreiras que você recebe ficam 5% mais fortes.'
        ),
    ),
    'talent.sentinela.contrapeso': (
        'após Retaliação → +4% DEF 1T',
        (
            'Toda resposta deixa uma consequência. Ao devolver um golpe, o Sentinela '
            'reorganiza sua postura e permanece preparado para o próximo impacto. Depois '
            'de uma Retaliação, você ganha +4% DEF por 1 turno.'
        ),
    ),
    'talent.sentinela.ponta_penetrante': (
        '+2% PER',
        (
            'A força deixa de ser suficiente. O Sentinela direciona cada ataque para o '
            'ponto em que a defesa oferece menor resistência. Concede +2% de Precisão.'
        ),
    ),
    'talent.sentinela.postura_de_ferro': (
        'Defender +2%',
        (
            'Defender-se torna-se um ato consciente, não uma reação desesperada. A postura '
            'permanece firme mesmo quando o combate tenta quebrá-la. Defender fica 2% mais '
            'eficaz.'
        ),
    ),
    'talent.sentinela.vigilia': (
        'primeira vez ≤50% HP → recebe 1 Retaliação',
        (
            'Quando o perigo realmente se aproxima, os sentidos do Sentinela se aguçam. O '
            'momento em que muitos recuariam se torna uma oportunidade de resposta. Na '
            'primeira vez que o seu HP cai para 50% ou menos, você recebe 1 Retaliação.'
        ),
    ),
    'talent.sentinela.punicao_final': (
        '+4% Dano Direto contra alvo ≤40% HP',
        (
            'O Sentinela reconhece quando uma luta está chegando ao fim. Quando o '
            'adversário perde terreno, cada golpe passa a carregar o peso de uma decisão. '
            'Causa +4% de Dano Direto contra alvos com HP em 40% ou menos.'
        ),
    ),
    'talent.sentinela.persistencia': (
        'próprio HP ≤35% → +7% DEF',
        (
            'Mesmo ferido, o Sentinela permanece de pé. A proximidade da derrota desperta '
            'uma resistência que não existia no início do combate. Com o seu HP em 35% ou '
            'menos, você ganha +7% DEF.'
        ),
    ),
    'talent.sentinela.guarda_integra': (
        (
            'após Defender, próximo Debuff numérico removível antes do próximo turno tem '
            'magnitude −10%'
        ),
        (
            'Uma guarda perfeita não protege apenas contra o golpe. Ela preserva o corpo '
            'contra aquilo que tenta permanecer depois dele. Depois de Defender, o próximo '
            'Debuff numérico removível que você receber antes do seu turno fica 10% mais '
            'fraco.'
        ),
    ),
    'talent.errante.fio_afiado': (
        '+1% ATQ',
        (
            'Um golpe mais limpo, mais direto e preciso. O Errante transforma pequenos '
            'espaços de abertura em ataques que encontram o alvo com maior eficiência. '
            'Concede +1% ATQ.'
        ),
    ),
    'talent.errante.passo_prudente': (
        '+1% HP',
        (
            'O Errante aprende a preservar o corpo e avançar sem se expor além do '
            'necessário. Concede +1% HP.'
        ),
    ),
    'talent.errante.instinto_rapido': (
        '+3% AGI',
        (
            'Movimentos rápidos e respostas imediatas permitem ao Errante agir antes que a '
            'situação se feche. Concede +3% AGI.'
        ),
    ),
    'talent.errante.brecha_exposta': (
        'ação com Oportunismo → +4% PER',
        (
            'Quando uma abertura surge, o Errante sabe exatamente onde pressionar para '
            'transformá-la em vantagem. Ações feitas com Oportunismo ganham +4% de '
            'Precisão.'
        ),
    ),
    'talent.errante.reflexo': (
        '+1% Esquiva',
        (
            'O corpo reage antes do pensamento, desviando de golpes que pareciam '
            'inevitáveis. Concede +1% de Esquiva.'
        ),
    ),
    'talent.errante.sangue_frio': (
        'Esquiva bem-sucedida → próximo Dano Direto em 2T recebe +5% CRIT',
        (
            'Depois de escapar de um golpe, o Errante mantém a calma e encontra uma '
            'oportunidade para contra-atacar. Depois de uma Esquiva, o seu próximo Dano '
            'Direto, em até 2 turnos, ganha +5% de Crítico.'
        ),
    ),
    'talent.errante.precisao_cruel': (
        '+2% CRIT',
        (
            'Ataques contra pontos vulneráveis tornam-se ainda mais perigosos quando '
            'executados sem hesitação. Concede +2% de Crítico.'
        ),
    ),
    'talent.errante.couro_leve': (
        '+2% DEF',
        (
            'Equipamento e postura são ajustados para resistir ao impacto sem comprometer '
            'a mobilidade. Concede +2% DEF.'
        ),
    ),
    'talent.errante.passos_da_sombra': (
        'ao aplicar efeito negativo → +5% AGI até próximo turno',
        (
            'Ao enfraquecer o inimigo, o Errante aproveita a confusão para desaparecer da '
            'linha de resposta. Ao aplicar um efeito negativo, você ganha +5% AGI até o '
            'próximo turno.'
        ),
    ),
    'talent.errante.oportunismo_ampliado': (
        'Oportunismo +8% → +10%',
        (
            'Uma abertura pequena pode se transformar em uma vantagem decisiva para quem '
            'sabe esperar o momento certo. O bônus do Oportunismo sobe de 8% para 10%.'
        ),
    ),
    'talent.errante.sobrevivencia': (
        'próprio HP ≤40% → +5% DEF',
        (
            'Quando a luta se torna perigosa, cada movimento passa a ser guiado pela '
            'necessidade de permanecer de pé. Com o seu HP em 40% ou menos, você ganha +5% '
            'DEF.'
        ),
    ),
    'talent.errante.desvio_ofensivo': (
        'após Esquiva → próximo Dano Direto +4% PER',
        (
            'Um desvio bem executado não encerra o movimento: ele cria a abertura para o '
            'próximo golpe. Depois de uma Esquiva, o seu próximo Dano Direto ganha +4% de '
            'Precisão.'
        ),
    ),
    'talent.errante.fio_perfurante': (
        '+2% PER',
        (
            'O Errante concentra força e precisão em pontos onde a defesa oferece menor '
            'resistência. Concede +2% de Precisão.'
        ),
    ),
    'talent.errante.pele_endurecida': (
        '−8% dano de DoT',
        (
            'A experiência torna o corpo mais preparado para suportar os efeitos '
            'persistentes deixados pelo combate. Você recebe 8% menos dano de DoT.'
        ),
    ),
    'talent.errante.ritmo_predatorio': (
        'após Oportunismo → +5% AGI no próximo turno',
        (
            'Depois de encontrar uma oportunidade, o Errante acelera o ritmo e não permite '
            'que o alvo recupere o controle. Depois de usar o Oportunismo, você ganha +5% '
            'AGI no próximo turno.'
        ),
    ),
    'talent.errante.fim_proximo': (
        '+4% Dano Direto contra alvo ≤35% HP',
        (
            'Quando o inimigo já está enfraquecido, o Errante sabe exatamente quando '
            'transformar vantagem em desfecho. Causa +4% de Dano Direto contra alvos com '
            'HP em 35% ou menos.'
        ),
    ),
    'talent.errante.primeiro_desvio': (
        'primeiro Dano Direto recebido no combate −8%',
        (
            'O primeiro golpe de uma batalha raramente encontra o Errante desprevenido. O '
            'primeiro Dano Direto que você recebe no combate fica 8% menor.'
        ),
    ),
    'talent.errante.instinto_de_fuga': (
        'primeira vez ≤30% HP → +10% Esquiva até próximo turno',
        (
            'Quando a situação chega ao limite, o instinto assume o controle e transforma '
            'perigo em distância. Na primeira vez que o seu HP cai para 30% ou menos, você '
            'ganha +10% de Esquiva até o próximo turno.'
        ),
    ),
    'talent.vigia.mao_firme': (
        '+1% ATQ',
        (
            'O Vigia mantém a mão estável mesmo quando o campo de batalha se move ao '
            'redor. A precisão começa antes mesmo do disparo. Concede +1% ATQ.'
        ),
    ),
    'talent.vigia.sobrevivente_das_trilhas': (
        '+1% HP',
        (
            'Longas jornadas ensinam o Vigia a suportar frio, cansaço e terreno hostil sem '
            'perder a capacidade de continuar avançando. Concede +1% HP.'
        ),
    ),
    'talent.vigia.passo_do_cacador': (
        '+3% AGI',
        (
            'O Vigia se move como quem conhece o terreno antes de pisar nele, economizando '
            'movimentos e mantendo distância quando necessário. Concede +3% AGI.'
        ),
    ),
    'talent.vigia.olho_afiado': (
        '+2% CRIT',
        (
            'Um instante de observação basta para encontrar uma falha que outros não '
            'percebem. Concede +2% de Crítico.'
        ),
    ),
    'talent.vigia.postura_vigilante': (
        '+2% DEF',
        (
            'Mesmo enquanto observa, o Vigia permanece pronto para o impacto. A atenção '
            'nunca significa descuido. Concede +2% DEF.'
        ),
    ),
    'talent.vigia.mira_estavel': (
        'Mira +1T',
        (
            'Uma vez encontrado o alvo, o Vigia mantém a leitura por mais tempo, esperando '
            'o momento em que o disparo será decisivo. A Mira dura 1 turno a mais.'
        ),
    ),
    'talent.vigia.perfuracao_calculada': (
        '+2% PER',
        (
            'O Vigia não dispara contra a armadura; dispara contra o ponto onde ela deixa '
            'de proteger. Concede +2% de Precisão.'
        ),
    ),
    'talent.vigia.antecipacao': (
        'primeiro Dano Direto recebido −7%',
        (
            'A observação começa antes do confronto. O primeiro movimento hostil raramente '
            'surpreende quem já estava esperando por ele. O primeiro Dano Direto que você '
            'recebe fica 7% menor.'
        ),
    ),
    'talent.vigia.aquisicao_rapida': (
        'primeiro Dano Direto contra alvo sem Mira gera 1 Mira extra, 1×/alvo/combate',
        (
            'O primeiro contato com um alvo fornece ao Vigia uma quantidade incomum de '
            'informação. Um único disparo pode revelar mais do que parece. O primeiro Dano '
            'Direto contra um alvo sem Mira gera 1 Mira extra, uma vez por alvo em cada '
            'combate.'
        ),
    ),
    'talent.vigia.alvo_exposto': (
        'com ≥2 Mira → +3% Dano Direto',
        (
            'Quanto mais o Vigia compreende um alvo, menos espaço resta para esconder seus '
            'pontos vulneráveis. Com 2 ou mais Miras no alvo, você causa +3% de Dano '
            'Direto.'
        ),
    ),
    'talent.vigia.recuo_instintivo': (
        'primeira vez ≤40% HP → +8% DEF 1T',
        (
            'Quando o perigo alcança o Vigia, o corpo recua antes que a mente precise '
            'ordenar. A distância conquistada permite reorganizar a defesa. Na primeira '
            'vez que o seu HP cai para 40% ou menos, você ganha +8% DEF por 1 turno.'
        ),
    ),
    'talent.vigia.visao_persistente': (
        'ao trocar de alvo, preserva 1 Mira no anterior por 1T',
        (
            'Uma observação não desaparece simplesmente porque o olhar mudou. O Vigia '
            'conserva parte da leitura enquanto procura uma nova ameaça. Ao trocar de '
            'alvo, 1 Mira fica no alvo anterior por mais 1 turno.'
        ),
    ),
    'talent.vigia.ponto_fraco': (
        'com ≥3 Mira → +2% CRIT',
        (
            'Depois de observar o suficiente, o Vigia deixa de procurar uma abertura e '
            'passa a saber onde ela está. Com 3 ou mais Miras no alvo, você ganha +2% de '
            'Crítico.'
        ),
    ),
    'talent.vigia.couro_de_campo': (
        '−8% dano de DoT',
        (
            'A vida nas trilhas ensinou o Vigia a reconhecer e suportar os efeitos '
            'persistentes que o terreno e os inimigos deixam no corpo. Você recebe 8% '
            'menos dano de DoT.'
        ),
    ),
    'talent.vigia.leitura_de_movimento': (
        'ao aplicar −AGI → +5% AGI 1T',
        (
            'Ao reduzir a mobilidade de um inimigo, o Vigia entende melhor o ritmo do '
            'confronto e usa essa leitura para se mover antes dele. Ao reduzir a AGI de um '
            'inimigo, você ganha +5% AGI por 1 turno.'
        ),
    ),
    'talent.vigia.disparo_implacavel': (
        '+4% Dano Direto contra alvo ≤35% HP',
        (
            'Quando o alvo já está enfraquecido, o Vigia não desperdiça o momento. O '
            'disparo final nasce de toda a observação acumulada. Causa +4% de Dano Direto '
            'contra alvos com HP em 35% ou menos.'
        ),
    ),
    'talent.vigia.ultimo_horizonte': (
        'próprio HP ≤35% → +6% DEF',
        (
            'Mesmo cercado e ferido, o Vigia procura o espaço necessário para continuar de '
            'pé e manter a visão do campo. Com o seu HP em 35% ou menos, você ganha +6% '
            'DEF.'
        ),
    ),
    'talent.vigia.cacada_metodica': (
        'ao atingir alvo em Mira máxima → próximo Dano Direto em 2T recebe +3% PER',
        (
            'Quando todas as pistas apontam para o mesmo ponto, o Vigia transforma '
            'observação em uma execução precisa. Ao acertar um alvo com a Mira no máximo, '
            'o seu próximo Dano Direto, em até 2 turnos, ganha +3% de Precisão.'
        ),
    ),
    'talent.tecelao.fio_potente': (
        '+1% ATQ',
        (
            'O Tecelão tensiona a Trama até que sua força se manifeste no momento certo, '
            'fazendo cada ação carregar mais intenção. Concede +1% ATQ.'
        ),
    ),
    'talent.tecelao.trama_vital': (
        '+1% HP',
        (
            'O corpo encontra estabilidade ao permanecer ligado àquilo que o cerca. O '
            'Tecelão aprende a não deixar que a tensão o desfaça. Concede +1% HP.'
        ),
    ),
    'talent.tecelao.passo_entre_fios': (
        '+3% AGI',
        (
            'Mover-se entre forças invisíveis exige precisão. O Tecelão atravessa os '
            'espaços da batalha sem romper a própria concentração. Concede +3% AGI.'
        ),
    ),
    'talent.tecelao.fenda_precisa': (
        '+2% CRIT',
        (
            'A Trama revela pequenas irregularidades no instante certo. O Tecelão '
            'transforma essas falhas em pontos de ruptura. Concede +2% de Crítico.'
        ),
    ),
    'talent.tecelao.veu_denso': (
        '+2% DEF',
        (
            'Camadas de proteção se sobrepõem até formar uma defesa difícil de atravessar. '
            'Concede +2% DEF.'
        ),
    ),
    'talent.tecelao.trama_duradoura': (
        'janela de consumo 2 → 3T',
        (
            'Nem toda tensão precisa ser resolvida imediatamente. O Tecelão conserva uma '
            'trama preparada sem perder seu controle. A Trama Encadeada fica pronta por 3 '
            'turnos, em vez de 2.'
        ),
    ),
    'talent.tecelao.fio_perfurante': (
        '+2% PER',
        (
            'Um fio bem colocado pode atravessar uma estrutura inteira. O Tecelão '
            'direciona sua força para o ponto exato de menor resistência. Concede +2% de '
            'Precisão.'
        ),
    ),
    'talent.tecelao.protecao_tecida': (
        'Barreiras recebidas +5%',
        (
            'Uma Barreira bem construída não é apenas uma camada. Ela se ajusta ao corpo e '
            'absorve melhor aquilo que tenta atravessá-la. As Barreiras que você recebe '
            'ficam 5% mais fortes.'
        ),
    ),
    'talent.tecelao.alternancia_fluida': (
        'consumir Trama → +5% AGI 1T',
        (
            'Trocar tensão por movimento se torna natural. O Tecelão deixa uma ação '
            'alimentar imediatamente a próxima. Ao consumir a Trama, você ganha +5% AGI '
            'por 1 turno.'
        ),
    ),
    'talent.tecelao.trama_agressiva': (
        'Trama consumida por dano → +2% potência',
        (
            'Quando a Trama é convertida em força ofensiva, o Tecelão extrai dela uma '
            'intensidade maior sem perder o controle. Quando um golpe de dano consome a '
            'Trama, ele ganha +2% de potência.'
        ),
    ),
    'talent.tecelao.reforco_do_veu': (
        'enquanto Barreira → +5% DEF',
        (
            'A presença de uma proteção permite ao Tecelão trabalhar com mais segurança, '
            'reforçando a estrutura enquanto ela permanece intacta. Enquanto você tiver '
            'uma Barreira, ganha +5% DEF.'
        ),
    ),
    'talent.tecelao.fio_persistente': (
        'primeira Trama que expira sem uso renova 1T',
        (
            'Uma tensão que parecia perdida pode ser recuperada. O Tecelão agarra o último '
            'instante antes que o fio desapareça. A primeira Trama que expirar sem uso se '
            'renova por mais 1 turno.'
        ),
    ),
    'talent.tecelao.ruptura_profunda': (
        'Dano Direto contra alvo com DoT +3%',
        (
            'Quando uma ferida continua aberta, a Trama encontra mais caminhos para '
            'aprofundá-la. Causa +3% de Dano Direto contra alvos com DoT.'
        ),
    ),
    'talent.tecelao.tecelagem_defensiva': (
        'primeira Barreira própria no combate +10%',
        (
            'A primeira grande proteção estabelece o padrão para o restante do confronto. '
            'O Tecelão prepara a estrutura antes que a pressão aumente. A primeira '
            'Barreira que você cria no combate fica 10% mais forte.'
        ),
    ),
    'talent.tecelao.eco_de_alternancia': (
        'consumir Trama com Arte diferente → próxima ofensiva em 2T recebe +3% PER',
        (
            'A mudança entre técnicas deixa um eco na Trama. O Tecelão aproveita essa '
            'transição para tornar a próxima ofensiva mais precisa. Ao consumir a Trama '
            'com uma Arte diferente da que a preparou, a sua próxima Arte ofensiva, em até '
            '2 turnos, ganha +3% de Precisão.'
        ),
    ),
    'talent.tecelao.sobrecarga_controlada': (
        '+4% potência quando dano consome Trama contra alvo ≤40% HP',
        (
            'Quando o inimigo já está próximo do limite, o Tecelão concentra a tensão '
            'restante em uma descarga cuidadosamente controlada. Quando um golpe de dano '
            'consome a Trama contra alvo com HP em 40% ou menos, ele ganha +4% de '
            'potência.'
        ),
    ),
    'talent.tecelao.veu_de_emergencia': (
        'primeira vez ≤30% HP → Barreira 6% HP 1T',
        (
            'Quando toda margem desaparece, a Trama responde antes que o corpo seja '
            'vencido. Na primeira vez que o seu HP cai para 30% ou menos, você recebe uma '
            'Barreira de 6% do HP por 1 turno.'
        ),
    ),
    'talent.tecelao.trama_precisa': (
        'ofensiva consumida +2% CRIT; Cura/Barreira consumida +2% potência',
        (
            'O Tecelão reconhece o destino de cada fio e ajusta sua tensão conforme aquilo '
            'que precisa ser realizado. Ao consumir a Trama, Artes ofensivas ganham +2% de '
            'Crítico, e Curas e Barreiras ganham +2% de potência.'
        ),
    ),
    'talent.oraculo.visao_cruel': (
        '+1% ATQ',
        (
            'O Oráculo aprende a enxergar não apenas aquilo que está diante dos olhos, mas '
            'o instante em que uma possibilidade se torna inevitável. Concede +1% ATQ.'
        ),
    ),
    'talent.oraculo.pressentimento_vital': (
        '+1% HP',
        (
            'Há momentos em que o corpo recua antes do perigo chegar. O Oráculo aprende a '
            'confiar nesse aviso silencioso. Concede +1% HP.'
        ),
    ),
    'talent.oraculo.passos_do_destino': (
        '+3% AGI',
        (
            'O Oráculo parece se mover um instante antes da decisão acontecer, como se já '
            'tivesse percebido o caminho que o combate tomaria. Concede +3% AGI.'
        ),
    ),
    'talent.oraculo.pressagio_cortante': (
        'ofensiva que consome Presságio +2% PER',
        (
            'Um sinal corretamente interpretado pode transformar uma previsão em um golpe '
            'inevitável. Artes ofensivas que consomem um Presságio ganham +2% de Precisão.'
        ),
    ),
    'talent.oraculo.veu_cauteloso': (
        '+2% DEF',
        (
            'O Oráculo envolve o próprio corpo com uma cautela que nasce daquilo que ainda '
            'não aconteceu. Concede +2% DEF.'
        ),
    ),
    'talent.oraculo.sinal_persistente': (
        'Presságio +1T',
        (
            'Nem todo presságio desaparece quando o momento passa. Alguns sinais '
            'permanecem tempo suficiente para revelar seu verdadeiro significado. O '
            'Presságio dura 1 turno a mais.'
        ),
    ),
    'talent.oraculo.destino_exposto': (
        '+2% CRIT',
        (
            'Quando o caminho provável de um inimigo se torna claro, o Oráculo sabe '
            'exatamente onde intervir. Concede +2% de Crítico.'
        ),
    ),
    'talent.oraculo.antevisao_defensiva': (
        'enquanto Barreira → +5% DEF',
        (
            'Uma proteção ganha força quando o Oráculo já conhece o perigo que está por '
            'vir. Enquanto você tiver uma Barreira, ganha +5% DEF.'
        ),
    ),
    'talent.oraculo.leitura_dos_sinais': (
        'ao aplicar Presságio em inimigo → +5% AGI 1T',
        (
            'Cada sinal deixado no inimigo fornece ao Oráculo uma nova leitura do campo de '
            'batalha. Ao aplicar um Presságio em um inimigo, você ganha +5% AGI por 1 '
            'turno.'
        ),
    ),
    'talent.oraculo.profecia_dolorosa': (
        'ofensiva que consome Presságio +2% potência',
        (
            'Alguns futuros são difíceis de evitar. Quando o Oráculo decide revelá-los '
            'através de um ataque, a previsão ganha peso sobre o alvo. Artes ofensivas que '
            'consomem um Presságio ganham +2% de potência.'
        ),
    ),
    'talent.oraculo.destino_adiado': (
        'primeiro Dano Direto recebido −7%',
        (
            'Nem todo acontecimento precisa acontecer quando parece inevitável. O Oráculo '
            'encontra um instante para adiar aquilo que deveria atingi-lo. O primeiro Dano '
            'Direto que você recebe fica 7% menor.'
        ),
    ),
    'talent.oraculo.pressagio_flexivel': (
        'primeiro Presságio que expira sem uso renova 1T',
        (
            'Um sinal perdido pode voltar a aparecer. O Oráculo aprende que uma previsão '
            'ignorada nem sempre deixa de ter importância. O primeiro Presságio que '
            'expirar sem uso se renova por mais 1 turno.'
        ),
    ),
    'talent.oraculo.fraqueza_prevista': (
        '+3% Dano Direto contra alvo com Debuff',
        (
            'Quando um inimigo já carrega sinais de sua própria ruína, o Oráculo reconhece '
            'a fraqueza antes que ela se manifeste completamente. Causa +3% de Dano Direto '
            'contra alvos com Debuff.'
        ),
    ),
    'talent.oraculo.mente_velada': (
        'magnitude de Debuff numérico removível recebido −6%',
        (
            'Nem toda influência consegue alcançar uma mente que aprendeu a desconfiar até '
            'das próprias certezas. Os Debuffs numéricos removíveis que você recebe ficam '
            '6% mais fracos.'
        ),
    ),
    'talent.oraculo.sequencia_profetica': (
        'consumir Presságio → +3% AGI 1T',
        (
            'Uma previsão conduz naturalmente à próxima. O Oráculo se move entre esses '
            'sinais como quem segue uma sequência já conhecida. Ao consumir um Presságio, '
            'você ganha +3% AGI por 1 turno.'
        ),
    ),
    'talent.oraculo.fim_anunciado': (
        '+4% Dano Direto contra alvo ≤35% HP',
        (
            'Quando o fim já pode ser percebido, o Oráculo não precisa esperar que ele '
            'aconteça. Basta reconhecer o momento. Causa +4% de Dano Direto contra alvos '
            'com HP em 35% ou menos.'
        ),
    ),
    'talent.oraculo.ultima_visao': (
        'primeira vez ≤30% HP → Barreira 6% HP 1T',
        (
            'No limite, uma última possibilidade se revela. O Oráculo a transforma em '
            'proteção antes que o destino se feche. Na primeira vez que o seu HP cai para '
            '30% ou menos, você recebe uma Barreira de 6% do HP por 1 turno.'
        ),
    ),
    'talent.oraculo.sinais_convergentes': (
        'defensivo consumido +3% potência; ofensivo consumido +2% CRIT',
        (
            'Quando vários sinais apontam para o mesmo resultado, o Oráculo deixa de '
            'interpretar possibilidades isoladas e age sobre a convergência. Ao consumir '
            'um Presságio Defensivo, a Arte ganha +3% de potência; ao consumir um '
            'Presságio Ofensivo, ganha +2% de Crítico.'
        ),
    ),
    'talent.luminar.luz_incisiva': (
        '+1% ATQ',
        (
            'A luz do Luminar não serve apenas para iluminar. Ela revela o ponto em que um '
            'golpe pode atravessar a escuridão. Concede +1% ATQ.'
        ),
    ),
    'talent.luminar.vitalidade_solar': (
        '+1% HP',
        (
            'O Luminar preserva a própria força como uma brasa que precisa continuar acesa '
            'mesmo em meio à adversidade. Concede +1% HP.'
        ),
    ),
    'talent.luminar.clarao_agil': (
        '+3% AGI',
        (
            'Um movimento rápido pode mudar a posição de toda uma luta. O Luminar responde '
            'antes que a oportunidade desapareça. Concede +3% AGI.'
        ),
    ),
    'talent.luminar.julgamento_preciso': (
        'ofensiva fortalecida por Julgamento +2% CRIT',
        (
            'Quando o julgamento já foi pronunciado, o Luminar transforma a sentença em um '
            'golpe que encontra seu destino. Artes ofensivas fortalecidas pelo Julgamento '
            'ganham +2% de Crítico.'
        ),
    ),
    'talent.luminar.corpo_consagrado': (
        '+2% DEF',
        (
            'A disciplina do Luminar transforma o próprio corpo em um ponto de '
            'estabilidade diante do caos. Concede +2% DEF.'
        ),
    ),
    'talent.luminar.contraluz_persistente': (
        'Fulgor/Julgamento +1T',
        (
            'Uma manifestação de luz não precisa desaparecer imediatamente. O Luminar a '
            'mantém presente enquanto ainda houver propósito. Fulgor e Julgamento duram 1 '
            'turno a mais.'
        ),
    ),
    'talent.luminar.luz_perfurante': (
        '+2% PER',
        (
            'A luz encontra frestas onde os olhos comuns só veem uma superfície fechada. '
            'Concede +2% de Precisão.'
        ),
    ),
    'talent.luminar.egide_densa': (
        'Barreiras aplicadas +4%',
        (
            'Uma proteção sustentada pelo Luminar ganha consistência e permanece firme '
            'mesmo sob pressão. As Barreiras que você aplica ficam 4% mais fortes.'
        ),
    ),
    'talent.luminar.alternancia_radiante': (
        'consumir Fulgor/Julgamento → +4% AGI 1T',
        (
            'A passagem entre ataque e proteção torna-se fluida. Cada manifestação de luz '
            'deixa o corpo preparado para a próxima. Ao consumir Fulgor ou Julgamento, '
            'você ganha +4% AGI por 1 turno.'
        ),
    ),
    'talent.luminar.veredito_ardente': (
        'Dano Direto fortalecido por Julgamento +2% potência',
        (
            'Quando a decisão já foi tomada, o Luminar concentra sua força no instante em '
            'que o julgamento deixa de ser palavra e se torna consequência. O Dano Direto '
            'fortalecido pelo Julgamento ganha +2% de potência.'
        ),
    ),
    'talent.luminar.cura_prudente': (
        'Cura em alvo ≤40% HP +5%',
        (
            'O Luminar reconhece quando uma vida precisa de cuidado imediato, direcionando '
            'sua força para quem está mais próximo do limite. Curas em alvos com HP em 40% '
            'ou menos ficam 5% mais fortes.'
        ),
    ),
    'talent.luminar.ciclo_luminoso': (
        'primeiro Fulgor/Julgamento que expira sem uso renova 1T',
        (
            'A luz pode desaparecer sem realmente se perder. O Luminar recupera uma '
            'manifestação antes que seu ciclo termine. O primeiro Fulgor ou Julgamento que '
            'expirar sem uso se renova por mais 1 turno.'
        ),
    ),
    'talent.luminar.punicao_da_fraqueza': (
        '+3% Dano Direto contra alvo com Cura reduzida',
        (
            'Quando a recuperação de um inimigo já foi comprometida, o Luminar reconhece a '
            'oportunidade de encerrar aquilo que permanece de pé. Causa +3% de Dano Direto '
            'contra alvos com Cura reduzida.'
        ),
    ),
    'talent.luminar.luz_protetora': (
        'enquanto Barreira → +5% DEF',
        (
            'A presença de uma proteção reforça a postura do Luminar, permitindo que '
            'permaneça firme enquanto a luz ainda o envolve. Enquanto você tiver uma '
            'Barreira, ganha +5% DEF.'
        ),
    ),
    'talent.luminar.fluxo_restaurador': (
        'Cura efetiva consumindo Fulgor → alvo +4% DEF 1T',
        (
            'Uma cura bem direcionada não termina quando a ferida fecha. Ela deixa no '
            'corpo restaurado a força necessária para resistir ao próximo impacto. Quando '
            'uma Cura consome o Fulgor, o alvo ganha +4% DEF por 1 turno.'
        ),
    ),
    'talent.luminar.sentenca_solar': (
        '+4% Dano Direto contra alvo ≤35% HP',
        (
            'Quando o combate chega ao último instante, o Luminar concentra toda a certeza '
            'de sua luz em uma sentença final. Causa +4% de Dano Direto contra alvos com '
            'HP em 35% ou menos.'
        ),
    ),
    'talent.luminar.ultimo_alvorecer': (
        'primeira vez ≤30% HP → Cura 5% HP, sem Crit/triggers/bônus',
        (
            'Quando a escuridão parece próxima demais, resta uma última reserva. O Luminar '
            'encontra força para permanecer de pé sem transformar o momento em espetáculo. '
            'Na primeira vez que o seu HP cai para 30% ou menos, você recupera 5% do HP. '
            'Essa cura não tem Crítico, gatilhos nem bônus.'
        ),
    ),
    'talent.luminar.contraluz_perfeita': (
        'Fulgor em Cura/Barreira +2% potência; Julgamento em Dano Direto +2% PER',
        (
            'O Luminar distingue o destino de cada manifestação. A mesma luz pode '
            'restaurar ou punir, desde que sua intenção esteja perfeitamente definida. O '
            'Fulgor fortalece Curas e Barreiras em +2% de potência, e o Julgamento dá +2% '
            'de Precisão ao Dano Direto.'
        ),
    ),
}

TALENT_EMOJI: dict[str, str] = {
    'talent.sentinela.aco_desperto': '🔥',
    'talent.sentinela.carne_de_pedra': '🪨',
    'talent.sentinela.ritmo_de_guarda': '🥁',
    'talent.sentinela.ponta_revidada': '📍',
    'talent.sentinela.placas_internas': '🧱',
    'talent.sentinela.guarda_preparada': '🛡️',
    'talent.sentinela.pressao_de_fissuras': '💢',
    'talent.sentinela.firme_sob_impacto': '⛰️',
    'talent.sentinela.retaliacao_persistente': '🔁',
    'talent.sentinela.olho_de_combate': '👁️',
    'talent.sentinela.barreira_densa': '🧊',
    'talent.sentinela.contrapeso': '⚖️',
    'talent.sentinela.ponta_penetrante': '📌',
    'talent.sentinela.postura_de_ferro': '🗿',
    'talent.sentinela.vigilia': '🕯️',
    'talent.sentinela.punicao_final': '⚰️',
    'talent.sentinela.persistencia': '🌋',
    'talent.sentinela.guarda_integra': '🔰',
    'talent.errante.fio_afiado': '🔪',
    'talent.errante.passo_prudente': '👣',
    'talent.errante.instinto_rapido': '⚡',
    'talent.errante.brecha_exposta': '🎯',
    'talent.errante.reflexo': '🌀',
    'talent.errante.sangue_frio': '🧊',
    'talent.errante.precisao_cruel': '💥',
    'talent.errante.couro_leve': '🦺',
    'talent.errante.passos_da_sombra': '🌑',
    'talent.errante.oportunismo_ampliado': '🦊',
    'talent.errante.sobrevivencia': '🩹',
    'talent.errante.desvio_ofensivo': '🔀',
    'talent.errante.fio_perfurante': '🪡',
    'talent.errante.pele_endurecida': '🦎',
    'talent.errante.ritmo_predatorio': '🐆',
    'talent.errante.fim_proximo': '⏳',
    'talent.errante.primeiro_desvio': '💨',
    'talent.errante.instinto_de_fuga': '🏃',
    'talent.vigia.mao_firme': '✊',
    'talent.vigia.sobrevivente_das_trilhas': '🥾',
    'talent.vigia.passo_do_cacador': '🦌',
    'talent.vigia.olho_afiado': '🦅',
    'talent.vigia.postura_vigilante': '🗼',
    'talent.vigia.mira_estavel': '🎯',
    'talent.vigia.perfuracao_calculada': '📐',
    'talent.vigia.antecipacao': '🔭',
    'talent.vigia.aquisicao_rapida': '🏹',
    'talent.vigia.alvo_exposto': '🔴',
    'talent.vigia.recuo_instintivo': '🔙',
    'talent.vigia.visao_persistente': '👁️',
    'talent.vigia.ponto_fraco': '💔',
    'talent.vigia.couro_de_campo': '🌾',
    'talent.vigia.leitura_de_movimento': '🐾',
    'talent.vigia.disparo_implacavel': '💀',
    'talent.vigia.ultimo_horizonte': '🌄',
    'talent.vigia.cacada_metodica': '📜',
    'talent.tecelao.fio_potente': '🧵',
    'talent.tecelao.trama_vital': '💗',
    'talent.tecelao.passo_entre_fios': '🕸️',
    'talent.tecelao.fenda_precisa': '✂️',
    'talent.tecelao.veu_denso': '🌫️',
    'talent.tecelao.trama_duradoura': '♾️',
    'talent.tecelao.fio_perfurante': '🪡',
    'talent.tecelao.protecao_tecida': '🧶',
    'talent.tecelao.alternancia_fluida': '🌊',
    'talent.tecelao.trama_agressiva': '🔥',
    'talent.tecelao.reforco_do_veu': '🛡️',
    'talent.tecelao.fio_persistente': '🔁',
    'talent.tecelao.ruptura_profunda': '💥',
    'talent.tecelao.tecelagem_defensiva': '🧱',
    'talent.tecelao.eco_de_alternancia': '🔔',
    'talent.tecelao.sobrecarga_controlada': '⚡',
    'talent.tecelao.veu_de_emergencia': '🌪️',
    'talent.tecelao.trama_precisa': '🎯',
    'talent.oraculo.visao_cruel': '👁️',
    'talent.oraculo.pressentimento_vital': '💓',
    'talent.oraculo.passos_do_destino': '👣',
    'talent.oraculo.pressagio_cortante': '🗡️',
    'talent.oraculo.veu_cauteloso': '🌫️',
    'talent.oraculo.sinal_persistente': '🕯️',
    'talent.oraculo.destino_exposto': '🎲',
    'talent.oraculo.antevisao_defensiva': '🔮',
    'talent.oraculo.leitura_dos_sinais': '📖',
    'talent.oraculo.profecia_dolorosa': '🩸',
    'talent.oraculo.destino_adiado': '⏳',
    'talent.oraculo.pressagio_flexivel': '🔁',
    'talent.oraculo.fraqueza_prevista': '🕳️',
    'talent.oraculo.mente_velada': '🧠',
    'talent.oraculo.sequencia_profetica': '🌀',
    'talent.oraculo.fim_anunciado': '☠️',
    'talent.oraculo.ultima_visao': '🌒',
    'talent.oraculo.sinais_convergentes': '✴️',
    'talent.luminar.luz_incisiva': '☀️',
    'talent.luminar.vitalidade_solar': '💛',
    'talent.luminar.clarao_agil': '⚡',
    'talent.luminar.julgamento_preciso': '⚖️',
    'talent.luminar.corpo_consagrado': '🙏',
    'talent.luminar.contraluz_persistente': '🔆',
    'talent.luminar.luz_perfurante': '🌟',
    'talent.luminar.egide_densa': '🛡️',
    'talent.luminar.alternancia_radiante': '🌗',
    'talent.luminar.veredito_ardente': '🔥',
    'talent.luminar.cura_prudente': '🩹',
    'talent.luminar.ciclo_luminoso': '🔁',
    'talent.luminar.punicao_da_fraqueza': '⛓️',
    'talent.luminar.luz_protetora': '🕯️',
    'talent.luminar.fluxo_restaurador': '💧',
    'talent.luminar.sentenca_solar': '🌞',
    'talent.luminar.ultimo_alvorecer': '🌅',
    'talent.luminar.contraluz_perfeita': '💠',
}
