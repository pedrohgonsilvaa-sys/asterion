# Balanceamento geral, 3ª fase (2026-12-24)

**Situação:** implementado no ramo `feat/balanceamento-geral-2`. Não publicado.
Continua o relatório de 2026-12-22. O autor deu liberdade para os números e pediu para manter a UI.

## 1. O problema encontrado

As medições anteriores usavam um personagem sem joias, sem Caminho e sem Talentos. Com o
personagem completo, a derrota no Desbravar era quase 0% do Nv.8 em diante.

A referência agora é o **personagem típico**: equipamento Raro +3, com peças 3 níveis atrás, joias,
Caminho e Talentos (`scripts/sim_jogador_real.py`).

## 2. O que mudou

| Assunto | Mudança | Onde fica |
|---|---|---|
| Inimigos do Desbravar | do Nv.5 em diante, mais dano (até +40%) e mais vida (até +18%) | `FIELD_DAMAGE`, `FIELD_HP` |
| Fim de cada Região | reforço de dano de 40% para 65% | `REGION_END_DAMAGE` |
| Desbravar em grupo | inimigos escalam mais por jogador | `application/group_hunts.py` |
| Masmorras | mais leves sozinho; em grupo, salas e Chefe crescem com o tamanho | `DUNGEON_ROOM`, `DUNGEON_BOSS` |
| Cripta (primeira Masmorra) | salas e Chefe mais leves, porque ninguém tem Caminho ainda | `domain/tdo_crypt.py` |
| Juramento, Expedição e covil da história | escala por tamanho do grupo e por nível | `domain/oaths.py`, `expeditions.py`, `story_lair.py` |
| Flagelos | ATQ dos 6 subiu de 12% a 30% | `domain/flagelos.py` |
| Talentos | cerca de 37 bônus condicionais subiram para perto do dobro | `domain/talents.py`, `combat.py` |
| PvP | fatores por Classe e Caminho refeitos para turnos simultâneos | `PVP_CLASS_DAMAGE`, `PVP_PATH_DAMAGE` |

## 3. Sem mudança

- **Ritmo de XP:** jogador ativo chega ao Nv.10 em 3,4 dias, ao Nv.30 em 18,5 e ao Nv.60 em 53,5.
  Casual: 9,8, 52 e 140 dias. Os inimigos ficaram mais fortes, mas a XP por luta é a mesma
  (`fights_factor`, em `domain/leveling.py`).
- **Coroas:** coerentes na conferência por fórmula. Contratos seguem em 8%.
- **Ruptura do Véu:** com 10 jogadores cai em 12,5 a 17 minutos, um pouco abaixo da meta de 18.

## 4. Medições

"Normal" usa Arte e Poção de forma simples; "bom" escolhe a melhor ação.

**Desbravar solo, derrota:** normal 8 a 25%, bom 2 a 13% (120 lutas por nível). Nv.1: 18%. Nv.3: 26%.

**Masmorras, vitória normal/bom.** Amostra pequena (de 2 a 12 lutas por célula); serve para achar
extremos, não para diferenças finas.

| Masmorras | 1 jogador | 2 a 4 jogadores |
|---|---|---|
| Cripta | 0/16 | 2j 33/88; 3j e 4j 100/100 |
| Galerias, Fosso, Santuário, Nareth, Altos e Arquivo | muito difícil no normal; 16 a 100 no bom | 0 a 100 no normal; 50 a 100 no bom |
| Várzeas: Enfermaria | 37/62 | 3j 100/100 |
| Várzeas: Cisterna | 75/100 (a mais fácil sozinho) | 3j 100/100 |
| Contradições | 0/75 | 0 a 50 no normal; 50 a 100 no bom (só 2 ou 3 lutas) |

**Chefes de grupo, vitória normal/bom:** Juramento 65/90 com 3 e 73/92 com 4 (solo 25/81);
Expedição 62/88 com 3 e 56/91 com 4 (solo 78/92).

**Flagelos:** com 20 jogadores caem em 9 a 11 minutos; com 10, em 19,5 a 22,5 minutos.

**PvP na Arena, turnos simultâneos** (menor e maior média de vitória; margem de 3 a 4 pontos):

| Nível | Classes antes | Classes depois | Caminhos antes | Caminhos depois |
|---|---|---|---|---|
| 1 | 31 a 65 | 39 a 57 | não há | não há |
| 5 | 30 a 92 | 39 a 58 | não há | não há |
| 10 | 3 a 88 | 44 a 62 | 16 a 83 | 45 a 55 |
| 15 | não medido | não medido | 30 a 78 | 35 a 59 |
| 20 | 16 a 82 | 43 a 54 | 31 a 78 | 44 a 56 |
| 25 | não medido | 36 a 60 | não medido | 39 a 59 |
| 30 | não medido | 45 a 54 | não medido | 44 a 58 |
| 45 | não medido | 46 a 52 | não medido | 44 a 57 |
| 50 | não medido | 46 a 56 | não medido | 44 a 62 |
| 60 | não medido | 40 a 55 | não medido | 40 a 58 |

Lendários no espelho do Nv.35: de 53 a 59% (sem Lendário, 54%). Nenhum foi alterado.

## 5. Limites

- **PvP, confrontos diretos:** a média é justa, mas alguns pares seguem desiguais, até 100%
  (Luminar contra Sentinela no Nv.50, Guardião contra Rúnico no Nv.25). O fator de dano só mexe na
  média; corrigir os pares exige mudar mecânica.
- **PvP, outras montagens:** com outros Talentos ou Épico +6, a faixa abre para 31 a 70%.
- **Batalha de Guildas:** usa os mesmos fatores, mas tem outro motor. No 1 contra 1, os Caminhos
  vão de 27 a 77%. Lutas em time e o PvPvE não foram medidos.
- São simulações: falta sentir o jogo no bot beta.
- Em grupo, a derrota faz cair o XP do nível; no solo, não. Já era assim e não foi alterado.

## 6. Como medir

`scripts/sim_jogador_real.py` (solo), `sim_chefes.py` (Masmorra, Juramento, Expedição, covil e
grupo), `sim_pvp.py` e `sim_caminhos.py` (PvP), `sim_progressao.py` (XP e Coroas),
`tests/flagelo_balance.py` e `tests/veu_balance.py` (chefes de evento).
