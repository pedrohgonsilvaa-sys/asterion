"""Etapa 4 dos itens: passivas, elevar raridade, Receita Lendária da Região e Mestrias."""

from collections import Counter
from decimal import Decimal
from uuid import uuid4

import pytest
from sqlalchemy import select

from asterion.application.equipment_modifications import (
    EquipmentModificationRejected,
    EquipmentModificationService,
)
from asterion.application.equipment_view import EquipmentViewService
from asterion.bot.combat_duel_hud import history_lines
from asterion.bot.equipment_modification_ui import render_elevation, render_passive_choice
from asterion.bot.equipment_ui import render_equipment_detail
from asterion.domain import item_passives as ip
from asterion.domain import veu_combat as vc
from asterion.domain.combat import (
    act,
    apply_dot_stacks,
    healing_received_multiplier,
    use_combat_consumable,
)
from asterion.domain.equipment_modifications import added_secondary
from asterion.domain.equipment_stats import item_snapshot_from_persisted
from asterion.domain.professions import (
    LEGENDARY_RECIPES_BY_REGION,
    RECIPE_BY_ID,
    elevation_materials,
    elevation_recipe,
    legendary_recipe_drop,
    profession_perks,
    recipe_materials,
)
from asterion.domain.recipe_items import recipe_for_item_family, recipe_item_payload
from asterion.domain.regional_equipment import MISSION_TEMPLATES, REGIONAL_TEMPLATES
from asterion.domain.road import materialize_regional_equipment
from asterion.infrastructure.db.combat_codec import decode, encode
from asterion.infrastructure.db.models import (
    Character,
    EquipmentItem,
    MaterialStack,
)
from tests.test_misturas import _combat
from tests.test_oficios_etapa3 import _artisan, _craft

D = Decimal


def _fighting(passive=None, value="0.10", *, hp="1000", enemy_attack="0", boss=False):
    state = _combat(hp, boss=boss)
    if passive:
        state.fighters["player"].passives = {passive: D(value)}
    enemy = state.fighters["enemy"]
    if enemy_attack != "0":
        enemy.stats = type(enemy.stats)(D("100000"), D(enemy_attack), D("100"), D("50"))
    return state


def _damage(state):
    after = act(state, "attack")
    event = next(e for e in after.events if e.actor == "player")
    return event.damage, after


def _events(state, passive_id):
    return [e for e in state.mechanic_events if e.action == f"passive:{passive_id}"]


# ---------------------------------------------------------------- catálogo e sorteio


def test_each_piece_draws_one_passive_of_its_kind_forever():
    assert {kind: len(ids) for kind, ids in ip.PASSIVES_BY_KIND.items()} == {
        ip.WEAPON: 7, ip.ARMOR: 6, ip.ACCESSORY: 6, ip.ARTIFACT: 6,
    }
    for slot, core, kind in (
        ("2H", {"ATQ": 1}, ip.WEAPON),
        ("Secundária", {"ATQ": 1, "DEF": 1}, ip.WEAPON),
        ("Secundária", {"HP": 1, "DEF": 1}, ip.ARMOR),
        ("Torso", {"HP": 1, "DEF": 1}, ip.ARMOR),
        ("Acessório", {"HP": 1}, ip.ACCESSORY),
        ("Artefato", {"HP": 1}, ip.ARTIFACT),
    ):
        def draw(item_id, rarity, slot=slot, core=core):
            return ip.passive_of(
                {"core": core}, item_instance_id=item_id, item_slot=slot, rarity=rarity
            )

        ids = [str(uuid4()) for _ in range(200)]
        drawn = [draw(item_id, "Lendário") for item_id in ids]
        assert set(drawn) == set(ip.PASSIVES_BY_KIND[kind])
        # Elevar não troca a passiva.
        assert drawn == [draw(item_id, "Mítico") for item_id in ids]
        epic = {draw(item_id, "Épico") for item_id in ids}
        assert epic == (set(drawn) if kind in {ip.ACCESSORY, ip.ARTIFACT} else {None})
        assert draw(ids[0], "Raro") is None


