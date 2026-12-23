"""Lojas da Guilda e da Arena (carteira e extrato) e nome curto nos equipamentos já gravados.

Decisão do autor (2026-12-23): os itens que os jogadores já têm também mudam para o nome novo.
Só o nome muda; atributos, raridade, dono e aprimoramento ficam como estão. Um item antigo
sem ``template_id`` é reconhecido pelo nome e pela posição e ganha o ``template_id``.
"""

from __future__ import annotations

import sqlalchemy as sa

from alembic import op

revision: str = "20261223_0082"
down_revision: str | None = "20261221_0081"
branch_labels = None
depends_on = None

# (template_id, posição, nome antigo, nome novo), congelado na data desta migration.
NAMES = (
    ("equipment.tdo.weapon.espada", "Principal", "Espada da Fuligem", "Espada do Ocaso"),
    (
        "equipment.tdo.weapon.espada_de_guerra",
        "2H",
        "Espada de Guerra do Último Caminho",
        "Montante do Ocaso",
    ),
    ("equipment.tdo.weapon.adaga", "Principal", "Adaga da Cinza", "Adaga do Ocaso"),
    ("equipment.tdo.weapon.adaga_de_arremesso", "Principal", "Adaga do Peregrino", "Faca do Ocaso"),
    ("equipment.tdo.weapon.chakram", "Principal", "Chakram do Poente", "Chakram do Ocaso"),
    ("equipment.tdo.weapon.lamina_dupla", "2H", "Lâmina Dupla das Cinzas", "Lâmina do Ocaso"),
    ("equipment.tdo.weapon.maca", "Principal", "Martelo do Posto", "Martelo do Ocaso"),
    (
        "equipment.tdo.weapon.martelo_de_guerra",
        "2H",
        "Martelo de Guerra do Carvão",
        "Marreta do Ocaso",
    ),
    ("equipment.tdo.weapon.machado", "Principal", "Machado do Caminhante", "Machado do Ocaso"),
    (
        "equipment.tdo.weapon.machado_de_guerra",
        "2H",
        "Machado de Guerra da Estrada Morta",
        "Bardiche do Ocaso",
    ),
    ("equipment.tdo.weapon.lanca", "Principal", "Lança do Marco Enegrecido", "Lança do Ocaso"),
    ("equipment.tdo.weapon.alabarda", "2H", "Alabarda do Último Posto", "Alabarda do Ocaso"),
    ("equipment.tdo.weapon.azagaia", "Principal", "Azagaia do Caminho", "Azagaia do Ocaso"),
    ("equipment.tdo.weapon.arco", "2H", "Arco das Cinzas", "Arco do Ocaso"),
    ("equipment.tdo.weapon.besta_de_mao", "Principal", "Besta de Mão do Vigia", "Besta do Ocaso"),
    (
        "equipment.tdo.weapon.besta_pesada",
        "2H",
        "Besta Pesada do Caminho Velado",
        "Balestra do Ocaso",
    ),
    ("equipment.tdo.weapon.cetro", "Principal", "Cetro do Poente", "Cetro do Ocaso"),
    ("equipment.tdo.weapon.orbe", "Principal", "Orbe da Cinza Verde", "Orbe do Ocaso"),
    ("equipment.tdo.weapon.cajado", "2H", "Cajado do Bosque Carbonizado", "Cajado do Ocaso"),
    ("equipment.tdo.weapon.escudo", "Secundária", "Escudo do Último Posto", "Escudo do Ocaso"),
    ("equipment.vde.weapon.espada", "Principal", "Espada dos Laços", "Espada do Vale"),
    (
        "equipment.vde.weapon.espada_de_guerra",
        "2H",
        "Espada de Guerra do Nó Antigo",
        "Montante do Vale",
    ),
    ("equipment.vde.weapon.adaga", "Principal", "Adaga Enredada", "Adaga do Vale"),
    (
        "equipment.vde.weapon.adaga_de_arremesso",
        "Principal",
        "Adaga do Galho Suspenso",
        "Faca do Vale",
    ),
    ("equipment.vde.weapon.chakram", "Principal", "Chakram das Raízes", "Chakram do Vale"),
    ("equipment.vde.weapon.lamina_dupla", "2H", "Lâmina Dupla do Nó", "Lâmina do Vale"),
    ("equipment.vde.weapon.maca", "Principal", "Martelo da Turfa", "Martelo do Vale"),
    (
        "equipment.vde.weapon.martelo_de_guerra",
        "2H",
        "Martelo de Guerra das Forcas",
        "Marreta do Vale",
    ),
    ("equipment.vde.weapon.machado", "Principal", "Machado do Vale", "Machado do Vale"),
    (
        "equipment.vde.weapon.machado_de_guerra",
        "2H",
        "Machado de Guerra das Raízes",
        "Bardiche do Vale",
    ),
    ("equipment.vde.weapon.lanca", "Principal", "Lança dos Galhos Suspensos", "Lança do Vale"),
    ("equipment.vde.weapon.alabarda", "2H", "Alabarda dos Enforcados", "Alabarda do Vale"),
    ("equipment.vde.weapon.azagaia", "Principal", "Azagaia Enredada", "Azagaia do Vale"),
    ("equipment.vde.weapon.arco", "2H", "Arco das Copas", "Arco do Vale"),
    (
        "equipment.vde.weapon.besta_de_mao",
        "Principal",
        "Besta de Mão do Caçador Enredado",
        "Besta do Vale",
    ),
    ("equipment.vde.weapon.besta_pesada", "2H", "Besta Pesada dos Laços", "Balestra do Vale"),
    ("equipment.vde.weapon.cetro", "Principal", "Cetro do Nó Velado", "Cetro do Vale"),
    ("equipment.vde.weapon.orbe", "Principal", "Orbe da Turfa Profunda", "Orbe do Vale"),
    ("equipment.vde.weapon.cajado", "2H", "Cajado das Raízes Suspensas", "Cajado do Vale"),
    ("equipment.vde.weapon.escudo", "Secundária", "Escudo do Berço Enredado", "Escudo do Vale"),
    ("equipment.nareth.weapon.espada", "Principal", "Espada do Meridiano", "Espada de Nareth"),
    (
        "equipment.nareth.weapon.espada_de_guerra",
        "2H",
        "Espada de Guerra do Horizonte",
        "Montante de Nareth",
    ),
    ("equipment.nareth.weapon.adaga", "Principal", "Adaga de Marco", "Adaga de Nareth"),
    (
        "equipment.nareth.weapon.adaga_de_arremesso",
        "Principal",
        "Adaga da Referência",
        "Faca de Nareth",
    ),
    ("equipment.nareth.weapon.chakram", "Principal", "Chakram do Meridiano", "Chakram de Nareth"),
    ("equipment.nareth.weapon.lamina_dupla", "2H", "Lâmina Dupla do Horizonte", "Lâmina de Nareth"),
    ("equipment.nareth.weapon.maca", "Principal", "Martelo da Câmara", "Martelo de Nareth"),
    (
        "equipment.nareth.weapon.martelo_de_guerra",
        "2H",
        "Martelo de Guerra do Marco",
        "Marreta de Nareth",
    ),
    ("equipment.nareth.weapon.machado", "Principal", "Machado do Horizonte", "Machado de Nareth"),
    (
        "equipment.nareth.weapon.machado_de_guerra",
        "2H",
        "Machado de Guerra da Linha",
        "Bardiche de Nareth",
    ),
    ("equipment.nareth.weapon.lanca", "Principal", "Lança do Meridiano", "Lança de Nareth"),
    (
        "equipment.nareth.weapon.alabarda",
        "2H",
        "Alabarda da Câmara Invertida",
        "Alabarda de Nareth",
    ),
    ("equipment.nareth.weapon.azagaia", "Principal", "Azagaia do Marco", "Azagaia de Nareth"),
    ("equipment.nareth.weapon.arco", "2H", "Arco do Horizonte", "Arco de Nareth"),
    (
        "equipment.nareth.weapon.besta_de_mao",
        "Principal",
        "Besta de Mão do Observador",
        "Besta de Nareth",
    ),
    (
        "equipment.nareth.weapon.besta_pesada",
        "2H",
        "Besta Pesada do Horizonte",
        "Balestra de Nareth",
    ),
    ("equipment.nareth.weapon.cetro", "Principal", "Cetro da Referência", "Cetro de Nareth"),
    ("equipment.nareth.weapon.orbe", "Principal", "Orbe do Meridiano", "Orbe de Nareth"),
    ("equipment.nareth.weapon.cajado", "2H", "Cajado da Linha Distante", "Cajado de Nareth"),
    (
        "equipment.nareth.weapon.escudo",
        "Secundária",
        "Escudo do Marco Invertido",
        "Escudo de Nareth",
    ),
    ("equipment.varzeas.weapon.espada", "Principal", "Espada da Salmoura", "Espada das Várzeas"),
    (
        "equipment.varzeas.weapon.espada_de_guerra",
        "2H",
        "Espada de Guerra do Dique",
        "Montante das Várzeas",
    ),
    ("equipment.varzeas.weapon.adaga", "Principal", "Adaga Ferruginosa", "Adaga das Várzeas"),
    (
        "equipment.varzeas.weapon.adaga_de_arremesso",
        "Principal",
        "Adaga do Porto",
        "Faca das Várzeas",
    ),
    (
        "equipment.varzeas.weapon.chakram",
        "Principal",
        "Chakram das Válvulas",
        "Chakram das Várzeas",
    ),
    (
        "equipment.varzeas.weapon.lamina_dupla",
        "2H",
        "Lâmina Dupla da Transferência",
        "Lâmina das Várzeas",
    ),
    ("equipment.varzeas.weapon.maca", "Principal", "Martelo do Dique", "Martelo das Várzeas"),
    (
        "equipment.varzeas.weapon.martelo_de_guerra",
        "2H",
        "Martelo de Guerra das Válvulas",
        "Marreta das Várzeas",
    ),
    ("equipment.varzeas.weapon.machado", "Principal", "Machado da Ferrugem", "Machado das Várzeas"),
    (
        "equipment.varzeas.weapon.machado_de_guerra",
        "2H",
        "Machado de Guerra da Salmoura",
        "Bardiche das Várzeas",
    ),
    ("equipment.varzeas.weapon.lanca", "Principal", "Lança do Porto", "Lança das Várzeas"),
    ("equipment.varzeas.weapon.alabarda", "2H", "Alabarda das Válvulas", "Alabarda das Várzeas"),
    ("equipment.varzeas.weapon.azagaia", "Principal", "Azagaia da Várzea", "Azagaia das Várzeas"),
    ("equipment.varzeas.weapon.arco", "2H", "Arco da Salmoura", "Arco das Várzeas"),
    (
        "equipment.varzeas.weapon.besta_de_mao",
        "Principal",
        "Besta de Mão do Porto",
        "Besta das Várzeas",
    ),
    (
        "equipment.varzeas.weapon.besta_pesada",
        "2H",
        "Besta Pesada de Transferência",
        "Balestra das Várzeas",
    ),
    ("equipment.varzeas.weapon.cetro", "Principal", "Cetro das Válvulas", "Cetro das Várzeas"),
    ("equipment.varzeas.weapon.orbe", "Principal", "Orbe da Restituição", "Orbe das Várzeas"),
    ("equipment.varzeas.weapon.cajado", "2H", "Cajado da Várzea", "Cajado das Várzeas"),
    ("equipment.varzeas.weapon.escudo", "Secundária", "Escudo do Dique", "Escudo das Várzeas"),
    ("equipment.altos.weapon.espada", "Principal", "Espada do Contrapeso", "Espada dos Altos"),
    (
        "equipment.altos.weapon.espada_de_guerra",
        "2H",
        "Espada de Guerra da Pedreira",
        "Montante dos Altos",
    ),
    ("equipment.altos.weapon.adaga", "Principal", "Adaga da Escora", "Adaga dos Altos"),
    (
        "equipment.altos.weapon.adaga_de_arremesso",
        "Principal",
        "Adaga do Contraforte",
        "Faca dos Altos",
    ),
    ("equipment.altos.weapon.chakram", "Principal", "Chakram da Pedreira", "Chakram dos Altos"),
    ("equipment.altos.weapon.lamina_dupla", "2H", "Lâmina Dupla do Contrapeso", "Lâmina dos Altos"),
    ("equipment.altos.weapon.maca", "Principal", "Martelo do Contrapeso", "Martelo dos Altos"),
    (
        "equipment.altos.weapon.martelo_de_guerra",
        "2H",
        "Martelo de Guerra da Pedreira",
        "Marreta dos Altos",
    ),
    ("equipment.altos.weapon.machado", "Principal", "Machado de Escora", "Machado dos Altos"),
    (
        "equipment.altos.weapon.machado_de_guerra",
        "2H",
        "Machado de Guerra do Contraforte",
        "Bardiche dos Altos",
    ),
    ("equipment.altos.weapon.lanca", "Principal", "Lança da Pedreira", "Lança dos Altos"),
    ("equipment.altos.weapon.alabarda", "2H", "Alabarda dos Altos", "Alabarda dos Altos"),
    ("equipment.altos.weapon.azagaia", "Principal", "Azagaia do Contrapeso", "Azagaia dos Altos"),
    ("equipment.altos.weapon.arco", "2H", "Arco da Pedreira", "Arco dos Altos"),
    (
        "equipment.altos.weapon.besta_de_mao",
        "Principal",
        "Besta de Mão da Escora",
        "Besta dos Altos",
    ),
    ("equipment.altos.weapon.besta_pesada", "2H", "Besta Pesada da Pedreira", "Balestra dos Altos"),
    ("equipment.altos.weapon.cetro", "Principal", "Cetro do Contraforte", "Cetro dos Altos"),
    ("equipment.altos.weapon.orbe", "Principal", "Orbe dos Altos Cinéreos", "Orbe dos Altos"),
    ("equipment.altos.weapon.cajado", "2H", "Cajado da Pedreira", "Cajado dos Altos"),
    ("equipment.altos.weapon.escudo", "Secundária", "Escudo do Contraforte", "Escudo dos Altos"),
    ("equipment.confins.weapon.espada", "Principal", "Espada da Baliza", "Espada dos Confins"),
    (
        "equipment.confins.weapon.espada_de_guerra",
        "2H",
        "Espada de Guerra do Último Protocolo",
        "Montante dos Confins",
    ),
    ("equipment.confins.weapon.adaga", "Principal", "Adaga da Marcha", "Adaga dos Confins"),
    (
        "equipment.confins.weapon.adaga_de_arremesso",
        "Principal",
        "Adaga das Duas Versões",
        "Faca dos Confins",
    ),
    ("equipment.confins.weapon.chakram", "Principal", "Chakram do Véu", "Chakram dos Confins"),
    (
        "equipment.confins.weapon.lamina_dupla",
        "2H",
        "Lâmina Dupla da Travessia",
        "Lâmina dos Confins",
    ),
    (
        "equipment.confins.weapon.maca",
        "Principal",
        "Martelo do Último Protocolo",
        "Martelo dos Confins",
    ),
    (
        "equipment.confins.weapon.martelo_de_guerra",
        "2H",
        "Martelo de Guerra da Baliza",
        "Marreta dos Confins",
    ),
    ("equipment.confins.weapon.machado", "Principal", "Machado da Marcha", "Machado dos Confins"),
    (
        "equipment.confins.weapon.machado_de_guerra",
        "2H",
        "Machado de Guerra do Véu",
        "Bardiche dos Confins",
    ),
    ("equipment.confins.weapon.lanca", "Principal", "Lança da Travessia", "Lança dos Confins"),
    (
        "equipment.confins.weapon.alabarda",
        "2H",
        "Alabarda da Última Vigília",
        "Alabarda dos Confins",
    ),
    ("equipment.confins.weapon.azagaia", "Principal", "Azagaia da Marcha", "Azagaia dos Confins"),
    ("equipment.confins.weapon.arco", "2H", "Arco do Retorno", "Arco dos Confins"),
    (
        "equipment.confins.weapon.besta_de_mao",
        "Principal",
        "Besta de Mão da Baliza",
        "Besta dos Confins",
    ),
    ("equipment.confins.weapon.besta_pesada", "2H", "Besta Pesada do Véu", "Balestra dos Confins"),
    ("equipment.confins.weapon.cetro", "Principal", "Cetro da Baliza", "Cetro dos Confins"),
    ("equipment.confins.weapon.orbe", "Principal", "Orbe das Duas Versões", "Orbe dos Confins"),
    ("equipment.confins.weapon.cajado", "2H", "Cajado do Retorno", "Cajado dos Confins"),
    (
        "equipment.confins.weapon.escudo",
        "Secundária",
        "Escudo da Última Vigília",
        "Escudo dos Confins",
    ),
    ("equipment.tdo.armor.cabeca.capuz_das_cinzas", "Cabeça", "Capuz das Cinzas", "Capuz do Ocaso"),
    (
        "equipment.tdo.armor.torso.veste_do_caminhante",
        "Torso",
        "Veste do Caminhante",
        "Veste do Ocaso",
    ),
    ("equipment.tdo.armor.maos.luvas_de_fuligem", "Mãos", "Luvas de Fuligem", "Luvas do Ocaso"),
    ("equipment.tdo.armor.pes.botas_da_estrada", "Pés", "Botas da Estrada", "Botas do Ocaso"),
    (
        "equipment.tdo.armor.cabeca.elmo_leve_da_fuligem",
        "Cabeça",
        "Elmo Leve da Fuligem",
        "Coifa do Ocaso",
    ),
    (
        "equipment.tdo.armor.torso.couraca_leve_do_caminho",
        "Torso",
        "Couraça Leve do Caminho",
        "Gibão do Ocaso",
    ),
    (
        "equipment.tdo.armor.maos.manoplas_leves_do_caminhante",
        "Mãos",
        "Manoplas Leves do Caminhante",
        "Braçais do Ocaso",
    ),
    (
        "equipment.tdo.armor.pes.passos_leves_da_cinza",
        "Pés",
        "Passos Leves da Cinza",
        "Perneiras do Ocaso",
    ),
    (
        "equipment.tdo.armor.cabeca.elmo_medio_do_ultimo_posto",
        "Cabeça",
        "Elmo Médio do Último Posto",
        "Elmo do Ocaso",
    ),
    (
        "equipment.tdo.armor.torso.couraca_media_da_estrada",
        "Torso",
        "Couraça Média da Estrada",
        "Cota do Ocaso",
    ),
    (
        "equipment.tdo.armor.maos.manoplas_medias_do_poente",
        "Mãos",
        "Manoplas Médias do Poente",
        "Manoplas do Ocaso",
    ),
    (
        "equipment.tdo.armor.pes.grevas_medias_da_fuligem",
        "Pés",
        "Grevas Médias da Fuligem",
        "Grevas do Ocaso",
    ),
    (
        "equipment.tdo.armor.cabeca.elmo_pesado_do_contraforte",
        "Cabeça",
        "Elmo Pesado do Contraforte",
        "Bacinete do Ocaso",
    ),
    (
        "equipment.tdo.armor.torso.couraca_pesada_das_cinzas",
        "Torso",
        "Couraça Pesada das Cinzas",
        "Couraça do Ocaso",
    ),
    (
        "equipment.tdo.armor.maos.manoplas_pesadas_do_ultimo_posto",
        "Mãos",
        "Manoplas Pesadas do Último Posto",
        "Guantes do Ocaso",
    ),
    (
        "equipment.tdo.armor.pes.grevas_pesadas_do_caminho",
        "Pés",
        "Grevas Pesadas do Caminho",
        "Escarpes do Ocaso",
    ),
    ("equipment.vde.armor.cabeca.capuz_musgoso", "Cabeça", "Capuz Musgoso", "Capuz do Vale"),
    (
        "equipment.vde.armor.torso.veste_da_mata_suspensa",
        "Torso",
        "Veste da Mata Suspensa",
        "Veste do Vale",
    ),
    ("equipment.vde.armor.maos.luvas_de_turfa", "Mãos", "Luvas de Turfa", "Luvas do Vale"),
    ("equipment.vde.armor.pes.botas_dos_lacos", "Pés", "Botas dos Laços", "Botas do Vale"),
    (
        "equipment.vde.armor.cabeca.capuz_leve_das_copas",
        "Cabeça",
        "Capuz Leve das Copas",
        "Coifa do Vale",
    ),
    (
        "equipment.vde.armor.torso.veste_leve_dos_enforcados",
        "Torso",
        "Veste Leve dos Enforcados",
        "Gibão do Vale",
    ),
    (
        "equipment.vde.armor.maos.luvas_leves_do_musgo",
        "Mãos",
        "Luvas Leves do Musgo",
        "Braçais do Vale",
    ),
    (
        "equipment.vde.armor.pes.botas_leves_da_turfa",
        "Pés",
        "Botas Leves da Turfa",
        "Perneiras do Vale",
    ),
    ("equipment.vde.armor.cabeca.elmo_medio_do_no", "Cabeça", "Elmo Médio do Nó", "Elmo do Vale"),
    (
        "equipment.vde.armor.torso.couraca_media_do_vale",
        "Torso",
        "Couraça Média do Vale",
        "Cota do Vale",
    ),
    (
        "equipment.vde.armor.maos.manoplas_medias_enredadas",
        "Mãos",
        "Manoplas Médias Enredadas",
        "Manoplas do Vale",
    ),
    (
        "equipment.vde.armor.pes.grevas_medias_dos_lacos",
        "Pés",
        "Grevas Médias dos Laços",
        "Grevas do Vale",
    ),
    (
        "equipment.vde.armor.cabeca.elmo_pesado_dos_enforcados",
        "Cabeça",
        "Elmo Pesado dos Enforcados",
        "Bacinete do Vale",
    ),
    (
        "equipment.vde.armor.torso.couraca_pesada_das_raizes",
        "Torso",
        "Couraça Pesada das Raízes",
        "Couraça do Vale",
    ),
    (
        "equipment.vde.armor.maos.manoplas_pesadas_do_no_antigo",
        "Mãos",
        "Manoplas Pesadas do Nó Antigo",
        "Guantes do Vale",
    ),
    (
        "equipment.vde.armor.pes.grevas_pesadas_da_mata_suspensa",
        "Pés",
        "Grevas Pesadas da Mata Suspensa",
        "Escarpes do Vale",
    ),
    (
        "equipment.nareth.armor.cabeca.capuz_do_horizonte",
        "Cabeça",
        "Capuz do Horizonte",
        "Capuz de Nareth",
    ),
    (
        "equipment.nareth.armor.torso.veste_do_meridiano",
        "Torso",
        "Veste do Meridiano",
        "Veste de Nareth",
    ),
    ("equipment.nareth.armor.maos.luvas_do_marco", "Mãos", "Luvas do Marco", "Luvas de Nareth"),
    ("equipment.nareth.armor.pes.botas_da_linha", "Pés", "Botas da Linha", "Botas de Nareth"),
    (
        "equipment.nareth.armor.cabeca.elmo_leve_do_meridiano",
        "Cabeça",
        "Elmo Leve do Meridiano",
        "Coifa de Nareth",
    ),
    (
        "equipment.nareth.armor.torso.couraca_leve_do_horizonte",
        "Torso",
        "Couraça Leve do Horizonte",
        "Gibão de Nareth",
    ),
    (
        "equipment.nareth.armor.maos.manoplas_leves_do_marco",
        "Mãos",
        "Manoplas Leves do Marco",
        "Braçais de Nareth",
    ),
    (
        "equipment.nareth.armor.pes.grevas_leves_da_referencia",
        "Pés",
        "Grevas Leves da Referência",
        "Perneiras de Nareth",
    ),
    (
        "equipment.nareth.armor.cabeca.elmo_medio_da_camara",
        "Cabeça",
        "Elmo Médio da Câmara",
        "Elmo de Nareth",
    ),
    (
        "equipment.nareth.armor.torso.couraca_media_do_meridiano",
        "Torso",
        "Couraça Média do Meridiano",
        "Cota de Nareth",
    ),
    (
        "equipment.nareth.armor.maos.manoplas_medias_do_horizonte",
        "Mãos",
        "Manoplas Médias do Horizonte",
        "Manoplas de Nareth",
    ),
    (
        "equipment.nareth.armor.pes.grevas_medias_do_marco",
        "Pés",
        "Grevas Médias do Marco",
        "Grevas de Nareth",
    ),
    (
        "equipment.nareth.armor.cabeca.elmo_pesado_da_camara_invertida",
        "Cabeça",
        "Elmo Pesado da Câmara Invertida",
        "Bacinete de Nareth",
    ),
    (
        "equipment.nareth.armor.torso.couraca_pesada_do_horizonte",
        "Torso",
        "Couraça Pesada do Horizonte",
        "Couraça de Nareth",
    ),
    (
        "equipment.nareth.armor.maos.manoplas_pesadas_do_meridiano",
        "Mãos",
        "Manoplas Pesadas do Meridiano",
        "Guantes de Nareth",
    ),
    (
        "equipment.nareth.armor.pes.grevas_pesadas_da_linha",
        "Pés",
        "Grevas Pesadas da Linha",
        "Escarpes de Nareth",
    ),
    (
        "equipment.varzeas.armor.cabeca.capuz_de_junco",
        "Cabeça",
        "Capuz de Junco",
        "Capuz das Várzeas",
    ),
    (
        "equipment.varzeas.armor.torso.veste_encerada",
        "Torso",
        "Veste Encerada",
        "Veste das Várzeas",
    ),
    (
        "equipment.varzeas.armor.maos.luvas_de_varzea",
        "Mãos",
        "Luvas de Várzea",
        "Luvas das Várzeas",
    ),
    (
        "equipment.varzeas.armor.pes.botas_da_salmoura",
        "Pés",
        "Botas da Salmoura",
        "Botas das Várzeas",
    ),
    (
        "equipment.varzeas.armor.cabeca.capuz_leve_do_junco",
        "Cabeça",
        "Capuz Leve do Junco",
        "Coifa das Várzeas",
    ),
    (
        "equipment.varzeas.armor.torso.veste_leve_encerada",
        "Torso",
        "Veste Leve Encerada",
        "Gibão das Várzeas",
    ),
    (
        "equipment.varzeas.armor.maos.luvas_leves_da_varzea",
        "Mãos",
        "Luvas Leves da Várzea",
        "Braçais das Várzeas",
    ),
    (
        "equipment.varzeas.armor.pes.botas_leves_da_salmoura",
        "Pés",
        "Botas Leves da Salmoura",
        "Perneiras das Várzeas",
    ),
    (
        "equipment.varzeas.armor.cabeca.elmo_medio_das_valvulas",
        "Cabeça",
        "Elmo Médio das Válvulas",
        "Elmo das Várzeas",
    ),
    (
        "equipment.varzeas.armor.torso.couraca_media_das_varzeas",
        "Torso",
        "Couraça Média das Várzeas",
        "Cota das Várzeas",
    ),
    (
        "equipment.varzeas.armor.maos.manoplas_medias_ferruginosas",
        "Mãos",
        "Manoplas Médias Ferruginosas",
        "Manoplas das Várzeas",
    ),
    (
        "equipment.varzeas.armor.pes.grevas_medias_do_porto",
        "Pés",
        "Grevas Médias do Porto",
        "Grevas das Várzeas",
    ),
    (
        "equipment.varzeas.armor.cabeca.elmo_pesado_da_transferencia",
        "Cabeça",
        "Elmo Pesado da Transferência",
        "Bacinete das Várzeas",
    ),
    (
        "equipment.varzeas.armor.torso.couraca_pesada_do_dique",
        "Torso",
        "Couraça Pesada do Dique",
        "Couraça das Várzeas",
    ),
    (
        "equipment.varzeas.armor.maos.manoplas_pesadas_da_ferrugem",
        "Mãos",
        "Manoplas Pesadas da Ferrugem",
        "Guantes das Várzeas",
    ),
    (
        "equipment.varzeas.armor.pes.grevas_pesadas_da_salmoura",
        "Pés",
        "Grevas Pesadas da Salmoura",
        "Escarpes das Várzeas",
    ),
    ("equipment.altos.armor.cabeca.capuz_cinereo", "Cabeça", "Capuz Cinéreo", "Capuz dos Altos"),
    (
        "equipment.altos.armor.torso.veste_da_pedreira",
        "Torso",
        "Veste da Pedreira",
        "Veste dos Altos",
    ),
    ("equipment.altos.armor.maos.luvas_de_escora", "Mãos", "Luvas de Escora", "Luvas dos Altos"),
    (
        "equipment.altos.armor.pes.botas_do_contraforte",
        "Pés",
        "Botas do Contraforte",
        "Botas dos Altos",
    ),
    (
        "equipment.altos.armor.cabeca.elmo_leve_dos_altos",
        "Cabeça",
        "Elmo Leve dos Altos",
        "Coifa dos Altos",
    ),
    (
        "equipment.altos.armor.torso.couraca_leve_da_pedreira",
        "Torso",
        "Couraça Leve da Pedreira",
        "Gibão dos Altos",
    ),
    (
        "equipment.altos.armor.maos.manoplas_leves_de_escora",
        "Mãos",
        "Manoplas Leves de Escora",
        "Braçais dos Altos",
    ),
    (
        "equipment.altos.armor.pes.grevas_leves_do_contrapeso",
        "Pés",
        "Grevas Leves do Contrapeso",
        "Perneiras dos Altos",
    ),
    (
        "equipment.altos.armor.cabeca.elmo_medio_do_contraforte",
        "Cabeça",
        "Elmo Médio do Contraforte",
        "Elmo dos Altos",
    ),
    (
        "equipment.altos.armor.torso.couraca_media_dos_altos",
        "Torso",
        "Couraça Média dos Altos",
        "Cota dos Altos",
    ),
    (
        "equipment.altos.armor.maos.manoplas_medias_da_pedreira",
        "Mãos",
        "Manoplas Médias da Pedreira",
        "Manoplas dos Altos",
    ),
    (
        "equipment.altos.armor.pes.grevas_medias_de_escora",
        "Pés",
        "Grevas Médias de Escora",
        "Grevas dos Altos",
    ),
    (
        "equipment.altos.armor.cabeca.elmo_pesado_do_contrapeso",
        "Cabeça",
        "Elmo Pesado do Contrapeso",
        "Bacinete dos Altos",
    ),
    (
        "equipment.altos.armor.torso.couraca_pesada_do_contraforte",
        "Torso",
        "Couraça Pesada do Contraforte",
        "Couraça dos Altos",
    ),
    (
        "equipment.altos.armor.maos.manoplas_pesadas_dos_altos",
        "Mãos",
        "Manoplas Pesadas dos Altos",
        "Guantes dos Altos",
    ),
    (
        "equipment.altos.armor.pes.grevas_pesadas_da_pedreira",
        "Pés",
        "Grevas Pesadas da Pedreira",
        "Escarpes dos Altos",
    ),
    ("equipment.confins.armor.cabeca.capuz_do_veu", "Cabeça", "Capuz do Véu", "Capuz dos Confins"),
    (
        "equipment.confins.armor.torso.veste_da_travessia",
        "Torso",
        "Veste da Travessia",
        "Veste dos Confins",
    ),
    (
        "equipment.confins.armor.maos.luvas_da_marcha",
        "Mãos",
        "Luvas da Marcha",
        "Luvas dos Confins",
    ),
    (
        "equipment.confins.armor.pes.botas_do_retorno",
        "Pés",
        "Botas do Retorno",
        "Botas dos Confins",
    ),
    (
        "equipment.confins.armor.cabeca.capuz_leve_da_baliza",
        "Cabeça",
        "Capuz Leve da Baliza",
        "Coifa dos Confins",
    ),
    (
        "equipment.confins.armor.torso.veste_leve_do_veu",
        "Torso",
        "Veste Leve do Véu",
        "Gibão dos Confins",
    ),
    (
        "equipment.confins.armor.maos.luvas_leves_da_marcha",
        "Mãos",
        "Luvas Leves da Marcha",
        "Braçais dos Confins",
    ),
    (
        "equipment.confins.armor.pes.botas_leves_da_travessia",
        "Pés",
        "Botas Leves da Travessia",
        "Perneiras dos Confins",
    ),
    (
        "equipment.confins.armor.cabeca.elmo_medio_da_baliza",
        "Cabeça",
        "Elmo Médio da Baliza",
        "Elmo dos Confins",
    ),
    (
        "equipment.confins.armor.torso.couraca_media_do_retorno",
        "Torso",
        "Couraça Média do Retorno",
        "Cota dos Confins",
    ),
    (
        "equipment.confins.armor.maos.manoplas_medias_do_veu",
        "Mãos",
        "Manoplas Médias do Véu",
        "Manoplas dos Confins",
    ),
    (
        "equipment.confins.armor.pes.grevas_medias_da_marcha",
        "Pés",
        "Grevas Médias da Marcha",
        "Grevas dos Confins",
    ),
    (
        "equipment.confins.armor.cabeca.elmo_pesado_da_ultima_vigilia",
        "Cabeça",
        "Elmo Pesado da Última Vigília",
        "Bacinete dos Confins",
    ),
    (
        "equipment.confins.armor.torso.couraca_pesada_das_duas_versoes",
        "Torso",
        "Couraça Pesada das Duas Versões",
        "Couraça dos Confins",
    ),
    (
        "equipment.confins.armor.maos.manoplas_pesadas_da_baliza",
        "Mãos",
        "Manoplas Pesadas da Baliza",
        "Guantes dos Confins",
    ),
    (
        "equipment.confins.armor.pes.grevas_pesadas_do_retorno",
        "Pés",
        "Grevas Pesadas do Retorno",
        "Escarpes dos Confins",
    ),
    ("equipment.tdo.accessory.selo_enegrecido", "Acessório", "Selo Enegrecido", "Selo do Ocaso"),
    (
        "equipment.tdo.accessory.selo_do_galho_morto",
        "Acessório",
        "Selo do Galho Morto",
        "Anel do Ocaso",
    ),
    ("equipment.tdo.accessory.selo_do_poente", "Acessório", "Selo do Poente", "Sinete do Ocaso"),
    (
        "equipment.tdo.artifact.relicario_de_cinzas",
        "Artefato",
        "Relicário de Cinzas",
        "Relicário do Ocaso",
    ),
    (
        "equipment.tdo.artifact.relicario_da_cinza_verde",
        "Artefato",
        "Relicário da Cinza Verde",
        "Cofre do Ocaso",
    ),
    (
        "equipment.tdo.artifact.relicario_da_ancora_velada",
        "Artefato",
        "Relicário da Âncora Velada",
        "Urna do Ocaso",
    ),
    ("equipment.vde.accessory.selo_dos_lacos", "Acessório", "Selo dos Laços", "Selo do Vale"),
    (
        "equipment.vde.accessory.selo_do_caminho_enredado",
        "Acessório",
        "Selo do Caminho Enredado",
        "Anel do Vale",
    ),
    (
        "equipment.vde.accessory.selo_da_rede_antiga",
        "Acessório",
        "Selo da Rede Antiga",
        "Sinete do Vale",
    ),
    (
        "equipment.vde.artifact.relicario_enredado",
        "Artefato",
        "Relicário Enredado",
        "Relicário do Vale",
    ),
    (
        "equipment.vde.artifact.relicario_do_no_velado",
        "Artefato",
        "Relicário do Nó Velado",
        "Cofre do Vale",
    ),
    (
        "equipment.vde.artifact.relicario_da_pedra_pulsante",
        "Artefato",
        "Relicário da Pedra Pulsante",
        "Urna do Vale",
    ),
    ("equipment.nareth.accessory.selo_do_eixo", "Acessório", "Selo do Eixo", "Selo de Nareth"),
    (
        "equipment.nareth.accessory.selo_do_meridiano",
        "Acessório",
        "Selo do Meridiano",
        "Anel de Nareth",
    ),
    (
        "equipment.nareth.accessory.selo_do_eixo_estavel",
        "Acessório",
        "Selo do Eixo Estável",
        "Sinete de Nareth",
    ),
    (
        "equipment.nareth.artifact.relicario_de_referencia",
        "Artefato",
        "Relicário de Referência",
        "Relicário de Nareth",
    ),
    (
        "equipment.nareth.artifact.relicario_da_distancia_certa",
        "Artefato",
        "Relicário da Distância Certa",
        "Cofre de Nareth",
    ),
    (
        "equipment.nareth.artifact.relicario_da_referencia_perdida",
        "Artefato",
        "Relicário da Referência Perdida",
        "Urna de Nareth",
    ),
    (
        "equipment.varzeas.accessory.selo_de_transferencia",
        "Acessório",
        "Selo de Transferência",
        "Selo das Várzeas",
    ),
    (
        "equipment.varzeas.accessory.selo_dos_diques",
        "Acessório",
        "Selo dos Diques",
        "Anel das Várzeas",
    ),
    (
        "equipment.varzeas.accessory.selo_da_matriz_estavel",
        "Acessório",
        "Selo da Matriz Estável",
        "Sinete das Várzeas",
    ),
    (
        "equipment.varzeas.artifact.relicario_de_restituicao",
        "Artefato",
        "Relicário de Restituição",
        "Relicário das Várzeas",
    ),
    (
        "equipment.varzeas.artifact.relicario_do_horto_esteril",
        "Artefato",
        "Relicário do Horto Estéril",
        "Cofre das Várzeas",
    ),
    (
        "equipment.varzeas.artifact.relicario_da_persistencia",
        "Artefato",
        "Relicário da Persistência",
        "Urna das Várzeas",
    ),
    (
        "equipment.altos.accessory.selo_da_prioridade",
        "Acessório",
        "Selo da Prioridade",
        "Selo dos Altos",
    ),
    (
        "equipment.altos.accessory.selo_da_carga_compartilhada",
        "Acessório",
        "Selo da Carga Compartilhada",
        "Anel dos Altos",
    ),
    (
        "equipment.altos.accessory.selo_da_rede_sustentada",
        "Acessório",
        "Selo da Rede Sustentada",
        "Sinete dos Altos",
    ),
    (
        "equipment.altos.artifact.relicario_da_continuidade",
        "Artefato",
        "Relicário da Continuidade",
        "Relicário dos Altos",
    ),
    (
        "equipment.altos.artifact.relicario_do_peso_distribuido",
        "Artefato",
        "Relicário do Peso Distribuído",
        "Cofre dos Altos",
    ),
    (
        "equipment.altos.artifact.relicario_da_ordem_interrompida",
        "Artefato",
        "Relicário da Ordem Interrompida",
        "Urna dos Altos",
    ),
    (
        "equipment.confins.accessory.selo_de_referencia",
        "Acessório",
        "Selo de Referência",
        "Selo dos Confins",
    ),
    (
        "equipment.confins.accessory.selo_do_marco_valido",
        "Acessório",
        "Selo do Marco Válido",
        "Anel dos Confins",
    ),
    (
        "equipment.confins.accessory.selo_da_referencia_presente",
        "Acessório",
        "Selo da Referência Presente",
        "Sinete dos Confins",
    ),
    (
        "equipment.confins.artifact.relicario_de_duas_leituras",
        "Artefato",
        "Relicário de Duas Leituras",
        "Relicário dos Confins",
    ),
    (
        "equipment.confins.artifact.relicario_do_registro_incompleto",
        "Artefato",
        "Relicário do Registro Incompleto",
        "Cofre dos Confins",
    ),
    (
        "equipment.confins.artifact.relicario_da_ordem_findada",
        "Artefato",
        "Relicário da Ordem Findada",
        "Urna dos Confins",
    ),
)

