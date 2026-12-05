# ASTERION — Penalidade de Morte no PvE ("XP Caído") — v0.1.0 PARA APROVAÇÃO

Status: **AGUARDA APROVAÇÃO DO AUTOR**. Proposta do Game Designer.
Data: 2026-12-04. Branch de trabalho: `docs/balanceamento-escala`.

Relação com outros documentos:
- Não muda nenhuma regra de Vigor, Braseiro, recompensa ou Retry do GDD v1.7.1. Acrescenta uma regra nova.
- O GDD v1.7.1 **não define** perda de XP na derrota (conferido: §18.3 "Se o personagem for Derrotado", linhas 1155–1161; §19.1 "Derrota individual", linhas 1260–1299). Ao aprovar esta spec, o autor autoriza registrar em `SOURCE_AUTHORITY.md` uma regra nova sobre a derrota em PvE.
- A escala de números do combate está em `docs/balance/ASTERION_ESCALA_NOVA_v0.2.0_PARA_APROVACAO.md` (outro agente). Esta spec não cria número de dano nem de HP.
- Alvo de dificuldade definido pelo autor: contra uma Comum do mesmo nível, usando só Ataque Básico, o jogador morre mais ou menos 1 vez a cada 3 lutas.

---

## 1. Objetivo

Fazer a morte pesar, no estilo Souls: quem morre perde o que juntou no nível atual, mas tem **uma chance** de recuperar.

## 2. Regra em uma frase

Morreu em combate PvE: o XP do nível atual "cai" no chão. Venceu o próximo combate PvE: pega tudo de volta. Morreu de novo antes disso: o XP caído some de vez.

## 3. Decisões do autor (fechadas)

| # | Decisão |
|---|---|
| D1 | Morte em combate PvE faz perder o XP acumulado **no nível atual** |
| D2 | O personagem **não cai de nível** |
| D3 | Não perde equipamento nem Coroas |
| D4 | O XP perdido fica "caído". Vencer o **próximo** combate PvE devolve tudo |
| D5 | Morrer de novo antes de recuperar faz perder o XP caído de vez |
| D6 | PvP fica fora |
| D7 | **Caçada em Grupo tem a penalidade** (decidido pelo autor em 2026-12-04) |

## 4. Termos (explicação simples)

- **XP do nível atual:** no código, `characters.xp` guarda só o XP dentro do nível atual (ao subir, o valor do nível é descontado). Fonte: `src/asterion/application/progression.py:26-40`. Então "perder o XP do nível" é zerar esse campo.
- **XP caído:** um valor guardado no personagem, esperando ser recuperado.
- **Combate PvE:** luta contra criaturas do jogo (não contra outro jogador).
- **Morrer:** terminar o combate com 0 HP, ou o combate ser fechado como derrota (inclusive por inatividade, ver §8).

## 5. Quais modos são PvE e quais são PvP (conferido no código)

### 5.1 PvE — entram na regra

| Modo | Onde a derrota acontece no código | Situação |
|---|---|---|
| Desbravar (luta) | `src/asterion/application/road.py:5964` (`_settle_road_defeat`, ramo `EXPLORE_CONTENT` em 6004) | Entra |
| Caçada solo | `src/asterion/application/road.py:5964` (ramo `HUNT_CONTENT`) | Entra (existe no código; ver L8 se ainda tem botão) |
| Caçada em Grupo | `src/asterion/application/group_hunts.py:1000` (`_settle_terminal`) e `:1090` (`_expire_in_session`) | **Entra (D7)** |
| Masmorra | `src/asterion/application/dungeons.py:2555` (`_encounter_defeat`), chamada em `:2099` e `:2351` | Entra (regra própria, §7.6) |
| Ronda | `src/asterion/application/round.py:1266` | Entra (existe no código; ver L8) |
| Evento Mundial genérico | `src/asterion/application/world_events.py:651` | Entra ("Eventos PvE") |
| Ruptura do Véu (Evento) | `src/asterion/application/world_event_veu_combat.py` | Entra ("Eventos PvE") |
| Missão: Chefe em Coop | `src/asterion/application/campaign_coop.py:372` | Pergunta L4 |
| Provação de Classe | `src/asterion/application/class_trials.py:630` | Pergunta L4 |
| Juramento / Expedição | `src/asterion/application/oaths.py:760` | Pergunta L4 |
| Prólogo | `src/asterion/application/prologue.py:300` | **Fora** (tutorial; o GDD dá à derrota do Prólogo uma regra própria, linhas 408–425) |
| Crônica | `src/asterion/application/chronicle_encounters.py:950` | **Fora** (pausada; o próprio arquivo diz "a defeat costs nothing", linha 7) |
| Despertar dos Flagelos | `src/asterion/application/flagelos.py:1035` | **Ver L1: no código é PvE**, mas o pedido listou como PvP |