def test_mission_item_has_no_second_passive():
    payload = {"core": {"HP": 1}, "special_effect_id": "vigia"}
    from asterion.domain.mission_effects import EFFECT_TEXT

    payload["special_effect_id"] = next(iter(EFFECT_TEXT))
    assert (
        ip.passive_of(payload, item_instance_id="x", item_slot="Artefato", rarity="Lendário")
        is None
    )


def test_same_passive_twice_does_not_add_up():
    class Item:
        def __init__(self, rarity):
            self.passive, self.rarity, self.set_key = ip.ALGOZ, rarity, None

    assert ip.active_passives([Item("Lendário"), Item("Mítico")]) == {ip.ALGOZ: D("0.09")}


def test_text_shows_the_number_of_the_rarity():
    assert ip.passive_line(ip.SEDE, "Mítico") == (
        "Você recupera 4,5% do dano que seus golpes causam."
    )
    assert "3%" in ip.passive_line(ip.FIO_PRECISO, "Lendário")
    assert "40%" not in ip.passive_line(ip.CONTRAGOLPE, "Épico")


# ---------------------------------------------------------------- motor de combate


def _strike(passive, value, **target):
    """Dano do mesmo golpe (mesmo sorteio) sem e com a passiva."""
    combat_id = uuid4()
    results = []
    for chosen in (None, passive):
        state = _fighting(chosen, value)
        state.id = combat_id
        enemy = state.fighters["enemy"]
        if target.get("dot"):
            apply_dot_stacks(
                state, enemy, kind="poison", snapshots=[D(10)], source="player",
                duration=3, application_event="t",
            )
        if target.get("low"):
            enemy.hp = D("20000")
        for flag in target.get("flags", ()):
            state.fighters["player"].path_state.setdefault("passives", {})[flag] = True
        results.append(_damage(state))
    return results[0][0], results[1][0], results[1][1]


@pytest.mark.parametrize(
    ("passive", "value", "target", "bonus"),
    [
        (ip.ALGOZ, "0.50", {"dot": True}, "1.5"),
        (ip.ALGOZ, "0.50", {}, "1"),
        (ip.CARNICEIRO, "0.50", {"dot": True}, "1.5"),
        (ip.EXECUTOR, "0.50", {"low": True}, "1.5"),
        (ip.EXECUTOR, "0.50", {}, "1"),
        (ip.PRIMEIRO_SANGUE, "0.50", {}, "1.5"),
        (ip.CONTRAGOLPE, "0.50", {"flags": (ip.CONTRAGOLPE,)}, "1.5"),
        (ip.CONTRAGOLPE, "0.50", {}, "1"),
        (ip.REVIDE, "0.50", {"flags": (ip.REVIDE,)}, "1.5"),
    ],
)
def test_strike_passives(passive, value, target, bonus):
    base, boosted, _ = _strike(passive, value, **target)
    assert abs(D(boosted) - D(base) * D(bonus)) <= 2


def test_strike_flags_are_spent_once():
    state = _fighting(ip.CONTRAGOLPE)
    state.fighters["player"].path_state["passives"] = {ip.CONTRAGOLPE: True}
    after = act(state, "attack")
    flags = after.fighters["player"].path_state["passives"]
    assert not flags.get(ip.CONTRAGOLPE)
    assert flags[ip.PRIMEIRO_SANGUE]


def test_thirst_and_thorns_and_their_history_lines():
    state = _fighting(ip.SEDE, "0.10", hp="500")
    damage, after = _damage(state)
    (event,) = _events(after, ip.SEDE)
    assert event.healed == (D(damage) / 10).quantize(D(1), "ROUND_HALF_UP")
    assert any("por Sede" in line for line in history_lines(after, "player"))

    state = _fighting(ip.ESPINHOS, "0.50", enemy_attack="100")
    first = len(state.events)  # o inimigo mais rápido já agiu antes de a passiva entrar
    after = act(state, "attack")
    hits = [e for e in after.events[first:] if e.actor == "enemy" and e.damage]
    returned = _events(after, ip.ESPINHOS)
    assert len(hits) == len(returned) > 0
    for hit, event in zip(hits, returned, strict=True):
        assert abs(event.damage - D(hit.damage) / 2) <= 1
    assert any("Espinhos" in line for line in history_lines(after, "player"))


