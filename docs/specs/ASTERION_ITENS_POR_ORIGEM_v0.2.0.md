# Itens por origem v0.2.0

Decisões do autor de 2026-12-22 e 2026-12-23. Substitui a v0.1.0. O que está em "Feito" está no código; o resto ainda é proposta.

## 1. Regras decididas

1. A origem fica **dentro da descrição** do item, sem linha própria.
2. Nome de equipamento é curto: **peça + região** ("Espada do Ocaso").
3. Peça exclusiva de missão principal **nunca cai como drop**: o jogador escolhe ao terminar a missão. As missões serão refeitas antes.
4. O **Desbravar** dá todos os itens da região.
5. Arena e Guilda usam **loja com moeda própria**, sem sorteio (parte 4).

## 2. Feito: camada regional

- **252 equipamentos** (42 por região) com nome novo. Sufixos: do Ocaso, do Vale, de Nareth, das Várzeas, dos Altos, dos Confins. O código interno (`template_id`) não mudou. Os itens que os jogadores já têm também mudam de nome (migration `20261223_0082`, autorizada pelo autor em 2026-12-23): Inventário, Armazém, Pendências, entregas retidas, Mercado e Trocas. Só o nome muda. Históricos antigos ficam como estavam.
- **756 receitas**: Comum, Raro e Épico de cada equipamento (spec Receitas Regionais v1.0.0). As 31 famílias genéricas antigas, como "Arma do Caminhante", deixam de ser fabricadas; os códigos delas continuam existindo.
- **Altos e Confins**: 16 Runas, 16 Encantamentos e 12 consumíveis, com receita.
- **Runa certa por região** na Caçada, no Desbravar e na Masmorra (antes, sempre do Ocaso na Caçada).
- **Filtro** por região e raridade na lista de Receitas; por região em Serviços.

## 3. Feito: chances de drop (Caçada e combate do Desbravar)

| Inimigo | Equipamento | Runa | Poção de Cura | Pó de Têmpera | Catalisador |
|---|---|---|---|---|---|
| Comum | 8% | 0,5% | 5% | não | não |
| Incomum | 14% | 1,5% | 8% | 5% | não |
| Elite | 35% | 5% | 25% | 40% | sempre |

- Equipamento, Runa, Pó e Catalisador: as chances que a Caçada já usava. Poção: Escala nova v1.0.0 §2.10 (Chefe: 60%).
- Vigor insuficiente corta a chance pela metade, como na Caçada.
- Vales, Nareth, Várzeas e Altos passam a dar também o material da criatura no combate do Desbravar: 1 unidade, com 20% de chance de mais uma (regra das Terras do Ocaso).

## 4. Feito: lojas da Guilda e da Arena

Modelo aprovado pelo autor em 2026-12-22. Código em `domain/conquest_shop.py`, `application/conquest_shop.py` e `bot/conquest_shop_*.py`. Os números, aprovados pelo autor em 2026-12-23, ficam todos em `NUMBERS`.

Peças com a **mesma força do Épico da região**: é outro caminho, não um item mais forte. Todas vinculadas (não podem ser vendidas nem trocadas).

| | Loja da Guilda | Loja da Arena |
|---|---|---|
| Moeda | **Insígnia**, pessoal | **Marca**, pessoal |
| Como ganha | Contribuir com projetos da guilda; Batalha de Guilda (quem perde ganha menos) | Um pouco por partida ranqueada (quem perde ganha menos); prêmio maior no fim da temporada, pelo elo |
| O que vende | Conjunto do Estandarte e consumíveis da região (materiais e cosméticos: depois) | Conjunto da Vigília e consumíveis da região (cosméticos: depois) |
| Proteção | Limite semanal; sair da guilda não apaga a Insígnia, mas a loja só abre para membro | Limite diário de partidas que pagam; repetir o mesmo adversário não paga |

- Nomes: "Espada do Estandarte", "Elmo da Vigília" e assim por diante. O conjunto da Ruptura segue o modelo: "Espada do Véu".
- Muda a regra atual de a Batalha de Guilda só dar cosmético.

Meta: conjunto completo (240 moedas) em cerca de 8 semanas em cada loja; mínimo de 4, pelo limite de compra.

| Preço, igual nas duas lojas | Moedas |
|---|---|
| Secundária, Cabeça, Mãos, Pés | 20 |
| Principal, Torso, Acessório, Artefato | 40 |
| Duas mãos | 60 |
| Cura, Purificação, Antídoto | 2 |
| Proteção / Dissipador / Resguardo / Vigor | 3 / 4 / 5 / 8 |

