"""Fluxo de Ofícios / Edran no Telegram (ASTERION_OFICIOS_FLUXO_COMPLETO.md).

Regras de troca, inversão e custo: GDD v1.6.0 §27.1 e §49.11.
"""

from unittest.mock import AsyncMock

import pytest
from aiogram import Bot, Dispatcher
from aiogram.methods import AnswerCallbackQuery
from sqlalchemy import select

from asterion.application.character_surfaces import CharacterSurfacesService
from asterion.application.crafting import CraftingService
from asterion.application.professions import ProfessionProgress, ProfessionService
from asterion.bot.profession_handlers import profession_router
from asterion.bot.thorin_ui import render_replace_profession
from asterion.domain.professions import (
    PROFESSION_BY_ID,
    RECIPE_DEFINITIONS,
    VARZEAS_ESSENCE,
    VARZEAS_REAGENT,
    profession_change_cost,
)
from asterion.infrastructure.db.models import (
    Brazier,
    Character,
    CharacterProfession,
    ConsumableStack,
    EquipmentItem,
    MaterialStack,
    WorldState,
)
from tests.test_creation_ui import callback_update
from tests.test_road_integration import _seed_road


def _telegram():
    bot = Bot("123456:local-test-token")
    bot.session.make_request = AsyncMock(return_value=True)
    return bot


def _last_screen(bot):
    for call in reversed(bot.session.make_request.call_args_list):
        method = call.args[1]
        if hasattr(method, "reply_markup") and hasattr(method, "text"):
            return method
    raise AssertionError("Telegram did not receive a screen update")


def _last_answer(bot) -> AnswerCallbackQuery:
    for call in reversed(bot.session.make_request.call_args_list):
        method = call.args[1]
        if isinstance(method, AnswerCallbackQuery):
            return method
    raise AssertionError("The callback was never answered")


def _rows(screen) -> list[list[str]]:
    return [[button.text for button in row] for row in screen.reply_markup.inline_keyboard]


def _labels(screen) -> list[str]:
    return [label for row in _rows(screen) for label in row]


def _button(screen, label):
    for row in screen.reply_markup.inline_keyboard:
        for button in row:
            if button.text == label:
                return button
    raise AssertionError(f"Button {label!r} is missing from the current screen")


def _assert_callbacks_fit(screen):
    if screen.reply_markup is None:
        return
    for row in screen.reply_markup.inline_keyboard:
        for button in row:
            assert len(button.callback_data.encode("utf-8")) <= 64


class _Driver:
    def __init__(self, database, actor):
        sessions = database[1]
        self.actor = actor
        self.sessions = sessions
        self.professions = ProfessionService(sessions, "ocaso")
        self.dispatcher = Dispatcher(disable_fsm=True)
        self.dispatcher.include_router(
            profession_router(
                self.professions,
                CraftingService(sessions, "ocaso"),
                CharacterSurfacesService(sessions, "ocaso"),
                {},
            )
        )
        self.bot = _telegram()
        self.step = 0

    async def click(self, data):
        await self.dispatcher.feed_raw_update(
            self.bot, callback_update(data, update_id=self.step, actor=self.actor)
        )
        self.step += 1
        screen = _last_screen(self.bot)
        _assert_callbacks_fit(screen)
        return screen

    async def press(self, screen, label):
        return await self.click(_button(screen, label).callback_data)

    async def slots(self):
        async with self.sessions() as session:
            character = await session.scalar(
                select(Character).where(Character.telegram_id == self.actor)
            )
            rows = (
                await session.scalars(
                    select(CharacterProfession).where(
                        CharacterProfession.character_id == character.id
                    )
                )
            ).all()
            return (
                {row.slot: (row.profession_id, row.level, row.pxp) for row in rows},
                int(character.crowns),
            )


async def _setup(database, actor, *, level=10, crowns=5000, professions=None):
    actor, _road = await _seed_road(database, actor=actor)
    async with database[1].begin() as session:
        character = await session.scalar(select(Character).where(Character.telegram_id == actor))
        character.level = level
        character.crowns = crowns
        for slot, (profession_id, profession_level, pxp) in (professions or {}).items():
            session.add(
                CharacterProfession(
                    character_id=character.id,
                    slot=slot,
                    profession_id=profession_id,
                    level=profession_level,
                    pxp=pxp,
                )
            )
    return _Driver(database, actor)


