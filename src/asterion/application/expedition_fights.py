"""O chefe do fim da Expedição: sala de espera e luta simultânea (decisão do autor, 2026-12-24).

A viagem termina e a sala abre. Duas horas depois, ou assim que todos entrarem, a luta começa
com quem estiver nela. Cada rodada fecha quando todos escolheram ou em 30 s, com o mesmo motor
do Juramento (``oath_rounds``). A luta usa a configuração congelada no início e nunca cria
``GameActivity``: a Expedição segue sem travar o personagem (§22.2).

Travas: Expedition -> ExpeditionMember na sala; ExpeditionFight -> ExpeditionFightMember ->
ConsumableStack na rodada. O desfecho (Guild -> Expedition) e o pagamento (Character) usam
transações próprias, retomadas por ``run_fights`` se o processo cair no meio.
"""

from __future__ import annotations

from collections.abc import Awaitable, Callable, Sequence
from datetime import datetime
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import or_, select
from sqlalchemy.dialects.postgresql import insert

from asterion.application.active_arts import load_active_art_configuration
from asterion.application.belt import raise_for_gear, refill_belts
from asterion.application.campaign_coop import campaign_action_intent
from asterion.application.combat_names import tagged_label
from asterion.application.equipment_configuration import (
    load_equipment_configuration,
    resolve_character_combat_stats,
)
from asterion.application.expedition_views import (
    ExpeditionBossNotice,
    ExpeditionCommunityNotice,
    ExpeditionError,
    ExpeditionFighterDamage,
    ExpeditionNotice,
    ExpeditionRoomView,
    ExpeditionRosterEntry,
    ExpeditionView,
)
from asterion.application.guild_honor import grant_to_guild
from asterion.application.guild_upkeep import record_treasury
from asterion.application.oaths import OathCombatView, OathRoundInfo, OathService
from asterion.domain.combat import Combat, combat_consumable_options, use_flask_now
from asterion.domain.equipment_stats import equipment_configuration_from_data
from asterion.domain.expeditions import (
    FIGHT_LIMIT,
    IDLE_ROUNDS,
    ROSTER_MAX,
    ExpeditionResult,
    ExpeditionRoute,
    boss_engine_multipliers,
    boss_level,
    boss_stats,
    outcome_after_boss,
    treasury_reward,
)
from asterion.domain.guild_honor import (
    EXPEDITION_FAILURE_HONOR,
    EXPEDITION_SUCCESS_HONOR,
    HonorSource,
)
from asterion.domain.oath_rounds import (
    ROUND_WINDOW,
    add_stats,
    apply_intent,
    resolve_round,
    round_stats,
    viewer_combat,
)
from asterion.domain.road import RULESET as COMBAT_RULESET
from asterion.domain.road import (
    CreatureCombatantSpec,
    PlayerCombatantSpec,
    create_creature_party_combat,
)
from asterion.infrastructure.db.combat_codec import decode, encode
from asterion.infrastructure.db.models import (
    Character,
    ConsumableStack,
    Expedition,
    ExpeditionFight,
    ExpeditionFightMember,
    ExpeditionMember,
    Guild,
    OutboxMessage,
)

FIGHT_CONTEXT = "expedition"
NOTICE_TOPIC = "expedition.community_notice"
ABSENT_TEXT = (
    "A Guilda {guild} abriu caminho por {route}, mas ninguém apareceu para o último passo. "
    "{boss} esperou, e depois voltou a esperar por outros."
)
_ENEMY_KEY = "enemy"
_SOLO_KEY = "player"

Notifier = Callable[[Sequence[ExpeditionNotice]], Awaitable[None]]