# Tabela, coluna do item em JSON e filtro das linhas que são equipamento.
JSON_COLUMNS = (
    ("equipment_items", "payload", "true"),
    ("warehouse_equipment_items", "payload", "true"),
    ("pending_items", "payload", "kind = 'equipment'"),
    ("blocked_deliveries", "payload", "kind = 'equipment'"),
    ("market_listings", "item_snapshot", "item_kind = 'equipment'"),
    ("trade_items", "item_snapshot", "item_kind = 'equipment'"),
)
NAME_COLUMN = {
    "equipment_items": "item_name",
    "warehouse_equipment_items": "item_name",
    "market_listings": "title",
    "trade_items": "title",
}


def _rename(direction_from: str, direction_to: str) -> None:
    bind = op.get_bind()
    op.execute(
        "CREATE TEMPORARY TABLE item_names_0082 "
        "(template_id text, slot text, old_name text, new_name text) ON COMMIT DROP"
    )
    bind.execute(
        sa.text("INSERT INTO item_names_0082 VALUES (:t, :s, :o, :n)"),
        [{"t": t, "s": s, "o": o, "n": n} for t, s, o, n in NAMES],
    )
    for table, column, only in JSON_COLUMNS:
        # O item pode estar direto na coluna ou dentro de ``payload`` (Mercado e Trocas).
        for path in ("{}", "{payload}"):
            item = f"({table}.{column} #> '{path}')"
            name_path = "{item_name}" if path == "{}" else "{payload,item_name}"
            id_path = "{template_id}" if path == "{}" else "{payload,template_id}"
            op.execute(
                f"""
                UPDATE {table} SET {column} = jsonb_set(
                    jsonb_set({column}, '{name_path}', to_jsonb(names.{direction_to})),
                    '{id_path}', to_jsonb(names.template_id)
                )
                FROM item_names_0082 AS names
                WHERE {only} AND jsonb_typeof({item}) = 'object'
                  AND {item} ->> 'item_name' = names.{direction_from}
                  AND (
                    {item} ->> 'template_id' = names.template_id
                    OR (
                        {item} ->> 'template_id' IS NULL
                        AND {item} ->> 'slot' = names.slot
                        AND {item} ->> 'weapon_type_id' IS NULL
                        AND names.template_id NOT LIKE '%.weapon.%'
                    )
                  )
                """
            )
        if table in NAME_COLUMN:
            name = NAME_COLUMN[table]
            op.execute(
                f"""
                UPDATE {table} SET {name} = names.{direction_to}
                FROM item_names_0082 AS names
                WHERE {only} AND {table}.{name} = names.{direction_from}
                  AND coalesce(
                    {column} ->> 'template_id', {column} #>> '{{payload,template_id}}'
                  ) = names.template_id
                """
            )
    # O nome também fica na raiz do retrato do Mercado e das Trocas.
    for table in ("market_listings", "trade_items"):
        op.execute(
            f"""
            UPDATE {table} SET item_snapshot =
                jsonb_set(item_snapshot, '{{item_name}}', to_jsonb(names.{direction_to}))
            FROM item_names_0082 AS names
            WHERE item_kind = 'equipment'
              AND item_snapshot ->> 'item_name' = names.{direction_from}
              AND item_snapshot #>> '{{payload,template_id}}' = names.template_id
            """
        )
    op.execute("DROP TABLE item_names_0082")


