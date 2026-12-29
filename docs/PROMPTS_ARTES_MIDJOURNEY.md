# Asterion: artes para gerar no Midjourney V9

**Como usar**
1. Faça um grupo por vez: o Style Reference fica fixo dentro dele.
2. Gere primeiro a parte 1 (retratos). As cenas com NPC usam esses retratos no Edit Model.
3. Salve como `.jpg`, com o nome do título e na pasta indicada.
4. Arquivo que não existe não quebra nada: a tela continua com a imagem de hoje.
5. Personalização desligada, sem `--raw`.

| Tipo | Proporção | Enquadramento |
|---|---|---|
| Retrato de NPC | 1:1 | das coxas para cima, três quartos |
| Menu, cena, rota | 4:3 | plano aberto, médio, de perto, de cima ou de baixo |
| Monstro e chefe | 1:1 | inteiro, com margem |

**Ordem:** 1 retratos, 2 menus, 3 cenas sem NPC, 4 cenas com NPC, 5 rotas, 6 chefes, 7 monstros.
**Opcionais:** os arquivos `a1_t…`, `a5_…` e `a6_…` de resultado de escolha e epílogo.

Ruta e o irmão da Tessa não têm raça definida nas fontes: usei Remanescente para Ruta e Cinéreo para o irmão.

## 1. Retratos de NPC (1:1, das coxas para cima)
Separados por raça e sexo: fixe a skin racial uma vez e gere o grupo todo.

**Raça: Remanescente (humano), homem.** Style Reference: skin racial homem.

### `retrato_ansel_tarn.v01.jpg`
- **Tipo:** retrato de NPC (conversa)
- **Salvar em:** `assets/npcs/terras_do_ocaso/`
- **Raça:** Remanescente (humano)
- **Bioma:** Terras do Ocaso

```
Dialogue portrait of Ansel Tarn for a 2D dark fantasy RPG: a 44 year old man with a gentle, very tired face, short greying stubble, a worn patched travel coat, a satchel strap and a small battered notebook. This man is a human with rounded ears. Framing: from the thighs up, medium shot with the camera a little pulled back, body turned three quarters, looking straight at the viewer as if in conversation, eye level, centered, the figure about half of the image width, head and hands inside the central 60 by 80 percent with free margins. Behind: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Head uncovered, face fully visible. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 1:1 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark, hood up, mask, full body, close-up
```

### `retrato_orsk_dhal.v01.jpg`
- **Tipo:** retrato de NPC (conversa)
- **Salvar em:** `assets/npcs/vales_dos_enforcados/`
- **Raça:** Remanescente (humano)
- **Bioma:** Vales dos Enforcados

```
Dialogue portrait of Orsk Dhal for a 2D dark fantasy RPG: a 67 year old ropemaker with huge wounded hands, coils of rope on his shoulder and sunken eyes. This man is a human with rounded ears. Framing: from the thighs up, medium shot with the camera a little pulled back, body turned three quarters, looking straight at the viewer as if in conversation, eye level, centered, the figure about half of the image width, head and hands inside the central 60 by 80 percent with free margins. Behind: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Head uncovered, face fully visible. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 1:1 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark, hood up, mask, full body, close-up
```


**Raça: Remanescente (humano), mulher.** Style Reference: skin racial mulher.

### `retrato_ruta.v01.jpg`
- **Tipo:** retrato de NPC (conversa)
- **Salvar em:** `assets/npcs/vales_dos_enforcados/`
- **Raça:** Remanescente (humano)
- **Bioma:** Vales dos Enforcados

```
Dialogue portrait of Ruta for a 2D dark fantasy RPG: a frightened middle aged rope bridge walker, patched shawl, wary eyes. This woman is a human with rounded ears. Framing: from the thighs up, medium shot with the camera a little pulled back, body turned three quarters, looking straight at the viewer as if in conversation, eye level, centered, the figure about half of the image width, head and hands inside the central 60 by 80 percent with free margins. Behind: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Head uncovered, face fully visible. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 1:1 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark, hood up, mask, full body, close-up
```

### `retrato_edda_roan.v01.jpg`
- **Tipo:** retrato de NPC (conversa)
- **Salvar em:** `assets/npcs/varzeas_carmesins/`
- **Raça:** Remanescente (humano)
- **Bioma:** Várzeas Carmesins

```
Dialogue portrait of Edda Roan for a 2D dark fantasy RPG: a 39 year old woman with rolled up sleeves, a simple shawl and the firm posture of someone who has not slept for weeks. This woman is a human with rounded ears. Framing: from the thighs up, medium shot with the camera a little pulled back, body turned three quarters, looking straight at the viewer as if in conversation, eye level, centered, the figure about half of the image width, head and hands inside the central 60 by 80 percent with free margins. Behind: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Head uncovered, face fully visible. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 1:1 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark, hood up, mask, full body, close-up
```


**Raça: Velado (pele cinza-ardósia, orelhas pontudas), mulher.** Style Reference: skin racial mulher.

### `retrato_brisa_kol.v01.jpg`
- **Tipo:** retrato de NPC (conversa)
- **Salvar em:** `assets/npcs/planicies_de_nareth/`
- **Raça:** Velado (pele cinza-ardósia, orelhas pontudas)
- **Bioma:** Planícies de Nareth

```
Dialogue portrait of Brisa Kol for a 2D dark fantasy RPG: a 23 year old apprentice cartographer with ink stained fingers and dark circles under her eyes. This woman is a Velado with cool slate grey skin on face, neck and hands and subtly pointed ears. Framing: from the thighs up, medium shot with the camera a little pulled back, body turned three quarters, looking straight at the viewer as if in conversation, eye level, centered, the figure about half of the image width, head and hands inside the central 60 by 80 percent with free margins. Behind: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Head uncovered, face fully visible. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 1:1 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark, hood up, mask, full body, close-up
```


**Raça: Cinéreo (pele verde-oliva, 2 presas inferiores curtas), homem.** Style Reference: skin racial homem.

### `retrato_hald_brun.v01.jpg`
- **Tipo:** retrato de NPC (conversa)
- **Salvar em:** `assets/npcs/altos_cinereos/`
- **Raça:** Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Bioma:** Altos Cinéreos

```
Dialogue portrait of Hald Brun for a 2D dark fantasy RPG: a 61 year old sergeant in an old, heavily patched uniform, snow on his shoulders, straight back. This man is a Cinereo with olive green skin, a wide jaw and two short lower tusks. Framing: from the thighs up, medium shot with the camera a little pulled back, body turned three quarters, looking straight at the viewer as if in conversation, eye level, centered, the figure about half of the image width, head and hands inside the central 60 by 80 percent with free margins. Behind: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Head uncovered, face fully visible. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 1:1 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark, hood up, mask, full body, close-up
```


**Raça: Cinéreo (pele verde-oliva, 2 presas inferiores curtas), mulher.** Style Reference: skin racial mulher.

### `retrato_tessa_marn.v01.jpg`
- **Tipo:** retrato de NPC (conversa)
- **Salvar em:** `assets/npcs/terras_do_ocaso/`
- **Raça:** Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Bioma:** Terras do Ocaso

```
Dialogue portrait of Tessa Marn for a 2D dark fantasy RPG: a 26 year old sharp-tongued wagon driver, hair tied back, stained leather work vest, thick leather gloves, a wheel wrench on her belt. This woman is a Cinereo with olive green skin, a wide jaw and two short lower tusks. Framing: from the thighs up, medium shot with the camera a little pulled back, body turned three quarters, looking straight at the viewer as if in conversation, eye level, centered, the figure about half of the image width, head and hands inside the central 60 by 80 percent with free margins. Behind: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Head uncovered, face fully visible. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 1:1 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark, hood up, mask, full body, close-up
```


**Raça: Alvorano (pele dourada, orelhas longas), mulher.** Style Reference: skin racial mulher.

### `retrato_mirela_tav.v01.jpg`
- **Tipo:** retrato de NPC (conversa)
- **Salvar em:** `assets/npcs/confins_do_veu/`
- **Raça:** Alvorano (pele dourada, orelhas longas)
- **Bioma:** Confins do Véu

```
Dialogue portrait of Mirela Tav for a 2D dark fantasy RPG: a 38 year old woman with her hair tied on one side and loose on the other and a calm expression. This woman is an Alvorano with light golden skin and long pointed ears. Framing: from the thighs up, medium shot with the camera a little pulled back, body turned three quarters, looking straight at the viewer as if in conversation, eye level, centered, the figure about half of the image width, head and hands inside the central 60 by 80 percent with free margins. Behind: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Head uncovered, face fully visible. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 1:1 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark, hood up, mask, full body, close-up
```

## 2. Telas de menu (4:3)
**Style Reference (uma vez só):** ANC-01.
### `menu_oficios.v01.jpg`
- **Tipo:** tela de menu
- **Salvar em:** `assets/menu/`
- **Bioma:** neutro (refúgio)
- **Raça:** ninguém aparece

```
A cramped artisan workshop with a scarred anvil, a leather bench, hanging herb bundles, rows of worn tools and a warm forge breathing embers, a half finished blade left on the bench. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. The main object is centered and fully inside the frame. No people. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no people, figures, photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `menu_aventura.v01.jpg`
- **Tipo:** tela de menu
- **Salvar em:** `assets/menu/`
- **Bioma:** neutro (refúgio)
- **Raça:** ninguém aparece

```
A ruined stone road splitting in two, one branch toward a dark dungeon gate half swallowed by the earth, the other toward a tiny distant campfire, a broken signpost at the fork. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. The main object is centered and fully inside the frame. No people. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no people, figures, photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `menu_batalha_guildas.v01.jpg`
- **Tipo:** tela de menu
- **Salvar em:** `assets/menu/`
- **Bioma:** neutro (refúgio)
- **Raça:** ninguém aparece

```
Two torn war banners planted facing each other across a ruined battlefield, broken spears and shields between them, smoke drifting low, a storm gathering. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. The main object is centered and fully inside the frame. No people. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no people, figures, photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `menu_juramento.v01.jpg`
- **Tipo:** tela de menu
- **Salvar em:** `assets/menu/`
- **Bioma:** neutro (refúgio)
- **Raça:** ninguém aparece

```
An old stone altar where many worn leather bracelets and one sword are laid together, melted candles around it, faded cloth strips tied to the stones. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. The main object is centered and fully inside the frame. No people. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no people, figures, photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `menu_grupo.v01.jpg`
- **Tipo:** tela de menu
- **Salvar em:** `assets/menu/`
- **Bioma:** neutro (refúgio)
- **Raça:** ninguém aparece

```
Four different travel packs and weapons resting around a single campfire, four empty log seats, a shared pot steaming. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. The main object is centered and fully inside the frame. No people. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no people, figures, photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `menu_pvp.v01.jpg`
- **Tipo:** tela de menu
- **Salvar em:** `assets/menu/`
- **Bioma:** neutro (refúgio)
- **Raça:** ninguém aparece

```
A circular sand arena sunk inside ancient ruins, two crossed weapons stuck in the ground at its center, broken tiers of stone seats around it. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. The main object is centered and fully inside the frame. No people. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no people, figures, photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `menu_cronica.v01.jpg`
- **Tipo:** tela de menu
- **Salvar em:** `assets/menu/`
- **Bioma:** neutro (refúgio)
- **Raça:** ninguém aparece

```
A huge old chronicle book lying open on a stone lectern, quill, inkwell and broken wax seals beside it, pages filled with faded unreadable marks, loose sheets lifting in the wind. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. The main object is centered and fully inside the frame. No people. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no people, figures, photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `menu_armazem.v01.jpg`
- **Tipo:** tela de menu
- **Salvar em:** `assets/menu/`
- **Bioma:** neutro (refúgio)
- **Raça:** ninguém aparece

```
A low stone storeroom with heavy wooden shelves, locked iron-bound chests, tied sacks, hanging keys and a single lamp. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. The main object is centered and fully inside the frame. No people. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no people, figures, photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `menu_eventos_mundiais.v01.jpg`
- **Tipo:** tela de menu
- **Salvar em:** `assets/menu/`
- **Bioma:** neutro (refúgio)
- **Raça:** ninguém aparece

```
A vast horizon where a huge jagged crack splits the stormy sky over the land, tiny watchtowers lighting signal fires one after another. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. The main object is centered and fully inside the frame. No people. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no people, figures, photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `menu_contratos_ocaso.v01.jpg`
- **Tipo:** tela de menu (contratos)
- **Salvar em:** `assets/menu/`
- **Bioma:** Terras do Ocaso
- **Raça:** Alda Veyr = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/alda_veyr.jpg`

```
The character from attached image 1, Alda Veyr, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The woman stands beside a wooden contract board crowded with torn parchment notices, the writing only faded smudges, pinning a notice with an old knife, a lantern in the muddy refuge yard. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `menu_contratos_vales.v01.jpg`
- **Tipo:** tela de menu (contratos)
- **Salvar em:** `assets/menu/`
- **Bioma:** Vales dos Enforcados
- **Raça:** Dara Venn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/vales_dos_enforcados/dara_venn.jpg`

