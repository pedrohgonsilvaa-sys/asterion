# A Ruptura do Véu: nova mecânica de batalha (v0.1.0, PROPOSTA)

Data: 2026-12-11. Autor da diretriz: o autor (modelo de combate do Flagelo, já aprovado). Os detalhes marcados "decisão delegada ao agente, 2026-12-11" foram decididos pelo Game Designer por delegação do autor.

## 1. Fonte e exceção autoral

- `SOURCE_AUTHORITY.md` não tem uma seção própria para A Ruptura do Véu. Ele só diz (exceção do Flagelo) que a regra geral de Evento Mundial vale e que o Véu não é alterado pelos Flagelos. A fonte do Véu é a especificação final **v1.3.0** (não está no repositório) mais `docs/specs/EVENTO_RUPTURA_DO_VEU_DECISOES_TECNICAS.md`. Onde a v1.3.0 não define, vale o comportamento existente no código.
- Esta spec é uma **exceção autoral formal à v1.3.0 §13, §14 e §17 (janela e entrada)**, como foi feito com O Despertar dos Flagelos: decisão do autor, 2026-12-11. Vale só para A Ruptura do Véu. Não altera o Evento Mundial genérico (`domain/world_events.py`) nem o Flagelo.
- Ela substitui, no Véu: a janela de 10 s (decisão autoral anterior, que já tinha trocado os 20 s da v1.3.0), a espera da próxima rodada ao entrar (§14.1), a rodada de bloqueio ao trocar de Núcleo (§14.2) e a ausência de Consumíveis.
- Ao implementar, o programador deve registrar a exceção em `SOURCE_AUTHORITY.md` (parágrafo novo, datado 2026-12-11) e em `EVENTO_RUPTURA_DO_VEU_DECISOES_TECNICAS.md`.

## 2. O que existe hoje

- Rodadas por Núcleo (`VeuEventRound`), abertas pelo scheduler a cada 2 s se o Núcleo tem jogador. Janela fixa de **10 s** (`DECISION_WINDOW`), travada por CHECK no banco.
- IA do inimigo decide **na abertura** (semente determinística, telégrafo visível). Jogadores agem na janela: Atacar, Defender, Artes 1 a 3. Fechamento só pelo relógio.
- Entrar em Núcleo: quem entra com rodada aberta só age na **próxima**; quem troca de Núcleo espera mais 1 rodada.
- AFK: 1 rodada sem ação = 1/3, 2/3, 3/3 = removido do Núcleo (continua no Evento).
- Resolução em lote (`domain/veu_combat.py::resolve_batch`) e simulador (`EngineRoundSimulator`) já são **compartilhados com o Flagelo** e já sabem resolver Consumível (`action_type == "consumable"`). Só falta o Véu aceitar a ação.
- Derrota: HP 0, sai do Núcleo, reentrada em 2 min (`REENTRY_DELAY`). Recompensa, ranking de contribuição e Vigor são acertados no fim (`settle_occurrence`).

## 3. O que muda (resumo)

| Tema | Hoje | Novo |
|---|---|---|
| Janela | 10 s | **30 s** ou antes, se todos os presentes agirem |
| Entrada | espera a próxima rodada | **age na rodada aberta**; se não há rodada, ela abre na hora |
| Troca de Núcleo | +1 rodada bloqueada | sem bloqueio (sair cancela a ação aberta) |
| Ações | Atacar, Defender, Arte 1-3 | + **Consumíveis** (máx. 3 por luta) |
| Tela | botões só com Núcleo ATIVA e sem remoção | botões **sempre visíveis** para quem está na luta |
| Reentrada após derrota | volta com HP 0 (falha, ver §9) | volta com **HP cheio** |

## 4. Fluxo de entrada

1. O jogador toca num Núcleo (`veu:n:<chave>`). O handler já faz `join` + `enter_nucleus`; mantém-se.
2. `enter_nucleus` passa a, na mesma transação:
   - se o Núcleo está ATIVA e **não há** rodada não resolvida, abrir a rodada (`open_round`) e gravar as decisões do inimigo (`commit_enemy_decisions`);
   - gravar `acts_from_round = número da rodada aberta` (se a rodada já fechou ou está RESOLVING, `acts_from_round = próxima`). Sem `first_action_round`, sem `SWITCH_BLOCKED_ROUNDS` (passam a valer 0).
3. Entrada no Evento (`join`) não muda: janela igual à duração do evento, 60 min (`ENTRY_WINDOW`; decisão do autor, 2026-12-26; antes eram 15 min), capacidade 200, sem custo de Vigor na entrada. O Vigor segue cobrado só no acerto final, como hoje (decisão de 2026-11-30 já em vigor).
4. Quem entra no meio da rodada **não está entre os alvos escolhidos na abertura** (alvos são gravados com a IA); age normalmente e passa a ser alvo na rodada seguinte. Decisão delegada ao agente, 2026-12-11: preserva a determinística da semente.
5. Quem volta após remoção por AFK (`nucleus_removed_at`) também entra agindo na rodada aberta; `afk_streak = 0`.

