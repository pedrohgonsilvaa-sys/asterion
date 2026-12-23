# Auditoria de economia e itens (2026-12-22)

Autor: Systems Designer. Escopo: Coroas, loops, XP e poder de equipamento. Combate ficou fora.

## 0. Como ler (e o limite desta auditoria)

- **Não rodei o código.** Este agente não tinha terminal. Todos os números foram calculados à mão, a partir das fórmulas lidas em `src/asterion`. Antes de implementar, o QA deve repetir a seção 4 com `resolve_combat_stats` (a função que soma os atributos do personagem).
- **Ceil** = arredondar para cima. **Sink** = gasto que tira Coroas do jogo. **Loop** = ciclo de compra e venda que cria Coroas do nada. **Drop** = item que a criatura solta.
- **Vida efetiva (EHP)** = HP x (1 + DEF / (120 x G(n))). É quanto dano bruto o personagem aguenta.
- **Poder** = ATQ x EHP. Serve só para comparar peças entre si.

Premissas (são suposições de cálculo, não regras):

| Premissa | Valor |
|---|---|
| Ritmo | 20 lutas por hora (o mesmo que a fórmula de XP usa: `XP(n) / (20 x H(n))`) |
| Criaturas | todas Comuns, 100% de vitória (com mortes, a renda real é menor) |
| Vigor | 144 lutas pagas por dia (1 Vigor a cada 10 min) |
| Venda | tudo que cai é vendido à Sila |
| Slot médio do drop de equipamento | peso econômico 1,55 (aproximação) |
| Personagem da seção 4 | Sentinela, sem raça, Caminho, Talentos ou bônus de Classe de Armadura |

## 1. Coroas: renda

"Desbravar" paga `ceil(0,15 x C)` por luta. A Caçada Comum paga `ceil(0,05 x C)`. `C(n) = 10 + 1,5n`.

| Nível | Desbravar: moeda/luta | Desbravar com venda de material, por hora | Caçada: moeda/luta | Caçada só moeda, por hora | Caçada com todas as vendas, por hora | Desbravar com venda, por dia (144 lutas) |
|---|---|---|---|---|---|---|
| 1 | 2 | 64 | 1 | 20 | 54 | 461 |
| 5 | 3 | 84 | 1 | 20 | 56 | 605 |
| 10 | 4 | 104 | 2 | 40 | 79 | 749 |
| 20 | 6 | 144 | 2 | 40 | 82 | 1.037 |
| 30 | 9 | 204 | 3 | 60 | 113 | 1.469 |
| 40 | 11 | 244 | 4 | 80 | 145 | 1.757 |
| 50 | 13 | 308 | 5 | 100 | 192 | 2.218 |
| 60 | 15 | 348 | 5 | 100 | 195 | 2.506 |

Vigor máximo: 34 (Sentinela Nv.1) a 135 (Nv.60). Vigor zerado não bloqueia: a ação paga metade.

### 1.1 Quanto tempo cada compra leva

"Rápido" = Desbravar com venda de material. "Lento" = Caçada só com moeda.

| Compra | Custo | Nível | Rápido | Lento |
|---|---|---|---|---|
| Poção de Cura (loja) | 7 | 1 | 2 a 3 lutas | 7 lutas |
| Troca de Caminho | 18 / 38 / 83 / 150 | 1 / 10 / 30 / 60 | 0,3 a 0,4 h | 0,9 a 1,5 h |
| Respec de Talentos (refazer os pontos) | 23 / 50 / 110 / 200 | 1 / 10 / 30 / 60 | 0,4 a 0,6 h | 1,2 a 2 h |
| Armadura Veste / Leve | 50 / 100 | 10 | 0,5 / 1 h | 1,3 / 2,5 h |
| Armadura Média / Pesada | 400 / 1.000 | 10 | 3,8 / 9,6 h | 10 / 25 h |
| Arma 2ª / 3ª | 100 / 250 | 10 / 20 | 1 / 1,7 h | 2,5 / 6 h |
| Arma 4ª / 5ª / 6ª | 500 / 750 / 1.000 | 30 / 40 / 50 | 2,5 / 3,1 / 3,2 h | 8 / 9 / 10 h |
| Legado II a V | 125 a 1.000 | 60 | 0,4 a 2,9 h | 1,3 a 10 h |
| Respec de Marcas | 500 | 60 | 1,4 h | 5 h |

### 1.2 Aprimoramento do conjunto inteiro (Comum)

