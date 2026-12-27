# ruff: noqa: E501
"""Narrações de virada de fase dos chefes de Masmorra (textos aprovados pelo Pedro, 2026-12-15).

A chave é o ``trigger_id`` da virada. ``sem_nome.70`` e ``sem_nome.35`` valem para O Sem-Nome,
que vira pela vida e não por gatilho de fase. Cada valor é (solo, grupo), já em HTML itálico.
"""

from __future__ import annotations

PHASE_TEXTS: dict[str, tuple[str, str]] = {
    "galleries.order_of_containment": (
        '<i>A pedra ao redor do selo estala, e os fragmentos de guarda despertam um a um. Sem ninguém chamar, eles se alinham ao Custódio em silêncio, como soldados mortos há séculos.</i>',
        '<i>A pedra ao redor do selo estala, e os fragmentos de guarda despertam um a um. Sem ninguém chamar, eles se alinham ao Custódio em silêncio, como soldados mortos há séculos.</i>',
    ),
    "galleries.last_order": (
        '<i>Os fragmentos tombam, e a ordem recusa o descanso deles. Levantam-se, quebrados e obedientes, e o Custódio cumpre a Última Ordem contra você.</i>',
        '<i>Os fragmentos tombam, e a ordem recusa o descanso deles. Levantam-se, quebrados e obedientes, e o Custódio cumpre a Última Ordem contra o grupo.</i>',
    ),
    "sem_nome.70": (
        '<i>A cinza se ergue das lápides e escolhe um rosto. Não é o seu, mas ele encara você como quem espera ser reconhecido, e o ar pesa de nomes esquecidos.</i>',
        '<i>A cinza se ergue das lápides e escolhe um rosto. Não é o de ninguém do grupo, mas ele os encara como quem espera ser reconhecido, e o ar pesa de nomes esquecidos.</i>',
    ),
    "sem_nome.35": (
        '<i>O rosto se apaga, e do que sobra nada pede nem acusa. Ninguém restou para lembrá-lo, e ele avança assim mesmo, mais vazio e mais perigoso.</i>',
        '<i>O rosto se apaga, e do que sobra nada pede nem acusa. Ninguém restou para lembrá-lo, e ele avança assim mesmo sobre o grupo, mais vazio e mais perigoso.</i>',
    ),
    "fosso.phase.ii": (
        '<i>As cordas de raiz se retesam sobre o vão. Algo lá embaixo puxa, e a passarela sob você começa a cantar, como um fio prestes a arrebentar.</i>',
        '<i>As cordas de raiz se retesam sobre o vão. Algo lá embaixo puxa, e a passarela sob o grupo começa a cantar, como um fio prestes a arrebentar.</i>',
    ),
    "fosso.phase.iii": (
        '<i>As cordas cedem uma a uma, e nada mais sustenta nada. Ele despenca sobre você com todo o peso do que se soltou, e o vão inteiro ruge.</i>',
        '<i>As cordas cedem uma a uma, e nada mais sustenta nada. Ele despenca sobre o grupo com todo o peso do que se soltou, e o vão inteiro ruge.</i>',
    ),
    "sanctuary.phase.ii": (
        '<i>O Nó se fecha ao redor dele, e os selos de raiz se acendem. O Guardião deixa de proteger o caminho e passa a proteger o próprio fecho, com todo o furor.</i>',
        '<i>O Nó se fecha ao redor dele, e os selos de raiz se acendem. O Guardião deixa de proteger o caminho e passa a proteger o próprio fecho, com todo o furor.</i>',
    ),
    "sanctuary.phase.iii": (
        '<i>Os selos quebrados se fecham de novo, e raiz e pedra viram um corpo só. O Guardião fica mais antigo que o Nó que prendia, e muito mais faminto.</i>',
        '<i>Os selos quebrados se fecham de novo, e raiz e pedra viram um corpo só. O Guardião fica mais antigo que o Nó que prendia, e muito mais faminto.</i>',
    ),
    "nareth.galleries.same_trajectory": (
        '<i>O trajeto recomeça. Você já passou por aqui, e ele passa de novo pelo mesmo ponto, como se o seu golpe nunca tivesse acontecido.</i>',
        '<i>O trajeto recomeça. O grupo já passou por aqui, e ele passa de novo pelo mesmo ponto, como se o golpe nunca tivesse acontecido.</i>',
    ),
    "nareth.galleries.trajectory_closes": (
        '<i>O trajeto se fecha em círculo. Não há mais ida, só retorno, e a cada passo ele volta ao lugar onde você está, mais perto do que antes.</i>',
        '<i>O trajeto se fecha em círculo. Não há mais ida, só retorno, e a cada passo ele volta ao lugar onde o grupo está, mais perto do que antes.</i>',
    ),
    "nareth.observatory.correct_the_world": (
        '<i>Os eixos de calibração giram e travam com um estalo. O Guardião confere a medida, e você está fora dela: tudo o que erra precisa ser corrigido.</i>',
        '<i>Os eixos de calibração giram e travam com um estalo. O Guardião confere a medida, e o grupo está fora dela: tudo o que erra precisa ser corrigido.</i>',
    ),
    "nareth.observatory.absolute_reference": (
        '<i>Os eixos se calam de uma vez. Resta só a Referência Absoluta, e tudo que não a iguala passa a ser um erro a apagar, sem pressa e sem piedade.</i>',
        '<i>Os eixos se calam de uma vez. Resta só a Referência Absoluta, e tudo que não a iguala passa a ser um erro a apagar, sem pressa e sem piedade.</i>',
    ),
    "varzeas.infirmary.persistence": (
        '<i>Ele não cai quando devia. A ferida que você abriu se fecha sozinha, e o corpo lembra de levantar, mais teimoso do que a morte.</i>',
        '<i>Ele não cai quando devia. As feridas que o grupo abriu se fecham sozinhas, e o corpo lembra de levantar, mais teimoso do que a morte.</i>',
    ),
    "varzeas.infirmary.no_discharge": (
        '<i>Ninguém lhe deu alta, e ele não a pediu. Sem Alta, ele segue, e o que lhe cabe tratar agora é você, leito por leito, sem anestesia.</i>',
        '<i>Ninguém lhe deu alta, e ele não a pediu. Sem Alta, ele segue, e o que lhe cabe tratar agora é o grupo, leito por leito, sem anestesia.</i>',
    ),
    "varzeas.cistern.increasing_pressure": (
        '<i>O Coração acelera, e o que corria por ele muda de rumo. Tudo o que era seu passa a alimentá-lo, quente e depressa, a cada batida.</i>',
        '<i>O Coração acelera, e o que corria por ele muda de rumo. Tudo o que era do grupo passa a alimentá-lo, quente e depressa, a cada batida.</i>',
    ),
    "varzeas.cistern.final_transfer": (
        '<i>A última transferência começa. Nada mais volta ao lugar de onde saiu, e o Coração bate como quem já decidiu o que fica e o que vai.</i>',
        '<i>A última transferência começa. Nada mais volta ao lugar de onde saiu, e o Coração bate como quem já decidiu o que fica e o que vai.</i>',
    ),
    "altos.pedreira.phase.ii": (
        '<i>A carga muda de lado. O Peso se reorganiza sobre si mesmo, e o chão sob você aprende o novo equilíbrio antes de você aprender.</i>',
        '<i>A carga muda de lado. O Peso se reorganiza sobre si mesmo, e o chão sob o grupo aprende o novo equilíbrio antes dele.</i>',
    ),
    "altos.pedreira.phase.iii": (
        '<i>Não há mais onde apoiar. O Peso desce sem fim, e tudo o que o sustentava cede à mesma queda, num gemido de pedra que não acaba.</i>',
        '<i>Não há mais onde apoiar. O Peso desce sem fim, e tudo o que o sustentava cede à mesma queda, num gemido de pedra que não acaba.</i>',
    ),
    "altos.bastilha.phase.ii": (
        '<i>Os pontos de ancoragem se acendem. O Guardião prende o próprio peso ao vão, e agora cada golpe seu encontra algo que não cede.</i>',
        '<i>Os pontos de ancoragem se acendem. O Guardião prende o próprio peso ao vão, e agora cada golpe do grupo encontra algo que não cede.</i>',
    ),
    "altos.bastilha.phase.iii": (
        '<i>A Ancoragem Ativa leva a ponte inteira consigo. Se ele cair, cai tudo o que ele equilibra, e ele sabe disso melhor do que você.</i>',
        '<i>A Ancoragem Ativa leva a ponte inteira consigo. Se ele cair, cai tudo o que ele equilibra, e ele sabe disso melhor do que o grupo.</i>',
    ),
    "confins.contradicoes.phase.ii": (
        '<i>Duas afirmações se contradizem na sala, e a Testemunha confirma as duas. Você já não sabe qual delas viu, e ela assente para ambas.</i>',
        '<i>Duas afirmações se contradizem na sala, e a Testemunha confirma as duas. O grupo já não sabe qual delas viu, e ela assente para ambas.</i>',
    ),
    "confins.contradicoes.phase.iii": (
        '<i>Ela testemunha o que ainda não aconteceu e o que nunca vai acontecer. Em breve você não saberá qual lembrança é sua, nem se ainda tem alguma.</i>',
        '<i>Ela testemunha o que ainda não aconteceu e o que nunca vai acontecer. Em breve o grupo não saberá qual lembrança é sua, nem se ainda tem alguma.</i>',
    ),
    "confins.arquivo.phase.ii": (
        '<i>Ele chega antes do seu golpe e antes do seu passo. Quando você olha, ele já está onde você ia estar, esperando, sem pressa nenhuma.</i>',
        '<i>Ele chega antes do golpe e antes do passo. Quando o grupo olha, ele já está onde ia estar, esperando, sem pressa nenhuma.</i>',
    ),
    "confins.arquivo.phase.iii": (
        '<i>O Retorno vem sem Ida. Ele não se aproxima: aparece, e o que ainda não aconteceu a você já aconteceu a ele, que já conhece o resultado.</i>',
        '<i>O Retorno vem sem Ida. Ele não se aproxima: aparece, e o que ainda não aconteceu ao grupo já aconteceu a ele, que já conhece o resultado.</i>',
    ),
    "matriarca.lair.ii": (
        '<i>A Matriarca recua até as folhas e crava as raízes na pedra. O zumbido sobe de tom. Pelas paredes, três raízes grossas incham de seiva e começam a levar força para ela.</i>',
        '<i>A Matriarca recua até as folhas e crava as raízes na pedra. O zumbido sobe de tom. Pelas paredes, três raízes grossas incham de seiva e começam a levar força para ela.</i>',
    ),
    "nareth.arconte.phase.ii": (
        '<i>O Arconte crava a régua entre duas lajes e não a puxa de volta. Três pilares de chapas sobem do piso ao redor dele. O da Carga pesa o braço, o da Guarda engrossa o manto, o do Ritmo marca um compasso que ele passa a seguir.</i>',
        '<i>O Arconte crava a régua entre duas lajes e não a puxa de volta. Três pilares de chapas sobem do piso ao redor dele. O da Carga pesa o braço, o da Guarda engrossa o manto, o do Ritmo marca um compasso que ele passa a seguir.</i>',
    ),
    "varzeas.matriz.lair.ii": (
        "<i>As membranas incham até ranger. A Matriz puxa dos tanques para fechar os próprios rasgos, e a pressão que sobra corre por todos os canos ao mesmo tempo. Agora ela se cura e sobrecarrega.</i>",
        "<i>As membranas incham até ranger. A Matriz puxa dos tanques para fechar os próprios rasgos, e a pressão que sobra corre por todos os canos ao mesmo tempo. Agora ela se cura e sobrecarrega.</i>",
    ),
    "altos.colosso.lair.ii": (
        '<i>O joelho do Colosso bate no chão, e três escoras de ferro sobem do piso até as costas dele. Enquanto estiverem de pé, ele sente menos cada golpe, mas dá para derrubá-las. Com um braço livre, ele começa a varrer o chão.</i>',
        '<i>O joelho do Colosso bate no chão, e três escoras de ferro sobem do piso até as costas dele. Enquanto estiverem de pé, ele sente menos cada golpe, mas dá para derrubá-las. Com um braço livre, ele começa a varrer o chão.</i>',
    ),
    "confins.regent.lair.ii": (
        '<i>Duas Âncoras de Registro sobem do piso, uma de cada lado do Regente, cobertas de folhas escritas. Enquanto estiverem de pé, ele sente menos cada golpe, mas dá para derrubá-las. Ele passa a dar duas ordens ao mesmo tempo e começa a preparar a última.</i>',
        '<i>Duas Âncoras de Registro sobem do piso, uma de cada lado do Regente, cobertas de folhas escritas. Enquanto estiverem de pé, ele sente menos cada golpe, mas dá para derrubá-las. Ele passa a dar duas ordens ao mesmo tempo e começa a preparar a última.</i>',
    ),
}