```
The character from attached image 1, Dara Venn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The woman stands on a rope walkway beside a wooden contract board crowded with torn parchment notices, the writing only faded smudges hung with cords, testing a rope. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `menu_contratos_nareth.v01.jpg`
- **Tipo:** tela de menu (contratos)
- **Salvar em:** `assets/menu/`
- **Bioma:** Planícies de Nareth
- **Raça:** Nera Voss = Alvorano (pele dourada, orelhas longas)
- **Edit Model, anexar:** imagem 1 = `npcs/planicies_de_nareth/nera_voss.jpg`

```
The character from attached image 1, Nera Voss, an Alvorano with light golden skin and long pointed ears, keeps exactly the same face, skin color, hair and clothes. The woman stands at a wind beaten route post beside a wooden contract board crowded with torn parchment notices, the writing only faded smudges weighted with stones, a measuring cord in her hand. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `menu_contratos_varzeas.v01.jpg`
- **Tipo:** tela de menu (contratos)
- **Salvar em:** `assets/menu/`
- **Bioma:** Várzeas Carmesins
- **Raça:** Sera Morn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/varzeas_carmesins/sera_morn.jpg`

```
The character from attached image 1, Sera Morn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The old woman stands on a dike beside a wooden contract board crowded with torn parchment notices, the writing only faded smudges, a heavy flood gate key in her hand. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `menu_contratos_altos.v01.jpg`
- **Tipo:** tela de menu (contratos)
- **Salvar em:** `assets/menu/`
- **Bioma:** Altos Cinéreos
- **Raça:** Maro Keln = Alvorano (pele dourada, orelhas longas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/maro_keln.jpg`

```
The character from attached image 1, Maro Keln, an Alvorano with light golden skin and long pointed ears, keeps exactly the same face, skin color, hair and clothes. The old man stands beside a wooden contract board crowded with torn parchment notices, the writing only faded smudges sheltered by a mountain wall, holding two sealed documents. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `menu_contratos_confins.v01.jpg`
- **Tipo:** tela de menu (contratos)
- **Salvar em:** `assets/menu/`
- **Bioma:** Confins do Véu
- **Raça:** Sera Nol = Velado (pele cinza-ardósia, orelhas pontudas)
- **Edit Model, anexar:** imagem 1 = `npcs/confins_do_veu/sera_nol.jpg`

```
The character from attached image 1, Sera Nol, a Velado with cool slate grey skin on face, neck and hands and subtly pointed ears, keeps exactly the same face, skin color, hair and clothes. The woman stands beside a wooden contract board crowded with torn parchment notices, the writing only faded smudges in grey fog, writing in one of two notebooks. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

## 3. Cenas de mapa sem NPC (4:3)

## 3. Cenas de mapa sem NPC · Terras do Ocaso

**Style Reference (fixe uma vez para o grupo):** abertura da região Terras do Ocaso.

### `placa_antiga.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** nenhum NPC (não anexe retrato)

```
A single ancient cracked stone plaque with a round seal, half buried in dust, deep grooves instead of writing. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a1_t1_2a.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** nenhum NPC (não anexe retrato)

```
A huge soot hand print on a standing stone, unnaturally long fingers, much bigger than any person, ash sticking to it. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a1_t1_2b.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** nenhum NPC (não anexe retrato)

```
Three different sets of soot hand prints climbing tall standing stones, one set unnaturally long. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a1_t1_2c.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** nenhum NPC (não anexe retrato)

```
Rows of standing stones in fog, a lantern left on the ground, a faint silhouette standing far away at the end of the row. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a1_t2_2a.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** nenhum NPC (não anexe retrato)

```
A worn circular groove in a stone floor between two motionless stone guards, one fresh boot print exactly inside the groove. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a1_t2_2b.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** nenhum NPC (não anexe retrato)

```
Stone guards marching in a ruined courtyard, their round all taking the same pose, one gap left in the line. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a1_t2_2c.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** nenhum NPC (não anexe retrato)

```
Seen from behind a broken wall, stone guards crossing a courtyard and turning at an arcade. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. High angle looking down, so the figures feel small and fragile. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a1_t2_2d.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** nenhum NPC (não anexe retrato)

```
Stone guards turning all their heads at once toward a small fallen rock, stepping out of their worn groove. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a1_t2_3a.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** nenhum NPC (não anexe retrato)

```
A complex rope knot on a huge ancient wooden door, half untied, the loose end hanging. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a1_t2_3b.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** nenhum NPC (não anexe retrato)

```
A huge cold wooden door lit by a lantern set close against it, faint frost and dust trembling on the wood. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a1_t2_3c.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** nenhum NPC (não anexe retrato)

```
A cut rope snapping on a huge double door, the left leaf dropping and striking the stone, dust bursting upward. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a1_t2_4a.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** nenhum NPC (não anexe retrato)

```
An exhausted young Cinereo man with a green scarf sits against a wall, a letter slipping from his weakening fingers. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a1_t2_4b.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** nenhum NPC (não anexe retrato)

```
A folded letter falling into a drip puddle, its ink bleeding, a green scarf moving away at the edge of the frame. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a1_t2_4c.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** nenhum NPC (não anexe retrato)

```
A worn coat laid gently over a still seated figure against a wall, a green scarf showing, a folded letter untouched beside a lantern. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a1_t3_3a.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** nenhum NPC (não anexe retrato)

```
A broken stone guardian, split in two halves, standing straight before a chalk line, a lantern lowered on the floor. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Low angle looking up, so the subject feels enormous and oppressive. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a1_t3_3b.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** nenhum NPC (não anexe retrato)

```
A broken stone guardian tilting its head and raising its own empty open hand. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Low angle looking up, so the subject feels enormous and oppressive. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a1_t3_3c.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** nenhum NPC (não anexe retrato)

```
A broken stone guardian in a round hall turning its head to follow an echo that ripples the dust on the walls. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t4_1c.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** nenhum NPC (não anexe retrato)

```
A closed western gate with a small lantern still lit on the outer ring, an oil can on the ground. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t4_7b.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** nenhum NPC (não anexe retrato)

```
A sheet pinned on a refuge wall with rows of days, names being written, a rope, a bell and a fire bucket below. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t4_7c.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** nenhum NPC (não anexe retrato)

```
Twenty villagers arguing late around a lamp in a refuge about where to plant a new post. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```


## 3. Cenas de mapa sem NPC · Vales dos Enforcados

**Style Reference (fixe uma vez para o grupo):** abertura da região Vales dos Enforcados.

### `a2_a_raiz_dos_nomes.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/vales dos enforcados/`
- **Bioma:** Vales dos Enforcados
- **Raça:** nenhum NPC (não anexe retrato)

```
A colossal tree root thick as a house wall, its wet bark covered with hundreds of names scratched with knives, all unreadable, a rusty knife still stuck at hand height beside a frayed rope. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Low angle looking up, so the subject feels enormous and oppressive. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a2_os_tres_volumes.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/vales dos enforcados/`
- **Bioma:** Vales dos Enforcados
- **Raça:** nenhum NPC (não anexe retrato)

```
Three wrapped bundles of clearly different shapes, tied with rough twine, on a plank table inside a rope bridge outpost. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a2_t1_2a.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/vales dos enforcados/`
- **Bioma:** Vales dos Enforcados
- **Raça:** nenhum NPC (não anexe retrato)

```
A heavy taut rope rising out of a green fog abyss, wrapped around a root stump, something heavy at the far end hidden in the mist. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Low angle looking up, so the subject feels enormous and oppressive. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a2_t1_2b.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/vales dos enforcados/`
- **Bioma:** Vales dos Enforcados
- **Raça:** nenhum NPC (não anexe retrato)

```
Three rope ends laid side by side on a plank, cut cleanly and flat. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a2_t1_2c.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/vales dos enforcados/`
- **Bioma:** Vales dos Enforcados
- **Raça:** nenhum NPC (não anexe retrato)

```
A rotten plank bridge collapsing into the gorge, boards spinning down into green fog. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. High angle looking down, so the figures feel small and fragile. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a2_t1_3c.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/vales dos enforcados/`
- **Bioma:** Vales dos Enforcados
- **Raça:** nenhum NPC (não anexe retrato)

```
A hunched hooded figure sawing the lashing of a bridge high above, seen from far below. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Low angle looking up, so the subject feels enormous and oppressive. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a2_t1_4d.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/vales dos enforcados/`
- **Bioma:** Vales dos Enforcados
- **Raça:** nenhum NPC (não anexe retrato)

```
A house wedged into a giant root wider than a gate, where the rope walkways end, old scratched marks on the threshold. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a2_t2_2a.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/vales dos enforcados/`
- **Bioma:** Vales dos Enforcados
- **Raça:** nenhum NPC (não anexe retrato)

```
A giant root covered in carved names trembling, shards of bark falling. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Low angle looking up, so the subject feels enormous and oppressive. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a2_t2_2b.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/vales dos enforcados/`
- **Bioma:** Vales dos Enforcados
- **Raça:** nenhum NPC (não anexe retrato)

```
A lantern left on the ground at the foot of a giant root, lighting one scratched name with a mirrored letter, unreadable. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a2_t2_2c.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/vales dos enforcados/`
- **Bioma:** Vales dos Enforcados
- **Raça:** nenhum NPC (não anexe retrato)

```
Giant roots recoiling from a lantern flame, hissing, opening a way. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a2_t2_3b.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/vales dos enforcados/`
- **Bioma:** Vales dos Enforcados
- **Raça:** nenhum NPC (não anexe retrato)

```
A great sealed door of roots humming open, dust dancing in vibration lines, the seal piece set in its slot. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a2_t2_3c.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/vales dos enforcados/`
- **Bioma:** Vales dos Enforcados
- **Raça:** nenhum NPC (não anexe retrato)

```
A broken gallery balcony above a closed door of roots, seen from the root opening. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. High angle looking down, so the figures feel small and fragile. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a2_t2_4a.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/vales dos enforcados/`
- **Bioma:** Vales dos Enforcados
- **Raça:** nenhum NPC (não anexe retrato)

```
An old journal wrapped in cloth and tied, lying on the ground of a damp root chamber beside a lantern. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a2_t2_4b.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/vales dos enforcados/`
- **Bioma:** Vales dos Enforcados
- **Raça:** nenhum NPC (não anexe retrato)

```
An untouched cot, a cup set upright, a folded cloth and an open journal among perfectly still roots. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a2_t2_4c.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/vales dos enforcados/`
- **Bioma:** Vales dos Enforcados
- **Raça:** nenhum NPC (não anexe retrato)

```
Dry straw bursting into flame in a root passage, the ceiling roots convulsing. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a2_t2_5c.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/vales dos enforcados/`
- **Bioma:** Vales dos Enforcados
- **Raça:** nenhum NPC (não anexe retrato)

```
A path map being sketched in charcoal on the back of a stone plaque, the charcoal stick resting on it. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a2_t2_5d.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/vales dos enforcados/`
- **Bioma:** Vales dos Enforcados
- **Raça:** nenhum NPC (não anexe retrato)

```
Small distant villagers gathered on rope walkways watching creaking ropes and smoke, no wind. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a2_t3_3a.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/vales dos enforcados/`
- **Bioma:** Vales dos Enforcados
- **Raça:** nenhum NPC (não anexe retrato)

```
A weapon laid on lichen before an enormous closing eye on the colossal back of a sleeping creature. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a2_t3_3b.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/vales dos enforcados/`
- **Bioma:** Vales dos Enforcados
- **Raça:** nenhum NPC (não anexe retrato)

```
An enormous eye wide open, one thin root reaching slowly down toward the viewer. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Low angle looking up, so the subject feels enormous and oppressive. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a2_t3_3c.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/vales dos enforcados/`
- **Bioma:** Vales dos Enforcados
- **Raça:** nenhum NPC (não anexe retrato)

```
A narrow ledge along a rock wall beside a colossal sleeping back that rises and falls. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a2_t3_3d.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/vales dos enforcados/`
- **Bioma:** Vales dos Enforcados
- **Raça:** nenhum NPC (não anexe retrato)

```
An enormous open eye reflecting a date carved in bark. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a2_t3_5a.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/vales dos enforcados/`
- **Bioma:** Vales dos Enforcados
- **Raça:** nenhum NPC (não anexe retrato)

```
Watchmen axes biting a wall of wood covered in carved names, sap bleeding over the letters. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```


## 3. Cenas de mapa sem NPC · Planícies de Nareth

**Style Reference (fixe uma vez para o grupo):** abertura da região Planícies de Nareth.

### `a3_tres_pocos.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Bioma:** Planícies de Nareth
- **Raça:** nenhum NPC (não anexe retrato)

```
A small village around a dry well, the very same dirt road leaving it from both sides. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a3_os_tres_volumes.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Bioma:** Planícies de Nareth
- **Raça:** nenhum NPC (não anexe retrato)

```
Three wrapped bundles tied with twine on top of barrels inside a survey tent hung with maps. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a3_t1_2a.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Bioma:** Planícies de Nareth
- **Raça:** nenhum NPC (não anexe retrato)

```
A knotted cord stretched between a tall and a short standing stone in the grassland, a long loose end left over. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a3_t1_2c.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Bioma:** Planícies de Nareth
- **Raça:** nenhum NPC (não anexe retrato)

```
Wagon tracks crossing identical wagon tracks in tall grass, a loop repeating itself. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. High angle looking down, so the figures feel small and fragile. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a3_t1_3a.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Bioma:** Planícies de Nareth
- **Raça:** nenhum NPC (não anexe retrato)

```
A rope hanging into a dry underground stone channel with impossibly straight joints. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. High angle looking down, so the figures feel small and fragile. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a3_t1_3b.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Bioma:** Planícies de Nareth
- **Raça:** nenhum NPC (não anexe retrato)

```
A boy with scraped knees holds out a map folded very small, adults exchanging looks behind him. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a3_t1_3c.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Bioma:** Planícies de Nareth
- **Raça:** nenhum NPC (não anexe retrato)

```
Eighteen villagers walking in a single line through tall grass. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. High angle looking down, so the figures feel small and fragile. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a3_t2_2a.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Bioma:** Planícies de Nareth
- **Raça:** nenhum NPC (não anexe retrato)

```
A tilted stone hall where the floor rises into a wall toward a door, a plumb line pulled sideways. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a3_t2_2b.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Bioma:** Planícies de Nareth
- **Raça:** nenhum NPC (não anexe retrato)

```
A vibrating taut plumb line with a small heavy weight pulled sideways, a dark cut on the thread. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a3_t2_2c.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Bioma:** Planícies de Nareth
- **Raça:** nenhum NPC (não anexe retrato)

```
A thin slit between the joints of an ancient stone wall, dust falling from it. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a3_t2_2d.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Bioma:** Planícies de Nareth
- **Raça:** nenhum NPC (não anexe retrato)

```
A knotted cord lifting by itself toward a plumb line pulled sideways high on a wall. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a3_t2_3a.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Bioma:** Planícies de Nareth
- **Raça:** nenhum NPC (não anexe retrato)

```
A battered notebook open beside a chained ledger by lantern light, the same handwriting in both. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a3_t2_3b.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Bioma:** Planícies de Nareth
- **Raça:** nenhum NPC (não anexe retrato)

```
A thick chained ledger lying open, its lantern flame almost burned out. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a3_t2_3c.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Bioma:** Planícies de Nareth
- **Raça:** nenhum NPC (não anexe retrato)

```
A lever slowly rising as a chained book is lifted away, cracks opening in the floor. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a3_t3_1a.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Bioma:** Planícies de Nareth
- **Raça:** nenhum NPC (não anexe retrato)

```
A plan of an observatory with crosses marked on it, a stone plaque beside it on a tent table. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a3_t3_1c.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Bioma:** Planícies de Nareth
- **Raça:** nenhum NPC (não anexe retrato)

```
A handwritten correction of faded unreadable lines pinned on a tent wall, a small clay jar below it. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a3_t3_3a.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Bioma:** Planícies de Nareth
- **Raça:** nenhum NPC (não anexe retrato)

```
A tall figure with a mantle of metal plates lowers a giant ruler beside a line on the floor. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Low angle looking up, so the subject feels enormous and oppressive. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a3_t3_3b.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Bioma:** Planícies de Nareth
- **Raça:** nenhum NPC (não anexe retrato)

```
The plated figure with a giant ruler searching along floor lines, an unmarked slab left empty. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Low angle looking up, so the subject feels enormous and oppressive. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a3_t3_3c.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Bioma:** Planícies de Nareth
- **Raça:** nenhum NPC (não anexe retrato)

```
Echo rings distorting the air of a vast hall around a tall plated figure. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a3_t3_3d.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Bioma:** Planícies de Nareth
- **Raça:** nenhum NPC (não anexe retrato)

```
A plated figure gliding across a floor whose lines look like the creases of a wrist. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Low angle looking up, so the subject feels enormous and oppressive. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a3_t3_5a.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Bioma:** Planícies de Nareth
- **Raça:** nenhum NPC (não anexe retrato)

```
A barrel used as a speaking platform by a cistern, a silent crowd looking up toward the viewer. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t4_3c.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Bioma:** Planícies de Nareth
- **Raça:** nenhum NPC (não anexe retrato)

```
A council of seven under a map tent, an old person seated waiting at the entrance as the flap is about to close. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```


## 3. Cenas de mapa sem NPC · Várzeas Carmesins

**Style Reference (fixe uma vez para o grupo):** abertura da região Várzeas Carmesins.

### `a4_a_casa_de_edda.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Bioma:** Várzeas Carmesins
- **Raça:** nenhum NPC (não anexe retrato)

```
A poor wooden room where a sick man sleeps, an old iron pipe coming through the window into the bed. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a4_a_noite.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Bioma:** Várzeas Carmesins
- **Raça:** nenhum NPC (não anexe retrato)

```
A swamp village on wooden walkways at night, old pipes running between stilt houses, small distant villagers holding mugs. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a4_os_tres_volumes.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Bioma:** Várzeas Carmesins
- **Raça:** nenhum NPC (não anexe retrato)

```
Three wrapped bundles tied with twine on a damp table inside a flood gate house. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a4_t1_2a.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Bioma:** Várzeas Carmesins
- **Raça:** nenhum NPC (não anexe retrato)

```
A young fisherman lies in red mud, his arm clamped by an old iron pipe, breathing slowly as the water rises. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a4_t1_2b.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Bioma:** Várzeas Carmesins
- **Raça:** nenhum NPC (não anexe retrato)

```
A rock smashing an old iron pipe that spits red water, the clamp opening. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a4_t1_2c.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Bioma:** Várzeas Carmesins
- **Raça:** nenhum NPC (não anexe retrato)

```
An old iron pipe forking among stilt houses, the thick trunk diving under them. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a4_t1_3a.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Bioma:** Várzeas Carmesins
- **Raça:** nenhum NPC (não anexe retrato)

```
A sleeping man's large calloused hand, stained with pitch, lying open on the blanket, fingers starting to close. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a4_t1_4a.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Bioma:** Várzeas Carmesins
- **Raça:** nenhum NPC (não anexe retrato)

```
An angry mob with a hook and torches stopped before a doorway, seen from inside, nobody wanting to speak first. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a4_t1_4b.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Bioma:** Várzeas Carmesins
- **Raça:** nenhum NPC (não anexe retrato)

```
A village woman in a mob slowly lowering her torch, remembering. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a4_t2_2a.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Bioma:** Várzeas Carmesins
- **Raça:** nenhum NPC (não anexe retrato)

```
A mechanical clinical arm with a blunt blade hovering over an empty stained cot with leather straps. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a4_t2_2b.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Bioma:** Várzeas Carmesins
- **Raça:** nenhum NPC (não anexe retrato)

```
Clinical mechanical arms frozen in a dark flooded infirmary, one globe covered, one lantern out. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a4_t2_2c.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Bioma:** Várzeas Carmesins
- **Raça:** nenhum NPC (não anexe retrato)

```
Torn sheets and overturned mattresses, all the mechanical arms descending to tidy them. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a4_t2_2d.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Bioma:** Várzeas Carmesins
- **Raça:** nenhum NPC (não anexe retrato)

```
A mechanical arm patiently measuring over a clinical cot half covered by rising red water. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a4_t2_3b.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Bioma:** Várzeas Carmesins
- **Raça:** nenhum NPC (não anexe retrato)

```
A framed metal instruction sheet under a board of keys, grime half wiped away, unreadable numbered lines. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a4_t2_3d.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Bioma:** Várzeas Carmesins
- **Raça:** nenhum NPC (não anexe retrato)

```
Four piles of patient files under a hanging lamp. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a4_t3_3a.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Bioma:** Várzeas Carmesins
- **Raça:** nenhum NPC (não anexe retrato)

```
A huge organic machine of membranes, tanks and clinical arms turning toward a reading lectern. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a4_t3_3b.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Bioma:** Várzeas Carmesins
- **Raça:** nenhum NPC (não anexe retrato)

```
Clinical arms changing sheets and measuring tanks in one slow rhythm. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a4_t3_3c.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Bioma:** Várzeas Carmesins
- **Raça:** nenhum NPC (não anexe retrato)

```
A thick book slammed shut before many mechanical arms opening in confusion. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Low angle looking up, so the subject feels enormous and oppressive. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a4_t3_3d.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Bioma:** Várzeas Carmesins
- **Raça:** nenhum NPC (não anexe retrato)

```
Organic membranes falling completely still, a coat with copied notes on its lining left in front of them. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a4_t3_5b.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Copiar também como:** `a4_t3_5d.v01.jpg`
- **Bioma:** Várzeas Carmesins
- **Raça:** nenhum NPC (não anexe retrato)

```
A small iron key falling into dark water at the end of a wooden pier. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a4_t3_5c.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Bioma:** Várzeas Carmesins
- **Raça:** nenhum NPC (não anexe retrato)

```
An old woman opens file boxes on a hall floor, families receiving papers. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. High angle looking down, so the figures feel small and fragile. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t4_4c.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Bioma:** Várzeas Carmesins
- **Raça:** nenhum NPC (não anexe retrato)

```
Families around lamplit tables in a stilt house, a woman reading a whole record while others listen. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```


## 3. Cenas de mapa sem NPC · Altos Cinéreos

**Style Reference (fixe uma vez para o grupo):** abertura da região Altos Cinéreos.

### `a5_t1_2a.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** nenhum NPC (não anexe retrato)

```
A rank of old soldiers coats and boots standing in snow on a suspended bridge, one empty gap in the second row. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t1_4c.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** nenhum NPC (não anexe retrato)

```
A single rope stretched between a breaking bridge and a platform of houses being emptied, seen from above, deep abyss below. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. High angle looking down, so the figures feel small and fragile. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t1_4d.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** nenhum NPC (não anexe retrato)

```
A main cable splitting strand by strand, a suspended bridge tilting a hand's width, tiny figures stranded on it. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Low angle looking up, so the subject feels enormous and oppressive. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t2_2c.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** nenhum NPC (não anexe retrato)

```
A clean sharp edged rectangle in thick dust on an archive shelf where a box was recently taken away. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t2_3a.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** nenhum NPC (não anexe retrato)

```
A folded manifesto slipped inside the lining of a coat, faded pencil marks on its back, some crossed out. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t2_3b.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** nenhum NPC (não anexe retrato)

```
The back of a note filled with tallies recalculated three times, each sum larger, unreadable. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t3_3a.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** nenhum NPC (não anexe retrato)

```
A colossus holding up a mountain, an iron spur wedged crooked into its shoulder joint, the load passing wrong through it. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Low angle looking up, so the subject feels enormous and oppressive. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t3_3b.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** nenhum NPC (não anexe retrato)

```
A faceless colossus raising its face toward the viewer, one finger stopped, its bracing arm slightly loosened, fine dust falling. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Low angle looking up, so the subject feels enormous and oppressive. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t3_3c.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** nenhum NPC (não anexe retrato)

```
Seen through a crack in a shaft wall beside a colossus shoulder, a tiny shelter far below with warm lights and kitchen smoke. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. High angle looking down, so the figures feel small and fragile. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t3_5i.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** nenhum NPC (não anexe retrato)

```
Five charcoal rubbings on scraps of cloth laid out in order on a stone floor beside an open coat lining. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. High angle looking down, so the figures feel small and fragile. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_os_tres_volumes.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** nenhum NPC (não anexe retrato)

```
Three old bound volumes stacked on a mountain archive table, a cold lamp, a coil of cable, unreadable. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```


## 3. Cenas de mapa sem NPC · Confins do Véu

**Style Reference (fixe uma vez para o grupo):** abertura da região Confins do Véu.

### `a6_a_porta_sem_casa.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** nenhum NPC (não anexe retrato)

```
A wooden door standing alone on a bare stone foundation in the fog, warm light under it, no house around it. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_a_mesa_para_tres.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** nenhum NPC (não anexe retrato)

```
A table carefully set for three in the middle of the fog, one chair child sized, five stone plaques arranged in a circle beside it. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_o_diario.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** nenhum NPC (não anexe retrato)

```
The closed cover of an old leather diary with a single soot hand print on it. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t1_1a.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** nenhum NPC (não anexe retrato)

```
Two identical open notebooks side by side on a table, two quills, two leather record pouches, unreadable. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t1_1b.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** nenhum NPC (não anexe retrato)

```
Two open notebooks where an entry appears already written before the ink has touched, unreadable. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t1_1c.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** nenhum NPC (não anexe retrato)

```
Two notebooks and two record pouches on a table in grey fog, their shadows falling in different directions. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. High angle looking down, so the figures feel small and fragile. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t1_2a.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** nenhum NPC (não anexe retrato)

```
Footprints leading into a faint ghost of a house: whitewashed walls, an east window, a low table, a small coat hook, growing out of fog. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t1_2b.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** nenhum NPC (não anexe retrato)

```
An old worn stone stair with one step more than before, ending in empty fog, seen from below. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Low angle looking up, so the subject feels enormous and oppressive. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t1_2c.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** nenhum NPC (não anexe retrato)

```
A freshly scratched mark of three strokes and a crooked cut on a worn stone doorstep that looks years old, a knife beside it. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t1_2d.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** nenhum NPC (não anexe retrato)

```
A road ending in a field, a small house foundation with a seven step stair leading nowhere, a cold campfire at its foot. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t1_2e.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** nenhum NPC (não anexe retrato)

```
A warm stone doorstep in a quiet foggy field, faint steam of baking bread with no oven anywhere. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t1_4a.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** nenhum NPC (não anexe retrato)

```
A closed door with warm light beneath it broken by the shadow of two small feet. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t1_4b.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** nenhum NPC (não anexe retrato)

```
An empty room with a made bed and a lamp on a table, a small cloth bird lying on the threshold. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t1_4c.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** nenhum NPC (não anexe retrato)

```
A warm wooden door in the fog, the latch untouched, faint light in the cracks. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t1_5a.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** nenhum NPC (não anexe retrato)

```
Two written sheets compared side by side by a brazier, matching sketches of a stair, a garden and a door. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t1_5b.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** nenhum NPC (não anexe retrato)

```
A small cloth bird with one button eye on a table between two open notebooks. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t1_5c.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** nenhum NPC (não anexe retrato)

```
Six inked dots on paper, the last one lower than the others, a second sheet with identical dots, a quill. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t2_2j.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** nenhum NPC (não anexe retrato)

```
A sheet with one name written in large letters and a smaller line below, unreadable, held by a ferryman's wet hands. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t2_2k.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** nenhum NPC (não anexe retrato)

```
A paper folded in four being opened to reveal a single short line, unreadable, firelight. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t2_2m.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** nenhum NPC (não anexe retrato)

```
A damp rippled roster pulled from a leather pouch by green skinned hands, a patched shift coat behind, unreadable. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t2_2n.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** nenhum NPC (não anexe retrato)

```
A letter in tight accountant handwriting beside a soot covered cracked plaque, a lantern, unreadable. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t2_3a.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** nenhum NPC (não anexe retrato)

```
A neat small record with hours noted beside each line, a dim candle, unreadable. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t2_3b.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** nenhum NPC (não anexe retrato)

```
A hurried plan with few erasures showing a great coupling being broken, a charcoal stick. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t2_3c.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** nenhum NPC (não anexe retrato)

```
A night shift notebook with tea stains, a cold cup, a clock stopped near half past two. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t2_3d.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** nenhum NPC (não anexe retrato)

```
A long table in a lower hall with three bundles: one sealed with wax, one with inky fingerprints, one worn shift notebook. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t2_3e.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** nenhum NPC (não anexe retrato)

```
A dead regent's desk, a steady small handwriting cut off mid page, a chair pushed back, a guttering lamp. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t2_3f.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** nenhum NPC (não anexe retrato)

```
A plan with a risk calculation scrawled in the margin and circled hard, unreadable. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t2_3g.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** nenhum NPC (não anexe retrato)

```
An empty night shift chair before a panel of old cables, a notebook left open, a door slightly ajar. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t2_4a.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** nenhum NPC (não anexe retrato)

```
A table set for three seen from the third place: a small spoon turned for a left hand, a comb with two long hairs. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t2_4b.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** nenhum NPC (não anexe retrato)

```
A circle of stone plaque fragments on the floor with two pieces pulled out, a crack in the ground, air gone still. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t2_4d.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** nenhum NPC (não anexe retrato)

```
A small spoon, a comb and a worn patch on a table where elbows rested, one chair waiting. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t2_4e.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** nenhum NPC (não anexe retrato)

```
A sheet folded in four drawn from under a blanket: measurements on one side, a child's drawing on the other, unreadable. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t2_5a.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** nenhum NPC (não anexe retrato)

```
A drawn plan of a great junction on a table, a door being scratched out, two notebooks beside it. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. High angle looking down, so the figures feel small and fragile. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t2_5c.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** nenhum NPC (não anexe retrato)

```
Stone plaque fragments spread on a table with one missing, a limping trail of prints leading out through a wall. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. High angle looking down, so the figures feel small and fragile. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t3_3b.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** nenhum NPC (não anexe retrato)

```
A looming figure whose cloak is layered old orders, the deepest still wet with ink, two heads overlapping. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Low angle looking up, so the subject feels enormous and oppressive. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t3_4b.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** nenhum NPC (não anexe retrato)

```
A doubled regent figure becomes one and kneels, voiceless and faceless, lamps coming down the steps. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t3_5a.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** nenhum NPC (não anexe retrato)

```
The kneeling regent goes quiet as machines answer from under the floor and farther away, soft calm light. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t3_5b.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** nenhum NPC (não anexe retrato)

```
The kneeling regent lifts a sixth stone plaque with both hands toward the viewer, offering it. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t3_5c.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** nenhum NPC (não anexe retrato)

```
The kneeling regent turns its head from arch to arch, searching for someone who can authorize, confused. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t3_5e.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** nenhum NPC (não anexe retrato)

```
Six identical foggy arches, a taut rope running from the viewer's side straight into a solid wall, one lantern raised. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t3_5f.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** nenhum NPC (não anexe retrato)

```
Six foggy arches, a rope being hauled hand over hand out of one of them by figures seen from behind. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t3_6a.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** nenhum NPC (não anexe retrato)

```
A stone gate where two open notebooks count arrivals, one line recording a man who did not come out. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_os_tres_volumes.v01.jpg`
- **Tipo:** cena de mapa (história, sem NPC)
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** nenhum NPC (não anexe retrato)

```
Three old bound volumes on a registry table in grey fog, two quills, a doubled shadow, unreadable. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

## 4. Cenas com NPC (4:3)

## 4. Cenas com NPC · Terras do Ocaso

**Style Reference (fixe uma vez para o grupo):** abertura da região Terras do Ocaso.

### `a1_t1_6b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** Alda Veyr = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/alda_veyr.jpg`

```
The character from attached image 1, Alda Veyr, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The woman splits coins into two piles on a desk, sliding one pile into an envelope. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a1_t1_3a.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** Ansel Tarn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`

```
The character from attached image 1, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The man drinks from a canteen, sitting beside an overturned cart in a muddy ditch. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a1_t1_3b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** Ansel Tarn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`

```
The character from attached image 1, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The man looks down at his own boots beside a broken cart wheel, evasive, lips pressed. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a1_t1_3c.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** Ansel Tarn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`

```
The character from attached image 1, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The man shows both palms, crossed sideways by two raw rope grooves, a wet sooty cloth lying on his knee. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a1_t1_3d.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** Ansel Tarn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`

```
The character from attached image 1, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The man sits silent, staring at his own open hands resting on his knees. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a1_t1_4a.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** Ansel Tarn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`

```
The character from attached image 1, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The man limps along a long road, leaving the standing stones behind, a second set of footprints beside his. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a1_t1_4b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** Ansel Tarn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`

```
The character from attached image 1, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The man squeezes sideways through a narrow gap between sooty standing stones, soot smearing his shoulders. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a1_t1_4c.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** Ansel Tarn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`

```
The character from attached image 1, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The man waits inside a circle of yellow light under a freshly lit lantern on a roadside post, dark road all around. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a1_t2_4d.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/terras do ocaso/`
- **Copiar também como:** `a1_t2_4e.v01.jpg`
- **Bioma:** Terras do Ocaso
- **Raça:** Ansel Tarn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`

```
The character from attached image 1, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The man sits on a stone in a courtyard, a lantern set on the ground at his feet, head bowed, silent. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a1_t3_5b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** Ansel Tarn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`

```
The character from attached image 1, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The man copies an ancient plaque by the light of three lanterns, tongue between his teeth. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a1_t2_5a.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** Tessa Marn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_tessa_marn.v01.jpg`

```
The character from attached image 1, Tessa Marn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The woman sits on the step of a heavy wooden refuge gate, looking up in the exact moment she understands the bad news, dry eyed, gloves in her lap. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a1_t2_5b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** Tessa Marn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_tessa_marn.v01.jpg`

```
The character from attached image 1, Tessa Marn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The woman holds the nape of her younger brother, a Cinereo man with olive skin, fixing his hair, relief breaking through her anger. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a1_t2_5c.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** Tessa Marn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_tessa_marn.v01.jpg`

```
The character from attached image 1, Tessa Marn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The woman stands dry eyed in the middle of a yard, looking toward the viewer as if at empty hands. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a1_t1_3e.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** Tessa Marn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas); Ansel Tarn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_tessa_marn.v01.jpg`; imagem 2 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`

