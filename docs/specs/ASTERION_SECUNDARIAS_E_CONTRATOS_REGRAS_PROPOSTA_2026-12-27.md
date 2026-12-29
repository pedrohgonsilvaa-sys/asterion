# Missões Secundárias e novos Contratos: regras de funcionamento (proposta)

**Data:** 2026-12-27. **Status:** PROPOSTA, aguarda aprovação do Pedro.
**Base:** `ASTERION_SECUNDARIAS_E_CONTRATOS_BRIEFING_2026-12-27.md` e o código atual.
**Fora deste documento:** textos (documento de textos) e números (documento de números).

Palavras usadas aqui:

- **Secundária:** missão secundária, feita uma única vez.
- **Cena:** tela com 3 escolhas, achada no Desbravar.
- **Achado:** tela do contrato de Busca, sem escolha.
- **Rastro:** chance de a luta do Desbravar trazer a criatura de um contrato ativo.

As antigas S1 a S36 continuam fora do jogo (`SOURCE_AUTHORITY.md`, remoção de 2026-12-02). As novas Secundárias não reativam código, Coop, Legado nem requisito antigo.

## 1. Ordem do Desbravar

Cada Desbravar entrega **um** resultado. A ordem é esta, e o primeiro que acontecer encerra o Desbravar:

| Ordem | O quê | Observação |
|---|---|---|
| 1 | História principal: cena parada, Ansel, cena achada ou covil achado | `StoryService.desbravar`, sem nenhuma mudança |
| 2 | Grupo: líder que leva o Grupo para a luta | Como hoje. Nada abaixo, exceto 7, é sorteado |
| 3 | Cena de Secundária ou de contrato Narrativo já aberta nesta Região | Reabre sem sortear e sem gastar Vigor. Secundária primeiro |
| 4 | Sorteio da cena de Secundária | |
| 5 | Sorteio da cena de contrato Narrativo | |
| 6 | Sorteio do achado de Busca | |
| 7 | Desbravar normal (`road.explore`): Passagem, Braseiro e Masmorra, evento, luta | O Rastro só age aqui, na escolha da criatura |

Regras:

- A história principal é sorteada antes de tudo. Ela fica exatamente tão rápida quanto hoje, inclusive o contador de garantia.
- Os itens 3 a 6 só valem para quem está **sozinho** (sem Grupo, ou depois de `👤 Continuar Sozinho`, ou quando ninguém do Grupo pôde ir).
- Quando um sorteio dá certo, os de baixo não são feitos e os contadores de garantia deles não mudam. Quando falha, o contador daquele sobe 1.
- Achar cena ou achado gasta o mesmo Vigor de um Desbravar e não dá XP, Coroas nem item.
- Os itens 3 a 6 só rodam sem luta, derrota ou resultado pendente (mesma trava de hoje).
- Com o covil já achado (botão fixo), o item 1 não entrega nada, e os itens abaixo valem normalmente.
- Efeito conhecido: nos Desbravares em que sai cena ou achado, não há sorteio de Passagem, Braseiro nem Masmorra. A história principal já funciona assim.
- Chance e garantia dos itens 4, 5 e 6: definidas pelo documento de números.

## 2. Missões Secundárias

### 2.1 Disponibilidade

- 3 por Região, 18 no total. Sem nível mínimo.
- Missões 1 e 2: abertas a quem estiver na Região. Uma não depende da outra.
- Missão 3: abre com o ato daquela Região concluído. "Ato N concluído" significa: ato atual maior que N, ou ato atual igual a N com nó `meet`, `done` ou epílogo aberto. Não exige as missões 1 e 2.
- Missão 3 bloqueada não aparece na lista (nem o nome).

### 2.2 Limite de missões ativas

**1 Secundária ativa por Região** (até 6 no total). Só a da Região onde o jogador está é sorteada. A história principal e os Contratos não entram nesse limite.

### 2.3 Onde aparece

