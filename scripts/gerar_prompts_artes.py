"""Gera docs/PROMPTS_ARTES_MIDJOURNEY.md (prompts V9 separados por tipo de imagem).

Rodar na raiz do projeto: ``python scripts/gerar_prompts_artes.py``.
"""

# ruff: noqa: E501  (textos de prompt ficam em uma linha)

REGIONS = {
    "tdo": (
        "Terras do Ocaso",
        "terras do ocaso",
        "A burned dead land: soot-black ruins, charred trees like black fingers, faint dying "
        "embers, ash falling like slow snow, under a smoky ash-grey sky torn by a low "
        "rust-copper twilight glow on the horizon",
    ),
    "vales": (
        "Vales dos Enforcados",
        "vales dos enforcados",
        "A suffocating dark gorge: dripping rotten wood, rope walkways, giant strangling roots, "
        "things hanging in the dark, sickly green fog, the sky almost hidden by roots with thin "
        "pale grey-green light filtering down",
    ),
    "nareth": (
        "Planícies de Nareth",
        "planicies de nareth",
        "A vast dark grassland bent by howling wind, rows of standing stones that are too "
        "straight, a dramatic storm sky at dusk with towering clouds and shafts of cold pale light",
    ),
    "varzeas": (
        "Várzeas Carmesins",
        "varzeas carmesins",
        "A blood-red iron swamp: a sunken ancient clinical facility, rusted stretchers in the "
        "mud, cracked tiles among dead reeds, stilt houses and old pipes, a low heavy sky with a "
        "dull crimson haze",
    ),
    "altos": (
        "Altos Cinéreos",
        "altos cinereos",
        "Black basalt mountains in endless wind: bottomless abysses, groaning suspended bridges, "
        "cables and huge counterweights in the void, snow, a high steel-grey sky with torn clouds",
    ),
    "confins": (
        "Confins do Véu",
        "confins do veu",
        "A land of thick grey fog where things exist in two slightly misaligned versions, roads "
        "leading nowhere, a pale bleached white-grey sky with flat cold sourceless light",
    ),
}
ACT_REGION = dict(enumerate(("tdo", "vales", "nareth", "varzeas", "altos", "confins"), start=1))

RACES = {
    "REM": "Remanescente (humano)",
    "VEL": "Velado (pele cinza-ardósia, orelhas pontudas)",
    "CIN": "Cinéreo (pele verde-oliva, 2 presas inferiores curtas)",
    "HEM": "Hemário (pele terracota ou bordô, 1 par de chifres)",
    "ALV": "Alvorano (pele dourada, orelhas longas)",
}
TRAITS = {
    "REM": "a human with rounded ears",
    "VEL": "a Velado with cool slate grey skin on face, neck and hands and subtly pointed ears",
    "CIN": "a Cinereo with olive green skin, a wide jaw and two short lower tusks",
    "HEM": "a Hemario with red terracotta skin and exactly one pair of short natural horns",
    "ALV": "an Alvorano with light golden skin and long pointed ears",
}

# chave: (nome, raça, sexo, pasta do retrato, arquivo que já existe ou None, visual)
T, V, N, Z, A, C = (
    "terras_do_ocaso",
    "vales_dos_enforcados",
    "planicies_de_nareth",
    "varzeas_carmesins",
    "altos_cinereos",
    "confins_do_veu",
)
PEOPLE = {
    "ansel": ("Ansel Tarn", "REM", "homem", T, None,
              "a 44 year old man with a gentle, very tired face, short greying stubble, a worn "
              "patched travel coat, a satchel strap and a small battered notebook"),
    "tessa": ("Tessa Marn", "CIN", "mulher", T, None,
              "a 26 year old sharp-tongued wagon driver, hair tied back, stained leather work "
              "vest, thick leather gloves, a wheel wrench on her belt"),
    "ruta": ("Ruta", "REM", "mulher", V, None,
             "a frightened middle aged rope bridge walker, patched shawl, wary eyes"),
    "orsk": ("Orsk Dhal", "REM", "homem", V, None,
             "a 67 year old ropemaker with huge wounded hands, coils of rope on his shoulder and "
             "sunken eyes"),
    "brisa": ("Brisa Kol", "VEL", "mulher", N, None,
              "a 23 year old apprentice cartographer with ink stained fingers and dark circles "
              "under her eyes"),
    "edda": ("Edda Roan", "REM", "mulher", Z, None,
             "a 39 year old woman with rolled up sleeves, a simple shawl and the firm posture of "
             "someone who has not slept for weeks"),
    "hald": ("Hald Brun", "CIN", "homem", A, None,
             "a 61 year old sergeant in an old, heavily patched uniform, snow on his shoulders, "
             "straight back"),
    "mirela": ("Mirela Tav", "ALV", "mulher", C, None,
               "a 38 year old woman with her hair tied on one side and loose on the other and a "
               "calm expression"),
    "sera_nol": ("Sera Nol", "VEL", "mulher", C, "sera_nol", "the vigil coordinator"),
    "alda": ("Alda Veyr", "REM", "mulher", T, "alda_veyr", "the refuge keeper"),
    "vael": ("Vael Orin", "REM", "homem", T, "vael_orin", "the watchman"),
    "oren": ("Oren Cal", "VEL", "homem", T, "oren_cal", "the archivist"),
    "dara": ("Dara Venn", "CIN", "mulher", V, "dara_venn", "the rope route keeper"),
    "iven": ("Iven Raal", "VEL", "homem", V, "iven_raal", "the scholar"),
    "saera": ("Saera Nol", "ALV", "mulher", V, "saera_nol", "the healer"),
    "nera": ("Nera Voss", "ALV", "mulher", N, "nera_voss", "the route chief"),
    "talen": ("Talen Orm", "VEL", "homem", N, "talen_orm", "the surveyor"),
    "kessa": ("Kessa Dorn", "CIN", "mulher", N, "kessa_dorn", "the craftswoman"),
    "sera": ("Sera Morn", "REM", "mulher", Z, "sera_morn", "the old keeper of the flood gate keys"),
    "ilyan": ("Ilyan Korr", "HEM", "homem", Z, "ilyan_korr", "the record keeper"),
    "niva": ("Niva Sol", "ALV", "mulher", Z, "niva_sol", "the alchemist"),
    "maro": ("Maro Keln", "ALV", "homem", A, "maro_keln", "the old man"),
    "sel": ("Sel Ardan", "VEL", "mulher", A, "sel_ardan", "the archivist"),
    "hesa": ("Hesa Tor", "CIN", "mulher", A, "hesa_tor", "the mountain woman"),
}

FRAMING = {
    "close": "Close shot: the key detail fills most of the frame, a soft blurred background "
    "keeps the place readable",
    "medium": "Medium shot at eye level with a clear foreground, the action in the middle ground "
    "and the place receding behind it",
    "wide": "Wide establishing shot with layered depth: a dark foreground element framing one "
    "side, the subject in the middle ground, the landscape fading into the distance",
    "low": "Low angle looking up, so the subject feels enormous and oppressive",
    "high": "High angle looking down, so the figures feel small and fragile",
}
LOOK = (
    "Hand-drawn 2D dark fantasy game illustration with clean fine ink outlines, slightly firmer "
    "on the silhouette, flat painted colors with subtle texture, muted earthy desaturated "
    "palette, strong chiaroscuro, most of the image in dark values, one single point of "
    "strongest contrast on the subject"
)
NO = "photorealistic, 3d render, anime, chibi, glowing eyes, neon, text, letters, watermark"

