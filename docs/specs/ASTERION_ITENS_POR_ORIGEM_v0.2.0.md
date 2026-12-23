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

## 4. Feito, fechado até ter números: lojas da Guilda e da Arena

Modelo aprovado pelo autor em 2026-12-22. Código em `domain/conquest_shop.py`, `application/conquest_shop.py` e `bot/conquest_shop_*.py`. Os números ficam todos em `NUMBERS`; enquanto um obrigatório estiver vazio, a loja não aparece, não paga e não vende. Pedido ao balanceamento: `PROMPT_BALANCEAMENTO_ITENS.md`.

Peças com a **mesma força do Épico da região**: é outro caminho, não um item mais forte. Todas vinculadas (não podem ser vendidas nem trocadas). Preços, ganhos e limites: balanceamento.

| | Loja da Guilda | Loja da Arena |
|---|---|---|
| Moeda | **Insígnia**, pessoal | **Marca**, pessoal |
| Como ganha | Contribuir com projetos da guilda; Batalha de Guilda (quem perde ganha menos) | Um pouco por partida ranqueada (quem perde ganha menos); prêmio maior no fim da temporada, pelo elo |
| O que vende | Conjunto do Estandarte e consumíveis da região (materiais e cosméticos: depois) | Conjunto da Vigília e consumíveis da região (cosméticos: depois) |
| Proteção | Limite semanal; sair da guilda não apaga a Insígnia, mas a loja só abre para membro | Limite diário de partidas que pagam; repetir o mesmo adversário não paga |

- Nomes: "Espada do Estandarte", "Elmo da Vigília" e assim por diante. O conjunto da Ruptura segue o modelo: "Espada do Véu".
- Muda a regra atual de a Batalha de Guilda só dar cosmético.

## 5. Feito: conjunto da Ruptura do Véu

42 peças "do Véu", Épicas e vinculadas, entregues na liquidação da Ruptura a quem cumpriu o evento. A chance (`veu_equipment_chance`) espera o balanceamento; sem ela, a peça não cai.

## 6. Feito: um Lendário por masmorra

Todo Lendário sorteado em uma masmorra é o dela, sempre na mesma posição. O tipo de arma ou de armadura varia entre os da região.

| Masmorra | Lendário | Posição |
|---|---|---|
| Cripta do Ocaso | Sudário Final | Torso |
| Galerias do Vigia | Lanterna Insone | Artefato |
| Fosso das Raízes | Garra Funda | Principal |
| Santuário do Nó Antigo | Primeiro Nó | Acessório |
| Galerias do Meridiano | Passos Eternos | Pés |
| Observatório Afundado | Olho Submerso | Cabeça |
| Enfermaria Afundada | Mãos Tardias | Mãos |
| Cisterna de Transferência | Coração Salgado | Artefato |
| Pedreira do Contrapeso | Queda Funda | Duas mãos |
| Bastilha Profunda | Portão Mudo | Secundária |
| Arquivo do Retorno | Página Viva | Acessório |
| Câmara das Contradições | Duas Verdades | Principal |

Atributos de um Lendário comum. O efeito especial em combate **não existe ainda**, e a tela não promete número. O Especial de Chefe passa a aparecer como "Troféu de Chefe".

## 7. Pendências

1. Números das lojas e da peça do Véu; efeito dos 12 Lendários e do Especial de Chefe (balanceamento).
2. Recompensa da Ruptura por nível ou região (hoje, nível de referência 30 para todos).
3. Recompensa à escolha da missão principal, depois que as missões forem refeitas.
4. Desmontagem devolve material das Terras do Ocaso para item de qualquer região.
5. Balanceamento sugere baixar as Coroas do combate do Desbravar de 0,15×C para 0,10×C. Não aplicado.
