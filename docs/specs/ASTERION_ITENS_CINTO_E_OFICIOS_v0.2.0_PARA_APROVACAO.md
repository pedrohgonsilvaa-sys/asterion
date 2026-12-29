# Itens, cinto de frascos e Ofícios v0.2.0 (PARA APROVAÇÃO)

Escrito em 2026-12-28, sobre a `main` a46d82de. **Aprovada inteira pelo autor em 2026-12-28.** Programadas: etapas 1, 2 e 3 (§10); custos das etapas 2 e 3 em `docs/DECISIONS.md`.

- **[Decidido]**: o autor já escolheu.
- **[Proposta]**: número ou regra sugerida. Só vale depois do OK e pode mudar na simulação.
- **[Atual]**: já existe no jogo.

## 1. Cinto de frascos

1. **[Decidido]** O cinto começa com 3 espaços e vai até 10. Cada espaço leva 1 frasco.
2. **[Decidido]** O jogador escolhe livremente o que leva. Pode levar 10 de cura.
3. **[Decidido]** O cinto é enchido com o que está na bolsa. Usou, gastou.
4. **[Decidido]** Acaba o limite de 3 usos por luta e o de 6 na Masmorra. Fora do PvP, o limite é o cinto.
5. **[Atual]** Usar um frasco gasta o turno, e não dá para usar em dois turnos seguidos. Continua assim.
6. **[Proposta]** Nada é convertido: as poções atuais dos jogadores continuam valendo. A pilha na bolsa continua em até 99.

### Reposição automática

- **[Decidido]** O jogador não precisa encher o cinto à mão toda vez.
- **[Proposta]** Ele monta o cinto uma vez (exemplo: 6 Cura, 2 Barreira, 2 Óleo) e o jogo guarda essa montagem.
- **[Proposta]** O cinto é reposto com o que há na bolsa **quando a luta termina** e **quando descansa**. Nunca durante a luta, senão o limite seria a bolsa inteira.
- **[Proposta]** Na Masmorra, também repõe entre uma luta e outra. No Flagelo, repõe depois de uma derrota.
- **[Proposta]** Se faltar item, o espaço fica vazio e a tela avisa: "Faltam 4 Poções de Cura". O jogo não troca por outro frasco sozinho.
- Exemplo: 10 de cura no cinto e 20 na bolsa. Usou as 10, a luta acabou: o cinto volta a 10 e a bolsa fica com 10.

### Aumento do cinto [Proposta]

O item se chama Frasco Reforçado. O Alquimista fabrica, e qualquer jogador pode comprar e usar. Cada um abre um espaço, na ordem.

| Espaço | Nível do personagem | Ofício do Alquimista | Também na loja NPC |
|---:|---:|---:|---|
| 4º | 5 | 1 | sim |
| 5º | 11 | 3 | sim |
| 6º | 21 | 6 | não |
| 7º | 31 | 9 | não |
| 8º | 41 | 12 | não |
| 9º | 51 | 18 | não |
| 10º | 60 | 25 | não |

Os dois primeiros ficam também na loja porque o jogo tem poucos jogadores, e o iniciante pode não achar um Alquimista.

### Cinto de Vigor

- **[Decidido]** A Poção de Vigor tem um cinto próprio, que aumenta quantas podem ser usadas por dia.
- **[Atual]** Cada uma devolve 25% do Vigor máximo, só abaixo de 50% do Vigor, 1 por dia.
- **[Decidido]** Começa em 1 por dia e vai até 10. Dez devolvem duas barras e meia de Vigor por dia. O autor aceita, porque a caçada automática saiu do jogo e esse Vigor precisa ser gasto lutando à mão.
- **[Proposta]** O aumento é o Odre de Vigor, feito pelo Alquimista e vendável. Cada um libera mais 1 poção por dia, na ordem:

| Poções por dia | Nível do personagem | Ofício do Alquimista |
|---:|---:|---:|
| 2 | 10 | 3 |
| 3 | 15 | 5 |
| 4 | 20 | 7 |
| 5 | 25 | 9 |
| 6 | 30 | 12 |
| 7 | 35 | 15 |
| 8 | 40 | 18 |
| 9 | 50 | 22 |
| 10 | 60 | 25 |

- Descansar não devolve Vigor. O uso continua manual.

## 2. Consumíveis

### Básicos: a Região passa a fazer diferença [Proposta]

Para usar um frasco, o personagem precisa do nível em que a Região começa (1, 11, 21, 31, 41, 51).