```
The character from attached image 1, Tessa Marn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The character from attached image 2, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The woman stands at the edge of the ditch holding a wheel wrench, looking down with suspicion at the injured man below. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Low angle looking up, so the subject feels enormous and oppressive. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a1_t3_5c.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** Tessa Marn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas); Vael Orin = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_tessa_marn.v01.jpg`; imagem 2 = `npcs/terras_do_ocaso/vael_orin.jpg`

```
The character from attached image 1, Tessa Marn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The character from attached image 2, Vael Orin, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The woman gives firm orders in an entry hall where a shrouded body will rest, the watchman obeying. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a1_t3_5a.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** Vael Orin = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/vael_orin.jpg`

```
The character from attached image 1, Vael Orin, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The man slides a heavy iron bar across a huge old double door and checks each fitting with his shoulder. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t4_1b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** Vael Orin = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/vael_orin.jpg`

```
The character from attached image 1, Vael Orin, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The watchman points to a plaque by an open propped gate, children sitting in a worn groove in the stone. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```


## 4. Cenas com NPC · Vales dos Enforcados

**Style Reference (fixe uma vez para o grupo):** abertura da região Vales dos Enforcados.

### `a2_t2_3a.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/vales dos enforcados/`
- **Bioma:** Vales dos Enforcados
- **Raça:** Ansel Tarn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`

```
The character from attached image 1, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The man fits a piece of stone seal into a slot with a short, practiced thumb gesture. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a2_t1_1a.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/vales dos enforcados/`
- **Bioma:** Vales dos Enforcados
- **Raça:** Dara Venn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/vales_dos_enforcados/dara_venn.jpg`