# ---------------------------------------------------------------- menus
MENUS = """
oficios|A cramped artisan workshop with a scarred anvil, a leather bench, hanging herb bundles, rows of worn tools and a warm forge breathing embers, a half finished blade left on the bench
aventura|A ruined stone road splitting in two, one branch toward a dark dungeon gate half swallowed by the earth, the other toward a tiny distant campfire, a broken signpost at the fork
batalha_guildas|Two torn war banners planted facing each other across a ruined battlefield, broken spears and shields between them, smoke drifting low, a storm gathering
juramento|An old stone altar where many worn leather bracelets and one sword are laid together, melted candles around it, faded cloth strips tied to the stones
grupo|Four different travel packs and weapons resting around a single campfire, four empty log seats, a shared pot steaming
pvp|A circular sand arena sunk inside ancient ruins, two crossed weapons stuck in the ground at its center, broken tiers of stone seats around it
cronica|A huge old chronicle book lying open on a stone lectern, quill, inkwell and broken wax seals beside it, pages filled with faded unreadable marks, loose sheets lifting in the wind
armazem|A low stone storeroom with heavy wooden shelves, locked iron-bound chests, tied sacks, hanging keys and a single lamp
eventos_mundiais|A vast horizon where a huge jagged crack splits the stormy sky over the land, tiny watchtowers lighting signal fires one after another
"""

