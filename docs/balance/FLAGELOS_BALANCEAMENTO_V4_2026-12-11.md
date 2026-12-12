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
| 10 | 26.0 | 27.5 | 30.0 | 35.0 | 29.0 | 29.0 |
| 20 | 12.5 | 12.5 | 13.5 | 16.5 | 14.0 | 13.5 |
| 30 | 7.5 | 9.0 | 9.0 | 10.0 | 9.0 | 9.0 |

## 2. Diferença relativa de TTK (÷ mediana dos seis)

| N | Varkhenn | Nharvek | Azharel | Hemrath | Korvann | Vaelith | máx ÷ mín |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 10 | 0.90 | 0.95 | 1.03 | 1.21 | 1.00 | 1.00 | 1.35 |
| 20 | 0.93 | 0.93 | 1.00 | 1.22 | 1.04 | 1.00 | 1.32 |
| 30 | 0.83 | 1.00 | 1.00 | 1.11 | 1.00 | 1.00 | 1.33 |

## 3. Dano recebido por participante (% do HP máximo por rodada presente) e mortes

| N | Varkhenn | Nharvek | Azharel | Hemrath | Korvann | Vaelith |
|---:|---:|---:|---:|---:|---:|---:|
| 10 | 10.0% / 21☠ | 8.0% / 20☠ | 8.3% / 21☠ | 10.5% / 32☠ | 7.7% / 21☠ | 7.8% / 21☠ |
| 20 | 8.9% / 20☠ | 6.3% / 5☠ | 6.7% / 14☠ | 9.1% / 21☠ | 7.0% / 18☠ | 6.8% / 11☠ |
| 30 | 8.1% / 1☠ | 6.4% / 3☠ | 6.4% / 3☠ | 8.7% / 22☠ | 6.9% / 1☠ | 6.7% / 1☠ |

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
| Varkhenn | base | 26.0 | — | 4019 | 21 |
| Varkhenn | sem AoE | 19.0 | -26.9% | 1104 | 1 |
| Varkhenn | sem Preparada | 20.5 | -21.2% | 3511 | 20 |
| Varkhenn | sem debuffs/DoT | 23.5 | -9.6% | 2943 | 14 |
| Nharvek | base | 27.5 | — | 5340 | 20 |
| Nharvek | sem AoE | 23.5 | -14.5% | 2109 | 5 |
| Nharvek | sem Preparada | 23.0 | -16.4% | 5008 | 18 |
| Nharvek | sem debuffs/DoT | 27.5 | +0.0% | 5340 | 20 |
| Azharel | base | 30.0 | — | 9592 | 21 |
| Azharel | sem AoE | 24.5 | -18.3% | 3637 | 3 |
| Azharel | sem Preparada | 24.0 | -20.0% | 8000 | 20 |
| Azharel | sem debuffs/DoT | 30.0 | +0.0% | 9546 | 21 |
| Hemrath | base | 35.0 | — | 21651 | 32 |
| Hemrath | sem AoE | 26.5 | -24.3% | 5281 | 4 |
| Hemrath | sem Preparada | 27.5 | -21.4% | 18358 | 28 |
| Hemrath | sem debuffs/DoT | 32.0 | -8.6% | 16531 | 22 |
| Hemrath | sem cura própria | 31.0 | -11.4% | 20581 | 30 |
| Korvann | base | 29.0 | — | 22366 | 21 |
| Korvann | sem AoE | 24.0 | -17.2% | 6759 | 1 |
| Korvann | sem Preparada | 22.0 | -24.1% | 17088 | 12 |
| Korvann | sem debuffs/DoT | 29.0 | +0.0% | 22366 | 21 |
| Vaelith | base | 29.0 | — | 36270 | 21 |
| Vaelith | sem AoE | 24.5 | -15.5% | 14780 | 4 |
| Vaelith | sem Preparada | 23.5 | -19.0% | 32486 | 17 |
| Vaelith | sem debuffs/DoT | 28.5 | -1.7% | 35997 | 21 |

### Participação de cada ação no dano recebido (N = 10)

