# ASTERION · Criaturas e ambientes sem arte (v2.10)

Documento para o Pedro entregar a uma IA de imagem (Midjourney) e gerar os assets que faltam. Cada criatura tem: ficha, descrição em português, **prompt pronto em inglês** (no formato do Guia Midjourney v1.2.0) e o que evitar. Cada ambiente tem descrição e prompt de cenário.

## 0. Como foi feito o levantamento

- Conferi no jogo quais criaturas não têm nenhuma imagem carregada. Resultado: **22 criaturas em combate sem arte**:
  - **10 criaturas novas do Desbravar** (as dos "Locais vazios", como o Roedor de Escombro do seu print);
  - **3 criaturas de Masmorra** (Lápide sem Nome, Condutor de Guarda, Fragmento de Guarda);
  - **9 criaturas da Crônica I** (Repetidor, Marcador, Guarda Repetida, Carregador Repetido, Multidão Repetida, Escriba Repetido, Mestre de Turno, O Que Aguarda Resposta, O Compasso).
- Os cenários dos Locais **já existem** (todos os 31 Locais, as 12 Masmorras, os Braseiros e as 6 Regiões têm arte). O que falta é a **criatura dentro do cenário** do Local onde ela aparece. Por isso, para cada criatura abaixo, o "Ambiente" diz em que Local ela vive e como é esse Local, para a imagem combinar com o resto do jogo.
- As ecologias das 10 criaturas novas vêm da proposta aprovada em 09/12 (`docs/specs/ASTERION_CRIATURAS_LOCAIS_VAZIOS_v0.1.0`). **A descrição visual (forma, cor, pose) é sugestão minha, derivada dessa ecologia: nenhum documento do projeto define o visual delas.** O Bestiário Visual v2.1.3 não está no repositório, então confira se algum nome conflita antes de gerar.
- As 9 criaturas da Crônica têm morfologia oficial na proposta da Crônica I (v0.2); copiei dela.
- Existem também 24 entradas de Bestiário (Flagelos e "Véu 01 a 18") que não são lutas do Desbravar; deixei de fora.

## 1. Regras de estilo (do Guia Midjourney v1.2.0)

**Fórmula da criatura (1:1):**

```
[DESCRIÇÃO DA CRIATURA], [BLOCO REGIONAL], 2D hand-drawn dark fantasy RPG game illustration, clean fine ink outlines, flat painted colors with subtle texture, stylized video game art, muted earthy desaturated palette, full body, slightly low angle, emerging from darkness, whole figure inside the frame, deep shadows --ar 1:1 --stylize 150 --no photorealistic, realistic, photograph, realistic skin texture, 3d render, oil painting, anime, chibi, cartoon, glowing eyes, glow, neon, text, watermark, [NO DO CÉU]
```

Use como Style Reference a **Abertura da Região** (ou a ANC-01) e, depois, a primeira criatura aprovada da Região.

| Região | Bloco regional | Céu (e `--no` extra) |
|---|---|---|
| 🌑 Terras do Ocaso | ash falling like slow snow, burned dead world, soot-black ruins, charred trees like black fingers, faint dying embers | smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon (`red moon, blood red sky, blue sky`) |
| 🪢 Vales dos Enforcados | suffocating dark gorge, dripping rotten wood, giant strangling roots, things hanging in the dark, sickly green fog | sky almost hidden by giant roots and dark canopy, thin pale grey-green light (`blue sky, sunny day`) |
| 🌾 Planícies de Nareth | vast dark grassland under perpetual storm clouds at dusk, howling wind, rows of standing stones too straight | vast dramatic storm sky at dusk, shafts of cold pale light (`blue sky, clear sunny day`) |
| 🥀 Várzeas Carmesins | blood-red iron swamp water, sunken ancient clinical facility, rusted stretchers in mud, cracked tiles among dead reeds | low heavy sky with a dull crimson haze (`blood moon, blue sky`) |
| ⛰️ Altos Cinéreos | black basalt mountains in endless wind, bottomless abysses, groaning suspended bridges, huge counterweights in the void | high windswept steel-grey sky, torn clouds (`blue sky, sunset`) |
| 🌫️ Confins do Véu | thick grey fog, things existing in two misaligned versions, double exposure, roads leading nowhere | pale bleached white-grey sky dissolving into thick fog (`blue sky, sunset, purple, portal`) |

**Nome dos arquivos** (para eu conectar no jogo): `nome_da_criatura.local.v01.jpg`, quatro variações por Local (v01 a v04), na pasta da Região, igual ao que já existe (ex.: `cao_cinereo.charneca.v01.jpg`). Os nomes exatos estão em cada ficha.

**Cenários com menos de 4 variações** (opcional, para completar): Ruínas do Vigia (3), Estradas Ausentes (3), Marcha Nebulosa (3), Arquivo do Retorno (3), Câmara das Contradições (2), Enfermaria Afundada (2), Galerias de Transferência (3), Câmara da Matriz (3).

