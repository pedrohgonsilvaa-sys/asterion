"""Recompensas e descrições dos Feitos (Fase C1 da auditoria visual, 2026-12-03).

XP e materiais pela tabela §10.4 de ``docs/auditoria_visual/MOLDES_FASE_C1_CORRECOES.md``:
porte Grande, Médio ou Pequeno; "básicos" são os 4 materiais básicos do Grau da Região
(Metal, Couro, Reagente e Essência) e o Pó de Têmpera é o do mesmo Grau. Sem pagamento
retroativo: só quem conclui o Feito depois desta mudança recebe XP e materiais.

Escala v1.0.0 (seção E.1 de ``docs/balance/ASTERION_ESCALA_PENDENCIAS_APROVACAO_2026-12-05.md``,
aprovada em 2026-12-05): XP = ``ceil(porte × XP(n_ref))`` na curva nova, com o nível de
referência da Região (Prólogo = Nv.1, Ocaso 10, Vales 20, Nareth 30, Várzeas 40, Altos 50,
Confins e Crônica 59).
"""

from __future__ import annotations

from dataclasses import dataclass

from asterion.domain.leveling import level_xp

# Porte do Feito → porcentagem do XP para subir no nível de referência.
SMALL = 8
MEDIUM = 15
LARGE = 30