# ---------------------------------------------------------------- cenas
# região|arquivos (sem .v01.jpg)|enquadramento|pessoas|cena
# Regra: o personagem do jogador nunca aparece; só rastros e objetos.
SCENES = """
tdo|placa_antiga|close||A single ancient cracked stone plaque with a round seal, half buried in dust, deep grooves instead of writing
vales|a2_a_raiz_dos_nomes|low||A colossal tree root thick as a house wall, its wet bark covered with hundreds of names scratched with knives, all unreadable, a rusty knife still stuck at hand height beside a frayed rope
vales|a2_os_tres_volumes|close||Three wrapped bundles of clearly different shapes, tied with rough twine, on a plank table inside a rope bridge outpost
nareth|a3_tres_pocos|wide||A small village around a dry well, the very same dirt road leaving it from both sides
nareth|a3_os_tres_volumes|close||Three wrapped bundles tied with twine on top of barrels inside a survey tent hung with maps
varzeas|a4_a_casa_de_edda|medium||A poor wooden room where a sick man sleeps, an old iron pipe coming through the window into the bed
varzeas|a4_a_noite|wide||A swamp village on wooden walkways at night, old pipes running between stilt houses, small distant villagers holding mugs
varzeas|a4_os_tres_volumes|close||Three wrapped bundles tied with twine on a damp table inside a flood gate house
altos|a5_ansel_no_precipicio|wide|ansel|The man stands with his back to the viewer at the very edge of a precipice, one hand stretched out, five pale stone plaques lying on the ground behind him
confins|a6_a_porta_sem_casa|medium||A wooden door standing alone on a bare stone foundation in the fog, warm light under it, no house around it
confins|a6_a_mesa_para_tres|medium||A table carefully set for three in the middle of the fog, one chair child sized, five stone plaques arranged in a circle beside it
confins|a6_o_diario|close||The closed cover of an old leather diary with a single soot hand print on it
tdo|a1_t1_2a|close||A huge soot hand print on a standing stone, unnaturally long fingers, much bigger than any person, ash sticking to it
tdo|a1_t1_2b|medium||Three different sets of soot hand prints climbing tall standing stones, one set unnaturally long
tdo|a1_t1_2c|wide||Rows of standing stones in fog, a lantern left on the ground, a faint silhouette standing far away at the end of the row
tdo|a1_t1_3a|medium|ansel|The man drinks from a canteen, sitting beside an overturned cart in a muddy ditch
tdo|a1_t1_3b|close|ansel|The man looks down at his own boots beside a broken cart wheel, evasive, lips pressed
tdo|a1_t1_3c|close|ansel|The man shows both palms, crossed sideways by two raw rope grooves, a wet sooty cloth lying on his knee
tdo|a1_t1_3d|medium|ansel|The man sits silent, staring at his own open hands resting on his knees
tdo|a1_t1_3e|low|tessa ansel|The woman stands at the edge of the ditch holding a wheel wrench, looking down with suspicion at the injured man below
tdo|a1_t1_4a|wide|ansel|The man limps along a long road, leaving the standing stones behind, a second set of footprints beside his
tdo|a1_t1_4b|medium|ansel|The man squeezes sideways through a narrow gap between sooty standing stones, soot smearing his shoulders
tdo|a1_t1_4c|wide|ansel|The man waits inside a circle of yellow light under a freshly lit lantern on a roadside post, dark road all around
tdo|a1_t1_6b|close|alda|The woman splits coins into two piles on a desk, sliding one pile into an envelope
tdo|a1_t2_2a|medium||A worn circular groove in a stone floor between two motionless stone guards, one fresh boot print exactly inside the groove
tdo|a1_t2_2b|wide||Stone guards marching in a ruined courtyard, their round all taking the same pose, one gap left in the line
tdo|a1_t2_2c|high||Seen from behind a broken wall, stone guards crossing a courtyard and turning at an arcade
tdo|a1_t2_2d|wide||Stone guards turning all their heads at once toward a small fallen rock, stepping out of their worn groove
tdo|a1_t2_3a|close||A complex rope knot on a huge ancient wooden door, half untied, the loose end hanging
tdo|a1_t2_3b|close||A huge cold wooden door lit by a lantern set close against it, faint frost and dust trembling on the wood
tdo|a1_t2_3c|medium||A cut rope snapping on a huge double door, the left leaf dropping and striking the stone, dust bursting upward
tdo|a1_t2_4a|medium||An exhausted young Cinereo man with a green scarf sits against a wall, a letter slipping from his weakening fingers
tdo|a1_t2_4b|close||A folded letter falling into a drip puddle, its ink bleeding, a green scarf moving away at the edge of the frame
tdo|a1_t2_4c|medium||A worn coat laid gently over a still seated figure against a wall, a green scarf showing, a folded letter untouched beside a lantern
tdo|a1_t2_4d a1_t2_4e|medium|ansel|The man sits on a stone in a courtyard, a lantern set on the ground at his feet, head bowed, silent
tdo|a1_t2_5a|wide|tessa|The woman sits on the step of a heavy wooden refuge gate, looking up in the exact moment she understands the bad news, dry eyed, gloves in her lap
tdo|a1_t2_5b|close|tessa|The woman holds the nape of her younger brother, a Cinereo man with olive skin, fixing his hair, relief breaking through her anger
tdo|a1_t2_5c|wide|tessa|The woman stands dry eyed in the middle of a yard, looking toward the viewer as if at empty hands
tdo|a1_t3_3a|low||A broken stone guardian, split in two halves, standing straight before a chalk line, a lantern lowered on the floor
tdo|a1_t3_3b|low||A broken stone guardian tilting its head and raising its own empty open hand
tdo|a1_t3_3c|medium||A broken stone guardian in a round hall turning its head to follow an echo that ripples the dust on the walls
tdo|a1_t3_5a|medium|vael|The man slides a heavy iron bar across a huge old double door and checks each fitting with his shoulder
tdo|a1_t3_5b|close|ansel|The man copies an ancient plaque by the light of three lanterns, tongue between his teeth
tdo|a1_t3_5c|medium|tessa vael|The woman gives firm orders in an entry hall where a shrouded body will rest, the watchman obeying
vales|a2_t1_1a|medium|dara|The woman sits at a set table with hot soup and an open letter, dropping a length of rope on the wood
vales|a2_t1_1b|medium|iven|The man arrives breathless, hugging a case of stone plaques
vales|a2_t1_1c a2_t1_1d a2_t1_1e|medium|tessa dara|The two women crouch together pulling a rotten board from the head of a rope bridge
vales|a2_t1_2a|low||A heavy taut rope rising out of a green fog abyss, wrapped around a root stump, something heavy at the far end hidden in the mist
vales|a2_t1_2b|close||Three rope ends laid side by side on a plank, cut cleanly and flat
vales|a2_t1_2c|high||A rotten plank bridge collapsing into the gorge, boards spinning down into green fog
vales|a2_t1_3a|close|ruta|The woman closes her eyes and tilts her head, trying to remember a smell
vales|a2_t1_3b|medium|ruta|The woman listens with her mouth half open beside a thick root scraping the head of a bridge
vales|a2_t1_3c|low||A hunched hooded figure sawing the lashing of a bridge high above, seen from far below
vales|a2_t1_3d|medium|ruta|The woman sits on a wide walkway well away from the edge, pointing at cut rope ends
vales|a2_t1_4a a2_t1_4b|medium|orsk|The man twists rope on a low stool, a second empty stool beside him, quiet warm light
vales|a2_t1_4c|wide|orsk|The man walks ahead toward a gathering on the walkways, a basket of cut rope ends carried along
vales|a2_t1_4d|wide||A house wedged into a giant root wider than a gate, where the rope walkways end, old scratched marks on the threshold
vales|a2_t1_4e|close|orsk|The man stares wide eyed at a hidden loop knot just tied on a scrap of rope
vales|a2_t1_5a a2_t1_5b a2_t1_5c|medium|dara|The woman examines flat cut rope ends lined up on a table, stern
vales|a2_t1_5d|medium|ruta dara|The first woman walks past the table without looking at anyone while the other waits for her to leave
vales|a2_t1_6b|close|dara|The woman counts coins on her knee beside a route board of stretched strings
vales|a2_t2_2a|low||A giant root covered in carved names trembling, shards of bark falling
vales|a2_t2_2b|close||A lantern left on the ground at the foot of a giant root, lighting one scratched name with a mirrored letter, unreadable
vales|a2_t2_2c|medium||Giant roots recoiling from a lantern flame, hissing, opening a way
vales|a2_t2_3a|close|ansel|The man fits a piece of stone seal into a slot with a short, practiced thumb gesture
vales|a2_t2_3b|medium||A great sealed door of roots humming open, dust dancing in vibration lines, the seal piece set in its slot
vales|a2_t2_3c|high||A broken gallery balcony above a closed door of roots, seen from the root opening
vales|a2_t2_4a|close||An old journal wrapped in cloth and tied, lying on the ground of a damp root chamber beside a lantern
vales|a2_t2_4b|medium||An untouched cot, a cup set upright, a folded cloth and an open journal among perfectly still roots
vales|a2_t2_4c|medium||Dry straw bursting into flame in a root passage, the ceiling roots convulsing
vales|a2_t2_5a|medium|orsk|The man wipes his hands on his trousers for a long time before a wrapped journal
vales|a2_t2_5b|medium|dara|The woman closes a journal quickly after half a page, looking toward the distant gorge
vales|a2_t2_5c|close||A path map being sketched in charcoal on the back of a stone plaque, the charcoal stick resting on it
vales|a2_t2_5d|wide||Small distant villagers gathered on rope walkways watching creaking ropes and smoke, no wind
vales|a2_t3_3a|medium||A weapon laid on lichen before an enormous closing eye on the colossal back of a sleeping creature
vales|a2_t3_3b|low||An enormous eye wide open, one thin root reaching slowly down toward the viewer
vales|a2_t3_3c|wide||A narrow ledge along a rock wall beside a colossal sleeping back that rises and falls
vales|a2_t3_3d|close||An enormous open eye reflecting a date carved in bark
vales|a2_t3_5a|medium||Watchmen axes biting a wall of wood covered in carved names, sap bleeding over the letters
vales|a2_t3_5b|medium|iven saera|The man dictates by lantern light before a wall of carved names while the woman heats water for exhausted hands
vales|a2_t3_5c a2_t3_5e|high|dara|The woman hammers new nails far apart on a route board laid on the ground, watchmen resting axes on their shoulders
vales|a2_t3_5d|wide|iven tessa|Beyond a wall of carved wood a road appears, the man counts lines with his palm on the bark and the woman watches
nareth|a3_t1_1a a3_t1_1b a3_t1_1c|medium|tessa|The woman unloads a new wagon that still smells of sawdust, tossing a sack toward the viewer
nareth|a3_t1_2a|wide||A knotted cord stretched between a tall and a short standing stone in the grassland, a long loose end left over
nareth|a3_t1_2b|medium|ansel|The man answers a calculation with his mouth full, without looking, beside a coil of knotted cord
nareth|a3_t1_2c|high||Wagon tracks crossing identical wagon tracks in tall grass, a loop repeating itself
nareth|a3_t1_3a|high||A rope hanging into a dry underground stone channel with impossibly straight joints
nareth|a3_t1_3b|medium||A boy with scraped knees holds out a map folded very small, adults exchanging looks behind him
nareth|a3_t1_3c|high||Eighteen villagers walking in a single line through tall grass
nareth|a3_t1_4a a3_t1_4e|medium|brisa|The young woman stands up in an open tent before a smudged map, a chair fallen, onlookers outside
nareth|a3_t1_4b|close|brisa|Her ink stained hand holds a trembling pencil that pierces a blank sheet, her tired face above it
nareth|a3_t1_4c|close|talen|The man sees a scraped patch on a map by lamplight, a compass still closed in his hand
nareth|a3_t1_4d|medium|brisa|The young woman sits exhausted beside a small child asleep on a roll of canvas, hugging a mug
nareth|a3_t1_5a|wide|nera|The woman writes on a large wall map while three supply wagons roll up to the gate
nareth|a3_t1_5b|medium|nera|The woman spreads stone plaques and old routes over barrels, a tired messenger sitting barefoot on the ground
nareth|a3_t1_5c a3_t1_5d|medium|tessa|The woman sits on a crate pulling off boots caked with red mud, before a large map
nareth|a3_t2_1a a3_t2_1b|medium|talen kessa|A weight hangs crooked from a string inside a tent while the man studies it and the woman tests a coil of rope
nareth|a3_t2_2a|wide||A tilted stone hall where the floor rises into a wall toward a door, a plumb line pulled sideways
nareth|a3_t2_2b|close||A vibrating taut plumb line with a small heavy weight pulled sideways, a dark cut on the thread
nareth|a3_t2_2c|close||A thin slit between the joints of an ancient stone wall, dust falling from it
nareth|a3_t2_2d|medium||A knotted cord lifting by itself toward a plumb line pulled sideways high on a wall
nareth|a3_t2_2e|close|brisa|Her small ink stained fingers already inside a slit between stone joints, a drawing board under her arm
nareth|a3_t2_3a|close||A battered notebook open beside a chained ledger by lantern light, the same handwriting in both
nareth|a3_t2_3b|medium||A thick chained ledger lying open, its lantern flame almost burned out
nareth|a3_t2_3c|close||A lever slowly rising as a chained book is lifted away, cracks opening in the floor
nareth|a3_t2_3d|medium|ansel|The man goes straight to a thick ledger chained to a shelf, ignoring everything else
nareth|a3_t2_4a|close|ansel|The man gives a small weary smile, face turned to a campfire
nareth|a3_t2_4b|close|ansel|The man raises his eyes from the embers and searches the viewer's face as if looking for family
nareth|a3_t2_4c|close|ansel|The man is frozen while the stick in his hand burns toward his fingers
nareth|a3_t2_4d|medium|ansel|The man pokes embers with a stick beside a plank shelter, shared bread on a cloth
nareth|a3_t2_5a|medium|talen|The man draws lines on the tent floor with the tip of a ruler
nareth|a3_t2_5b|high|talen|The man kneels over a ledger, all drawn lines crossing the same square on the floor
nareth|a3_t3_1a|close||A plan of an observatory with crosses marked on it, a stone plaque beside it on a tent table
nareth|a3_t3_1b|medium|brisa|The young woman copies maps on top of a barrel outside a tent, in the wind
nareth|a3_t3_1c|close||A handwritten correction of faded unreadable lines pinned on a tent wall, a small clay jar below it
nareth|a3_t3_3a|low||A tall figure with a mantle of metal plates lowers a giant ruler beside a line on the floor
nareth|a3_t3_3b|low||The plated figure with a giant ruler searching along floor lines, an unmarked slab left empty
nareth|a3_t3_3c|wide||Echo rings distorting the air of a vast hall around a tall plated figure
nareth|a3_t3_3d|low||A plated figure gliding across a floor whose lines look like the creases of a wrist
nareth|a3_t3_5a|medium||A barrel used as a speaking platform by a cistern, a silent crowd looking up toward the viewer
nareth|a3_t3_5d|medium|talen|The man climbs onto a barrel holding open a large stone rubbing before a doubting crowd
nareth|a3_t3_5b a3_t3_5e|close|talen|The man presses his ring into hot wax on a folded letter inside a tent
nareth|a3_t3_5c a3_t3_5f|medium|nera talen|Seven villagers enter a tent one by one, the woman with a route book and the man showing a rubbing, the flap closing
nareth|a3_t3_6a a3_t3_6b|wide|nera|The woman measures the same stretch of road again between a gate and a standing stone, noting numbers, a small jar holding down a map nearby
varzeas|a4_t1_1a a4_t1_1b a4_t1_1c|wide|sera|The old woman crosses a swamp river port with tied bundles at the doors, water barrels and loaded boats
varzeas|a4_t1_2a|medium||A young fisherman lies in red mud, his arm clamped by an old iron pipe, breathing slowly as the water rises
varzeas|a4_t1_2b|close||A rock smashing an old iron pipe that spits red water, the clamp opening
varzeas|a4_t1_2c|wide||An old iron pipe forking among stilt houses, the thick trunk diving under them
varzeas|a4_t1_3a|close||A sleeping man's large calloused hand, stained with pitch, lying open on the blanket, fingers starting to close
varzeas|a4_t1_3b|medium|edda|The woman hangs a wrung cloth on the bedhead and looks at the viewer without blinking
varzeas|a4_t1_3c|close|ansel|The man kneels and turns a ring on a pipe joint with expert hands
varzeas|a4_t1_3d a4_t1_3e|medium|edda|The woman holds a rag patched pipe with both hands beside a man lying in bed
varzeas|a4_t1_4a|medium||An angry mob with a hook and torches stopped before a doorway, seen from inside, nobody wanting to speak first
varzeas|a4_t1_4b|close||A village woman in a mob slowly lowering her torch, remembering
varzeas|a4_t1_4c|wide|sera edda|The old woman leads the other one out of a house by the arm, dressed in her coat
varzeas|a4_t1_5a a4_t1_5c|medium|sera niva|The first woman listens standing with a key in her hand while the second washes her gloves in a basin over a barrel
varzeas|a4_t1_5b a4_t1_5d|medium|edda|The woman sits on the step, turning to the wall, a sick man in a corner cot seen through the door
varzeas|a4_t1_6b|medium|sera|The old woman polishes coins on her coat beside a young man with a bandaged forearm ending at the wrist
varzeas|a4_t2_1a a4_t2_1c|medium|ilyan niva|The man marks a flooded building on a plan with charcoal while the woman prepares a wet cloth mask
varzeas|a4_t2_1b|close|ilyan|The man holds a damp coat by a brazier, a folded paper with softened wax slipping open
varzeas|a4_t2_2a|medium||A mechanical clinical arm with a blunt blade hovering over an empty stained cot with leather straps
varzeas|a4_t2_2b|wide||Clinical mechanical arms frozen in a dark flooded infirmary, one globe covered, one lantern out
varzeas|a4_t2_2c|wide||Torn sheets and overturned mattresses, all the mechanical arms descending to tidy them
varzeas|a4_t2_2d|medium||A mechanical arm patiently measuring over a clinical cot half covered by rising red water
varzeas|a4_t2_3a|medium|niva|The woman counts patient files in four piles under a hanging lamp
varzeas|a4_t2_3b|close||A framed metal instruction sheet under a board of keys, grime half wiped away, unreadable numbered lines
varzeas|a4_t2_3c|medium|ilyan niva|The man cries holding papers far from his face while the woman counts files in a low voice
varzeas|a4_t2_3d|close||Four piles of patient files under a hanging lamp
varzeas|a4_t2_4a|medium|edda|The woman stands in a flooded corridor lined with pipes, asking for a promise, her eyes on the viewer
varzeas|a4_t2_4b a4_t2_4f|medium|edda|The woman leans her shoulder on a pipe in a flooded corridor, hearing the worst news
varzeas|a4_t2_4c|wide|edda|The woman walks alone deeper into the machine corridor where the pipes pulse stronger
varzeas|a4_t2_4d a4_t2_4e|wide|edda|The woman arrives waist deep in water along a flooded corridor without a lantern
varzeas|a4_t2_5a|medium|sera ilyan|Paper files hang drying on lines in a closed workshop, the man hanging them while the old woman walks between
varzeas|a4_t2_5b|medium|ansel ilyan|The first man helps hang files while the second counts again, one numbered gap in the line
varzeas|a4_t3_0a a4_t3_0b a4_t3_0e|medium|edda|Night at a swamp port, the woman at a bedside whispering, neighbors standing again with mugs
varzeas|a4_t3_0c|medium|edda|The woman stands in a doorway, arms crossed over her shawl, searching the viewer's face
varzeas|a4_t3_1a a4_t3_1b|medium|sera|The old woman opens a plan over a barrel at a flood gate on a grim morning
varzeas|a4_t3_3a|wide||A huge organic machine of membranes, tanks and clinical arms turning toward a reading lectern
varzeas|a4_t3_3b|wide||Clinical arms changing sheets and measuring tanks in one slow rhythm
varzeas|a4_t3_3c|low||A thick book slammed shut before many mechanical arms opening in confusion
varzeas|a4_t3_3d|wide||Organic membranes falling completely still, a coat with copied notes on its lining left in front of them
varzeas|a4_t3_5a|medium|ilyan|The man writes an index book in a dry room full of file boxes
varzeas|a4_t3_5b a4_t3_5d|close||A small iron key falling into dark water at the end of a wooden pier
varzeas|a4_t3_5c|high||An old woman opens file boxes on a hall floor, families receiving papers
varzeas|a4_t3_6a a4_t3_6b|wide|sera|The old woman opens the middle flood gate, red water flowing smooth, a folded shawl on a crate
altos|a5_t1_1a|medium|sel|The woman lays a drawing of a seal beside a written record on a cluttered desk and checks them again, lantern light
altos|a5_t1_1b|medium|sel|The woman turns a drawing of a seal against the light, three folders open and closed around her, her stamp left unused
altos|a5_t1_1c|close|sel|The woman holds a broken half of a wax seal next to a drawing of a seal on an opened letter
altos|a5_t1_2a|wide||A rank of old soldiers coats and boots standing in snow on a suspended bridge, one empty gap in the second row
altos|a5_t1_2b|medium|hald|The old sergeant salutes with snow on his boots while holding out an open hand, waiting for a seal
altos|a5_t1_2c|close|hald|The old sergeant runs a finger down a creased roster taken from a leather pouch, shielding it from the snow
altos|a5_t1_3a|medium|hald|The old sergeant kneels in the snow before three sealed orders laid side by side
altos|a5_t1_3b|close|hald|The old sergeant reads a freshly written order above an old red seal, lips moving, a quill beside it
altos|a5_t1_3c|close|hald|Sealed orders burning in a brazier, wax hissing and running, the old sergeant's hand stopped just short of the fire
altos|a5_t1_3d|medium|hald|Inside a small mountain post, the old sergeant opens an iron box with his own key and reads an old order aloud
altos|a5_t1_4a|wide|hald|A suspended bridge tilting, a thick rope pulled taut through an iron ring on a stone platform, the old sergeant holding the brake
altos|a5_t1_4b|wide|hald hesa|People crossing a tilting bridge clinging to a rope, the old sergeant last, the woman hauling at the bridge head, the platform behind collapsing
altos|a5_t1_4c|high||A single rope stretched between a breaking bridge and a platform of houses being emptied, seen from above, deep abyss below
altos|a5_t1_4d|low||A main cable splitting strand by strand, a suspended bridge tilting a hand's width, tiny figures stranded on it
altos|a5_t1_4e|medium|hald|An old soldier who stood in the snow steps up and seizes a taut rope, the old sergeant watching
altos|a5_t1_4f|medium|hald|The old sergeant spits in his hands and grips a taut rope in the snow with fierce resolve
altos|a5_t1_5a|medium|maro sel|The old man listens holding two papers while the woman rules a name off a roster, an open flask left on the table edge
altos|a5_t1_5b|wide|maro hald|The old man listens in the wind beside the gap where a storehouse stood, the old sergeant waiting with his hat in his hand
altos|a5_t1_5c|medium|maro|The old man pulls out a stool by a brazier, a warped roster dried by the fire on his table
altos|a5_t1_5d|medium|hald hesa maro|A yard shared around one brazier, the woman greasing raw rope burned palms, the old sergeant half rising as the old man passes
altos|a5_t1_6b|close|hald|The old sergeant writes a date in an old column of a roster with a trembling hand, the number too large
altos|a5_t2_1a|medium|sel maro|The woman stamps a room without a number on a map of a mountain fortress while the old man reads a margin note
altos|a5_t2_1b|close|sel|A filled form with a plain dash in the name field, freshly stamped, the woman's hand filing it
altos|a5_t2_2a|wide|sel|Stacks of numbered archive boxes carried down a tall stone archive, the woman lifting lid after lid
altos|a5_t2_2b|wide|sel|A toppled archive shelf revealing a hidden gap with a table, a pushed back chair and a dry lamp, the woman stopping at the threshold
altos|a5_t2_2c|close||A clean sharp edged rectangle in thick dust on an archive shelf where a box was recently taken away
altos|a5_t2_3a|close||A folded manifesto slipped inside the lining of a coat, faded pencil marks on its back, some crossed out
altos|a5_t2_3b|close||The back of a note filled with tallies recalculated three times, each sum larger, unreadable
altos|a5_t2_3c|medium|sel|The woman lays two old papers side by side inside a new folder marked only with a number
altos|a5_t2_3d|medium|maro sel|The old man reads a manifesto over the woman's shoulder, then raises a measuring gaze to the viewer
altos|a5_t2_3e|close|maro|The old man runs a fingernail under a single word on an old note, grave eyes lifted to the viewer
altos|a5_t2_3f|medium|maro sel|The woman shows the backs of two sheets covered in faded columns while the old man compares them
altos|a5_t2_4a|medium|maro|The old man listens without interrupting, taking his hand off a leather case
altos|a5_t2_4b|close|maro|The old man nods while unlocking a leather case, a knowing sorrowful face
altos|a5_t2_4c|medium|maro|The old man stirs a brazier with a poker, speaking with his back turned
altos|a5_t2_4d|medium|maro|The old man slowly closes a door without letting the iron strike, a distant hooded figure breaking bread by the outer wall
altos|a5_t2_4e|medium|maro|The old man sits behind a freshly bolted door, leaning to a lamp to tell a long story
altos|a5_t2_4f|close|maro|The old man recites with eyes closed, pausing mid sentence
altos|a5_t2_5a|medium|sel maro|The woman presses a folder stamp while the old man stares long at a list of lowland villages
altos|a5_t2_5b|close|sel|The woman writes on the cover of a folder she had left empty, date and name, unreadable
altos|a5_t2_5c|close|sel|The woman fits half a wax seal from a letter against the seal on an old note, the edges joining perfectly
altos|a5_t3_0a|medium|tessa ansel|The breathless young woman with scraped knees throws a knotted piece of hemp rope at the man's feet
altos|a5_t3_0b|medium|tessa ansel|The young woman glares down at the man over a knotted rope and an unfolded sheet of paper
altos|a5_t3_0c|close|tessa|The young woman holds out a wheel wrench toward the viewer, the rope in her other hand
altos|a5_t3_0d|medium|tessa ansel|The young woman stands frozen, eyes wide and not turning, the man silent behind her
altos|a5_t3_1a|medium|sel hald|The woman unrolls a plan of a fortress shaft by a cracked kitchen beam, dust in a bowl of water, the old sergeant at the door
altos|a5_t3_1b|wide|sel hald|The old sergeant knocks at the door with snowy boots while the woman traces cables converging into one deep shaft
altos|a5_t3_3a|low||A colossus holding up a mountain, an iron spur wedged crooked into its shoulder joint, the load passing wrong through it
altos|a5_t3_3b|low||A faceless colossus raising its face toward the viewer, one finger stopped, its bracing arm slightly loosened, fine dust falling
altos|a5_t3_3c|high||Seen through a crack in a shaft wall beside a colossus shoulder, a tiny shelter far below with warm lights and kitchen smoke
altos|a5_t3_4b|close|sel|The woman reads an open registry book on her knee, its last pages torn and burned away
altos|a5_t3_5a|medium|ansel tessa|By a counterweight shaft the man receives a satchel and tells everything, head lowered, the young woman listening
altos|a5_t3_5b|close|ansel|The man cries with rage, fists on his knees, staring at a satchel strap held away from him
altos|a5_t3_5c|low|tessa ansel|The young woman holds a satchel over a deep shaft by two fingers while the man falls to his knees
altos|a5_t3_5d|medium|ansel|By a counterweight shaft the man holds out an open hand scored with rope burns, ashamed
altos|a5_t3_5e|medium|ansel|The man holds out an open hand and searches the viewer's face for kinship, a faint campfire memory behind him
altos|a5_t3_5f|medium|ansel|The man stands by a counterweight shaft holding out an open hand, stone plaque splinters spilling from his satchel
altos|a5_t3_5g|medium|ansel tessa|The man holds out an open hand, glancing to the young woman standing a step away
altos|a5_t3_5h|close|ansel|The man steps half a pace closer with an open hand, a pleading tired smile
altos|a5_t3_5i|high||Five charcoal rubbings on scraps of cloth laid out in order on a stone floor beside an open coat lining
altos|a5_t3_5j|medium|sel|The woman sits on a step with paper on her knee, pencil waiting, crossing out and rewriting
altos|a5_t3_6a|wide|maro|The old man listens with a closed case on his lap, a lone wagon track descending outside the window
altos|a5_t3_6b|medium|hesa maro|The woman sits on a table with a bandaged shoulder, complaining, while the old man stands staring at the bandage
altos|a5_t3_6c|medium|tessa|The young woman sits on a doorstep, opening and closing her own hand, not going in
altos|a5_t3_9b|wide|tessa|The young woman waits beside a loaded wagon at a fork into grey fog, picking an empty bread cloth off a stone
altos|a5_t3_9c|close|tessa|The young woman sits on a milestone turning a broken satchel buckle in her fingers, head down
altos|a5_os_tres_volumes|close||Three old bound volumes stacked on a mountain archive table, a cold lamp, a coil of cable, unreadable
confins|a6_t0_1b|medium|tessa|The woman beside a wagon tied to two posts with two ropes, wheel wrench on her belt, looking at an empty bread cloth
confins|a6_t0_1c|medium|tessa|The woman sits by a brazier turning a satchel buckle, an empty chair opposite with a notebook and a still quill on it
confins|a6_t1_1a|close||Two identical open notebooks side by side on a table, two quills, two leather record pouches, unreadable
confins|a6_t1_1b|close||Two open notebooks where an entry appears already written before the ink has touched, unreadable
confins|a6_t1_1c|high||Two notebooks and two record pouches on a table in grey fog, their shadows falling in different directions
confins|a6_t1_2a|medium||Footprints leading into a faint ghost of a house: whitewashed walls, an east window, a low table, a small coat hook, growing out of fog
confins|a6_t1_2b|low||An old worn stone stair with one step more than before, ending in empty fog, seen from below
confins|a6_t1_2c|close||A freshly scratched mark of three strokes and a crooked cut on a worn stone doorstep that looks years old, a knife beside it
confins|a6_t1_2d|wide||A road ending in a field, a small house foundation with a seven step stair leading nowhere, a cold campfire at its foot
confins|a6_t1_2e|medium||A warm stone doorstep in a quiet foggy field, faint steam of baking bread with no oven anywhere
confins|a6_t1_3a|medium|mirela|The woman sits with a cabbage in her lap, remembering, a faint bakery queue dissolving in the fog behind her
confins|a6_t1_3b|medium|mirela|The woman shakes soil off a vegetable with calm certainty in her small garden
confins|a6_t1_3c|medium|mirela|The woman stands up from a bench, pale, holding a sheet of copied phrases
confins|a6_t1_4a|close||A closed door with warm light beneath it broken by the shadow of two small feet
confins|a6_t1_4b|medium||An empty room with a made bed and a lamp on a table, a small cloth bird lying on the threshold
confins|a6_t1_4c|close||A warm wooden door in the fog, the latch untouched, faint light in the cracks
confins|a6_t1_5a|medium||Two written sheets compared side by side by a brazier, matching sketches of a stair, a garden and a door
confins|a6_t1_5b|close||A small cloth bird with one button eye on a table between two open notebooks
confins|a6_t1_5c|close||Six inked dots on paper, the last one lower than the others, a second sheet with identical dots, a quill
confins|a6_t2_0a|wide|tessa|The woman speaks through clenched teeth by a campfire among doubled ruins, a faint thread of light between stone plaques
confins|a6_t2_0b|wide|tessa|A burning brand carried toward one of several stone stairs in fog, the woman watching from the fire
confins|a6_t2_0c|close|tessa|The woman crouches with a lantern close to the ground beside boot prints, one dragging a hurt leg
confins|a6_t2_2b|wide|tessa|The woman reins in her wagon before tall columns that appear twice, one set a hand to the side and paler
confins|a6_t2_2c|close|tessa|The woman holds a green scarf, gazing at its clean side
confins|a6_t2_2d|medium|orsk|The old ropemaker drops an enormous rope coil by a campfire and stares at his empty hands
confins|a6_t2_2e|medium|orsk|The old ropemaker sits by the fire beside the longest rope coil, turning a questioning face to the viewer
confins|a6_t2_2f|high|brisa|The young woman unrolls a map full of crosses on the ground, mud to her knees, a drawing board tied to her chest
confins|a6_t2_2g|medium|brisa|The young woman waits just outside the firelight holding a map with no folds
confins|a6_t2_2h|medium|edda|The woman stands in a shawl by the fire holding a folded paper in a closed fist, a mug offered to her
confins|a6_t2_2i|low|edda|The woman stands rigid across a campfire, staring down at the viewer
confins|a6_t2_2j|close||A sheet with one name written in large letters and a smaller line below, unreadable, held by a ferryman's wet hands
confins|a6_t2_2k|close||A paper folded in four being opened to reveal a single short line, unreadable, firelight
confins|a6_t2_2l|wide|hald|The old sergeant walks out from doubled columns with people behind him, out of rank, each carrying a bundle
confins|a6_t2_2m|close||A damp rippled roster pulled from a leather pouch by green skinned hands, a patched shift coat behind, unreadable
confins|a6_t2_2n|close||A letter in tight accountant handwriting beside a soot covered cracked plaque, a lantern, unreadable
confins|a6_t2_3a|close||A neat small record with hours noted beside each line, a dim candle, unreadable
confins|a6_t2_3b|close||A hurried plan with few erasures showing a great coupling being broken, a charcoal stick
confins|a6_t2_3c|close||A night shift notebook with tea stains, a cold cup, a clock stopped near half past two
confins|a6_t2_3d|wide||A long table in a lower hall with three bundles: one sealed with wax, one with inky fingerprints, one worn shift notebook
confins|a6_t2_3e|medium||A dead regent's desk, a steady small handwriting cut off mid page, a chair pushed back, a guttering lamp
confins|a6_t2_3f|close||A plan with a risk calculation scrawled in the margin and circled hard, unreadable
confins|a6_t2_3g|medium||An empty night shift chair before a panel of old cables, a notebook left open, a door slightly ajar
confins|a6_t2_4a|medium||A table set for three seen from the third place: a small spoon turned for a left hand, a comb with two long hairs
confins|a6_t2_4b|close||A circle of stone plaque fragments on the floor with two pieces pulled out, a crack in the ground, air gone still
confins|a6_t2_4c|close|tessa|A larger half of bread wrapped corner to corner in a cloth at a third place setting, the woman watching
confins|a6_t2_4d|close||A small spoon, a comb and a worn patch on a table where elbows rested, one chair waiting
confins|a6_t2_4e|close||A sheet folded in four drawn from under a blanket: measurements on one side, a child's drawing on the other, unreadable
confins|a6_t2_4f|close|tessa|A cloth bird with one button eye tipping over against a tiny bowl, the woman reaching with a spoon
confins|a6_t2_4g|medium|tessa|The woman loosens the knot at her wrist with her teeth and spreads a green scarf on the table
confins|a6_t2_5a|high||A drawn plan of a great junction on a table, a door being scratched out, two notebooks beside it
confins|a6_t2_5b|medium|tessa|The woman tells her part with a grave face by the fire, two notebooks writing beside her
confins|a6_t2_5c|high||Stone plaque fragments spread on a table with one missing, a limping trail of prints leading out through a wall
confins|a6_t3_0a|medium|ansel|The man is pulled out of a window light and falls on stone steps, seen with his wrist held by a single rope
confins|a6_t3_0b|close|ansel|The man scrapes his boots on the floor like arriving from the street, his freed hand open, calm face
confins|a6_t3_0c|close|ansel tessa|The woman looks at the man's rope scarred hand placed in her wagon glove, deciding
confins|a6_t3_0d|medium|ansel|The man stands split between two states, half in a stone chamber, half lit by window light with a wind moving his coat
confins|a6_t3_0e|medium|ansel mirela|The man asks very seriously, caught halfway, the woman calmly answering him
confins|a6_t3_0f|medium|ansel|The man smiles at someone unseen, wiping his boots at a doorway made of light
confins|a6_t3_0g|medium|tessa ansel|The woman hauls the man with her back like a stuck wheel, he falls to his knees on the steps
confins|a6_t3_0h|medium|tessa|The woman asks without looking at the viewer, lantern light on her hard profile
confins|a6_t3_3a|medium|ansel|The man turns his face, hands lifted a finger's width off a stone plaque, the floor cracking
confins|a6_t3_3b|low||A looming figure whose cloak is layered old orders, the deepest still wet with ink, two heads overlapping
confins|a6_t3_3c|medium|ansel|The man comes limp like wet clothing as he is pulled, knees scraping the stone floor
confins|a6_t3_3d|wide|ansel|The man kneels at the center of a chamber before a sixth plaque, a regent figure standing in two places at once
confins|a6_t3_3e|wide|tessa ansel|The woman walks down and stops three steps from the kneeling man before a doubled regent figure
confins|a6_t3_3f|close|ansel|The man whips around, a stone plaque slipping from his hands and cracking on the floor
confins|a6_t3_3g|close|ansel|The man stands utterly still, lips forming a song, a stone plaque slipping from his fingers
confins|a6_t3_3h|close|ansel|The man holds a closed fist to his chest, the corner of a keepsake showing between his fingers
confins|a6_t3_3i|close|ansel|The man stops breathing, eyes wet, a faint vision of a small coat on a low hook behind him
confins|a6_t3_4b|medium||A doubled regent figure becomes one and kneels, voiceless and faceless, lamps coming down the steps
confins|a6_t3_5a|wide||The kneeling regent goes quiet as machines answer from under the floor and farther away, soft calm light
confins|a6_t3_5b|medium||The kneeling regent lifts a sixth stone plaque with both hands toward the viewer, offering it
confins|a6_t3_5c|medium||The kneeling regent turns its head from arch to arch, searching for someone who can authorize, confused
confins|a6_t3_5d|wide|tessa|The woman takes something from her pocket among lowered lamps before the kneeling regent and a cracked plaque
confins|a6_t3_5e|wide||Six identical foggy arches, a taut rope running from the viewer's side straight into a solid wall, one lantern raised
confins|a6_t3_5f|wide||Six foggy arches, a rope being hauled hand over hand out of one of them by figures seen from behind
confins|a6_t3_6a|medium||A stone gate where two open notebooks count arrivals, one line recording a man who did not come out
confins|a6_t3_6b|medium|ansel tessa|The limping man stops at a stone gate to give his name, the woman right behind him
tdo|a6_t4_1b|wide|vael|The watchman points to a plaque by an open propped gate, children sitting in a worn groove in the stone
tdo|a6_t4_1c|wide||A closed western gate with a small lantern still lit on the outer ring, an oil can on the ground
vales|a6_t4_2b|wide|iven|The scholar holds stone plaques while villagers stand on walkways reading in turn down the gorge
vales|a6_t4_2c|wide|dara|The woman stands at the head of the longest rope bridge beside a board with two names, a traveller touching it
vales|a6_t4_2d|medium|orsk|The old man sits on the last plank by a small hut at the bridge head, a wagon approaching
nareth|a6_t4_3b|medium|talen|The man holds up freshly printed sheets with drawings and measurements outside a map tent
nareth|a6_t4_3c|medium||A council of seven under a map tent, an old person seated waiting at the entrance as the flap is about to close
varzeas|a6_t4_4b|medium|niva|The woman sits on a chair before a sealed flooded door, blanket and glove basin beside her, smooth red water
varzeas|a6_t4_4c|medium||Families around lamplit tables in a stilt house, a woman reading a whole record while others listen
altos|a6_t4_5b|wide|hesa|The woman hangs from a new cable high above, greasing it, grinning down
altos|a6_t4_5c|wide|tessa|The woman in an apron stands at the door of a new inn smelling of sawdust, ox wagons stopped, a name board over the door
confins|a6_t4_6b|medium|ansel|The man sweeps the doorstep of an empty house at morning, repaired benches and copied cards nearby
confins|a6_t4_6c|medium|ansel|The man sits in one of two chairs by a brazier telling a story to a sleepy family of wagoners
confins|a6_t4_6d|close|tessa|The woman drives a wagon with reins in one hand, the other resting open and palm up on her knee
tdo|a6_t4_7b|close||A sheet pinned on a refuge wall with rows of days, names being written, a rope, a bell and a fire bucket below
tdo|a6_t4_7c|wide||Twenty villagers arguing late around a lamp in a refuge about where to plant a new post
confins|a6_os_tres_volumes|close||Three old bound volumes on a registry table in grey fog, two quills, a doubled shadow, unreadable
"""