@pytest.mark.asyncio
async def test_first_access_thorin_presents_the_five_and_persists_the_free_choice(database):
    driver = await _setup(database, 841101)

    screen = await driver.click("character:professions")
    assert screen.text.startswith("⚔️ <b>Darian, o Veterano</b>")
    assert "<i>Darian interrompe o trabalho" in screen.text
    assert "— Nem todo saber nasce de uma espada" in screen.text
    assert "<i>— Suas" not in screen.text
    assert _rows(screen) == [["🔨 Escolher Ofícios"], ["↩️ Retornar"], ["🏠 Menu Principal"]]
    assert _button(screen, "↩️ Retornar").callback_data == "refuge:darian"
    assert _button(screen, "🏠 Menu Principal").callback_data == "menu:back"

    screen = await driver.press(screen, "🔨 Escolher Ofícios")
    assert "<i>Darian caminha pela oficina" in screen.text
    assert _rows(screen) == [
        ["⚒️ Ferreiro"],
        ["⚙️ Artífice"],
        ["⚗️ Alquimista"],
        ["🧵 Curteiro"],
        ["💎 Joalheiro"],
        ["↩️ Retornar"],
        ["🏠 Menu Principal"],
    ]
    assert _button(screen, "↩️ Retornar").callback_data == "prof:root"

    screen = await driver.press(screen, "⚒️ Ferreiro")
    assert screen.text.startswith("<b>⚒️ Ferreiro</b>")
    assert "Darian pega o martelo" in screen.text
    assert _rows(screen) == [["✅ Escolher Principal"], ["↩️ Retornar"], ["🏠 Menu Principal"]]
    assert _button(screen, "↩️ Retornar").callback_data == "prof:init"

    screen = await driver.press(screen, "✅ Escolher Principal")
    assert "<i>Darian observa sua escolha" in screen.text
    # 4 opções elegíveis: uma por linha, sem o Principal escolhido.
    assert _rows(screen) == [
        ["⚙️ Artífice"],
        ["⚗️ Alquimista"],
        ["🧵 Curteiro"],
        ["💎 Joalheiro"],
        ["↩️ Voltar"],
    ]
    assert _button(screen, "↩️ Voltar").callback_data == "prof:ip:0"

    screen = await driver.press(screen, "⚙️ Artífice")
    assert screen.text.startswith("<b>⚙️ Artífice</b>")
    assert "Darian acende a lâmpada" in screen.text
    assert _rows(screen) == [["✅ Escolher Secundário"], ["↩️ Retornar"], ["🏠 Menu Principal"]]
    assert _button(screen, "↩️ Retornar").callback_data == "prof:p:0"

    screen = await driver.press(screen, "✅ Escolher Secundário")
    assert "— Então… Ferreiro como principal e Artífice como secundário." in screen.text
    assert _rows(screen) == [["✅ Confirmar Escolha"], ["↩️ Retornar"], ["🏠 Menu Principal"]]
    assert _button(screen, "↩️ Retornar").callback_data == "prof:is:0:1"
    # Nada é gravado antes de Confirmar Escolha.
    assert await driver.slots() == ({}, 5000)

    screen = await driver.press(screen, "✅ Confirmar Escolha")
    # Confirmado: menu Personagem, com o retrato do jogador.
    assert screen.text.startswith("👤 <b>Personagem</b>")
    screen = await driver.click("character:professions")
    assert screen.text == "🔨 <b>Ofícios</b>"
    assert _rows(screen) == [
        ["⚒️ Ferreiro"],
        ["⚙️ Artífice"],
        ["🔎 Pesquisa de Receitas"],
        ["🧩 Comprar Componentes"],
        ["🔄 Trocar Ofícios"],
        ["↩️ Retornar"],
        ["🏠 Menu Principal"],
    ]
    assert await driver.slots() == (
        {"primary": ("blacksmith", 1, 0), "secondary": ("artificer", 1, 0)},
        5000,
    )

    # Visitas seguintes: direto no menu de Ofícios, sem repetir a introdução.
    screen = await driver.click("character:professions")
    assert "Nem todo saber nasce de uma espada" not in screen.text
    assert screen.text.startswith("🔨 <b>Ofícios</b>")
    assert _button(screen, "↩️ Retornar").callback_data == "character:root"
    # Callbacks antigos do primeiro acesso também levam ao Hub e não regravam nada.
    for stale in ("prof:init", "prof:ip:2", "prof:p:2", "prof:is:2:3", "prof:s:2:3"):
        screen = await driver.click(stale)
        assert screen.text.startswith("🔨 <b>Ofícios</b>")
    await driver.click("prof:c:2:3")
    assert await driver.slots() == (
        {"primary": ("blacksmith", 1, 0), "secondary": ("artificer", 1, 0)},
        5000,
    )


