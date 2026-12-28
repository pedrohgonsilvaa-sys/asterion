# ASTERION — Penalidade de Morte no PvE ("XP Caído") e Fugir — v0.2.0 FINAL

- Data: 2026-12-05
- Estado: **FINAL**. As decisões são do autor (2026-12-04 e 2026-12-05). Junto com `docs/balance/ASTERION_ESCALA_NOVA_v1.0.0_FINAL.md`, esta spec faz parte da **Baseline Numérica v2.0** (registro em `SOURCE_AUTHORITY.md`).
- Substitui: `docs/specs/ASTERION_SPEC_PENALIDADE_MORTE_PVE_v0.1.0_PARA_APROVACAO.md`, que fica como histórico.
- Acrescenta uma regra nova à Fonte Mestra. O GDD v1.7.1 não define perda de XP na derrota (§18.3, linhas 1155–1161; §19.1, linhas 1260–1299). Vigor, Braseiro, recompensas e Retry continuam como estão.
- Código de referência: `origin/main` em `f829e21`. Caminhos relativos a `src/asterion/`.
- Números: esta spec não cria número de jogo. O XP em jogo é o do nível atual, no máximo 990 na escala v1.0.0.

---

> **2026-12-28:** a quantidade perdida (D1 e §7.1) e o caso B8 foram substituídos por `docs/specs/ASTERION_ENCONTROS_DESBRAVAR_v1.0.0.md` §4: cai 10% do XP do nível, não todo ele.

## 1. Regra em uma frase

Morreu em combate PvE: o XP do nível atual "cai" naquele lugar. Venceu um combate PvE **no mesmo lugar**: pega tudo de volta. Morreu de novo antes disso, em qualquer lugar: o XP caído antigo some e o XP atual vira o novo caído. **Fugir** não perde XP, mas perde a recompensa e custa um golpe do inimigo.

## 2. Decisões do autor (fechadas)

| # | Decisão |
|---|---|
| D1 | Morte em combate PvE faz perder o XP acumulado no nível atual (`characters.xp`) |
| D2 | O personagem não cai de nível |
| D3 | Não perde equipamento, Coroas nem Materiais. O que já foi gasto continua gasto |
| D4 | O XP perdido fica "caído" e é recuperado vencendo um combate PvE **no mesmo lugar** (§5) |
| D5 | Morrer de novo antes de recuperar faz perder o XP caído antigo de vez |
| D6 | PvP fica fora |
| D7 | Caçada em Grupo entra |
| D8 | **Flagelo entra** (o autor recusou deixar fora) |
| D9 | **Fugir é obrigatório em todo combate PvE.** Fugir não perde XP, perde a recompensa do combate, e Vigor, consumíveis e materiais gastos continuam gastos |
| L2 | Segunda morte: perde o caído antigo, e o XP atual vira o novo caído |
| L3 | Morte parcial num grupo que **vence**: o membro caído não perde e não recupera |
| L4 | Missão de Chefe em Coop entra. Provação de Classe e Juramento/Expedição ficam fora (já têm custo próprio) |
| L5 | Retry pelo Braseiro de Masmorra não tira XP (é checkpoint) |
| L6 | Masmorra: com combate aberto, **Abandonar vira Fugir** (o inimigo age antes de sair). No lobby, entre combates, Abandonar não tem custo |
| L7 | O XP caído sobrevive à subida de nível por outro meio. Ao recuperar, entra inteiro no nível atual |
| L8 | Vale também para Caçada solo e Ronda, se ainda forem alcançáveis |
| L9 | A tela mostra o número de XP caído |
| F1 | Fugir **não falha**, mas custa a vez: o inimigo faz a ação dele antes de o jogador sair. Se essa ação matar, é morte (com penalidade) |
| F2 | Fugir em Grupo é individual; em Masmorra encerra a run como falhada (§7) |
| F3 | Inatividade até a atividade expirar **conta como morte** |

## 3. Termos

- **XP do nível atual:** `characters.xp` guarda só o XP dentro do nível (`application/progression.py`). Perder o XP do nível é zerar esse campo.
- **XP caído:** valor guardado no personagem, à espera de ser recuperado num lugar.
- **Lugar:** onde o XP caiu (§5).
- **Morrer:** terminar o combate com 0 HP, o combate fechar como derrota, ou a atividade expirar por inatividade (F3).
- **Fugir:** ação de combate que tira o jogador da luta (§6).

## 4. Modos

### 4.1 PvE: entram (morte, recuperação e Fugir)

