# ruff: noqa: E501
"""Narrações de virada de fase dos chefes de Masmorra (textos aprovados pelo Pedro, 2026-12-15).

A chave é o ``trigger_id`` da virada. ``sem_nome.70`` e ``sem_nome.35`` valem para O Sem-Nome,
que vira pela vida e não por gatilho de fase. Cada valor é (solo, grupo), já em HTML itálico.
"""

from __future__ import annotations

PHASE_TEXTS: dict[str, tuple[str, str]] = {
    "galleries.order_of_containment": (
        '<i>Algo se solta da pedra ao redor do selo. Os fragmentos de guarda acordam, um a um, e se alinham ao Custódio sem que ninguém os chame.</i>',
        '<i>Algo se solta da pedra ao redor do selo. Os fragmentos de guarda acordam, um a um, e se alinham ao Custódio sem que ninguém os chame.</i>',
    ),
    "galleries.last_order": (
        '<i>Os fragmentos caem, e a ordem não os deixa ficar no chão. Voltam de pé, inteiros o bastante, e o Custódio cumpre a Última Ordem contra você.</i>',
        '<i>Os fragmentos caem, e a ordem não os deixa ficar no chão. Voltam de pé, inteiros o bastante, e o Custódio cumpre a Última Ordem contra o grupo.</i>',
    ),
    "sem_nome.70": (
        '<i>A cinza se ergue das lápides e escolhe um rosto. Não é o seu, mas ele o olha como se esperasse que você o reconhecesse.</i>',
        '<i>A cinza se ergue das lápides e escolhe um rosto. Não é o de ninguém do grupo, mas ele os olha como se esperasse ser reconhecido.</i>',
    ),
    "sem_nome.35": (
        '<i>O rosto se apaga. Do que sobra, nada pede nem acusa. Ninguém restou para ser lembrado, e ele avança assim mesmo.</i>',
        '<i>O rosto se apaga. Do que sobra, nada pede nem acusa. Ninguém restou para ser lembrado, e ele avança assim mesmo sobre o grupo.</i>',
    ),
    "fosso.phase.ii": (
        '<i>As cordas de raiz ficam tensas sobre o vão. Algo lá embaixo puxa, e a passarela sob você passa a cantar.</i>',
        '<i>As cordas de raiz ficam tensas sobre o vão. Algo lá embaixo puxa, e a passarela sob o grupo passa a cantar.</i>',
    ),
    "fosso.phase.iii": (
        '<i>As cordas cedem uma a uma. Nada sustenta mais nada, e ele pende sobre você com todo o peso do que se soltou.</i>',
        '<i>As cordas cedem uma a uma. Nada sustenta mais nada, e ele pende sobre o grupo com todo o peso do que se soltou.</i>',
    ),
    "sanctuary.phase.ii": (
        '<i>O Nó se fecha ao redor dele. Os selos de raiz acendem, e o Guardião deixa de guardar o caminho para guardar o próprio fecho.</i>',
        '<i>O Nó se fecha ao redor dele. Os selos de raiz acendem, e o Guardião deixa de guardar o caminho para guardar o próprio fecho.</i>',
    ),
    "sanctuary.phase.iii": (
        '<i>Os selos quebrados voltam a se fechar. Raiz e pedra viram uma coisa só, e o Guardião fica mais antigo do que o Nó que prendia.</i>',
        '<i>Os selos quebrados voltam a se fechar. Raiz e pedra viram uma coisa só, e o Guardião fica mais antigo do que o Nó que prendia.</i>',
    ),
    "nareth.galleries.same_trajectory": (
        '<i>O trajeto recomeça. Você já passou por aqui, e ele passa de novo pelo mesmo ponto, como se o seu golpe ainda não tivesse acontecido.</i>',
        '<i>O trajeto recomeça. O grupo já passou por aqui, e ele passa de novo pelo mesmo ponto, como se o golpe ainda não tivesse acontecido.</i>',
    ),
    "nareth.galleries.trajectory_closes": (
        '<i>O trajeto fecha em círculo. Já não há ida, só o retorno, e ele volta a cada passo para o lugar onde você está.</i>',
        '<i>O trajeto fecha em círculo. Já não há ida, só o retorno, e ele volta a cada passo para o lugar onde o grupo está.</i>',
    ),
    "nareth.observatory.correct_the_world": (
        '<i>Os eixos de calibração giram e travam. O Guardião confere a medida e encontra você fora dela.</i>',
        '<i>Os eixos de calibração giram e travam. O Guardião confere a medida e encontra o grupo fora dela.</i>',
    ),
    "nareth.observatory.absolute_reference": (
        '<i>Os eixos se calam. Resta só a Referência Absoluta, e tudo que não a iguala passa a ser erro a apagar.</i>',
        '<i>Os eixos se calam. Resta só a Referência Absoluta, e tudo que não a iguala passa a ser erro a apagar.</i>',
    ),
    "varzeas.infirmary.persistence": (
        '<i>Ele não cai quando devia. A ferida que você abriu se fecha por conta própria, e o corpo se lembra de levantar.</i>',
        '<i>Ele não cai quando devia. As feridas que o grupo abriu se fecham por conta própria, e o corpo se lembra de levantar.</i>',
    ),
    "varzeas.infirmary.no_discharge": (
        '<i>Ninguém lhe deu alta, e ele não a pediu. Sem Alta, ele continua, e o que é seu para tratar passa a ser você.</i>',
        '<i>Ninguém lhe deu alta, e ele não a pediu. Sem Alta, ele continua, e o que é seu para tratar passa a ser o grupo.</i>',
    ),
    "varzeas.cistern.increasing_pressure": (
        '<i>O Coração acelera, e o que corria por ele muda de rumo. O que era seu passa a alimentá-lo.</i>',
        '<i>O Coração acelera, e o que corria por ele muda de rumo. O que era do grupo passa a alimentá-lo.</i>',
    ),
    "varzeas.cistern.final_transfer": (
        '<i>A última transferência começa. Nada mais volta para onde saiu, e o Coração bate como quem já decidiu o que fica.</i>',
        '<i>A última transferência começa. Nada mais volta para onde saiu, e o Coração bate como quem já decidiu o que fica.</i>',
    ),
    "altos.pedreira.phase.ii": (
        '<i>A carga muda de lado. O Peso se reorganiza sobre si mesmo, e o chão sob você aprende o novo equilíbrio antes de você.</i>',
        '<i>A carga muda de lado. O Peso se reorganiza sobre si mesmo, e o chão sob o grupo aprende o novo equilíbrio antes dele.</i>',
    ),
    "altos.pedreira.phase.iii": (
        '<i>Não há mais onde apoiar. O Peso desce sem fim, e tudo que o sustentava cede à mesma queda.</i>',
        '<i>Não há mais onde apoiar. O Peso desce sem fim, e tudo que o sustentava cede à mesma queda.</i>',
    ),
    "altos.bastilha.phase.ii": (
        '<i>Os pontos de ancoragem se acendem. O Guardião prende o próprio peso ao vão, e agora cada golpe seu encontra algo que não cede.</i>',
        '<i>Os pontos de ancoragem se acendem. O Guardião prende o próprio peso ao vão, e agora cada golpe do grupo encontra algo que não cede.</i>',
    ),
    "altos.bastilha.phase.iii": (
        '<i>A Ancoragem Ativa leva a ponte inteira consigo. Se ele cair, cai o que ele equilibra, e ele sabe disso melhor do que você.</i>',
        '<i>A Ancoragem Ativa leva a ponte inteira consigo. Se ele cair, cai o que ele equilibra, e ele sabe disso melhor do que o grupo.</i>',
    ),
    "confins.contradicoes.phase.ii": (
        '<i>Duas afirmações se contradizem na sala, e a Testemunha confirma as duas. Você já não sabe qual delas viu.</i>',
        '<i>Duas afirmações se contradizem na sala, e a Testemunha confirma as duas. O grupo já não sabe qual delas viu.</i>',
    ),
    "confins.contradicoes.phase.iii": (
        '<i>Ela testemunha o que ainda não aconteceu e o que não vai acontecer. Em breve você não saberá qual lembrança é sua.</i>',
        '<i>Ela testemunha o que ainda não aconteceu e o que não vai acontecer. Em breve o grupo não saberá qual lembrança é sua.</i>',
    ),
    "confins.arquivo.phase.ii": (
        '<i>Ele chega antes do seu golpe e antes do seu passo. Quando você olha, ele já está onde você ia estar.</i>',
        '<i>Ele chega antes do golpe e antes do passo. Quando o grupo olha, ele já está onde ia estar.</i>',
    ),
    "confins.arquivo.phase.iii": (
        '<i>O Retorno vem sem Ida. Ele não se aproxima: aparece, e o que ainda não aconteceu a você já aconteceu a ele.</i>',
        '<i>O Retorno vem sem Ida. Ele não se aproxima: aparece, e o que ainda não aconteceu ao grupo já aconteceu a ele.</i>',
    ),
}
