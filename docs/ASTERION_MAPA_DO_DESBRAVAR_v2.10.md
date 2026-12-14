# ASTERION · Mapa do modo Desbravar (v2.10)

Documento feito para o Pedro corrigir os eventos. Ele lista **cada tela** que aparece quando o jogador aperta Desbravar e **cada evento** que pode sair, dizendo o que está estranho em cada um. Tudo vem do código atual do jogo (ramo de trabalho, versão v2.11 já incluída). Os textos dos eventos estão copiados do jogo, sem mudança.

Como ler: "Tela" diz qual desenho de tela o evento usa. **Molde** = tela bonita padrão (arte + título em negrito + narração em itálico + 🎁 Recompensas + botões ⚔️ Desbravar / ↩️ Retornar / 🏠 Menu Principal). **Genérica** = tela simples antiga (texto corrido, sem arte).

---

## 1. Caminho do jogador, passo a passo

1. **Menu Principal → ⛰️ Aventura.** Tela com o mapa da Região e 4 botões: ⚔️ Desbravar, 🗝️ Masmorras, 🌘 Refúgio do Ocaso, 🏠 Menu Principal.
2. **⚔️ Desbravar** (um clique só). O jogador não anda: o jogo sorteia um dos Locais da Região em que ele está e sorteia o que acontece lá. Existe também um botão "Desbravar" dentro das telas dos Locais (Ruínas, Charneca etc.) que faz a mesma coisa.
3. Antes de sortear o evento, o jogo faz **sorteios especiais** (nesta ordem):
   - Braseiro novo da Região (chance 3%, depois 6% e 10% conforme o jogador já achou outros);
   - Masmorra nova da Região (chance 2%, depois 4%);
   - Passagem para a Região seguinte (5%);
   - Se nada disso sair, o **evento normal** do Local sorteado.
4. O evento normal escolhe primeiro a **categoria** e depois o evento dentro dela:

| Categoria | Chance | O que dá |
|---|---|---|
| Luta | 70% | XP, Coroas, 1 ou 2 materiais, Bestiário |
| Atmosfera | 8% | só texto (não dá nada, pelo que vi nas Ruínas) |
| Conhecimento | 8,8% | XP pequeno e fragmento de Códice em alguns |
| Narrativo | 6% | só texto (em alguns casos, objetivo da Crônica) |
| Recurso | 4% | Coroas + 1 material |
| Grande descoberta | 3,2% | Braseiro, Masmorra ou entrada nova; XP na primeira vez |

   Em 50% das lutas, se houver outro jogador da mesma Região no mesmo instante, a luta vira um encontro contra ele (PvPvE). Sem rival, segue a luta normal.
5. Depois do resultado, o jogador aperta o botão da tela e volta à Aventura.

Travas: nos 4 Locais das Terras do Ocaso (Estrada, Charneca, Bosque, Ruínas) só há 3 segundos de anti-spam entre cliques. Nos Locais das outras 5 Regiões o código ainda aplica o limite antigo: 6 tentativas por hora e 5 minutos de espera entre elas (por isso as telas T4 e T5 existem). Vale decidir se isso deve continuar.

---

## 2. Todas as telas do Desbravar

| # | Tela | Quando aparece | Botões | Arte | Observação |
|---|---|---|---|---|---|
| T1 | ⛰️ Aventura | antes de desbravar | Desbravar, Masmorras, Refúgio, Menu | mapa da Região | ok |
| T2 | Local (ex.: Ruínas) com linha "🧭 Desbravar · Disponível" | ao abrir um Local | Desbravar, voltar | arte do Local | ok |
| T3 | "Aguarde um instante." | clique rápido demais | voltar ao Local | nenhuma | aviso solto, sem molde |
| T4 | ⏳ Desbravar · Disponível em mm:ss | recarga (fora das Terras do Ocaso) | voltar ao Local | nenhuma | ver estranho E1 |
| T5 | 🔒 Limite recente atingido | 6 tentativas em 1 hora | voltar ao Local | nenhuma | idem |
| T6 | **Combate** (tela de luta) | evento de Luta | Atacar, Defender, Artes, Consumíveis | arte da criatura; sem arte, usa a arte do Local | 22 criaturas ainda sem arte (ver documento de criaturas) |
| T7 | **Vitória** (molde) | luta ganha | Desbravar, Retornar, Menu | arte do Local | recompensas agora com emoji de material (v2.11) |
| T8 | **Derrota** (molde) | luta perdida | Descansar, Menu | arte do Braseiro | HP vira 1 até Descansar |
| T9 | **Descoberta com molde** (Cripta, Galerias, Caminho Ocidental, Marco, Luzes, Pedra Marcada, Estrutura Enterrada) | 7 eventos | Desbravar, Retornar, Menu | arte própria só para Cripta e Galerias; os outros usam a arte do Local | ok |
| T10 | **Braseiro com molde** (Vento Morto, Galhos Mortos, Poente) | 3 eventos | Desbravar, Descansar, Retornar, Menu | arte do Braseiro | mostra HP (o molde manda) |
| T11 | **Passagem para outra Região** | sorteio 5% | Desbravar, Retornar, Menu | mapa da Região de destino | ok |
| T12 | **Braseiro/Masmorra do sorteio especial** | sorteio especial | Desbravar, (Descansar), Retornar, Menu | Masmorra: arte da Masmorra (corrigido na v2.11); Braseiro: arte do Braseiro | era aqui o erro do print 4 |
| T13 | **Tela genérica de evento** | todos os outros 283 eventos | só "← Aventura" | **nenhuma** (sem imagem) | ver estranho E2 a E7 |
| T14 | Encontro contra outro jogador (PvPvE) | 50% das lutas, se houver rival | Assumir Combate etc. | arte da criatura | só aparece com 2 jogadores na Região |
| T15 | Resultado de Crônica (🌌) | objetivos da Crônica no Desbravar | ← Aventura | nenhuma | usa a tela genérica |

---

## 3. O que está estranho (lista para corrigir)

**Já corrigido na v2.11:** descoberta de Masmorra com arte errada, descrição rasa e HP desnecessário (T12); emoji de material nas recompensas da Vitória (T7) e nos recibos dos eventos de Recurso (T13); emoji das Artes na tela de combate (T6).

**Ainda estranho (esperando decisão do Pedro):**

- **E1 · Telas de recarga e limite (T4, T5):** não têm arte, nem molde, nem botão de Menu Principal. O texto "Desbravar · Disponível em" aparece sem narração.
- **E2 · 283 de 384 eventos usam a tela genérica (T13).** São todos os de Atmosfera, Conhecimento, Narrativo, Recurso e a maioria das Grandes descobertas das outras 5 Regiões. Ela é bem diferente das telas-molde: sem imagem, sem negrito, sem itálico, sem "🎁 Recompensas:", cabeçalho "🧭 Desbravar / nome do Local / Região · Nv." e um único botão "← Aventura".
- **E3 · Botões diferentes:** no molde o jogador tem "⚔️ Desbravar" para repetir na hora. Na genérica só existe "← Aventura", então ele precisa voltar e apertar Desbravar de novo (um clique a mais).
- **E4 · Recompensas cruas na genérica (Recurso e Conhecimento):** aparecem como linhas soltas ("🪙 Coroas · 3", "✨ XP · 12") em vez do formato padrão. O emoji do material foi corrigido; o formato continua cru.
- **E5 · Textos que são só título (66 eventos):** o "texto" é uma frase curta de ficha, não narração. Exemplos: "Passos onde Ninguém Passa.", "Pedra ainda em Vigília.", "Árvores que Ainda Fumegam.", "Uma porta não se abre.", "Braseiro do Poente encontrado." Há 12 eventos Narrativos assim, onde deveria haver um parágrafo.
- **E6 · Frases no tempo errado nos eventos de Recurso:** dizem "Ferro de Fuligem **pode ser recolhido** nas Ruínas." mas o material já foi entregue na hora. Deveria ser "foi recolhido".
- **E7 · Eventos que não dão nada:** Atmosfera e Narrativo não dão XP, Coroas nem material (conferido nas Ruínas). A tela só mostra o texto, o que reforça a sensação de evento vazio.
- **E8 · Descoberta duplicada (Braseiro e Masmorra):** o sorteio especial (T12) e o evento do Local (ex.: "explore.tdo.ruinas.galerias" e "explore.tdo.ruinas.braseiro") liberam a mesma coisa. Pelo que li do código, a Masmorra pode ser "achada de novo" pelo evento do Local e dar XP outra vez (o Braseiro não, porque só dá XP quando é novo). A confirmar com um teste no beta.
- **E9 · XP diferente:** descobertas do Local (T9, T10) dão XP; as do sorteio especial (T12) não dão XP nenhum.
- **E10 · Só 3 Braseiros e 7 descobertas têm molde.** Todas as outras descobertas (Vales, Nareth, Várzeas, Altos, Confins: 35 eventos) ficam na tela genérica, sem arte do Braseiro nem da Masmorra, mesmo existindo a arte.
- **E11 · Texto de luta com erro de português:** a Roedor de Escombro diz "num canto **de Ruínas do Vigia**" (deveria ser "das Ruínas do Vigia"). Esse texto está marcado no código como provisório, ainda sem aprovação. Pode haver o mesmo erro em outras criaturas novas.
- **E12 · Texto do evento diferente do texto mostrado:** nos eventos com molde (ex.: Marco dos Viajantes, Luzes na Estrada), o texto que aparece vem do molde, não da lista abaixo. A lista abaixo mostra o texto "de origem", que o jogador não chega a ver nesses casos.
- **E13 · Código antigo órfão:** a tela de "Explorar" (3 caminhos: estrada, trilha, arredores) ainda existe no código, mas nenhum botão leva até ela.
- **E14 · Mistura de nomes:** o botão se chama "Desbravar" mas alguns textos internos ainda dizem "Explorar".

