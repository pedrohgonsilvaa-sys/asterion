# Asterion — História em 6 atos: plano de ação

**Status:** PROPOSTA para aprovação do Pedro. Não é canônica, não altera regra vigente e não foi publicada.
**Data:** 2026-12-23 (rev. 2: pendências da segunda rodada resolvidas).

---

## 1. Decisões tomadas pelo Pedro

- **6 atos = 6 regiões**, em sequência:

| Ato | Região |
|---|---|
| 1 | Terras do Ocaso |
| 2 | Vales dos Enforcados |
| 3 | Planícies de Nareth |
| 4 | Várzeas Carmesins |
| 5 | Altos Cinéreos |
| 6 | Confins do Véu |

- **Cada ato tem 3 missões principais:** 2 de busca + 1 de luta (chefe).
- **Combate final obrigatório em todo ato.** As buscas podem ser evitadas por escolha do jogador, quando a história permitir.
- **Missões secundárias:** 2 por região. Depois de dar certo, o Pedro vai criando mais, e elas entram no Desbravar para dar conteúdo aos jogadores.
- **Chance de evento no Desbravar:** 10% por exploração.
- **Diário de missões:** fica no NPC **Oren** (ele cuida das missões). O HUD mostra a missão principal atual e também a secundária em andamento.
- **Covil (ponto de interesse):** é um local ligado ao chefe do ato. O jogador entra por ele para limpar a área quando quiser. O nome do botão depende da história, e será definido no roteiro.
- **Condição de limpar o covil:** matar uma quantidade X de inimigos, achar a pista certa (a pista é encontrada no próprio mapa do Desbravar) ou derrotar o chefe.
- **Chefe do covil:** solo ou em grupo de até 4 pessoas. Grupo só vale para chefe, como já é a regra do projeto.
- **Escolhas e ramificações:** as principais têm mais impacto (consequências que aparecem depois). As secundárias também têm escolhas, com impacto menor.
- **Mais história:** mais telas, mais diálogo e mais contexto por ato.
- **Recompensa de item principal:** o jogador escolhe 1 entre até 3 opções. As opções precisam ser usáveis pela classe e pela proficiência do personagem (um tecelão não recebe espada de duas mãos).
- **Item vinculado ao personagem:** não pode ser vendido, trocado nem repetido, para evitar farm e scan. Pedro confirmou.

## 2. Pendências já decididas, mas a detalhar no roteiro

- **Como o covil aparece (decidido: opção B):**
  - Enquanto a missão principal for "derrotar o chefe do ato", o jogador tem **chance bem maior** de achar o covil dele ao desbravar. O valor exato ainda não foi definido (ver seção 8).
  - Ao achar, um botão fica **fixo abaixo de Desbravar**, sem prazo. O jogador pode deixar o covil para depois, chamar amigos e voltar quando quiser.
  - O covil só some depois de limpo.
- **Nome do botão:** decidido junto com o roteiro da história (pode ser o nome do local do chefe).
- **Filtro das recompensas (decidido pelo Pedro):**
  - O roteiro define uma categoria para o item (por exemplo, arma de uma mão, arco, cajado).
  - Na hora da entrega, o código lê as proficiências do personagem (as naturais da classe, mais as que ele tiver adquirido) e só sorteia itens que ele consegue usar.
  - O sistema mostra até 3 opções sorteadas dentro desse filtro.
  - Regra firme: toda recompensa precisa ser usável pelo personagem. Nenhum item pode ser entregue que ele não consiga usar, vender ou equipar.
  - Se não houver opção suficiente na categoria, o sistema troca a categoria por outra que o personagem usa, mantendo o item usável.

## 3. Referências de mercado (pesquisa de memória, sem consulta na internet)

- **Baldur's Gate 3:** ao final de algumas missões, o jogador escolhe 1 item entre várias opções. Escolhas têm consequências em atos posteriores.
- **The Witcher 3:** as escolhas da história principal mudam o final e personagens que aparecem depois.
- **Disco Elysium:** escolhas em diálogos com verificações de habilidade. Pode inspirar pistas do covil que dependem de atributos.

Se quiser uma pesquisa com fontes, eu faço depois, em conversa separada.

## 4. Estrutura de um ato (modelo)

1. **Entrada:** um NPC da região dá a missão principal (exemplo: Vael, no Refúgio do Ocaso).
2. **Busca 1:** o jogador explora no Desbravar. Pode achar pista, evento ou combate. Pode haver escolha que evita o combate.
3. **Busca 2:** mesma lógica, com consequência ligada à escolha da busca 1.
4. **Chefe do ato (covil):** o covil fica disponível pelo botão (opção A ou B). O combate é obrigatório. Solo ou grupo até 4.
5. **Entrega e recompensa:** o jogador volta ao NPC, entrega e escolhe 1 item entre as opções usáveis.
6. **Gancho:** uma escolha grande do ato, com consequência visível no próximo ato.

