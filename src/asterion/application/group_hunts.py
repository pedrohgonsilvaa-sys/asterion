"""Persistent shared combat for manual Caçadas started from a social Group."""

from __future__ import annotations

import random
from collections.abc import Sequence
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from hashlib import sha256
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from asterion.application.active_arts import load_active_art_configuration
from asterion.application.combat_names import combat_display_name
from asterion.application.contracts import count_defeated
from asterion.application.equipment_configuration import (
    load_equipment_configuration,
    reconcile_character_hp,
)
from asterion.application.fallen_xp import (
    SCOPE_REGION,
    apply_pve_death,
    recover_fallen_xp,
)
from asterion.application.groups import ActivityEligibility, GroupError
from asterion.application.vigor import reconcile_character_vigor, spend_action_vigor
from asterion.domain.combat import (
    FLEE_ACTION,
    act,
    active_player_key,
    combat_consumable_options,
    pass_turn,
    use_combat_consumable,
    withdraw_fighter,
)
from asterion.domain.combat_math import StatMultipliers
from asterion.domain.road import (
    HUNT_PROFILES,
    RULESET,
    CreatureCombatantSpec,
    PlayerCombatantSpec,
    create_creature_party_combat,
    creature_for,
    eligible_creature_weights,
    hunt_enemy_level,
    hunt_profile_for_location,
    select_creature,
    select_variant,
    unlock_level_blockers,
)
from asterion.domain.tdo_combat import hunt_unlock_blocked_message
from asterion.infrastructure.db.combat_codec import decode, encode
from asterion.infrastructure.db.models import (
    Character,
    ConsumableStack,
    ExplorationAttempt,
    GameActivity,
    GroupActivityParticipant,
    GroupActivityProposal,
    GroupHuntEncounter,
    GroupHuntMember,
    HuntContext,
    RewardComponent,
    RewardEvent,
    SocialGroup,
    WorldState,
)

if TYPE_CHECKING:
    from asterion.application.road import RoadService, RoadView

GROUP_HUNT_CONTENT = "road_group_hunt"
GROUP_HUNT_TURN_TIMEOUT_SECONDS = 180
GROUP_HUNT_INACTIVE_TIMEOUTS = 3
# Vida e Ataque do grupo de monstros, para o risco ficar perto do solo (``scripts/sim_chefes.py``).
GROUP_HUNT_HP_FACTORS = (Decimal("1.00"), Decimal("2.60"), Decimal("4.20"), Decimal("5.80"))
GROUP_HUNT_ATTACK_FACTORS = (
    Decimal("1.00"), Decimal("1.70"), Decimal("2.20"), Decimal("2.75")
)


DESBRAVAR_SOURCE = "desbravar"
# Comuns vêm em bando e Elites podem trazer Comuns; Chefe continua sozinho.
PACK_CATEGORIES = frozenset({"common", "elite"})
# Vida de um Elite em relação a cada Comum que o acompanha.
ELITE_HP_WEIGHT = 2
# Ataque de cada monstro do bando, por (jogadores, monstros), sobre o Ataque do grupo.
# Calibrado em 2026-12-31 para o risco ficar perto do de um monstro só.
PACK_ATTACK_SHARES = {
    (2, 2): Decimal("0.70"),
    (3, 2): Decimal("0.80"),
    (3, 3): Decimal("0.62"),
    (4, 2): Decimal("0.85"),
    (4, 3): Decimal("0.69"),
    (4, 4): Decimal("0.56"),
}
# Elite com Comuns bate menos que um bando só de Comuns do mesmo tamanho; este é o ajuste.
ELITE_ATTACK_BOOSTS = {
    (2, 2): Decimal("1.28"),
    (3, 2): Decimal("1.15"),
    (3, 3): Decimal("1.25"),
    (4, 2): Decimal("1.07"),
    (4, 3): Decimal("1.13"),
    (4, 4): Decimal("1.20"),
}


def _desbravar_locals(location: str) -> tuple[str, ...]:
    """Locais que o Desbravar usa ali: os do hub, ou o próprio Local (Câmara usa as Ruínas)."""
    from asterion.application.road import CAMARA, HUB_DESBRAVAR_DELEGATES, RUINS_PROFILE

    if location == CAMARA:
        return (RUINS_PROFILE.local_id,)
    here = hunt_profile_for_location(location)
    if location not in HUB_DESBRAVAR_DELEGATES and here is not None:
        return (here.local_id,)
    return tuple(
        local_id
        for local_id, _level in HUB_DESBRAVAR_DELEGATES.get(location, ())
        if local_id in HUNT_PROFILES
    )


def group_hunt_scaling(roster_size: int) -> StatMultipliers:
    if not 2 <= roster_size <= 4:
        raise ValueError("group hunts require a frozen roster of two to four characters")
    index = roster_size - 1
    return StatMultipliers(
        GROUP_HUNT_HP_FACTORS[index],
        GROUP_HUNT_ATTACK_FACTORS[index],
        Decimal(1),
        Decimal(1),
    )


def group_hunt_pack_size(seed: str, roster_size: int, category: str) -> int:
    """De 1 monstro até 1 por jogador, com a mesma chance (pedido do autor 2026-12-31)."""
    if category not in PACK_CATEGORIES:
        return 1
    return random.Random(f"{seed}:pack").randint(1, roster_size)


def pack_escort(seed: str, level: int, profile, group_levels: Sequence[int]):
    """A criatura comum do mesmo Local que acompanha um Elite; ``None`` se não houver."""
    for attempt in range(50):
        creature = select_creature(
            f"{seed}:escort:{attempt}", level, profile=profile, group_levels=group_levels
        )
        if creature.category == "common":
            return creature
    return None