| Frasco | Hoje | R1 | R2 | R3 | R4 | R5 | R6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Cura (HP Máximo) | 22% | 22% | 24% | 26% | 28% | 30% | 32% |
| Proteção (Barreira, 2 turnos) | 20% | não há | 22% | 24% | 26% | 28% | 30% |
| Antídoto e Purificação (cura junto) | 10% | 10% | 11% | 12% | 13% | 14% | 15% |
| Dissipador (efeitos removidos) | 1 | não há | 1 | 1 | 2 | 2 | 2 |
| Resguardo (cargas) | 1 | não há | não há | 1 | 1 | 2 | 2 |

### Misturas, só do Alquimista [Proposta]

Os valores crescem em passos iguais da R1 à R6. Só uma mistura de ataque ou defesa fica ativa por vez: a nova substitui a antiga.

| Mistura | Efeito na R1 | Efeito na R6 | Raridade | Ofício |
|---|---|---|---|---:|
| Sangue e Pedra | 13% de cura + 12% de Barreira | 19% + 18% | Raro | 5 |
| Orvalho | cura 10% por turno, 3 turnos | 14% por turno | Raro | 5 |
| Guerra | +10% ATQ e DEF, 3 turnos | +15% | Épico | 12 |
| Pureza | remove 1 efeito negativo e impede esse tipo por 3 turnos | igual | Épico | 12 |
| Fúria | +20% ATQ e -15% DEF, 3 turnos | +30% e -15% | Lendário | 22 |
| Último Fôlego | cura 35%, só abaixo de 30% do HP | 45% | Mítico | 28 |

### Óleos e arremessáveis, só do Alquimista [Proposta]

Usam o sangramento, o veneno e a queimadura que já existem no combate, com os acúmulos máximos atuais (3, 3 e 2).

| Item | Efeito | Raridade | Ofício |
|---|---|---|---:|
| Óleo de Sangria, de Peçonha ou de Brasa | seus próximos 3 golpes aplicam 1 acúmulo | Raro | 7 |
| Frasco de Sangria, de Peçonha ou de Brasa | 50% do ATQ em dano + 2 acúmulos | Raro | 7 |
| Quebra-Guarda | alvo perde 15% da DEF por 3 turnos | Épico | 12 |
| Cinza Cegante | alvo perde 12% do ATQ por 3 turnos | Épico | 12 |

Contra Chefes, Quebra-Guarda e Cinza Cegante valem metade.

Isto cumpre a decisão de 2026-12-25 de ter consumíveis até Mítico: cada raridade é um tipo de item, e não o mesmo frasco com cinco valores.

### Loja NPC [Proposta]

Vende só Cura, Antídoto e Purificação, com os limites diários atuais (5, 3 e 3), e os dois primeiros Frascos Reforçados. O resto vem do Alquimista ou de drops.

## 3. PvP

1. **[Decidido]** Consumíveis liberados, com limite.
2. **[Decidido]** Usou, gastou, também na Arena.
3. **[Decidido]** No máximo **3 frascos por luta**, e só **1 que cura**. As lutas duram 8 a 9 rodadas, então 3 já muda a estratégia sem dar vitória a quem tem mais Coroas.
4. **[Proposta]** Contam como cura: Cura, Sangue e Pedra, Orvalho, Último Fôlego, Antídoto e Purificação.
5. **[Atual]** Cura e Barreira entre jogadores valem 50%. Vale também para os frascos.

## 4. Raridade

### Elevar a raridade [Proposta]

- Raro para Épico, e Épico para Lendário. Mítico só por drop ou receita do Flagelo.
- **Custo:** o custo inteiro de fabricar a peça na raridade de destino, mais 1 Núcleo de Masmorra por ponto de custo da peça (arma de uma mão 2, duas mãos 3, elmo 1).
- Sempre dá certo. A peça mantém aprimoramento, Runas, Encantamento e atributos, e ganha 1 atributo secundário.
- Exige o Ofício que fabrica aquele tipo de peça, no nível da tabela abaixo.

### Nível de Ofício por raridade [Proposta]

| Raridade | Hoje | Novo | PXP (experiência do Ofício) total até lá |
|---|---:|---:|---:|
| Raro | 5 | 5 | 76 |
| Épico | 10 | 12 | 498 |
| Lendário | 16 | 22 | 2.333 |
| Mítico | 26 | 28 | 4.498 |
| Mestria | não existe | 30 | 5.445 |

