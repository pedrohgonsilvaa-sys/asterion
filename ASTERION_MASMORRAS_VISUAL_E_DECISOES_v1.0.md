# ASTERION — MASMORRAS: VISUAL E DECISÕES DE DESENVOLVIMENTO

## 1. Lista de Masmorras
A tela terá narrativa e não será apenas uma lista seca:

⛓️ **Masmorras**

*Alguns caminhos não foram feitos para serem encontrados. Entre ruínas esquecidas e estruturas consumidas pelo tempo, antigas entradas ainda conduzem às profundezas do Ocaso.*

[ ⛓️ Cripta do Ocaso ]
[ 🏛️ Galerias do Vigia ]
[ ↩️ Retornar ]
[ 🏠 Menu Principal ]

Masmorras não descobertas não aparecem.

## 2. Dificuldade — removida
Decisão fechada: remover Estável / Fraturada / Ruptura da experiência visual e do fluxo de entrada.

Cada Masmorra passa a ter uma dificuldade padrão única. Não existe tela de seleção de dificuldade.

A identidade da Masmorra vem do próprio conteúdo: ambientes, criaturas, eventos, Braseiro, progressão, chefe e narrativa.

Se futuramente houver conteúdo de Ruptura/endgame, preferir conteúdo próprio/variante/nova Masmorra em vez de um seletor obrigatório.

## 3. Entrada
Selecionar uma Masmorra leva diretamente à formação.

Solo: cria a run e entra diretamente.

Grupo: cria lobby persistente. Todos confirmados → entrada automática. Não existe botão adicional de “Iniciar Expedição”.

## 4. Grupo
Lobby persistente, até 4 jogadores, líder identificado por 👑.

Somente jogadores elegíveis podem ser convidados. Elegibilidade é revalidada antes da criação da run.

Não existe votação. Não existe matchmaking. Não existe `abandon_pending`.

O texto exato do lobby/convite aprovado pelo autor deve ser preservado; não inventar substitutos.

## 5. Vigor
Vigor não bloqueia entrada.

Mesmo com Vigor insuficiente/zero, o jogador pode entrar.

Na entrada: o custo é consumido e não há reembolso em abandono, derrota ou expiração.

Se entrar com Vigor insuficiente/zero, recompensas econômicas/provisórias da conclusão recebem multiplicador de 50%.

Essa regra é de backend/economia e não deve aparecer como texto técnico na narrativa. Vigor não aparece na HUD de combate.

## 6. Entrada da Masmorra
Modelo:

[Imagem contextual da Masmorra]

⛓️ **Cripta do Ocaso**

*As portas de pedra da Cripta do Ocaso se fecham atrás do grupo. O som do lado de fora desaparece, e o corredor devolve apenas o peso dos próprios passos.*

🗡️ **[AST] Oblek**
❤️ `632/632`
🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩

🛡️ **[VEX] Rival**
❤️ `598/598`
🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩

[ ⚔️ Avançar ]
[ 🧭 Explorar ]

O líder controla a decisão de exploração em grupo. Não há votação.

## 7. Progressão
Não existe tela genérica de “Encontro”.

Fluxo:
Entrada → Avançar/Explorar → Combate ou Evento Especial → Resultado → Progressão → próximo Avançar/Explorar.

Quando um combate termina, o próximo combate NÃO começa automaticamente. A vitória retorna ao estado de progressão.

Eventos especiais, como Braseiro, mantêm tela própria quando necessário. Prosseguir não cura; Descansar cura.

## 8. Combate
Usa o padrão de combate já fechado.

Entrada: sem Turno e sem Histórico.

Após a primeira ação: `📜 **Histórico** · 🌐 \`Turno X\``

Vigor não aparece na HUD.

## 9. Derrotado
Não existe tela especial de espectador. O jogador permanece na Masmorra, vê o grupo e fica sem ações.

💀 **[AST] Oblek**
❤️ `0/632`
⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜

## 10. Abandono individual
Somente o jogador que abandona sai. O grupo continua.

Não existe votação ou aprovação dos demais.

## 11. Derrota
Manter a tela narrativa fechada:

💀 **Masmorra Fracassada**

*O último aventureiro cai, e o silêncio toma os corredores. Sem um Braseiro para sustentar o retorno, a incursão termina ali — as portas da Cripta permanecem fechadas atrás dos derrotados. As recompensas provisórias da incursão foram perdidas. O que foi descoberto, observado e registrado permanece na memória dos aventureiros.*

[ 🚪 Sair da Masmorra ]
[ 🏠 Menu Principal ]

`Sair da Masmorra` deve retornar ao menu de Masmorras.

## 12. Expiração
Manter narrativa, sem linguagem técnica:

⌛ **Masmorra Expirada**

*O silêncio tomou os corredores antes que a incursão pudesse chegar ao fim. A passagem perdeu seu ritmo, e a expedição foi encerrada. As antigas pedras voltaram a se fechar sobre o caminho, deixando para trás apenas o eco dos passos que não chegaram ao fim.*

[ 🚪 Sair da Masmorra ]
[ 🏠 Menu Principal ]

## 13. Chefes
Usam o mesmo padrão de combate.

Não exibir títulos técnicos de fase nem mensagens sistêmicas de ativação. Mudanças de fase são comunicadas por narrativa.

## 14. Conclusão
🏆 **Masmorra Concluída**

*O último guardião enfim silencia. A pressão que ocupava os corredores desaparece pouco a pouco, e as pedras da Cripta voltam a carregar apenas o peso do tempo. O grupo sobreviveu às profundezas do Ocaso.*

🎁 **Recompensas:**
✨ `3.240 XP`
🪙 `140 Coroas`
🧱 `1 Núcleo da Cripta`
📜 `1 Receita · [Nome real da Receita]`

[ 🗝️ Masmorras ]
[ 🏠 Menu Principal ]

Sem receita: omitir a linha da receita.

Primeira conclusão:
`✅ **Feito Desbloqueado** · \`Silêncio entre os Nomes\``

## 15. Remover/retrabalhar do desenvolvimento
- seleção de dificuldade;
- Estável / Fraturada / Ruptura na UI;
- matchmaking;
- tela genérica de encontro;
- botão manual de iniciar após confirmações;
- votação de abandono;
- `abandon_pending`;
- espectador dedicado;
- bloqueio por Vigor insuficiente;
- refund de Vigor;
- `vigor_reserved`;
- `vigor_refunded`;
- `_refund_vigor`;
- textos narrativos técnicos sobre Vigor.

## 16. Preservar/retrabalhar
Lista, descoberta, lobby, convite, confirmação, entrada, progressão, combate, Braseiro, retry aplicável, derrota, abandono, expiração, chefe, conclusão e Feito.

## 17. Regra de ouro
A Masmorra deve parecer uma expedição contínua dentro de um lugar real, não uma sequência de menus de dificuldade e encontros.

O jogador escolhe a Masmorra, forma o grupo e entra. Depois explora, enfrenta o que encontrar, retorna à progressão e decide o próximo avanço.
