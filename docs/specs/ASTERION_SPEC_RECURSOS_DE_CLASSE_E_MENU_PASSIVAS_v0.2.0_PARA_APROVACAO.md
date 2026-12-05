# ASTERION — Recursos de Classe e Menu Passivas — v0.2.0 PARA APROVAÇÃO

Status: **AGUARDA APROVAÇÃO DO AUTOR**. Substitui a v0.1.0 PROPOSTA.
Data: 2026-12-04. Decisões: autor escolheu a Opção A e delegou os valores.

---

## Resumo do que muda

1. **Errante ganha recurso de classe: Brecha.** Todas as 6 classes passam a ter um recurso gerado e consumido.
2. **"Trama Encadeada" passa a se chamar "Urdidura"** na tela (só a cadeia da Provação do Tecelão).
3. **Novo menu "📜 Passivas"** na tela Personagem: passiva de Raça, Recurso de Classe e passiva do Caminho.

---

## Parte 1 — Brecha (recurso do Errante)

**Override do GDD:** o GDD v1.6.0 §56.3 diz que o Oportunismo "não é recurso" e o §56.8 diz "Errante não tem contador". Ao aprovar este documento, o autor autoriza registrar em `SOURCE_AUTHORITY.md` que esses dois trechos foram superados por esta spec.

**Ideia:** o Errante abre uma ferida (DoT ou Debuff) e depois golpeia a abertura.

| Regra | Valor decidido |
|---|---|
| Onde fica | Marca interna no alvo (não é Buff/Debuff) |
| Gera | Arte do Errante (Classe ou Caminho) que aplica com sucesso DoT ou Debuff normal a um inimigo. Gera depois da resolução. AoE: só no alvo primário |
| Não gera | Ataque Básico, Defender, Consumível |
| Consome | Próxima Arte de Dano Direto do Errante contra o alvo marcado. Consome no commit; errar não devolve |
| Bônus base (sem Caminho) | **+10% de potência** |
| Carrasco | **+15%** |
| Sabotador | **+6%** |
| Duração | **2T**, contados nas oportunidades do Errante |
| Alvos ao mesmo tempo | **1**. Gerar Brecha em outro alvo apaga a anterior |
| Acúmulo | Máximo 1 Brecha por alvo, sem stacks. Gerar de novo no mesmo alvo renova para 2T |
| Com Sentença (+8%, Carrasco) | **Acumula** |
| Com Marca da Morte (+12%, Carrasco) | **Não acumula.** Arte que já recebe Marca da Morte não consome a Brecha; ela fica guardada |
| Oportunismo | **Não muda** (+8%, +10% com Oportunismo Ampliado). A Brecha não conta como efeito negativo para o Oportunismo |
| Interferência (Sabotador) | Não estende a Brecha |
| Colapso Preparado | A Brecha não conta como efeito negativo |
| Purificação / Dispel / Antídoto | Não removem a Brecha |
| Fim do combate | Limpa a Brecha |
| Talento de duração | **Nenhum por enquanto.** Nenhum talento atual muda |
| HUD | `🔪 1 (T)` no cartão do inimigo (padrão compacto, ver 4.4) |

**Por que esses valores:** são os mesmos do padrão já usado no jogo. A Trama do Tecelão dá +10% base, +15% no Caminho principal e +6% no outro, e todos os recursos duram 2T. Bloquear o acúmulo com a Marca da Morte evita que o Carrasco some +15% +12% +8% numa só Arte.

---

## Parte 2 — Urdidura

- A cadeia da Provação do Tecelão aparece como **"Urdidura"** na tela.
- O recurso de combate do Tecelão continua se chamando **Trama**.
- A chave interna `trama_encadeada` não muda. Não precisa de migration e os dados salvos continuam válidos.
- Textos a trocar: `src/asterion/bot/character_progression_ui.py:429` e `src/asterion/bot/combat_ui.py:1071`, além dos testes que verificam esses textos.

---

## Parte 3 — Menu "📜 Passivas"

- Botão `📜 Passivas` na tela Personagem. `⬅️ Voltar` volta para Personagem. Só leitura.