def group_hunt_enemies(
    creature, level: int, variant: str | None, roster_size: int, count: int, escort=None
) -> tuple[CreatureCombatantSpec, ...]:
    """Divide a força do grupo entre os monstros: a Vida total se mantém.

    ``escort`` é ``(criatura, nível)`` de quem acompanha um Elite.
    """
    scale = group_hunt_scaling(roster_size)
    share = PACK_ATTACK_SHARES.get((roster_size, count), Decimal(1))
    lead_weight = ELITE_HP_WEIGHT if escort is not None and count > 1 else 1
    total = lead_weight + count - 1
    if escort is not None:
        share *= ELITE_ATTACK_BOOSTS.get((roster_size, count), Decimal(1))
    specs = []
    for index in range(count):
        kind, kind_level = (creature, level) if index == 0 or escort is None else escort
        specs.append(
            CreatureCombatantSpec(
                kind,
                kind_level,
                "enemy" if index == 0 else f"pack_{index + 1}",
                variant if index == 0 or escort is None else None,
                stat_multipliers=StatMultipliers(
                    scale.hp * (lead_weight if index == 0 else 1) / total,
                    scale.attack * share,
                    scale.defense,
                    scale.agility,
                ),
            )
        )
    return tuple(specs)


def number_pack(combat) -> None:
    """Numera monstros iguais (Lobo 1, Lobo 2) para a escolha de alvo."""
    enemies = [fighter for fighter in combat.fighters.values() if fighter.side == "enemy"]
    names = [fighter.name for fighter in enemies]
    seen: dict[str, int] = {}
    for fighter, name in zip(enemies, names, strict=True):
        if names.count(name) > 1:
            seen[name] = seen.get(name, 0) + 1
            fighter.name = f"{name} {seen[name]}"


class GroupHuntUnlockBlocked(GroupError):
    """Decisão 11 (TdO v1.0.18): nenhuma criatura do Local serve a todos os membros."""

    def __init__(self, names: Sequence[str]):
        super().__init__("hunt_unlock_level_blocked")
        self.names = tuple(names)
        self.user_message = hunt_unlock_blocked_message(self.names)


