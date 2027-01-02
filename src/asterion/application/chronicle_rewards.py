"""Itens da Crônica além de Coroas e materiais: consumíveis, Chave, Runa e Receita.

Sorteios determinísticos pela chave da fonte: repetir a entrega não muda o item.
Quem chama segura o lock do Personagem.
"""

from __future__ import annotations

from hashlib import sha256

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from asterion.application.engagement import grant_bundle
from asterion.application.item_escrow import return_to_owner
from asterion.application.recipe_items import grant_recipe_item
from asterion.domain import side_missions
from asterion.domain.chronicle import (
    CHAPTER_CONCLUSION_IDS,
    OBJECTIVES_BY_ID,
    ObjectiveKind,
    TrackReward,
    objectives_of,
)
from asterion.domain.chronicle_content import CHAPTER_FOCUS, REGIONS, REGIONS_BY_NAME
from asterion.domain.consumables import (
    CONSUMABLE_CATALOG,
    HEALING_POTION_BY_REGION,
    ConsumableFamily,
)
from asterion.domain.dungeon_keys import DUNGEON_KEY_ITEM_ID
from asterion.domain.engagement import Bundle
from asterion.domain.equipment_modifications import rune_potency_for
from asterion.domain.item_names import rune_names_by_family
from asterion.domain.npc_shop import REGION_ORDER
from asterion.domain.recipe_gate import drop_pool
from asterion.domain.road import crowns as combat_crowns
from asterion.domain.story import ACTS
from asterion.infrastructure.db.models import RewardComponent, RewardEvent

# Região com o nome que o jogador lê -> chave usada por Runas e Receitas.
_REGION_KEYS = {act.region_label: act.region for act in ACTS.values()}


def _pick(source_key: str, options: list):
    return options[int.from_bytes(sha256(source_key.encode()).digest()[:8], "big") % len(options)]


def flask_of(region: str):
    """Frasco de arremesso da Região (o de Sangria)."""
    return next(
        item
        for item in CONSUMABLE_CATALOG.values()
        if item.region == region and item.family is ConsumableFamily.BOMB
    )


async def _consumable(session, character, consumable_id: str, quantity: int, source: str):
    await return_to_owner(
        session, character, "consumable", {"consumable_id": consumable_id}, quantity, source
    )
    return CONSUMABLE_CATALOG[consumable_id].name, quantity


async def grant_extras(
    session: AsyncSession, character, reward: TrackReward, source_key: str
) -> list[tuple[str, int]]:
    """Entrega os itens do marco ou da etapa; devolve (nome, quantidade)."""
    found: list[tuple[str, int]] = []
    if reward.potions:
        potion = HEALING_POTION_BY_REGION[reward.region]
        found.append(
            await _consumable(session, character, potion, reward.potions, f"{source_key}:potion")
        )
    if reward.flasks:
        flask = flask_of(reward.region).id
        found.append(
            await _consumable(session, character, flask, reward.flasks, f"{source_key}:flask")
        )
    if reward.keys:
        await return_to_owner(
            session,
            character,
            "material",
            {"material_id": DUNGEON_KEY_ITEM_ID, "bound": False},
            reward.keys,
            f"{source_key}:key",
        )
        found.append(("Chave de Masmorra", reward.keys))
    if reward.rune:
        grade = REGION_ORDER.index(_REGION_KEYS[reward.region]) + 1
        family = _pick(source_key, list(rune_names_by_family(grade)))
        payload = {
            "family": family,
            "rarity": reward.rune,
            "grade": grade,
            "potency": rune_potency_for(family, reward.rune, grade),
            "bound": True,
        }
        await return_to_owner(session, character, "rune", payload, 1, f"{source_key}:rune")
        found.append((f"Runa {family} ({reward.rune})", 1))
    if reward.recipe:
        options = drop_pool(_REGION_KEYS[reward.region], "Raro")
        if options:
            recipe = _pick(source_key, list(options))
            await grant_recipe_item(
                session, character.id, recipe.recipe_id, f"{source_key}:recipe"
            )
            found.append(("Receita Rara", 1))
    return found