---

## 2. Criaturas novas do Desbravar (10)

Todas são Comuns, de nível de entrada da Região. Nenhuma tem número de combate novo.

### 2.1 Roedor de Escombro · Terras do Ocaso · Ruínas do Vigia · Nv.1–5
- **Arquivo:** `roedor_escombro.ruinas.v01.jpg` (pasta `terras do ocaso`)
- **Ecologia aprovada:** bicho de ruína que vive sob lajes caídas, come fuligem e restos de ração dos antigos Vigias. Sai à noite e recua para as paredes quando ferido. Não guarda nada: só ocupa o espaço que a guarda deixou.
- **Descrição:** roedor magro e comprido, do tamanho de um cão pequeno, pelagem cinza-fuligem rala e áspera, costelas visíveis, patas grandes com garras gastas, cauda longa e nua. Focinho farejando, dentes à mostra, corpo baixo, saindo de baixo de uma laje partida. Pó de pedra e fuligem grudados no pelo.
- **Ambiente:** corredor de pedra caído das Ruínas do Vigia (ver 3.1).
- **Prompt:**
```
a lean oversized ruin rat the size of a small dog, matted soot-grey sparse fur, visible ribs, big worn claws, long bare tail, sniffing snout with bared teeth, crouched low and crawling out from under a broken fallen stone slab, dust and soot caked on its coat, ash falling like slow snow, burned dead world, soot-black ruins, charred trees like black fingers, faint dying embers, smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon, 2D hand-drawn dark fantasy RPG game illustration, clean fine ink outlines, flat painted colors with subtle texture, stylized video game art, muted earthy desaturated palette, full body, slightly low angle, emerging from darkness, whole figure inside the frame, deep shadows --ar 1:1 --stylize 150 --no photorealistic, realistic, photograph, 3d render, oil painting, anime, chibi, cartoon, glowing eyes, glow, neon, text, watermark, red moon, blood red sky, blue sky
```
- **Evitar:** olhos brilhantes, rato gigante de monstro, sangue, caveira.

### 2.2 Lesma de Turfa · Vales dos Enforcados · Baixios Enredados · Nv.11–14
- **Arquivo:** `lesma_turfa.baixios.v01.jpg` (pasta `vales dos enforcados`)
- **Ecologia aprovada:** molusco grande que desliza sobre turfa e raízes, atraído por água parada e carniça; anda em grupo pequeno e deixa rastro viscoso; sem inteligência, reage ao movimento.
- **Descrição:** lesma robusta de quase um metro, corpo mole marrom-esverdeado coberto de lodo escuro e fiapos de raiz, dois tentáculos oculares curtos erguidos, rastro viscoso brilhando atrás (sem brilho mágico, só umidade). Avança sobre raízes encharcadas.
- **Ambiente:** fundo úmido de água escura, turfa, raízes densas e caminhos sufocados (ver 3.2).
- **Prompt:**
```
a bloated peat slug almost one meter long, soft brown-green body smeared with dark mud and strands of root, two short stalk eyes raised, thick wet slime trail behind it, gliding over waterlogged roots at the edge of black stagnant water, suffocating dark gorge, dripping rotten wood, giant strangling roots, things hanging in the dark, sickly green fog, sky almost hidden by giant roots and dark canopy, thin pale grey-green light filtering down, 2D hand-drawn dark fantasy RPG game illustration, clean fine ink outlines, flat painted colors with subtle texture, stylized video game art, muted earthy desaturated palette, full body, slightly low angle, emerging from darkness, whole figure inside the frame, deep shadows --ar 1:1 --stylize 150 --no photorealistic, realistic, photograph, 3d render, oil painting, anime, chibi, cartoon, glowing eyes, glow, neon, text, watermark, blue sky, sunny day
```
- **Evitar:** cara de monstro com dentes, brilho, aparência fofa.

### 2.3 Broto Estrangulador · Vales dos Enforcados · Claustro das Raízes · Nv.11–15
- **Arquivo:** `broto_estrangulador.claustro.v01.jpg` (pasta `vales dos enforcados`)
- **Ecologia aprovada:** rebento de raiz que se enrola em corredores e muros, se mexe só quando algo pisa perto, cresce onde a pedra rachou. Não é um Vigia Enraizado: é o que sobra da mesma raiz antes de virar guarda.
- **Descrição:** feixe de raízes finas e nodosas, na altura de um homem agachado, enroladas num núcleo bulboso de onde saem dois "braços" de raiz em laço, prontos para apertar. Casca escura úmida, pedaços de pedra rachada presos nas voltas, nenhuma face.
- **Ambiente:** complexo antigo engolido por raízes que atravessam corredores, muros e câmaras (ver 3.3).
- **Prompt:**
```
a strangler sprout, a coiled knot of thin gnarled dark wet roots as tall as a crouching man around a bulbous core, two looping root arms raised ready to squeeze, fragments of cracked stone caught in its coils, no face, erupting from a split in an ancient stone corridor wall, suffocating dark gorge, dripping rotten wood, giant strangling roots, things hanging in the dark, sickly green fog, sky almost hidden by giant roots and dark canopy, thin pale grey-green light filtering down, 2D hand-drawn dark fantasy RPG game illustration, clean fine ink outlines, flat painted colors with subtle texture, stylized video game art, muted earthy desaturated palette, full body, slightly low angle, emerging from darkness, whole figure inside the frame, deep shadows --ar 1:1 --stylize 150 --no photorealistic, realistic, photograph, 3d render, oil painting, anime, chibi, cartoon, glowing eyes, glow, neon, text, watermark, blue sky, sunny day, human face, treant
```
- **Evitar:** rosto, treant/ent amigável, flores.

