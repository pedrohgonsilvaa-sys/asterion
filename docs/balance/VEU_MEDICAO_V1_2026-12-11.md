# A Ruptura do Véu: medição de balanceamento

Gerado por `tests/veu_balance.py` (determinístico). Meta: META_BOSS_SOULSLIKE.
Perfil (motor real, Nv.30): HP 224, DEF 29, ataque 22, Poção 50, Artes: impacto_resoluto 29·3; golpe_de_guarda 24·2; quebra_postura 20·3

## TTK por Núcleo (min), jogadores no Núcleo: metade

| N | A | B | C | D | E | F | G | H | I | máx ÷ mín |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 10 | 10.5 | 11.5 | 10.5 | 11.0 | 13.5 | 10.5 | 12.5 | 10.5 | 12.5 | 1.29 |
| 20 | 9.0 | 9.0 | 9.5 | 9.0 | 11.0 | 9.0 | 11.0 | 9.0 | 11.5 | 1.28 |
| 30 | 8.0 | 9.0 | 9.5 | 8.5 | 10.5 | 8.5 | 10.0 | 9.0 | 11.5 | 1.44 |

## Mortes por jogador (e dano % do HP por rodada presente), jogadores: metade

| N | A | B | C | D | E | F | G | H | I |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 10 | 0.20 / 6.0% | 0.60 / 6.6% | 0.00 / 4.7% | 0.20 / 6.2% | 1.00 / 8.7% | 0.20 / 5.5% | 0.20 / 5.4% | 0.00 / 4.9% | 0.00 / 4.3% |
| 20 | 0.00 / 3.3% | 0.00 / 3.7% | 0.00 / 4.1% | 0.00 / 3.5% | 0.10 / 4.8% | 0.00 / 3.1% | 0.00 / 2.9% | 0.00 / 3.7% | 0.00 / 4.3% |
| 30 | 0.00 / 2.5% | 0.00 / 2.7% | 0.00 / 4.1% | 0.00 / 2.6% | 0.07 / 3.5% | 0.00 / 2.3% | 0.00 / 2.1% | 0.00 / 3.5% | 0.00 / 4.5% |

## TTK por Núcleo (min), jogadores no Núcleo: todos

| N | A | B | C | D | E | F | G | H | I | máx ÷ mín |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 10 | 5.0 | 5.5 | 5.5 | 5.0 | 5.5 | 5.0 | 5.5 | 5.0 | 12.5 | 2.50 |
| 20 | 4.5 | 5.0 | 5.0 | 4.0 | 4.5 | 4.5 | 5.0 | 4.5 | 11.5 | 2.88 |
| 30 | 4.0 | 4.0 | 5.0 | 4.0 | 4.5 | 4.5 | 4.5 | 4.5 | 11.5 | 2.88 |

## Mortes por jogador (e dano % do HP por rodada presente), jogadores: todos

| N | A | B | C | D | E | F | G | H | I |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 10 | 0.00 / 2.9% | 0.00 / 3.3% | 0.00 / 3.4% | 0.00 / 2.9% | 0.00 / 4.2% | 0.00 / 2.6% | 0.00 / 2.4% | 0.00 / 3.1% | 0.00 / 4.3% |
| 20 | 0.00 / 1.5% | 0.00 / 1.8% | 0.00 / 3.4% | 0.00 / 1.7% | 0.00 / 2.3% | 0.00 / 1.5% | 0.00 / 1.3% | 0.00 / 3.0% | 0.00 / 4.3% |
| 30 | 0.00 / 1.2% | 0.00 / 1.2% | 0.00 / 3.5% | 0.00 / 1.3% | 0.00 / 1.7% | 0.00 / 1.1% | 0.00 / 1.1% | 0.00 / 3.0% | 0.00 / 4.5% |

## Golpes isolados (N = 20, 10 alvos de vida cheia): % do HP do jogador por alvo

