# Auditoria Visual 2026-12-03: pedido do autor, organizado por fase

Fonte: mensagem do autor de 2026-12-03 (auditoria e mudança total do visual do RPG).
Decisões já tomadas: memória `project-auditoria-visual-decisoes.md`.

## Regras gerais (valem para todas as fases)

- Narração ou descrição nova: primeiro 1 versão base por tela; depois da aprovação do estilo,
  exatamente 3 variantes de cada uma (o jogo sorteia). Revisar ortografia.
- Botões: um abaixo do outro. `↩️ Retornar` e `🏠 Menu Principal` sempre por último, um abaixo
  do outro, nessa ordem.
- Linhas de informação: `emoji **Nome** · \`valor\`` (negrito, ponto pequeno, monoespaçado).
- Avisos: sempre `⚠️` amarelo. Nunca dois avisos misturados na mesma tela.
- Pedir texto ao jogador: `✏️ Envie no chat <o quê>.` (sempre "no chat", sempre ponto final).
- Sempre editar a mesma mensagem, com o asset da tela. Nunca abrir mensagem nova.
- NPC fala imerso no mundo, nunca em conceito de jogabilidade.
- Narração de monstro no Desbravar nunca começa com "Em <Local>,"; o Local vai no meio ou nem aparece.
- Barra de XP padrão:
  ```
  📈 Nível · Nv. 1
  ✨ XP · 1.436/4.800
  🟦🟦⬜⬜⬜⬜⬜⬜⬜⬜
  ```
- Item com proficiência já adquirida: botão sai da lista e o NPC comenta a proficiência.

## Fase A: bugs (FEITA, PR 272)

Consumível no combate, filtro do Inventário, Vael (asset e Retornar), fluxo de anúncio do
Mercado, prompt de Serviço, assets da Guilda, botão do Flagelo, asset de Conta/Apagar.
Sobrou para a Fase C: compra com mais de 1 unidade e editar preço/nome da Loja ainda abrem
mensagem nova.

## Fase B: guia de estilo

Documento curto `docs/auditoria_visual/GUIA_DE_ESTILO.md` com as regras gerais acima, exemplos
reais e o tom das narrações (1 exemplo de narração aprovado pelo autor). Também:
- Emoji diferente para Poção de Cura e para a categoria Consumíveis (hoje ambos 🧪).
- Lista de todas as ocorrências de "Digite…", "Envie…", "Informe…" para padronizar na Fase C.

## Fase C1: moldes do Personagem

- **Equipamentos**: paginação, 4 equipamentos por página; atributos no máximo 2 por linha.
- **Detalhe do item** (ex.: Cajado): descrição melhor; atributos logo acima das informações, sem
  linha em branco; Grau, Raridade, Quantidade, Empunhadura, Proficiência e Vínculo juntos; botões
  Trocar, Desequipar e Favoritar um abaixo do outro.
- **Inventário**: descrição melhor; filtro vazio com aviso em negrito e texto melhor.
- **Poção de Cura**: descrição melhor.
- **Artes**: descrição melhor; botões com o nome completo da Arte, um abaixo do outro (hoje são
  números); "📜 Artes Equipadas:" com `🚫 Vazio`; detalhe da Arte explica como ela funciona.
- **Talentos**: descrição melhor; 6 por página; botões um abaixo do outro; botão
  `🌿 Redistribuição de Talentos`; detalhe do Talento melhor.
- **Doutrinas**: descrição melhor; botões um abaixo do outro; a Doutrina tem páginas
  (1 Equipamentos, 2 Artes, 3 Talentos) e reaproveita os moldes dessas telas.
- **História**: mostrar a história escrita; botão para divulgar a história; textos de título e
  de história melhores; um aviso só quando passa de 1.200 caracteres.
- **Cosméticos**: formato
  ```
  👘 Aparência:
  ⚪️ Viajante de Asterion

  🎖️ Título:
  ⚪️ Caminhante das Cinzas

  🖼️ Moldura:
  🚫 Nenhuma
  ```
  Aparências: `🌒 Viajante de Asterion · ✅ Equipada` (emoji da skin; as outras só emoji e nome).
  Detalhe da skin com descrição melhor.