@pytest.mark.asyncio
async def test_recipe_list_filters_detail_and_create_preview_confirm_commit(database):
    driver = await _setup(
        database,
        841103,
        professions={"primary": ("blacksmith", 1, 0), "secondary": ("artificer", 1, 0)},
    )
    async with driver.sessions.begin() as session:
        character = await session.scalar(
            select(Character).where(Character.telegram_id == driver.actor)
        )
        session.add_all(
            [
                MaterialStack(
                    character_id=character.id,
                    material_id="material.tdo.ferro_de_fuligem",
                    quantity=7,
                    bound=False,
                ),
                MaterialStack(
                    character_id=character.id,
                    material_id="material.tdo.residuo_ocaso",
                    quantity=3,
                    bound=False,
                ),
            ]
        )
        character_id = character.id

    # Decisão do autor 2026-12-02: o molde de Darian não tem mais o botão Receitas no Hub;
    # a lista de Receitas segue acessível pelo callback direto (ponto em aberto).
    screen = await driver.click("craft:list:all:0")
    assert "🔎 <b>Filtro</b> · <code>Todos</code>" in screen.text
    assert "📄 <b>Página</b> · <code>1/" in screen.text
    # Filtro ativo sem botão, demais em duas colunas (lógica do Inventário).
    assert ["⚒️ Ferreiro", "⚙️ Artífice"] in _rows(screen)
    assert "📚 Todos" not in _labels(screen)
    assert _button(screen, "↩️ Retornar").callback_data == "prof:root"
    # Sem status de disponibilidade na lista.
    assert "🔒" not in screen.text and "Disponível" not in screen.text

    screen = await driver.press(screen, "⚒️ Ferreiro")
    assert "🔎 <b>Filtro</b> · <code>Ferreiro</code>" in screen.text
    assert ["⚙️ Artífice", "📚 Todos"] in _rows(screen)
    assert "⚒️ Ferreiro" not in _labels(screen)
    recipe_buttons = [
        button
        for row in screen.reply_markup.inline_keyboard
        for button in row
        if button.callback_data.startswith("craft:r:")
    ]
    assert recipe_buttons
    for button in recipe_buttons:
        recipe = RECIPE_DEFINITIONS[int(button.callback_data.split(":")[2])]
        assert recipe.profession_id == "blacksmith"
        assert recipe.unlock_id is None  # Receitas especiais desconhecidas não aparecem

    # Filtro de um Ofício inativo cai em Todos.
    assert "🔎 <b>Filtro</b> · <code>Todos</code>" in (await driver.click("craft:list:2:0")).text

    index = next(
        i
        for i, item in enumerate(RECIPE_DEFINITIONS)
        if item.recipe_id == "recipe.tdo.blacksmith.weapon_espada.comum"
    )
    recipe = RECIPE_DEFINITIONS[index]
    assert recipe.profession_id == "blacksmith"
    screen = await driver.click(f"craft:r:{index}:0:0")
    assert (
        f"⚒️ <b>Ofício</b> · <code>Ferreiro</code>\n"
        f"🔓 <b>Requisito</b> · <code>Nv. {recipe.required_level}</code>"
    ) in screen.text
    assert "📜 <b>Materiais Necessários:</b>" in screen.text
    assert "🧲 <b>Ferro de Fuligem</b> · " in screen.text and "/" in screen.text
    assert _rows(screen) == [["🛠️ Criar"], ["↩️ Retornar"], ["🏠 Menu Principal"]]
    assert _button(screen, "↩️ Retornar").callback_data == "craft:list:0:0"

    # Molde 11: "🛠️ Criar" produz direto, sem tela de Preview.
    screen = await driver.press(screen, "🛠️ Criar")
    assert "Criação concluída" in screen.text
    assert _button(screen, "↩️ Retornar").callback_data == f"craft:r:{index}:0:0"
    async with driver.sessions() as session:
        items = (
            await session.scalars(
                select(EquipmentItem).where(EquipmentItem.character_id == character_id)
            )
        ).all()
        assert len(items) == 1

    # Sem materiais: o detalhe fica como está e o motivo vem em pop-up.
    detail = await driver.click(f"craft:r:{index}:0:0")
    await driver.press(detail, "🛠️ Criar")
    answer = _last_answer(driver.bot)
    assert answer.show_alert and answer.text == "Materiais Insuficientes"
    assert _last_screen(driver.bot).text == detail.text