**Seção 1 — Raça:** nome e efeito da passiva, lidos de `creation_catalog.json` (Adaptabilidade, Eco do Véu, Tenacidade Cinérea, Fome Hemária, Primeiro Clarão).

**Seção 2 — Recurso de Classe:** O que é · Como gera · Como consome · Duração · Bônus do Caminho atual.

| Classe | Recurso | Resumo |
|---|---|---|
| Sentinela | Retaliação | Gera ao Defender reduzindo Dano Direto. Consome no próximo Ataque Básico ou Arte de Dano Direto. 1T |
| Vigia | Mira | Fica no alvo; gera quando o Dano Direto acerta. Aumenta PER/CRIT. 2T |
| Tecelão | Trama | Gera com Arte de dano ou Cura/Barreira. Consome na próxima Arte diferente da que gerou: +10%. 2T |
| Oráculo | Presságio | Ofensivo: gera ao aplicar DoT/Debuff, consome no próximo dano naquele alvo. Defensivo: gera com Barreira/Buff, consome na próxima Cura/Barreira. +12%. 2T |
| Luminar | Fulgor / Julgamento | Dano gera Fulgor, que a próxima Cura/Barreira consome. Suporte gera Julgamento, que o próximo dano consome. 2T |
| Errante | Brecha | Ver Parte 1 |

Os números da tela vêm das constantes do código, nunca de texto digitado à mão.

**Seção 3 — Caminho:** nome e passiva do Caminho atual, lidos de `paths.py`. Sem Caminho: aviso do nível em que ele é liberado.

**Linha das Artes:** a frase "✨ Trama Encadeada · prepara ou consome a janela" sai. No lugar, cada Arte que gera ou consome recurso mostra uma linha clara (exemplo: "Gera Trama, ou consome uma Trama ativa: +10%").

**Textos finais:** o narrative-designer escreve 3 variantes depois da aprovação.

---

## Parte 4 — Telas (aprovadas pelo autor em 2026-12-04, salvo a 4.5)

Segue o `docs/auditoria_visual/GUIA_DE_ESTILO.md` e os moldes aprovados da Fase C1 (Artes §5.2 e Talentos §6.2).

### 4.0 Regra de ordem das linhas (vale para todo o jogo)

Em toda tela de detalhe de **Arte, Talento ou Passiva**, as linhas de informação seguem esta ordem:

1. **Dano ou Bônus** (`⚔️ Dano`, `⚔️ Bônus`, `⚔️ Efeito` quando o efeito é o número principal)
2. **Duração** (`⏳ Duração`)
3. **O restante** (Gera, Consome, Alvo, Recarga, Categoria, Requisito, Status…)

Linha que não existe na tela é pulada; a ordem das outras não muda. O programmer aplica a mesma ordem nas telas de Artes e Talentos já aprovadas na Fase C1.

### 4.1 Personagem — botões

Ordem fixa, em pares. `🏛️ Legado` passa a aparecer **sempre** (hoje só aparece no Nv.60 ou com Legado; `legacy_applies` deixa de esconder o botão).

```
[⚔️ Equipamentos]  [💼 Inventário]
[🧿 Artes]         [🌳 Talentos]
[🏛️ Legado]        [🗂️ Doutrinas]
[📜 Passivas]      [🎨 Cosméticos]
[📖 História]      [🏆 Feitos]
[🏠 Menu Principal]
```

### 4.2 Passivas — Errante Carrasco, Hemário

