# Pendências do Asterion

Coisas que o autor quer fazer, mas **não agora**. Para retomar, abra uma conversa e diga:
**"quero implementar o que está pendente"**. Aí o Claude lê este arquivo e mostra a lista.

Atualize o status quando um item começar ou terminar. Itens marcados com ✅ podem sair da lista.

---

## 0. Em andamento: spec de Recursos de Classe e Passivas

- **Arquivo:** `docs/specs/ASTERION_SPEC_RECURSOS_DE_CLASSE_E_MENU_PASSIVAS_v0.2.0_PARA_APROVACAO.md`
- **Já aprovado:** Brecha do Errante (Opção A), Urdidura, menu 📜 Passivas, ordem dos botões do Personagem, Brecha no combate, regra de ordem das linhas (Dano/Bônus → Duração → restante).
- **Falta aprovar:**
  - 4.5 Legado: as 6 descrições por Legado atual;
  - 4.6 Marcas de Legado;
  - o momento em que o Caminho é liberado (o código não traz o nível exato).
- **Depois de aprovar:** registrar em `SOURCE_AUTHORITY.md` que a Brecha substitui o GDD v1.6.0 §56.3 e §56.8. Em seguida, o `narrative-designer` escreve as 3 variantes dos textos e o `programmer` implementa.

## 1. Rever as Marcas de Legado

- O autor quer rever as 10 Marcas: quais existem, o que fazem e se valem a vaga.
- Hoje ficam em `src/asterion/domain/legacy_marks.py`. Decisões anteriores na memória `project-marcas-legado-decisoes`.
- As telas da spec (4.6) podem mudar depois dessa revisão.

## 2. Balanceamento geral e números

- O autor acha os números **muito altos no nível 1**. Quer uma escala melhor do Nv.1 ao Nv.60.
- Cobre atributos, dano, HP, XP, Coroas e custos.
- Começar com o `systems-designer`: ele audita as curvas atuais e propõe uma nova escala, sem inventar números finais sem aprovação.

## 3. Equipamentos e drops por região

- Refazer os equipamentos.
- Revisar o que cada região dropa.

## 4. Balancear todas as criaturas

- HP, ATQ, DEF, ações e recompensas de todas as criaturas, alinhados com a nova escala do item 2.

## 5. Refazer missões e contratos

- Missões principais.
- Missões secundárias.
- Contratos.

---

**Ordem sugerida:** 0 → 2 → 4 → 3 → 1 → 5. A escala de números (2) vem antes de criaturas e equipamentos, porque eles dependem dela. O autor decide a ordem final.
