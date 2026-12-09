# Auditoria: Missões Principais, Missões Secundárias e Contratos

**Data:** 2026-12-09
**Pedido:** `docs/PENDENCIAS.md`, item 5 ("Refazer missões e contratos").
**Tipo:** somente leitura. Nenhum código, documento de fonte ou banco foi alterado. Nenhum commit feito.
**Branch lida:** `feat/balance-decisoes-ceil` (HEAD `c900b24`).

---

## 1. Resumo

| Tipo | Fonte vigente | Estado no código | Diferença |
|---|---|---|---|
| Missões Principais (P1–P36) | Sem fonte de conteúdo vigente. `SOURCE_AUTHORITY.md` linha 527 suspende as seções de P1–P36. | **Removidas** no commit `d421b35` (2026-12-02), com código, tela e fluxo. | Está de acordo com a decisão do autor. Restam referências órfãs (seção 4). |
| Missões Secundárias (S1–S36) | Igual às principais: suspensas (linha 527). | **Removidas** no mesmo commit `d421b35`. | Igual às principais. |
| Contratos Regionais | `docs/specs/ASTERION_CONTRATOS_REGIONAIS_DECISOES_FECHADAS_v1_0_0.md` (Fechamento Canônico, 2026-11-13). | **Implementados** (36 contratos, 6 por região; quadro, estados, progresso, resgate). Desligados por padrão (`ASTERION_CONTRACTS_ENABLED=False`). | Estrutura bate com a spec. Há um resto de trava de Missão Principal (gate `P1`…`P30`) e uma mensagem de UI que cita Missão Principal. |

**Conclusão curta:** não existe mais sistema de Missões Principais nem Secundárias no jogo. Para o item 5 ("refazer"), a fonte **não define o conteúdo novo**. Antes de implementar, o autor precisa decidir o formato das novas missões. Os Contratos são o único tipo com sistema vivo e fonte fechada.

---

## 2. Autoridade (de acordo com `SOURCE_AUTHORITY.md`)

- **Missões P1–P36 e S1–S36:** `SOURCE_AUTHORITY.md:527`. Por decisão do autor de 2026-12-02, saem do jogo. "Até lá, nenhuma fonte deste índice vale como regra de jogo para P1–P36 e S1–S36". Os overrides de Coop de Missão, Legado e Contratos que citam essas missões ficam suspensos nessa parte.
- **O que continua:** Desbravar (`:531`) e Prólogo (`:533`), que não são missão.
- **Narrativa Ação × Consequência v1.0.0** (72 nós, 36 Principais + 36 Secundárias): `SOURCE_AUTHORITY.md:129–136`. Ela rege os nós de escolha das missões removidas. Pela regra de `:527`, essa parte também está suspensa.
- **Contratos Regionais:** `SOURCE_AUTHORITY.md:139–145` aponta para o Fechamento v1.0.0. A regra de Contratos fica fora da suspensão de `:527`, porque a spec não cita missões como requisito.
- **Gates de Região e Legado:** `SOURCE_AUTHORITY.md:59–71` (Legado I exige só Nv.60, sem P36).

---

## 3. Missões Principais e Secundárias

### 3.1 Fonte
- Sem fonte vigente de conteúdo. As seções regionais que descrevem P/S (Terras do Ocaso v1.0.19, Vales, Nareth, Várzeas, Altos, Confins) estão suspensas nessa parte pelo índice (`:527`).
- O item 5 de `PENDENCIAS.md` pede "refazer", mas não há documento novo de missões.

### 3.2 O que existia e foi removido
Commit `d421b35` (2026-12-02, `git show --stat d421b35`):
- Aplicação: `p1.py` … `p7.py`, `s1.py` … `s6.py`, `s25.py` … `s36.py`, `nareth_missions.py`, `vde_missions.py`, `varzeas_missions.py`, `altos_missions.py`.
- Bot: `p1_handlers.py`/`p1_ui.py` … (um par por missão), `nareth_missions_*`, `altos_missions_*`, `missions_ui.py`.
- Ajustes em `road.py`, `dungeons.py`, `world.py`, `chronicle.py`, `contracts.py` e outros.

Não há mais arquivos `p*.py`, `s*.py` ou `*_missions*.py` em `src/` (conferido por `git ls-files`).