---

## 4. Todos os eventos, Região por Região

Legenda de "Tela": **Molde descoberta** / **Molde Braseiro** = telas-molde (T9/T10); **Genérica** = T13. Eventos de Luta aparecem só como lista, pois cada luta usa o combate (T6) e a Vitória/Derrota (T7/T8).

### Terras do Ocaso

**Estrada das Cinzas**

Lutas listadas: Um Cão Cinéreo surge entre as cinzas; Um Corvo de Fuligem desce sobre a estrada; Um Peregrino Calcinado bloqueia a passagem. (A criatura real sai da tabela da Caçada do Local, não destas frases.)

| Categoria | Evento (id curto) | Peso | Nv. mín. | Único | Texto mostrado | Tela |
|---|---|---|---|---|---|---|
| Grande descoberta | tdo.estrada.marco_viajantes | 100 | 1 | sim | Um marco de pedra inclina-se à margem da estrada. Marcas gastas ao redor mostram que viajantes paravam aqui muito antes das passagens mais recentes. | Molde descoberta |
| Conhecimento | tdo.estrada.rastros_cinereos | 60 | 1 | — | Marcas interrompidas atravessam a fuligem e desaparecem alguns passos adiante. Há sinais suficientes para reconhecer que alguma criatura utiliza esta rota. | Genérica |
| Conhecimento | tdo.estrada.sinais_margem | 40 | 1 | — | Pedras movidas, tecido preso aos espinhos e cinza revolvida mostram que viajantes ainda usam as margens da Estrada para descansar ou passar despercebidos. | Genérica |
| Narrativo | tdo.estrada.luzes | 70 | 1 | sim | Uma luz pálida surge entre as pedras por alguns instantes. Não há chama nem calor suficiente para explicá-la; quando você se aproxima, ela já desapareceu. | Molde descoberta |
| Narrativo | tdo.estrada.vozes_vento | 30 | 1 | — | O vento atravessa a estrada e traz um som que lembra uma voz distante. Quando você tenta segui-lo, resta apenas o ruído da cinza contra a pedra. | Genérica |
| Atmosfera | tdo.estrada.cinza_pegadas | 34 | 1 | — | Uma rajada atravessa a Estrada. Em poucos instantes, a cinza cobre marcas antigas até não restar indicação de quem passou por ali. | Genérica |
| Atmosfera | tdo.estrada.carroca | 33 | 1 | — | A estrutura apodrecida de uma carroça repousa fora da estrada. As rodas desapareceram há muito; o restante já não guarda nada de valor. | Genérica |
| Atmosfera | tdo.estrada.fogueira | 33 | 1 | — | Pedras enegrecidas cercam uma fogueira antiga. A cinza está fria e nenhum sinal recente indica quem a acendeu. | Genérica |
| Recurso | tdo.estrada.ferro | 30 | 1 | — | Entre pedras partidas, um veio escuro de metal aflora sob a fuligem. Há material suficiente para ser recolhido. | Genérica |
| Recurso | tdo.estrada.couro | 30 | 1 | — | Entre restos secos à margem da estrada, uma porção de couro ainda aproveitável resistiu à cinza e ao tempo. | Genérica |
| Recurso | tdo.estrada.erva | 20 | 1 | — | Folhas acinzentadas crescem entre rachaduras protegidas do vento. Algumas ainda podem ser colhidas. | Genérica |
| Recurso | tdo.estrada.residuo | 20 | 1 | — | Um depósito escuro se acumulou entre as pedras. A substância é fina, mas distinta da fuligem comum da Estrada. | Genérica |

**Charneca da Fuligem**

Lutas listadas: Um Peregrino Calcinado surge na Charneca; Uma Aranha de Cinza surge na Charneca; Um Cervo Escoriado surge na Charneca. (A criatura real sai da tabela da Caçada do Local, não destas frases.)

| Categoria | Evento (id curto) | Peso | Nv. mín. | Único | Texto mostrado | Tela |
|---|---|---|---|---|---|---|
| Grande descoberta | tdo.charneca.braseiro | 100 | 1 | — | Braseiro do Vento Morto encontrado. | Molde Braseiro |
| Grande descoberta | tdo.charneca.cripta | 50 | 1 | sim | Entrada da Cripta do Ocaso encontrada. | Molde descoberta |
| Conhecimento | tdo.charneca.pedra_marcada | 60 | 1 | sim | A Pedra Marcada foi examinada. | Molde descoberta |
| Conhecimento | tdo.charneca.vestigios_fuligem | 40 | 1 | — | Vestígios de criaturas foram observados na fuligem. | Genérica |
| Narrativo | tdo.charneca.vento_morto | 65 | 1 | sim | Uma área identificada como Vento Morto foi observada. | Genérica |
| Narrativo | tdo.charneca.cinzas_nao_assentam | 35 | 1 | — | As cinzas não assentam sobre o terreno. | Genérica |
| Recurso | tdo.charneca.erva | 45 | 1 | — | Erva Cinzenta pode ser recolhida na Charneca. | Genérica |
| Recurso | tdo.charneca.residuo | 30 | 1 | — | Resíduo do Ocaso pode ser recolhido na Charneca. | Genérica |
| Recurso | tdo.charneca.couro | 25 | 1 | — | Couro Escoriado pode ser recolhido na Charneca. | Genérica |
| Atmosfera | tdo.charneca.pedras_negras | 34 | 1 | — | Pedras negras cobrem parte do terreno. | Genérica |
| Atmosfera | tdo.charneca.capim_coberto_cinza | 33 | 1 | — | Capim coberto de cinza foi observado. | Genérica |
| Atmosfera | tdo.charneca.silencio_sem_passaros | 33 | 1 | — | Nenhum pássaro foi ouvido na área. | Genérica |

**Bosque Calcinado**

Lutas listadas: Um Cervo Escoriado surge entre as raízes; Um Carniçal de Fuligem bloqueia o caminho; Uma Aranha de Cinza desce dos galhos; Uma Mariposa de Brasa se aproxima. (A criatura real sai da tabela da Caçada do Local, não destas frases.)

| Categoria | Evento (id curto) | Peso | Nv. mín. | Único | Texto mostrado | Tela |
|---|---|---|---|---|---|---|
| Grande descoberta | tdo.bosque.braseiro | 100 | 1 | — | Braseiro dos Galhos Mortos encontrado. | Molde Braseiro |
| Grande descoberta | tdo.bosque.estrutura_enterrada | 50 | 1 | sim | Uma estrutura enterrada foi encontrada sob as raízes. | Molde descoberta |
| Conhecimento | tdo.bosque.caminho_ocidental | 60 | 1 | sim | O Caminho Ocidental foi reconhecido entre as árvores. | Molde descoberta |
| Conhecimento | tdo.bosque.rastros_galhos | 40 | 1 | — | Rastros entre os galhos indicam a passagem de criaturas conhecidas. | Genérica |
| Narrativo | tdo.bosque.arvores_fumegam | 55 | 1 | — | Árvores que Ainda Fumegam. | Genérica |
| Narrativo | tdo.bosque.cinzas_raizes | 45 | 1 | — | Cinzas sob as Raízes. | Genérica |
| Recurso | tdo.bosque.couro | 35 | 1 | — | Couro Escoriado pode ser recolhido no Bosque. | Genérica |
| Recurso | tdo.bosque.erva | 30 | 1 | — | Erva Cinzenta pode ser recolhida no Bosque. | Genérica |
| Recurso | tdo.bosque.residuo | 35 | 1 | — | Resíduo do Ocaso pode ser recolhido no Bosque. | Genérica |
| Atmosfera | tdo.bosque.troncos_ocos | 34 | 1 | — | Troncos ocos atravessam a camada de cinza. | Genérica |
| Atmosfera | tdo.bosque.brasa_casca | 33 | 1 | — | Uma brasa permanece sob a casca escurecida. | Genérica |
| Atmosfera | tdo.bosque.som_galhos | 33 | 1 | — | Um som distante atravessa os galhos. | Genérica |

