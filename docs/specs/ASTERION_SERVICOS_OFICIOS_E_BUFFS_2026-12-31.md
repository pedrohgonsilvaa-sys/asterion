# Serviços entre jogadores, Encomendas e buffs: decisões do autor (2026-12-31)

Objetivo: mais comércio entre os jogadores. A Forja Pública continua, mas é a alternativa cara.

## Já feito (beta, commit 758ea557, ramo `feat/forja-darian`)

- Forja Pública no treinador de cada Região; Registrador fora dos Refúgios, e o líder entrega as missões dele.
- Falta o autor testar e autorizar o PR e o merge.

## Preços da Forja Pública (aprovado)

C = Coroas por nível da peça (`crowns_per_level`).

| Operação | Forja Pública | Serviço de jogador: taxa fixa |
|---|---|---|
| Instalar Runa | 1 × C | 0 |
| Remover Runa | 0,5 × C | 0 |
| Encantar | 1,5 × C | 0 |
| Aprimorar | 3 × o custo atual | custo atual |
| Reroll | 3 × o custo atual | custo atual |
| Elevar | como está | como está |
| Desmontar | grátis | não vira serviço |

No serviço, o cliente paga a taxa fixa mais o preço do artesão. Fragmentos não mudam. O artesão só atende Grau que o nível dele alcança.

## Serviços por Ofício (aprovado)

| Ofício | Fabricar | Na peça ou nos materiais do cliente | Componente |
|---|---|---|---|
| Ferreiro | equipamento | Aprimorar, Reroll, Elevar | Liga Temperada |
| Curtidor | equipamento | Aprimorar, Reroll, Elevar | Tira Curtida |
| Joalheiro | joias | Aprimorar, Reroll, Elevar | Vidro Lapidado |
| Artífice | Runas, Encantamentos | instalar e remover Runa, Encantar | Selo Rúnico |
| Alquimista | Poções, misturas, buffs | Transmutar | Banho Alquímico |

- Transmutar: materiais do mesmo Grau, 3 por 1.
- Preparo do Cinto: recusado (obriga o jogador a ir e voltar toda hora).
- Mural de Artesãos: recusado (a loja do jogador já lista itens e serviços).

## Encomendas (aprovado)

O cliente publica o que quer e quanto paga. Coroas e materiais dele ficam guardados até a entrega. Qualquer artesão com nível aceita. Expira em 7 dias e devolve tudo. Até 3 abertas por jogador.

## Buffs do Alquimista (pedido; números em aberto)

- O Alquimista fabrica buffs usados antes das lutas: ataque, velocidade, defesa e outros.
- Vendidos também na loja comum (NPC), na loja da guilda e na loja da arena.
- Conferir antes o que já existe (misturas do Cinto, Preparados) para não duplicar.
- Falta definir com o autor: efeitos, valores, duração, acúmulo, preços e moeda de cada loja. A duração não pode obrigar o jogador a voltar toda hora (motivo da recusa do Preparo do Cinto).
- Medir o balanceamento: o Cinto cheio já vence quase sempre.

## Mercadores (pedido)

Os mercadores, como o do Desbravar, podem vender também os itens de loja. Confirmar com o autor quais lojas entram, a moeda e o preço.

## Telas

No molde padrão do jogo. Mostrar os textos ao autor antes de programar.

## Entregas

1. Preços da Forja Pública + Runa, Encantar e Componentes como serviço.
2. Aprimorar, Reroll, Elevar e Transmutar.
3. Encomendas.
4. Buffs do Alquimista, lojas e mercadores.