- Botão **`🧭 Pedidos`** na tela do refúgio de cada Região (`render_refuge_local`), inclusive no Ocaso.
- Aparece com a chave ligada e enquanto a Região tiver alguma Secundária disponível, ativa ou para entregar. Com todas concluídas, some.
- A tela lista só as missões visíveis da Região, um botão por missão (emoji próprio e nome), e `Retornar`.
- O toque abre a conversa com o NPC daquela missão. Assim o NPC pode ser qualquer personagem, mesmo sem menu próprio no refúgio.

### 2.4 Fluxo e estados

| Estado | Tela ou botões | Próximo |
|---|---|---|
| sem registro | Conversa: `✅ Aceitar`, `Retornar` | `find:1` |
| `find:1` | Lembrete do objetivo: `❌ Abandonar`, `Retornar` | `screen:1` pelo Desbravar |
| `screen:1` | Cena com 3 escolhas | `answer:1` |
| `answer:1` | Uma resposta: `Continuar` (ou `Continuar`, que abre a luta) | `find:2` se houver segunda cena, senão `report` |
| `find:2`, `screen:2`, `answer:2` | Igual à cena 1 | `report` |
| `report` | Conversa de entrega: `✅ Entregar` | `done` |
| `done` | Não aparece em `Pedidos`; fica no Diário | fim |

- A ordem das 3 escolhas é embaralhada, sempre igual para o mesmo personagem na mesma cena.
- Escolha não muda XP, Coroas nem inimigo. É gravada uma vez.
- Toda missão tem pelo menos uma escolha que leva a luta. O jogador pode escolher outra e terminar sem lutar.
- O `Continuar` final da cena volta à ⛰️ Aventura. A segunda cena só pode sair em outro Desbravar.
- **Entrega:** no refúgio da Região, por `Pedidos`, na tela do NPC da missão. Paga 25% de XP(n) e 0,5 × C(n), sobe o nível se for o caso, sem item, sem material e sem pontos de Flagelo. Valor de `n`: definido pelo documento de números.

## 3. Casos de borda

| Caso | Secundária | Contrato novo |
|---|---|---|
| Abandono | Permitido até antes da entrega. Guarda cena, escolhas e contador; o estado vira "abandonada" e libera a vaga. Aceitar de novo retoma do mesmo ponto, sem refazer escolha | Como hoje: vira `ABANDONADO`, não paga e não volta no mesmo dia. Não conta no limite, então dá para aceitar outro |
| 06h | Nunca expira | Contrato disponível, aceito ou em andamento expira (inclusive cena aberta). `CONCLUIDO` sem resgate continua resgatável |
| Luta começada antes das 06h | Não se aplica | A vitória conta (regra atual, pela hora de início da ação) |
| Clique repetido ou tela antiga | Versão diferente: nada muda, aviso "Esta tela está desatualizada" | Igual |
| Dois cliques ao mesmo tempo | Trava da linha do personagem mais a versão: só o primeiro vale. A chave única `side:<id>` em `reward_events` impede pagar duas vezes | Igual, com a chave `contract:<id>` atual |
| Derrota na luta da cena | Fica em `answer`. Valem as penalidades normais. O próximo Desbravar na Região reabre a resposta, e `Continuar` abre outra luta | Igual, sem progresso |
| Fuga | Igual à derrota, sem penalidade de morte (regra atual de fuga) | Igual |
| Abandono ou expiração durante a luta | A luta segue normal e não avança nada | Igual |
| Sai da Região | Progresso guardado; nada é sorteado fora. Botão antigo da cena responde "Este pedido continua em <Região>" | Igual |
| Personagem excluído ou reiniciado | Apagar o registro junto, como os demais dados | Sem mudança |

## 4. Quadro de Contratos

### 4.1 Composição das 6 ofertas