O secundário para no 15, então faz até Épico. Lendário e Mítico são só de quem escolheu o Ofício como principal.

Exemplo de elevação: arma de uma mão de Nareth, Nv. 30, de Raro para Épico: 14 Bronze de Marco, 6 Pó de Eixo, 4 Catalisadores III, 12 Pó de Têmpera III, 55 Coroas e 2 Núcleos. Fabricar direto custa o mesmo, sem os Núcleos e sem a peça Rara.

### Receita Lendária de Região [Proposta]

- Cada receita ensina 1 peça de 1 Região. Ofício 22, com os custos de Lendário que já valem no Flagelo, sem o Fragmento do Flagelo.
- **Onde cai:** na Masmorra, pela chance de receita que já existe (8%), e nos Chefes de Região, 2%.
- Pode ser vendida entre jogadores.

### Passivas de equipamento

- **[Decidido]** Os itens ganham passivas variadas, para criar builds, e não só nas armas.
- **[Proposta]** Quem define a build são o **Acessório** e o **Artefato**: têm passiva já no Épico, e as mais fortes. Armas e armaduras só têm no Lendário e no Mítico, com efeitos mais simples.
- **[Proposta]** Cada peça tem 1 passiva, sorteada da lista do seu tipo. A mesma passiva em duas peças não soma: vale a maior.
- **[Proposta]** Peças que já existem recebem a sua uma vez só. O Troféu de Chefe também.
- **[Proposta]** No PvP valem metade. As que não têm metade não valem lá.
- Os tetos atuais continuam (exemplo: Bloqueio até 30%). O limite de 1 Mítico equipado também.
- Não achei nos documentos em texto do projeto a regra antiga de efeitos só em Artefatos e Acessórios. Esta divisão segue a ideia que o autor lembrou.

**Armas**

| Passiva | Lendário | Mítico |
|---|---:|---:|
| Sangria, Peçonha ou Brasa: chance de 1 acúmulo por golpe | 12% | 18% |
| Algoz: dano em alvo com efeito negativo | +6% | +9% |
| Executor: dano em alvo abaixo de 30% do HP | +8% | +12% |
| Sede: parte do dano que vira vida | 3% | 4,5% |
| Fio Preciso: chance de crítico | +3% | +4,5% |

**Armaduras**

| Passiva | Lendário | Mítico |
|---|---:|---:|
| Passo Leve: Esquiva | +1,5% | +2,25% |
| Guarda Alta: Bloqueio | +3% | +4,5% |
| Muralha: Barreira no começo da luta | 6% do HP | 9% do HP |
| Espinhos: devolve parte do dano recebido | 5% | 7,5% |
| Couro Grosso: menos dano de sangramento, veneno e queimadura | 15% | 22% |
| Vigor da Carne: cura recebida | +6% | +9% |

**Acessórios (atacar e reagir)**

| Passiva | Épico | Lendário | Mítico |
|---|---:|---:|---:|
| Ímpeto: ATQ por 2 turnos depois de um crítico | +4% | +6% | +9% |
| Contragolpe: próximo golpe depois de esquivar | +10% | +15% | +22% |
| Revide: próximo golpe depois de bloquear | +10% | +15% | +22% |
| Carniceiro: dano por efeito negativo diferente no alvo | +2% | +3% | +4,5% |
| Primeiro Sangue: primeiro golpe da luta | +20% | +30% | +45% |
| Mão do Alquimista: dano de óleos e arremessáveis | +10% | +15% | +22% |

**Artefatos (sobreviver e apoiar)**

| Passiva | Épico | Lendário | Mítico |
|---|---:|---:|---:|
| Último Suspiro: 1 vez por luta, fica com 1 de HP e ganha Barreira (não vale no PvP) | 5% | 8% | 12% |
| Cálice: cura dos frascos | +8% | +12% | +18% |
| Vínculo: parte da sua cura vai para o aliado mais ferido | 10% | 15% | 22% |
| Pele de Cinza: menos dano recebido abaixo de 40% do HP | 4% | 6% | 9% |
| Eco: chance de uma Arte não entrar em recarga | 6% | 9% | 13% |
| Véu Partido: Barreira ao sofrer o primeiro efeito negativo | 5% | 8% | 12% |

**Exemplos de build**

