"""Presentation catalogs for knowledge already persisted by the game."""

# ruff: noqa: E501

from __future__ import annotations

from dataclasses import dataclass

from asterion.domain import chronicle_codex, flagelo_lore
from asterion.domain.flagelos import FRAGMENT_NAMES as FLAGELO_FRAGMENT_NAMES
from asterion.domain.flagelos import REGIONS as FLAGELO_REGIONS
from asterion.domain.veu_bestiary import VEU_CREATURES

CODEX_CATEGORY_ORDER = (
    ("world", "🪐 Mundo e Cosmologia"),
    ("regions", "🗺️ Regiões e Locais"),
    ("peoples", "🏴 Povos e Facções"),
    ("figures", "👤 Figuras"),
    ("history", "📜 História e Acontecimentos"),
    ("mysteries", "👁️ Mistérios e Fenômenos"),
    ("chronicles", "🌌 Crônicas"),
)


@dataclass(frozen=True, slots=True)
class CodexPresentation:
    entry_id: str
    title: str
    category: str
    order: int
    location_id: str | None = None


CODEX_ENTRIES = (
    CodexPresentation("codex.world_event.a_ruptura_do_veu", "A Ruptura do Véu", "history", 90),
    CodexPresentation(
        "codex.location.estrada_das_cinzas",
        "Estrada das Cinzas",
        "regions",
        10,
        "tdo.location.estrada_das_cinzas",
    ),
    CodexPresentation(
        "codex.location.ruinas_do_vigia",
        "Ruínas do Vigia",
        "regions",
        50,
        "tdo.location.ruinas_do_vigia",
    ),
    CodexPresentation(
        "codex.location.camara_do_poente",
        "Câmara do Poente",
        "regions",
        60,
        "tdo.location.camara_do_poente",
    ),
    CodexPresentation(
        "codex.location.cripta_do_ocaso",
        "Cripta do Ocaso",
        "regions",
        70,
        "tdo.location.cripta_do_ocaso",
    ),
    CodexPresentation(
        "codex.location.galerias_do_vigia",
        "Galerias do Vigia",
        "regions",
        80,
        "tdo.location.galerias_do_vigia",
    ),
    CodexPresentation("codex.figure.alda_veyr", "Alda", "figures", 10),
    CodexPresentation("codex.history.antigos_asterianos", "Antigos Asterianos", "history", 10),
    CodexPresentation("codex.mystery.marcas_na_fuligem", "Marcas na Fuligem", "mysteries", 10),
    CodexPresentation("codex.mystery.peregrinos_do_ocaso", "Peregrinos do Ocaso", "history", 20),
    CodexPresentation("codex.phenomena.luzes_do_ocaso", "Luzes do Ocaso", "mysteries", 20),
    CodexPresentation(
        "codex.history.camadas_de_sepultamento", "Camadas de Sepultamento", "history", 30
    ),
    CodexPresentation("codex.history.camara_dos_nomes", "Câmara dos Nomes", "history", 40),
    CodexPresentation("codex.history.o_ultimo_guardiao", "O Último Guardião", "history", 50),
    CodexPresentation("codex.history.os_sem_nome", "Os Sem-Nome", "history", 60),
    CodexPresentation("codex.history.rede_de_defesa", "Rede de Defesa", "history", 70),
    CodexPresentation("codex.history.camara_de_contencao", "Câmara de Contenção", "history", 80),
    CodexPresentation("codex.history.primeiro_selo", "O Primeiro Selo", "history", 90),
    CodexPresentation(
        "codex.history.ordens_que_permanecem", "Ordens que Permanecem", "history", 100
    ),
    CodexPresentation("codex.mystery.ancora_do_poente", "Âncora do Poente", "mysteries", 30),
    CodexPresentation("codex.route.rotas_dos_vales", "Rotas dos Vales", "regions", 90),
    CodexPresentation(
        "codex.location.campinas_do_meridiano",
        "Campinas do Meridiano",
        "regions",
        140,
        "nareth.location.campinas_do_meridiano",
    ),
    CodexPresentation(
        "codex.location.posto_de_nareth",
        "Posto de Nareth",
        "regions",
        150,
        "nareth.location.posto_de_nareth",
    ),
    CodexPresentation("codex.figure.nera_voss", "Nera Voss", "figures", 40),
    CodexPresentation("codex.route.rotas_de_nareth", "Rotas de Nareth", "regions", 160),
    CodexPresentation("codex.route.rotas_das_varzeas", "Rotas das Várzeas", "regions", 250),
    # Sem Local: os trechos achados nos Encontros aparecem logo, em qualquer ponto da Região.
    CodexPresentation("codex.route.caminhos_dos_altos", "Caminhos dos Altos", "regions", 141),
    CodexPresentation("codex.route.caminhos_dos_confins", "Caminhos dos Confins", "regions", 301),
    CodexPresentation("codex.figure.sera_morn", "Sera Morn", "figures", 60),
    CodexPresentation("codex.location.diques_rubros", "Diques Rubros", "regions", 260, "varzeas.location.diques_rubros"),
    CodexPresentation("codex.location.porto_da_salmoura", "Porto da Salmoura", "regions", 270, "varzeas.location.porto_da_salmoura"),
    CodexPresentation("codex.location.brejos_do_pulso", "Brejos do Pulso", "regions", 280, "varzeas.location.brejos_do_pulso"),
    CodexPresentation("codex.location.hortos_hemaris", "Hortos Hemaris", "regions", 290, "varzeas.location.hortos_hemaris"),
    CodexPresentation("codex.location.galerias_transferencia", "Galerias de Transferência", "regions", 295, "varzeas.location.galerias_transferencia"),
    CodexPresentation("codex.location.cisterna_transferencia", "Cisterna de Transferência", "regions", 296, "varzeas.location.cisterna_transferencia"),
    CodexPresentation(
        "codex.location.camara_da_matriz",
        "Câmara da Matriz",
        "regions",
        297,
        "varzeas.location.camara_da_matriz",
    ),
    CodexPresentation("codex.mystery.pulso_sob_a_lama", "Pulso sob a Lama", "mysteries", 281),
    CodexPresentation("codex.figure.ilyan_korr", "Ilyan Korr", "figures", 70),
    CodexPresentation("codex.history.projeto_hemaris_registro_inicial", "Projeto Hemaris — Registro Inicial", "history", 300),
    CodexPresentation("codex.history.transferencia", "Transferência", "history", 310),
    CodexPresentation("codex.mystery.protocolos_sem_paciente", "Protocolos sem Paciente", "mysteries", 311),
    CodexPresentation("codex.location.enfermaria_afundada", "Enfermaria Afundada", "regions", 312, "varzeas.location.enfermaria_afundada"),
    CodexPresentation("codex.history.restituicao_e_persistencia", "Restituição e Persistência", "history", 313),
    CodexPresentation("codex.mystery.linhas_transferencia_ativas", "Linhas de Transferência Ativas", "mysteries", 315),
    CodexPresentation("codex.history.protocolos_de_emergencia", "Protocolos de Emergência", "history", 316),
    CodexPresentation("codex.history.projeto_hemaris_custos_da_emergencia", "Projeto Hemaris — Custos da Emergência", "history", 317),
    CodexPresentation("codex.history.origem_ancestral_alteracoes_hemarias", "Origem Ancestral das Alterações Hemárias", "history", 318),
    CodexPresentation(
        "codex.history.queda_operacional_matriz_rubra",
        "Queda Operacional da Matriz Rubra",
        "history",
        319,
    ),
    CodexPresentation(
        "codex.mystery.quarentena_sem_supervisao",
        "Quarentena sem Supervisão",
        "mysteries",
        320,
    ),
    CodexPresentation("codex.figure.talen_orm", "Talen Orm", "figures", 50),
    CodexPresentation("codex.location.canais_secos", "Canais Secos", "regions", 170, "nareth.location.canais_secos"),
    CodexPresentation("codex.location.galerias_do_meridiano", "Galerias do Meridiano", "regions", 175, "nareth.location.galerias_do_meridiano"),
    CodexPresentation("codex.location.campos_invertidos", "Campos Invertidos", "regions", 180, "nareth.location.campos_invertidos"),
    CodexPresentation("codex.location.observatorio_do_eixo", "Observatório do Eixo", "regions", 190, "nareth.location.observatorio_do_eixo"),
    CodexPresentation("codex.location.observatorio_afundado", "Observatório Afundado", "regions", 195, "nareth.location.observatorio_afundado"),
    CodexPresentation("codex.location.camara_do_arconte", "Câmara do Arconte", "regions", 198, "nareth.location.camara_do_arconte"),
    CodexPresentation("codex.history.rede_de_medicao", "Rede de Medição", "history", 170),
    CodexPresentation("codex.mystery.horizonte_discordante", "Horizonte Discordante", "mysteries", 180),
    CodexPresentation("codex.mystery.linha_que_nao_fecha", "Linha que Não Fecha", "mysteries", 190),
    CodexPresentation("codex.mystery.o_eixo", "O Eixo", "mysteries", 200),
    CodexPresentation("codex.history.protocolos_de_referencia", "Protocolos de Referência", "history", 180),
    CodexPresentation("codex.history.cartografia_do_erro", "Cartografia do Erro", "history", 200),
    CodexPresentation("codex.history.custodia_das_ancoras", "Custódia das Âncoras", "history", 210),
    CodexPresentation("codex.history.estabilidade_do_veu", "Estabilidade do Véu", "history", 220),
    CodexPresentation("codex.history.juncao_circular", "Junção Circular", "history", 230),
    CodexPresentation("codex.history.circuitos_de_servico", "Circuitos de Serviço", "history", 231),
    CodexPresentation("codex.history.o_que_retorna", "O Que Retorna", "history", 232),
    CodexPresentation("codex.history.marcos_de_retorno", "Marcos de Retorno", "history", 233),
    CodexPresentation("codex.history.sala_de_recalibracao", "Sala de Recalibração", "history", 240),
    CodexPresentation("codex.history.eixos_de_calibracao", "Eixos de Calibração", "history", 241),
    CodexPresentation("codex.history.guardiao_referencia", "Guardião da Referência", "history", 242),
    CodexPresentation("codex.history.referencias_afundadas", "Referências Afundadas", "history", 243),
    CodexPresentation("codex.route.os_caminhos_que_nao_coincidem", "Os Caminhos que Não Coincidem", "regions", 230),
    CodexPresentation(
        "codex.location.mata_suspensa",
        "Mata Suspensa",
        "regions",
        100,
        "vde.location.mata_suspensa",
    ),
    CodexPresentation(
        "codex.location.fosso_das_raizes",
        "Fosso das Raízes",
        "regions",
        105,
        "vde.location.fosso_das_raizes",
    ),
    CodexPresentation(
        "codex.location.santuario_do_no_antigo",
        "Santuário do Nó Antigo",
        "regions",
        106,
        "vde.location.santuario_do_no_antigo",
    ),
    CodexPresentation(
        "codex.location.baixios_enredados",
        "Baixios Enredados",
        "regions",
        110,
        "vde.location.baixios_enredados",
    ),
    CodexPresentation(
        "codex.location.claustro_das_raizes",
        "Claustro das Raízes",
        "regions",
        120,
        "vde.location.claustro_das_raizes",
    ),
    CodexPresentation(
        "codex.location.berco_da_matriarca",
        "Berço da Matriarca",
        "regions",
        130,
        "vde.location.berco_da_matriarca",
    ),
    CodexPresentation(
        "codex.altos.regiao",
        "Altos Cinéreos",
        "regions",
        140,
        "location.altos.escarpa_cinza",
    ),
    CodexPresentation(
        "codex.altos.infraestrutura_sustentacao",
        "Infraestrutura de Sustentação",
        "regions",
        150,
        "location.altos.escarpa_cinza",
    ),
    CodexPresentation(
        "codex.altos.turno_sem_fim",
        "Turno sem Fim",
        "regions",
        155,
        "location.altos.abrigo_peso",
    ),
    CodexPresentation(
        "codex.altos.regencia_continuidade",
        "Regência de Continuidade",
        "regions",
        160,
        "location.altos.pontes_fuligem",
    ),
    CodexPresentation(
        "codex.altos.prioridades_carga",
        "Prioridades de Carga",
        "regions",
        170,
        "location.altos.pontes_fuligem",
    ),
    CodexPresentation(
        "codex.altos.reparo_redundante",
        "Reparo Redundante",
        "regions",
        175,
        "location.altos.pedreiras_suspensas",
    ),
    CodexPresentation(
        "codex.altos.desvelados_origem",
        "Origem dos Desvelados",
        "regions",
        180,
        "location.altos.bastilha_carga",
    ),
    CodexPresentation(
        "codex.altos.cartas_emergencia",
        "Cartas de Emergência",
        "regions",
        185,
        "location.altos.bastilha_carga",
    ),
    CodexPresentation(
        "codex.altos.dissidencia_sem_sabotagem",
        "Os que Disseram Não",
        "regions",
        186,
        "location.altos.bastilha_carga",
    ),
    CodexPresentation(
        "codex.altos.convergencia_objetivo",
        "Objetivo da Convergência",
        "regions",
        190,
        "location.altos.bastilha_carga",
    ),
    CodexPresentation(
        "codex.altos.sabotagem_ancora_central",
        "Sabotagem da Âncora Central",
        "history",
        200,
        "location.altos.coracao_colosso",
    ),
    CodexPresentation(
        "codex.location.coracao_do_colosso",
        "Coração do Colosso",
        "regions",
        201,
        "location.altos.coracao_colosso",
    ),
    CodexPresentation(
        "codex.location.camara_da_regencia",
        "Câmara da Regência",
        "regions",
        202,
        "location.confins.camara_regencia",
    ),
    CodexPresentation("codex.figure.iven_raal", "Iven Raal", "figures", 30),
    CodexPresentation("codex.mystery.o_no_antigo", "O Nó Antigo", "mysteries", 50),
    CodexPresentation(
        "codex.mystery.estruturas_interligadas",
        "Estruturas Interligadas",
        "mysteries",
        60,
    ),
    CodexPresentation(
        "codex.mystery.a_rede_sob_os_vales",
        "A Rede sob os Vales",
        "mysteries",
        70,
    ),
    CodexPresentation(
        "codex.mystery.pulsacao_sob_a_pedra",
        "Pulsação sob a Pedra",
        "mysteries",
        75,
    ),
    CodexPresentation(
        "codex.mystery.rotinas_que_permanecem",
        "Rotinas que Permanecem",
        "mysteries",
        80,
    ),
    CodexPresentation(
        "codex.history.camara_das_quatro_raizes", "Câmara das Quatro Raízes", "history", 109
    ),
    CodexPresentation(
        "codex.history.protocolos_sepultados", "Protocolos Sepultados", "history", 110
    ),
    CodexPresentation("codex.history.selos_radicular", "Selos Radiculares", "history", 111),
    CodexPresentation("codex.history.guardiao_no_antigo", "Guardião do Nó Antigo", "history", 112),
    CodexPresentation(
        "codex.mystery.raizes_que_seguem_pedra",
        "Raízes que Seguem Pedra",
        "mysteries",
        40,
    ),
    CodexPresentation(
        "codex.mystery.cordas_sob_a_mata",
        "Cordas sob a Mata",
        "mysteries",
        105,
    ),
    CodexPresentation("codex.history.nos_pulsantes", "Nós Pulsantes", "history", 106),
    CodexPresentation(
        "codex.history.aquilo_que_pende", "Aquilo que Pende", "history", 107
    ),
    CodexPresentation(
        "codex.history.profundezas_suspensas",
        "Profundezas Suspensas",
        "history",
        108,
    ),
    CodexPresentation(
        "codex.history.nomes_dos_vales", "Nomes dos Vales", "history", 130
    ),
    CodexPresentation(
        "codex.altos.ordem_que_restou",
        "A Ordem que Restou",
        "history",
        205,
        "location.altos.bastilha_carga",
    ),
    CodexPresentation(
        "codex.altos.dungeon.pedreira_contrapeso",
        "Pedreira do Contrapeso",
        "history",
        206,
        "location.altos.pedreiras_suspensas",
    ),
    CodexPresentation(
        "codex.altos.dungeon.ciclo_contrapeso",
        "Ciclo do Contrapeso",
        "history",
        207,
        "location.altos.pedreiras_suspensas",
    ),
    CodexPresentation(
        "codex.altos.dungeon.peso_sem_fim",
        "Peso sem Fim",
        "history",
        208,
        "location.altos.pedreiras_suspensas",
    ),
    CodexPresentation(
        "codex.confins.regiao",
        "Confins do Véu",
        "regions",
        300,
        "location.confins.marcha_nebulosa",
    ),
    CodexPresentation(
        "codex.confins.duas_leituras_rota",
        "Duas Leituras da Rota",
        "history",
        301,
        "location.confins.marcha_nebulosa",
    ),
    CodexPresentation(
        "codex.confins.pegadas_incompativeis",
        "Duas Vezes a Mesma Estrada",
        "history",
        311,
        "location.confins.marcha_nebulosa",
    ),
    CodexPresentation(
        "codex.confins.marcos_incompativeis",
        "Marcos Incompatíveis",
        "history",
        302,
        "location.confins.marcha_nebulosa",
    ),
    CodexPresentation(
        "codex.confins.fratura_definicao",
        "Fratura Observável",
        "history",
        303,
        "location.confins.estradas_ausentes",
    ),
    CodexPresentation(
        "codex.confins.casa_presente_ausente",
        "A Casa que Não Chegou",
        "history",
        304,
        "location.confins.estradas_ausentes",
    ),
    CodexPresentation(
        "codex.confins.avesso_estados",
        "Estados do Avesso",
        "history",
        305,
        "location.confins.fraturas_limiar",
    ),
    CodexPresentation(
        "codex.confins.nomes_ordem_errada",
        "Nomes em Ordem Errada",
        "history",
        312,
        "location.confins.fraturas_limiar",
    ),
    CodexPresentation(
        "codex.confins.testemunha_ontem",
        "A Testemunha de Ontem",
        "history",
        313,
        "location.confins.fraturas_limiar",
    ),
    CodexPresentation(
        "codex.confins.duas_ordens_oficiais",
        "Ordens Discordantes",
        "history",
        314,
        "location.confins.no_central",
    ),
    CodexPresentation(
        "codex.confins.ancora_central_coordenacao",
        "Âncora Central",
        "history",
        306,
        "location.confins.no_central",
    ),
    CodexPresentation(
        "codex.confins.convergencia_reconstrucao",
        "Convergência — Reconstrução",
        "history",
        307,
        "location.confins.no_central",
    ),
    CodexPresentation(
        "codex.confins.cadeia_ruptura_documentada",
        "Cadeia da Ruptura",
        "history",
        308,
        "location.confins.no_central",
    ),
    CodexPresentation(
        "codex.confins.regente_natureza",
        "Regente Fraturado",
        "history",
        309,
        "location.confins.camara_regencia",
    ),
    CodexPresentation(
        "codex.confins.protocolo_encerrado",
        "Depois do Protocolo",
        "history",
        310,
        "location.confins.camara_regencia",
    ),
    CodexPresentation(
        "codex.confins.dungeon.arquivo_retorno",
        "Arquivo do Retorno",
        "history",
        315,
        "location.confins.estradas_ausentes",
    ),
    CodexPresentation(
        "codex.confins.dungeon.registro_repetido",
        "Registro Repetido",
        "history",
        316,
        "location.confins.estradas_ausentes",
    ),
    CodexPresentation(
        "codex.confins.dungeon.chegada_antes",
        "O Que Chega Antes",
        "history",
        317,
        "location.confins.estradas_ausentes",
    ),
    CodexPresentation(
        "codex.confins.dungeon.camara_contradicoes",
        "Câmara das Contradições",
        "history",
        318,
        "location.confins.no_central",
    ),
    CodexPresentation(
        "codex.confins.dungeon.ordens_irreconciliaveis",
        "Ordens Irreconciliáveis",
        "history",
        319,
        "location.confins.no_central",
    ),
    CodexPresentation(
        "codex.confins.dungeon.testemunha_impossivel",
        "Testemunha Impossível",
        "history",
        320,
        "location.confins.no_central",
    ),
)
# Crônica I (proposal v0.2 §6): no Local, so they are listed by category.
CODEX_ENTRIES += tuple(
    CodexPresentation(entry.entry_id, entry.title, entry.category, entry.order)
    for entry in chronicle_codex.ENTRIES
)
# O Despertar dos Flagelos (espec. final §16): sem Local, listadas em Mistérios e Fenômenos.
CODEX_ENTRIES += tuple(
    CodexPresentation(entry.entry_id, entry.title, "mysteries", entry.order)
    for entry in flagelo_lore.ALL_CODEX
)
CODEX_BY_ID = {entry.entry_id: entry for entry in CODEX_ENTRIES}