**Ruínas do Vigia**

Lutas listadas: Um Vigia Rachado bloqueia o caminho; Um Custódio Sem Rosto se aproxima; Um Carniçal de Fuligem surge nas Ruínas; Um Roedor de Escombro surge entre as pedras das Ruínas; Uma Mariposa de Brasa cruza as Ruínas. (A criatura real sai da tabela da Caçada do Local, não destas frases.)

| Categoria | Evento (id curto) | Peso | Nv. mín. | Único | Texto mostrado | Tela |
|---|---|---|---|---|---|---|
| Grande descoberta | tdo.ruinas.braseiro | 100 | 1 | — | Braseiro do Poente encontrado. | Molde Braseiro |
| Grande descoberta | tdo.ruinas.galerias | 50 | 1 | sim | A entrada das Galerias do Vigia foi descoberta. | Molde descoberta |
| Conhecimento | tdo.ruinas.estruturas_guarda | 40 | 1 | sim | Estruturas de guarda foram registradas. | Genérica |
| Conhecimento | tdo.ruinas.ocupacao_posterior | 40 | 1 | sim | Sinais de ocupação posterior foram encontrados. | Genérica |
| Conhecimento | tdo.ruinas.marcas_patrulha | 20 | 1 | — | Marcas de patrulha foram observadas. | Genérica |
| Narrativo | tdo.ruinas.passos_ninguem | 50 | 1 | — | Passos onde Ninguém Passa. | Genérica |
| Narrativo | tdo.ruinas.pedra_vigilia | 50 | 1 | — | Pedra ainda em Vigília. | Genérica |
| Recurso | tdo.ruinas.ferro | 45 | 1 | — | Ferro de Fuligem pode ser recolhido nas Ruínas. | Genérica |
| Recurso | tdo.ruinas.residuo | 35 | 1 | — | Resíduo do Ocaso pode ser recolhido nas Ruínas. | Genérica |
| Recurso | tdo.ruinas.erva | 10 | 1 | — | Erva Cinzenta pode ser recolhida nas Ruínas. | Genérica |
| Recurso | tdo.ruinas.couro | 10 | 1 | — | Couro Escoriado pode ser recolhido nas Ruínas. | Genérica |
| Atmosfera | tdo.ruinas.porta_nao_abre | 34 | 1 | — | Uma porta não se abre. | Genérica |
| Atmosfera | tdo.ruinas.estatua_sem_rosto | 33 | 1 | — | Uma estátua sem rosto permanece entre as pedras. | Genérica |
| Atmosfera | tdo.ruinas.eco_sob_pedra | 33 | 1 | — | Um eco ressoa sob a pedra. | Genérica |


### Vales dos Enforcados

**Garganta dos Laços**

Lutas listadas: Um Lobo Musgoso surge entre as raízes; Uma Gralha do Vale cruza a névoa; Um Peregrino Enredado bloqueia a passagem. (A criatura real sai da tabela da Caçada do Local, não destas frases.)

| Categoria | Evento (id curto) | Peso | Nv. mín. | Único | Texto mostrado | Tela |
|---|---|---|---|---|---|---|
| Grande descoberta | vde.garganta.marco_dos_lacos | 100 | 11 | sim | Marco dos Laços · vestígio de uma rota antiga construída antes das passagens atuais. | Genérica |
| Conhecimento | vde.garganta.pegadas_no_barranco | 60 | 1 | — | Pegadas foram encontradas no barranco. | Genérica |
| Conhecimento | vde.garganta.cordas_arrastadas | 40 | 1 | — | Cordas arrastadas foram observadas junto à antiga rota. | Genérica |
| Narrativo | vde.garganta.sinos_sem_maos | 70 | 11 | sim | Sinos sem Mãos foram observados. | Genérica |
| Narrativo | vde.garganta.nevoa_entre_paredoes | 30 | 1 | — | A névoa se mantém entre os paredões. | Genérica |
| Recurso | vde.garganta.ferro_enredado | 30 | 11 | — | Ferro Enredado pode ser recolhido na Garganta. | Genérica |
| Recurso | vde.garganta.couro_musgoso | 30 | 11 | — | Couro Musgoso pode ser recolhido na Garganta. | Genérica |
| Recurso | vde.garganta.erva_de_turfa | 25 | 11 | — | Erva de Turfa pode ser recolhida na Garganta. | Genérica |
| Recurso | vde.garganta.resina_enredada | 15 | 11 | — | Resina Enredada pode ser recolhida na Garganta. | Genérica |
| Atmosfera | vde.garganta.pedra_coberta_de_musgo | 34 | 1 | — | Pedra coberta de musgo ocupa a margem do caminho. | Genérica |
| Atmosfera | vde.garganta.ponte_sem_caminho | 33 | 1 | — | Uma ponte sem caminho visível atravessa a névoa. | Genérica |
| Atmosfera | vde.garganta.cordas_sobre_abismo | 33 | 1 | — | Cordas antigas passam sobre o abismo. | Genérica |

**Mata Suspensa**

Lutas listadas: Um Lobo Musgoso surge entre os troncos; Uma Gralha do Vale desce sobre a passarela; Um Peregrino Enredado aparece entre as raízes; Uma Aranha de Cipó desce dos galhos; Um Cervo do Nó ocupa a passagem. (A criatura real sai da tabela da Caçada do Local, não destas frases.)

| Categoria | Evento (id curto) | Peso | Nv. mín. | Único | Texto mostrado | Tela |
|---|---|---|---|---|---|---|
| Grande descoberta | vde.mata.braseiro_das_copas | 50 | 13 | sim | Braseiro das Copas Suspensas encontrado. | Genérica |
| Grande descoberta | vde.mata.entrada_fosso_raizes | 50 | 13 | sim | A entrada do Fosso das Raízes foi encontrada. | Genérica |
| Conhecimento | vde.mata.passarela_partida | 55 | 13 | sim | A Passarela Partida foi examinada. | Genérica |
| Conhecimento | vde.mata.rastros_nas_copas | 45 | 1 | — | Rastros foram observados nas copas. | Genérica |
| Narrativo | vde.mata.madeira_que_geme | 55 | 1 | — | A madeira geme sob o movimento dos galhos. | Genérica |
| Narrativo | vde.mata.galhos_sem_vento | 45 | 1 | — | Galhos se movem sem vento aparente. | Genérica |
| Recurso | vde.mata.couro_musgoso | 35 | 13 | — | Couro Musgoso pode ser recolhido na Mata Suspensa. | Genérica |
| Recurso | vde.mata.erva_de_turfa | 30 | 13 | — | Erva de Turfa pode ser recolhida na Mata Suspensa. | Genérica |
| Recurso | vde.mata.resina_enredada | 25 | 13 | — | Resina Enredada pode ser recolhida na Mata Suspensa. | Genérica |
| Recurso | vde.mata.ferro_enredado | 10 | 13 | — | Ferro Enredado pode ser recolhido na Mata Suspensa. | Genérica |
| Atmosfera | vde.mata.troncos_sobre_vazio | 34 | 1 | — | Troncos atravessam o vazio entre as copas. | Genérica |
| Atmosfera | vde.mata.folhas_que_nao_caem | 33 | 1 | — | Folhas permanecem suspensas entre os galhos. | Genérica |
| Atmosfera | vde.mata.ruina_entre_copas | 33 | 1 | — | Uma ruína aparece entre as copas. | Genérica |

**Baixios Enredados**

Lutas listadas: Uma Lesma de Turfa se arrasta pela margem alagada; Uma Aranha de Cipó surge entre as raízes submersas; Um Cervo do Nó ocupa a passagem alagada; Uma Sanguessuga de Turfa se aproxima; Uma Casca Errante bloqueia a passagem; Uma Mariposa do Breu Verde cruza a água escura. (A criatura real sai da tabela da Caçada do Local, não destas frases.)

