# A Ruptura do Véu: medição de balanceamento

Gerado por `tests/veu_balance.py` (determinístico). Meta: META_BOSS_SOULSLIKE.
Perfil (motor real, Nv.30): HP 224, DEF 29, ataque 22, Poção 50, Artes: impacto_resoluto 29·3; golpe_de_guarda 24·2; quebra_postura 20·3

## TTK por Núcleo (min), jogadores no Núcleo: metade

| N | A | B | C | D | E | F | G | H | I | máx ÷ mín |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 10 | 19.0 | 19.5 | 15.5 | 19.0 | 17.5 | 17.5 | 16.5 | 15.0 | 15.0 | 1.30 |
| 20 | 14.0 | 13.0 | 12.0 | 13.5 | 12.0 | 13.5 | 13.0 | 13.0 | 13.0 | 1.17 |
| 30 | 12.0 | 12.5 | 12.0 | 11.5 | 11.0 | 13.5 | 12.0 | 12.5 | 12.0 | 1.23 |

## Mortes por jogador (e dano % do HP por rodada presente), jogadores: metade

| N | A | B | C | D | E | F | G | H | I |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 10 | 2.60 / 14.4% | 2.60 / 14.1% | 1.00 / 8.1% | 1.40 / 9.8% | 2.00 / 14.1% | 1.80 / 12.0% | 1.40 / 10.1% | 1.00 / 9.1% | 1.00 / 7.8% |
| 20 | 0.80 / 7.1% | 0.70 / 7.1% | 0.50 / 7.2% | 0.50 / 5.6% | 0.60 / 7.1% | 0.80 / 7.7% | 0.60 / 7.9% | 0.80 / 7.6% | 0.75 / 8.0% |
| 30 | 0.33 / 5.6% | 0.40 / 5.3% | 0.60 / 7.4% | 0.07 / 4.1% | 0.33 / 5.2% | 0.73 / 7.2% | 0.47 / 6.6% | 0.47 / 7.4% | 0.50 / 7.0% |

## TTK por Núcleo (min), jogadores no Núcleo: todos

| N | A | B | C | D | E | F | G | H | I | máx ÷ mín |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 10 | 7.0 | 7.0 | 6.5 | 7.0 | 6.0 | 7.0 | 6.0 | 7.0 | 15.0 | 2.50 |
| 20 | 6.0 | 6.0 | 7.0 | 6.0 | 5.0 | 6.5 | 5.5 | 6.5 | 13.0 | 2.60 |
| 30 | 5.5 | 6.0 | 6.5 | 5.5 | 4.5 | 6.5 | 5.0 | 6.5 | 12.0 | 2.67 |

## Mortes por jogador (e dano % do HP por rodada presente), jogadores: todos

| N | A | B | C | D | E | F | G | H | I |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 10 | 0.20 / 6.6% | 0.10 / 6.4% | 0.00 / 6.5% | 0.10 / 4.5% | 0.10 / 6.2% | 0.10 / 6.9% | 0.00 / 5.9% | 0.00 / 6.1% | 1.00 / 7.8% |
| 20 | 0.05 / 3.5% | 0.05 / 3.2% | 0.00 / 6.0% | 0.00 / 2.8% | 0.00 / 3.5% | 0.00 / 5.5% | 0.00 / 4.7% | 0.00 / 6.0% | 0.75 / 8.0% |
| 30 | 0.00 / 2.7% | 0.00 / 2.4% | 0.00 / 6.7% | 0.00 / 2.1% | 0.00 / 2.6% | 0.00 / 5.5% | 0.03 / 4.8% | 0.00 / 6.1% | 0.50 / 7.0% |

## Golpes isolados (N = 20, 10 alvos de vida cheia): % do HP do jogador por alvo