def test_weapon_dots_use_one_draw_and_show_up():
    state = _fighting(ip.PECONHA, "1")
    after = act(state, "attack")
    assert len(after.dot_states[after.fighters["enemy"].id][0].stack_snapshots) == 1
    assert any("Veneno" in line and "Peçonha" in line for line in history_lines(after, "player"))


def test_last_breath_saves_once_and_never_in_pvp():
    state = _fighting(ip.ULTIMO_SUSPIRO, "0.10", hp="5", enemy_attack="5000")
    after = act(state, "attack")
    player = after.fighters["player"]
    assert (player.hp, player.path_state["passives"][ip.ULTIMO_SUSPIRO]) == (1, True)
    assert player.barrier == 100
    assert any("Último Suspiro" in line for line in history_lines(after, "player"))
    assert act(after, "attack").fighters["player"].hp <= 0

    state = _fighting(ip.ULTIMO_SUSPIRO, "0.10", hp="5", enemy_attack="5000")
    state.pvp_mode = True
    assert act(state, "attack").fighters["player"].hp <= 0


def test_ash_skin_and_thick_leather_cut_damage():
    def taken(passive, hp, dot=False):
        state = _fighting(passive, "0.50", hp=hp, enemy_attack="0" if dot else "100")
        state.id = COMBAT_ID
        player = state.fighters["player"]
        if dot:
            apply_dot_stacks(
                state, player, kind="burn", snapshots=[D(1000)], source="enemy",
                duration=3, application_event="t",
            )
        return D(hp) - act(state, "attack").fighters["player"].hp

    global COMBAT_ID
    COMBAT_ID = uuid4()
    assert abs(taken(ip.PELE_DE_CINZA, "399") * 2 - taken(None, "399")) <= 2
    assert taken(ip.PELE_DE_CINZA, "401") == taken(None, "401")
    assert abs(taken(ip.COURO_GROSSO, "900", True) * 2 - taken(None, "900", True)) <= 2


def test_chalice_vigor_and_alchemist_hand():
    def drink(passive):
        state = _fighting(passive, "0.50", hp="100")
        after = use_combat_consumable(state, "consumable.healing_potion.tdo.i")
        return after.fighters["player"].hp - 100

    base = drink(None)
    assert abs(drink(ip.CALICE) - base * D("1.5")) <= 1
    assert abs(drink(ip.VIGOR_DA_CARNE) - base * D("1.5")) <= 1
    state = _fighting(ip.VIGOR_DA_CARNE, "0.50")
    assert healing_received_multiplier(state, "player") == D("1.5")
    state.pvp_mode = True
    assert healing_received_multiplier(state, "player") == D("1.25")


def test_stats_are_halved_in_pvp():
    state = _fighting(ip.FIO_PRECISO, "3")
    player = state.fighters["player"]
    base = player.stat("crit")
    player.passives = {}
    assert base - player.stat("crit") == 3
    player.passives, player.barrier_cap_fraction = {ip.FIO_PRECISO: D(3)}, D("0.5")
    assert player.stat("crit") == base - D("1.5")


def test_state_survives_the_database():
    state = act(_fighting(ip.SEDE, "0.5", hp="500"), "attack")
    copy = decode(encode(state), state.id, state.ruleset, state.version)
    assert copy.fighters["player"].passives == {ip.SEDE: D("0.5")}
    assert _events(copy, ip.SEDE)[0].healed == _events(state, ip.SEDE)[0].healed


# ---------------------------------------------------------------- Flagelo e Ruptura


def _unit(passive, value, **extra):
    unit = vc.PlayerUnit(uuid4(), D(1000), D(1000), D(50), **extra)
    unit.passives = {passive: D(value)}
    return unit


def test_round_barriers_happen_once_and_are_saved():
    unit = _unit(ip.MURALHA, "0.09")
    assert (unit.passive_barrier(ip.MURALHA), unit.passive_barrier(ip.MURALHA)) == (90, 0)
    copy = vc.PlayerUnit(unit.character_id, D(1000), D(1000), D(50))
    copy.passives = dict(unit.passives)
    copy.load_state(unit.state_data())
    assert (copy.barrier, copy.barrier_turns, copy.passive_barrier(ip.MURALHA)) == (90, 2, 0)


# ---------------------------------------------------------------- receitas e elevar


