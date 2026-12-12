# O Despertar dos Flagelos — medição de balanceamento (V1)

Gerado por `tests/flagelo_balance.py` (determinístico; nenhum valor foi alterado).
Piso, não previsão: Sentinela no nível do Flagelo, sem equipamento, Talentos nem Artes,
só Atacar; morto volta em 2 min com vida cheia. Sem Artes de cura/Barreira e sem Defender
(exceto onde dito). O Flagelo começa cheio em cada escalonamento medido.

## Perfil do participante (motor real)

| Flagelo | Nv. | HP jogador | DEF | Esquiva | Ataque (média) | Ataque c/ ATQ −10% |
|---|---:|---:|---:|---:|---:|---:|
| Varkhenn | 10 | 68 | 9 | 0.0 | 7 | 6 |
| Nharvek | 20 | 109 | 14 | 0.0 | 10 | 9 |
| Azharel | 30 | 174 | 23 | 0.0 | 16 | 15 |
| Hemrath | 40 | 277 | 36 | 0.0 | 27 | 24 |
| Korvann | 50 | 443 | 57 | 0.0 | 38 | 34 |
| Vaelith | 60 | 709 | 91 | 0.0 | 67 | 58 |

## 1. TTK (minutos, sem escalonamento)

| N | Varkhenn | Nharvek | Azharel | Hemrath | Korvann | Vaelith |
|---:|---:|---:|---:|---:|---:|---:|
| 3 | 151.5 | 188.0 | 139.0 | 140.5 | 165.0 | 141.0 |
| 5 | 79.0 | 97.5 | 76.0 | 72.5 | 91.5 | 76.0 |
| 6 | 63.5 | 79.0 | 61.5 | 58.5 | 76.5 | 61.5 |
| 9 | 40.0 | 50.0 | 39.0 | 36.5 | 48.5 | 38.5 |
| 12 | 29.0 | 36.0 | 29.0 | 27.0 | 35.5 | 28.0 |
| 20 | 16.5 | 20.5 | 16.5 | 15.5 | 20.5 | 16.0 |
| 30 | 11.0 | 14.0 | 10.5 | 10.5 | 13.0 | 10.0 |
| 50 | 5.5 | 7.5 | 6.0 | 6.0 | 7.5 | 6.0 |

## 2. Diferença relativa de TTK (÷ mediana dos seis)

| N | Varkhenn | Nharvek | Azharel | Hemrath | Korvann | Vaelith | máx ÷ mín |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 1.04 | 1.29 | 0.95 | 0.96 | 1.13 | 0.96 | 1.35 |
| 5 | 1.02 | 1.26 | 0.98 | 0.94 | 1.18 | 0.98 | 1.34 |
| 6 | 1.02 | 1.26 | 0.98 | 0.94 | 1.22 | 0.98 | 1.35 |
| 9 | 1.01 | 1.27 | 0.99 | 0.92 | 1.23 | 0.97 | 1.37 |
| 12 | 1.00 | 1.24 | 1.00 | 0.93 | 1.22 | 0.97 | 1.33 |
| 20 | 1.00 | 1.24 | 1.00 | 0.94 | 1.24 | 0.97 | 1.32 |
| 30 | 1.02 | 1.30 | 0.98 | 0.98 | 1.21 | 0.93 | 1.40 |
| 50 | 0.92 | 1.25 | 1.00 | 1.00 | 1.25 | 1.00 | 1.36 |

## 3. Dano recebido por participante (% do HP máximo por rodada presente) e mortes

| N | Varkhenn | Nharvek | Azharel | Hemrath | Korvann | Vaelith |
|---:|---:|---:|---:|---:|---:|---:|
| 3 | 15.2% / 85☠ | 15.1% / 105☠ | 10.9% / 63☠ | 13.1% / 72☠ | 9.1% / 65☠ | 11.2% / 65☠ |
| 5 | 10.7% / 59☠ | 9.8% / 67☠ | 7.9% / 45☠ | 6.6% / 36☠ | 7.0% / 49☠ | 8.1% / 44☠ |
| 6 | 9.6% / 51☠ | 8.8% / 60☠ | 7.1% / 39☠ | 5.3% / 30☠ | 6.6% / 46☠ | 7.2% / 40☠ |
| 9 | 8.3% / 44☠ | 7.3% / 49☠ | 5.7% / 30☠ | 3.3% / 16☠ | 5.3% / 35☠ | 5.8% / 29☠ |
| 12 | 7.1% / 37☠ | 6.2% / 39☠ | 5.3% / 26☠ | 2.5% / 10☠ | 4.8% / 32☠ | 5.2% / 24☠ |
| 20 | 6.5% / 25☠ | 5.5% / 30☠ | 4.3% / 21☠ | 1.4% / 3☠ | 4.4% / 24☠ | 4.2% / 14☠ |
| 30 | 6.0% / 30☠ | 4.9% / 31☠ | 3.8% / 7☠ | 0.9% / 2☠ | 4.0% / 10☠ | 3.9% / 8☠ |
| 50 | 5.6% / 0☠ | 4.7% / 3☠ | 4.4% / 0☠ | 0.5% / 0☠ | 4.0% / 0☠ | 3.1% / 1☠ |