```
The character from attached image 1, Dara Venn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The woman sits at a set table with hot soup and an open letter, dropping a length of rope on the wood. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a2_t1_5a.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/vales dos enforcados/`
- **Copiar também como:** `a2_t1_5b.v01.jpg`, `a2_t1_5c.v01.jpg`
- **Bioma:** Vales dos Enforcados
- **Raça:** Dara Venn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/vales_dos_enforcados/dara_venn.jpg`

```
The character from attached image 1, Dara Venn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The woman examines flat cut rope ends lined up on a table, stern. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a2_t1_6b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/vales dos enforcados/`
- **Bioma:** Vales dos Enforcados
- **Raça:** Dara Venn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/vales_dos_enforcados/dara_venn.jpg`

```
The character from attached image 1, Dara Venn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The woman counts coins on her knee beside a route board of stretched strings. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a2_t2_5b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/vales dos enforcados/`
- **Bioma:** Vales dos Enforcados
- **Raça:** Dara Venn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/vales_dos_enforcados/dara_venn.jpg`

```
The character from attached image 1, Dara Venn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The woman closes a journal quickly after half a page, looking toward the distant gorge. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a2_t3_5c.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/vales dos enforcados/`
- **Copiar também como:** `a2_t3_5e.v01.jpg`
- **Bioma:** Vales dos Enforcados
- **Raça:** Dara Venn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/vales_dos_enforcados/dara_venn.jpg`

```
The character from attached image 1, Dara Venn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The woman hammers new nails far apart on a route board laid on the ground, watchmen resting axes on their shoulders. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. High angle looking down, so the figures feel small and fragile. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t4_2c.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/vales dos enforcados/`
- **Bioma:** Vales dos Enforcados
- **Raça:** Dara Venn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/vales_dos_enforcados/dara_venn.jpg`

```
The character from attached image 1, Dara Venn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The woman stands at the head of the longest rope bridge beside a board with two names, a traveller touching it. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a2_t1_1b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/vales dos enforcados/`
- **Bioma:** Vales dos Enforcados
- **Raça:** Iven Raal = Velado (pele cinza-ardósia, orelhas pontudas)
- **Edit Model, anexar:** imagem 1 = `npcs/vales_dos_enforcados/iven_raal.jpg`

```
The character from attached image 1, Iven Raal, a Velado with cool slate grey skin on face, neck and hands and subtly pointed ears, keeps exactly the same face, skin color, hair and clothes. The man arrives breathless, hugging a case of stone plaques. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t4_2b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/vales dos enforcados/`
- **Bioma:** Vales dos Enforcados
- **Raça:** Iven Raal = Velado (pele cinza-ardósia, orelhas pontudas)
- **Edit Model, anexar:** imagem 1 = `npcs/vales_dos_enforcados/iven_raal.jpg`

```
The character from attached image 1, Iven Raal, a Velado with cool slate grey skin on face, neck and hands and subtly pointed ears, keeps exactly the same face, skin color, hair and clothes. The scholar holds stone plaques while villagers stand on walkways reading in turn down the gorge. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a2_t3_5b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/vales dos enforcados/`
- **Bioma:** Vales dos Enforcados
- **Raça:** Iven Raal = Velado (pele cinza-ardósia, orelhas pontudas); Saera Nol = Alvorano (pele dourada, orelhas longas)
- **Edit Model, anexar:** imagem 1 = `npcs/vales_dos_enforcados/iven_raal.jpg`; imagem 2 = `npcs/vales_dos_enforcados/saera_nol.jpg`

```
The character from attached image 1, Iven Raal, a Velado with cool slate grey skin on face, neck and hands and subtly pointed ears, keeps exactly the same face, skin color, hair and clothes. The character from attached image 2, Saera Nol, an Alvorano with light golden skin and long pointed ears, keeps exactly the same face, skin color, hair and clothes. The man dictates by lantern light before a wall of carved names while the woman heats water for exhausted hands. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a2_t3_5d.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/vales dos enforcados/`
- **Bioma:** Vales dos Enforcados
- **Raça:** Iven Raal = Velado (pele cinza-ardósia, orelhas pontudas); Tessa Marn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/vales_dos_enforcados/iven_raal.jpg`; imagem 2 = `npcs/terras_do_ocaso/retrato_tessa_marn.v01.jpg`

```
The character from attached image 1, Iven Raal, a Velado with cool slate grey skin on face, neck and hands and subtly pointed ears, keeps exactly the same face, skin color, hair and clothes. The character from attached image 2, Tessa Marn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. Beyond a wall of carved wood a road appears, the man counts lines with his palm on the bark and the woman watches. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a2_t1_4a.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/vales dos enforcados/`
- **Copiar também como:** `a2_t1_4b.v01.jpg`
- **Bioma:** Vales dos Enforcados
- **Raça:** Orsk Dhal = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/vales_dos_enforcados/retrato_orsk_dhal.v01.jpg`

```
The character from attached image 1, Orsk Dhal, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The man twists rope on a low stool, a second empty stool beside him, quiet warm light. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a2_t1_4c.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/vales dos enforcados/`
- **Bioma:** Vales dos Enforcados
- **Raça:** Orsk Dhal = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/vales_dos_enforcados/retrato_orsk_dhal.v01.jpg`

```
The character from attached image 1, Orsk Dhal, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The man walks ahead toward a gathering on the walkways, a basket of cut rope ends carried along. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a2_t1_4e.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/vales dos enforcados/`
- **Bioma:** Vales dos Enforcados
- **Raça:** Orsk Dhal = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/vales_dos_enforcados/retrato_orsk_dhal.v01.jpg`

```
The character from attached image 1, Orsk Dhal, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The man stares wide eyed at a hidden loop knot just tied on a scrap of rope. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a2_t2_5a.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/vales dos enforcados/`
- **Bioma:** Vales dos Enforcados
- **Raça:** Orsk Dhal = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/vales_dos_enforcados/retrato_orsk_dhal.v01.jpg`

```
The character from attached image 1, Orsk Dhal, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The man wipes his hands on his trousers for a long time before a wrapped journal. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t4_2d.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/vales dos enforcados/`
- **Bioma:** Vales dos Enforcados
- **Raça:** Orsk Dhal = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/vales_dos_enforcados/retrato_orsk_dhal.v01.jpg`

```
The character from attached image 1, Orsk Dhal, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The old man sits on the last plank by a small hut at the bridge head, a wagon approaching. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a2_t1_3a.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/vales dos enforcados/`
- **Bioma:** Vales dos Enforcados
- **Raça:** Ruta = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/vales_dos_enforcados/retrato_ruta.v01.jpg`

```
The character from attached image 1, Ruta, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The woman closes her eyes and tilts her head, trying to remember a smell. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a2_t1_3b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/vales dos enforcados/`
- **Bioma:** Vales dos Enforcados
- **Raça:** Ruta = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/vales_dos_enforcados/retrato_ruta.v01.jpg`

```
The character from attached image 1, Ruta, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The woman listens with her mouth half open beside a thick root scraping the head of a bridge. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a2_t1_3d.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/vales dos enforcados/`
- **Bioma:** Vales dos Enforcados
- **Raça:** Ruta = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/vales_dos_enforcados/retrato_ruta.v01.jpg`

```
The character from attached image 1, Ruta, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The woman sits on a wide walkway well away from the edge, pointing at cut rope ends. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a2_t1_5d.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/vales dos enforcados/`
- **Bioma:** Vales dos Enforcados
- **Raça:** Ruta = Remanescente (humano); Dara Venn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/vales_dos_enforcados/retrato_ruta.v01.jpg`; imagem 2 = `npcs/vales_dos_enforcados/dara_venn.jpg`

```
The character from attached image 1, Ruta, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The character from attached image 2, Dara Venn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The first woman walks past the table without looking at anyone while the other waits for her to leave. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a2_t1_1c.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/vales dos enforcados/`
- **Copiar também como:** `a2_t1_1d.v01.jpg`, `a2_t1_1e.v01.jpg`
- **Bioma:** Vales dos Enforcados
- **Raça:** Tessa Marn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas); Dara Venn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_tessa_marn.v01.jpg`; imagem 2 = `npcs/vales_dos_enforcados/dara_venn.jpg`

```
The character from attached image 1, Tessa Marn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The character from attached image 2, Dara Venn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The two women crouch together pulling a rotten board from the head of a rope bridge. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```


## 4. Cenas com NPC · Planícies de Nareth

**Style Reference (fixe uma vez para o grupo):** abertura da região Planícies de Nareth.

### `a3_t1_2b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Bioma:** Planícies de Nareth
- **Raça:** Ansel Tarn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`

```
The character from attached image 1, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The man answers a calculation with his mouth full, without looking, beside a coil of knotted cord. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a3_t2_3d.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Bioma:** Planícies de Nareth
- **Raça:** Ansel Tarn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`

```
The character from attached image 1, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The man goes straight to a thick ledger chained to a shelf, ignoring everything else. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a3_t2_4a.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Bioma:** Planícies de Nareth
- **Raça:** Ansel Tarn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`

```
The character from attached image 1, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The man gives a small weary smile, face turned to a campfire. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a3_t2_4b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Bioma:** Planícies de Nareth
- **Raça:** Ansel Tarn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`

```
The character from attached image 1, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The man raises his eyes from the embers and searches the viewer's face as if looking for family. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a3_t2_4c.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Bioma:** Planícies de Nareth
- **Raça:** Ansel Tarn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`

```
The character from attached image 1, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The man is frozen while the stick in his hand burns toward his fingers. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a3_t2_4d.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Bioma:** Planícies de Nareth
- **Raça:** Ansel Tarn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`

```
The character from attached image 1, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The man pokes embers with a stick beside a plank shelter, shared bread on a cloth. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a3_t1_4a.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Copiar também como:** `a3_t1_4e.v01.jpg`
- **Bioma:** Planícies de Nareth
- **Raça:** Brisa Kol = Velado (pele cinza-ardósia, orelhas pontudas)
- **Edit Model, anexar:** imagem 1 = `npcs/planicies_de_nareth/retrato_brisa_kol.v01.jpg`

```
The character from attached image 1, Brisa Kol, a Velado with cool slate grey skin on face, neck and hands and subtly pointed ears, keeps exactly the same face, skin color, hair and clothes. The young woman stands up in an open tent before a smudged map, a chair fallen, onlookers outside. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a3_t1_4b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Bioma:** Planícies de Nareth
- **Raça:** Brisa Kol = Velado (pele cinza-ardósia, orelhas pontudas)
- **Edit Model, anexar:** imagem 1 = `npcs/planicies_de_nareth/retrato_brisa_kol.v01.jpg`

```
The character from attached image 1, Brisa Kol, a Velado with cool slate grey skin on face, neck and hands and subtly pointed ears, keeps exactly the same face, skin color, hair and clothes. Her ink stained hand holds a trembling pencil that pierces a blank sheet, her tired face above it. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a3_t1_4d.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Bioma:** Planícies de Nareth
- **Raça:** Brisa Kol = Velado (pele cinza-ardósia, orelhas pontudas)
- **Edit Model, anexar:** imagem 1 = `npcs/planicies_de_nareth/retrato_brisa_kol.v01.jpg`

```
The character from attached image 1, Brisa Kol, a Velado with cool slate grey skin on face, neck and hands and subtly pointed ears, keeps exactly the same face, skin color, hair and clothes. The young woman sits exhausted beside a small child asleep on a roll of canvas, hugging a mug. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a3_t2_2e.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Bioma:** Planícies de Nareth
- **Raça:** Brisa Kol = Velado (pele cinza-ardósia, orelhas pontudas)
- **Edit Model, anexar:** imagem 1 = `npcs/planicies_de_nareth/retrato_brisa_kol.v01.jpg`

```
The character from attached image 1, Brisa Kol, a Velado with cool slate grey skin on face, neck and hands and subtly pointed ears, keeps exactly the same face, skin color, hair and clothes. Her small ink stained fingers already inside a slit between stone joints, a drawing board under her arm. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a3_t3_1b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Bioma:** Planícies de Nareth
- **Raça:** Brisa Kol = Velado (pele cinza-ardósia, orelhas pontudas)
- **Edit Model, anexar:** imagem 1 = `npcs/planicies_de_nareth/retrato_brisa_kol.v01.jpg`

```
The character from attached image 1, Brisa Kol, a Velado with cool slate grey skin on face, neck and hands and subtly pointed ears, keeps exactly the same face, skin color, hair and clothes. The young woman copies maps on top of a barrel outside a tent, in the wind. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a3_t1_5a.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Bioma:** Planícies de Nareth
- **Raça:** Nera Voss = Alvorano (pele dourada, orelhas longas)
- **Edit Model, anexar:** imagem 1 = `npcs/planicies_de_nareth/nera_voss.jpg`

```
The character from attached image 1, Nera Voss, an Alvorano with light golden skin and long pointed ears, keeps exactly the same face, skin color, hair and clothes. The woman writes on a large wall map while three supply wagons roll up to the gate. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a3_t1_5b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Bioma:** Planícies de Nareth
- **Raça:** Nera Voss = Alvorano (pele dourada, orelhas longas)
- **Edit Model, anexar:** imagem 1 = `npcs/planicies_de_nareth/nera_voss.jpg`

