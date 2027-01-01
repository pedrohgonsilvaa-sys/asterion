# Começo mais justo e escala ×10 (v1.169, 2027-01-01)

**Situação:** implementado no ramo `claude/ecstatic-knuth-fthxfd`. Não publicado. As regras e os números estão em `docs/DECISIONS.md`, seção "v1.169"; os vigentes são os do código.

## 1. Lutas do Nv. 1 ao 10

Derrota em %, equipamento do nível (300 lutas por número antes, 240 depois; erro de até 3 pontos).

| Jogador | Nv. 1 antes | Nv. 1 depois | Nv. 3 antes | Nv. 3 depois |
|---|---|---|---|---|
| Só ataca | 33 | 27 | 26 | 19 |
| Alterna Atacar e Defender | 94 | 21 | 81 | 16 |
| Arte sempre que pronta | 21 | 10 | 18 | 8 |
| Arte e Poção | 9 | 1 | 3 | 2 |

Jornada do Nv. 1 ao 10, com Poções, Coroas e drops (36 jornadas por linha; mortes é a mediana):

| Jogador | Mortes antes | Mortes depois | Lutas antes | Lutas depois |
|---|---|---|---|---|
| Só ataca | 39 | 32 | 210 | 202 |
| Arte e Poção, descansa com menos da metade | 32 | 16 | 196 | 178 |
| Arte e Poção, descansa sempre | 8 | 2 | 168 | 160 |

A jornada não conta os drops voltados para a Classe nem o Braseiro para feridos, que ajudam mais.

A jornada foi medida antes da progressão mais lenta (nível pede 2,5x o XP, equipamento cai em 6/10/20%), que entrou na `main` em paralelo. Com ela, são cerca de 2,5 vezes mais lutas, e portanto mais mortes, até o Nv. 10. Não foi medida de novo.

## 2. Desbravar do Nv. 12 em diante

Os monstros ganharam HP e dano para compensar as Artes. Derrota do jogador comum (240 a 288 lutas): Nv. 12 de 1,7 para 6,6; Nv. 20 de 6,2 para 6,9; Nv. 34 de 5,4 para 6,2; Nv. 54 de 7,1 para 4,5.

## 3. Chefes

- Covil sozinho, vitória do comum com o reforço cheio (48 lutas): Nv. 28 de 90 para 77; Nv. 38 de 73 para 88; Nv. 48 de 67 para 81; Nv. 58 de 69 para 67. O reforço foi aliviado até o Nv. 30 depois dessa medição, que não foi repetida.
- Juramento sozinho (24 lutas): Nv. 30 de 12 para 17; Nv. 60 de 21 para 25.
- Masmorras: o comum vence sempre, antes e depois.
- Provação: igual, menos a 3ª etapa do Oráculo. Ali o jogador simulado acaba a luta antes de cumprir a lição (aprovação do comum de 92 para perto de 55). Quem segue a tela (Sinal Funesto, Ruína Predita, Defender) cumpre em 3 rodadas.

## 4. PvP

Fatores recalibrados com `scripts/precisao_pvp.py` e `scripts/sim_pvp.py`. Vitórias por Caminho na Arena 1x1, antes e depois do ajuste (792 lutas por nível, erro de 4,4 pontos):

| Nível | Antes do ajuste | Depois |
|---|---|---|
| 10 | 33 a 64% | 46 a 58% |
| 20 | 40 a 64% | 42 a 59% |
| 30 | 35 a 61% | 39 a 60% |
| 40 | 21 a 65% | 42 a 61% |
| 50 | 24 a 68% | 45 a 58% |
| 60 | 39 a 66% | 41 a 64% |

Os "depois" são do último passo da calibração, não de um sorteio novo.

## 5. O que não foi medido

- Flagelos e Ruptura do Véu. Os Flagelos ganharam 8% de HP por estimativa; o Véu não mudou.
- Batalha de Guildas: os fatores acompanham a mudança da Arena, sem medição própria.
- PvPvE, e Classe sem Caminho do Nv. 10 em diante: sem medição.
- Personagem com Runas e Encantamentos de topo contra Chefes.

## 6. Depois (v1.170)

A v1.169 foi medida com itens Raros +3 e joias do Nv. 11 em diante, e escondeu um muro para quem só tem item Comum. Os números acima de HP e dano dos monstros não valem mais. Medir agora com `scripts/sim_tres_jogadores.py` (jogador fraco, médio e bem equipado).
