# Itens por origem v0.2.0

Decisões do autor de 2026-12-22. Substitui a v0.1.0. O que está em "Feito" está no código; o resto ainda é proposta.

## 1. Regras decididas

1. A origem fica **dentro da descrição** do item, sem linha própria.
2. Nome de equipamento é curto: **peça + região** ("Espada do Ocaso").
3. Peça exclusiva de missão principal **nunca cai como drop**: o jogador escolhe ao terminar a missão. As missões serão refeitas antes.
4. O **Desbravar** dá todos os itens da região.
5. Arena e Guilda usam **loja com moeda própria**, sem sorteio (parte 4).

## 2. Feito: camada regional

- **252 equipamentos** (42 por região) com nome novo. Sufixos: do Ocaso, do Vale, de Nareth, das Várzeas, dos Altos, dos Confins. O código interno (`template_id`) não mudou. Item que já está com um jogador mantém o nome antigo gravado.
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

## 4. Aprovado, ainda não programado: lojas da Guilda e da Arena

Modelo aprovado pelo autor em 2026-12-22. Os números (preços, ganhos e limites) ainda precisam ser definidos no balanceamento.

Peças com a **mesma força do Épico da região**: é outro caminho, não um item mais forte. Todas vinculadas (não podem ser vendidas nem trocadas). Preços, ganhos e limites: balanceamento.

| | Loja da Guilda | Loja da Arena |
|---|---|---|
| Moeda | **Insígnia**, pessoal | **Marca**, pessoal |
| Como ganha | Contribuir com projetos da guilda; Batalha de Guilda (quem perde ganha menos) | Um pouco por partida ranqueada (quem perde ganha menos); prêmio maior no fim da temporada, pelo elo |
| O que vende | Conjunto do Estandarte, consumíveis, materiais, cosméticos | Conjunto da Vigília, consumíveis, cosméticos |
| Proteção | Limite semanal; sair da guilda não apaga a Insígnia, mas a loja só abre para membro | Limite diário de partidas que pagam; repetir o mesmo adversário não paga |

- Nomes: "Espada do Estandarte", "Elmo da Vigília" e assim por diante. O conjunto da Ruptura segue o modelo: "Espada do Véu".
- Muda a regra atual de a Batalha de Guilda só dar cosmético.

## 5. Pendências

1. Números das lojas (parte 4) e a programação delas.
2. Conjunto da Ruptura do Véu. Hoje o evento paga material das Terras do Ocaso em qualquer região.
3. Os 12 Especiais de masmorra, com nomes encurtados e efeito (lista abaixo, ainda com os nomes longos).
4. Recompensa à escolha da missão principal, depois que as missões forem refeitas.
5. Desmontagem devolve material das Terras do Ocaso para item de qualquer região.
6. Balanceamento sugere baixar as Coroas do combate do Desbravar de 0,15×C para 0,10×C, porque agora ele dá itens. Não aplicado.
## 6. Proposta: Camada especial: um Lendário por masmorra

| Masmorra | Nome proposto | Slot |
|---|---|---|
| Cripta do Ocaso | Sudário do Último Nome | Torso |
| Galerias do Vigia | Lanterna que Não Dorme | Artefato |
| Fosso das Raízes | Garra da Raiz Funda | Principal |
| Santuário do Nó Antigo | Anel do Primeiro Nó | Acessório |
| Galerias do Meridiano | Passos da Volta Eterna | Pés |
| Observatório Afundado | Olho Submerso | Cabeça |
| Enfermaria Afundada | Mãos da Cura Tardia | Mãos |
| Cisterna de Transferência | Coração de Salmoura | Artefato |
| Pedreira do Contrapeso | Queda da Montanha | Duas mãos |
| Bastilha Profunda | Portão Sem Chave | Secundária |
| Arquivo do Retorno | Página que Lembra | Acessório |
| Câmara das Contradições | Lâmina das Duas Verdades | Principal |

O efeito de cada um será proposto depois que os nomes forem aprovados. O valor fica para o balanceamento.