## 5. Rodada

- Duração: **30 s** (`DECISION_WINDOW = timedelta(seconds=30)`, mesmo número do Flagelo `TURN_SECONDS`).
- Cada Núcleo tem a sua rodada, como hoje. A IA decide na abertura (telégrafo continua).
- **Fechamento antecipado:** ao registrar uma ação, se todos os presentes que agem nesta rodada já agiram, `decision_deadline = agora` e a rodada resolve na hora. "Presentes que agem" = participantes com `current_nucleus_id = Núcleo`, sem `voluntary_exit`, sem remoção e `acts_from_round <= round_number`. Sem presentes agindo, não fecha antecipado.
- Sair do Núcleo também reavalia o fechamento (se os que restam já agiram, fecha).
- Próxima rodada: abre pelo scheduler (tick de 2 s) depois da resolução, como hoje.

## 6. Ações

Atacar, Defender, Arte 1 a 3 (iguais a hoje) e **Consumível** (novo). Uma ação por jogador por rodada; repetir a mesma é idempotente; trocar de ação depois de registrada continua proibido (`action_already_registered`).

- **Quem não age em 30 s perde a vez**: nenhuma ação automática, sem Defender automático. Conta no AFK (1/3, 2/3, 3/3, `AFK_LIMIT = 3`, remoção do Núcleo, sem sair do Evento). Número existente, não muda.

## 7. Ordem de resolução (`resolve_batch`)

1. Dano dos jogadores (Atacar/Artes), medido pelo motor sobre o estado inicial da rodada, em ordem determinística por `character_id`; Barreira inimiga absorve primeiro; sobradano não conta.
2. Dissipador (Consumível) tira o buff de ATQ do inimigo.
   - Barreira dos jogadores usada nesta rodada entra aqui e já segura o golpe do turno; só o excedente vai para a vida. O turno do uso conta na duração (decisão do autor, 2026-12-24).
3. Resposta do inimigo (decidida na abertura). Inimigo derrotado nesta rodada **ainda age** (simultâneo, v1.3.0 §13.4). Defender reduz 45% (`DEFEND_MITIGATION`).
4. Suporte direto (cura, proteção, Purificação, Antídoto, Resguardo).
5. Ticks de DoT já carregados.
6. HP final, derrotas, envelhecimento de efeitos, Barreiras e recargas.

Artes e Defender têm recarga como no Desbravar: Arte de recarga N usada na rodada R volta em R+N+1; Defender não repete na rodada seguinte. A recarga vale por Núcleo e zera ao voltar de uma derrota (decisão do autor, 2026-12-24).

Resumo para o jogador: "todos agem juntos, depois o inimigo". Nada novo de número.

## 8. Consumíveis (limite 3)

Reaproveitar a regra do Flagelo (`_spend_consumable`), com os mesmos números:

- Famílias: Cura, Proteção, Purificação, Antídoto, Dissipador, Resguardo (`CONSUMABLE_FAMILIES`), só `UseContext.COMBAT_PVE`.
- **Máx. 3 por luta por jogador** (`CONSUMABLE_LIMIT_PER_FIGHT = 3`).
- **Luta** no Véu = desde a última derrota do jogador na ocorrência (ou desde a entrada no Evento, se nunca caiu). Sair e entrar de novo em Núcleo **não** zera o limite. Decisão delegada ao agente, 2026-12-11: no Véu sair do Núcleo não tem espera, então zerar ao reentrar permitiria burlar o limite. A reentrada após derrota abre luta nova (igual ao Flagelo).
- Recarga CD2: não pode usar na rodada seguinte à do último uso (mesmo Núcleo). Cura só com vida faltando. Dissipador só se algum inimigo do Núcleo tem buff de ATQ. Purificação/Antídoto só com debuff/DoT. Resguardo sempre.
- Gasta 1 unidade ao **registrar**. Sair do Núcleo com a rodada aberta devolve a unidade e apaga a ação (não conta no limite).
- Cura e Barreira de Consumível valem para o jogador, mas **não entram** nas métricas de contribuição e ranking (`credited=False`, já no motor).
- Erros novos na UI: `consumable_limit`, `consumable_cooldown`, `consumable_useless`, `consumable_no_target`, `no_consumable` (copiar textos do Flagelo).

## 9. Saída, morte e reentrada

