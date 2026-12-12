# O Despertar dos Flagelos — medição de balanceamento (V2)

Gerado por `tests/flagelo_balance.py` (determinístico; nenhum valor foi alterado).
Perfil de referência (decisão do autor, 2026-12-11): Sentinela no nível do Flagelo com equipamento Comum em todos os slots, um Talento (Resistência) por degrau implementado, três Artes de dano, Poção de Cura e Defender. Rodada de 30 s; morto volta em 2 min (4 rodadas) com vida cheia.
Política: Defender na Preparada; Poção se falta ao menos a cura; senão a Arte de maior
dano fora de recarga; senão Atacar. Poção: 3 por luta (decisão do autor).
O Flagelo começa cheio em cada escalonamento medido.

## Perfil do participante (motor real)

| Flagelo | Nv. | HP jogador | DEF | Esquiva | Ataque (média) | Ataque c/ ATQ −10% |
|---|---:|---:|---:|---:|---:|---:|
| Varkhenn | 10 | 92 | 14 | 3.5 | 10 | 9 |
| Nharvek | 20 | 140 | 21 | 3.8 | 15 | 13 |
| Azharel | 30 | 224 | 29 | 3.5 | 24 | 21 |
| Hemrath | 40 | 359 | 49 | 3.5 | 38 | 35 |
| Korvann | 50 | 575 | 76 | 3.8 | 52 | 47 |
| Vaelith | 60 | 911 | 117 | 3.8 | 91 | 79 |

| Flagelo | Poção (cura) | Artes (dano · recarga) |
|---|---:|---|
| Varkhenn | 21 | impacto_resoluto 13 · 3; golpe_de_guarda 11 · 2; quebra_postura 9 · 3 |
| Nharvek | 31 | impacto_resoluto 19 · 3; golpe_de_guarda 16 · 2; quebra_postura 13 · 3 |
| Azharel | 50 | impacto_resoluto 31 · 3; golpe_de_guarda 27 · 2; quebra_postura 21 · 3 |
| Hemrath | 79 | golpe_de_rechaco 58 · 4; impacto_resoluto 53 · 3; golpe_de_guarda 42 · 2 |
| Korvann | 127 | golpe_de_rechaco 75 · 4; impacto_resoluto 70 · 3; golpe_de_guarda 59 · 2 |
| Vaelith | 201 | golpe_de_rechaco 133 · 4; impacto_resoluto 121 · 3; golpe_de_guarda 97 · 2 |

## 1. TTK (minutos, sem escalonamento)

| N | Varkhenn | Nharvek | Azharel | Hemrath | Korvann | Vaelith |
|---:|---:|---:|---:|---:|---:|---:|
| 10 | 22.0 | 23.5 | 23.5 | 23.5 | 22.0 | 23.5 |
| 20 | 10.0 | 11.0 | 11.0 | 10.0 | 11.0 | 11.0 |
| 30 | 7.0 | 7.5 | 7.5 | 6.5 | 7.5 | 7.5 |

## 2. Diferença relativa de TTK (÷ mediana dos seis)

| N | Varkhenn | Nharvek | Azharel | Hemrath | Korvann | Vaelith | máx ÷ mín |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 10 | 0.94 | 1.00 | 1.00 | 1.00 | 0.94 | 1.00 | 1.07 |
| 20 | 0.91 | 1.00 | 1.00 | 0.91 | 1.00 | 1.00 | 1.10 |
| 30 | 0.93 | 1.00 | 1.00 | 0.87 | 1.00 | 1.00 | 1.15 |

## 3. Dano recebido por participante (% do HP máximo por rodada presente) e mortes

| N | Varkhenn | Nharvek | Azharel | Hemrath | Korvann | Vaelith |
|---:|---:|---:|---:|---:|---:|---:|
| 10 | 9.8% / 19☠ | 8.2% / 16☠ | 8.4% / 17☠ | 10.5% / 21☠ | 7.8% / 13☠ | 8.0% / 15☠ |
| 20 | 8.8% / 13☠ | 6.8% / 4☠ | 7.2% / 5☠ | 8.6% / 15☠ | 6.3% / 2☠ | 7.0% / 6☠ |
| 30 | 8.6% / 0☠ | 5.9% / 0☠ | 5.9% / 0☠ | 9.1% / 1☠ | 6.3% / 0☠ | 6.1% / 1☠ |

