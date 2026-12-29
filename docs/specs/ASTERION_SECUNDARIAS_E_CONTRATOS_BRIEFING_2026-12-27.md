# Missões Secundárias e novos Contratos: briefing

**Data:** 2026-12-27. **Status:** APROVADO pelo Pedro em 2026-12-27. A seção 5 prevalece sobre as demais.

## 1. Decisões do Pedro (2026-12-27)

1. 18 Missões Secundárias, 3 por Região.
2. Tema misturado: aproveitar as melhores ideias das antigas S1 a S36, reescritas no molde novo e ligadas aos personagens da história atual.
3. Recompensa de cada Secundária: 25% de XP(n) e 0,5 × C(n), uma única vez. Sem item e sem material.
4. Quatro tipos novos de Contrato: Caça mista, Busca, Caça de Elite e Narrativo curto. A Caça atual, por criatura, continua.
5. As recompensas dos Contratos variam conforme o tipo e devem ser equilibradas entre si. O limite de 3 aceites por dia continua.

## 2. Proposta de estrutura (a aprovar)

- Cada Secundária: conversa com um NPC, 1 ou 2 cenas no Desbravar com 3 escolhas cada, uma resposta por escolha, entrega ao mesmo NPC e recompensa.
- Pelo menos uma escolha por missão leva a uma luta normal da Região. Não há inimigo novo, chefe nem covil.
- Escolha não muda XP, Coroas nem força de inimigo. É gravada uma vez.
- As missões 1 e 2 de cada Região ficam abertas a qualquer jogador que chegue nela. Por isso não podem supor nenhum ato concluído, nem revelar nada da história principal.
- A missão 3 de cada Região abre depois do ato daquela Região concluído, e pode usar os personagens e as consequências dele. Não pode revelar nada dos atos seguintes.
- Nenhuma Secundária tem nível mínimo.

## 3. Fontes

- Autoridade: `SOURCE_AUTHORITY.md`. Consulte antes de usar qualquer documento.
- Moldes de tela e regras de texto: `docs/MOLDES_HISTORIA_6_ATOS.md`.
- Roteiro (personagens, segredos por ato na seção 2.5, regras das opções na 4.2): `docs/specs/ASTERION_HISTORIA_6_ATOS_ROTEIRO_PROPOSTA_2026-12-23.md`.
- Telas prontas, como exemplo de formato e tom: `docs/specs/ASTERION_HISTORIA_ATO_<n>_TELAS_PROPOSTA_*.md`. O script `scripts/build_story_catalog.py` lê esse formato.
- Decisões posteriores aos moldes: cada missão tem um emoji próprio que combina com ela, sem 📕 nem 📗; não há negrito dentro de texto em itálico; o fim da cena volta à Aventura.
- Contratos atuais: `src/asterion/domain/contracts_catalog.py`, `src/asterion/domain/contracts_config.py`, `src/asterion/application/contracts.py`.

## 4. Acertos entre os documentos (proposta, a aprovar)

Onde os documentos de regras, números e textos divergem, vale esta seção.

1. **Busca:** 1 achado por contrato, como no catálogo, e não 2. Chance de 10% por Desbravar, com garantia no 18º. Média calculada de 8,5 Desbravares (o documento de números previa 9,0 com 2 achados). A recompensa proposta não muda: 9% de XP(n) e 0,85 × C(n).
2. **Narrativo:** 1 cena por contrato, como no catálogo, e não 2. Chance de 12% por Desbravar, com garantia no 15º. Média calculada de 7,1 Desbravares (previa 7,2 com 2 cenas). A recompensa proposta não muda: 8% de XP(n) e 0,75 × C(n).
3. **Travas diárias:** no máximo 1 Elite e 1 Mista livre aceitas por dia, somando as Regiões. O documento de regras ainda não traz essas travas.
4. **Botão da Secundária:** no menu do NPC que dá a missão, como no molde aprovado da história, e não num botão único "Pedidos".
5. **Diário:** as três fichas de cada missão usam o emoji próprio da missão e a linha "Missão Atual", como nas Regiões 1 a 4. As fichas das Regiões 5 e 6 ainda não têm essa linha.

As médias dos itens 1 e 2 são conta de probabilidade, sem simulação: precisam entrar na medição final.

## 5. Aprovação do Pedro (2026-12-27)

O Pedro aprovou os textos, as regras e os números, com os acertos da seção 4 e estas decisões. Esta seção vale sobre todas as outras partes e documentos.

1. **Quadro sorteado todo dia, nunca igual ao do dia anterior.** Substitui a composição fixa (2 Caça, 1 Mista, 1 Busca, 1 Elite, 1 Narrativo). O sorteio usa todos os contratos da Região que o nível alcança e deixa fora os que estavam no Quadro do jogador nessa Região no dia de jogo anterior. Só se faltarem opções para 6 vagas, completa com os de ontem, e mesmo assim o conjunto não pode ser idêntico quando houver outra combinação possível. O Quadro não muda durante o dia.
2. **Sem arte nova.** Só NPCs com tela, criaturas e imagens que já existem. Os seis nomes novos (Korvin, Theyl, Tavik, Ysel, Vaela, Odrim) ficam só no texto, sem retrato nem menu.
3. **Elite** fica como proposta, opcional e limitada a 1 aceite por dia. **Mista livre**, também 1 por dia.
4. **Recompensas** da tabela 2.3 do documento de números, com a seção 4 deste briefing.
6. A segunda cena da Secundária vem logo depois da primeira, como na história principal e nos textos aprovados. Substitui a §2.4 do documento de regras.
7. Duas imagens trocadas por outras que já existem: S3.3-3 usa a da ponte, e S6.3-2 usa a da casa em ruínas.
5. Em Rastro Vermelho (S4.2), a luta é sempre contra um Portador Rubro normal.
8. A luta do contrato Narrativo usa o sorteio normal da Região, sem inimigo fixo: medido pelo QA, o inimigo fixo ficava muito acima da luta comum do mesmo nível.
