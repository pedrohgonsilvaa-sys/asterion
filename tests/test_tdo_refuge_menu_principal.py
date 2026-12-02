"""Terras do Ocaso: o Refúgio do Ocaso substitui o Menu Principal.

Regra: Visual/UI v1.6.2, seção 66.1 item 1 (docs/SOURCE_AUTHORITY.md, 2026-11-16).
Dentro da Região, a tela que antes abria o Menu Principal é o Refúgio. Fora dela, o Menu
Principal permanece. A apresentação é só navegação de UI: não teleporta, não altera Local,
exploração, progresso, descobertas ou desbloqueios.
"""


from sqlalchemy import select

from asterion.infrastructure.db.models import (
    Achievement,
    Character,
    Quest,
    WorldState,
)

TDO_REGION = "Terras do Ocaso"
OUTSIDE_REGION = "Vales dos Enforcados"
# Marcadores de tela: o Refúgio tem o botão de Explorar do hub; o Menu Principal não tem.
REFUGE_MARKER = "adv:hub"  # ⛰️ Aventura só existe no Menu do Refúgio (2026-11-26)
MAIN_MENU_MARKER = "road:explore:start"


async def _set_state(sessions, actor, *, region, location):
    async with sessions.begin() as session:
        character = await session.scalar(select(Character).where(Character.telegram_id == actor))
        world = await session.scalar(
            select(WorldState).where(WorldState.character_id == character.id)
        )
        p1 = await session.scalar(
            select(Quest).where(Quest.character_id == character.id, Quest.quest_id == "P1")
        )
        p1.status = "completed"
        session.add(
            Achievement(character_id=character.id, achievement_id="feat.tdo.cinzas_na_estrada")
        )
        world.region = region
        world.location = location






def _callbacks(screen):
    return [
        button.callback_data
        for row in screen.reply_markup.inline_keyboard
        for button in row
        if button.callback_data
    ]