@dataclass(frozen=True, slots=True)
class FragmentPresentation:
    title: str
    text: str


CODEX_FRAGMENTS = {
    "codex.confins.regiao": FragmentPresentation(
        "Confins do Véu",
        "Na Marcha Nebulosa, quem chega aprende primeiro a anotar. Duas pessoas percorrem a "
        "mesma rota e voltam com leituras diferentes, e o costume daqui é guardar as duas. "
        "Ninguém pergunta qual está certa. Perguntam o que você viu.",
    ),
    "codex.confins.duas_leituras_rota": FragmentPresentation(
        "Dois marcos honestos",
        "A anotação de Talen e a marca física do terreno registram posições incompatíveis para a mesma estrada. Ambas são preservadas como leituras honestas; a discrepância, por si só, não prova a existência de dois mundos.",
    ),
    "codex.confins.pegadas_incompativeis": FragmentPresentation(
        "Duas Vezes a Mesma Estrada",
        "Uma mesma trilha, três pontos, duas contagens de passos. Quem mediu voltou e mediu "
        "de novo, e as duas contas continuaram honestas. O registro guarda ambas e não "
        "arrisca dizer quem, ou o que, deu os passos a mais.",
    ),
    "codex.confins.fratura_definicao": FragmentPresentation(
        "Fratura Observável",
        "Os traçados recebidos, a fundação concluída, a ausência de um marco no mapa e o registro de retorno discordante sustentam a definição de Fratura como falha localizada de estabilidade. A evidência não descreve um portal nem explica integralmente o Avesso.",
    ),
    "codex.confins.avesso_estados": FragmentPresentation(
        "Avesso como estado",
        "As observações de Roven e as evidências físicas reunidas descrevem o Avesso como um estado no qual relações de causalidade, matéria e identidade deixam de ser confiáveis. O registro não o trata como lugar, entidade maligna ou vontade.",
    ),
    "mission.confins.s33.nomes_ordem_errada": FragmentPresentation(
        "Nomes em Ordem Errada",
        "Duas inscrições e duas listas preservam um erro simples de cópia que pode ser comprovado e uma discrepância material que permanece sem solução. As evidências são mantidas lado a lado; nem toda diferença é atribuída ao Avesso, e nenhuma pessoa duplicada é inferida.",
    ),
    "codex.confins.testemunha_ontem": FragmentPresentation(
        "A Testemunha de Ontem",
        "O depoimento tem data anterior ao aparente evento de emissão. Duas marcas físicas e uma ficha com cadeia de custódia preservam uma ordem local verificável, mas não explicam integralmente a discrepância. O registro não afirma profecia, deslocamento temporal consciente, pessoa duplicada nem memória falsa comprovada.",
    ),
    "codex.confins.duas_ordens_oficiais": FragmentPresentation(
        "Ordens Discordantes",
        "Duas ordens oficiais referentes ao mesmo intervalo administrativo são preservadas lado a lado. As origens dos dois lacres e a trilha de transmissão sustentam sua autenticidade, mas a divergência e as lacunas documentais permanecem sem conclusão definitiva.",
    ),
    "codex.confins.ancora_central_coordenacao": FragmentPresentation(
        "Âncora Central",
        "A documentação técnica e civil corroborada descreve a Âncora Central como sistema de coordenação e referência entre Âncoras regionais, não como gerador de energia ou interruptor mestre.",
    ),
    "codex.confins.convergencia_reconstrucao": FragmentPresentation(
        "Convergência — Reconstrução",
        "Registros de Custódia, Regência e oposição dos Desvelados, cruzados com a sequência técnica, sustentam a Convergência como operação coordenada de Âncoras acopladas. A interpretação é uma reconstrução histórica provável, não prova matemática absoluta; os minutos finais não preservados permanecem lacuna.",
    ),
    "codex.confins.cadeia_ruptura_documentada": FragmentPresentation(
        "Cadeia da Ruptura",
        "A oposição inicial dos Desvelados foi legítima; Neris Olan e uma ala radical autorizaram sabotagem consciente para isolamento regional controlado apesar do risco catastrófico. A decisão de Cael Rhen também enfrentava riscos ao prosseguir ou interromper a operação em acoplamento excepcional. A Ruptura é reconstruída como cascata de fatores; não atribui culpa coletiva nem elimina lacunas documentais.",
    ),
    "codex.confins.regente_natureza": FragmentPresentation(
        "Regente Fraturado",
        "A matéria observada e os registros pós-confronto descrevem uma manifestação composta de fragmentos de Cael Rhen, protocolos, registros e estados do Avesso. Não se trata de Cael vivo ou ressuscitado, e a evidência não afirma consciência própria nem reconstrói com certeza absoluta os minutos finais da Ruptura.",
    ),
    "codex.confins.protocolo_encerrado": FragmentPresentation(
        "Depois do Protocolo",
        "O protocolo impossível foi encerrado nesta trajetória. O Véu não foi curado, as Fraturas permanecem e o Avesso não foi destruído.",
    ),
    "codex.confins.dungeon.arquivo_retorno": FragmentPresentation(
        "Arquivo do Retorno",
        "A entrada descoberta abre caminho ao Arquivo do Retorno. O cabeçalho da equipe é registrado como evidência de acesso válido, sem revelar a reconstrução histórica completa.",
    ),
    "codex.confins.dungeon.registro_repetido": FragmentPresentation(
        "Registro Repetido",
        "Dois livros, páginas e placas preservam estados documentais repetidos. O registro descreve matéria e arquivo observáveis; não estabelece viagem no tempo controlável.",
    ),
    "codex.confins.dungeon.chegada_antes": FragmentPresentation(
        "O Que Chega Antes",
        "A vitória registra o comportamento observado do chefe e a chegada incongruente preservada no Arquivo. O Códice não o identifica como alma humana nem como testemunha onisciente.",
    ),
    "codex.fragment.confins.contradicoes.camara": FragmentPresentation(
        "Câmara das Contradições",
        "A entrada observada reúne registros e infraestrutura para comparar leituras incompatíveis. O acesso não resolve quais documentos devem prevalecer.",
    ),
    "codex.fragment.confins.contradicoes.ponto_controle": FragmentPresentation(
        "Ponto de Controle",
        "A placa documental B preserva uma leitura oficial distinta da placa A. A observação não escolhe uma verdade definitiva.",
    ),
    "codex.fragment.confins.contradicoes.mesa_ordens": FragmentPresentation(
        "Mesa das Ordens",
        "A mesa mantém ordens incompatíveis em circulação documental. A presença desses registros não explica sua divergência.",
    ),
    "codex.fragment.confins.contradicoes.duas_ordens": FragmentPresentation(
        "Duas Ordens",
        "O registro físico preserva lado a lado duas versões incompatíveis. Nenhuma leitura apaga a evidência da outra.",
    ),
    "codex.fragment.confins.contradicoes.testemunha": FragmentPresentation(
        "Testemunha Impossível",
        "O combate registra ações observadas da Testemunha Impossível e as Placas de Afirmação. O Bestiário descreve o encontro, sem tratá-la como profeta, deus ou fonte onisciente.",
    ),
    "explore.confins.no.rede_incompleta": FragmentPresentation(
        "Diagrama da Rede Incompleta",
        "O diagrama registra conexões e referências observáveis sem revelar a conclusão integral da Convergência.",
    ),
    "explore.confins.fraturas.corte_referencia": FragmentPresentation(
        "Corte de Referência Observável",
        "Um corte físico preserva uma referência local verificável para a definição de Fratura, sem explicar o Avesso por completo.",
    ),
    "explore.confins.fraturas.ficha_dupla": FragmentPresentation(
        "Ficha de Duas Posições",
        "A ficha registra duas posições observadas. O fragmento acrescenta evidência física ao Códice sem estabelecer uma causa além do que foi observado.",
    ),
    "explore.confins.estradas.memoria_fundacao": FragmentPresentation(
        "Memória de Fundação",
        "Uma evidência documental e material registra uma casa como presente e ausente. Este trecho acrescenta a observação sem concluir a missão secundária correspondente.",
    ),
    "mission.confins.s32.casa_presente_ausente": FragmentPresentation(
        "A Casa que Não Chegou",
        "Uma ficha registra a casa. Outra registra o terreno vazio. No lugar há um alicerce, "
        "gasto como se alguém tivesse morado ali. As duas fichas estão assinadas, e nenhuma "
        "das duas foi riscada.",
    ),
    "explore.confins.marcha.duas_balizas": FragmentPresentation(
        "Marcos Incompatíveis",
        "Duas balizas físicas da mesma estrada foram observadas em posições incompatíveis. O registro preserva a observação sem escolher qual marco está correto.",
    ),
    "explore.confins.marcha.caderno_marcha": FragmentPresentation(
        "Caderno de Ida e Volta",
        "O caderno registra duas leituras honestas da rota e funciona como adendo às evidências reunidas nos Confins.",
    ),
    "explore.confins.marcha.giz_apagado": FragmentPresentation(
        "Giz Apagado",
        "Marcas de giz apagadas foram observadas junto à estrada.",
    ),
    "codex.fragment.estrada.memoria_viajantes": FragmentPresentation(
        "Memória de viajantes",
        "Vestígios na estrada preservam a memória de viajantes que passaram por ali.",
    ),
    "codex.fragment.estrada.luzes_na_estrada": FragmentPresentation(
        "Luzes na estrada", "Luzes foram observadas ao longo da Estrada das Cinzas."
    ),
    "codex.altos.infraestrutura_sustentacao": FragmentPresentation(
        "Carga Observável",
        "Carga e escoras foram observadas; não há registro de autorização.",
    ),
    "codex.altos.turno_sem_fim": FragmentPresentation(
        "Turno sem Fim",
        "O registro elogia quem segurou o cabo além da hora. Não diz quem deveria ter vindo "
        "render o turno, nem por que não veio. A coragem foi verdadeira. A obrigação que a "
        "exigiu, também.",
    ),
    "codex.altos.reparo_redundante": FragmentPresentation(
        "Reparo Redundante",
        "O cabo rompido foi resolvido com um reparo moderno redundante; a reconstrução integral do sistema antigo não era necessária.",
    ),
    "codex.fragment.altos.autorizacao_que_nunca_veio": FragmentPresentation(
        "Autorização que Nunca Veio",
        "O selo identifica a última autorização válida. Duas ordens posteriores apenas mandavam aguardar, e a ponte não deve ser aberta pela missão.",
    ),
    "codex.altos.regencia_continuidade": FragmentPresentation(
        "Regência de Continuidade",
        "Os registros identificam uma autoridade emergencial chamada Regência de Continuidade. Sua cadeia integral de decisões permanece desconhecida.",
    ),
    "codex.altos.desvelados_origem": FragmentPresentation(
        "Origem dos Desvelados",
        "As fontes distinguem a oposição legítima à Regência da radicalização posterior de uma ala. As evidências disponíveis não autorizam atribuir a sabotagem da Âncora Central ao movimento como um todo nem confirmá-la como fato concluído.",
    ),
    "codex.fragment.altos.cartas_emergencia.civil": FragmentPresentation(
        "Carta civil — rota das Pontes",
        "Uma carta de gente comum, da rota das Pontes. Fala de quem esperava do outro lado, "
        "do barulho dos cabos à noite e do que levar se fosse preciso sair depressa. Os "
        "relatórios técnicos da mesma época não mencionam ninguém.",
    ),
    "codex.fragment.altos.cartas_emergencia.trabalhadores": FragmentPresentation(
        "Carta de trabalhadores — Pedreiras",
        "Uma carta escrita nas Pedreiras, por mãos de quem trabalhava nelas. Conta o serviço "
        "como ele era visto de baixo: o peso, a pressa e os nomes dos companheiros. É o lado "
        "que os registros técnicos deixaram de fora.",
    ),
    "codex.fragment.altos.cartas_emergencia.fora_arquivo": FragmentPresentation(
        "Carta preservada fora do arquivo oficial",
        "Carta civil preservada fora do arquivo oficial. Sua origem distinta não a torna automaticamente superior aos registros técnicos.",
    ),
    "codex.altos.dissidencia_sem_sabotagem": FragmentPresentation(
        "Dissidência sem Sabotagem",
        "Os três registros examinados documentam recusas sem sabotagem material; ao menos dois dos recusantes continuaram na manutenção civil. Isso não absolve integralmente todos os dissidentes e não desfaz a sabotagem corroborada em P30.",
    ),
    "codex.altos.ordem_que_restou": FragmentPresentation(
        "A Ordem que Restou",
        "Um protocolo antigo permanece em execução, embora já não tenha função civil válida no presente. O registro descreve fatos observados sem atribuir consciência ou intenção ao Custódio.",
    ),
    "codex.altos.convergencia_objetivo": FragmentPresentation(
        "Objetivo conhecido",
        "A Convergência buscava recalibrar a rede. Os registros documentam riscos tanto em prosseguir quanto em interromper; a probabilidade final de sucesso permanece desconhecida.",
    ),
    "codex.altos.sabotagem_ancora_central": FragmentPresentation(
        "Registro pós-combate",
        "O registro confirma que uma ala radicalizada dos Desvelados sabotou a Âncora Central durante o acoplamento. A evidência não atribui a ação ao movimento inteiro nem revela a cadeia completa da Ruptura.",
    ),
    "explore.altos.pedreiras.mapa_extracao": FragmentPresentation(
        "Mapa de Extração Recortado",
        "O Mapa de Extração Recortado foi registrado no Códice.",
    ),
    "explore.altos.pontes.livro_prioridades": FragmentPresentation(
        "Livro de Prioridades de Travessia",
        "Um livro registra a existência de prioridades de travessia. Seu conteúdo ainda não permite interpretar quais rotas foram priorizadas.",
    ),
    "explore.altos.escarpa.caderno_resgate_rasgado": FragmentPresentation(
        "Caderno de Resgate Rasgado",
        "Um Caderno de Resgate Rasgado foi encontrado e registrado no Códice.",
    ),
    "codex.fragment.bosque.estrutura_enterrada": FragmentPresentation(
        "Estrutura enterrada",
        "Vestígios de uma estrutura antiga foram encontrados sob o Bosque Calcinado.",
    ),
    "codex.fragment.bosque.caminho_ocidental": FragmentPresentation(
        "Caminho ocidental", "Um caminho a oeste foi registrado no Bosque Calcinado."
    ),
    "codex.fragment.ruinas.estruturas_guarda": FragmentPresentation(
        "Estruturas de guarda", "As Ruínas contêm estruturas de guarda em trechos mais profundos."
    ),
    "codex.fragment.ruinas.ocupacao_posterior": FragmentPresentation(
        "Ocupação posterior", "Há sinais de ocupação posterior nas Ruínas."
    ),
    "codex.fragment.ruinas.porta_do_poente": FragmentPresentation(
        "Porta do Poente", "A Porta do Poente é uma estrutura deliberadamente protegida."
    ),
    "codex.fragment.ruinas.simbolo_recorrente": FragmentPresentation(
        "Símbolo recorrente",
        "O mesmo desenho aparece em pedras que ninguém ergueu juntas: num canal, num umbral, "
        "no verso de uma laje. Quem o gravou sabia o que dizia. Quem o encontra hoje só sabe "
        "que ele se repete.",
    ),
    "codex.fragment.peregrinos.ruinas.trilha_termina": FragmentPresentation(
        "Fim da trilha",
        "A trilha dos Peregrinos deixa de formar uma estrada e vira apenas vestígio.",
    ),
    "codex.fragment.ruinas.peregrinos_passaram": FragmentPresentation(
        "Passagem dos Peregrinos",
        "Tiras de pano presas a um corrimão, riscos de carvão contando dias e pousos. Os "
        "Peregrinos passaram pelas Ruínas, e passaram mais de uma vez. O último conjunto de "
        "riscos aponta para dentro, e nenhum conta a volta.",
    ),
    "codex.fragment.crypt.entry": FragmentPresentation(
        "Entrada", "A Cripta do Ocaso foi descoberta sob a Charneca da Fuligem."
    ),
    "codex.fragment.crypt.layers": FragmentPresentation(
        "Camadas", "Os registros descrevem diferentes camadas de sepultamento."
    ),
    "codex.fragment.crypt.names": FragmentPresentation(
        "Nomes", "A Câmara dos Nomes preserva inscrições encontradas na Cripta."
    ),
    "codex.fragment.crypt.last_guardian": FragmentPresentation(
        "Último guardião", "Um guardião foi encontrado nas profundezas da Cripta."
    ),
    "codex.fragment.crypt.sem_nome": FragmentPresentation(
        "Os Sem-Nome",
        "O nome foi registrado, mas a identidade anterior do Chefe permanece desconhecida.",
    ),
    "codex.fragment.galleries.entry": FragmentPresentation(
        "Entrada", "As Galerias do Vigia foram descobertas."
    ),
    "codex.fragment.galleries.defense_network": FragmentPresentation(
        "Rede de defesa", "Uma rede de defesa foi registrada nas Galerias."
    ),
    "codex.fragment.galleries.containment": FragmentPresentation(
        "Câmara de Contenção", "Uma Câmara de Contenção foi registrada nas Galerias."
    ),
    "codex.fragment.galleries.first_seal": FragmentPresentation(
        "Primeiro Selo", "O Primeiro Selo foi registrado após sua descoberta."
    ),
    "codex.fragment.galleries.orders_remain": FragmentPresentation(
        "Ordens que Permanecem", "Fragmentos registram ordens que permanecem."
    ),
    "codex.fragment.fosso.entry": FragmentPresentation(
        "Entrada", "O Fosso das Raízes foi explorado sob a Mata Suspensa."
    ),
    "codex.fragment.fosso.cordas_sob_a_mata": FragmentPresentation(
        "Cordas sob a Mata",
        "Troncos, passarelas e raízes atravessam o vazio nas profundezas sob a Mata.",
    ),
    "codex.fragment.fosso.nos_pulsantes": FragmentPresentation(
        "Nós Pulsantes",
        "Nós ativos alteram a barreira recebida pela Casca Errante no Coração do Emaranhado.",
    ),
    "codex.fragment.fosso.aquilo_que_pende": FragmentPresentation(
        "Aquilo que Pende",
        "Uma criatura ocupa as profundezas e usa raízes e cordas para se sustentar.",
    ),
    "codex.fragment.fosso.profundezas_suspensas": FragmentPresentation(
        "Profundezas Suspensas",
        "Os registros do Fosso descrevem estruturas e raízes que atravessam o vazio sob a Mata.",
    ),
    "codex.fragment.sanctuary.entry": FragmentPresentation(
        "Entrada", "O Santuário do Nó Antigo foi descoberto sob o Claustro das Raízes."
    ),
    "codex.fragment.sanctuary.chamber": FragmentPresentation(
        "Câmara das Quatro Raízes",
        "Quatro raízes atravessam a câmara e sustentam a presença do Prelado Enraizado.",
    ),
    "codex.fragment.sanctuary.protocols": FragmentPresentation(
        "Protocolos Sepultados",
        "Registros do Santuário descrevem protocolos preservados sob as raízes.",
    ),
    "codex.fragment.sanctuary.radicular_seals": FragmentPresentation(
        "Selos Radiculares",
        "Três selos foram ativados na câmara do Guardião e alteraram a proteção recebida por ele.",
    ),
    "codex.fragment.sanctuary.guardian": FragmentPresentation(
        "Guardião do Nó Antigo",
        "Um guardião protege a câmara mais profunda do Santuário.",
    ),
    "codex.fragment.sanctuary.ancient_knot": FragmentPresentation(
        "O Nó Antigo",
        "Os registros do Santuário ampliam a evidência de ligação entre estruturas antigas; "
        "sua função permanece desconhecida.",
    ),
    "codex.fragment.sanctuary.interlinked_structures": FragmentPresentation(
        "Estruturas Interligadas",
        "Os registros do Santuário ampliam a evidência de ligação entre estruturas antigas; "
        "sua função permanece desconhecida.",
    ),
    "codex.fragment.antigos_asterianos.outras_ancoras_existiram": FragmentPresentation(
        "Outras estruturas", "Registros indicam que outras estruturas chamadas Âncoras existiram."
    ),
    "codex.fragment.ancora_do_poente.nome_registrado": FragmentPresentation(
        "Nome registrado", "Esta estrutura é chamada Âncora do Poente."
    ),
    "codex.fragment.ancora_do_poente.protegida_pelo_vigia": FragmentPresentation(
        "Proteção", "O Vigia Partido protegia a estrutura."
    ),
    "codex.fragment.ancora_do_poente.outras_ancoras": FragmentPresentation(
        "Outras Âncoras", "Registros indicam que outras Âncoras existiram."
    ),
    "codex.fragment.nareth.p13.routes_initial": FragmentPresentation(
        "Rotas iniciais",
        "Uma rota de viajantes liga as Campinas ao Posto. No meio dela, dois marcos apontam "
        "para lados diferentes. Os dois estão firmes, os dois foram bem assentados, e quem "
        "vive ali prefere perguntar a quem acabou de chegar.",
    ),
    "codex.fragment.nareth.s13.references": FragmentPresentation(
        "Referências verificadas",
        "Duas referências de passagem continuam úteis; a terceira não é confiável.",
    ),
    "codex.fragment.nareth.campinas.meridian_marker": FragmentPresentation(
        "Marco do Primeiro Meridiano",
        "A antiga estrada usava referências repetidas em intervalos regulares.",
    ),
    "codex.fragment.nareth.campinas.divergent_measures": FragmentPresentation(
        "Duas medidas para a mesma estrada",
        "Dois marcos que deveriam apontar a mesma rota divergem; "
        "sua função permanece desconhecida.",
    ),
    "codex.fragment.nareth.canais.entry": FragmentPresentation(
        "Canais Secos",
        "Os Canais Secos levavam água e também direção: pinos de bronze no leito marcavam o "
        "rumo para quem viajava ao lado. A água foi embora. Os pinos continuam lá, e ainda "
        "há quem caminhe por eles.",
    ),
    "codex.fragment.nareth.canais.brazier": FragmentPresentation(
        "Canal Alto", "O Braseiro do Canal Alto foi descoberto e registrado permanentemente."
    ),
    "codex.fragment.nareth.canais.measurement_gate": FragmentPresentation(
        "Comporta sem água", "Marcas de medição permanecem junto à comporta seca."
    ),
    "codex.fragment.nareth.canais.p14_plate": FragmentPresentation(
        "Placa de medição", "A placa de P14 registra termos de referência, desvio e estabilidade."
    ),
    "codex.fragment.nareth.canais.s14_route": FragmentPresentation(
        "Passagem estável", "A rota de suprimentos pelos Canais foi marcada como a mais estável."
    ),
    "codex.fragment.nareth.galerias.entry": FragmentPresentation(
        "Entrada", "Uma entrada das Galerias do Meridiano foi descoberta sob os Canais."
    ),
    "codex.fragment.nareth.galerias.circular_junction": FragmentPresentation(
        "Junção Circular", "A junção circular foi registrada durante a travessia das galerias."
    ),
    "codex.fragment.nareth.galerias.service_circuits": FragmentPresentation(
        "Circuitos de Serviço", "Balizas de serviço marcavam o circuito interno das galerias."
    ),
    "codex.fragment.nareth.galerias.returning_boss": FragmentPresentation(
        "O Que Retorna", "O encontro central foi registrado sem atribuir função além do observado."
    ),
    "codex.fragment.nareth.galerias.return_markers": FragmentPresentation(
        "Marcos de Retorno", "Marcos foram ativados durante a mudança de fase do encontro."
    ),
    "codex.fragment.nareth.galerias.return_resolved": FragmentPresentation(
        "Retorno ao Marco", "A resolução dos marcos restantes foi observada no encontro."
    ),
    "codex.fragment.nareth.observatory.recalibration_room": FragmentPresentation(
        "Sala de Recalibração", "Balizas de calibração estavam presentes na sala."
    ),
    "codex.fragment.nareth.observatory.calibration_axes": FragmentPresentation(
        "Eixos de Calibração", "Três Eixos de Calibração foram ativados durante o encontro."
    ),
    "codex.fragment.nareth.observatory.reference_guardian": FragmentPresentation(
        "Guardião da Referência", "O Guardião da Referência foi observado no encontro final."
    ),
    "codex.fragment.nareth.observatory.submerged_references": FragmentPresentation(
        "Referências Afundadas", "As referências afundadas foram registradas após a conclusão."
    ),
    "codex.fragment.nareth.campos.entry": FragmentPresentation(
        "Campos Invertidos", "O Local foi alcançado para comparar referências e distâncias."
    ),
    "codex.fragment.nareth.campos.brazier": FragmentPresentation(
        "Linha Quebrada", "O Braseiro da Linha Quebrada foi descoberto e registrado permanentemente."
    ),
    "codex.fragment.nareth.campos.line_does_not_close": FragmentPresentation(
        "Linha que Não Fecha", "A discrepância persiste sem identificar sua causa."
    ),
    "codex.fragment.nareth.campos.p15_records": FragmentPresentation(
        "Registros incompatíveis", "Registros históricos também divergiam após a Ruptura."
    ),
    "codex.fragment.nareth.campos.s15_routes": FragmentPresentation(
        "Rotas de retorno", "Os viajantes foram encontrados sem evidência de desaparecimento temporal ou duplicação."
    ),
    "codex.fragment.nareth.observatory.entry": FragmentPresentation(
        "Observatório do Eixo",
        "No alto do Observatório do Eixo há uma plataforma feita para alinhar, cercada de "
        "instrumentos mecânicos, sem nada neles que não seja peso, engrenagem e paciência. "
        "Alguém precisava muito saber para onde ficava cada coisa.",
    ),
    "codex.fragment.nareth.observatory.brazier": FragmentPresentation(
        "Braseiro do Eixo", "O Braseiro do Eixo foi descoberto e registrado permanentemente."
    ),
    "codex.fragment.nareth.observatory.submerged_entry": FragmentPresentation(
        "Entrada", "A entrada do Observatório Afundado foi registrada como descoberta."
    ),
    "codex.fragment.nareth.observatory.off_center_plumb": FragmentPresentation(
        "Prumo fora do centro", "A leitura do prumo não coincide com o centro esperado."
    ),
    "codex.fragment.nareth.observatory.p16_protocol": FragmentPresentation(
        "Registro analógico", "O registro usa repetidamente termos de referência, desvio e estabilidade."
    ),
    "codex.fragment.nareth.observatory.s16_cartography": FragmentPresentation(
        "Cartografia do Erro", "O mapa atual registra diferenças entre a cartografia antiga e o percurso observado."
    ),
    "codex.fragment.nareth.observatory.s17_plumb_protocol": FragmentPresentation(
        "Leitura de prumo", "Uma ala cedida preserva referências geométricas e uma peça de calibração sem valor econômico."
    ),
    "codex.fragment.nareth.observatory.p17_anchor_custody": FragmentPresentation(
        "Custódia das Âncoras", "Um registro institucional associa a custódia das Âncoras ao monitoramento da estabilidade regional."
    ),
    "codex.fragment.nareth.chamber.incomplete_stability_record": FragmentPresentation(
        "Registro técnico incompleto", "O registro relaciona as Âncoras à estabilização do Véu, mas permanece incompleto."
    ),
    "codex.fragment.nareth.chamber.archon_identified": FragmentPresentation(
        "Arconte", "O custódio é identificado como Arconte técnico-administrativo."
    ),
    "codex.fragment.nareth.chamber.anchors_stabilized_veil": FragmentPresentation(
        "Estabilidade do Véu", "As Âncoras estabilizavam o Véu na região."
    ),
    "codex.fragment.nareth.chamber.regional_measurement": FragmentPresentation(
        "Medição regional", "Nareth media e comparava referências para cumprir essa função regional."
    ),
    "codex.fragment.nareth.chamber.continuity_crimson_direction": FragmentPresentation(
        "Continuidade logística", "Registros apontam uma direção logística para as Várzeas Carmesins."
    ),
    "codex.fragment.nareth.routes.s18_modern_route": FragmentPresentation(
        "Os Caminhos que Não Coincidem", "Uma rota moderna foi traçada usando pontos verificados, sem resolver a causa das discrepâncias."
    ),
    "codex.fragment.nareth.routes.s18_verified_points": FragmentPresentation(
        "Pontos verificados", "A rota registrada parte de referências verificadas nos diferentes Locais de Nareth."
    ),
    "codex.fragment.vales.routes.garganta_vigilia": FragmentPresentation(
        "Rota da Garganta à Vigília",
        "A rota conhecida liga a Garganta dos Laços à Vigília do Vale.",
    ),
    "codex.fragment.vales.routes.s7_marker_shift": FragmentPresentation(
        "Marcações deslocadas",
        "Os marcos dos Vales mudam de lugar. Não é engano nem má-fé: a raiz cresce por "
        "baixo, ergue a pedra e a leva um pouco por estação. Quem segue o marco sem olhar o "
        "chão acaba diante do paredão.",
    ),
    "codex.fragment.mata.entrada_registrada": FragmentPresentation(
        "Entrada", "A Mata Suspensa foi alcançada pela rota aberta durante a missão."
    ),
    "codex.fragment.mata.raizes_sob_a_pedra": FragmentPresentation(
        "Raízes sob a pedra",
        "Raízes de árvores diferentes, distantes entre si, tomam a mesma direção debaixo da "
        "pedra. Seguem linhas mais velhas que a mata. Crescimento ao acaso não faz curva no "
        "mesmo ponto.",
    ),
    "codex.fragment.mata.rotas_adaptadas": FragmentPresentation(
        "Passagens adaptadas",
        "Na Mata Suspensa, passarela não é obra terminada. Quando a raiz avança, as famílias "
        "soltam as tábuas e remontam o caminho ao lado. O traçado antigo fica à vista, e as "
        "crianças aprendem os dois.",
    ),
    "codex.fragment.vales.routes.s8_alternate_passage": FragmentPresentation(
        "Rota alternativa",
        "Uma rota alternativa foi marcada após a passagem de suprimentos ser reorganizada.",
    ),
    "codex.fragment.baixios.entry_recorded": FragmentPresentation(
        "Baixios Enredados",
        "O fundo úmido dos Vales reúne água escura, turfa, raízes densas e caminhos sufocados.",
    ),
    "codex.fragment.iven.regional_register": FragmentPresentation(
        "Iven Raal",
        "Iven Raal registra os Vales e investiga as estruturas antigas.",
    ),
    "codex.fragment.no_antigo.translation_hypothesis": FragmentPresentation(
        "Inscrição danificada",
        "Um termo pode significar nó, junção ou ponto de ligação; "
        "a leitura permanece uma hipótese documental.",
    ),
    "codex.fragment.claustro.entry_recorded": FragmentPresentation(
        "Entrada do Claustro",
        "O Claustro das Raízes foi alcançado seguindo os marcos dos Baixios.",
    ),
    "codex.fragment.claustro.structures_linked": FragmentPresentation(
        "Estruturas interligadas",
        "Estruturas encontradas em diferentes Regiões não eram completamente isoladas; "
        "os registros apontam alguma forma de ligação entre pontos.",
    ),
    "codex.fragment.no_antigo.network_relation": FragmentPresentation(
        "Relação entre pontos",
        "Inscrições preservadas indicam organização ou ligação entre diferentes pontos; "
        "a função da rede permanece desconhecida.",
    ),
    "codex.fragment.no_antigo.entrada_santuario_descoberta": FragmentPresentation(
        "Entrada descoberta",
        "A entrada do Santuário do Nó Antigo foi descoberta no Claustro das Raízes.",
    ),
    "codex.fragment.vigia.rotinas_que_permanecem": FragmentPresentation(
        "Rotinas que Permanecem",
        "Atravessados por raízes e já sem forma de gente, alguns Vigias ainda fazem a ronda. "
        "Param onde havia um portão, esperam o tempo de uma resposta e seguem. O corpo "
        "esqueceu quase tudo, menos o turno.",
    ),
    "codex.fragment.berco.access_opened": FragmentPresentation(
        "Acesso aberto",
        "O acesso ao Berço da Matriarca foi aberto a partir do Claustro das Raízes.",
    ),
    "codex.fragment.berco.matriarca_antiga_viva": FragmentPresentation(
        "A Matriarca",
        "A Matriarca é uma criatura viva antiga que se integrou progressivamente à rede "
        "de raízes; ela não era a origem completa do fenômeno.",
    ),
    "codex.fragment.vales.network_and_matriarch": FragmentPresentation(
        "Convergência das raízes",
        "A estrutura asteriana é mais antiga que o crescimento atual. A Matriarca não "
        "construiu aquilo que existe sob os Vales. Quase todas as raízes anormais "
        "convergem para a área onde ela está.",
    ),
    "codex.fragment.vales.pulsacao_estrutura_ativa": FragmentPresentation(
        "Pulsação sob a Pedra",
        "Após a queda da Matriarca, a estrutura antiga continua ativa. A correlação entre "
        "a estrutura e o crescimento anormal está registrada, mas a causalidade final "
        "permanece sem explicação.",
    ),
    "codex.fragment.vales.pos_vitoria": FragmentPresentation(
        "Após a Matriarca",
        "Após sua morte, as raízes pararam de reagir agressivamente. A estrutura asteriana "
        "sob o Berço permaneceu ativa. A correlação com o crescimento anormal é comprovada, "
        "mas a causalidade final não foi explicada.",
    ),
    "codex.fragment.vales.continuidade_nareth": FragmentPresentation(
        "Indício de continuidade",
        "Registros apontam indícios de continuidade da antiga rede em direção às Planícies "
        "de Nareth.",
    ),
    "codex.fragment.mata.casca_camadas_externas": FragmentPresentation(
        "Camada externa",
        "A camada externa da Casca Errante possui propriedades próximas de matéria vegetal; "
        "sua origem permanece desconhecida.",
    ),
    "codex.fragment.camara_do_poente.estrutura_chamada_ancora": FragmentPresentation(
        "Estrutura central", "A estrutura central recebeu o nome Âncora do Poente."
    ),
    "codex.fragment.ruinas_do_vigia.vigia_protegia_estrutura": FragmentPresentation(
        "Proteção do Vigia", "O Vigia Partido protegia a estrutura central."
    ),
    "codex.fragment.vales.nomes.registro_s10": FragmentPresentation(
        "Registro recuperado",
        "O registro de S10 confirma que um explorador retornou vivo; "
        "outra pessoa permanece desaparecida.",
    ),
    "codex.fragment.vales.nomes.registro_final": FragmentPresentation(
        "Último registro legível",
        "Marcas de passagem, um objeto pessoal e o último registro legível foram preservados. "
        "O encontro com um Peregrino Enredado não permitiu identificar sua origem.",
    ),
    "codex.fragment.vales.nomes.registro_vigilia": FragmentPresentation(
        "Nomes preservados",
        "A Vigília mantém um registro permanente dos desaparecidos. "
        "Alguns destinos são prováveis; outros permanecem sem resposta.",
    ),
    "codex.fragment.varzeas.p19.rotas_initial": FragmentPresentation(
        "Rotas iniciais",
        "Entre os Diques Rubros e o Porto da Salmoura existe um caminho seguro, e ele não "
        "está em mapa nenhum. Está nas fitas que os viajantes amarram nas estacas, trocadas "
        "sempre que o fundo muda.",
    ),
    "codex.fragment.varzeas.diques.comporta_primeiro_dique": FragmentPresentation(
        "Comporta do Primeiro Dique",
        "Marcas de manutenção e níveis de água foram observados numa comporta parcialmente funcional.",
    ),
    "codex.fragment.varzeas.figure.sera_morn": FragmentPresentation(
        "Coordenação civil",
        "Sera Morn cuida dos diques e das rotas. O nome dela aparece no quadro de turnos "
        "como qualquer outro, com comporta, chave e horário. Nas Várzeas, é assim que se "
        "confia em alguém: pela comporta que essa pessoa não deixou de fechar.",
    ),
    "codex.fragment.varzeas.brejos.braseiro_juncos_baixos": FragmentPresentation(
        "Braseiro dos Juncos Baixos",
        "O Braseiro dos Juncos Baixos foi descoberto entre as passarelas alagadas.",
    ),
    "codex.fragment.varzeas.brejos.entrada_enfermaria_afundada": FragmentPresentation(
        "Entrada sob a lama",
        "Uma entrada da Enfermaria Afundada foi descoberta; seu interior ainda não foi explorado.",
    ),
    "codex.fragment.varzeas.brejos.pulso_de_pressao": FragmentPresentation(
        "Pulso de pressão",
        "A pressão sob a turfa coincide com pequenas elevações periódicas da água, sem determinar a origem do fenômeno.",
    ),
    "codex.fragment.varzeas.p20.pulso_sob_a_lama": FragmentPresentation(
        "Interpretação de Sera",
        "O brejo sobe e desce num ritmo que se pode medir com uma tigela de água. Há "
        "pressão, há atividade biológica e há infraestrutura antiga enterrada, tudo sob a "
        "mesma lama. O que marca o compasso, ninguém sabe dizer.",
    ),
    "codex.fragment.varzeas.hortos.braseiro_horto_seco": FragmentPresentation(
        "Braseiro do Horto Seco",
        "O Braseiro do Horto Seco foi descoberto entre os antigos canais de cultivo.",
    ),
    "codex.fragment.varzeas.hortos.estufa_technical": FragmentPresentation(
        "Estufa de cultivo técnico",
        "A estufa preserva estruturas de cultivo técnico antigo; nenhuma função terapêutica foi associada ainda.",
    ),
    "codex.fragment.varzeas.hortos.estufa_therapeutic": FragmentPresentation(
        "Função terapêutica",
        "Após o registro inicial de P21, os cultivos dos Hortos podem ser relacionados a suporte e recuperação dentro do Projeto Hemaris.",
    ),
    "codex.fragment.varzeas.hortos.canteiro_dupla_funcao": FragmentPresentation(
        "Canteiro de Dupla Função",
        "Um canteiro combina funções distintas de cultivo e suporte, sem esclarecer estágios posteriores do projeto.",
    ),
    "codex.fragment.varzeas.figure.ilyan_korr": FragmentPresentation(
        "Registro de Ilyan Korr",
        "Ilyan Korr recebeu os registros técnicos dos Hortos e validou a leitura inicial da placa.",
    ),
    "codex.fragment.varzeas.p21.projeto_hemaris_registro_inicial": FragmentPresentation(
        "Placa técnica dos Hortos",
        "Uma placa relaciona cultivo e recuperação ao Projeto Hemaris. O registro comprova uma finalidade terapêutica/biológica inicial, sem esclarecer a operação completa do projeto.",
    ),
    "codex.fragment.varzeas.galerias.braseiro_valvulas": FragmentPresentation(
        "Braseiro das Válvulas",
        "O Braseiro das Válvulas foi registrado junto aos reservatórios das Galerias de Transferência.",
    ),
    "codex.fragment.varzeas.galerias.entrada_cisterna": FragmentPresentation(
        "Entrada da Cisterna",
        "Uma entrada da Cisterna de Transferência foi registrada; sua descoberta não significa que o interior foi explorado.",
    ),
    "codex.fragment.varzeas.galerias.linha_retorno": FragmentPresentation(
        "Linha de Retorno",
        "Uma linha de retorno foi identificada entre os reservatórios, sem determinar por si só todo o funcionamento do sistema.",
    ),
    "codex.fragment.varzeas.p22.transferencia": FragmentPresentation(
        "Registro técnico das Galerias",
        "O termo Transferência aparece como função técnica. Os registros indicam que recursos biológicos externos podiam sustentar organismos em colapso, sem estabelecer a extensão da coerção ou os protocolos posteriores.",
    ),
    "codex.fragment.varzeas.s22.protocolos_sem_paciente": FragmentPresentation(
        "Rotinas sem paciente válido",
        "As rotinas observadas continuavam preparando tratamento sem paciente válido. O registro descreve a ausência de contexto humano adequado sem estabelecer a origem ou o desfecho desses protocolos.",
    ),
    "codex.fragment.varzeas.enfermaria.afundada": FragmentPresentation(
        "Ala de triagem submersa",
        "A Enfermaria Afundada continha salas de triagem, retenção e persistência. As rotinas e equipamentos mostram manutenção clínica repetida, sem identificar responsáveis políticos.",
    ),
    "codex.fragment.varzeas.enfermaria.rotinas_de_suporte": FragmentPresentation(
        "Rotinas de suporte",
        "Registros da Enfermaria descrevem procedimentos de suporte que continuavam depois que o contexto de atendimento se perdeu.",
    ),
    "codex.fragment.varzeas.cisterna.transferencia": FragmentPresentation(
        "Canais da Cisterna",
        "A Cisterna armazenava e redistribuía recursos biológicos por linhas técnicas. O nome funcional não implica transferência espiritual ou necromancia.",
    ),
    "codex.fragment.varzeas.cisterna.linhas_ativas": FragmentPresentation(
        "Linhas ativas",
        "As linhas ainda mantinham estados de fluxo e contenção. A observação não determina por si só quem operava os protocolos.",
    ),
    "codex.fragment.varzeas.s23.protocolos_emergencia": FragmentPresentation(
        "Registros de emergência",
        "Marcações de emergência aparecem em linhas de transferência abertas fora do contexto normal. Os limites registrados foram reduzidos progressivamente; os documentos aqui reunidos ainda não identificam responsáveis políticos nem a cadeia integral dos acontecimentos.",
    ),
    "codex.fragment.varzeas.p23.custos_emergencia": FragmentPresentation(
        "Custos da emergência",
        "Os registros recompõem Restituição, Persistência, Transferência e Emergência. As práticas de emergência admitiram coerção e o uso de vida externa como recurso.",
    ),
    "codex.fragment.varzeas.p23.origem_ancestral": FragmentPresentation(
        "Alterações herdadas",
        "Evidências indicam alterações estáveis transmitidas por descendência em populações sobreviventes e sua contribuição aos ancestrais dos Hemários modernos. Hemários modernos não são experimentos, monstros, doença nem portadores de culpa coletiva; essa história não é prova de vampirismo.",
    ),
    "codex.fragment.varzeas.p24.queda_operacional_matriz_rubra": FragmentPresentation(
        "Estado pós-Ruptura",
        "A Matriz Rubra era um sistema biológico central de regulação do Projeto "
        "Hemaris e continuou operando após a Ruptura. Os registros descrevem a "
        "sequência de protocolos e o uso de recursos biológicos externos, sem "
        "identificar responsáveis políticos nem explicar a cadeia completa da Ruptura.",
    ),
    "codex.fragment.varzeas.s24.quarentena_sem_supervisao": FragmentPresentation(
        "Registro do posto lacrado",
        "Os registros indicam contenção biológica histórica, não punição moral. "
        "A observação não atribui culpa a Hemários modernos nem os trata como doença.",
    ),
}