def feat_xp(size_percent: int, reference_level: int) -> int:
    """XP do Feito: ``ceil(porte% × XP(n_ref))``, em inteiros para não errar o arredondamento."""
    return -(-size_percent * level_xp(reference_level) // 100)


@dataclass(frozen=True, slots=True)
class AchievementReward:
    xp: int
    grade: int
    basics_each: int
    powder: int


# Grau → (4 básicos, Pó de Têmpera), na ordem Metal, Couro, Reagente, Essência.
GRADE_MATERIALS: dict[int, tuple[tuple[str, ...], str]] = {
    1: (
        (
            "material.tdo.ferro_de_fuligem",
            "material.tdo.couro_escoriado",
            "material.tdo.erva_cinzenta",
            "material.tdo.residuo_ocaso",
        ),
        "material.tdo.fragmento_aprimoramento_i",
    ),
    2: (
        (
            "material.vde.ferro_enredado",
            "material.vde.couro_musgoso",
            "material.vde.erva_de_turfa",
            "material.vde.resina_enredada",
        ),
        "material.vde.fragmento_aprimoramento_ii",
    ),
    3: (
        (
            "material.nareth.bronze_de_marco",
            "material.nareth.couro_de_horizonte",
            "material.nareth.erva_de_vento",
            "material.nareth.po_de_eixo",
        ),
        "material.nareth.fragmento_aprimoramento_iii",
    ),
    4: (
        (
            "material.varzeas.ferro_de_salmoura",
            "material.varzeas.couro_de_varzea",
            "material.varzeas.junco_ferruginoso",
            "material.varzeas.soro_antigo",
        ),
        "material.varzeas.fragmento_aprimoramento_iv",
    ),
    5: (
        (
            "material.altos.ferro_contrapeso",
            "material.altos.couro_escarpa",
            "material.altos.liquen_pedreira",
            "material.altos.cinza_basalto",
        ),
        "material.tdo.fragmento_aprimoramento_v",
    ),
    6: (
        (
            "material.confins.ferro_baliza",
            "material.confins.couro_marcha",
            "material.confins.musgo_limiar",
            "material.confins.po_referencia",
        ),
        "material.tdo.fragmento_aprimoramento_vi",
    ),
}

# Feito → recompensa (XP pelo porte e nível de referência, Grau, quantidade de cada
# básico, Pó de Têmpera).
ACHIEVEMENT_REWARDS: dict[str, AchievementReward] = {
    "feat.tdo.cinzas_na_estrada": AchievementReward(feat_xp(SMALL, 1), 1, 1, 0),
    "feat.tdo.andarilho_das_cinzas": AchievementReward(feat_xp(SMALL, 1), 1, 1, 0),
    "feat.tdo.sob_a_superficie": AchievementReward(feat_xp(SMALL, 10), 1, 1, 0),
    "feat.tdo.a_ultima_guarda": AchievementReward(feat_xp(MEDIUM, 10), 1, 2, 1),
    "feat.tdo.silencio_entre_os_nomes": AchievementReward(feat_xp(MEDIUM, 10), 1, 2, 1),
    "feat.tdo.a_ordem_interrompida": AchievementReward(feat_xp(MEDIUM, 10), 1, 2, 1),
    "feat.tdo.cinzas_fraturadas": AchievementReward(feat_xp(MEDIUM, 10), 1, 2, 1),
    "feat.tdo.cacador_do_ocaso": AchievementReward(feat_xp(MEDIUM, 10), 1, 2, 1),
    "feat.tdo.entre_aquilo_que_caca": AchievementReward(feat_xp(SMALL, 10), 1, 1, 0),
    "feat.tdo.testemunha_dos_guardioes": AchievementReward(feat_xp(SMALL, 10), 1, 1, 0),
    "feat.tdo.nomes_sob_a_cinza": AchievementReward(feat_xp(SMALL, 10), 1, 1, 0),
    "feat.tdo.a_ordem_ainda_permanece": AchievementReward(feat_xp(SMALL, 10), 1, 1, 0),
    "feat.tdo.terras_do_ocaso": AchievementReward(feat_xp(LARGE, 10), 1, 3, 2),
    "feat.nareth.primeiro_meridiano": AchievementReward(feat_xp(MEDIUM, 30), 3, 2, 1),
    "feat.nareth.andarilho_de_nareth": AchievementReward(feat_xp(MEDIUM, 30), 3, 2, 1),
    "feat.nareth.sob_o_mesmo_eixo": AchievementReward(feat_xp(SMALL, 30), 3, 1, 0),
    "feat.nareth.a_camara_se_cala": AchievementReward(feat_xp(MEDIUM, 30), 3, 2, 1),
    "feat.nareth.o_que_retorna": AchievementReward(feat_xp(MEDIUM, 30), 3, 2, 1),
    "feat.nareth.referencia_afundada": AchievementReward(feat_xp(MEDIUM, 30), 3, 2, 1),
    "feat.nareth.eixos_fraturados": AchievementReward(feat_xp(MEDIUM, 30), 3, 2, 1),
    "feat.nareth.cacador_de_nareth": AchievementReward(feat_xp(MEDIUM, 30), 3, 2, 1),
    "feat.nareth.horizonte_sem_norte": AchievementReward(feat_xp(SMALL, 30), 3, 1, 0),
    "feat.nareth.a_medida_que_permanece": AchievementReward(feat_xp(SMALL, 30), 3, 1, 0),
    "feat.nareth.os_caminhos_que_nao_coincidem": AchievementReward(feat_xp(SMALL, 30), 3, 1, 0),
    "feat.nareth.a_rede_mede_ainda": AchievementReward(feat_xp(SMALL, 30), 3, 1, 0),
    "feat.nareth.planicies_de_nareth": AchievementReward(feat_xp(LARGE, 30), 3, 3, 2),
    "feat.vde.o_berco_silencia": AchievementReward(feat_xp(MEDIUM, 20), 2, 2, 1),
    "feat.vde.aquilo_que_pende": AchievementReward(feat_xp(MEDIUM, 20), 2, 2, 1),
    "feat.vde.sob_as_raizes": AchievementReward(feat_xp(SMALL, 20), 2, 1, 0),
    "feat.vde.o_no_antigo": AchievementReward(feat_xp(MEDIUM, 20), 2, 2, 1),
    "feat.vde.raizes_fraturadas": AchievementReward(feat_xp(MEDIUM, 20), 2, 2, 1),
    "feat.vde.a_pedra_que_ainda_guarda": AchievementReward(feat_xp(SMALL, 20), 2, 1, 0),
    "feat.vde.vales_dos_enforcados": AchievementReward(feat_xp(LARGE, 20), 2, 3, 2),
    "feat.vde.a_rede_nao_dorme": AchievementReward(feat_xp(SMALL, 20), 2, 1, 0),
    "feat.vde.nomes_presos_madeira": AchievementReward(feat_xp(SMALL, 20), 2, 1, 0),
    "feat.varzeas.agua_de_ferro": AchievementReward(feat_xp(MEDIUM, 40), 4, 2, 1),
    "feat.varzeas.entre_os_diques": AchievementReward(feat_xp(SMALL, 40), 4, 1, 0),
    "feat.varzeas.o_pulso_sob_a_lama": AchievementReward(feat_xp(MEDIUM, 40), 4, 2, 1),
    "feat.varzeas.hortos_vazios": AchievementReward(feat_xp(MEDIUM, 40), 4, 2, 1),
    "feat.varzeas.nome_recuperado": AchievementReward(feat_xp(SMALL, 40), 4, 1, 0),
    "feat.varzeas.transferencia": AchievementReward(feat_xp(MEDIUM, 40), 4, 2, 1),
    "feat.varzeas.sem_paciente": AchievementReward(feat_xp(MEDIUM, 40), 4, 2, 1),
    "feat.varzeas.fluxo_contido": AchievementReward(feat_xp(MEDIUM, 40), 4, 2, 1),
    "feat.varzeas.persistencia_tem_preco": AchievementReward(feat_xp(MEDIUM, 40), 4, 2, 1),
    "feat.varzeas.quarentena_encerrada": AchievementReward(feat_xp(MEDIUM, 40), 4, 2, 1),
    "feat.varzeas.matriz_silenciada": AchievementReward(feat_xp(MEDIUM, 40), 4, 2, 1),
    "feat.varzeas.naturalista_das_varzeas": AchievementReward(feat_xp(MEDIUM, 40), 4, 2, 1),
    "feat.varzeas.cartografo_carmesim": AchievementReward(feat_xp(MEDIUM, 40), 4, 2, 1),
    "achievement.altos.ordens_emergencia": AchievementReward(feat_xp(MEDIUM, 50), 5, 2, 1),
    "achievement.altos.continuidade_custo": AchievementReward(feat_xp(MEDIUM, 50), 5, 2, 1),
    "achievement.altos.desvelados": AchievementReward(feat_xp(MEDIUM, 50), 5, 2, 1),
    "achievement.altos.cartas_emergencia": AchievementReward(feat_xp(SMALL, 50), 5, 1, 0),
    "achievement.altos.dissidencia": AchievementReward(feat_xp(SMALL, 50), 5, 1, 0),
    "achievement.altos.ordem_restou": AchievementReward(feat_xp(MEDIUM, 50), 5, 2, 1),
    "achievement.altos.antes_convergencia": AchievementReward(feat_xp(MEDIUM, 50), 5, 2, 1),
    "achievement.altos.colosso_silenciado": AchievementReward(feat_xp(MEDIUM, 50), 5, 2, 1),
    "achievement.altos.regiao": AchievementReward(feat_xp(LARGE, 50), 5, 3, 2),
    "achievement.altos.cartografo_peso": AchievementReward(feat_xp(MEDIUM, 50), 5, 2, 1),
    "achievement.altos.pedreira_primeira": AchievementReward(feat_xp(MEDIUM, 50), 5, 2, 1),
    "achievement.confins.primeira_marcha": AchievementReward(feat_xp(MEDIUM, 59), 6, 2, 1),
    "achievement.confins.fratura_observada": AchievementReward(feat_xp(MEDIUM, 59), 6, 2, 1),
    "achievement.confins.avesso_nomeado": AchievementReward(feat_xp(MEDIUM, 59), 6, 2, 1),
    "achievement.confins.ancora_compreendida": AchievementReward(feat_xp(MEDIUM, 59), 6, 2, 1),
    "achievement.confins.cadeia_ruptura": AchievementReward(feat_xp(MEDIUM, 59), 6, 2, 1),
    "achievement.confins.regente_primeira": AchievementReward(feat_xp(MEDIUM, 59), 6, 2, 1),
    "achievement.confins.s36": AchievementReward(feat_xp(MEDIUM, 59), 6, 2, 1),
    "achievement.confins.regiao": AchievementReward(feat_xp(LARGE, 59), 6, 3, 2),
    "achievement.confins.contradicoes_estavel": AchievementReward(feat_xp(MEDIUM, 59), 6, 2, 1),
    "feito_cr01_multidao": AchievementReward(feat_xp(MEDIUM, 59), 6, 2, 1),
    "feito_cr01_escriba": AchievementReward(feat_xp(MEDIUM, 59), 6, 2, 1),
    "feito_cr01_mestre_de_turno": AchievementReward(feat_xp(MEDIUM, 59), 6, 2, 1),
    "feito_cr01_aguarda_resposta": AchievementReward(feat_xp(MEDIUM, 59), 6, 2, 1),
    "feito_cr01_respondeu_ao_eco": AchievementReward(feat_xp(SMALL, 59), 6, 1, 0),
}


def reward_materials(achievement_id: str) -> tuple[tuple[str, int], ...]:
    """(material, quantidade) que o Feito entrega; vazio quando não há recompensa."""
    reward = ACHIEVEMENT_REWARDS.get(achievement_id)
    if reward is None:
        return ()
    basics, powder = GRADE_MATERIALS[reward.grade]
    items = [(material_id, reward.basics_each) for material_id in basics]
    if reward.powder:
        items.append((powder, reward.powder))
    return tuple(items)