### 5.2 PvP — ficam fora

| Modo | Onde no código |
|---|---|
| Arena / Duelo / Salas 1x1 | `src/asterion/application/pvp.py:1275` (`_settle`) |
| Batalha de Guildas | `src/asterion/application/guild_battle.py` |
| PvPvE do Desbravar (luta entre jogadores) | `src/asterion/application/pvpve.py:1637`, `:1746`, `:1781` |
| Morte por jogador durante a Ronda | `src/asterion/application/round.py:970` (`finish_round_after_pvp_defeat`) |

**Atenção ao PvPvE:** a Caçada que tem `pvpve_collision_id` continua sendo luta contra criatura. Morrer **para a criatura** é PvE e entra. Morrer **para o outro jogador** (combate `PVPVE_CONTENT`) é PvP e fica fora.

**PvP é neutro:** morrer em PvP não tira XP, não apaga XP caído e não conta como "morrer de novo". Vencer em PvP **não** recupera XP caído.

## 6. Regras

### 6.1 Ao morrer em PvE (por personagem, uma vez por combate)

1. Se já existe XP caído pendente: ele **some** (D5).
2. O XP do nível atual (`characters.xp`) vira o novo XP caído. Proposta, ver L2.
3. `characters.xp` fica 0. O nível não muda (D2).
4. Se o XP do nível era 0, o novo XP caído é 0 (nada a recuperar) e o antigo some igual.
5. Equipamento, Coroas, Materiais e Consumíveis não mudam por esta regra (D3). Consumível usado continua gasto, como já é hoje.

### 6.2 Ao vencer um combate PvE

1. Se o personagem tem XP caído e **venceu vivo** (HP > 0 no fim), o XP caído volta inteiro para `characters.xp`.
2. Em seguida roda a consolidação de nível normal (`consolidate_character_level`). Se o XP passar do necessário, o personagem sobe de nível normalmente.
3. O XP caído é zerado.
4. A tela de Vitória mostra a linha de XP recuperado (§9).

### 6.3 O que **não** recupera

- Vitória em PvP.
- Evento do Desbravar sem luta (Braseiro, coleta, narração).
- XP ganho por Missão, Exploração ou Contrato fora de combate. Esse XP entra normalmente em `characters.xp`, mas não devolve o caído.

### 6.4 O que **não** conta como morte

- Derrota em PvP.
- Fechar o Telegram no meio da luta (a luta continua salva e volta ao reabrir; GDD linha 1148). Só conta se a luta expirar (§8.3).

## 7. Fluxos atuais de derrota e o que muda em cada um

### 7.1 Desbravar e Caçada solo

Hoje (`road.py:5964`, `_settle_road_defeat`): marca a atividade como falha, cobra Vigor da Caçada, põe o HP em 1, manda para o Braseiro (`_recover_normal_pve_defeat`, `road.py:5867`), consolida nível e mostra a tela de Derrota.

Muda: antes de `consolidate_character_level` (`road.py:6026` e `road.py:6028`), aplicar §6.1.

Tela de Derrota (`src/asterion/bot/road_ui.py:1302`, e a variante do Desbravar em `road_ui.py:389-404`): continua com **só** `🔥 Descansar` e `🏠 Menu Principal` (molde aprovado: na Derrota, só o Descansar volta à Aventura). Entra o aviso de XP caído (§9). Nenhum botão novo.

Vitória: aplicar §6.2 em `road.py:2918` (`_settle_hunt`) e no fechamento de vitória do Desbravar (`road.py:3234`, `_settle_exploration`), antes da consolidação.

### 7.2 Caçada em Grupo (decidido: entra)

Hoje (`group_hunts.py:1000`, `_settle_terminal`):
- Grupo vence: cada membro recebe a vitória; quem terminou com HP 0 vai para o Braseiro (`group_hunts.py:1036-1044`).
- Grupo perde: todos falham e vão para o Braseiro (`group_hunts.py:1047-1066`).

Muda:
- **Grupo perde (todos caíram):** §6.1 para cada membro.
- **Grupo vence, membro caído no meio (morte parcial):** pergunta L3. Recomendação: o membro caído **não perde** e **não recupera**; ele fica como estava.
- **Grupo vence, membro vivo:** §6.2 para esse membro, com o XP caído **dele**.
- Cada personagem só recupera o próprio XP caído. Ninguém recupera o XP de outro.

