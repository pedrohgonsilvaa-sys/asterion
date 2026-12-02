"""O Despertar dos Flagelos — conteúdo final: 54 templates, 54 Receitas, custos, armas,
materialização, Bestiário/Códice e esquiva global no lote (sem banco)."""

from __future__ import annotations

from decimal import Decimal

D = Decimal

SPEC_RECIPE_IDS = {
    "tdo": (
        "recipe.flagelo.tdo.lamina_ultima_brasa",
        "recipe.flagelo.tdo.guarda.fuligem_presa",
        "recipe.flagelo.tdo.maca.entulho_morto",
        "recipe.flagelo.tdo.elmo.cinza_baixa",
        "recipe.flagelo.tdo.couraca.poente_queimado",
        "recipe.flagelo.tdo.luvas.ultimo_folego",
        "recipe.flagelo.tdo.botas.estrada_carbonizada",
        "recipe.flagelo.tdo.selo.fagulha_extinta",
        "recipe.flagelo.tdo.relicario.nomes_queimados",
    ),
    "vde": (
        "recipe.flagelo.vde.lamina.laco_fechado",
        "recipe.flagelo.vde.guarda.raiz_tensa",
        "recipe.flagelo.vde.espada.no_profundo",
        "recipe.flagelo.vde.elmo.raizes_suspensas",
        "recipe.flagelo.vde.couraca.berco_enredado",
        "recipe.flagelo.vde.luvas.estrangulamento",
        "recipe.flagelo.vde.botas.turfa_presa",
        "recipe.flagelo.vde.selo.no_morto",
        "recipe.flagelo.vde.relicario.rede_sem_fim",
    ),
    "nareth": (
        "recipe.flagelo.nareth.lamina.linha_exata",
        "recipe.flagelo.nareth.guarda.marco_partido",
        "recipe.flagelo.nareth.arco.horizonte_contrario",
        "recipe.flagelo.nareth.elmo.medida_divergente",
        "recipe.flagelo.nareth.couraca.eixo_desviado",
        "recipe.flagelo.nareth.luvas.linha_corrigida",
        "recipe.flagelo.nareth.botas.meridiano_errado",
        "recipe.flagelo.nareth.selo.referencia_contraria",
        "recipe.flagelo.nareth.relicario.duas_coordenadas",
    ),
    "varzeas": (
        "recipe.flagelo.varzeas.lamina.salmoura_coagulada",
        "recipe.flagelo.varzeas.guarda.valvula_rubra",
        "recipe.flagelo.varzeas.maca.matriz_sobrecarga",
        "recipe.flagelo.varzeas.elmo.pressao_carmesim",
        "recipe.flagelo.varzeas.couraca.fluxo_contido",
        "recipe.flagelo.varzeas.luvas.soro_corrosivo",
        "recipe.flagelo.varzeas.botas.dique_rubro",
        "recipe.flagelo.varzeas.selo.restituicao_rubra",
        "recipe.flagelo.varzeas.relicario.matriz_saturada",
    ),
    "altos": (
        "recipe.flagelo.altos.lamina.contrapeso_invertido",
        "recipe.flagelo.altos.guarda.escora_profunda",
        "recipe.flagelo.altos.maca.peso_suspenso",
        "recipe.flagelo.altos.elmo.carga_distribuida",
        "recipe.flagelo.altos.couraca.sustentacao_final",
        "recipe.flagelo.altos.luvas.cabo_tensionado",
        "recipe.flagelo.altos.botas.escarpa_travada",
        "recipe.flagelo.altos.selo.carga_compartilhada",
        "recipe.flagelo.altos.relicario.peso_suspenso",
    ),
    "confins": (
        "recipe.flagelo.confins.lamina.duas_leituras",
        "recipe.flagelo.confins.guarda.fratura_local",
        "recipe.flagelo.confins.arco.protocolo_incompativel",
        "recipe.flagelo.confins.elmo.referencia_partida",
        "recipe.flagelo.confins.couraca.marcha_fraturada",
        "recipe.flagelo.confins.luvas.leitura_desalinhada",
        "recipe.flagelo.confins.botas.limiar_incompativel",
        "recipe.flagelo.confins.selo.duas_versoes",
        "recipe.flagelo.confins.relicario.duas_versoes",
    ),
}
SPEC_NAMES = (
    "Lâmina da Última Brasa", "Guarda da Fuligem Presa", "Maça do Entulho Morto",
    "Elmo da Cinza Baixa", "Couraça do Poente Queimado", "Luvas do Último Fôlego",
    "Botas da Estrada Carbonizada", "Selo da Fagulha Extinta", "Relicário dos Nomes Queimados",
    "Lâmina do Laço Fechado", "Guarda da Raiz Tensa", "Espada do Nó Profundo",
    "Elmo das Raízes Suspensas", "Couraça do Berço Enredado", "Luvas do Estrangulamento",
    "Botas da Turfa Presa", "Selo do Nó Morto", "Relicário da Rede Sem Fim",
    "Lâmina da Linha Exata", "Guarda do Marco Partido", "Arco do Horizonte Contrário",
    "Elmo da Medida Divergente", "Couraça do Eixo Desviado", "Luvas da Linha Corrigida",
    "Botas do Meridiano Errado", "Selo da Referência Contrária", "Relicário das Duas Coordenadas",
    "Lâmina da Salmoura Coagulada", "Guarda da Válvula Rubra", "Maça da Matriz Sobrecarga",
    "Elmo da Pressão Carmesim", "Couraça do Fluxo Contido", "Luvas do Soro Corrosivo",
    "Botas do Dique Rubro", "Selo da Restituição Rubra", "Relicário da Matriz Saturada",
    "Lâmina do Contrapeso Invertido", "Guarda da Escora Profunda", "Maça do Peso Suspenso",
    "Elmo da Carga Distribuída", "Couraça da Sustentação Final", "Luvas do Cabo Tensionado",
    "Botas da Escarpa Travada", "Selo da Carga Compartilhada", "Relicário do Peso Suspenso",
    "Lâmina das Duas Leituras", "Guarda da Fratura Local", "Arco do Protocolo Incompatível",
    "Elmo da Referência Partido", "Couraça da Marcha Fraturada", "Luvas da Leitura Desalinhada",
    "Botas do Limiar Incompatível", "Selo das Duas Versões", "Relicário do Retorno Impossível",
)
SLOT_SPEC = {
    "Principal": ("Épico", 2, "blacksmith"),
    "Secundária": ("Raro", 1, "blacksmith"),
    "2H": ("Lendário", 3, "blacksmith"),
    "Cabeça": ("Raro", 1, "blacksmith"),
    "Torso": ("Épico", 2, "blacksmith"),
    "Mãos": ("Raro", 1, "leatherworker"),
    "Pés": ("Raro", 1, "leatherworker"),
    "Acessório": ("Épico", 2, "jeweler"),
    "Artefato": ("Lendário", 2, "jeweler"),
}


