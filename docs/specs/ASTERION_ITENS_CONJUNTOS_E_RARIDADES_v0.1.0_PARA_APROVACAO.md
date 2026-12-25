# Itens: conjuntos completos e 5 raridades v0.1.0 (PARA APROVAÇÃO)

Pedido do autor em 2026-12-25. As regras da parte 1 são decisões dele. Os números das partes 2 a 6 são propostas e só valem depois do OK.

## 1. Decidido pelo autor

1. Arma de uma mão pode ir na Principal ou na Secundária. A lista mostra o tipo da arma (Espada, Orbe, Escudo) e as mãos, não a "posição Principal".
2. Cada Flagelo tem o conjunto completo: todas as armas, o escudo, as quatro classes de armadura e as joias.
3. Os 12 Lendários próprios de Masmorra saem. Masmorra dá equipamento da Região, materiais e receitas.
4. As 12 peças de receita especial das Masmorras saem. O conjunto novo fica para depois.
5. Precisão aparece como PRE.
6. Runas, Encantamentos e Consumíveis têm raridades até Mítico, sem duas raridades com o mesmo valor.
7. Os materiais ficam mais bem distribuídos entre as receitas. Tudo vale nas 6 Regiões.

Já feito no ramo `feat/flagelo-recompensa` em 2026-12-25: os itens 3, 4 e 5 e a parte da lista no item 1. O resto espera o OK dos números.

## 2. Arma na mão Secundária (proposta)

O contrato de armas v1.2.0 hoje proíbe; esta decisão o substitui nesse ponto. A arma na Secundária vale 10/18 dos atributos que teria na Principal. Não é número novo: são os pesos atuais das duas posições (Principal 18, Secundária 10, Duas mãos 28), então duas armas de uma mão empatam em orçamento com uma de duas mãos. Escudo continua só na Secundária.

## 3. Conjuntos (proposta)

| Conjunto | Peças | Nome | Raridades |
|---|---:|---|---|
| Flagelo | 42 por Flagelo, 252 no total (**feito em 2026-12-25**) | todas seguem "Orbe de Varkhenn" | queda: 20% Raro, 60% Épico, 19% Lendário, 1% Mítico (tabela atual da Masmorra em Ruptura) |

- As 20 armas, em todas as famílias: Espada, Montante, Adaga, Adaga de Arremesso, Chakram, Lâmina Dupla, Martelo, Marreta, Machado, Bardiche, Lança, Alabarda, Azagaia, Arco, Besta, Balestra, Cetro, Orbe, Cajado e Escudo.
- "Receita difícil" (pedido do autor): hoje, 25% por morte do Flagelo para cada participante. Proposta: 10%.
- As receitas do Flagelo fabricam Épico, Lendário e Mítico, com os custos que o GDD v1.8.0 §49.11 já define. O limite de 1 Mítico equipado continua.

## 4. Runas e Encantamentos (proposta)

Hoje os valores são arredondados de 0,25 em 0,25, e por isso raridades diferentes empatam. A proposta arredonda de 0,05 em 0,05 e acrescenta Comum e Mítico. Nenhum valor se repete em nenhum dos 6 Graus. Valores em combate:

### Runas

| Atributo | Grau | Comum | Raro | Épico | Lendário | Mítico |
|---|---|---:|---:|---:|---:|---:|
| HP e ATQ | I | 0,20% | 0,35% | 0,45% | 0,55% | 0,65% |
| HP e ATQ | VI | 0,40% | 0,60% | 0,80% | 1,00% | 1,20% |
| DEF e AGI | I | 0,35% | 0,55% | 0,80% | 1,00% | 1,20% |
| DEF e AGI | VI | 0,60% | 1,00% | 1,40% | 1,80% | 2,20% |
| PRE, CRIT e Bloqueio | I | 0,30% | 0,55% | 0,85% | 1,10% | 1,40% |
| PRE, CRIT e Bloqueio | VI | 0,50% | 1,00% | 1,50% | 2,00% | 2,50% |
| Esquiva | I | 0,10% | 0,15% | 0,20% | 0,30% | 0,35% |
| Esquiva | VI | 0,15% | 0,25% | 0,40% | 0,50% | 0,65% |

### Encantamentos

| Atributo | Grau | Comum | Raro | Épico | Lendário | Mítico |
|---|---|---:|---:|---:|---:|---:|
| HP e ATQ | I | 0,05% | 0,10% | 0,20% | 0,30% | 0,35% |
| HP e ATQ | VI | 0,10% | 0,20% | 0,35% | 0,50% | 0,65% |
| DEF e AGI | I | 0,10% | 0,20% | 0,40% | 0,55% | 0,70% |
| DEF e AGI | VI | 0,20% | 0,40% | 0,70% | 1,00% | 1,30% |
| PRE, CRIT e Bloqueio | I | 0,15% | 0,30% | 0,55% | 0,85% | 1,10% |
| PRE, CRIT e Bloqueio | VI | 0,25% | 0,50% | 1,00% | 1,50% | 2,00% |
| Esquiva | I | 0,10% | 0,15% | 0,20% | 0,30% | 0,35% |
| Esquiva | VI | 0,15% | 0,25% | 0,35% | 0,50% | 0,60% |

Custos de Rara, Épica e Lendária: os do GDD, que já prevê receita Lendária para os dois. Comum e Mítico, em proporção.

Precisão reduz a DEF do alvo: contra um alvo que corta 35% do dano, cada 1% dá 0,35% a mais. Medir em simulação, na fase 2, se ela deve render mais.

## 5. Consumíveis (proposta)

Cada Região já tem os seus, mas todos os Graus têm o mesmo efeito. O Alquimista passa a fabricar raridades melhores, com os níveis de Ofício do GDD (1, 5, 10, 16 e 26).

| Consumível | Comum | Raro | Épico | Lendário | Mítico |
|---|---:|---:|---:|---:|---:|
| Cura (HP Máximo) | 22% | 25% | 28% | 32% | 36% |
| Proteção (Barreira) | 20% | 22% | 25% | 28% | 32% |
| Vigor | 25% | 30% | 35% | 40% | 50% |
| Purificação, Antídoto, Dissipador (efeitos) e Resguardo (cargas) | 1 | não existe | 2 | não existe | 3 |

## 6. Materiais (proposta)

Hoje, nas Terras do Ocaso (174 receitas): Resíduo 148, Ferro 144, Pó de Têmpera 111, Catalisador 66, Erva 30, Couro 26, Cinza Densa 9, Núcleos 1 a 3. As outras Regiões são quase iguais.

- Couro entra no cabo das armas; Erva entra em armas mágicas, joias e Encantamentos.
- Meta: cada um dos 4 materiais básicos em pelo menos um terço das receitas da Região.
- O total de materiais de cada receita não muda, só a mistura.
- Cinza Densa e equivalentes entram em todas as receitas do Flagelo; os Núcleos de Masmorra perderam as receitas que os usavam e precisam de um uso novo.

## 7. Ordem

1. Runas e Encantamentos com 5 raridades.
2. Arma na Secundária, com simulação de combate.
3. Conjuntos dos Flagelos (peças feitas; faltam as raridades do sorteio e a chance da receita).
4. Distribuição dos materiais.
5. Consumíveis com raridade, com simulação.