- **Feitos**: descrição melhor; detalhe do Feito mostra as recompensas (XP, materiais). Mandar o
  molde de todos os Feitos.

## Fase C2: moldes do Refúgio, NPCs e Aventura

- **Aventura**: descrição com profundidade.
- **Desbravar**: narração dos monstros (regra do Local acima).
- **Derrota**: `❤️ **HP**` em negrito; narração melhor.
- **Masmorras**: narrações para 0, 1 e 2 Masmorras conhecidas, e de cada Masmorra; asset neutro
  (não existe: o autor cria).
- **Refúgio do Ocaso**: descrição melhor.
- **Darian, Treinamento de Armas**: conversa imersiva; botões organizados; proficiência adquirida
  sai da lista e Darian comenta; diálogo especial quando tiver todas.
- **Darian, Treinamento de Armaduras**: idem; botões um abaixo do outro; detalhe (ex.: Leve)
  melhor; botão `📜 Adquirir Proficiência` padronizado em todos.
- **Thorin**: fala de quem já tem Ofícios melhor; botões Ferreiro / Artífice / Trocar Ofícios /
  Retornar / Menu Principal. Tela de cada Ofício: Título > narração curta > Nível (barra de XP
  padrão) > botões, com as opções da Forja (aprimorar, rerrolar etc.) e um botão Criar (Ferreiro
  e Curteiro agem como Forja). Molde de todos os Ofícios.
- **Trocar Ofícios**: fala imersiva (sem conceito de jogo); barras de XP padrão; telas de Alterar
  Principal/Secundário melhores (botões 2x2 podem ficar).
- **Sila, a Alquimista**: narração como se as prateleiras já estivessem cheias.
- **Vael, Provações de Classe**: título "Provações de Classe" na tela e no botão do Vael; explicar
  como funciona.
- **Mapa**: narração melhor.

## Fase C3: moldes do Mercado, Arena, Guilda, Eventos e menus

- **Lojas**: renomear "Lojas do Mercado" para "Lojas" (ou "Lojas de Asterion"), também no botão;
  juntar parágrafos; padronizar o pedido de código.
- **Vender (Novo Anúncio)**: abre tela igual à de Serviços, com filtro de itens como na Mochila;
  botões com emoji, Retornar e Menu Principal; telas "nenhum item" e "escolha o item" refeitas.
- **Confirmar Anúncio**: formatado (negrito, monoespaçado); valor por unidade
  `🪙 Valor · 100 Coroas (un.)`.
- **Loja Pessoal**: sem "✅ Oferta criada." no topo; anúncio como
  `🧪 Poção de Cura · 1` / `🪙 Valor · 100 Coroas (un.)`.
- **Serviços Pessoais**: texto de "nenhum Serviço ativo" melhor; Oferecer Serviço com descrição
  melhor, Retornar e Menu Principal; tela do Ofício com título só "Ferreiro", descrição melhor,
  botões com emoji; clicar na Receita abre o detalhe do item (status etc.) e daí o botão de pôr
  preço; sem "Serviço publicado por 7 dias" no topo; anúncio como
  `(raridade) Arma do Caminhante` / `(emoji) Tipo · Espada` / `🪙 Preço · 100 Coroas`.
- **Anúncios e Serviços**: linha `[ ⚒️ Arma do Caminhante ] [ ✏️ ] [ 🚫 ]` (item abre a visão do
  comprador; lápis edita preço; 🚫 remove), só na tela de Anúncios e na de Serviços. Botão
  Divulgar vai para dentro de Anúncios.
- **Negociação**: descrição melhor; aviso dos 5 minutos em cima; embaixo só o pedido de digitar.
- **Arena**: descrição melhor e asset correto (`menu_arena_vigilia`). Arena da Vigília com
  descrição melhor e sem "Próxima Janela" (horários vão para o Calendário). Mostrar o molde do
  combate PvP ranqueado.