## 4. Ações isoladas contra 10 participantes de vida cheia

| Flagelo | Ação | Tipo | Alvos | Dano por alvo (% HP) | Dano do grupo | Efeitos / DoT |
|---|---|---|---:|---:|---:|---|
| Varkhenn | Golpe de Cinza | Golpe | 1 | 23.5% | 16 | — |
| Varkhenn | Sopro de Fuligem | AoE | 10 | 19.1% | 130 | burn |
| Varkhenn | Cinza no Pulso | Golpe + debuff | 1 | 20.6% | 14 | attack |
| Varkhenn | Peso do Entulho | Golpe | 1 | 29.4% | 20 | — |
| Varkhenn | Última Fagulha | Preparada | 1 | 41.2% | 28 | — |
| Nharvek | Golpe do Laço | Golpe | 1 | 25.7% | 28 | — |
| Nharvek | Tranco das Raízes | Golpe + debuff | 1 | 22.9% | 25 | agility |
| Nharvek | Nó de Peso | Golpe + debuff | 1 | 31.2% | 34 | defense |
| Nharvek | Tensão Compartilhada | AoE | 10 | 21.1% | 230 | — |
| Nharvek | Estrangulamento Final | Preparada | 1 | 45.9% | 50 | — |
| Azharel | Golpe de Referência | Golpe | 1 | 20.1% | 35 | — |
| Azharel | Correção de Linha | Golpe + debuff | 1 | 18.4% | 32 | defense |
| Azharel | Medida Contrária | Golpe | 1 | 25.3% | 44 | — |
| Azharel | Meridiano Divergente | AoE | 10 | 16.1% | 280 | agility |
| Azharel | Linha Absoluta | Preparada | 1 | 36.2% | 63 | — |
| Hemrath | Golpe de Salmoura | Golpe | 1 | 26.0% | 72 | — |
| Hemrath | Pressão de Válvula | Golpe + debuff | 1 | 23.5% | 65 | defense |
| Hemrath | Soro Corrosivo | Golpe | 1 | 22.4% | 62 | poison |
| Hemrath | Restituição Rubra | Cura própria | 0 | 0.0% | 0 | — |
| Hemrath | Sobrecarga de Matriz | Preparada | 1 | 46.9% | 130 | — |
| Korvann | Golpe de Contrapeso | Golpe | 1 | 20.1% | 89 | — |
| Korvann | Carga Distribuída | Golpe + debuff | 1 | 18.1% | 80 | defense |
| Korvann | Escora Inversa | Buff próprio | 0 | 0.0% | 0 | — |
| Korvann | Ruptura de Cabo | AoE | 10 | 16.9% | 750 | — |
| Korvann | Queda do Contrapeso | Preparada | 1 | 35.9% | 159 | — |
| Vaelith | Golpe Desalinhado | Golpe | 1 | 20.5% | 145 | — |
| Vaelith | Duas Leituras | Golpe + debuff | 1 | 18.5% | 131 | attack |
| Vaelith | Reflexo Partido | Golpe | 1 | 25.5% | 181 | — |
| Vaelith | Fratura Local | AoE | 10 | 16.4% | 1160 | — |
| Vaelith | Protocolo Incompatível | Preparada | 1 | 36.8% | 261 | — |

## 5. Peso de cada família de ações (N = 10, 0 passos)