| Categoria | Evento (id curto) | Peso | Nv. mín. | Único | Texto mostrado | Tela |
|---|---|---|---|---|---|---|
| Grande descoberta | vde.baixios.braseiro_turfa_fria | 50 | 15 | sim | Braseiro da Turfa Fria encontrado. | Genérica |
| Grande descoberta | vde.baixios.galeria_afogada | 50 | 15 | sim | A Galeria Afogada confirma apenas uma estrutura antiga sob os Baixios. | Genérica |
| Conhecimento | vde.baixios.marcas_sob_a_agua | 60 | 15 | sim | Marcas sob a Água foram registradas. | Genérica |
| Conhecimento | vde.baixios.rastros_na_turfa | 40 | 15 | — | Rastros foram encontrados na turfa. | Genérica |
| Narrativo | vde.baixios.agua_sem_reflexo | 55 | 15 | — | A água dos Baixios não devolve um reflexo nítido. | Genérica |
| Narrativo | vde.baixios.raizes_sob_a_lama | 45 | 15 | — | Raízes atravessam a lama sob a água. | Genérica |
| Recurso | vde.baixios.erva_de_turfa | 35 | 15 | — | Erva de Turfa pode ser recolhida nos Baixios. | Genérica |
| Recurso | vde.baixios.resina_enredada | 30 | 15 | — | Resina Enredada pode ser recolhida nos Baixios. | Genérica |
| Recurso | vde.baixios.couro_musgoso | 25 | 15 | — | Couro Musgoso pode ser recolhido nos Baixios. | Genérica |
| Recurso | vde.baixios.ferro_enredado | 10 | 15 | — | Ferro Enredado pode ser recolhido nos Baixios. | Genérica |
| Atmosfera | vde.baixios.agua_negra | 34 | 1 | — | Água negra ocupa uma depressão entre as raízes. | Genérica |
| Atmosfera | vde.baixios.troncos_submersos | 33 | 1 | — | Troncos permanecem submersos sob a turfa. | Genérica |
| Atmosfera | vde.baixios.luz_sob_a_turfa | 33 | 1 | — | Uma luz tênue aparece sob a turfa e logo se apaga. | Genérica |

**Claustro das Raízes**

Lutas listadas: Um Broto Estrangulador se enrola numa coluna do Claustro; Uma Casca Errante atravessa o corredor; Uma Mariposa do Breu Verde se agita sob a pedra; Um Vigia Enraizado ocupa a passagem. (A criatura real sai da tabela da Caçada do Local, não destas frases.)

| Categoria | Evento (id curto) | Peso | Nv. mín. | Único | Texto mostrado | Tela |
|---|---|---|---|---|---|---|
| Grande descoberta | vde.claustro.braseiro_pedras_enlacadas | 50 | 1 | sim | Braseiro das Pedras Enlaçadas encontrado. | Genérica |
| Grande descoberta | vde.claustro.entrada_santuario_no_antigo | 50 | 1 | sim | A entrada do Santuário do Nó Antigo foi descoberta. | Genérica |
| Conhecimento | vde.claustro.tracado_do_no | 60 | 1 | sim | O Traçado do Nó foi registrado. | Genérica |
| Conhecimento | vde.claustro.passos_de_vigia | 40 | 1 | — | Passos de Vigia foram observados. | Genérica |
| Narrativo | vde.claustro.pedra_sob_madeira | 55 | 1 | — | Pedra antiga permanece sob a madeira e as raízes. | Genérica |
| Narrativo | vde.claustro.corredores_que_persistem | 45 | 1 | — | Corredores antigos continuam atravessando o Claustro. | Genérica |
| Recurso | vde.claustro.ferro_enredado | 35 | 18 | — | Ferro Enredado pode ser recolhido no Claustro. | Genérica |
| Recurso | vde.claustro.resina_enredada | 35 | 18 | — | Resina Enredada pode ser recolhida no Claustro. | Genérica |
| Recurso | vde.claustro.erva_de_turfa | 20 | 18 | — | Erva de Turfa pode ser recolhida no Claustro. | Genérica |
| Recurso | vde.claustro.couro_musgoso | 10 | 18 | — | Couro Musgoso pode ser recolhido no Claustro. | Genérica |
| Atmosfera | vde.claustro.colunas_estranguladas | 34 | 1 | — | Colunas antigas permanecem estranguladas por raízes. | Genérica |
| Atmosfera | vde.claustro.portas_sem_passagem | 33 | 1 | — | Portas antigas não oferecem passagem. | Genérica |
| Atmosfera | vde.claustro.raizes_dentro_da_pedra | 33 | 1 | — | Raízes atravessam a pedra do Claustro. | Genérica |


### Planícies de Nareth

**Campinas do Meridiano**

Lutas listadas: Um Galgo do Meridiano surge no campo; Um Abutre de Marco desce sobre a rota; Um Errante das Valas bloqueia a passagem. (A criatura real sai da tabela da Caçada do Local, não destas frases.)

| Categoria | Evento (id curto) | Peso | Nv. mín. | Único | Texto mostrado | Tela |
|---|---|---|---|---|---|---|
| Grande descoberta | nareth.campinas.marco_primeiro_meridiano | 100 | 21 | sim | O Marco do Primeiro Meridiano confirma que a antiga estrada usava referências repetidas em intervalos regulares. | Genérica |
| Conhecimento | nareth.campinas.pegadas_alongadas | 60 | 21 | — | Pegadas alongadas foram registradas nas Campinas. | Genérica |
| Conhecimento | nareth.campinas.medidas_na_pedra | 40 | 21 | — | Medidas antigas foram observadas na pedra. | Genérica |
| Narrativo | nareth.campinas.duas_medidas_mesma_estrada | 70 | 21 | sim | Duas medidas para a mesma estrada divergem sem explicar a função das referências. | Genérica |
| Narrativo | nareth.campinas.vento_sobre_palha | 30 | 21 | — | O vento atravessa a palha alta das Campinas. | Genérica |
| Recurso | nareth.campinas.bronze_de_marco | 30 | 21 | — | Bronze de Marco pode ser recolhido nas Campinas. | Genérica |
| Recurso | nareth.campinas.couro_de_horizonte | 30 | 21 | — | Couro de Horizonte pode ser recolhido nas Campinas. | Genérica |
| Recurso | nareth.campinas.erva_de_vento | 25 | 21 | — | Erva de Vento pode ser recolhida nas Campinas. | Genérica |
| Recurso | nareth.campinas.po_de_eixo | 15 | 21 | — | Pó de Eixo pode ser recolhido nas Campinas. | Genérica |
| Atmosfera | nareth.campinas.linha_sob_relva | 34 | 21 | — | Uma linha de pedra permanece sob a relva. | Genérica |
| Atmosfera | nareth.campinas.horizonte_sem_abrigo | 33 | 21 | — | O horizonte aberto não oferece abrigo. | Genérica |
| Atmosfera | nareth.campinas.pedra_duas_sombras | 33 | 21 | — | Uma pedra projeta duas sombras alongadas. | Genérica |

**Canais Secos**

Lutas listadas: Um Galgo do Meridiano surge no canal; Um Abutre de Marco desce sobre o canal; Um Errante das Valas bloqueia o canal; Um Escaravelho de Canal ocupa a passagem; Um Cervo do Horizonte atravessa o leito. (A criatura real sai da tabela da Caçada do Local, não destas frases.)

| Categoria | Evento (id curto) | Peso | Nv. mín. | Único | Texto mostrado | Tela |
|---|---|---|---|---|---|---|
| Grande descoberta | nareth.canais.braseiro_canal_alto | 50 | 23 | sim | O Braseiro do Canal Alto foi descoberto entre as comportas secas. | Genérica |
| Grande descoberta | nareth.canais.entrada_galerias_meridiano | 50 | 23 | sim | Uma entrada das Galerias do Meridiano foi encontrada sob o canal. | Genérica |
| Conhecimento | nareth.canais.comporta_sem_agua | 55 | 23 | sim | A comporta foi registrada sem água e com marcas de medição. | Genérica |
| Conhecimento | nareth.canais.marcas_de_vazao | 45 | 23 | — | Marcas de vazão foram observadas no leito seco. | Genérica |
| Narrativo | nareth.canais.pedra_raspada | 55 | 23 | — | A pedra do canal apresenta marcas de desgaste. | Genérica |
| Narrativo | nareth.canais.ponte_sobre_seco | 45 | 23 | — | Uma ponte atravessa o canal sem água. | Genérica |
| Recurso | nareth.canais.bronze_de_marco | 35 | 23 | — | Bronze de Marco pode ser recolhido entre as pedras. | Genérica |
| Recurso | nareth.canais.erva_de_vento | 30 | 23 | — | Erva de Vento cresce junto ao leito. | Genérica |
| Recurso | nareth.canais.po_de_eixo | 25 | 23 | — | Pó de Eixo pode ser recolhido nas marcas antigas. | Genérica |
| Recurso | nareth.canais.couro_de_horizonte | 10 | 23 | — | Couro de Horizonte pode ser obtido nesta área. | Genérica |
| Atmosfera | nareth.canais.canal_que_some | 34 | 23 | — | O leito do canal desaparece sob uma curva seca. | Genérica |
| Atmosfera | nareth.canais.eco_sob_a_ponte | 33 | 23 | — | O vento devolve um eco sob a ponte. | Genérica |
| Atmosfera | nareth.canais.vento_na_comporta | 33 | 23 | — | O vento atravessa a comporta vazia. | Genérica |

