"""Textos das Masmorras (gerado de docs/rascunhos/TEXTOS_MASMORRAS_v2.md; não edite à mão).

Cada texto já está em HTML do Telegram (escapado, em itálico). ``solo``/``group``.
"""

# ruff: noqa: E501

FAMILY_TEXTS = {
    'dungeon.tdo.cripta_ocaso': {
        'entry': {
            'solo': '<i>As portas de pedra da Cripta do Ocaso se fecham atrás de você. O ar tem gosto de fuligem velha. Nos nichos, os nomes foram raspados até restar só o luto. O corredor devolve apenas o som dos seus passos. Adiante, algo ainda revira a cinza.</i>',
            'group': '<i>As portas de pedra da Cripta do Ocaso se fecham atrás do grupo. O ar tem gosto de fuligem velha. Nos nichos, os nomes foram raspados até restar só o luto. O corredor devolve apenas o som dos próprios passos. Adiante, algo ainda revira a cinza.</i>',
        },
        'openings': {
            1: {
                'solo': (
                    '<i>Você pisa num vestíbulo raspado até a pedra nua. Um profanador calcinado revira o chão diante de você.</i>',
                    '<i>Fuligem fresca cobre o vestíbulo, e uma ferramenta quebrada arranha a pedra. O profanador calcinado se vira para você.</i>',
                    '<i>Só restam marcas de raspagem nas paredes. Um profanador calcinado cava onde nada sobrou e para ao sentir você.</i>',
                ),
                'group': (
                    '<i>O grupo pisa num vestíbulo raspado até a pedra nua. Um profanador calcinado revira o chão diante deles.</i>',
                    '<i>Fuligem fresca cobre o vestíbulo, e uma ferramenta quebrada arranha a pedra. O profanador calcinado se vira para o grupo.</i>',
                    '<i>Só restam marcas de raspagem nas paredes. Um profanador calcinado cava onde nada sobrou e para ao sentir o grupo.</i>',
                ),
            },
            2: {
                'solo': (
                    '<i>Ossos amontoados em nichos, cinza suspensa no ar. Um carniçal de fuligem rasteja até você, e um profanador cava logo atrás.</i>',
                    '<i>O ossário cheira a terra remexida e cinza. O carniçal de fuligem arrasta as unhas na pedra, e o profanador calcinado ergue a ferramenta.</i>',
                    '<i>Entre os nichos, a terra foi revirada de novo. Um carniçal de fuligem salta para você, e o profanador calcinado vem junto.</i>',
                ),
                'group': (
                    '<i>Ossos amontoados em nichos, cinza suspensa no ar. Um carniçal de fuligem rasteja até o grupo, e um profanador cava logo atrás.</i>',
                    '<i>O ossário cheira a terra remexida e cinza. O carniçal de fuligem arrasta as unhas na pedra, e o profanador calcinado ergue a ferramenta.</i>',
                    '<i>Entre os nichos, a terra foi revirada de novo. Um carniçal de fuligem salta para o grupo, e o profanador calcinado vem junto.</i>',
                ),
            },
            3: {
                'solo': (
                    '<i>Lápides partidas fecham o corredor à sua frente. Uma delas se solta do chão e avança: o Guardião das Lápides.</i>',
                    '<i>A pedra range, e uma lápide se levanta sem estar fincada. O Guardião das Lápides barra o seu caminho.</i>',
                    '<i>O Guardião das Lápides ergue o peso da própria pedra e marcha na sua direção.</i>',
                ),
                'group': (
                    '<i>Lápides partidas fecham o corredor à frente do grupo. Uma delas se solta do chão e avança: o Guardião das Lápides.</i>',
                    '<i>A pedra range, e uma lápide se levanta sem estar fincada. O Guardião das Lápides barra o caminho do grupo.</i>',
                    '<i>O Guardião das Lápides ergue o peso da própria pedra e marcha na direção do grupo.</i>',
                ),
            },
            4: {
                'solo': (
                    '<i>Três lápides lisas cercam a câmara, sem um nome gravado. Dois profanadores calcinados vêm até você por entre elas.</i>',
                    '<i>Na Câmara dos Nomes, nenhuma pedra tem nome. Dois profanadores calcinados a defendem de você.</i>',
                    '<i>Pedras lisas, cinza no chão, dois profanadores de guarda. Eles avançam como quem protege o que não sabe nomear.</i>',
                ),
                'group': (
                    '<i>Três lápides lisas cercam a câmara, sem um nome gravado. Dois profanadores calcinados vêm até o grupo por entre elas.</i>',
                    '<i>Na Câmara dos Nomes, nenhuma pedra tem nome. Dois profanadores calcinados a defendem do grupo.</i>',
                    '<i>Pedras lisas, cinza no chão, dois profanadores de guarda. Eles avançam como quem protege o que não sabe nomear.</i>',
                ),
            },
            5: {
                'solo': (
                    '<i>A última câmara guarda O Sem-Nome, junto à pedra mais funda. A cinza no chão está intacta, como se ninguém a pisasse há muito. Nada nele diz quem foi: nem nome, nem marca, nem sinal. Ele ergue a cabeça devagar, e o silêncio da câmara se fecha em volta de você. Então ele se vira, sem pressa e sem pergunta.</i>',
                    '<i>O Sem-Nome espera em silêncio e cinza, de pé diante da pedra mais funda. As raspagens nas paredes terminam aos pés dele, como se tudo ali convergisse para esse ponto. Você entra, e nenhum som responde. Só a cinza se agita. Então ele se move, e o peso da câmara inteira se move com ele.</i>',
                    '<i>Uma figura de pé diante da pedra mais funda: O Sem-Nome. O ar tem gosto de luto velho, e o chão guarda marcas de quem ficou parado ali por muito tempo. Nada o impede de ir até você, e nada o apressa. Cada passo dele levanta fuligem que demora a assentar. A câmara parece ter esperado só por isso.</i>',
                    '<i>No fundo da Cripta, a pedra mais funda não tem nome gravado, e O Sem-Nome está de pé junto dela. A luz que chega até ali é pouca e cinzenta. Ele não faz gesto de ameaça nem de súplica: apenas nota a sua presença. Depois, com um arrastar lento de passos, vem ao encontro de você. O luto da câmara se move com ele.</i>',
                ),
                'group': (
                    '<i>A última câmara guarda O Sem-Nome, junto à pedra mais funda. A cinza no chão está intacta, como se ninguém a pisasse há muito. Nada nele diz quem foi: nem nome, nem marca, nem sinal. Ele ergue a cabeça devagar, e o silêncio da câmara se fecha em volta do grupo. Então ele se vira, sem pressa e sem pergunta.</i>',
                    '<i>O Sem-Nome espera em silêncio e cinza, de pé diante da pedra mais funda. As raspagens nas paredes terminam aos pés dele, como se tudo ali convergisse para esse ponto. O grupo entra, e nenhum som responde. Só a cinza se agita. Então ele se move, e o peso da câmara inteira se move com ele.</i>',
                    '<i>Uma figura de pé diante da pedra mais funda: O Sem-Nome. O ar tem gosto de luto velho, e o chão guarda marcas de quem ficou parado ali por muito tempo. Nada o impede de ir até o grupo, e nada o apressa. Cada passo dele levanta fuligem que demora a assentar. A câmara parece ter esperado só por isso.</i>',
                    '<i>No fundo da Cripta, a pedra mais funda não tem nome gravado, e O Sem-Nome está de pé junto dela. A luz que chega até ali é pouca e cinzenta. Ele não faz gesto de ameaça nem de súplica: apenas nota a presença do grupo. Depois, com um arrastar lento de passos, vem ao encontro do grupo. O luto da câmara se move com ele.</i>',
                ),
            },
        },
        'brazier': {
            'solo': '<i>Um fogo baixo resiste entre as pedras. A fuligem ao redor não consegue apagá-lo. Por um instante, o luto da Cripta afrouxa. A cinza esquenta, e a respiração volta ao compasso. Aqui você pode descansar.</i>',
            'group': '<i>Um fogo baixo resiste entre as pedras. A fuligem ao redor não consegue apagá-lo. Por um instante, o luto da Cripta afrouxa. A cinza esquenta, e a respiração volta ao compasso. Aqui o grupo pode descansar.</i>',
        },
        'defeat_brazier': {
            'solo': (
                '<i>Você cai, e a escuridão da Cripta se fecha por cima de você. Então o frio recua. Longe dali, o último Braseiro ainda arde, e o fogo chama de volta o que restou. A cinza se recompõe: o fôlego volta, as feridas se fecham, e você acorda junto às brasas.</i>',
                '<i>Você cai, e a cinza cobre os seus olhos. Não há dor, só o peso do luto. Então um estalo de brasa corta o escuro. O último Braseiro costura você de volta: fôlego, osso e pele. Você acorda ao lado do fogo, com o corpo refeito.</i>',
                '<i>O Ocaso toma você por inteiro, e a Cripta guarda silêncio. Mas o último Braseiro não esqueceu. Ele ergue você da fuligem, pedaço a pedaço, como quem devolve um nome. O calor traz o fôlego e fecha as feridas. A Cripta continua à espera.</i>',
            ),
            'group': (
                '<i>O último do grupo cai, e a escuridão da Cripta se fecha por cima de todos. Então o frio recua. Longe dali, o último Braseiro ainda arde, e o fogo chama de volta o que restou. A cinza se recompõe: o fôlego volta, as feridas se fecham, e todos acordam junto às brasas.</i>',
                '<i>O último do grupo cai, e a cinza cobre os olhos de todos. Não há dor, só o peso do luto. Então um estalo de brasa corta o escuro. O último Braseiro costura cada um de volta: fôlego, osso e pele. Todos acordam ao lado do fogo, com o corpo refeito.</i>',
                '<i>O Ocaso toma o grupo por inteiro, e a Cripta guarda silêncio. Mas o último Braseiro não esqueceu. Ele ergue cada um da fuligem, pedaço a pedaço, como quem devolve um nome. O calor traz o fôlego e fecha as feridas. A Cripta continua à espera.</i>',
            ),
        },
        'defeat_final': {
            'solo': '<i>Você cai, e o silêncio toma os corredores. Sem um Braseiro aceso, nenhum fogo vem chamar. As portas da Cripta permanecem fechadas atrás de você, e a fuligem cobre o que ficou. As recompensas provisórias da incursão foram perdidas. O que você viu e aprendeu aqui fica com você.</i>',
            'group': '<i>O último do grupo cai, e o silêncio toma os corredores. Sem um Braseiro aceso, nenhum fogo vem chamar. As portas da Cripta permanecem fechadas atrás dos derrotados, e a fuligem cobre o que ficou. As recompensas provisórias da incursão foram perdidas. O que foi visto e aprendido aqui fica com cada um.</i>',
        },
        'expired': {
            'solo': '<i>A Cripta esperou, e o tempo dentro dela correu mais depressa que o seu. As pedras voltaram a se fechar sobre o caminho. A fuligem assentou nos degraus e apagou o rastro de quem passou. Dos passos que não chegaram ao fim, sobrou só o eco.</i>',
            'group': '<i>A Cripta esperou, e o tempo dentro dela correu mais depressa que o do grupo. As pedras voltaram a se fechar sobre o caminho. A fuligem assentou nos degraus e apagou o rastro de quem passou. Dos passos que não chegaram ao fim, sobrou só o eco.</i>',
        },
        'abandon': {
            'solo': '<i>Ainda dá para voltar. Mas a Cripta não espera por quem a deixa. A fuligem cobre os passos assim que eles se afastam. Se você sair agora, esta incursão se encerra.</i>',
            'group': '<i>Ainda dá para voltar. Mas a Cripta não espera por quem a deixa. A fuligem cobre os passos assim que eles se afastam. Se você sair agora, a sua incursão se encerra, e a expedição dos demais continua sem você.</i>',
        },
        'completed': {
            'solo': '<i>A figura da última câmara silencia. A pressão que ocupava os corredores se desfaz aos poucos. A cinza assenta, e as pedras da Cripta voltam a pesar só o que pesa o tempo. Nenhum nome foi devolvido, mas o caminho ficou livre. Você atravessou o Ocaso e saiu.</i>',
            'group': '<i>A figura da última câmara silencia. A pressão que ocupava os corredores se desfaz aos poucos. A cinza assenta, e as pedras da Cripta voltam a pesar só o que pesa o tempo. Nenhum nome foi devolvido, mas o caminho ficou livre. O grupo atravessou o Ocaso e saiu.</i>',
        },
    },
    'dungeon.tdo.galerias_vigia': {
        'entry': {
            'solo': '<i>A porta das Galerias do Vigia se fecha atrás de você sem ruído. Abaixo das Ruínas, o ar é seco e parado. As lâmpadas estão apagadas, mas os corredores seguem alinhados, limpos de poeira. Algo ainda mantém tudo em ordem. Você avança dentro de uma rotina que não é sua.</i>',
            'group': '<i>A porta das Galerias do Vigia se fecha atrás do grupo sem ruído. Abaixo das Ruínas, o ar é seco e parado. As lâmpadas estão apagadas, mas os corredores seguem alinhados, limpos de poeira. Algo ainda mantém tudo em ordem. O grupo avança dentro de uma rotina que não é sua.</i>',
        },
        'openings': {
            1: {
                'solo': (
                    '<i>O corredor segue reto, riscado de rachaduras. Um vigia rachado faz a ronda e vem na sua direção.</i>',
                    '<i>Rachaduras antigas cortam a pedra. A ronda do vigia rachado cruza o seu caminho, no mesmo passo de sempre.</i>',
                    '<i>A rotina do corredor não se interrompe. Um vigia rachado o percorre e para diante de você.</i>',
                ),
                'group': (
                    '<i>O corredor segue reto, riscado de rachaduras. Um vigia rachado faz a ronda e vem na direção do grupo.</i>',
                    '<i>Rachaduras antigas cortam a pedra. A ronda do vigia rachado cruza o caminho do grupo, no mesmo passo de sempre.</i>',
                    '<i>A rotina do corredor não se interrompe. Um vigia rachado o percorre e para diante do grupo.</i>',
                ),
            },
            2: {
                'solo': (
                    '<i>Dois caminhos se cruzam, e cada um tem o seu posto. Um vigia rachado e um custódio sem rosto fecham a junção diante de você.</i>',
                    '<i>Na junção, a guarda se divide: o vigia rachado à frente, o custódio sem rosto ao lado. Nenhum dos dois cede passagem a você.</i>',
                    '<i>Nenhum posto está vago. O vigia rachado e o custódio sem rosto seguem o protocolo, e você é a exceção.</i>',
                ),
                'group': (
                    '<i>Dois caminhos se cruzam, e cada um tem o seu posto. Um vigia rachado e um custódio sem rosto fecham a junção diante do grupo.</i>',
                    '<i>Na junção, a guarda se divide: o vigia rachado à frente, o custódio sem rosto ao lado. Nenhum dos dois cede passagem ao grupo.</i>',
                    '<i>Nenhum posto está vago. O vigia rachado e o custódio sem rosto seguem o protocolo, e o grupo é a exceção.</i>',
                ),
            },
            3: {
                'solo': (
                    '<i>Este vigia não tem uma só rachadura. A guarda dele está inteira, e vem até você.</i>',
                    '<i>Um vigia íntegro, sem falha na pedra. O protocolo corre nele sem atrito, e o passo é na sua direção.</i>',
                    '<i>O vigia íntegro avança no compasso exato da ronda. Nada nele hesita diante de você.</i>',
                ),
                'group': (
                    '<i>Este vigia não tem uma só rachadura. A guarda dele está inteira, e vem até o grupo.</i>',
                    '<i>Um vigia íntegro, sem falha na pedra. O protocolo corre nele sem atrito, e o passo é na direção do grupo.</i>',
                    '<i>O vigia íntegro avança no compasso exato da ronda. Nada nele hesita diante do grupo.</i>',
                ),
            },
            4: {
                'solo': (
                    '<i>Os condutores de guarda mantêm a câmara em funcionamento. Entre eles, um preceptor rachado tenta restabelecer a ordem, e você a perturba.</i>',
                    '<i>A câmara trabalha em silêncio, mantida pelos condutores de guarda. O preceptor rachado se volta para você e tenta restabelecer a ordem.</i>',
                    '<i>Condutores alinhados nas paredes sustentam a câmara. Um preceptor rachado avança para restabelecer a ordem que você quebrou.</i>',
                ),
                'group': (
                    '<i>Os condutores de guarda mantêm a câmara em funcionamento. Entre eles, um preceptor rachado tenta restabelecer a ordem, e o grupo a perturba.</i>',
                    '<i>A câmara trabalha em silêncio, mantida pelos condutores de guarda. O preceptor rachado se volta para o grupo e tenta restabelecer a ordem.</i>',
                    '<i>Condutores alinhados nas paredes sustentam a câmara. Um preceptor rachado avança para restabelecer a ordem que o grupo quebrou.</i>',
                ),
            },
            5: {
                'solo': (
                    '<i>O Primeiro Selo está logo adiante, e o corredor se alinha até ele como num desenho antigo. Fragmentos de guarda cercam a pedra em formação exata. O Custódio do Primeiro Selo segue o protocolo que lhe resta. Não há raiva no que ele faz, só rotina, e a rotina agora inclui você. Ele avança para fechar a passagem.</i>',
                    '<i>Fragmentos de guarda cercam o selo, cada um no posto marcado no chão. O Custódio do Primeiro Selo mantém o seu, como manteve em todos os ciclos anteriores. Ele não pergunta quem você é, porque o protocolo não prevê a pergunta. Algo estala nas juntas dele, e a guarda inteira se ajusta ao mesmo tempo. A ordem antiga se fecha sobre você.</i>',
                    '<i>Ordem antiga, último posto. O Custódio do Primeiro Selo se move para barrar você, num gesto repetido mil vezes sem testemunha. As lâmpadas seguem apagadas, e mesmo assim tudo está no lugar. Os fragmentos ao redor giram em silêncio, conferindo posições. Nada ali sente, tudo ali cumpre. E o cumprimento agora aponta para você.</i>',
                    '<i>No fim das Galerias, o Primeiro Selo repousa sob uma luz que não vem de lugar nenhum. O Custódio do Primeiro Selo o guarda como a rotina manda, de passo medido e braços alinhados. Os fragmentos de guarda se erguem do chão ao redor dele, um a um. Você é uma irregularidade, e a rotina tem resposta para irregularidades. Ele vem aplicá-la.</i>',
                ),
                'group': (
                    '<i>O Primeiro Selo está logo adiante, e o corredor se alinha até ele como num desenho antigo. Fragmentos de guarda cercam a pedra em formação exata. O Custódio do Primeiro Selo segue o protocolo que lhe resta. Não há raiva no que ele faz, só rotina, e a rotina agora inclui o grupo. Ele avança para fechar a passagem.</i>',
                    '<i>Fragmentos de guarda cercam o selo, cada um no posto marcado no chão. O Custódio do Primeiro Selo mantém o seu, como manteve em todos os ciclos anteriores. Ele não pergunta quem vocês são, porque o protocolo não prevê a pergunta. Algo estala nas juntas dele, e a guarda inteira se ajusta ao mesmo tempo. A ordem antiga se fecha sobre o grupo.</i>',
                    '<i>Ordem antiga, último posto. O Custódio do Primeiro Selo se move para barrar o grupo, num gesto repetido mil vezes sem testemunha. As lâmpadas seguem apagadas, e mesmo assim tudo está no lugar. Os fragmentos ao redor giram em silêncio, conferindo posições. Nada ali sente, tudo ali cumpre. E o cumprimento agora aponta para o grupo.</i>',
                    '<i>No fim das Galerias, o Primeiro Selo repousa sob uma luz que não vem de lugar nenhum. O Custódio do Primeiro Selo o guarda como a rotina manda, de passo medido e braços alinhados. Os fragmentos de guarda se erguem do chão ao redor dele, um a um. O grupo é uma irregularidade, e a rotina tem resposta para irregularidades. Ele vem aplicá-la.</i>',
                ),
            },
        },
        'brazier': {
            'solo': '<i>Um fogo pequeno arde onde a pedra fria dá lugar a um canto seco. Nenhuma ronda chega até aqui. O protocolo das Galerias parece não prever essa chama. A luz é irregular, e por isso mesmo viva. Aqui você pode descansar.</i>',
            'group': '<i>Um fogo pequeno arde onde a pedra fria dá lugar a um canto seco. Nenhuma ronda chega até aqui. O protocolo das Galerias parece não prever essa chama. A luz é irregular, e por isso mesmo viva. Aqui o grupo pode descansar.</i>',
        },
        'defeat_brazier': {
            'solo': (
                '<i>Você cai, e a guarda segue em frente, sem pressa e sem pausa. A pedra fria é a última coisa que você sente. Então uma luz irregular atravessa a ordem dos corredores. O último Braseiro traz você de volta: o fôlego retorna, e as feridas se fecham ao calor do fogo.</i>',
                '<i>Você cai, e o protocolo registra a queda como mais um posto vazio. Nada nas Galerias se abala. Mas o último Braseiro arde fora da regra, e é a ele que você volta. A chama recompõe o que a pedra quebrou, e você acorda de fôlego refeito.</i>',
                '<i>Você cai, e a ronda passa por cima do seu silêncio. Longe da ordem, o último Braseiro guarda uma brasa para você. Ela puxa você da pedra fria, devagar, e devolve o calor ao corpo. As feridas se fecham, e as Galerias seguem como estavam.</i>',
            ),
            'group': (
                '<i>O último do grupo cai, e a guarda segue em frente, sem pressa e sem pausa. A pedra fria é a última coisa que todos sentem. Então uma luz irregular atravessa a ordem dos corredores. O último Braseiro traz todos de volta: o fôlego retorna, e as feridas se fecham ao calor do fogo.</i>',
                '<i>O último do grupo cai, e o protocolo registra a queda como mais um posto vazio. Nada nas Galerias se abala. Mas o último Braseiro arde fora da regra, e é a ele que todos voltam. A chama recompõe o que a pedra quebrou, e todos acordam de fôlego refeito.</i>',
                '<i>O grupo tomba, e a ronda passa por cima do silêncio. Longe da ordem, o último Braseiro guarda uma brasa para cada um. Ela puxa todos da pedra fria, devagar, e devolve o calor ao corpo. As feridas se fecham, e as Galerias seguem como estavam.</i>',
            ),
        },
        'defeat_final': {
            'solo': '<i>Você cai, e a guarda retoma a ronda como se nada tivesse passado. Sem um Braseiro aceso, não há retorno. As Galerias se fecham atrás de você, no mesmo compasso de sempre. As recompensas provisórias da incursão foram perdidas. O que você viu aqui fica com você.</i>',
            'group': '<i>O último do grupo cai, e a guarda retoma a ronda como se nada tivesse passado. Sem um Braseiro aceso, não há retorno. As Galerias se fecham atrás dos derrotados, no mesmo compasso de sempre. As recompensas provisórias da incursão foram perdidas. O que foi visto aqui fica com cada um.</i>',
        },
        'expired': {
            'solo': '<i>As Galerias não esperam, e o protocolo seguiu sem ninguém para cumpri-lo diante dele. As passagens se fecharam, uma a uma. A poeira voltou aos corredores na ordem em que saiu. Não restou sinal de que você esteve ali.</i>',
            'group': '<i>As Galerias não esperam, e o protocolo seguiu sem ninguém para cumpri-lo diante dele. As passagens se fecharam, uma a uma. A poeira voltou aos corredores na ordem em que saiu. Não restou sinal de que o grupo esteve ali.</i>',
        },
        'abandon': {
            'solo': '<i>Ainda dá para voltar. Mas as Galerias não guardam lugar para quem sai. O posto de quem parte é fechado, e a ronda segue. Se você deixá-las agora, esta incursão se encerra.</i>',
            'group': '<i>Ainda dá para voltar. Mas as Galerias não guardam lugar para quem sai. O posto de quem parte é fechado, e a ronda segue. Se você deixá-las agora, a sua incursão se encerra, e a expedição dos demais continua sem você.</i>',
        },
        'completed': {
            'solo': '<i>O Custódio do Primeiro Selo para. Pela primeira vez, a ronda não recomeça. A pressão da ordem antiga cede nos corredores, e as Galerias voltam ao silêncio. Nenhuma voz ordena que você fique. Você saiu delas com o que veio buscar.</i>',
            'group': '<i>O Custódio do Primeiro Selo para. Pela primeira vez, a ronda não recomeça. A pressão da ordem antiga cede nos corredores, e as Galerias voltam ao silêncio. Nenhuma voz ordena que o grupo fique. O grupo saiu delas com o que veio buscar.</i>',
        },
    },
    'dungeon.vde.fosso_raizes': {
        'entry': {
            'solo': '<i>A passarela range sob os seus pés, e o Fosso das Raízes se abre abaixo da Mata Suspensa. Raízes cruzam o vazio como cordas esticadas. Em cada nó amarrado, alguém deixou uma marca de passagem. Lá embaixo, a escuridão não mostra fundo. Você segue pelo único caminho que ainda sustenta peso.</i>',
            'group': '<i>A passarela range sob os pés do grupo, e o Fosso das Raízes se abre abaixo da Mata Suspensa. Raízes cruzam o vazio como cordas esticadas. Em cada nó amarrado, alguém deixou uma marca de passagem. Lá embaixo, a escuridão não mostra fundo. O grupo segue pelo único caminho que ainda sustenta peso.</i>',
        },
        'openings': {
            1: {
                'solo': (
                    '<i>A passagem pende de fios e cipós. Uma aranha de cipó desce por eles até você.</i>',
                    '<i>Um fio vibra sob os seus pés. A aranha de cipó já sabe que você chegou.</i>',
                    '<i>Cipós cruzam o caminho como uma teia aberta. A aranha de cipó se move por eles em sua direção.</i>',
                ),
                'group': (
                    '<i>A passagem pende de fios e cipós. Uma aranha de cipó desce por eles até o grupo.</i>',
                    '<i>Um fio vibra sob os pés do grupo. A aranha de cipó já sabe que ele chegou.</i>',
                    '<i>Cipós cruzam o caminho como uma teia aberta. A aranha de cipó se move por eles em direção ao grupo.</i>',
                ),
            },
            2: {
                'solo': (
                    '<i>No emaranhado, as raízes seguram um peregrino enredado. Uma aranha de cipó cuida do que prendeu e avança sobre você.</i>',
                    '<i>Raiz sobre raiz, e um peregrino enredado no meio. A aranha de cipó se aproxima de você.</i>',
                    '<i>O emaranhado aperta de todos os lados. Um peregrino enredado e uma aranha de cipó fecham a passagem diante de você.</i>',
                ),
                'group': (
                    '<i>No emaranhado, as raízes seguram um peregrino enredado. Uma aranha de cipó cuida do que prendeu e avança sobre o grupo.</i>',
                    '<i>Raiz sobre raiz, e um peregrino enredado no meio. A aranha de cipó se aproxima do grupo.</i>',
                    '<i>O emaranhado aperta de todos os lados. Um peregrino enredado e uma aranha de cipó fecham a passagem diante do grupo.</i>',
                ),
            },
            3: {
                'solo': (
                    '<i>Fios grossos descem do alto. A Tecelã do Fosso trabalha a trama e puxa você para ela.</i>',
                    '<i>O ar do fosso é feito de fio. A Tecelã do Fosso espera no centro da trama, e você está nela.</i>',
                    '<i>Cada corda do vão responde a um toque seu. A Tecelã do Fosso puxa o fio.</i>',
                ),
                'group': (
                    '<i>Fios grossos descem do alto. A Tecelã do Fosso trabalha a trama e puxa o grupo para ela.</i>',
                    '<i>O ar do fosso é feito de fio. A Tecelã do Fosso espera no centro da trama, e o grupo está nela.</i>',
                    '<i>Cada corda do vão responde a um toque do grupo. A Tecelã do Fosso puxa o fio.</i>',
                ),
            },
            4: {
                'solo': (
                    '<i>Três nós de raiz pulsam em volta da câmara. Uma casca errante se desloca entre eles, rumo a você.</i>',
                    '<i>O emaranhado bate como um pulso lento. A casca errante guarda os nós pulsantes e fecha o caminho diante de você.</i>',
                    '<i>Nós de raiz latejam na penumbra. A casca errante caminha sobre o que eles sustentam, e vem até você.</i>',
                ),
                'group': (
                    '<i>Três nós de raiz pulsam em volta da câmara. Uma casca errante se desloca entre eles, rumo ao grupo.</i>',
                    '<i>O emaranhado bate como um pulso lento. A casca errante guarda os nós pulsantes e fecha o caminho diante do grupo.</i>',
                    '<i>Nós de raiz latejam na penumbra. A casca errante caminha sobre o que eles sustentam, e vem até o grupo.</i>',
                ),
            },
            5: {
                'solo': (
                    '<i>Do alto, O Que Pende desce sobre o vão, devagar, sustentado por cordas de raiz que rangem no escuro. O ar sobe do fundo, úmido e frio. As raízes que o seguram se estendem pela passarela como braços sem pressa. Você sente o chão tremer a cada nó que se solta. Ele pende a poucos passos, e o vão inteiro se inclina para você.</i>',
                    '<i>O fundo do Fosso é feito de cordas, e O Que Pende balança no meio delas como um peso esquecido. Cada raiz que o sustenta vibra, e a vibração corre pela passarela até os seus pés. Embaixo dele não há chão, só a escuridão que não mostra fundo. Ele gira devagar e encontra você ao alcance. As raízes começam a se esticar.</i>',
                    '<i>A última passarela termina no vão, e O Que Pende o ocupa por inteiro. Folhas secas caem do corpo dele e demoram a sumir lá embaixo. As raízes de sustentação se enrolam nas vigas, testando a firmeza de cada uma. Ele se volta para você com o balanço lento de quem nunca precisou de chão firme. O vão fica estreito de repente.</i>',
                    '<i>Algo enorme pende do teto do Fosso, preso por raízes grossas como mastros. O Que Pende não tem pressa, porque nada o puxa para baixo e nada o faz subir. As marcas de passagem deixadas nos nós antigos terminam aqui, aos pés dele. Você pisa onde ninguém voltou para anotar. As raízes se soltam do alto e descem em direção a você.</i>',
                ),
                'group': (
                    '<i>Do alto, O Que Pende desce sobre o vão, devagar, sustentado por cordas de raiz que rangem no escuro. O ar sobe do fundo, úmido e frio. As raízes que o seguram se estendem pela passarela como braços sem pressa. O grupo sente o chão tremer a cada nó que se solta. Ele pende a poucos passos, e o vão inteiro se inclina para o grupo.</i>',
                    '<i>O fundo do Fosso é feito de cordas, e O Que Pende balança no meio delas como um peso esquecido. Cada raiz que o sustenta vibra, e a vibração corre pela passarela até os pés do grupo. Embaixo dele não há chão, só a escuridão que não mostra fundo. Ele gira devagar e encontra o grupo ao alcance. As raízes começam a se esticar.</i>',
                    '<i>A última passarela termina no vão, e O Que Pende o ocupa por inteiro. Folhas secas caem do corpo dele e demoram a sumir lá embaixo. As raízes de sustentação se enrolam nas vigas, testando a firmeza de cada uma. Ele se volta para o grupo com o balanço lento de quem nunca precisou de chão firme. O vão fica estreito de repente.</i>',
                    '<i>Algo enorme pende do teto do Fosso, preso por raízes grossas como mastros. O Que Pende não tem pressa, porque nada o puxa para baixo e nada o faz subir. As marcas de passagem deixadas nos nós antigos terminam aqui, aos pés dele. O grupo pisa onde ninguém voltou para anotar. As raízes se soltam do alto e descem em direção ao grupo.</i>',
                ),
            },
        },
        'brazier': {
            'solo': '<i>Um fogo pequeno arde num nó de raízes secas. A brasa não alcança o fundo do Fosso, mas segura a escuridão à distância. As cordas ao redor param de balançar. Por um momento, nada puxa para baixo. Aqui você pode descansar.</i>',
            'group': '<i>Um fogo pequeno arde num nó de raízes secas. A brasa não alcança o fundo do Fosso, mas segura a escuridão à distância. As cordas ao redor param de balançar. Por um momento, nada puxa para baixo. Aqui o grupo pode descansar.</i>',
        },
        'defeat_brazier': {
            'solo': (
                '<i>Você cai, e o Fosso recebe você sem fazer ruído. A queda é longa, até que uma corda se estica e segura. Acima, o último Braseiro ainda arde, e o fogo puxa você de volta, nó a nó. O fôlego retorna, as feridas se fecham, e você abre os olhos junto às brasas.</i>',
                '<i>Você escorrega da passarela, e o vazio é largo e frio. Nenhuma raiz o alcança, até que uma brasa clareia lá no alto. O último Braseiro lança um fio de calor e iça você pela escuridão. Quando o chão volta, o corpo está refeito.</i>',
                '<i>Você cai, e as raízes do Fosso se fecham sobre o seu silêncio. Mas um nó ainda guarda fogo, e o último Braseiro o chama. Ele desata você da escuridão, laço por laço, e o fôlego volta com o calor. As feridas se fecham, e o Fosso espera.</i>',
            ),
            'group': (
                '<i>O último do grupo cai, e o Fosso recebe todos sem fazer ruído. A queda é longa, até que uma corda se estica e segura. Acima, o último Braseiro ainda arde, e o fogo puxa todos de volta, nó a nó. O fôlego retorna, as feridas se fecham, e os olhos se abrem junto às brasas.</i>',
                '<i>O grupo escorrega da passarela, e o vazio é largo e frio. Nenhuma raiz o alcança, até que uma brasa clareia lá no alto. O último Braseiro lança um fio de calor e iça todos pela escuridão. Quando o chão volta, os corpos estão refeitos.</i>',
                '<i>O último do grupo cai, e as raízes do Fosso se fecham sobre o silêncio. Mas um nó ainda guarda fogo, e o último Braseiro o chama. Ele desata cada um da escuridão, laço por laço, e o fôlego volta com o calor. As feridas se fecham, e o Fosso espera.</i>',
            ),
        },
        'defeat_final': {
            'solo': '<i>Você cai, e nenhuma corda se estica para segurar. Sem um Braseiro aceso, o Fosso não devolve o que recebe. A passarela se refaz sobre o vazio, como se ninguém a tivesse pisado. As recompensas provisórias da incursão foram perdidas. O que você viu e aprendeu aqui fica com você.</i>',
            'group': '<i>O último do grupo cai, e nenhuma corda se estica para segurar. Sem um Braseiro aceso, o Fosso não devolve o que recebe. A passarela se refaz sobre o vazio, como se ninguém a tivesse pisado. As recompensas provisórias da incursão foram perdidas. O que foi visto e aprendido aqui fica com cada um.</i>',
        },
        'expired': {
            'solo': '<i>O Fosso esperou, e as raízes não esperam ninguém. Os nós se apertaram sobre o caminho, um depois do outro. A passarela voltou a ser só raiz e vazio. A marca da sua passagem ficou no último nó, e mais nada.</i>',
            'group': '<i>O Fosso esperou, e as raízes não esperam ninguém. Os nós se apertaram sobre o caminho, um depois do outro. A passarela voltou a ser só raiz e vazio. A marca da passagem do grupo ficou no último nó, e mais nada.</i>',
        },
        'abandon': {
            'solo': '<i>Ainda dá para subir. Mas o Fosso não segura a corda de quem se solta. Cada nó que você deixa para trás se aperta de novo. Se sair agora, esta incursão se encerra.</i>',
            'group': '<i>Ainda dá para subir. Mas o Fosso não segura a corda de quem se solta. Cada nó que você deixa para trás se aperta de novo. Se sair agora, a sua incursão se encerra, e a expedição dos demais continua sem você.</i>',
        },
        'completed': {
            'solo': '<i>O Que Pende afrouxa e cede. As cordas do Fosso perdem a tensão, uma a uma, e se calam. O vão volta a ser só altura e escuro. A Mata Suspensa respira acima, e as passarelas seguram de novo. Você subiu do Fosso com o que veio buscar.</i>',
            'group': '<i>O Que Pende afrouxa e cede. As cordas do Fosso perdem a tensão, uma a uma, e se calam. O vão volta a ser só altura e escuro. A Mata Suspensa respira acima, e as passarelas seguram de novo. O grupo subiu do Fosso com o que veio buscar.</i>',
        },
    },
    'dungeon.vde.santuario_no_antigo': {
        'entry': {
            'solo': '<i>Você desce pelo Claustro das Raízes até o Santuário do Nó Antigo. O nome é moderno, e a estrutura é bem mais velha. Pedra lavrada e raiz viva dividem o mesmo espaço, e nenhuma das duas cede. As raízes passam por dentro das paredes como se sempre tivessem estado ali. Algo ainda protege o que elas apertam.</i>',
            'group': '<i>O grupo desce pelo Claustro das Raízes até o Santuário do Nó Antigo. O nome é moderno, e a estrutura é bem mais velha. Pedra lavrada e raiz viva dividem o mesmo espaço, e nenhuma das duas cede. As raízes passam por dentro das paredes como se sempre tivessem estado ali. Algo ainda protege o que elas apertam.</i>',
        },
        'openings': {
            1: {
                'solo': (
                    '<i>A galeria está estrangulada por raízes. Um vigia enraizado ainda ocupa o posto e se volta para você.</i>',
                    '<i>Pedra e raiz apertam o corredor. O vigia enraizado não se afasta, e barra o seu caminho.</i>',
                    '<i>Raízes cobrem a ronda do vigia enraizado, mas o passo dele continua o mesmo, rumo a você.</i>',
                ),
                'group': (
                    '<i>A galeria está estrangulada por raízes. Um vigia enraizado ainda ocupa o posto e se volta para o grupo.</i>',
                    '<i>Pedra e raiz apertam o corredor. O vigia enraizado não se afasta, e barra o caminho do grupo.</i>',
                    '<i>Raízes cobrem a ronda do vigia enraizado, mas o passo dele continua o mesmo, rumo ao grupo.</i>',
                ),
            },
            2: {
                'solo': (
                    '<i>As raízes invadiram a câmara. Um vigia enraizado guarda o que resta, e uma casca errante vem até você.</i>',
                    '<i>Na câmara invadida, a pedra perde espaço. O vigia enraizado e a casca errante se movem juntos contra você.</i>',
                    '<i>A raiz entrou onde nem a porta deixava. Um vigia enraizado e uma casca errante fecham o seu caminho.</i>',
                ),
                'group': (
                    '<i>As raízes invadiram a câmara. Um vigia enraizado guarda o que resta, e uma casca errante vem até o grupo.</i>',
                    '<i>Na câmara invadida, a pedra perde espaço. O vigia enraizado e a casca errante se movem juntos contra o grupo.</i>',
                    '<i>A raiz entrou onde nem a porta deixava. Um vigia enraizado e uma casca errante fecham o caminho do grupo.</i>',
                ),
            },
            3: {
                'solo': (
                    '<i>Um custódio enredado se ergue entre as raízes. Elas o prendem e o sustentam ao mesmo tempo, e ele avança para você.</i>',
                    '<i>O Custódio Enredado mantém o posto, preso numa trama de raiz e pedra. Você entra no alcance dele.</i>',
                    '<i>Raízes cruzam o corpo do custódio enredado. Ele vem mesmo assim, na sua direção.</i>',
                ),
                'group': (
                    '<i>Um custódio enredado se ergue entre as raízes. Elas o prendem e o sustentam ao mesmo tempo, e ele avança para o grupo.</i>',
                    '<i>O Custódio Enredado mantém o posto, preso numa trama de raiz e pedra. O grupo entra no alcance dele.</i>',
                    '<i>Raízes cruzam o corpo do custódio enredado. Ele vem mesmo assim, na direção do grupo.</i>',
                ),
            },
            4: {
                'solo': (
                    '<i>Quatro raízes grossas cruzam a câmara. O Prelado Enraizado ocupa o centro delas e se volta para você.</i>',
                    '<i>A câmara é sustentada por quatro raízes. O prelado enraizado se move entre elas até você.</i>',
                    '<i>As raízes de contenção seguram o teto. O prelado enraizado avança por baixo delas, rumo a você.</i>',
                ),
                'group': (
                    '<i>Quatro raízes grossas cruzam a câmara. O Prelado Enraizado ocupa o centro delas e se volta para o grupo.</i>',
                    '<i>A câmara é sustentada por quatro raízes. O prelado enraizado se move entre elas até o grupo.</i>',
                    '<i>As raízes de contenção seguram o teto. O prelado enraizado avança por baixo delas, rumo ao grupo.</i>',
                ),
            },
            5: {
                'solo': (
                    '<i>No ponto mais fundo, as raízes se juntam num nó tão grosso que a câmara parece ter crescido em torno dele. Pedra lavrada e madeira viva se espremem sem ceder uma à outra. O Guardião do Nó Antigo protege o que o nó prende, como sempre fez. Selos de raiz brilham fraco no chão ao redor dele. Ele se desloca e vem até você, pisando devagar sobre as raízes.</i>',
                    '<i>O Nó Antigo pesa sobre a última câmara, e cada raiz que entra nele parece vir de um lugar diferente. O ar tem cheiro de seiva velha e de pedra molhada. O Guardião do Nó Antigo se desprende do nó com um estalo seco de madeira. Os selos radiculares no chão se acendem, um por um. Ele se desloca para barrar você, e a câmara aperta.</i>',
                    '<i>Selos de raiz marcam o chão em círculos que ninguém desenhou. O Guardião do Nó Antigo espera sobre eles, imóvel, com a casca marcada por anos sem conta. Você pisa no limite do primeiro selo, e a madeira estala em resposta. Fios de raiz se levantam da pedra, atentos. A espera dele acaba onde começa o passo de você.</i>',
                    '<i>A última câmara do Santuário é um só nó: raízes, pedra e sombra enroscadas. O Guardião do Nó Antigo é feito desse mesmo emaranhado e não se distingue dele até se mexer. Quando se mexe, o chão inteiro acompanha. Ele protege o que o nó guarda, sem que ninguém saiba mais o quê. Agora o peso lento dele recai sobre você.</i>',
                ),
                'group': (
                    '<i>No ponto mais fundo, as raízes se juntam num nó tão grosso que a câmara parece ter crescido em torno dele. Pedra lavrada e madeira viva se espremem sem ceder uma à outra. O Guardião do Nó Antigo protege o que o nó prende, como sempre fez. Selos de raiz brilham fraco no chão ao redor dele. Ele se desloca e vem até o grupo, pisando devagar sobre as raízes.</i>',
                    '<i>O Nó Antigo pesa sobre a última câmara, e cada raiz que entra nele parece vir de um lugar diferente. O ar tem cheiro de seiva velha e de pedra molhada. O Guardião do Nó Antigo se desprende do nó com um estalo seco de madeira. Os selos radiculares no chão se acendem, um por um. Ele se desloca para barrar o grupo, e a câmara aperta.</i>',
                    '<i>Selos de raiz marcam o chão em círculos que ninguém desenhou. O Guardião do Nó Antigo espera sobre eles, imóvel, com a casca marcada por anos sem conta. O grupo pisa no limite do primeiro selo, e a madeira estala em resposta. Fios de raiz se levantam da pedra, atentos. A espera dele acaba onde começa o passo do grupo.</i>',
                    '<i>A última câmara do Santuário é um só nó: raízes, pedra e sombra enroscadas. O Guardião do Nó Antigo é feito desse mesmo emaranhado e não se distingue dele até se mexer. Quando se mexe, o chão inteiro acompanha. Ele protege o que o nó guarda, sem que ninguém saiba mais o quê. Agora o peso lento dele recai sobre o grupo.</i>',
                ),
            },
        },
        'brazier': {
            'solo': '<i>Um fogo baixo arde entre duas raízes grossas. A pedra velha guarda o calor sem pedir nada em troca. O Nó Antigo continua adiante, mas aqui o ar é só ar. Raiz e brasa ficam lado a lado em silêncio. Aqui você pode descansar.</i>',
            'group': '<i>Um fogo baixo arde entre duas raízes grossas. A pedra velha guarda o calor sem pedir nada em troca. O Nó Antigo continua adiante, mas aqui o ar é só ar. Raiz e brasa ficam lado a lado em silêncio. Aqui o grupo pode descansar.</i>',
        },
        'defeat_brazier': {
            'solo': (
                '<i>Você cai, e as raízes se fecham sobre você como mãos de madeira. Por um tempo, só há pressão e escuro. Então o calor chega, de longe, de um fogo que nunca se apagou. O último Braseiro puxa você de volta pela terra: o fôlego retorna, as feridas se fecham, e você desperta ao lado das brasas.</i>',
                '<i>Você cai, e a pedra do Santuário esfria sob o seu peso. As raízes seguram você, mas não apertam. Então uma brasa distante afrouxa cada fio. O último Braseiro desenterra você do escuro, e o corpo volta ao calor, refeito.</i>',
                '<i>Você cai, e o Nó Antigo guarda você em silêncio. O tempo ali é de raiz, lento e sem pressa. Mas o último Braseiro tem um tempo mais curto, e é esse que vence. O fogo traz você à superfície, com o fôlego de volta e as feridas fechadas.</i>',
            ),
            'group': (
                '<i>O último do grupo cai, e as raízes se fecham sobre todos como mãos de madeira. Por um tempo, só há pressão e escuro. Então o calor chega, de longe, de um fogo que nunca se apagou. O último Braseiro puxa todos de volta pela terra: o fôlego retorna, as feridas se fecham, e todos despertam ao lado das brasas.</i>',
                '<i>O último do grupo cai, e a pedra do Santuário esfria sob o peso de todos. As raízes seguram, mas não apertam. Então uma brasa distante afrouxa cada fio. O último Braseiro desenterra o grupo do escuro, e os corpos voltam ao calor, refeitos.</i>',
                '<i>O grupo cai, e o Nó Antigo o guarda em silêncio. O tempo ali é de raiz, lento e sem pressa. Mas o último Braseiro tem um tempo mais curto, e é esse que vence. O fogo traz todos à superfície, com o fôlego de volta e as feridas fechadas.</i>',
            ),
        },
        'defeat_final': {
            'solo': '<i>Você cai, e as raízes se fecham sobre o corredor. Sem um Braseiro aceso, nenhum calor chega até você. O Santuário volta ao seu peso, pedra e raiz, sem testemunhas. As recompensas provisórias da incursão foram perdidas. O que você viu e aprendeu aqui fica com você.</i>',
            'group': '<i>O último do grupo cai, e as raízes se fecham sobre o corredor. Sem um Braseiro aceso, nenhum calor chega até eles. O Santuário volta ao seu peso, pedra e raiz, sem testemunhas. As recompensas provisórias da incursão foram perdidas. O que foi visto e aprendido aqui fica com cada um.</i>',
        },
        'expired': {
            'solo': '<i>O Santuário esperou, e as raízes cresceram no tempo que você deixou. As galerias se apertaram sobre o caminho. A pedra e a raiz fecharam o espaço de novo, sem pressa. Da sua passagem, restou apenas uma marca no chão úmido.</i>',
            'group': '<i>O Santuário esperou, e as raízes cresceram no tempo que o grupo deixou. As galerias se apertaram sobre o caminho. A pedra e a raiz fecharam o espaço de novo, sem pressa. Da passagem do grupo, restou apenas uma marca no chão úmido.</i>',
        },
        'abandon': {
            'solo': '<i>Ainda dá para voltar ao Claustro. Mas as raízes fecham atrás de quem parte. O caminho que você abriu aqui não fica aberto. Se sair agora, esta incursão se encerra.</i>',
            'group': '<i>Ainda dá para voltar ao Claustro. Mas as raízes fecham atrás de quem parte. O caminho que você abriu aqui não fica aberto. Se sair agora, a sua incursão se encerra, e a expedição dos demais continua sem você.</i>',
        },
        'completed': {
            'solo': '<i>O Guardião do Nó Antigo cede, e o nó se afrouxa. As raízes recuam um palmo da pedra, devagar. O Santuário respira pela primeira vez em muito tempo. A estrutura segue de pé, sem dono. Você deixou o Nó Antigo com o que veio buscar.</i>',
            'group': '<i>O Guardião do Nó Antigo cede, e o nó se afrouxa. As raízes recuam um palmo da pedra, devagar. O Santuário respira pela primeira vez em muito tempo. A estrutura segue de pé, sem dono. O grupo deixou o Nó Antigo com o que veio buscar.</i>',
        },
    },
    'dungeon.nareth.galerias_meridiano': {
        'entry': {
            'solo': '<i>Dos Canais Secos, uma comporta antiga leva você às Galerias do Meridiano. Abaixo da planície, tubos e trilhos correm em linhas retas demais. São redes de distribuição e manutenção, ainda no lugar. Os corredores se curvam e voltam ao ponto de onde saíram. Você entra num circuito que sempre fecha.</i>',
            'group': '<i>Dos Canais Secos, uma comporta antiga leva o grupo às Galerias do Meridiano. Abaixo da planície, tubos e trilhos correm em linhas retas demais. São redes de distribuição e manutenção, ainda no lugar. Os corredores se curvam e voltam ao ponto de onde saíram. O grupo entra num circuito que sempre fecha.</i>',
        },
        'openings': {
            1: {
                'solo': (
                    '<i>O corredor de serviço é estreito e seco. Um escaravelho de canal se arrasta pelo trilho até você.</i>',
                    '<i>Algo raspa a calha de manutenção. O escaravelho de canal bloqueia o corredor diante de você.</i>',
                    '<i>Pó de canal no chão do serviço. O escaravelho de canal segue o trilho de sempre, e ele passa por você.</i>',
                ),
                'group': (
                    '<i>O corredor de serviço é estreito e seco. Um escaravelho de canal se arrasta pelo trilho até o grupo.</i>',
                    '<i>Algo raspa a calha de manutenção. O escaravelho de canal bloqueia o corredor diante do grupo.</i>',
                    '<i>Pó de canal no chão do serviço. O escaravelho de canal segue o trilho de sempre, e ele passa pelo grupo.</i>',
                ),
            },
            2: {
                'solo': (
                    '<i>A junção circular reúne todos os caminhos. Um errante das valas e um escaravelho de canal guardam a volta, e você a cruza.</i>',
                    '<i>Quem entra na junção tende a sair onde entrou. O errante das valas e o escaravelho de canal esperam por você.</i>',
                    '<i>Os trilhos se cruzam em círculo. Um errante das valas se aproxima de você, e um escaravelho de canal o acompanha.</i>',
                ),
                'group': (
                    '<i>A junção circular reúne todos os caminhos. Um errante das valas e um escaravelho de canal guardam a volta, e o grupo a cruza.</i>',
                    '<i>Quem entra na junção tende a sair onde entrou. O errante das valas e o escaravelho de canal esperam pelo grupo.</i>',
                    '<i>Os trilhos se cruzam em círculo. Um errante das valas se aproxima do grupo, e um escaravelho de canal o acompanha.</i>',
                ),
            },
            3: {
                'solo': (
                    '<i>Uma broca antiga rasga o piso. O Escavador do Eixo trabalha sem parar, e vira a broca para você.</i>',
                    '<i>O Escavador do Eixo abre um novo canal na pedra. Ninguém pediu esse corte, e ele chega até você.</i>',
                    '<i>A galeria treme ao ritmo do escavador do eixo. A broca gira e aponta para você.</i>',
                ),
                'group': (
                    '<i>Uma broca antiga rasga o piso. O Escavador do Eixo trabalha sem parar, e vira a broca para o grupo.</i>',
                    '<i>O Escavador do Eixo abre um novo canal na pedra. Ninguém pediu esse corte, e ele chega até o grupo.</i>',
                    '<i>A galeria treme ao ritmo do escavador do eixo. A broca gira e aponta para o grupo.</i>',
                ),
            },
            4: {
                'solo': (
                    '<i>Três balizas de serviço marcam o circuito. Um casco invertido anda em volta delas e se volta para você.</i>',
                    '<i>O circuito está marcado, ponto a ponto. O casco invertido segue as balizas de serviço até o seu lado.</i>',
                    '<i>As balizas piscam em ordem. O casco invertido caminha ao contrário do trilho, contra você.</i>',
                ),
                'group': (
                    '<i>Três balizas de serviço marcam o circuito. Um casco invertido anda em volta delas e se volta para o grupo.</i>',
                    '<i>O circuito está marcado, ponto a ponto. O casco invertido segue as balizas de serviço até o lado do grupo.</i>',
                    '<i>As balizas piscam em ordem. O casco invertido caminha ao contrário do trilho, contra o grupo.</i>',
                ),
            },
            5: {
                'solo': (
                    '<i>Os circuitos terminam onde começam, e a última junção reúne todos eles num só ponto. Marcos de retorno gastos cercam o lugar, polidos por rotas que sempre voltam. O Que Retorna ocupa esse ponto como se nunca o tivesse deixado. Os canais ao redor vibram em ritmo de máquina antiga. Ele se move, e o caminho dele termina em você.</i>',
                    '<i>Marcos de retorno cercam a última junção, cada um marcado com a mesma volta repetida. O Que Retorna volta ao mesmo lugar, e você está nele. O ar cheira a metal frio e a óleo parado. Os trilhos sob os seus pés guincham ao serem tocados. Cada passo dele reaparece onde o anterior terminou, sempre mais perto.</i>',
                    '<i>O corredor fecha o círculo, e O Que Retorna já está de volta, diante de você. Tubos e trilhos correm em linhas retas demais, e todas elas vêm dar ali. Nada na sala parece ter começado ou terminado. Há só o ponto onde tudo se encontra e o que o ocupa. Ele avança, e o círculo se estreita.</i>',
                    '<i>Na junção final, as redes de distribuição se cruzam e se devolvem. O Que Retorna fica no centro desse cruzamento, de volta ao ponto de partida mais uma vez. A comporta atrás de você se fecha com o mesmo ruído de quando abriu. Os marcos de retorno acendem em sequência, um após o outro. Quando o último acende, ele vai até você.</i>',
                ),
                'group': (
                    '<i>Os circuitos terminam onde começam, e a última junção reúne todos eles num só ponto. Marcos de retorno gastos cercam o lugar, polidos por rotas que sempre voltam. O Que Retorna ocupa esse ponto como se nunca o tivesse deixado. Os canais ao redor vibram em ritmo de máquina antiga. Ele se move, e o caminho dele termina em o grupo.</i>',
                    '<i>Marcos de retorno cercam a última junção, cada um marcado com a mesma volta repetida. O Que Retorna volta ao mesmo lugar, e o grupo está nele. O ar cheira a metal frio e a óleo parado. Os trilhos sob os pés do grupo guincham ao serem tocados. Cada passo dele reaparece onde o anterior terminou, sempre mais perto.</i>',
                    '<i>O corredor fecha o círculo, e O Que Retorna já está de volta, diante do grupo. Tubos e trilhos correm em linhas retas demais, e todas elas vêm dar ali. Nada na sala parece ter começado ou terminado. Há só o ponto onde tudo se encontra e o que o ocupa. Ele avança, e o círculo se estreita.</i>',
                    '<i>Na junção final, as redes de distribuição se cruzam e se devolvem. O Que Retorna fica no centro desse cruzamento, de volta ao ponto de partida mais uma vez. A comporta atrás do grupo se fecha com o mesmo ruído de quando abriu. Os marcos de retorno acendem em sequência, um após o outro. Quando o último acende, ele vai até o grupo.</i>',
                ),
            },
        },
        'brazier': {
            'solo': '<i>Um fogo baixo arde na junção, no ponto em que os trilhos se encontram. Nenhuma ronda de manutenção passa por aqui agora. O ruído dos tubos se afasta, e o ar fica parado. Por um instante, o circuito não pede nada. Aqui você pode descansar.</i>',
            'group': '<i>Um fogo baixo arde na junção, no ponto em que os trilhos se encontram. Nenhuma ronda de manutenção passa por aqui agora. O ruído dos tubos se afasta, e o ar fica parado. Por um instante, o circuito não pede nada. Aqui o grupo pode descansar.</i>',
        },
        'defeat_brazier': {
            'solo': (
                '<i>Você cai, e as Galerias seguem o circuito sem você. Os tubos zumbem num ritmo igual, e a volta mais longa leva você. O trilho se curva e devolve o que carregou: você chega ao último Braseiro, onde o fogo ainda arde. O fôlego retorna, as feridas se fecham, e você acorda ao calor da junção.</i>',
                '<i>Você cai, e o circuito conta mais uma volta. A pedra gira, o escuro gira, e nenhum ponto é fixo. Só o último Braseiro permanece no mesmo lugar. O fogo chama, e o trilho traz você de volta a ele, com o corpo refeito.</i>',
                '<i>Você cai, e uma comporta se fecha atrás do seu silêncio. A água seca, os tubos calam. Então o último Braseiro acende o canal de volta. O calor corre pelo trilho, encontra você e devolve o fôlego. As feridas se fecham no ponto de onde tudo parte.</i>',
            ),
            'group': (
                '<i>O último do grupo cai, e as Galerias seguem o circuito sem eles. Os tubos zumbem num ritmo igual, e a volta mais longa leva todos. O trilho se curva e devolve o que carregou: o grupo chega ao último Braseiro, onde o fogo ainda arde. O fôlego retorna, as feridas se fecham, e todos acordam ao calor da junção.</i>',
                '<i>O último do grupo cai, e o circuito conta mais uma volta. A pedra gira, o escuro gira, e nenhum ponto é fixo. Só o último Braseiro permanece no mesmo lugar. O fogo chama, e o trilho traz todos de volta a ele, com os corpos refeitos.</i>',
                '<i>O grupo cai, e uma comporta se fecha atrás do silêncio. A água seca, os tubos calam. Então o último Braseiro acende o canal de volta. O calor corre pelo trilho, encontra cada um e devolve o fôlego. As feridas se fecham no ponto de onde tudo parte.</i>',
            ),
        },
        'defeat_final': {
            'solo': '<i>Você cai, e os trilhos continuam sem desvio. Sem um Braseiro aceso, o circuito não tem para onde devolver você. As comportas se fecham atrás, uma depois da outra. As recompensas provisórias da incursão foram perdidas. O que você viu e aprendeu aqui fica com você.</i>',
            'group': '<i>O último do grupo cai, e os trilhos continuam sem desvio. Sem um Braseiro aceso, o circuito não tem para onde devolver ninguém. As comportas se fecham atrás dos derrotados, uma depois da outra. As recompensas provisórias da incursão foram perdidas. O que foi visto e aprendido aqui fica com cada um.</i>',
        },
        'expired': {
            'solo': '<i>As Galerias esperaram, e o circuito completou mais uma volta sem você. Os trilhos voltaram ao ponto de partida. A comporta se fechou sobre o corredor de serviço. Do seu caminho, restou apenas poeira na calha.</i>',
            'group': '<i>As Galerias esperaram, e o circuito completou mais uma volta sem o grupo. Os trilhos voltaram ao ponto de partida. A comporta se fechou sobre o corredor de serviço. Do caminho do grupo, restou apenas poeira na calha.</i>',
        },
        'abandon': {
            'solo': '<i>Ainda dá para voltar. Mas as Galerias fecham o circuito sem esperar por quem sai. O trilho segue, igual, depois que você parte. Se sair agora, esta incursão se encerra.</i>',
            'group': '<i>Ainda dá para voltar. Mas as Galerias fecham o circuito sem esperar por quem sai. O trilho segue, igual, depois que você parte. Se sair agora, a sua incursão se encerra, e a expedição dos demais continua sem você.</i>',
        },
        'completed': {
            'solo': '<i>O Que Retorna não volta mais. O último circuito se desfaz, e os trilhos perdem o rumo. As Galerias do Meridiano ficam em silêncio, sem a volta de sempre. A comporta se abre para a luz seca de Nareth. Você saiu delas com o que veio buscar.</i>',
            'group': '<i>O Que Retorna não volta mais. O último circuito se desfaz, e os trilhos perdem o rumo. As Galerias do Meridiano ficam em silêncio, sem a volta de sempre. A comporta se abre para a luz seca de Nareth. O grupo saiu delas com o que veio buscar.</i>',
        },
    },
    'dungeon.nareth.observatorio_afundado': {
        'entry': {
            'solo': '<i>Do Observatório do Eixo, uma escada inclinada leva você ao Observatório Afundado. O setor inferior ficou soterrado e torto, como se a pedra tivesse perdido o prumo. Aqui se mediam e se comparavam referências, e as marcas ainda estão nas paredes. Nenhuma concorda com a outra. Você desce medindo cada passo.</i>',
            'group': '<i>Do Observatório do Eixo, uma escada inclinada leva o grupo ao Observatório Afundado. O setor inferior ficou soterrado e torto, como se a pedra tivesse perdido o prumo. Aqui se mediam e se comparavam referências, e as marcas ainda estão nas paredes. Nenhuma concorda com a outra. O grupo desce medindo cada passo.</i>',
        },
        'openings': {
            1: {
                'solo': (
                    '<i>A câmara é inclinada, e o chão escorrega para um lado. Um vigia do Meridiano mantém o prumo e avança sobre você.</i>',
                    '<i>Linhas de medida cortam a parede torta. O vigia do Meridiano não perde a vertical, e mede você.</i>',
                    '<i>O piso desliza para o fundo, e o vigia do Meridiano segue de pé no eixo, vindo até você.</i>',
                ),
                'group': (
                    '<i>A câmara é inclinada, e o chão escorrega para um lado. Um vigia do Meridiano mantém o prumo e avança sobre o grupo.</i>',
                    '<i>Linhas de medida cortam a parede torta. O vigia do Meridiano não perde a vertical, e mede o grupo.</i>',
                    '<i>O piso desliza para o fundo, e o vigia do Meridiano segue de pé no eixo, vindo até o grupo.</i>',
                ),
            },
            2: {
                'solo': (
                    '<i>O poço de alinhamento dá voltas em si. Um vigia do Meridiano e um casco invertido o guardam contra você.</i>',
                    '<i>Aqui as medidas eram comparadas. O vigia do Meridiano e o casco invertido comparam você com a referência.</i>',
                    '<i>Duas referências em conflito. O vigia do Meridiano segue o prumo, o casco invertido anda ao contrário, e ambos vêm até você.</i>',
                ),
                'group': (
                    '<i>O poço de alinhamento dá voltas em si. Um vigia do Meridiano e um casco invertido o guardam contra o grupo.</i>',
                    '<i>Aqui as medidas eram comparadas. O vigia do Meridiano e o casco invertido comparam o grupo com a referência.</i>',
                    '<i>Duas referências em conflito. O vigia do Meridiano segue o prumo, o casco invertido anda ao contrário, e ambos vêm até o grupo.</i>',
                ),
            },
            3: {
                'solo': (
                    '<i>Um custódio do Meridiano ocupa o centro da sala, imóvel e exato, até que você entra.</i>',
                    '<i>O Custódio do Meridiano guarda a medida certa. Ele não admite o desvio que você é.</i>',
                    '<i>A sala inclina, mas o custódio do Meridiano permanece reto, e avança para você.</i>',
                ),
                'group': (
                    '<i>Um custódio do Meridiano ocupa o centro da sala, imóvel e exato, até que o grupo entra.</i>',
                    '<i>O Custódio do Meridiano guarda a medida certa. Ele não admite o desvio que o grupo é.</i>',
                    '<i>A sala inclina, mas o custódio do Meridiano permanece reto, e avança para o grupo.</i>',
                ),
            },
            4: {
                'solo': (
                    '<i>Quatro balizas de calibração piscam na sala. O Preceptor do Eixo corre de uma a outra para corrigir você.</i>',
                    '<i>A sala de recalibração tenta fechar a conta. O preceptor do eixo corrige as balizas e se volta para você.</i>',
                    '<i>Balizas de calibração marcam a sala. O preceptor do eixo mede de novo, e você não confere.</i>',
                ),
                'group': (
                    '<i>Quatro balizas de calibração piscam na sala. O Preceptor do Eixo corre de uma a outra para corrigir o grupo.</i>',
                    '<i>A sala de recalibração tenta fechar a conta. O preceptor do eixo corrige as balizas e se volta para o grupo.</i>',
                    '<i>Balizas de calibração marcam a sala. O preceptor do eixo mede de novo, e o grupo não confere.</i>',
                ),
            },
            5: {
                'solo': (
                    '<i>A última referência está logo adiante, gravada na pedra e tão limpa que parece nova. Eixos de calibração cruzam a sala em linhas finas de luz fria. O Guardião da Referência a mantém inalterada, como mantém desde que ninguém mais veio conferir. Tudo o que difere dela é desvio, e você é diferença. Ele se volta para corrigir você.</i>',
                    '<i>Eixos de calibração cruzam a sala, e todos partem do ponto zero. O Guardião da Referência fica nesse ponto, medido e imóvel. Nenhuma marca nas paredes concorda com a outra, mas ele concorda consigo mesmo, e isso basta. Você entra como erro de leitura. Ele avança para apagá-lo.</i>',
                    '<i>Tudo ali é comparado a ele. O Guardião da Referência não admite erro, e a sala inteira foi ajustada ao tamanho dele. Réguas de pedra tortas pelo soterramento ainda apontam na mesma direção. A pedra range com o prumo perdido, mas ele permanece reto. Avança sobre você para refazer a medida.</i>',
                    '<i>No ponto mais fundo do Observatório, a referência única repousa sob uma luz fina e fria. O Guardião da Referência está de pé ao lado dela e a mantém inalterada. Há eixos gravados no chão, e todos terminam nos pés dele. A pedra torta faz parecer que a sala inteira se inclina para você. Ele acompanha a inclinação, e vem.</i>',
                ),
                'group': (
                    '<i>A última referência está logo adiante, gravada na pedra e tão limpa que parece nova. Eixos de calibração cruzam a sala em linhas finas de luz fria. O Guardião da Referência a mantém inalterada, como mantém desde que ninguém mais veio conferir. Tudo o que difere dela é desvio, e o grupo é diferença. Ele se volta para corrigir o grupo.</i>',
                    '<i>Eixos de calibração cruzam a sala, e todos partem do ponto zero. O Guardião da Referência fica nesse ponto, medido e imóvel. Nenhuma marca nas paredes concorda com a outra, mas ele concorda consigo mesmo, e isso basta. O grupo entra como erro de leitura. Ele avança para apagá-lo.</i>',
                    '<i>Tudo ali é comparado a ele. O Guardião da Referência não admite erro, e a sala inteira foi ajustada ao tamanho dele. Réguas de pedra tortas pelo soterramento ainda apontam na mesma direção. A pedra range com o prumo perdido, mas ele permanece reto. Avança sobre o grupo para refazer a medida.</i>',
                    '<i>No ponto mais fundo do Observatório, a referência única repousa sob uma luz fina e fria. O Guardião da Referência está de pé ao lado dela e a mantém inalterada. Há eixos gravados no chão, e todos terminam nos pés dele. A pedra torta faz parecer que a sala inteira se inclina para o grupo. Ele acompanha a inclinação, e vem.</i>',
                ),
            },
        },
        'brazier': {
            'solo': '<i>Um fogo baixo arde num canto que ainda está no prumo. A luz da brasa não se compara com nenhuma outra, e por isso conforta. As linhas de medida ao redor perdem o contraste. Por um instante, nada precisa estar certo. Aqui você pode descansar.</i>',
            'group': '<i>Um fogo baixo arde num canto que ainda está no prumo. A luz da brasa não se compara com nenhuma outra, e por isso conforta. As linhas de medida ao redor perdem o contraste. Por um instante, nada precisa estar certo. Aqui o grupo pode descansar.</i>',
        },
        'defeat_brazier': {
            'solo': (
                '<i>Você cai, e o Observatório inclina um pouco mais, como se também tivesse perdido a medida. Nenhuma linha reconhece onde você está. Então o último Braseiro projeta um ponto fixo, e o fogo recompõe a referência. O fôlego retorna, as feridas se fecham, e você volta ao prumo ao lado das brasas.</i>',
                '<i>Você cai, e o chão torto cede, e cede, até não haver mais chão. Tudo é desvio e escuro. Então uma brasa fixa se acende, e o último Braseiro devolve a você uma medida: aqui, de pé, inteiro em fôlego. As feridas se fecham ao calor.</i>',
                '<i>Você cai, e o Observatório o perde de vista, sem registro nem comparação. Longe da inclinação, o último Braseiro mantém o prumo. Ele chama, e a linha reta do calor traz você de volta. O corpo se refaz no ponto zero do fogo.</i>',
            ),
            'group': (
                '<i>O último do grupo cai, e o Observatório inclina um pouco mais, como se também tivesse perdido a medida. Nenhuma linha reconhece onde todos estão. Então o último Braseiro projeta um ponto fixo, e o fogo recompõe a referência. O fôlego retorna, as feridas se fecham, e todos voltam ao prumo ao lado das brasas.</i>',
                '<i>O último do grupo cai, e o chão torto cede, e cede, até não haver mais chão. Tudo é desvio e escuro. Então uma brasa fixa se acende, e o último Braseiro devolve ao grupo uma medida: aqui, de pé, com o fôlego refeito. As feridas se fecham ao calor.</i>',
                '<i>O grupo cai, e o Observatório perde todos de vista, sem registro nem comparação. Longe da inclinação, o último Braseiro mantém o prumo. Ele chama, e a linha reta do calor traz cada um de volta. Os corpos se refazem no ponto zero do fogo.</i>',
            ),
        },
        'defeat_final': {
            'solo': '<i>Você cai, e o Observatório não registra nada. Sem um Braseiro aceso, não há ponto fixo para onde voltar. A inclinação se fecha sobre o corredor, e a escada some da medida. As recompensas provisórias da incursão foram perdidas. O que você viu e aprendeu aqui fica com você.</i>',
            'group': '<i>O último do grupo cai, e o Observatório não registra nada. Sem um Braseiro aceso, não há ponto fixo para onde voltar. A inclinação se fecha sobre o corredor, e a escada some da medida. As recompensas provisórias da incursão foram perdidas. O que foi visto e aprendido aqui fica com cada um.</i>',
        },
        'expired': {
            'solo': '<i>O Observatório esperou, e a medida se perdeu de novo. As linhas voltaram a discordar, e a escada tombou um pouco mais. O solo cobriu a descida que você abriu. A sua passagem não deixou registro em nenhuma referência.</i>',
            'group': '<i>O Observatório esperou, e a medida se perdeu de novo. As linhas voltaram a discordar, e a escada tombou um pouco mais. O solo cobriu a descida que o grupo abriu. A passagem do grupo não deixou registro em nenhuma referência.</i>',
        },
        'abandon': {
            'solo': '<i>Ainda dá para subir. Mas o Observatório não guarda a medida de quem sai. A escada inclina de novo assim que você a deixa. Se sair agora, esta incursão se encerra.</i>',
            'group': '<i>Ainda dá para subir. Mas o Observatório não guarda a medida de quem sai. A escada inclina de novo assim que você a deixa. Se sair agora, a sua incursão se encerra, e a expedição dos demais continua sem você.</i>',
        },
        'completed': {
            'solo': '<i>O Guardião da Referência perde o ponto zero. As linhas de medida se soltam das paredes, uma a uma. O Observatório Afundado deixa de comparar e se cala, torto e imóvel. A escada, enfim, sobe em linha reta. Você saiu dele com o que veio buscar.</i>',
            'group': '<i>O Guardião da Referência perde o ponto zero. As linhas de medida se soltam das paredes, uma a uma. O Observatório Afundado deixa de comparar e se cala, torto e imóvel. A escada, enfim, sobe em linha reta. O grupo saiu dele com o que veio buscar.</i>',
        },
    },
    'dungeon.varzeas.enfermaria_afundada': {
        'entry': {
            'solo': '<i>Dos Brejos do Pulso, uma porta baixa leva você à Enfermaria Afundada. A água cobre o chão até o tornozelo, e leitos de pedra emergem dela, alinhados. Aqui se separava quem podia esperar de quem não podia. A triagem ainda marca as paredes. Nenhuma alta foi dada a ninguém.</i>',
            'group': '<i>Dos Brejos do Pulso, uma porta baixa leva o grupo à Enfermaria Afundada. A água cobre o chão até o tornozelo, e leitos de pedra emergem dela, alinhados. Aqui se separava quem podia esperar de quem não podia. A triagem ainda marca as paredes. Nenhuma alta foi dada a ninguém.</i>',
        },
        'openings': {
            1: {
                'solo': (
                    "<i>A triagem está debaixo d'água. Um transfundido se arrasta entre os leitos e chega até você.</i>",
                    '<i>Nas marcas de triagem, a água vira lama. Um transfundido responde a você como a um chamado.</i>',
                    '<i>A fila de leitos nunca esvaziou. Um transfundido ainda espera atendimento, e você é o próximo.</i>',
                ),
                'group': (
                    "<i>A triagem está debaixo d'água. Um transfundido se arrasta entre os leitos e chega até o grupo.</i>",
                    '<i>Nas marcas de triagem, a água vira lama. Um transfundido responde ao grupo como a um chamado.</i>',
                    '<i>A fila de leitos nunca esvaziou. Um transfundido ainda espera atendimento, e o grupo é o próximo.</i>',
                ),
            },
            2: {
                'solo': (
                    '<i>Na ala de retenção, nenhum leito foi liberado. Um transfundido retido vem pela água até você.</i>',
                    '<i>A ala guarda quem não pôde sair. Um transfundido cruza a água e barra a sua saída.</i>',
                    '<i>Pulseiras de pedra pendem dos leitos. O transfundido ainda cumpre o procedimento, e você entra nele.</i>',
                ),
                'group': (
                    '<i>Na ala de retenção, nenhum leito foi liberado. Um transfundido retido vem pela água até o grupo.</i>',
                    '<i>A ala guarda quem não pôde sair. Um transfundido cruza a água e barra a saída do grupo.</i>',
                    '<i>Pulseiras de pedra pendem dos leitos. O transfundido ainda cumpre o procedimento, e o grupo entra nele.</i>',
                ),
            },
            3: {
                'solo': (
                    '<i>Um curador vazio ronda a sala, atento ao que falta. Ele estende as mãos para você.</i>',
                    '<i>O Curador Vazio estende as mãos sobre um leito sem ninguém, e depois sobre você.</i>',
                    '<i>A sala tem remédio, mas não tem doente. O curador vazio cuida de você do mesmo jeito.</i>',
                ),
                'group': (
                    '<i>Um curador vazio ronda a sala, atento ao que falta. Ele estende as mãos para o grupo.</i>',
                    '<i>O Curador Vazio estende as mãos sobre um leito sem ninguém, e depois sobre o grupo.</i>',
                    '<i>A sala tem remédio, mas não tem doente. O curador vazio cuida do grupo do mesmo jeito.</i>',
                ),
            },
            4: {
                'solo': (
                    '<i>Na sala de persistência, o cuidado não tem fim. Um transfundido e um enxerto de horto se erguem diante de você.</i>',
                    '<i>Uma planta enxertada cresce no leito. O enxerto de horto e o transfundido avançam juntos sobre você.</i>',
                    '<i>A cura aqui nunca encerrou. O transfundido e o enxerto de horto seguem o procedimento até você.</i>',
                ),
                'group': (
                    '<i>Na sala de persistência, o cuidado não tem fim. Um transfundido e um enxerto de horto se erguem diante do grupo.</i>',
                    '<i>Uma planta enxertada cresce no leito. O enxerto de horto e o transfundido avançam juntos sobre o grupo.</i>',
                    '<i>A cura aqui nunca encerrou. O transfundido e o enxerto de horto seguem o procedimento até o grupo.</i>',
                ),
            },
            5: {
                'solo': (
                    '<i>No último leito, O Persistente mantém o tratamento. A água parada cobre o chão até o tornozelo, e instrumentos enferrujados pendem de ganchos em fila. Ninguém lhe disse que acabou. Ele repete os gestos de cuidado com a mesma precisão de sempre, sem olhar o que cuida. Então você entra no seu alcance, e ele se volta.</i>',
                    '<i>A última sala está cheia de água parada, e os leitos de pedra continuam alinhados, esperando ocupantes. O Persistente continua a cuidar do que resta. O cuidado dele não distingue ferida de saúde, só pendência de alta. Você é o que resta. Ele ergue as mãos, e o tratamento recomeça.</i>',
                    '<i>O Persistente não dá alta. A triagem ainda marca as paredes, e a água, num movimento lento, leva ecos de passos antigos. Ele não se cansa, não hesita e não espera ordens. Só segue, de leito em leito, até que o último esteja atendido. Por falta de outro, ele vem até você.</i>',
                    '<i>Um leito vazio está pronto no centro da sala, com lençóis que o tempo não apodreceu por inteiro. O Persistente se ocupa dele como se alguém tivesse acabado de chegar. A água na altura do tornozelo guarda o reflexo dos gestos lentos dele. Quando você entra, ele interrompe o ritual e inclina a cabeça. O cuidado agora tem um novo paciente.</i>',
                ),
                'group': (
                    '<i>No último leito, O Persistente mantém o tratamento. A água parada cobre o chão até o tornozelo, e instrumentos enferrujados pendem de ganchos em fila. Ninguém lhe disse que acabou. Ele repete os gestos de cuidado com a mesma precisão de sempre, sem olhar o que cuida. Então o grupo entra no seu alcance, e ele se volta.</i>',
                    '<i>A última sala está cheia de água parada, e os leitos de pedra continuam alinhados, esperando ocupantes. O Persistente continua a cuidar do que resta. O cuidado dele não distingue ferida de saúde, só pendência de alta. O grupo é o que resta. Ele ergue as mãos, e o tratamento recomeça.</i>',
                    '<i>O Persistente não dá alta. A triagem ainda marca as paredes, e a água, num movimento lento, leva ecos de passos antigos. Ele não se cansa, não hesita e não espera ordens. Só segue, de leito em leito, até que o último esteja atendido. Por falta de outro, ele vem até o grupo.</i>',
                    '<i>Um leito vazio está pronto no centro da sala, com lençóis que o tempo não apodreceu por inteiro. O Persistente se ocupa dele como se alguém tivesse acabado de chegar. A água na altura do tornozelo guarda o reflexo dos gestos lentos dele. Quando o grupo entra, ele interrompe o ritual e inclina a cabeça. O cuidado agora tem novos pacientes.</i>',
                ),
            },
        },
        'brazier': {
            'solo': '<i>Um fogo baixo arde sobre um leito seco. A água fica de fora, junto à parede. O cheiro de remédio antigo se mistura à fumaça. Por um instante, a Enfermaria deixa de cuidar de você e apenas acolhe. Aqui você pode descansar.</i>',
            'group': '<i>Um fogo baixo arde sobre um leito seco. A água fica de fora, junto à parede. O cheiro de remédio antigo se mistura à fumaça. Por um instante, a Enfermaria deixa de cuidar do grupo e apenas acolhe. Aqui o grupo pode descansar.</i>',
        },
        'defeat_brazier': {
            'solo': (
                '<i>Você cai, e a água da Enfermaria sobe devagar, como num procedimento de rotina. Tudo fica quieto e frio. Então o último Braseiro chama: um leito seco, um fogo aceso, uma alta que ninguém assina. O fôlego retorna, as feridas se fecham, e você acorda ao calor, curado da queda.</i>',
                '<i>Você cai, e a Enfermaria o registra como mais um caso em aberto. A água fria cobre o seu rosto, sem pressa. Mas o último Braseiro prepara um leito seco, e é para lá que você é levado. O corpo se refaz, e a respiração volta, sem receita.</i>',
                '<i>Você cai, e a triagem não sabe em que fila colocar você. Por um tempo, só há água e silêncio. Então o último Braseiro dá o diagnóstico mais simples: calor. Ele ergue você da água, e as feridas se fecham sob as brasas.</i>',
            ),
            'group': (
                '<i>O último do grupo cai, e a água da Enfermaria sobe devagar, como num procedimento de rotina. Tudo fica quieto e frio. Então o último Braseiro chama: um leito seco, um fogo aceso, uma alta que ninguém assina. O fôlego retorna, as feridas se fecham, e todos acordam ao calor, curados da queda.</i>',
                '<i>O último do grupo cai, e a Enfermaria registra todos como mais um caso em aberto. A água fria cobre os rostos, sem pressa. Mas o último Braseiro prepara leitos secos, e é para lá que todos são levados. Os corpos se refazem, e a respiração volta, sem receita.</i>',
                '<i>O grupo cai, e a triagem não sabe em que fila colocar ninguém. Por um tempo, só há água e silêncio. Então o último Braseiro dá o diagnóstico mais simples: calor. Ele ergue todos da água, e as feridas se fecham sob as brasas.</i>',
            ),
        },
        'defeat_final': {
            'solo': '<i>Você cai, e a Enfermaria registra a queda como mais um caso sem alta. Sem um Braseiro aceso, nenhum leito seco espera por você. A água sobe sobre o corredor e apaga as marcas dos seus passos. As recompensas provisórias da incursão foram perdidas. O que você viu e aprendeu aqui fica com você.</i>',
            'group': '<i>O último do grupo cai, e a Enfermaria registra a queda como mais um caso sem alta. Sem um Braseiro aceso, nenhum leito seco espera por ninguém. A água sobe sobre o corredor e apaga as marcas dos passos. As recompensas provisórias da incursão foram perdidas. O que foi visto e aprendido aqui fica com cada um.</i>',
        },
        'expired': {
            'solo': '<i>A Enfermaria esperou, e a água subiu no tempo em que você não voltou. Os leitos afundaram um pouco mais. A porta baixa se fechou sobre o corredor. Do seu atendimento, restou só uma marca de triagem.</i>',
            'group': '<i>A Enfermaria esperou, e a água subiu no tempo em que o grupo não voltou. Os leitos afundaram um pouco mais. A porta baixa se fechou sobre o corredor. Do atendimento do grupo, restou só uma marca de triagem.</i>',
        },
        'abandon': {
            'solo': '<i>Ainda dá para sair. Mas a Enfermaria não dá alta a quem parte antes da hora. A água fecha a porta, devagar, atrás de você. Se sair agora, esta incursão se encerra.</i>',
            'group': '<i>Ainda dá para sair. Mas a Enfermaria não dá alta a quem parte antes da hora. A água fecha a porta, devagar, atrás de você. Se sair agora, a sua incursão se encerra, e a expedição dos demais continua sem você.</i>',
        },
        'completed': {
            'solo': '<i>O Persistente interrompe o tratamento. A água fica parada, pela primeira vez sem ser mexida. A Enfermaria Afundada enfim encerra um procedimento que não sabia encerrar. A porta baixa se abre sobre os Brejos do Pulso. Você saiu dela com o que veio buscar.</i>',
            'group': '<i>O Persistente interrompe o tratamento. A água fica parada, pela primeira vez sem ser mexida. A Enfermaria Afundada enfim encerra um procedimento que não sabia encerrar. A porta baixa se abre sobre os Brejos do Pulso. O grupo saiu dela com o que veio buscar.</i>',
        },
    },
    'dungeon.varzeas.cisterna_transferencia': {
        'entry': {
            'solo': '<i>Das Galerias de Transferência, um duto largo leva você à Cisterna de Transferência. Tanques e canais correm por todos os lados, cheios de um líquido rubro e parado. Aqui se armazenava, bombeava e redistribuía o que a Região precisava. As bombas ainda estalam dentro das paredes. Você entra num sistema que nunca foi desligado.</i>',
            'group': '<i>Das Galerias de Transferência, um duto largo leva o grupo à Cisterna de Transferência. Tanques e canais correm por todos os lados, cheios de um líquido rubro e parado. Aqui se armazenava, bombeava e redistribuía o que a Região precisava. As bombas ainda estalam dentro das paredes. O grupo entra num sistema que nunca foi desligado.</i>',
        },
        'openings': {
            1: {
                'solo': (
                    '<i>A linha de alimentação segue em frente, e um vigia Hemaris percorre o duto até você.</i>',
                    '<i>O duto vibra com a passagem do fluxo. O vigia Hemaris confere cada válvula e para em você.</i>',
                    '<i>Válvulas se abrem em sequência. O vigia Hemaris não deixa o fluxo parar, nem você passar.</i>',
                ),
                'group': (
                    '<i>A linha de alimentação segue em frente, e um vigia Hemaris percorre o duto até o grupo.</i>',
                    '<i>O duto vibra com a passagem do fluxo. O vigia Hemaris confere cada válvula e para no grupo.</i>',
                    '<i>Válvulas se abrem em sequência. O vigia Hemaris não deixa o fluxo parar, nem o grupo passar.</i>',
                ),
            },
            2: {
                'solo': (
                    '<i>Um condutor rubro dirige o fluxo de um canal ao outro, e desvia a pressão para você.</i>',
                    '<i>O Condutor Rubro ocupa o cruzamento dos dutos. Nada passa sem ele, e você também não.</i>',
                    '<i>O canal pulsa, e o condutor rubro marca o compasso em sua direção.</i>',
                ),
                'group': (
                    '<i>Um condutor rubro dirige o fluxo de um canal ao outro, e desvia a pressão para o grupo.</i>',
                    '<i>O Condutor Rubro ocupa o cruzamento dos dutos. Nada passa sem ele, e o grupo também não.</i>',
                    '<i>O canal pulsa, e o condutor rubro marca o compasso em direção ao grupo.</i>',
                ),
            },
            3: {
                'solo': (
                    '<i>A câmara de contenção está selada por dentro. Um vigia Hemaris a mantém pressurizada contra você.</i>',
                    '<i>O vigia Hemaris guarda a câmara onde o fluxo se acumula, e você a perturba.</i>',
                    '<i>Paredes grossas e líquido parado. O vigia Hemaris retoma a ronda e vem até você.</i>',
                ),
                'group': (
                    '<i>A câmara de contenção está selada por dentro. Um vigia Hemaris a mantém pressurizada contra o grupo.</i>',
                    '<i>O vigia Hemaris guarda a câmara onde o fluxo se acumula, e o grupo a perturba.</i>',
                    '<i>Paredes grossas e líquido parado. O vigia Hemaris retoma a ronda e vem até o grupo.</i>',
                ),
            },
            4: {
                'solo': (
                    '<i>O Executor de Hemaris cumpre a ordem de esvaziar o duto. Ninguém sabe quem a deu, e ele a estende a você.</i>',
                    '<i>Um executor de Hemaris avança pelo canal. A ordem dele não termina, e agora inclui você.</i>',
                    '<i>O canal se esvazia à frente do executor de Hemaris, e a pressão vem atrás, em você.</i>',
                ),
                'group': (
                    '<i>O Executor de Hemaris cumpre a ordem de esvaziar o duto. Ninguém sabe quem a deu, e ele a estende ao grupo.</i>',
                    '<i>Um executor de Hemaris avança pelo canal. A ordem dele não termina, e agora inclui o grupo.</i>',
                    '<i>O canal se esvazia à frente do executor de Hemaris, e a pressão vem atrás, no grupo.</i>',
                ),
            },
            5: {
                'solo': (
                    '<i>No fim dos dutos, o Coração de Transferência recebe e devolve tudo o que passa. Não bate: bombeia, num ritmo de máquina que sacode as paredes. Tanques e canais convergem nele, cheios de um líquido rubro, parado e vivo ao mesmo tempo. O estalo das bombas sobe pelo chão até os seus ossos. A pressão muda de direção, e puxa você.</i>',
                    '<i>Os canais convergem num único nó, e o nó pulsa. O Coração de Transferência mantém a pressão sobre você, como mantém sobre tudo o que entra na câmara. Um líquido rubro sobe e desce pelos dutos, em ciclos que ninguém interrompe. O ar vibra a cada bombada. Aqui, tudo é carga.</i>',
                    '<i>A última câmara pulsa em ritmo de máquina. O Coração de Transferência não para, e você é carga a ser movida. Tubos grossos se contraem e relaxam nas paredes, passando de um tanque a outro o que não tem dono. Gotas rubras escorrem do teto e caem sempre no mesmo intervalo. A sucção começa, e a câmara inteira se inclina na direção dele.</i>',
                    '<i>Ao fim da Cisterna, uma massa de dutos entrelaçados bate contra as paredes num compasso lento. O Coração de Transferência é o ponto onde tudo se armazena e se redistribui. Nada nele pergunta o que passa, só se passa. As bombas ocultas estalam como juntas velhas. Você está no caminho do fluxo, e o fluxo leva você.</i>',
                ),
                'group': (
                    '<i>No fim dos dutos, o Coração de Transferência recebe e devolve tudo o que passa. Não bate: bombeia, num ritmo de máquina que sacode as paredes. Tanques e canais convergem nele, cheios de um líquido rubro, parado e vivo ao mesmo tempo. O estalo das bombas sobe pelo chão até os ossos de todos. A pressão muda de direção, e puxa o grupo.</i>',
                    '<i>Os canais convergem num único nó, e o nó pulsa. O Coração de Transferência mantém a pressão sobre o grupo, como mantém sobre tudo o que entra na câmara. Um líquido rubro sobe e desce pelos dutos, em ciclos que ninguém interrompe. O ar vibra a cada bombada. Aqui, tudo é carga.</i>',
                    '<i>A última câmara pulsa em ritmo de máquina. O Coração de Transferência não para, e o grupo é carga a ser movida. Tubos grossos se contraem e relaxam nas paredes, passando de um tanque a outro o que não tem dono. Gotas rubras escorrem do teto e caem sempre no mesmo intervalo. A sucção começa, e a câmara inteira se inclina na direção dele.</i>',
                    '<i>Ao fim da Cisterna, uma massa de dutos entrelaçados bate contra as paredes num compasso lento. O Coração de Transferência é o ponto onde tudo se armazena e se redistribui. Nada nele pergunta o que passa, só se passa. As bombas ocultas estalam como juntas velhas. O grupo está no caminho do fluxo, e o fluxo leva o grupo.</i>',
                ),
            },
        },
        'brazier': {
            'solo': '<i>Um fogo baixo arde ao lado de um tanque vazio. O líquido rubro recua das paredes, e o zumbido das bombas diminui. A pressão nos canais afrouxa por um instante. O calor da brasa é o único fluxo que não pede nada. Aqui você pode descansar.</i>',
            'group': '<i>Um fogo baixo arde ao lado de um tanque vazio. O líquido rubro recua das paredes, e o zumbido das bombas diminui. A pressão nos canais afrouxa por um instante. O calor da brasa é o único fluxo que não pede nada. Aqui o grupo pode descansar.</i>',
        },
        'defeat_brazier': {
            'solo': (
                '<i>Você cai, e a Cisterna leva você pelo canal, como mais uma coisa a redistribuir. A correnteza é lenta e quente, e o escuro não tem margem. Então o fluxo se desvia, e uma válvula se abre para o último Braseiro. O fôlego retorna, as feridas se fecham, e você é devolvido ao fogo, recuperado.</i>',
                '<i>Você cai, e a pressão da Cisterna fecha sobre você sem violência. Tudo é corrente e peso. Então uma válvula cede, e o último Braseiro puxa o fluxo para si. O calor devolve o ritmo ao seu pulso e o fôlego volta ao corpo.</i>',
                '<i>Você cai, e o líquido rubro cobre o seu silêncio. A Cisterna conta você como carga, mas o último Braseiro reclama de volta o que é dele. O canal obedece e entrega você à brasa. As feridas se fecham, e o corpo se recompõe.</i>',
            ),
            'group': (
                '<i>O último do grupo cai, e a Cisterna leva todos pelo canal, como mais uma coisa a redistribuir. A correnteza é lenta e quente, e o escuro não tem margem. Então o fluxo se desvia, e uma válvula se abre para o último Braseiro. O fôlego retorna, as feridas se fecham, e todos são devolvidos ao fogo, recuperados.</i>',
                '<i>O último do grupo cai, e a pressão da Cisterna fecha sobre todos sem violência. Tudo é corrente e peso. Então uma válvula cede, e o último Braseiro puxa o fluxo para si. O calor devolve o ritmo aos pulsos e o fôlego volta aos corpos.</i>',
                '<i>O grupo cai, e o líquido rubro cobre o silêncio. A Cisterna conta todos como carga, mas o último Braseiro reclama de volta o que é dele. O canal obedece e entrega o grupo à brasa. As feridas se fecham, e os corpos se recompõem.</i>',
            ),
        },
        'defeat_final': {
            'solo': '<i>Você cai, e a Cisterna fecha a válvula atrás de você. Sem um Braseiro aceso, nenhum canal devolve o que levou. O líquido rubro sobe e cobre o duto por onde você veio. As recompensas provisórias da incursão foram perdidas. O que você viu e aprendeu aqui fica com você.</i>',
            'group': '<i>O último do grupo cai, e a Cisterna fecha a válvula atrás dos derrotados. Sem um Braseiro aceso, nenhum canal devolve o que levou. O líquido rubro sobe e cobre o duto por onde vieram. As recompensas provisórias da incursão foram perdidas. O que foi visto e aprendido aqui fica com cada um.</i>',
        },
        'expired': {
            'solo': '<i>A Cisterna esperou, e o fluxo não parou por você. As válvulas se fecharam uma a uma, e o duto voltou a encher. O líquido rubro cobriu os degraus da entrada. A sua passagem foi redistribuída com o resto.</i>',
            'group': '<i>A Cisterna esperou, e o fluxo não parou pelo grupo. As válvulas se fecharam uma a uma, e o duto voltou a encher. O líquido rubro cobriu os degraus da entrada. A passagem do grupo foi redistribuída com o resto.</i>',
        },
        'abandon': {
            'solo': '<i>Ainda dá para voltar pelo duto. Mas a Cisterna não interrompe o fluxo por quem parte. A válvula se fecha atrás de você. Se sair agora, esta incursão se encerra.</i>',
            'group': '<i>Ainda dá para voltar pelo duto. Mas a Cisterna não interrompe o fluxo por quem parte. A válvula se fecha atrás de você. Se sair agora, a sua incursão se encerra, e a expedição dos demais continua sem você.</i>',
        },
        'completed': {
            'solo': '<i>O Coração de Transferência perde a pressão. Os canais se esvaziam, devagar, até o último estalo de bomba. A Cisterna fica em silêncio, pela primeira vez sem fluxo. O líquido rubro estaciona nos tanques. Você saiu dela com o que veio buscar.</i>',
            'group': '<i>O Coração de Transferência perde a pressão. Os canais se esvaziam, devagar, até o último estalo de bomba. A Cisterna fica em silêncio, pela primeira vez sem fluxo. O líquido rubro estaciona nos tanques. O grupo saiu dela com o que veio buscar.</i>',
        },
    },
    'dungeon.altos.pedreira_contrapeso': {
        'entry': {
            'solo': '<i>Das Pedreiras Suspensas, uma rampa de arrasto leva você à Pedreira do Contrapeso. Guindastes antigos pendem sobre o corte, e cabos grossos cruzam o ar. Aqui se extraía e se movia pedra para a Região inteira. Os ciclos continuam, mesmo sem pedido. Você entra no meio de um trabalho que nunca recebeu ordem de parar.</i>',
            'group': '<i>Das Pedreiras Suspensas, uma rampa de arrasto leva o grupo à Pedreira do Contrapeso. Guindastes antigos pendem sobre o corte, e cabos grossos cruzam o ar. Aqui se extraía e se movia pedra para a Região inteira. Os ciclos continuam, mesmo sem pedido. O grupo entra no meio de um trabalho que nunca recebeu ordem de parar.</i>',
        },
        'openings': {
            1: {
                'solo': (
                    '<i>Um bloco desce pela rampa de arrasto. Um operário petrificado o empurra como sempre, e agora empurra você.</i>',
                    '<i>O cabo estica, e a rampa range. O operário petrificado repete o gesto contra você.</i>',
                    '<i>Poeira de basalto sobe da rampa. O operário petrificado ainda cumpre o turno, e você está no caminho.</i>',
                ),
                'group': (
                    '<i>Um bloco desce pela rampa de arrasto. Um operário petrificado o empurra como sempre, e agora empurra o grupo.</i>',
                    '<i>O cabo estica, e a rampa range. O operário petrificado repete o gesto contra o grupo.</i>',
                    '<i>Poeira de basalto sobe da rampa. O operário petrificado ainda cumpre o turno, e o grupo está no caminho.</i>',
                ),
            },
            2: {
                'solo': (
                    '<i>Na plataforma de transferência, a carga muda de mãos. Um operário petrificado e um escaravelho de basalto a defendem de você.</i>',
                    '<i>Pedra sobre pedra na plataforma. O operário petrificado vigia, e o escaravelho de basalto se arrasta até você.</i>',
                    '<i>A plataforma balança com o peso. Um operário petrificado e um escaravelho de basalto fecham o seu caminho.</i>',
                ),
                'group': (
                    '<i>Na plataforma de transferência, a carga muda de mãos. Um operário petrificado e um escaravelho de basalto a defendem do grupo.</i>',
                    '<i>Pedra sobre pedra na plataforma. O operário petrificado vigia, e o escaravelho de basalto se arrasta até o grupo.</i>',
                    '<i>A plataforma balança com o peso. Um operário petrificado e um escaravelho de basalto fecham o caminho do grupo.</i>',
                ),
            },
            3: {
                'solo': (
                    '<i>A prensa desce no ritmo de sempre. O Prensor Antigo esmaga o que passa, e você passa.</i>',
                    '<i>O Prensor Antigo ocupa a plataforma, imóvel como um bloco. Só a prensa se mexe, sobre você.</i>',
                    '<i>O chão treme a cada ciclo. O prensor antigo desce de novo, no seu rumo.</i>',
                ),
                'group': (
                    '<i>A prensa desce no ritmo de sempre. O Prensor Antigo esmaga o que passa, e o grupo passa.</i>',
                    '<i>O Prensor Antigo ocupa a plataforma, imóvel como um bloco. Só a prensa se mexe, sobre o grupo.</i>',
                    '<i>O chão treme a cada ciclo. O prensor antigo desce de novo, no rumo do grupo.</i>',
                ),
            },
            4: {
                'solo': (
                    '<i>Três travas de carga seguram o pátio. Um operário petrificado cuida do contrapeso e vem até você.</i>',
                    '<i>O contrapeso balança sobre o pátio. As travas de carga seguram, e o operário petrificado avança sobre você.</i>',
                    '<i>O pátio inteiro depende do contrapeso. Um operário petrificado passa pelas travas de carga e chega a você.</i>',
                ),
                'group': (
                    '<i>Três travas de carga seguram o pátio. Um operário petrificado cuida do contrapeso e vem até o grupo.</i>',
                    '<i>O contrapeso balança sobre o pátio. As travas de carga seguram, e o operário petrificado avança sobre o grupo.</i>',
                    '<i>O pátio inteiro depende do contrapeso. Um operário petrificado passa pelas travas de carga e chega ao grupo.</i>',
                ),
            },
            5: {
                'solo': (
                    '<i>Do alto, o Peso sem Fim desce, e volta a subir. Guindastes antigos gemem sob a carga, e cabos grossos vibram como cordas de um instrumento imenso. Não há demanda, não há ordem, e o ciclo continua. O chão do corte treme a cada descida. A próxima passa sobre você.</i>',
                    '<i>O último bloco nunca termina de cair. O Peso sem Fim domina o corte da pedreira, e a poeira que ele levanta nunca assenta. Os ciclos seguem, mesmo sem pedido e sem destino. Você está embaixo, na linha exata de uma descida. O cabo estala, e a sombra cresce.</i>',
                    '<i>O Peso sem Fim ocupa a pedreira inteira, pendurado entre guindastes que ninguém opera. Marcas de arrasto sulcam a pedra, antigas e repetidas, sempre pelo mesmo caminho. Ninguém mandou que parasse, e ele não parou. O balanço lento da carga mede o tempo do lugar. Quando o balanço muda de rumo, é para vir até você.</i>',
                    '<i>Sob o guindaste mais alto, uma massa de pedra e corrente sobe e desce num compasso cansado. É o Peso sem Fim, e não há ninguém para dizer onde pousá-lo. O ar tem gosto de pó e de ferrugem. Cada descida abre uma pequena cratera, e cada subida a deixa para trás. A cratera seguinte se abre sob você.</i>',
                ),
                'group': (
                    '<i>Do alto, o Peso sem Fim desce, e volta a subir. Guindastes antigos gemem sob a carga, e cabos grossos vibram como cordas de um instrumento imenso. Não há demanda, não há ordem, e o ciclo continua. O chão do corte treme a cada descida. A próxima passa sobre o grupo.</i>',
                    '<i>O último bloco nunca termina de cair. O Peso sem Fim domina o corte da pedreira, e a poeira que ele levanta nunca assenta. Os ciclos seguem, mesmo sem pedido e sem destino. O grupo está embaixo, na linha exata de uma descida. O cabo estala, e a sombra cresce.</i>',
                    '<i>O Peso sem Fim ocupa a pedreira inteira, pendurado entre guindastes que ninguém opera. Marcas de arrasto sulcam a pedra, antigas e repetidas, sempre pelo mesmo caminho. Ninguém mandou que parasse, e ele não parou. O balanço lento da carga mede o tempo do lugar. Quando o balanço muda de rumo, é para vir até o grupo.</i>',
                    '<i>Sob o guindaste mais alto, uma massa de pedra e corrente sobe e desce num compasso cansado. É o Peso sem Fim, e não há ninguém para dizer onde pousá-lo. O ar tem gosto de pó e de ferrugem. Cada descida abre uma pequena cratera, e cada subida a deixa para trás. A cratera seguinte se abre sob o grupo.</i>',
                ),
            },
        },
        'brazier': {
            'solo': '<i>Um fogo baixo arde junto a um trilho abandonado. Os cabos param de ranger, e o ar fica sem poeira. O ciclo da pedreira continua lá fora, sem pressa. Por um instante, nada precisa ser levantado. Aqui você pode descansar.</i>',
            'group': '<i>Um fogo baixo arde junto a um trilho abandonado. Os cabos param de ranger, e o ar fica sem poeira. O ciclo da pedreira continua lá fora, sem pressa. Por um instante, nada precisa ser levantado. Aqui o grupo pode descansar.</i>',
        },
        'defeat_brazier': {
            'solo': (
                '<i>Você cai, e o peso da pedreira desce sobre você sem esforço. Tudo é carga e silêncio. Então um cabo se estica, o trilho se inclina, e o fogo do último Braseiro puxa você de volta. O fôlego retorna, as feridas se fecham, e você desperta no trilho baixo, ao calor das brasas.</i>',
                '<i>Você cai, e a pedreira o conta como mais uma carga a mover. O basalto esfria o seu corpo. Mas o último Braseiro arde no trilho baixo, e o guindaste do calor levanta você. O peso sai dos ombros, e o fôlego volta.</i>',
                '<i>Você cai, e a poeira de basalto cobre o seu silêncio. O ciclo da pedreira segue, indiferente. Então o último Braseiro quebra o ritmo, com um estalo de brasa. Ele arrasta você pelo trilho até o fogo, e as feridas se fecham ao calor.</i>',
            ),
            'group': (
                '<i>O último do grupo cai, e o peso da pedreira desce sobre todos sem esforço. Tudo é carga e silêncio. Então um cabo se estica, o trilho se inclina, e o fogo do último Braseiro puxa todos de volta. O fôlego retorna, as feridas se fecham, e todos despertam no trilho baixo, ao calor das brasas.</i>',
                '<i>O último do grupo cai, e a pedreira os conta como mais uma carga a mover. O basalto esfria os corpos. Mas o último Braseiro arde no trilho baixo, e o guindaste do calor levanta cada um. O peso sai dos ombros, e o fôlego volta.</i>',
                '<i>O grupo cai, e a poeira de basalto cobre o silêncio. O ciclo da pedreira segue, indiferente. Então o último Braseiro quebra o ritmo, com um estalo de brasa. Ele arrasta todos pelo trilho até o fogo, e as feridas se fecham ao calor.</i>',
            ),
        },
        'defeat_final': {
            'solo': '<i>Você cai, e a pedreira registra só mais uma carga movida. Sem um Braseiro aceso, nenhum trilho leva você de volta. O pó de basalto cobre a rampa por onde veio. As recompensas provisórias da incursão foram perdidas. O que você viu e aprendeu aqui fica com você.</i>',
            'group': '<i>O último do grupo cai, e a pedreira registra só mais uma carga movida. Sem um Braseiro aceso, nenhum trilho leva ninguém de volta. O pó de basalto cobre a rampa por onde vieram. As recompensas provisórias da incursão foram perdidas. O que foi visto e aprendido aqui fica com cada um.</i>',
        },
        'expired': {
            'solo': '<i>A Pedreira esperou, e o ciclo não esperou por você. Os guindastes completaram mais uma volta, e a rampa foi coberta de pó. O corte se fechou em silêncio. Da sua passagem, restou só uma marca de arrasto.</i>',
            'group': '<i>A Pedreira esperou, e o ciclo não esperou pelo grupo. Os guindastes completaram mais uma volta, e a rampa foi coberta de pó. O corte se fechou em silêncio. Da passagem do grupo, restou só uma marca de arrasto.</i>',
        },
        'abandon': {
            'solo': '<i>Ainda dá para subir a rampa. Mas a pedreira não para por quem sai. O ciclo continua no mesmo ritmo, com ou sem você. Se sair agora, esta incursão se encerra.</i>',
            'group': '<i>Ainda dá para subir a rampa. Mas a pedreira não para por quem sai. O ciclo continua no mesmo ritmo, com ou sem você. Se sair agora, a sua incursão se encerra, e a expedição dos demais continua sem você.</i>',
        },
        'completed': {
            'solo': '<i>O Peso sem Fim chega, enfim, ao chão. Os cabos soltam, e os guindastes param no meio do movimento. A Pedreira do Contrapeso fica imóvel, pela primeira vez sem ciclo. A poeira de basalto assenta devagar sobre o corte. Você saiu dela com o que veio buscar.</i>',
            'group': '<i>O Peso sem Fim chega, enfim, ao chão. Os cabos soltam, e os guindastes param no meio do movimento. A Pedreira do Contrapeso fica imóvel, pela primeira vez sem ciclo. A poeira de basalto assenta devagar sobre o corte. O grupo saiu dela com o que veio buscar.</i>',
        },
    },
    'dungeon.altos.bastilha_profunda': {
        'entry': {
            'solo': '<i>Da Bastilha de Carga, uma escada fria leva você à Bastilha Profunda. Placas de ordem cobrem as paredes, escritas em ordem de prioridade. Algumas dizem que a passagem deve abrir. Outras dizem que deve fechar. Nenhuma foi revogada. Você entra num arquivo de emergência que ainda não decidiu o que fazer.</i>',
            'group': '<i>Da Bastilha de Carga, uma escada fria leva o grupo à Bastilha Profunda. Placas de ordem cobrem as paredes, escritas em ordem de prioridade. Algumas dizem que a passagem deve abrir. Outras dizem que deve fechar. Nenhuma foi revogada. O grupo entra num arquivo de emergência que ainda não decidiu o que fazer.</i>',
        },
        'openings': {
            1: {
                'solo': (
                    '<i>No arquivo de trânsito, as ordens ainda se empilham. Um vigia de carga confere a sua passagem e a nega.</i>',
                    '<i>O arquivo guarda quem passou e quem deveria passar. O vigia de carga não encontra você na lista.</i>',
                    '<i>Placas de pedra enchem as prateleiras. O vigia de carga segue a ordem mais recente, e ela é contra você.</i>',
                ),
                'group': (
                    '<i>No arquivo de trânsito, as ordens ainda se empilham. Um vigia de carga confere a passagem do grupo e a nega.</i>',
                    '<i>O arquivo guarda quem passou e quem deveria passar. O vigia de carga não encontra o grupo na lista.</i>',
                    '<i>Placas de pedra enchem as prateleiras. O vigia de carga segue a ordem mais recente, e ela é contra o grupo.</i>',
                ),
            },
            2: {
                'solo': (
                    '<i>Na passagem de serviço, duas ordens se cruzam. Um vigia de carga segura o corredor, e um quebra-cabos rói os apoios. Ambos vêm até você.</i>',
                    '<i>O vigia de carga segura a passagem, e o quebra-cabos corta o cabo. Nenhum dos dois cede a você.</i>',
                    '<i>A passagem exige duas coisas opostas. O vigia de carga a mantém, o quebra-cabos a rói, e você está no meio.</i>',
                ),
                'group': (
                    '<i>Na passagem de serviço, duas ordens se cruzam. Um vigia de carga segura o corredor, e um quebra-cabos rói os apoios. Ambos vêm até o grupo.</i>',
                    '<i>O vigia de carga segura a passagem, e o quebra-cabos corta o cabo. Nenhum dos dois cede ao grupo.</i>',
                    '<i>A passagem exige duas coisas opostas. O vigia de carga a mantém, o quebra-cabos a rói, e o grupo está no meio.</i>',
                ),
            },
            3: {
                'solo': (
                    '<i>Uma ponte estreita cruza o vão. O Custódio de Ponte decide quem passa, e não é você.</i>',
                    '<i>O custódio de ponte mantém a travessia fechada, por uma ordem que ninguém lembra. Você a desafia.</i>',
                    '<i>Sobre a ponte, nenhuma ordem se repete. O custódio de ponte escolhe uma e avança contra você.</i>',
                ),
                'group': (
                    '<i>Uma ponte estreita cruza o vão. O Custódio de Ponte decide quem passa, e não é o grupo.</i>',
                    '<i>O custódio de ponte mantém a travessia fechada, por uma ordem que ninguém lembra. O grupo a desafia.</i>',
                    '<i>Sobre a ponte, nenhuma ordem se repete. O custódio de ponte escolhe uma e avança contra o grupo.</i>',
                ),
            },
            4: {
                'solo': (
                    '<i>O coordenador de carga reorganiza as prioridades, e você caiu para o fim da fila.</i>',
                    '<i>Na sala de carga, cada ordem substitui a anterior. O Coordenador de Carga repete a troca, e agora fala de você.</i>',
                    '<i>O coordenador de carga tenta ordenar o que não se ordena, e a desordem é você.</i>',
                ),
                'group': (
                    '<i>O coordenador de carga reorganiza as prioridades, e o grupo caiu para o fim da fila.</i>',
                    '<i>Na sala de carga, cada ordem substitui a anterior. O Coordenador de Carga repete a troca, e agora fala do grupo.</i>',
                    '<i>O coordenador de carga tenta ordenar o que não se ordena, e a desordem é o grupo.</i>',
                ),
            },
            5: {
                'solo': (
                    '<i>No último nível, placas de ordem cobrem as paredes, e nenhuma foi revogada. O Guardião do Contrapeso sustenta a decisão que ninguém tomou. Pontos de ancoragem prendem a câmara em cada canto, esticados em direções opostas. Algumas ordens mandam abrir, outras mandam fechar, e ele cumpre todas. Você é a prioridade nova, e ele se volta para você.</i>',
                    '<i>Pontos de ancoragem prendem a câmara, e o Guardião do Contrapeso responde a todas as ordens ao mesmo tempo, inclusive contra você. As correntes puxam em direções contrárias e se equilibram no ar. O ruído é o de duas máquinas discutindo sem palavras. Nenhuma cede. Ele avança entre elas, pesado e dividido.</i>',
                    '<i>A prioridade final nunca foi definida. O Guardião do Contrapeso carrega o peso das duas versões, a que abre e a que fecha, e sustenta ambas sem escolher. Cada passo dele soa como um protocolo contra o outro. As placas nas paredes rangem, como se tentassem se reordenar. Ele desce o peso sobre você, qualquer que seja a ordem vencedora.</i>',
                    '<i>A última câmara da Bastilha é um arquivo de emergência com todas as emergências ainda abertas. O Guardião do Contrapeso está no centro, com correntes presas a âncoras que se anulam. Ele não escolhe um lado, porque nunca houve quem lhe mandasse escolher. A contradição o mantém de pé e em movimento. E ela agora aponta para você.</i>',
                ),
                'group': (
                    '<i>No último nível, placas de ordem cobrem as paredes, e nenhuma foi revogada. O Guardião do Contrapeso sustenta a decisão que ninguém tomou. Pontos de ancoragem prendem a câmara em cada canto, esticados em direções opostas. Algumas ordens mandam abrir, outras mandam fechar, e ele cumpre todas. O grupo é a prioridade nova, e ele se volta para o grupo.</i>',
                    '<i>Pontos de ancoragem prendem a câmara, e o Guardião do Contrapeso responde a todas as ordens ao mesmo tempo, inclusive contra o grupo. As correntes puxam em direções contrárias e se equilibram no ar. O ruído é o de duas máquinas discutindo sem palavras. Nenhuma cede. Ele avança entre elas, pesado e dividido.</i>',
                    '<i>A prioridade final nunca foi definida. O Guardião do Contrapeso carrega o peso das duas versões, a que abre e a que fecha, e sustenta ambas sem escolher. Cada passo dele soa como um protocolo contra o outro. As placas nas paredes rangem, como se tentassem se reordenar. Ele desce o peso sobre o grupo, qualquer que seja a ordem vencedora.</i>',
                    '<i>A última câmara da Bastilha é um arquivo de emergência com todas as emergências ainda abertas. O Guardião do Contrapeso está no centro, com correntes presas a âncoras que se anulam. Ele não escolhe um lado, porque nunca houve quem lhe mandasse escolher. A contradição o mantém de pé e em movimento. E ela agora aponta para o grupo.</i>',
                ),
            },
        },
        'brazier': {
            'solo': '<i>Um fogo baixo arde numa sala de ordem sem placas. Nenhuma prioridade chega até aqui. As ordens da Bastilha ficam do lado de fora, em silêncio. Por um instante, ninguém precisa decidir nada. Aqui você pode descansar.</i>',
            'group': '<i>Um fogo baixo arde numa sala de ordem sem placas. Nenhuma prioridade chega até aqui. As ordens da Bastilha ficam do lado de fora, em silêncio. Por um instante, ninguém precisa decidir nada. Aqui o grupo pode descansar.</i>',
        },
        'defeat_brazier': {
            'solo': (
                '<i>Você cai, e a Bastilha registra a ordem de recolher você, e a ordem contrária também. Por um tempo, nenhuma das duas vence. Então o último Braseiro desempata: o fogo chama, e a ordem do calor prevalece. O fôlego retorna, as feridas se fecham, e você acorda junto às brasas.</i>',
                '<i>Você cai, e todas as placas dizem coisas diferentes sobre o que fazer com você. Nenhuma é obedecida. Só o último Braseiro dá uma instrução simples e clara: voltar. O fogo recompõe o seu corpo, e o fôlego retorna sem protocolo.</i>',
                '<i>Você cai, e a Bastilha arquiva a queda em duas gavetas ao mesmo tempo. O silêncio é de papel e pedra. Mas o último Braseiro não pertence a arquivo algum. Ele reivindica você, e o calor refaz o que a ordem deixou quebrado.</i>',
            ),
            'group': (
                '<i>O último do grupo cai, e a Bastilha registra a ordem de recolher todos, e a ordem contrária também. Por um tempo, nenhuma das duas vence. Então o último Braseiro desempata: o fogo chama, e a ordem do calor prevalece. O fôlego retorna, as feridas se fecham, e todos acordam junto às brasas.</i>',
                '<i>O último do grupo cai, e todas as placas dizem coisas diferentes sobre o que fazer com eles. Nenhuma é obedecida. Só o último Braseiro dá uma instrução simples e clara: voltar. O fogo recompõe os corpos, e o fôlego retorna sem protocolo.</i>',
                '<i>O grupo cai, e a Bastilha arquiva a queda em duas gavetas ao mesmo tempo. O silêncio é de papel e pedra. Mas o último Braseiro não pertence a arquivo algum. Ele reivindica todos, e o calor refaz o que a ordem deixou quebrado.</i>',
            ),
        },
        'defeat_final': {
            'solo': '<i>Você cai, e a Bastilha arquiva o caso sem concluir. Sem um Braseiro aceso, nenhuma ordem manda você de volta. As portas obedecem a uma instrução antiga e se fecham. As recompensas provisórias da incursão foram perdidas. O que você viu e aprendeu aqui fica com você.</i>',
            'group': '<i>O último do grupo cai, e a Bastilha arquiva o caso sem concluir. Sem um Braseiro aceso, nenhuma ordem manda ninguém de volta. As portas obedecem a uma instrução antiga e se fecham. As recompensas provisórias da incursão foram perdidas. O que foi visto e aprendido aqui fica com cada um.</i>',
        },
        'expired': {
            'solo': '<i>A Bastilha esperou, e uma ordem mais antiga prevaleceu sobre a sua. As portas se fecharam por prioridade. O arquivo voltou à ordem de antes, e o que era seu foi guardado. Não resta nenhum registro de que você passou por aqui.</i>',
            'group': '<i>A Bastilha esperou, e uma ordem mais antiga prevaleceu sobre a do grupo. As portas se fecharam por prioridade. O arquivo voltou à ordem de antes, e o que era do grupo foi guardado. Não resta nenhum registro de que o grupo passou por aqui.</i>',
        },
        'abandon': {
            'solo': '<i>Ainda dá para voltar. Mas a Bastilha não revoga a ordem de quem sai. A saída é registrada, e a incursão fica arquivada. Se sair agora, esta incursão se encerra.</i>',
            'group': '<i>Ainda dá para voltar. Mas a Bastilha não revoga a ordem de quem sai. A saída é registrada, e a incursão fica arquivada. Se sair agora, a sua incursão se encerra, e a expedição dos demais continua sem você.</i>',
        },
        'completed': {
            'solo': '<i>O Guardião do Contrapeso cede, e as ordens em disputa se calam. Nenhuma venceu, e nenhuma foi revogada. As placas continuam nas paredes, mudas. A Bastilha Profunda guarda a decisão que ninguém tomou. Você saiu dela com o que veio buscar.</i>',
            'group': '<i>O Guardião do Contrapeso cede, e as ordens em disputa se calam. Nenhuma venceu, e nenhuma foi revogada. As placas continuam nas paredes, mudas. A Bastilha Profunda guarda a decisão que ninguém tomou. O grupo saiu dela com o que veio buscar.</i>',
        },
    },
    'dungeon.confins.arquivo_retorno': {
        'entry': {
            'solo': '<i>Das Estradas Ausentes, uma porta de registro leva você ao Arquivo do Retorno. Aqui se anotava cada equipe que partia e cada equipe que voltava. As placas de entrada e de saída estão intactas, lado a lado. Algumas se repetem, com o mesmo nome e a mesma marca. Você procura o seu nome entre elas e não tem certeza do que vai achar.</i>',
            'group': '<i>Das Estradas Ausentes, uma porta de registro leva o grupo ao Arquivo do Retorno. Aqui se anotava cada equipe que partia e cada equipe que voltava. As placas de entrada e de saída estão intactas, lado a lado. Algumas se repetem, com o mesmo nome e a mesma marca. O grupo procura o seu nome entre elas e não tem certeza do que vai achar.</i>',
        },
        'openings': {
            1: {
                'solo': (
                    '<i>Na mesa de entrada, um registro se repete. Um eco sem origem espera ao lado dele e se volta para você.</i>',
                    '<i>A mesa guarda a mesma marca duas vezes. O eco sem origem a confere, e depois confere você.</i>',
                    '<i>Ninguém assinou, mas há tinta fresca. Um eco sem origem se vira na sua direção.</i>',
                ),
                'group': (
                    '<i>Na mesa de entrada, um registro se repete. Um eco sem origem espera ao lado dele e se volta para o grupo.</i>',
                    '<i>A mesa guarda a mesma marca duas vezes. O eco sem origem a confere, e depois confere o grupo.</i>',
                    '<i>Ninguém assinou, mas há tinta fresca. Um eco sem origem se vira na direção do grupo.</i>',
                ),
            },
            2: {
                'solo': (
                    '<i>Na ala de registros, o mesmo estado aparece em dois lugares. Dois ecos sem origem o guardam e avançam sobre você.</i>',
                    '<i>Duas cópias do mesmo registro, lado a lado. Os ecos sem origem se movem em par até você.</i>',
                    '<i>A ala repete o que já foi escrito. Dois ecos sem origem percorrem as prateleiras e fecham o cerco ao seu redor.</i>',
                ),
                'group': (
                    '<i>Na ala de registros, o mesmo estado aparece em dois lugares. Dois ecos sem origem o guardam e avançam sobre o grupo.</i>',
                    '<i>Duas cópias do mesmo registro, lado a lado. Os ecos sem origem se movem em par até o grupo.</i>',
                    '<i>A ala repete o que já foi escrito. Dois ecos sem origem percorrem as prateleiras e fecham o cerco ao redor do grupo.</i>',
                ),
            },
            3: {
                'solo': (
                    '<i>O corredor de volta liga a saída à entrada. O Guardião do Retorno o mantém aberto, nos dois sentidos, e barra você.</i>',
                    '<i>O Guardião do Retorno confere quem volta e quem parte. Ninguém passa sem registro, e você não tem.</i>',
                    '<i>Um corredor comprido, e uma só ordem: confirmar o retorno. O guardião do retorno a cumpre diante de você.</i>',
                ),
                'group': (
                    '<i>O corredor de volta liga a saída à entrada. O Guardião do Retorno o mantém aberto, nos dois sentidos, e barra o grupo.</i>',
                    '<i>O Guardião do Retorno confere quem volta e quem parte. Ninguém passa sem registro, e o grupo não tem.</i>',
                    '<i>Um corredor comprido, e uma só ordem: confirmar o retorno. O guardião do retorno a cumpre diante do grupo.</i>',
                ),
            },
            4: {
                'solo': (
                    '<i>As placas de registro de entrada e de saída cercam o livro fechado. Um eco sem origem o protege de você.</i>',
                    '<i>O livro fechado guarda a última página. O eco sem origem não deixa que você a abra.</i>',
                    '<i>Entrada e saída, lado a lado. Um eco sem origem lê o que está escrito nelas, e lê você.</i>',
                ),
                'group': (
                    '<i>As placas de registro de entrada e de saída cercam o livro fechado. Um eco sem origem o protege do grupo.</i>',
                    '<i>O livro fechado guarda a última página. O eco sem origem não deixa que o grupo a abra.</i>',
                    '<i>Entrada e saída, lado a lado. Um eco sem origem lê o que está escrito nelas, e lê o grupo.</i>',
                ),
            },
            5: {
                'solo': (
                    '<i>Na sala do retorno, O Que Chega Antes já está lá. Placas de entrada e de saída enfileiram os mesmos nomes, lado a lado, intactas. Ele esperava por você, de pé diante do livro de registro. O ar cheira a papel velho e a tinta que nunca secou. Quando você entra, ele já está virado para a porta.</i>',
                    '<i>O Que Chega Antes aguarda a equipe que ainda não chegou, e você é essa equipe. As placas de registro repetem nomes e marcas, algumas com a mesma letra e o mesmo desgaste. A sala devolve cada som com um atraso estranho, como se já o conhecesse. Nada ali afirma que o tempo andou para trás. Só diz que o registro está feito, e ele o confirma.</i>',
                    '<i>O registro final já foi feito. O Que Chega Antes o confirma, e se volta para você. As placas de entrada ficam de um lado, as de saída do outro, e as duas fileiras estão completas. Falta só passar pelo meio. O livro de registro está aberto sobre a mesa, com a tinta ainda fresca. Ele não precisa de convite.</i>',
                    '<i>Entre as placas de entrada e as de saída, uma figura espera junto ao livro fechado. O Que Chega Antes parece ter estado ali desde sempre, e ainda assim se move como quem acaba de chegar. O eco da sala responde a cada passo com o mesmo som, repetido. Não há surpresa nele, e não há pressa. Ele vem até você.</i>',
                ),
                'group': (
                    '<i>Na sala do retorno, O Que Chega Antes já está lá. Placas de entrada e de saída enfileiram os mesmos nomes, lado a lado, intactas. Ele esperava por o grupo, de pé diante do livro de registro. O ar cheira a papel velho e a tinta que nunca secou. Quando o grupo entra, ele já está virado para a porta.</i>',
                    '<i>O Que Chega Antes aguarda a equipe que ainda não chegou, e o grupo é essa equipe. As placas de registro repetem nomes e marcas, algumas com a mesma letra e o mesmo desgaste. A sala devolve cada som com um atraso estranho, como se já o conhecesse. Nada ali afirma que o tempo andou para trás. Só diz que o registro está feito, e ele o confirma.</i>',
                    '<i>O registro final já foi feito. O Que Chega Antes o confirma, e se volta para o grupo. As placas de entrada ficam de um lado, as de saída do outro, e as duas fileiras estão completas. Falta só passar pelo meio. O livro de registro está aberto sobre a mesa, com a tinta ainda fresca. Ele não precisa de convite.</i>',
                    '<i>Entre as placas de entrada e as de saída, uma figura espera junto ao livro fechado. O Que Chega Antes parece ter estado ali desde sempre, e ainda assim se move como quem acaba de chegar. O eco da sala responde a cada passo com o mesmo som, repetido. Não há surpresa nele, e não há pressa. Ele vem até o grupo.</i>',
                ),
            },
        },
        'brazier': {
            'solo': '<i>Um fogo baixo arde sobre uma mesa de registro vazia. Nenhuma página aqui foi escrita ainda. O cheiro de papel de pedra mistura-se à fumaça. Por um instante, ninguém precisa constar. Aqui você pode descansar.</i>',
            'group': '<i>Um fogo baixo arde sobre uma mesa de registro vazia. Nenhuma página aqui foi escrita ainda. O cheiro de papel de pedra mistura-se à fumaça. Por um instante, ninguém precisa constar. Aqui o grupo pode descansar.</i>',
        },
        'defeat_brazier': {
            'solo': (
                '<i>Você cai, e o Arquivo anota a saída antes que ela aconteça. Por um momento, o seu nome consta em duas colunas. Então o último Braseiro é lido como retorno: o fogo chama, e a página se corrige. O fôlego retorna, as feridas se fecham, e você volta às brasas, registrado de novo como presente.</i>',
                '<i>Você cai, e a placa de saída recebe o seu nome. Logo depois, a de entrada também. O Arquivo não sabe qual vale. O último Braseiro sabe: ele risca a saída, e o calor devolve você à página dos vivos de fôlego e osso.</i>',
                '<i>Você cai, e o seu retorno é anotado antes da queda. Por um instante, tudo já aconteceu duas vezes. Então o último Braseiro apaga a duplicata, e só resta uma versão sua: a que acorda junto ao fogo, com o corpo refeito.</i>',
            ),
            'group': (
                '<i>O último do grupo cai, e o Arquivo anota a saída antes que ela aconteça. Por um momento, o nome de cada um consta em duas colunas. Então o último Braseiro é lido como retorno: o fogo chama, e a página se corrige. O fôlego retorna, as feridas se fecham, e todos voltam às brasas, registrados de novo como presentes.</i>',
                '<i>O último do grupo cai, e a placa de saída recebe os nomes. Logo depois, a de entrada também. O Arquivo não sabe qual vale. O último Braseiro sabe: ele risca a saída, e o calor devolve todos à página dos vivos de fôlego e osso.</i>',
                '<i>O grupo cai, e o retorno de todos é anotado antes da queda. Por um instante, tudo já aconteceu duas vezes. Então o último Braseiro apaga a duplicata, e só resta uma versão do grupo: a que acorda junto ao fogo, com os corpos refeitos.</i>',
            ),
        },
        'defeat_final': {
            'solo': '<i>Você cai, e o Arquivo marca a sua saída sem marcar o retorno. Sem um Braseiro aceso, nenhuma linha fecha a página. A porta de registro se fecha com o último nome ainda em aberto. As recompensas provisórias da incursão foram perdidas. O que você viu e aprendeu aqui fica com você.</i>',
            'group': '<i>O último do grupo cai, e o Arquivo marca a saída sem marcar o retorno. Sem um Braseiro aceso, nenhuma linha fecha a página. A porta de registro se fecha com o último nome ainda em aberto. As recompensas provisórias da incursão foram perdidas. O que foi visto e aprendido aqui fica com cada um.</i>',
        },
        'expired': {
            'solo': '<i>O Arquivo esperou, e o seu registro ficou sem retorno. A página foi fechada com a saída em aberto. A porta de entrada voltou a ser só uma porta. Nenhuma placa guarda o seu nome.</i>',
            'group': '<i>O Arquivo esperou, e o registro do grupo ficou sem retorno. A página foi fechada com a saída em aberto. A porta de entrada voltou a ser só uma porta. Nenhuma placa guarda o nome do grupo.</i>',
        },
        'abandon': {
            'solo': '<i>Ainda dá para voltar. Mas o Arquivo registra a saída, e o que se registra, consta. Esta página ficará marcada sem conclusão. Se sair agora, esta incursão se encerra.</i>',
            'group': '<i>Ainda dá para voltar. Mas o Arquivo registra a saída, e o que se registra, consta. Esta página ficará marcada sem conclusão. Se sair agora, a sua incursão se encerra, e a expedição dos demais continua sem você.</i>',
        },
        'completed': {
            'solo': '<i>O Que Chega Antes não está mais lá. O registro final finalmente fecha, entrada e saída no mesmo traço. As placas repetidas do Arquivo do Retorno se calam. A página, por fim, tem apenas uma versão. Você saiu dele com o que veio buscar.</i>',
            'group': '<i>O Que Chega Antes não está mais lá. O registro final finalmente fecha, entrada e saída no mesmo traço. As placas repetidas do Arquivo do Retorno se calam. A página, por fim, tem apenas uma versão. O grupo saiu dele com o que veio buscar.</i>',
        },
    },
    'dungeon.confins.camara_contradicoes': {
        'entry': {
            'solo': '<i>Do Nó Central, um corredor de referência leva você à Câmara das Contradições. Aqui se conciliavam leituras que discordavam entre si. Hoje as paredes guardam as duas versões, lado a lado, sem se anularem. Cada placa afirma uma coisa, e a vizinha afirma o oposto. Você avança sem saber qual delas está certa.</i>',
            'group': '<i>Do Nó Central, um corredor de referência leva o grupo à Câmara das Contradições. Aqui se conciliavam leituras que discordavam entre si. Hoje as paredes guardam as duas versões, lado a lado, sem se anularem. Cada placa afirma uma coisa, e a vizinha afirma o oposto. O grupo avança sem saber qual delas está certa.</i>',
        },
        'openings': {
            1: {
                'solo': (
                    '<i>No corredor da referência, uma placa afirma que ele está vazio. Um vigia desfasado o percorre até você.</i>',
                    '<i>O vigia desfasado e a placa documental discordam sobre você. Ele faz a ronda mesmo assim.</i>',
                    '<i>A ronda do vigia desfasado chega antes ou depois do tempo. Nunca na hora, e agora é a sua.</i>',
                ),
                'group': (
                    '<i>No corredor da referência, uma placa afirma que ele está vazio. Um vigia desfasado o percorre até o grupo.</i>',
                    '<i>O vigia desfasado e a placa documental discordam sobre o grupo. Ele faz a ronda mesmo assim.</i>',
                    '<i>A ronda do vigia desfasado chega antes ou depois do tempo. Nunca na hora, e agora é a do grupo.</i>',
                ),
            },
            2: {
                'solo': (
                    '<i>No ponto de controle, outra placa nega a primeira. O Custódio do Nó Central confere as duas e barra você.</i>',
                    '<i>O custódio do Nó Central guarda a passagem, sem decidir qual afirmação vale, e você não passa.</i>',
                    '<i>Duas versões do mesmo posto. O Custódio do Nó Central cumpre ambas contra você.</i>',
                ),
                'group': (
                    '<i>No ponto de controle, outra placa nega a primeira. O Custódio do Nó Central confere as duas e barra o grupo.</i>',
                    '<i>O custódio do Nó Central guarda a passagem, sem decidir qual afirmação vale, e o grupo não passa.</i>',
                    '<i>Duas versões do mesmo posto. O Custódio do Nó Central cumpre ambas contra o grupo.</i>',
                ),
            },
            3: {
                'solo': (
                    '<i>O preceptor de contradição ocupa a mesa das ordens. Nenhuma ordem desta mesa confirma a outra, nem a respeito de você.</i>',
                    '<i>Na mesa, cada ordem anula a anterior. O Preceptor de Contradição as repete sem resolver, e avança sobre você.</i>',
                    '<i>O pátio de referência está cheio de ordens opostas. O preceptor de contradição emite todas, e uma é contra você.</i>',
                ),
                'group': (
                    '<i>O preceptor de contradição ocupa a mesa das ordens. Nenhuma ordem desta mesa confirma a outra, nem a respeito do grupo.</i>',
                    '<i>Na mesa, cada ordem anula a anterior. O Preceptor de Contradição as repete sem resolver, e avança sobre o grupo.</i>',
                    '<i>O pátio de referência está cheio de ordens opostas. O preceptor de contradição emite todas, e uma é contra o grupo.</i>',
                ),
            },
            4: {
                'solo': (
                    '<i>Duas ordens, dois executores. O Custódio do Nó Central e o Preceptor de Contradição discordam entre si, e concordam contra você.</i>',
                    '<i>O registro físico mostra duas versões. O custódio do Nó Central e o preceptor de contradição cumprem uma cada, e ambas passam por você.</i>',
                    '<i>Um mesmo fato, duas respostas. O custódio do Nó Central e o preceptor de contradição avançam sobre você.</i>',
                ),
                'group': (
                    '<i>Duas ordens, dois executores. O Custódio do Nó Central e o Preceptor de Contradição discordam entre si, e concordam contra o grupo.</i>',
                    '<i>O registro físico mostra duas versões. O custódio do Nó Central e o preceptor de contradição cumprem uma cada, e ambas passam pelo grupo.</i>',
                    '<i>Um mesmo fato, duas respostas. O custódio do Nó Central e o preceptor de contradição avançam sobre o grupo.</i>',
                ),
            },
            5: {
                'solo': (
                    '<i>A Testemunha Impossível viu as duas versões e confirma ambas. Placas de afirmação cercam a sala, cada uma dizendo o oposto da vizinha. Em uma delas, você já a venceu; em outra, você nunca chegou. Nenhuma se apaga. Ela avança, e as duas versões avançam juntas com ela.</i>',
                    '<i>Duas placas de afirmação cercam a sala, e nenhuma cede à outra. A Testemunha Impossível afirma e nega você ao mesmo tempo, com a mesma calma. As paredes guardam leituras que discordam e que continuam discordando. O ar tem peso de coisa dita duas vezes. Ela se aproxima sem escolher qual das vozes seguir.</i>',
                    '<i>A última sala exige uma versão só, e a Testemunha Impossível não escolhe. Cada placa ao redor reivindica a sua verdade, em letras limpas, ao lado da contrária. Ela caminha sobre a fronteira entre elas, sem pender para nenhum lado. Quando fala, são duas vozes num mesmo som. E avança sobre você.</i>',
                    '<i>No centro da Câmara, uma figura parece estar de pé em dois lugares ao mesmo tempo. A Testemunha Impossível olha para você com uma expressão e, logo depois, com a oposta. Atrás dela, as placas de afirmação se contradizem em silêncio. Aqui ninguém concilia nada, só atesta. E o que ela atesta, neste instante, é que você está ao alcance.</i>',
                ),
                'group': (
                    '<i>A Testemunha Impossível viu as duas versões e confirma ambas. Placas de afirmação cercam a sala, cada uma dizendo o oposto da vizinha. Em uma delas, o grupo já a venceu; em outra, o grupo nunca chegou. Nenhuma se apaga. Ela avança, e as duas versões avançam juntas com ela.</i>',
                    '<i>Duas placas de afirmação cercam a sala, e nenhuma cede à outra. A Testemunha Impossível afirma e nega o grupo ao mesmo tempo, com a mesma calma. As paredes guardam leituras que discordam e que continuam discordando. O ar tem peso de coisa dita duas vezes. Ela se aproxima sem escolher qual das vozes seguir.</i>',
                    '<i>A última sala exige uma versão só, e a Testemunha Impossível não escolhe. Cada placa ao redor reivindica a sua verdade, em letras limpas, ao lado da contrária. Ela caminha sobre a fronteira entre elas, sem pender para nenhum lado. Quando fala, são duas vozes num mesmo som. E avança sobre o grupo.</i>',
                    '<i>No centro da Câmara, uma figura parece estar de pé em dois lugares ao mesmo tempo. A Testemunha Impossível olha para o grupo com uma expressão e, logo depois, com a oposta. Atrás dela, as placas de afirmação se contradizem em silêncio. Aqui ninguém concilia nada, só atesta. E o que ela atesta, neste instante, é que o grupo está ao alcance.</i>',
                ),
            },
        },
        'brazier': {
            'solo': '<i>Um fogo baixo arde num pátio onde só há uma versão. A brasa não discute com ninguém. As placas ao redor estão em branco, como se esperassem. Por um instante, só uma coisa é verdade: o calor. Aqui você pode descansar.</i>',
            'group': '<i>Um fogo baixo arde num pátio onde só há uma versão. A brasa não discute com ninguém. As placas ao redor estão em branco, como se esperassem. Por um instante, só uma coisa é verdade: o calor. Aqui o grupo pode descansar.</i>',
        },
        'defeat_brazier': {
            'solo': (
                '<i>Você cai, e a Câmara registra duas versões do ocorrido: você caiu, e você não caiu. Por um tempo, as duas valem. Então o último Braseiro dá o desempate, e só a versão do fogo permanece. O fôlego retorna, as feridas se fecham, e você acorda junto às brasas, de pé.</i>',
                '<i>Você cai, e uma placa afirma que você está perdido, e outra afirma que nunca esteve. A Câmara não decide. Mas o último Braseiro responde com uma terceira coisa, a única que importa: calor. O fogo refaz o seu corpo, e você volta.</i>',
                '<i>Você cai, e duas versões do silêncio se sobrepõem sobre você. Em uma, o escuro vence. Na outra, vence uma brasa distante. O último Braseiro faz valer a segunda. As feridas se fecham, e o fôlego corre de novo.</i>',
            ),
            'group': (
                '<i>O último do grupo cai, e a Câmara registra duas versões do ocorrido: caíram, e não caíram. Por um tempo, as duas valem. Então o último Braseiro dá o desempate, e só a versão do fogo permanece. O fôlego retorna, as feridas se fecham, e todos acordam junto às brasas, de pé.</i>',
                '<i>O último do grupo cai, e uma placa afirma que todos estão perdidos, e outra afirma que nunca estiveram. A Câmara não decide. Mas o último Braseiro responde com uma terceira coisa, a única que importa: calor. O fogo refaz os corpos, e todos voltam.</i>',
                '<i>O grupo cai, e duas versões do silêncio se sobrepõem sobre todos. Em uma, o escuro vence. Na outra, vence uma brasa distante. O último Braseiro faz valer a segunda. As feridas se fecham, e o fôlego corre de novo.</i>',
            ),
        },
        'defeat_final': {
            'solo': '<i>Você cai, e a Câmara guarda as duas versões sem resolver nenhuma. Sem um Braseiro aceso, nenhuma delas manda você de volta. As portas se fecham, e as placas calam. As recompensas provisórias da incursão foram perdidas. O que você viu e aprendeu aqui fica com você.</i>',
            'group': '<i>O último do grupo cai, e a Câmara guarda as duas versões sem resolver nenhuma. Sem um Braseiro aceso, nenhuma delas manda ninguém de volta. As portas se fecham, e as placas calam. As recompensas provisórias da incursão foram perdidas. O que foi visto e aprendido aqui fica com cada um.</i>',
        },
        'expired': {
            'solo': '<i>A Câmara esperou, e as versões se multiplicaram sem você. Numa delas, você passou. Em outra, nunca chegou. A porta se fechou sem decidir qual vale.</i>',
            'group': '<i>A Câmara esperou, e as versões se multiplicaram sem o grupo. Numa delas, o grupo passou. Em outra, nunca chegou. A porta se fechou sem decidir qual vale.</i>',
        },
        'abandon': {
            'solo': '<i>Ainda dá para voltar. Mas a Câmara guarda duas versões de quem sai: a que parte e a que fica. Nenhuma das duas decide por você. Se sair agora, esta incursão se encerra.</i>',
            'group': '<i>Ainda dá para voltar. Mas a Câmara guarda duas versões de quem sai: a que parte e a que fica. Nenhuma das duas decide por você. Se sair agora, a sua incursão se encerra, e a expedição dos demais continua sem você.</i>',
        },
        'completed': {
            'solo': '<i>A Testemunha Impossível se cala. As placas de afirmação ficam em branco, uma depois da outra. Nenhuma versão venceu, mas nenhuma ficou de pé. A Câmara das Contradições guarda apenas o silêncio. Você saiu dela com o que veio buscar.</i>',
            'group': '<i>A Testemunha Impossível se cala. As placas de afirmação ficam em branco, uma depois da outra. Nenhuma versão venceu, mas nenhuma ficou de pé. A Câmara das Contradições guarda apenas o silêncio. O grupo saiu dela com o que veio buscar.</i>',
        },
    },
}