| Flagelo | Variação | TTK (min) | Δ TTK | Dano recebido total | Mortes |
|---|---|---:|---:|---:|---:|
| Varkhenn | base | 36.0 | — | 3042 | 42 |
| Varkhenn | sem AoE | 30.0 | -16.7% | 1058 | 12 |
| Varkhenn | sem Preparada | 39.0 | +8.3% | 4159 | 59 |
| Varkhenn | sem debuffs/DoT | 33.5 | -6.9% | 2348 | 29 |
| Nharvek | base | 44.5 | — | 5509 | 47 |
| Nharvek | sem AoE | 39.0 | -12.4% | 2397 | 18 |
| Nharvek | sem Preparada | 47.5 | +6.7% | 6829 | 60 |
| Nharvek | sem debuffs/DoT | 44.5 | +0.0% | 5426 | 47 |
| Azharel | base | 35.0 | — | 5616 | 30 |
| Azharel | sem AoE | 31.5 | -10.0% | 2511 | 12 |
| Azharel | sem Preparada | 35.0 | +0.0% | 5757 | 28 |
| Azharel | sem debuffs/DoT | 35.0 | +0.0% | 5616 | 30 |
| Hemrath | base | 32.5 | — | 4684 | 14 |
| Hemrath | sem AoE | 32.5 | +0.0% | 4684 | 14 |
| Hemrath | sem Preparada | 32.5 | +0.0% | 4200 | 12 |
| Hemrath | sem debuffs/DoT | 32.0 | -1.5% | 4282 | 10 |
| Hemrath | sem cura própria | 28.5 | -12.3% | 4509 | 10 |
| Korvann | base | 43.0 | — | 16737 | 33 |
| Korvann | sem AoE | 38.5 | -10.5% | 5699 | 9 |
| Korvann | sem Preparada | 43.0 | +0.0% | 15745 | 32 |
| Korvann | sem debuffs/DoT | 43.0 | +0.0% | 16737 | 33 |
| Vaelith | base | 34.0 | — | 21656 | 25 |
| Vaelith | sem AoE | 30.5 | -10.3% | 9799 | 9 |
| Vaelith | sem Preparada | 36.0 | +5.9% | 28388 | 36 |
| Vaelith | sem debuffs/DoT | 34.0 | +0.0% | 21656 | 25 |

### Participação de cada ação no dano recebido (N = 10)

| Flagelo | Ação | Usos | Dano recebido | % do total | Esquivados |
|---|---|---:|---:|---:|---:|
| Varkhenn | Sopro de Fuligem | 14 | 1461 | 48.0% | 0 |
| Varkhenn | Última Fagulha | 15 | 626 | 20.6% | 0 |
| Varkhenn | Peso do Entulho | 21 | 516 | 17.0% | 0 |
| Varkhenn | Cinza no Pulso | 22 | 439 | 14.4% | 0 |
| Nharvek | Tensão Compartilhada | 18 | 3337 | 60.6% | 0 |
| Nharvek | Estrangulamento Final | 18 | 826 | 15.0% | 0 |
| Nharvek | Nó de Peso | 26 | 790 | 14.3% | 0 |
| Nharvek | Tranco das Raízes | 27 | 556 | 10.1% | 0 |
| Azharel | Meridiano Divergente | 14 | 3434 | 61.1% | 0 |
| Azharel | Linha Absoluta | 14 | 748 | 13.3% | 0 |
| Azharel | Medida Contrária | 14 | 562 | 10.0% | 0 |
| Azharel | Correção de Linha | 14 | 436 | 7.8% | 0 |
| Azharel | Golpe de Referência | 14 | 436 | 7.8% | 0 |
| Hemrath | Sobrecarga de Matriz | 13 | 1534 | 32.7% | 0 |
| Hemrath | Pressão de Válvula | 18 | 1223 | 26.1% | 0 |
| Hemrath | Golpe de Salmoura | 13 | 984 | 21.0% | 0 |
| Hemrath | Soro Corrosivo | 18 | 919 | 19.6% | 0 |
| Hemrath | Restituição Rubra | 3 | 24 | 0.5% | 0 |
| Korvann | Ruptura de Cabo | 17 | 11801 | 70.5% | 0 |
| Korvann | Queda do Contrapeso | 18 | 2425 | 14.5% | 0 |
| Korvann | Golpe de Contrapeso | 17 | 1274 | 7.6% | 0 |
| Korvann | Carga Distribuída | 17 | 1237 | 7.4% | 0 |
| Korvann | Escora Inversa | 17 | 0 | 0.0% | 0 |
| Vaelith | Fratura Local | 13 | 13144 | 60.7% | 0 |
| Vaelith | Reflexo Partido | 20 | 3150 | 14.5% | 0 |
| Vaelith | Protocolo Incompatível | 14 | 2724 | 12.6% | 0 |
| Vaelith | Duas Leituras | 21 | 2638 | 12.2% | 0 |

### Debuffs de atributo (−10%, 2 turnos), efeito direto medido