| Grau (nível) | Só +1 | Até +5 | Até +10 | +10 no ritmo rápido |
|---|---|---|---|---|
| I (10) | 32 | ~189 | ~625 | 6 h |
| II (20) | ~60 | ~378 | ~1.188 | 8 h |
| III (30) | 100 | ~630 | ~1.980 | 10 h |
| IV (40) | ~160 | ~1.008 | ~3.168 | 13 h |
| V (50) | ~240 | ~1.512 | ~4.752 | 15 h |
| VI (60) | 342 | ~2.142 | ~6.732 | 19 h (Épico: 22 h) |

Além das Coroas, o conjunto pede **Fragmentos**: 12 para +1, 72 para +5, 276 para +10. Caçada Comum não solta Fragmento. Ele vem de desmontar Raro e Épico (cerca de 0,03 por Caçada Comum), de Incomum (5%), de Elite (40%) e da Dádiva Diária (5 por semana). **O gargalo é o Fragmento, não a Coroa.**

### 1.3 O nível 1 repõe as Poções?

- Sim, se usar no máximo 1 Poção a cada 2 ou 3 vitórias no Desbravar.
- Não, se usar 1 por luta: custa 7 e a luta rende cerca de 3,2.
- O Braseiro cura de graça e o kit inicial traz 3 Poções. A loja vende no máximo 5 por dia.
- O drop de Poção previsto na Baseline **não existe no código** (item B1).

## 2. Loops e exploits

| Teste | Conta | Resultado |
|---|---|---|
| Comprar na Sila e revender | paga 100%, recebe 25% | sem loop |
| Comprar, desmontar, vender o material | paga 20 (Nv.1, peça de peso 1), recebe 1 | sem loop |
| Fabricar e vender (equipamento Comum, Raro, Épico) | vender os materiais crus sempre rende mais | sem loop |
| Fabricar Runa ou Poção e vender | mesma conclusão | sem loop |
| Poção comprada a 7 | revende a 2 | sem loop |
| Contratos | 3 por dia, 7 a 8 de XP e 2 a 5 Coroas cada | sem exploit |
| Dádiva Diária | 50 Coroas, 6 materiais e 5 Fragmentos por 7 resgates | pequena, sem exploit |
| Conta nova | Prólogo dá 3 Coroas; vender as 3 Poções do kit dá 6 | ganho irrelevante |
| Desbravar para pegar só o recurso | o evento de recurso é 4% do sorteio | risco baixo |

Observações (não são loop):

- Material vende por 1 ou 2 Coroas. Por causa do ceil, isso é de 20% a 50% do preço de referência, não exatamente 25%.
- Com Vigor zerado, a Caçada Comum até o Nv.6 paga 1 Coroa do mesmo jeito (`ceil(0,5)` = 1). É efeito da regra de arredondamento, que é fechada.
- Quem joga sem Vigor pode progredir sem limite, a 50%. É decisão sua já aprovada (2026-11-30). Não recomendo mudar.
- O Mercado entre jogadores não tem preço máximo. Uma conta secundária pode transferir Coroas a outra pagando 5% de taxa. Acompanhar quando houver jogadores reais.

**Inflação:** no Nv.60, a renda pode passar de 1.400 Coroas por dia. O único gasto que se repete sem fim é Poção (até 125 por dia), mais taxas pequenas. Depois de comprar tudo, as Coroas acumulam.

## 3. XP: tempo por nível (só Comuns)

| Nível | XP para subir | XP por criatura | Lutas | Horas |
|---|---|---|---|---|
| 1 | 120 | 6 | 20 | 1,0 |
| 5 | 180 | 7 | 26 | 1,3 |
| 10 | 250 | 7 | 36 | 1,8 |
| 20 | 400 | 8 | 50 | 2,5 |
| 30 | 550 | 8 | 69 | 3,5 |
| 40 | 700 | 8 | 88 | 4,4 |
| 50 | 850 | 8 | 107 | 5,4 |
| 59 | 990 | 8 | 124 | 6,2 |

| Chegar ao | Lutas acumuladas (aprox.) | Horas | Dias gastando só o Vigor |
|---|---|---|---|
| Nv.10 | 240 | 12 | 1,7 |
| Nv.20 | 660 | 33 | 4,6 |
| Nv.30 | 1.250 | 62 | 9 |
| Nv.40 | 2.000 | 100 | 14 |
| Nv.50 | 3.000 | 150 | 21 |
| Nv.60 | 4.150 | 207 | 29 |