### 2.4 Lebre de Marco Torto · Planícies de Nareth · Campos Invertidos · Nv.21–24
- **Arquivo:** `lebre_marco_torto.campos.v01.jpg` (pasta `planicies de nareth`)
- **Ecologia aprovada:** herbívoro das campinas que pasta onde declives e sombras não concordam; foge em linha reta e erra a direção, como se o chão mentisse. Distorção sutil, sem surrealismo.
- **Descrição:** lebre grande e magra de pelagem cinza-palha, orelhas longas e rasgadas, patas traseiras fortes, olhar assustado mas agressivo. Posição de corrida, mas o corpo aponta um pouco fora da direção do olhar. Sombra projetada ligeiramente fora do lugar (sutil).
- **Ambiente:** campo onde marcos, declives, sombras e distâncias deixam de concordar (ver 3.4).
- **Prompt:**
```
a large gaunt hare with straw-grey coarse fur, long torn ears, powerful hind legs, wild frightened but aggressive eyes, mid-bolt with its body pointing slightly off the direction of its gaze, its shadow falling subtly in the wrong place, beside a leaning standing stone, vast dark grassland under perpetual storm clouds at dusk, howling wind, rows of standing stones too straight, vast dramatic storm sky at dusk, towering dark clouds, shafts of cold pale light breaking through, 2D hand-drawn dark fantasy RPG game illustration, clean fine ink outlines, flat painted colors with subtle texture, stylized video game art, muted earthy desaturated palette, full body, slightly low angle, emerging from darkness, whole figure inside the frame, deep shadows --ar 1:1 --stylize 150 --no photorealistic, realistic, photograph, 3d render, oil painting, anime, chibi, cartoon, glowing eyes, glow, neon, text, watermark, blue sky, clear sunny day, floating objects, upside-down sky
```
- **Evitar:** céu invertido, coisas flutuantes, coelho fofo.

### 2.5 Aferidor Solto · Planícies de Nareth · Observatório do Eixo · Nv.21–25
- **Arquivo:** `aferidor_solto.observatorio_eixo.v01.jpg` (pasta `planicies de nareth`)
- **Ecologia aprovada:** pequeno autômato (ou fauna presa a instrumentos) do complexo baixo de medição, que repete uma rotina de aferição quebrada; ataca quem cruza a linha de alinhamento, sem perseguir.
- **Descrição:** construto baixo e atarracado de pedra e metal escurecido, do tamanho de um cão grande, com quatro pernas finas e uma haste articulada que termina numa régua/compasso quebrado; uma placa graduada rachada no dorso. Postura travada na hora de medir.
- **Ambiente:** complexo asteriano baixo e extenso de medição, alinhamento e monitoramento regional (não é observatório de astronomia) (ver 3.5).
- **Prompt:**
```
a low squat measuring automaton of dark worn stone and tarnished metal the size of a large dog, four thin jointed legs, an articulated arm ending in a broken ruler and cracked compass, a cracked graduated plate on its back, frozen in the middle of a broken measuring routine, on cracked flagstones with straight engraved alignment lines, vast dark grassland under perpetual storm clouds at dusk, howling wind, rows of standing stones too straight, vast dramatic storm sky at dusk, towering dark clouds, shafts of cold pale light, 2D hand-drawn dark fantasy RPG game illustration, clean fine ink outlines, flat painted colors with subtle texture, stylized video game art, muted earthy desaturated palette, full body, slightly low angle, emerging from darkness, whole figure inside the frame, deep shadows --ar 1:1 --stylize 150 --no photorealistic, realistic, photograph, 3d render, oil painting, anime, chibi, cartoon, glowing eyes, glow, neon, text, watermark, blue sky, clear sunny day, telescope, stars, robot toy
```
- **Evitar:** telescópio e estrelas (não é astronômico), robô de brinquedo, luzes.