def test_one_legendary_recipe_per_regional_piece():
    assert {key: len(ids) for key, ids in LEGENDARY_RECIPES_BY_REGION.items()} == dict.fromkeys(
        ("tdo", "vde", "nareth", "varzeas", "altos", "confins"), 42
    )
    for region, ids in LEGENDARY_RECIPES_BY_REGION.items():
        for unlock_id in ids:
            recipe = RECIPE_BY_ID[unlock_id]
            assert (recipe.rarity, recipe.required_level) == ("Lendário", 22)
            assert not any("flagelo" in m.material_id for m in recipe.fixed_materials)
            payload = recipe_item_payload(unlock_id)
            assert recipe_for_item_family(payload["family"]) is recipe
            assert not payload["bound"]
        drops = Counter(legendary_recipe_drop(f"{region}{n}", region) for n in range(4000))
        assert set(drops) == set(ids)


def test_elevation_costs_the_whole_craft_plus_nuclei():
    """O exemplo da proposta: arma de 1 mão de Nareth, Nv.30, Raro para Épico."""
    template = next(
        t for t in REGIONAL_TEMPLATES
        if t.region_key == "nareth" and getattr(t, "weapon_type_id", None)
        and elevation_recipe(t.display_name, t.template_id, "Principal", 30, "Épico").output_slot
        == "Principal"
    )
    recipe = elevation_recipe(template.display_name, template.template_id, "Principal", 30, "Épico")
    assert {m.material_id.split(".")[-1]: m.quantity for m in elevation_materials(recipe, 30)} == {
        "bronze_de_marco": 14, "po_de_eixo": 6, "catalisador_elite_iii": 4,
        "fragmento_aprimoramento_iii": 12, "nucleo_observatorio_afundado": 2,
    }
    from asterion.domain.npc_shop import recipe_fee

    assert recipe_fee(recipe, 30) == 55
    legendary = elevation_recipe(
        template.display_name, template.template_id, "Principal", 30, "Lendário"
    )
    nucleus = {m.material_id: m.quantity for m in elevation_materials(legendary, 30)}
    assert nucleus["material.nareth.nucleo_observatorio_afundado"] == 4
    assert len(nucleus) == len(recipe_materials(legendary, 30))


def test_every_piece_that_drops_can_be_elevated():
    for template in (*REGIONAL_TEMPLATES, *(t for r in MISSION_TEMPLATES.values() for t in r)):
        slot = getattr(template, "slot", None)
        for level in (5, 15, 25, 35, 45, 55):
            for rarity in ("Épico", "Lendário"):
                if slot:
                    assert elevation_recipe(
                        template.display_name, template.template_id, slot, level, rarity
                    ), (template.template_id, rarity)
    # Item antigo, sem modelo nem nome conhecido.
    assert elevation_recipe("Peça antiga", None, "Mãos", 30, "Lendário").grade == 3


def test_new_secondary_never_repeats():
    for slot in ("Principal", "2H", "Secundária", "Cabeça", "Mãos", "Pés", "Acessório"):
        first = added_secondary("a", slot, "Raro", 30, [])
        second = added_secondary("a", slot, "Épico", 30, [first])
        third = added_secondary("a", slot, "Lendário", 30, [first, second])
        assert len({row["attribute"] for row in (first, second, third)}) == 3


def test_perks_list_the_three_masteries():
    for profession in ("blacksmith", "leatherworker", "jeweler"):
        assert "1 de 3 passivas" in dict(profession_perks(profession))[30]


# ---------------------------------------------------------------- com banco


async def _rare(database, character_id, *, slot="Principal", rarity="Raro"):
    template = next(
        t for t in REGIONAL_TEMPLATES
        if t.region_key == "tdo" and getattr(t, "slot", None) == "Cabeça"
        and elevation_recipe(t.display_name, t.template_id, "Cabeça", 10, "Épico").profession_id
        == "blacksmith"
    )
    payload = materialize_regional_equipment("seed", rarity, 10, template.template_id)
    payload |= {"enhancement": 7, "rune": {"family": "Persistência", "rarity": "Rara", "grade": 1,
                                           "potency": "1", "bound": False}}
    async with database[1].begin() as session:
        item = EquipmentItem(
            character_id=character_id, source_key=uuid4().hex, item_name=payload["item_name"],
            rarity=rarity, slot=payload["slot"], item_level=10, bound=True, payload=payload,
        )
        session.add(item)
        await session.flush()
        return item.id