CODEX_FRAGMENTS.update(
    {
        item.fragment_id: FragmentPresentation(item.title, item.text)
        for item in chronicle_codex.FRAGMENTS
    }
)
# O Despertar dos Flagelos (espec. final §16): o texto aprovado de cada entrada.
CODEX_FRAGMENTS.update(
    {item.fragment_id: FragmentPresentation(item.title, item.text) for item in flagelo_lore.ALL_CODEX}
)


@dataclass(frozen=True, slots=True)
class AchievementPresentation:
    achievement_id: str
    name: str
    category: str
    description: str
    reward: str | None = None
    player_facing: bool = True
    hidden: bool = False
    # MD Feitos: Feitos não têm Raridade nem emoji próprio (o emoji é o da categoria).
    # A Origem só aparece quando a Fonte a define.
    origin: str | None = None


# Parte IV §6: Exploração, Combate, Guilda, Arena e Eventos; por decisão do autor de
# 2026-11-27, as demais categorias do GDD §33.3 continuam, no mesmo padrão visual.
# PvP aparece como Arena.
ACHIEVEMENT_CATEGORIES = (
    ("exploration", "🧭 Exploração"),
    ("combat", "⚔️ Combate"),
    ("guild", "🏰 Guilda"),
    ("pvp", "🏟️ Arena"),
    ("events", "🌌 Eventos"),
    ("pve", "⛓️ PvE"),
    ("professions", "⚒️ Ofícios"),
    ("chronicles", "📖 Crônicas"),
    ("bestiary", "🐾 Bestiário"),
    ("secrets", "👁️ Segredos"),
)
# Narração de cada categoria (Fase C1 §10.2).
ACHIEVEMENT_CATEGORY_DESCRIPTIONS = {
    "exploration": (
        "Cada terra nova cobra um preço para ser atravessada. Estes Feitos lembram os "
        "caminhos que você abriu."
    ),
    "combat": (
        "Alguns inimigos não caem duas vezes. Estes Feitos guardam as lutas que deixaram "
        "marca."
    ),
    "guild": (
        "Ninguém sobrevive sozinho por muito tempo. Estes Feitos lembram o que você "
        "construiu ao lado dos seus."
    ),
    "pvp": (
        "Na arena, o adversário também sangra e também aprende. Estes Feitos guardam as "
        "vitórias contra outros aventureiros."
    ),
    "events": (
        "Há noites em que o mundo inteiro estremece. Estes Feitos lembram onde você "
        "estava quando isso aconteceu."
    ),
    "pve": (
        "Masmorras guardam o que a superfície esqueceu. Estes Feitos lembram quem desceu "
        "e voltou."
    ),
    "professions": (
        "Nem toda conquista se faz com a lâmina. Estes Feitos guardam o trabalho das suas"
        " mãos."
    ),
    "chronicles": (
        "A história de Asterion ainda está sendo escrita. Estes Feitos lembram as páginas"
        " em que você esteve."
    ),
    "bestiary": (
        "Conhecer a fera é metade da caçada. Estes Feitos registram o que você aprendeu "
        "sobre as criaturas."
    ),
    "secrets": (
        "Algumas verdades só aparecem para quem insiste. Estes Feitos guardam o que "
        "estava escondido."
    ),
}
ACHIEVEMENTS = (
    AchievementPresentation(
        "feat.tdo.cinzas_na_estrada", "Cinzas na Estrada", "exploration",
        "Você atravessou a estrada em meio às cinzas, enfrentou o que surgiu entre as "
        "ruínas e encontrou o primeiro caminho para seguir adiante.",
        origin="Prólogo",
    ),
    AchievementPresentation(
        "feat.tdo.andarilho_das_cinzas", "Andarilho das Cinzas", "exploration",
        "Você atravessou os caminhos do Ocaso, deixou para trás as primeiras cinzas da "
        "jornada e provou que consegue seguir adiante mesmo quando o caminho ainda não "
        "revela onde termina.",
        "Título · Andarilho das Cinzas", origin="Prólogo",
    ),
    AchievementPresentation(
        "feat.tdo.sob_a_superficie", "Sob a Superfície", "secrets",
        "Descobriu as profundezas das Terras do Ocaso.",
        hidden=True,
    ),
    AchievementPresentation(
        "feat.tdo.a_ultima_guarda", "A Última Guarda", "combat",
        "Derrotou o Vigia Partido pela primeira vez.",
        "Título · Vigia das Cinzas",
    ),
    AchievementPresentation(
        "feat.tdo.silencio_entre_os_nomes", "Silêncio entre os Nomes", "pve",
        "Concluiu a Cripta do Ocaso pela primeira vez.",
    ),
    AchievementPresentation(
        "feat.tdo.a_ordem_interrompida", "A Ordem Interrompida", "pve",
        "Concluiu as Galerias do Vigia pela primeira vez.",
    ),
    AchievementPresentation(
        "feat.tdo.cinzas_fraturadas", "Cinzas Fraturadas", "pve",
        "Concluiu a Cripta e as Galerias 10 vezes cada.",
        "Moldura · Pedra Fraturada",
    ),
    AchievementPresentation(
        "feat.tdo.cacador_do_ocaso", "Caçador do Ocaso", "bestiary",
        "Dominou o conhecimento das criaturas-base das Terras do Ocaso.",
        "Título · Caçador do Ocaso",
    ),
    AchievementPresentation(
        "feat.tdo.entre_aquilo_que_caca", "Entre Aquilo que Caça", "secrets",
        "Dominou criaturas e descobriu as Variantes regionais.",
        "Aparência · Errante das Cinzas", hidden=True,
    ),
    AchievementPresentation(
        "feat.tdo.testemunha_dos_guardioes", "Testemunha dos Guardiões", "bestiary",
        "Estudou os guardiões conhecidos das Terras do Ocaso.",
    ),
    AchievementPresentation(
        "feat.tdo.nomes_sob_a_cinza",
        "Nomes sob a Cinza",
        "secrets",
        "Concluiu as três Missões Secundárias das Terras do Ocaso.",
        "Título · Nome Apagado",
        hidden=True,
    ),
    AchievementPresentation(
        "feat.tdo.a_ordem_ainda_permanece",
        "A Ordem Ainda Permanece",
        "secrets",
        "Concluiu o Ato 1 da história e as Galerias do Vigia.",
        "Moldura · Vigília Antiga",
        hidden=True,
    ),
    AchievementPresentation(
        "feat.tdo.terras_do_ocaso",
        "Terras do Ocaso",
        "exploration",
        "Concluiu o Ato 1 da história.",
        "Moldura · Ocaso",
    ),
    AchievementPresentation(
        "feat.nareth.primeiro_meridiano", "Primeiro Meridiano", "exploration",
        "Concluiu Linhas no Horizonte (P13).",
    ),
    AchievementPresentation(
        "feat.nareth.andarilho_de_nareth",
        "Andarilho de Nareth",
        "exploration",
        "Concluiu A Vila Apagada, no Ato 3 da história.",
        "Título · Andarilho de Nareth",
    ),
    AchievementPresentation(
        "feat.nareth.sob_o_mesmo_eixo", "Sob o Mesmo Eixo", "secrets",
        "Descobriu as Galerias do Meridiano e o Observatório Afundado.", hidden=True,
    ),
    AchievementPresentation(
        "feat.nareth.a_camara_se_cala", "A Câmara se Cala", "combat",
        "Derrotou o Arconte Invertido pela primeira vez.",
        "Título · Sobrevivente do Eixo",
    ),
    AchievementPresentation(
        "feat.nareth.o_que_retorna", "O Que Retorna", "pve",
        "Concluiu as Galerias do Meridiano pela primeira vez.",
    ),
    AchievementPresentation(
        "feat.nareth.referencia_afundada", "Referência Afundada", "pve",
        "Concluiu o Observatório Afundado pela primeira vez.",
    ),
    AchievementPresentation(
        "feat.nareth.eixos_fraturados", "Eixos Fraturados", "pve",
        "Concluiu as duas Masmorras de Nareth 10 vezes cada.",
        "Moldura · Eixo Fraturado",
    ),
    AchievementPresentation(
        "feat.nareth.cacador_de_nareth", "Caçador de Nareth", "bestiary",
        "Dominou as nove criaturas-base de Nareth.", "Título · Caçador de Nareth",
    ),
    AchievementPresentation(
        "feat.nareth.horizonte_sem_norte", "Horizonte sem Norte", "secrets",
        "Dominou as criaturas de Nareth e descobriu cinco tipos de Variante.",
        "Aparência · Sobrevivente de Nareth", hidden=True,
    ),
    AchievementPresentation(
        "feat.nareth.a_medida_que_permanece", "A Medida que Permanece", "bestiary",
        "Estudou os cinco guardiões e referências regionais publicados.",
    ),
    AchievementPresentation(
        "feat.nareth.os_caminhos_que_nao_coincidem",
        "Os Caminhos que Não Coincidem",
        "secrets",
        "Concluiu as três Missões Secundárias de Nareth.",
        "Título · Sem Norte",
        hidden=True,
    ),
    AchievementPresentation(
        "feat.nareth.a_rede_mede_ainda",
        "A Rede Mede Ainda",
        "secrets",
        "Concluiu o Ato 3 da história e o Observatório Afundado.",
        "Moldura · Meridiano Antigo",
        hidden=True,
    ),
    AchievementPresentation(
        "feat.nareth.planicies_de_nareth",
        "Planícies de Nareth",
        "exploration",
        "Concluiu o Ato 3 da história.",
        "Moldura · Planícies de Nareth",
    ),
    AchievementPresentation(
        "feat.vde.o_berco_silencia", "O Berço Silencia", "combat",
        "Derrotou a Matriarca das Raízes pela primeira vez.",
        "Título · Sobrevivente do Berço",
    ),
    AchievementPresentation(
        "feat.vde.aquilo_que_pende",
        "Aquilo que Pende",
        "pve",
        "Concluiu o Fosso das Raízes pela primeira vez.",
    ),
    AchievementPresentation(
        "feat.vde.sob_as_raizes", "Sob as Raízes", "secrets",
        "Descobriu o Fosso das Raízes e o Santuário do Nó Antigo.", hidden=True,
    ),
    AchievementPresentation(
        "feat.vde.o_no_antigo", "O Nó Antigo", "pve",
        "Concluiu o Santuário do Nó Antigo pela primeira vez.",
    ),
    AchievementPresentation(
        "feat.vde.raizes_fraturadas", "Raízes Fraturadas", "pve",
        "Concluiu o Fosso e o Santuário 10 vezes cada.",
        "Moldura · Raiz Fraturada",
    ),
    AchievementPresentation(
        "feat.vde.a_pedra_que_ainda_guarda", "A Pedra que Ainda Guarda", "bestiary",
        "Estudou o Vigia Enraizado, o Custódio, o Prelado e o Guardião do Nó Antigo.",
    ),
    AchievementPresentation(
        "feat.vde.vales_dos_enforcados",
        "Vales dos Enforcados",
        "exploration",
        "Concluiu o Ato 2 da história.",
        "Moldura · Vales dos Enforcados",
    ),
    AchievementPresentation(
        "feat.vde.a_rede_nao_dorme",
        "A Rede Não Dorme",
        "secrets",
        "Concluiu o Ato 2 da história e o Santuário do Nó Antigo.",
        "Moldura · Pedra Enlaçada",
        hidden=True,
    ),
    AchievementPresentation(
        "feat.vde.nomes_presos_madeira",
        "Nomes Presos à Madeira",
        "secrets",
        "Concluiu as três Missões Secundárias dos Vales.",
        "Título · Nome Entalhado",
        hidden=True,
    ),
    AchievementPresentation(
        "feat.varzeas.agua_de_ferro",
        "Água de Ferro",
        "exploration",
        "Concluiu P19 — Águas de Ferro.",
    ),
    AchievementPresentation(
        "feat.varzeas.entre_os_diques",
        "Entre os Diques",
        "exploration",
        "Concluiu as três Missões Secundárias das Várzeas.",
        "Título · Guardião dos Diques",
    ),
    AchievementPresentation(
        "feat.varzeas.o_pulso_sob_a_lama",
        "O Pulso sob a Lama",
        "exploration",
        "Concluiu O Pulso sob a Lama, no Ato 4 da história.",
        "Título · Andarilho da Salmoura",
    ),
    AchievementPresentation(
        "feat.varzeas.hortos_vazios",
        "Hortos Vazios",
        "exploration",
        "Concluiu P21 — Os Hortos Vazios.",
    ),
    AchievementPresentation(
        "feat.varzeas.nome_recuperado",
        "Nome Recuperado",
        "chronicles",
        "Concluiu Os Registros Manchados, no Ato 4 da história.",
        "Título · Testemunha de Hemaris",
    ),
    AchievementPresentation(
        "feat.varzeas.transferencia",
        "Transferência",
        "chronicles",
        "Concluiu P22 — Transferência.",
    ),
    AchievementPresentation(
        "feat.varzeas.sem_paciente",
        "Sem Paciente",
        "pve",
        "Concluiu a Enfermaria Afundada pela primeira vez.",
        "Moldura · Ferruginosa",
    ),
    AchievementPresentation(
        "feat.varzeas.fluxo_contido",
        "Fluxo Contido",
        "pve",
        "Concluiu a Cisterna de Transferência pela primeira vez.",
        "Moldura · Vidro Escurecido",
    ),
    AchievementPresentation(
        "feat.varzeas.persistencia_tem_preco",
        "Persistência tem Preço",
        "chronicles",
        "Concluiu P23 — O Custo da Persistência.",
    ),
    AchievementPresentation(
        "feat.varzeas.quarentena_encerrada",
        "Quarentena Encerrada",
        "pve",
        "Concluiu a Missão Secundária A Quarentena.",
        "Título · Persistente sem Protocolo",
    ),
    AchievementPresentation(
        "feat.varzeas.matriz_silenciada",
        "Matriz Silenciada",
        "combat",
        "Concluiu o Ato 4 da história.",
        "Aparência · Sobrevivente das Várzeas",
    ),
    AchievementPresentation(
        "feat.varzeas.naturalista_das_varzeas",
        "Naturalista das Várzeas",
        "bestiary",
        "Dominou o conhecimento das nove criaturas-base das Várzeas Carmesins.",
    ),
    AchievementPresentation(
        "feat.varzeas.cartografo_carmesim",
        "Cartógrafo Carmesim",
        "exploration",
        "Concluiu todos os resultados únicos de Desbravar das Várzeas Carmesins.",
    ),
    AchievementPresentation(
        "achievement.altos.ordens_emergencia",
        "Ordens de Emergência",
        "exploration",
        "Concluiu P26 — Ordens de Emergência.",
    ),
    AchievementPresentation(
        "achievement.altos.continuidade_custo",
        "Continuidade a Qualquer Custo",
        "exploration",
        "Concluiu P27 — A Continuidade a Qualquer Custo.",
    ),
    AchievementPresentation(
        "achievement.altos.desvelados",
        "Os Desvelados",
        "exploration",
        "Concluiu P28 — Os Desvelados.",
    ),
    AchievementPresentation(
        "achievement.altos.cartas_emergencia",
        "Fora do Arquivo",
        "exploration",
        "Concluiu S28 — Cartas de Emergência e registrou os três Trechos de Cartas.",
    ),
    AchievementPresentation(
        "achievement.altos.dissidencia",
        "Dizer Não",
        "exploration",
        "Concluiu S29 — Os que Disseram Não.",
    ),
    AchievementPresentation(
        "achievement.altos.ordem_restou",
        "A Ordem que Restou",
        "chronicles",
        "Concluiu S30 — A Ordem que Restou.",
    ),
    AchievementPresentation(
        "achievement.altos.antes_convergencia",
        "Antes da Convergência",
        "chronicles",
        "Concluiu P29 — Antes da Convergência.",
    ),
    AchievementPresentation(
        "achievement.altos.colosso_silenciado",
        "O Peso Pode Cessar",
        "combat",
        "Concluiu o Ato 5 da história.",
        "Aparência · Sobrevivente dos Altos",
    ),
    AchievementPresentation(
        "achievement.altos.regiao",
        "Altos Cinéreos",
        "exploration",
        "Concluiu o Ato 5 da história e as três Missões Secundárias dos Altos.",
        "Moldura · Altos Cinéreos",
    ),
    AchievementPresentation(
        "achievement.altos.cartografo_peso",
        "Cartógrafo do Peso",
        "exploration",
        "Resolveu os 11 resultados únicos de Desbravar dos Altos Cinéreos.",
    ),
    AchievementPresentation(
        "achievement.altos.pedreira_primeira",
        "Peso em Movimento",
        "pve",
        "Concluiu pela primeira vez a Pedreira do Contrapeso.",
    ),
    AchievementPresentation(
        "achievement.altos.bastilha_primeira",
        "Carga em Ordem",
        "pve",
        "Concluiu pela primeira vez a Bastilha de Carga.",
    ),
    AchievementPresentation(
        "achievement.confins.primeira_marcha",
        "Primeira Marcha",
        "exploration",
        "Concluiu A Casa que Não Chegou, no Ato 6 da história.",
        "Título · Testemunha de Rota",
    ),
    AchievementPresentation(
        "achievement.confins.fratura_observada",
        "O Nome da Fratura",
        "exploration",
        "Concluiu P32 — A Fratura.",
    ),
    AchievementPresentation(
        "achievement.confins.avesso_nomeado",
        "Nomear sem Dominar",
        "exploration",
        "Concluiu a Missão Secundária Duas Listas.",
        "Título · Leitor de Incoerências",
    ),
    AchievementPresentation(
        "achievement.confins.ancora_compreendida",
        "Nó Não é Fonte",
        "exploration",
        "Concluiu P34 — A Âncora Central.",
    ),
    AchievementPresentation(
        "achievement.confins.cadeia_ruptura",
        "A Noite Reconstruída",
        "chronicles",
        "Concluiu A Noite da Convergência, no Ato 6 da história.",
        "Molduras · Arquivo Duplo e Marcos do Véu",
    ),
    AchievementPresentation(
        "achievement.confins.regente_primeira",
        "Encerrar sem Curar",
        "pve",
        "Obteve a primeira vitória válida contra o Regente Fraturado em P36.",
        "Moldura · Última Referência",
    ),
    AchievementPresentation(
        "achievement.confins.s36",
        "Depois da Ordem",
        "chronicles",
        "Concluiu as três Missões Secundárias dos Confins.",
        "Título · Guardião de Testemunhas",
    ),
    AchievementPresentation(
        "achievement.confins.regiao",
        "Confins do Véu",
        "exploration",
        "Concluiu o Ato 6 da história.",
        "Aparência · Viajante do Véu",
    ),
    AchievementPresentation(
        "achievement.confins.contradicoes_estavel",
        "Versões Preservadas",
        "pve",
        "Concluiu pela primeira vez a Câmara das Contradições.",
    ),
    # Crônica I (proposal v0.2 §11.3): no Cosmético. Names and texts are a draft.
    AchievementPresentation(
        "feito_cr01_multidao", "Multidão Repetida", "chronicles",
        "Venceu pela primeira vez a Multidão Repetida.",
    ),
    AchievementPresentation(
        "feito_cr01_escriba", "Escriba Repetido", "chronicles",
        "Venceu pela primeira vez o Escriba Repetido.",
    ),
    # §11.4 Chefes and pr_cr01_feito_resposta (§4.5). Texts are a draft.
    AchievementPresentation(
        "feito_cr01_mestre_de_turno", "Fim de Turno", "chronicles",
        "Venceu pela primeira vez o Mestre de Turno.",
    ),
    AchievementPresentation(
        "feito_cr01_aguarda_resposta", "Sem Resposta", "chronicles",
        "Venceu pela primeira vez O Que Aguarda Resposta.",
    ),
    AchievementPresentation(
        "feito_cr01_respondeu_ao_eco", "Respondeu ao Eco", "chronicles",
        "Deu um voto válido na Resposta da Crônica I.",
    ),
    # Technical campaign gate; never listed as a player-facing Feito.
    AchievementPresentation(
        "feat.tdo.campaign.completed", "", "", "",
        player_facing=False, hidden=True,
    ),
)
ACHIEVEMENT_BY_ID = {entry.achievement_id: entry for entry in ACHIEVEMENTS}