### 2.6 Caramujo de Horto · Várzeas Carmesins · Hortos Hemaris · Nv.31–34
- **Arquivo:** `caramujo_horto.hortos.v01.jpg` (pasta `varzeas carmesins`)
- **Ecologia aprovada:** molusco de casca ferruginosa que vive nos antigos canteiros terapêuticos, comendo restos vegetais; leva resíduo do solo tratado na casca. Sem ligação explícita com o Projeto Hemaris.
- **Descrição:** caramujo grande, casca em espiral cor ferrugem manchada de vermelho-escuro, corpo pálido e úmido, crostas de resíduo seco e talos de plantas secas presos na casca. Avança entre canteiros de pedra rachada.
- **Ambiente:** antigos cultivos terapêuticos e áreas de suporte biológico (ver 3.6).
- **Prompt:**
```
a large snail with a rust-coloured spiral shell stained dark red, pale damp body, crusts of dried residue and dead plant stalks stuck to the shell, crawling between cracked stone garden beds, blood-red iron swamp water, sunken ancient clinical facility, rusted stretchers in mud, cracked tiles among dead reeds, low heavy sky with a dull crimson haze reflected from the iron-red water, sickly red-brown mist, 2D hand-drawn dark fantasy RPG game illustration, clean fine ink outlines, flat painted colors with subtle texture, stylized video game art, muted earthy desaturated palette, full body, slightly low angle, emerging from darkness, whole figure inside the frame, deep shadows --ar 1:1 --stylize 150 --no photorealistic, realistic, photograph, 3d render, oil painting, anime, chibi, cartoon, glowing eyes, glow, neon, text, watermark, blood moon, blue sky, cute
```
- **Evitar:** aparência fofa, sangue explícito, símbolo médico (a ligação com Hemaris não é explícita).

### 2.7 Enguia de Tubo · Várzeas Carmesins · Galerias de Transferência · Nv.31–35
- **Arquivo:** `enguia_tubo.galerias_transferencia.v01.jpg` (pasta `varzeas carmesins`)
- **Ecologia aprovada:** peixe longo que nada nos tubos e reservatórios das galerias e sai quando a pressão cai; vive de resíduo biológico nas paredes. É fauna, não "magia de alma": "Transferência" é função técnica.
- **Descrição:** enguia grossa de mais de dois metros, pele escura lisa com manchas ferrugem, olhos pequenos e opacos, boca estreita com dentes finos. Sai de um tubo de metal rachado, corpo enrolado sobre o piso molhado.
- **Ambiente:** corredores, tubos, reservatórios e salas de contenção de transporte e redistribuição de recursos biológicos (ver 3.7).
- **Prompt:**
```
a thick eel over two meters long, smooth dark skin with rust-coloured blotches, small dull opaque eyes, narrow mouth with fine teeth, slithering out of a cracked rusted metal pipe and coiled over a wet floor, dripping valves and tubes behind it, blood-red iron swamp water, sunken ancient clinical facility, rusted stretchers in mud, cracked tiles among dead reeds, interior, no sky visible, dull crimson haze, 2D hand-drawn dark fantasy RPG game illustration, clean fine ink outlines, flat painted colors with subtle texture, stylized video game art, muted earthy desaturated palette, full body, slightly low angle, emerging from darkness, whole figure inside the frame, deep shadows --ar 1:1 --stylize 150 --no photorealistic, realistic, photograph, 3d render, oil painting, anime, chibi, cartoon, glowing eyes, glow, neon, text, watermark, blood moon, blue sky, electricity, sea serpent
```
- **Evitar:** eletricidade, serpente marinha gigante, alma/espírito.

### 2.8 Pombo de Selo · Altos Cinéreos · Bastilha de Carga · Nv.41–44
- **Arquivo:** `pombo_selo.bastilha.v01.jpg` (pasta `altos cinereos`; id interno `creature.altos.pombo_selo`)
- **Ecologia aprovada:** ave que faz ninho nas travas e correntes da Bastilha, vive do que cai das cargas, defende o ninho a bicadas e não segue ninguém.
- **Descrição:** pombo grande e robusto, penas cinza-ardósia eriçadas, uma argola de ferro ou lacre de cera/chumbo gasto preso à pata, bico forte, olhar duro. Pousado numa corrente grossa, asas semiabertas em postura de defesa do ninho.
- **Ambiente:** complexo externo de carga, com travas, correntes, placas de ordem (ver 3.8).
- **Prompt:**
```
a large sturdy pigeon with ruffled slate-grey feathers, a worn lead seal tag and iron ring on one leg, strong beak, hard stare, perched on a thick iron chain with wings half open in defense of a nest of scrap and rope behind it, black basalt mountains in endless wind, bottomless abysses, groaning suspended bridges, huge counterweights in the void, high windswept steel-grey sky, torn clouds racing, cold pale sunbeams, 2D hand-drawn dark fantasy RPG game illustration, clean fine ink outlines, flat painted colors with subtle texture, stylized video game art, muted earthy desaturated palette, full body, slightly low angle, emerging from darkness, whole figure inside the frame, deep shadows --ar 1:1 --stylize 150 --no photorealistic, realistic, photograph, 3d render, oil painting, anime, chibi, cartoon, glowing eyes, glow, neon, text, watermark, blue sky, sunset, dove of peace, white bird
```
- **Evitar:** pomba branca de paz, brilho, olhos vermelhos.