def upgrade() -> None:
    op.create_table(
        "conquest_wallets",
        sa.Column(
            "character_id",
            sa.Uuid(),
            sa.ForeignKey("characters.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column("shop", sa.String(16), primary_key=True),
        sa.Column("balance", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("revision", sa.Integer(), nullable=False, server_default="0"),
        sa.CheckConstraint("shop IN ('guild','arena')", name="ck_conquest_wallet_shop"),
        sa.CheckConstraint("balance >= 0", name="ck_conquest_wallet_balance"),
    )
    op.create_table(
        "conquest_ledger",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column(
            "character_id",
            sa.Uuid(),
            sa.ForeignKey("characters.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("shop", sa.String(16), nullable=False),
        sa.Column("kind", sa.String(24), nullable=False),
        sa.Column("amount", sa.Integer(), nullable=False),
        sa.Column("source_key", sa.String(160), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("character_id", "shop", "source_key", name="uq_conquest_ledger_source"),
        sa.CheckConstraint("shop IN ('guild','arena')", name="ck_conquest_ledger_shop"),
    )
    op.create_index(
        "ix_conquest_ledger_recent", "conquest_ledger", ["character_id", "shop", "created_at"]
    )
    _rename("old_name", "new_name")


def downgrade() -> None:
    _rename("new_name", "old_name")
    op.drop_table("conquest_ledger")
    op.drop_table("conquest_wallets")
