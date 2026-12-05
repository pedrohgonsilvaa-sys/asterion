# Briefing: Equipamentos por região, drops, receitas, materiais, especiais e loja

- **Data:** 2026-12-04
- **Pedido do autor:** refazer o sistema de equipamentos, que hoje "está bem precário".
- **Status:** briefing. Nada aprovado como regra nova. Implementar **depois** que a escala nova (`docs/balance/ASTERION_ESCALA_NOVA_v0.2.0_PARA_APROVACAO.md`) for aprovada, porque atributos, custos e preços dependem dela.

## 1. O que o autor quer (palavras dele, resumidas)

1. **Equipamentos por região:** cada região tem os seus.
2. **Drops de equipamento:** derrotar monstro e completar masmorra pode dropar equipamento.
3. **Receitas para criar** esses equipamentos, e **materiais** para as receitas.
4. **Equipamentos especiais**, separados dos comuns.
5. **Equipamentos comuns** podem ser obtidos de três jeitos: drop, criação (Ofícios) e compra.
6. **Loja (NPC)** que vende equipamento e consumível.
7. **O mercado tem que ser dos jogadores:** a principal fonte é o jogador criar por Ofício ou dropar. A loja é um pouco mais cara, para não competir com os jogadores.
8. Balancear os atributos dos equipamentos: isso já está na escala nova v0.2.0.

## 2. O que já existe no código (main, 2026-12-04)

| Parte | Onde | Situação |
|---|---|---|
| Catálogo regional | `src/asterion/domain/regional_equipment.py` | 42 itens por região: 20 armas, 16 armaduras, 3 Selos, 3 Relicários. Já cai como Saque. |
| Receitas regionais | `docs/specs/ASTERION_ESPECIFICACAO_RECEITAS_REGIONAIS_OFICIOS_v1_0_0.md` | Spec **aprovada** (2026-11-25): 756 receitas (Comum, Raro, Épico), Ofício por grupo, materiais por região. **Ainda não implementada:** `domain/professions.py` não fabrica nenhum item regional. |
| Ofícios | `src/asterion/domain/professions.py` | Receitas-família antigas. |
| Mercado de jogadores | `src/asterion/domain/market.py` | Existe (decisões §28/§29: sem teto de Coroas, acesso pós-Prólogo). |
| Loja NPC | — | **Não existe** loja NPC de equipamento ou consumível. |
| Especiais | — | Sem categoria "especial" definida. |
| Proficiências | `docs/specs/ASTERION_ESPECIFICACAO_FINAL_PROFICIENCIAS_EQUIPAMENTO_v1_0_0.md` | Arma inicial Comum, Treinador no Refúgio. |

## 3. Proposta de ordem (a mais fácil e segura)

1. **Aprovar a escala nova v0.2.0.** Ela define atributos por raridade, custos e preços.
2. **Reescalar a spec de Receitas Regionais v1.0.0:** os custos dela usam a fórmula antiga do GDD §49.11. Atualizar para a escala nova e então implementar as 756 receitas e os materiais.
3. **Tabela de drops:** o que cada criatura e masmorra dropa por região e categoria (Comum, Incomum, Elite, Chefe), com chances. Junto com a pendência 4 (criaturas).
4. **Equipamentos especiais:** spec nova (game-designer + narrative-designer).
5. **Loja NPC:** spec nova (systems-designer para preços, game-designer para o local e o fluxo).

## 4. Perguntas para o autor (cada uma com recomendação)

1. **O que é "especial"?** Recomendação: raridade acima de Épico (Lendário), só por drop de Chefe ou masmorra, sem receita e sem venda na loja, com efeito único (passiva própria). Pode ser vendido no mercado entre jogadores? Recomendação: sim.
2. **O que a loja vende?** Recomendação: só equipamento Comum da região onde a loja fica, mais consumíveis básicos (poções). Raro e Épico só por drop ou Ofício.
3. **Quanto mais cara a loja?** Recomendação: preço da loja = 1,5× o custo de fabricar (materiais + taxa), arredondado para cima. Assim, criar ou comprar de um jogador sai mais barato.
4. **Onde fica a loja?** Recomendação: no hub de cada região (com um NPC), e uma no Refúgio só com consumíveis.
5. **A loja compra itens do jogador?** Recomendação: sim, por um preço baixo (ex.: 25% do preço de venda), para dar destino ao lixo de drop sem competir com o mercado.
6. **Drop de equipamento:** chance por categoria de criatura (Comum baixa, Chefe alta)? A masmorra garante 1 item no final? Recomendação: masmorra garante 1 item da região ao vencer o Chefe.

## 5. Papéis

- `game-director`: confirma a ordem e o escopo do Beta.
- `systems-designer`: preços da loja, chances de drop e custos das receitas na escala nova.
- `game-designer`: especiais, fluxo da loja, tabela de drops.
- `narrative-designer`: nomes e textos dos especiais e do NPC da loja (3 variantes).
- `programmer`: implementa depois das specs aprovadas.