O que o fluxo de Grupo precisa para a penalidade funcionar (o sistema social de PT fica para a pendência 6 de `docs/PENDENCIAS.md`, fora desta spec):
1. Saber, por membro, se terminou vivo ou caído: já existe (`fighter.hp` em `group_hunts.py:1020`).
2. Aplicar a regra dentro da mesma transação do fechamento (`_settle_terminal`), uma vez por membro (`member.settlement_state == "settled"` já evita repetição).
3. Na expiração do grupo (`_expire_in_session`, `group_hunts.py:1090`), tratar como derrota de todos os membros ainda ativos (§8.3).
4. Quem sai do grupo antes de a luta começar não é afetado.

### 7.3 Masmorra (vários combates)

Hoje: o XP da Masmorra é pago no fim (`dungeons.py:2618`, `_settle_run`); na falha sem Braseiro ativo o XP interno é zerado (`dungeons.py:2568-2583`). Com Braseiro de Masmorra ativo, há Retry com HP cheio (`dungeons.py:2584-2594`).

Proposta (pergunta L5):
- **Derrota total sem Braseiro ativo** (Masmorra Falhada): §6.1 para cada membro, uma vez por run.
- **Derrota total com Braseiro ativo** (Retry): **sem** penalidade. O Braseiro funciona como checkpoint, igual no Souls.
- **Membro caído, mas a run continua:** igual à morte parcial do Grupo (L3).
- **Recuperação:** cada combate vencido dentro da Masmorra conta como "vencer o próximo combate PvE" (`dungeons.py:2087`, `_encounter_victory`).
- **Abandonar** (`dungeons.py:2225`): com combate aberto, conta como morte; no lobby, entre combates, não conta. Pergunta L6.

### 7.4 Ronda

`round.py:1266`: derrota para criatura aplica §6.1. `round.py:970` (derrota para jogador) fica fora.

### 7.5 Eventos PvE

`world_events.py:651` e Ruptura do Véu: a derrota aplica §6.1. A reentrada continua funcionando como hoje. Vitória do jogador num combate de Evento recupera.

### 7.6 Descansar

`src/asterion/bot/world_handlers.py:494` e `road.py:2405` (`acknowledge_defeat`): o Descansar só confirma a tela e restaura o HP no Braseiro. **Não** devolve XP caído e **não** apaga. Botão da Masmorra: `src/asterion/bot/dungeon_ui.py:357`, mesma regra.

## 8. Casos de borda

| # | Caso | Regra proposta |
|---|---|---|
| B1 | Sobe de nível com XP caído pendente (ex.: XP de Missão) | O XP caído continua guardado. Ao recuperar, entra inteiro no nível atual e pode subir mais um nível. Pergunta L7 |
| B2 | Nv.60 | `characters.xp` é sempre 0 no Nv.60 (`progression.py:52-54`). Nada a perder. Um XP caído de antes do Nv.60 é recuperado e descartado pelo teto, como já acontece com qualquer XP |
| B3 | Ascensão de Legado | Zera o XP caído (`src/asterion/application/legacy.py:222-223`, onde já zera nível e XP) |
| B4 | Fugir do combate | Não existe botão de fuga nas lutas de PvE abertas (conferido em `bot/`). Abandonar Masmorra: §7.3. "Abandonar Provação" de Juramento (`oaths.py:641`): pergunta L4 |
| B5 | Desconectar | Não é morte. A luta fica salva e volta ao reabrir |
| B6 | Inatividade longa | Atividade do Desbravar/Caçada expira após 30 min (`ROAD_ACTIVITY_GRACE`, `road.py:501`; expiração em `road.py:6187`). Expirar **conta como morte**: senão, fechar o jogo viraria um jeito de fugir da penalidade |
| B7 | Tempo do turno (30 s) | Estourar o tempo só passa a vez (`domain/combat.py:7519` `expire_turn` e `:7528` `pass_turn`). Não é morte. Se o inimigo matar depois, aí é morte |
| B8 | Grupo com morte parcial | §7.2 e L3 |
| B9 | Morre na luta que recuperaria | Perde o XP caído antigo; o XP atual do nível vira o novo caído (§6.1) |
| B10 | Dois combates fechando ao mesmo tempo | Aplicar no fechamento com o personagem travado (`with_for_update`), uma vez por `activity_id`/`run_id`. Repetir o callback não aplica duas vezes |
| B11 | Combate de abertura já terminal (inimigo mata antes da 1ª ação) | `road.py:5969-5972` já trata como derrota normal. Aplica §6.1 |
| B12 | Vigor 0 | Não muda nada. A penalidade de Vigor (×0,5) vale só para recompensa; o XP caído volta inteiro |
| B13 | Vitória de Grupo com bônus/penalidade de PowerlevelFactor | O fator vale só para o XP novo da vitória, não para o XP caído |