```
The character from attached image 1, Nera Voss, an Alvorano with light golden skin and long pointed ears, keeps exactly the same face, skin color, hair and clothes. The woman spreads stone plaques and old routes over barrels, a tired messenger sitting barefoot on the ground. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a3_t3_6a.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Copiar também como:** `a3_t3_6b.v01.jpg`
- **Bioma:** Planícies de Nareth
- **Raça:** Nera Voss = Alvorano (pele dourada, orelhas longas)
- **Edit Model, anexar:** imagem 1 = `npcs/planicies_de_nareth/nera_voss.jpg`

```
The character from attached image 1, Nera Voss, an Alvorano with light golden skin and long pointed ears, keeps exactly the same face, skin color, hair and clothes. The woman measures the same stretch of road again between a gate and a standing stone, noting numbers, a small jar holding down a map nearby. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a3_t3_5c.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Copiar também como:** `a3_t3_5f.v01.jpg`
- **Bioma:** Planícies de Nareth
- **Raça:** Nera Voss = Alvorano (pele dourada, orelhas longas); Talen Orm = Velado (pele cinza-ardósia, orelhas pontudas)
- **Edit Model, anexar:** imagem 1 = `npcs/planicies_de_nareth/nera_voss.jpg`; imagem 2 = `npcs/planicies_de_nareth/talen_orm.jpg`

```
The character from attached image 1, Nera Voss, an Alvorano with light golden skin and long pointed ears, keeps exactly the same face, skin color, hair and clothes. The character from attached image 2, Talen Orm, a Velado with cool slate grey skin on face, neck and hands and subtly pointed ears, keeps exactly the same face, skin color, hair and clothes. Seven villagers enter a tent one by one, the woman with a route book and the man showing a rubbing, the flap closing. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a3_t1_4c.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Bioma:** Planícies de Nareth
- **Raça:** Talen Orm = Velado (pele cinza-ardósia, orelhas pontudas)
- **Edit Model, anexar:** imagem 1 = `npcs/planicies_de_nareth/talen_orm.jpg`

```
The character from attached image 1, Talen Orm, a Velado with cool slate grey skin on face, neck and hands and subtly pointed ears, keeps exactly the same face, skin color, hair and clothes. The man sees a scraped patch on a map by lamplight, a compass still closed in his hand. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a3_t2_5a.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Bioma:** Planícies de Nareth
- **Raça:** Talen Orm = Velado (pele cinza-ardósia, orelhas pontudas)
- **Edit Model, anexar:** imagem 1 = `npcs/planicies_de_nareth/talen_orm.jpg`

```
The character from attached image 1, Talen Orm, a Velado with cool slate grey skin on face, neck and hands and subtly pointed ears, keeps exactly the same face, skin color, hair and clothes. The man draws lines on the tent floor with the tip of a ruler. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a3_t2_5b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Bioma:** Planícies de Nareth
- **Raça:** Talen Orm = Velado (pele cinza-ardósia, orelhas pontudas)
- **Edit Model, anexar:** imagem 1 = `npcs/planicies_de_nareth/talen_orm.jpg`

```
The character from attached image 1, Talen Orm, a Velado with cool slate grey skin on face, neck and hands and subtly pointed ears, keeps exactly the same face, skin color, hair and clothes. The man kneels over a ledger, all drawn lines crossing the same square on the floor. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. High angle looking down, so the figures feel small and fragile. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a3_t3_5d.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Bioma:** Planícies de Nareth
- **Raça:** Talen Orm = Velado (pele cinza-ardósia, orelhas pontudas)
- **Edit Model, anexar:** imagem 1 = `npcs/planicies_de_nareth/talen_orm.jpg`

```
The character from attached image 1, Talen Orm, a Velado with cool slate grey skin on face, neck and hands and subtly pointed ears, keeps exactly the same face, skin color, hair and clothes. The man climbs onto a barrel holding open a large stone rubbing before a doubting crowd. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a3_t3_5b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Copiar também como:** `a3_t3_5e.v01.jpg`
- **Bioma:** Planícies de Nareth
- **Raça:** Talen Orm = Velado (pele cinza-ardósia, orelhas pontudas)
- **Edit Model, anexar:** imagem 1 = `npcs/planicies_de_nareth/talen_orm.jpg`

```
The character from attached image 1, Talen Orm, a Velado with cool slate grey skin on face, neck and hands and subtly pointed ears, keeps exactly the same face, skin color, hair and clothes. The man presses his ring into hot wax on a folded letter inside a tent. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t4_3b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Bioma:** Planícies de Nareth
- **Raça:** Talen Orm = Velado (pele cinza-ardósia, orelhas pontudas)
- **Edit Model, anexar:** imagem 1 = `npcs/planicies_de_nareth/talen_orm.jpg`

```
The character from attached image 1, Talen Orm, a Velado with cool slate grey skin on face, neck and hands and subtly pointed ears, keeps exactly the same face, skin color, hair and clothes. The man holds up freshly printed sheets with drawings and measurements outside a map tent. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a3_t2_1a.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Copiar também como:** `a3_t2_1b.v01.jpg`
- **Bioma:** Planícies de Nareth
- **Raça:** Talen Orm = Velado (pele cinza-ardósia, orelhas pontudas); Kessa Dorn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/planicies_de_nareth/talen_orm.jpg`; imagem 2 = `npcs/planicies_de_nareth/kessa_dorn.jpg`

```
The character from attached image 1, Talen Orm, a Velado with cool slate grey skin on face, neck and hands and subtly pointed ears, keeps exactly the same face, skin color, hair and clothes. The character from attached image 2, Kessa Dorn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. A weight hangs crooked from a string inside a tent while the man studies it and the woman tests a coil of rope. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a3_t1_1a.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Copiar também como:** `a3_t1_1b.v01.jpg`, `a3_t1_1c.v01.jpg`
- **Bioma:** Planícies de Nareth
- **Raça:** Tessa Marn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_tessa_marn.v01.jpg`

```
The character from attached image 1, Tessa Marn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The woman unloads a new wagon that still smells of sawdust, tossing a sack toward the viewer. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a3_t1_5c.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/planicies de nareth/`
- **Copiar também como:** `a3_t1_5d.v01.jpg`
- **Bioma:** Planícies de Nareth
- **Raça:** Tessa Marn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_tessa_marn.v01.jpg`

```
The character from attached image 1, Tessa Marn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The woman sits on a crate pulling off boots caked with red mud, before a large map. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```


## 4. Cenas com NPC · Várzeas Carmesins

**Style Reference (fixe uma vez para o grupo):** abertura da região Várzeas Carmesins.

### `a4_t1_3c.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Bioma:** Várzeas Carmesins
- **Raça:** Ansel Tarn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`

```
The character from attached image 1, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The man kneels and turns a ring on a pipe joint with expert hands. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a4_t2_5b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Bioma:** Várzeas Carmesins
- **Raça:** Ansel Tarn = Remanescente (humano); Ilyan Korr = Hemário (pele terracota ou bordô, 1 par de chifres)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`; imagem 2 = `npcs/varzeas_carmesins/ilyan_korr.jpg`

```
The character from attached image 1, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The character from attached image 2, Ilyan Korr, a Hemario with red terracotta skin and exactly one pair of short natural horns, keeps exactly the same face, skin color, hair and clothes. The first man helps hang files while the second counts again, one numbered gap in the line. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a4_t1_3b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Bioma:** Várzeas Carmesins
- **Raça:** Edda Roan = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/varzeas_carmesins/retrato_edda_roan.v01.jpg`

```
The character from attached image 1, Edda Roan, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The woman hangs a wrung cloth on the bedhead and looks at the viewer without blinking. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a4_t1_3d.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Copiar também como:** `a4_t1_3e.v01.jpg`
- **Bioma:** Várzeas Carmesins
- **Raça:** Edda Roan = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/varzeas_carmesins/retrato_edda_roan.v01.jpg`

```
The character from attached image 1, Edda Roan, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The woman holds a rag patched pipe with both hands beside a man lying in bed. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a4_t1_5b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Copiar também como:** `a4_t1_5d.v01.jpg`
- **Bioma:** Várzeas Carmesins
- **Raça:** Edda Roan = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/varzeas_carmesins/retrato_edda_roan.v01.jpg`

```
The character from attached image 1, Edda Roan, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The woman sits on the step, turning to the wall, a sick man in a corner cot seen through the door. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a4_t2_4a.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Bioma:** Várzeas Carmesins
- **Raça:** Edda Roan = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/varzeas_carmesins/retrato_edda_roan.v01.jpg`

```
The character from attached image 1, Edda Roan, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The woman stands in a flooded corridor lined with pipes, asking for a promise, her eyes on the viewer. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a4_t2_4b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Copiar também como:** `a4_t2_4f.v01.jpg`
- **Bioma:** Várzeas Carmesins
- **Raça:** Edda Roan = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/varzeas_carmesins/retrato_edda_roan.v01.jpg`

```
The character from attached image 1, Edda Roan, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The woman leans her shoulder on a pipe in a flooded corridor, hearing the worst news. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a4_t2_4c.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Bioma:** Várzeas Carmesins
- **Raça:** Edda Roan = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/varzeas_carmesins/retrato_edda_roan.v01.jpg`

```
The character from attached image 1, Edda Roan, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The woman walks alone deeper into the machine corridor where the pipes pulse stronger. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a4_t2_4d.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Copiar também como:** `a4_t2_4e.v01.jpg`
- **Bioma:** Várzeas Carmesins
- **Raça:** Edda Roan = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/varzeas_carmesins/retrato_edda_roan.v01.jpg`

```
The character from attached image 1, Edda Roan, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The woman arrives waist deep in water along a flooded corridor without a lantern. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a4_t3_0a.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Copiar também como:** `a4_t3_0b.v01.jpg`, `a4_t3_0e.v01.jpg`
- **Bioma:** Várzeas Carmesins
- **Raça:** Edda Roan = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/varzeas_carmesins/retrato_edda_roan.v01.jpg`

```
The character from attached image 1, Edda Roan, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. Night at a swamp port, the woman at a bedside whispering, neighbors standing again with mugs. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a4_t3_0c.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Bioma:** Várzeas Carmesins
- **Raça:** Edda Roan = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/varzeas_carmesins/retrato_edda_roan.v01.jpg`

```
The character from attached image 1, Edda Roan, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The woman stands in a doorway, arms crossed over her shawl, searching the viewer's face. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a4_t2_1b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Bioma:** Várzeas Carmesins
- **Raça:** Ilyan Korr = Hemário (pele terracota ou bordô, 1 par de chifres)
- **Edit Model, anexar:** imagem 1 = `npcs/varzeas_carmesins/ilyan_korr.jpg`

```
The character from attached image 1, Ilyan Korr, a Hemario with red terracotta skin and exactly one pair of short natural horns, keeps exactly the same face, skin color, hair and clothes. The man holds a damp coat by a brazier, a folded paper with softened wax slipping open. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a4_t3_5a.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Bioma:** Várzeas Carmesins
- **Raça:** Ilyan Korr = Hemário (pele terracota ou bordô, 1 par de chifres)
- **Edit Model, anexar:** imagem 1 = `npcs/varzeas_carmesins/ilyan_korr.jpg`

```
The character from attached image 1, Ilyan Korr, a Hemario with red terracotta skin and exactly one pair of short natural horns, keeps exactly the same face, skin color, hair and clothes. The man writes an index book in a dry room full of file boxes. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a4_t2_1a.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Copiar também como:** `a4_t2_1c.v01.jpg`
- **Bioma:** Várzeas Carmesins
- **Raça:** Ilyan Korr = Hemário (pele terracota ou bordô, 1 par de chifres); Niva Sol = Alvorano (pele dourada, orelhas longas)
- **Edit Model, anexar:** imagem 1 = `npcs/varzeas_carmesins/ilyan_korr.jpg`; imagem 2 = `npcs/varzeas_carmesins/niva_sol.jpg`

```
The character from attached image 1, Ilyan Korr, a Hemario with red terracotta skin and exactly one pair of short natural horns, keeps exactly the same face, skin color, hair and clothes. The character from attached image 2, Niva Sol, an Alvorano with light golden skin and long pointed ears, keeps exactly the same face, skin color, hair and clothes. The man marks a flooded building on a plan with charcoal while the woman prepares a wet cloth mask. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a4_t2_3c.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Bioma:** Várzeas Carmesins
- **Raça:** Ilyan Korr = Hemário (pele terracota ou bordô, 1 par de chifres); Niva Sol = Alvorano (pele dourada, orelhas longas)
- **Edit Model, anexar:** imagem 1 = `npcs/varzeas_carmesins/ilyan_korr.jpg`; imagem 2 = `npcs/varzeas_carmesins/niva_sol.jpg`

```
The character from attached image 1, Ilyan Korr, a Hemario with red terracotta skin and exactly one pair of short natural horns, keeps exactly the same face, skin color, hair and clothes. The character from attached image 2, Niva Sol, an Alvorano with light golden skin and long pointed ears, keeps exactly the same face, skin color, hair and clothes. The man cries holding papers far from his face while the woman counts files in a low voice. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a4_t2_3a.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Bioma:** Várzeas Carmesins
- **Raça:** Niva Sol = Alvorano (pele dourada, orelhas longas)
- **Edit Model, anexar:** imagem 1 = `npcs/varzeas_carmesins/niva_sol.jpg`

```
The character from attached image 1, Niva Sol, an Alvorano with light golden skin and long pointed ears, keeps exactly the same face, skin color, hair and clothes. The woman counts patient files in four piles under a hanging lamp. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t4_4b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Bioma:** Várzeas Carmesins
- **Raça:** Niva Sol = Alvorano (pele dourada, orelhas longas)
- **Edit Model, anexar:** imagem 1 = `npcs/varzeas_carmesins/niva_sol.jpg`

```
The character from attached image 1, Niva Sol, an Alvorano with light golden skin and long pointed ears, keeps exactly the same face, skin color, hair and clothes. The woman sits on a chair before a sealed flooded door, blanket and glove basin beside her, smooth red water. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a4_t1_1a.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Copiar também como:** `a4_t1_1b.v01.jpg`, `a4_t1_1c.v01.jpg`
- **Bioma:** Várzeas Carmesins
- **Raça:** Sera Morn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/varzeas_carmesins/sera_morn.jpg`

```
The character from attached image 1, Sera Morn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The old woman crosses a swamp river port with tied bundles at the doors, water barrels and loaded boats. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a4_t1_6b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Bioma:** Várzeas Carmesins
- **Raça:** Sera Morn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/varzeas_carmesins/sera_morn.jpg`

```
The character from attached image 1, Sera Morn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The old woman polishes coins on her coat beside a young man with a bandaged forearm ending at the wrist. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a4_t3_1a.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Copiar também como:** `a4_t3_1b.v01.jpg`
- **Bioma:** Várzeas Carmesins
- **Raça:** Sera Morn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/varzeas_carmesins/sera_morn.jpg`

```
The character from attached image 1, Sera Morn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The old woman opens a plan over a barrel at a flood gate on a grim morning. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a4_t3_6a.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Copiar também como:** `a4_t3_6b.v01.jpg`
- **Bioma:** Várzeas Carmesins
- **Raça:** Sera Morn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/varzeas_carmesins/sera_morn.jpg`

```
The character from attached image 1, Sera Morn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The old woman opens the middle flood gate, red water flowing smooth, a folded shawl on a crate. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a4_t1_4c.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Bioma:** Várzeas Carmesins
- **Raça:** Sera Morn = Remanescente (humano); Edda Roan = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/varzeas_carmesins/sera_morn.jpg`; imagem 2 = `npcs/varzeas_carmesins/retrato_edda_roan.v01.jpg`

```
The character from attached image 1, Sera Morn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The character from attached image 2, Edda Roan, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The old woman leads the other one out of a house by the arm, dressed in her coat. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a4_t2_5a.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Bioma:** Várzeas Carmesins
- **Raça:** Sera Morn = Remanescente (humano); Ilyan Korr = Hemário (pele terracota ou bordô, 1 par de chifres)
- **Edit Model, anexar:** imagem 1 = `npcs/varzeas_carmesins/sera_morn.jpg`; imagem 2 = `npcs/varzeas_carmesins/ilyan_korr.jpg`