CREATURE_EMOJI = {
    'dungeon.tdo.cripta_ocaso': {
        'Profanador Calcinado': '⛏️',
        'Carniçal de Fuligem': '🦴',
        'Guardião das Lápides': '🪦',
        'Lápide sem Nome': '⚰️',
        'O Sem-Nome': '🕯️',
    },
    'dungeon.tdo.galerias_vigia': {
        'Vigia Rachado': '🗿',
        'Custódio Sem Rosto': '🎭',
        'Vigia Íntegro': '🛡️',
        'Preceptor Rachado': '📜',
        'Condutor de Guarda': '⚙️',
        'Custódio do Primeiro Selo': '🏛️',
        'Fragmento de Guarda do Selo': '🧩',
    },
    'dungeon.vde.fosso_raizes': {
        'Aranha de Cipó': '🕷️',
        'Peregrino Enredado': '🧍',
        'Tecelã do Fosso': '🕸️',
        'Casca Errante': '🪵',
        'Nó Pulsante': '🌀',
        'O Que Pende': '⛓️',
        'Raiz de Sustentação': '🌿',
    },
    'dungeon.vde.santuario_no_antigo': {
        'Vigia Enraizado': '👁️',
        'Casca Errante': '🪵',
        'Custódio Enredado': '🗝️',
        'Prelado Enraizado': '🌳',
        'Raiz de Contenção': '🌿',
        'Guardião do Nó Antigo': '🪢',
        'Selo Radicular': '🌱',
    },
    'dungeon.nareth.galerias_meridiano': {
        'Escaravelho de Canal': '🪲',
        'Errante das Valas': '🚶',
        'Escavador do Eixo': '⚒️',
        'Casco Invertido': '🐚',
        'Baliza de Serviço': '🔦',
        'O Que Retorna': '🔁',
        'Marco de Retorno': '📍',
    },
    'dungeon.nareth.observatorio_afundado': {
        'Vigia do Meridiano': '🗼',
        'Casco Invertido': '🐚',
        'Custódio do Meridiano': '📏',
        'Preceptor do Eixo': '🧭',
        'Baliza de Calibração': '🔆',
        'Guardião da Referência': '⚖️',
        'Eixo de Calibração': '📐',
    },
    'dungeon.varzeas.enfermaria_afundada': {
        'Transfundido': '🩸',
        'Curador Vazio': '🩺',
        'Enxerto de Horto': '🌱',
        'O Persistente': '💉',
    },
    'dungeon.varzeas.cisterna_transferencia': {
        'Vigia Hemaris': '🛡️',
        'Condutor Rubro': '🔴',
        'Executor de Hemaris': '🪓',
        'Coração de Transferência': '⚗️',
    },
    'dungeon.altos.pedreira_contrapeso': {
        'Operário Petrificado': '🪨',
        'Escaravelho de Basalto': '🪲',
        'Prensor Antigo': '🏗️',
        'Trava de Carga': '🔒',
        'Peso sem Fim': '⚓',
    },
    'dungeon.altos.bastilha_profunda': {
        'Vigia de Carga': '📦',
        'Quebra-Cabos': '🐀',
        'Custódio de Ponte': '🌉',
        'Coordenador de Carga': '📋',
        'Guardião do Contrapeso': '⚖️',
        'Ponto de Ancoragem': '🔩',
    },
    'dungeon.confins.arquivo_retorno': {
        'Eco sem Origem': '🔊',
        'Guardião do Retorno': '🚪',
        'O Que Chega Antes': '📖',
    },
    'dungeon.confins.camara_contradicoes': {
        'Vigia Desfasado': '🕰️',
        'Custódio do Nó Central': '🗄️',
        'Preceptor de Contradição': '🔀',
        'Testemunha Impossível': '👤',
        'Placa de Afirmação (A e B)': '🪧',
    },
}