@pytest.mark.asyncio
async def test_replace_primary_and_secondary_with_cancel_and_cost(database):
    driver = await _setup(
        database,
        841104,
        level=10,
        crowns=5000,
        professions={"primary": ("blacksmith", 18, 300), "secondary": ("artificer", 9, 40)},
    )
    original = await driver.slots()
    cost = profession_change_cost(10, replacement=True)
    assert cost == 25  # ceil(1,00 × C(10)), C(n) = 10 + 1,5n

    hub = await driver.click("character:professions")
    screen = await driver.press(hub, "🔄 Trocar Ofícios")
    assert "⚒️ <b>Ferreiro</b> · <code>Principal</code>\n📈 <b>Nível</b> · <code>Nv. 18</code>" in (
        screen.text
    )
    assert "⚙️ <b>Artífice</b> · <code>Secundário</code>" in screen.text
    assert "⚠️ O Ofício Secundário vai no máximo até o Nv. 15" in screen.text
    assert _rows(screen) == [
        ["🔄 Alterar Principal", "🔄 Alterar Secundário"],
        ["↩️ Retornar"],
        ["🏠 Menu Principal"],
    ]
    assert _button(screen, "↩️ Retornar").callback_data == "prof:root"

    screen = await driver.press(screen, "🔄 Alterar Principal")
    # Todos menos o Principal atual; o Secundário aparece e vira troca de posições.
    assert "Alterar Principal" in screen.text
    assert _rows(screen) == [
        ["⚙️ Artífice", "⚗️ Alquimista"],
        ["🧵 Curteiro", "💎 Joalheiro"],
        ["↩️ Retornar"],
        ["🏠 Menu Principal"],
    ]
    assert _button(screen, "↩️ Retornar").callback_data == "prof:change"
    # Callback forjado com o Principal atual não abre confirmação.
    assert "Confirmar Troca" not in (await driver.click("prof:replace:p:0")).text

    screen = await driver.press(await driver.click("prof:slot:p"), "⚗️ Alquimista")
    assert "⚒️ <b>Ofício Atual</b> · <code>Ferreiro · Nv. 18</code>" in screen.text
    assert "⚗️ <b>Novo Principal</b> · <code>Alquimista · Nv. 1</code>" in screen.text
    assert f"🪙 <b>Custo</b> · <code>{cost} Coroas</code>" in screen.text
    assert "⚠️ O progresso do Ferreiro será perdido." in screen.text
    assert _rows(screen) == [["✅ Confirmar"], ["↩️ Retornar"], ["🏠 Menu Principal"]]
    preview = screen

    screen = await driver.press(preview, "↩️ Retornar")
    assert "Alterar Principal" in screen.text
    assert await driver.slots() == original

    screen = await driver.press(preview, "✅ Confirmar")
    assert screen.text.startswith("🔨 <b>Ofícios</b>")
    # Ferreiro abandonado: progresso perdido; Secundário intacto.
    assert await driver.slots() == (
        {"primary": ("alchemist", 1, 0), "secondary": ("artificer", 9, 40)},
        5000 - cost,
    )

    screen = await driver.click("prof:slot:s")
    assert _rows(screen) == [
        ["⚒️ Ferreiro", "⚗️ Alquimista"],
        ["🧵 Curteiro", "💎 Joalheiro"],
        ["↩️ Retornar"],
        ["🏠 Menu Principal"],
    ]
    screen = await driver.press(screen, "⚒️ Ferreiro")
    assert "Darian" not in screen.text
    assert "⚙️ <b>Ofício Atual</b> · <code>Artífice · Nv. 9</code>" in screen.text
    assert "⚒️ <b>Novo Secundário</b> · <code>Ferreiro · Nv. 1</code>" in screen.text
    assert _button(screen, "↩️ Retornar").callback_data == "prof:slot:s"
    await driver.press(screen, "✅ Confirmar")
    # O Ferreiro volta no nível inicial: nada ficou guardado do abandono.
    assert await driver.slots() == (
        {"primary": ("alchemist", 1, 0), "secondary": ("blacksmith", 1, 0)},
        5000 - 2 * cost,
    )

    # Coroas insuficientes: pop-up e nenhuma mudança.
    async with driver.sessions.begin() as session:
        character = await session.scalar(
            select(Character).where(Character.telegram_id == driver.actor)
        )
        character.crowns = 0
    before = await driver.slots()
    screen = await driver.click("prof:replace:p:3")
    await driver.press(screen, "✅ Confirmar")
    answer = _last_answer(driver.bot)
    assert answer.show_alert and answer.text == "Coroas Insuficientes"
    assert await driver.slots() == before