def region_of(chapter: int, level: int) -> tuple[int, str]:
    """(número, nome) da Região em que o jogador vive o capítulo, pelo Nível dele."""
    focus = CHAPTER_FOCUS.get(chapter)
    if focus is not None and level >= REGIONS_BY_NAME[focus].min_level:
        name = focus
    else:
        name = [region for region in REGIONS if level >= region.min_level][-1].name
    return [region.name for region in REGIONS].index(name) + 1, name


def _step_values(objective_id: str, level: int) -> tuple[int, int, TrackReward]:
    """(XP, Coroas, itens) de uma etapa. Descoberta, leituras e entrega somam o XP e as
    Coroas de uma Missão Secundária da Região; a luta paga como a do Desbravar."""
    if objective_id in CHAPTER_CONCLUSION_IDS:
        _number, region = region_of(CHAPTER_CONCLUSION_IDS[objective_id], level)
        return 0, 0, TrackReward(basics=2, potions=1, region=region)
    objective = OBJECTIVES_BY_ID[objective_id]
    number, region = region_of(objective.chapter, level)
    xp, coins = side_missions.rewards(f"S{number}.1")
    nothing = TrackReward(region=region)
    match objective.kind:
        case ObjectiveKind.DESBRAVAR:
            return xp // 2, 0, nothing
        case ObjectiveKind.EVIDENCE:
            return 0, coins // 2, nothing
        case ObjectiveKind.NPC:
            read = any(
                item.kind is ObjectiveKind.EVIDENCE for item in objectives_of(objective.chapter)
            )
            return xp - xp // 2, coins - coins // 2 if read else coins, nothing
        case ObjectiveKind.ENCOUNTER:
            return 0, combat_crowns(level, "common"), TrackReward(basics=1, region=region)
    return 0, 0, nothing


async def pay_step(session: AsyncSession, character, objective_id: str) -> list[str]:
    """Paga a etapa uma vez por Personagem; devolve as linhas do recibo."""
    xp, coins, reward = _step_values(objective_id, character.level)
    if not (xp or coins or reward.basics or reward.potions):
        return []
    source = f"cr01:{objective_id}"
    event = RewardEvent(character_id=character.id, source_id=source)
    session.add(event)
    await session.flush()
    lines: list[str] = []
    for kind, quantity, label in (("xp", xp, "✨ {} XP"), ("crowns", coins, "🪙 {} Coroas")):
        if quantity:
            session.add(RewardComponent(reward_event_id=event.id, kind=kind, quantity=quantity))
            lines.append(label.format(quantity))
    character.xp += xp
    character.crowns += coins
    if reward.basics:
        granted = await grant_bundle(
            session, character, Bundle(0, reward.basics, 0), source, region=reward.region
        )
        lines += [f"📦 {item.quantity}x {item.name}" for item in granted.items]
    lines += [
        f"🎁 {quantity}x {name}"
        for name, quantity in await grant_extras(session, character, reward, source)
    ]
    return lines


def eco_source(day) -> str:
    return f"cr01:eco:{day.isoformat()}"


async def eco_done(session: AsyncSession, character, day) -> bool:
    """O Personagem já venceu o Eco neste ciclo diário."""
    found = await session.scalar(
        select(RewardEvent.id).where(
            RewardEvent.character_id == character.id, RewardEvent.source_id == eco_source(day)
        )
    )
    return found is not None


async def pay_eco(session: AsyncSession, character, region: str, day) -> list[str]:
    """Coroas e material, como no Desbravar, uma vez por dia. O XP é o do inimigo."""
    coins = combat_crowns(character.level, "common")
    source = eco_source(day)
    event = RewardEvent(character_id=character.id, source_id=source)
    session.add(event)
    await session.flush()
    session.add(RewardComponent(reward_event_id=event.id, kind="crowns", quantity=coins))
    character.crowns += coins
    granted = await grant_bundle(session, character, Bundle(0, 1, 0), source, region=region)
    return [f"🪙 {coins} Coroas", *(f"📦 {i.quantity}x {i.name}" for i in granted.items)]
