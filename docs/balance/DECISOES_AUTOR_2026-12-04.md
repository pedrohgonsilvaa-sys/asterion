# Decisões do autor sobre o rebalanceamento (2026-12-04)

Respostas às specs da branch `docs/balanceamento-escala`. Valem por cima das recomendações dos documentos `PARA_APROVACAO` onde houver diferença.

## Tela de combate (PENDENCIAS item 7)

- Botão em recarga **nunca some**. Formato: `⏳(emoji da Arte) Nome da Arte (2)`. Exemplo: `⏳🗡️ Golpe Rasgante (2)`. O número entre parênteses é quantos turnos faltam.

## Penalidade de morte em PvE

- **Recuperar o XP caído só no mesmo lugar onde morreu.** Se morreu no Flagelo e venceu um combate no Desbravar, **não** recupera; precisa vencer no Flagelo. Escopo exato de "mesmo lugar": ver pergunta P1 abaixo.
- **Flagelo ENTRA na penalidade** (a spec recomendava deixar fora; o autor recusou).
- **Fugir do combate PvE é obrigatório:** hoje não existe opção de fugir em PvE (verificado em `src/asterion/bot/*_ui.py`, 2026-12-04). Implementar um botão de Fugir em todo combate PvE:
  - fugir **não** perde XP (não aplica a penalidade);
  - fugir perde a recompensa do combate;
  - o que já foi gasto continua gasto: Vigor, consumíveis e materiais.

## Escala nova v0.2.0

- **Chefe Nv.60 com 1.280 de HP: aprovado.** Pode passar de 1.000.
- **Poções:** o jogador repõe Poções de Cura de 4 jeitos: comprando na loja NPC, comprando de outros jogadores no Mercado, criando por Ofício e por drop (incluir Poção na tabela de drop). Ver `docs/BRIEFING_EQUIPAMENTOS_DROPS_RECEITAS_LOJA.md`.
- **Nível das criaturas:** os monstros seguem a média de nível da região, e o nível **não aparece** para o jogador.

## Perguntas em aberto

- **P1. "Mesmo lugar" para recuperar o XP:** é o mesmo modo (qualquer Flagelo, qualquer Masmorra, qualquer combate no Desbravar), ou o lugar exato (o mesmo Flagelo, a mesma Masmorra, a mesma Região do Desbravar)?
- **P2. Fundar Guilda por 500 Coroas:** sem resposta ainda.
- **P3. Terras do Ocaso:** reexplicar ao autor (ver a conversa de 2026-12-04).