- **Sala PvP**: Time A / Time B com `🚫 Vazio`; botões Iniciar Combate, Trocar Lado etc.
- **Guilda**: descrição melhor; aviso com `⚠️`; `👥 Capacidade Inicial · 5 Membros`; botão de
  iniciar a fundação (não "Definir Nome"); Inscrições com `Status · Aguardando` / `Recusada`;
  detalhe da Guilda com descrição.
- **Eventos**: botões Despertar dos Flagelos e Ruptura do Véu completos, um abaixo do outro;
  novo botão Calendário com todos os eventos e horários.
- **Despertar dos Flagelos**: descrição do que são os Flagelos; barras com o nome/emoji de cada
  Flagelo; sem o bloco do Flagelo ativo no fim; botões com o nome completo de cada Flagelo, que
  abrem história, narração, imagem e progresso, e o botão Enfrentar quando estiver em 100%.
- **Combate do Flagelo** (molde; a regra entra na Fase E3):
  ```
  [ASSET DO FLAGELO]
  [EMOJI] narração em itálico
  [EMOJI] Varkhenn, o Flagelo das Cinzas
  ❤️ 17.442/63.108
  🟥🟥⬜⬜⬜⬜⬜⬜⬜⬜
  🧙 Jogador
  ❤️ 655/655
  🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩
  (mais jogadores; botão Próximo se forem muitos)
  📜 Histórico · 🌐 Turno X
  ```
- **Ruptura do Véu**: descrição melhor, sem "Próxima Ruptura".
- **Códice**: descrição melhor e asset correto (`menu_codice`); todas as descrições dos botões
  melhores; Crônicas e Bestiário lado a lado; "Locais" vira "Regiões", com o emoji de Terras do
  Ocaso corrigido e sem nível nas Regiões. Molde do Códice completo.
- **Classificação**: tela com descrição e opções: Nível geral, por Classe, por Raça, Guilda, Elo,
  Abates em Caçadas, Flagelos derrotados, Masmorras completadas. Moldes de todos.
- **Benefícios**: descrição melhor e asset (`menu_beneficios`).
- **Dádiva Diária**: descrição; um dia por bloco (`❌ Dia 1` / `🪙 100 Coroas`); nomes exatos dos
  materiais e dos Fragmentos.
- **Chamado**: explicar como e por que se ganha Coroas; marcos `🪙 Nv. 10 · 100 Coroas`; tela do
  código de convite com descrição e pedido padronizado.
- **Códigos**: descrição melhor e pedido padronizado.
- **Apoiar / Termos do Patrono / Meus Pedidos**: descrições melhores e mais informativas
  (explicar o que são os "reconhecimentos permanentes"); botões um abaixo do outro; emoji antes
  da data nos pedidos.
- **Comunidade**: descrição e botões Chat Global (https://t.me/c/3918371529/3) e Instagram
  (link pendente).
- **Configurações**: descrição melhor; botões um abaixo do outro.
- **Notificações**: verificar quais notificações existem; descrição melhor.
- **Ajuda (wiki)**: explicações detalhadas de todos os sistemas, inclusive os cálculos.
- **Conta**: descrição melhor, botões um abaixo do outro. **Renomear** e **Apagar Personagem**:
  descrição melhor e pedido padronizado.

## Fase D: narrações em 3 variantes

Para cada texto aprovado nas Fases C1 a C3: exatamente 3 variantes. O código sorteia uma.

## Fase E: mudanças de regra

- **E1, regras pequenas**: remover validade dos anúncios do Mercado (e dos Serviços, se o autor
  confirmar); História sem mínimo de 600 (só máximo de 1.200); Dádiva sem acumular dias perdidos
  (resgata só o prêmio do dia); renomear o Fragmento de Aprimoramento para **Pó de Têmpera** (I a VI), escolhido
  pelo autor em 2026-12-03).
- **E2, Ofícios como Forja**: Ferreiro e Curteiro com Criar, Aprimorar, Rerrolar etc.
- **E3, combate do Flagelo**: botão Desafiar entra direto; vários jogadores ao mesmo tempo, cada
  um com uma ação por turno, todos contra o Flagelo; turno de 30 s; quem não age pula o turno;
  histórico do último turno; molde da C3.
- **E4, Classificação e Calendário**: rankings novos e a tela de Calendário.