Elite, Chefe e Masmorra aceleram. **Não muda.**

## 4. Poder do equipamento

"Máximo realista" = Épico +10, com 2 secundárias por peça (atributos extras), 8 Runas Épicas e 8 Encantamentos Épicos (metade ATQ, metade HP).

| Nível | Conjunto | HP | ATQ | DEF | Poder sobre Comum +0 |
|---|---|---|---|---|---|
| 10 | sem equipamento | 67 | 11 | 9 | - |
| 10 | Comum +0 | 90 | 17 | 14 | base |
| 10 | máximo | 108 | 28 | 24 | +176% |
| 30 | sem equipamento | 171 | 27 | 22 | - |
| 30 | Comum +0 | 219 | 39 | 28 | base |
| 30 | máximo | 254 | 52 | 38 | +81% |
| 60 | sem equipamento | 698 | 109 | 89 | - |
| 60 | Comum +0 | 890 | 149 | 113 | base |
| 60 | máximo | 1.022 | 176 | 131 | +46% |

Cada fonte sozinha, sobre Comum +0:

| Fonte | Nv.10 | Nv.30 | Nv.60 |
|---|---|---|---|
| Aprimoramento +1 | ~+63% | ~+25% | ~+6% |
| Aprimoramento +10 | +65% | +29% | +17% |
| Raridade Épica (+0) | +58% | +27% | +11% |
| Runas e Encantamentos | ~+7% | ~+8% | +9,5% |

Leitura:

1. **+1 é quase igual a +10 nos níveis baixos.** Cada linha da peça arredonda para cima: 1 x 1,02 vira 2, igual a 1 x 1,25. O +1 custa cerca de 20 vezes menos. É a maior distorção encontrada.
2. **Raro, Épico e Mítico dão o mesmo +1 plano no Nv.10**, também por causa do ceil. Só muda a quantidade de secundárias.
3. Runas e Encantamentos são um ganho pequeno e controlado. Está bom.
4. HP (+9,4%), DEF (+8,6%) e ATQ (+9,4%) em 16 encaixes no Nv.60 estão equilibrados entre si.
5. **CRIT e PER são mais fracos.** Só nas 8 Runas Épicas Grau VI: ATQ dá +6,4% de dano, CRIT +2,9%, PER +2,3%. (CRIT = chance de golpe crítico; PER = ignora parte da DEF.)
6. **Bloqueio vale cerca de 1/3 da Esquiva.** Bloqueio corta 35% do golpe; Esquiva anula o golpe. Com 4 peças: Veste evita ~4,0% do dano, Leve ~3,35%, Média ~2,7%, Pesada ~1,4%. A Pesada custa 20 vezes mais que a Veste e protege menos.

## 5. Mudanças, por ordem de importância

### 5.1 Bug ou contradição com a fonte

**B1. Drop de Poção de Cura não implementado.**
- Fonte: Baseline §2.10.
- Arquivo: `domain/drop_table.py` (constante nova, ex.: `POTION_DROP_CHANCE`) e `application/road.py` (`_materialize_optional_loot` e a liquidação do Desbravar).
- Antigo: não existe (0%). Novo: Comum 5%, Incomum 8%, Elite 25%, Chefe 60%; metade sem Vigor.
- Efeito: 1 Poção grátis a cada 20 Comuns (vale 7 na loja).
- R5 e R6 continuam sem Poção definida no drop da Baseline. O catálogo já tem os IDs `consumable.heal.altos.v` e `.confins.vi`; confirmar com você antes de soltar.

**B2. Luta do Desbravar não solta equipamento, Runa, Fragmento nem Catalisador (provável contradição, confirmar).**
- Fonte: D-PEND-10, "drop de equipamento tem chance por categoria de criatura".
- Arquivo: `application/road.py`, `_settle_exploration` e as versões por Região.
- Antigo: só XP, Coroas e 1 material. Novo: chamar a mesma tabela de drop da Caçada.
- Efeito: cerca de 8 equipamentos a cada 100 Comuns; +0,9 (Nv.1) a +3,1 (Nv.60) Coroas por luta, vendendo tudo. Quem só usa o botão principal passa a achar equipamento.

### 5.2 Mudança de design (precisa da sua aprovação)