| Flagelo | Ação | Usos | Dano recebido | % do total | Esquivados |
|---|---|---:|---:|---:|---:|
| Varkhenn | Sopro de Fuligem | 11 | 2174 | 54.1% | 2 |
| Varkhenn | Peso do Entulho | 10 | 697 | 17.3% | 2 |
| Varkhenn | Cinza no Pulso | 10 | 660 | 16.4% | 0 |
| Varkhenn | Última Fagulha | 11 | 255 | 6.3% | 1 |
| Varkhenn | Golpe de Cinza | 10 | 233 | 5.8% | 1 |
| Nharvek | Tensão Compartilhada | 11 | 3576 | 67.0% | 2 |
| Nharvek | Estrangulamento Final | 11 | 510 | 9.6% | 0 |
| Nharvek | Golpe do Laço | 11 | 426 | 8.0% | 0 |
| Nharvek | Nó de Peso | 11 | 420 | 7.9% | 1 |
| Nharvek | Tranco das Raízes | 11 | 408 | 7.6% | 1 |
| Azharel | Meridiano Divergente | 12 | 6125 | 63.9% | 3 |
| Azharel | Medida Contrária | 12 | 1046 | 10.9% | 0 |
| Azharel | Linha Absoluta | 12 | 865 | 9.0% | 0 |
| Azharel | Golpe de Referência | 12 | 815 | 8.5% | 1 |
| Azharel | Correção de Linha | 12 | 741 | 7.7% | 0 |
| Hemrath | Soro Corrosivo | 14 | 11050 | 51.0% | 4 |
| Hemrath | Golpe de Salmoura | 25 | 5494 | 25.4% | 1 |
| Hemrath | Pressão de Válvula | 14 | 3216 | 14.9% | 1 |
| Hemrath | Sobrecarga de Matriz | 14 | 1340 | 6.2% | 0 |
| Hemrath | Restituição Rubra | 3 | 551 | 2.5% | 0 |
| Korvann | Ruptura de Cabo | 12 | 17110 | 76.5% | 7 |
| Korvann | Queda do Contrapeso | 12 | 2046 | 9.1% | 0 |
| Korvann | Golpe de Contrapeso | 11 | 1680 | 7.5% | 0 |
| Korvann | Carga Distribuída | 11 | 1530 | 6.8% | 2 |
| Korvann | Escora Inversa | 12 | 0 | 0.0% | 0 |
| Vaelith | Fratura Local | 12 | 24855 | 68.5% | 5 |
| Vaelith | Reflexo Partido | 11 | 3193 | 8.8% | 2 |
| Vaelith | Duas Leituras | 12 | 2929 | 8.1% | 0 |
| Vaelith | Protocolo Incompatível | 12 | 2807 | 7.7% | 2 |
| Vaelith | Golpe Desalinhado | 11 | 2486 | 6.9% | 2 |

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

- usos: 3 (máximo 3); curado no total: 2136 de 15575 HP.

## 6. Escalonamento por abandono (N = 10)

| Flagelo | 0 passos | 5 passos | 10 passos | Δ 10 passos |
|---|---:|---:|---:|---:|
| Varkhenn | 26.0 min · 21☠ | 37.5 min · 37☠ | 54.5 min · 63☠ | +109.6% |
| Nharvek | 27.5 min · 20☠ | 41.0 min · 32☠ | 56.0 min · 52☠ | +103.6% |
| Azharel | 30.0 min · 21☠ | 44.0 min · 37☠ | 61.0 min · 60☠ | +103.3% |
| Hemrath | 35.0 min · 32☠ | 53.5 min · 63☠ | 68.5 min · 83☠ | +95.7% |
| Korvann | 29.0 min · 21☠ | 44.0 min · 37☠ | 55.0 min · 46☠ | +89.7% |
| Vaelith | 29.0 min · 21☠ | 44.5 min · 38☠ | 59.0 min · 57☠ | +103.4% |

## Outliers detectados

Limiar: TTK fora de 0.67–1.50× a mediana dos seis Flagelos.

- nenhum

## Pontos de atenção (dados, não decisões)

- Varkhenn: a AoE causa 54% do dano recebido (N = 10); sem ela as mortes caem de 21 para 1.
- Nharvek: a AoE causa 66% do dano recebido (N = 10); sem ela as mortes caem de 20 para 5.
- Azharel: a AoE causa 63% do dano recebido (N = 10); sem ela as mortes caem de 21 para 3.
- Hemrath: a AoE causa 51% do dano recebido (N = 10); sem ela as mortes caem de 32 para 4.
- Korvann: a AoE causa 76% do dano recebido (N = 10); sem ela as mortes caem de 21 para 1.
- Vaelith: a AoE causa 68% do dano recebido (N = 10); sem ela as mortes caem de 21 para 4.
- Varkhenn: com 10 participantes ocorrem 21 derrotas até a morte (26.0 min).
- Nharvek: com 10 participantes ocorrem 20 derrotas até a morte (27.5 min).
- Azharel: com 10 participantes ocorrem 21 derrotas até a morte (30.0 min).
- Hemrath: com 10 participantes ocorrem 32 derrotas até a morte (35.0 min).
- Korvann: com 10 participantes ocorrem 21 derrotas até a morte (29.0 min).
- Vaelith: com 10 participantes ocorrem 21 derrotas até a morte (29.0 min).
- Varkhenn: com 20 participantes ocorrem 20 derrotas até a morte (12.5 min).
- Hemrath: com 20 participantes ocorrem 21 derrotas até a morte (16.5 min).

Esquiva global: a Esquiva do jogador vem do equipamento e dos Talentos medidos (tabela do
perfil); sem Esquiva no perfil, a esquiva do Flagelo não é exercida.
