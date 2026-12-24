"""O Despertar dos Flagelos — suíte de balanceamento determinística (espec. final §23).

Não existe simulador de combate paralelo. A medição reaproveita o que o jogo usa:

- dano, vida, Defesa e Esquiva do jogador: ``FlageloRoundSimulator.prepare`` (o motor de
  combate real, sobre um personagem persistido no PostgreSQL), medido uma vez por Flagelo;
- rodada: ``veu_combat.resolve_batch`` com o kit, o nível e a esquiva global dos Flagelos;
- IA, alvos, escalonamento e arredondamento: ``domain/flagelos`` (``choose_action``,
  ``choose_targets``, ``scaling_for_steps``, ``effective_max_hp``, ``effective_attack``).

Só dados: nenhum valor de jogo é alterado e nenhum buff/nerf é aplicado. Tudo é semeado por
texto (sem ``random``/relógio), então duas execuções dão exatamente o mesmo relatório.

Perfil do participante (referência, decisão do autor de 2026-12-11: "tudo à disposição"):
Sentinela no nível de referência do Flagelo, com o personagem típico (Raro +3, peças 3 níveis atrás;
Raro +1 no Nv.10), Caminho Bastião, um Talento por degrau implementado, três Artes, Poção de Cura
(22% do HP Máximo, a cada 2 oportunidades) e Defender. Política fixa e determinística por
rodada: Defender quando o Flagelo anuncia a Preparada; Poção quando falta ao menos o valor da
cura; senão a Arte de maior dano fora de recarga; senão Atacar. Morto, volta depois da
reentrada de 1 minuto (``REENTRY_DELAY`` ÷ ``TURN_SECONDS`` = 2 rodadas de 30 s) com vida
cheia. O Flagelo começa cheio no escalonamento medido (0, 5 ou 10 passos): o escalonamento real
não cura, então é um teto para o TTK.

Simplificações declaradas: Poção limitada a 3 por luta (decisão do autor); Artes só de dano
(sem Muralha Breve, Firmeza nem o −DEF da Quebra-Postura); Retaliação e Proteção não entram.
"""

from __future__ import annotations

import dataclasses
from collections import defaultdict
from dataclasses import dataclass, field
from decimal import Decimal
from types import SimpleNamespace
from uuid import UUID, uuid5

from sqlalchemy.ext.asyncio import async_sessionmaker

from asterion.application.equipment import equipment_instance_payload
from asterion.application.flagelo_combat import BossEffects, FlageloRoundSimulator
from asterion.application.flagelos import CONSUMABLE_LIMIT_PER_FIGHT
from asterion.domain import flagelos as fl
from asterion.domain import veu_combat as vc
from asterion.domain.arts import SENTINEL_ART_IDS, SENTINEL_ART_LEVELS
from asterion.domain.class_trials import sentinel_player_actions
from asterion.domain.combat_math import resolve_combat_stats
from asterion.domain.road import materialize_equipment
from asterion.domain.talents import (
    IMPLEMENTED_TALENT_LEVELS,
    TALENT_CATEGORIES,
    TALENT_DEFINITIONS,
    TALENT_POINT_LEVELS,
)
from asterion.domain.veu_bestiary import ActionKind, VeuAction
from asterion.infrastructure.db.models import (
    Account,
    Character,
    CharacterActiveArtSlot,
    CharacterEquipmentSlot,
    CharacterTalentChoice,
    EquipmentItem,
)

D = Decimal
_NS = UUID(int=0xF1A6E105)