| Modo | Derrota no código | Lugar (§5) |
|---|---|---|
| Desbravar (luta) | `application/road.py:6077` `_settle_road_defeat` | Região |
| Caçada solo (L8) | `application/road.py:6077` | Região |
| Caçada em Grupo | `application/group_hunts.py:1000` `_settle_terminal`; `:1090` `_expire_in_session` | Região |
| Ronda (L8) | `application/round.py:1266` | Região |
| Missão de Chefe em Coop (L4) | `application/campaign_coop.py:372` | Região |
| Masmorra | `application/dungeons.py:2555` `_encounter_defeat` | Masmorra |
| Evento Mundial | `application/world_events.py:651` | Evento |
| Ruptura do Véu | `application/world_event_veu_combat.py` | Evento |
| Flagelo (D8) | `application/flagelos.py:710-716` `_exit(defeated=True)` | Flagelo |

### 4.2 PvE: sem penalidade de XP, mas com Fugir

| Modo | Por quê |
|---|---|
| Provação de Classe (`application/class_trials.py:630`) | L4: já é consumida na derrota (GDD linha 1463) |
| Juramento / Expedição (`application/oaths.py:760`) | L4: custo próprio |

Fugir nesses modos tem o mesmo efeito da derrota (Provação) ou do "Abandonar Provação" (`application/oaths.py:641`) que já existe, sem tocar no XP.

### 4.3 Fora

- Prólogo (`application/prologue.py:300`): tutorial com regra própria (GDD linhas 408–425). Sem Fugir.
- Crônica (`application/chronicle_encounters.py`): pausada.
- PvP: Arena, Duelo, Salas 1x1 (`application/pvp.py`), Batalha de Guildas, PvPvE contra jogador (`application/pvpve.py`), morte por jogador na Ronda (`application/round.py:970`). **PvP é neutro:** não tira XP, não apaga nem recupera XP caído, não conta como "morrer de novo" e não tem Fugir por esta spec.
- No PvPvE, a luta contra a **criatura** é PvE (entra); a luta contra o **jogador** é PvP (fora).

## 5. Lugar onde o XP cai e onde é recuperado

| Tipo de lugar | Chave | Recupera quando |
|---|---|---|
| **Região** | `region_id` da Região do combate | o personagem vence vivo um combate PvE de Região (Desbravar, Caçada solo ou em Grupo, Ronda, Missão Coop) **na mesma Região** |
| **Masmorra** | id da Masmorra (`dungeon_id`, a definição e não a run) | o personagem vence vivo um encontro (`application/dungeons.py:2421` `_encounter_victory`) **na mesma Masmorra**, em qualquer run |
| **Flagelo** | `flagelo_id` da definição (ex.: `varkhenn`) | o Flagelo é derrotado (`application/flagelos.py:1147` `_defeat`) com o personagem **em combate e com HP > 0** naquele momento |
| **Evento** | `definition_id` do Evento (Evento Mundial ou Ruptura) | o personagem vence vivo um combate do **mesmo Evento**, nesta ocorrência ou numa próxima |

- Vencer num lugar diferente **não** recupera e **não** apaga o XP caído. Ele continua guardado.
- Morrer em qualquer lugar PvE (§4.1) aplica L2: o caído antigo some, e o XP atual vira o novo caído, com o **lugar novo**.
- Exemplo do autor: morreu nas Terras do Ocaso; vencer no Desbravar dos Vales dos Enforcados não recupera. Precisa vencer um combate PvE nas Terras do Ocaso.
- A proposta extra de 2026-12-04 ("o primeiro Desbravar naquela Região leva ao Local onde o XP caiu") **não entra** nesta spec, porque o Desbravar sorteia o Local. Se o autor quiser, vira um pedido separado.

## 6. Fugir

### 6.1 Regra

1. Todo combate PvE de §4.1 e §4.2 tem a ação **Fugir**. É uma ação do turno do jogador, como Atacar ou Defender, e só aparece quando o jogador pode agir.
2. Ao escolher Fugir, o turno do jogador acaba sem ataque. Os inimigos fazem a ação deles normalmente, inclusive uma Ação Preparada.
3. Se o jogador ainda estiver com HP > 0 depois disso, ele sai do combate. O resultado é **fuga** (`fled`): não é vitória nem derrota.
4. Se a ação do inimigo zerar o HP, o resultado é **derrota**, e a penalidade de morte se aplica.
5. Fugir não falha por sorteio. Não existe chance nem atributo envolvido (F1).
6. Fuga: **não** perde XP; **não** recupera XP caído; **não** recebe a recompensa do combate (XP, Coroas, drops, materiais, pontos de Evento ou Flagelo daquele combate); Vigor, consumíveis e materiais gastos **não voltam**.
7. Depois da fuga, o jogador volta à tela de origem da atividade (Aventura, Região, Masmorra ou hub do Evento) com o HP que tinha. Não vai para o Braseiro.
8. Estourar o tempo do turno (30 s) só passa a vez (`domain/combat.py` `expire_turn`/`pass_turn`). Não é fuga e não é morte.

