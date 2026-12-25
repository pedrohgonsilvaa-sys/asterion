"""A Ruptura do Véu: medição de balanceamento determinística (meta soulslike, 2026-12-11).

Mesmo padrão de ``tests/flagelo_balance.py``, que é reaproveitado sem alteração:

- perfil do jogador (HP, DEF, dano, Artes, Poção): ``flagelo_balance.measure_profile`` (motor real,
  Sentinela Nv.30 típica (Raro +3, Caminho), um Talento por degrau, três Artes),
  medido uma vez contra uma DEF de referência; o dano é depois ajustado por criatura pela DEF dela
  (``combat_math.defense_reduction``);
- criaturas: ``veu_bestiary.creature_stats`` (inclui ``VEU_TUNING``), N global da fase;
- IA do inimigo: ``veu_combat.decide_enemy`` (a do jogo); rodada: ``veu_combat.resolve_batch``.

Só dados: nada é alterado. Sem ``random``/relógio: duas execuções dão o mesmo relatório.

Modelagem declarada (decisões minhas, delegadas):
- ``N`` é o N global da fase (congelado); os jogadores se dividem entre os Núcleos. Medimos duas
  hipóteses: metade do grupo no Núcleo (a Fase exige 2 de 3 Núcleos, então os grupos se dividem) e
  todos no mesmo Núcleo. O Núcleo I (Chefe) sempre com todos (é o único objetivo da Fase III).
- Política do jogador (a de ``flagelo_balance``): Defender quando algum inimigo anuncia golpe
  telegrafado; Poção (máx. 3 por luta, recarga 2) se falta ao menos a cura; senão a Arte de maior
  dano fora de recarga; senão Atacar. Alvo: o inimigo necessário com menos vida.
- Morto volta em 1 min (``REENTRY_DELAY`` ÷ ``DECISION_WINDOW`` = 2 rodadas) com vida cheia e
  3 Poções.
"""

from __future__ import annotations

import dataclasses
import zlib
from dataclasses import dataclass, field
from decimal import Decimal
from types import SimpleNamespace
from uuid import UUID, uuid5

from asterion.domain import veu_combat as vc
from asterion.domain import world_event_veu as ev
from asterion.domain.balance import veu_level_aid
from asterion.domain.combat_math import defense_reduction
from asterion.domain.veu_bestiary import (
    EVENT_REFERENCE_LEVEL,
    ActionKind,
    creature,
    creature_stats,
)
from tests import flagelo_balance as fb

D = Decimal
_NS = UUID(int=0x0B1A5E01)

PARTICIPANT_COUNTS = (5, 10, 20)
SHARES = (("metade", 2), ("todos", 1))  # divisor do N: jogadores no Núcleo = N // divisor
ROUND_SECONDS = 30
MAX_ROUNDS = 240  # 120 min
DEFENSE_REFERENCE = 26  # DEF do inimigo-modelo usado só para medir o perfil do jogador
POTION_LIMIT = 3  # spec do Véu §8 (CONSUMABLE_LIMIT_PER_FIGHT)
REENTRY_ROUNDS = int(ev.REENTRY_DELAY / ev.DECISION_WINDOW)  # 60 s ÷ 30 s = 2

# Meta (docs/balance/META_BOSS_SOULSLIKE_2026-12-11.md). Desde 2026-12-24 vale antes o prazo: as 5
# lutas do evento precisam caber em 60 min com cerca de 5 jogadores, então a de 10 é só referência.
META = {
    "ttk": {10: (18, 26), 20: (9, 13)},
    "deaths": {10: (D("1.0"), D("3.5")), 20: (D("0.3"), D("1.5"))},
    "prepared_plain": (45, 60),
    "prepared_defended": (25, 35),
    "common_hit_max": 45,
    "ttk_ratio_max": D("1.3"),
}


def profile_region() -> SimpleNamespace:
    """Região falsa só para ``measure_profile``: Nv.30 e a DEF de referência."""
    boss = SimpleNamespace(
        flagelo_id="veu_reference",
        hp=1_000_000,
        attack=1,
        defense=DEFENSE_REFERENCE,
        agility=1,
    )
    return SimpleNamespace(reference_level=EVENT_REFERENCE_LEVEL, flagelo=boss)


async def measure_profile(sessions) -> fb.Profile:
    return await fb.measure_profile(sessions, profile_region())


def _damage_factor(defense: Decimal) -> Decimal:
    reference = D(1) - defense_reduction(D(DEFENSE_REFERENCE), EVENT_REFERENCE_LEVEL)
    own = D(1) - defense_reduction(defense, EVENT_REFERENCE_LEVEL)
    return own / reference