### 2.9 Lebre de Dobra · Confins do Véu · Fraturas do Limiar · Nv.51–54
- **Arquivo:** `lebre_dobra.fraturas.v01.jpg` (pasta `confins do veu`; id interno `creature.confins.lebre_dobra`)
- **Ecologia aprovada:** animal pequeno que cruza a fratura e reaparece um passo antes ou depois do ponto onde estava. Não é ilusão: o golpe acerta onde o corpo está. Foge ao ser ferido e volta pelo mesmo caminho. Estados que não concordam, sem afirmar dois mundos.
- **Descrição:** lebre pálida e esguia, pelagem cinza-osso, orelhas longas. Imagem em "dupla exposição" **sutil**: um contorno fantasma da mesma lebre meio passo atrás, mais fraco, mas o corpo principal é sólido e nítido. Pousada na borda de uma rachadura no chão.
- **Ambiente:** limiar com fraturas no terreno, névoa e horizonte duplo (ver 3.9).
- **Prompt:**
```
a pale lean hare with bone-grey fur and long ears, a faint offset second outline of the same hare half a step behind it like a subtle double exposure while the main body stays solid and sharp, crouched at the edge of a crack in cracked pale ground, thick grey fog, things existing in two misaligned versions, double exposure, roads leading nowhere, pale bleached white-grey sky dissolving into thick fog, flat cold sourceless light, a faint doubled horizon, 2D hand-drawn dark fantasy RPG game illustration, clean fine ink outlines, flat painted colors with subtle texture, stylized video game art, muted earthy desaturated palette, full body, slightly low angle, emerging from darkness, whole figure inside the frame, deep shadows --ar 1:1 --stylize 150 --no photorealistic, realistic, photograph, 3d render, oil painting, anime, chibi, cartoon, glowing eyes, glow, neon, text, watermark, blue sky, sunset, purple, portal, ghost, translucent
```
- **Evitar:** portal, fantasma translúcido, brilho roxo, afirmar dois mundos.

### 2.10 Caranguejo de Referência · Confins do Véu · Nó Central · Nv.51–55
- **Arquivo:** `caranguejo_referencia.no_central.v01.jpg` (pasta `confins do veu`; id interno `creature.confins.caranguejo_referencia`)
- **Ecologia aprovada:** crustáceo que anda ao longo de cabos de condução e juntas de marco, alinhando-se à linha mais reta; ataca o que corta sua rota. Não se confunde com Custódio ou Preceptor.
- **Descrição:** caranguejo grande de casca cinza-pálida lisa e angulosa, pinças desiguais (uma larga e reta como régua), pernas rígidas e retas, quase geométrico. Caminha sobre um cabo de condução tenso, de lado, com a pinça reta apontada.
- **Ambiente:** ponto onde se cruzam condução de referência, alinhamento de rotas e comunicação de falha (ver 3.10).
- **Prompt:**
```
a large crab with a smooth angular pale grey carapace, one pincer broad and straight like a ruler and the other smaller, stiff straight geometric legs, walking sideways along a taut conduction cable with the straight claw pointed forward, near a worn boundary marker joint, thick grey fog, things existing in two misaligned versions, roads leading nowhere, pale bleached white-grey sky dissolving into thick fog, flat cold sourceless light, 2D hand-drawn dark fantasy RPG game illustration, clean fine ink outlines, flat painted colors with subtle texture, stylized video game art, muted earthy desaturated palette, full body, slightly low angle, emerging from darkness, whole figure inside the frame, deep shadows --ar 1:1 --stylize 150 --no photorealistic, realistic, photograph, 3d render, oil painting, anime, chibi, cartoon, glowing eyes, glow, neon, text, watermark, blue sky, sunset, purple, portal, red crab
```
- **Evitar:** caranguejo vermelho de praia, brilho, portal.

---

## 3. Ambientes (Locais) das criaturas acima

O cenário de cada Local já existe; use estas descrições para manter a criatura coerente com ele. O prompt de cenário serve se você quiser gerar mais variações (formato 4:3, sem pessoas).

**Prompt de cenário (modelo):** `[CENA], [CÉU DA REGIÃO], 2D hand-drawn dark fantasy RPG environment art, fine ink outlines, flat painted colors, deep shadows --ar 4:3 --stylize 150 --no people, characters, figures, text, watermark, photorealistic, 3d render, anime, glowing eyes, [NO DO CÉU]`

