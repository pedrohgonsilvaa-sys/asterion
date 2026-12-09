# Poções de Cura das Regiões 5 e 6 (v0.1.0)

**Status:** Decidido pelo game-designer, delegado pelo autor (D-PEND-11). Não implementado.

Fontes: `docs/balance/ASTERION_ESCALA_NOVA_v1.0.0_FINAL.md` §2.10, `docs/DECISIONS.md` (D-PEND-11), `src/asterion/domain/consumables.py` (R1 a R4).

## 1. Decisão

| Região | Nome | Identificador | Grau |
|---|---|---|---|
| R5 Altos Cinéreos (Nv.41-50) | Poção de Cura da Cinza | `consumable.heal.altos.v` | 5 |
| R6 Confins do Véu (Nv.51-60) | Poção de Cura do Limiar | `consumable.heal.confins.vi` | 6 |

**Efeito (igual a R1 a R4, família `HEALING`):** cura 22% do HP máximo, arredondando para cima (`ceil`, `heal_max_hp:0.22`). Alvo: o próprio usuário. Uso: só em combate PvE. Recarga: 2. Limite por encontro: o mesmo da família Cura. Sem efeito novo: o efeito vem da política da família (`FAMILY_POLICIES`), então a Poção não carrega número próprio.

**Números fechados (não mudam, vêm da §2.10):**
- Loja: R5 = 22 Coroas, R6 = 25 Coroas (a loja ainda não existe no código).
- Drop: 1 Poção da Região. Comum 5%, Incomum 8%, Elite 25%, Chefe 60%. Com Vigor insuficiente, a chance é ×0,5.

## 2. Justificativa

- **Mesma família, sem poder extra:** a §2.10 fixa 22% para todas as Regiões e diz que a Poção é escassa. Dar mais cura em R5/R6 quebraria a medição (25% de morte contra a Comum usando recursos).
- **Identificador:** segue o padrão `consumable.heal.<região>.<grau romano>` (`.vde.ii`, `.nareth.iii`, `.varzeas.iv`). Os apelidos de região `altos` e `confins` já existem nos materiais (`material.altos.*`, `material.confins.*`) e nas conquistas, então reaproveitam o vocabulário.
- **Nome:** "Poção de Cura da <tema>", como R4 (Salmoura). Cinza e Limiar vêm dos materiais regionais (Cinza de Basalto, Musgo do Limiar). Nome é proposta do game-designer; o autor pode trocar sem afetar regra.

## 3. Nomes de catálogo que o programador precisa criar

1. Em `consumables.py`, duas entradas `_item(...)` na família `HEALING`: `consumable.heal.altos.v` (grau 5) e `consumable.heal.confins.vi` (grau 6).
2. Constantes de nome de Região: `_ALTOS = "Altos Cinéreos"` e `_CONFINS = "Confins do Véu"`.
3. Entradas em `ENCOUNTER_CONSUMABLE_LIMITS` e em qualquer tabela por Região que liste as Poções R1 a R4 (o programador deve procurar onde `consumable.heal.varzeas.iv` aparece e replicar).
4. Entradas na tabela de preço da loja (22 e 25) e de drop (§2.10), quando a pendência 3 (loja) e o drop forem implementados.
5. Textos de UI/inventário que listam as Poções por nome.

## 4. Lacunas para o autor

1. **Receita de Ofício (Alquimia):** nível de Ofício, ingredientes, quantidade e custo em Coroas de cada Poção. A fonte não define. Os `_item` de R1 a R4 têm `_recipe(...)`. Opções: (a) a Poção não ter receita (só loja e drop); (b) o autor definir; (c) o game-designer propor receita copiando a proporção de R4 com materiais de R5/R6 (`material.altos.*`, `material.confins.*`), mas isso exige números novos. Recomendação: (b), com proposta minha depois.
2. **Nomes:** confirmar "Poção de Cura da Cinza" e "Poção de Cura do Limiar".
3. **Limite por encontro:** a §2.10 cita o limite, mas conferir que o valor atual da família (`ENCOUNTER_CONSUMABLE_LIMITS`) vale para R5/R6 por tipo de criatura (Comum 1 etc.).

## 5. Critérios de aceite (QA)

1. `CONSUMABLE_CATALOG` contém `consumable.heal.altos.v` (grau 5, Altos Cinéreos) e `consumable.heal.confins.vi` (grau 6, Confins do Véu), ambas na família `HEALING`.
2. Usar a Poção em combate PvE cura `ceil(0,22 × HP máximo)`, sem passar do HP máximo.
3. Recarga 2 e limite por encontro iguais aos das Poções R1 a R4.
4. Fora de combate PvE, a Poção não é usável.
5. Loja: R5 custa 22 e R6 custa 25 Coroas (quando a loja existir).
6. Drop: chances 5% / 8% / 25% / 60% por tipo de criatura, ×0,5 sem Vigor suficiente; mesma semente de conteúdo dos outros drops.
7. As Poções R1 a R4 e os testes existentes continuam sem mudança de comportamento.
