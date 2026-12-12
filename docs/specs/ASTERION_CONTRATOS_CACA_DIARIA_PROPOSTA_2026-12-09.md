# ASTERION — Contratos Regionais: Caça Diária

**Status:** DIREÇÃO APROVADA E IMPLEMENTADA (2026-12-09). Números fechados pelo autor nesta data (seção 2.4). Pendências: revisão econômica pelo systems-designer e textos pelo roteirista (seção 3).
**Data:** 2026-12-09
**Escopo:** redesenho dos Contratos Regionais como contratos de caça diários, por região, estilo "contrato de The Witcher".
**Substitui:** o fechamento `docs/specs/ASTERION_CONTRATOS_REGIONAIS_DECISOES_FECHADAS_v1_0_0.md` (registrado em `SOURCE_AUTHORITY.md`, sincronização 2026-12-09).

---

## 1. Direção do autor

> "Contrato é pra ser contrato de matar alguma quantidade de criaturas em determinada região, como se fosse os contratos de The Witcher. Vai ser uma missão fácil de matar e pegar recompensa. Elas vão ser diárias."

Respostas do autor (2026-12-09):

| # | Tema | Decisão |
|---|---|---|
| 1 | Alvo | O contrato é da região: pegar um contrato de Terras do Ocaso (TDO) obriga a matar criaturas **dessa região**. Vale para cada região. |
| 2 | O que conta | **Cada criatura derrotada** conta. Se o jogador enfrenta 2 criaturas numa mesma batalha e vence, conta 2. |
| 3 | Quantidade por dia | **3 contratos por dia no total, independente de região.** |
| 4 | Expiração | Expira **junto com o dia do jogo**, com corte às **06h** no fuso **America/Sao_Paulo** (já é a regra do dia de consumíveis em `application/consumables.py`). |
| 5 | Outros tipos | Podem entrar **alguns contratos nessa temática**, mas Investigação e os demais precisam ser pensados para o formato do Telegram. **Fora do primeiro escopo**; o game-designer propõe depois. |
| 6 | Quadro | **Por região.** O quadro mostra só os contratos daquela região. |
| 7 | Recompensa | Paga **na conclusão**. |
| 8 | Caçada que cruza o corte | **Aceita:** a Caçada conta para o dia em que começou. Se começou antes das 06h, conta mesmo que termine depois. Mesma regra já usada para "ação iniciada antes da expiração" (ver 3.3). |
| 9 | Recompensa | **Aceita:** diário paga **só XP e Coroas**, sem Material. Valores na seção 2.4. |
| 10 | Migração | Contratos aceitos no formato antigo são **cancelados sem penalidade**. |
| 11 | Formalização | **Sim:** esta direção substitui o fechamento v1.0.0 e é registrada em `SOURCE_AUTHORITY.md`. |

---

## 2. Regras

### 2.1 Alvo e progresso
- Cada contrato pede **3 criaturas** da região do contrato. (Valor definido em 2026-12-09 a pedido do autor; contrato fácil.)
- Cada criatura derrotada em combate conta **1**, inclusive várias numa mesma batalha.
- Conta só **vitória em Caçada Manual Solo** na região do contrato. Não contam Ronda de Caça nem Caça em Grupo.
- Abates feitos **antes do aceite** não contam.

### 2.2 Quadro e aceite
- O quadro é **por região** e mostra só os contratos daquela região.
- Quantidade: **3 contratos por dia no total**, independente de região (ver 1, item 3).
- Quem está **abaixo do nível mínimo** da região vê o quadro **bloqueado** com a mensagem de nível mínimo. Não há mais menção a Missão Principal.

### 2.3 Dia e expiração
- O dia de jogo vira às **06h**, no fuso **America/Sao_Paulo** (mesma regra de `application/consumables.py::daily_consumable_cycle`).
- Contrato não concluído **expira no corte** e o progresso zera. Quadro novo no dia seguinte.
- Caçada iniciada antes do corte conta para o dia em que começou (ver 1, item 8).

### 2.4 Recompensa
- Paga **na conclusão**, uma única vez, mesmo com cliques repetidos ou concorrência.
- Só **XP e Coroas**, sem Material (ver 1, item 9).
- Valores por contrato (3 criaturas), por região. Reaproveitam os valores de XP e Coroas que a v1.0.0 já fixou para o contrato de Caça de cada região (`domain/contracts_config.py`, `REWARD_PROFILES["REWARD_Rn_CACA"]`), com o ajuste de XP de R1 a R3 decidido na Q8 (2026-12-10):

| Região | XP | Coroas |
|---|---|---|
| R1 Terras do Ocaso | 19 | 3 |
| R2 Vales dos Enforcados | 49 | 7 |
| R3 Planícies de Nareth | 82 | 11 |
| R4 Várzeas Carmesins | 117 | 14 |
| R5 Altos Cinéreos | 153 | 18 |
| R6 Confins do Véu | 193 | 22 |

- Material: **0** (ver 1, item 9).

### 2.5 Tipos
- Escolta continua desabilitada.
- Coleta, Entrega e Investigação **não entram no primeiro escopo** do diário. Podem vir depois como contratos temáticos, desenhados para o Telegram (ver 1, item 5).

### 2.6 Migração
- Contratos aceitos no formato antigo são cancelados sem penalidade no momento da troca.
- O sistema segue **desligado por padrão** (`ASTERION_CONTRACTS_ENABLED=False`) até aprovação de implementação.