## 9. Texto de UI (rascunho; o narrative-designer faz 3 variantes depois)

Ordem das linhas segue o molde atual da Derrota: título, narração, HP, e o aviso por último. Os números abaixo (980, 1.240, 860, 320) são só exemplo de tela, não valores de jogo.

Derrota, com XP perdido:

```
💀 **Derrota**

*(narração atual)*

❤️ 1/980

⚠️ Seu XP do nível caiu: 1.240 XP. Vença o próximo combate para recuperar. Se cair de novo antes, ele se perde.
```

Derrota que apagou um XP caído antigo (acrescenta uma linha):

```
⚠️ O XP caído anterior se perdeu: 860 XP.
```

Vitória com recuperação (dentro do bloco de Recompensas, depois do XP da luta):

```
✨ 320 XP
♻️ 1.240 XP recuperado
```

Personagem / HUD, enquanto houver XP caído (uma linha, só leitura):

```
💀 XP caído · 1.240
```

Os números da tela vêm do banco, nunca digitados à mão.

## 10. Onde guardar (dados)

Por personagem, na tabela `characters` (`src/asterion/infrastructure/db/models.py:135`, ao lado de `xp`):

| Coluna | Tipo | Para quê |
|---|---|---|
| `fallen_xp` | inteiro grande, padrão 0 | Quanto XP está caído |
| `fallen_xp_level` | inteiro, pode ser nulo | Nível em que caiu (para a tela e para o QA conferir) |
| `fallen_xp_source` | texto curto, pode ser nulo | `activity_id` ou `run_id` da morte, para não aplicar duas vezes |

Precisa de migration (o programmer faz). Personagens existentes começam com 0.

## 11. Arquivos e funções afetados (para o programmer)

| Arquivo:linha | Função | O que muda |
|---|---|---|
| `src/asterion/infrastructure/db/models.py:135` | `Character` | Novas colunas (§10) |
| `src/asterion/application/progression.py:60` | `consolidate_character_level` | Sem mudança; recuperação acontece antes dela |
| novo, em `src/asterion/application/` | `apply_pve_death`, `recover_fallen_xp` | Funções únicas usadas por todos os modos |
| `src/asterion/application/road.py:5964` | `_settle_road_defeat` | Aplicar morte |
| `src/asterion/application/road.py:6187` | `_expire_activity` | Aplicar morte (B6) |
| `src/asterion/application/road.py:2918` | `_settle_hunt` | Recuperar |
| `src/asterion/application/road.py:3234` | `_settle_exploration` | Recuperar |
| `src/asterion/application/road.py:6142` | `_hunt_defeat_view` | Levar XP caído/perdido para a tela |
| `src/asterion/application/group_hunts.py:1000` | `_settle_terminal` | Morte/recuperação por membro |
| `src/asterion/application/group_hunts.py:1090` | `_expire_in_session` | Aplicar morte |
| `src/asterion/application/dungeons.py:2555` | `_encounter_defeat` | Morte só na falha sem Braseiro |
| `src/asterion/application/dungeons.py:2087` | vitória de encontro | Recuperar |
| `src/asterion/application/dungeons.py:2225` | `abandon` | L6 |
| `src/asterion/application/round.py:1266` | derrota da Ronda | Aplicar morte |
| `src/asterion/application/world_events.py:651` | derrota do Evento | Aplicar morte |
| `src/asterion/application/world_event_veu_combat.py` | derrota da Ruptura | Aplicar morte |
| `src/asterion/application/legacy.py:222` | `confirm` | Zerar XP caído (B3) |
| `src/asterion/bot/road_ui.py:389` e `:1289` | telas de Derrota/Vitória | Aviso e linha ♻️ |
| `src/asterion/bot/dungeon_ui.py:357` | Derrota da Masmorra | Aviso |
| `src/asterion/bot/groups_ui.py` | resultado da Caçada em Grupo | Aviso por membro |
| Não mexer | `pvp.py:1275`, `pvpve.py`, `guild_battle.py`, `round.py:970` | PvP fora |

## 12. Lacunas para o autor

**L1. Flagelos.** O pedido listou o Flagelo como PvP, mas no código ele é um chefe mundial **contra jogadores juntos** (PvE): `src/asterion/application/flagelos.py`, combate em `:1035`. A morte lá já tem reentrada de 2 min com vida cheia.
- A) Fica fora (como foi pedido), porque é um Evento de comunidade e a penalidade afastaria gente.
- B) Entra, como os outros Eventos PvE.
- **Recomendo A.** O Flagelo depende de muita gente participando.