```
The character from attached image 1, Sera Morn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The character from attached image 2, Ilyan Korr, a Hemario with red terracotta skin and exactly one pair of short natural horns, keeps exactly the same face, skin color, hair and clothes. Paper files hang drying on lines in a closed workshop, the man hanging them while the old woman walks between. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a4_t1_5a.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/varzeas carmesins/`
- **Copiar também como:** `a4_t1_5c.v01.jpg`
- **Bioma:** Várzeas Carmesins
- **Raça:** Sera Morn = Remanescente (humano); Niva Sol = Alvorano (pele dourada, orelhas longas)
- **Edit Model, anexar:** imagem 1 = `npcs/varzeas_carmesins/sera_morn.jpg`; imagem 2 = `npcs/varzeas_carmesins/niva_sol.jpg`

```
The character from attached image 1, Sera Morn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The character from attached image 2, Niva Sol, an Alvorano with light golden skin and long pointed ears, keeps exactly the same face, skin color, hair and clothes. The first woman listens standing with a key in her hand while the second washes her gloves in a basin over a barrel. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```


## 4. Cenas com NPC · Altos Cinéreos

**Style Reference (fixe uma vez para o grupo):** abertura da região Altos Cinéreos.

### `a5_ansel_no_precipicio.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Ansel Tarn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`

```
The character from attached image 1, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The man stands with his back to the viewer at the very edge of a precipice, one hand stretched out, five pale stone plaques lying on the ground behind him. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t3_5b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Ansel Tarn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`

```
The character from attached image 1, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The man cries with rage, fists on his knees, staring at a satchel strap held away from him. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t3_5d.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Ansel Tarn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`

```
The character from attached image 1, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. By a counterweight shaft the man holds out an open hand scored with rope burns, ashamed. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t3_5e.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Ansel Tarn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`

```
The character from attached image 1, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The man holds out an open hand and searches the viewer's face for kinship, a faint campfire memory behind him. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t3_5f.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Ansel Tarn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`

```
The character from attached image 1, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The man stands by a counterweight shaft holding out an open hand, stone plaque splinters spilling from his satchel. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t3_5h.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Ansel Tarn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`

```
The character from attached image 1, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The man steps half a pace closer with an open hand, a pleading tired smile. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t3_5a.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Ansel Tarn = Remanescente (humano); Tessa Marn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`; imagem 2 = `npcs/terras_do_ocaso/retrato_tessa_marn.v01.jpg`

```
The character from attached image 1, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The character from attached image 2, Tessa Marn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. By a counterweight shaft the man receives a satchel and tells everything, head lowered, the young woman listening. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t3_5g.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Ansel Tarn = Remanescente (humano); Tessa Marn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`; imagem 2 = `npcs/terras_do_ocaso/retrato_tessa_marn.v01.jpg`

```
The character from attached image 1, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The character from attached image 2, Tessa Marn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The man holds out an open hand, glancing to the young woman standing a step away. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t1_2b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Hald Brun = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/retrato_hald_brun.v01.jpg`

```
The character from attached image 1, Hald Brun, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The old sergeant salutes with snow on his boots while holding out an open hand, waiting for a seal. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t1_2c.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Hald Brun = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/retrato_hald_brun.v01.jpg`

```
The character from attached image 1, Hald Brun, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The old sergeant runs a finger down a creased roster taken from a leather pouch, shielding it from the snow. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t1_3a.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Hald Brun = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/retrato_hald_brun.v01.jpg`

```
The character from attached image 1, Hald Brun, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The old sergeant kneels in the snow before three sealed orders laid side by side. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t1_3b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Hald Brun = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/retrato_hald_brun.v01.jpg`

```
The character from attached image 1, Hald Brun, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The old sergeant reads a freshly written order above an old red seal, lips moving, a quill beside it. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t1_3c.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Hald Brun = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/retrato_hald_brun.v01.jpg`

```
The character from attached image 1, Hald Brun, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. Sealed orders burning in a brazier, wax hissing and running, the old sergeant's hand stopped just short of the fire. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t1_3d.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Hald Brun = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/retrato_hald_brun.v01.jpg`

```
The character from attached image 1, Hald Brun, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. Inside a small mountain post, the old sergeant opens an iron box with his own key and reads an old order aloud. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t1_4a.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Hald Brun = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/retrato_hald_brun.v01.jpg`

```
The character from attached image 1, Hald Brun, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. A suspended bridge tilting, a thick rope pulled taut through an iron ring on a stone platform, the old sergeant holding the brake. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t1_4e.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Hald Brun = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/retrato_hald_brun.v01.jpg`

```
The character from attached image 1, Hald Brun, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. An old soldier who stood in the snow steps up and seizes a taut rope, the old sergeant watching. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t1_4f.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Hald Brun = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/retrato_hald_brun.v01.jpg`

```
The character from attached image 1, Hald Brun, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The old sergeant spits in his hands and grips a taut rope in the snow with fierce resolve. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t1_6b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Hald Brun = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/retrato_hald_brun.v01.jpg`

```
The character from attached image 1, Hald Brun, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The old sergeant writes a date in an old column of a roster with a trembling hand, the number too large. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t1_4b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Hald Brun = Cinéreo (pele verde-oliva, 2 presas inferiores curtas); Hesa Tor = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/retrato_hald_brun.v01.jpg`; imagem 2 = `npcs/altos_cinereos/hesa_tor.jpg`

```
The character from attached image 1, Hald Brun, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The character from attached image 2, Hesa Tor, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. People crossing a tilting bridge clinging to a rope, the old sergeant last, the woman hauling at the bridge head, the platform behind collapsing. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t1_5d.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Hald Brun = Cinéreo (pele verde-oliva, 2 presas inferiores curtas); Hesa Tor = Cinéreo (pele verde-oliva, 2 presas inferiores curtas); Maro Keln = Alvorano (pele dourada, orelhas longas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/retrato_hald_brun.v01.jpg`; imagem 2 = `npcs/altos_cinereos/hesa_tor.jpg`; imagem 3 = `npcs/altos_cinereos/maro_keln.jpg`

```
The character from attached image 1, Hald Brun, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The character from attached image 2, Hesa Tor, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The character from attached image 3, Maro Keln, an Alvorano with light golden skin and long pointed ears, keeps exactly the same face, skin color, hair and clothes. A yard shared around one brazier, the woman greasing raw rope burned palms, the old sergeant half rising as the old man passes. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t4_5b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Hesa Tor = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/hesa_tor.jpg`

```
The character from attached image 1, Hesa Tor, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The woman hangs from a new cable high above, greasing it, grinning down. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t3_6b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Hesa Tor = Cinéreo (pele verde-oliva, 2 presas inferiores curtas); Maro Keln = Alvorano (pele dourada, orelhas longas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/hesa_tor.jpg`; imagem 2 = `npcs/altos_cinereos/maro_keln.jpg`

```
The character from attached image 1, Hesa Tor, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The character from attached image 2, Maro Keln, an Alvorano with light golden skin and long pointed ears, keeps exactly the same face, skin color, hair and clothes. The woman sits on a table with a bandaged shoulder, complaining, while the old man stands staring at the bandage. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t1_5c.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Maro Keln = Alvorano (pele dourada, orelhas longas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/maro_keln.jpg`

```
The character from attached image 1, Maro Keln, an Alvorano with light golden skin and long pointed ears, keeps exactly the same face, skin color, hair and clothes. The old man pulls out a stool by a brazier, a warped roster dried by the fire on his table. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t2_3e.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Maro Keln = Alvorano (pele dourada, orelhas longas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/maro_keln.jpg`

```
The character from attached image 1, Maro Keln, an Alvorano with light golden skin and long pointed ears, keeps exactly the same face, skin color, hair and clothes. The old man runs a fingernail under a single word on an old note, grave eyes lifted to the viewer. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t2_4a.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Maro Keln = Alvorano (pele dourada, orelhas longas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/maro_keln.jpg`

```
The character from attached image 1, Maro Keln, an Alvorano with light golden skin and long pointed ears, keeps exactly the same face, skin color, hair and clothes. The old man listens without interrupting, taking his hand off a leather case. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t2_4b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Maro Keln = Alvorano (pele dourada, orelhas longas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/maro_keln.jpg`

```
The character from attached image 1, Maro Keln, an Alvorano with light golden skin and long pointed ears, keeps exactly the same face, skin color, hair and clothes. The old man nods while unlocking a leather case, a knowing sorrowful face. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t2_4c.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Maro Keln = Alvorano (pele dourada, orelhas longas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/maro_keln.jpg`

```
The character from attached image 1, Maro Keln, an Alvorano with light golden skin and long pointed ears, keeps exactly the same face, skin color, hair and clothes. The old man stirs a brazier with a poker, speaking with his back turned. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t2_4d.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Maro Keln = Alvorano (pele dourada, orelhas longas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/maro_keln.jpg`

```
The character from attached image 1, Maro Keln, an Alvorano with light golden skin and long pointed ears, keeps exactly the same face, skin color, hair and clothes. The old man slowly closes a door without letting the iron strike, a distant hooded figure breaking bread by the outer wall. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t2_4e.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Maro Keln = Alvorano (pele dourada, orelhas longas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/maro_keln.jpg`

```
The character from attached image 1, Maro Keln, an Alvorano with light golden skin and long pointed ears, keeps exactly the same face, skin color, hair and clothes. The old man sits behind a freshly bolted door, leaning to a lamp to tell a long story. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t2_4f.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Maro Keln = Alvorano (pele dourada, orelhas longas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/maro_keln.jpg`

```
The character from attached image 1, Maro Keln, an Alvorano with light golden skin and long pointed ears, keeps exactly the same face, skin color, hair and clothes. The old man recites with eyes closed, pausing mid sentence. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t3_6a.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Maro Keln = Alvorano (pele dourada, orelhas longas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/maro_keln.jpg`

```
The character from attached image 1, Maro Keln, an Alvorano with light golden skin and long pointed ears, keeps exactly the same face, skin color, hair and clothes. The old man listens with a closed case on his lap, a lone wagon track descending outside the window. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t1_5b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Maro Keln = Alvorano (pele dourada, orelhas longas); Hald Brun = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/maro_keln.jpg`; imagem 2 = `npcs/altos_cinereos/retrato_hald_brun.v01.jpg`

```
The character from attached image 1, Maro Keln, an Alvorano with light golden skin and long pointed ears, keeps exactly the same face, skin color, hair and clothes. The character from attached image 2, Hald Brun, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The old man listens in the wind beside the gap where a storehouse stood, the old sergeant waiting with his hat in his hand. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t1_5a.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Maro Keln = Alvorano (pele dourada, orelhas longas); Sel Ardan = Velado (pele cinza-ardósia, orelhas pontudas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/maro_keln.jpg`; imagem 2 = `npcs/altos_cinereos/sel_ardan.jpg`

```
The character from attached image 1, Maro Keln, an Alvorano with light golden skin and long pointed ears, keeps exactly the same face, skin color, hair and clothes. The character from attached image 2, Sel Ardan, a Velado with cool slate grey skin on face, neck and hands and subtly pointed ears, keeps exactly the same face, skin color, hair and clothes. The old man listens holding two papers while the woman rules a name off a roster, an open flask left on the table edge. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t2_3d.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Maro Keln = Alvorano (pele dourada, orelhas longas); Sel Ardan = Velado (pele cinza-ardósia, orelhas pontudas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/maro_keln.jpg`; imagem 2 = `npcs/altos_cinereos/sel_ardan.jpg`

```
The character from attached image 1, Maro Keln, an Alvorano with light golden skin and long pointed ears, keeps exactly the same face, skin color, hair and clothes. The character from attached image 2, Sel Ardan, a Velado with cool slate grey skin on face, neck and hands and subtly pointed ears, keeps exactly the same face, skin color, hair and clothes. The old man reads a manifesto over the woman's shoulder, then raises a measuring gaze to the viewer. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t2_3f.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Maro Keln = Alvorano (pele dourada, orelhas longas); Sel Ardan = Velado (pele cinza-ardósia, orelhas pontudas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/maro_keln.jpg`; imagem 2 = `npcs/altos_cinereos/sel_ardan.jpg`

```
The character from attached image 1, Maro Keln, an Alvorano with light golden skin and long pointed ears, keeps exactly the same face, skin color, hair and clothes. The character from attached image 2, Sel Ardan, a Velado with cool slate grey skin on face, neck and hands and subtly pointed ears, keeps exactly the same face, skin color, hair and clothes. The woman shows the backs of two sheets covered in faded columns while the old man compares them. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t1_1a.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Sel Ardan = Velado (pele cinza-ardósia, orelhas pontudas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/sel_ardan.jpg`

```
The character from attached image 1, Sel Ardan, a Velado with cool slate grey skin on face, neck and hands and subtly pointed ears, keeps exactly the same face, skin color, hair and clothes. The woman lays a drawing of a seal beside a written record on a cluttered desk and checks them again, lantern light. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t1_1b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Sel Ardan = Velado (pele cinza-ardósia, orelhas pontudas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/sel_ardan.jpg`

```
The character from attached image 1, Sel Ardan, a Velado with cool slate grey skin on face, neck and hands and subtly pointed ears, keeps exactly the same face, skin color, hair and clothes. The woman turns a drawing of a seal against the light, three folders open and closed around her, her stamp left unused. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t1_1c.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Sel Ardan = Velado (pele cinza-ardósia, orelhas pontudas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/sel_ardan.jpg`

```
The character from attached image 1, Sel Ardan, a Velado with cool slate grey skin on face, neck and hands and subtly pointed ears, keeps exactly the same face, skin color, hair and clothes. The woman holds a broken half of a wax seal next to a drawing of a seal on an opened letter. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t2_1b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Sel Ardan = Velado (pele cinza-ardósia, orelhas pontudas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/sel_ardan.jpg`

```
The character from attached image 1, Sel Ardan, a Velado with cool slate grey skin on face, neck and hands and subtly pointed ears, keeps exactly the same face, skin color, hair and clothes. A filled form with a plain dash in the name field, freshly stamped, the woman's hand filing it. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t2_2a.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Sel Ardan = Velado (pele cinza-ardósia, orelhas pontudas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/sel_ardan.jpg`

```
The character from attached image 1, Sel Ardan, a Velado with cool slate grey skin on face, neck and hands and subtly pointed ears, keeps exactly the same face, skin color, hair and clothes. Stacks of numbered archive boxes carried down a tall stone archive, the woman lifting lid after lid. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t2_2b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Sel Ardan = Velado (pele cinza-ardósia, orelhas pontudas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/sel_ardan.jpg`