@pytest.mark.asyncio
async def test_swap_keeps_secondary_level_and_drops_progress_above_secondary_cap(database):
    driver = await _setup(
        database,
        841105,
        level=20,
        crowns=5000,
        professions={"primary": ("blacksmith", 18, 300), "secondary": ("artificer", 9, 40)},
    )
    original = await driver.slots()
    cost = profession_change_cost(20, replacement=False)
    assert cost == 20  # ceil(0,50 × C(20)) = ceil(0,50 × 40)

    # Escolher o Secundário em "Alterar Principal" é a troca de posições (sem botão Inverter).
    screen = await driver.press(await driver.click("prof:slot:p"), "⚙️ Artífice")
    assert "Inverter" not in screen.text
    assert "🔄 <b>Trocar Posições</b>" in screen.text
    assert "⚠️ O Ferreiro perde o progresso acima do Nv. 15." in screen.text
    assert "⚙️ <b>Artífice</b> · <code>Nv. 9 → Principal</code>" in screen.text
    assert "⚒️ <b>Ferreiro</b> · <code>Nv. 18 → Nv. 15</code>" in screen.text
    assert f"🪙 <b>Custo</b> · <code>{cost} Coroas</code>" in screen.text
    assert _rows(screen) == [["✅ Confirmar"], ["↩️ Retornar"], ["🏠 Menu Principal"]]
    preview = screen

    screen = await driver.press(preview, "↩️ Retornar")
    assert "🔄 <b>Trocar Ofícios</b>" in screen.text
    assert await driver.slots() == original

    await driver.press(preview, "✅ Confirmar")
    assert await driver.slots() == (
        {"primary": ("artificer", 9, 40), "secondary": ("blacksmith", 15, 0)},
        5000 - cost,
    )

    # Trocar de volta: nada acima do teto, então sem aviso de perda.
    screen = await driver.press(await driver.click("prof:slot:p"), "⚒️ Ferreiro")
    assert "🔄 <b>Trocar Posições</b>" in screen.text
    assert "perde o progresso" not in screen.text

    # Confirmação antiga (token de antes da troca) não aplica nada.
    before = await driver.slots()
    await driver.press(preview, "✅ Confirmar")
    assert _last_answer(driver.bot).show_alert
    assert await driver.slots() == before


