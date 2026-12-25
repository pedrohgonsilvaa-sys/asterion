# Balanceamento geral, 4ª fase (2026-12-24)

**Situação:** implementado no ramo `feat/balanceamento-geral-3` (v1.128). Não publicado.
Continua `BALANCEAMENTO_GERAL_2026-12-24.md`. Os números ficam em `src/asterion/domain/balance.py`.

**Referência nova (Pedro):** 20 a 30 jogadores no total, de níveis diferentes. Os eventos são
medidos com cerca de 5 jogadores juntos.

## 1. O que mudou

| Assunto | Antes | Depois |
|---|---|---|
| Flagelos | reforço por tempo (+80% de HP e +30% de ATQ) | sem reforço |
| Flagelos, HP e ATQ | 100% | HP 30%, ATQ 75% |
| Ruptura do Véu com menos de 20 jogadores | HP cheio | HP menor (60% com 5) |
| Masmorras, 1 jogador | salas 0,76; Chefe 0,80 | 0,75; 0,78 |
| Masmorras, 2 jogadores (HP, ATQ) | salas 1,35 e 1,25; Chefe 1,05 e 1,12 | 1,34 e 1,23; 1,04 e 1,10 |
| Cripta sozinho (HP, ATQ) | 1 e 1 | 0,88 e 0,80 |
| Cisterna sozinho (HP, ATQ) | 1 e 1 | 1,08 e 1,14 |
| Contradições (HP, ATQ) | 1 e 1 | 0,97 e 0,95 |
| Cura no PvP | 75% | 50% |
| Barreira no PvP | 100% | 50% |
| Virada no PvP | não havia | quem tem menos vida causa até 40% a mais |
| Variação do golpe no PvP | não havia | até 20% para mais ou para menos |
| Fatores de dano por Classe e Caminho | Classe x Caminho | um fator por Caminho, refeito; a Batalha de Guildas tem tabela própria |
| Batalha de Guildas, golpe de quem caiu na rodada | dano cheio | metade |
| Garra Funda | +6% de dano | +12% |
| Primeiro Nó | 1 turno a menos | 2 turnos a menos |
| Passos Eternos | +2% de AGI por turno, até 10% | +1% de Esquiva por turno, até 6% |
| Mãos Tardias | +10% | +25% |
| Coração Salgado | cura 2% | cura 3% |

Um Flagelo vivo passa aos números novos no primeiro ciclo do bot: mantém a fração da vida e perde
o reforço.

## 2. Medições

"Normal" joga de forma simples; "bom" escolhe a melhor ação. A validação usou sorteio diferente do
da calibração.

**Flagelos, minutos até cair** (os 6; "fraco" = 25% menos dano e 15% menos HP):

| Jogadores | Antes | Depois | Depois, grupo fraco |
|---|---|---|---|
| 3 | 79 a 97 | 21 a 26 | 32 a 38 |
| 5 | 44 a 51 | 12 a 14 | 17 a 20 |
| 8 | 24 a 30 | 7 a 8 | 10 a 12 |
| 15 | 12 a 15 | 4 a 5 | 6 |

Com o reforço máximo da regra antiga, o tempo dobrava (5 jogadores: 86 a 101).

**Ruptura do Véu, evento inteiro (limite de 60 min):** 3 jogadores 58 para 33 min; 5, 47 para 29;
8, 41 para 30; 20, 35 sem mudança. Grupo fraco: 3, 86 para 47; 5, 69 para 41; 20, 50.

**Masmorras, % de vitória normal/bom.** Antes: 20 lutas por caso. Depois: 30 lutas (3 e 4
jogadores não foram remedidos, porque só mudaram nas Contradições).

| Masmorra | 1j antes | 1j depois | 2j antes | 2j depois | 3j | 4j |
|---|---|---|---|---|---|---|
| Cripta | 15/60 | 60/93 | 55/90 | 70/93 | 100/100 | 100/100 |
| Galerias | 5/40 | 20/43 | 50/95 | 50/97 | 50/100 | 35/100 |
| Fosso | 15/65 | 27/73 | 50/70 | 50/80 | 90/95 | 95/100 |
| Santuário | 5/75 | 30/80 | 95/100 | 100/100 | 100/100 | 100/100 |
| Meridiano | 20/95 | 30/97 | 60/100 | 73/100 | 80/100 | 95/100 |
| Observatório | 0/60 | 17/40 | 25/85 | 37/97 | 60/80 | 65/75 |
| Enfermaria | 35/65 | 40/87 | 25/95 | 67/93 | 100/100 | 85/100 |
| Cisterna | 35/100 | 40/100 | 80/100 | 93/100 | 80/100 | 40/100 |
| Pedreira | 15/45 | 10/57 | 35/95 | 47/93 | 90/100 | 45/100 |
| Bastilha | 45/100 | 80/100 | 50/95 | 60/97 | 95/95 | 75/95 |
| Arquivo | 55/100 | 97/100 | 55/100 | 80/100 | 85/100 | 90/95 |
| Contradições | 5/60 | 17/83 | 10/70 | 57/97 | 25/80 para 60/90 | 10/80 para 67/97 |

A Cripta e a Cisterna "antes" já traziam o ajuste próprio desta fase. Na v1.126 a Cripta sozinho
dava 0/17 e a Cisterna 75/100.