- **Sair do Núcleo** (↩️ Núcleos): continua sem punição e sem sair do Evento. Novo: a ação registrada na rodada **aberta** é apagada (Consumível devolvido) e o fechamento antecipado é reavaliado. Decisão delegada ao agente, 2026-12-11: impede agir num Núcleo e trocar para outro na mesma janela.
- **Sair do Evento** (`leave_event`): como hoje; também apaga a ação aberta.
- **Morte** (HP 0 no fim da resolução): `defeated_at`, `reentry_available_at = agora + 2 min`, sai do Núcleo, `afk_streak = 0`. Não conta como saída voluntária. Número existente (`REENTRY_DELAY`).
- **Reentrada** após 2 min: volta com **HP cheio e estado limpo** (`participant.hp = None`, `combat_state = {}`), age na rodada aberta (§4). **Correção de falha existente:** hoje `enter_nucleus` não zera o HP, então quem volta continua com HP 0 e é ignorado pelo simulador (`unit.hp <= 0`). O HP e o limite de Consumíveis dos outros Núcleos/Fases não mudam.
- **Antes dos 2 min:** `reentry_pending`, como hoje.

## 10. Tela de combate

- Quem está na luta (Núcleo atual = este, sem remoção) vê **sempre**: ⚔️ Atacar, 🛡️ Defender, ✨ Arte 1-3, 🧪 Consumíveis, 👥 Participantes, 🔄 Atualizar, ↩️ Núcleos. Não some com "ação registrada", "aguardando próxima rodada" nem entre rodadas.
- Estado em texto: `⏱️ <segundos>`; "✅ Ação registrada." se já agiu; "⏳ Você age a partir do próximo turno." (só quando a rodada atual já fechou na entrada); "🧪 Consumíveis: n/3".
- Botão fora de hora (rodada trocou, janela fechada, já agiu): alerta curto, a tela é atualizada. Callbacks com número de rodada velho respondem `decision_window_closed`.
- 🔄 Atualizar: callback só de leitura (`veu:r:<chave>`), que **não** reentra. Removido por AFK ou derrotado: sem botões de ação; mostra "Entrar de novo" (derrotado: com a contagem da reentrada).
- Consumíveis: tela de escolha igual à do Flagelo (🧪 nome × quantidade, `veu:c:<chave>:<rodada>:<item>`).

## 11. Preservado (não muda)

- Agenda, Fases (3), Núcleos (9), N global por fase congelado, escalonamento, `PHASE_ADVANCE_RESOLVED = 2`, vitória pelo Núcleo I, prazo de 60 min (FRACASSADO).
- IA determinística e semente; bestiário e kits; Barreira dos kits (2 turnos, `BARRIER_DURATION_TURNS`).
- Elegibilidade (1 fase, decisão do autor de 2026-12-26; antes 2 ; 8 pontos de contribuição), recompensa `reward_bundle`, XP, Vigor cobrado no acerto, penalidade ×0,5 sem Vigor, Códice, acerto único (`settle_occurrence`).
- Contribuição e ranking: Ações Significativas, `major_contributions`, `heal_by_character`, `barrier_absorbed_for`, `protection_credit`. Consumível não conta como contribuição.
- Entrada no Evento (os 60 min; decisão do autor, 2026-12-26), capacidade 200, saída voluntária, avisos 10/5 min.
- O Flagelo e o Evento Mundial genérico não mudam.

## 12. Arquivos que o programador toca

Código:
- `src/asterion/domain/world_event_veu.py`: `DECISION_WINDOW` 30 s; `SWITCH_BLOCKED_ROUNDS = 0` / `SWITCH_ALLOWS_IMMEDIATE_ACTION = True`; `first_action_round` (age na rodada aberta); constantes de Consumível (ou importar do Flagelo).
- `src/asterion/application/world_event_veu.py`: `ACTION_TYPES += consumable`; `enter_nucleus` (abre rodada, `acts_from_round`, HP cheio na reentrada); `register_action` (Consumível + fechamento antecipado + `resolve_round` pós-commit); `leave_nucleus`/`leave_event` (apagar ação aberta, devolver Consumível, reavaliar fechamento); `due_round_ids`/`resolve_round` (aceitar `deadline = agora`); filtrar ações de quem saiu antes de chamar o simulador.
- `src/asterion/application/world_event_veu_combat.py`: só ajustar o comentário "só Flagelos" (a lógica já serve).
- Preferível extrair `_spend_consumable`, `_refund_open_consumable` e `_has_consumable_target` de `application/flagelos.py` para um módulo comum, em vez de copiar.
- `src/asterion/application/world_event_veu_views.py`: `NucleusScreen` com contador de Consumíveis, `acted`, `waiting`, opções de Consumível.
- `src/asterion/bot/world_event_veu_ui.py`: botões sempre visíveis, 🧪, 🔄, textos de erro, tela de Consumíveis.
- `src/asterion/bot/world_event_veu_handlers.py`: callbacks `veu:c:`, `veu:r:`; `register` aceita Consumível; tratar `consumable_*`.
- `src/asterion/infrastructure/db/models.py` + **nova migration Alembic**: `ck_veu_round_window` (hoje exige `deadline = opened_at + 10 s`) vira `deadline >= opened_at AND deadline <= opened_at + 30 s`; `ck_veu_action_type` passa a aceitar `'consumable'`. `VEU_DECISION_WINDOW` no models acompanha o domínio.
- `src/asterion/bot/round_scheduler.py`: comentário "10 s rounds"; intervalo de 2 s continua.
- `SOURCE_AUTHORITY.md` e `docs/specs/EVENTO_RUPTURA_DO_VEU_DECISOES_TECNICAS.md`: registrar a exceção (§1).