**Campos Invertidos**

Lutas listadas: Uma Lebre de Marco Torto cruza a linha do campo; Um Escaravelho de Canal ocupa o campo; Um Cervo do Horizonte cruza os Campos; Uma Serpe das Campinas emerge do capim; Um Casco Invertido bloqueia a linha; Uma Mariposa do Eixo cruza os Campos. (A criatura real sai da tabela da Caçada do Local, não destas frases.)

| Categoria | Evento (id curto) | Peso | Nv. mín. | Único | Texto mostrado | Tela |
|---|---|---|---|---|---|---|
| Grande descoberta | nareth.campos.braseiro_linha_quebrada | 50 | 25 | sim | O Braseiro da Linha Quebrada foi descoberto nos Campos. | Genérica |
| Grande descoberta | nareth.campos.linha_que_nao_fecha | 50 | 25 | sim | Uma linha de referência persiste sem fechar. | Genérica |
| Conhecimento | nareth.campos.sombras_que_discordam | 60 | 25 | sim | Sombras discordantes foram registradas sem explicar o fenômeno. | Genérica |
| Conhecimento | nareth.campos.rastros_no_capim | 40 | 25 | — | Rastros seguem pelo capim alto. | Genérica |
| Narrativo | nareth.campos.marco_de_costas | 55 | 25 | — | Um marco parece voltado para longe da rota atual. | Genérica |
| Narrativo | nareth.campos.distancia_em_silencio | 45 | 25 | — | A distância entre marcos deixa a área silenciosa. | Genérica |
| Recurso | nareth.campos.couro_de_horizonte | 30 | 25 | — | Couro de Horizonte pode ser recolhido nos Campos. | Genérica |
| Recurso | nareth.campos.erva_de_vento | 25 | 25 | — | Erva de Vento cresce nos Campos. | Genérica |
| Recurso | nareth.campos.po_de_eixo | 30 | 25 | — | Pó de Eixo pode ser recolhido nos marcos. | Genérica |
| Recurso | nareth.campos.bronze_de_marco | 15 | 25 | — | Bronze de Marco pode ser recolhido nos Campos. | Genérica |
| Atmosfera | nareth.campos.declive_improvavel | 34 | 25 | — | O declive parece não corresponder à distância percorrida. | Genérica |
| Atmosfera | nareth.campos.ceu_grande | 33 | 25 | — | O céu aberto ocupa quase todo o horizonte. | Genérica |
| Atmosfera | nareth.campos.duas_linhas_mesmo_chao | 33 | 25 | — | Duas linhas permanecem visíveis no mesmo terreno. | Genérica |

**Observatório do Eixo**

Lutas listadas: Um Aferidor Solto vaga pela plataforma; Um Casco Invertido protege a plataforma; Uma Mariposa do Eixo surge no observatório; Um Vigia do Meridiano guarda o observatório. (A criatura real sai da tabela da Caçada do Local, não destas frases.)

| Categoria | Evento (id curto) | Peso | Nv. mín. | Único | Texto mostrado | Tela |
|---|---|---|---|---|---|---|
| Grande descoberta | nareth.observatorio.braseiro_do_eixo | 50 | 27 | sim | O Braseiro do Eixo foi descoberto na plataforma. | Genérica |
| Grande descoberta | nareth.observatorio.entrada_observatorio_afundado | 50 | 27 | sim | Uma entrada para o Observatório Afundado foi registrada. | Genérica |
| Conhecimento | nareth.observatorio.prumo_fora_do_centro | 60 | 27 | sim | O prumo foi registrado fora do centro esperado. | Genérica |
| Conhecimento | nareth.observatorio.placas_calibracao | 40 | 27 | — | Placas de calibração foram observadas. | Genérica |
| Narrativo | nareth.observatorio.bracos_imoveis | 55 | 27 | — | Braços mecânicos permanecem imóveis. | Genérica |
| Narrativo | nareth.observatorio.linha_gravada | 45 | 27 | — | Uma linha antiga foi gravada na plataforma. | Genérica |
| Recurso | nareth.observatorio.bronze_de_marco | 35 | 27 | — | Bronze de Marco pode ser recolhido no observatório. | Genérica |
| Recurso | nareth.observatorio.po_de_eixo | 35 | 27 | — | Pó de Eixo pode ser recolhido nas placas. | Genérica |
| Recurso | nareth.observatorio.erva_de_vento | 20 | 27 | — | Erva de Vento cresce nas fissuras. | Genérica |
| Recurso | nareth.observatorio.couro_de_horizonte | 10 | 27 | — | Couro de Horizonte pode ser obtido nesta área. | Genérica |
| Atmosfera | nareth.observatorio.piso_marcado | 34 | 27 | — | O piso possui marcas de alinhamento. | Genérica |
| Atmosfera | nareth.observatorio.torre_baixa | 33 | 27 | — | A torre parece baixa em relação aos marcos próximos. | Genérica |
| Atmosfera | nareth.observatorio.horizonte_medido | 33 | 27 | — | O horizonte é observado como referência de medição. | Genérica |


### Várzeas Carmesins

**Diques Rubros**

Lutas listadas: Um Cão de Salmoura surge entre os diques; Uma Garça Ferruginosa ocupa a margem rasa; Um Portador Rubro atravessa a passarela. (A criatura real sai da tabela da Caçada do Local, não destas frases.)

| Categoria | Evento (id curto) | Peso | Nv. mín. | Único | Texto mostrado | Tela |
|---|---|---|---|---|---|---|
| Grande descoberta | varzeas.diques.comporta_primeiro_dique | 100 | 31 | sim | A comporta do primeiro dique conserva marcas de manutenção e níveis de água. | Genérica |
| Conhecimento | varzeas.diques.marcas_nivel | 60 | 31 | — | Marcas de nível ajudam a comparar o avanço da água ferruginosa. | Genérica |
| Conhecimento | varzeas.diques.ferrugem_camadas | 40 | 31 | — | A ferrugem se acumula em camadas distintas ao longo das estruturas. | Genérica |
| Narrativo | varzeas.diques.agua_sobe_sem_chuva | 70 | 31 | sim | A água sobe sem chuva recente observável. | Genérica |
| Narrativo | varzeas.diques.passarela_sal | 30 | 31 | — | Uma passarela conserva depósitos de salmoura. | Genérica |
| Recurso | varzeas.diques.ferro_salmoura | 35 | 31 | — | Ferro de Salmoura pode ser recolhido entre as peças do dique. | Genérica |
| Recurso | varzeas.diques.couro_varzea | 30 | 31 | — | Couro de Várzea pode ser recolhido nas margens. | Genérica |
| Recurso | varzeas.diques.junco_ferruginoso | 25 | 31 | — | Junco Ferruginoso cresce junto à água. | Genérica |
| Recurso | varzeas.diques.soro_antigo | 10 | 31 | — | Soro Antigo pode ser obtido nas margens. | Genérica |
| Atmosfera | varzeas.diques.comporta_travada | 34 | 31 | — | Uma comporta permanece travada apesar das marcas recentes de manutenção. | Genérica |
| Atmosfera | varzeas.diques.sal_madeira | 33 | 31 | — | O sal se acumula nas tábuas da passarela. | Genérica |
| Atmosfera | varzeas.diques.agua_vermelha_ceu_cinza | 33 | 31 | — | A água vermelha reflete apenas o céu cinzento. | Genérica |

**Brejos do Pulso**

Lutas listadas: Um Cão de Salmoura surge entre os juncos; Uma Garça Ferruginosa ocupa a margem alagada; Um Portador Rubro cruza a água rasa; Uma Aranha de Junco desce entre as hastes; Um Cervo Ferrugem bloqueia a passagem entre os juncos. (A criatura real sai da tabela da Caçada do Local, não destas frases.)

