# Pendências do Asterion

Coisas que o autor quer fazer, mas **não agora**. Para retomar, abra uma conversa e diga:
**"quero implementar o que está pendente"**. Aí o Claude lê este arquivo e mostra a lista.

Atualize o status quando um item começar ou terminar. Itens concluídos e já no jogo saem da lista.

---

## Ainda abertos

### 1. Smoke test no Telegram (autor)
- Testar no bot real: Passivas e Legado, linha de Duração, loja de Sila, tela de Provação e Crônica com Arte em recarga, lobby da masmorra pela party, penalidade de morte na Caçada em Grupo e Equipamento Especial.

### 2. Recalibração ampla dos kits com 1 Poção
- Faixas aprovadas: Recursos 15–35% e Básico 24–44%, nos níveis de unlock e máximo.
- Já feito: Roedor de Escombro (curva por nível), Pombo de Selo (kit da Sanguessuga Pálida), 7 criaturas aceitas como exceção.
- **Medido em 2026-12-11** (docs/balance/RECALIBRACAO_AMPLA_RESULTADO_2026-12-11.md): 65 de 75 Comuns e Incomuns ficam fora das faixas em pelo menos um nível. Nenhum fator de dano de 0,5 a 1,5 cabe nos dois níveis de nenhuma criatura, então nenhum kit foi alterado. As 65 ficam como exceção. **Falta:** decisão de design sobre outra alavanca (recarga, Defender, Poção ou barreira), com game-director e systems-designer.

### 3. Refúgios das regiões 2 a 6
- A loja de NPC existe só no Refúgio do Ocaso (Sila). Falta o conteúdo (NPCs e estoque) das outras regiões.

### 4. Remedir Flagelos, Arena e Crônica com a escala nova
- Parte da recalibração (item 2).

---

## Decisões já tomadas e implementadas (saíram da lista)

- **Passivas e Legado:** Brecha, Urdidura, menu Passivas, telas de Legado e Marcas. Botão de voltar `↩️ Retornar`.
- **Raças:** texto narrativo nas telas de Passivas, com os números do catálogo. Textos Remanescente, Cinéreo e Alvorano aprovados.
- **Regra 4.0:** linha `⌛ Duração · N Turnos` só em Arte ou Talento com duração.
- **Barreira da Fortaleza:** 4,4% (4% + 10% do Bastião).
- **Coroas do Legado:** 0 / 125 / 250 / 500 / 1.000; remoção de Marca 500. Spec v0.2.0 marcada com nota de valores vigentes.
- **Escala FINAL v1.0.0** e migration 0071.
- **Poções R5 (Cinza) e R6 (Limiar):** receitas, materiais e catálogo.
- **Receitas Regionais:** fórmulas e tabela de taxas alinhadas à Escala §2.11 (spec atualizada; o código já estava na Escala).
- **Drops:** tabela oficial, sem taxa nova. Lendário não especial (opção A).
- **Loja NPC de Sila:** serviço, tela, compra, venda, limites diários e compra de volta.
- **Equipamento Especial:** só de Chefe e masmorra, pity do Chefe (10%), efeito derivado da Escala, identificação na tela (migration 0075).
- **Contratos:** XP 30% e Coroas 25% da base A (mistura real × 3); limite de 3 aceites por dia; SOURCE_AUTHORITY sincronizado.
- **Party:** lobby da masmorra vindo da party (1 a 4), Social no HUD.
- **Penalidade de morte PvE na Caçada em Grupo:** XP caído por membro, recuperação na mesma Região, idempotência (migration 0074).
- **Tela de combate única:** molde do Desbravar; Arte e Defender em recarga nunca somem, inclusive na Provação e na Crônica.
- **Creatures dos Locais vazios:** 10 criaturas criadas; Posto de Nareth sem criatura (intencional); acesso por nível mapeado.
- **Pombo de Selo:** kit da Sanguessuga Pálida (PR #306).
- **Lendário e nomes das criaturas novas:** aprovados.
- **Teste instável do Oráculo:** id de combate fixo no teste.
- **Simulador:** SIM_POTIONS, Artes e uso de itens, raça neutra (velado), log do golpe de 20.

---

**Ordem sugerida:** 2 → 3 → 4. O autor decide a ordem final.