| Flagelo | Dano do jogador com ATQ −10% | Dano recebido no golpe básico com DEF −10% |
|---|---:|---:|
| Varkhenn | -14.3% | +0.0% |
| Nharvek | -10.0% | +7.1% |
| Azharel | -6.2% | +5.7% |
| Hemrath | -11.1% | +5.6% |
| Korvann | -10.5% | +4.5% |
| Vaelith | -13.4% | +4.1% |

### Preparada: golpe isolado, sem e com Defender

| Flagelo | Preparada | Dano (% HP) | Com Defender | Prevenido | Mortes por golpe |
|---|---|---:|---:|---:|---|
| Varkhenn | Última Fagulha | 41.2% | 22.1% | 46% | não (precisa de ≥ 3 golpes seguidos) |
| Nharvek | Estrangulamento Final | 45.9% | 25.7% | 44% | não (precisa de ≥ 3 golpes seguidos) |
| Azharel | Linha Absoluta | 36.2% | 20.1% | 44% | não (precisa de ≥ 3 golpes seguidos) |
| Hemrath | Sobrecarga de Matriz | 46.9% | 26.0% | 45% | não (precisa de ≥ 3 golpes seguidos) |
| Korvann | Queda do Contrapeso | 35.9% | 19.9% | 45% | não (precisa de ≥ 3 golpes seguidos) |
| Vaelith | Protocolo Incompatível | 36.8% | 20.3% | 45% | não (precisa de ≥ 3 golpes seguidos) |

### Restituição Rubra (Hemrath, N = 10)

- usos: 3 (máximo 3); curado no total: 1954 de 14159 HP.

## 6. Escalonamento por abandono (N = 10)

| Flagelo | 0 passos | 5 passos | 10 passos | Δ 10 passos |
|---|---:|---:|---:|---:|
| Varkhenn | 36.0 min · 42☠ | 52.5 min · 70☠ | 69.5 min · 101☠ | +93.1% |
| Nharvek | 44.5 min · 47☠ | 64.5 min · 77☠ | 84.5 min · 108☠ | +89.9% |
| Azharel | 35.0 min · 30☠ | 50.5 min · 48☠ | 67.0 min · 73☠ | +91.4% |
| Hemrath | 32.5 min · 14☠ | 46.5 min · 24☠ | 60.5 min · 37☠ | +86.2% |
| Korvann | 43.0 min · 33☠ | 63.5 min · 61☠ | 82.0 min · 82☠ | +90.7% |
| Vaelith | 34.0 min · 25☠ | 49.5 min · 47☠ | 65.0 min · 68☠ | +91.2% |

## Outliers detectados

Limiar: TTK fora de 0.67–1.50× a mediana dos seis Flagelos.

- nenhum

## Pontos de atenção (dados, não decisões)

- Nharvek: a AoE causa 60% do dano recebido (N = 10); sem ela as mortes caem de 47 para 18.
- Azharel: a AoE causa 61% do dano recebido (N = 10); sem ela as mortes caem de 30 para 12.
- Korvann: a AoE causa 70% do dano recebido (N = 10); sem ela as mortes caem de 33 para 9.
- Vaelith: a AoE causa 60% do dano recebido (N = 10); sem ela as mortes caem de 25 para 9.
- Varkhenn: com 3 participantes ocorrem 85 derrotas até a morte (151.5 min).
- Nharvek: com 3 participantes ocorrem 105 derrotas até a morte (188.0 min).
- Azharel: com 3 participantes ocorrem 63 derrotas até a morte (139.0 min).
- Hemrath: com 3 participantes ocorrem 72 derrotas até a morte (140.5 min).
- Korvann: com 3 participantes ocorrem 65 derrotas até a morte (165.0 min).
- Vaelith: com 3 participantes ocorrem 65 derrotas até a morte (141.0 min).
- Varkhenn: com 5 participantes ocorrem 59 derrotas até a morte (79.0 min).
- Nharvek: com 5 participantes ocorrem 67 derrotas até a morte (97.5 min).
- Azharel: com 5 participantes ocorrem 45 derrotas até a morte (76.0 min).
- Hemrath: com 5 participantes ocorrem 36 derrotas até a morte (72.5 min).
- Korvann: com 5 participantes ocorrem 49 derrotas até a morte (91.5 min).
- Vaelith: com 5 participantes ocorrem 44 derrotas até a morte (76.0 min).

Esquiva global: o Sentinela sem equipamento tem Esquiva 0, então a esquiva do Flagelo
não é exercida nesta medição (a Esquiva real depende de equipamento e Talentos).
