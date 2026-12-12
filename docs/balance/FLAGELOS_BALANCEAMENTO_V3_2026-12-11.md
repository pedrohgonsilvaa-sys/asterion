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
| 10 | 26.0 | 32.0 | 24.0 | 22.5 | 30.0 | 24.0 |
| 20 | 12.5 | 16.0 | 12.5 | 11.5 | 15.0 | 12.5 |
| 30 | 8.5 | 11.0 | 8.5 | 7.5 | 10.0 | 8.5 |

## 2. Diferença relativa de TTK (÷ mediana dos seis)

| N | Varkhenn | Nharvek | Azharel | Hemrath | Korvann | Vaelith | máx ÷ mín |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 10 | 1.04 | 1.28 | 0.96 | 0.90 | 1.20 | 0.96 | 1.42 |
| 20 | 1.00 | 1.28 | 1.00 | 0.92 | 1.20 | 1.00 | 1.39 |
| 30 | 1.00 | 1.29 | 1.00 | 0.88 | 1.18 | 1.00 | 1.47 |

## 3. Dano recebido por participante (% do HP máximo por rodada presente) e mortes

| N | Varkhenn | Nharvek | Azharel | Hemrath | Korvann | Vaelith |
|---:|---:|---:|---:|---:|---:|---:|
| 10 | 4.5% / 10☠ | 4.0% / 10☠ | 3.5% / 3☠ | 1.7% / 0☠ | 3.1% / 9☠ | 3.4% / 6☠ |
| 20 | 4.0% / 0☠ | 3.3% / 0☠ | 2.8% / 0☠ | 0.8% / 0☠ | 2.8% / 0☠ | 2.7% / 0☠ |
| 30 | 3.9% / 0☠ | 3.3% / 0☠ | 2.8% / 0☠ | 0.5% / 0☠ | 2.6% / 0☠ | 3.0% / 0☠ |

## 4. Ações isoladas contra 10 participantes de vida cheia

| Flagelo | Ação | Tipo | Alvos | Dano por alvo (% HP) | Dano do grupo | Efeitos / DoT |
|---|---|---|---:|---:|---:|---|
| Varkhenn | Golpe de Cinza | Golpe | 1 | 14.1% | 13 | — |
| Varkhenn | Sopro de Fuligem | AoE | 10 | 10.9% | 100 | burn |
| Varkhenn | Cinza no Pulso | Golpe + debuff | 1 | 12.0% | 11 | attack |
| Varkhenn | Peso do Entulho | Golpe | 1 | 17.4% | 16 | — |
| Varkhenn | Última Fagulha | Preparada | 1 | 23.9% | 22 | — |
| Nharvek | Golpe do Laço | Golpe | 1 | 16.4% | 23 | — |
| Nharvek | Tranco das Raízes | Golpe + debuff | 1 | 15.0% | 21 | agility |
| Nharvek | Nó de Peso | Golpe + debuff | 1 | 20.0% | 28 | defense |
| Nharvek | Tensão Compartilhada | AoE | 10 | 13.6% | 190 | — |
| Nharvek | Estrangulamento Final | Preparada | 1 | 30.0% | 42 | — |
| Azharel | Golpe de Referência | Golpe | 1 | 14.3% | 32 | — |
| Azharel | Correção de Linha | Golpe + debuff | 1 | 12.9% | 29 | defense |
| Azharel | Medida Contrária | Golpe | 1 | 17.4% | 39 | — |
| Azharel | Meridiano Divergente | AoE | 10 | 11.2% | 250 | agility |
| Azharel | Linha Absoluta | Preparada | 1 | 25.4% | 57 | — |
| Hemrath | Golpe de Salmoura | Golpe | 1 | 17.5% | 63 | — |
| Hemrath | Pressão de Válvula | Golpe + debuff | 1 | 15.6% | 56 | defense |
| Hemrath | Soro Corrosivo | Golpe | 1 | 14.8% | 53 | poison |
| Hemrath | Restituição Rubra | Cura própria | 0 | 0.0% | 0 | — |
| Hemrath | Sobrecarga de Matriz | Preparada | 1 | 31.2% | 112 | — |
| Korvann | Golpe de Contrapeso | Golpe | 1 | 13.4% | 77 | — |
| Korvann | Carga Distribuída | Golpe + debuff | 1 | 12.2% | 70 | defense |
| Korvann | Escora Inversa | Buff próprio | 0 | 0.0% | 0 | — |
| Korvann | Ruptura de Cabo | AoE | 10 | 11.5% | 660 | — |
| Korvann | Queda do Contrapeso | Preparada | 1 | 24.2% | 139 | — |
| Vaelith | Golpe Desalinhado | Golpe | 1 | 14.2% | 129 | — |
| Vaelith | Duas Leituras | Golpe + debuff | 1 | 12.7% | 116 | attack |
| Vaelith | Reflexo Partido | Golpe | 1 | 17.7% | 161 | — |
| Vaelith | Fratura Local | AoE | 10 | 11.3% | 1030 | — |
| Vaelith | Protocolo Incompatível | Preparada | 1 | 25.5% | 232 | — |