CONTRACTS = """
tdo|ocaso|alda|The woman stands beside a wooden contract board crowded with torn parchment notices, the writing only faded smudges, pinning a notice with an old knife, a lantern in the muddy refuge yard
vales|vales|dara|The woman stands on a rope walkway beside a wooden contract board crowded with torn parchment notices, the writing only faded smudges hung with cords, testing a rope
nareth|nareth|nera|The woman stands at a wind beaten route post beside a wooden contract board crowded with torn parchment notices, the writing only faded smudges weighted with stones, a measuring cord in her hand
varzeas|varzeas|sera|The old woman stands on a dike beside a wooden contract board crowded with torn parchment notices, the writing only faded smudges, a heavy flood gate key in her hand
altos|altos|maro|The old man stands beside a wooden contract board crowded with torn parchment notices, the writing only faded smudges sheltered by a mountain wall, holding two sealed documents
confins|confins|sera_nol|The woman stands beside a wooden contract board crowded with torn parchment notices, the writing only faded smudges in grey fog, writing in one of two notebooks
"""

ROUTES = """
altos|carga_sem_fim|Old cables and wooden supports over an abyss, carrying the weight of a whole mountain|A colossal porter creature of black basalt, rusted cables and old supports, bent under an impossibly huge load grown into its back, hands gripping cables that cut into its shoulders
tdo|rotas_sob_a_cinza|An old road with crooked, half buried stone markers along an ash covered slope that has already slid once|A huge ancient gate guardian with a face caked in ash, standing watch before an arch that protects nothing
vales|o_que_se_enreda|A very long mossy rope bridge vanishing into fog over tangled roots|A hunched creature carving marks on wooden tags, hundreds of hanging tags around it
nareth|medida_do_meridiano|Three tall stone markers almost in line, each leaning its own way|A tall measuring guardian built of stone plates and plumb lines, holding a long ruler
varzeas|linhas_de_transferencia|Ancient pipes crossing red swamp water like veins, a long dike far away|A massive pumping machine creature of rusted pipes, valves and membranes rising from the red water
"""

