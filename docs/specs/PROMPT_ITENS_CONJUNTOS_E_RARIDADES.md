# Prompt para a próxima conversa (Opus)

Copie o texto abaixo.

---

Leia `docs/specs/ASTERION_ITENS_CONJUNTOS_E_RARIDADES_v0.1.0_PARA_APROVACAO.md` e as decisões de 2026-12-25 em `docs/DECISIONS.md`. Aprovo os números do plano. Trabalhe num ramo novo a partir da `main`, depois que o PR de `feat/flagelo-recompensa` entrar nela. Se ele ainda não entrou, parta desse ramo.

Faça nesta ordem, um PR por etapa. A mesma regra vale para as 6 Regiões.

1. **Conjunto completo dos 6 Flagelos.** 42 peças em cada: as 20 armas (com Chakram, Arco, Orbe, Adaga de Arremesso e todas as outras), as 16 armaduras (Veste, Leve, Média e Pesada) e as 6 joias. As 9 peças atuais mantêm nome e ID. Confira com um teste que nenhum tipo de arma de `weapon_metadata.py` ficou de fora. Hoje há só Espada, Adaga e uma arma de duas mãos por Flagelo. Mude também a chance de receita do Flagelo para 10%, no código e na Ajuda.
2. **Runas e Encantamentos em 5 raridades**, de Comum a Mítico, sem dois valores iguais.
3. **Arma de uma mão na Secundária**, valendo 10/18 dos atributos. Meça antes e depois com os simuladores de `scripts/`.
4. **Consumíveis com raridade**, fabricados pelo Alquimista. Confira se todos podem ser obtidos no jogo.
5. **Materiais mais bem distribuídos** e um uso novo para os Núcleos de Masmorra.
6. **Atributos das armas:** meça se alguma das 20 armas ficou muito mais forte ou mais fraca que as outras e me mostre antes de mudar.

Não crie Lendários próprios de Masmorra nem peças de receita especial: tirei os dois de propósito.

Ao fim de cada etapa, rode `scripts/lista_itens.py` para atualizar `docs/CATALOGO_DE_ITENS.html`, rode os testes afetados e me mostre um resumo curto. Pergunte antes de publicar no bot de testes e antes de juntar na `main`.