## 4. Ações isoladas contra 10 participantes de vida cheia

| Flagelo | Ação | Tipo | Alvos | Dano por alvo (% HP) | Dano do grupo | Efeitos / DoT |
|---|---|---|---:|---:|---:|---|
| Varkhenn | Golpe de Cinza | Golpe | 1 | 30.4% | 28 | — |
| Varkhenn | Sopro de Fuligem | AoE | 10 | 25.0% | 230 | burn |
| Varkhenn | Cinza no Pulso | Golpe + debuff | 1 | 28.3% | 26 | attack |
| Varkhenn | Peso do Entulho | Golpe | 1 | 40.2% | 37 | — |
| Varkhenn | Última Fagulha | Preparada | 1 | 55.4% | 51 | — |
| Nharvek | Golpe do Laço | Golpe | 1 | 32.9% | 46 | — |
| Nharvek | Tranco das Raízes | Golpe + debuff | 1 | 30.0% | 42 | agility |
| Nharvek | Nó de Peso | Golpe + debuff | 1 | 39.3% | 55 | defense |
| Nharvek | Tensão Compartilhada | AoE | 10 | 26.4% | 370 | — |
| Nharvek | Estrangulamento Final | Preparada | 1 | 59.3% | 83 | — |
| Azharel | Golpe de Referência | Golpe | 1 | 33.0% | 74 | — |
| Azharel | Correção de Linha | Golpe + debuff | 1 | 29.9% | 67 | defense |
| Azharel | Medida Contrária | Golpe | 1 | 41.1% | 92 | — |
| Azharel | Meridiano Divergente | AoE | 10 | 26.3% | 590 | agility |
| Azharel | Linha Absoluta | Preparada | 1 | 59.4% | 133 | — |
| Hemrath | Golpe de Salmoura | Golpe | 1 | 32.9% | 118 | — |
| Hemrath | Pressão de Válvula | Golpe + debuff | 1 | 29.8% | 107 | defense |
| Hemrath | Soro Corrosivo | AoE | 10 | 28.1% | 1010 | poison |
| Hemrath | Restituição Rubra | Cura própria | 0 | 0.0% | 0 | — |
| Hemrath | Sobrecarga de Matriz | Preparada | 1 | 59.3% | 213 | — |
| Korvann | Golpe de Contrapeso | Golpe | 1 | 32.9% | 189 | — |
| Korvann | Carga Distribuída | Golpe + debuff | 1 | 29.6% | 170 | defense |
| Korvann | Escora Inversa | Buff próprio | 0 | 0.0% | 0 | — |
| Korvann | Ruptura de Cabo | AoE | 10 | 28.0% | 1610 | — |
| Korvann | Queda do Contrapeso | Preparada | 1 | 59.1% | 340 | — |
| Vaelith | Golpe Desalinhado | Golpe | 1 | 33.3% | 303 | — |
| Vaelith | Duas Leituras | Golpe + debuff | 1 | 30.0% | 273 | attack |
| Vaelith | Reflexo Partido | Golpe | 1 | 41.5% | 378 | — |
| Vaelith | Fratura Local | AoE | 10 | 26.6% | 2420 | — |
| Vaelith | Protocolo Incompatível | Preparada | 1 | 59.8% | 545 | — |

## 5. Peso de cada família de ações (N = 10, 0 passos)