## 5. Peso de cada família de ações (N = 10, 0 passos)

| Flagelo | Variação | TTK (min) | Δ TTK | Dano recebido total | Mortes |
|---|---|---:|---:|---:|---:|
| Varkhenn | base | 26.0 | — | 2000 | 10 |
| Varkhenn | sem AoE | 23.5 | -9.6% | 599 | 0 |
| Varkhenn | sem Preparada | 21.5 | -17.3% | 1886 | 10 |
| Varkhenn | sem debuffs/DoT | 24.0 | -7.7% | 1400 | 4 |
| Nharvek | base | 32.0 | — | 3353 | 10 |
| Nharvek | sem AoE | 29.0 | -9.4% | 1355 | 0 |
| Nharvek | sem Preparada | 26.0 | -18.8% | 3096 | 10 |
| Nharvek | sem debuffs/DoT | 32.0 | +0.0% | 3350 | 10 |
| Azharel | base | 24.0 | — | 3643 | 3 |
| Azharel | sem AoE | 23.5 | -2.1% | 1525 | 0 |
| Azharel | sem Preparada | 19.5 | -18.8% | 3292 | 3 |
| Azharel | sem debuffs/DoT | 24.5 | +2.1% | 3605 | 4 |
| Hemrath | base | 22.5 | — | 2753 | 0 |
| Hemrath | sem AoE | 22.5 | +0.0% | 2753 | 0 |
| Hemrath | sem Preparada | 18.0 | -20.0% | 2160 | 0 |
| Hemrath | sem debuffs/DoT | 22.5 | +0.0% | 2356 | 0 |
| Hemrath | sem cura própria | 20.0 | -11.1% | 2600 | 0 |
| Korvann | base | 30.0 | — | 10325 | 9 |
| Korvann | sem AoE | 28.5 | -5.0% | 3378 | 0 |
| Korvann | sem Preparada | 23.0 | -23.3% | 7915 | 0 |
| Korvann | sem debuffs/DoT | 30.0 | +0.0% | 10325 | 9 |
| Vaelith | base | 24.0 | — | 14432 | 6 |
| Vaelith | sem AoE | 23.5 | -2.1% | 6191 | 0 |
| Vaelith | sem Preparada | 19.0 | -20.8% | 13550 | 3 |
| Vaelith | sem debuffs/DoT | 24.0 | +0.0% | 14432 | 6 |

### Participação de cada ação no dano recebido (N = 10)

| Flagelo | Ação | Usos | Dano recebido | % do total | Esquivados |
|---|---|---:|---:|---:|---:|
| Varkhenn | Sopro de Fuligem | 11 | 1008 | 50.4% | 2 |
| Varkhenn | Peso do Entulho | 10 | 392 | 19.6% | 1 |
| Varkhenn | Cinza no Pulso | 10 | 368 | 18.4% | 0 |
| Varkhenn | Golpe de Cinza | 10 | 117 | 5.8% | 1 |
| Varkhenn | Última Fagulha | 11 | 115 | 5.8% | 2 |
| Nharvek | Tensão Compartilhada | 13 | 2210 | 65.9% | 6 |
| Nharvek | Nó de Peso | 13 | 321 | 9.6% | 0 |
| Nharvek | Estrangulamento Final | 13 | 285 | 8.5% | 0 |
| Nharvek | Golpe do Laço | 12 | 271 | 8.1% | 0 |
| Nharvek | Tranco das Raízes | 13 | 266 | 7.9% | 0 |
| Azharel | Meridiano Divergente | 10 | 2432 | 66.8% | 1 |
| Azharel | Medida Contrária | 9 | 357 | 9.8% | 0 |
| Azharel | Linha Absoluta | 10 | 310 | 8.5% | 0 |
| Azharel | Correção de Linha | 10 | 290 | 8.0% | 0 |
| Azharel | Golpe de Referência | 9 | 254 | 7.0% | 1 |
| Hemrath | Pressão de Válvula | 14 | 916 | 33.3% | 0 |
| Hemrath | Soro Corrosivo | 13 | 741 | 26.9% | 1 |
| Hemrath | Sobrecarga de Matriz | 9 | 638 | 23.2% | 0 |
| Hemrath | Golpe de Salmoura | 6 | 436 | 15.8% | 0 |
| Hemrath | Restituição Rubra | 3 | 22 | 0.8% | 0 |
| Korvann | Ruptura de Cabo | 12 | 7847 | 76.0% | 3 |
| Korvann | Queda do Contrapeso | 12 | 883 | 8.6% | 0 |
| Korvann | Golpe de Contrapeso | 12 | 867 | 8.4% | 0 |
| Korvann | Carga Distribuída | 12 | 728 | 7.1% | 1 |
| Korvann | Escora Inversa | 12 | 0 | 0.0% | 0 |
| Vaelith | Fratura Local | 10 | 9777 | 67.7% | 1 |
| Vaelith | Reflexo Partido | 9 | 1288 | 8.9% | 1 |
| Vaelith | Golpe Desalinhado | 9 | 1161 | 8.0% | 0 |
| Vaelith | Protocolo Incompatível | 10 | 1122 | 7.8% | 1 |
| Vaelith | Duas Leituras | 10 | 1084 | 7.5% | 0 |