class ExpeditionFights:
    """Parte do ``ExpeditionService`` que cuida do chefe."""

    notifier: Notifier | None = None

    # -------------------------------------------------------------------- sala

    async def enter_boss(
        self, actor: int, *, now: datetime | None = None
    ) -> ExpeditionView:
        """Entra na sala; quando o último chega, a luta começa na hora."""
        now = self._now(now)
        notices: list[ExpeditionNotice] = []
        async with self.sessions.begin() as session:
            character = await self._character(session, actor)
            expedition, member = await self._boss_seat(session, character)
            fight = await session.get(ExpeditionFight, expedition.id)
            if fight is not None:
                fighter = await session.get(
                    ExpeditionFightMember, (expedition.id, character.id)
                )
                if fight.status != "active" or fighter is None or fighter.left_at is not None:
                    raise ExpeditionError("fight_started")
                return await self._fight_view(session, character, fight, fighter, now)
            if member.ready_at is None:
                member.ready_at = now
                await session.flush()
            rows = await self._roster(session, expedition.id)
            late = now >= expedition.boss_starts_at
            if late or all(row.ready_at is not None for row in rows):
                fight = await self._open_fight(session, expedition, now)
                notices = [
                    row
                    for row in await self._started_notices(session, expedition)
                    if row.telegram_id != actor
                ]
                fighter = await session.get(
                    ExpeditionFightMember, (expedition.id, character.id)
                )
                view = await self._fight_view(session, character, fight, fighter, now)
            else:
                view = await self._room_view(session, expedition, character)
        await self._notify(notices)
        return view

    async def leave_boss(self, actor: int) -> ExpeditionView:
        async with self.sessions.begin() as session:
            character = await self._character(session, actor)
            expedition, member = await self._boss_seat(session, character)
            if await session.get(ExpeditionFight, expedition.id) is not None:
                raise ExpeditionError("fight_started")
            member.ready_at = None
            await session.flush()
            return await self._room_view(session, expedition, character)

    async def _boss_seat(self, session, character) -> tuple[Expedition, ExpeditionMember]:
        found = await session.scalar(
            select(Expedition.id)
            .join(ExpeditionMember, ExpeditionMember.expedition_id == Expedition.id)
            .where(ExpeditionMember.character_id == character.id, Expedition.status == "boss")
            .limit(1)
        )
        expedition = await self._lock(session, found) if found is not None else None
        if expedition is None or expedition.status != "boss":
            raise ExpeditionError("boss_gone")
        return expedition, await session.get(ExpeditionMember, (expedition.id, character.id))

    async def _room_view(self, session, expedition, character) -> ExpeditionRoomView:
        boss = self._by_id[expedition.route_id].boss
        guild = await session.get(Guild, expedition.guild_id)
        fight = await session.get(ExpeditionFight, expedition.id)
        entries = await self._boss_entries(session, expedition.id)
        mine = next((row for row in entries if row.character_id == character.id), None)
        return ExpeditionRoomView(
            expedition_id=expedition.id,
            route_id=expedition.route_id,
            boss_name=boss.name,
            boss_emoji=boss.emoji,
            text=boss.room,
            starts_at=expedition.boss_starts_at,
            guild_tag=guild.tag if guild is not None else None,
            members=entries,
            in_roster=mine is not None,
            ready=mine is not None and mine.answered,
            fighting=fight is not None,
        )

    async def _boss_entries(self, session, expedition_id) -> tuple[ExpeditionRosterEntry, ...]:
        """Os participantes com a vida cheia: é assim que todos entram na luta."""
        rows = (
            await session.execute(
                select(ExpeditionMember, Character)
                .join(Character, Character.id == ExpeditionMember.character_id)
                .where(ExpeditionMember.expedition_id == expedition_id)
                .order_by(ExpeditionMember.ordinal)
            )
        ).all()
        entries = []
        for member, character in rows:
            configuration = await load_equipment_configuration(session, character, lock_rows=False)
            hp = resolve_character_combat_stats(character, configuration).hp
            entries.append(
                ExpeditionRosterEntry(
                    character.id,
                    character.name,
                    character.level,
                    True,
                    character.character_class,
                    hp,
                    hp,
                    member.ready_at is not None,
                )
            )
        return tuple(entries)

    # ------------------------------------------------------------------- início

    async def _open_fight(self, session, expedition, now) -> ExpeditionFight | None:
        """Começa com quem está na sala; o chamador já travou a Expedição."""
        rows = (
            await session.execute(
                select(Character)
                .join(ExpeditionMember, ExpeditionMember.character_id == Character.id)
                .where(
                    ExpeditionMember.expedition_id == expedition.id,
                    ExpeditionMember.ready_at.is_not(None),
                )
                .order_by(ExpeditionMember.ordinal)
            )
        ).scalars().all()
        if not rows:
            return None
        guild = await session.get(Guild, expedition.guild_id)
        solo = len(rows) == 1
        party = []
        members = []
        for ordinal, character in enumerate(rows):
            equipment = await load_equipment_configuration(session, character, lock_rows=False)
            arts = await load_active_art_configuration(session, character)
            configuration = equipment.to_data(COMBAT_RULESET) | arts.to_data()
            active_arts = tuple(configuration.get("active_arts", ()))
            key = _SOLO_KEY if solo else f"p{ordinal + 1}"
            party.append(
                PlayerCombatantSpec(
                    fighter_key=key,
                    character_id=str(character.id),
                    name=tagged_label(guild.tag if guild is not None else None, character.name),
                    character_class=character.character_class,
                    race=character.race,
                    level=character.level,
                    hp=Decimal(character.max_hp),
                    equipment_configuration=equipment_configuration_from_data(configuration),
                    active_art_ids=tuple(
                        str(entry["art_id"]) for entry in active_arts if entry.get("art_id")
                    ),
                    active=True,
                    active_art_snapshots=active_arts,
                )
            )
            members.append(
                ExpeditionFightMember(
                    expedition_id=expedition.id,
                    character_id=character.id,
                    activity_id=uuid4(),
                    actor_key=key,
                    ordinal=ordinal,
                    level=character.level,
                    combat_configuration=configuration,
                    consumable_uses=0,
                    idle_rounds=0,
                    stats={},
                )
            )
        level = boss_level(tuple(row.level for row in party))
        combat = self._build_fight(self._by_id[expedition.route_id], level, party)
        await raise_for_gear(
            session,
            combat,
            "expedicao",
            [(UUID(spec.character_id), spec.equipment_configuration) for spec in party],
        )
        fight = ExpeditionFight(
            expedition_id=expedition.id,
            status="active",
            roster_size=len(party),
            reference_level=level,
            combat_id=combat.id,
            ruleset_version=COMBAT_RULESET,
            started_at=now,
        )
        _open_round(fight, combat, now)
        session.add(fight)
        await session.flush()
        session.add_all(members)
        await session.flush()
        return fight

    @staticmethod
    def _build_fight(
        route: ExpeditionRoute, level: int, party: Sequence[PlayerCombatantSpec]
    ) -> Combat:
        creature, size, lead = route.boss.creature, len(party), party[0]
        combat = create_creature_party_combat(
            uuid4(),
            lead.name,
            lead.character_class,
            lead.race,
            lead.hp,
            (
                CreatureCombatantSpec(
                    creature, level, _ENEMY_KEY, stat_multipliers=boss_engine_multipliers(size)
                ),
            ),
            player_level=lead.level,
            equipment_configuration=lead.equipment_configuration,
            ruleset_version=COMBAT_RULESET,
            flavor=route.boss.combat,
            opening_log=route.boss.combat,
            active_art_ids=lead.active_art_ids if size == 1 else None,
            party=tuple(party) if size > 1 else None,
            max_party=ROSTER_MAX,
        )
        boss = combat.fighters[_ENEMY_KEY]
        boss.stats = boss_stats(creature, level, size)
        for fighter in combat.fighters.values():
            fighter.hp = fighter.stats.hp
        return combat

    async def _started_notices(self, session, expedition) -> list[ExpeditionNotice]:
        boss = self._by_id[expedition.route_id].boss
        telegrams = await session.scalars(
            select(Character.telegram_id)
            .join(ExpeditionFightMember, ExpeditionFightMember.character_id == Character.id)
            .where(ExpeditionFightMember.expedition_id == expedition.id)
        )
        view = ExpeditionBossNotice(
            boss.name, boss.combat, expedition.boss_starts_at, started=True
        )
        return [ExpeditionNotice(telegram, view) for telegram in telegrams.all()]

    # -------------------------------------------------------------------- luta

    async def foreground(
        self, actor: int, *, now: datetime | None = None
    ) -> OathCombatView | None:
        """A luta em andamento de quem ainda está nela."""
        now = self._now(now)
        async with self.sessions() as session:
            row = (
                await session.execute(
                    select(Character, ExpeditionFight, ExpeditionFightMember)
                    .join(
                        ExpeditionFightMember, ExpeditionFightMember.character_id == Character.id
                    )
                    .join(
                        ExpeditionFight,
                        ExpeditionFight.expedition_id == ExpeditionFightMember.expedition_id,
                    )
                    .where(
                        Character.telegram_id == actor,
                        Character.server_id == self.server_id,
                        ExpeditionFightMember.left_at.is_(None),
                        ExpeditionFight.status == "active",
                    )
                    .limit(1)
                )
            ).first()
            return await self._fight_view(session, *row, now) if row is not None else None

    async def _fight_view(self, session, character, fight, member, now) -> OathCombatView:
        combat = _decode(fight)
        members = await self._fighters(session, fight.expedition_id)
        expedition = await session.get(Expedition, fight.expedition_id)
        guild = await session.get(Guild, expedition.guild_id)
        route = self._by_id[expedition.route_id]
        acted = member.pending_action is not None
        down = combat.fighters[member.actor_key].hp <= 0
        seen = viewer_combat(combat, member.actor_key, can_act=not acted and not down)
        # O motor conta os usos do grupo; a tela é de cada personagem.
        seen.consumable_uses = member.consumable_uses
        quantities: tuple[tuple[str, int], ...] = ()
        options = ()
        # O frasco vale mesmo depois de escolher a ação, enquanto a rodada não fecha.
        if not down:
            stacks = await session.scalars(
                select(ConsumableStack)
                .where(
                    ConsumableStack.character_id == character.id, ConsumableStack.belt_quantity > 0
                )
                .order_by(ConsumableStack.consumable_id)
            )
            quantities = tuple((row.consumable_id, row.belt_quantity) for row in stacks.all())
            options = combat_consumable_options(
                viewer_combat(combat, member.actor_key, can_act=True),
                tuple(item for item, _ in quantities),
                actor_key=member.actor_key,
            )
        state = fight.round_state
        return OathCombatView(
            member.activity_id,
            fight.combat_id,
            character.id,
            seen,
            route.name,
            0,
            context=FIGHT_CONTEXT,
            consumable_options=options,
            consumable_quantities=quantities,
            combat_actor_key=member.actor_key,
            round=OathRoundInfo(
                attempt_id=fight.expedition_id,
                trial_name=route.route_id,
                stage=1,
                seconds_left=max(0.0, (fight.round_deadline - now).total_seconds()),
                acted=acted,
                down=down,
                acted_keys=frozenset(row.actor_key for row in members if row.pending_action),
                events_from=int(state.get("events") or 0),
                mechanics_from=int(state.get("mechanics") or 0),
                downed=tuple(state.get("downed") or ()),
                guild_tag=guild.tag if guild is not None else None,
            ),
        )

    async def _fighters(self, session, expedition_id, *, lock=False):
        query = (
            select(ExpeditionFightMember)
            .where(ExpeditionFightMember.expedition_id == expedition_id)
            .order_by(ExpeditionFightMember.ordinal)
        )
        return (await session.scalars(query.with_for_update() if lock else query)).all()

    async def action(
        self,
        actor: int,
        activity_id: UUID,
        version: int,
        action_index: int,
        target_code: str,
        *,
        now: datetime | None = None,
    ) -> ExpeditionView:
        return await self._act(
            actor, activity_id, version, self._now(now), action=(action_index, target_code)
        )

    async def consume_for_activity(
        self,
        actor: int,
        activity_id: UUID,
        version: int,
        *,
        item_id: str,
        target_id: str,
        effect_id: str | None,
        now: datetime | None = None,
    ) -> ExpeditionView | None:
        if not await self._owns_activity(actor, activity_id):
            return None
        return await self._act(
            actor,
            activity_id,
            version,
            self._now(now),
            consumable=(item_id, target_id, effect_id),
        )

    # A mesma escolha de Consumível do Juramento: só usa ``foreground`` e ``_owns_activity``.
    consumable_selection = OathService.consumable_selection

    async def _owns_activity(self, actor: int, activity_id: UUID) -> bool:
        async with self.sessions() as session:
            found = await session.scalar(
                select(ExpeditionFightMember.expedition_id)
                .join(Character, Character.id == ExpeditionFightMember.character_id)
                .where(
                    Character.telegram_id == actor,
                    Character.server_id == self.server_id,
                    ExpeditionFightMember.activity_id == activity_id,
                )
            )
            return found is not None

    async def _act(
        self, actor, activity_id, version, now, *, action=None, consumable=None
    ) -> ExpeditionView:
        async with self.sessions.begin() as session:
            character = await self._character(session, actor)
            expedition_id = await session.scalar(
                select(ExpeditionFightMember.expedition_id).where(
                    ExpeditionFightMember.character_id == character.id,
                    ExpeditionFightMember.activity_id == activity_id,
                )
            )
            if expedition_id is None:
                raise ExpeditionError("boss_gone")
            fight = await self._lock_fight(session, expedition_id)
            members = await self._fighters(session, expedition_id, lock=True)
            member = next(row for row in members if row.character_id == character.id)
            if fight.status == "active" and member.left_at is None:
                await self._register(
                    session, character, fight, members, member, version, action, consumable, now
                )
                await session.flush()
            if fight.status == "active":
                if member.left_at is None:
                    return await self._fight_view(session, character, fight, member, now)
                expedition = await session.get(Expedition, expedition_id)
                return await self._room_view(session, expedition, character)
        await self._notify(
            [
                row
                for row in await self._close_expedition(expedition_id, now)
                if row.telegram_id != actor
            ]
        )
        return await self.last_result(actor)

    async def _register(
        self, session, character, fight, members, member, version, action, consumable, now
    ) -> None:
        """Registra a escolha; com a última, a rodada fecha na hora."""
        if now > fight.round_deadline:
            # A escolha chegou depois do prazo: a rodada fecha sem ela.
            await self._close_round(session, fight, members, now)
            return
        combat = _decode(fight)
        if (
            version != fight.state_version
            or (member.pending_action and consumable is None)
            or combat.fighters[member.actor_key].hp <= 0
        ):
            return
        seen = viewer_combat(combat, member.actor_key, can_act=True)
        if consumable is not None:
            await self._use_flask(
                session, character, fight, members, member, combat, consumable, now
            )
            return
        chosen = campaign_action_intent(seen, member.actor_key, *action)
        if chosen is None:
            return
        intent = {"action": chosen[0], "target": chosen[1]}
        # Ensaio na cópia: uma escolha que o motor recusaria nem chega a ser registrada.
        tried = apply_intent(seen, member.actor_key, intent)
        if tried.version == seen.version:
            return
        member.pending_action = intent
        if all(
            row.pending_action or row.left_at or combat.fighters[row.actor_key].hp <= 0
            for row in members
        ):
            await self._close_round(session, fight, members, now)

    async def _use_flask(
        self, session, character, fight, members, member, combat, consumable, now
    ) -> bool:
        """O frasco vale na hora, sem fechar a escolha; ``True`` se ele encerrou a luta."""
        item_id, target_id, effect_id = consumable
        stack = await session.scalar(
            select(ConsumableStack)
            .where(
                ConsumableStack.character_id == character.id,
                ConsumableStack.consumable_id == item_id,
                ConsumableStack.belt_quantity > 0,
            )
            .with_for_update()
        )
        if stack is None:
            return False
        updated = use_flask_now(
            combat, member.actor_key, item_id, target_id, effect_id, pending_turn=True
        )
        if updated is None:
            return False
        stack.belt_quantity -= 1
        member.consumable_uses += 1
        member.stats = add_stats(
            member.stats,
            round_stats(
                updated,
                member.actor_key,
                events_from=len(combat.events),
                mechanics_from=len(combat.mechanic_events),
            ),
        )
        updated.turn_deadline = None
        fight.combat_snapshot = encode(updated)
        fight.state_version = updated.version
        if not updated.result:
            return False
        await self._close_round(session, fight, members, now)
        return True

    async def _close_round(self, session, fight, members, now: datetime) -> None:
        """Resolve as escolhas de uma vez; quem some por três rodadas sai da luta."""
        combat = _decode(fight)
        standing = [row for row in members if combat.fighters[row.actor_key].hp > 0]
        for row in standing:
            row.idle_rounds = 0 if row.pending_action else row.idle_rounds + 1
            if row.idle_rounds >= IDLE_ROUNDS:
                row.left_at = now
                combat.fighters[row.actor_key].hp = Decimal(0)
        if all(combat.fighters[row.actor_key].hp <= 0 for row in members):
            self._finish_fight(fight, combat, "lost", now)
            await refill_belts(session, [row.character_id for row in members])
            return
        events_from, mechanics_from = len(combat.events), len(combat.mechanic_events)
        intents = {row.actor_key: row.pending_action for row in members if row.pending_action}
        stacks: dict[str, ConsumableStack] = {}
        for row in members:
            intent = intents.get(row.actor_key)
            if intent is None or not intent.get("item"):
                continue
            stack = await session.scalar(
                select(ConsumableStack)
                .where(
                    ConsumableStack.character_id == row.character_id,
                    ConsumableStack.consumable_id == intent["item"],
                    ConsumableStack.belt_quantity > 0,
                )
                .with_for_update()
            )
            if stack is None:
                intents.pop(row.actor_key)
            else:
                stacks[row.actor_key] = stack
        outcome = resolve_round(combat, intents)
        updated = outcome.combat
        for row in members:
            if row.actor_key in outcome.consumed:
                stacks[row.actor_key].belt_quantity -= 1
                row.consumable_uses += 1
            row.stats = add_stats(
                row.stats,
                round_stats(
                    updated, row.actor_key, events_from=events_from, mechanics_from=mechanics_from
                ),
            )
            row.pending_action = None
        if updated.result == "victory":
            self._finish_fight(fight, updated, "won", now)
        elif updated.result or all(updated.fighters[r.actor_key].hp <= 0 for r in members):
            self._finish_fight(fight, updated, "lost", now)
        else:
            downed = [
                row.actor_key for row in standing if updated.fighters[row.actor_key].hp <= 0
            ]
            # A versão sempre avança, para um botão antigo nunca valer na rodada nova.
            updated.version = max(updated.version, fight.state_version + 1)
            _open_round(fight, updated, now, events_from, mechanics_from, downed)
        if fight.status != "active":
            await refill_belts(session, [row.character_id for row in members])

    @staticmethod
    def _finish_fight(fight, combat, status: str, now: datetime) -> None:
        _open_round(fight, combat, now)
        fight.status = status
        fight.finished_at = now

    async def abandon(self, actor: int, *, now: datetime | None = None) -> ExpeditionView:
        """Quem caiu pode sair; os aliados continuam e a vitória ainda conta para ele."""
        now = self._now(now)
        async with self.sessions.begin() as session:
            character = await self._character(session, actor)
            expedition, _ = await self._boss_seat(session, character)
            fight = await self._lock_fight(session, expedition.id)
            member = await session.get(ExpeditionFightMember, (expedition.id, character.id))
            if fight is None or member is None or fight.status != "active":
                raise ExpeditionError("boss_gone")
            if _decode(fight).fighters[member.actor_key].hp > 0:
                raise ExpeditionError("not_down")
            member.left_at = member.left_at or now
            await session.flush()
            return await self._room_view(session, expedition, character)

    # -------------------------------------------------------------- manutenção

    async def run_fights(self, *, now: datetime | None = None) -> list[ExpeditionNotice]:
        """Começa as lutas na hora, fecha rodadas vencidas e conclui o que terminou."""
        now = self._now(now)
        async with self.sessions() as session:
            due = (
                await session.scalars(
                    select(Expedition.id)
                    .outerjoin(ExpeditionFight, ExpeditionFight.expedition_id == Expedition.id)
                    .where(
                        Expedition.server_id == self.server_id,
                        Expedition.status == "boss",
                        or_(
                            ExpeditionFight.expedition_id.is_(None),
                            ExpeditionFight.status != "active",
                            ExpeditionFight.round_deadline <= now,
                        ),
                    )
                    .order_by(Expedition.id)
                )
            ).all()
        notices: list[ExpeditionNotice] = []
        for expedition_id in due:
            started, over = await self._advance_fight(expedition_id, now)
            notices.extend(started)
            if over:
                notices.extend(await self._close_expedition(expedition_id, now))
        return notices

    async def _advance_fight(self, expedition_id, now) -> tuple[list[ExpeditionNotice], bool]:
        async with self.sessions.begin() as session:
            expedition = await self._lock(session, expedition_id)
            if expedition.status != "boss":
                return [], False
            route = self._by_id.get(expedition.route_id)
            if route is None or route.boss is None:
                return [], True
            fight = await self._lock_fight(session, expedition_id)
            if fight is None:
                if now < expedition.boss_starts_at:
                    return [], False
                if await self._open_fight(session, expedition, now) is None:
                    return [], True
                return await self._started_notices(session, expedition), False
            if fight.status == "active" and fight.round_deadline <= now:
                members = await self._fighters(session, expedition_id, lock=True)
                if now - fight.started_at >= FIGHT_LIMIT:
                    self._finish_fight(fight, _decode(fight), "lost", now)
                else:
                    await self._close_round(session, fight, members, now)
            return [], fight.status != "active"

    async def _close_expedition(self, expedition_id, now) -> list[ExpeditionNotice]:
        await self._conclude(expedition_id, now)
        return await self._settle(expedition_id, now)

    async def _conclude(self, expedition_id, now) -> None:
        """Aplica o desfecho da luta ao resultado da viagem, uma vez só."""
        async with self.sessions.begin() as session:
            guild_id = await session.scalar(
                select(Expedition.guild_id).where(Expedition.id == expedition_id)
            )
            guild = await self._lock_guild(session, guild_id)
            expedition = await self._lock(session, expedition_id)
            if expedition.status != "boss":
                return
            route = self._by_id.get(expedition.route_id)
            if route is not None and route.boss is not None:
                fight = await session.get(ExpeditionFight, expedition_id)
                expedition.boss_won = fight is not None and fight.status == "won"
                expedition.result = outcome_after_boss(
                    ExpeditionResult(expedition.result), won=expedition.boss_won
                ).value
                kind = "won" if expedition.boss_won else "lost" if fight else "absent"
                await self._community_notice(session, kind, expedition_id)
            await self._complete(session, guild, expedition, now)

    @staticmethod
    async def _complete(session, guild, expedition, now) -> None:
        expedition.status = "completed"
        expedition.finalized_at = now
        crowns = treasury_reward(ExpeditionResult(expedition.result))
        if crowns and guild.status == "active":
            expedition.treasury_crowns = crowns
            record_treasury(session, guild, "expedition", crowns, now)
        if guild.status == "active":
            failed = expedition.result == ExpeditionResult.FAILED.value
            await grant_to_guild(
                session,
                guild.id,
                HonorSource.EXPEDITION,
                expedition.id.hex,
                EXPEDITION_FAILURE_HONOR if failed else EXPEDITION_SUCCESS_HONOR,
                now,
            )

    async def _lock_fight(self, session, expedition_id) -> ExpeditionFight | None:
        return await session.scalar(
            select(ExpeditionFight)
            .where(ExpeditionFight.expedition_id == expedition_id)
            .with_for_update()
        )

    async def _damage(self, session, expedition_id) -> tuple[ExpeditionFighterDamage, ...]:
        rows = (
            await session.execute(
                select(Character.name, ExpeditionFightMember.stats)
                .join(ExpeditionFightMember, ExpeditionFightMember.character_id == Character.id)
                .where(ExpeditionFightMember.expedition_id == expedition_id)
            )
        ).all()
        found = [ExpeditionFighterDamage(name, int(s.get("damage", 0))) for name, s in rows]
        return tuple(sorted(found, key=lambda row: (-row.damage, row.name)))

    # ----------------------------------------------------------------- avisos

    async def _notify(self, notices: Sequence[ExpeditionNotice]) -> None:
        if notices and self.notifier is not None:
            await self.notifier(notices)

    async def _community_notice(self, session, kind: str, expedition_id: UUID) -> None:
        """Um aviso por desfecho ao grupo do Telegram, na mesma transação do fato (Outbox)."""
        await session.execute(
            insert(OutboxMessage)
            .values(
                topic=NOTICE_TOPIC,
                dedup_key=f"expedition:{kind}:{expedition_id}",
                aggregate_key=f"expedition:{expedition_id}",
                payload={"kind": kind, "expedition_id": str(expedition_id)},
            )
            .on_conflict_do_nothing(index_elements=["dedup_key"])
        )

    async def community_payload(
        self, kind: str, expedition_id: UUID
    ) -> ExpeditionCommunityNotice | None:
        async with self.sessions() as session:
            expedition = await session.get(Expedition, expedition_id)
            route = self._by_id.get(expedition.route_id) if expedition is not None else None
            if route is None or route.boss is None:
                return None
            guild = await session.get(Guild, expedition.guild_id)
            boss = route.boss
            entries = await self._boss_entries(session, expedition_id)
            if kind == "lost":
                fought = set(
                    (
                        await session.scalars(
                            select(ExpeditionFightMember.character_id).where(
                                ExpeditionFightMember.expedition_id == expedition_id
                            )
                        )
                    ).all()
                )
                entries = tuple(row for row in entries if row.character_id in fought)
            texts = {
                "found": boss.crowd_found[expedition_id.int % len(boss.crowd_found)],
                "won": boss.crowd_won,
                "lost": boss.crowd_lost,
                "absent": ABSENT_TEXT,
            }
            return ExpeditionCommunityNotice(
                kind=kind,
                route_id=route.route_id,
                route_name=route.name,
                boss_name=boss.name,
                text=texts[kind],
                guild_name=guild.name,
                guild_tag=guild.tag,
                starts_at=expedition.boss_starts_at,
                result=ExpeditionResult(expedition.result) if kind != "found" else None,
                members=entries if kind == "lost" else (),
                damage=await self._damage(session, expedition_id) if kind == "won" else (),
            )


def _open_round(
    fight: ExpeditionFight,
    combat: Combat,
    now: datetime,
    events_from: int = 0,
    mechanics_from: int = 0,
    downed: Sequence[str] = (),
) -> None:
    """Grava o combate e abre a janela de escolha; o relógio individual fica desligado."""
    combat.turn_deadline = None
    fight.combat_snapshot = encode(combat)
    fight.state_version = combat.version
    fight.round_deadline = now + ROUND_WINDOW
    fight.round_state = {
        "events": events_from,
        "mechanics": mechanics_from,
        "downed": list(downed),
    }


def _decode(fight: ExpeditionFight) -> Combat:
    combat = decode(
        fight.combat_snapshot, fight.combat_id, fight.ruleset_version, fight.state_version
    )
    combat.turn_deadline = None
    return combat