| Flagelo | Variação | TTK (min) | Δ TTK | Dano recebido total | Mortes |
|---|---|---:|---:|---:|---:|
| Varkhenn | base | 22.0 | — | 3325 | 19 |
| Varkhenn | sem AoE | 16.5 | -25.0% | 959 | 1 |
| Varkhenn | sem Preparada | 17.5 | -20.5% | 3020 | 15 |
| Varkhenn | sem debuffs/DoT | 20.0 | -9.1% | 2449 | 12 |
| Nharvek | base | 23.5 | — | 4727 | 16 |
| Nharvek | sem AoE | 19.5 | -17.0% | 1732 | 3 |
| Nharvek | sem Preparada | 19.0 | -19.1% | 4162 | 13 |
| Nharvek | sem debuffs/DoT | 23.5 | +0.0% | 4727 | 16 |
| Azharel | base | 23.5 | — | 7727 | 17 |
| Azharel | sem AoE | 19.0 | -19.1% | 2870 | 2 |
| Azharel | sem Preparada | 18.5 | -21.3% | 6757 | 13 |
| Azharel | sem debuffs/DoT | 23.5 | +0.0% | 7739 | 16 |
| Hemrath | base | 23.5 | — | 14585 | 21 |
| Hemrath | sem AoE | 16.5 | -29.8% | 3436 | 0 |
| Hemrath | sem Preparada | 17.5 | -25.5% | 11970 | 17 |
| Hemrath | sem debuffs/DoT | 21.0 | -10.6% | 11201 | 15 |
| Hemrath | sem cura própria | 20.0 | -14.9% | 13192 | 19 |
| Korvann | base | 22.0 | — | 17679 | 13 |
| Korvann | sem AoE | 18.5 | -15.9% | 5246 | 0 |
| Korvann | sem Preparada | 17.5 | -20.5% | 13266 | 10 |
| Korvann | sem debuffs/DoT | 22.0 | +0.0% | 17679 | 13 |
| Vaelith | base | 23.5 | — | 30120 | 15 |
| Vaelith | sem AoE | 19.5 | -17.0% | 11739 | 3 |
| Vaelith | sem Preparada | 18.5 | -21.3% | 27064 | 12 |
| Vaelith | sem debuffs/DoT | 23.5 | +0.0% | 30120 | 15 |

### Participação de cada ação no dano recebido (N = 10)

| Flagelo | Ação | Usos | Dano recebido | % do total | Esquivados |
|---|---|---:|---:|---:|---:|
| Varkhenn | Sopro de Fuligem | 9 | 1739 | 52.3% | 2 |
| Varkhenn | Peso do Entulho | 9 | 618 | 18.6% | 2 |
| Varkhenn | Cinza no Pulso | 9 | 592 | 17.8% | 0 |
| Varkhenn | Última Fagulha | 9 | 199 | 6.0% | 1 |
| Varkhenn | Golpe de Cinza | 8 | 177 | 5.3% | 1 |
| Nharvek | Tensão Compartilhada | 10 | 3272 | 69.2% | 2 |
| Nharvek | Estrangulamento Final | 10 | 462 | 9.8% | 0 |
| Nharvek | Tranco das Raízes | 9 | 336 | 7.1% | 1 |
| Nharvek | Golpe do Laço | 9 | 331 | 7.0% | 0 |
| Nharvek | Nó de Peso | 9 | 326 | 6.9% | 1 |
| Azharel | Meridiano Divergente | 10 | 5086 | 65.8% | 3 |
| Azharel | Medida Contrária | 9 | 793 | 10.3% | 0 |
| Azharel | Linha Absoluta | 10 | 719 | 9.3% | 0 |
| Azharel | Golpe de Referência | 9 | 589 | 7.6% | 1 |
| Azharel | Correção de Linha | 9 | 540 | 7.0% | 0 |
| Hemrath | Soro Corrosivo | 10 | 7801 | 53.5% | 4 |
| Hemrath | Golpe de Salmoura | 15 | 3270 | 22.4% | 0 |
| Hemrath | Pressão de Válvula | 9 | 1978 | 13.6% | 1 |
| Hemrath | Sobrecarga de Matriz | 10 | 985 | 6.8% | 0 |
| Hemrath | Restituição Rubra | 3 | 551 | 3.8% | 0 |
| Korvann | Ruptura de Cabo | 9 | 13334 | 75.4% | 4 |
| Korvann | Carga Distribuída | 9 | 1530 | 8.7% | 0 |
| Korvann | Queda do Contrapeso | 9 | 1485 | 8.4% | 0 |
| Korvann | Golpe de Contrapeso | 8 | 1330 | 7.5% | 0 |
| Korvann | Escora Inversa | 9 | 0 | 0.0% | 0 |
| Vaelith | Fratura Local | 10 | 21486 | 71.3% | 3 |
| Vaelith | Reflexo Partido | 9 | 2437 | 8.1% | 2 |
| Vaelith | Protocolo Incompatível | 10 | 2207 | 7.3% | 2 |
| Vaelith | Duas Leituras | 9 | 2110 | 7.0% | 0 |
| Vaelith | Golpe Desalinhado | 9 | 1880 | 6.2% | 2 |