Testes (QA ajusta/cria): `tests/test_world_event_veu_application.py`, `test_world_event_veu_domain.py`, `test_world_event_veu_upkeep.py`, `test_world_event_veu_ui.py`, `test_veu_event_persistence.py`, `test_world_event_veu_combat_flow.py`.

## 13. Riscos

- `application/flagelos.py`, `domain/veu_combat.py`, `application/world_event_veu_combat.py` e `tests/test_veu_event_persistence.py` têm alterações não commitadas (trabalho do Flagelo). Evitar conflito: coordenar antes de extrair o helper comum.
- Migration muda CHECKs de tabelas com dados: rodar em banco descartável (`alembic upgrade head` + `alembic check`).
- Fechamento antecipado com 1 jogador faz rodadas de poucos segundos; o tick de 2 s limita a cadência. Observar carga.
- Corrida entre `register_action` (fecha) e scheduler (resolve): `resolve_round` já é idempotente (`begin_round_resolution`); manter a ordem de trava ocorrência, depois rodada.
- Reentrada com HP cheio muda o balanceamento (morrer custa só 2 min); mesma regra do Flagelo e da Masmorra-Evento existente.

## Lacunas para o autor

1. Limite de 3 Consumíveis por luta: decidi "desde a última derrota". Alternativa: 3 por Núcleo entrado (mais permissivo). Recomendo manter a minha.
2. Troca de Núcleo agora é sem bloqueio. Alternativa: manter 1 rodada de espera só ao trocar. Recomendo sem bloqueio, já que a ação aberta é cancelada ao sair.
3. Defender automático para quem não age: não incluído (a regra do Flagelo é "perde a vez").
4. Ordem do "depois o inimigo age": mantive o lote simultâneo existente (inimigo derrotado ainda age). Se o autor quiser inimigo morto não agir, é mudança de regra do motor e quebra o Flagelo.

## Critérios de aceite

1. Entrar num Núcleo sem rodada aberta abre a rodada e o jogador consegue registrar Atacar na mesma interação.
2. Entrar com rodada aberta permite agir na mesma rodada (`acts_from_round` = rodada aberta); trocar de Núcleo não bloqueia.
3. `DECISION_WINDOW` = 30 s; rodada nova tem `decision_deadline <= opened_at + 30 s` e o banco aceita.
4. Com 2 jogadores, o 1º age: rodada continua aberta. O 2º age: rodada resolve na hora (sem esperar 30 s) e o estado vai a RESOLVED.
5. Jogador que entra no meio da rodada, depois de todos terem agido, mantém a rodada aberta até agir ou até 30 s.
6. Sem ação em 30 s: perde a vez, sem Defender automático, AFK 1/3; 3 rodadas seguidas removem do Núcleo (não do Evento).
7. Registrar Consumível aceita as 6 famílias, gasta 1 unidade; o 4º na mesma luta falha com `consumable_limit`; uso na rodada seguinte falha com `consumable_cooldown`; Cura com HP cheio falha com `consumable_useless`.
8. Sair do Núcleo com rodada aberta devolve o Consumível, apaga a ação e reavalia o fechamento antecipado.
9. Sair e reentrar no Núcleo não zera o limite de 3; reentrar após derrota zera.
10. Derrotado: fora do Núcleo, `reentry_pending` antes de 2 min; após 2 min volta com HP cheio, `combat_state` limpo, e o simulador o inclui na rodada.
11. Cura/Barreira de Consumível não aumentam contribuição nem ranking; dano e suporte de Artes seguem contando.
12. Tela de combate mostra Atacar, Defender, Artes, Consumíveis e Atualizar para quem está na luta, inclusive depois de agir e quando aguardando; 🔄 não reentra jogador removido.
13. Ordem de resolução igual ao §7 (testes de `test_veu_combat.py` seguem verdes sem alteração).
14. Recompensa, elegibilidade, Vigor, ranking, prazo de 60 min e `settle_occurrence` sem mudança (testes existentes verdes).
15. Flagelo e Evento Mundial genérico sem alteração de comportamento.