- **Sangramento:** Sangria, Carniceiro, set da Vigília e Óleo de Sangria.
- **Esquiva:** Passo Leve, Contragolpe e Último Suspiro.
- **Muralha:** Guarda Alta, Revide, Espinhos e Pele de Cinza.
- **Alquimista de guerra:** Mão do Alquimista, Cálice e arremessáveis.
- **Apoio:** Vínculo, Vigor da Carne e set do Estandarte.

## 5. Sets especiais

**[Atual]** Os sets do Estandarte, da Vigília e do Véu têm 42 peças Épicas cada, sem bônus. Nas lojas da Guilda e da Arena dá para comprar 2 peças por semana.

**[Decidido]** Os sets especiais ganham bônus por peças. Os efeitos abaixo são **[Proposta]**:

| Set | 2 peças | 4 peças |
|---|---|---|
| Estandarte (Guilda) | +5% de cura e Barreira recebidas | o grupo começa a luta com Barreira de 6% do HP; não acumula entre jogadores |
| Vigília (Arena) | 10% de chance de aplicar Sangramento por golpe | depois de esquivar ou bloquear, o próximo golpe causa +15% |
| Véu (Ruptura) | +5% de dano em alvo com efeito negativo | ignora o primeiro efeito negativo da luta |

- Valem em todo o jogo, e pela metade no PvP. "Ignora o primeiro efeito" não tem metade, então não vale no PvP.
- Dá para usar 4 peças de um set e 2 de outro. Arma de duas mãos conta como 1 peça.
- Flagelo e Ruptura usam cálculo de combate próprio, então os efeitos precisam ser programados neles também.

## 6. Ofícios

**[Atual]** O Ofício principal vai até o nível 30 e o secundário até o 15. Alquimista e Artífice não têm receita acima do 15, então compensa deixá-los como secundários.

### O que cada um faz [Proposta]

| Ofício | Só ele faz |
|---|---|
| Ferreiro | armas, armaduras Média e Pesada, e elevar a raridade delas |
| Curteiro | Veste e armadura Leve, e elevar a raridade delas |
| Joalheiro | joias, e elevar a raridade delas |
| Artífice | Runas e Encantamentos |
| Alquimista | misturas, óleos, arremessáveis, Frasco Reforçado e Odre de Vigor |

### Do nível 16 ao 30 [Proposta]

**[Decidido]** Todo Ofício precisa ter motivo para chegar ao 30, com algo muito bom no final.

| Nível | O que todos ganham | Extra do Alquimista |
|---:|---|---|
| 16 | fabrica o componente que outro Ofício compra | |
| 18 | 10% de chance de não gastar os materiais básicos | 9º espaço do cinto e 8ª Poção de Vigor |
| 20 | taxa de fabricação em Coroas 10% menor | |
| 22 | itens Lendários | Fúria e 9ª Poção de Vigor |
| 25 | assinatura: o item mostra "Feito por" e o nome do jogador | 10º espaço do cinto e 10ª Poção de Vigor |
| 28 | itens Míticos (equipamento, só com receita do Flagelo) | Último Fôlego |
| 30 | **Mestria**, diferente em cada Ofício | |

| Ofício | Mestria do nível 30 |
|---|---|
| Ferreiro | ao fabricar arma ou armadura Lendária ou Mítica, o jogo sorteia 3 passivas e ele escolhe 1 |
| Curteiro | o mesmo, nas armaduras dele |
| Joalheiro | o mesmo, nos Acessórios e Artefatos, a partir do Épico |
| Artífice | Runa Dupla: Runa Mítica com um segundo atributo, à escolha, com metade do valor |
| Alquimista | Grande Mistura: junta 2 misturas em 1 frasco, cada uma com 75% da força. Máximo de 1 no cinto |

Tudo o que a Mestria faz pode ser vendido. Assim ela rende Coroas e fama ao artesão, sem deixá-lo mais forte que os outros em combate.

Runas e Encantamentos Lendários e Míticos usam os valores já propostos em `ASTERION_ITENS_CONJUNTOS_E_RARIDADES_v0.1.0_PARA_APROVACAO.md` §4, com os níveis de Ofício desta proposta.

### Tudo pode ser vendido

- **[Decidido]** O que um Ofício fabrica pode ser usado ou vendido.
- **[Atual]** Consumíveis já podem ser vendidos. Mas o Núcleo de Masmorra e o Fragmento do Flagelo são vinculados (presos ao personagem) e passam isso para a peça. Resultado: hoje **todo Lendário e Mítico fabricado sai preso**.
- **[Proposta]** O item fabricado sai sempre livre para venda, mesmo com material vinculado. O material continua preso.
- **[Proposta]** Exceções: elevar a raridade de uma peça vinculada a mantém vinculada, e as peças das lojas da Guilda e da Arena continuam vinculadas, porque são prêmio de participação.