def test_replacement_options_use_two_by_two_grid_when_four_are_eligible():
    four = ("artificer", "alchemist", "leatherworker", "jeweler")
    rows = [[b.text for b in row] for row in render_replace_profession("secondary", four).keyboard.inline_keyboard]  # noqa: E501
    assert rows == [
        ["⚙️ Artífice", "⚗️ Alquimista"],
        ["🧵 Curteiro", "💎 Joalheiro"],
        ["↩️ Retornar"],
        ["🏠 Menu Principal"],
    ]
    three = four[1:]
    rows = [[b.text for b in row] for row in render_replace_profession("primary", three).keyboard.inline_keyboard]  # noqa: E501
    assert rows == [[f"{PROFESSION_BY_ID[p].emoji} {PROFESSION_BY_ID[p].name}"] for p in three] + [
        ["↩️ Retornar"], ["🏠 Menu Principal"]
    ]
    assert ProfessionProgress  # tipo público usado pelas telas


@pytest.mark.asyncio
async def test_telegram_porto_alchemy_preview_confirmation_and_duplicate_callback(database):
    actor = 841102
    actor, _road = await _seed_road(database, actor=actor)
    sessions = database[1]
    profession_service = ProfessionService(sessions, "ocaso")
    assert await profession_service.initial_selection(actor, "alchemist", "artificer")
    async with sessions.begin() as session:
        character = await session.scalar(select(Character).where(Character.telegram_id == actor))
        character.level = 40
        character.crowns = 41310
        world = await session.get(WorldState, character.id)
        world.region = "Várzeas Carmesins"
        world.location = "Porto da Salmoura"
        alchemist = await session.scalar(
            select(CharacterProfession).where(
                CharacterProfession.character_id == character.id,
                CharacterProfession.profession_id == "alchemist",
            )
        )
        alchemist.level = 12
        session.add(Brazier(character_id=character.id, brazier_id="varzeas.brazier.porto"))
        session.add_all(
            [
                MaterialStack(
                    character_id=character.id,
                    material_id=VARZEAS_REAGENT,
                    quantity=3,
                    bound=False,
                ),
                MaterialStack(
                    character_id=character.id,
                    material_id=VARZEAS_ESSENCE,
                    quantity=1,
                    bound=False,
                ),
            ]
        )
        character_id = character.id

    driver = _Driver(database, actor)
    recipe_index = next(
        index
        for index, recipe in enumerate(RECIPE_DEFINITIONS)
        if recipe.recipe_id == "recipe.varzeas.alchemist.heal.varzeas.iv"
    )
    screen = await driver.click(f"craft:r:{recipe_index}:2:0")
    assert "⚒️ <b>Ofício</b> · <code>Alquimista</code>" in screen.text
    screen = await driver.press(screen, "🛠️ Criar")
    assert "Criação concluída" in screen.text
    assert "Poção de Cura da Salmoura" in screen.text

    async with sessions() as session:
        character = await session.get(Character, character_id)
        potion = await session.scalar(
            select(ConsumableStack).where(
                ConsumableStack.character_id == character_id,
                ConsumableStack.consumable_id == "consumable.heal.varzeas.iv",
            )
        )
        assert character.crowns == 41303
        assert potion is not None and potion.quantity == 1


@pytest.mark.asyncio
async def test_character_menu_without_professions_only_warns(database):
    """Pelo menu Personagem, sem Ofícios escolhidos, nada abre: a tela anterior fica."""
    driver = await _setup(database, 841190)
    await driver.dispatcher.feed_raw_update(
        driver.bot, callback_update("character:crafts", update_id=1, actor=841190)
    )
    calls = [call.args[1] for call in driver.bot.session.make_request.await_args_list]
    assert [type(call).__name__ for call in calls] == ["AnswerCallbackQuery"]
    assert calls[0].show_alert and "Você ainda não escolheu seus Ofícios." in calls[0].text


@pytest.fixture(autouse=True)
def _recipes_already_known(monkeypatch):
    """Aqui o assunto é a fabricação: o aprendizado é de ``test_recipe_gate.py``."""
    monkeypatch.setattr("asterion.domain.recipe_gate.needs_learning", lambda recipe: False)