### 6.2 Fugir em Grupo (Caçada em Grupo, Missão Coop, Flagelo, Evento)

- Cada membro foge sozinho, com a regra 6.1. Os inimigos agem antes de ele sair.
- Quem foge sai sem recompensa e sem perder XP. O grupo continua.
- Se todos os membros vivos fugirem, o combate termina como **fuga do grupo**. Os membros que já estavam caídos sofrem a morte (o grupo não venceu).
- Se o grupo **vencer** depois que um membro fugiu, quem fugiu não recebe nada daquela vitória e não recupera XP caído.
- Flagelo: sair do combate com HP > 0 passa a ser Fugir (com a ação do Flagelo antes de sair). A recarga de reentrada de 2 minutos continua (`domain/flagelos.py:42`).

### 6.3 Fugir em Masmorra (L6 nova)

- **Com combate aberto:** o botão Abandonar a Masmorra vira Fugir. Vale a regra 6.1: o inimigo age antes.
  - Se o jogador sobreviver, a run termina como **Masmorra Falhada**, sem recompensa da run e sem penalidade de XP. O Vigor de entrada não volta.
  - Se morrer, é derrota, com a regra da Masmorra (§7.3).
- **No lobby, entre combates:** Abandonar continua sem custo, como hoje (`application/dungeons.py:2225`).
- **Masmorra em grupo:** um membro que foge sai da run sem recompensa e sem perder XP; a run continua para os outros. Se todos os vivos fugirem, a run falha, e os membros caídos sofrem a morte.

### 6.4 Inatividade (F3)

- A atividade que expira por inatividade (`ROAD_ACTIVITY_GRACE` de 30 min, `application/road.py:506`; expiração em `application/road.py:6318`) **conta como morte**.
- Em Grupo, a expiração (`application/group_hunts.py:1090`) conta como morte para todos os membros ainda ativos.
- Motivo: se contasse como fuga, fechar o Telegram seria uma fuga sem nem o golpe do inimigo.
- Desconectar não é morte: a luta fica salva e volta ao reabrir.

## 7. Regras

### 7.1 Ao morrer em PvE (por personagem, uma vez por combate ou run)

1. Se já existe XP caído: ele **some** (D5).
2. O valor de `characters.xp` vira o novo XP caído, com o lugar deste combate (§5).
3. `characters.xp` fica 0. O nível não muda.
4. Se o XP do nível era 0, o novo XP caído é 0 (nada a recuperar), e o antigo some do mesmo jeito.
5. Equipamento, Coroas, Materiais e Inventário não mudam por esta regra.

### 7.2 Ao vencer um combate PvE

1. Se o personagem tem XP caído, venceu **vivo** (HP > 0 no fim) e o lugar do combate é o mesmo do XP caído: o XP caído volta inteiro para `characters.xp`.
2. Depois roda a consolidação de nível normal (`consolidate_character_level`). Se passar do requisito, sobe de nível.
3. O XP caído é zerado.
4. Vigor 0 (×0,5) e PowerlevelFactor valem só para o XP novo da vitória. O XP caído volta inteiro.

### 7.3 Masmorra

- Derrota total **sem** Braseiro de Masmorra ativo (Masmorra Falhada): §7.1 para cada membro, uma vez por run.
- Derrota total **com** Braseiro ativo (Retry): sem penalidade (L5).
- Membro caído, com a run continuando e o grupo vencendo: não perde e não recupera (L3).
- Cada encontro vencido vivo na mesma Masmorra recupera (§5).

### 7.4 Caçada em Grupo

- Grupo perde (todos caídos): §7.1 para cada membro.
- Grupo vence: membro vivo aplica §7.2 com o próprio XP caído; membro caído fica como estava (L3).
- Cada um só recupera o próprio XP caído.

### 7.5 Descansar

- Descansar (`application/road.py:2419` `acknowledge_defeat`; `bot/dungeon_ui.py`) só confirma a tela e restaura o HP no Braseiro. Não devolve e não apaga o XP caído.

## 8. Casos de borda