```
[asset: personagem]

📜 **Passivas**

*Tudo o que age em você sem precisar de um comando: o sangue da sua raça, o instinto da sua classe e a marca do seu Caminho.*

🦇 **Fome Hemária · Hemário**

*O sangue Hemário desperta quando o corpo se aproxima do fim. Ferido, você arranca vida de cada golpe com mais avidez. Com 40% de HP ou menos, o Vampirismo recebe +12%, limitado a 3% do seu HP Máximo por ação.*

🔪 **Brecha · Errante**

*O Errante não luta de frente: ele abre feridas e espera o momento certo. Quando uma Arte sua aplica Veneno, Sangramento ou um Debuff, o inimigo fica com uma Brecha. A próxima Arte de Dano Direto contra ele atravessa essa abertura e causa mais dano. Só um inimigo pode estar marcado por vez.*

⚔️ **Bônus** · `+15% (Carrasco)`
⏳ **Duração** · `2 Turnos`
✨ **Gera** · `Arte com DoT ou Debuff`
💥 **Consome** · `Arte de Dano Direto`
🎯 **Alvo** · `1 Inimigo`
🗡️ **Oportunismo** · `+8% em alvo com DoT/Debuff`

☠️ **Sentença · Carrasco**

*O Carrasco reconhece quando a presa já não tem para onde fugir. Contra um inimigo à beira da morte, cada golpe vem para encerrar. Dano Direto contra alvo com 40% de HP ou menos causa +8% de Dano Final.*
```

```
[↩️ Retornar]
[🏠 Menu Principal]
```

### 4.3 Passivas — Tecelão sem Caminho, Velado

```
📜 **Passivas**

*Tudo o que age em você sem precisar de um comando: o sangue da sua raça, o instinto da sua classe e a marca do seu Caminho.*

🌫️ **Eco do Véu · Velado**

*O Véu ainda ecoa em quem nasceu do lado de lá. O que te fortalece demora a se apagar, e o que tenta te enfraquecer custa a se firmar. Buffs elegíveis com 2 turnos ou mais duram mais em você, e Debuffs elegíveis têm mais dificuldade de se fixar.*

🪄 **Trama · Tecelão**

*Cada Arte do Tecelão deixa um fio solto no ar. Se a próxima Arte for diferente da que criou o fio, as duas se entrelaçam e a segunda sai mais forte. Repetir a mesma Arte desfaz o fio.*

⚔️ **Bônus** · `+10%`
⏳ **Duração** · `2 Turnos`
✨ **Gera** · `Arte de Dano, Cura ou Barreira`
💥 **Consome** · `Arte Diferente`

🎭 **Caminho**

*Você ainda não escolheu um Caminho. Quando escolher, ele muda o bônus da sua Trama.*
```

As outras raças, classes e Caminhos seguem o mesmo molde; o narrative-designer escreve as descrições que faltam.

### 4.4 Brecha no combate

Cartão do inimigo (padrão compacto de `combat_duel_hud.class_tokens`: `emoji quantidade (turnos)`), visível só para o Errante e seus aliados:

```
🐺 Lobo Cinzento
❤️ 412/980
🟥🟥🟥🟥⬛⬛⬛⬛⬛
🩸 3 (2) 🔪 1 (2)
```

O Oportunismo não tem marcador (é passivo).

Histórico:

```
🔪 Kael abriu uma Brecha em Lobo Cinzento por 2 turnos.
♻️ Brecha em Lobo Cinzento 1 instância(s) consumida(s), restam 0.
```

### 4.5 Legado (AGUARDA APROVAÇÃO)

Mesmo molde. A descrição em itálico muda conforme o Legado atual (tabela abaixo). Números vêm de `domain/legacy.py` (Nv.60; XP ×1,00 / ×1,75 / ×2,00 / ×2,25 / ×2,50 / ×2,75; custos 0 / 10.000 / 20.000 / 40.000 / 80.000 Coroas). A tela não muda nenhuma regra; só o visual.

**Descrição por Legado atual** (1 versão de cada; depois de aprovar o estilo, o narrative-designer faz as 3 variantes):