### 3.1 Ruínas do Vigia (Terras do Ocaso · Nv.8–10 de referência)
Ruínas de uma guarda asteriana: colunas partidas, muros de pedra tombados, lajes caídas e entulho sobre o chão. Função do Local: barreiras, DEF, estrutura de guarda. É onde fica a entrada das Galerias do Vigia e o Braseiro do Poente. O clima é de função de guarda sem guardas.
`collapsed stone guard-post ruins, broken columns, fallen slabs and rubble, soot-covered stone, a cold stone brazier among the columns, ash falling like slow snow, burned dead world, charred trees like black fingers, smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon`

### 3.2 Baixios Enredados (Vales dos Enforcados · Nv.15–18)
Fundo úmido dos Vales: água escura, turfa, raízes densas e caminhos sufocados. Função: pressão sustentada, inimigos que se curam, encontros compostos.
`flooded gorge floor, black stagnant water, peat, dense roots and choked narrow paths, suffocating dark gorge, dripping rotten wood, sickly green fog, sky almost hidden by giant roots and dark canopy`

### 3.3 Claustro das Raízes (Vales dos Enforcados · Nv.18–20)
Complexo antigo parcialmente engolido por raízes que atravessam corredores, muros e câmaras de forma anormal. Onde ficam os Vigias Enraizados e o Santuário do Nó Antigo.
`ancient cloister complex half swallowed by roots crossing corridors, walls and chambers, carved stone and living root sharing the same space, giant strangling roots, sickly green fog, thin pale grey-green light through the roots`

### 3.4 Campos Invertidos (Planícies de Nareth · Nv.25–28)
Área em que marcos, declives, sombras e distâncias deixam de concordar perfeitamente. A distorção é sutil: **sem** céu invertido, ilhas flutuantes ou surrealismo total.
`dark grassland with standing stones, slopes and shadows that do not quite agree with each other, subtle wrongness, vast dramatic storm sky at dusk, no floating objects`

### 3.5 Observatório do Eixo (Planícies de Nareth · Nv.27–30)
Complexo asteriano baixo e extenso de medição, alinhamento e monitoramento regional. **Não** é um observatório astronômico: não há telescópio nem cúpula de estrelas.
`low sprawling ancient stone complex of measurement and alignment, engraved straight alignment lines on flagstones, calibration markers and leaning stone benchmarks, vast dramatic storm sky at dusk`

### 3.6 Hortos Hemaris (Várzeas Carmesins · Nv.35–39)
Antigos cultivos terapêuticos e áreas de suporte biológico. É o primeiro Local em que o nome Hemaris pode ser ligado a uma função médica/biológica, mas isso só acontece pela Campanha, não pelo Local. Braseiro: Braseiro do Horto Seco.
`ancient terraced garden beds of cracked stone and rusted frames, dead stalks and dry cultivation rows in iron-red mud, low heavy sky with a dull crimson haze`

### 3.7 Galerias de Transferência (Várzeas Carmesins · Nv.37–40)
Corredores, tubos, reservatórios e salas de contenção usados para transportar e redistribuir recursos biológicos. "Transferência" é função técnica, não magia de alma. Braseiro: Braseiro das Válvulas.
`interior of ancient industrial galleries, large corroded pipes, valves, reservoirs and containment rooms, standing red-brown water on the floor, no sky visible, dull crimson haze`

### 3.8 Bastilha de Carga (Altos Cinéreos · nível de referência 49)
Complexo externo de carga da Bastilha, com travas, correntes e placas de ordem. Braseiro da Bastilha Externa. A Bastilha Profunda fica abaixo.
`cargo fortress exterior of black basalt, heavy iron chains and locks, order plaques on the walls, cranes and counterweights over an abyss, high windswept steel-grey sky`

### 3.9 Fraturas do Limiar (Confins do Véu · Nv.57 de referência)
Local de limiar com fraturas no terreno, onde estados não concordam. Braseiro do Limiar Firme. Nada de portais.
`cracked pale ground with fractures, thick grey fog, a faint doubled horizon, subtle misalignment between two versions of the same road, pale bleached white-grey sky`

### 3.10 Nó Central (Confins do Véu · Nv.60 de referência)
Ponto de condução de referência, alinhamento de rotas e comunicação de falha. Dá acesso à Câmara das Contradições. Braseiro do Nó de Retorno.
`central junction of taut reference cables and boundary markers, aligned route lines converging in grey fog, pale bleached white-grey sky dissolving into fog`

---

## 4. Criaturas de Masmorra sem arte (3)

Arquivo no padrão das Masmorras: `nome.<masmorra>.v01.jpg` (ex.: `lapide_sem_nome.cripta.v01.jpg`). As descrições oficiais são curtas; o resto é sugestão.

