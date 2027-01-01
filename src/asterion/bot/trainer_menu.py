"""Menu do treinador com o estado dos treinos e dos Ofícios do jogador."""

from __future__ import annotations

from asterion.bot.refuge_ui import render_darian, render_proficiency
from asterion.domain.weapon_proficiency import ProficiencyFamily


async def trainings_done(trainers, actor: int) -> tuple[frozenset[str], bool, bool]:
    """Categorias de Darian já esgotadas (armas, armaduras, escudos), se as três estão
    prontas, e se a Classe pode aprender escudo (botão de Escudos no menu).

    ``trainers`` é (WeaponTrainerService, ArmorTrainerService). Escudo só conta se a Classe
    pode aprendê-lo; sem ele na lista, não entra na conta nem no menu.
    """
    if trainers is None:
        return frozenset(), False, True
    weapon_service, armor_service = trainers
    weapon_view = await weapon_service.view(actor)
    armor_view = await armor_service.view(actor)
    if weapon_view is None or armor_view is None:
        return frozenset(), False, True
    weapons = [e for e in weapon_view.entries if e.family != ProficiencyFamily.SHIELD]
    shields = [e for e in weapon_view.entries if e.family == ProficiencyFamily.SHIELD]
    done: set[str] = set()
    if weapons and all(e.owned for e in weapons):
        done.add("weapons")
    if armor_view.entries and all(e.owned for e in armor_view.entries):
        done.add("armor")
    if shields and all(e.owned for e in shields):
        done.add("shield")
    all_done = {"weapons", "armor"} <= done and (not shields or "shield" in done)
    return frozenset(done), all_done, bool(shields)


async def trainer_menu(trainers, professions, actor: int, region_key: str):
    done, all_done, shield = await trainings_done(trainers, actor)
    home = await professions.view(actor) if professions else None
    return render_darian(
        done,
        all_done,
        shield=shield,
        region_key=region_key,
        professions=home is not None and not home.configured,
    )


async def proficiency_menu(trainers, actor: int, region_key: str):
    _done, _all_done, shield = await trainings_done(trainers, actor)
    return render_proficiency(shield=shield, region_key=region_key)