**M1. Aprimoramento e o arredondamento por linha.**
- Arquivo: `domain/equipment_stats.py`, `equipment_stat_contribution`.
- Antigo: ceil em cada linha depois do multiplicador. Novo: multiplicar com fração e arredondar só no total do personagem (a peça pode continuar mostrando o inteiro).
- Atenção: isso altera a exceção que você aprovou na Baseline §1.3.
- Efeito no ATQ das peças: Nv.60 +1 passa de 45 para 40,8; +10, de 52 para 50. No Nv.10, +10 passa a dar cerca de +1 ATQ, em vez de +5.
- Opções: (a) mudar como acima; (b) manter e aceitar que +1 é a escolha certa. **Recomendo (a)**, antes de haver jogadores. Se preferir números visíveis em cada +, fique com (b).

**M2. Bloqueio das Classes de Armadura.**
- Arquivo: `domain/regional_equipment.py`, `ARMOR_CLASS_BONUS` (Esquiva, Bloqueio por peça).

| Classe | Antigo | Novo sugerido | Dano evitado com 4 peças |
|---|---|---|---|
| Veste | 1,00 / 0 | igual | 4,0% |
| Leve | 0,75 / 0,25 | 0,75 / 0,75 | 4,05% |
| Média | 0,50 / 0,50 | 0,50 / 1,50 | 4,1% |
| Pesada | 0 / 1,00 | 0 / 3,00 | 4,2% |

- Motivo: a proteção acompanhar o preço. Em PvP o código limita a Esquiva a 25% e não vi limite de Bloqueio; o Combate deve conferir.

**M3. Runas e Encantamentos de CRIT e PER.**
- Arquivo: `domain/equipment_modifications.py`.

| Constante (Rara / Épica / Lendária) | Antigo | Novo |
|---|---|---|
| `RUNE_GRADE_VI` CRIT e PER | 0,50 / 0,75 / 1,00 | 1,00 / 1,50 / 2,00 |
| `RUNE_GRADE_I` CRIT e PER | 0,25 / 0,50 / 0,50 | 0,50 / 1,00 / 1,00 |
| `ENCHANTMENT_GRADE_VI` CRIT e PER | 0,25 / 0,50 / 0,75 | 0,50 / 1,00 / 1,50 |
| `ENCHANTMENT_GRADE_I` CRIT e PER | 0,25 / 0,25 / 0,50 | 0,50 / 0,50 / 1,00 |

- Efeito (8 Runas Épicas VI): CRIT de +2,9% para +5,9% de dano; PER de +2,3% para +4,8%; ATQ fica em +6,4%.
- **Risco:** o código recusa Runa já instalada cujo valor difira da tabela. Precisa de migration (script que atualiza o banco) junto.

**M4. Moeda do Desbravar (só se B2 for aprovado).**
- Arquivo: `application/road.py` (o `D("0.15")` se repete em várias Regiões; virar uma constante).
- Antigo: 0,15 x C. Novo: 0,10 x C.
- Efeito por luta: Nv.1 2 -> 2; Nv.10 4 -> 3; Nv.30 9 -> 6; Nv.60 15 -> 10. O Desbravar segue pagando o dobro da Caçada em moeda, sem prejudicar o Nv.1.
- Não confirmei a fonte do 0,15: a Baseline §2.8 só lista os fatores por categoria de criatura.

**M5. Fragmento na Caçada Comum (opcional).**
- Arquivo: `application/road.py`, bloco de Fragmento da liquidação da Caçada.
- Antigo: 0%. Novo: 5% (igual ao Incomum).
- Efeito: de ~0,03 para ~0,08 Fragmento por Comum. Conjunto +5 cai de ~2.400 para ~900 lutas; +10, de ~9.000 para ~3.500.

**M6. Gasto de Coroas no fim do jogo.**
- Não recomendo mudar agora. Esperar dados de jogadores.
- Opção futura: `ENHANCEMENT_BASE` do Grau VI de 34 para 68 (conjunto Épico +10 iria de ~7.700 para ~15.500).

### 5.3 O que não muda

- Fórmula de XP, `C(n)`, custos fixos, taxa de 5% do Mercado, preços da loja e compra a 25%.
- Contratos: a revisão econômica que estava pendente está feita; são seguros. O prêmio é pequeno (+1 criatura de XP a cada 3).
- Dádiva Diária.
- Tamanho dos números: HP máximo perto de 1.000 no Nv.60, ATQ perto de 180. Cumpre o pedido de números pequenos.

## 6. Pendente

- Rodar a seção 4 com o código real.
- Medir o ritmo real de lutas por hora no bot beta. Se for bem acima de 20, todas as horas deste relatório encolhem na mesma proporção.