TDO_REGION_ID = "tdo"
ALTOS_REGION_ID = "altos"
CONFINS_REGION_ID = "confins_do_veu"
TDO_REGION_LABEL = "🌘 Terras do Ocaso"
ALTOS_REGION_LABEL = "🌋 Altos Cinéreos · Nv. 41–50"
CONFINS_REGION_LABEL = "🌫️ Confins do Véu · Nv. 51–60"
VDE_REGION_ID = "vde"
# Crônica I creatures have no Region (proposal §11): the Bestiário lists them apart.
CR01_BESTIARY_GROUP = "cr01"
CR01_BESTIARY_LABEL = "🌌 Crônica I · Ecos da Convergência"
# Bestiário do Véu (v1.3.0 §25.2): coleção de origem/evento, fora das seis Regiões.
VEU_BESTIARY_GROUP = "veu"
VEU_BESTIARY_LABEL = "🌫️ Bestiário do Véu · A Ruptura do Véu"
VDE_REGION_LABEL = "🪢 Vales dos Enforcados · Nv. 11–20"
NARETH_REGION_ID = "nareth"
NARETH_REGION_LABEL = "🌾 Planícies de Nareth · Nv. 21–30"
VARZEAS_REGION_ID = "varzeas"
VARZEAS_REGION_LABEL = "🥀 Várzeas Carmesins · Nv. 31–40"
TDO_LOCATIONS = {
    "tdo.location.estrada_das_cinzas": "Estrada das Cinzas",
    "tdo.location.refugio_do_ocaso": "Refúgio do Ocaso",
    "tdo.location.charneca_da_fuligem": "Charneca da Fuligem",
    "tdo.location.bosque_calcinado": "Bosque Calcinado",
    "tdo.location.ruinas_do_vigia": "Ruínas do Vigia",
    "tdo.location.camara_do_poente": "Câmara do Poente",
    "tdo.location.cripta_do_ocaso": "Cripta do Ocaso",
    "tdo.location.galerias_do_vigia": "Galerias do Vigia",
}
VDE_LOCATIONS = {
    "vde.location.garganta_dos_lacos": "Garganta dos Laços",
    "vde.location.vigilia_do_vale": "Vigília do Vale",
    "vde.location.mata_suspensa": "Mata Suspensa",
    "vde.location.baixios_enredados": "Baixios Enredados",
    "vde.location.claustro_das_raizes": "Claustro das Raízes",
    "vde.location.berco_da_matriarca": "Berço da Matriarca",
    "vde.location.fosso_das_raizes": "Fosso das Raízes",
    "vde.location.santuario_do_no_antigo": "Santuário do Nó Antigo",
}
NARETH_LOCATIONS = {
    "nareth.location.campinas_do_meridiano": "Campinas do Meridiano",
    "nareth.location.posto_de_nareth": "Posto de Nareth",
    "nareth.location.canais_secos": "Canais Secos",
    "nareth.location.galerias_do_meridiano": "Galerias do Meridiano",
    "nareth.location.campos_invertidos": "Campos Invertidos",
    "nareth.location.observatorio_do_eixo": "Observatório do Eixo",
    "nareth.location.observatorio_afundado": "Observatório Afundado",
    "nareth.location.camara_do_arconte": "Câmara do Arconte",
}
VARZEAS_LOCATIONS = {
    "varzeas.location.diques_rubros": "Diques Rubros",
    "varzeas.location.porto_da_salmoura": "Porto da Salmoura",
    "varzeas.location.brejos_do_pulso": "Brejos do Pulso",
    "varzeas.location.hortos_hemaris": "Hortos Hemaris",
    "varzeas.location.galerias_transferencia": "Galerias de Transferência",
    "varzeas.location.cisterna_transferencia": "Cisterna de Transferência",
    "varzeas.location.enfermaria_afundada": "Enfermaria Afundada",
    "varzeas.location.camara_da_matriz": "Câmara da Matriz",
}
ALTOS_LOCATIONS = {
    "location.altos.escarpa_cinza": "Escarpa da Cinza",
    "location.altos.abrigo_peso": "Abrigo do Peso",
    "location.altos.pontes_fuligem": "Pontes de Fuligem",
    "location.altos.pedreiras_suspensas": "Pedreiras Suspensas",
    "location.altos.bastilha_carga": "Bastilha de Carga",
    "location.altos.coracao_colosso": "Coração do Colosso",
}
CONFINS_LOCATIONS = {
    "location.confins.marcha_nebulosa": "Marcha Nebulosa",
    "location.confins.ultimo_refugio": "Último Refúgio",
    "location.confins.estradas_ausentes": "Estradas Ausentes",
    "location.confins.fraturas_limiar": "Fraturas do Limiar",
    "location.confins.no_central": "Nó Central",
    "location.confins.camara_regencia": "Câmara da Regência",
}
LOCATION_LABELS = (
    TDO_LOCATIONS
    | VDE_LOCATIONS
    | NARETH_LOCATIONS
    | VARZEAS_LOCATIONS
    | ALTOS_LOCATIONS
    | CONFINS_LOCATIONS
)
HABITAT_EVIDENCE_TO_LOCATION = {
    "estrada": "tdo.location.estrada_das_cinzas",
    "Estrada das Cinzas": "tdo.location.estrada_das_cinzas",
    "Charneca da Fuligem": "tdo.location.charneca_da_fuligem",
    "Bosque Calcinado": "tdo.location.bosque_calcinado",
    "Ruínas do Vigia": "tdo.location.ruinas_do_vigia",
    **{location_id: location_id for location_id in TDO_LOCATIONS},
    "Garganta dos Laços": "vde.location.garganta_dos_lacos",
    "Vigília do Vale": "vde.location.vigilia_do_vale",
    "Mata Suspensa": "vde.location.mata_suspensa",
    "Baixios Enredados": "vde.location.baixios_enredados",
    "Claustro das Raízes": "vde.location.claustro_das_raizes",
    "Berço da Matriarca": "vde.location.berco_da_matriarca",
    **{location_id: location_id for location_id in VDE_LOCATIONS},
    "Campinas do Meridiano": "nareth.location.campinas_do_meridiano",
    "Posto de Nareth": "nareth.location.posto_de_nareth",
    "Canais Secos": "nareth.location.canais_secos",
    "Galerias do Meridiano": "nareth.location.galerias_do_meridiano",
    "Campos Invertidos": "nareth.location.campos_invertidos",
    "Observatório do Eixo": "nareth.location.observatorio_do_eixo",
    "Observatório Afundado": "nareth.location.observatorio_afundado",
    "Câmara do Arconte": "nareth.location.camara_do_arconte",
    **{location_id: location_id for location_id in NARETH_LOCATIONS},
    "Diques Rubros": "varzeas.location.diques_rubros",
    "Porto da Salmoura": "varzeas.location.porto_da_salmoura",
    "Brejos do Pulso": "varzeas.location.brejos_do_pulso",
    "Galerias de Transferência": "varzeas.location.galerias_transferencia",
    "Cisterna de Transferência": "varzeas.location.cisterna_transferencia",
    "Enfermaria Afundada": "varzeas.location.enfermaria_afundada",
    "Câmara da Matriz": "varzeas.location.camara_da_matriz",
    **{location_id: location_id for location_id in VARZEAS_LOCATIONS},
    "Escarpa da Cinza": "location.altos.escarpa_cinza",
    "Abrigo do Peso": "location.altos.abrigo_peso",
    "Pontes de Fuligem": "location.altos.pontes_fuligem",
    **{location_id: location_id for location_id in ALTOS_LOCATIONS},
    "Marcha Nebulosa": "location.confins.marcha_nebulosa",
    "Último Refúgio": "location.confins.ultimo_refugio",
    **{location_id: location_id for location_id in CONFINS_LOCATIONS},
}
MATERIAL_LABELS = {
    "material.tdo.ferro_de_fuligem": "Ferro de Fuligem",
    "material.tdo.couro_escoriado": "Couro Escoriado",
    "material.tdo.erva_cinzenta": "Erva Cinzenta",
    "material.tdo.residuo_ocaso": "Resíduo do Ocaso",
    "material.tdo.fragmento_aprimoramento_i": "Pó de Têmpera I",
    "material.vde.ferro_enredado": "Ferro Enredado",
    "material.vde.couro_musgoso": "Couro Musgoso",
    "material.vde.erva_de_turfa": "Erva de Turfa",
    "material.vde.resina_enredada": "Resina Enredada",
    "material.vde.nucleo_fosso_raizes": "Raiz Funda",
    "material.vde.nucleo_no_antigo": "Nó Vivo",
    "material.nareth.bronze_de_marco": "Bronze de Marco",
    "material.nareth.couro_de_horizonte": "Couro de Horizonte",
    "material.nareth.erva_de_vento": "Erva de Vento",
    "material.nareth.po_de_eixo": "Pó de Eixo",
    "material.varzeas.ferro_de_salmoura": "Ferro de Salmoura",
    "material.varzeas.couro_de_varzea": "Couro de Várzea",
    "material.varzeas.junco_ferruginoso": "Junco Ferruginoso",
    "material.varzeas.soro_antigo": "Soro Antigo",
    "material.varzeas.catalisador_elite_iv": "Catalisador de Elite IV",
    "material.varzeas.fragmento_aprimoramento_iv": "Pó de Têmpera IV",
    "material.varzeas.nucleo_enfermaria_afundada": "Febre Afogada",
    "material.varzeas.nucleo_cisterna_transferencia": "Gota Turva",
    "material.varzeas.nucleo_matriz_rubra": "Pulso Rubro",
    "material.altos.ferro_contrapeso": "Ferro de Contrapeso",
    "material.altos.couro_escarpa": "Couro de Escarpa",
    "material.altos.liquen_pedreira": "Líquen de Pedreira",
    "material.altos.cinza_basalto": "Cinza de Basalto",
    "material.special.altos.core.colosso_cinereo": "Peito do Colosso",
    "material.special.altos.core.pedreira_contrapeso": "Pedra-Lastro",
    "material.tdo.catalisador_elite_v": "Catalisador de Elite V",
    "material.tdo.catalisador_elite_vi": "Catalisador de Elite VI",
    "material.tdo.fragmento_aprimoramento_v": "Pó de Têmpera V",
    "material.tdo.fragmento_aprimoramento_vi": "Pó de Têmpera VI",
    "material.confins.ferro_baliza": "Ferro de Baliza",
    "material.confins.couro_marcha": "Couro de Marcha",
    "material.confins.musgo_limiar": "Musgo de Limiar",
    "material.confins.po_referencia": "Pó de Referência",
    "material.special.confins.core.arquivo_retorno": "Folha do Retorno",
    "material.special.confins.core.camara_contradicoes": "Eco Contrário",
}
# O Despertar dos Flagelos: material associado no Bestiário (nome da especificação).
MATERIAL_LABELS.update(FLAGELO_FRAGMENT_NAMES)


