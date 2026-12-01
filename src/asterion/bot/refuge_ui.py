"""Telas locais do Refúgio do Ocaso (Contrato Mestre de Telas UI v1.0.0 §7–§14).

Refúgio-local, Braseiro do Refúgio e os NPCs do abrigo. O HUD principal fica em
``world_ui.refuge_hud_text``. Regras (descanso, Proficiências, Missões) seguem nos
serviços existentes; aqui só há apresentação.
"""

from __future__ import annotations

from decimal import Decimal
from html import escape

from asterion.bot.asset_catalog import location_key, npc_key
from asterion.bot.creation_ui import Screen
from asterion.bot.ui_format import (
    HP_FILL,
    back,
    bar,
    blocks,
    button,
    column,
    keyboard,
    mono,
    narrative,
    number,
    pairs,
)
from asterion.domain.tdo_hub import REFUGE_LABEL

REFUGE_BRAZIER_ID = "tdo.brazier.refugio_do_ocaso"
# Bloco UI 1 §8 item 1: o Refúgio usa a arte do Refúgio, nunca a do Braseiro.
REFUGE_IMAGE_KEY = location_key(REFUGE_LABEL)

CB_LOCAL = "refuge:local"
CB_BRAZIER = "refuge:brazier"
CB_REST = "refuge:rest"
CB_DARIAN = "refuge:darian"
CB_ALDA = "refuge:alda"
CB_OREN = "refuge:oren"
CB_VAEL = "refuge:vael"
CB_TORREN = "refuge:torren"
CB_SILA = "refuge:sila"
CB_CORVIN = "refuge:corvin"
CB_HUD = "menu:back"
CB_ADVENTURE = "adv:hub"
# Decisão do autor 2026-11-29: o Refúgio é aberto pelo Desbravar e volta para ele.
CB_DESBRAVAR = "tdo:explore"
CB_PROFESSIONS = "character:professions"
CB_PATH = "character:path"
CB_FORGE = "forge:root"
CB_MISSIONS = "world:missions"
CB_WAREHOUSE = "warehouse:root:refuge"

REFUGE_TEXT = (
    "Entre as cinzas do Ocaso, este abrigo permanece como um dos poucos lugares seguros "
    "da região. Aqui estão reunidos os serviços e pessoas que mantêm o Refúgio "
    "funcionando antes que a estrada seja novamente percorrida."
)
BRAZIER_TEXT = (
    "O fogo permanece aceso entre as pedras antigas, lançando calor sobre o abrigo e "
    "mantendo este lugar seguro."
)
BRAZIER_RECOVERED_TEXT = (
    "Depois de passar algum tempo ao lado do braseiro, o calor devolve suas forças. A "
    "vitalidade se recupera e o cansaço diminui, deixando o personagem pronto para "
    "seguir novamente."
)
# Decisão do autor 2026-11-29: todo NPC do Refúgio se apresenta como Edran. Título em
# negrito, narração normal e fala em itálico. Botões levam só o primeiro nome.
DARIAN = "⚔️ Darian Veyr, o Mestre de Armas"
ALDA = "🧭 Alda Veyr, a Guardiã do Refúgio"
OREN = "🖋️ Oren Cal, o Cronista das Cinzas"
TORREN = "🔨 Torren Vhal, o Ferreiro"
SILA = "🧪 Sila Renn, a Alquimista"
VAEL = "🎖️ Vael Orin, o Veterano"
CORVIN = "📜 Corvin, o Arauto do Mural"