| Legado atual | Descrição |
|---|---|
| Sem Legado | *Toda jornada tem um limite, e quem o alcança descobre que ainda há caminho além dele. A Ascensão devolve você ao primeiro passo, mas carrega tudo o que foi conquistado. Nenhum Legado foi deixado ainda: o seu nome é só o começo de uma história.* |
| Legado I | *Você já caiu uma vez até o início e se levantou mais forte. O primeiro Legado é uma cicatriz que não dói: lembra que o fim de uma jornada pode ser só a véspera de outra.* |
| Legado II | *Duas vidas inteiras cabem agora no mesmo corpo. O mundo ainda não sabe quem você é, mas as cinzas por onde você passa começam a reconhecer seus passos.* |
| Legado III | *Três vezes você chegou ao topo e escolheu descer. Os veteranos param de rir quando ouvem o seu nome, porque ninguém recomeça tanto sem saber exatamente o que está buscando.* |
| Legado IV | *Poucos chegaram tão longe, e menos ainda tiveram coragem de voltar ao início tantas vezes. Falta um último passo para que a sua história deixe de ser sua e se torne parte de Asterion.* |
| Legado V | *Não há mais Ascensão a buscar. Cinco vidas, cinco recomeços, e um nome que agora pertence às crônicas. Daqui em diante, cada passo seu é a herança que outros tentarão alcançar.* |

**A. Ainda não elegível (abaixo do Nv.60)**

```
[asset: personagem]

🏛️ **Legado**

*(descrição de "Sem Legado")*

🏛️ **Legado** · `Sem Legado`
✨ **XP** · `×1,00`

🔒 **Próximo** · `Legado I`
⭐ **Requisito** · `Nv. 60`
🪙 **Custo** · `Gratuito`

⚠️ Alcance o Nv.60 para preparar a sua primeira Ascensão.
```

```
[🎗️ Marcas de Legado]
[↩️ Retornar]
[🏠 Menu Principal]
```

**B. Nv.60, falta requisito** (o aviso mostra o primeiro motivo pendente; só um aviso por tela)

```
🏛️ **Legado**

*(descrição do Legado atual)*

🏛️ **Legado** · `Legado I`
✨ **XP** · `×1,75`

🔓 **Próximo** · `Legado II`
⭐ **Requisito** · `Nv. 60`
🪙 **Custo** · `10.000 Coroas`

⚠️ Descanse num Braseiro permanente para ascender.
```

Motivos possíveis no aviso (texto atual, só ajustado ao molde):
- `Reúna 10.000 Coroas para este Legado.`
- `Descanse num Braseiro permanente para ascender.`
- `Encerre atividades e vínculos incompatíveis antes de ascender.`

**C. Elegível**

```
🏛️ **Legado**

*(descrição do Legado atual)*

🏛️ **Legado** · `Legado I`
✨ **XP** · `×1,75`

✅ **Próximo** · `Legado II`
⭐ **Requisito** · `Nv. 60`
🪙 **Custo** · `10.000 Coroas`
```

```
[🔱 Preparar Ascensão]
[🎗️ Marcas de Legado]
[↩️ Retornar]
[🏠 Menu Principal]
```

**D. Confirmação**

```
🔱 **Ascensão · Legado II**

*Você volta ao Nv.1. A campanha, as conquistas e os itens ficam com você; o XP que sobrou no Nv.60 se perde, e equipamentos incompatíveis voltam para o Inventário. Uma nova vaga de Marca de Legado é liberada.*

🪙 **Custo** · `10.000 Coroas`
✨ **XP** · `×1,75 → ×2,00`

⚠️ Essa ação não pode ser desfeita.
```

```
[✅ Confirmar]  [❌ Cancelar]
[🏠 Menu Principal]
```

**E. Legado V (máximo)**

```
🏛️ **Legado**

*(descrição do Legado atual)*

🏛️ **Legado** · `Legado V`
✨ **XP** · `×2,75`

🏆 **Próximo** · `Máximo Alcançado`
```

```
[🎗️ Marcas de Legado]
[↩️ Retornar]
[🏠 Menu Principal]
```

### 4.6 Marcas de Legado (AGUARDA APROVAÇÃO)

Mesmo molde. Só o visual muda; as regras ficam como estão em `domain/legacy_marks.py`: 1 vaga por Legado (máximo 5), ativar é grátis, remover custa 5.000 Coroas com Recarga de 7 dias e exige Braseiro permanente.

**Emojis das 10 Marcas** (novos):

