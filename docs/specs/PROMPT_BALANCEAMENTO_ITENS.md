# Prompt para o chat do balanceamento: itens, lojas e recompensas

Copie tudo abaixo desta linha.

---

Preciso que você defina os números dos itens novos do Asterion. A programação já está pronta no ramo `feat/itens-por-origem` (pasta `C:\dev\asterion\.worktrees\itens-por-origem`). Leia primeiro `docs/specs/ASTERION_ITENS_POR_ORIGEM_v0.2.0.md`.

**Como trabalhar:** proponha os valores com a conta que justifica cada um, em português simples, e espere a minha aprovação. Depois de aprovado, preencha no código. Não mude as regras já decididas (listadas abaixo).

## Regras que já decidi
- Loja da Guilda usa **Insígnias**; loja da Arena usa **Marcas**. São moedas pessoais, separadas.
- As peças das lojas são Épicas, vinculadas, no nível do personagem, com a mesma força do Épico da região. São outro caminho, não um item mais forte.
- Quem perde também ganha moeda, só que menos.
- Guilda: limite de ganho por semana. Só membro compra. Doar com a Tesouraria não rende Insígnia.
- Arena: limite de partidas pagas por dia. O mesmo adversário só paga uma vez por dia. Há um prêmio no fim da temporada, pelo elo.

## Parte 1: lojas e Ruptura do Véu (libera o que está pronto e fechado)

Preencha `NUMBERS` em `src/asterion/domain/conquest_shop.py`. Enquanto faltar um valor obrigatório de uma loja, ela fica escondida e não paga nada. Os preços de consumível são opcionais.

| Campo | O que definir |
|---|---|
| `crowns_per_insignia` | Quantas Coroas doadas às Obras valem 1 Insígnia |
| `battle_insignias` | Insígnias por Batalha de Guilda: `win`, `draw`, `loss` |
| `guild_weekly_cap` | Máximo de Insígnias ganhas por semana |
| `match_marks` | Marcas por partida ranqueada: `win`, `draw`, `loss` |
| `arena_daily_paid_matches` | Quantas partidas pagam por dia |
| `season_marks` | Marcas no fim da temporada, uma chave por elo: Brasa III, II, I; Chama III, II, I; Forjado III, II, I; Ascendente III, II, I; Arauto III, II, I; Regente. A premiação exige um mínimo de partidas (`elo_reward_tier`, em `domain/chronicle.py`) |
| `equipment_prices` | Por loja (`guild`, `arena`), o preço de cada posição: Principal, 2H, Secundária, Cabeça, Torso, Mãos, Pés, Acessório, Artefato |
| `consumable_prices` | Por loja, o preço por família: healing, purification, antidote, vigor, protection, dispeller, warding. Família sem preço não é vendida |
| `equipment_weekly_limit` | Por loja, quantas peças o jogador compra por semana |
| `veu_equipment_chance` | Chance (%, de 1 a 100) de o participante que cumpriu a Ruptura do Véu receber 1 peça Épica do conjunto do Véu |

Responda também: em quantas semanas um jogador ativo deve completar o conjunto, em cada loja? Use isso para calibrar.

## Parte 2: Lendários (precisa de regra nova, além de número)
Cada uma das 12 masmorras tem um Lendário com nome próprio (`DUNGEON_LEGENDARIES`, em `src/asterion/domain/equipment_special.py`). Hoje ele tem só os atributos de um Lendário comum: não achei nenhum efeito especial sendo aplicado em combate. O mesmo vale para o Especial de Chefe.
- Proponha um efeito e um valor para cada um dos 12, combinando com o nome e a posição.
- Proponha o efeito do Especial de Chefe, ou recomende retirar o termo "Especial" dele.
- Não programe os efeitos antes da minha aprovação.

## Parte 3: revisar números que já estão no código
1. **Ruptura do Véu:** paga sempre pelo nível 30 (22 Coroas, 2 materiais básicos e 1 fragmento), em qualquer região, mesmo para personagens de outros níveis. Deve variar por nível ou região? Confira também se o material entregue é o da região certa.
2. **Desmontar:** item de qualquer região devolve material das Terras do Ocaso. Defina o que cada região deve devolver.
3. **Coroas do Desbravar:** você sugeriu baixar de 0,15×C para 0,10×C se o combate passasse a dar itens. Agora ele dá. Confirme o valor.
4. **Chances de drop** da Caçada e do combate do Desbravar. Confirme ou corrija:

| Inimigo | Equipamento | Runa | Poção de Cura | Pó de Têmpera |
|---|---|---|---|---|
| Comum | 8% | 0,5% | 5% | não |
| Incomum | 14% | 1,5% | 8% | 5% |
| Elite | 35% | 5% | 25% | 40% |

5. **Receitas:** são 756, em Comum, Raro e Épico. Confira se fabricar um Épico custa um esforço parecido com comprá-lo nas lojas ou encontrá-lo.

## Entrega
1. Tabela com todos os valores e a conta de cada um.
2. Riscos de abuso, como duas contas combinando partidas na Arena ou doações em círculo na Guilda.
3. Depois da minha aprovação: código preenchido e testes. `tests/test_conquest_shop.py` já cobre as lojas com números de teste.
4. Não publique no bot de teste nem no bot de jogo sem me perguntar.