### 3.3 O que resta (referências órfãs)
| Arquivo:linha | O que é | Situação |
|---|---|---|
| `src/asterion/domain/mission_coop.py:16` | Tupla com P5…S36 que permite Coop de Missão | Código morto. Ainda é consultado. |
| `src/asterion/domain/mission_coop.py:20` | `mission_coop_allowed(quest_id)` | Usado em `application/campaign_coop.py:210` e `application/groups.py:588–592` (`mission_coop_boss_only`). |
| `src/asterion/domain/campaign_combat.py` | Escala de chefe de campanha | Usado pela Crônica e por `road.py:4550`. Não é só missão. |
| `src/asterion/domain/vde_matriarch.py:1` e `application/vde_feats.py:24` | Chefe "P12" e `P12_ID` | Nome antigo de missão. Confirmar se ainda é chamado. |
| `src/asterion/domain/confins_regent.py:1` | Encontro "P36" (Regente) | Nome antigo de missão. Confirmar se ainda é chamado. |
| `src/asterion/application/knowledge_catalog.py:1642, 1649, 1656` | Textos de Feitos: "Concluiu S36", "P36 em Nv.60" | Feitos que não podem mais ser conquistados. |
| `src/asterion/domain/narrative_choices_catalog.json` | 72 nós com `mission_id` P1–S36 | Derivado do contrato (`scripts/build_narrative_choice_catalog.py`). Ainda existe. |
| `src/asterion/domain/chronicle.py:49` | `ENTRY_GATE_QUEST = "P1"` | **Achado relevante, seção 4.1.** |
| `src/asterion/application/legacy.py:269`, `infrastructure/db/models.py:205` | Comentários sobre P36 | Só comentário. |

---

## 4. Achados relevantes

### 4.1 Crônica depende de P1 concluída (risco alto a confirmar)
- `domain/chronicle.py:49`: `ENTRY_GATE_QUEST = "P1"`.
- `application/chronicle.py:283`: `_participates` só aceita personagem com P1 em `completed_quests`.
- Também em `application/chronicle_activities.py:222, 361, 477, 518, 583` e `application/chronicle_encounters.py:634`.
- P1 não existe mais, então ninguém consegue concluí-la de novo. Pelo código lido, personagem novo fica fora da Crônica. Isto é uma inferência da leitura, não foi testado em banco.
- A Crônica também está **pausada** no índice (`SOURCE_AUTHORITY.md`, nota de 2026-11-14, "reprojeto futuro"). Mesmo assim, o código segue registrado em `runtime.py:226–231`.

### 4.2 Contratos: trava de Missão Principal que ainda aparece
- `domain/contracts_config.py:58`: `GATE_QUEST = {"R1": "P1", "R2": "P6", "R3": "P12", "R4": "P18", "R5": "P24", "R6": "P30"}`.
- `application/contracts.py:336`: o snapshot de elegibilidade grava `"gate": cfg.GATE_QUEST[region]` em cada contrato criado. O valor é dado persistido que não tem efeito.
- `application/contracts.py:145–151`: a elegibilidade **já não checa Missão** (comentário de 2026-12-02). Só checa `level_low`.
- `bot/contracts_ui.py:95–96`: quando o Quadro está fechado, a tela diz "Avance na Missão Principal e no nível da região". A causa real agora é só o nível. **Texto de UI enganoso.**

### 4.3 Contratos desligados por padrão
- `src/asterion/config.py:33`: `contracts_enabled: bool = False`.
- `bot/runtime.py:297–305` e `bot/world_ui.py:80`: o Quadro só aparece se a flag estiver ligada.
- Na produção, sem a variável `ASTERION_CONTRACTS_ENABLED`, os Contratos não aparecem. (Não abri `.env`.)

### 4.4 Conflito interno no índice sobre o Documento B
- `SOURCE_AUTHORITY.md:136`: "O Documento B (Contratos Regionais) fica para depois do Beta."
- `SOURCE_AUTHORITY.md:139–145`: "Fechamento de sistema — Contratos Regionais" (v1.0.0, 2026-11-13) fecha as lacunas do Documento B.
- Na leitura desta auditoria, o fechamento de 2026-11-13 é a versão vigente. A linha 136 é anterior e fala do Documento B como pendência. Vale o autor confirmar, porque o código já implementa o fechamento.

---

## 5. Contratos Regionais: comparação com a fonte