async def _stock_for(database, character_id, preview):
    async with database[1].begin() as session:
        await session.execute(
            MaterialStack.__table__.delete().where(MaterialStack.character_id == character_id)
        )
        session.add_all(
            MaterialStack(
                character_id=character_id, material_id=row["material_id"],
                quantity=row["required"], bound=False,
            )
            for row in preview.details["ingredients"]
        )


def _confirm(preview):
    return {
        "expected_item_version": preview.item_version,
        "expected_configuration_version": preview.combat_configuration_version,
        "expected_preview_token": preview.details["token"],
    }


@pytest.mark.asyncio
async def test_elevate_keeps_everything_and_spends_once(database):
    actor = 940101
    _, character_id = await _artisan(database, actor, "blacksmith", 12)
    item_id = await _rare(database, character_id)
    service = EquipmentModificationService(database[1], "ocaso")
    preview = await service.elevation_preview(actor, item_id)
    await _stock_for(database, character_id, preview)
    preview = await service.elevation_preview(actor, item_id)
    assert preview.available, preview.reason
    assert "Raro → Épico" in render_elevation(preview).text
    async with database[1]() as session:
        before = await session.get(EquipmentItem, item_id)
        crowns = (await session.get(Character, character_id)).crowns
    # Grau I no Ofício 12 fica três Graus abaixo: não rende PXP, como fabricar.
    assert await service.elevate(actor, item_id, **_confirm(preview)) == 0
    async with database[1]() as session:
        item = await session.get(EquipmentItem, item_id)
        character = await session.get(Character, character_id)
        left = (await session.scalars(
            select(MaterialStack).where(MaterialStack.character_id == character_id)
        )).all()
        assert (item.rarity, item.payload["rarity"], item.bound) == ("Épico", "Épico", True)
        assert item.payload["enhancement"] == 7
        assert item.payload["rune"] == before.payload["rune"]
        assert item.payload["secondaries"][:1] == before.payload["secondaries"]
        assert len(item.payload["secondaries"]) == 2
        assert character.crowns == crowns - preview.details["crown_cost"]
        assert not left
    # O toque repetido no botão velho não gasta de novo.
    with pytest.raises(EquipmentModificationRejected, match="STALE"):
        await service.elevate(actor, item_id, **_confirm(preview))
    # Lendário pede Ofício 22.
    assert (await service.elevation_preview(actor, item_id)).reason == "PROFESSION_LEVEL"


@pytest.mark.asyncio
async def test_mythic_does_not_go_up_and_legendary_goes_to_mythic(database):
    actor = 940102
    _, character_id = await _artisan(database, actor, "blacksmith", 30)
    service = EquipmentModificationService(database[1], "ocaso")
    item_id = await _rare(database, character_id, rarity="Mítico")
    preview = await service.elevation_preview(actor, item_id)
    assert preview.reason == "ELEVATION_LIMIT"
    render_elevation(preview)
    item_id = await _rare(database, character_id, rarity="Lendário")
    preview = await service.elevation_preview(actor, item_id)
    assert preview.details["target_rarity"] == "Mítico"
    assert preview.details["required_level"] == 28
    render_elevation(preview)