| Categoria | Evento (id curto) | Peso | Nv. mín. | Único | Texto mostrado | Tela |
|---|---|---|---|---|---|---|
| Grande descoberta | varzeas.brejos.braseiro_juncos_baixos | 50 | 33 | sim | O Braseiro dos Juncos Baixos foi descoberto entre as passarelas alagadas. | Genérica |
| Grande descoberta | varzeas.brejos.entrada_enfermaria_afundada | 50 | 34 | sim | Uma entrada da Enfermaria Afundada foi descoberta sob a lama. | Genérica |
| Conhecimento | varzeas.brejos.pulso_de_pressao | 55 | 33 | sim | A pressão sob a turfa coincide com pequenas elevações periódicas da água. | Genérica |
| Conhecimento | varzeas.brejos.bolhas_sob_turfa | 45 | 33 | — | Bolhas surgem sob a turfa e desaparecem sem explicar a origem do movimento. | Genérica |
| Narrativo | varzeas.brejos.junco_dobrado | 55 | 33 | — | Juncos dobrados acompanham a passagem da água. | Genérica |
| Narrativo | varzeas.brejos.agua_que_respira | 45 | 33 | — | A água sobe e recua em intervalos perceptíveis. | Genérica |
| Recurso | varzeas.brejos.junco_ferruginoso | 35 | 33 | — | Junco Ferruginoso pode ser recolhido junto à água. | Genérica |
| Recurso | varzeas.brejos.couro_varzea | 25 | 33 | — | Couro de Várzea pode ser obtido nas margens. | Genérica |
| Recurso | varzeas.brejos.soro_antigo | 25 | 33 | — | Soro Antigo pode ser recolhido entre os depósitos da turfa. | Genérica |
| Recurso | varzeas.brejos.ferro_salmoura | 15 | 33 | — | Ferro de Salmoura pode ser recolhido nas estruturas expostas. | Genérica |
| Atmosfera | varzeas.brejos.lama_em_circulos | 34 | 33 | — | A lama conserva círculos concêntricos sem marca de impacto. | Genérica |
| Atmosfera | varzeas.brejos.nevoa_salobra | 33 | 33 | — | Uma névoa salobra se mantém baixa sobre o brejo. | Genérica |
| Atmosfera | varzeas.brejos.estaca_submersa | 33 | 33 | — | Uma estaca parcialmente submersa marca a borda de uma passagem. | Genérica |

**Hortos Hemaris**

Lutas listadas: Um Caramujo de Horto avança sobre os canteiros; Uma Aranha de Junco surge entre as bandejas; Um Cervo Ferrugem atravessa o setor de cultivo; Uma Lampreia de Várzea emerge de um canal raso; Um Enxerto de Horto se move entre as estruturas; Uma Mariposa de Soro cruza o vidro pálido. (A criatura real sai da tabela da Caçada do Local, não destas frases.)

| Categoria | Evento (id curto) | Peso | Nv. mín. | Único | Texto mostrado | Tela |
|---|---|---|---|---|---|---|
| Grande descoberta | varzeas.hortos.braseiro_horto_seco | 50 | 35 | sim | O Braseiro do Horto Seco foi descoberto entre os canais de cultivo. | Genérica |
| Grande descoberta | varzeas.hortos.estufa_restituicao | 50 | 35 | sim | Uma estufa antiga conserva sinais de cultivo técnico. | Genérica |
| Conhecimento | varzeas.hortos.canteiro_dupla_funcao | 60 | 35 | sim | Um canteiro apresenta duas funções de cultivo registradas sem associação nominal antecipada. | Genérica |
| Conhecimento | varzeas.hortos.fibras_suporte | 40 | 35 | — | Fibras de suporte foram observadas nos canteiros antigos. | Genérica |
| Narrativo | varzeas.hortos.vidro_escurecido | 55 | 35 | — | O vidro escurecido ainda cobre parte dos cultivos. | Genérica |
| Narrativo | varzeas.hortos.raiz_em_bandeja | 45 | 35 | — | Uma raiz cresce dentro de uma bandeja técnica. | Genérica |
| Recurso | varzeas.hortos.soro_antigo | 35 | 35 | — | Soro Antigo foi recolhido junto aos canais de cultivo. | Genérica |
| Recurso | varzeas.hortos.junco_ferruginoso | 30 | 35 | — | Junco Ferruginoso cresce nos leitos úmidos. | Genérica |
| Recurso | varzeas.hortos.couro_varzea | 20 | 35 | — | Couro de Várzea pode ser obtido nesta área. | Genérica |
| Recurso | varzeas.hortos.ferro_salmoura | 15 | 35 | — | Ferro de Salmoura pode ser recolhido nas estruturas expostas. | Genérica |
| Atmosfera | varzeas.hortos.etiquetas_sem_nome | 34 | 35 | — | Etiquetas sem nomes permanecem junto aos cultivos. | Genérica |
| Atmosfera | varzeas.hortos.canais_irrigacao | 33 | 35 | — | Canais de irrigação atravessam o setor de cultivo. | Genérica |
| Atmosfera | varzeas.hortos.folhas_palidas | 33 | 35 | — | Folhas pálidas cobrem uma bandeja seca. | Genérica |

**Galerias de Transferência**

Lutas listadas: Uma Enguia de Tubo desliza por uma tubulação aberta; Um Enxerto de Horto se move entre as estruturas; Uma Mariposa de Soro cruza a passagem; Um Vigia Hemaris guarda a linha de transporte. (A criatura real sai da tabela da Caçada do Local, não destas frases.)

| Categoria | Evento (id curto) | Peso | Nv. mín. | Único | Texto mostrado | Tela |
|---|---|---|---|---|---|---|
| Grande descoberta | varzeas.galerias.braseiro_valvulas | 50 | 37 | sim | O Braseiro das Válvulas foi descoberto junto aos reservatórios. | Genérica |
| Grande descoberta | varzeas.galerias.entrada_cisterna_transferencia | 50 | 37 | sim | Uma entrada da Cisterna de Transferência foi descoberta; seu interior permanece fechado. | Genérica |
| Conhecimento | varzeas.galerias.linha_retorno | 60 | 37 | sim | Uma linha de retorno foi identificada entre os reservatórios. | Genérica |
| Conhecimento | varzeas.galerias.reservatorio_vazio | 40 | 37 | — | Um reservatório permanece vazio apesar das marcas de uso. | Genérica |
| Narrativo | varzeas.galerias.valvula_marcada | 55 | 37 | — | Uma válvula conserva marcas de manutenção. | Genérica |
| Narrativo | varzeas.galerias.tubo_sob_parede | 45 | 37 | — | Um tubo segue sob a parede entre duas salas. | Genérica |
| Recurso | varzeas.galerias.ferro_salmoura | 35 | 37 | — | Ferro de Salmoura pode ser recolhido nas válvulas. | Genérica |
| Recurso | varzeas.galerias.soro_antigo | 35 | 37 | — | Soro Antigo permanece nos reservatórios. | Genérica |
| Recurso | varzeas.galerias.junco_ferruginoso | 20 | 37 | — | Junco Ferruginoso pode ser recolhido junto aos canais. | Genérica |
| Recurso | varzeas.galerias.couro_varzea | 10 | 37 | — | Couro de Várzea pode ser obtido nesta área. | Genérica |
| Atmosfera | varzeas.galerias.eco_reservatorio | 34 | 37 | — | Um eco curto retorna do reservatório. | Genérica |
| Atmosfera | varzeas.galerias.goteira_escura | 33 | 37 | — | Uma goteira escura atravessa a parede. | Genérica |
| Atmosfera | varzeas.galerias.pressao_sem_fluxo | 33 | 37 | — | Há pressão no tubo sem fluxo visível. | Genérica |


### Altos Cinéreos

**Escarpa da Cinza**

Lutas listadas: Um Lobo de Escarpa surge no caminho; Um Abutre da Fuligem desce sobre a Escarpa; Um Escaravelho de Basalto bloqueia a passagem. (A criatura real sai da tabela da Caçada do Local, não destas frases.)