| Criatura | Ação | % HP |
|---|---|---:|
| VEU-01 | fechamento_subito | 39.3% |
| VEU-01 | mordida_vertical | 43.8% |
| VEU-02 | pulsacao_irregular | 33.9% |
| VEU-02 | pulso_de_carne | 42.4% |
| VEU-03 | impacto_costal | 42.4% |
| VEU-04 | mordida_lisa | 43.8% |
| VEU-04 | rosto_errado | 37.1% |
| VEU-05 | investida_invertida | 43.8% |
| VEU-06 | golpe_de_placa | 43.3% |
| VEU-07 | abertura | 23.2% |
| VEU-07 | chamado_oco | 17.4% |
| VEU-08 | mordida_cruzada | 35.3% |
| VEU-08 | mordida_tripla | 29.5% |
| VEU-09 | corte_de_ossatura | 43.8% |
| VEU-10 | abertura_interna | 43.8% |
| VEU-10 | golpe_da_casca | 32.6% |
| VEU-11 | arrasto | 36.2% |
| VEU-11 | fauce | 43.8% |
| VEU-12 | impacto_irregular | 35.3% |
| VEU-12 | onda_de_massa | 21.9% |
| VEU-12 | pressao_de_massa | 43.8% |
| VEU-12 | torcao | 28.6% |
| VEU-13 | estalo_vertebral | 44.6% |
| VEU-14 | esmagamento | 44.2% |
| VEU-15 | costelas_abertas | 28.6% |
| VEU-15 | golpe_do_portador | 43.8% |
| VEU-15 | movimento_interno | 39.3% |
| VEU-16 | falha_de_contorno | 24.6% |
| VEU-16 | golpe_ausente | 29.0% |
| VEU-17 | golpe_de_testemunho | 29.0% |
| VEU-17 | observacao_total | 20.5% |
| VEU-18 | golpe_da_margem | 32.1% |
| VEU-18 | linha_impossivel | 27.7% |
| VEU-18 | medida_contraditoria | 29.0% |
| VEU-18 | preparar_a_ruptura | 56.2% |

## Preparada do Chefe (VEU-18, Preparar a Ruptura)

- sem Defender: 56.2% do HP (meta 45 a 60%)
- com Defender: 31.2% do HP (meta 25 a 35%)

## Conferência com a meta (jogadores no Núcleo: metade; Chefe: todos)

- maior golpe comum: 44.6% (meta <= 45%)
- N=10 Núcleo A: TTK 19.0 min (ok 18-26); mortes/jogador 2.60 (ok 1.0-3.5)
- N=10 Núcleo B: TTK 19.5 min (ok 18-26); mortes/jogador 2.60 (ok 1.0-3.5)
- N=10 Núcleo C: TTK 15.5 min (FORA 18-26); mortes/jogador 1.00 (ok 1.0-3.5)
- N=10 Núcleo D: TTK 19.0 min (ok 18-26); mortes/jogador 1.40 (ok 1.0-3.5)
- N=10 Núcleo E: TTK 17.5 min (FORA 18-26); mortes/jogador 2.00 (ok 1.0-3.5)
- N=10 Núcleo F: TTK 17.5 min (FORA 18-26); mortes/jogador 1.80 (ok 1.0-3.5)
- N=10 Núcleo G: TTK 16.5 min (FORA 18-26); mortes/jogador 1.40 (ok 1.0-3.5)
- N=10 Núcleo H: TTK 15.0 min (FORA 18-26); mortes/jogador 1.00 (ok 1.0-3.5)
- N=10 Núcleo I: TTK 15.0 min (FORA 18-26); mortes/jogador 1.00 (ok 1.0-3.5)
- N=20 Núcleo A: TTK 14.0 min (FORA 9-13); mortes/jogador 0.80 (ok 0.3-1.5)
- N=20 Núcleo B: TTK 13.0 min (ok 9-13); mortes/jogador 0.70 (ok 0.3-1.5)
- N=20 Núcleo C: TTK 12.0 min (ok 9-13); mortes/jogador 0.50 (ok 0.3-1.5)
- N=20 Núcleo D: TTK 13.5 min (FORA 9-13); mortes/jogador 0.50 (ok 0.3-1.5)
- N=20 Núcleo E: TTK 12.0 min (ok 9-13); mortes/jogador 0.60 (ok 0.3-1.5)
- N=20 Núcleo F: TTK 13.5 min (FORA 9-13); mortes/jogador 0.80 (ok 0.3-1.5)
- N=20 Núcleo G: TTK 13.0 min (ok 9-13); mortes/jogador 0.60 (ok 0.3-1.5)
- N=20 Núcleo H: TTK 13.0 min (ok 9-13); mortes/jogador 0.80 (ok 0.3-1.5)
- N=20 Núcleo I: TTK 13.0 min (ok 9-13); mortes/jogador 0.75 (ok 0.3-1.5)
