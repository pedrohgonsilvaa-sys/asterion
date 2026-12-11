> **Nota (2026-12-11):** os valores de Coroas do Legado (10.000 e 5.000) abaixo são antigos. Valem 0 / 125 / 250 / 500 / 1.000 e remoção de Marca 500, conforme Escala FINAL §4.4 e SOURCE_AUTHORITY (Sincronização 2026-12-05).

# ASTERION â€” Recursos de Classe e Menu Passivas â€” v0.2.0 PARA APROVAÃ‡ÃƒO

Status: **AGUARDA APROVAÃ‡ÃƒO DO AUTOR**. Substitui a v0.1.0 PROPOSTA.
Data: 2026-12-04. DecisÃµes: autor escolheu a OpÃ§Ã£o A e delegou os valores.

---

## Resumo do que muda

1. **Errante ganha recurso de classe: Brecha.** Todas as 6 classes passam a ter um recurso gerado e consumido.
2. **"Trama Encadeada" passa a se chamar "Urdidura"** na tela (sÃ³ a cadeia da ProvaÃ§Ã£o do TecelÃ£o).
3. **Novo menu "ðŸ“œ Passivas"** na tela Personagem: passiva de RaÃ§a, Recurso de Classe e passiva do Caminho.

---

## Parte 1 â€” Brecha (recurso do Errante)

**Override do GDD:** o GDD v1.6.0 Â§56.3 diz que o Oportunismo "nÃ£o Ã© recurso" e o Â§56.8 diz "Errante nÃ£o tem contador". Ao aprovar este documento, o autor autoriza registrar em `SOURCE_AUTHORITY.md` que esses dois trechos foram superados por esta spec.

**Ideia:** o Errante abre uma ferida (DoT ou Debuff) e depois golpeia a abertura.

| Regra | Valor decidido |
|---|---|
| Onde fica | Marca interna no alvo (nÃ£o Ã© Buff/Debuff) |
| Gera | Arte do Errante (Classe ou Caminho) que aplica com sucesso DoT ou Debuff normal a um inimigo. Gera depois da resoluÃ§Ã£o. AoE: sÃ³ no alvo primÃ¡rio |
| NÃ£o gera | Ataque BÃ¡sico, Defender, ConsumÃ­vel |
| Consome | PrÃ³xima Arte de Dano Direto do Errante contra o alvo marcado. Consome no commit; errar nÃ£o devolve |
| BÃ´nus base (sem Caminho) | **+10% de potÃªncia** |
| Carrasco | **+15%** |
| Sabotador | **+6%** |
| DuraÃ§Ã£o | **2T**, contados nas oportunidades do Errante |
| Alvos ao mesmo tempo | **1**. Gerar Brecha em outro alvo apaga a anterior |
| AcÃºmulo | MÃ¡ximo 1 Brecha por alvo, sem stacks. Gerar de novo no mesmo alvo renova para 2T |
| Com SentenÃ§a (+8%, Carrasco) | **Acumula** |
| Com Marca da Morte (+12%, Carrasco) | **NÃ£o acumula.** Arte que jÃ¡ recebe Marca da Morte nÃ£o consome a Brecha; ela fica guardada |
| Oportunismo | **NÃ£o muda** (+8%, +10% com Oportunismo Ampliado). A Brecha nÃ£o conta como efeito negativo para o Oportunismo |
| InterferÃªncia (Sabotador) | NÃ£o estende a Brecha |
| Colapso Preparado | A Brecha nÃ£o conta como efeito negativo |
| PurificaÃ§Ã£o / Dispel / AntÃ­doto | NÃ£o removem a Brecha |
| Fim do combate | Limpa a Brecha |
| Talento de duraÃ§Ã£o | **Nenhum por enquanto.** Nenhum talento atual muda |
| HUD | `ðŸ”ª 1 (T)` no cartÃ£o do inimigo (padrÃ£o compacto, ver 4.4) |

**Por que esses valores:** sÃ£o os mesmos do padrÃ£o jÃ¡ usado no jogo. A Trama do TecelÃ£o dÃ¡ +10% base, +15% no Caminho principal e +6% no outro, e todos os recursos duram 2T. Bloquear o acÃºmulo com a Marca da Morte evita que o Carrasco some +15% +12% +8% numa sÃ³ Arte.

---

## Parte 2 â€” Urdidura