| Categoria | Evento (id curto) | Peso | Nv. mín. | Único | Texto mostrado | Tela |
|---|---|---|---|---|---|---|
| Grande descoberta | altos.escarpa.mirante_escoras | 100 | 41 | sim | O Mirante das Escoras foi registrado; a distribuição da carga foi observada. | Genérica |
| Conhecimento | altos.escarpa.fissuras_antigas | 60 | 41 | — | Fissuras Antigas foram observadas na Escarpa. | Genérica |
| Conhecimento | altos.escarpa.marcas_resgate | 40 | 41 | — | Marcas de Resgate foram observadas na Escarpa. | Genérica |
| Narrativo | altos.escarpa.caderno_resgate_rasgado | 70 | 41 | sim | Um Caderno de Resgate Rasgado foi encontrado e registrado no Códice. | Genérica |
| Narrativo | altos.escarpa.vento_contraforte | 30 | 41 | — | O vento passa sob o contraforte. | Genérica |
| Recurso | altos.escarpa.ferro_contrapeso | 30 | 41 | — | Ferro de Contrapeso pode ser recolhido entre as estruturas. | Genérica |
| Recurso | altos.escarpa.couro_escarpa | 30 | 41 | — | Couro de Escarpa pode ser recolhido no local. | Genérica |
| Recurso | altos.escarpa.liquen_pedreira | 25 | 41 | — | Líquen de Pedreira cresce junto à rocha protegida. | Genérica |
| Recurso | altos.escarpa.cinza_basalto | 15 | 41 | — | Cinza de Basalto pode ser recolhida entre as pedras. | Genérica |
| Atmosfera | altos.escarpa.pilares_silencio | 34 | 41 | — | Pilares permanecem em silêncio acima da passagem. | Genérica |
| Atmosfera | altos.escarpa.poeira_cornija | 33 | 41 | — | Poeira se acumula sobre a cornija. | Genérica |
| Atmosfera | altos.escarpa.cabo_sem_tensao | 33 | 41 | — | Um cabo permanece sem tensão junto ao contraforte. | Genérica |

**Pontes de Fuligem**

Lutas listadas: Um Lobo de Escarpa surge na passarela; Um Abutre da Fuligem desce sobre as Pontes; Um Carneiro do Peso bloqueia a passarela; Um Quebra-Cabos rompe a tensão de uma estrutura próxima; Um Lagarto de Escória atravessa a passarela. (A criatura real sai da tabela da Caçada do Local, não destas frases.)

| Categoria | Evento (id curto) | Peso | Nv. mín. | Único | Texto mostrado | Tela |
|---|---|---|---|---|---|---|
| Grande descoberta | altos.pontes.braseiro_ponte_alta | 50 | 43 | sim | O Braseiro da Ponte Alta foi descoberto entre as estruturas de travessia. | Genérica |
| Grande descoberta | altos.pontes.plataforma_contrapeso | 50 | 43 | sim | A Plataforma de Contrapeso Externa foi registrada. | Genérica |
| Conhecimento | altos.pontes.livro_prioridades | 55 | 43 | sim | O Livro de Prioridades de Travessia registra a existência de prioridades. | Genérica |
| Conhecimento | altos.pontes.marcas_cabos | 45 | 43 | — | Marcas nos Cabos foram observadas nas Pontes de Fuligem. | Genérica |
| Narrativo | altos.pontes.corda_substituicao | 55 | 43 | — | Uma Corda de Substituição permanece junto à passagem. | Genérica |
| Narrativo | altos.pontes.sinal_retorno | 45 | 43 | — | Um Sinal de Retorno aponta para a rota atravessada. | Genérica |
| Recurso | altos.pontes.ferro_contrapeso | 35 | 43 | — | Ferro de Contrapeso pode ser recolhido entre os cabos. | Genérica |
| Recurso | altos.pontes.couro_escarpa | 20 | 43 | — | Couro de Escarpa pode ser recolhido no local. | Genérica |
| Recurso | altos.pontes.liquen_pedreira | 25 | 43 | — | Líquen de Pedreira cresce entre as pedras protegidas. | Genérica |
| Recurso | altos.pontes.cinza_basalto | 20 | 43 | — | Cinza de Basalto pode ser recolhida entre as estruturas. | Genérica |
| Atmosfera | altos.pontes.fuligem_vento | 34 | 43 | — | A fuligem se desloca pelo vento entre as passarelas. | Genérica |
| Atmosfera | altos.pontes.contrapeso_imovel | 33 | 43 | — | Um contrapeso permanece imóvel sobre a estrutura. | Genérica |
| Atmosfera | altos.pontes.passarela_longa | 33 | 43 | — | A passarela se estende sobre o vão entre as encostas. | Genérica |

**Pedreiras Suspensas**

Lutas listadas: Um Escaravelho de Basalto bloqueia a rota; Um Carneiro do Peso surge entre as estruturas; Um Lagarto de Escória ocupa a passagem; Um Morcego de Chaminé desce sobre a rota; Uma Carcaça Mineral bloqueia a passagem. (A criatura real sai da tabela da Caçada do Local, não destas frases.)

| Categoria | Evento (id curto) | Peso | Nv. mín. | Único | Texto mostrado | Tela |
|---|---|---|---|---|---|---|
| Grande descoberta | altos.pedreiras.braseiro_pedreira_velha | 50 | 45 | sim | O Braseiro da Pedreira Velha foi descoberto entre as estruturas suspensas. | Genérica |
| Grande descoberta | altos.pedreiras.entrada_contrapeso | 50 | 45 | sim | A Entrada da Pedreira do Contrapeso foi registrada. | Genérica |
| Conhecimento | altos.pedreiras.mapa_extracao | 60 | 45 | sim | O Mapa de Extração Recortado foi registrado no Códice. | Genérica |
| Conhecimento | altos.pedreiras.marcas_peso | 40 | 45 | — | Marcas de peso foram observadas nas Pedreiras Suspensas. | Genérica |
| Narrativo | altos.pedreiras.bloco_suspenso | 55 | 45 | — | Um bloco permanece suspenso sobre a rota. | Genérica |
| Narrativo | altos.pedreiras.trilho_interrompido | 45 | 45 | — | Um trilho interrompido marca a distribuição das cargas. | Genérica |
| Recurso | altos.pedreiras.ferro_contrapeso | 35 | 45 | — | Ferro de Contrapeso pode ser recolhido entre as estruturas. | Genérica |
| Recurso | altos.pedreiras.cinza_basalto | 30 | 45 | — | Cinza de Basalto pode ser recolhida entre as pedras. | Genérica |
| Recurso | altos.pedreiras.couro_escarpa | 20 | 45 | — | Couro de Escarpa pode ser recolhido no local. | Genérica |
| Recurso | altos.pedreiras.liquen_pedreira | 15 | 45 | — | Líquen de Pedreira cresce junto à rocha protegida. | Genérica |
| Atmosfera | altos.pedreiras.poeira_clara | 34 | 45 | — | Poeira clara atravessa a plataforma vazia. | Genérica |
| Atmosfera | altos.pedreiras.plataforma_vazia | 33 | 45 | — | Uma plataforma vazia permanece suspensa sobre o vão. | Genérica |
| Atmosfera | altos.pedreiras.corrente_sobre_abismo | 33 | 45 | — | Uma corrente atravessa o abismo entre as estruturas. | Genérica |

**Bastilha de Carga**

Lutas listadas: Um Pombo de Selo pousa sobre uma carga lacrada; Um Morcego de Chaminé surge entre as passarelas; Uma Carcaça Mineral bloqueia o acesso; Um Quebra-Cabos ocupa a passagem; Um Vigia de Carga guarda a rota. (A criatura real sai da tabela da Caçada do Local, não destas frases.)

| Categoria | Evento (id curto) | Peso | Nv. mín. | Único | Texto mostrado | Tela |
|---|---|---|---|---|---|---|
| Grande descoberta | altos.bastilha.braseiro_externo | 50 | 47 | sim | O Braseiro da Bastilha Externa foi descoberto. | Genérica |
| Grande descoberta | altos.bastilha.entrada_profunda | 50 | 47 | sim | A Entrada da Bastilha Profunda foi registrada. | Genérica |
| Conhecimento | altos.bastilha.tabela_validade | 60 | 47 | sim | A Tabela de Validade de Ordens foi registrada. | Genérica |
| Conhecimento | altos.bastilha.selos_reemitidos | 40 | 47 | — | Selos reemitidos foram observados na Bastilha. | Genérica |
| Narrativo | altos.bastilha.porta_prioridade | 55 | 47 | — | Uma porta registra uma prioridade de acesso. | Genérica |
| Narrativo | altos.bastilha.arquivo_sem_destino | 45 | 47 | — | Um arquivo permanece sem destino registrado. | Genérica |
| Recurso | altos.bastilha.ferro_contrapeso | 40 | 47 | — | Ferro de Contrapeso pode ser recolhido na Bastilha. | Genérica |
| Recurso | altos.bastilha.cinza_basalto | 35 | 47 | — | Cinza de Basalto pode ser recolhida na Bastilha. | Genérica |
| Recurso | altos.bastilha.liquen_pedreira | 15 | 47 | — | Líquen de Pedreira cresce entre as estruturas. | Genérica |
| Recurso | altos.bastilha.couro_escarpa | 10 | 47 | — | Couro de Escarpa pode ser recolhido no local. | Genérica |
| Atmosfera | altos.bastilha.correntes_vazio | 34 | 47 | — | Correntes permanecem suspensas no vazio. | Genérica |
| Atmosfera | altos.bastilha.pedra_administrativa | 33 | 47 | — | Uma pedra conserva marcas administrativas. | Genérica |
| Atmosfera | altos.bastilha.sala_sem_turno | 33 | 47 | — | Uma sala permanece sem turno designado. | Genérica |