| Marca | Emoji | Tipo |
|---|---|---|
| Bolsa Funda | 🎒 | Capacidade |
| Armazém Amplo | 📦 | Capacidade |
| Entregas Guardadas | 📮 | Capacidade |
| Banca Extra | 🏪 | Mercado |
| Pregão Constante | 📣 | Mercado |
| Sexta Doutrina | 🗂️ | Doutrinas |
| Chamado do Braseiro | 🔥 | Retorno |
| Vigia do Vigor | ⚡ | Aviso |
| Mensageiro | 🕊️ | Aviso |
| Lembrete de Recargas | ⏰ | Aviso |

**A. Lista** (5 Marcas por página; botões um abaixo do outro; a ativa mostra ✅, a que ainda não funciona mostra ⏳)

```
[asset: personagem]

🎗️ **Marcas de Legado**

*Cada Ascensão deixa um sinal no que você carrega para a próxima vida. As Marcas não te tornam mais forte em combate: elas tornam a jornada mais leve. Você ganha uma vaga a cada Legado.*

📄 **Página** · `1/2`

🎗️ **Vagas** · `1/1`

📜 **Marcas Ativas:**

🎒 Bolsa Funda
```

```
[✅ Bolsa Funda]
[📦 Armazém Amplo]
[📮 Entregas Guardadas]
[🏪 Banca Extra]
[📣 Pregão Constante]
[▶️ Próxima]
[↩️ Retornar]
[🏠 Menu Principal]
```

Sem Legado: `🎗️ **Vagas** · \`0/0\``, a lista de Ativas mostra `🚫 Vazio` e entra o aviso `⚠️ Cada Ascensão de Legado concede uma vaga de Marca.`
Com Legado II e uma vaga livre, as Ativas mostram a Marca e um `🚫 Vazio`.

**B. Detalhe — inativa, com vaga livre**

```
🏪 **Banca Extra**

*Um comerciante de muitas vidas aprende a ocupar o espaço que outros deixam vazio. Sua barraca no Mercado cresce, e mais mercadorias ficam à vista ao mesmo tempo. +2 vagas de oferta na sua Loja.*

⚔️ **Efeito** · `+2 Ofertas na Loja`
🎋 **Tipo** · `Mercado`
🪙 **Custo** · `Grátis`

✨ **Status** · `Disponível`
```

```
[✅ Ativar Marca]
[↩️ Retornar]
[🏠 Menu Principal]
```

**C. Detalhe — ativa**

```
🎒 **Bolsa Funda**

*Quem já recomeçou tantas vezes aprende a carregar mais com menos. A bolsa parece a mesma, mas sempre cabe mais uma coisa. Inventário +10 espaços.*

⚔️ **Efeito** · `Inventário +10`
⏳ **Recarga** · `7 dias para trocar`
🎋 **Tipo** · `Capacidade`
🪙 **Remover** · `5.000 Coroas`
🔥 **Local** · `Braseiro permanente`

✅ **Status** · `Ativa`
```

```
[❌ Remover Marca]
[↩️ Retornar]
[🏠 Menu Principal]
```

Na Recarga, entra a linha `⏳ **Disponível em** · \`12/12 18:00 UTC\`` e o botão Remover some.

**D. Detalhe — sem vaga livre** (mesma tela da B, sem o botão Ativar)

```
✨ **Status** · `Sem vaga`

⚠️ Cada Ascensão de Legado concede uma vaga de Marca.
```

**E. Detalhe — ainda não funciona** (`available = False`)

```
🔥 **Chamado do Braseiro**

*O fogo de um Braseiro conhecido nunca esquece quem já se aqueceu nele. Uma vez por dia, ele chama você de volta. 1 viagem grátis por dia a um Braseiro permanente já descoberto.*

⚔️ **Efeito** · `1 Viagem grátis por dia`
🎋 **Tipo** · `Retorno`

⏳ **Status** · `Em breve`
```

**F. Confirmar remoção**