- A cadeia da ProvaÃ§Ã£o do TecelÃ£o aparece como **"Urdidura"** na tela.
- O recurso de combate do TecelÃ£o continua se chamando **Trama**.
- A chave interna `trama_encadeada` nÃ£o muda. NÃ£o precisa de migration e os dados salvos continuam vÃ¡lidos.
- Textos a trocar: `src/asterion/bot/character_progression_ui.py:429` e `src/asterion/bot/combat_ui.py:1071`, alÃ©m dos testes que verificam esses textos.

---

## Parte 3 â€” Menu "ðŸ“œ Passivas"

- BotÃ£o `ðŸ“œ Passivas` na tela Personagem. `â¬…ï¸ Voltar` volta para Personagem. SÃ³ leitura.

**SeÃ§Ã£o 1 â€” RaÃ§a:** nome e efeito da passiva, lidos de `creation_catalog.json` (Adaptabilidade, Eco do VÃ©u, Tenacidade CinÃ©rea, Fome HemÃ¡ria, Primeiro ClarÃ£o).

**SeÃ§Ã£o 2 â€” Recurso de Classe:** O que Ã© Â· Como gera Â· Como consome Â· DuraÃ§Ã£o Â· BÃ´nus do Caminho atual.

| Classe | Recurso | Resumo |
|---|---|---|
| Sentinela | RetaliaÃ§Ã£o | Gera ao Defender reduzindo Dano Direto. Consome no prÃ³ximo Ataque BÃ¡sico ou Arte de Dano Direto. 1T |
| Vigia | Mira | Fica no alvo; gera quando o Dano Direto acerta. Aumenta PER/CRIT. 2T |
| TecelÃ£o | Trama | Gera com Arte de dano ou Cura/Barreira. Consome na prÃ³xima Arte diferente da que gerou: +10%. 2T |
| OrÃ¡culo | PressÃ¡gio | Ofensivo: gera ao aplicar DoT/Debuff, consome no prÃ³ximo dano naquele alvo. Defensivo: gera com Barreira/Buff, consome na prÃ³xima Cura/Barreira. +12%. 2T |
| Luminar | Fulgor / Julgamento | Dano gera Fulgor, que a prÃ³xima Cura/Barreira consome. Suporte gera Julgamento, que o prÃ³ximo dano consome. 2T |
| Errante | Brecha | Ver Parte 1 |

Os nÃºmeros da tela vÃªm das constantes do cÃ³digo, nunca de texto digitado Ã  mÃ£o.

**SeÃ§Ã£o 3 â€” Caminho:** nome e passiva do Caminho atual, lidos de `paths.py`. Sem Caminho: aviso do nÃ­vel em que ele Ã© liberado.

**Linha das Artes:** a frase "âœ¨ Trama Encadeada Â· prepara ou consome a janela" sai. No lugar, cada Arte que gera ou consome recurso mostra uma linha clara (exemplo: "Gera Trama, ou consome uma Trama ativa: +10%").

**Textos finais:** o narrative-designer escreve 3 variantes depois da aprovaÃ§Ã£o.

---

## Parte 4 â€” Telas (aprovadas pelo autor em 2026-12-04, salvo a 4.5)

Segue o `docs/auditoria_visual/GUIA_DE_ESTILO.md` e os moldes aprovados da Fase C1 (Artes Â§5.2 e Talentos Â§6.2).

### 4.0 Regra de ordem das linhas (vale para todo o jogo)

Em toda tela de detalhe de **Arte, Talento ou Passiva**, as linhas de informaÃ§Ã£o seguem esta ordem:

1. **Dano ou BÃ´nus** (`âš”ï¸ Dano`, `âš”ï¸ BÃ´nus`, `âš”ï¸ Efeito` quando o efeito Ã© o nÃºmero principal)
2. **DuraÃ§Ã£o** (`â³ DuraÃ§Ã£o`)
3. **O restante** (Gera, Consome, Alvo, Recarga, Categoria, Requisito, Statusâ€¦)

Linha que nÃ£o existe na tela Ã© pulada; a ordem das outras nÃ£o muda. O programmer aplica a mesma ordem nas telas de Artes e Talentos jÃ¡ aprovadas na Fase C1.

### 4.1 Personagem â€” botÃµes

Ordem fixa, em pares. `ðŸ›ï¸ Legado` passa a aparecer **sempre** (hoje sÃ³ aparece no Nv.60 ou com Legado; `legacy_applies` deixa de esconder o botÃ£o).

