# Contratos por criatura

**Status:** APROVADA pelo Pedro em 2026-12-23 (lista, quantidades, Rastro e recompensa C) e programada no ramo `feat/contratos-criaturas`. Desligada até ir para o beta.
**Data:** 2026-12-23
**Muda:** alvo, recompensa e lugar do quadro da spec `ASTERION_CONTRATOS_CACA_DIARIA_PROPOSTA_2026-12-09.md` e a sincronização de 2026-12-10 do `SOURCE_AUTHORITY.md`. O resto continua valendo.
**Base dos números:** ramo `feat/balanceamento-geral` (commit `e7537bf3`), ainda não publicado. Se esse balanceamento mudar, os números precisam ser medidos de novo.

## 1. Como funciona para o jogador

1. Nas Terras do Ocaso, ele pega os contratos com o **Oren**. Nas outras regiões, abre o **Quadro de Contratos** da vila.
2. O quadro mostra até 6 contratos, só de criaturas que ele já pode encontrar no nível dele.
3. Ele aceita até 3 por dia, somando todas as regiões.
4. Ele usa o Desbravar nessa região e caça a criatura pedida. A tela da vitória mostra o progresso, por exemplo "Contrato: Cão Cinéreo 2/3".
5. Ao completar, a recompensa cai na hora.
6. Às 06h, o que não foi completado expira e o quadro muda.

| Região | Onde pegar |
|---|---|
| Terras do Ocaso | NPC Oren, no Refúgio do Ocaso (decisão do Pedro, 2026-12-23) |
| Vales dos Enforcados | Vigília do Vale |
| Planícies de Nareth | Posto de Nareth |
| Várzeas Carmesins | Porto da Salmoura |
| Altos Cinéreos | Abrigo do Peso |
| Confins do Véu | Último Refúgio |

**Continua igual ao que já foi decidido:** só vitória solo conta; abate antes de aceitar não conta; abandonar libera a vaga sem punição; é preciso ter o nível mínimo da região; sem Material na recompensa.

## 2. Quantidade

| Tipo de criatura | Quantas matar |
|---|---|
| Comum | 3 |
| Incomum (mais forte) | 2 |

Elites ficam fora desta primeira versão. Podem virar um contrato especial depois.

## 3. O problema da sorte, e o Rastro

Cada criatura é sorteada, então uma específica aparece pouco. Para matar 3, a média medida foi de **17 a 45 Desbravares por contrato**, e as mais raras passam de 100. Isso não é uma missão fácil.

**Solução proposta, o Rastro:** com um contrato ativo, **metade das lutas** do Desbravar naquela região traz a criatura do contrato. As outras lutas seguem o sorteio normal.

| | Sem Rastro | Com Rastro |
|---|---|---|
| Matar 3 | 17 a 45 Desbravares | cerca de 6 a 7 |
| Matar 2 | 11 a 30 Desbravares | cerca de 4 a 5 |

- Com mais de um contrato na mesma região, o Rastro sorteia entre eles.
- No começo dos Altos Cinéreos (Nv.41) há menos lutas, e o contrato de 3 leva cerca de 10 Desbravares.
- O Rastro não muda a força da criatura, a raridade nem o que ela paga.

## 4. Recompensa: aprovada a opção C

Regra no código: XP = 8% do XP do nível, com mínimo de 23; Coroas = 0,75 × C(n). O valor é fixado no nível do aceite.

Valor **por contrato**, somado ao que as criaturas já pagam. A opção A é fixa por região. Em B e C o valor segue o nível do jogador, mas para no nível máximo da região. Assim, um Nv.60 não ganha recompensa de Nv.60 caçando nas Terras do Ocaso.

- **A, como está hoje:** vale cerca de 1 luta de XP.
- **B, dobro:** vale 3 lutas de XP e 3 de Coroas.
- **C, evolução:** 8% do XP para subir de nível, nunca menos que a opção B, e 5 lutas de Coroas.

| Região (nível medido) | A: XP / Coroas | B: XP / Coroas | C: XP / Coroas |
|---|---|---|---|
| Terras do Ocaso (Nv.5) | 7 / 2 | 23 / 8 | 23 / 13 |
| Vales dos Enforcados (Nv.15) | 7 / 2 | 25 / 15 | 26 / 24 |
| Planícies de Nareth (Nv.25) | 8 / 3 | 26 / 21 | 38 / 36 |
| Várzeas Carmesins (Nv.35) | 8 / 4 | 27 / 28 | 50 / 47 |
| Altos Cinéreos (Nv.45) | 8 / 4 | 26 / 35 | 62 / 58 |
| Confins do Véu (Nv.55) | 8 / 5 | 28 / 42 | 74 / 69 |

Quanto de um nível os 3 contratos do dia dão, sem contar as lutas:

| Nível | XP para subir | A | B | C |
|---|---|---|---|---|
| 5 | 180 | 12% | 38% | 38% |
| 25 | 480 | 5% | 16% | 24% |
| 55 | 930 | 3% | 9% | 24% |

**Aprovada: C.** Subir de nível leva cerca de 24 lutas no Nv.5 e cerca de 100 no Nv.55. A opção C ajuda mais justamente onde a evolução fica lenta. Como são só 3 por dia, não dá para repetir sem parar.

**Risco:** C aumenta a entrada de Coroas no jogo. Vale acompanhar no beta antes de levar aos jogadores.