# Lançamento: 20 a 30 jogadores, no mínimo ~10 por luta (autor, 2026-12-11).
PARTICIPANT_COUNTS = (10, 20, 30)
SCALING_STEPS = (0, 5, 10)
ABLATION_COUNT = 10
REENTRY_ROUNDS = int(fl.REENTRY_DELAY.total_seconds() // fl.TURN_SECONDS)  # 60 s ÷ 30 s = 2
POTION_ITEM_ID = "consumable.heal"
POTION_COOLDOWN = 2  # o Consumível só volta na 2ª oportunidade seguinte (combat.py)
TALENT_CATEGORY = "Resistência"  # suposição de modelagem: uma linha só, a defensiva
# (slot persistido, arma canônica) — as armas do Caminhante são corpo a corpo, como as Artes pedem.
GEAR = (
    ("Principal", "weapon.type.tdo.arma_caminhante"),
    ("Secundária", "weapon.type.tdo.guarda_caminhante"),
    ("Cabeça", None),
    ("Torso", None),
    ("Mãos", None),
    ("Pés", None),
    ("Acessório", None),
    ("Artefato", None),
)
MAX_ROUNDS = 6_000  # 1000 min; acima disso o Flagelo é dado como "sem morte" na medição
PROFILE_SAMPLES = 24  # personagens idênticos com sementes de combate distintas
OUTLIER_LOW, OUTLIER_HIGH = D("0.67"), D("1.50")  # fração da mediana dos seis Flagelos


# --------------------------------------------------------------------------- perfil do motor


def _name(level: int, index: int) -> str:
    letters = "abcdefghijklmnopqrstuvwxyz"
    return "Med" + letters[level // 10 % 26] + letters[index // 26 % 26] + letters[index % 26]


@dataclass(frozen=True, slots=True)
class Profile:
    level: int
    max_hp: int
    defense: Decimal
    defense_def_debuffed: Decimal
    evasion: Decimal
    evasion_agi_debuffed: Decimal
    damage: int  # média inteira do ataque básico (inclui os críticos do motor)
    damage_atk_debuffed: int  # mesmo ataque com ATQ −10%
    arts: tuple[ArtStat, ...] = ()  # Artes equipadas, da de maior dano para a de menor
    heal: int = 0  # cura da Poção (22% do HP Máximo, medida pelo motor com o jogador a meia vida)


@dataclass(frozen=True, slots=True)
class ArtStat:
    art_id: str
    damage: int  # média inteira do primeiro uso (motor)
    damage_atk_debuffed: int
    cooldown: int  # oportunidades até poder repetir (``sentinel_player_actions``)


def _art_ids_for(level: int) -> tuple[str, ...]:
    """Três Artes de dano do Sentinela liberadas no nível, pelo maior coeficiente."""
    names = ("golpe_de_guarda", "quebra_postura", "impacto_resoluto", "golpe_de_rechaco")
    ids = tuple(
        SENTINEL_ART_IDS[n] for n in names if SENTINEL_ART_LEVELS[SENTINEL_ART_IDS[n]] <= level
    )
    # Uma Arte por vez: a configuração aceita no máximo 3 Artes juntas.
    coefficients = {i: sentinel_player_actions((i,))[i].coefficient for i in ids}
    return tuple(sorted(ids, key=lambda i: -coefficients[i])[:3])


def _talent_choices_for(level: int) -> list[tuple[int, str]]:
    """Um Talento por degrau implementado já liberado, na linha ``TALENT_CATEGORY``."""
    column = TALENT_CATEGORIES.index(TALENT_CATEGORY)
    choices = []
    for tier in sorted(IMPLEMENTED_TALENT_LEVELS):
        if tier > level:
            continue
        row = [
            t for t in TALENT_DEFINITIONS.values()
            if t.character_class == "sentinela" and t.level == tier
        ]
        pick = next(t for t in row if t.category == TALENT_CATEGORIES[column])
        choices.append((TALENT_POINT_LEVELS.index(tier) + 1, pick.talent_id))
    return choices


async def _seed_loadout(session, character_id: UUID, level: int, index: int) -> None:
    """Personagem típico (``sim_jogador_real``): equipamento, Talentos e três Artes."""
    # Peças 3 níveis atrás; Raro +1 até o Nv.10 e Raro +3 a partir do Nv.11.
    item_level, grade = level - 3, 1 if level < 11 else 3
    placed: list[tuple[str, UUID]] = []
    for slot, weapon_type_id in GEAR:
        kwargs = {"weapon_type_id": weapon_type_id} if weapon_type_id else {"forced_slot": slot}
        payload = materialize_equipment(f"balance|{level}|{slot}", "Raro", item_level, **kwargs)
        payload["enhancement"] = grade
        item_id, payload = equipment_instance_payload(payload)
        session.add(
            EquipmentItem(
                id=item_id, character_id=character_id,
                source_key=f"balance:{level}:{index}:{slot}",
                item_name=payload["item_name"], rarity=payload["rarity"], slot=payload["slot"],
                item_level=payload["item_level"], bound=False, payload=payload,
            )
        )
        placed.append((payload["slot"], item_id))
    await session.flush()  # os itens existem antes dos slots que apontam para eles
    for slot_name, item_id in placed:
        session.add(
            CharacterEquipmentSlot(
                character_id=character_id, slot=slot_name, equipment_item_id=item_id
            )
        )
    for point_slot, talent_id in _talent_choices_for(level):
        session.add(
            CharacterTalentChoice(
                character_id=character_id, point_slot=point_slot, talent_id=talent_id
            )
        )
    for slot_number, art_id in enumerate(_art_ids_for(level), start=1):
        session.add(
            CharacterActiveArtSlot(character_id=character_id, slot=slot_number, art_id=art_id)
        )


def _debuff(stat: str) -> dict:
    effect = vc.PlayerEffect("balance:" + stat, stat, D("0.10"), 2, "debuff", "balance")
    return {"effects": [effect.to_data()]}


async def measure_profile(sessions: async_sessionmaker, region: fl.FlageloRegion) -> Profile:
    level = region.reference_level
    boss = region.flagelo
    max_hp = int(resolve_combat_stats("sentinela", level, "remanescente").hp)
    ids: list[UUID] = []
    async with sessions.begin() as session:
        for index in range(PROFILE_SAMPLES):
            telegram_id = 870_000_000 + level * 1_000 + index
            session.add(Account(telegram_id=telegram_id))
            character = Character(
                id=uuid5(_NS, f"profile|{level}|{index}"),  # o motor semeia o crítico pelo id
                telegram_id=telegram_id,
                server_id="balance",
                name=_name(level, index),
                race="remanescente",
                character_class="sentinela",
                stage="menu",
                selected_path="bastiao",
                ruleset_version="tdo-1.0.15",
                level=level,
                hp=D(max_hp),
                max_hp=D(max_hp),
                vigor=100,
                max_vigor=100,
            )
            session.add(character)
            await session.flush()
            await _seed_loadout(session, character.id, level, index)
            ids.append(character.id)

    async def prepare(
        state: dict, tag: str, *, action_type="attack", art_slot=None, target_ref=None, hp=None
    ):
        enemy = vc.EnemyUnit(
            boss.flagelo_id, D(boss.hp), D(boss.hp), D(boss.attack), D(boss.defense),
            agility=D(boss.agility),
        )
        participants = [SimpleNamespace(character_id=i, hp=hp, combat_state=state) for i in ids]
        actions = [
            SimpleNamespace(
                character_id=i, action_type=action_type, art_slot=art_slot, target_ref=target_ref
            )
            for i in ids
        ]
        simulator = FlageloRoundSimulator(level, BossEffects())
        async with sessions() as session:
            inputs = await simulator.prepare(
                session, participants, actions, {boss.flagelo_id: enemy}, f"balance|{level}|{tag}"
            )
        return inputs

    base = await prepare({}, "base")
    atk = await prepare(_debuff("attack"), "atk")
    agi = await prepare(_debuff("agility"), "agi")
    dfn = await prepare(_debuff("defense"), "def")
    first = base.players[ids[0]]
    art_ids = _art_ids_for(level)
    cooldowns = {a.id: a.cooldown for a in sentinel_player_actions(art_ids).values()}
    arts = []
    for slot_number, art_id in enumerate(art_ids, start=1):
        plain = await prepare({}, f"art{slot_number}", action_type="art", art_slot=slot_number)
        weak = await prepare(
            _debuff("attack"), f"art{slot_number}w", action_type="art", art_slot=slot_number
        )
        arts.append(
            ArtStat(
                art_id,
                int(sum(i.damage for i in plain.intents) // max(1, len(plain.intents))),
                int(sum(i.damage for i in weak.intents) // max(1, len(weak.intents))),
                int(cooldowns[art_id] or 1),
            )
        )
    arts.sort(key=lambda a: -a.damage)
    # Cura da Poção: jogador a meia vida (a cura é limitada ao que falta), medida pelo motor.
    hurt = await prepare(
        {}, "potion", action_type="consumable", target_ref=POTION_ITEM_ID,
        hp=Decimal(int(first.max_hp) // 2),
    )
    heals = [s.amount for i in hurt.intents for s in i.support if s.kind == "heal"]
    return Profile(
        level=level,
        max_hp=int(first.max_hp),
        defense=first.defense,
        defense_def_debuffed=dfn.players[ids[0]].defense,
        evasion=first.evasion,
        evasion_agi_debuffed=agi.players[ids[0]].evasion,
        damage=int(sum(i.damage for i in base.intents) // len(base.intents)),
        damage_atk_debuffed=int(sum(i.damage for i in atk.intents) // len(atk.intents)),
        arts=tuple(arts),
        heal=int(sum(heals) // len(heals)) if heals else 0,
    )


# --------------------------------------------------------------------------- variações do kit


def kit_variant(
    flagelo_id: str,
    *,
    no_aoe: bool = False,
    no_prepared: bool = False,
    no_debuffs: bool = False,
    no_heal: bool = False,
):
    """Kit do Flagelo sem uma família de ações (ablação). Não altera ``domain/flagelos``."""

    def kit(code: str) -> tuple[VeuAction, ...]:
        out = []
        for item in fl.kit(code):
            if no_aoe and item.kind is ActionKind.AOE:
                continue
            if no_prepared and item.prepared:
                continue
            if no_heal and item.kind is ActionKind.HEAL:
                continue
            if no_debuffs:
                # Mantém o dano; remove só o debuff de atributo e o DoT.
                item = dataclasses.replace(
                    item,
                    kind=ActionKind.DAMAGE if item.kind is ActionKind.DAMAGE_DEBUFF else item.kind,
                    stat=None if item.kind is not ActionKind.SELF_BUFF else item.stat,
                    magnitude=None if item.kind is not ActionKind.SELF_BUFF else item.magnitude,
                    turns=None if item.kind is not ActionKind.SELF_BUFF else item.turns,
                    dot_kind=None,
                    dot_stacks=0,
                    second_stat=None if item.kind is not ActionKind.SELF_BUFF else item.second_stat,
                    second_magnitude=(
                        None if item.kind is not ActionKind.SELF_BUFF else item.second_magnitude
                    ),
                )
            out.append(item)
        return tuple(out)

    return kit


# --------------------------------------------------------------------------- simulação


@dataclass(slots=True)
class Result:
    flagelo_id: str
    participants: int
    steps: int
    killed: bool
    rounds: int  # rodadas de relógio (TURN_SECONDS = 30 s) até a morte, inclusive as vazias
    boss_hp: int
    deaths: int = 0
    damage_taken: int = 0
    dodged: int = 0
    player_rounds: int = 0
    healed: int = 0
    by_action: dict[str, dict[str, int]] = field(default_factory=dict)

    @property
    def ttk_minutes(self) -> Decimal | None:
        return D(self.rounds * fl.TURN_SECONDS) / 60 if self.killed else None

    @property
    def damage_per_participant_round(self) -> Decimal:
        return D(self.damage_taken) / self.player_rounds if self.player_rounds else D(0)


def simulate(
    region: fl.FlageloRegion,
    profile: Profile,
    participants: int,
    *,
    steps: int = 0,
    kit=None,
    max_rounds: int = MAX_ROUNDS,
) -> Result:
    boss = region.flagelo
    code = boss.flagelo_id
    kit = kit or fl.kit
    scaling = fl.scaling_for_steps(steps)
    max_hp = fl.effective_max_hp(boss.hp, scaling.hp_bonus)
    unit = vc.EnemyUnit(
        code, D(max_hp), D(max_hp), D(fl.effective_attack(boss.attack, scaling.atq_bonus)),
        D(boss.defense), agility=D(boss.agility),
    )
    ids = [uuid5(_NS, f"{code}|{index}") for index in range(participants)]

    def fresh() -> vc.PlayerUnit:
        return vc.PlayerUnit(
            ids[0], D(profile.max_hp), D(profile.max_hp), profile.defense, evasion=profile.evasion
        )

    players = {i: dataclasses.replace(fresh(), character_id=i) for i in ids}
    # Recargas por jogador: rodada a partir da qual cada Arte (e a Poção) volta a servir.
    art_ready = {i: [0] * len(profile.arts) for i in ids}
    potion_ready = dict.fromkeys(ids, 0)
    # Limite de consumíveis por luta (decisão do autor, 2026-12-11): 3 Poções por luta.
    potion_left = dict.fromkeys(ids, CONSUMABLE_LIMIT_PER_FIGHT)
    returns_at: dict[UUID, int] = {}
    result = Result(code, participants, steps, False, 0, max_hp)
    by_action: dict[str, dict[str, int]] = defaultdict(
        lambda: {"uses": 0, "damage": 0, "dodged": 0}
    )

    for number in range(1, max_rounds + 1):
        for character_id, back in list(returns_at.items()):
            if number >= back:
                players[character_id] = dataclasses.replace(fresh(), character_id=character_id)
                art_ready[character_id] = [0] * len(profile.arts)
                potion_ready[character_id] = 0
                potion_left[character_id] = CONSUMABLE_LIMIT_PER_FIGHT
                del returns_at[character_id]
        present = sorted(i for i in ids if i not in returns_at)
        result.rounds = number
        if not present:
            continue  # ninguém em combate: nenhuma oportunidade abre (o relógio corre)
        chosen = _choose(code, unit, kit)  # IA real; ``kit`` só muda as ações elegíveis
        targets = fl.choose_targets(chosen, present, fl.seed_for(f"{code}|{participants}", number))
        intents = []
        for character_id in present:
            player = players[character_id]
            player.defense = (
                profile.defense_def_debuffed
                if any(e.stat == "defense" for e in player.effects)
                else profile.defense
            )
            weak = any(e.stat == "attack" for e in player.effects)
            player.evasion = (
                profile.evasion_agi_debuffed
                if any(e.stat == "agility" for e in player.effects)
                else profile.evasion
            )
            intents.append(
                _tactic(profile, code, chosen, character_id, player, number, weak,
                        art_ready[character_id], potion_ready, potion_left)
            )
        outcome = vc.resolve_batch(
            {code: unit},
            {i: players[i] for i in present},
            intents,
            [vc.EnemyDecisionData(code, chosen.key, tuple(targets), chosen.prepared)],
            kit=kit,
            level=boss.level,
            evasion_seed=f"{code}|{participants}|{steps}|{number}",
        )
        taken = sum(outcome.damage_taken.values())
        dodged = sum(outcome.dodged_by_character.values())
        row = by_action[chosen.key]
        row["uses"] += 1
        row["damage"] += int(taken)
        row["dodged"] += int(dodged)
        result.damage_taken += int(taken)
        result.dodged += int(dodged)
        result.player_rounds += len(present)
        result.healed += int(
            sum(item["amount"] for item in outcome.history if item["kind"] == "enemy_healed")
        )
        for character_id in outcome.defeated_players:
            result.deaths += 1
            returns_at[character_id] = number + 1 + REENTRY_ROUNDS
        if unit.hp <= 0:
            result.killed = True
            break
    result.by_action = {key: dict(value) for key, value in by_action.items()}
    return result


def _tactic(
    profile: Profile, code: str, chosen: VeuAction, character_id: UUID, player: vc.PlayerUnit,
    number: int, weak: bool, art_ready: list[int], potion_ready: dict[UUID, int],
    potion_left: dict[UUID, int],
) -> vc.PlayerIntent:
    """Política fixa do jogador de referência (ver o docstring do módulo)."""
    if chosen.prepared:
        return vc.PlayerIntent(character_id, "defend", None, 0)
    if (
        profile.heal > 0
        and potion_left[character_id] > 0
        and number >= potion_ready[character_id]
        and player.max_hp - player.hp >= profile.heal
    ):
        potion_left[character_id] -= 1
        potion_ready[character_id] = number + POTION_COOLDOWN
        heal = vc.SupportResult(character_id, character_id, "heal", profile.heal, credited=False)
        return vc.PlayerIntent(character_id, "consumable", None, 0, (heal,))
    for slot, art in enumerate(profile.arts):
        if number >= art_ready[slot]:
            art_ready[slot] = number + art.cooldown
            damage = art.damage_atk_debuffed if weak else art.damage
            return vc.PlayerIntent(character_id, "art", code, damage)
    damage = profile.damage_atk_debuffed if weak else profile.damage
    return vc.PlayerIntent(character_id, "attack", code, damage)


def _choose(code: str, unit: vc.EnemyUnit, kit) -> VeuAction:
    """``fl.choose_action`` lê o kit publicado; para uma variação, ``skip`` tira as ações."""
    published = fl.kit(code)
    allowed = {item.key for item in kit(code)}
    skip = [item.key for item in published if item.key not in allowed]
    return fl.choose_action(
        code,
        cooldowns=unit.cooldowns,
        uses=unit.uses,
        hp=unit.hp,
        max_hp=unit.max_hp,
        skip=skip,
    )


# --------------------------------------------------------------------------- isolados


def isolated_action(
    region: fl.FlageloRegion,
    profile: Profile,
    key: str,
    participants: int,
    *,
    defend: bool = False,
    defense: Decimal | None = None,
):
    """Uma ação sozinha contra ``participants`` jogadores de vida cheia (sem esquiva sorteada
    quando ``evasion=0``): dano por alvo e total do grupo, e efeitos aplicados."""
    boss = region.flagelo
    code = boss.flagelo_id
    ids = [uuid5(_NS, f"iso|{code}|{i}") for i in range(participants)]
    players = {
        i: vc.PlayerUnit(
            i, D(profile.max_hp), D(profile.max_hp), profile.defense if defense is None else defense
        )
        for i in ids
    }
    unit = vc.EnemyUnit(
        code, D(boss.hp), D(boss.hp), D(boss.attack), D(boss.defense), agility=D(boss.agility)
    )
    item = fl.action(code, key)
    targets = fl.choose_targets(item, ids, 0)
    intents = [vc.PlayerIntent(i, "defend", None, 0) for i in ids] if defend else []
    outcome = vc.resolve_batch(
        {code: unit}, players, intents,
        [vc.EnemyDecisionData(code, key, tuple(targets), item.prepared)],
        kit=fl.kit, level=boss.level,
    )
    taken = list(outcome.damage_taken.values())
    return {
        "targets": len(targets),
        "per_target": max(taken) if taken else 0,
        "group_total": sum(taken),
        "effects": sorted({e.stat for p in players.values() for e in p.effects}),
        "dots": sorted({d.kind for p in players.values() for d in p.dots}),
    }


# --------------------------------------------------------------------------- relatório


@dataclass(slots=True)
class Report:
    profiles: dict[str, Profile]
    ttk: dict[tuple[str, int], Result]
    scaling: dict[tuple[str, int, int], Result]
    ablation: dict[tuple[str, str], Result]
    isolated: dict[tuple[str, str], dict]
    prepared_defended: dict[str, dict]
    def_debuffed: dict[str, dict]
    outliers: list[str] = field(default_factory=list)


def build(profiles: dict[str, Profile]) -> Report:
    regions = fl.REGIONS
    ttk = {
        (r.flagelo.flagelo_id, n): simulate(r, profiles[r.flagelo.flagelo_id], n)
        for r in regions
        for n in PARTICIPANT_COUNTS
    }
    scaling = {
        (r.flagelo.flagelo_id, ABLATION_COUNT, s): simulate(
            r, profiles[r.flagelo.flagelo_id], ABLATION_COUNT, steps=s
        )
        for r in regions
        for s in SCALING_STEPS
    }
    ablations = {
        "base": {},
        "sem AoE": {"no_aoe": True},
        "sem Preparada": {"no_prepared": True},
        "sem debuffs/DoT": {"no_debuffs": True},
        "sem cura própria": {"no_heal": True},
    }
    ablation = {}
    for r in regions:
        code = r.flagelo.flagelo_id
        for name, options in ablations.items():
            ablation[(code, name)] = simulate(
                r, profiles[code], ABLATION_COUNT, kit=kit_variant(code, **options)
            )
    defended = {
        r.flagelo.flagelo_id: isolated_action(
            r, profiles[r.flagelo.flagelo_id],
            next(a.key for a in r.flagelo.actions if a.prepared), ABLATION_COUNT, defend=True,
        )
        for r in regions
    }
    isolated = {
        (r.flagelo.flagelo_id, item.key): isolated_action(
            r, profiles[r.flagelo.flagelo_id], item.key, ABLATION_COUNT
        )
        for r in regions
        for item in r.flagelo.actions
    }
    def_debuffed = {
        r.flagelo.flagelo_id: isolated_action(
            r, profiles[r.flagelo.flagelo_id], r.flagelo.basic_action.key, ABLATION_COUNT,
            defense=profiles[r.flagelo.flagelo_id].defense_def_debuffed,
        )
        for r in regions
    }
    report = Report(profiles, ttk, scaling, ablation, isolated, defended, def_debuffed)
    report.outliers = find_outliers(report)
    return report


def find_outliers(report: Report) -> list[str]:
    """Só detecta e descreve: nenhum buff/nerf é aplicado."""
    found: list[str] = []
    codes = [r.flagelo.flagelo_id for r in fl.REGIONS]
    for n in PARTICIPANT_COUNTS:
        values = {c: report.ttk[(c, n)].ttk_minutes for c in codes}
        if any(v is None for v in values.values()):
            missing = ", ".join(c for c, v in values.items() if v is None)
            found.append(f"N={n}: sem morte em {MAX_ROUNDS * fl.TURN_SECONDS // 60} min: {missing}")
            continue
        ordered = sorted(values.values())
        median = (ordered[2] + ordered[3]) / 2
        for code, value in values.items():
            ratio = value / median
            if ratio < OUTLIER_LOW or ratio > OUTLIER_HIGH:
                found.append(f"N={n}: {code} TTK {value:.1f} min = {ratio:.2f}× a mediana")
    return found


def attention(report: Report) -> list[str]:
    """Fatos que merecem olhar do autor; nenhum vira falha nem ajuste automático."""
    notes: list[str] = []
    for region in fl.REGIONS:
        code = region.flagelo.flagelo_id
        base = report.ablation[(code, "base")]
        total = max(1, base.damage_taken)
        aoe_keys = [i.key for i in region.flagelo.actions if i.kind is ActionKind.AOE]
        aoe = sum(base.by_action.get(k, {}).get("damage", 0) for k in aoe_keys)
        if aoe * 100 // total >= 50:
            notes.append(
                f"{region.flagelo.short_name}: a AoE causa {aoe * 100 // total}% do dano recebido "
                f"(N = {ABLATION_COUNT}); sem ela as mortes caem de {base.deaths} para "
                f"{report.ablation[(code, 'sem AoE')].deaths}."
            )
    for n in PARTICIPANT_COUNTS[:2]:
        for region in fl.REGIONS:
            code = region.flagelo.flagelo_id
            r = report.ttk[(code, n)]
            if r.deaths >= 20:
                notes.append(
                    f"{region.flagelo.short_name}: com {n} participantes ocorrem {r.deaths} "
                    f"derrotas até a morte ({_min(r.ttk_minutes)} min)."
                )
    return notes


# --------------------------------------------------------------------------- Markdown


def _min(value: Decimal | None) -> str:
    return "sem morte" if value is None else f"{value:.1f}"


def render(report: Report) -> str:
    codes = [r.flagelo.flagelo_id for r in fl.REGIONS]
    names = {r.flagelo.flagelo_id: r.flagelo.short_name for r in fl.REGIONS}
    out: list[str] = []
    add = out.append
    add("# O Despertar dos Flagelos — medição de balanceamento (V2)")
    add("")
    add("Gerado por `tests/flagelo_balance.py` (determinístico; nenhum valor foi alterado).")
    add(
        f"Perfil de referência (decisão do autor, 2026-12-11): Sentinela no nível do Flagelo com "
        f"o personagem típico (Raro +3, Caminho Bastião), um Talento ({TALENT_CATEGORY}) "
        f"por degrau implementado, três Artes de dano, Poção de Cura e Defender. Rodada de "
        f"{fl.TURN_SECONDS} s; morto volta em 1 min ({REENTRY_ROUNDS} rodadas) com vida cheia."
    )
    add("Política: Defender na Preparada; Poção se falta ao menos a cura; senão a Arte de maior")
    add("dano fora de recarga; senão Atacar. Poção: 3 por luta (decisão do autor).")
    add("O Flagelo começa cheio em cada escalonamento medido.")
    add("")
    add("## Perfil do participante (motor real)")
    add("")
    add("| Flagelo | Nv. | HP jogador | DEF | Esquiva | Ataque (média) | Ataque c/ ATQ −10% |")
    add("|---|---:|---:|---:|---:|---:|---:|")
    for code in codes:
        p = report.profiles[code]
        add(
            f"| {names[code]} | {p.level} | {p.max_hp} | {p.defense:.0f} | {p.evasion:.1f} | "
            f"{p.damage} | {p.damage_atk_debuffed} |"
        )
    add("")
    add("| Flagelo | Poção (cura) | Artes (dano · recarga) |")
    add("|---|---:|---|")
    for code in codes:
        p = report.profiles[code]
        arts = "; ".join(f"{a.art_id.rsplit('.', 1)[-1]} {a.damage} · {a.cooldown}" for a in p.arts)
        add(f"| {names[code]} | {p.heal} | {arts} |")
    add("")
    add("## 1. TTK (minutos, sem escalonamento)")
    add("")
    add("| N | " + " | ".join(names[c] for c in codes) + " |")
    add("|---:|" + "---:|" * len(codes))
    for n in PARTICIPANT_COUNTS:
        add(f"| {n} | " + " | ".join(_min(report.ttk[(c, n)].ttk_minutes) for c in codes) + " |")
    add("")
    add("## 2. Diferença relativa de TTK (÷ mediana dos seis)")
    add("")
    add("| N | " + " | ".join(names[c] for c in codes) + " | máx ÷ mín |")
    add("|---:|" + "---:|" * (len(codes) + 1))
    for n in PARTICIPANT_COUNTS:
        values = [report.ttk[(c, n)].ttk_minutes for c in codes]
        if any(v is None for v in values):
            add(f"| {n} | " + " | ".join("—" for _ in codes) + " | — |")
            continue
        ordered = sorted(values)
        median = (ordered[2] + ordered[3]) / 2
        cells = " | ".join(f"{v / median:.2f}" for v in values)
        add(f"| {n} | {cells} | {max(values) / min(values):.2f} |")
    add("")
    add("## 3. Dano recebido por participante (% do HP máximo por rodada presente) e mortes")
    add("")
    add("| N | " + " | ".join(names[c] for c in codes) + " |")
    add("|---:|" + "---:|" * len(codes))
    for n in PARTICIPANT_COUNTS:
        cells = []
        for c in codes:
            r = report.ttk[(c, n)]
            pct = r.damage_per_participant_round / report.profiles[c].max_hp * 100
            cells.append(f"{pct:.1f}% / {r.deaths}☠")
        add(f"| {n} | " + " | ".join(cells) + " |")
    add("")
    add(f"## 4. Ações isoladas contra {ABLATION_COUNT} participantes de vida cheia")
    add("")
    add("| Flagelo | Ação | Tipo | Alvos | Dano por alvo (% HP) | Dano do grupo | Efeitos / DoT |")
    add("|---|---|---|---:|---:|---:|---|")
    for region in fl.REGIONS:
        code = region.flagelo.flagelo_id
        for item in region.flagelo.actions:
            row = report.isolated[(code, item.key)]
            tipo = (
                "Preparada" if item.prepared
                else {
                    ActionKind.AOE: "AoE",
                    ActionKind.DAMAGE: "Golpe",
                    ActionKind.DAMAGE_DEBUFF: "Golpe + debuff",
                    ActionKind.SELF_BUFF: "Buff próprio",
                    ActionKind.HEAL: "Cura própria",
                }.get(item.kind, item.kind.name)
            )
            pct = D(row["per_target"]) / report.profiles[code].max_hp * 100
            extra = ", ".join(row["effects"] + row["dots"]) or "—"
            add(
                f"| {names[code]} | {item.label} | {tipo} | {row['targets']} | {pct:.1f}% | "
                f"{row['group_total']} | {extra} |"
            )
    add("")
    add(f"## 5. Peso de cada família de ações (N = {ABLATION_COUNT}, 0 passos)")
    add("")
    add("| Flagelo | Variação | TTK (min) | Δ TTK | Dano recebido total | Mortes |")
    add("|---|---|---:|---:|---:|---:|")
    for code in codes:
        base = report.ablation[(code, "base")]
        for name in ("base", "sem AoE", "sem Preparada", "sem debuffs/DoT", "sem cura própria"):
            r = report.ablation[(code, name)]
            if name == "sem cura própria" and code != "hemrath":
                continue
            delta = (
                "—" if name == "base" or r.ttk_minutes is None or base.ttk_minutes is None
                else f"{(r.ttk_minutes / base.ttk_minutes - 1) * 100:+.1f}%"
            )
            add(
                f"| {names[code]} | {name} | {_min(r.ttk_minutes)} | {delta} | "
                f"{r.damage_taken} | {r.deaths} |"
            )
    add("")
    add(f"### Participação de cada ação no dano recebido (N = {ABLATION_COUNT})")
    add("")
    add("| Flagelo | Ação | Usos | Dano recebido | % do total | Esquivados |")
    add("|---|---|---:|---:|---:|---:|")
    for code in codes:
        r = report.ablation[(code, "base")]
        total = max(1, r.damage_taken)
        for key, row in sorted(r.by_action.items(), key=lambda kv: -kv[1]["damage"]):
            label = fl.action(code, key).label
            add(
                f"| {names[code]} | {label} | {row['uses']} | {row['damage']} | "
                f"{row['damage'] * 100 / total:.1f}% | {row['dodged']} |"
            )
    add("")
    add("### Debuffs de atributo (−10%, 2 turnos), efeito direto medido")
    add("")
    add("| Flagelo | Dano do jogador com ATQ −10% | Dano recebido no golpe básico com DEF −10% |")
    add("|---|---:|---:|")
    for code in codes:
        p = report.profiles[code]
        plain = report.isolated[(code, fl.FLAGELOS_BY_ID[code].flagelo.basic_action.key)]
        weak = report.def_debuffed[code]
        add(
            f"| {names[code]} | {(p.damage_atk_debuffed / p.damage - 1) * 100:+.1f}% | "
            f"{(weak['per_target'] / plain['per_target'] - 1) * 100:+.1f}% |"
        )
    add("")
    add("### Preparada: golpe isolado, sem e com Defender")
    add("")
    add("| Flagelo | Preparada | Dano (% HP) | Com Defender | Prevenido | Mortes por golpe |")
    add("|---|---|---:|---:|---:|---|")
    for region in fl.REGIONS:
        code = region.flagelo.flagelo_id
        item = next(a for a in region.flagelo.actions if a.prepared)
        plain = report.isolated[(code, item.key)]["per_target"]
        guarded = report.prepared_defended[code]["per_target"]
        hp = report.profiles[code].max_hp
        prevented = (plain - guarded) * 100 / plain if plain else 0
        hits = -(-hp // plain)
        lethal = "sim" if plain >= hp else f"não (precisa de ≥ {hits} golpes seguidos)"
        add(
            f"| {names[code]} | {item.label} | {D(plain) * 100 / hp:.1f}% | "
            f"{D(guarded) * 100 / hp:.1f}% | {prevented:.0f}% | {lethal} |"
        )
    add("")
    hemrath = report.ablation[("hemrath", "base")]
    add("### Restituição Rubra (Hemrath, N = 10)")
    add("")
    uses = hemrath.by_action.get("restituicao_rubra", {}).get("uses", 0)
    add(f"- usos: {uses} (máximo 3); curado no total: {hemrath.healed} de {hemrath.boss_hp} HP.")
    add("")
    add(f"## 6. Escalonamento por abandono (N = {ABLATION_COUNT})")
    add("")
    add("| Flagelo | " + " | ".join(f"{s} passos" for s in SCALING_STEPS) + " | Δ 10 passos |")
    add("|---|" + "---:|" * (len(SCALING_STEPS) + 1))
    for code in codes:
        rows = [report.scaling[(code, ABLATION_COUNT, s)] for s in SCALING_STEPS]
        first, last = rows[0].ttk_minutes, rows[-1].ttk_minutes
        delta = "—" if first is None or last is None else f"{(last / first - 1) * 100:+.1f}%"
        cells = " | ".join(f"{_min(r.ttk_minutes)} min · {r.deaths}☠" for r in rows)
        add(f"| {names[code]} | {cells} | {delta} |")
    add("")
    add("## Outliers detectados")
    add("")
    add(f"Limiar: TTK fora de {OUTLIER_LOW}–{OUTLIER_HIGH}× a mediana dos seis Flagelos.")
    add("")
    if report.outliers:
        out.extend(f"- {line}" for line in report.outliers)
    else:
        add("- nenhum")
    add("")
    add("## Pontos de atenção (dados, não decisões)")
    add("")
    notes = attention(report)
    if notes:
        out.extend(f"- {line}" for line in notes)
    else:
        add("- nenhum")
    add("")
    add("Esquiva global: a Esquiva do jogador vem do equipamento e dos Talentos medidos (tabela do")
    add("perfil); sem Esquiva no perfil, a esquiva do Flagelo não é exercida.")
    add("")
    return "\n".join(out)