class GroupHuntService:
    """Owns the shared snapshot; each member keeps an individual activity and receipt."""

    def __init__(
        self,
        sessions: async_sessionmaker[AsyncSession],
        server_id: str,
        road: RoadService,
    ) -> None:
        self.sessions = sessions
        self.server_id = server_id
        self.road = road

    async def context_payload(
        self, actor: int, participant_ids: Sequence[UUID] | None = None
    ) -> dict:
        async with self.sessions() as session:
            character = await self._character(session, actor)
            if character is None:
                raise GroupError("character_missing")
            world = await session.scalar(
                select(WorldState).where(WorldState.character_id == character.id)
            )
            profile = (
                await self.road._available_local_profile(session, character, world, "hunt")
                if world is not None
                else None
            )
            if profile is None:
                raise GroupError("hunt_unavailable")
            if participant_ids:
                rows = {
                    item.id: item
                    for item in (
                        await session.scalars(
                            select(Character).where(Character.id.in_(list(participant_ids)))
                        )
                    ).all()
                }
                roster = [rows[item] for item in participant_ids if item in rows]
                blocked = unlock_level_blockers(
                    profile, [(item.name, item.level) for item in roster]
                )
                if blocked:
                    raise GroupHuntUnlockBlocked(blocked)
            return {
                "local_id": profile.local_id,
                "location": world.location,
                "title": "Caçada em Grupo",
                "checkpoint": profile.label,
            }

    async def desbravar_payload(self, actor: int, participant_ids: Sequence[UUID]) -> dict:
        """Desbravar do Líder em Grupo: a mesma luta compartilhada, começando no hub.

        Usa as listas de criaturas dos Locais da Região, como o Desbravar solo do hub, e só
        sorteia um Local que tenha criatura para o nível de todos.
        """
        async with self.sessions() as session:
            character = await self._character(session, actor)
            world = (
                await session.scalar(
                    select(WorldState).where(WorldState.character_id == character.id)
                )
                if character is not None
                else None
            )
            if world is None:
                raise GroupError("hunt_unavailable")
            rows = (
                await session.execute(
                    select(Character.name, Character.level).where(
                        Character.id.in_(list(participant_ids))
                    )
                )
            ).all()
            levels = [row.level for row in rows]
            options = [
                local_id
                for local_id in _desbravar_locals(world.location)
                if levels
                and eligible_creature_weights(HUNT_PROFILES[local_id], max(levels), levels)
            ]
            if not options:
                # Só há nomes a citar se alguém está abaixo do nível em todos os Locais daqui.
                blocked = [
                    set(
                        unlock_level_blockers(
                            HUNT_PROFILES[local_id], [(row.name, row.level) for row in rows]
                        )
                    )
                    for local_id in _desbravar_locals(world.location)
                ]
                names = set.intersection(*blocked) if blocked else set()
                if names:
                    raise GroupHuntUnlockBlocked(sorted(names))
                raise GroupError("hunt_unavailable")
            return {
                "source": DESBRAVAR_SOURCE,
                "local_id": random.choice(options),
                "location": world.location,
                "title": "Desbravar",
                "checkpoint": world.region,
            }

    async def _profile(self, session, character, world, payload: dict):
        """Perfil da luta: o Local do hub sorteado no Desbravar, ou o Local da Caçada."""
        if payload.get("source") == DESBRAVAR_SOURCE:
            local_id = payload.get("local_id")
            return (
                HUNT_PROFILES[local_id] if local_id in _desbravar_locals(world.location) else None
            )
        return await self.road._available_local_profile(session, character, world, "hunt")

    async def character_id(self, actor: int) -> UUID | None:
        async with self.sessions() as session:
            character = await self._character(session, actor)
            return character.id if character is not None else None

    async def eligibility(
        self, session: AsyncSession, character: Character, payload: dict
    ) -> ActivityEligibility:
        local_id = payload.get("local_id")
        location = payload.get("location")
        world = await session.scalar(
            select(WorldState).where(WorldState.character_id == character.id)
        )
        profile = (
            await self._profile(session, character, world, payload)
            if world is not None
            else None
        )
        active = await session.scalar(
            select(GameActivity.id).where(
                GameActivity.character_id == character.id,
                GameActivity.status == "active",
            ).limit(1)
        )
        pending_hunt_result = await session.scalar(
            select(HuntContext.id)
            .join(GameActivity, HuntContext.game_activity_id == GameActivity.id)
            .where(
                HuntContext.character_id == character.id,
                HuntContext.result_acknowledged.is_(False),
                GameActivity.content_id.in_(("road_manual_hunt", GROUP_HUNT_CONTENT)),
                GameActivity.status.in_(("completed", "failed")),
            )
            .limit(1)
        )
        pending_exploration = await session.scalar(
            select(ExplorationAttempt.id)
            .where(
                ExplorationAttempt.character_id == character.id,
                ExplorationAttempt.status.in_(("completed", "failed")),
                ExplorationAttempt.result_acknowledged.is_(False),
            )
            .limit(1)
        )
        eligible = bool(
            profile is not None
            and world is not None
            and profile.local_id == local_id
            and world.location == location
            and character.hp > 0
            and not character.delivery_blocked
            and active is None
            and pending_hunt_result is None
            and pending_exploration is None
        )
        if not eligible:
            return ActivityEligibility("ineligible")
        facts = {
            "character": character.id.hex,
            "level": character.level,
            "local_id": profile.local_id,
            "location": world.location,
            "hp_alive": character.hp > 0,
        }
        fingerprint = sha256(repr(sorted(facts.items())).encode()).hexdigest()
        return ActivityEligibility("eligible", fingerprint, facts)

    async def create_activity(
        self,
        session: AsyncSession,
        proposal: GroupActivityProposal,
        characters: Sequence[Character],
    ) -> str:
        if proposal.context_payload.get("source") == DESBRAVAR_SOURCE:
            # Desbravar não espera rival: a luta abre na hora para todos.
            return await self._create_pve_encounter(session, proposal, characters)
        return await self.road.pvpve.queue_group_hunt(session, proposal, characters)

    async def materialize_queued_pve(
        self,
        session: AsyncSession,
        proposal: GroupActivityProposal,
        characters: Sequence[Character],
        activities: Sequence[GameActivity],
        *,
        collision_id: UUID | None = None,
        domain_eligible: dict[UUID, bool] | None = None,
        reference_level: int | None = None,
        seed: str | None = None,
    ) -> str:
        """Turn an accepted hunt intent into its frozen shared PvE encounter."""
        return await self._create_pve_encounter(
            session,
            proposal,
            characters,
            activities=activities,
            collision_id=collision_id,
            domain_eligible=domain_eligible,
            reference_level=reference_level,
            seed=seed,
        )

    async def _create_pve_encounter(
        self,
        session: AsyncSession,
        proposal: GroupActivityProposal,
        characters: Sequence[Character],
        *,
        activities: Sequence[GameActivity] | None = None,
        collision_id: UUID | None = None,
        domain_eligible: dict[UUID, bool] | None = None,
        reference_level: int | None = None,
        seed: str | None = None,
    ) -> str:
        if not 2 <= len(characters) <= 4:
            raise GroupError("group_roster_size_invalid")
        if activities is not None and len(activities) != len(characters):
            raise GroupError("hunt_context_changed")
        context = proposal.context_payload
        world_rows = list(
            (
                await session.scalars(
                    select(WorldState)
                    .where(WorldState.character_id.in_([item.id for item in characters]))
                    .order_by(WorldState.character_id)
                    .with_for_update()
                )
            ).all()
        )
        worlds = {row.character_id: row for row in world_rows}
        if len(worlds) != len(characters):
            raise GroupError("hunt_context_changed")
        profile = None
        for character in characters:
            world = worlds[character.id]
            current = await self._profile(session, character, world, context)
            if (
                current is None
                or current.local_id != context.get("local_id")
                or world.location != context.get("location")
                or character.hp <= 0
                or character.delivery_blocked
            ):
                raise GroupError("hunt_context_changed")
            if profile is None:
                profile = current
            elif profile.local_id != current.local_id:
                raise GroupError("hunt_context_changed")
        assert profile is not None

        seed = seed or sha256(f"group-hunt:{proposal.id.hex}".encode()).hexdigest()
        reference_level = reference_level or max(character.level for character in characters)
        blocked = unlock_level_blockers(
            profile, [(item.name, item.level) for item in characters]
        )
        if blocked:
            raise GroupHuntUnlockBlocked(blocked)
        creature = select_creature(
            seed,
            reference_level,
            profile=profile,
            group_levels=[item.level for item in characters],
        )
        enemy_level = hunt_enemy_level(profile, creature, reference_level, seed=seed)
        variant = select_variant(seed, creature, profile=profile)
        roster_size = len(characters)
        scale = group_hunt_scaling(roster_size)

        specs: list[PlayerCombatantSpec] = []
        config_by_character: dict[UUID, object] = {}
        for index, character in enumerate(characters, start=1):
            equipment = await load_equipment_configuration(session, character)
            arts = await load_active_art_configuration(session, character)
            reconcile_character_hp(character, equipment)
            config_by_character[character.id] = equipment
            specs.append(
                PlayerCombatantSpec(
                    fighter_key=f"p{index}",
                    character_id=str(character.id),
                    name=await combat_display_name(session, character),
                    character_class=character.character_class,
                    race=character.race,
                    level=character.level,
                    hp=character.hp,
                    equipment_configuration=equipment,
                    active_art_ids=arts.art_ids,
                    active_art_snapshots=tuple(slot.to_data() for slot in arts.slots),
                )
            )

        encounter_id = uuid4()
        count = group_hunt_pack_size(seed, roster_size, creature.category)
        escort = None
        if count > 1 and creature.category == "elite":
            add = pack_escort(seed, reference_level, profile, [c.level for c in characters])
            if add is None:
                count = 1
            else:
                escort = (add, hunt_enemy_level(profile, add, reference_level, seed=seed))
        combat = create_creature_party_combat(
            encounter_id,
            characters[0].name,
            characters[0].character_class,
            characters[0].race,
            characters[0].hp,
            group_hunt_enemies(
                creature, enemy_level, variant, roster_size, count, escort
            ),
            player_level=reference_level,
            equipment_configuration=config_by_character[characters[0].id],
            ruleset_version=RULESET,
            flavor=f"A ameaça surge em {profile.label}.",
            opening_log=(
                f"🐾 {creature.name} surge entre a fuligem."
                if count == 1
                else f"🐾 {creature.name} surge com {count - 1}× {escort[0].name}."
                if escort is not None
                else f"🐾 {count}× {creature.name} surgem entre a fuligem."
            ),
            configure_combat=number_pack,
            party=tuple(specs),
            field=True,
        )
        group_id = await session.scalar(
            select(SocialGroup.id).where(
                SocialGroup.server_id == self.server_id,
                SocialGroup.id == proposal.group_id,
                SocialGroup.status == "active",
            )
        )
        if group_id is None:
            raise GroupError("not_in_group")
        deadline_at = (
            None
            if combat.result or active_player_key(combat) is None
            else datetime.now(UTC) + timedelta(seconds=GROUP_HUNT_TURN_TIMEOUT_SECONDS)
        )
        encounter = GroupHuntEncounter(
            id=encounter_id,
            group_id=proposal.group_id,
            proposal_id=proposal.id,
            local_id=profile.local_id,
            creature_id=creature.creature_id,
            category=creature.category,
            enemy_level=enemy_level,
            reference_level=reference_level,
            variant=variant,
            seed=seed,
            roster_size=roster_size,
            scaling_snapshot={
                "roster_size": roster_size,
                "enemy_count": count,
                "hp_factor": str(scale.hp),
                "attack_factor": str(scale.attack),
                "defense_factor": str(scale.defense),
                "agility_factor": str(scale.agility),
            },
            combat_id=combat.id,
            ruleset_version=RULESET,
            state_version=combat.version,
            combat_snapshot=encode(combat),
            status="active",
            deadline_at=deadline_at,
        )
        session.add(encounter)
        await session.flush()
        for index, (character, spec) in enumerate(zip(characters, specs, strict=True), start=1):
            activity = (
                activities[index - 1]
                if activities is not None
                else GameActivity(
                    id=uuid4(),
                    character_id=character.id,
                    content_id=GROUP_HUNT_CONTENT,
                    status="active",
                    state_version=combat.version,
                    ruleset_version=RULESET,
                    last_valid_action_at=datetime.now(UTC),
                )
            )
            activity.content_id = GROUP_HUNT_CONTENT
            activity.status = "active"
            activity.state_version = combat.version
            activity.ruleset_version = RULESET
            activity.last_valid_action_at = datetime.now(UTC)
            session.add(activity)
            await session.flush()
            member_seed = f"{seed}:{character.id.hex}"
            session.add(
                GroupHuntMember(
                    group_hunt_encounter_id=encounter.id,
                    character_id=character.id,
                    game_activity_id=activity.id,
                    actor_key=spec.fighter_key,
                    ordinal=index,
                    loot_seed=member_seed,
                )
            )
            session.add(
                HuntContext(
                    game_activity_id=activity.id,
                    character_id=character.id,
                    local_id=profile.local_id,
                    creature_id=creature.creature_id,
                    category=creature.category,
                    enemy_level=enemy_level,
                    variant=variant,
                    seed=member_seed,
                    loot_profile="hunt",
                    pvpve_collision_id=collision_id,
                    pvpve_reference_level=reference_level if collision_id is not None else None,
                    pvpve_domain_eligible=bool(
                        domain_eligible and domain_eligible.get(character.id, False)
                    ),
                )
            )
            await self.road._bestiary(
                session,
                character.id,
                creature.creature_id,
                variant=variant,
                elite=creature.category == "elite",
                grant_observation_xp=True,
                observation_level=enemy_level,
                observation_category=creature.category,
            )
            await self.road._record_charneca_habitat(
                session, character.id, creature.creature_id, profile
            )
        await session.flush()
        return encounter.id.hex

    async def handle_action(
        self,
        actor: int,
        activity_id: UUID,
        version: int,
        action: str | None = None,
        *,
        consumable_id: str | None = None,
        target_id: str | None = None,
        effect_id: str | None = None,
    ) -> tuple[bool, RoadView | None]:
        async with self.sessions.begin() as session:
            character_seed = await self._character(session, actor)
            if character_seed is None:
                return False, None
            encounter_id = await self._member_encounter_id(
                session, activity_id, character_seed.id
            )
            seed_member = (
                await session.get(GroupHuntMember, (encounter_id, character_seed.id))
                if encounter_id is not None
                else None
            )
            if seed_member is None:
                return False, None
            encounter = await session.scalar(
                select(GroupHuntEncounter)
                .where(GroupHuntEncounter.id == seed_member.group_hunt_encounter_id)
                .with_for_update()
            )
            if encounter is None:
                return True, None
            members = list(
                (
                    await session.scalars(
                        select(GroupHuntMember)
                        .where(GroupHuntMember.group_hunt_encounter_id == encounter.id)
                        .order_by(GroupHuntMember.character_id)
                        .with_for_update()
                    )
                ).all()
            )
            character_ids = sorted((row.character_id for row in members), key=str)
            characters = list(
                (
                    await session.scalars(
                        select(Character)
                        .where(Character.id.in_(character_ids))
                        .order_by(Character.id)
                        .with_for_update()
                    )
                ).all()
            )
            activities = list(
                (
                    await session.scalars(
                        select(GameActivity)
                        .where(GameActivity.id.in_([row.game_activity_id for row in members]))
                        .order_by(GameActivity.id)
                        .with_for_update()
                    )
                ).all()
            )
            member_by_character = {row.character_id: row for row in members}
            activity_by_id = {row.id: row for row in activities}
            character_by_id = {row.id: row for row in characters}
            member = member_by_character.get(character_seed.id)
            activity = activity_by_id.get(activity_id)
            if member is None or activity is None or activity.status != "active":
                return True, await self._result_view(session, character_seed, activity)
            if encounter.status != "active":
                return True, await self._result_view(session, character_seed, activity)
            if self.road._expired(activity):
                return True, await self._expire_in_session(
                    session,
                    encounter,
                    members,
                    character_by_id,
                    activity_by_id,
                    character_seed.id,
                )
            combat = decode(
                encounter.combat_snapshot,
                encounter.combat_id,
                encounter.ruleset_version,
                encounter.state_version,
            )
            if (
                version != encounter.state_version
                or activity.state_version != version
                or active_player_key(combat) != member.actor_key
            ):
                current = await self._combat_view(
                    session, character_seed, activity, encounter, members, combat
                )
                if consumable_id is not None:
                    current = replace(
                        current,
                        consumable_notice=self._consumable_notice(
                            combat, member, encounter.category
                        ),
                    )
                return True, current
            if (action is None) == (consumable_id is None):
                return True, await self._combat_view(
                    session, character_seed, activity, encounter, members, combat
                )
            if action == FLEE_ACTION:
                return True, await self._flee(
                    session, encounter, members, character_by_id, activity_by_id, combat, member
                )
            if action is not None:
                updated = act(
                    combat,
                    action,
                    target_id=target_id,
                    actor_key=member.actor_key,
                    effect_id=effect_id,
                )
            else:
                stack = await session.scalar(
                    select(ConsumableStack)
                    .where(
                        ConsumableStack.character_id == character_seed.id,
                        ConsumableStack.consumable_id == consumable_id,
                        ConsumableStack.belt_quantity > 0,
                    )
                    .with_for_update()
                )
                if stack is None:
                    return True, await self._combat_view(
                        session, character_seed, activity, encounter, members, combat
                    )
                updated = use_combat_consumable(
                    combat,
                    consumable_id or "",
                    target_id=target_id,
                    effect_id=effect_id,
                    budget_limit=None,
                    actor_key=member.actor_key,
                )
                if updated.version != combat.version:
                    stack.belt_quantity -= 1
                    member.consumable_uses += 1
            if updated.version == combat.version:
                return True, await self._combat_view(
                    session, character_seed, activity, encounter, members, combat
                )

            member.consecutive_timeouts = 0
            member.inactive_for_contribution = False
            self._persist_combat(
                encounter, members, character_by_id, activity_by_id, updated, valid_action=True
            )
            if updated.result:
                await self._settle_terminal(
                    session, encounter, members, character_by_id, activity_by_id, updated
                )
                return True, await self._result_view(session, character_seed, activity)
            await session.flush()
            return True, await self._combat_view(
                session, character_seed, activity, encounter, members, updated
            )

    async def _flee(self, session, encounter, members, characters, activities, combat, member):
        """Fugir em Grupo: só quem foge sai, com o HP que tem; os outros seguem lutando.

        Sem recompensa e sem perda de XP. Se ninguém de pé sobrar, o grupo perde, e a queda
        vale para quem já estava caído.
        """
        character = characters[member.character_id]
        activity = activities[member.game_activity_id]
        now = datetime.now(UTC)
        member.result = "fled"
        member.settlement_state = "settled"
        member.settled_at = now
        activity.status = "completed"
        activity.last_valid_action_at = now
        await reconcile_character_vigor(session, character)
        spend_action_vigor(character)
        context = await session.scalar(
            select(HuntContext)
            .where(HuntContext.game_activity_id == activity.id)
            .with_for_update()
        )
        if context is not None:
            context.result_acknowledged = True
            if context.pvpve_collision_id is not None:
                await self.road.pvpve.finish_prey_member(
                    session, context.pvpve_collision_id, character.id, victory=False
                )
        reservation = await session.scalar(
            select(GroupActivityParticipant)
            .where(
                GroupActivityParticipant.proposal_id == encounter.proposal_id,
                GroupActivityParticipant.character_id == character.id,
            )
            .with_for_update()
        )
        if reservation is not None:
            reservation.reservation_state = "released"
        updated = withdraw_fighter(combat, member.actor_key)
        self._persist_combat(
            encounter, members, characters, activities, updated, valid_action=True
        )
        if updated.result:
            await self._settle_terminal(
                session, encounter, members, characters, activities, updated
            )
        await session.flush()
        from asterion.application.road import RoadView, _location_label

        return RoadView(
            "hunt_fled",
            character.id,
            _location_label(encounter.local_id),
            activity_id=activity.id,
            vigor=character.vigor,
            max_vigor=character.max_vigor,
            name=character.name,
            hp=character.hp,
            max_hp=character.max_hp,
            creature=creature_for(context.creature_id).name if context is not None else None,
            combat_context="group_hunt",
        )

    @staticmethod
    def _persist_combat(
        encounter, members, characters, activities, updated, *, valid_action: bool
    ) -> None:
        """Store the new shared snapshot and set the next 180s turn deadline.

        ``valid_action`` is False for a timeout pass, which must not refresh the
        activity's last valid action time.
        """
        now = datetime.now(UTC)
        encounter.combat_snapshot = encode(updated)
        encounter.state_version = updated.version
        encounter.deadline_at = (
            None
            if updated.result
            else now + timedelta(seconds=GROUP_HUNT_TURN_TIMEOUT_SECONDS)
        )
        for row in members:
            if row.result == "fled":
                continue
            roster_activity = activities[row.game_activity_id]
            fighter = updated.fighters.get(row.actor_key)
            if fighter is not None:
                characters[row.character_id].hp = fighter.hp
            roster_activity.state_version = updated.version
            if valid_action:
                roster_activity.last_valid_action_at = now
            if updated.result:
                roster_activity.status = (
                    "completed" if updated.result == "victory" else "failed"
                )
                row.result = updated.result

    async def run_maintenance(
        self, *, now: datetime | None = None, limit: int = 100
    ) -> int:
        """Pass the turn of every Group Hunt whose 180s deadline has elapsed."""
        now = now or datetime.now(UTC)
        async with self.sessions() as session:
            due = (
                await session.scalars(
                    select(GroupHuntEncounter.id)
                    .join(SocialGroup, SocialGroup.id == GroupHuntEncounter.group_id)
                    .where(
                        SocialGroup.server_id == self.server_id,
                        GroupHuntEncounter.status == "active",
                        GroupHuntEncounter.deadline_at <= now,
                    )
                    .order_by(GroupHuntEncounter.deadline_at)
                    .limit(limit)
                )
            ).all()
        resolved = 0
        for encounter_id in due:
            if await self._resolve_turn_timeout(encounter_id, now):
                resolved += 1
        return resolved

    async def _resolve_turn_timeout(self, encounter_id: UUID, now: datetime) -> bool:
        async with self.sessions.begin() as session:
            encounter = await session.scalar(
                select(GroupHuntEncounter)
                .where(GroupHuntEncounter.id == encounter_id)
                .with_for_update()
            )
            if (
                encounter is None
                or encounter.status != "active"
                or encounter.deadline_at is None
                or encounter.deadline_at > now
            ):
                return False
            members = list(
                (
                    await session.scalars(
                        select(GroupHuntMember)
                        .where(GroupHuntMember.group_hunt_encounter_id == encounter.id)
                        .order_by(GroupHuntMember.character_id)
                        .with_for_update()
                    )
                ).all()
            )
            characters = {
                row.id: row
                for row in (
                    await session.scalars(
                        select(Character)
                        .where(Character.id.in_([row.character_id for row in members]))
                        .order_by(Character.id)
                        .with_for_update()
                    )
                ).all()
            }
            activities = {
                row.id: row
                for row in (
                    await session.scalars(
                        select(GameActivity)
                        .where(GameActivity.id.in_([row.game_activity_id for row in members]))
                        .order_by(GameActivity.id)
                        .with_for_update()
                    )
                ).all()
            }
            combat = decode(
                encounter.combat_snapshot,
                encounter.combat_id,
                encounter.ruleset_version,
                encounter.state_version,
            )
            actor_key = active_player_key(combat)
            member = next((row for row in members if row.actor_key == actor_key), None)
            if combat.result or member is None:
                encounter.deadline_at = None
                return False
            member.total_timeouts += 1
            member.consecutive_timeouts += 1
            if member.consecutive_timeouts >= GROUP_HUNT_INACTIVE_TIMEOUTS:
                member.inactive_for_contribution = True
            updated = pass_turn(combat, member.actor_key)
            self._persist_combat(
                encounter, members, characters, activities, updated, valid_action=False
            )
            if updated.result:
                await self._settle_terminal(
                    session, encounter, members, characters, activities, updated
                )
            await session.flush()
            return True

    async def view_for_activity(self, session, character, activity):
        member = await session.scalar(
            select(GroupHuntMember).where(GroupHuntMember.game_activity_id == activity.id)
        )
        if member is None:
            return None
        encounter = await session.get(GroupHuntEncounter, member.group_hunt_encounter_id)
        if encounter is None:
            return None
        members = list(
            (
                await session.scalars(
                    select(GroupHuntMember)
                    .where(GroupHuntMember.group_hunt_encounter_id == encounter.id)
                    .order_by(GroupHuntMember.character_id)
                )
            ).all()
        )
        if activity.status != "active" or encounter.status != "active":
            view = await self._result_view(session, character, activity)
            return replace(view, combat_context="group_hunt") if view is not None else None
        combat = decode(
            encounter.combat_snapshot,
            encounter.combat_id,
            encounter.ruleset_version,
            encounter.state_version,
        )
        return await self._combat_view(session, character, activity, encounter, members, combat)

    async def expire_from_road(self, session, character, activity):
        """Keep reads lock-safe; the next submitted action performs expiration atomically.

        Road resume already holds one member's Character row. Mutating the entire
        roster from that lock order could deadlock against the encounter-first action
        path, so expiration is committed by ``handle_action`` instead.
        """
        return await self.view_for_activity(session, character, activity)

    async def consumable_selection(
        self,
        actor: int,
        activity_id: UUID,
        version: int,
        *,
        screen: str = "items",
        item_id: str | None = None,
        target_id: str | None = None,
        parent: str = "items",
    ):
        async with self.sessions() as session:
            character = await self._character(session, actor)
            if character is None:
                return None
            activity = await session.scalar(
                select(GameActivity).where(
                    GameActivity.id == activity_id,
                    GameActivity.character_id == character.id,
                )
            )
            if activity is None:
                return None
            view = await self.view_for_activity(session, character, activity)
            if view is None or view.kind != "combat":
                return view
            if view.state_version != version:
                member = await session.scalar(
                    select(GroupHuntMember).where(
                        GroupHuntMember.game_activity_id == activity_id,
                        GroupHuntMember.character_id == character.id,
                    )
                )
                encounter = (
                    await session.get(GroupHuntEncounter, member.group_hunt_encounter_id)
                    if member is not None
                    else None
                )
                return replace(
                    view,
                    consumable_notice=(
                        self._consumable_notice(view.combat, member, encounter.category)
                        if member is not None and encounter is not None
                        else None
                    ),
                )
            if screen == "combat":
                return view
            if screen == "items":
                return replace(view, consumable_screen="items") if view.consumable_options else view

            from asterion.domain.consumables import definition as consumable_definition

            item = consumable_definition(item_id or "")
            item_options = tuple(
                option for option in view.consumable_options if option.item_id == item_id
            )
            if item is None or not item_options:
                return replace(
                    view,
                    consumable_screen="items" if view.consumable_options else None,
                    consumable_notice="⚠️ Consumível · Não está mais disponível.",
                )
            if screen == "choose_item":
                if item.targets_enemy:
                    targets = tuple(dict.fromkeys(option.target_id for option in item_options))
                    if len(targets) > 1:
                        return replace(
                            view,
                            consumable_screen="targets",
                            selected_consumable_id=item.id,
                            selection_parent="items",
                        )
                    target_id = targets[0] if targets else None
                    parent = "items"
                else:
                    target_id = item_options[0].target_id
                    parent = "items"
                selected = tuple(option for option in item_options if option.target_id == target_id)
                return self.road._selection_after_target(
                    view, item, target_id, selected, parent=parent
                )
            if screen == "choose_target" and item.targets_enemy:
                selected = tuple(option for option in item_options if option.target_id == target_id)
                if not selected:
                    return replace(
                        view,
                        consumable_screen="items" if view.consumable_options else None,
                        consumable_notice="⚠️ Dissipador · Sem Alvo Válido",
                    )
                return self.road._selection_after_target(
                    view, item, target_id, selected, parent="targets"
                )
            if screen == "targets" and item.targets_enemy:
                targets = tuple(dict.fromkeys(option.target_id for option in item_options))
                return replace(
                    view,
                    consumable_screen="targets" if len(targets) > 1 else "items",
                    selected_consumable_id=item.id if len(targets) > 1 else None,
                    selection_parent="items",
                    consumable_notice=(
                        "⚠️ Dissipador · Sem Alvo Válido" if not targets else None
                    ),
                )
            if screen == "effects" and target_id is not None:
                selected = tuple(
                    option
                    for option in item_options
                    if option.target_id == target_id and option.effect_id is not None
                )
                if len(selected) > 1:
                    return replace(
                        view,
                        consumable_screen="effects",
                        selected_consumable_id=item.id,
                        selected_target_id=target_id,
                        selection_parent=parent,
                    )
                if len(selected) == 1:
                    return replace(view, ready_consumable_option=selected[0])
            return replace(
                view,
                consumable_screen="items" if view.consumable_options else None,
                consumable_notice="⚠️ Consumível · Não está mais disponível.",
            )

    async def _combat_view(self, session, character, activity, encounter, members, combat):
        member = next((row for row in members if row.game_activity_id == activity.id), None)
        actor_key = member.actor_key if member is not None else None
        consumables = ()
        quantities = ()
        if actor_key is not None and active_player_key(combat) == actor_key:
            stacks = list(
                (
                    await session.scalars(
                        select(ConsumableStack)
                        .where(
                            ConsumableStack.character_id == character.id,
                            ConsumableStack.belt_quantity > 0,
                        )
                        .order_by(ConsumableStack.consumable_id)
                    )
                ).all()
            )
            quantities = tuple((row.consumable_id, row.belt_quantity) for row in stacks)
            consumables = combat_consumable_options(
                combat,
                tuple(item for item, _ in quantities),
                budget_limit=None,
                actor_key=actor_key,
            )
        from asterion.application.road import RoadView, _location_label

        return RoadView(
            "combat",
            character.id,
            _location_label(encounter.local_id),
            activity_id=activity.id,
            encounter_id=encounter.id,
            combat_id=encounter.combat_id,
            combat=combat,
            state_version=encounter.state_version,
            vigor=character.vigor,
            max_vigor=character.max_vigor,
            name=await combat_display_name(session, character),
            hp=character.hp,
            max_hp=character.max_hp,
            consumable_options=consumables,
            consumable_quantities=quantities,
            combat_context="group_hunt",
            combat_actor_key=actor_key,
        )

    @staticmethod
    def _consumable_notice(combat, member, category: str) -> str | None:
        actor_key = active_player_key(combat) or member.actor_key
        fighter = combat.fighters.get(actor_key)
        if fighter is None:
            return None
        if fighter.cooldowns.get("consumable", 0) > fighter.opportunity:
            return "⏳ Consumíveis · Em Recarga"
        return None

    async def _result_view(self, session, character, activity):
        if activity is None:
            return None
        context = await session.scalar(
            select(HuntContext).where(HuntContext.game_activity_id == activity.id)
        )
        if context is not None and context.result_acknowledged:
            world = await session.scalar(
                select(WorldState).where(WorldState.character_id == character.id)
            )
            return await self.road._view_for_world(session, character, world) if world else None
        if activity.status == "completed":
            view = await self.road._hunt_victory_view(session, character, activity)
        else:
            view = await self.road._hunt_defeat_view(session, character, activity, context)
        return replace(view, combat_context="group_hunt") if view is not None else None

    async def _settle_terminal(
        self, session, encounter, members, characters, activities, combat
    ) -> None:
        now = datetime.now(UTC)
        encounter.status = "completed" if combat.result == "victory" else "failed"
        encounter.resolved_at = now
        encounter.deadline_at = None
        kills = count_defeated(combat.fighters, {member.actor_key for member in members})
        for member in members:
            if member.result == "fled":
                continue
            character = characters[member.character_id]
            activity = activities[member.game_activity_id]
            context = await session.scalar(
                select(HuntContext)
                .where(HuntContext.game_activity_id == activity.id)
                .with_for_update()
            )
            evidence_ids = set()
            if context is not None:
                evidence_ids = await self.road._record_bestiary_combat_events(
                    session, character.id, context, combat
                )
            fighter = combat.fighters[member.actor_key]
            if combat.result == "victory":
                level_before = character.level
                character.road_kills += kills
                config = await load_equipment_configuration(session, character)
                # PowerlevelFactor individual (GDD 3795): gap para o maior nível do Grupo.
                level_gap = (
                    max(characters[row.character_id].level for row in members) - character.level
                )
                await self.road._settle_hunt(
                    session,
                    character,
                    activity,
                    encounter.id,
                    evidence_ids,
                    equipment_configuration=config,
                    level_gap=level_gap,
                )
                world = await session.scalar(
                    select(WorldState)
                    .where(WorldState.character_id == character.id)
                    .with_for_update()
                )
                region_id = world.region if world is not None else None
                if fighter.hp <= 0:
                    # L3: membro caído num grupo que vence não perde nem recupera XP caído.
                    await self.road._recover_normal_pve_defeat(
                        session, character, encounter.local_id, world
                    )
                    if character.level > level_before:  # subir de nível recupera tudo
                        character.hp = character.max_hp
                elif region_id is not None:
                    if recovered := recover_fallen_xp(character, SCOPE_REGION, region_id):
                        event_id = await session.scalar(
                            select(RewardEvent.id).where(
                                RewardEvent.character_id == character.id,
                                RewardEvent.source_id == f"activity:{activity.id}",
                            )
                        )
                        if event_id is not None:
                            session.add(
                                RewardComponent(
                                    reward_event_id=event_id,
                                    kind="fallen_xp",
                                    quantity=recovered,
                                    payload={},
                                )
                            )
                        from asterion.application.progression import (
                            consolidate_character_level,
                        )

                        await consolidate_character_level(session, character)
                activity.status = "completed"
                member.result = "victory"
            else:
                activity.status = "failed"
                member.result = "defeat"
                await reconcile_character_vigor(session, character)
                spend_action_vigor(character)
                if context is not None and context.pvpve_collision_id is not None:
                    await self.road.pvpve.finish_prey_member(
                        session,
                        context.pvpve_collision_id,
                        character.id,
                        victory=False,
                    )
                world = await session.scalar(
                    select(WorldState)
                    .where(WorldState.character_id == character.id)
                    .with_for_update()
                )
                if world is not None:
                    apply_pve_death(
                        character,
                        SCOPE_REGION,
                        world.region,
                        f"road:{activity.id}",
                    )
                await self.road._recover_normal_pve_defeat(
                    session, character, encounter.local_id, world
                )
            member.settlement_state = "settled"
            member.settled_at = now
            activity.last_valid_action_at = now
        proposal = await session.get(
            GroupActivityProposal, encounter.proposal_id, with_for_update=True
        )
        if proposal is not None and proposal.status == "started":
            proposal.status = "completed" if combat.result == "victory" else "failed"
            proposal.finished_at = now
            proposal.revision += 1
        reservations = list(
            (
                await session.scalars(
                    select(GroupActivityParticipant)
                    .where(GroupActivityParticipant.proposal_id == encounter.proposal_id)
                    .with_for_update()
                )
            ).all()
        )
        for row in reservations:
            row.reservation_state = "released"
        await session.flush()

    async def _expire_in_session(
        self,
        session,
        encounter,
        members,
        characters,
        activities,
        viewer_character_id,
    ):
        now = datetime.now(UTC)
        encounter.status = "failed"
        encounter.resolved_at = now
        encounter.deadline_at = None
        viewer_activity = None
        for member in members:
            character = characters[member.character_id]
            activity = activities[member.game_activity_id]
            if member.character_id == viewer_character_id:
                viewer_activity = activity
            if activity.status == "active":
                activity.status = "failed"
                activity.last_valid_action_at = now
                await reconcile_character_vigor(session, character, now=now)
                spend_action_vigor(character)
                context = await session.scalar(
                    select(HuntContext)
                    .where(HuntContext.game_activity_id == activity.id)
                    .with_for_update()
                )
                if context is not None and context.pvpve_collision_id is not None:
                    await self.road.pvpve.finish_prey_member(
                        session,
                        context.pvpve_collision_id,
                        character.id,
                        victory=False,
                    )
                # F3: inatividade até expirar conta como morte.
                world = await session.scalar(
                    select(WorldState)
                    .where(WorldState.character_id == character.id)
                    .with_for_update()
                )
                if world is not None:
                    apply_pve_death(
                        character,
                        SCOPE_REGION,
                        world.region,
                        f"road:{activity.id}",
                    )
                await self.road._recover_normal_pve_defeat(
                    session, character, encounter.local_id, world
                )
                from asterion.application.progression import consolidate_character_level

                await consolidate_character_level(session, character)
                member.result = "defeat"
                member.settlement_state = "settled"
                member.settled_at = now
        proposal = await session.get(
            GroupActivityProposal, encounter.proposal_id, with_for_update=True
        )
        if proposal is not None and proposal.status == "started":
            proposal.status = "failed"
            proposal.finished_at = now
            proposal.cancel_reason = "activity_expired"
            proposal.revision += 1
        reservations = list(
            (
                await session.scalars(
                    select(GroupActivityParticipant)
                    .where(GroupActivityParticipant.proposal_id == encounter.proposal_id)
                    .with_for_update()
                )
            ).all()
        )
        for row in reservations:
            row.reservation_state = "released"
        await session.flush()
        if viewer_activity is None:
            return None
        viewer = characters[viewer_character_id]
        context = await session.scalar(
            select(HuntContext).where(HuntContext.game_activity_id == viewer_activity.id)
        )
        view = await self.road._hunt_defeat_view(session, viewer, viewer_activity, context)
        return replace(view, combat_context="group_hunt") if view is not None else None

    async def _character(self, session, actor: int):
        return await session.scalar(
            select(Character).where(
                Character.telegram_id == actor,
                Character.server_id == self.server_id,
            )
        )

    @staticmethod
    async def _member_encounter_id(session, activity_id, character_id):
        return await session.scalar(
            select(GroupHuntMember.group_hunt_encounter_id).where(
                GroupHuntMember.game_activity_id == activity_id,
                GroupHuntMember.character_id == character_id,
            )
        )