```
❌ **Remover Bolsa Funda**

*A vaga fica livre, e você pode ativar outra Marca sem pagar nada. A próxima troca só fica disponível depois da Recarga.*

🪙 **Custo** · `5.000 Coroas`
⏳ **Recarga** · `7 dias`
🔥 **Local** · `Braseiro do Refúgio`
👛 **Suas Coroas** · `12.430`

⚠️ Essa ação não pode ser desfeita.
```

```
[✅ Confirmar]  [❌ Cancelar]
[🏠 Menu Principal]
```

Recusas (aviso `⚠️` no topo da tela, texto atual de `REJECTION_TEXT`, sem mudar): ex. `⚠️ Libere espaço no Inventário antes de remover.`

**Descrições das outras Marcas** (mesmo estilo; números de `domain/legacy_marks.py`):

| Marca | Descrição |
|---|---|
| Armazém Amplo | *Cada vida deixa algo guardado para a próxima. O seu depósito ganha prateleiras que antes não existiam. Armazém +25 espaços.* |
| Entregas Guardadas | *Os mensageiros passam a reconhecer o seu nome e seguram por mais tempo o que é seu. Entregas Pendentes +10 espaços.* |
| Pregão Constante | *Sua voz já é conhecida nas praças. Basta um chamado para que os compradores voltem a olhar. Recarga de Divulgar 25% menor.* |
| Sexta Doutrina | *Tantas vidas ensinam mais de um jeito de lutar. Você guarda mais uma forma pronta para quando precisar. +1 Doutrina.* |
| Vigia do Vigor | *O corpo aprende a avisar quando está pronto de novo. Você recebe um aviso quando o Vigor chega ao máximo.* |
| Mensageiro | *Uma ave conhece o caminho até você. Ela traz a notícia quando uma oferta do Mercado é vendida ou expira.* |
| Lembrete de Recargas | *Nenhuma espera passa despercebida. Você recebe um aviso quando a Recarga de Divulgar ou de Redistribuição termina.* |


---

## Critérios de aceite

Brecha:
- CA1. Arte do Errante que aplica DoT/Debuff gera 1 Brecha no alvo; Ataque Básico, Defender e Consumível não geram.
- CA2. A próxima Arte de Dano Direto nesse alvo consome a Brecha no commit: +10% sem Caminho, +15% Carrasco, +6% Sabotador. Errar não devolve.
- CA3. A Brecha some após 2T do Errante. Nova Brecha em outro alvo apaga a anterior.
- CA4. Multi-hit e AoE geram ou consomem no máximo uma vez por ação.
- CA5. Arte com Marca da Morte não consome a Brecha. Sentença acumula.
- CA6. Purificação, Dispel e Antídoto não removem a Brecha. Ela não conta para Oportunismo nem para Colapso Preparado. Interferência não a estende.
- CA7. Oportunismo continua +8% / +10%.
- CA8. O fim do combate limpa a Brecha.
- CA9. O cartão do inimigo mostra `🔪 1 (T)`, só para o Errante e aliados.

Urdidura:
- CA10. Grep "Trama Encadeada" em `src/` retorna 0 resultados.
- CA11. A cadeia da Provação mostra "Urdidura"; a chave `trama_encadeada` continua igual.

Passivas:
- CA12. O botão `📜 Passivas` abre a tela e `⬅️ Voltar` volta para Personagem.
- CA13. As 5 raças mostram o texto igual ao do `creation_catalog.json`.
- CA14. As 6 classes mostram os 5 campos, com números iguais às constantes do código.
- CA15. Personagem sem Caminho abre a tela sem erro e vê o aviso de liberação.
- CA16. Abrir o menu não altera o personagem.
- CA17. A frase "prepara ou consome a janela" não aparece mais.

Personagem e Legado:
- CA18. Os botões do Personagem seguem a ordem da 4.1; `🏛️ Legado` aparece para todos.
- CA19. A tela do Legado mostra o estado certo (A a E) e só um aviso por vez.
- CA20. A tela do Legado não muda nenhuma regra de Ascensão (os testes atuais de Legado continuam passando).
- CA21. As telas de Marcas de Legado seguem a 4.6 e não mudam regra (os testes atuais de Marcas continuam passando).