@pytest.mark.asyncio
async def test_mastery_offers_three_passives_to_who_crafted(database):
    from asterion.application.crafting import CraftingService
    from asterion.infrastructure.db.models import Unlock

    actor = 940103
    _, character_id = await _artisan(database, actor, "blacksmith", 30)
    recipe = next(
        RECIPE_BY_ID[i] for i in LEGENDARY_RECIPES_BY_REGION["tdo"]
        if RECIPE_BY_ID[i].profession_id == "blacksmith" and RECIPE_BY_ID[i].output_slot == "Cabeça"
    )
    async with database[1].begin() as session:
        session.add(Unlock(character_id=character_id, unlock_id=recipe.unlock_id))
        for line in recipe.fixed_materials:
            stack = await session.scalar(select(MaterialStack).where(
                MaterialStack.character_id == character_id,
                MaterialStack.material_id == line.material_id,
            ))
            if stack is None:
                session.add(MaterialStack(
                    character_id=character_id, material_id=line.material_id,
                    quantity=line.quantity, bound=False,
                ))
            else:
                stack.quantity = max(stack.quantity, line.quantity)
    result = await _craft(CraftingService(database[1], "ocaso"), actor, recipe.recipe_id)
    from uuid import UUID

    item_id = UUID(result.output_payload["equipment_item_id"])
    views = EquipmentViewService(database[1], "ocaso")
    detail = await views.detail(actor, item_id)
    options = detail.item.passive_options
    assert len(set(options)) == 3 and set(options) <= set(ip.PASSIVES_BY_KIND[ip.ARMOR])
    # Até escolher (ou se vender sem escolher), vale a primeira.
    assert detail.item.passive_line == ip.passive_line(options[0], "Lendário")
    screen = render_passive_choice(detail.item, detail.combat_configuration_version)
    assert len(screen.keyboard.inline_keyboard) == 5
    assert "Escolher Passiva" in str(render_equipment_detail(detail, context="i").keyboard)
    service = EquipmentModificationService(database[1], "ocaso")
    versions = {
        "expected_item_version": detail.item.item_version,
        "expected_configuration_version": detail.combat_configuration_version,
    }
    await service.choose_passive(actor, item_id, 2, **versions)
    detail = await views.detail(actor, item_id)
    assert detail.item.passive_line == ip.passive_line(options[2], "Lendário")
    assert not detail.item.passive_options
    with pytest.raises(EquipmentModificationRejected, match="PASSIVE_CLOSED"):
        await service.choose_passive(
            actor, item_id, 0, expected_item_version=detail.item.item_version,
            expected_configuration_version=detail.combat_configuration_version,
        )


def test_snapshot_keeps_the_passive_it_started_with():
    template = next(t for t in REGIONAL_TEMPLATES if getattr(t, "slot", None) == "Artefato")
    payload = materialize_regional_equipment("s", "Lendário", 10, template.template_id)
    snapshot = item_snapshot_from_persisted(
        item_instance_id="abc", equipped_slot="Artefato", item_slot="Artefato",
        item_level=10, rarity="Lendário", payload=payload,
    )
    assert snapshot.passive in ip.PASSIVES_BY_KIND[ip.ARTIFACT]
    assert snapshot.to_data()["passive_id"] == snapshot.passive




def _boss_hit(unit, *, support=()):
    from asterion.domain import flagelos as fl

    boss = vc.EnemyUnit("varkhenn", D(35_060), D(35_060), D(138), D(100), agility=D(94))
    who = unit.character_id
    intent = vc.PlayerIntent(who, "attack", "varkhenn", 0, tuple(support))
    outcome = vc.resolve_batch(
        {"varkhenn": boss}, {who: unit}, [intent],
        [vc.EnemyDecisionData("varkhenn", "sopro_de_fuligem", (who,), False)],
        kit=fl.kit, level=10,
    )
    rows = [row for row in outcome.history if row["kind"] == "player_passive"]
    return boss, outcome, rows


def test_round_fights_use_the_defensive_passives():
    from asterion.bot.flagelo_ui import history_lines as flagelo_lines
    from asterion.domain.flagelos import FLAGELOS_BY_ID

    plain = _unit(ip.SANGRIA, "0")
    _boss_hit(plain)
    lost = 1000 - plain.hp

    unit = _unit(ip.ESPINHOS, "0.50")
    boss, outcome, rows = _boss_hit(unit)
    assert 35_060 - boss.hp == outcome.damage_by_character[unit.character_id] == rows[0]["amount"]
    assert abs(rows[0]["amount"] - lost / 2) <= 1
    lines = flagelo_lines(
        outcome.history, {str(unit.character_id): "Luiken"}, FLAGELOS_BY_ID["varkhenn"]
    )
    assert any("Espinhos" in line for line in lines)

    unit = _unit(ip.PELE_DE_CINZA, "0.50")
    unit.hp = D(399)
    _boss_hit(unit)
    assert abs((399 - unit.hp) * 2 - lost) <= 2

    unit = _unit(ip.VEU_PARTIDO, "0.10")
    _, _, rows = _boss_hit(unit)
    assert (unit.barrier, unit.barrier_turns, rows[0]["amount"]) == (100, 2, 100)
    _, _, rows = _boss_hit(unit)
    assert not rows

    unit = _unit(ip.ULTIMO_SUSPIRO, "0.10")
    unit.hp = D(5)
    _, outcome, rows = _boss_hit(unit)
    assert (unit.hp, unit.barrier, outcome.defeated_players) == (1, 100, [])
    unit.barrier = D(0)
    _, outcome, rows = _boss_hit(unit)
    assert outcome.defeated_players == [unit.character_id] and not rows