| Vaga | Tipo | Quantos no catálogo por Região | Depende do nível |
|---|---|---|---|
| 1 e 2 | Caça (atual) | atuais | Sim |
| 3 | Caça mista | 2 (nomeada e qualquer criatura) | Só a nomeada |
| 4 | Busca | 2 | Não |
| 5 | Caça de Elite | 1 | Sim |
| 6 | Narrativo curto | 1 | Não no achado; a luta é opcional |

O sorteio continua um por dia, por personagem e Região, com a mesma semente.

### 4.2 Nunca oferecer contrato impossível

Um contrato de criatura só entra no quadro se cada criatura exigida estiver em `eligible_creature_weights(local, nível)` de **pelo menos um Local que o Desbravar do refúgio usa** (`HUB_DESBRAVAR_DELEGATES`). Criatura só de Masmorra ou covil nunca entra.

- Caça mista nomeada: as **duas** espécies precisam passar.
- Caça mista de quaisquer criaturas, Busca e Narrativo: sempre possíveis.
- Caça de Elite: a Elite precisa passar. Senão, a vaga vira mais uma Caça.
- Mista nomeada indisponível: entra a de quaisquer criaturas.
- Se faltar Caça (nível baixo, poucas criaturas), completar com os contratos restantes de Caça mista ou Busca, sem repetir. Se ainda faltar, o quadro mostra menos de 6.
- A escolha usa o nível da hora do sorteio. Subir de nível não refaz o quadro do dia.

## 5. Progresso por tipo

Regras comuns: contrato aceito, da Região onde a ação aconteceu, antes da expiração. Só vitória **Solo** do Desbravar (regra atual, **continua**). Grupo, PvPvE, Masmorra, covil de ato, Flagelo, Ruptura e Arena não contam. Limite de 3 aceites por dia, somando todos os tipos. Uma mesma vitória conta em todos os contratos ativos que ela atende. As lutas de cena (principal, Secundária e Narrativo) contam.

| Tipo | O que conta | Conclui quando |
|---|---|---|
| Caça | Criatura pedida derrotada (como hoje) | `progresso = alvo` |
| Mista nomeada | Cada uma das 2 espécies, com cota própria por espécie. Excedente de uma não vale para a outra | As duas cotas cheias |
| Mista qualquer | Qualquer criatura derrotada no Desbravar da Região | `progresso = alvo` |
| Busca | 1 por achado (item 6 da ordem) | `progresso = alvo` |
| Elite | Só a espécie Elite pedida | `progresso = alvo` |
| Narrativo | Escolha sem luta: conclui na resposta. Escolha com luta: conclui na vitória | 1 cena resolvida |

Conclusão continua separada do pagamento: `✅ Concluir` em Meus Contratos. Concluir qualquer tipo conta para o Flagelo como o contrato atual.

### 5.1 Rastro

- Caça e Mista nomeada: entram na lista do Rastro. Na nomeada, só as espécies que ainda faltam.
- Mista qualquer, Busca e Narrativo: sem Rastro.
- Elite: entra na lista, com porcentagem própria (documento de números).
- **Elite nunca é trazida pelo Rastro numa luta de cena** (principal, Secundária ou Narrativo), para não deixar a história mais difícil.
- Criatura repetida em dois contratos aparece uma vez só na lista.
- Primeiro se decide a Elite, com a porcentagem dela. Se não sair, vale o Rastro atual (50%) entre as demais.

### 5.2 Busca e Narrativo na tela

- Busca: a tela do achado mostra o texto e a linha `📜 1/N` (ou `📜 Contrato Concluído`), com `Continuar` de volta à Aventura.
- Narrativo: mesma tela de cena das Secundárias, 3 escolhas, uma resposta por escolha. A escolha é gravada uma vez e não muda recompensa.

## 6. Diário

**Secundárias** (substitui o texto vazio atual de `render_diary_side`):

- Uma página por Região que tenha alguma Secundária aceita, abandonada ou concluída. Abre na Região atual, se houver.
- Cada missão: emoji e nome, situação (`Em andamento`, `Entregar`, `Abandonada`, `Concluída`) e uma linha de objetivo. Concluída mostra só o resumo.
- Se as 3 não couberem na legenda (limite de 1024 caracteres do Telegram), dividir a Região em duas páginas.
- Missões nunca vistas não aparecem.