| # | Caso | Regra |
|---|---|---|
| B1 | Sobe de nível com XP caído pendente | O caído continua guardado; ao recuperar, entra inteiro no nível atual (L7) |
| B2 | Nv.60 | `characters.xp` é sempre 0; nada a perder. Um caído de antes do Nv.60 é recuperado e descartado pelo teto |
| B3 | Ascensão de Legado | Zera o XP caído (`application/legacy.py:174` `confirm`) |
| B4 | Fugir com Ação Preparada do inimigo | O golpe preparado sai antes da fuga (regra 6.1) |
| B5 | Fugir atordoado ou sem poder agir | Não dá para fugir; a ação só aparece no turno do jogador |
| B6 | Dois fechamentos ao mesmo tempo | Aplicar com o personagem travado (`with_for_update`), uma vez por `activity_id`/`run_id`/participação |
| B7 | Combate que já abre terminal (inimigo mata antes da 1ª ação) | Derrota normal (`application/road.py:6077`); aplica §7.1 |
| B8 | Flagelo: morre, reentra e morre de novo | Cada morte aplica §7.1. Na segunda, o caído da primeira some (L2) |
| B9 | Flagelo derrotado enquanto o jogador espera a reentrada | Não está em combate, então não recupera |
| B10 | Venceu em outro lugar | Nada muda no XP caído (§5) |

## 9. Texto de UI (rascunho; o narrative-designer faz 3 variantes)

Os números abaixo são só exemplo de tela. Na tela, o número vem do banco, nunca digitado. As linhas seguem o molde da Derrota: título, narração, HP e o aviso por último.

Derrota com XP caído:

```
💀 **Derrota**

*(narração atual)*

❤️ 1/47

⚠️ Seu XP do nível caiu nas Terras do Ocaso: 85 XP. Vença um combate aqui para recuperar. Se cair de novo antes, ele se perde.
```

Derrota que apagou um XP caído antigo (acrescenta uma linha):

```
⚠️ O XP caído anterior se perdeu: 60 XP.
```

Vitória com recuperação, no bloco de Recompensas:

```
✨ 6 XP
♻️ 85 XP recuperado
```

Personagem / HUD, enquanto houver XP caído:

```
💀 XP caído · 85 · Terras do Ocaso
```

Fuga (tela nova; título e texto ficam com o narrative-designer):

```
🏃 **Fuga**

*(narração)*

❤️ 12/47
```

- Botão de combate: placeholder `🏃 Fugir`, um botão por linha (molde aprovado). Rótulo final: narrative-designer.
- A tela de Derrota continua com só `🔥 Descansar` e `🏠 Menu Principal`.
- A tela de Fuga volta à origem da atividade. Os botões seguem o molde da tela de origem; o programmer propõe e o autor aprova.

## 10. Dados

Na tabela `characters` (`infrastructure/db/models.py:86`, ao lado de `xp` na linha 135):

| Coluna | Tipo | Para quê |
|---|---|---|
| `fallen_xp` | BigInteger, padrão 0 | XP caído |
| `fallen_xp_level` | Integer, pode ser nulo | Nível em que caiu (tela e QA) |
| `fallen_xp_scope_kind` | String curta, pode ser nulo | `region`, `dungeon`, `flagelo` ou `event` |
| `fallen_xp_scope_id` | String, pode ser nulo | id do lugar (§5) |
| `fallen_xp_source` | String, pode ser nulo | `activity_id`/`run_id`/participação da morte, para não aplicar duas vezes |

A migration vai junto com a da escala (escala v1.0.0, §5 item 10). Personagens existentes começam com `fallen_xp = 0`.

Resultado de combate novo: `fled`. Precisa ser aceito em todo lugar que hoje trata só `victory`/`defeat`.

## 11. Arquivos afetados (para o programmer)