```
The character from attached image 1, Sel Ardan, a Velado with cool slate grey skin on face, neck and hands and subtly pointed ears, keeps exactly the same face, skin color, hair and clothes. A toppled archive shelf revealing a hidden gap with a table, a pushed back chair and a dry lamp, the woman stopping at the threshold. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t2_3c.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Sel Ardan = Velado (pele cinza-ardósia, orelhas pontudas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/sel_ardan.jpg`

```
The character from attached image 1, Sel Ardan, a Velado with cool slate grey skin on face, neck and hands and subtly pointed ears, keeps exactly the same face, skin color, hair and clothes. The woman lays two old papers side by side inside a new folder marked only with a number. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t2_5b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Sel Ardan = Velado (pele cinza-ardósia, orelhas pontudas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/sel_ardan.jpg`

```
The character from attached image 1, Sel Ardan, a Velado with cool slate grey skin on face, neck and hands and subtly pointed ears, keeps exactly the same face, skin color, hair and clothes. The woman writes on the cover of a folder she had left empty, date and name, unreadable. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t2_5c.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Sel Ardan = Velado (pele cinza-ardósia, orelhas pontudas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/sel_ardan.jpg`

```
The character from attached image 1, Sel Ardan, a Velado with cool slate grey skin on face, neck and hands and subtly pointed ears, keeps exactly the same face, skin color, hair and clothes. The woman fits half a wax seal from a letter against the seal on an old note, the edges joining perfectly. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t3_4b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Sel Ardan = Velado (pele cinza-ardósia, orelhas pontudas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/sel_ardan.jpg`

```
The character from attached image 1, Sel Ardan, a Velado with cool slate grey skin on face, neck and hands and subtly pointed ears, keeps exactly the same face, skin color, hair and clothes. The woman reads an open registry book on her knee, its last pages torn and burned away. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t3_5j.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Sel Ardan = Velado (pele cinza-ardósia, orelhas pontudas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/sel_ardan.jpg`

```
The character from attached image 1, Sel Ardan, a Velado with cool slate grey skin on face, neck and hands and subtly pointed ears, keeps exactly the same face, skin color, hair and clothes. The woman sits on a step with paper on her knee, pencil waiting, crossing out and rewriting. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t3_1a.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Sel Ardan = Velado (pele cinza-ardósia, orelhas pontudas); Hald Brun = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/sel_ardan.jpg`; imagem 2 = `npcs/altos_cinereos/retrato_hald_brun.v01.jpg`

```
The character from attached image 1, Sel Ardan, a Velado with cool slate grey skin on face, neck and hands and subtly pointed ears, keeps exactly the same face, skin color, hair and clothes. The character from attached image 2, Hald Brun, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The woman unrolls a plan of a fortress shaft by a cracked kitchen beam, dust in a bowl of water, the old sergeant at the door. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t3_1b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Sel Ardan = Velado (pele cinza-ardósia, orelhas pontudas); Hald Brun = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/sel_ardan.jpg`; imagem 2 = `npcs/altos_cinereos/retrato_hald_brun.v01.jpg`

```
The character from attached image 1, Sel Ardan, a Velado with cool slate grey skin on face, neck and hands and subtly pointed ears, keeps exactly the same face, skin color, hair and clothes. The character from attached image 2, Hald Brun, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The old sergeant knocks at the door with snowy boots while the woman traces cables converging into one deep shaft. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t2_1a.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Sel Ardan = Velado (pele cinza-ardósia, orelhas pontudas); Maro Keln = Alvorano (pele dourada, orelhas longas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/sel_ardan.jpg`; imagem 2 = `npcs/altos_cinereos/maro_keln.jpg`

```
The character from attached image 1, Sel Ardan, a Velado with cool slate grey skin on face, neck and hands and subtly pointed ears, keeps exactly the same face, skin color, hair and clothes. The character from attached image 2, Maro Keln, an Alvorano with light golden skin and long pointed ears, keeps exactly the same face, skin color, hair and clothes. The woman stamps a room without a number on a map of a mountain fortress while the old man reads a margin note. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t2_5a.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Sel Ardan = Velado (pele cinza-ardósia, orelhas pontudas); Maro Keln = Alvorano (pele dourada, orelhas longas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/sel_ardan.jpg`; imagem 2 = `npcs/altos_cinereos/maro_keln.jpg`

```
The character from attached image 1, Sel Ardan, a Velado with cool slate grey skin on face, neck and hands and subtly pointed ears, keeps exactly the same face, skin color, hair and clothes. The character from attached image 2, Maro Keln, an Alvorano with light golden skin and long pointed ears, keeps exactly the same face, skin color, hair and clothes. The woman presses a folder stamp while the old man stares long at a list of lowland villages. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t3_0c.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Tessa Marn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_tessa_marn.v01.jpg`

```
The character from attached image 1, Tessa Marn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The young woman holds out a wheel wrench toward the viewer, the rope in her other hand. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t3_6c.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Tessa Marn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_tessa_marn.v01.jpg`

```
The character from attached image 1, Tessa Marn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The young woman sits on a doorstep, opening and closing her own hand, not going in. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t3_9b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Tessa Marn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_tessa_marn.v01.jpg`

```
The character from attached image 1, Tessa Marn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The young woman waits beside a loaded wagon at a fork into grey fog, picking an empty bread cloth off a stone. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t3_9c.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Tessa Marn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_tessa_marn.v01.jpg`

```
The character from attached image 1, Tessa Marn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The young woman sits on a milestone turning a broken satchel buckle in her fingers, head down. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t4_5c.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Tessa Marn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_tessa_marn.v01.jpg`

```
The character from attached image 1, Tessa Marn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The woman in an apron stands at the door of a new inn smelling of sawdust, ox wagons stopped, a name board over the door. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t3_0a.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Tessa Marn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas); Ansel Tarn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_tessa_marn.v01.jpg`; imagem 2 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`

```
The character from attached image 1, Tessa Marn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The character from attached image 2, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The breathless young woman with scraped knees throws a knotted piece of hemp rope at the man's feet. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t3_0b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Tessa Marn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas); Ansel Tarn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_tessa_marn.v01.jpg`; imagem 2 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`

```
The character from attached image 1, Tessa Marn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The character from attached image 2, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The young woman glares down at the man over a knotted rope and an unfolded sheet of paper. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t3_0d.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Tessa Marn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas); Ansel Tarn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_tessa_marn.v01.jpg`; imagem 2 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`

```
The character from attached image 1, Tessa Marn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The character from attached image 2, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The young woman stands frozen, eyes wide and not turning, the man silent behind her. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a5_t3_5c.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/altos cinereos/`
- **Bioma:** Altos Cinéreos
- **Raça:** Tessa Marn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas); Ansel Tarn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_tessa_marn.v01.jpg`; imagem 2 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`

```
The character from attached image 1, Tessa Marn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The character from attached image 2, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The young woman holds a satchel over a deep shaft by two fingers while the man falls to his knees. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Low angle looking up, so the subject feels enormous and oppressive. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```


## 4. Cenas com NPC · Confins do Véu

**Style Reference (fixe uma vez para o grupo):** abertura da região Confins do Véu.

### `a6_t3_0a.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** Ansel Tarn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`

```
The character from attached image 1, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The man is pulled out of a window light and falls on stone steps, seen with his wrist held by a single rope. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t3_0b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** Ansel Tarn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`

```
The character from attached image 1, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The man scrapes his boots on the floor like arriving from the street, his freed hand open, calm face. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t3_0d.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** Ansel Tarn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`

```
The character from attached image 1, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The man stands split between two states, half in a stone chamber, half lit by window light with a wind moving his coat. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t3_0f.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** Ansel Tarn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`

```
The character from attached image 1, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The man smiles at someone unseen, wiping his boots at a doorway made of light. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t3_3a.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** Ansel Tarn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`

```
The character from attached image 1, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The man turns his face, hands lifted a finger's width off a stone plaque, the floor cracking. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t3_3c.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** Ansel Tarn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`

```
The character from attached image 1, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The man comes limp like wet clothing as he is pulled, knees scraping the stone floor. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t3_3d.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** Ansel Tarn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`

```
The character from attached image 1, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The man kneels at the center of a chamber before a sixth plaque, a regent figure standing in two places at once. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t3_3f.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** Ansel Tarn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`

```
The character from attached image 1, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The man whips around, a stone plaque slipping from his hands and cracking on the floor. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t3_3g.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** Ansel Tarn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`

```
The character from attached image 1, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The man stands utterly still, lips forming a song, a stone plaque slipping from his fingers. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t3_3h.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** Ansel Tarn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`

```
The character from attached image 1, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The man holds a closed fist to his chest, the corner of a keepsake showing between his fingers. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t3_3i.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** Ansel Tarn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`

```
The character from attached image 1, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The man stops breathing, eyes wet, a faint vision of a small coat on a low hook behind him. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t4_6b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** Ansel Tarn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`

```
The character from attached image 1, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The man sweeps the doorstep of an empty house at morning, repaired benches and copied cards nearby. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t4_6c.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** Ansel Tarn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`

```
The character from attached image 1, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The man sits in one of two chairs by a brazier telling a story to a sleepy family of wagoners. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t3_0e.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** Ansel Tarn = Remanescente (humano); Mirela Tav = Alvorano (pele dourada, orelhas longas)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`; imagem 2 = `npcs/confins_do_veu/retrato_mirela_tav.v01.jpg`

```
The character from attached image 1, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The character from attached image 2, Mirela Tav, an Alvorano with light golden skin and long pointed ears, keeps exactly the same face, skin color, hair and clothes. The man asks very seriously, caught halfway, the woman calmly answering him. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t3_0c.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** Ansel Tarn = Remanescente (humano); Tessa Marn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`; imagem 2 = `npcs/terras_do_ocaso/retrato_tessa_marn.v01.jpg`

```
The character from attached image 1, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The character from attached image 2, Tessa Marn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The woman looks at the man's rope scarred hand placed in her wagon glove, deciding. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t3_6b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** Ansel Tarn = Remanescente (humano); Tessa Marn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`; imagem 2 = `npcs/terras_do_ocaso/retrato_tessa_marn.v01.jpg`

```
The character from attached image 1, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The character from attached image 2, Tessa Marn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The limping man stops at a stone gate to give his name, the woman right behind him. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t2_2f.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** Brisa Kol = Velado (pele cinza-ardósia, orelhas pontudas)
- **Edit Model, anexar:** imagem 1 = `npcs/planicies_de_nareth/retrato_brisa_kol.v01.jpg`

```
The character from attached image 1, Brisa Kol, a Velado with cool slate grey skin on face, neck and hands and subtly pointed ears, keeps exactly the same face, skin color, hair and clothes. The young woman unrolls a map full of crosses on the ground, mud to her knees, a drawing board tied to her chest. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. High angle looking down, so the figures feel small and fragile. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t2_2g.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** Brisa Kol = Velado (pele cinza-ardósia, orelhas pontudas)
- **Edit Model, anexar:** imagem 1 = `npcs/planicies_de_nareth/retrato_brisa_kol.v01.jpg`

```
The character from attached image 1, Brisa Kol, a Velado with cool slate grey skin on face, neck and hands and subtly pointed ears, keeps exactly the same face, skin color, hair and clothes. The young woman waits just outside the firelight holding a map with no folds. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t2_2h.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** Edda Roan = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/varzeas_carmesins/retrato_edda_roan.v01.jpg`

```
The character from attached image 1, Edda Roan, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The woman stands in a shawl by the fire holding a folded paper in a closed fist, a mug offered to her. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t2_2i.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** Edda Roan = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/varzeas_carmesins/retrato_edda_roan.v01.jpg`

```
The character from attached image 1, Edda Roan, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The woman stands rigid across a campfire, staring down at the viewer. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Low angle looking up, so the subject feels enormous and oppressive. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t2_2l.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** Hald Brun = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/altos_cinereos/retrato_hald_brun.v01.jpg`

```
The character from attached image 1, Hald Brun, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The old sergeant walks out from doubled columns with people behind him, out of rank, each carrying a bundle. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t1_3a.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** Mirela Tav = Alvorano (pele dourada, orelhas longas)
- **Edit Model, anexar:** imagem 1 = `npcs/confins_do_veu/retrato_mirela_tav.v01.jpg`

```
The character from attached image 1, Mirela Tav, an Alvorano with light golden skin and long pointed ears, keeps exactly the same face, skin color, hair and clothes. The woman sits with a cabbage in her lap, remembering, a faint bakery queue dissolving in the fog behind her. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t1_3b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** Mirela Tav = Alvorano (pele dourada, orelhas longas)
- **Edit Model, anexar:** imagem 1 = `npcs/confins_do_veu/retrato_mirela_tav.v01.jpg`

```
The character from attached image 1, Mirela Tav, an Alvorano with light golden skin and long pointed ears, keeps exactly the same face, skin color, hair and clothes. The woman shakes soil off a vegetable with calm certainty in her small garden. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t1_3c.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** Mirela Tav = Alvorano (pele dourada, orelhas longas)
- **Edit Model, anexar:** imagem 1 = `npcs/confins_do_veu/retrato_mirela_tav.v01.jpg`

```
The character from attached image 1, Mirela Tav, an Alvorano with light golden skin and long pointed ears, keeps exactly the same face, skin color, hair and clothes. The woman stands up from a bench, pale, holding a sheet of copied phrases. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t2_2d.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** Orsk Dhal = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/vales_dos_enforcados/retrato_orsk_dhal.v01.jpg`

```
The character from attached image 1, Orsk Dhal, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The old ropemaker drops an enormous rope coil by a campfire and stares at his empty hands. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t2_2e.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** Orsk Dhal = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/vales_dos_enforcados/retrato_orsk_dhal.v01.jpg`

```
The character from attached image 1, Orsk Dhal, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The old ropemaker sits by the fire beside the longest rope coil, turning a questioning face to the viewer. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t0_1b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** Tessa Marn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_tessa_marn.v01.jpg`

```
The character from attached image 1, Tessa Marn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The woman beside a wagon tied to two posts with two ropes, wheel wrench on her belt, looking at an empty bread cloth. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t0_1c.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** Tessa Marn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_tessa_marn.v01.jpg`

```
The character from attached image 1, Tessa Marn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The woman sits by a brazier turning a satchel buckle, an empty chair opposite with a notebook and a still quill on it. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t2_0a.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** Tessa Marn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_tessa_marn.v01.jpg`

```
The character from attached image 1, Tessa Marn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The woman speaks through clenched teeth by a campfire among doubled ruins, a faint thread of light between stone plaques. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t2_0b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** Tessa Marn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_tessa_marn.v01.jpg`

```
The character from attached image 1, Tessa Marn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. A burning brand carried toward one of several stone stairs in fog, the woman watching from the fire. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t2_0c.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** Tessa Marn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_tessa_marn.v01.jpg`

```
The character from attached image 1, Tessa Marn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The woman crouches with a lantern close to the ground beside boot prints, one dragging a hurt leg. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t2_2b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** Tessa Marn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_tessa_marn.v01.jpg`

```
The character from attached image 1, Tessa Marn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The woman reins in her wagon before tall columns that appear twice, one set a hand to the side and paler. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t2_2c.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** Tessa Marn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_tessa_marn.v01.jpg`

```
The character from attached image 1, Tessa Marn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The woman holds a green scarf, gazing at its clean side. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t2_4c.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** Tessa Marn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_tessa_marn.v01.jpg`

```
The character from attached image 1, Tessa Marn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. A larger half of bread wrapped corner to corner in a cloth at a third place setting, the woman watching. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t2_4f.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** Tessa Marn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_tessa_marn.v01.jpg`

```
The character from attached image 1, Tessa Marn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. A cloth bird with one button eye tipping over against a tiny bowl, the woman reaching with a spoon. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t2_4g.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** Tessa Marn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_tessa_marn.v01.jpg`

```
The character from attached image 1, Tessa Marn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The woman loosens the knot at her wrist with her teeth and spreads a green scarf on the table. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t2_5b.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** Tessa Marn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_tessa_marn.v01.jpg`

```
The character from attached image 1, Tessa Marn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The woman tells her part with a grave face by the fire, two notebooks writing beside her. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t3_0h.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** Tessa Marn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_tessa_marn.v01.jpg`

```
The character from attached image 1, Tessa Marn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The woman asks without looking at the viewer, lantern light on her hard profile. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t3_5d.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** Tessa Marn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_tessa_marn.v01.jpg`

```
The character from attached image 1, Tessa Marn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The woman takes something from her pocket among lowered lamps before the kneeling regent and a cracked plaque. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t4_6d.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** Tessa Marn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_tessa_marn.v01.jpg`

```
The character from attached image 1, Tessa Marn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The woman drives a wagon with reins in one hand, the other resting open and palm up on her knee. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Close shot: the key detail fills most of the frame, a soft blurred background keeps the place readable. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t3_0g.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** Tessa Marn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas); Ansel Tarn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_tessa_marn.v01.jpg`; imagem 2 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`