Fonte: `docs/specs/ASTERION_CONTRATOS_REGIONAIS_DECISOES_FECHADAS_v1_0_0.md`.

| Item | Fonte | Código | Situação |
|---|---|---|---|
| Tipos ativos | Caça, Coleta, Entrega, Investigação; Escolta desabilitada (§2.1) | `contracts_config.py:29–30`; Escolta fica fora de `ACTIVE_TYPES` (`contracts.py:343`) | Bate |
| 6 por região, 36 no total (§2.2) | 36 fixos | `contracts_catalog.py`: 36 entradas `_d(` | Bate |
| Simultâneos | 3 contratos + renovação 24h (§7 do fechamento, "ausência de teto diário") | `SIMULTANEOUS_CONTRACTS = 3`, `BOARD_REFRESH = 24h` (`contracts_config.py:20–23`) | Bate |
| Alvo de Coleta | 3 unidades (§2.2) | `TARGET_BY_TYPE["COLETA"] = 3` (`contracts_config.py:105`) | Bate |
| Alvo de Caça/Entrega/Investigação | 1 | `TARGET_BY_TYPE` = 1 | Bate |
| Material de recompensa | Primeiro Material Básico regional (§7.1 do fechamento) | `REGION_REWARD_MATERIAL` (`contracts_config.py:108–115`) | Bate |
| Recompensa XP/Coroas/Materiais | ~25% (faixa 20–30%) do ganho de referência (§8 do fechamento) | `REWARD_PROFILES` (`contracts_config.py:63–88`) | **Não conferi os números contra §8 nesta auditoria.** Precisa de conferência com o `systems-designer`. |
| Faixa de nível por região | Nv.1–60 em 6 faixas | `LEVEL_BAND` (`contracts_config.py:50–57`) | Bate com a Baseline (faixas por Região) |
| Gate de Missão Principal | Não aparece no fechamento | `GATE_QUEST` ainda existe e é gravado (`contracts.py:336`) | **Divergência de resto.** Remover ou confirmar com o autor. |
| Abandono | Sem penalidade econômica (`ABANDON_ECONOMIC_PENALTY = 0`) | Igual | Bate |

---

## 6. Testes

- Arquivo existente: `tests/test_contracts.py` (mais um contrato de regressão de Varzeas).
- **Não rodei os testes.** Esta auditoria é somente leitura. O teste de banco precisa de Postgres descartável (`CLAUDE.md`, seção Testes).

---

## 7. Decisões que o autor precisa tomar

1. **Refazer missões:** qual é o formato das novas Missões Principais e Secundárias (número, estrutura, gates)? Sem isso, o item 5 não tem fonte para implementar. Este é o bloqueio principal.
2. **Crônica:** a Crônica deve continuar fechada até o reprojeto, ou ser ligada a outro gate? Hoje depende de P1.
3. **Trava `GATE_QUEST`:** remover o campo do snapshot e das constantes, já que a regra de Missão foi removida?
4. **Texto da UI do Quadro** (`contracts_ui.py:96`): trocar por mensagem de nível?
5. **Flag dos Contratos:** os Contratos devem ser ligados no Beta?

---

## 8. Próximos passos sugeridos (não executados)

- Remover referências órfãs listadas na seção 3.3 (`mission_coop.py`, textos de Feitos, `GATE_QUEST`) em um PR de limpeza.
- Corrigir o texto da UI do Quadro.
- Conferir `REWARD_PROFILES` contra §8 do fechamento de Contratos.
- Verificar a Crônica no banco de testes antes de qualquer mudança.
- Depois da decisão 1, abrir spec das missões novas (com `game-designer` e `narrative-designer`).

---

## 9. Método

- Leitura de `CLAUDE.md`, `docs/PENDENCIAS.md` (item 5) e `SOURCE_AUTHORITY.md` (linhas 1–224, 505–538 e buscas por termos).
- Buscas por `P1`…`S36`, `GATE_QUEST`, `ENTRY_GATE_QUEST`, `mission_coop`, `campaign_*`.
- `git show --stat d421b35` e `git ls-files src`.
- Leitura de `contracts.py`, `contracts_config.py`, `contracts_catalog.py`, `contracts_ui.py`, `chronicle.py` (trechos), `runtime.py` (trechos), `config.py` (linha 33).
- Não foram lidos: `.env`, o banco, os PRs abertos, as Fontes Regionais inteiras.