| Criatura | Ação | % HP |
|---|---|---:|
| VEU-01 | fechamento_subito | 19.2% |
| VEU-01 | mordida_vertical | 21.4% |
| VEU-02 | pulsacao_irregular | 15.6% |
| VEU-02 | pulso_de_carne | 19.6% |
| VEU-03 | impacto_costal | 17.4% |
| VEU-04 | mordida_lisa | 22.3% |
| VEU-04 | rosto_errado | 18.8% |
| VEU-05 | investida_invertida | 29.9% |
| VEU-06 | golpe_de_placa | 21.9% |
| VEU-07 | abertura | 12.5% |
| VEU-07 | chamado_oco | 9.4% |
| VEU-08 | mordida_cruzada | 21.0% |
| VEU-08 | mordida_tripla | 17.4% |
| VEU-09 | corte_de_ossatura | 21.4% |
| VEU-10 | abertura_interna | 28.6% |
| VEU-10 | golpe_da_casca | 21.4% |
| VEU-11 | arrasto | 24.6% |
| VEU-11 | fauce | 29.9% |
| VEU-12 | impacto_irregular | 24.1% |
| VEU-12 | pressao_de_massa | 29.9% |
| VEU-12 | torcao | 19.6% |
| VEU-13 | estalo_vertebral | 30.4% |
| VEU-14 | esmagamento | 21.0% |
| VEU-15 | golpe_do_portador | 30.8% |
| VEU-15 | movimento_interno | 27.7% |
| VEU-16 | falha_de_contorno | 12.5% |
| VEU-16 | golpe_ausente | 14.7% |
| VEU-17 | golpe_de_testemunho | 14.7% |
| VEU-17 | observacao_total | 10.3% |
| VEU-18 | golpe_da_margem | 21.9% |
| VEU-18 | linha_impossivel | 16.5% |
| VEU-18 | medida_contraditoria | 19.6% |
| VEU-18 | preparar_a_ruptura | 38.4% |

## Preparada do Chefe (VEU-18, Preparar a Ruptura)

- sem Defender: 38.4% do HP (meta 45 a 60%)
- com Defender: 21.0% do HP (meta 25 a 35%)

## Conferência com a meta (jogadores no Núcleo: metade; Chefe: todos)

- maior golpe comum: 30.8% (meta <= 45%)
- N=10 Núcleo A: TTK 10.5 min (FORA 18-26); mortes/jogador 0.20 (FORA 1.0-3.5)
- N=10 Núcleo B: TTK 11.5 min (FORA 18-26); mortes/jogador 0.60 (FORA 1.0-3.5)
- N=10 Núcleo C: TTK 10.5 min (FORA 18-26); mortes/jogador 0.00 (FORA 1.0-3.5)
- N=10 Núcleo D: TTK 11.0 min (FORA 18-26); mortes/jogador 0.20 (FORA 1.0-3.5)
- N=10 Núcleo E: TTK 13.5 min (FORA 18-26); mortes/jogador 1.00 (ok 1.0-3.5)
- N=10 Núcleo F: TTK 10.5 min (FORA 18-26); mortes/jogador 0.20 (FORA 1.0-3.5)
- N=10 Núcleo G: TTK 12.5 min (FORA 18-26); mortes/jogador 0.20 (FORA 1.0-3.5)
- N=10 Núcleo H: TTK 10.5 min (FORA 18-26); mortes/jogador 0.00 (FORA 1.0-3.5)
- N=10 Núcleo I: TTK 12.5 min (FORA 18-26); mortes/jogador 0.00 (FORA 1.0-3.5)
- N=20 Núcleo A: TTK 9.0 min (ok 9-13); mortes/jogador 0.00 (FORA 0.3-1.5)
- N=20 Núcleo B: TTK 9.0 min (ok 9-13); mortes/jogador 0.00 (FORA 0.3-1.5)
- N=20 Núcleo C: TTK 9.5 min (ok 9-13); mortes/jogador 0.00 (FORA 0.3-1.5)
- N=20 Núcleo D: TTK 9.0 min (ok 9-13); mortes/jogador 0.00 (FORA 0.3-1.5)
- N=20 Núcleo E: TTK 11.0 min (ok 9-13); mortes/jogador 0.10 (FORA 0.3-1.5)
- N=20 Núcleo F: TTK 9.0 min (ok 9-13); mortes/jogador 0.00 (FORA 0.3-1.5)
- N=20 Núcleo G: TTK 11.0 min (ok 9-13); mortes/jogador 0.00 (FORA 0.3-1.5)
- N=20 Núcleo H: TTK 9.0 min (ok 9-13); mortes/jogador 0.00 (FORA 0.3-1.5)
- N=20 Núcleo I: TTK 11.5 min (ok 9-13); mortes/jogador 0.00 (FORA 0.3-1.5)