### 4.1 Lápide sem Nome · Cripta do Ocaso (Câmara dos Nomes) · Nv.6
- **Oficial:** "Pedra lisa, sem nada gravado, que cerca a câmara. Imóvel." Elemento passivo: cada Lápide ativa dá DEF +5% aos Profanadores.
- **Descrição sugerida:** laje funerária vertical de pedra cinza lisa, sem inscrição, levemente inclinada, rachaduras finas, musgo seco de fuligem na base. Parece imóvel, sem rosto e sem braços.
- **Prompt:** `a tall smooth grey funerary slab standing slightly tilted with no inscription at all, fine cracks, dry soot crust at the base, inside a crypt chamber of raw stone, interior, no sky visible, ash falling like slow snow, burned dead world, faint dying embers, 2D hand-drawn dark fantasy RPG game illustration, clean fine ink outlines, flat painted colors with subtle texture, stylized video game art, muted earthy desaturated palette, full object inside the frame, slightly low angle, deep shadows --ar 1:1 --stylize 150 --no photorealistic, 3d render, anime, glowing eyes, glow, neon, text, watermark, carved names, face, skull`
- **Evitar:** nomes ou runas gravados (é a lápide "sem nome"), caveira.

### 4.2 Condutor de Guarda · Galerias do Vigia (Câmara dos Condutores) · Nv.9
- **Oficial:** "Peça alinhada na parede que mantém a câmara em funcionamento. Imóvel." Elemento passivo; o Preceptor Rachado regula os Condutores.
- **Descrição sugerida:** módulo de pedra e metal escurecido, encaixado na parede, com juntas e uma haste condutora central; limpo e alinhado, sem poeira (as Galerias seguem em ordem). Parece uma peça de máquina, não uma criatura.
- **Prompt:** `an aligned wall-mounted conductor unit of dark worn stone and tarnished metal with joints and a central conducting rod, spotless and orderly with no dust, inside an underground gallery chamber of ancient Watch architecture, interior, no sky visible, soot-black ruins, 2D hand-drawn dark fantasy RPG game illustration, clean fine ink outlines, flat painted colors with subtle texture, stylized video game art, muted earthy desaturated palette, full object inside the frame, slightly low angle, deep shadows --ar 1:1 --stylize 150 --no photorealistic, 3d render, anime, glowing eyes, glow, neon, text, watermark, face, skull, priest`
- **Evitar:** aparência de sacerdote, brilho.

### 4.3 Fragmento de Guarda do Selo · Galerias do Vigia (Primeiro Selo) · Nv.9
- **Oficial:** "Fragmento de pedra que cerca o selo. Inativo no início." Elemento do chefe Custódio do Primeiro Selo.
- **Descrição sugerida:** bloco angular de pedra escura, lascado, com uma face ainda lisa de antiga placa de guarda; flutua **não**: apoiado no chão em torno do selo, inativo, parado.
- **Prompt:** `an angular chipped block of dark stone with one smooth face from an old guard plate, resting inactive on the floor around a sealed circular door, inside an underground gallery chamber of ancient Watch architecture, interior, no sky visible, soot-black ruins, 2D hand-drawn dark fantasy RPG game illustration, clean fine ink outlines, flat painted colors with subtle texture, stylized video game art, muted earthy desaturated palette, full object inside the frame, slightly low angle, deep shadows --ar 1:1 --stylize 150 --no photorealistic, 3d render, anime, glowing eyes, glow, neon, text, watermark, floating, face`
- **Evitar:** flutuar, rosto, runas luminosas.

---

## 5. Criaturas da Crônica I · Ecos da Convergência (9)

Morfologia oficial copiada da proposta da Crônica I (v0.2). Regra da própria ficha: **evitar** translucidez de fantasma, brilho, olhos brilhantes, aura mágica, chamas, caveira, demônio, rosto humano reconhecível e runas luminosas. Elas aparecem no Local da Região do jogador, então use o cenário e o céu da Região em que a luta acontecer (pasta e arquivo: `nome.v01.jpg` genérico; eu ligo ao Local depois).

Prefixo comum do prompt (troque o bloco regional): `made of the same dull matter as the place around it, no glow, no ghost translucency, no face,`

