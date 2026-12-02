"""Flavor Text no fim das telas de Sistema e de Região (GDD v1.6.0 §37.4)."""

from datetime import UTC, datetime
from html import escape
from uuid import uuid4

import pytest
from aiogram import Dispatcher

from asterion.application.active_arts import ActiveArtCharacterView
from asterion.application.inventory import InventoryView
from asterion.application.legacy import LegacyView
from asterion.application.professions import ProfessionHomeView, ProfessionProgress
from asterion.application.road import ALTOS_ESCARPA_LABEL, CONFINS_MARCHA_LABEL
from asterion.application.talents import TalentView
from asterion.bot.character_progression_ui import render_art_root
from asterion.bot.chronicle_ui import render_calendar
from asterion.bot.creation_ui import Screen
from asterion.bot.equipment_ui import render_equipment_root
from asterion.bot.flavor_ui import CAPTION_LIMIT, with_flavor
from asterion.bot.inventory_ui import render_inventory
from asterion.bot.thorin_ui import render_profession_home
from asterion.bot.world_handlers import world_router
from asterion.bot.world_ui import render_legacy
from asterion.domain.chronicle import Phase
from asterion.domain.flavor import FlavorContext, FlavorKind, select_flavor
from asterion.domain.flavor_catalog import FLAVOR_CATALOG
from asterion.domain.guilds import GuildRole
from tests.test_calendar_screen import _view as _chronicle_view
from tests.test_equipment_telegram_ui import _root as _equipment_root
from tests.test_guilds_telegram import _view as _guild_view

NOW_EPOCH = 1_794_500_000
CALENDAR_NOW = datetime(2026, 11, 11, 15, 0, tzinfo=UTC)


def _talent_view() -> TalentView:
    return TalentView(uuid4(), "Hero", "sentinela", 10, None, 3, 2, 1, (), 0, None, False)


def _art_view() -> ActiveArtCharacterView:
    return ActiveArtCharacterView(uuid4(), "Hero", "sentinela", 10, None, 3, (), (), False)


def _profession_view() -> ProfessionHomeView:
    primary = ProfessionProgress("blacksmith", "primary", 18, 0, 1000, 30)
    secondary = ProfessionProgress("artificer", "secondary", 9, 0, 1000, 15)
    return ProfessionHomeView(uuid4(), "Hero", 10, 0, None, False, primary, secondary, (), True)


def _legacy_view() -> LegacyView:
    return LegacyView("Hero", 10, 0, 0, "1", 3, None, 0, 0, False, ())


def _inventory_view() -> InventoryView:
    return InventoryView(
        "inventory_category",
        uuid4(),
        used_slots=1,
        equipment_slots=1,
        consumable_slots=0,
        material_slots=0,
        rune_slots=0,
    )


GUILD = _guild_view(GuildRole.LEADER)  # uma vez só: o id da Guilda entra nos botões

# Inventário, Equipamentos e Artes seguem as telas fechadas da especificação
# consolidada 2026-11-26 (Parte I), com descrição própria e sem linha de Flavor.
SPEC_SCREENS = {
    "inventario": lambda: render_inventory(_inventory_view()),
    "equipamentos": lambda: render_equipment_root(_equipment_root()),
    "artes": lambda: render_art_root(_art_view()),
    # Hub de Edran: ASTERION_OFICIOS_FLUXO_COMPLETO.md, sem linha de Flavor.
    "oficios": lambda: render_profession_home(_profession_view()),
}

SYSTEM_SCREENS = {
    "legado": lambda: render_legacy(_legacy_view()),
    "calendario": lambda: render_calendar(_chronicle_view(Phase.UNSCHEDULED, None), CALENDAR_NOW),
}


def _expected(key: str, kind=FlavorKind.SYSTEM, scope="system", now_epoch=NOW_EPOCH) -> str:
    entry = select_flavor(
        FLAVOR_CATALOG, FlavorContext(kind=kind, scope=scope, key=key, now_epoch=now_epoch)
    )
    assert entry is not None
    return f"\n\n<i>{escape(entry.text, quote=False)}</i>"


def _body(plain: Screen) -> str:
    return plain.text if plain.parse_mode == "HTML" else escape(plain.text, quote=False)








@pytest.mark.parametrize("name", SPEC_SCREENS)
def test_consolidated_spec_screens_have_no_flavor_line(name, fixed_clock):
    screen = SPEC_SCREENS[name]()
    entry = select_flavor(
        FLAVOR_CATALOG,
        FlavorContext(kind=FlavorKind.SYSTEM, scope="system", key=name, now_epoch=NOW_EPOCH),
    )
    assert entry is None or escape(entry.text, quote=False) not in screen.text
    assert screen.text.count("<i>") == 1  # só a descrição fechada da tela


def test_flavor_is_stable_inside_the_window_and_changes_screen_only_by_text():
    screen = Screen("Linha <1> & fim", "x", None)
    first = with_flavor(screen, "personagem", now_epoch=NOW_EPOCH)
    again = with_flavor(screen, "personagem", now_epoch=NOW_EPOCH + 60)
    assert first == again
    assert first.text.startswith("Linha &lt;1&gt; &amp; fim\n\n<i>")
    assert first.parse_mode == "HTML"


def test_unknown_key_and_markdown_screen_stay_unchanged():
    screen = Screen("texto", "x", None)
    assert with_flavor(screen, "sem_frase", now_epoch=NOW_EPOCH) is screen
    markdown = Screen("*texto*", "x", None, parse_mode="MarkdownV2")
    assert with_flavor(markdown, "personagem", now_epoch=NOW_EPOCH) is markdown


def test_flavor_is_skipped_when_it_would_pass_the_caption_limit():
    screen = Screen("a" * (CAPTION_LIMIT - 10), "x", None)
    assert with_flavor(screen, "personagem", now_epoch=NOW_EPOCH) is screen


class _Missions:
    def __init__(self, known=()):
        self._known = set(known)

    async def region_access(self, actor):
        return True

    async def resume(self, actor, *args):
        return None

    async def known_locations(self, actor):
        return set(self._known)


class _World:
    sessions = None  # never used: the foreground probe is stubbed below
    server_id = "test"

    async def resume(self, actor):
        return None




def _region_dispatcher() -> Dispatcher:
    missions = _Missions()
    dispatcher = Dispatcher(disable_fsm=True)
    dispatcher.include_router(
        world_router(
            _World(),
            {},
            vde_missions=missions,
            nareth_missions=missions,
            varzeas_missions=missions,
            altos_missions=_Missions({ALTOS_ESCARPA_LABEL, CONFINS_MARCHA_LABEL}),
        )
    )
    return dispatcher


# Terras do Ocaso: a tela da Região segue o Contrato Mestre de Telas UI v1.0.0 §15.
REGIONS = ("vde", "nareth", "varzeas", "altos", "confins")