# nome|enquadramento|descrição
MONSTERS = """
repetidor|Comum|A hollow human-shaped figure two meters tall made of the dull matter of the ruin, arms far too long, one raised at the top of a hammering gesture, a thumbprint dent instead of a face
marcador|Comum|A tall thin silhouette like a measuring rod, 2.4 meters, one long arm always pointing sideways, plumb line threads hanging, tips scratching straight lines on the ground
guarda_repetida|Comum|A wide heavy figure in the perfect stance of an ancient guard, holding a shield of its own matter cracked down the middle, head turning late
carregador_repetido|Comum|A body bent under an invisible weight, arms locked overhead, thick crooked legs, the ground cracking beneath
multidao_repetida|Elite|Six to eight faceless human figures fused shoulder to shoulder, each repeating a different gesture out of rhythm, all heads turned to the viewer
escriba_repetido|Elite|A figure seated on nothing, hunched over a tablet that is not there, far too long fingers scratching the air and leaving the same marks on the ground
mestre_de_turno|Chefe|A large upright figure, one arm ending in a hammer, the other raised in command, a chain of token plates around the neck, smaller hollow figures assembling behind
o_que_aguarda_resposta|Chefe|An immense kneeling faceless figure built in layers, both arms holding out a smooth blank plate, fingertip dents where a face should be
o_compasso|Chefe|A towering pulsing column like a low tower, built of arms, shoulders, tools and plates, the ground sunken around it
"""
DUNGEON = """
lapide_sem_nome.cripta|A tall smooth grey funerary slab, slightly tilted, with no inscription at all, fine cracks, dry soot crust, inside a raw stone crypt
condutor_guarda.galerias|A wall mounted conductor unit of dark stone and tarnished metal with joints and a central rod, spotless, inside an ancient orderly gallery
fragmento_guarda.galerias|An angular chipped block of dark stone with one smooth face, resting inactive on the floor before a sealed round door in an ancient gallery
"""