```
[âš”ï¸ Equipamentos]  [ðŸ’¼ InventÃ¡rio]
[ðŸ§¿ Artes]         [ðŸŒ³ Talentos]
[ðŸ›ï¸ Legado]        [ðŸ—‚ï¸ Doutrinas]
[ðŸ“œ Passivas]      [ðŸŽ¨ CosmÃ©ticos]
[ðŸ“– HistÃ³ria]      [ðŸ† Feitos]
[ðŸ  Menu Principal]
```

### 4.2 Passivas â€” Errante Carrasco, HemÃ¡rio

```
[asset: personagem]

ðŸ“œ **Passivas**

*Tudo o que age em vocÃª sem precisar de um comando: o sangue da sua raÃ§a, o instinto da sua classe e a marca do seu Caminho.*

ðŸ¦‡ **Fome HemÃ¡ria Â· HemÃ¡rio**

*O sangue HemÃ¡rio desperta quando o corpo se aproxima do fim. Ferido, vocÃª arranca vida de cada golpe com mais avidez. Com 40% de HP ou menos, o Vampirismo recebe +12%, limitado a 3% do seu HP MÃ¡ximo por aÃ§Ã£o.*

ðŸ”ª **Brecha Â· Errante**

*O Errante nÃ£o luta de frente: ele abre feridas e espera o momento certo. Quando uma Arte sua aplica Veneno, Sangramento ou um Debuff, o inimigo fica com uma Brecha. A prÃ³xima Arte de Dano Direto contra ele atravessa essa abertura e causa mais dano. SÃ³ um inimigo pode estar marcado por vez.*

âš”ï¸ **BÃ´nus** Â· `+15% (Carrasco)`
â³ **DuraÃ§Ã£o** Â· `2 Turnos`
âœ¨ **Gera** Â· `Arte com DoT ou Debuff`
ðŸ’¥ **Consome** Â· `Arte de Dano Direto`
ðŸŽ¯ **Alvo** Â· `1 Inimigo`
ðŸ—¡ï¸ **Oportunismo** Â· `+8% em alvo com DoT/Debuff`

â˜ ï¸ **SentenÃ§a Â· Carrasco**

*O Carrasco reconhece quando a presa jÃ¡ nÃ£o tem para onde fugir. Contra um inimigo Ã  beira da morte, cada golpe vem para encerrar. Dano Direto contra alvo com 40% de HP ou menos causa +8% de Dano Final.*
```

```
[â†©ï¸ Retornar]
[ðŸ  Menu Principal]
```

### 4.3 Passivas â€” TecelÃ£o sem Caminho, Velado

```
ðŸ“œ **Passivas**

*Tudo o que age em vocÃª sem precisar de um comando: o sangue da sua raÃ§a, o instinto da sua classe e a marca do seu Caminho.*

ðŸŒ«ï¸ **Eco do VÃ©u Â· Velado**

*O VÃ©u ainda ecoa em quem nasceu do lado de lÃ¡. O que te fortalece demora a se apagar, e o que tenta te enfraquecer custa a se firmar. Buffs elegÃ­veis com 2 turnos ou mais duram mais em vocÃª, e Debuffs elegÃ­veis tÃªm mais dificuldade de se fixar.*

ðŸª„ **Trama Â· TecelÃ£o**

*Cada Arte do TecelÃ£o deixa um fio solto no ar. Se a prÃ³xima Arte for diferente da que criou o fio, as duas se entrelaÃ§am e a segunda sai mais forte. Repetir a mesma Arte desfaz o fio.*

âš”ï¸ **BÃ´nus** Â· `+10%`
â³ **DuraÃ§Ã£o** Â· `2 Turnos`
âœ¨ **Gera** Â· `Arte de Dano, Cura ou Barreira`
ðŸ’¥ **Consome** Â· `Arte Diferente`

ðŸŽ­ **Caminho**

*VocÃª ainda nÃ£o escolheu um Caminho. Quando escolher, ele muda o bÃ´nus da sua Trama.*
```

As outras raÃ§as, classes e Caminhos seguem o mesmo molde; o narrative-designer escreve as descriÃ§Ãµes que faltam.

### 4.4 Brecha no combate

CartÃ£o do inimigo (padrÃ£o compacto de `combat_duel_hud.class_tokens`: `emoji quantidade (turnos)`), visÃ­vel sÃ³ para o Errante e seus aliados:

```
ðŸº Lobo Cinzento
â¤ï¸ 412/980
ðŸŸ¥ðŸŸ¥ðŸŸ¥ðŸŸ¥â¬›â¬›â¬›â¬›â¬›
ðŸ©¸ 3 (2) ðŸ”ª 1 (2)
```

O Oportunismo nÃ£o tem marcador (Ã© passivo).

HistÃ³rico:

```
ðŸ”ª Kael abriu uma Brecha em Lobo Cinzento por 2 turnos.
â™»ï¸ Brecha em Lobo Cinzento 1 instÃ¢ncia(s) consumida(s), restam 0.
```

### 4.5 Legado (AGUARDA APROVAÃ‡ÃƒO)

Mesmo molde. A descriÃ§Ã£o em itÃ¡lico muda conforme o Legado atual (tabela abaixo). NÃºmeros vÃªm de `domain/legacy.py` (Nv.60; XP Ã—1,00 / Ã—1,75 / Ã—2,00 / Ã—2,25 / Ã—2,50 / Ã—2,75; custos 0 / 10.000 / 20.000 / 40.000 / 80.000 Coroas). A tela nÃ£o muda nenhuma regra; sÃ³ o visual.

**DescriÃ§Ã£o por Legado atual** (1 versÃ£o de cada; depois de aprovar o estilo, o narrative-designer faz as 3 variantes):

| Legado atual | DescriÃ§Ã£o |
|---|---|
| Sem Legado | *Toda jornada tem um limite, e quem o alcanÃ§a descobre que ainda hÃ¡ caminho alÃ©m dele. A AscensÃ£o devolve vocÃª ao primeiro passo, mas carrega tudo o que foi conquistado. Nenhum Legado foi deixado ainda: o seu nome Ã© sÃ³ o comeÃ§o de uma histÃ³ria.* |
| Legado I | *VocÃª jÃ¡ caiu uma vez atÃ© o inÃ­cio e se levantou mais forte. O primeiro Legado Ã© uma cicatriz que nÃ£o dÃ³i: lembra que o fim de uma jornada pode ser sÃ³ a vÃ©spera de outra.* |
| Legado II | *Duas vidas inteiras cabem agora no mesmo corpo. O mundo ainda nÃ£o sabe quem vocÃª Ã©, mas as cinzas por onde vocÃª passa comeÃ§am a reconhecer seus passos.* |
| Legado III | *TrÃªs vezes vocÃª chegou ao topo e escolheu descer. Os veteranos param de rir quando ouvem o seu nome, porque ninguÃ©m recomeÃ§a tanto sem saber exatamente o que estÃ¡ buscando.* |
| Legado IV | *Poucos chegaram tÃ£o longe, e menos ainda tiveram coragem de voltar ao inÃ­cio tantas vezes. Falta um Ãºltimo passo para que a sua histÃ³ria deixe de ser sua e se torne parte de Asterion.* |
| Legado V | *NÃ£o hÃ¡ mais AscensÃ£o a buscar. Cinco vidas, cinco recomeÃ§os, e um nome que agora pertence Ã s crÃ´nicas. Daqui em diante, cada passo seu Ã© a heranÃ§a que outros tentarÃ£o alcanÃ§ar.* |

**A. Ainda nÃ£o elegÃ­vel (abaixo do Nv.60)**

```
[asset: personagem]

ðŸ›ï¸ **Legado**

*(descriÃ§Ã£o de "Sem Legado")*

ðŸ›ï¸ **Legado** Â· `Sem Legado`
âœ¨ **XP** Â· `Ã—1,00`

ðŸ”’ **PrÃ³ximo** Â· `Legado I`
â­ **Requisito** Â· `Nv. 60`
ðŸª™ **Custo** Â· `Gratuito`

âš ï¸ Alcance o Nv.60 para preparar a sua primeira AscensÃ£o.
```

```
[ðŸŽ—ï¸ Marcas de Legado]
[â†©ï¸ Retornar]
[ðŸ  Menu Principal]
```

**B. Nv.60, falta requisito** (o aviso mostra o primeiro motivo pendente; sÃ³ um aviso por tela)

