"""Variações de narração de pareamento do Desbravar (PvE): 2 extras por criatura.

A narração original de cada criatura fica em ``road_combat_text.ROAD_CREATURE_TEXT``;
juntas formam 3 variações por criatura, sorteadas por combate.
"""

EXTRA_NARRATIONS: dict[str, tuple[str, str]] = {
    "dog_cinereo": (
        "O Cão Cinéreo ergue o focinho cheio de fuligem e avança sem pressa, farejando o ar.",
        "Um vulto cinzento se desprende das cinzas: o Cão Cinéreo bloqueia a estrada, imóvel e "
        "atento.",
    ),
    "corvo_fuligem": (
        "O Corvo de Fuligem grasna alto do alto de uma pedra e fixa o olhar em você.",
        "Uma nuvem de fuligem se levanta e dela surge o Corvo de Fuligem, de bico aberto.",
    ),
    "alfa_cinereo": (
        "O Alfa Cinéreo se põe entre você e o caminho, calmo como quem já decidiu o fim.",
        "O bando se afasta em silêncio, e o Alfa Cinéreo avança sozinho, de olhos fixos.",
    ),
    "peregrino_calcinado": (
        "O Peregrino Calcinado surge da cinza, arrastando o cajado e murmurando uma prece rouca.",
        "Passos lentos ecoam na estrada: o Peregrino Calcinado ergue o rosto queimado e para "
        "diante de você.",
    ),
    "aranha_cinza": (
        "A Aranha de Cinza avança sobre a pedra, balançando as patas finas contra o vento.",
        "Um fio cinzento treme no ar e a Aranha de Cinza aparece, imóvel, à espera do primeiro "
        "passo.",
    ),
    "cervo_escoriado": (
        "O Cervo Escoriado arranha o chão com o casco e encara você, sem recuar.",
        "Entre as raízes, a galhada do Cervo Escoriado desponta, riscada de cicatrizes.",
    ),
    "carnical_fuligem": (
        "O Carniçal de Fuligem levanta a cabeça do chão, com um estalo seco, e vira para você.",
        "Um cheiro de carne queimada chega antes dele: o Carniçal de Fuligem sai das cinzas, "
        "faminto.",
    ),
    "mariposa_brasa": (
        "A Mariposa de Brasa pousa à sua frente, e as asas pulsam como brasas sopradas.",
        "Faíscas se soltam no ar e a Mariposa de Brasa surge entre elas, trêmula e brilhante.",
    ),
    "vigia_rachado": (
        "O Vigia Rachado se move com um rangido de pedra, e poeira cai das fendas do corpo.",
        "Dois olhos vazios se acendem na rocha: o Vigia Rachado ergue o punho e fecha a passagem.",
    ),
    "custodio_sem_rosto": (
        "O Custódio Sem Rosto para no meio do caminho, e o capuz vazio se volta para você.",
        "Sem um som, o Custódio Sem Rosto surge das sombras e ergue a mão, barrando a passagem.",
    ),
    "custodio_poente": (
        "O Custódio do Poente avança contra a luz vermelha, e a armadura reflete o fim do dia.",
        "A sombra longa do entardecer chega antes dele: o Custódio do Poente bloqueia a estrada.",
    ),
    "viuva_fuligem": (
        "A Viúva da Fuligem pende de um fio cinzento, balançando diante dos seus olhos.",
        "Algo se move na cinza: a Viúva da Fuligem aparece, paciente, com as patas já armadas.",
    ),
    "abutre_marco": (
        "O Abutre de Marco pousa sobre o marco da estrada e abre as asas, avaliando você.",
        "Uma sombra cruza o chão e o Abutre de Marco desce, bico aberto, sem nenhuma pressa.",
    ),
    "alfa_horizonte": (
        "O Alfa do Horizonte surge no alto da colina, pálido contra o céu, e desce devagar.",
        "O campo se cala. O Alfa do Horizonte caminha em sua direção, firme e silencioso.",
    ),
    "alfa_salmoura": (
        "O Alfa de Salmoura sacode a água do pelo e rosna baixo, sem tirar os olhos de você.",
        "Da lama rasa, o Alfa de Salmoura se ergue devagar, trazendo o cheiro de sal e ferrugem.",
    ),
    "aranha_junco": (
        "Os juncos se abrem sem barulho e a Aranha de Junco aparece, de patas longas e quietas.",
        "A Aranha de Junco desce de um caule seco e se firma no caminho, pronta para o bote.",
    ),
    "cao_salmoura": (
        "O Cão de Salmoura arrasta as patas na lama e mostra os dentes manchados de sal.",
        "Um latido rouco ecoa pela várzea e o Cão de Salmoura surge, encharcado e furioso.",
    ),
    "cervo_ferrugem": (
        "O Cervo Ferrugem ergue a cabeça entre os juncos, e a pelagem rangendo parece metal velho.",
        "Passos pesados na água rasa: o Cervo Ferrugem se mostra, com a galhada pingando ferrugem.",
    ),
    "coletor_hematico": (
        "O Coletor Hemático para junto aos tubos e vira os recipientes manchados em sua direção.",
        "O som de vidro e líquido anuncia o Coletor Hemático, que avança sem desviar o olhar.",
    ),
    "enxerto_horto": (
        "As mudas se agitam e o Enxerto de Horto desperta, esticando as raízes pelo chão.",
        "O Enxerto de Horto se desenrola entre os canteiros, e cada raiz aponta para você.",
    ),
    "errante_valas": (
        "A Errante das Valas sai do canal pingando e para, em silêncio, bloqueando o caminho.",
        "Passos arrastados ecoam no fundo da vala: a Errante das Valas ergue o rosto e olha para "
        "você.",
    ),
    "escaravelho_canal": (
        "O Escaravelho de Canal sobe a margem, com a carapaça molhada refletindo a luz fraca.",
        "Um estalo de casca dura, e o Escaravelho de Canal surge da água, pronto para investir.",
    ),
    "galgo_meridiano": (
        "O Galgo do Meridiano corta o campo em linha reta e para de repente, a poucos passos de "
        "você.",
        "Uma sombra veloz passa rente ao chão: o Galgo do Meridiano dá a volta e se posiciona.",
    ),
    "garca_ferruginosa": (
        "A Garça Ferruginosa pousa nos juncos, com o bico longo e enferrujado apontando para você.",
        "As penas enferrujadas rangem ao vento e a Garça Ferruginosa fixa o olhar, imóvel.",
    ),
    "lampreia_varzea": (
        "A Lampreia de Várzea se ergue da água turva, abrindo e fechando a boca circular.",
        "Algo escorrega pela margem lodosa: a Lampreia de Várzea se enrosca e avança.",
    ),
    "mariposa_breu_verde": (
        "A Mariposa do Breu Verde bate as asas escuras, e um brilho esverdeado paira no ar.",
        "Do tronco, o brilho verde se solta: a Mariposa do Breu Verde voa até você, sem ruído.",
    ),
    "mariposa_eixo": (
        "A Mariposa do Eixo traça círculos cada vez mais fechados em torno de você.",
        "O ar vibra e a Mariposa do Eixo surge girando, desenhando no campo uma marca invisível.",
    ),
    "mariposa_soro": (
        "A Mariposa de Soro paira sobre a poça, e gotas pálidas escorrem das asas finas.",
        "Um bater leve e úmido: a Mariposa de Soro desce até você, deixando um rastro claro.",
    ),
    "portador_rubro": (
        "O Portador Rubro segura o recipiente vermelho junto ao peito e avança, pingando a cada "
        "passo.",
        "O cheiro de ferro chega antes: o Portador Rubro surge, com as mãos tingidas de vermelho.",
    ),
    "carrasco_casca": (
        "O Carrasco de Casca sai de trás de um tronco, e a carapaça rachada estala ao se mover.",
        "Um golpe seco ecoa na mata: o Carrasco de Casca se põe à sua frente, de ombros tensos.",
    ),
    "serpe_campinas": (
        "A Serpe das Campinas desliza pela grama alta, deixando um rastro de poeira.",
        "O capim se abre em linha e a Serpe das Campinas ergue a cabeça, sibilando baixo.",
    ),
    "serpe_eixo": (
        "A Serpe do Eixo avança sem curvas e para a poucos passos, de língua à mostra.",
        "Uma linha reta se marca no chão: a Serpe do Eixo termina nela, imóvel diante de você.",
    ),
    "vigia_meridiano": (
        "O Vigia do Meridiano gira devagar o corpo de pedra e passa a mirar você.",
        "Na linha do horizonte, o Vigia do Meridiano se destaca, firme e silencioso.",
    ),
    "vigia_hemaris": (
        "O Vigia Hemaris dá um passo à frente, e o sangue seco estala sobre o corpo.",
        "Entre as galerias, o Vigia Hemaris se desprende da parede e bloqueia a passagem.",
    ),
    "viuva_rubra": (
        "A Viúva Rubra afasta as folhas com uma pata e mostra o abdômen vermelho, em alerta.",
        "Um vermelho vivo brilha sob as folhas: a Viúva Rubra se arma, pronta para o bote.",
    ),
    "cervo_horizonte": (
        "O Cervo do Horizonte cruza o campo quase sem peso, e o contorno some contra o céu.",
        "Você mal o vê, até que ele se move: o Cervo do Horizonte para diante de você.",
    ),
    "casca_errante": (
        "A Casca Errante range e se endireita na estrada, como um tronco que decidiu andar.",
        "Madeira estalando, passos pesados: a Casca Errante surge e bloqueia o caminho.",
    ),
    "casco_invertido": (
        "O Casco Invertido bate o casco no chão, com a cabeça virada para trás, e avança de lado.",
        "Um trote estranho, ao contrário do esperado: o Casco Invertido se aproxima do campo.",
    ),
    "custodio_invertido": (
        "O Custódio Invertido caminha de costas na sua direção, balançando a lanterna apagada.",
        "Sem virar o rosto, o Custódio Invertido para e ergue a lanterna morta, barrando o "
        "caminho.",
    ),
    "gralha_vale": (
        "A Gralha do Vale desce da névoa com um grasnado agudo e se firma num galho baixo.",
        "Um bater de asas cruza o vale, e a Gralha do Vale pousa, de olho em cada gesto seu.",
    ),
    "lobo_musgoso": (
        "O Lobo Musgoso se ergue entre as raízes, e o musgo escorre do pelo a cada passo.",
        "Um rosnado úmido vem do mato: o Lobo Musgoso surge, de olhos fixos em você.",
    ),
    "peregrino_enredado": (
        "O Peregrino Enredado se debate contra os cipós e, mesmo assim, avança para você.",
        "Os cipós se mexem antes dele: o Peregrino Enredado aparece, preso e determinado.",
    ),
    "aranha_cipo": (
        "A Aranha de Cipó se solta de uma trepadeira e cai no caminho, de patas verdes abertas.",
        "Entre as folhas, os fios se esticam e a Aranha de Cipó mostra o corpo, imóvel.",
    ),
    "cervo_no": (
        "O Cervo do Nó balança a galhada entrelaçada e avança, puxando cipós atrás de si.",
        "Os cipós se movem sem vento e o Cervo do Nó sai da mata, de cabeça baixa.",
    ),
    "no_feroz": (
        "O Nó-Feroz se contorce na trilha, apertando cada nó antes do golpe.",
        "A trilha parece se enrolar sobre si mesma, e o Nó-Feroz se ergue, tenso como uma corda.",
    ),
    "sanguessuga_turfa": (
        "A Sanguessuga de Turfa sai da lama com um estalo molhado e se vira para você.",
        "Do charco, a Sanguessuga de Turfa se estica, abrindo a boca cheia de dentes miúdos.",
    ),
    "viuva_cipos": (
        "A Viúva dos Cipós desce por um fio verde e fica pendurada diante de você.",
        "As trepadeiras vibram, e a Viúva dos Cipós se mostra no centro da teia, paciente.",
    ),
    "vigia_enraizado": (
        "O Vigia Enraizado ergue um braço de pedra, e as raízes do chão estalam ao redor.",
        "No centro do claustro, o Vigia Enraizado se desperta e fecha a passagem.",
    ),
    "creature.altos.abutre_fuligem": (
        "O Abutre da Fuligem pousa na escarpa, sacudindo as asas cobertas de cinza.",
        "O vento da encosta traz um grasnado: o Abutre da Fuligem mergulha e para diante de você.",
    ),
    "creature.altos.carcaca_mineral": (
        "A Carcaça Mineral estala, ajeitando as placas de rocha, e dá um passo pesado.",
        "Entre os escombros, a Carcaça Mineral se levanta, arrastando pedra contra pedra.",
    ),
    "creature.altos.carneiro_peso": (
        "O Carneiro do Peso baixa a cabeça pesada e crava as patas na encosta.",
        "Um passo firme na pedra: o Carneiro do Peso encara você, pronto para investir.",
    ),
    "creature.altos.escaravelho_basalto": (
        "O Escaravelho de Basalto estala a carapaça negra e avança por entre as pedras.",
        "Das rochas escuras, o Escaravelho de Basalto surge, duro e silencioso.",
    ),
    "creature.altos.lagarto_escoria": (
        "O Lagarto de Escória se ergue das pedras mornas, soltando fagulhas de resíduo.",
        "Um raspar de garras sobre a escória: o Lagarto de Escória encara você, imóvel.",
    ),
    "creature.altos.lobo_escarpa": (
        "O Lobo de Escarpa desce pelas pedras soltas, sem tirar os olhos de você.",
        "Um uivo curto ecoa no penhasco, e o Lobo de Escarpa surge, de pelo cinza e atento.",
    ),
    "creature.altos.morcego_chamine": (
        "O Morcego de Chaminé cai da fumaça, batendo asas sujas de fuligem.",
        "Um guincho agudo sai da chaminé e o Morcego de Chaminé avança em sua direção.",
    ),
    "creature.altos.quebra_cabos": (
        "O Quebra-Cabos puxa as correntes com um rangido e se posta entre os cabos de ferro.",
        "O metal geme sobre a escarpa: o Quebra-Cabos aparece, arrastando correntes soltas.",
    ),
    "creature.altos.vigia_carga": (
        "O Vigia de Carga ergue o olhar dos fardos e se vira, devagar, para você.",
        "Junto à carga, o Vigia de Carga ajeita a postura e fecha a passagem, sem uma palavra.",
    ),
    "elite.altos.devorador_escoria": (
        "O Devorador de Escória levanta o corpo do monte de rejeitos, pingando resíduo das "
        "mandíbulas.",
        "Os rejeitos se movem sozinhos, e o Devorador de Escória surge, faminto e enorme.",
    ),
    "elite.altos.quebra_escarpas": (
        "O Quebra-Escarpas bate duas pedras uma na outra e avança, fazendo a encosta tremer.",
        "Pedras rolam pela escarpa antes dele: o Quebra-Escarpas desce e fecha o caminho.",
    ),
    "elite.altos.supervisor_carga": (
        "O Supervisor de Carga bate o bastão de ferro na palma e se aproxima, sem pressa.",
        "O som do ferro contra a pedra anuncia o Supervisor de Carga, que cobra cada passo seu.",
    ),
    "creature.confins.andarilho_repetido": (
        "O Andarilho Repetido surge de novo, com o mesmo passo, na mesma curva da estrada.",
        "Você já viu esse vulto: o Andarilho Repetido para diante de você, pela segunda vez, ou "
        "pela décima.",
    ),
    "creature.confins.aranha_limiar": (
        "A Aranha de Limiar tece um fio entre a estrada e a névoa e se firma no meio dele.",
        "Os fios brilham na fronteira, e a Aranha de Limiar aparece, quieta e atenta.",
    ),
    "creature.confins.cao_nevoa": (
        "O Cão de Névoa se desenha aos poucos, e só os olhos brilhantes denunciam o corpo.",
        "A bruma se parte num rosnado: o Cão de Névoa surge à sua frente, quase transparente.",
    ),
    "creature.confins.casca_reflexo": (
        "A Casca de Reflexo se move na poça, e a imagem dela chega antes do corpo.",
        "No espelho d'água, duas formas se levantam: a Casca de Reflexo escolhe qual delas é real.",
    ),
    "creature.confins.cervo_passo_duplo": (
        "O Cervo de Passo Duplo caminha, e as pegadas aparecem duas vezes, uma atrás da outra.",
        "Um trote em dois tempos: o Cervo de Passo Duplo surge, como se estivesse em dois lugares.",
    ),
    "creature.confins.gralha_duas_sombras": (
        "A Gralha de Duas Sombras grasna, e cada sombra no chão se move por conta própria.",
        "Duas sombras caem sobre a estrada e a Gralha de Duas Sombras pousa entre elas.",
    ),
    "creature.confins.mariposa_sem_horizonte": (
        "A Mariposa sem Horizonte voa em círculos e, de repente, passa a voar até você.",
        "O ar parece não ter fim ao redor dela: a Mariposa sem Horizonte desce devagar.",
    ),
    "creature.confins.sanguessuga_palida": (
        "A Sanguessuga Pálida rasteja pelo chão úmido e se enrola na sua direção.",
        "Um rastro claro surge na terra molhada, e a Sanguessuga Pálida ergue o corpo mole.",
    ),
    "creature.confins.vigia_desfasado": (
        "O Vigia Desfasado aparece diante de você e, no mesmo instante, atrás de você.",
        "O Vigia Desfasado ocupa a estrada num ponto e em outro, e ambos olham para você.",
    ),
    "elite.confins.custodio_desfasado": (
        "O Custódio Desfasado avança, e a sombra dele chega um instante depois do corpo.",
        "O tempo se parte ao meio e o Custódio Desfasado surge entre as duas metades.",
    ),
    "elite.confins.predador_duas_pegadas": (
        "O Predador de Duas Pegadas rosna, e o som parece vir de dois animais.",
        "Marcas duplas surgem na terra, e o Predador de Duas Pegadas se mostra, enorme e calmo.",
    ),
    "elite.confins.viuva_intervalo": (
        "A Viúva de Intervalo estica um fio de uma pausa a outra e desce por ele, devagar.",
        "O instante se alonga, e a Viúva de Intervalo surge no meio dele, de patas armadas.",
    ),
}