def rows(block: str) -> list[list[str]]:
    return [line.split("|") for line in block.strip().splitlines()]


def block(files: list[str], folder: str, kind: str, info: list[str], prompt: str) -> str:
    out = [f"### `{files[0]}`", f"- **Tipo:** {kind}", f"- **Salvar em:** `assets/{folder}/`"]
    if files[1:]:
        out.append("- **Copiar também como:** " + ", ".join(f"`{f}`" for f in files[1:]))
    out += [f"- {line}" for line in info]
    return "\n".join(out) + f"\n\n```\n{prompt}\n```\n"


def style_ref(key: str) -> str:
    return f"**Style Reference (fixe uma vez para o grupo):** abertura da região {REGIONS[key][0]}."


def portraits() -> list[str]:
    out = [
        "## 1. Retratos de NPC (1:1, das coxas para cima)",
        "Separados por raça e sexo: fixe a skin racial uma vez e gere o grupo todo.",
    ]
    new = [(k, p) for k, p in PEOPLE.items() if p[4] is None]
    for race in RACES:
        for sex in ("homem", "mulher"):
            group = [(k, p) for k, p in new if p[1] == race and p[2] == sex]
            if not group:
                continue
            out.append(f"\n**Raça: {RACES[race]}, {sex}.** Style Reference: skin racial {sex}.\n")
            for key, (name, _, _, folder, _, look) in group:
                region = next(r for r in REGIONS.values() if r[1].replace(" ", "_") == folder)
                noun = "man" if sex == "homem" else "woman"
                prompt = (
                    f"Dialogue portrait of {name} for a 2D dark fantasy RPG: {look}. This {noun} is "
                    f"{TRAITS[race]}. Framing: from the thighs up, medium shot with the camera a "
                    "little pulled back, body turned three quarters, looking straight at the viewer "
                    "as if in conversation, eye level, centered, the figure about half of the image "
                    "width, head and hands inside the central 60 by 80 percent with free margins. "
                    f"Behind: {region[2]}. Head uncovered, face fully visible. {LOOK}. --ar 1:1 "
                    f"--stylize 150 --no {NO}, hood up, mask, full body, close-up"
                )
                out.append(
                    block(
                        [f"retrato_{key}_{name.split()[-1].lower()}.v01.jpg"
                         if " " in name else f"retrato_{key}.v01.jpg"],
                        f"npcs/{folder}",
                        "retrato de NPC (conversa)",
                        [f"**Raça:** {RACES[race]}", f"**Bioma:** {region[0]}"],
                        prompt,
                    )
                )
    return out


