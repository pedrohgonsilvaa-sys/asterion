"""Recompensas e descrições dos Feitos (Fase C1 da auditoria visual, 2026-12-03).

XP e materiais pela tabela §10.4 de ``docs/auditoria_visual/MOLDES_FASE_C1_CORRECOES.md``:
porte Grande, Médio ou Pequeno; "básicos" são os 4 materiais básicos do Grau da Região
(Metal, Couro, Reagente e Essência) e o Pó de Têmpera é o do mesmo Grau. Sem pagamento
retroativo: só quem conclui o Feito depois desta mudança recebe XP e materiais.
"""

from __future__ import annotations

from dataclasses import dataclass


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

# Feito → recompensa (XP, Grau, quantidade de cada básico, Pó de Têmpera).
ACHIEVEMENT_REWARDS: dict[str, AchievementReward] = {
    "feat.tdo.cinzas_na_estrada": AchievementReward(380, 1, 1, 0),  # Pequeno
    "feat.tdo.andarilho_das_cinzas": AchievementReward(380, 1, 1, 0),  # Pequeno
    "feat.tdo.sob_a_superficie": AchievementReward(1260, 1, 1, 0),  # Pequeno
    "feat.tdo.a_ultima_guarda": AchievementReward(2370, 1, 2, 1),  # Médio
    "feat.tdo.silencio_entre_os_nomes": AchievementReward(2370, 1, 2, 1),  # Médio
    "feat.tdo.a_ordem_interrompida": AchievementReward(2370, 1, 2, 1),  # Médio
    "feat.tdo.cinzas_fraturadas": AchievementReward(2370, 1, 2, 1),  # Médio
    "feat.tdo.cacador_do_ocaso": AchievementReward(2370, 1, 2, 1),  # Médio
    "feat.tdo.entre_aquilo_que_caca": AchievementReward(1260, 1, 1, 0),  # Pequeno
    "feat.tdo.testemunha_dos_guardioes": AchievementReward(1260, 1, 1, 0),  # Pequeno
    "feat.tdo.nomes_sob_a_cinza": AchievementReward(1260, 1, 1, 0),  # Pequeno
    "feat.tdo.a_ordem_ainda_permanece": AchievementReward(1260, 1, 1, 0),  # Pequeno
    "feat.tdo.terras_do_ocaso": AchievementReward(4740, 1, 3, 2),  # Grande
    "feat.nareth.primeiro_meridiano": AchievementReward(9780, 3, 2, 1),  # Médio
    "feat.nareth.andarilho_de_nareth": AchievementReward(9780, 3, 2, 1),  # Médio
    "feat.nareth.sob_o_mesmo_eixo": AchievementReward(5220, 3, 1, 0),  # Pequeno
    "feat.nareth.a_camara_se_cala": AchievementReward(9780, 3, 2, 1),  # Médio
    "feat.nareth.o_que_retorna": AchievementReward(9780, 3, 2, 1),  # Médio
    "feat.nareth.referencia_afundada": AchievementReward(9780, 3, 2, 1),  # Médio
    "feat.nareth.eixos_fraturados": AchievementReward(9780, 3, 2, 1),  # Médio
    "feat.nareth.cacador_de_nareth": AchievementReward(9780, 3, 2, 1),  # Médio
    "feat.nareth.horizonte_sem_norte": AchievementReward(5220, 3, 1, 0),  # Pequeno
    "feat.nareth.a_medida_que_permanece": AchievementReward(5220, 3, 1, 0),  # Pequeno
    "feat.nareth.os_caminhos_que_nao_coincidem": AchievementReward(5220, 3, 1, 0),  # Pequeno
    "feat.nareth.a_rede_mede_ainda": AchievementReward(5220, 3, 1, 0),  # Pequeno
    "feat.nareth.planicies_de_nareth": AchievementReward(19560, 3, 3, 2),  # Grande
    "feat.vde.o_berco_silencia": AchievementReward(5430, 2, 2, 1),  # Médio
    "feat.vde.aquilo_que_pende": AchievementReward(5430, 2, 2, 1),  # Médio
    "feat.vde.sob_as_raizes": AchievementReward(2900, 2, 1, 0),  # Pequeno
    "feat.vde.o_no_antigo": AchievementReward(5430, 2, 2, 1),  # Médio
    "feat.vde.raizes_fraturadas": AchievementReward(5430, 2, 2, 1),  # Médio
    "feat.vde.a_pedra_que_ainda_guarda": AchievementReward(2900, 2, 1, 0),  # Pequeno
    "feat.vde.vales_dos_enforcados": AchievementReward(10860, 2, 3, 2),  # Grande
    "feat.vde.a_rede_nao_dorme": AchievementReward(2900, 2, 1, 0),  # Pequeno
    "feat.vde.nomes_presos_madeira": AchievementReward(2900, 2, 1, 0),  # Pequeno
    "feat.varzeas.agua_de_ferro": AchievementReward(15420, 4, 2, 1),  # Médio
    "feat.varzeas.entre_os_diques": AchievementReward(8220, 4, 1, 0),  # Pequeno
    "feat.varzeas.o_pulso_sob_a_lama": AchievementReward(15420, 4, 2, 1),  # Médio
    "feat.varzeas.hortos_vazios": AchievementReward(15420, 4, 2, 1),  # Médio
    "feat.varzeas.nome_recuperado": AchievementReward(8220, 4, 1, 0),  # Pequeno
    "feat.varzeas.transferencia": AchievementReward(15420, 4, 2, 1),  # Médio
    "feat.varzeas.sem_paciente": AchievementReward(15420, 4, 2, 1),  # Médio
    "feat.varzeas.fluxo_contido": AchievementReward(15420, 4, 2, 1),  # Médio
    "feat.varzeas.persistencia_tem_preco": AchievementReward(15420, 4, 2, 1),  # Médio
    "feat.varzeas.quarentena_encerrada": AchievementReward(15420, 4, 2, 1),  # Médio
    "feat.varzeas.matriz_silenciada": AchievementReward(15420, 4, 2, 1),  # Médio
    "feat.varzeas.naturalista_das_varzeas": AchievementReward(15420, 4, 2, 1),  # Médio
    "feat.varzeas.cartografo_carmesim": AchievementReward(15420, 4, 2, 1),  # Médio
    "achievement.altos.ordens_emergencia": AchievementReward(22350, 5, 2, 1),  # Médio
    "achievement.altos.continuidade_custo": AchievementReward(22350, 5, 2, 1),  # Médio
    "achievement.altos.desvelados": AchievementReward(22350, 5, 2, 1),  # Médio
    "achievement.altos.cartas_emergencia": AchievementReward(11920, 5, 1, 0),  # Pequeno
    "achievement.altos.dissidencia": AchievementReward(11920, 5, 1, 0),  # Pequeno
    "achievement.altos.ordem_restou": AchievementReward(22350, 5, 2, 1),  # Médio
    "achievement.altos.antes_convergencia": AchievementReward(22350, 5, 2, 1),  # Médio
    "achievement.altos.colosso_silenciado": AchievementReward(22350, 5, 2, 1),  # Médio
    "achievement.altos.regiao": AchievementReward(44700, 5, 3, 2),  # Grande
    "achievement.altos.cartografo_peso": AchievementReward(22350, 5, 2, 1),  # Médio
    "achievement.altos.pedreira_primeira": AchievementReward(22350, 5, 2, 1),  # Médio
    "achievement.confins.primeira_marcha": AchievementReward(29680, 6, 2, 1),  # Médio
    "achievement.confins.fratura_observada": AchievementReward(29680, 6, 2, 1),  # Médio
    "achievement.confins.avesso_nomeado": AchievementReward(29680, 6, 2, 1),  # Médio
    "achievement.confins.ancora_compreendida": AchievementReward(29680, 6, 2, 1),  # Médio
    "achievement.confins.cadeia_ruptura": AchievementReward(29680, 6, 2, 1),  # Médio
    "achievement.confins.regente_primeira": AchievementReward(29680, 6, 2, 1),  # Médio
    "achievement.confins.s36": AchievementReward(29680, 6, 2, 1),  # Médio
    "achievement.confins.regiao": AchievementReward(59370, 6, 3, 2),  # Grande
    "achievement.confins.contradicoes_estavel": AchievementReward(29680, 6, 2, 1),  # Médio
    "feito_cr01_multidao": AchievementReward(29680, 6, 2, 1),  # Médio
    "feito_cr01_escriba": AchievementReward(29680, 6, 2, 1),  # Médio
    "feito_cr01_mestre_de_turno": AchievementReward(29680, 6, 2, 1),  # Médio
    "feito_cr01_aguarda_resposta": AchievementReward(29680, 6, 2, 1),  # Médio
    "feito_cr01_respondeu_ao_eco": AchievementReward(15830, 6, 1, 0),  # Pequeno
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