# Cada fala é (narração, fala): narração em texto normal, fala em itálico.
DARIAN_LINES = (
    (
        "Darian ergue os olhos da lâmina que afiava. O som da pedra contra o aço para de "
        "repente, e ele mede você dos pés à cabeça, como quem avalia uma arma recém-chegada."
    ),
    "— Postura torta, punho fraco. A estrada cobra caro de quem confia só na coragem.",
    "Ele apoia a espada na bancada e aponta para os suportes de armas e armaduras.",
    (
        "— Aqui se aprende a segurar o aço do jeito certo. Escolha o que quer treinar, e "
        "não me faça repetir a mesma correção duas vezes."
    ),
)
ALDA_LINES = (
    (
        "Alda fecha um livro de contas e afasta a lamparina para enxergar melhor quem chega. "
        "Há cinza nas botas dela, como em quem ainda faz a ronda dos muros pessoalmente."
    ),
    "— Mais um rosto vindo da estrada. Ótimo. Ainda há gente viva lá fora, então.",
    "Ela cruza os braços e olha na direção do portão.",
    (
        "— Enquanto o braseiro estiver aceso, este lugar se mantém de pé. Se precisar de "
        "abrigo, há abrigo. Se trouxer problemas, venha falar comigo antes que eles cheguem "
        "aos muros."
    ),
)
OREN_LINES = (
    (
        "Oren não ergue a pena de imediato. Termina a linha que escrevia, sopra a tinta e "
        "só então olha para você, por cima de uma pilha de registros amarelados."
    ),
    "— Todo viajante que passa por aquela porta vira uma linha nestes livros.",
    "Ele vira algumas páginas, marcadas por nomes riscados e datas que ninguém mais lembra.",
    (
        "— Alguns viram capítulos. Outros, só uma nota à margem. Volte inteiro da estrada "
        "e eu me certifico de que a sua história não se perca nas cinzas."
    ),
)
TORREN_LINES = (
    (
        "Torren não levanta a cabeça do cabo de martelo que ajusta. Olha para as suas "
        "armas e armaduras antes de olhar para você, como quem já sabe o que vai consertar."
    ),
    "— Quebrou onde? Mostre. Quase tudo que chega aqui precisa de reparo, não de troca.",
    "Ele passa o polegar pela lâmina da sua arma e franze o cenho.",
    (
        "— Eu consigo manter o que você tem de pé. Se for para fabricar algo novo, precisa "
        "de material e de tempo. Não me apresse."
    ),
)
SILA_LINES = (
    (
        "Sila confere o rótulo de um frasco contra a luz da lamparina. Sob a bancada há "
        "reagentes secando em fileiras, e o cheiro de ervas se espalha pelo abrigo."
    ),
    (
        "— Preciso ver o que você carrega antes de dizer o que serve. Remédio errado "
        "mata mais que a ferida."
    ),
    "Ela fecha o frasco com cuidado e aponta para as prateleiras, ainda quase vazias.",
    (
        "— Em breve, aqui haverá poções básicas e outras coisas úteis para a estrada. Volte "
        "quando as prateleiras estiverem cheias."
    ),
)
VAEL_LINES = (
    (
        "Vael observa o pátio de treino sem se virar quando você chega. O bastão simples "
        "repousa no ombro, e as cicatrizes discretas no antebraço mostram anos de prática."
    ),
    "— Você veio ver o que sabe fazer, ou o que acha que sabe? Dá na mesma para mim.",
    "Ele aponta com o queixo para o círculo de terra batida no centro do pátio.",
    (
        "— Cada classe tem a sua disciplina, mas o fundamento é o mesmo. Quando estiver "
        "pronto para ser avaliado, fale comigo. Eu corrijo só o essencial."
    ),
)
CORVIN_LINES = (
    (
        "Corvin prega mais um aviso no mural de madeira, já tomado por pedidos de socorro, "
        "recompensas e nomes de desaparecidos. O martelo para no meio do golpe quando você "
        "se aproxima."
    ),
    "— Precisa de trabalho ou de notícia? Aqui tem os dois, e quase nunca são boas.",
    "Ele bate com os nós dos dedos sobre os papéis mais recentes.",
    (
        "— Cada aviso neste mural é alguém esperando que outro faça o que ele não pôde. "
        "Escolha um e veja se consegue voltar para contar."
    ),
)

# As etapas de Missão com Alda e Oren seguem no fluxo de Missão existente (``p2:alda``,
# ``world:oren``, alcançados pelas telas de Missão via ``road:local``); as telas do
# Refúgio mostram só a descrição e ``↩️ Retornar``.


def npc_text(title: str, lines: tuple[str, ...]) -> str:
    """Título em negrito; fala (``— ...``) em itálico; narração em texto normal."""
    parts = [f"<b>{escape(title)}</b>"]
    parts.extend(
        f"<i>{escape(line)}</i>" if line.startswith("— ") else escape(line) for line in lines
    )
    return blocks(*parts)