# ------------------------------------------------------------------ catálogo
















# ------------------------------------------------------------------ armas




# ------------------------------------------------------------------ materialização








# ------------------------------------------------------------------ Bestiário e Códice


FORBIDDEN = ("Região 7", "Avesso é senciente", "viajou no tempo", "culpa coletiva")








# ------------------------------------------------------------------ esquiva global












# ------------------------------------------------------------------ participação


def test_meaningful_effect_needs_a_real_state_change():
    from asterion.application.flagelo_combat import _changed
    from asterion.domain.combat import DotState, Effect

    weak = Effect("veu:atq", "attack", D("0.10"), 2, 1)
    renewed = Effect("veu:atq", "attack", D("0.10"), 3, 2)
    same = Effect("veu:atq", "attack", D("0.10"), 2, 1)
    # Resistido / imune / no-op: o motor não mudou nada no alvo.
    assert not _changed([weak], [], [same], [])
    assert not _changed([], [], [], [])
    # Novo efeito, duração renovada ou pilha aumentada contam.
    assert _changed([], [], [weak], [])
    assert _changed([weak], [], [renewed], [])
    burn = DotState("burn", 1, 3, D(100), "p")
    stacked = DotState("burn", 2, 3, D(100), "p")
    assert _changed([], [burn], [], [stacked])
    assert not _changed([], [burn], [], [DotState("burn", 1, 3, D(100), "p")])