| Arquivo:linha | O que muda |
|---|---|
| `infrastructure/db/models.py:86` `Character` | colunas de §10 |
| novo em `application/` (ex.: `fallen_xp.py`) | `apply_pve_death(character, scope, source)`, `recover_fallen_xp(character, scope)`; funções únicas para todos os modos |
| `domain/combat.py` | ação `flee`; resultado `fled`; inimigos agem antes de sair |
| `bot/combat_ui.py` e HUDs de combate | botão Fugir |
| `application/road.py:6077` `_settle_road_defeat`; `:6318` `_expire_activity` | morte |
| `application/road.py:2945` `_settle_hunt`; `:3261` `_settle_exploration` | recuperar (lugar = Região) |
| `application/road.py:6272` `_hunt_defeat_view` | aviso de XP caído |
| `application/group_hunts.py:1000`, `:1090` | morte e recuperação por membro; fuga individual |
| `application/dungeons.py:2555`, `:2421`, `:2225` | morte sem Braseiro; recuperar; Abandonar com combate aberto = Fugir |
| `application/round.py:1266` | morte |
| `application/campaign_coop.py:372` | morte e recuperação |
| `application/world_events.py:651`, `application/world_event_veu_combat.py` | morte e recuperação (lugar = Evento) |
| `application/flagelos.py:710-716`, `:1147` | morte ao cair; recuperar na morte do Flagelo; sair = Fugir |
| `application/class_trials.py:630`, `application/oaths.py:641`, `:760` | só Fugir (sem penalidade de XP) |
| `application/legacy.py:174` | zera o XP caído |
| `bot/road_ui.py`, `bot/dungeon_ui.py`, `bot/groups_ui.py`, telas de Flagelo e Evento | avisos, linha ♻️, tela de Fuga |
| Não mexer | `application/pvp.py`, `application/pvpve.py` (luta contra jogador), `application/guild_battle.py`, `application/round.py:970` |

## 12. Critérios de aceite (QA)

Básico:
- CA1. Personagem Nv.5 com 100 XP no nível morre no Desbravar das Terras do Ocaso: fica Nv.5, `xp = 0`, `fallen_xp = 100`, lugar = Terras do Ocaso.
- CA2. Coroas, equipamento, Materiais e Inventário ficam iguais (só os consumíveis usados diminuem).
- CA3. Vence um Desbravar nas Terras do Ocaso: `xp` = XP da vitória + 100; `fallen_xp = 0`; a tela mostra `♻️ 100 XP recuperado`.
- CA4. Vence um Desbravar nos Vales dos Enforcados: `fallen_xp` continua 100.
- CA5. Morre de novo, em qualquer lugar PvE: o caído de 100 some; o novo caído é o `xp` da hora, com o lugar novo; a tela mostra os dois avisos.
- CA6. Recuperar que passa do requisito sobe de nível.
- CA7. Morte com `xp = 0` não dá erro e deixa `fallen_xp = 0`.

Lugares:
- CA8. Morte na Masmorra X: vencer um encontro na Masmorra Y não recupera; na Masmorra X, recupera.
- CA9. Morte no Flagelo Varkhenn; o jogador reentra e está vivo quando Varkhenn morre: recupera. Se estiver esperando a reentrada: não recupera.
- CA10. Morte num Evento: vencer um combate do mesmo Evento recupera; de outro Evento, não.

Fugir:
- CA11. Fugir com o inimigo vivo: o inimigo age uma vez e o jogador sai com resultado `fled`; `xp` e `fallen_xp` não mudam; nenhuma recompensa entra; o Vigor gasto não volta.
- CA12. Fugir com HP baixo e o inimigo matando nessa ação: derrota com penalidade.
- CA13. Fugir nunca falha por sorteio (1.000 tentativas com o inimigo sem dano: 1.000 fugas).
- CA14. Grupo: um membro foge, o grupo vence; quem fugiu não recebe nada e não recupera.
- CA15. Grupo: todos os vivos fogem; os caídos sofrem a morte; quem fugiu não.
- CA16. Masmorra com combate aberto: Abandonar = Fugir; a run termina como Falhada, sem penalidade de XP. No lobby: Abandonar sem custo.
- CA17. Provação de Classe e Juramento têm Fugir, e nenhum deles mexe em `xp` ou `fallen_xp`.
- CA18. Prólogo não tem Fugir.

Modos e bordas:
- CA19. Arena, Duelo, Sala 1x1, Batalha de Guildas e PvPvE contra jogador não mudam `xp` nem `fallen_xp`.
- CA20. Caçada em Grupo derrotada: todos perdem, cada um o próprio XP. Vencida: só os vivos recuperam; o caído fica como estava.
- CA21. Masmorra Falhada sem Braseiro: morte uma vez por membro. Retry com Braseiro: sem morte.
- CA22. Atividade expirada por inatividade: morte. Estourar os 30 s do turno: nada.
- CA23. Repetir o callback de Derrota, Fuga ou Descansar não aplica nada duas vezes.
- CA24. Descansar não devolve nem apaga o XP caído.
- CA25. Ascensão de Legado zera `fallen_xp`. No Nv.60 a morte não muda nada.
- CA26. Migration: todos com `fallen_xp = 0`; `alembic upgrade head` e `alembic check` passam num banco descartável.
