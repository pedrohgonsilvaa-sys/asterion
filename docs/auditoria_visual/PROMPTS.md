# Prompts da Auditoria Visual: uma conversa por fase

## Como usar (leia uma vez)

1. Abra uma **conversa nova** no Claude Code, no modelo **Sonnet**, na pasta `C:\dev\asterion`.
2. Copie o bloco da fase da vez (tudo entre as linhas ``` ) e cole como primeira mensagem.
3. O Claude trabalha, mostra os moldes ou textos e espera a sua aprovação. Ele corrige até você
   aprovar.
4. No fim, ele abre um **PR** (pedido para juntar o trabalho ao jogo) e escreve uma mensagem
   começando com **"✅ Fase X concluída"**. Essa mensagem diz exatamente o que fazer em seguida.
5. Só comece a fase seguinte depois de ver essa mensagem **e** de o PR estar com merge feito
   (merge = juntar o trabalho ao `main`, a versão oficial do código). Para isso, clique em
   **Merge** no GitHub ou responda "faça o merge" na própria conversa.

Ordem: B → C1 → C2 → C3 → D → E1 → E2 → E3 → E4.

---

## Fase B: guia de estilo

```
Fase B da auditoria visual do Asterion.

Leia antes: a memória `project-auditoria-visual-decisoes`, o arquivo
`C:\dev\asterion\docs\auditoria_visual\PEDIDO_POR_FASE.md` (regras gerais e seção da Fase B) e
este arquivo `C:\dev\asterion\docs\auditoria_visual\PROMPTS.md` (seção "Regras para o Claude").

Tarefa: escrever o guia de estilo `docs/auditoria_visual/GUIA_DE_ESTILO.md` (regras de botões,
linhas de informação, avisos, pedido de digitação, barra de XP, tom das narrações) com exemplos
reais tirados do código. Proponha 1 narração de exemplo para eu aprovar o tom. Escolha um emoji
novo para Poção de Cura ou para Consumíveis. Liste as ocorrências de "Digite/Envie/Informe" no
código para padronizar depois. Não mude código de jogo nesta fase.

Depois que eu aprovar: coloque no PR o guia, o PEDIDO_POR_FASE.md e o PROMPTS.md (os três
dentro de docs/auditoria_visual/).
```

## Fase C1: moldes do Personagem

```
Fase C1 da auditoria visual do Asterion.

Leia antes: a memória `project-auditoria-visual-decisoes`, `docs/auditoria_visual/GUIA_DE_ESTILO.md`,
a seção "Fase C1" de `docs/auditoria_visual/PEDIDO_POR_FASE.md` e a seção "Regras para o Claude"
de `docs/auditoria_visual/PROMPTS.md`.

Tarefa: montar os moldes (texto exato da tela + botões) de cada item da Fase C1 e me mostrar
todos juntos num arquivo para eu analisar, editar e aprovar. Escreva 1 versão base de cada
narração (as 3 variantes ficam para a Fase D). Depois da aprovação, implemente as telas, rode os
testes afetados e abra o PR.
```

## Fase C2: moldes do Refúgio, NPCs e Aventura

```
Fase C2 da auditoria visual do Asterion.

Leia antes: a memória `project-auditoria-visual-decisoes`, `docs/auditoria_visual/GUIA_DE_ESTILO.md`,
a seção "Fase C2" de `docs/auditoria_visual/PEDIDO_POR_FASE.md` e a seção "Regras para o Claude"
de `docs/auditoria_visual/PROMPTS.md`.

Tarefa: montar os moldes de cada item da Fase C2 e me mostrar todos juntos num arquivo para eu
aprovar. Escreva 1 versão base de cada narração. As telas dos Ofícios como Forja ficam só como
molde (a regra entra na Fase E2). Depois da aprovação, implemente as telas, rode os testes
afetados e abra o PR.
```

## Fase C3: moldes do Mercado, Arena, Guilda, Eventos e menus

```
Fase C3 da auditoria visual do Asterion.

Leia antes: a memória `project-auditoria-visual-decisoes`, `docs/auditoria_visual/GUIA_DE_ESTILO.md`,
a seção "Fase C3" de `docs/auditoria_visual/PEDIDO_POR_FASE.md` e a seção "Regras para o Claude"
de `docs/auditoria_visual/PROMPTS.md`.

Tarefa: montar os moldes de cada item da Fase C3 e me mostrar todos juntos num arquivo para eu
aprovar. É uma fase grande: divida em 2 ou 3 PRs (por exemplo Mercado; Arena/Guilda/Eventos;
menus). Os moldes do combate do Flagelo, da Classificação e do Calendário ficam só como molde
(a regra entra nas Fases E3 e E4). Inclua as correções que sobraram da Fase A (compra com mais
de 1 unidade e editar preço/nome da Loja ainda abrem mensagem nova). Depois da aprovação,
implemente, rode os testes afetados e abra os PRs.
```

## Fase D: narrações em 3 variantes

```
Fase D da auditoria visual do Asterion.

Leia antes: a memória `feedback-narracoes-3-variantes`, `docs/auditoria_visual/GUIA_DE_ESTILO.md`
e a seção "Regras para o Claude" de `docs/auditoria_visual/PROMPTS.md`.

Tarefa: para cada narração aprovada nas Fases C1, C2 e C3 (está no código, nos PRs dessas
fases), escreva exatamente 3 variantes, mantendo o tom aprovado e sem erros de ortografia.
Mostre em arquivo, por tela, para eu aprovar. Depois implemente o sorteio entre as 3 variantes,
rode os testes afetados e abra o PR.
```

## Fase E1: regras pequenas

```
Fase E1 da auditoria visual do Asterion.

Leia antes: a memória `project-auditoria-visual-decisoes`, `SOURCE_AUTHORITY.md`, a seção
"Fase E" de `docs/auditoria_visual/PEDIDO_POR_FASE.md` e a seção "Regras para o Claude" de
`docs/auditoria_visual/PROMPTS.md`.

Tarefa (E1): tirar a validade dos anúncios do Mercado (pergunte se vale também para Serviços);
História sem mínimo de 600 caracteres (só máximo de 1.200); Dádiva sem acumular dias perdidos;
renomear o Fragmento de Aprimoramento para Pó de Têmpera (I a VI), em telas, catálogos e textos.
Se precisar de migration, teste com alembic upgrade head e alembic check num banco descartável.
Rode os testes afetados e abra o PR.
```

## Fase E2: Ofícios como Forja

```
Fase E2 da auditoria visual do Asterion.

Leia antes: a memória `project-auditoria-visual-decisoes`, `SOURCE_AUTHORITY.md`, o molde dos
Ofícios aprovado na Fase C2 e a seção "Regras para o Claude" de `docs/auditoria_visual/PROMPTS.md`.

Tarefa (E2): Ferreiro e Curteiro passam a ter as ações da Forja (Criar, Aprimorar, Rerrolar e
as demais que a Forja tem hoje). Antes de codar, me mostre como vai funcionar e quais números
vêm da fonte; não invente números. Depois da aprovação, implemente, rode os testes afetados e
abra o PR.
```

## Fase E3: novo combate do Flagelo

```
Fase E3 da auditoria visual do Asterion.

Leia antes: a memória `project-auditoria-visual-decisoes`, `SOURCE_AUTHORITY.md`, o molde do
combate do Flagelo aprovado na Fase C3 e a seção "Regras para o Claude" de
`docs/auditoria_visual/PROMPTS.md`.

Tarefa (E3): o botão Desafiar coloca o jogador direto na luta; vários jogadores ao mesmo tempo,
cada um com uma ação por turno, todos contra o Flagelo (como um 1x1, mas em grupo); turno de 30 s;
quem não age pula o turno; histórico do último turno com todas as ações; botão Próximo quando
houver muitos jogadores. Antes de codar, escreva uma spec curta em docs/specs e me mostre. É uma
mudança grande: use o subagent programmer para implementar e o qa para validar. Rode os testes
afetados e abra o PR.
```

## Fase E4: Classificação e Calendário

```
Fase E4 da auditoria visual do Asterion.

Leia antes: a memória `project-auditoria-visual-decisoes`, os moldes da Classificação e do
Calendário aprovados na Fase C3 e a seção "Regras para o Claude" de
`docs/auditoria_visual/PROMPTS.md`.

Tarefa (E4): implementar os rankings (Nível geral, por Classe, por Raça, Guilda, Elo, Abates em
Caçadas, Flagelos derrotados, Masmorras completadas) e a tela Calendário dentro de Eventos.
Se algum dado não é registrado hoje, me avise antes de criar. Rode os testes afetados e abra o PR.
```

---

## Regras para o Claude (valem em toda fase)

- Fale em português, com passos curtos, explicando termos técnicos (o autor é iniciante).
- **Início:** confira se o PR da fase anterior teve merge (`gh pr list --state merged --limit 5`).
  Se não teve, pare e explique ao autor como fazer o merge antes de continuar.
- Trabalhe numa worktree nova a partir de `origin/main` (`git fetch` antes). Nunca use `git add .`.
- Moldes e textos: mostre num arquivo em `docs/auditoria_visual/` e espere a aprovação antes de
  mudar o código.
- Testes: Postgres descartável numa porta livre (no Windows, as portas 55358 a 55457 são
  reservadas; 56433 funcionou). Rode só os arquivos afetados, em segundo plano. Pare o container
  no fim.
- Depois de aprovado e testado: commit, push e PR, sem perguntar (regra do autor). Merge só se o
  autor pedir ou se a ferramenta permitir.
- **Mensagem final obrigatória**, exatamente neste formato:

  > ✅ **Fase X concluída.** PR: <link>.
  >
  > **Próximos passos:**
  > 1. Quando os testes do GitHub ficarem verdes, clique em **Merge** no PR (ou me responda "faça o merge").
  > 2. Abra uma **conversa nova** no **Sonnet**.
  > 3. Abra `docs/auditoria_visual/PROMPTS.md`, copie o bloco da **Fase Y** e cole na conversa nova.

  Na Fase E4, a mensagem final diz que a auditoria terminou.
- Se a conversa ficar longa antes do fim da fase, avise e entregue um prompt de continuação.