| # | Criatura | Categoria · Nv. | Morfologia oficial | Prompt resumido (adicione bloco regional e estilo da seção 1) |
|---|---|---|---|---|
| 5.1 | **Repetidor** (`repetidor.v01.jpg`) | Comum · bruto | Forma humana oca feita da matéria do lugar (~2 m), braços longos demais que repetem o gesto de trabalho (erguer martelo, puxar corda). Onde seria o rosto, a matéria afunda como marca de polegar. Pose: braço erguido no topo do gesto. | hollow human-shaped figure about two meters tall made of dull stone-like matter, arms too long, one arm raised at the top of a hammering gesture, a thumbprint-shaped dent where the face should be |
| 5.2 | **Marcador** (`marcador.v01.jpg`) | Comum · controlador | Silhueta alta e fina como vara de medição (~2,4 m), um único braço esticado que aponta sempre para o mesmo lado; fios de matéria como linhas de prumo; não toca o chão, arrasta pontas que riscam linhas retas. Pose: de lado, braço apontando para fora do quadro. | tall thin silhouette like a measuring rod about 2.4 meters, a single long arm stretched pointing out of frame, plumb-line threads of matter hanging from it, tips dragging and scratching straight lines on the ground, body in profile |
| 5.3 | **Guarda Repetida** (`guarda_repetida.v01.jpg`) | Incomum · blindado | Forma larga e pesada (~2,2 m) em postura perfeita de guarda antigo, escudo da mesma matéria do corpo, rachado ao meio; cabeça vira devagar, sempre atrasada. Pose: guarda baixa, escudo à frente. | wide heavy figure in the perfect stance of an ancient guard, holding a shield of the same matter as its body cracked down the middle, low guard, head turning slowly a little behind the body |
| 5.4 | **Carregador Repetido** (`carregador_repetido.v01.jpg`) | Incomum · equilibrado | Corpo dobrado sob o peso de algo invisível (~2 m), braços travados como se segurassem carga, pernas grossas e tortas, coluna em relevo. Pose: joelhos dobrados, braços erguidos sobre a cabeça, prestes a largar. | body bent under the weight of something invisible, arms locked overhead as if holding a load, thick crooked legs, spine in relief under the matter, knees bent about to drop the load, ground cracking beneath |
| 5.5 | **Multidão Repetida** (`multidao_repetida.v01.jpg`) | Elite · conjurador | Seis a oito formas humanas fundidas lado a lado (~3 m de largura), como uma fila de trabalhadores que se colou; cada uma repete um gesto diferente, fora de compasso; cabeças sem rosto viram juntas; no pulso, todas abrem uma boca que não têm. Pose: frontal, cabeças voltadas para a câmera. | six to eight human-shaped figures fused shoulder to shoulder in a row like workers glued together, each repeating a different gesture out of rhythm, faceless heads all turned to the viewer, frontal pose, looming low angle |
| 5.6 | **Escriba Repetido** (`escriba_repetido.v01.jpg`) | Elite · controlador | Figura sentada sobre nada (~2,5 m), curvada sobre uma prancha que não existe, dedos longos demais riscando o ar; cada traço deixa marcas no chão, na pedra e na pele, sempre a mesma palavra que nunca se completa. Pose: inclinada para a frente, um dedo erguido no meio de um traço. | figure seated on nothing, hunched over a tablet that does not exist, fingers far too long scratching the air, marks of the same unfinished word scored on the ground and stone, leaning forward with one finger raised mid-stroke |
| 5.7 | **Mestre de Turno** (`mestre_de_turno.v01.jpg`) | Chefe · bruto | Forma grande e ereta (~3,5 m), um braço terminado em martelo de matéria compacta e o outro erguido num gesto de ordem; corrente de placas como fichas de turno no pescoço; formas menores se montam em volta e obedecem. Pose: braço de ordem erguido, martelo baixo, Repetidores menores ao fundo. | large upright boss figure about 3.5 meters, one arm ending in a hammer of compact matter, the other raised in a gesture of command, a chain of turn-token plates around the neck, smaller hollow figures assembling behind it, extreme low angle, monumental |
| 5.8 | **O Que Aguarda Resposta** (`o_que_aguarda_resposta.v01.jpg`) | Chefe · equilibrado | Figura imensa ajoelhada (~5 m), em camadas da matéria do lugar, os dois braços estendidos segurando uma placa lisa que oferece; sem rosto, só dezenas de marcas de dedo afundadas onde ele deveria estar. Pose: ajoelhada, braços estendidos, placa oferecida à câmera. | immense kneeling figure about five meters built in layers of dull matter, both arms extended holding out a smooth blank plate toward the viewer, no face but dozens of fingertip dents pressed where a face should be, extreme low angle, monumental |
| 5.9 | **O Compasso** (`o_compasso.v01.jpg`) | Chefe de Evento · equilibrado | Coluna de matéria que pulsa, alta como uma torre baixa (~8 m), feita de pedaços de todas as formas menores (braços, ombros, ferramentas, placas); a cada batida o chão em volta afunda e volta; Repetidores se formam e se desfazem nos lados. Pose: câmera baixa, coluna inteira em quadro, figuras pequenas de jogadores na base. | towering column of matter like a low tower about eight meters, built from pieces of every smaller form: arms, shoulders, tools and plates, the ground around it sunken as if mid-pulse, small hollow figures forming and dissolving at its sides, extreme low angle, whole column in frame, tiny player figures at the base |

Observação: a Crônica I depende da Região do jogador; se preferir uma imagem única por criatura, gere só com o cenário neutro (céu cinza, sem bloco regional).

---

## 6. Próximos passos sugeridos

1. Você escolhe um Style Reference por Região e gera 4 variações por criatura.
2. Me envia os arquivos (ou coloca na pasta do projeto) e eu ligo cada imagem no jogo e rodo os testes.
3. Dúvida em aberto: o Bestiário Visual v2.1.3 define algum visual para esses nomes? Se sim, me mande o trecho que ajusto as descrições.