@dataclass(frozen=True, slots=True)
class CreaturePresentation:
    region_id: str
    habitats: tuple[str, ...]


CREATURE_PRESENTATION = {
    "cao_nevoa": CreaturePresentation(
        CONFINS_REGION_ID,
        ("location.confins.marcha_nebulosa", "location.confins.estradas_ausentes"),
    ),
    "gralha_duas_sombras": CreaturePresentation(
        CONFINS_REGION_ID,
        ("location.confins.marcha_nebulosa", "location.confins.estradas_ausentes"),
    ),
    "cervo_passo_duplo": CreaturePresentation(
        CONFINS_REGION_ID,
        ("location.confins.marcha_nebulosa", "location.confins.fraturas_limiar"),
    ),
    "predador_duas_pegadas": CreaturePresentation(
        CONFINS_REGION_ID,
        ("location.confins.marcha_nebulosa", "location.confins.estradas_ausentes"),
    ),
    "andarilho_repetido": CreaturePresentation(
        CONFINS_REGION_ID,
        ("location.confins.estradas_ausentes", "location.confins.fraturas_limiar"),
    ),
    "aranha_limiar": CreaturePresentation(
        CONFINS_REGION_ID,
        ("location.confins.estradas_ausentes", "location.confins.fraturas_limiar"),
    ),
    "creature.confins.vigia_desfasado": CreaturePresentation(
        CONFINS_REGION_ID, ("location.confins.no_central",)
    ),
    "dungeon_elite.confins.contradicoes.custodio_no_central": CreaturePresentation(
        CONFINS_REGION_ID, ("location.confins.no_central",)
    ),
    "dungeon_elite.confins.contradicoes.preceptor_contradicao": CreaturePresentation(
        CONFINS_REGION_ID, ("location.confins.no_central",)
    ),
    "boss.confins.contradicoes.testemunha_impossivel": CreaturePresentation(
        CONFINS_REGION_ID, ("location.confins.no_central",)
    ),
    "dog_cinereo": CreaturePresentation(
        TDO_REGION_ID, ("tdo.location.estrada_das_cinzas", "tdo.location.charneca_da_fuligem")
    ),
    "corvo_fuligem": CreaturePresentation(
        TDO_REGION_ID, ("tdo.location.estrada_das_cinzas", "tdo.location.charneca_da_fuligem")
    ),
    "peregrino_calcinado": CreaturePresentation(
        TDO_REGION_ID,
        (
            "tdo.location.estrada_das_cinzas",
            "tdo.location.charneca_da_fuligem",
            "tdo.location.bosque_calcinado",
        ),
    ),
    "alfa_cinereo": CreaturePresentation(TDO_REGION_ID, ("tdo.location.estrada_das_cinzas",)),
    "aranha_cinza": CreaturePresentation(
        TDO_REGION_ID, ("tdo.location.charneca_da_fuligem", "tdo.location.bosque_calcinado")
    ),
    "cervo_escoriado": CreaturePresentation(
        TDO_REGION_ID, ("tdo.location.charneca_da_fuligem", "tdo.location.bosque_calcinado")
    ),
    "carnical_fuligem": CreaturePresentation(
        TDO_REGION_ID, ("tdo.location.bosque_calcinado", "tdo.location.ruinas_do_vigia")
    ),
    "mariposa_brasa": CreaturePresentation(
        TDO_REGION_ID, ("tdo.location.bosque_calcinado", "tdo.location.ruinas_do_vigia")
    ),
    "viuva_fuligem": CreaturePresentation(TDO_REGION_ID, ("tdo.location.bosque_calcinado",)),
    "vigia_rachado": CreaturePresentation(TDO_REGION_ID, ("tdo.location.ruinas_do_vigia",)),
    "custodio_sem_rosto": CreaturePresentation(TDO_REGION_ID, ("tdo.location.ruinas_do_vigia",)),
    "custodio_poente": CreaturePresentation(TDO_REGION_ID, ("tdo.location.ruinas_do_vigia",)),
    "vigia_partido": CreaturePresentation(TDO_REGION_ID, ("tdo.location.camara_do_poente",)),
    "profanador_calcinado": CreaturePresentation(TDO_REGION_ID, ("tdo.location.cripta_do_ocaso",)),
    "guardiao_lapides": CreaturePresentation(TDO_REGION_ID, ("tdo.location.cripta_do_ocaso",)),
    "sem_nome": CreaturePresentation(TDO_REGION_ID, ("tdo.location.cripta_do_ocaso",)),
    "vigia_integro": CreaturePresentation(TDO_REGION_ID, ("tdo.location.galerias_do_vigia",)),
    "preceptor_rachado": CreaturePresentation(TDO_REGION_ID, ("tdo.location.galerias_do_vigia",)),
    "custodio_primeiro_selo": CreaturePresentation(
        TDO_REGION_ID, ("tdo.location.galerias_do_vigia",)
    ),
    "lobo_musgoso": CreaturePresentation(
        VDE_REGION_ID,
        ("vde.location.garganta_dos_lacos", "vde.location.mata_suspensa"),
    ),
    "gralha_vale": CreaturePresentation(
        VDE_REGION_ID,
        ("vde.location.garganta_dos_lacos", "vde.location.mata_suspensa"),
    ),
    "peregrino_enredado": CreaturePresentation(
        VDE_REGION_ID,
        ("vde.location.garganta_dos_lacos", "vde.location.mata_suspensa"),
    ),
    "aranha_cipo": CreaturePresentation(
        VDE_REGION_ID,
        ("vde.location.mata_suspensa", "vde.location.baixios_enredados"),
    ),
    "cervo_no": CreaturePresentation(
        VDE_REGION_ID,
        ("vde.location.mata_suspensa", "vde.location.baixios_enredados"),
    ),
    "sanguessuga_turfa": CreaturePresentation(VDE_REGION_ID, ("vde.location.baixios_enredados",)),
    "casca_errante": CreaturePresentation(VDE_REGION_ID, ("vde.location.baixios_enredados",)),
    "galgo_meridiano": CreaturePresentation(
        NARETH_REGION_ID,
        ("nareth.location.campinas_do_meridiano", "nareth.location.canais_secos"),
    ),
    "abutre_marco": CreaturePresentation(
        NARETH_REGION_ID,
        ("nareth.location.campinas_do_meridiano", "nareth.location.canais_secos"),
    ),
    "errante_valas": CreaturePresentation(
        NARETH_REGION_ID,
        ("nareth.location.campinas_do_meridiano", "nareth.location.canais_secos"),
    ),
    "alfa_horizonte": CreaturePresentation(
        NARETH_REGION_ID,
        ("nareth.location.campinas_do_meridiano", "nareth.location.canais_secos"),
    ),
    "escaravelho_canal": CreaturePresentation(
        NARETH_REGION_ID,
        (
            "nareth.location.canais_secos",
            "nareth.location.campos_invertidos",
            "nareth.location.galerias_do_meridiano",
        ),
    ),
    "cervo_horizonte": CreaturePresentation(
        NARETH_REGION_ID,
        ("nareth.location.canais_secos", "nareth.location.campos_invertidos"),
    ),
    "serpe_campinas": CreaturePresentation(
        NARETH_REGION_ID, ("nareth.location.campos_invertidos",)
    ),
    "casco_invertido": CreaturePresentation(
        NARETH_REGION_ID,
        (
            "nareth.location.campos_invertidos",
            "nareth.location.observatorio_do_eixo",
            "nareth.location.galerias_do_meridiano",
            "nareth.location.observatorio_afundado",
        ),
    ),
    "mariposa_eixo": CreaturePresentation(
        NARETH_REGION_ID,
        ("nareth.location.campos_invertidos", "nareth.location.observatorio_do_eixo"),
    ),
    "vigia_meridiano": CreaturePresentation(
        NARETH_REGION_ID,
        (
            "nareth.location.observatorio_do_eixo",
            "nareth.location.observatorio_afundado",
        ),
    ),
    "serpe_eixo": CreaturePresentation(
        NARETH_REGION_ID,
        ("nareth.location.canais_secos", "nareth.location.campos_invertidos"),
    ),
    "custodio_invertido": CreaturePresentation(
        NARETH_REGION_ID,
        (
            "nareth.location.campos_invertidos",
            "nareth.location.observatorio_do_eixo",
        ),
    ),
    "custodio_sem_norte": CreaturePresentation(
        NARETH_REGION_ID, ("nareth.location.observatorio_do_eixo",)
    ),
    "cao_salmoura": CreaturePresentation(VARZEAS_REGION_ID, ("varzeas.location.diques_rubros",)),
    "garca_ferruginosa": CreaturePresentation(VARZEAS_REGION_ID, ("varzeas.location.diques_rubros",)),
    "portador_rubro": CreaturePresentation(VARZEAS_REGION_ID, ("varzeas.location.diques_rubros",)),
    "alfa_salmoura": CreaturePresentation(VARZEAS_REGION_ID, ("varzeas.location.diques_rubros",)),
    "aranha_junco": CreaturePresentation(
        VARZEAS_REGION_ID,
        ("varzeas.location.brejos_do_pulso", "varzeas.location.hortos_hemaris"),
    ),
    "cervo_ferrugem": CreaturePresentation(
        VARZEAS_REGION_ID,
        ("varzeas.location.brejos_do_pulso", "varzeas.location.hortos_hemaris"),
    ),
    "viuva_rubra": CreaturePresentation(
        VARZEAS_REGION_ID,
        ("varzeas.location.brejos_do_pulso", "varzeas.location.hortos_hemaris"),
    ),
    "lampreia_varzea": CreaturePresentation(VARZEAS_REGION_ID, ("varzeas.location.hortos_hemaris",)),
    "enxerto_horto": CreaturePresentation(VARZEAS_REGION_ID, ("varzeas.location.hortos_hemaris",)),
    "mariposa_soro": CreaturePresentation(VARZEAS_REGION_ID, ("varzeas.location.hortos_hemaris",)),
    "coletor_hematico": CreaturePresentation(VARZEAS_REGION_ID, ("varzeas.location.hortos_hemaris",)),
    "vigia_hemaris": CreaturePresentation(VARZEAS_REGION_ID, ("varzeas.location.galerias_transferencia",)),
    "arconte_invertido": CreaturePresentation(
        NARETH_REGION_ID, ("nareth.location.camara_do_arconte",)
    ),
    "escavador_eixo": CreaturePresentation(
        NARETH_REGION_ID, ("nareth.location.galerias_do_meridiano",)
    ),
    "o_que_retorna": CreaturePresentation(
        NARETH_REGION_ID, ("nareth.location.galerias_do_meridiano",)
    ),
    "custodio_meridiano": CreaturePresentation(
        NARETH_REGION_ID, ("nareth.location.observatorio_afundado",)
    ),
    "preceptor_eixo": CreaturePresentation(
        NARETH_REGION_ID, ("nareth.location.observatorio_afundado",)
    ),
    "guardiao_referencia": CreaturePresentation(
        NARETH_REGION_ID, ("nareth.location.observatorio_afundado",)
    ),
    "mariposa_breu_verde": CreaturePresentation(VDE_REGION_ID, ("vde.location.baixios_enredados",)),
    "viuva_cipos": CreaturePresentation(
        VDE_REGION_ID,
        ("vde.location.mata_suspensa", "vde.location.baixios_enredados"),
    ),
    "vigia_enraizado": CreaturePresentation(VDE_REGION_ID, ("vde.location.baixios_enredados",)),
    "carrasco_casca": CreaturePresentation(VDE_REGION_ID, ("vde.location.baixios_enredados",)),
    "tecela_fosso": CreaturePresentation(
        VDE_REGION_ID, ("vde.location.fosso_das_raizes",)
    ),
    "o_que_pende": CreaturePresentation(
        VDE_REGION_ID, ("vde.location.fosso_das_raizes",)
    ),
    "custodio_enredado": CreaturePresentation(
        VDE_REGION_ID, ("vde.location.santuario_do_no_antigo",)
    ),
    "prelado_enraizado": CreaturePresentation(
        VDE_REGION_ID, ("vde.location.santuario_do_no_antigo",)
    ),
    "guardiao_no_antigo": CreaturePresentation(
        VDE_REGION_ID, ("vde.location.santuario_do_no_antigo",)
    ),
    "creature.altos.lobo_escarpa": CreaturePresentation(
        ALTOS_REGION_ID, ("location.altos.escarpa_cinza",)
    ),
    "creature.altos.abutre_fuligem": CreaturePresentation(
        ALTOS_REGION_ID, ("location.altos.escarpa_cinza",)
    ),
    "creature.altos.escaravelho_basalto": CreaturePresentation(
        ALTOS_REGION_ID, ("location.altos.escarpa_cinza",)
    ),
    "creature.altos.carneiro_peso": CreaturePresentation(
        ALTOS_REGION_ID, ("location.altos.escarpa_cinza",)
    ),
    "elite.altos.quebra_escarpas": CreaturePresentation(
        ALTOS_REGION_ID, ("location.altos.escarpa_cinza",)
    ),
    "creature.altos.lagarto_escoria": CreaturePresentation(
        ALTOS_REGION_ID, ("location.altos.pontes_fuligem",)
    ),
    "creature.altos.quebra_cabos": CreaturePresentation(
        ALTOS_REGION_ID, ("location.altos.pontes_fuligem",)
    ),
    "elite.altos.devorador_escoria": CreaturePresentation(
        ALTOS_REGION_ID, ("location.altos.pontes_fuligem",)
    ),
    "creature.altos.morcego_chamine": CreaturePresentation(
        ALTOS_REGION_ID, ("location.altos.pedreiras_suspensas",)
    ),
    "creature.altos.carcaca_mineral": CreaturePresentation(
        ALTOS_REGION_ID, ("location.altos.pedreiras_suspensas",)
    ),
    "creature.altos.vigia_carga": CreaturePresentation(
        ALTOS_REGION_ID, ("location.altos.bastilha_carga",)
    ),
    "boss.altos.s30.custodio_ultimo_turno": CreaturePresentation(
        ALTOS_REGION_ID, ("location.altos.bastilha_carga",)
    ),
    "elite.altos.supervisor_carga": CreaturePresentation(
        ALTOS_REGION_ID, ("location.altos.bastilha_carga",)
    ),
    # Criaturas de entrada dos Locais do Desbravar que ficavam vazios.
    "roedor_escombro": CreaturePresentation(TDO_REGION_ID, ("tdo.location.ruinas_do_vigia",)),
    "lesma_turfa": CreaturePresentation(VDE_REGION_ID, ("vde.location.baixios_enredados",)),
    "broto_estrangulador": CreaturePresentation(
        VDE_REGION_ID, ("vde.location.claustro_das_raizes",)
    ),
    "lebre_marco_torto": CreaturePresentation(
        NARETH_REGION_ID, ("nareth.location.campos_invertidos",)
    ),
    "aferidor_solto": CreaturePresentation(
        NARETH_REGION_ID, ("nareth.location.observatorio_do_eixo",)
    ),
    "caramujo_horto": CreaturePresentation(
        VARZEAS_REGION_ID, ("varzeas.location.hortos_hemaris",)
    ),
    "enguia_tubo": CreaturePresentation(
        VARZEAS_REGION_ID, ("varzeas.location.galerias_transferencia",)
    ),
    "creature.altos.pombo_selo": CreaturePresentation(
        ALTOS_REGION_ID, ("location.altos.bastilha_carga",)
    ),
    "creature.confins.lebre_dobra": CreaturePresentation(
        CONFINS_REGION_ID, ("location.confins.fraturas_limiar",)
    ),
    "creature.confins.caranguejo_referencia": CreaturePresentation(
        CONFINS_REGION_ID, ("location.confins.no_central",)
    ),
}
CREATURE_PRESENTATION.update(
    {
        creature_id: CreaturePresentation(CR01_BESTIARY_GROUP, ())
        for creature_id in (
            "creature.cr01.repetidor",
            "creature.cr01.marcador",
            "creature.cr01.guarda_repetida",
            "creature.cr01.carregador_repetido",
            "elite.cr01.multidao_repetida",
            "elite.cr01.escriba_repetido",
            "boss.cr01.mestre_de_turno",
            "boss.cr01.o_que_aguarda_resposta",
            "boss_evento.cr01.o_compasso",
        )
    }
)
CREATURE_PRESENTATION.update(
    {
        creature.bestiary_key: CreaturePresentation(VEU_BESTIARY_GROUP, ())
        for creature in VEU_CREATURES
    }
)
# O Despertar dos Flagelos: cada Flagelo fica no Bestiário da própria Região. Sem habitat
# (aparece pelo evento, não por Local); o texto aprovado entra em ``CREATURE_NOTES``.
CREATURE_PRESENTATION.update(
    {
        region.flagelo.bestiary_key: CreaturePresentation(region.region_id, ())
        for region in FLAGELO_REGIONS
    }
)
CREATURE_NOTES = {
    # The regional source explicitly leaves this creature's origin and nature unconfirmed.
    "peregrino_calcinado": "Origem e natureza ainda não confirmadas.",
    # O Despertar dos Flagelos (espec. final §15): texto aprovado de cada Flagelo.
    **{
        region.flagelo.bestiary_key: flagelo_lore.bestiary_note(region.flagelo.flagelo_id)
        for region in FLAGELO_REGIONS
    },
}
VARIANT_LABELS = {
    "furious": "Furioso",
    "agile": "Ágil",
    "resistant": "Resistente",
    "hemorrhagic": "Hemorrágico",
    "venomous": "Venenoso",
}