```
ðŸ›ï¸ **Legado**

*(descriÃ§Ã£o do Legado atual)*

ðŸ›ï¸ **Legado** Â· `Legado I`
âœ¨ **XP** Â· `Ã—1,75`

ðŸ”“ **PrÃ³ximo** Â· `Legado II`
â­ **Requisito** Â· `Nv. 60`
ðŸª™ **Custo** Â· `10.000 Coroas`

âš ï¸ Descanse num Braseiro permanente para ascender.
```

Motivos possÃ­veis no aviso (texto atual, sÃ³ ajustado ao molde):
- `ReÃºna 10.000 Coroas para este Legado.`
- `Descanse num Braseiro permanente para ascender.`
- `Encerre atividades e vÃ­nculos incompatÃ­veis antes de ascender.`

**C. ElegÃ­vel**

```
ðŸ›ï¸ **Legado**

*(descriÃ§Ã£o do Legado atual)*

ðŸ›ï¸ **Legado** Â· `Legado I`
âœ¨ **XP** Â· `Ã—1,75`

âœ… **PrÃ³ximo** Â· `Legado II`
â­ **Requisito** Â· `Nv. 60`
ðŸª™ **Custo** Â· `10.000 Coroas`
```

```
[ðŸ”± Preparar AscensÃ£o]
[ðŸŽ—ï¸ Marcas de Legado]
[â†©ï¸ Retornar]
[ðŸ  Menu Principal]
```

**D. ConfirmaÃ§Ã£o**

```
ðŸ”± **AscensÃ£o Â· Legado II**

*VocÃª volta ao Nv.1. A campanha, as conquistas e os itens ficam com vocÃª; o XP que sobrou no Nv.60 se perde, e equipamentos incompatÃ­veis voltam para o InventÃ¡rio. Uma nova vaga de Marca de Legado Ã© liberada.*

ðŸª™ **Custo** Â· `10.000 Coroas`
âœ¨ **XP** Â· `Ã—1,75 â†’ Ã—2,00`

âš ï¸ Essa aÃ§Ã£o nÃ£o pode ser desfeita.
```

```
[âœ… Confirmar]  [âŒ Cancelar]
[ðŸ  Menu Principal]
```

**E. Legado V (mÃ¡ximo)**

```
ðŸ›ï¸ **Legado**

*(descriÃ§Ã£o do Legado atual)*

ðŸ›ï¸ **Legado** Â· `Legado V`
âœ¨ **XP** Â· `Ã—2,75`

ðŸ† **PrÃ³ximo** Â· `MÃ¡ximo AlcanÃ§ado`
```

```
[ðŸŽ—ï¸ Marcas de Legado]
[â†©ï¸ Retornar]
[ðŸ  Menu Principal]
```

### 4.6 Marcas de Legado (AGUARDA APROVAÃ‡ÃƒO)

Mesmo molde. SÃ³ o visual muda; as regras ficam como estÃ£o em `domain/legacy_marks.py`: 1 vaga por Legado (mÃ¡ximo 5), ativar Ã© grÃ¡tis, remover custa 5.000 Coroas com Recarga de 7 dias e exige Braseiro permanente.

**Emojis das 10 Marcas** (novos):

| Marca | Emoji | Tipo |
|---|---|---|
| Bolsa Funda | ðŸŽ’ | Capacidade |
| ArmazÃ©m Amplo | ðŸ“¦ | Capacidade |
| Entregas Guardadas | ðŸ“® | Capacidade |
| Banca Extra | ðŸª | Mercado |
| PregÃ£o Constante | ðŸ“£ | Mercado |
| Sexta Doutrina | ðŸ—‚ï¸ | Doutrinas |
| Chamado do Braseiro | ðŸ”¥ | Retorno |
| Vigia do Vigor | âš¡ | Aviso |
| Mensageiro | ðŸ•Šï¸ | Aviso |
| Lembrete de Recargas | â° | Aviso |

**A. Lista** (5 Marcas por pÃ¡gina; botÃµes um abaixo do outro; a ativa mostra âœ…, a que ainda nÃ£o funciona mostra â³)

```
[asset: personagem]

ðŸŽ—ï¸ **Marcas de Legado**

*Cada AscensÃ£o deixa um sinal no que vocÃª carrega para a prÃ³xima vida. As Marcas nÃ£o te tornam mais forte em combate: elas tornam a jornada mais leve. VocÃª ganha uma vaga a cada Legado.*

ðŸ“„ **PÃ¡gina** Â· `1/2`

ðŸŽ—ï¸ **Vagas** Â· `1/1`

ðŸ“œ **Marcas Ativas:**

ðŸŽ’ Bolsa Funda
```