def _adjusted(profile: fb.Profile, defense: Decimal) -> fb.Profile:
    """Dano do jogador contra a DEF desta criatura (o perfil foi medido contra a de referência)."""
    factor = _damage_factor(defense) * veu_level_aid(profile.level)

    def scale(value: int) -> int:
        return max(1, int(D(value) * factor))

    return dataclasses.replace(
        profile,
        damage=scale(profile.damage),
        damage_atk_debuffed=scale(profile.damage_atk_debuffed),
        arts=tuple(
            dataclasses.replace(
                a, damage=scale(a.damage), damage_atk_debuffed=scale(a.damage_atk_debuffed)
            )
            for a in profile.arts
        ),
    )


@dataclass(slots=True)
class Result:
    nucleus: str
    participants: int  # N global da fase
    present: int  # jogadores no Núcleo
    killed: bool = False
    rounds: int = 0
    deaths: int = 0
    damage_taken: int = 0
    player_rounds: int = 0
    by_action: dict[str, int] = field(default_factory=dict)

    @property
    def ttk_minutes(self) -> Decimal | None:
        return D(self.rounds * ROUND_SECONDS) / 60 if self.killed else None

    @property
    def deaths_per_player(self) -> Decimal:
        return D(self.deaths) / max(1, self.present)

    @property
    def damage_pct_per_player_round(self) -> Decimal:
        return D(self.damage_taken) / max(1, self.player_rounds)


def simulate(
    nucleus_key: str, profile: fb.Profile, participants: int, present: int,
    group: tuple[fb.Profile, ...] = (),
) -> Result:
    """``group``: um perfil por presente, para grupos de níveis misturados."""
    definition = ev.NUCLEI_BY_KEY[nucleus_key]
    enemies: dict[str, vc.EnemyUnit] = {}
    defenses: dict[str, Decimal] = {}
    for code in definition.creature_codes:
        stats = creature_stats(creature(code), participants)
        hp = stats.hp.to_integral_value()
        enemies[code] = vc.EnemyUnit(
            code, hp, hp, stats.attack, stats.defense, agility=stats.agility
        )
        defenses[code] = stats.defense
    required = (
        {definition.principal} if definition.principal is not None
        else set(definition.creature_codes)
    )

    ids = [uuid5(_NS, f"{nucleus_key}|{participants}|{present}|{i}") for i in range(present)]

    own = {i: group[at] if group else profile for at, i in enumerate(ids)}
    adjusted = {(i, code): _adjusted(own[i], d) for i in ids for code, d in defenses.items()}

    def fresh(character_id: UUID) -> vc.PlayerUnit:
        profile = own[character_id]
        return vc.PlayerUnit(
            character_id, D(profile.max_hp), D(profile.max_hp), profile.defense,
            agility=profile.agility, level=profile.level, aid=veu_level_aid(profile.level),
        )

    players = {i: fresh(i) for i in ids}
    art_ready = {i: [0] * len(own[i].arts) for i in ids}
    potion_ready = dict.fromkeys(ids, 0)
    potion_left = dict.fromkeys(ids, POTION_LIMIT)
    returns_at: dict[UUID, int] = {}
    defeated: set[str] = set()
    result = Result(nucleus_key, participants, present)

    for number in range(1, MAX_ROUNDS + 1):
        for character_id, back in list(returns_at.items()):
            if number >= back:
                players[character_id] = fresh(character_id)
                art_ready[character_id] = [0] * len(own[character_id].arts)
                potion_ready[character_id] = 0
                potion_left[character_id] = POTION_LIMIT
                del returns_at[character_id]
        result.rounds = number
        here = sorted(i for i in ids if i not in returns_at)
        if not here:
            continue
        seed = ev.enemy_seed("balance", nucleus_key, number)
        decisions = []
        for code in sorted(enemies):
            decision = vc.decide_enemy(
                enemies[code], here, number, seed ^ zlib.crc32(code.encode())
            )
            if decision is not None:
                decisions.append(decision)
        telegraphed = any(d.telegraph for d in decisions)
        alive_required = sorted(
            (c for c in required if not enemies[c].defeated),
            key=lambda c: (enemies[c].hp, c),
        )
        target = alive_required[0] if alive_required else sorted(
            c for c in enemies if not enemies[c].defeated
        )[0]
        intents = []
        for character_id in here:
            player, profile = players[character_id], own[character_id]
            weak = any(e.stat == "attack" for e in player.effects)
            if any(e.stat == "defense" for e in player.effects):
                player.defense = profile.defense_def_debuffed
            else:
                player.defense = profile.defense
            intents.append(
                _tactic(
                    adjusted=adjusted[character_id, target], target=target, telegraphed=telegraphed,
                    character_id=character_id, player=player, number=number, weak=weak,
                    art_ready=art_ready[character_id], potion_ready=potion_ready,
                    potion_left=potion_left,
                )
            )
        outcome = vc.resolve_batch(
            enemies, {i: players[i] for i in here}, intents, decisions,
        )
        taken = int(sum(outcome.damage_taken.values()))
        result.damage_taken += taken
        result.player_rounds += len(here)
        for decision in decisions:
            key = decision.action_key
            result.by_action[key] = result.by_action.get(key, 0) + 1
        for character_id in outcome.defeated_players:
            result.deaths += 1
            returns_at[character_id] = number + 1 + REENTRY_ROUNDS
        defeated.update(code for code, unit in enemies.items() if unit.defeated)
        if ev.nucleus_resolved(nucleus_key, defeated):
            result.killed = True
            break
    return result