---

## 3. Pendências (a definir)

1. **Compatibilidade econômica:** os valores da seção 2.4 são os de Caça da v1.0.0, que pagavam por uma criatura. Agora são 3 criaturas por contrato, então pode ser preciso ajustar. Revisar com o systems-designer antes de implementar.
2. **Textos e temáticos:** textos provisórios ("Caça encomendada I–VI"); contratos temáticos (Investigação adaptada ao Telegram) em spec própria.
5. **Textos:** modelos por região (ex.: "Caça em Terras do Ocaso"). Roteirista escreve.
6. **Contratos temáticos futuros** (Investigação e similares, pensados para o Telegram): game-designer propõe em spec própria.

---

## 4. Impacto no código (nada foi editado)

- `src/asterion/domain/contracts_config.py`: tipos ativos, alvo, quadro diário, corte, recompensas. Passa a ser por região.
- `src/asterion/domain/contracts_catalog.py`: as 36 definições individuais viram modelos de caça por região.
- `src/asterion/application/contracts.py`: geração do quadro diário, expiração no corte, `record_hunt_victory` (passa a contar cada criatura derrotada, não cada vitória), remoção de `record_material_gain` se Material sair, elegibilidade por nível.
- `src/asterion/bot/contracts_ui.py` e `contracts_handlers.py`: quadro por região, progresso "x/N", mensagem de nível, aviso de renovação às 06h.
- `src/asterion/infrastructure/db/models.py` (`ContractInstance`): data do dia do quadro; migração Alembic.
- Testes de contratos em `tests/` (QA atualiza pelos critérios abaixo).

---

## 5. Critérios de aceite

Valem depois que os números (seção 3, item 1) forem fechados e aprovados.

1. O quadro mostra só contratos da região em que o personagem está, em 3 por dia.
2. Cada criatura derrotada numa Caçada Manual Solo da região avança o progresso; Ronda de Caça e Caça em Grupo não avançam.
3. Abates anteriores ao aceite não contam.
4. Personagem abaixo do nível mínimo vê o quadro bloqueado com a mensagem de nível mínimo, sem menção a Missão Principal.
5. No corte das 06h (fuso a confirmar), contrato não concluído expira, progresso zera e o quadro novo aparece.
6. Contrato concluído paga a recompensa exatamente uma vez.
7. Caçada iniciada antes do corte conta para o dia de início (se a sugestão for confirmada); iniciada depois não conta.
8. Com `ASTERION_CONTRACTS_ENABLED=False`, nada muda para o jogador.
9. Nenhum valor numérico aparece no código sem origem em decisão registrada em spec.
10. `SOURCE_AUTHORITY.md` registra esta versão antes da implementação ser considerada canônica.

---

## Decisões do autor (2026-12-10)

| # | Tema | Decisão |
|---|---|---|
| Q1 | XP e Coroas | Valores da Caça da v1.0.0 por região como base, ajustados pela Q8 (XP de R1 a R3). Coroas inalteradas. Fonte: `src/asterion/domain/contracts_config.py`, `REWARD_PROFILES`. |
| Q2 | Contratos ativos | Sem limite extra de contratos ativos além dos 3 aceites por dia. |
| Q3 | Material | Não entra no diário. Pode voltar só em contratos temáticos futuros, decidido caso a caso. |
| Q4 | Contrato não concluído | Contrato aceito e não concluído ocupa uma vaga do dia até o corte das 06h (como o código já faz). |
| Q5 | Abandono | Abandonar libera a vaga do dia. Contrato concluído continua contando. Abandono não tem penalidade. |
| Q6 | Vários contratos | Um abate avança todos os contratos aceitos da mesma região (como o código já faz). |
| Q7 | Alvo da Caça | O contrato de Caça aceita qualquer criatura da região no lançamento. Tipo definido pode entrar depois como variante temática. |
| Q8 | Base de referência | **Decidido por delegação do autor aos agentes (2026-12-10).** Base: `level_xp` e `crowns_per_level` no nível mínimo da faixa (`docs/CONTRATOS_REGIONAIS_CONFLITOS.md`). XP da Caça de R1, R2 e R3 sobe de 19, 49 e 82 para **24, 54 e 84** (20% cada). Coroas e R4 a R6 não mudam. Dentro da faixa 20–30%. Revisão do `game-director`: aceita. |

## Lacunas para o autor

Nenhuma aberta nesta proposta. A revisão econômica do `systems-designer` fica registrada como acompanhamento (ver nota de risco: o teto de 3 contratos por dia altera o total diário, não só o percentual por contrato).

## Critérios de aceite (decisões de 2026-12-10)

1. XP e Coroas por região seguem `REWARD_PROFILES`: XP de R1, R2 e R3 em 24, 54 e 84; Coroas e R4 a R6 inalterados (Q1 e Q8).
2. Não existe limite de contratos ativos além de `DAILY_ACCEPT_LIMIT = 3` aceites por dia (Q2).
3. Nenhum contrato do diário paga Material (Q3).
4. Contrato aceito e não concluído continua ocupando a vaga do dia até o corte das 06h (Q4).
5. Abandonar libera a vaga do dia, sem penalidade; contrato concluído continua contando para o limite (Q5).
6. Um abate avança todos os contratos aceitos da mesma região (Q6).
7. Contrato de Caça aceita qualquer criatura da região (Q7).