# Linha curta do Histórico (a descrição longa fica só na narração do topo). Vale para solo e grupo.
SHORT_LOG_TEXTS: dict[str, str] = {
    "galleries.order_of_containment": "Os fragmentos de guarda despertam.",
    "galleries.last_order": "Os fragmentos se erguem e o Custódio cumpre a Última Ordem.",
    "sem_nome.70": "A cinza escolhe um rosto.",
    "sem_nome.35": "O rosto se apaga.",
    "fosso.phase.ii": "As cordas de raiz se retesam.",
    "fosso.phase.iii": "As cordas cedem e tudo despenca.",
    "sanctuary.phase.ii": "O Nó se fecha ao redor do Guardião.",
    "sanctuary.phase.iii": "Raiz e pedra viram um só corpo.",
    "nareth.galleries.same_trajectory": "O trajeto recomeça.",
    "nareth.galleries.trajectory_closes": "O trajeto se fecha em círculo.",
    "nareth.observatory.correct_the_world": "Os eixos travam: tudo o que erra será corrigido.",
    "nareth.observatory.absolute_reference": "Resta só a Referência Absoluta.",
    "varzeas.infirmary.persistence": "Ele se recusa a cair.",
    "varzeas.infirmary.no_discharge": "Sem Alta, ele segue.",
    "varzeas.cistern.increasing_pressure": "O Coração acelera.",
    "varzeas.cistern.final_transfer": "A última transferência começa.",
    "altos.pedreira.phase.ii": "A carga muda de lado.",
    "altos.pedreira.phase.iii": "O Peso desce sem fim.",
    "altos.bastilha.phase.ii": "Os pontos de ancoragem se acendem.",
    "altos.bastilha.phase.iii": "A Ancoragem Ativa prende a ponte inteira.",
    "confins.contradicoes.phase.ii": "A Testemunha confirma as duas versões.",
    "confins.contradicoes.phase.iii": "Ela testemunha o que nunca vai acontecer.",
    "confins.arquivo.phase.ii": "Ele chega antes do golpe.",
    "confins.arquivo.phase.iii": "O Retorno vem sem Ida.",
    "matriarca.lair.ii": "Três raízes passam a alimentar a Matriarca.",
    "nareth.arconte.phase.ii": "Carga, Guarda e Ritmo se erguem em volta do Arconte.",
    "varzeas.matriz.lair.ii": "A Matriz passa a se curar e a sobrecarregar os canos.",
    "altos.colosso.lair.ii": "Três Escoras de Sustentação sobem e protegem o Colosso.",
    "confins.regent.lair.ii": "Duas Âncoras de Registro sobem e protegem o Regente.",
}
