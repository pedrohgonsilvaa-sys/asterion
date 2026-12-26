"""Textos de apresentação dos Talentos (ASTERION_TALENTOS_FLUXO_E_ESPECIFICACAO_COMPLETA §6).

Efeito, emoji e descrição são só apresentação; a mecânica fica em ``talents.py``.
Fase C1 (2026-12-03): a descrição termina dizendo o que o Talento faz, e cada Talento
tem um emoji próprio (lista, detalhe, botões e Doutrinas).
"""

# ruff: noqa: E501  (tabela de dados: uma entrada por Talento)

TALENT_TEXTS: dict[str, tuple[str, str]] = {
    'talent.sentinela.aco_desperto': (
        '+3% ATQ',
        'Algo que já dormia no corpo acorda com a experiência de combate. Firmeza e presença viram golpes mais seguros e pesados. Concede +3% ATQ.',
    ),
    'talent.sentinela.carne_de_pedra': (
        '+4% HP',
        'O Sentinela aprende a suportar o impacto sem ceder. Cada confronto endurece o corpo e o torna mais difícil de derrubar. Concede +4% HP.',
    ),
    'talent.sentinela.ritmo_de_guarda': (
        '+4% AGI; Retaliação → +10% AGI 2T',
        'Depois de receber um impacto e responder, o Sentinela encontra um ritmo próprio. A guarda passa a conduzir o movimento seguinte. Concede +4% AGI. Ao usar a Retaliação, você ganha mais 10% por 2 turnos.',
    ),
    'talent.sentinela.ponta_revidada': (
        'ação com Retaliação → +8% PRE',
        'Quando o adversário abre uma brecha ao atacar, o Sentinela responde no instante em que a defesa vira oportunidade. A resposta não erra o ponto. Ações feitas com Retaliação ganham +8% de Precisão.',
    ),
    'talent.sentinela.placas_internas': (
        '+5% DEF',
        'A proteção deixa de depender apenas da armadura visível. Postura, encaixe e experiência ensinam o corpo a absorver o que não pode ser evitado. Concede +5% DEF.',
    ),
    'talent.sentinela.guarda_preparada': (
        'Defender que reduz Dano Direto → Barreira de 4% do HP 2T',
        'Uma defesa bem feita prepara o corpo para o impacto seguinte. O tempo ganho ao se proteger vira reserva de segurança. Quando Defender reduz um Dano Direto, você recebe uma Barreira de 4% do seu HP Máximo por 2 turnos.',
    ),
    'talent.sentinela.pressao_de_fissuras': (
        '+5% Dano Direto contra alvo com −DEF',
        'O Sentinela percebe quando uma defesa começa a ceder. Nessas fissuras, cada golpe encontra menos resistência. Causa +5% de Dano Direto contra alvos com DEF reduzida.',
    ),
    'talent.sentinela.firme_sob_impacto': (
        'ação inimiga que remove ≥8% HP → +10% DEF 2T',
        'Grandes impactos não fazem o Sentinela recuar. Quando um golpe pesa de verdade, o corpo se fecha ainda mais para o que vem depois. Quando uma ação inimiga tira 8% ou mais do seu HP, você ganha +10% DEF por 2 turnos.',
    ),
    'talent.sentinela.retaliacao_persistente': (
        '+1T de duração da Retaliação, sem carga extra',
        'Uma chance de resposta não se apaga de imediato. O Sentinela mantém a tensão da guarda até o momento certo chegar. A Retaliação dura 1 turno a mais, sem carga extra. Você não ganha cargas a mais: a mesma Retaliação apenas fica pronta por mais tempo.',
    ),
    'talent.sentinela.olho_de_combate': (
        '+4% CRIT',
        'Depois de tantos confrontos, certos movimentos se tornam previsíveis. O Sentinela reconhece o instante em que um golpe pode acertar um ponto decisivo. Concede +4% de Crítico.',
    ),
    'talent.sentinela.barreira_densa': (
        'Barreiras recebidas +8%',
        'Quando uma proteção se forma ao redor do Sentinela, encontra uma base mais estável. O corpo sustenta a defesa em vez de apenas depender dela. As Barreiras que você recebe ficam 8% mais fortes. O aumento vale sobre o valor de cada Barreira que você recebe.',
    ),
    'talent.sentinela.contrapeso': (
        'após Retaliação → +4% DEF 1T',
        'Toda resposta deixa uma consequência. Ao devolver um golpe, o Sentinela reorganiza a postura e se mantém pronto para o próximo impacto. Depois de uma Retaliação, você ganha +4% DEF por 1 turno.',
    ),
    'talent.sentinela.ponta_penetrante': (
        '+4% PRE',
        'Força bruta já não basta. O Sentinela leva cada ataque ao ponto onde a defesa resiste menos. Concede +4% de Precisão.',
    ),
    'talent.sentinela.postura_de_ferro': (
        'Defender +2%',
        'Defender-se é um ato consciente, não uma reação desesperada. A postura se mantém firme mesmo quando o combate tenta quebrá-la. Defender fica 2% mais eficaz. O ganho vale a cada vez que você usa Defender.',
    ),
    'talent.sentinela.vigilia': (
        'primeira vez ≤50% HP → recebe 1 Retaliação',
        'Quando o perigo se aproxima de verdade, os sentidos do Sentinela se aguçam. Onde muitos recuariam, ele encontra a chance de responder. Na primeira vez que o seu HP cai para 50% ou menos, você recebe 1 Retaliação.',
    ),
    'talent.sentinela.punicao_final': (
        '+8% Dano Direto contra alvo ≤40% HP',
        'O Sentinela sabe reconhecer quando uma luta chega ao fim. Quando o adversário perde terreno, cada golpe carrega o peso de uma sentença. Causa +8% de Dano Direto contra alvos com HP em 40% ou menos.',
    ),
    'talent.sentinela.persistencia': (
        'próprio HP ≤35% → +12% DEF',
        'Mesmo ferido, o Sentinela permanece de pé. Perto da derrota, desperta uma resistência que não existia no início do combate. Com o seu HP em 35% ou menos, você ganha +12% DEF.',
    ),
    'talent.sentinela.guarda_integra': (
        'após Defender, próximo Debuff numérico removível antes do próximo turno tem magnitude −10%',
        'Uma guarda perfeita não protege apenas contra o golpe. Ela poupa o corpo do que tenta ficar depois dele. Depois de Defender, o próximo Debuff numérico removível que você receber antes do seu turno fica 10% mais fraco.',
    ),
    'talent.errante.fio_afiado': (
        '+3% ATQ',
        'Um golpe mais limpo, sem gestos inúteis. Cada brecha na guarda do inimigo vira um corte que encontra o alvo. Você ganha +3% ATQ.',
    ),
    'talent.errante.passo_prudente': (
        '+4% HP',
        'Quem sobrevive aprende a não se expor além do necessário. Cada passo é medido para poupar o corpo. Você ganha +4% HP.',
    ),
    'talent.errante.instinto_rapido': (
        '+8% AGI',
        'Na estrada, quem hesita morre. Seus movimentos respondem antes que a situação se feche. Você ganha +8% AGI.',
    ),
    'talent.errante.brecha_exposta': (
        'ação com Oportunismo → +8% PRE',
        'Quando uma abertura surge, você sabe onde pressionar para tirar vantagem dela. Ações feitas com Oportunismo ganham +8% de Precisão.',
    ),
    'talent.errante.reflexo': (
        '+2% Esquiva',
        'O corpo reage antes do pensamento e escapa de golpes que pareciam inevitáveis. Você ganha +2% de Esquiva.',
    ),
    'talent.errante.sangue_frio': (
        'Esquiva bem-sucedida → próximo Dano Direto em 2T recebe +10% CRIT',
        'Escapar de um golpe sem perder a calma abre caminho para o contra-ataque. Depois de uma Esquiva, o seu próximo Dano Direto, em até 2 turnos, ganha +10% de Crítico.',
    ),
    'talent.errante.precisao_cruel': (
        '+4% CRIT',
        'Os pontos vulneráveis não perdoam quem golpeia sem hesitar. Você ganha +4% de Crítico.',
    ),
    'talent.errante.couro_leve': (
        '+5% DEF',
        'Equipamento e postura são ajustados para suportar o impacto sem prender seus movimentos. Você ganha +5% DEF.',
    ),
    'talent.errante.passos_da_sombra': (
        'ao aplicar efeito negativo → +10% AGI 2T',
        'Ao enfraquecer o inimigo, você aproveita a confusão para sair da linha de resposta. Ao aplicar um efeito negativo, você ganha +10% AGI por 2 turnos.',
    ),
    'talent.errante.oportunismo_ampliado': (
        'Oportunismo +8% → +12%',
        'Uma abertura pequena vira vantagem decisiva para quem sabe esperar o momento certo. O bônus do Oportunismo sobe de 8% para 12%. Sempre que você aproveitar a abertura, o ganho passa a ser maior do que antes.',
    ),
    'talent.errante.sobrevivencia': (
        'próprio HP ≤40% → +10% DEF',
        'Quando a luta fica perigosa, cada movimento passa a servir a um só fim: permanecer de pé. Com o seu HP em 40% ou menos, você ganha +10% DEF.',
    ),
    'talent.errante.desvio_ofensivo': (
        'após Esquiva → próximo Dano Direto +8% PRE',
        'Um desvio bem feito não termina em si mesmo: ele abre o caminho para o próximo golpe. Depois de uma Esquiva, o seu próximo Dano Direto ganha +8% de Precisão.',
    ),
    'talent.errante.fio_perfurante': (
        '+4% PRE',
        'Você leva força e precisão aos pontos onde a defesa cede mais. Você ganha +4% de Precisão.',
    ),
    'talent.errante.pele_endurecida': (
        '−8% dano de DoT',
        'Anos de combate deixaram o corpo calejado contra feridas que persistem. Você recebe 8% menos dano de DoT. O desconto vale sobre o dano contínuo que você sofre.',
    ),
    'talent.errante.ritmo_predatorio': (
        'após Oportunismo → +10% AGI 2T',
        'Achada a oportunidade, você acelera e não deixa o alvo recuperar o fôlego. Depois de usar o Oportunismo, você ganha +10% AGI por 2 turnos.',
    ),
    'talent.errante.fim_proximo': (
        '+8% Dano Direto contra alvo ≤35% HP',
        'Diante de um inimigo já combalido, você sabe quando transformar vantagem em desfecho. Você causa +8% de Dano Direto contra alvos com HP em 35% ou menos.',
    ),
    'talent.errante.primeiro_desvio': (
        'primeiro Dano Direto recebido no combate −8%',
        'O primeiro golpe de uma batalha raramente o pega desprevenido. O primeiro Dano Direto que você recebe no combate fica 8% menor. O desconto vale apenas para o primeiro Dano Direto do combate; os seguintes chegam com força total.',
    ),
    'talent.errante.instinto_de_fuga': (
        'primeira vez ≤30% HP → +10% Esquiva até próximo turno',
        'No limite, o instinto assume o controle e transforma perigo em distância. Na primeira vez que o seu HP cai para 30% ou menos, você ganha +10% de Esquiva até o próximo turno.',
    ),
    'talent.vigia.mao_firme': (
        '+3% ATQ',
        'O campo de batalha se agita, mas a mão do Vigia permanece imóvel. A precisão nasce antes do disparo. Você ganha +3% ATQ.',
    ),
    'talent.vigia.sobrevivente_das_trilhas': (
        '+4% HP',
        'Frio, cansaço e terreno hostil fizeram do Vigia um homem difícil de derrubar. Quem sobrevive às trilhas aprende a continuar andando. Você ganha +4% HP.',
    ),
    'talent.vigia.passo_do_cacador': (
        '+8% AGI',
        'O Vigia pisa como quem já conhece o chão. Cada passo é medido, e a distância é mantida sem pressa. Você ganha +8% AGI.',
    ),
    'talent.vigia.olho_afiado': (
        '+4% CRIT',
        'Um instante de atenção basta para o Vigia achar a falha que os outros deixam passar. Você ganha +4% de Crítico.',
    ),
    'talent.vigia.postura_vigilante': (
        '+5% DEF',
        'Enquanto observa, o Vigia continua pronto para o impacto. Atenção, aqui, nunca é descuido. Você ganha +5% DEF.',
    ),
    'talent.vigia.mira_estavel': (
        'Mira +1T',
        'Encontrado o alvo, o Vigia não solta a leitura. Ele espera, e o disparo certo chega no tempo certo. A Mira dura 1 turno a mais. Isso dá mais tempo para aproveitar a Mira antes que a leitura do alvo se perca.',
    ),
    'talent.vigia.perfuracao_calculada': (
        '+4% PRE',
        'O Vigia não dispara contra a armadura, e sim contra o ponto onde ela deixa de proteger. Você ganha +4% de Precisão.',
    ),
    'talent.vigia.antecipacao': (
        'primeiro Dano Direto recebido −7%',
        'A observação começa antes do confronto. O primeiro golpe hostil raramente surpreende quem já o esperava. O primeiro Dano Direto que você recebe fica 7% menor. O desconto vale apenas para o primeiro Dano Direto do combate; os seguintes chegam com força total.',
    ),
    'talent.vigia.aquisicao_rapida': (
        'primeiro Dano Direto contra alvo sem Mira gera 1 Mira extra, 1×/alvo/combate',
        'O primeiro contato com um alvo revela mais do que parece. Um único disparo basta para o Vigia ler o inimigo. O primeiro Dano Direto contra um alvo sem Mira gera 1 Mira extra, uma vez por alvo em cada combate.',
    ),
    'talent.vigia.alvo_exposto': (
        'com ≥2 Mira → +5% Dano Direto',
        'Quanto mais o Vigia entende o alvo, menos lugares restam para ele esconder suas fraquezas. Com 2 ou mais Miras no alvo, você causa +5% de Dano Direto.',
    ),
    'talent.vigia.recuo_instintivo': (
        'primeira vez ≤60% HP → +30% DEF 4T',
        'Quando o perigo alcança o Vigia, o corpo recua antes que a mente ordene. O espaço ganho basta para reorganizar a defesa. Na primeira vez que o seu HP cai para 60% ou menos, você ganha +30% DEF por 4 turnos.',
    ),
    'talent.vigia.visao_persistente': (
        'ao trocar de alvo, preserva 1 Mira no anterior por 1T',
        'Uma leitura não se apaga só porque o olhar mudou. O Vigia guarda parte dela enquanto procura a próxima ameaça. Ao trocar de alvo, 1 Mira fica no alvo anterior por mais 1 turno.',
    ),
    'talent.vigia.ponto_fraco': (
        'com ≥3 Mira → +6% CRIT',
        'Depois de observar o bastante, o Vigia deixa de procurar a abertura e passa a saber onde ela está. Com 3 ou mais Miras no alvo, você ganha +6% de Crítico.',
    ),
    'talent.vigia.couro_de_campo': (
        '−8% dano de DoT',
        'A vida nas trilhas deixou marcas no Vigia, e também o ensinou a suportá-las. O mal que persiste no corpo pesa menos. Você recebe 8% menos dano de DoT. O desconto vale sobre o dano contínuo que você sofre.',
    ),
    'talent.vigia.leitura_de_movimento': (
        '+4% AGI; ao aplicar −AGI → +10% AGI 2T',
        'Ao tirar a mobilidade de um inimigo, o Vigia percebe o ritmo da luta e passa a se mover antes dele. Concede +4% AGI. Ao reduzir a AGI de um inimigo, você ganha mais 10% por 2 turnos.',
    ),
    'talent.vigia.disparo_implacavel': (
        '+8% Dano Direto contra alvo ≤35% HP',
        'Diante de um alvo enfraquecido, o Vigia não desperdiça o momento. O disparo final carrega toda a observação acumulada. Você causa +8% de Dano Direto contra alvos com HP em 35% ou menos.',
    ),
    'talent.vigia.ultimo_horizonte': (
        'próprio HP ≤35% → +12% DEF',
        'Cercado e ferido, o Vigia ainda procura espaço para ficar de pé e manter o campo à vista. Com o seu HP em 35% ou menos, você ganha +12% DEF.',
    ),
    'talent.vigia.cacada_metodica': (
        'ao atingir alvo em Mira máxima → próximo Dano Direto em 2T recebe +8% PRE',
        'Quando todas as pistas apontam para o mesmo ponto, a observação vira execução. Ao acertar um alvo com a Mira no máximo, o seu próximo Dano Direto, em até 2 turnos, ganha +8% de Precisão.',
    ),
    'talent.tecelao.fio_potente': (
        '+3% ATQ',
        'O Tecelão tensiona a Trama até que a força se revele no instante certo. Cada ação passa a carregar mais intenção. Concede +3% ATQ.',
    ),
    'talent.tecelao.trama_vital': (
        '+4% HP',
        'O corpo encontra estabilidade ao permanecer preso àquilo que o cerca. O Tecelão aprende a não deixar que a tensão o desfaça. Concede +4% HP.',
    ),
    'talent.tecelao.passo_entre_fios': (
        '+8% AGI',
        'Mover-se entre forças invisíveis exige precisão. O Tecelão atravessa os espaços da batalha sem romper a própria concentração. Concede +8% AGI.',
    ),
    'talent.tecelao.fenda_precisa': (
        '+4% CRIT',
        'A Trama revela pequenas irregularidades no instante certo. O Tecelão as transforma em pontos de ruptura. Concede +4% de Crítico.',
    ),
    'talent.tecelao.veu_denso': (
        '+5% DEF',
        'Camadas de proteção se sobrepõem até formar uma defesa difícil de atravessar. Concede +5% DEF.',
    ),
    'talent.tecelao.trama_duradoura': (
        'janela de consumo 2 → 3T',
        'Nem toda tensão precisa ser resolvida de imediato. O Tecelão conserva um fio preparado sem perder o controle sobre ele. A Trama fica pronta por 3 turnos, em vez de 2. Isso dá uma rodada a mais para consumir a Trama com a Arte certa antes que o fio se desfaça.',
    ),
    'talent.tecelao.fio_perfurante': (
        '+4% PRE',
        'Um fio bem colocado pode atravessar uma estrutura inteira. O Tecelão o guia até o ponto de menor resistência. Concede +4% de Precisão.',
    ),
    'talent.tecelao.protecao_tecida': (
        'Barreiras recebidas +8%',
        'Uma Barreira bem construída é mais que uma camada: ela se ajusta ao corpo e absorve melhor o que tenta atravessá-la. As Barreiras que você recebe ficam 8% mais fortes. O aumento vale sobre o valor de cada Barreira que você recebe.',
    ),
    'talent.tecelao.alternancia_fluida': (
        'consumir Trama → +10% AGI 2T',
        'Trocar tensão por movimento se torna natural. Uma ação alimenta a seguinte, sem pausa. Ao consumir a Trama, você ganha +10% AGI por 2 turnos.',
    ),
    'talent.tecelao.trama_agressiva': (
        'Trama consumida por dano → +4% potência',
        'Convertida em força ofensiva, a Trama rende ao Tecelão uma intensidade maior, sem que ele perca o controle. Quando um golpe de dano consome a Trama, ele ganha +4% de potência.',
    ),
    'talent.tecelao.reforco_do_veu': (
        'enquanto Barreira → +10% DEF',
        'Enquanto a proteção permanece intacta, o Tecelão trabalha com mais segurança e reforça a própria estrutura. Enquanto você tiver uma Barreira, ganha +10% DEF.',
    ),
    'talent.tecelao.fio_persistente': (
        'primeira Trama que expira sem uso renova 1T',
        'Uma tensão que parecia perdida ainda pode ser recuperada. O Tecelão agarra o fio no último instante, antes que desapareça. A primeira Trama que expirar sem uso se renova por mais 1 turno.',
    ),
    'talent.tecelao.ruptura_profunda': (
        '+3% Dano Direto; +6% contra alvo com DoT ou Debuff',
        'Enquanto uma ferida continua aberta, a Trama encontra mais caminhos para aprofundá-la. Você causa +3% de Dano Direto, ou +6% se o alvo tiver DoT ou Debuff.',
    ),
    'talent.tecelao.tecelagem_defensiva': (
        'primeira Barreira própria no combate +10%',
        'A primeira grande proteção define o ritmo do confronto. O Tecelão prepara a estrutura antes que a pressão aumente. A primeira Barreira que você cria no combate fica 10% mais forte.',
    ),
    'talent.tecelao.eco_de_alternancia': (
        'consumir Trama com Arte diferente → próxima ofensiva em 2T recebe +8% PRE',
        'A mudança entre técnicas deixa um eco na Trama, e o Tecelão o usa para afinar a próxima investida. Ao consumir a Trama com uma Arte diferente da que a preparou, a sua próxima Arte ofensiva, em até 2 turnos, ganha +8% de Precisão.',
    ),
    'talent.tecelao.sobrecarga_controlada': (
        '+8% potência quando dano consome Trama contra alvo ≤40% HP',
        'Quando o inimigo está próximo do limite, o Tecelão concentra a tensão restante em uma descarga medida. Quando um golpe de dano consome a Trama contra alvo com HP em 40% ou menos, ele ganha +8% de potência.',
    ),
    'talent.tecelao.veu_de_emergencia': (
        'primeira vez ≤30% HP → Barreira 6% HP 1T',
        'Quando toda margem desaparece, a Trama responde antes que o corpo seja vencido. Na primeira vez que o seu HP cair para 30% ou menos, você recebe uma Barreira de 6% do HP por 1 turno.',
    ),
    'talent.tecelao.trama_precisa': (
        'ofensiva consumida +6% CRIT; Cura/Barreira consumida +4% potência',
        'O Tecelão reconhece o destino de cada fio e ajusta a tensão ao que precisa ser feito. Ao consumir a Trama, Artes ofensivas ganham +6% de Crítico, e Curas e Barreiras ganham +4% de potência.',
    ),
    'talent.oraculo.visao_cruel': (
        '+3% ATQ',
        'O Oráculo aprende a enxergar o instante exato em que uma possibilidade se torna inevitável. Nada escapa ao olhar de quem já viu o desfecho. Concede +3% ATQ.',
    ),
    'talent.oraculo.pressentimento_vital': (
        '+4% HP',
        'Há momentos em que o corpo recua antes de o perigo chegar. O Oráculo aprende a confiar nesse aviso silencioso. Concede +4% HP.',
    ),
    'talent.oraculo.passos_do_destino': (
        '+8% AGI',
        'O Oráculo se move um instante antes de a decisão acontecer, como se já conhecesse o caminho que o combate tomaria. Concede +8% AGI.',
    ),
    'talent.oraculo.pressagio_cortante': (
        'ofensiva que consome Presságio +6% PRE',
        'Um sinal bem interpretado transforma a previsão em um golpe que não erra o caminho. Artes ofensivas que consomem um Presságio ganham +6% de Precisão.',
    ),
    'talent.oraculo.veu_cauteloso': (
        '+5% DEF',
        'O Oráculo se envolve numa cautela que nasce daquilo que ainda não aconteceu. Concede +5% DEF.',
    ),
    'talent.oraculo.sinal_persistente': (
        'Presságio +1T',
        'Nem todo presságio se apaga quando o momento passa. Alguns permanecem até revelar seu verdadeiro significado. O Presságio dura 1 turno a mais. O Presságio fica disponível por mais tempo antes de se desfazer.',
    ),
    'talent.oraculo.destino_exposto': (
        '+4% CRIT',
        'Quando o caminho provável de um inimigo se torna claro, o Oráculo sabe exatamente onde intervir. Concede +4% de Crítico.',
    ),
    'talent.oraculo.antevisao_defensiva': (
        'enquanto Barreira → +10% DEF',
        'Uma proteção ganha força quando o Oráculo já conhece o perigo que se aproxima. Enquanto você tiver uma Barreira, ganha +10% DEF.',
    ),
    'talent.oraculo.leitura_dos_sinais': (
        'ao aplicar Presságio em inimigo → +10% AGI 2T',
        'Cada sinal deixado no inimigo revela ao Oráculo mais um trecho do campo de batalha. Ao aplicar um Presságio em um inimigo, você ganha +10% AGI por 2 turnos.',
    ),
    'talent.oraculo.profecia_dolorosa': (
        'ofensiva que consome Presságio +4% potência',
        'Alguns futuros são difíceis de evitar. Quando o Oráculo os revela por meio de um ataque, a previsão cai com peso sobre o alvo. Artes ofensivas que consomem um Presságio ganham +4% de potência.',
    ),
    'talent.oraculo.destino_adiado': (
        'primeiro Dano Direto recebido −7%',
        'Nem tudo precisa acontecer quando parece inevitável. O Oráculo encontra um instante para adiar o que deveria atingi-lo. O primeiro Dano Direto que você recebe fica 7% menor. O desconto vale apenas para o primeiro Dano Direto do combate; os seguintes chegam com força total.',
    ),
    'talent.oraculo.pressagio_flexivel': (
        'primeiro Presságio que expira sem uso renova 1T',
        'Um sinal perdido pode voltar a aparecer. Uma previsão ignorada nem sempre perde a importância. O primeiro Presságio que expirar sem uso se renova por mais 1 turno.',
    ),
    'talent.oraculo.fraqueza_prevista': (
        '+5% Dano Direto contra alvo com Debuff',
        'Quando um inimigo já carrega os sinais da própria ruína, o Oráculo reconhece a fraqueza antes que ela se mostre por inteiro. Causa +5% de Dano Direto contra alvos com Debuff.',
    ),
    'talent.oraculo.mente_velada': (
        'magnitude de Debuff numérico removível recebido −6%',
        'Nem toda influência alcança uma mente que aprendeu a desconfiar até das próprias certezas. Os Debuffs numéricos removíveis que você recebe ficam 6% mais fracos.',
    ),
    'talent.oraculo.sequencia_profetica': (
        'consumir Presságio → +10% AGI 2T',
        'Uma previsão conduz à próxima, e o Oráculo segue essa sequência como quem já a conhece. Ao consumir um Presságio, você ganha +10% AGI por 2 turnos.',
    ),
    'talent.oraculo.fim_anunciado': (
        '+8% Dano Direto contra alvo ≤35% HP',
        'Quando o fim já pode ser percebido, o Oráculo não precisa esperar que ele chegue. Basta reconhecer o momento. Causa +8% de Dano Direto contra alvos com HP em 35% ou menos.',
    ),
    'talent.oraculo.ultima_visao': (
        'primeira vez ≤30% HP → Barreira 6% HP 1T',
        'No limite, uma última possibilidade se revela. O Oráculo a transforma em proteção antes que o destino se feche. Na primeira vez que o seu HP cai para 30% ou menos, você recebe uma Barreira de 6% do HP por 1 turno.',
    ),
    'talent.oraculo.sinais_convergentes': (
        'defensivo consumido +6% potência; ofensivo consumido +6% CRIT',
        'Quando vários sinais apontam para o mesmo desfecho, o Oráculo deixa de ler possibilidades isoladas e age sobre a convergência. Ao consumir um Presságio Defensivo, a Arte ganha +6% de potência; ao consumir um Presságio Ofensivo, ganha +6% de Crítico.',
    ),
    'talent.luminar.luz_incisiva': (
        '+3% ATQ',
        'A luz do Luminar não serve só para iluminar. Ela expõe o ponto exato onde um golpe atravessa a escuridão. Concede +3% ATQ.',
    ),
    'talent.luminar.vitalidade_solar': (
        '+4% HP',
        'O Luminar guarda a própria força como uma brasa que se recusa a apagar, mesmo na adversidade. Concede +4% HP.',
    ),
    'talent.luminar.clarao_agil': (
        '+8% AGI',
        'Um movimento rápido pode decidir toda uma luta, e o Luminar age antes que a chance se perca. Concede +8% AGI.',
    ),
    'talent.luminar.julgamento_preciso': (
        'ofensiva fortalecida por Julgamento +6% CRIT',
        'Quando a sentença já foi pronunciada, o Luminar a converte em um golpe que encontra seu destino. Artes ofensivas fortalecidas pelo Julgamento ganham +6% de Crítico.',
    ),
    'talent.luminar.corpo_consagrado': (
        '+5% DEF',
        'A disciplina do Luminar faz do próprio corpo um ponto firme em meio ao caos. Concede +5% DEF.',
    ),
    'talent.luminar.contraluz_persistente': (
        'Fulgor/Julgamento +1T',
        'A luz não precisa se apagar de imediato. O Luminar a sustenta enquanto ainda houver propósito. Fulgor e Julgamento duram 1 turno a mais. Os dois efeitos permanecem ativos por mais tempo antes de se apagarem.',
    ),
    'talent.luminar.luz_perfurante': (
        '+4% PRE',
        'A luz encontra frestas onde olhos comuns veem apenas uma superfície fechada. Concede +4% de Precisão.',
    ),
    'talent.luminar.egide_densa': (
        'Barreiras aplicadas +8%',
        'Uma proteção sustentada pelo Luminar ganha corpo e resiste mesmo sob pressão. As Barreiras que você aplica ficam 8% mais fortes. O aumento vale sobre o valor de cada Barreira que você aplica.',
    ),
    'talent.luminar.alternancia_radiante': (
        'consumir Fulgor/Julgamento → +10% AGI 2T',
        'A passagem entre ataque e proteção se torna fluida, e cada manifestação de luz prepara o corpo para a próxima. Ao consumir Fulgor ou Julgamento, você ganha +10% AGI por 2 turnos.',
    ),
    'talent.luminar.veredito_ardente': (
        'Dano Direto fortalecido por Julgamento +4% potência',
        'Quando a decisão já está tomada, o Luminar concentra sua força no instante em que o julgamento deixa de ser palavra e vira consequência. O Dano Direto fortalecido pelo Julgamento ganha +4% de potência.',
    ),
    'talent.luminar.cura_prudente': (
        'Cura em alvo ≤60% HP +25%',
        'O Luminar sabe quando uma vida precisa de cuidado imediato e dirige sua força a quem está mais perto do limite. Curas em alvos com HP em 60% ou menos ficam 25% mais fortes.',
    ),
    'talent.luminar.ciclo_luminoso': (
        'primeiro Fulgor/Julgamento que expira sem uso renova 1T',
        'A luz pode se apagar sem se perder de fato. O Luminar a resgata antes que seu ciclo termine. O primeiro Fulgor ou Julgamento que expirar sem uso se renova por mais 1 turno.',
    ),
    'talent.luminar.punicao_da_fraqueza': (
        '+5% Dano Direto contra alvo com Cura reduzida',
        'Quando a recuperação de um inimigo já está comprometida, o Luminar vê a chance de derrubar o que ainda resiste de pé. Causa +5% de Dano Direto contra alvos com Cura reduzida.',
    ),
    'talent.luminar.luz_protetora': (
        'enquanto Barreira → +10% DEF',
        'Uma proteção ativa firma a postura do Luminar enquanto a luz ainda o envolve. Enquanto você tiver uma Barreira, ganha +10% DEF.',
    ),
    'talent.luminar.fluxo_restaurador': (
        'Cura ou Barreira consumindo Fulgor → alvo +10% DEF 2T',
        'Uma cura bem dirigida não termina quando a ferida fecha. Ela deixa no corpo a força para resistir ao próximo impacto. Quando uma Cura ou Barreira consome o Fulgor, o alvo ganha +10% DEF por 2 turnos.',
    ),
    'talent.luminar.sentenca_solar': (
        '+8% Dano Direto contra alvo ≤35% HP',
        'No último instante do combate, o Luminar reúne toda a certeza de sua luz em uma sentença final. Causa +8% de Dano Direto contra alvos com HP em 35% ou menos.',
    ),
    'talent.luminar.ultimo_alvorecer': (
        'primeira vez ≤30% HP → Cura 5% HP, sem Crit/triggers/bônus',
        'Quando a escuridão chega perto demais, resta uma última reserva, e o Luminar a usa sem fazer espetáculo. Na primeira vez que o seu HP cai para 30% ou menos, você recupera 5% do HP. Essa cura não tem Crítico, gatilhos nem bônus.',
    ),
    'talent.luminar.contraluz_perfeita': (
        'Fulgor em Cura/Barreira +4% potência; Julgamento em Dano Direto +6% PRE',
        'A mesma luz pode restaurar ou punir, e o Luminar sabe distinguir o destino de cada manifestação. O Fulgor fortalece Curas e Barreiras em +4% de potência, e o Julgamento dá +6% de Precisão ao Dano Direto.',
    ),
}