def test_round_heal_from_a_passive_gives_no_credit():
    unit = _unit(ip.SEDE, "0.10")
    unit.hp = D(500)
    who = unit.character_id
    heal = vc.SupportResult(who, who, "passive", 40, credited=False, removed=ip.SEDE)
    outcome = vc.resolve_batch(
        {}, {who: unit}, [vc.PlayerIntent(who, "attack", None, 0, (heal,))], []
    )
    assert unit.hp == 540
    assert not outcome.heal_by_character


def test_echo_gives_the_art_back():
    from asterion.domain.combat import allowed_actions

    art = "art"
    for value, ready in (("1", True), ("0", False)):
        after = act(_fighting(ip.ECO, value), art)
        player = after.fighters["player"]
        assert (art not in player.cooldowns) is ready
        assert bool(_events(after, ip.ECO)) is ready
        assert (art in allowed_actions(after)) is ready


@pytest.mark.asyncio
async def test_flagelo_round_saves_flags_and_heals(database, monkeypatch):
    from asterion.domain.equipment_stats import EquipmentConfigurationSnapshot
    from asterion.infrastructure.db.models import FlageloEvent
    from tests.test_flagelos_consumables import T0, _hurt, _open, _participant, _setup

    chosen = {ip.SEDE: D("0.50"), ip.PRIMEIRO_SANGUE: D("0.30"), ip.MURALHA: D("0.09"),
              ip.PECONHA: D(1)}
    monkeypatch.setattr(EquipmentConfigurationSnapshot, "passives", property(lambda _: chosen))
    service, (a, a_id), (b, b_id) = await _setup(database)
    await _hurt(database, a_id, 10)
    round_ = await _open(database, service, b_id)
    await service.register_action(a, round_.round_number, "attack", now=T0)
    await service.register_action(b, round_.round_number, "attack", now=T0)
    mine = await _participant(database, a_id)
    assert mine.combat_state["passives"][ip.PRIMEIRO_SANGUE] is True
    assert mine.combat_state["passives"][ip.MURALHA] is True
    assert D(mine.combat_state["barrier"]) > 0
    assert mine.hp > 10  # Sede
    assert mine.effective_healing == 0
    async with database[1]() as session:
        event = await session.scalar(select(FlageloEvent))
        assert "poison" in str(event.enemy_state)


def test_recharge_skips_the_echoed_action():
    from types import SimpleNamespace

    from asterion.application.battle_recharge import echoed_actions

    action = uuid4()
    assert echoed_actions(SimpleNamespace(combat_state=None)) == []
    state = {"passives": {ip.ECO: [str(action)]}}
    assert echoed_actions(SimpleNamespace(combat_state=state)) == [action]


def test_buyer_sees_the_passive_before_paying():
    from asterion.bot.inventory_ui import InventoryEntry, item_extra_lines
    from asterion.bot.market_ui import item_card

    template = next(t for t in REGIONAL_TEMPLATES if getattr(t, "slot", None) == "Artefato")
    payload = materialize_regional_equipment("s", "Lendário", 10, template.template_id)
    payload["item_instance_id"] = item_id = str(uuid4())
    line = ip.passive_line(ip.drawn_passive(item_id, ip.ARTIFACT), "Lendário")
    snapshot = {"id": item_id, "slot": "Artefato", "payload": payload, "item_level": 10}
    card = item_card("equipment", "X", "Lendário", snapshot, None, 1, quantity_in_card=False)
    assert f"🌟 {line}" in card
    entry = InventoryEntry(
        kind="equipment", key=item_id, title="X", rarity="Lendário", slot="Artefato",
        item_level=10, payload=payload,
    )
    assert f"🌟 {line}" in item_extra_lines(entry)