def menus() -> list[str]:
    out = [
        "## 2. Telas de menu (4:3)",
        "**Style Reference (uma vez só):** ANC-01.",
    ]
    for name, scene in rows(MENUS):
        prompt = (
            f"{scene}. {FRAMING['wide']}. The main object is centered and fully inside the frame. "
            f"No people. {LOOK}. --ar 4:3 --stylize 150 --no people, figures, {NO}"
        )
        out.append(
            block([f"menu_{name}.v01.jpg"], "menu", "tela de menu",
                  ["**Bioma:** neutro (refúgio)", "**Raça:** ninguém aparece"], prompt)
        )
    for region, slug, who, scene in rows(CONTRACTS):
        out.append(scene_block(region, f"menu_contratos_{slug}", "medium", who, scene,
                               folder="menu", kind="tela de menu (contratos)"))
    return out


def scene_block(region: str, files: str, shot: str, who: str, scene: str, *,
                folder: str = "", kind: str = "") -> str:
    name, region_folder, setting = REGIONS[region]
    keys = who.split()
    info = [f"**Bioma:** {name}"]
    cast = ""
    if keys:
        info.append("**Raça:** " + "; ".join(f"{PEOPLE[k][0]} = {RACES[PEOPLE[k][1]]}" for k in keys))
        attach = []
        for index, k in enumerate(keys, start=1):
            person = PEOPLE[k]
            saved = person[4] or (
                f"retrato_{k}_{person[0].split()[-1].lower()}.v01" if " " in person[0]
                else f"retrato_{k}.v01"
            )
            attach.append(f"imagem {index} = `npcs/{person[3]}/{saved}.jpg`")
        info.append("**Edit Model, anexar:** " + "; ".join(attach))
        cast = " ".join(
            f"The character from attached image {index}, {PEOPLE[k][0]}, {TRAITS[PEOPLE[k][1]]}, "
            "keeps exactly the same face, skin color, hair and clothes."
            for index, k in enumerate(keys, start=1)
        ) + " "
    else:
        info.append("**Raça:** nenhum NPC (não anexe retrato)")
    prompt = (
        f"{cast}{scene}. Setting: {setting}. {FRAMING[shot]}. Everything important stays inside "
        "the frame. The player character is never shown: no player body, arms or hands. "
        f"{LOOK}. --ar 4:3 --stylize 150 --no {NO}"
    )
    stems = [f"{stem}.v01.jpg" for stem in files.split()]
    kind = kind or ("cena de história com NPC" if keys else "cena de mapa (história, sem NPC)")
    return block(stems, folder or f"missions/{region_folder}", kind, info, prompt)


