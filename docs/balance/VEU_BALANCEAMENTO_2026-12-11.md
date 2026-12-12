# A Ruptura do Véu: balanceamento pela meta soulslike (2026-12-11, decisão delegada)

Meta: `META_BOSS_SOULSLIKE_2026-12-11.md`. Medição: `tests/test_veu_balance.py` (não rodada ainda).
Estado: primeira passada por modelo de papel. Nada foi medido com o motor.

## Por que o Véu não é igual ao Flagelo

1. HP da criatura cresce com N^0,88 (`world_events.phase_scale`) e o ATQ com +1,5% por participante. Com o dano dos jogadores crescendo com N, o TTK quase não muda entre N=10 e N=20 (razão ~1,09). A meta pede razão 2 (18-26 min e 9-13 min). Os dois não cabem juntos sem mudar o expoente, que é regra da fonte; mantive 0,88.
   Consequência: calibrei em N=20. Em N=10 espero TTK ~13 min (abaixo de 18) e mortes dentro da meta.
2. O Núcleo tem 1 a 3 inimigos e kits de golpe único, sem AoE (exceto VEU-07, 17, 18). O dano por jogador cai com o tamanho do grupo no Núcleo. Os Núcleos D, F e G têm só 1 ou 2 inimigos e não chegam a 0,3 morte por jogador sem golpes comuns acima de 45% do HP. Ficam abaixo da meta de mortes (estimativa 0,2 a 0,4); registrado como em aberto.
3. A diferença de TTK entre Núcleos (máx ÷ mín <= 1,3) só vale depois do ajuste por criatura abaixo; o HP por categoria é compartilhado com todo o PvE, então o ajuste é um fator local do Véu.
4. Os jogadores se dividem entre Núcleos (Fase exige 2 de 3). Medimos "metade no Núcleo" e "todos no Núcleo"; o Chefe (Núcleo I) sempre com todos.

## Valores (antes -> depois), fator sobre o valor derivado da fonte

| Criaturas | HP | ATQ |
|---|---|---|
| VEU-01, 02, 03 (Núcleo A) | 1,00 -> 0,62 | 1,00 -> 1,30 |
| VEU-04, 05, 06 (B) | 1,00 -> 0,57 | 1,00 -> 1,65 |
| VEU-07, 08 (C) | 1,00 -> 0,80 | 1,00 -> 1,05 |
| VEU-09, 13 (D) | 1,00 -> 1,30 | 1,00 -> 1,85 |
| VEU-10, 11 (E) | 1,00 -> 1,24 | 1,00 -> 1,65 |
| VEU-12, 14 (F) | 1,00 -> 0,63 | 1,00 -> 1,60 |
| VEU-15 (G) | 1,00 -> 1,24 | 1,00 -> 2,40 |
| VEU-16, 17 (H) | 1,00 -> 0,65 | 1,00 -> 1,25 |
| VEU-18 Chefe (I) | 1,00 -> 1,85 | 1,00 -> 1,70 |

## Como cheguei (modelo, N=20, 10 jogadores por Núcleo, Chefe com 20)

- Jogador do perfil: HP ~224, DEF ~29, dano ~22 por rodada (Azharel da V3). Acerto inimigo = ATQ x coef x (1 - DEF/(DEF+K)).
- HP do fator: TTK-alvo de 24 rodadas (12 min) = HP_Núcleo / (jogadores x 22). Só conta quem precisa morrer (D e E: o principal).
- ATQ do fator: dano por rodada por jogador que dá ~1,9 vida (E) em 24 rodadas (morte ~ E - 1,3). Limitei o ATQ para nenhum golpe comum passar de 45% do HP (VEU-05 Investida 44%).
- Chefe: Preparar a Ruptura sem Defender ~56% (meta 45-60%); com Defender ~31%.
- Estimativas de mortes por jogador (N=20): A ~0,6; B ~0,3; C ~0,5; D ~0; E ~0,25; F ~0; G ~0; H ~0,6; I ~0,6.

## V2 (após a medição V1: fácil demais)

V1 mediu mortes ~0 (N=20), Preparada 38,4% / 21,0%, maior golpe comum 30,8%, TTK N=20 de 9 a 11,5 min. Ajuste V2, por criatura (HP; ATQ), com ATQ até o golpe comum bater ~44% (teto 45%) e HP para o TTK ~11-12 min (mais dano mata jogadores e alonga o TTK, então mirei 11,5 min):

| Criatura | V1 | V2 |
|---|---|---|
| VEU-01 / 02 / 03 | 0,62; 1,30 | 0,79; 2,67 / 2,86 / 3,25 |
| VEU-04 / 05 / 06 | 0,57; 1,65 | 0,73; 3,25 / 2,43 / 3,30 |
| VEU-07 / 08 | 0,80; 1,05 | 0,97; 2,00 / 1,79 |
| VEU-09 / 13 | 1,30; 1,85 | 1,70; 3,79 / 2,72 |
| VEU-10 / 11 | 1,24; 1,65 | 1,30; 2,54 / 2,43 |
| VEU-12 / 14 | 0,63; 1,60 | 0,83; 2,35 / 3,36 |
| VEU-15 | 1,24; 2,40 | 1,35; 3,43 |
| VEU-16 / 17 | 0,65; 1,25 | 0,83; 2,50 |
| VEU-18 (Chefe) | 1,85; 1,70 | 1,85; 2,52 |

Modelo: mortes ~ (dano% por rodada x rodadas) - 1,1 (calibrado na V1: E 1,06 -> 0,10 morte; E 1,52 -> 0,60). Meta N=20: dano acumulado ~1,75 vida. Preparada do Chefe: 38,4% x 1,48 = ~57% sem Defender; com Defender 21,0% x 1,48 = ~31% (a razão de 55% do Defender é do motor).

Previsto: mortes N=20 de 0,3 a 0,7 em A, B, C, H, I e E; D ~0,3; F ~0,15 e G ~0,05 (abaixo da meta: um ou dois inimigos de golpe único, e o teto de 45% impede mais ATQ). N=10: 1 a 3 em A, B, C, D, E; H ~1,5; I ~0,7 (Chefe sozinho, sem AoE forte).

Desvio aceito (decisão do coordenador): TTK de N=10 fica em ~12 min, abaixo de 18 a 26, pelo expoente N^0,88 da fonte, que não mudou.

## Em aberto

- Sem medição. Rodar o comando abaixo e ajustar um fator por vez.
- D, F, G (e talvez E) não alcançam 0,3 morte/jogador: poucos inimigos, golpe único. Opções: (a) aceitar; (b) dar AoE ou segundo alvo a esses kits (mudança de kit, decisão do autor); (c) reduzir jogadores por Núcleo.
- TTK em N=10 (~13 min) abaixo da meta de 18 min por causa do expoente 0,88.
- Prazo de 60 min do Evento: com TTK de 12 min por Núcleo, 2 Núcleos em paralelo por fase e o Chefe, ~36 min. Confirmar na medição.

## Comando

```
ASTERION_TEST_DATABASE_URL='postgresql+asyncpg://asterion:asterion@127.0.0.1:55432/asterion_test' ASTERION_BALANCE_REPORT=docs/balance/VEU_MEDICAO_V1_2026-12-11.md .venv/Scripts/python.exe -m pytest -o addopts='' -p no:cacheprovider -W ignore --tb=short tests/test_veu_balance.py
```