def _tactic(
    *, adjusted: fb.Profile, target: str, telegraphed: bool, character_id: UUID,
    player: vc.PlayerUnit, number: int, weak: bool, art_ready: list[int],
    potion_ready: dict[UUID, int], potion_left: dict[UUID, int],
) -> vc.PlayerIntent:
    if telegraphed:
        return vc.PlayerIntent(character_id, "defend", None, 0)
    if (
        adjusted.heal > 0
        and potion_left[character_id] > 0
        and number >= potion_ready[character_id]
        and player.max_hp - player.hp >= adjusted.heal
    ):
        potion_left[character_id] -= 1
        potion_ready[character_id] = number + fb.POTION_COOLDOWN
        heal = vc.SupportResult(character_id, character_id, "heal", adjusted.heal, credited=False)
        return vc.PlayerIntent(character_id, "consumable", None, 0, (heal,))
    for slot, art in enumerate(adjusted.arts):
        if number >= art_ready[slot]:
            art_ready[slot] = number + art.cooldown
            damage = art.damage_atk_debuffed if weak else art.damage
            return vc.PlayerIntent(character_id, "art", target, damage)
    damage = adjusted.damage_atk_debuffed if weak else adjusted.damage
    return vc.PlayerIntent(character_id, "attack", target, damage)


# --------------------------------------------------------------------------- golpes isolados


def isolated(profile: fb.Profile, code: str, key: str, participants: int, *, defend: bool = False):
    """Uma ação contra 10 jogadores de vida cheia: maior dano por alvo (em HP)."""
    stats = creature_stats(creature(code), participants)
    unit = vc.EnemyUnit(
        code, stats.hp, stats.hp, stats.attack, stats.defense, agility=stats.agility
    )
    ids = [uuid5(_NS, f"iso|{code}|{key}|{i}") for i in range(10)]
    players = {
        i: vc.PlayerUnit(i, D(profile.max_hp), D(profile.max_hp), profile.defense) for i in ids
    }
    action = next(a for a in creature(code).actions if a.key == key)
    if action.kind is ActionKind.AOE:
        targets = tuple(ids)
    else:
        targets = tuple(ids[: action.targets or 1])
    intents = [vc.PlayerIntent(i, "defend", None, 0) for i in ids] if defend else []
    outcome = vc.resolve_batch(
        {code: unit}, players, intents,
        [vc.EnemyDecisionData(code, key, targets, action.prepared or action.always_telegraphed)],
    )
    taken = list(outcome.damage_taken.values())
    return max(taken) if taken else 0


# --------------------------------------------------------------------------- relatório


@dataclass(slots=True)
class Report:
    profile: fb.Profile
    results: dict[tuple[str, int, str], Result]  # (núcleo, N, "metade"/"todos")
    hits: dict[tuple[str, str], int]  # (criatura, ação) -> dano por alvo, N = 20
    prepared_plain: int = 0
    prepared_defended: int = 0