def scenes(with_people: bool, title: str) -> list[str]:
    out = [title]
    chosen = [row for row in rows(SCENES) if bool(row[3]) is with_people]
    for region in REGIONS:
        group = [row for row in chosen if row[0] == region]
        if not group:
            continue
        out.append(f"\n## {title[3:].split(' (')[0]} · {REGIONS[region][0]}\n\n{style_ref(region)}\n")
        if with_people:
            group.sort(key=lambda row: row[3])
        out += [scene_block(*row) for row in group]
    return out


def expedition() -> list[str]:
    routes = sorted(rows(ROUTES), key=lambda r: list(REGIONS).index(r[0]))
    out = ["## 5. Expedição: telas de rota (4:3, paisagem sem pessoas)"]
    for region, slug, route, _ in routes:
        name, _, setting = REGIONS[region]
        prompt = (
            f"{route}. Setting: {setting}. {FRAMING['wide']}, a path leading the eye into the "
            f"distance. No people. {LOOK}. --ar 4:3 --stylize 150 --no people, figures, {NO}"
        )
        out.append(block([f"rota_{slug}.v01.jpg"], "expedicao", "tela de rota da Expedição",
                         [f"**Bioma:** {name}", style_ref(region)], prompt))
    out.append("## 6. Expedição: chefes (1:1, monstro grande)")
    for region, slug, _, boss in routes:
        name, _, setting = REGIONS[region]
        prompt = (
            f"{boss}. Setting: {setting}. Very low angle, monumental colossal scale, the whole "
            "creature inside the frame with a safety margin, weak key light from the upper left, "
            f"thin cold rim light from behind, deep shadows. {LOOK}. --ar 1:1 --stylize 150 "
            f"--no {NO}"
        )
        out.append(block([f"chefe_{slug}.v01.jpg"], "expedicao", "chefe da Expedição",
                         [f"**Bioma:** {name}", "**Raça:** criatura", style_ref(region)], prompt))
    return out


def monsters() -> list[str]:
    name, folder, setting = REGIONS["tdo"]
    angle = {
        "Comum": "slightly below eye level, close and threatening",
        "Elite": "low angle, looming over the viewer",
        "Chefe": "very low angle, monumental scale",
    }
    out = ["## 7. Monstros (1:1, um por imagem)", style_ref("tdo")]
    entries = [(n, kind, desc) for n, kind, desc in rows(MONSTERS)]
    entries = [(f"{n}.geral", kind, desc) for n, kind, desc in entries]
    entries += [(n, "Objeto de masmorra", desc) for n, desc in rows(DUNGEON)]
    for stem, kind, desc in entries:
        view = angle.get(kind, "slightly low angle, a still object with no face and no limbs")
        prompt = (
            f"{desc}. Setting: {setting}. Full view, {view}, the whole subject inside the frame "
            "with a safety margin, emerging from darkness, weak key light from the upper left, "
            f"thin cold rim light from behind, almost no fill light. {LOOK}. --ar 1:1 "
            f"--stylize 150 --no ghost, translucent, skull, demon, flames, aura, runes, {NO}"
        )
        out.append(block([f"{stem}.v01.jpg"], f"monsters/{folder}", f"monstro ({kind})",
                         [f"**Bioma:** {name}", "**Raça:** criatura"], prompt))
    return out


HEADER = """# Asterion: artes para gerar no Midjourney V9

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
"""


def document() -> str:
    parts = [
        HEADER,
        *portraits(),
        *menus(),
        *scenes(False, "## 3. Cenas de mapa sem NPC (4:3)"),
        *scenes(True, "## 4. Cenas com NPC (4:3)"),
        *expedition(),
        *monsters(),
    ]
    return "\n".join(parts) + "\n"


if __name__ == "__main__":
    text = document()
    with open("docs/PROMPTS_ARTES_MIDJOURNEY.md", "w", encoding="utf-8") as handle:
        handle.write(text)
    print(text.count("\n```\n") // 2, "prompts")