def render_refuge_local() -> Screen:
    """Refúgio-local (Contrato Mestre de Telas UI v1.0.0 §7): serviços e pessoas do abrigo.

    Sem Travessia (deslocamento regional é pelo Mapa); Missões entram pelo Mural; Ofícios,
    Caminho e Armazém abrem os sistemas existentes.
    """
    text = blocks("🌘 <b>Refúgio do Ocaso</b>", narrative(REFUGE_TEXT))
    # Decisão do autor 2026-11-26 §4.2: Armazém foi para o Mercado e o Braseiro do
    # Refúgio não aparece como botão próprio.
    rows = pairs(
        [
            button("🧭 Alda", CB_ALDA),
            button("🖋️ Oren", CB_OREN),
            button("⚔️ Darian", CB_DARIAN),
            button("⚒️ Edran", CB_PROFESSIONS),
            button("🔨 Torren", CB_TORREN),
            button("🧪 Sila", CB_SILA),
            button("🎖️ Vael", CB_VAEL),
            button("📜 Corvin", CB_CORVIN),
        ]
    )
    return Screen(text, REFUGE_IMAGE_KEY, keyboard(*rows, back(CB_DESBRAVAR)), "HTML")


def brazier_status(
    name: str, hp: Decimal | int, max_hp: Decimal | int, *, emoji: str, guild_tag: str | None
) -> str:
    """Bloco de status do Braseiro: só identidade, HP e barra (sem Vigor)."""
    tag = f"[{escape(guild_tag)}] " if guild_tag else ""
    return "\n".join(
        (
            f"<b>{emoji} {tag}{escape(name)}</b>",
            f"❤️ <b>HP</b> · {mono(f'{number(int(hp))}/{number(int(max_hp))}')}",
            bar(hp, max_hp, HP_FILL),
        )
    )


def render_refuge_brazier(
    name: str,
    hp: Decimal | int,
    max_hp: Decimal | int,
    *,
    emoji: str,
    guild_tag: str | None = None,
    recovered: bool = False,
) -> Screen:
    """Braseiro do Refúgio; ``Recuperar-se`` só aparece com HP abaixo do máximo."""
    text = blocks(
        "🔥 <b>Braseiro do Refúgio</b>",
        narrative(BRAZIER_RECOVERED_TEXT if recovered else BRAZIER_TEXT),
        brazier_status(name, hp, max_hp, emoji=emoji, guild_tag=guild_tag),
    )
    rows = [] if hp >= max_hp else column(button("🔥 Recuperar-se", CB_REST))
    return Screen(text, REFUGE_BRAZIER_ID, keyboard(*rows, back(CB_LOCAL)), "HTML")


def render_darian(*, shields: bool) -> Screen:
    """Darian Veyr: treinamento de armas, armaduras e escudos."""
    options = [button("⚔️ Armas", "wpt:root"), button("🥋 Armaduras", "apt:root")]
    if shields:
        options.append(button("🛡️ Escudos", "wpt:shield"))
    return Screen(
        npc_text(DARIAN, DARIAN_LINES),
        REFUGE_IMAGE_KEY,
        keyboard(*column(*options), back(CB_LOCAL)),
        "HTML",
    )


def _npc(title: str, lines: tuple[str, ...], image: str, *options) -> Screen:
    return Screen(
        npc_text(title, lines), image, keyboard(*column(*options), back(CB_LOCAL)), "HTML"
    )


def render_alda() -> Screen:
    return _npc(ALDA, ALDA_LINES, npc_key("alda veyr"))


def render_oren() -> Screen:
    return _npc(OREN, OREN_LINES, npc_key("oren cal"))


def render_torren() -> Screen:
    """Torren Vhal, Ferreiro: a Forja Pública sai do Mercado e entra no Refúgio."""
    return _npc(TORREN, TORREN_LINES, npc_key("torren vhal"), button("🔨 Forja Pública", CB_FORGE))


def render_sila() -> Screen:
    """Sila Renn, Alquimista: vende poções básicas; a loja ainda não está implementada."""
    return _npc(SILA, SILA_LINES, npc_key("sila renn"))


def render_vael() -> Screen:
    """Vael Orin conduz as Provações de Classe (Bíblia v4.0.7), que ficam no Caminho."""
    return _npc(VAEL, VAEL_LINES, npc_key("vael orin"), button("🎖️ Provações", CB_PATH))


def render_corvin() -> Screen:
    """Corvin abre as Missões (decisão do autor 2026-11-29: Missões virou NPC)."""
    return _npc(CORVIN, CORVIN_LINES, REFUGE_IMAGE_KEY, button("📜 Missões", CB_MISSIONS))