### Debuffs de atributo (−10%, 2 turnos), efeito direto medido

| Flagelo | Dano do jogador com ATQ −10% | Dano recebido no golpe básico com DEF −10% |
|---|---:|---:|
| Varkhenn | -10.0% | +7.1% |
| Nharvek | -13.3% | +6.5% |
| Azharel | -12.5% | +5.4% |
| Hemrath | -7.9% | +5.9% |
| Korvann | -9.6% | +5.3% |
| Vaelith | -13.2% | +5.0% |

### Preparada: golpe isolado, sem e com Defender

| Flagelo | Preparada | Dano (% HP) | Com Defender | Prevenido | Mortes por golpe |
|---|---|---:|---:|---:|---|
| Varkhenn | Última Fagulha | 55.4% | 30.4% | 45% | não (precisa de ≥ 2 golpes seguidos) |
| Nharvek | Estrangulamento Final | 59.3% | 32.9% | 45% | não (precisa de ≥ 2 golpes seguidos) |
| Azharel | Linha Absoluta | 59.4% | 32.6% | 45% | não (precisa de ≥ 2 golpes seguidos) |
| Hemrath | Sobrecarga de Matriz | 59.3% | 32.6% | 45% | não (precisa de ≥ 2 golpes seguidos) |
| Korvann | Queda do Contrapeso | 59.1% | 32.5% | 45% | não (precisa de ≥ 2 golpes seguidos) |
| Vaelith | Protocolo Incompatível | 59.8% | 32.9% | 45% | não (precisa de ≥ 2 golpes seguidos) |

### Restituição Rubra (Hemrath, N = 10)

- usos: 3 (máximo 3); curado no total: 1518 de 10125 HP.

## 6. Escalonamento por abandono (N = 10)

| Flagelo | 0 passos | 5 passos | 10 passos | Δ 10 passos |
|---|---:|---:|---:|---:|
| Varkhenn | 22.0 min · 19☠ | 32.5 min · 32☠ | 47.0 min · 54☠ | +113.6% |
| Nharvek | 23.5 min · 16☠ | 34.5 min · 27☠ | 47.0 min · 43☠ | +100.0% |
| Azharel | 23.5 min · 17☠ | 34.0 min · 26☠ | 47.0 min · 46☠ | +100.0% |
| Hemrath | 23.5 min · 21☠ | 35.0 min · 40☠ | 46.0 min · 55☠ | +95.7% |
| Korvann | 22.0 min · 13☠ | 33.5 min · 26☠ | 42.5 min · 35☠ | +93.2% |
| Vaelith | 23.5 min · 15☠ | 35.0 min · 29☠ | 46.5 min · 45☠ | +97.9% |

## Outliers detectados

Limiar: TTK fora de 0.67–1.50× a mediana dos seis Flagelos.

- nenhum

## Pontos de atenção (dados, não decisões)

- Varkhenn: a AoE causa 52% do dano recebido (N = 10); sem ela as mortes caem de 19 para 1.
- Nharvek: a AoE causa 69% do dano recebido (N = 10); sem ela as mortes caem de 16 para 3.
- Azharel: a AoE causa 65% do dano recebido (N = 10); sem ela as mortes caem de 17 para 2.
- Hemrath: a AoE causa 53% do dano recebido (N = 10); sem ela as mortes caem de 21 para 0.
- Korvann: a AoE causa 75% do dano recebido (N = 10); sem ela as mortes caem de 13 para 0.
- Vaelith: a AoE causa 71% do dano recebido (N = 10); sem ela as mortes caem de 15 para 3.
- Hemrath: com 10 participantes ocorrem 21 derrotas até a morte (23.5 min).

Esquiva global: a Esquiva do jogador vem do equipamento e dos Talentos medidos (tabela do
perfil); sem Esquiva no perfil, a esquiva do Flagelo não é exercida.