## 5. Lista de contratos

São 64 contratos. Os nomes são sugestões. O texto de cada um está em `src/asterion/domain/contracts_catalog.py`.

### Terras do Ocaso (10)

| Contrato | Criatura | Matar |
|---|---|---|
| Matilha da Estrada | Cão Cinéreo | 3 |
| Romaria Sem Fim | Peregrino Calcinado | 3 |
| Dentes no Entulho | Roedor de Escombro | 3 |
| Asas de Mau Agouro | Corvo de Fuligem | 3 |
| Teias na Cinza | Aranha de Cinza | 2 |
| Galhada Ferida | Cervo Escoriado | 3 |
| Fome Antiga | Carniçal de Fuligem | 3 |
| Luz que Queima | Mariposa de Brasa | 2 |
| A Última Ronda | Vigia Rachado | 3 |
| Guarda Sem Nome | Custódio Sem Rosto | 2 |

### Vales dos Enforcados (11)

| Contrato | Criatura | Matar |
|---|---|---|
| Uivos sob o Musgo | Lobo Musgoso | 3 |
| Vozes nos Galhos | Gralha do Vale | 3 |
| Rastro de Lodo | Lesma de Turfa | 3 |
| Raiz que Aperta | Broto Estrangulador | 3 |
| O Caminhante Preso | Peregrino Enredado | 2 |
| Fios da Mata | Aranha de Cipó | 3 |
| Chifres Atados | Cervo do Nó | 3 |
| Sede do Brejo | Sanguessuga de Turfa | 3 |
| O Tronco que Anda | Casca Errante | 2 |
| Pó Verde | Mariposa do Breu Verde | 3 |
| Sentinela de Raiz | Vigia Enraizado | 2 |

### Planícies de Nareth (11)

| Contrato | Criatura | Matar |
|---|---|---|
| Corrida ao Meridiano | Galgo do Meridiano | 3 |
| Sombra sobre os Marcos | Abutre de Marco | 3 |
| Saltos Tortos | Lebre de Marco Torto | 3 |
| Medida Errada | Aferidor Solto | 3 |
| Quem Vaga nas Valas | Errante das Valas | 2 |
| Carapaça Seca | Escaravelho de Canal | 3 |
| Galhada ao Longe | Cervo do Horizonte | 3 |
| Escamas no Capim | Serpe das Campinas | 3 |
| O Peso ao Contrário | Casco Invertido | 2 |
| Voo em Falso | Mariposa do Eixo | 3 |
| Olhos do Observatório | Vigia do Meridiano | 2 |

### Várzeas Carmesins (11)

| Contrato | Criatura | Matar |
|---|---|---|
| Latidos no Sal | Cão de Salmoura | 3 |
| Bico de Ferrugem | Garça Ferruginosa | 3 |
| Casca Rubra | Caramujo de Horto | 3 |
| Entupimento | Enguia de Tubo | 3 |
| Carga de Sangue | Portador Rubro | 2 |
| Teias no Junco | Aranha de Junco | 3 |
| Chifres Oxidados | Cervo Ferrugem | 3 |
| Boca da Várzea | Lampreia de Várzea | 3 |
| Colheita Errada | Enxerto de Horto | 2 |
| Asas de Soro | Mariposa de Soro | 3 |
| O Guarda das Galerias | Vigia Hemaris | 2 |

### Altos Cinéreos (10)

| Contrato | Criatura | Matar |
|---|---|---|
| Mensagem Interceptada | Pombo de Selo | 3 |
| Círculos na Fuligem | Abutre da Fuligem | 3 |
| Garras na Escarpa | Lobo de Escarpa | 3 |
| Couraça de Pedra | Escaravelho de Basalto | 3 |
| Marrada | Carneiro do Peso | 3 |
| Cabos Cortados | Quebra-Cabos | 3 |
| Sangue de Escória | Lagarto de Escória | 3 |
| O Que Vive na Chaminé | Morcego de Chaminé | 3 |
| Corpo de Minério | Carcaça Mineral | 2 |
| Turno Eterno | Vigia de Carga | 2 |

### Confins do Véu (11)

| Contrato | Criatura | Matar |
|---|---|---|
| Faro na Névoa | Cão de Névoa | 3 |
| Duas Sombras, Um Corpo | Gralha de Duas Sombras | 3 |
| Um Salto Além | Lebre de Dobra | 3 |
| Ponto Fixo | Caranguejo de Referência | 3 |
| Outra Vez Ele | Andarilho Repetido | 2 |
| Teia do Limiar | Aranha de Limiar | 3 |
| O Segundo Passo | Cervo de Passo Duplo | 3 |
| Sede Pálida | Sanguessuga Pálida | 3 |
| O Outro Lado do Espelho | Casca de Reflexo | 2 |
| Voo Sem Rumo | Mariposa sem Horizonte | 3 |
| Fora do Tempo | Vigia Desfasado | 2 |

## 6. Decisões do Pedro (2026-12-23)

1. Recompensa **C**.
2. Rastro aprovado: metade das lutas traz a criatura do contrato.
3. Lista e quantidades aprovadas (3 comuns, 2 incomuns).
4. Nas Terras do Ocaso, os contratos ficam com o NPC **Oren**.

## 7. Fora desta versão

- Contratos narrativos, com escolhas e possível combate: ideia guardada para o futuro.
- Contratos de Elite e contratos em grupo.