### Confins do Véu

**Marcha Nebulosa**

Lutas listadas: Uma criatura da Marcha Nebulosa bloqueia a passagem. (A criatura real sai da tabela da Caçada do Local, não destas frases.)

| Categoria | Evento (id curto) | Peso | Nv. mín. | Único | Texto mostrado | Tela |
|---|---|---|---|---|---|---|
| Grande descoberta | confins.marcha.duas_balizas | 100 | 51 | sim | Duas balizas físicas da mesma estrada ocupam posições incompatíveis. | Genérica |
| Conhecimento | confins.marcha.caderno_marcha | 60 | 51 | sim | O Caderno de Ida e Volta registra duas leituras honestas da rota. | Genérica |
| Conhecimento | confins.marcha.giz_apagado | 40 | 51 | — | Marcas de giz apagadas foram observadas junto à estrada. | Genérica |
| Narrativo | confins.marcha.marca_repetida | 55 | 51 | — | Uma marca reaparece em trecho diferente da estrada. | Genérica |
| Narrativo | confins.marcha.sino_distante | 45 | 51 | — | Um sino distante soa sem alterar o estado da região. | Genérica |
| Recurso | confins.marcha.recurso | 100 | 51 | — | Um material básico Grau VI pode ser recolhido na Marcha. | Genérica |
| Atmosfera | confins.marcha.atmos.nevoa_sem_vento | 34 | 51 | — | Uma névoa baixa permanece imóvel apesar da passagem de viajantes. | Genérica |
| Atmosfera | confins.marcha.atmos.pedra_volta | 33 | 51 | — | Uma pedra marcada parece ter voltado a uma posição já observada. | Genérica |
| Atmosfera | confins.marcha.atmos.passo_umido | 33 | 51 | — | Passos úmidos cruzam a margem sem deixar uma direção contínua. | Genérica |

**Estradas Ausentes**

Lutas listadas: Uma criatura das Estradas Ausentes bloqueia a passagem. (A criatura real sai da tabela da Caçada do Local, não destas frases.)

| Categoria | Evento (id curto) | Peso | Nv. mín. | Único | Texto mostrado | Tela |
|---|---|---|---|---|---|---|
| Grande descoberta | confins.estradas.braseiro_conferida | 50 | 53 | sim | O Braseiro da Estrada Conferida marca um trecho seguro das Estradas Ausentes. | Genérica |
| Grande descoberta | confins.estradas.arquivo_retorno | 50 | 53 | sim | Uma entrada para o Arquivo do Retorno foi localizada nas Estradas Ausentes. | Genérica |
| Conhecimento | confins.estradas.memoria_fundacao | 60 | 53 | sim | Uma memória material da fundação registra uma casa presente e ausente. | Genérica |
| Conhecimento | confins.estradas.estacas_alternadas | 40 | 53 | — | Estacas alternadas foram observadas ao longo da estrada. | Genérica |
| Narrativo | confins.estradas.estrada_sem_ponte | 55 | 53 | — | A estrada segue sem ponte em um trecho onde a rota indicada continua. | Genérica |
| Narrativo | confins.estradas.retorno_sem_ida | 45 | 53 | — | Um registro de retorno não encontra uma ida correspondente. | Genérica |
| Recurso | confins.estradas.recurso | 100 | 53 | — | Um material básico Grau VI pode ser recolhido nas Estradas Ausentes. | Genérica |
| Atmosfera | confins.estradas.atmos.lama_incompleta | 34 | 53 | — | A lama termina antes de completar o contorno de uma passagem. | Genérica |
| Atmosfera | confins.estradas.atmos.placa_curva | 33 | 53 | — | Uma placa acompanha uma curva que não aparece na leitura do mapa. | Genérica |
| Atmosfera | confins.estradas.atmos.marco_nao_visto | 33 | 53 | — | Um marco é registrado sem ter sido visto no trajeto. | Genérica |

**Fraturas do Limiar**

Lutas listadas: Uma criatura elegível das Fraturas bloqueia a passagem. (A criatura real sai da tabela da Caçada do Local, não destas frases.)

| Categoria | Evento (id curto) | Peso | Nv. mín. | Único | Texto mostrado | Tela |
|---|---|---|---|---|---|---|
| Grande descoberta | confins.fraturas.braseiro_limiar | 50 | 55 | sim | O Braseiro do Limiar Firme marca uma referência observável nas Fraturas. | Genérica |
| Grande descoberta | confins.fraturas.corte_referencia | 50 | 55 | sim | Um corte de referência observável acrescenta evidência à definição de Fratura. | Genérica |
| Conhecimento | confins.fraturas.ficha_dupla | 60 | 55 | sim | A Ficha de Duas Posições acrescenta um fragmento observado ao Códice. | Genérica |
| Conhecimento | confins.fraturas.linhas_gastas | 40 | 55 | — | Linhas gastas foram observadas junto a uma referência de trilha. | Genérica |
| Narrativo | confins.fraturas.angulo_sem_retorno | 55 | 55 | — | Um ângulo sem retorno foi observado sem estabelecer uma causa completa. | Genérica |
| Narrativo | confins.fraturas.eco_pedra | 45 | 55 | — | Um eco de pedra foi observado no Limiar. | Genérica |
| Recurso | confins.fraturas.recurso | 100 | 55 | — | Um material básico Grau VI pode ser recolhido nas Fraturas. | Genérica |
| Atmosfera | confins.fraturas.atmos.silencio_limiar | 34 | 55 | — | O silêncio do Limiar interrompe por instantes os sons da trilha. | Genérica |
| Atmosfera | confins.fraturas.atmos.dobras_nevoa | 33 | 55 | — | Dobras de névoa acompanham uma pedra sem alterar sua posição física. | Genérica |
| Atmosfera | confins.fraturas.atmos.pedra_sem_mancha | 33 | 55 | — | Uma pedra sem mancha contrasta com o desgaste ao redor. | Genérica |

**Nó Central**

Lutas listadas: Uma criatura elegível do Nó Central bloqueia a passagem. (A criatura real sai da tabela da Caçada do Local, não destas frases.)

| Categoria | Evento (id curto) | Peso | Nv. mín. | Único | Texto mostrado | Tela |
|---|---|---|---|---|---|---|
| Grande descoberta | confins.no.braseiro_retorno | 50 | 57 | sim | O Braseiro do Nó de Retorno marca uma referência permanente no Nó Central. | Genérica |
| Grande descoberta | confins.no.camara_contradicoes | 50 | 57 | sim | Uma entrada para a Câmara das Contradições foi localizada no Nó Central. | Genérica |
| Conhecimento | confins.no.rede_incompleta | 60 | 57 | sim | O Diagrama da Rede Incompleta acrescenta um trecho observado ao registro técnico. | Genérica |
| Conhecimento | confins.no.junta_marco | 40 | 57 | — | Uma junta de marco foi observada sem estabelecer a rede completa. | Genérica |
| Narrativo | confins.no.ordem_muro | 55 | 57 | — | Uma ordem preservada no muro descreve uma rotina local. | Genérica |
| Narrativo | confins.no.corda_medida | 45 | 57 | — | Uma corda medida registra uma distância de referência. | Genérica |
| Recurso | confins.no.recurso | 100 | 57 | — | Um material básico Grau VI pode ser recolhido no Nó Central. | Genérica |
| Atmosfera | confins.no.atmos.metal_paz | 34 | 57 | — | Metal em Paz permanece fixo apesar da vibração da estrutura. | Genérica |
| Atmosfera | confins.no.atmos.registro_sem_voz | 33 | 57 | — | Um registro sem voz conserva apenas os dados físicos observáveis. | Genérica |
| Atmosfera | confins.no.atmos.parede_repetida | 33 | 57 | — | Uma parede repetida acompanha a estrutura sem indicar outro lugar. | Genérica |