- Limite de compra: 2 peças por semana em cada loja.
- **Guilda:** 10 Coroas doadas = 1 Insígnia; Batalha 10 / 7 / 5 (vitória, empate, derrota); no Trio, metade em cada luta (soma das duas arredondada para cima); até 30 por semana.
- **Arena:** 3 / 2 / 1 Marcas; 3 partidas pagas por dia. Quem perde por inatividade não ganha Marca.
- **Fim da temporada** (III / II / I): Brasa 10/12/14, Chama 16/18/20, Forjado 24/27/30, Ascendente 34/38/42, Arauto 46/50/54, Regente 60. Exige também 5 adversários diferentes.
- **Aprimorar:** o botão da Obra desconta da Tesouraria o que as doações ainda não cobriram. Isso não rende Insígnia.
- **Doar Coroas:** botão na tela da Obra, com a carteira de quem doa. Só cobra o que falta.

## 5. Feito: conjunto da Ruptura do Véu

42 peças "do Véu", Épicas e vinculadas, entregues na liquidação da Ruptura a quem cumpriu o evento. Chance: 15%.

A Ruptura paga pelo nível de cada participante: 0,40×C(nível) Coroas, 8% do XP do nível, 2 materiais básicos e 1 Pó da região daquele nível.

## 6. Feito: um Lendário por masmorra

Todo Lendário sorteado em uma masmorra é o dela, sempre na mesma posição. O tipo de arma ou de armadura varia entre os da região.

| Masmorra | Lendário | Posição | Efeito em combate |
|---|---|---|---|
| Cripta do Ocaso | Sudário Final | Torso | Na 1ª vez com 30% de HP ou menos: Barreira de 5% do HP por 2 turnos |
| Galerias do Vigia | Lanterna Insone | Artefato | +6% de Precisão nos 3 primeiros turnos |
| Fosso das Raízes | Garra Funda | Principal | +12% de dano em alvo com qualquer efeito negativo (antes, só com dano contínuo) |
| Santuário do Nó Antigo | Primeiro Nó | Acessório | Os 2 primeiros efeitos negativos duram 2 turnos a menos, mínimo 1 (no PvP, só o 1º, como antes) |
| Galerias do Meridiano | Passos Eternos | Pés | +1% de Esquiva por turno, até 6% |
| Observatório Afundado | Olho Submerso | Cabeça | +5% de Crítico em alvo acima de 70% do HP |
| Enfermaria Afundada | Mãos Tardias | Mãos | Depois de Defender, o próximo golpe causa +25% |
| Cisterna de Transferência | Coração Salgado | Artefato | Cura 3% do HP no turno em que alguém sangra, até 5 vezes por luta |
| Pedreira do Contrapeso | Queda Funda | Duas mãos | +8% de dano em alvo com 35% do HP ou menos |
| Bastilha Profunda | Portão Mudo | Secundária | O 1º golpe recebido causa 15% a menos |
| Arquivo do Retorno | Página Viva | Acessório | 1 vez por luta, o golpe fatal deixa 1 de HP (não vale no PvP) |
| Câmara das Contradições | Duas Verdades | Principal | 10% de chance de repetir o golpe com 25% do dano |

Atributos de um Lendário comum, mais o efeito acima (`domain/legendary_effects.py`). Os efeitos não valem no Flagelo nem na Ruptura do Véu, que usam cálculo próprio. O item de Chefe aparece como "Troféu de Chefe" e não tem efeito especial.

## 7. Feito: desmontagem e Desbravar

- Desmontar devolve material da região do item; Pó e Catalisador seguem o Grau. Peças de loja e do Véu usam a região do próprio nível.
- Aprimorar passa a gastar o Pó que a região realmente dá (antes, dos Graus II a IV, pedia um código que só a desmontagem entregava). O Pó antigo continua valendo e é gasto primeiro.
- Catalisador de Juramento e de desmontagem, nos Graus II a IV, sai com o código que as receitas pedem. O Catalisador e o Pó antigos continuam valendo nas receitas.
- Combate do Desbravar: 0,10×C(nível) Coroas.

## 8. Pendências

1. Recompensa à escolha da missão principal, depois que as missões forem refeitas. **Feito em 2026-12-28:** ver a sincronização dessa data em `SOURCE_AUTHORITY.md`.
2. Sudário Final (Barreira de 10% para 5%) e Duas Verdades (chance de 20% para 10%) foram enfraquecidos pelo autor em 2026-12-23. Em espelho no Nv. 35: 64% e 61% de vitória no PvP, contra 53% sem efeito (com o balanceamento geral). Observar no beta.