**Arena, médias de vitória e pares acima de 75%:**

| Nível | Grupo | Antes | Depois |
|---|---|---|---|
| 1 | Classes | 45 a 58, 1 par (pior 88) | 45 a 56, nenhum (pior 72) |
| 5 | Classes | 38 a 65, 3 pares (pior 85) | 46 a 54, nenhum (pior 65) |
| 10 | Classes | 46 a 58, 4 pares (pior 98) | 45 a 57, nenhum (pior 72) |
| 15 | Classes | 20 a 78, 7 pares (pior 100) | 43 a 58, nenhum (pior 72) |
| 20 | Classes | 45 a 54, 5 pares (pior 98) | 39 a 55, 1 par (pior 78) |
| 25 | Classes | 46 a 56, nenhum (pior 72) | não medido |
| 30 | Classes | 46 a 58, 1 par (pior 80) | 48 a 53, nenhum (pior 68) |
| 40 | Classes | 15 a 78, 8 pares (pior 100) | 42 a 56, nenhum (pior 72) |
| 50 | Classes | 42 a 58, 5 pares (pior 98) | 41 a 55, 1 par (pior 78) |
| 60 | Classes | 42 a 58, 6 pares (pior 98) | 46 a 56, nenhum (pior 73) |
| 10 | Caminhos | 43 a 58, 9 pares (pior 88) | 42 a 57, 1 par (pior 78) |
| 15 | Caminhos | 44 a 59, 10 pares (pior 100) | 47 a 54, nenhum (pior 75) |
| 20 | Caminhos | 43 a 55, 15 pares (pior 100) | 45 a 56, 2 pares (pior 80) |
| 25 | Caminhos | 42 a 58, 8 pares (pior 100) | 45 a 55, 1 par (pior 78) |
| 30 | Caminhos | 45 a 57, 8 pares (pior 100) | 41 a 55, 4 pares (pior 85) |
| 35 | Caminhos | não medido | 41 a 54, 2 pares (pior 85) |
| 45 | Caminhos | 42 a 56, 14 pares (pior 96) | 46 a 55, 1 par (pior 78) |
| 50 | Caminhos | 45 a 57, 9 pares (pior 92) | 45 a 55, 2 pares (pior 82) |
| 60 | Caminhos | 43 a 55, 12 pares (pior 96) | 38 a 57, 4 pares (pior 88) |

Antes: 40 lutas por par nas Classes e 24 nos Caminhos. Depois: 60 e 40, com outro sorteio (margem de
2 a 3 pontos na média e de 6 a 8 no par).

Com outros Talentos ou Épico +6 (10 lutas por par, Nv.25, 45 e 60): médias de 34 a 67%; na v1.126,
31 a 70%.

**Batalha de Guildas** (550 a 750 lutas por formato, 5 níveis):

| Formato | Antes | Depois | Empates |
|---|---|---|---|
| 1x1 (Campeão) | 34 a 74 | 33 a 62 | 32% para 21% |
| 2x2 | 37 a 62 | 45 a 54 | 13% para 9% |
| 3x3 | 34 a 67 | 44 a 56 | 6% para 7% |

**PvPvE do Desbravar, vida inicial de 40 a 100%** (210 a 450 lutas por formato): 1x1 36 a 69 para
32 a 66; 2x2 22 a 60 para 38 a 66; 3x3 26 a 63 para 36 a 62; 4x4 27 a 61 para 38 a 58.

**Desbravar solo (não alterado), derrota:** normal 9 a 30%, bom 3 a 16%, com 1.440 lutas por nível.

**Lendários contra monstros, pontos de vida a mais no fim** (1.728 lutas por caso): Passos Eternos
+2,3 a +3,7; Coração Salgado +1,1 a +2,4; Mãos Tardias 0 a +1,4; Garra Funda 0 a +0,5; Primeiro Nó
0 a +0,4.

**Coroas:** 60 jogadores simulados por perfil. Sem sobra nem falta grave. O limite de 5 Poções por
dia deixa o jogador ativo sem a Poção desejada em 47 a 81% das lutas (casual: 11 a 36%).

## 3. Limites

- Arena: ainda sobram pares acima de 75% (o pior: Inquisidor contra Rúnico no Nv.60, 88%).
- Arena com outros Talentos ou Épico +6: a faixa quase não fechou.
- Batalha de Guildas 1x1 e PvPvE 1x1 seguem fora de 45 a 55%.
- Garra Funda e Primeiro Nó continuam fracos.
- Observatório e Pedreira são as mais duras sozinho; Bastilha e Arquivo, as mais fáceis.
- Com 15 ou mais jogadores juntos o Flagelo cai em 5 minutos: subir o HP quando o jogo crescer.
- O Flagelo e a Ruptura são medidos com um Sentinela típico; níveis misturados são aproximados.
- Fraturada e Ruptura das Masmorras não foram medidas: os jogadores não conseguem abri-las.
- São simulações: falta sentir o jogo no bot beta.

## 4. Como medir

`scripts/calibrar_pvp.py`, `calibrar_batalha.py`, `sim_times.py`, `sim_lendarios.py`,
`sim_pvp_causas.py`, `sim_coroas.py` e `sim_chefes.py --modo masmorra`.