**L2. Segunda morte: o XP atual vira o novo caído?**
- A) Sim (padrão Souls): perde o caído antigo, e o XP juntado desde então vira o novo caído.
- B) Não: perde o caído antigo e também o atual, sem novo caído.
- **Recomendo A.** É o que o jogador de Souls espera e é mais simples de explicar.

**L3. Morte parcial num grupo que vence (Caçada em Grupo e Masmorra).**
- A) O caído não perde nem recupera.
- B) O caído perde, mesmo com a vitória do grupo.
- C) O caído não perde e ainda recupera.
- **Recomendo A.** Pune o grupo que perde, sem punir quem foi salvo pelos colegas, e evita recuperar "de carona".

**L4. Missão de Chefe em Coop, Provação de Classe e Juramento/Expedição entram?**
- A) Todos entram.
- B) Só a Missão de Chefe entra; Provação e Juramento ficam fora porque já têm custo próprio (a Provação é consumida na derrota, GDD linha 1463).
- **Recomendo B.**

**L5. Masmorra: Retry pelo Braseiro de Masmorra tira XP?**
- A) Não tira (o Braseiro é checkpoint).
- B) Tira a cada derrota total.
- **Recomendo A.**

**L6. Abandonar a Masmorra com combate aberto conta como morte?**
- A) Sim. B) Não.
- **Recomendo A**, para não virar fuga sem custo.

**L7. XP caído e subida de nível (B1).**
- A) O XP caído entra inteiro no nível atual, mesmo que o jogador tenha subido de nível por outro meio.
- B) Ao subir de nível, o XP caído se perde.
- **Recomendo A**, porque é simples e não pune quem fez Missão.

**L8. Caçada solo e Ronda** existem no código, mas a navegação aprovada em 2026-11-29 tirou Caçada e Ronda do Desbravar. Se ainda forem alcançáveis, a regra vale para elas também. **Recomendo** aplicar mesmo assim, para o código ficar igual em todo o PvE.

**L9. Texto do aviso.** O rascunho (§9) mostra o número de XP. **Recomendo** mostrar o número: o jogador precisa ver o que está em jogo.

## 13. Critérios de aceite (para o QA)

Básico:
- CA1. Personagem Nv.5 com 1.000 XP no nível morre no Desbravar: fica Nv.5, `xp = 0`, `fallen_xp = 1.000`.
- CA2. Coroas, equipamento, Materiais e Inventário iguais antes e depois da morte (só os Consumíveis usados na luta diminuem, como hoje).
- CA3. Vence a luta seguinte do Desbravar: `xp` = XP da vitória + 1.000; `fallen_xp = 0`; a tela mostra `♻️ 1.000 XP recuperado`.
- CA4. Morre de novo antes de vencer: o caído de 1.000 some; o novo `fallen_xp` é o `xp` que havia na hora (regra L2-A); a tela mostra os dois avisos.
- CA5. Recuperar que passa do requisito do nível sobe de nível normalmente.
- CA6. Morte com `xp = 0` não dá erro e deixa `fallen_xp = 0`.

Modos:
- CA7. Derrota na Arena, Duelo, Sala 1x1, Batalha de Guildas e PvPvE (para jogador) não altera `xp` nem `fallen_xp`.
- CA8. Vitória em PvP não recupera XP caído.
- CA9. Caçada em Grupo derrotada: todos os membros perdem, cada um com o próprio XP.
- CA10. Caçada em Grupo vencida: só membros vivos recuperam, cada um o próprio XP caído; membro caído fica como estava (regra L3-A).
- CA11. Masmorra Falhada sem Braseiro ativo aplica a morte uma vez por membro; Retry com Braseiro ativo não aplica.
- CA12. Vitória num encontro da Masmorra recupera o XP caído.
- CA13. Prólogo e Crônica não aplicam a penalidade.

Bordas:
- CA14. Fechar o Telegram no meio da luta e voltar: nada muda.
- CA15. Atividade expirada por inatividade aplica a morte (B6).
- CA16. Estourar os 30 s do turno não aplica a morte.
- CA17. Repetir o callback da Derrota ou do Descansar não aplica a penalidade duas vezes.
- CA18. Descansar não devolve nem apaga o XP caído.
- CA19. Ascensão de Legado zera `fallen_xp`.
- CA20. No Nv.60 a morte não muda nada.
- CA21. A tela de Derrota continua com só `🔥 Descansar` e `🏠 Menu Principal`.
- CA22. Migration: personagens existentes ficam com `fallen_xp = 0`; `alembic upgrade head` e `alembic check` passam num banco descartável.