### Um precisa do outro [Decidido, com números propostos]

Cada Ofício faz um componente que pode ser vendido. Ele só é pedido em receitas de Ofício 18 ou mais, para não travar iniciantes.

| Componente | Feito por | Usado por |
|---|---|---|
| Liga Temperada | Ferreiro | Joalheiro |
| Tira Curtida | Curteiro | Ferreiro |
| Vidro Lapidado | Joalheiro | Alquimista |
| Selo Rúnico | Artífice | Curteiro |
| Banho Alquímico | Alquimista | Artífice |

Cada receita pede 1 componente. Assim, os cinco Ofícios têm sempre um comprador.

## 7. Drops novos [Decidido, com chances propostas]

| Fonte | Item | Chance |
|---|---|---:|
| Elite | 1 óleo ou arremessável Raro da Região | 10% |
| Chefe | 1 mistura Rara ou Épica da Região | 20% |
| Chefe de Região | Receita Lendária da Região | 2% |

As chances atuais de equipamento e de Poção de Cura não mudam.

## 8. Nível do item em todas as telas

- **[Decidido]** Todo item que exige nível mostra esse nível, no padrão do Inventário: "📈 Nível".
- **[Atual]** A ficha do equipamento já mostra. Os consumíveis passam a exigir nível nesta proposta, então precisam mostrar também.
- **[Proposta]** Conferir uma a uma: Inventário, Armazém, cinto, lojas (NPC, Guilda, Arena), Mercado, Loja Pessoal, Ofícios, Receitas, Frasco Reforçado, Odre de Vigor, drops e recompensas. Vale para as listas e para a ficha do item.
- **[Proposta]** Se o personagem ainda não tem o nível, a tela diz "Requer nível 21".

## 9. Riscos para simular

1. **Chefes mais fáceis:** 10 frascos de 32% somam mais de 3 barras de vida. O limite antigo era 3 usos.
2. **Masmorra:** repor o cinto entre as lutas pode tirar o desafio de administrar a vida.
3. **Soma de bônus:** passivas, set, mistura e óleo na mesma build.
4. **Economia:** sem limite de uso, o jogador gasta mais. Hoje o preço já segura mais do que o limite diário.
5. **Vigor:** quanto 10 poções por dia aceleram o nível, e se o preço delas segura o uso.
6. **Lutas de PvP longas:** hoje duram 8 a 9 rodadas.
7. **Tempo até o Ofício 30** para um jogador ativo.

## 10. Ordem de programação

Um PR (pacote de mudanças) por etapa. Todas esperam o OK do autor antes de ir ao bot de testes e à `main`.

1. Cinto, reposição automática, valores por Região, PvP e nível nas telas.
2. Misturas, óleos, arremessáveis, Frasco Reforçado e Odre de Vigor.
3. Ofícios até o 30, componentes, venda livre, Runas e Encantamentos.
4. Elevar raridade, receita Lendária e passivas.
5. Bônus dos sets e drops novos.
6. **[Decidido]** Entrega do prompt para o balanceamento geral, em conversa nova.

Cada etapa mede os Chefes antes e depois. Se uma delas deixar um Chefe fácil demais, o ajuste mínimo entra junto, e o ajuste fino fica para a etapa 6.

## 11. O que muda nos documentos

Depois da aprovação, registrar em `SOURCE_AUTHORITY.md` e `docs/DECISIONS.md` o que esta proposta substitui:

- limite de 3 consumíveis por luta no Flagelo, na Ruptura, no Juramento, na Expedição, nas Provações de Classe (também no `CLAUDE.md`) e nos encontros comuns, e o de 6 na Masmorra;
- proibição de consumíveis no PvP;
- 1 Poção de Vigor por dia (GDD v1.8.0 §17);
- níveis de Ofício 10, 16 e 26 para Épico, Lendário e Mítico (GDD §49);
- item fabricado com material vinculado sai vinculado;
- Poção de Cura fixa em 22% (GDD v1.8.0, linha 4133).

## 12. Decisões do autor em 2026-12-28

- Vigor: até 10 poções por dia.
- PvP: 3 frascos por luta, sendo só 1 de cura.
- Concordou com o resto da proposta. Falta só a releitura final deste documento.
