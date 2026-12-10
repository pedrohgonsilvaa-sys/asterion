# Auditoria dos Contratos Regionais — 2026-12-09

Somente leitura. Nenhum código foi alterado.

## Fonte vigente

- `SOURCE_AUTHORITY.md`, seção "Fechamento de sistema — Contratos Regionais".
- Arquivo: `docs/specs/ASTERION_CONTRATOS_REGIONAIS_DECISOES_FECHADAS_v1_0_0.md`.

## Resultado

| Regra da fonte | Código | Situação |
|---|---|---|
| Alvo individual por contrato (Caça e Coleta) | não verificado | a confirmar |
| Caça conta só vitória Manual Solo da região | `domain/contracts.py:3` e `:212` ("só Solo", "Caçada Manual Solo") | **confere** |
| Coleta conta só ganho pós-ativação | não localizado | a confirmar |
| Material de Caça/Coleta: Ferro da Estrada → Ferro de Fuligem; Coleta das Planícies → Bronze de Marco | IDs `CON_TDO_02` e `CON_PDN_02` não encontrados no domínio | a confirmar |
| XP e Coroas em ~25% do ganho de referência (faixa 20–30%) | `domain/contracts_config.py:61` (`REWARD_PROFILES`) | a confirmar contra a tabela da fonte |
| Até 3 contratos simultâneos | não verificado | a confirmar |
| Renovação a cada 24h | `domain/contracts.py:5` (corte às 06h, fuso de São Paulo) | parece conferir, a confirmar |
| Teto de 3 aceites por dia, somando regiões | `domain/contracts_config.py:24` `DAILY_ACCEPT_LIMIT = 3`, aplicado em `application/contracts.py:433` | **Aprovado pelo autor em 2026-12-09**, na proposta `docs/specs/ASTERION_CONTRATOS_CACA_DIARIA_PROPOSTA_2026-12-09.md` (seção 2.1: "3 contratos por dia no total, independente de região"). Não é divergência. |

## Divergência corrigida: o teto diário é decisão aprovada

A primeira versão desta auditoria dizia que o teto contrariava a fonte. Estava errada. Eu comparei com o fechamento v1.0.0 (`ASTERION_CONTRATOS_REGIONAIS_DECISOES_FECHADAS_v1_0_0.md`, que diz "não adicionar limite diário extra"). Mas a proposta de **caça diária de 2026-12-09** substitui a v1.0.0 nesses pontos, e ela aprova o teto de 3 por dia.

**Conflito que sobra:** o índice `SOURCE_AUTHORITY.md` (seção "Contratos Regionais") ainda aponta para a v1.0.0 e não menciona a proposta nova. Precisa de uma sincronização registrando a caça diária e o teto de 3 por dia, para o índice não contradizer o código.

Não remover o teto. Ele é regra de jogo aprovada.

## Pendências desta auditoria

Atualizado em 2026-12-10, com base em `SOURCE_AUTHORITY.md` (sincronizações de 2026-12-09) e em `docs/specs/ASTERION_CONTRATOS_CACA_DIARIA_PROPOSTA_2026-12-09.md`. A direção vigente é caça diária; vários itens da v1.0.0 deixaram de valer.

1. Alvos individuais e regra de Coleta: **fechada.** A Caça confere com a proposta (3 criaturas por contrato, qualquer tipo, só Caçada Manual Solo). A Coleta saiu do fluxo diário, então não há regra a confirmar.
2. `CON_TDO_02` e `CON_PDN_02` (Material de recompensa): **fechada como obsoleta.** A direção vigente paga só XP e Coroas, sem Material, e esses IDs não existem em `src/`. Se Material voltar em contratos temáticos futuros, será decisão nova, em spec própria.
3. `REWARD_PROFILES` (`domain/contracts_config.py:61`): **aberta.** A faixa de 20–30% pertence à v1.0.0, que foi substituída. A regra vigente é "XP e Coroas por região iguais aos da Caça da v1.0.0". Falta a base de referência por região (pergunta ao autor) e a revisão econômica pelo `systems-designer`.
4. "3 contratos simultâneos": **fechada e substituída.** A regra vigente é 3 aceites por dia no total (`DAILY_ACCEPT_LIMIT = 3`), não 3 simultâneos. Decisão do autor (2026-12-10): sem limite extra de contratos ativos.