```
The character from attached image 1, Tessa Marn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The character from attached image 2, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The woman hauls the man with her back like a stuck wheel, he falls to his knees on the steps. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Medium shot at eye level with a clear foreground, the action in the middle ground and the place receding behind it. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `a6_t3_3e.v01.jpg`
- **Tipo:** cena de história com NPC
- **Salvar em:** `assets/missions/confins do veu/`
- **Bioma:** Confins do Véu
- **Raça:** Tessa Marn = Cinéreo (pele verde-oliva, 2 presas inferiores curtas); Ansel Tarn = Remanescente (humano)
- **Edit Model, anexar:** imagem 1 = `npcs/terras_do_ocaso/retrato_tessa_marn.v01.jpg`; imagem 2 = `npcs/terras_do_ocaso/retrato_ansel_tarn.v01.jpg`

```
The character from attached image 1, Tessa Marn, a Cinereo with olive green skin, a wide jaw and two short lower tusks, keeps exactly the same face, skin color, hair and clothes. The character from attached image 2, Ansel Tarn, a human with rounded ears, keeps exactly the same face, skin color, hair and clothes. The woman walks down and stops three steps from the kneeling man before a doubled regent figure. Setting: A land of thick grey fog where things exist in two slightly misaligned versions, roads leading nowhere, a pale bleached white-grey sky with flat cold sourceless light. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance. Everything important stays inside the frame. The player character is never shown: no player body, arms or hands. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

## 5. Expedição: telas de rota (4:3, paisagem sem pessoas)
### `rota_rotas_sob_a_cinza.v01.jpg`
- **Tipo:** tela de rota da Expedição
- **Salvar em:** `assets/expedicao/`
- **Bioma:** Terras do Ocaso
- **Style Reference (fixe uma vez para o grupo):** abertura da região Terras do Ocaso.

```
An old road with crooked, half buried stone markers along an ash covered slope that has already slid once. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance, a path leading the eye into the distance. No people. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no people, figures, photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `rota_o_que_se_enreda.v01.jpg`
- **Tipo:** tela de rota da Expedição
- **Salvar em:** `assets/expedicao/`
- **Bioma:** Vales dos Enforcados
- **Style Reference (fixe uma vez para o grupo):** abertura da região Vales dos Enforcados.

```
A very long mossy rope bridge vanishing into fog over tangled roots. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance, a path leading the eye into the distance. No people. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no people, figures, photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `rota_medida_do_meridiano.v01.jpg`
- **Tipo:** tela de rota da Expedição
- **Salvar em:** `assets/expedicao/`
- **Bioma:** Planícies de Nareth
- **Style Reference (fixe uma vez para o grupo):** abertura da região Planícies de Nareth.

```
Three tall stone markers almost in line, each leaning its own way. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance, a path leading the eye into the distance. No people. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no people, figures, photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `rota_linhas_de_transferencia.v01.jpg`
- **Tipo:** tela de rota da Expedição
- **Salvar em:** `assets/expedicao/`
- **Bioma:** Várzeas Carmesins
- **Style Reference (fixe uma vez para o grupo):** abertura da região Várzeas Carmesins.

```
Ancient pipes crossing red swamp water like veins, a long dike far away. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance, a path leading the eye into the distance. No people. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no people, figures, photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `rota_carga_sem_fim.v01.jpg`
- **Tipo:** tela de rota da Expedição
- **Salvar em:** `assets/expedicao/`
- **Bioma:** Altos Cinéreos
- **Style Reference (fixe uma vez para o grupo):** abertura da região Altos Cinéreos.

```
Old cables and wooden supports over an abyss, carrying the weight of a whole mountain. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Wide establishing shot with layered depth: a dark foreground element framing one side, the subject in the middle ground, the landscape fading into the distance, a path leading the eye into the distance. No people. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 4:3 --stylize 150 --no people, figures, photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

## 6. Expedição: chefes (1:1, monstro grande)
### `chefe_rotas_sob_a_cinza.v01.jpg`
- **Tipo:** chefe da Expedição
- **Salvar em:** `assets/expedicao/`
- **Bioma:** Terras do Ocaso
- **Raça:** criatura
- **Style Reference (fixe uma vez para o grupo):** abertura da região Terras do Ocaso.

```
A huge ancient gate guardian with a face caked in ash, standing watch before an arch that protects nothing. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Very low angle, monumental colossal scale, the whole creature inside the frame with a safety margin, weak key light from the upper left, thin cold rim light from behind, deep shadows. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 1:1 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `chefe_o_que_se_enreda.v01.jpg`
- **Tipo:** chefe da Expedição
- **Salvar em:** `assets/expedicao/`
- **Bioma:** Vales dos Enforcados
- **Raça:** criatura
- **Style Reference (fixe uma vez para o grupo):** abertura da região Vales dos Enforcados.

```
A hunched creature carving marks on wooden tags, hundreds of hanging tags around it. Setting: A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin pale grey-green light filtering down. Very low angle, monumental colossal scale, the whole creature inside the frame with a safety margin, weak key light from the upper left, thin cold rim light from behind, deep shadows. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 1:1 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `chefe_medida_do_meridiano.v01.jpg`
- **Tipo:** chefe da Expedição
- **Salvar em:** `assets/expedicao/`
- **Bioma:** Planícies de Nareth
- **Raça:** criatura
- **Style Reference (fixe uma vez para o grupo):** abertura da região Planícies de Nareth.

```
A tall measuring guardian built of stone plates and plumb lines, holding a long ruler. Setting: A vast dark grassland bent by howling wind, rows of standing stones that are too straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light. Very low angle, monumental colossal scale, the whole creature inside the frame with a safety margin, weak key light from the upper left, thin cold rim light from behind, deep shadows. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 1:1 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `chefe_linhas_de_transferencia.v01.jpg`
- **Tipo:** chefe da Expedição
- **Salvar em:** `assets/expedicao/`
- **Bioma:** Várzeas Carmesins
- **Raça:** criatura
- **Style Reference (fixe uma vez para o grupo):** abertura da região Várzeas Carmesins.

```
A massive pumping machine creature of rusted pipes, valves and membranes rising from the red water. Setting: A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a dull crimson haze. Very low angle, monumental colossal scale, the whole creature inside the frame with a safety margin, weak key light from the upper left, thin cold rim light from behind, deep shadows. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 1:1 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `chefe_carga_sem_fim.v01.jpg`
- **Tipo:** chefe da Expedição
- **Salvar em:** `assets/expedicao/`
- **Bioma:** Altos Cinéreos
- **Raça:** criatura
- **Style Reference (fixe uma vez para o grupo):** abertura da região Altos Cinéreos.

```
A colossal porter creature of black basalt, rusted cables and old supports, bent under an impossibly huge load grown into its back, hands gripping cables that cut into its shoulders. Setting: Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds. Very low angle, monumental colossal scale, the whole creature inside the frame with a safety margin, weak key light from the upper left, thin cold rim light from behind, deep shadows. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 1:1 --stylize 150 --no photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

## 7. Monstros (1:1, um por imagem)
**Style Reference (fixe uma vez para o grupo):** abertura da região Terras do Ocaso.
### `repetidor.geral.v01.jpg`
- **Tipo:** monstro (Comum)
- **Salvar em:** `assets/monsters/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** criatura

```
A hollow human-shaped figure two meters tall made of the dull matter of the ruin, arms far too long, one raised at the top of a hammering gesture, a thumbprint dent instead of a face. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Full view, slightly below eye level, close and threatening, the whole subject inside the frame with a safety margin, emerging from darkness, weak key light from the upper left, thin cold rim light from behind, almost no fill light. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 1:1 --stylize 150 --no ghost, translucent, skull, demon, flames, aura, runes, photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `marcador.geral.v01.jpg`
- **Tipo:** monstro (Comum)
- **Salvar em:** `assets/monsters/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** criatura

```
A tall thin silhouette like a measuring rod, 2.4 meters, one long arm always pointing sideways, plumb line threads hanging, tips scratching straight lines on the ground. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Full view, slightly below eye level, close and threatening, the whole subject inside the frame with a safety margin, emerging from darkness, weak key light from the upper left, thin cold rim light from behind, almost no fill light. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 1:1 --stylize 150 --no ghost, translucent, skull, demon, flames, aura, runes, photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `guarda_repetida.geral.v01.jpg`
- **Tipo:** monstro (Comum)
- **Salvar em:** `assets/monsters/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** criatura

```
A wide heavy figure in the perfect stance of an ancient guard, holding a shield of its own matter cracked down the middle, head turning late. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Full view, slightly below eye level, close and threatening, the whole subject inside the frame with a safety margin, emerging from darkness, weak key light from the upper left, thin cold rim light from behind, almost no fill light. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 1:1 --stylize 150 --no ghost, translucent, skull, demon, flames, aura, runes, photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `carregador_repetido.geral.v01.jpg`
- **Tipo:** monstro (Comum)
- **Salvar em:** `assets/monsters/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** criatura

```
A body bent under an invisible weight, arms locked overhead, thick crooked legs, the ground cracking beneath. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Full view, slightly below eye level, close and threatening, the whole subject inside the frame with a safety margin, emerging from darkness, weak key light from the upper left, thin cold rim light from behind, almost no fill light. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 1:1 --stylize 150 --no ghost, translucent, skull, demon, flames, aura, runes, photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `multidao_repetida.geral.v01.jpg`
- **Tipo:** monstro (Elite)
- **Salvar em:** `assets/monsters/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** criatura

```
Six to eight faceless human figures fused shoulder to shoulder, each repeating a different gesture out of rhythm, all heads turned to the viewer. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Full view, low angle, looming over the viewer, the whole subject inside the frame with a safety margin, emerging from darkness, weak key light from the upper left, thin cold rim light from behind, almost no fill light. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 1:1 --stylize 150 --no ghost, translucent, skull, demon, flames, aura, runes, photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `escriba_repetido.geral.v01.jpg`
- **Tipo:** monstro (Elite)
- **Salvar em:** `assets/monsters/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** criatura

```
A figure seated on nothing, hunched over a tablet that is not there, far too long fingers scratching the air and leaving the same marks on the ground. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Full view, low angle, looming over the viewer, the whole subject inside the frame with a safety margin, emerging from darkness, weak key light from the upper left, thin cold rim light from behind, almost no fill light. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 1:1 --stylize 150 --no ghost, translucent, skull, demon, flames, aura, runes, photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `mestre_de_turno.geral.v01.jpg`
- **Tipo:** monstro (Chefe)
- **Salvar em:** `assets/monsters/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** criatura

```
A large upright figure, one arm ending in a hammer, the other raised in command, a chain of token plates around the neck, smaller hollow figures assembling behind. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Full view, very low angle, monumental scale, the whole subject inside the frame with a safety margin, emerging from darkness, weak key light from the upper left, thin cold rim light from behind, almost no fill light. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 1:1 --stylize 150 --no ghost, translucent, skull, demon, flames, aura, runes, photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `o_que_aguarda_resposta.geral.v01.jpg`
- **Tipo:** monstro (Chefe)
- **Salvar em:** `assets/monsters/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** criatura

```
An immense kneeling faceless figure built in layers, both arms holding out a smooth blank plate, fingertip dents where a face should be. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Full view, very low angle, monumental scale, the whole subject inside the frame with a safety margin, emerging from darkness, weak key light from the upper left, thin cold rim light from behind, almost no fill light. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 1:1 --stylize 150 --no ghost, translucent, skull, demon, flames, aura, runes, photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `o_compasso.geral.v01.jpg`
- **Tipo:** monstro (Chefe)
- **Salvar em:** `assets/monsters/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** criatura

```
A towering pulsing column like a low tower, built of arms, shoulders, tools and plates, the ground sunken around it. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Full view, very low angle, monumental scale, the whole subject inside the frame with a safety margin, emerging from darkness, weak key light from the upper left, thin cold rim light from behind, almost no fill light. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 1:1 --stylize 150 --no ghost, translucent, skull, demon, flames, aura, runes, photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `lapide_sem_nome.cripta.v01.jpg`
- **Tipo:** monstro (Objeto de masmorra)
- **Salvar em:** `assets/monsters/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** criatura

```
A tall smooth grey funerary slab, slightly tilted, with no inscription at all, fine cracks, dry soot crust, inside a raw stone crypt. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Full view, slightly low angle, a still object with no face and no limbs, the whole subject inside the frame with a safety margin, emerging from darkness, weak key light from the upper left, thin cold rim light from behind, almost no fill light. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 1:1 --stylize 150 --no ghost, translucent, skull, demon, flames, aura, runes, photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `condutor_guarda.galerias.v01.jpg`
- **Tipo:** monstro (Objeto de masmorra)
- **Salvar em:** `assets/monsters/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** criatura

```
A wall mounted conductor unit of dark stone and tarnished metal with joints and a central rod, spotless, inside an ancient orderly gallery. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Full view, slightly low angle, a still object with no face and no limbs, the whole subject inside the frame with a safety margin, emerging from darkness, weak key light from the upper left, thin cold rim light from behind, almost no fill light. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 1:1 --stylize 150 --no ghost, translucent, skull, demon, flames, aura, runes, photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

### `fragmento_guarda.galerias.v01.jpg`
- **Tipo:** monstro (Objeto de masmorra)
- **Salvar em:** `assets/monsters/terras do ocaso/`
- **Bioma:** Terras do Ocaso
- **Raça:** criatura

```
An angular chipped block of dark stone with one smooth face, resting inactive on the floor before a sealed round door in an ancient gallery. Setting: A burned dead land: soot-black ruins, charred trees like black fingers, faint dying embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low rust-copper twilight glow on the horizon. Full view, slightly low angle, a still object with no face and no limbs, the whole subject inside the frame with a safety margin, emerging from darkness, weak key light from the upper left, thin cold rim light from behind, almost no fill light. Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer on the silhouette, flat painted colors with subtle texture, muted earthy desaturated palette, strong chiaroscuro, most of the image in dark values, one single point of strongest contrast on the subject. --ar 1:1 --stylize 150 --no ghost, translucent, skull, demon, flames, aura, runes, photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark
```