TALENT_EMOJI: dict[str, str] = {
    'talent.sentinela.aco_desperto': '⚙️',
    'talent.sentinela.carne_de_pedra': '🪨',
    'talent.sentinela.ritmo_de_guarda': '🥁',
    'talent.sentinela.ponta_revidada': '🦔',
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
    'talent.errante.brecha_exposta': '🔍',
    'talent.errante.reflexo': '🌀',
    'talent.errante.sangue_frio': '🥶',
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
    'talent.vigia.visao_persistente': '🪟',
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
    'talent.tecelao.fio_perfurante': '🪢',
    'talent.tecelao.protecao_tecida': '🧶',
    'talent.tecelao.alternancia_fluida': '🌊',
    'talent.tecelao.trama_agressiva': '🔥',
    'talent.tecelao.reforco_do_veu': '🏛️',
    'talent.tecelao.fio_persistente': '🧷',
    'talent.tecelao.ruptura_profunda': '🌩️',
    'talent.tecelao.tecelagem_defensiva': '🥋',
    'talent.tecelao.eco_de_alternancia': '🔔',
    'talent.tecelao.sobrecarga_controlada': '🔋',
    'talent.tecelao.veu_de_emergencia': '🌪️',
    'talent.tecelao.trama_precisa': '🧭',
    'talent.oraculo.visao_cruel': '🩻',
    'talent.oraculo.pressentimento_vital': '💓',
    'talent.oraculo.passos_do_destino': '🛤️',
    'talent.oraculo.pressagio_cortante': '🗡️',
    'talent.oraculo.veu_cauteloso': '🫥',
    'talent.oraculo.sinal_persistente': '📯',
    'talent.oraculo.destino_exposto': '🎲',
    'talent.oraculo.antevisao_defensiva': '🔮',
    'talent.oraculo.leitura_dos_sinais': '📖',
    'talent.oraculo.profecia_dolorosa': '🩸',
    'talent.oraculo.destino_adiado': '⌛',
    'talent.oraculo.pressagio_flexivel': '🎐',
    'talent.oraculo.fraqueza_prevista': '🕳️',
    'talent.oraculo.mente_velada': '🧠',
    'talent.oraculo.sequencia_profetica': '🃏',
    'talent.oraculo.fim_anunciado': '☠️',
    'talent.oraculo.ultima_visao': '🌒',
    'talent.oraculo.sinais_convergentes': '✴️',
    'talent.luminar.luz_incisiva': '☀️',
    'talent.luminar.vitalidade_solar': '💛',
    'talent.luminar.clarao_agil': '🪽',
    'talent.luminar.julgamento_preciso': '🔨',
    'talent.luminar.corpo_consagrado': '🙏',
    'talent.luminar.contraluz_persistente': '🔆',
    'talent.luminar.luz_perfurante': '🌟',
    'talent.luminar.egide_densa': '🏵️',
    'talent.luminar.alternancia_radiante': '🌗',
    'talent.luminar.veredito_ardente': '🪔',
    'talent.luminar.cura_prudente': '🫶',
    'talent.luminar.ciclo_luminoso': '🔄',
    'talent.luminar.punicao_da_fraqueza': '⛓️',
    'talent.luminar.luz_protetora': '🛐',
    'talent.luminar.fluxo_restaurador': '💧',
    'talent.luminar.sentenca_solar': '🌞',
    'talent.luminar.ultimo_alvorecer': '🌅',
    'talent.luminar.contraluz_perfeita': '💠',
}
