"""Sets de Flagelo e de Masmorra: bônus por 2 e 4 peças (fase 6, autor, 2026-12-31).

Entre jogadores vale metade; os efeitos de "sim ou não" acontecem em metade das vezes.
"""

from __future__ import annotations

# Região da peça de Flagelo (``equipment.flagelo.<região>.…``) -> set.
FLAGELO_SET_OF_REGION = {
    "tdo": "varkhenn",
    "vde": "nharvek",
    "nareth": "azharel",
    "varzeas": "hemrath",
    "altos": "korvann",
    "confins": "vaelith",
}
# Família da Masmorra -> set (``equipment.<set>.…``).
DUNGEON_SET_OF_FAMILY = {
    "dungeon.tdo.cripta_ocaso": "cripta",
    "dungeon.tdo.galerias_vigia": "sentinela_vigia",
    "dungeon.vde.fosso_raizes": "fosso",
    "dungeon.vde.santuario_no_antigo": "santuario",
    "dungeon.nareth.galerias_meridiano": "meridiano",
    "dungeon.nareth.observatorio_afundado": "observatorio",
    "dungeon.varzeas.enfermaria_afundada": "enfermaria",
    "dungeon.varzeas.cisterna_transferencia": "cisterna",
    "dungeon.altos.pedreira_contrapeso": "pedreira",
    "dungeon.altos.bastilha_profunda": "bastilha",
    "dungeon.confins.arquivo_retorno": "arquivo",
    "dungeon.confins.camara_contradicoes": "camara",
}

# set -> (nome, (texto 2, valor 2), (texto 4, valor 4))
SETS: dict[str, tuple[str, tuple[str, str], tuple[str, str]]] = {
    "varkhenn": ("Conjunto de Varkhenn",
        ("causa +10% de dano de Queimadura, Veneno e Sangramento", "0.10"),
        ("suas Artes de dano têm 50% de chance de aplicar Queimadura", "0.50")),
    "nharvek": ("Conjunto de Nharvek",
        ("causa +8% de dano em alvo com atributo reduzido", "0.08"),
        ("ao bloquear, o atacante perde 10% de ataque por 2 turnos", "0.10")),
    "azharel": ("Conjunto de Azharel",
        ("tem +3% de Crítico", "3"),
        ("um Crítico adianta 1 turno da recarga de uma Arte (1 vez por turno)", "1")),
    "hemrath": ("Conjunto de Hemrath",
        ("ao derrotar um inimigo, causa +8% de dano por 2 turnos", "0.08"),
        ("a cura acima da Vida cheia vira Barreira (até 10% da Vida)", "0.10")),
    "korvann": ("Conjunto de Korvann",
        ("ao Defender, ganha Barreira de 4% da Vida", "0.04"),
        ("causa +12% de dano enquanto tiver Barreira", "0.12")),
    "vaelith": ("Conjunto de Vaelith",
        ("seus Críticos causam +12% de dano", "0.12"),
        ("alternar entre ataque comum e Arte dá +10% de dano", "0.10")),
    "cripta": ("Conjunto da Cripta do Ocaso",
        ("ao derrotar um inimigo, recupera 4% da Vida", "0.04"),
        ("ao derrotar um inimigo, o próximo golpe causa +20% de dano", "0.20")),
    "sentinela_vigia": ("Conjunto das Galerias do Vigia",
        ("Defender reduz mais 8% do dano", "0.08"),
        ("o golpe depois de Defender causa +20% de dano", "0.20")),
    "fosso": ("Conjunto do Fosso das Raízes",
        ("seu Veneno dura 1 turno a mais", "1"),
        ("causa +10% de dano em alvo com 2 ou mais acúmulos de Veneno", "0.10")),
    "santuario": ("Conjunto do Santuário do Nó",
        ("cura aliados em +8%", "0.08"),
        ("o aliado que você cura causa +6% de dano por 2 turnos", "0.06")),
    "meridiano": ("Conjunto das Galerias do Meridiano",
        ("causa +10% de dano em alvo acima de 90% da Vida", "0.10"),
        ("causa +10% de dano se não sofreu dano desde a última ação", "0.10")),
    "observatorio": ("Conjunto do Observatório Afundado",
        ("tem +1,5% de Esquiva", "1.5"),
        ("ao esquivar, o próximo golpe é Crítico", "1")),
    "enfermaria": ("Conjunto da Enfermaria Afundada",
        ("seu frasco de cura também remove 1 efeito negativo", "1"),
        ("ao usar um frasco, ganha Barreira de 6% da Vida", "0.06")),
    "cisterna": ("Conjunto da Cisterna de Transferência",
        ("causa +10% de dano com óleos e arremessáveis", "0.10"),
        ("usar um consumível adianta 1 turno da recarga das Artes", "1")),
    "pedreira": ("Conjunto da Pedreira do Contrapeso",
        ("tem +2% de Bloqueio", "2"),
        ("ao bloquear, ganha Barreira de 4% da Vida (1 vez por turno)", "0.04")),
    "bastilha": ("Conjunto da Bastilha Profunda",
        ("causa +6% de dano com menos de 50% da Vida", "0.06"),
        ("com menos de 50% da Vida, recupera 4% do dano causado", "0.04")),
    "arquivo": ("Conjunto do Arquivo do Retorno",
        ("suas Artes causam +4% de dano", "0.04"),
        ("cada 3ª Arte causa +25% de dano", "0.25")),
    "camara": ("Conjunto da Câmara das Contradições",
        ("causa +4% de dano e recebe +3% de dano", "0.04"),
        ("causa mais +8% de dano e recebe mais +5% de dano", "0.08")),
}
# Dano a mais recebido pelo risco da Câmara, por patamar.
CAMARA_TAKEN = {2: "0.03", 4: "0.05"}
# Bônus que são atributo (pontos percentuais), não efeito de golpe.
STAT_BONUSES = {
    "crit": "conjunto_azharel_2",
    "evasion": "conjunto_observatorio_2",
    "block": "conjunto_pedreira_2",
}

# Queda no fim da Masmorra, por membro, além do item garantido da Região (autor, 2026-12-31):
# um sorteio só, então cai a peça do set, ou a Receita dela, ou nada.
# Igual na Masmorra, no Flagelo e na Ruptura; a Receita cai mais que a peça (autor, 2027-01-01).
SET_PIECE_CHANCE = 12
SET_RECIPE_CHANCE = 15
# Nome das peças: a palavra da peça mais o sufixo do set.
DUNGEON_SET_SUFFIX = {
    "cripta": "da Cripta",
    "sentinela_vigia": "do Sentinela",
    "fosso": "do Fosso",
    "santuario": "do Santuário",
    "meridiano": "das Agulhas",
    "observatorio": "do Observatório",
    "enfermaria": "da Enfermaria",
    "cisterna": "da Cisterna",
    "pedreira": "da Pedreira",
    "bastilha": "da Bastilha",
    "arquivo": "do Arquivo",
    "camara": "da Câmara",
}