**Contratos:** continua um por página.

| Tipo | Linha de progresso |
|---|---|
| Caça e Elite | `🎯 Criatura · x/N` |
| Mista nomeada | Uma linha por espécie |
| Mista qualquer | `🎯 Criaturas da Região · x/N` |
| Busca | `🎯 Achados · x/N` |
| Narrativo | `🎯 Cena · 0/1` |

A frase do pedido (`mission_text`) precisa de uma versão por tipo. O Quadro e Meus Contratos usam o mesmo formato.

## 7. Implementação

### 7.1 Secundárias

- Reaproveitar: formato de telas e o script `scripts/build_story_catalog.py` (gerar um catálogo próprio), `Option`, o embaralhamento, o desenho de tela de `story_ui`, o padrão trava mais versão e o pagamento único por `RewardEvent`.
- **Não** reaproveitar `story_progress` nem `StoryState` (são de uma linha por personagem, presa a ato).
- **Migration necessária** (mudança na estrutura do banco): tabela `side_mission_progress` com `character_id` e `mission_id` (chave), `node`, `choices` (JSONB), `misses`, `abandoned`, `state_version`, `updated_at`; exclusão junto com o personagem; índice que permita achar a ativa por Região.
- Luta: generalizar o `story_screen` de `explore_in` para uma "luta de cena" que diga de quem é (principal, Secundária ou Narrativo). Como hoje na história: sem descoberta, sem Passagem, sem PvPvE, sem evento de Crônica; a vitória avança na mesma transação.
- Callbacks com prefixo próprio (`side:`), com no máximo 64 bytes e a versão da tela.

### 7.2 Contratos

- `contract_instances` serve sem migration: `contract_type` aceita `CACA_MISTA`, `BUSCA`, `ELITE`, `NARRATIVO`; ids com até 32 caracteres; `progress` e `target` como hoje.
- Cotas por espécie, contador de garantia, nó e escolha do Narrativo vão no JSON `eligibility_snapshot` (reatribuir o dicionário inteiro para o banco gravar).
- No aceite, gravar também XP e Coroas mostrados, para que mudança de tabela não altere contrato já aceito.
- Ajustar o que hoje presume uma única criatura: `ContractDefinition`, `_active` (filtra só `CACA`), `tracked_creatures`, `record_hunt_victory`, `_reward`, `reachable_definitions`, `contracts_ui` e o Diário.
- Meus Contratos: paginar. Contratos concluídos e não resgatados de dias anteriores se acumulam e podem passar do limite de 9 botões.

### 7.3 Contratos ativos na publicação

Não mexer. Os contratos atuais mantêm id, progresso e recompensa. O quadro já sorteado no dia continua; a nova composição começa no próximo 06h (ou na primeira visita a uma Região ainda sem quadro no dia).

## 8. Chaves de ligar e desligar

Ambas nascem desligadas, no mesmo padrão de `ASTERION_STORY_ENABLED`, e precisam entrar em `.env.example` e na configuração do servidor.

| Variável | Desligada |
|---|---|
| `ASTERION_SIDE_MISSIONS_ENABLED` | Sem botão `Pedidos`, sem sorteio, Diário com o texto vazio atual, cliques antigos sem efeito. O progresso fica guardado |
| `ASTERION_CONTRACT_TYPES_ENABLED` | Quadro novo só com Caça (até 6, como hoje). Tipos novos ainda não aceitos ficam escondidos; aceitos não progridem e expiram às 06h; concluídos podem ser resgatados |

`ASTERION_CONTRACTS_ENABLED` continua mandando em todos os Contratos. Secundárias não dependem da chave da história, mas a missão 3 depende do ato concluído.

## Critérios de aceite

Secundárias:

1. Com a história principal em `find`, a cena principal sai nas mesmas rolagens de antes, com ou sem Secundária e contratos ativos, e o contador de garantia é o mesmo.
2. Com cena principal e Secundária que sairiam no mesmo Desbravar, sai a principal e o contador da Secundária não muda.
3. Um Desbravar nunca entrega duas coisas entre cena, achado e luta, e gasta Vigor uma vez.
4. Líder que leva o Grupo não recebe cena nem achado.
5. A segunda Secundária da mesma Região não pode ser aceita; a de outra Região pode.
6. A missão 3 não aparece antes do ato concluído e aparece depois, sem exigir as missões 1 e 2.
7. `Pedidos` existe nas 6 Regiões, inclusive no Ocaso, e some com as 3 concluídas.
8. Abandonar e aceitar de novo retoma o mesmo nó, com a escolha anterior mantida.
9. Entregar paga 25% de XP(n) e 0,5 × C(n) uma única vez, mesmo com dois cliques simultâneos. Sem item e sem material.
10. Derrota e fuga mantêm a cena pendente; a vitória avança uma vez.
11. Fora da Região nada é sorteado e botão antigo não muda estado.
12. A virada das 06h não altera Secundária.

Contratos:

13. Para todo nível de 1 a 60 e toda Região, cada oferta de criatura é alcançável pelos Locais do refúgio (teste varrendo o catálogo).
14. Nunca há mais de 6 ofertas nem oferta repetida; sem Elite alcançável, a vaga vira Caça.
15. O quarto aceite do dia é recusado, em qualquer mistura de tipos.
16. Vitória em Grupo e PvPvE não dão progresso; vitória Solo em luta de cena dá.
17. Na Mista nomeada, excedente de uma espécie não preenche a outra.
18. Uma vitória conta ao mesmo tempo na Caça e na Mista que pedem a criatura.
19. O Rastro nunca traz Elite numa luta de cena.
20. Achado de Busca só sai com Busca ativa na Região atual, e conta 1.
21. Narrativo conclui na resposta sem luta, ou só na vitória quando há luta.
22. Contrato aceito antes das 06h expira depois; concluído continua resgatável.
23. Contrato aceito antes da publicação paga o mesmo valor mostrado no aceite.
24. Meus Contratos com 10 ou mais itens abre sem erro.

Chaves:

25. Com cada chave desligada, o comportamento é o da tabela da seção 8; religar recupera o progresso guardado.

## Lacunas para o autor

### Números (definidos pelo documento de números)

1. `n` de XP(n) e C(n) para cada uma das 3 Secundárias de cada Região.
2. Cena de Secundária: chance por Desbravar e Desbravar de garantia (a história usa 25% e o 8º; não copiar sem aprovar).
3. Cena de Narrativo: chance e garantia.
4. Achado de Busca: chance, garantia e quantos achados cada Busca pede.
5. Mista nomeada: cota de cada espécie, por categoria. Mista qualquer: alvo total.
6. Elite: quantas derrotas pede e a porcentagem de Rastro dela. Atenção ao balanceamento: aceitar e não concluir mantém lutas de Elite aparecendo até as 06h.
7. XP, Coroas e piso de XP de cada tipo, e se a Caça atual muda.

### Decisões do Pedro

Cada uma já tem a recomendação aplicada no texto.

1. **Secundárias ativas:** 1 por Região (recomendado), 1 no jogo todo, ou sem limite.
2. **Onde pegar:** botão único `🧭 Pedidos` no refúgio (recomendado) ou dentro do menu de cada NPC (limita os NPCs aos que têm menu).
3. **Quadro:** 2 Caça, 1 Mista, 1 Busca, 1 Elite e 1 Narrativo (recomendado), ou sorteio livre entre todos os tipos (há dias sem novidade).

> Decisão do autor (2026-12-28): não há limite de Secundárias aceitas ao mesmo tempo, nem por Região. Substitui o limite de uma por Região.