```
[âœ… Bolsa Funda]
[ðŸ“¦ ArmazÃ©m Amplo]
[ðŸ“® Entregas Guardadas]
[ðŸª Banca Extra]
[ðŸ“£ PregÃ£o Constante]
[â–¶ï¸ PrÃ³xima]
[â†©ï¸ Retornar]
[ðŸ  Menu Principal]
```

Sem Legado: `ðŸŽ—ï¸ **Vagas** Â· \`0/0\``, a lista de Ativas mostra `ðŸš« Vazio` e entra o aviso `âš ï¸ Cada AscensÃ£o de Legado concede uma vaga de Marca.`
Com Legado II e uma vaga livre, as Ativas mostram a Marca e um `ðŸš« Vazio`.

**B. Detalhe â€” inativa, com vaga livre**

```
ðŸª **Banca Extra**

*Um comerciante de muitas vidas aprende a ocupar o espaÃ§o que outros deixam vazio. Sua barraca no Mercado cresce, e mais mercadorias ficam Ã  vista ao mesmo tempo. +2 vagas de oferta na sua Loja.*

âš”ï¸ **Efeito** Â· `+2 Ofertas na Loja`
ðŸŽ‹ **Tipo** Â· `Mercado`
ðŸª™ **Custo** Â· `GrÃ¡tis`

âœ¨ **Status** Â· `DisponÃ­vel`
```

```
[âœ… Ativar Marca]
[â†©ï¸ Retornar]
[ðŸ  Menu Principal]
```

**C. Detalhe â€” ativa**

```
ðŸŽ’ **Bolsa Funda**

*Quem jÃ¡ recomeÃ§ou tantas vezes aprende a carregar mais com menos. A bolsa parece a mesma, mas sempre cabe mais uma coisa. InventÃ¡rio +10 espaÃ§os.*

âš”ï¸ **Efeito** Â· `InventÃ¡rio +10`
â³ **Recarga** Â· `7 dias para trocar`
ðŸŽ‹ **Tipo** Â· `Capacidade`
ðŸª™ **Remover** Â· `5.000 Coroas`
ðŸ”¥ **Local** Â· `Braseiro permanente`

âœ… **Status** Â· `Ativa`
```

```
[âŒ Remover Marca]
[â†©ï¸ Retornar]
[ðŸ  Menu Principal]
```

Na Recarga, entra a linha `â³ **DisponÃ­vel em** Â· \`12/12 18:00 UTC\`` e o botÃ£o Remover some.

**D. Detalhe â€” sem vaga livre** (mesma tela da B, sem o botÃ£o Ativar)

```
âœ¨ **Status** Â· `Sem vaga`

âš ï¸ Cada AscensÃ£o de Legado concede uma vaga de Marca.
```

**E. Detalhe â€” ainda nÃ£o funciona** (`available = False`)

```
ðŸ”¥ **Chamado do Braseiro**

*O fogo de um Braseiro conhecido nunca esquece quem jÃ¡ se aqueceu nele. Uma vez por dia, ele chama vocÃª de volta. 1 viagem grÃ¡tis por dia a um Braseiro permanente jÃ¡ descoberto.*

âš”ï¸ **Efeito** Â· `1 Viagem grÃ¡tis por dia`
ðŸŽ‹ **Tipo** Â· `Retorno`

â³ **Status** Â· `Em breve`
```

**F. Confirmar remoÃ§Ã£o**

```
âŒ **Remover Bolsa Funda**

*A vaga fica livre, e vocÃª pode ativar outra Marca sem pagar nada. A prÃ³xima troca sÃ³ fica disponÃ­vel depois da Recarga.*

ðŸª™ **Custo** Â· `5.000 Coroas`
â³ **Recarga** Â· `7 dias`
ðŸ”¥ **Local** Â· `Braseiro do RefÃºgio`
ðŸ‘› **Suas Coroas** Â· `12.430`

âš ï¸ Essa aÃ§Ã£o nÃ£o pode ser desfeita.
```

```
[âœ… Confirmar]  [âŒ Cancelar]
[ðŸ  Menu Principal]
```

Recusas (aviso `âš ï¸` no topo da tela, texto atual de `REJECTION_TEXT`, sem mudar): ex. `âš ï¸ Libere espaÃ§o no InventÃ¡rio antes de remover.`