## 5. Missões secundárias (modelo)

- 2 por região, opcionais, com mais criações depois.
- Dadas por NPC ou achadas no Desbravar.
- Estrutura curta: pedido → uma etapa de busca ou luta → recompensa.
- Escolhas simples, com impacto menor.

## 6. Missões antigas e imagens

- **As 72 missões atuais** (36 principais P e 36 secundárias S) **não serão apagadas**. Vão para uma pasta de arquivo (por exemplo `docs/archive/`), como histórico. O que servir será reaproveitado.
- **Imagens:** existem 266 arquivos em `assets/missions/`, por região (6 pastas). Os nomes seguem o código antigo (`p1_...` a `p36_...` e `s1_...` a `s36_...`). Podem ser reaproveitadas quando a cena encaixar no novo roteiro. O Pedro vai fazer as imagens específicas.

## 7. Telas

**Reaproveitar:**
- menu Desbravar;
- tela de NPC;
- tela de luta de chefe e histórico de luta (padrão do Desbravar);
- tela de escolha narrativa (já existe no código);
- tela de alvo (padrão do projeto).

**Novas:**
1. **Botão do covil** no menu Desbravar, com título, texto, o que foi achado e as opções **Solo / Grupo / Voltar**.
2. **Diário de missões**, no NPC Oren, com principais e secundárias em andamento e concluídas.
3. **HUD da missão:** mostra a missão principal atual e a secundária em andamento.
4. **Tela de escolha de recompensa**, com até 3 itens usáveis pela classe e proficiência.

## 7.1. Molde e assets (antes de programar)

- **Molde de cada tela:** antes de qualquer código, para cada tela nova ou alterada, a conversa escreve o molde (texto exato da mensagem no Telegram e disposição dos botões, em bloco de código). O Pedro aprova ou edita. Só depois da aprovação a tela é programada.
- **Telas reaproveitadas:** o molde diz quais telas existentes são usadas.
- **Emojis:** só coloridos, sem símbolos de texto (✦ ◆ ★ ✓).
- **Assets (imagens):** o roteiro lista, por ato, quais imagens de `assets/missions/<região>/` servem para cada missão. Se faltar imagem, a lista diz qual o Pedro precisa desenhar, com uma descrição curta da cena. Nenhuma imagem é criada, renomeada ou movida pela conversa.
- **Imagem do covil:** cada chefe tem uma imagem de fundo sugerida no roteiro.

## 8. Regras que precisam de aprovação formal

- **Enredo e missões** mudam o conteúdo das Fontes Regionais. Pelas regras do projeto, isso exige uma versão nova dos documentos e atualização do `SOURCE_AUTHORITY.md`. Proposta: uma "Fonte do Enredo v1.0", que substitui as missões antigas só onde houver conflito.
- **Números de jogo:**
  - chance de evento no Desbravar: **10%** (decidido pelo Pedro);
  - quantidade X de inimigos para limpar um covil: a definir por covil, no roteiro;
  - valores de recompensa: seguir as tabelas existentes, ou o Pedro define valores novos.
- **Chance do covil do chefe (quando a missão é derrotar o chefe):** **50%** (decidido pelo Pedro, "você manda"; ajustável nos testes).
- **Filtro dos itens:** decidido (seção 2).

## 9. Ordem de trabalho

**Trabalho 1 — missões principais**
1. Pedro aprova este plano.
2. Escrever o roteiro dos 6 atos (recomendado: **Opus**, em conversa nova). Aqui se decidem o nome do covil e a opção A ou B.
3. Pedro aprova o roteiro.
4. Escrever os prompts de programação.
5. Molde de cada tela (seção 7.1): o Pedro aprova antes de programar.
6. Ajustar dados e código: missões principais novas, covil, escolhas, recompensa vinculada, diário no Oren e HUD. As missões antigas vão para o arquivo.
7. Criar as telas novas e reaproveitar as existentes, conforme os moldes aprovados.
7. Rodar os testes automáticos do projeto.
8. Publicar num ramo de trabalho e no **bot beta** (workflow `beta-deploy`).
9. Pedro testa. Se funcionar, ele confirma e só então vai para `main`. Nada vai ao GitHub sem confirmação.

**Trabalho 2 — missões secundárias:** o mesmo caminho, em cima do que ficou pronto no trabalho 1.

## 10. Pendências em aberto

1. **Nome do botão do covil:** definido no roteiro dos 6 atos.
2. **Confirmar as proficiências naturais por classe** usadas pelo filtro das recompensas (fonte: especificação de proficiências, a conferir na escrita do código).