### Debuffs de atributo (−10%, 2 turnos), efeito direto medido

| Flagelo | Dano do jogador com ATQ −10% | Dano recebido no golpe básico com DEF −10% |
|---|---:|---:|
| Varkhenn | -10.0% | +0.0% |
| Nharvek | -13.3% | +8.7% |
| Azharel | -12.5% | +3.1% |
| Hemrath | -7.9% | +4.8% |
| Korvann | -9.6% | +6.5% |
| Vaelith | -13.2% | +5.4% |

### Preparada: golpe isolado, sem e com Defender

| Flagelo | Preparada | Dano (% HP) | Com Defender | Prevenido | Mortes por golpe |
|---|---|---:|---:|---:|---|
| Varkhenn | Última Fagulha | 23.9% | 14.1% | 41% | não (precisa de ≥ 5 golpes seguidos) |
| Nharvek | Estrangulamento Final | 30.0% | 16.4% | 45% | não (precisa de ≥ 4 golpes seguidos) |
| Azharel | Linha Absoluta | 25.4% | 13.8% | 46% | não (precisa de ≥ 4 golpes seguidos) |
| Hemrath | Sobrecarga de Matriz | 31.2% | 17.3% | 45% | não (precisa de ≥ 4 golpes seguidos) |
| Korvann | Queda do Contrapeso | 24.2% | 13.4% | 45% | não (precisa de ≥ 5 golpes seguidos) |
| Vaelith | Protocolo Incompatível | 25.5% | 14.1% | 45% | não (precisa de ≥ 4 golpes seguidos) |

### Restituição Rubra (Hemrath, N = 10)

- usos: 3 (máximo 3); curado no total: 2121 de 14159 HP.

## 6. Escalonamento por abandono (N = 10)

| Flagelo | 0 passos | 5 passos | 10 passos | Δ 10 passos |
|---|---:|---:|---:|---:|
| Varkhenn | 26.0 min · 10☠ | 36.0 min · 16☠ | 49.0 min · 28☠ | +88.5% |
| Nharvek | 32.0 min · 10☠ | 46.0 min · 18☠ | 59.5 min · 27☠ | +85.9% |
| Azharel | 24.0 min · 3☠ | 36.0 min · 10☠ | 47.0 min · 20☠ | +95.8% |
| Hemrath | 22.5 min · 0☠ | 32.0 min · 2☠ | 41.5 min · 7☠ | +84.4% |
| Korvann | 30.0 min · 9☠ | 43.5 min · 11☠ | 56.5 min · 20☠ | +88.3% |
| Vaelith | 24.0 min · 6☠ | 36.0 min · 10☠ | 47.0 min · 20☠ | +95.8% |

## Outliers detectados

Limiar: TTK fora de 0.67–1.50× a mediana dos seis Flagelos.

- nenhum

## Pontos de atenção (dados, não decisões)

- Varkhenn: a AoE causa 50% do dano recebido (N = 10); sem ela as mortes caem de 10 para 0.
- Nharvek: a AoE causa 65% do dano recebido (N = 10); sem ela as mortes caem de 10 para 0.
- Azharel: a AoE causa 66% do dano recebido (N = 10); sem ela as mortes caem de 3 para 0.
- Korvann: a AoE causa 76% do dano recebido (N = 10); sem ela as mortes caem de 9 para 0.
- Vaelith: a AoE causa 67% do dano recebido (N = 10); sem ela as mortes caem de 6 para 0.

Esquiva global: a Esquiva do jogador vem do equipamento e dos Talentos medidos (tabela do
perfil); sem Esquiva no perfil, a esquiva do Flagelo não é exercida.