**DescriÃ§Ãµes das outras Marcas** (mesmo estilo; nÃºmeros de `domain/legacy_marks.py`):

| Marca | DescriÃ§Ã£o |
|---|---|
| ArmazÃ©m Amplo | *Cada vida deixa algo guardado para a prÃ³xima. O seu depÃ³sito ganha prateleiras que antes nÃ£o existiam. ArmazÃ©m +25 espaÃ§os.* |
| Entregas Guardadas | *Os mensageiros passam a reconhecer o seu nome e seguram por mais tempo o que Ã© seu. Entregas Pendentes +10 espaÃ§os.* |
| PregÃ£o Constante | *Sua voz jÃ¡ Ã© conhecida nas praÃ§as. Basta um chamado para que os compradores voltem a olhar. Recarga de Divulgar 25% menor.* |
| Sexta Doutrina | *Tantas vidas ensinam mais de um jeito de lutar. VocÃª guarda mais uma forma pronta para quando precisar. +1 Doutrina.* |
| Vigia do Vigor | *O corpo aprende a avisar quando estÃ¡ pronto de novo. VocÃª recebe um aviso quando o Vigor chega ao mÃ¡ximo.* |
| Mensageiro | *Uma ave conhece o caminho atÃ© vocÃª. Ela traz a notÃ­cia quando uma oferta do Mercado Ã© vendida ou expira.* |
| Lembrete de Recargas | *Nenhuma espera passa despercebida. VocÃª recebe um aviso quando a Recarga de Divulgar ou de RedistribuiÃ§Ã£o termina.* |


---

## CritÃ©rios de aceite

Brecha:
- CA1. Arte do Errante que aplica DoT/Debuff gera 1 Brecha no alvo; Ataque BÃ¡sico, Defender e ConsumÃ­vel nÃ£o geram.
- CA2. A prÃ³xima Arte de Dano Direto nesse alvo consome a Brecha no commit: +10% sem Caminho, +15% Carrasco, +6% Sabotador. Errar nÃ£o devolve.
- CA3. A Brecha some apÃ³s 2T do Errante. Nova Brecha em outro alvo apaga a anterior.
- CA4. Multi-hit e AoE geram ou consomem no mÃ¡ximo uma vez por aÃ§Ã£o.
- CA5. Arte com Marca da Morte nÃ£o consome a Brecha. SentenÃ§a acumula.
- CA6. PurificaÃ§Ã£o, Dispel e AntÃ­doto nÃ£o removem a Brecha. Ela nÃ£o conta para Oportunismo nem para Colapso Preparado. InterferÃªncia nÃ£o a estende.
- CA7. Oportunismo continua +8% / +10%.
- CA8. O fim do combate limpa a Brecha.
- CA9. O cartÃ£o do inimigo mostra `ðŸ”ª 1 (T)`, sÃ³ para o Errante e aliados.

Urdidura:
- CA10. Grep "Trama Encadeada" em `src/` retorna 0 resultados.
- CA11. A cadeia da ProvaÃ§Ã£o mostra "Urdidura"; a chave `trama_encadeada` continua igual.

Passivas:
- CA12. O botÃ£o `ðŸ“œ Passivas` abre a tela e `â¬…ï¸ Voltar` volta para Personagem.
- CA13. As 5 raÃ§as mostram o texto igual ao do `creation_catalog.json`.
- CA14. As 6 classes mostram os 5 campos, com nÃºmeros iguais Ã s constantes do cÃ³digo.
- CA15. Personagem sem Caminho abre a tela sem erro e vÃª o aviso de liberaÃ§Ã£o.
- CA16. Abrir o menu nÃ£o altera o personagem.
- CA17. A frase "prepara ou consome a janela" nÃ£o aparece mais.

Personagem e Legado:
- CA18. Os botÃµes do Personagem seguem a ordem da 4.1; `ðŸ›ï¸ Legado` aparece para todos.
- CA19. A tela do Legado mostra o estado certo (A a E) e sÃ³ um aviso por vez.
- CA20. A tela do Legado nÃ£o muda nenhuma regra de AscensÃ£o (os testes atuais de Legado continuam passando).
- CA21. As telas de Marcas de Legado seguem a 4.6 e nÃ£o mudam regra (os testes atuais de Marcas continuam passando).