def _present(nucleus_key: str, participants: int, divisor: int) -> int:
    if nucleus_key == ev.FINAL_NUCLEUS_KEY:
        return participants
    return max(1, participants // divisor)


def build(profile: fb.Profile) -> Report:
    results = {}
    for definition in ev.NUCLEI:
        for n in PARTICIPANT_COUNTS:
            for label, divisor in SHARES:
                present = _present(definition.key, n, divisor)
                results[(definition.key, n, label)] = simulate(definition.key, profile, n, present)
    hits = {}
    for c in (creature(code) for definition in ev.NUCLEI for code in definition.creature_codes):
        for action in c.actions:
            if action.coefficient is None:
                continue
            hits[(c.code, action.key)] = isolated(profile, c.code, action.key, 20)
    boss_prepared = next(a for a in creature("VEU-18").actions if a.prepared)
    return Report(
        profile, results, hits,
        isolated(profile, "VEU-18", boss_prepared.key, 20),
        isolated(profile, "VEU-18", boss_prepared.key, 20, defend=True),
    )


def _min(value: Decimal | None) -> str:
    return "sem morte" if value is None else f"{value:.1f}"


def render(report: Report) -> str:
    keys = [d.key for d in ev.NUCLEI]
    out: list[str] = []
    add = out.append
    p = report.profile
    add("# A Ruptura do Véu: medição de balanceamento")
    add("")
    add("Gerado por `tests/veu_balance.py` (determinístico). Meta: META_BOSS_SOULSLIKE.")
    arts = "; ".join(f"{a.art_id.rsplit('.', 1)[-1]} {a.damage}·{a.cooldown}" for a in p.arts)
    add(
        f"Perfil (motor real, Nv.{p.level}): HP {p.max_hp}, DEF {p.defense:.0f}, "
        f"ataque {p.damage}, Poção {p.heal}, Artes: {arts}"
    )
    add("")
    for label, _ in SHARES:
        add(f"## TTK por Núcleo (min), jogadores no Núcleo: {label}")
        add("")
        add("| N | " + " | ".join(keys) + " | máx ÷ mín |")
        add("|---:|" + "---:|" * (len(keys) + 1))
        for n in PARTICIPANT_COUNTS:
            vals = [report.results[(k, n, label)].ttk_minutes for k in keys]
            ratio = (
                "—" if any(v is None for v in vals) else f"{max(vals) / min(vals):.2f}"
            )
            add(f"| {n} | " + " | ".join(_min(v) for v in vals) + f" | {ratio} |")
        add("")
        add(f"## Mortes por jogador (e dano % do HP por rodada presente), jogadores: {label}")
        add("")
        add("| N | " + " | ".join(keys) + " |")
        add("|---:|" + "---:|" * len(keys))
        for n in PARTICIPANT_COUNTS:
            cells = []
            for k in keys:
                r = report.results[(k, n, label)]
                pct = r.damage_pct_per_player_round / p.max_hp * 100
                cells.append(f"{r.deaths_per_player:.2f} / {pct:.1f}%")
            add(f"| {n} | " + " | ".join(cells) + " |")
        add("")
    add("## Golpes isolados (N = 20, 10 alvos de vida cheia): % do HP do jogador por alvo")
    add("")
    add("| Criatura | Ação | % HP |")
    add("|---|---|---:|")
    for (code, key), value in sorted(report.hits.items()):
        add(f"| {code} | {key} | {D(value) * 100 / p.max_hp:.1f}% |")
    add("")
    plain = D(report.prepared_plain) * 100 / p.max_hp
    guarded = D(report.prepared_defended) * 100 / p.max_hp
    add("## Preparada do Chefe (VEU-18, Preparar a Ruptura)")
    add("")
    add(f"- sem Defender: {plain:.1f}% do HP (meta 45 a 60%)")
    add(f"- com Defender: {guarded:.1f}% do HP (meta 25 a 35%)")
    add("")
    add("## Conferência com a meta (jogadores no Núcleo: metade; Chefe: todos)")
    add("")
    worst_hit = max(
        (v for (code, key), v in report.hits.items()
         if not next(a for a in creature(code).actions if a.key == key).prepared
         and not next(a for a in creature(code).actions if a.key == key).always_telegraphed),
        default=0,
    )
    add(f"- maior golpe comum: {D(worst_hit) * 100 / p.max_hp:.1f}% (meta <= 45%)")
    for n in (10, 20):
        lo, hi = META["ttk"][n]
        dlo, dhi = META["deaths"][n]
        for k in keys:
            r = report.results[(k, n, "metade")]
            ttk = r.ttk_minutes
            ok_ttk = ttk is not None and lo <= ttk <= hi
            ok_d = dlo <= r.deaths_per_player <= dhi
            flag_t = "ok" if ok_ttk else "FORA"
            flag_d = "ok" if ok_d else "FORA"
            add(
                f"- N={n} Núcleo {k}: TTK {_min(ttk)} min ({flag_t} {lo}-{hi}); "
                f"mortes/jogador {r.deaths_per_player:.2f} ({flag_d} {dlo}-{dhi})"
            )
    add("")
    return "\n".join(out)
