"""Especificações consolidadas 2026-11-26: Inventário, Equipamentos, Materiais, Artes,
Doutrinas, História, Cosméticos e Feitos.

Telas puras (sem banco) e fluxos completos no Telegram (com banco descartável).
"""

from __future__ import annotations

from dataclasses import replace
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest
from aiogram import Bot, Dispatcher
from aiogram.methods import AnswerCallbackQuery, EditMessageText, SendMessage
from aiogram.types import Chat, User
from aiogram.types import Message as TelegramMessage
from sqlalchemy import select

from asterion.application.active_arts import ActiveArtCharacterView, ActiveArtSlotSnapshot
from asterion.application.character_surfaces import (
    AchievementView,
    CharacterSurfacesService,
    KnowledgeView,
    ProfileView,
)
from asterion.application.doctrines import (
    DoctrineCollectionView,
    DoctrineService,
    DoctrineView,
)
from asterion.application.inventory import InventoryEntry, InventoryView
from asterion.bot.character_progression_handlers import character_progression_router
from asterion.bot.character_progression_ui import render_art_detail, render_art_root
from asterion.bot.character_surfaces_handlers import character_surfaces_router
from asterion.bot.character_surfaces_ui import (
    history_post_text,
    render_achievement_category,
    render_achievement_detail,
    render_achievement_root,
    render_history,
)
from asterion.bot.doctrines_handlers import doctrines_router
from asterion.bot.doctrines_ui import (
    doctrine_equipment_choices,
    eligible_talents,
    render_art_slots,
    render_doctrine_detail,
    render_doctrine_root,
    render_editor,
    render_equipment_choices,
    render_talent_page,
    unlocked_art_pages,
)
from asterion.bot.inventory_ui import render_material_detail
from asterion.bot.item_lines import rarity_emoji
from asterion.domain.art_texts import ART_DESCRIPTIONS
from asterion.domain.arts import SENTINEL_ART_IDS, VIGIA_ART_IDS
from asterion.domain.talent_texts import TALENT_EMOJI
from asterion.domain.talents import TALENTS_BY_CLASS, talent_points_at_level
from asterion.infrastructure.db.models import Character, CharacterTalentChoice
from tests.test_character_surfaces_telegram import _button, _last_screen
from tests.test_creation_ui import callback_update
from tests.test_road_integration import _seed_road


def _labels(screen) -> list[list[str]]:
    markup = getattr(screen, "keyboard", None) or screen.reply_markup
    return [[button.text for button in row] for row in markup.inline_keyboard]


def _flat(screen) -> list[str]:
    return [label for row in _labels(screen) for label in row]


def _talent(name: str) -> str:
    talent = next(item for item in TALENTS_BY_CLASS["sentinela"] if item.name == name)
    return talent.talent_id


def _collection(*doctrines: DoctrineView, level: int = 1, current=None) -> DoctrineCollectionView:
    return DoctrineCollectionView(
        character_name="Olev",
        character_class="sentinela",
        selected_path=None,
        configuration_version=3,
        foreground=False,
        current_configuration=current or {"path": None, "equipment": {}, "arts": {}, "talents": []},
        doctrines=doctrines,
        crowns=0,
        level=level,
    )


def _doctrine(
    name: str, *, current=False, arts=None, talents=(), equipment=None, names=(), active=False
):
    return DoctrineView(
        doctrine_id=uuid4(),
        name=name,
        revision=2,
        configuration={
            "path": None,
            "equipment": equipment or {},
            "arts": arts or {},
            "talents": [
                {"point_slot": slot, "talent_id": talent_id}
                for slot, talent_id in enumerate(talents, start=1)
            ],
        },
        is_current=current,
        incomplete_reason=None,
        can_apply=not current,
        equipment_names=names,
        is_active=active,
    )


# --- Doutrinas (Parte II) ---------------------------------------------------------


def test_doctrine_root_lists_system_names_and_the_registered_active_one():
    doctrines = (
        _doctrine("Doutrina I"),
        _doctrine("Doutrina II", active=True),
        _doctrine("Doutrina III"),
    )
    screen = render_doctrine_root(_collection(*doctrines))
    assert screen.text.startswith("<b>🗂️ Doutrinas</b>\n\n<i>Ninguém enfrenta uma cripta")
    assert screen.text.endswith(
        "📜 <b>Lista de Doutrinas:</b>\n\n"
        "🚫 <code>Doutrina I</code>\n✅ <code>Doutrina II</code>\n🚫 <code>Doutrina III</code>"
    )
    assert _labels(screen) == [
        ["🚫 Doutrina I"],
        ["✅ Doutrina II"],
        ["🚫 Doutrina III"],
        ["↩️ Retornar"],
        ["🏠 Menu Principal"],
    ]
    assert all(
        row[0].callback_data.startswith("doc:d:") for row in screen.keyboard.inline_keyboard[:3]
    )


def test_doctrine_detail_pages_and_buttons_for_inactive_and_active():
    inactive = _doctrine("Doutrina I")
    first = render_doctrine_detail(_collection(inactive), inactive)
    assert first.text.startswith("🗂️ <b>Doutrina I</b>\n\n<i>Uma forma de lutar moldada")
    assert "📄 <b>Página</b> · <code>1/3</code>\n\n🚫 <b>Status</b> · <code>Inativa</code>" in (
        first.text
    )
    assert "✋ <b>Principal:</b>\n🚫 Vazio\n\n🤚 <b>Secundária:</b>\n🚫 Vazio" in first.text
    assert _labels(first) == [
        ["✅ Ativar", "✏️ Editar"], ["▶️ Próxima"], ["↩️ Retornar"], ["🏠 Menu Principal"],
    ]  # fmt: skip
    second = render_doctrine_detail(_collection(inactive), inactive, 2)
    assert "<code>2/3</code>" in second.text
    assert (
        "📜 <b>Artes Equipadas:</b>\n"
        "\n"
        "🚫 <code>Vazio</code>\n"
        "🚫 <code>Vazio</code>\n"
        "🚫 <code>Vazio</code>"
    ) in second.text
    assert _labels(second)[1] == ["◀️ Anterior", "▶️ Próxima"]
    third = render_doctrine_detail(_collection(inactive), inactive, 3)
    assert (
        "📜 <b>Talentos Adquiridos:</b>\n"
        "\n"
        "🚫 <code>Vazio</code>\n"
        "🚫 <code>Vazio</code>\n"
        "🚫 <code>Vazio</code>"
    ) in third.text
    assert _labels(third) == [
        ["✅ Ativar", "✏️ Editar"], ["◀️ Anterior"], ["↩️ Retornar"], ["🏠 Menu Principal"],
    ]  # fmt: skip

    active = _doctrine("Doutrina II", active=True, arts={"1": SENTINEL_ART_IDS["golpe_de_guarda"]})
    shown = render_doctrine_detail(_collection(active), active, 2)
    assert "✅ <b>Status</b> · <code>Ativada</code>" in shown.text
    assert (
        "🛡️ <code>Golpe de Guarda</code>\n"
        "🚫 <code>Vazio</code>\n"
        "🚫 <code>Vazio</code>"
    ) in shown.text
    assert _labels(shown) == [
        ["🚫 Desativar", "✏️ Editar"],
        ["◀️ Anterior", "▶️ Próxima"],
        ["↩️ Retornar"],
        ["🏠 Menu Principal"],
    ]  # fmt: skip


def test_doctrine_detail_shows_the_complete_talent_distribution_beyond_three():
    names = (
        "Aço Desperto",
        "Ponta Revidada",
        "Firme sob Impacto",
        "Olho de Combate",
        "Vigília",
        "Persistência",
    )
    doctrine = _doctrine("Doutrina I", talents=[_talent(name) for name in names])
    screen = render_doctrine_detail(_collection(doctrine, level=60), doctrine, 3)
    for name in names:
        assert f"{TALENT_EMOJI[_talent(name)]} <code>{name}</code>" in screen.text
    assert "<code>Vazio</code>" not in screen.text and "Carne de Pedra" not in screen.text


def test_doctrine_editor_pages_and_closed_terms():
    doctrine = _doctrine("Doutrina I")
    view = _collection(doctrine)
    editor = render_editor(view, doctrine)
    assert editor.text.startswith("✏️ <b>Editar Doutrina I</b>\n\n<i>Mude o que precisar.")
    assert "<code>1/3</code>" in editor.text and "Status" not in editor.text
    assert _labels(editor) == [
        ["🛡️ Equipamentos"],
        ["▶️ Próxima"],
        ["↩️ Retornar"],
        ["🏠 Menu Principal"],
    ]
    assert _labels(render_editor(view, doctrine, 2))[:3] == [
        ["🧿 Artes"],
        ["◀️ Anterior", "▶️ Próxima"],
        ["↩️ Retornar"],
    ]
    assert _labels(render_editor(view, doctrine, 3))[:3] == [
        ["🌳 Talentos"],
        ["◀️ Anterior"],
        ["↩️ Retornar"],
    ]
    arts = render_art_slots(view, doctrine)
    assert _labels(arts)[-2:] == [["↩️ Retornar"], ["🏠 Menu Principal"]]
    assert "Arte 1" not in "".join(_flat(arts))  # sem botões de equipar Arte 1, 2, 3
    assert "Slot" not in arts.text and "Slot" not in "".join(_flat(arts))


def test_doctrine_talent_pages_show_only_acquired_or_eligible_talents():
    doctrine = _doctrine("PvE", talents=[_talent("Aço Desperto")])
    view = _collection(doctrine, level=15)
    first = render_talent_page(view, doctrine, 0)
    available = talent_points_at_level(15) - 1
    assert f"🌿 <b>Pontos de Talento</b> · <code>{available}</code>" in first.text
    assert first.text.split("\n\n")[1].startswith("<i>")  # narração em itálico no topo
    assert "🔒" not in first.text and "Requer Nv." not in first.text
    assert "Pressão de Fissuras" not in first.text  # Nv. 25 ainda bloqueado
    assert "✅ ⚙️ Aço Desperto" in _flat(first)
    assert "✨ 🪨 Carne de Pedra" in _flat(first)
    assert "<b>Status</b> · <code>Adquirido</code>" in first.text
    assert "<b>Status</b> · <code>Desbloqueado</code>" in first.text
    assert "Página" not in first.text or len(eligible_talents(view, doctrine)) > 6


def test_doctrine_talent_pages_split_after_six_and_show_page_line():
    doctrine = _doctrine("PvE", talents=[_talent("Aço Desperto")])
    view = _collection(doctrine, level=55)
    eligible = eligible_talents(view, doctrine)
    pages = -(-len(eligible) // 6)
    assert pages > 1
    first = render_talent_page(view, doctrine, 0)
    assert f"📄 <b>Página</b> · <code>1/{pages}</code>" in first.text
    talent_buttons = [
        b
        for row in first.keyboard.inline_keyboard
        for b in row
        if b.callback_data.startswith("doc:td:")
    ]
    assert len(talent_buttons) == 6
    assert "▶️ Próxima" in _flat(first)
    last = render_talent_page(view, doctrine, pages - 1)
    assert f"<code>{pages}/{pages}</code>" in last.text
    assert "◀️ Anterior" in _flat(last) and "▶️ Próxima" not in _flat(last)


def test_doctrine_equipment_choices_follow_equipment_menu_rules():
    two_handed_id, shield_id, late_id = uuid4(), uuid4(), uuid4()
    owned = (
        (two_handed_id, "Machado Duplo", "2H", 3, "Comum", None),
        (shield_id, "Escudo", "Secundária", 3, "Comum", None),
        (late_id, "Espada Lendária", "Principal", 40, "Comum", None),
    )
    armed = _doctrine("PvE", equipment={"Principal": str(two_handed_id)})
    view = _collection(armed, level=5)
    assert [item[1] for item in doctrine_equipment_choices(view, armed, owned, 0)] == [
        "Machado Duplo"
    ]  # item de Nv. 40 não cabe no Nv. 5
    assert doctrine_equipment_choices(view, armed, owned, 1) == []  # 2H bloqueia a Secundária
    assert "bloqueada" in render_equipment_choices(view, armed, 1, owned).text.lower()
    principal = render_equipment_choices(view, armed, 0, owned)
    assert "<b>Machado Duplo</b>" in principal.text and "Espada Lendária" not in principal.text
    labels = [b.text for r in principal.keyboard.inline_keyboard for b in r]
    assert labels[0].endswith(" Machado Duplo") and labels[0].startswith(rarity_emoji("Comum"))
    unarmed = _doctrine("PvE")
    free = _collection(unarmed, level=5)
    assert [item[1] for item in doctrine_equipment_choices(free, unarmed, owned, 1)] == ["Escudo"]


def test_doctrine_art_pages_split_class_and_path_only_when_path_exists():
    from dataclasses import replace

    base = _doctrine("PvE")
    with_path = replace(base, configuration={**base.configuration, "path": "devastador"})
    view = _collection(with_path, level=38)
    pages = unlocked_art_pages(view, with_path)
    assert len(pages) == 2 and pages[0][:2] == ("Classe", "Sentinela")
    assert pages[1][0] == "Caminho"
    assert all(art_id not in pages[0][2] for art_id in pages[1][2])
    screen = render_art_slots(view, with_path, 1)
    assert "<b>Página</b> · <code>2/2</code>" in screen.text
    assert "Artes do Caminho" in screen.text
    assert "◀️ Anterior" in _flat(screen)
    plain = _collection(base, level=38)
    solo = render_art_slots(plain, base, 0)
    assert "Página" not in solo.text
    assert "<b>Artes da Classe</b> · <code>Sentinela</code>" in solo.text


# --- História (Parte IV §1) --------------------------------------------------------


def test_history_screen_and_input_state():
    empty = ProfileView("Olev", 1, "sentinela", None, None, 0)
    screen = render_history(empty)
    assert screen.text == (
        "<b>📖 História</b>\n\n<i>Toda estrada tem quem a lembre. Escreva quem você era antes "
        "das cinzas, o que perdeu no caminho e o que ainda procura em Asterion.</i>\n\n"
        "<i>Nenhuma história escrita ainda.</i>"
    )
    assert _labels(screen) == [["✍️ Escrever História"], ["↩️ Retornar"], ["🏠 Menu Principal"]]
    assert screen.image_key == "character"
    writing = render_history(empty, writing=True)
    assert writing.text == (
        "<b>✍️ Escrever História</b>\n\n<i>Toda história começa por um nome. Escolha o título "
        "que vai abrir o relato do seu personagem.</i>\n\n"
        "<i>O título é o que aparece primeiro quando alguém abre o seu relato, então escolha "
        "palavras que resumam quem você foi. Envie no chat o título da sua história, com "
        "5 a 16 caracteres.</i>"
    )
    assert _labels(writing) == [["↩️ Retornar"], ["🏠 Menu Principal"]]
    story_step = render_history(
        ProfileView("Olev", 1, "sentinela", None, None, 0, history_step="story"), writing=True
    )
    assert story_step.text == (
        "<b>✍️ Escrever História</b>\n\n<i>Agora conte o resto: de onde você veio, o que as "
        "cinzas levaram e o que ainda mantém você de pé.</i>\n\n"
        "<i>Escreva como se cada linha fosse ser lembrada por quem a ler. Envie no chat a sua "
        "história, com até 1.200 caracteres e sem links ou menções.</i>"
    )
    saved = render_history(
        ProfileView("Olev", 1, "sentinela", None, "Veio do <sul>.", 1, history_title="Cinzas")
    )
    assert "📜 <b>Cinzas</b>\n\n<blockquote>Veio do &lt;sul&gt;.</blockquote>" in saved.text
    assert _labels(saved) == [
        ["✍️ Reescrever História"],
        ["📣 Divulgar História"],
        ["↩️ Retornar"],
        ["🏠 Menu Principal"],
    ]


# --- Feitos (Parte IV §6–§7) -------------------------------------------------------


def _knowledge(*achievements) -> KnowledgeView:
    return KnowledgeView("sentinela", (), (), achievements, frozenset())


CINZAS = AchievementView(
    "feat.tdo.cinzas_na_estrada",
    "Cinzas na Estrada",
    "exploration",
    "Você atravessou a estrada em meio às cinzas, enfrentou o que surgiu entre as ruínas "
    "e encontrou o primeiro caminho para seguir adiante.",
    None,
    "Prólogo",
)


def test_feats_root_lists_spec_categories_first_and_keeps_the_others():
    screen = render_achievement_root(_knowledge())
    assert screen.text.startswith(
        "<b>🏆 Feitos</b>\n\n<i>Algumas coisas a estrada não deixa esquecer."
    )
    assert _labels(screen) == [
        ["🧭 Exploração", "⚔️ Combate"],
        ["🏰 Guilda", "🏟️ Arena"],
        ["🌌 Eventos", "⛓️ PvE"],
        ["⚒️ Ofícios", "📖 Crônicas"],
        ["🐾 Bestiário", "👁️ Segredos"],
        ["↩️ Retornar"],
        ["🏠 Menu Principal"],
    ]
    assert not any(label.isdigit() for label in _flat(screen))


def test_feat_category_and_detail_follow_the_feats_md():
    category = render_achievement_category(_knowledge(CINZAS), "exploration")
    assert "<b>🧭 Feitos de Exploração</b>" in category.text
    assert "<i>Cada terra nova cobra um preço para ser atravessada." in category.text
    assert "📄 <b>Página</b> · <code>1/1</code>" in category.text
    assert "🧭 <b>Cinzas na Estrada</b>\n✅ <code>Concluído</code>" in category.text
    assert _labels(category) == [
        ["🧭 Cinzas na Estrada"], ["↩️ Retornar"], ["🏠 Menu Principal"],
    ]  # fmt: skip
    detail = render_achievement_detail(_knowledge(CINZAS), CINZAS.achievement_id)
    assert detail.text == (
        "<b>🧭 Cinzas na Estrada</b>\n\n"
        "<i>A estrada reconheceu o que você fez. O que era seu agora está em suas mãos.</i>\n\n"
        "✅ <b>Status</b> · <code>Concluído</code>\n\n"
        "🎁 <b>Recompensas:</b>\n\n"
        "✨ <code>10 XP</code>\n"
        "🧲 <code>1 Ferro de Fuligem</code>\n"
        "🐗 <code>1 Couro Escoriado</code>\n"
        "🌾 <code>1 Erva Cinzenta</code>\n"
        "⚱️ <code>1 Resíduo do Ocaso</code>"
    )
    assert _labels(detail) == [["↩️ Retornar"], ["🏠 Menu Principal"]]
    empty = render_achievement_category(_knowledge(), "events")
    assert "Nenhum Feito conhecido nesta categoria." in empty.text


def test_feat_detail_shows_reward_with_type_emoji_and_pending_state():
    pending = AchievementView(
        "feat.tdo.andarilho_das_cinzas",
        "Andarilho das Cinzas",
        "exploration",
        "Narrativa.",
        "Título · Andarilho das Cinzas",
        "Prólogo",
        False,
    )
    category = render_achievement_category(_knowledge(pending), "exploration")
    assert "🧭 <b>Andarilho das Cinzas</b>\n⏳ <code>Pendente</code>" in category.text
    detail = render_achievement_detail(_knowledge(pending), pending.achievement_id)
    assert "⏳ <b>Status</b> · <code>Pendente</code>" in detail.text
    assert detail.text.endswith("🎖️ <code>Andarilho das Cinzas</code>")
    assert "Raridade" not in detail.text


def test_feat_category_paginates_with_name_buttons():
    from asterion.application.knowledge_catalog import ACHIEVEMENTS

    catalog = [item for item in ACHIEVEMENTS if item.category == "exploration"][1:8]
    feats = tuple(
        AchievementView(item.achievement_id, item.name, "exploration", item.description, None)
        for item in catalog
    )
    first = render_achievement_category(_knowledge(*feats), "exploration")
    assert _flat(first)[:5] == [f"🧭 {item.name}" for item in catalog[:5]]
    assert "▶️ Próxima" in _flat(first) and "◀️ Anterior" not in _flat(first)
    second = render_achievement_category(_knowledge(*feats), "exploration", 1)
    assert "◀️ Anterior" in _flat(second) and "▶️ Próxima" not in _flat(second)
    assert f"🧭 <b>{catalog[5].name}</b>" in second.text


# --- Materiais (Parte I §6) --------------------------------------------------------


def test_material_detail_shows_grade_quantity_type_and_bind():
    entry = InventoryEntry(
        kind="material",
        key="material.tdo.residuo_ocaso",
        title="Resíduo do Ocaso",
        quantity=1,
        bound=True,
        payload={"warehouse_source_id": "0f0f0f0f-0000-0000-0000-000000000001"},
    )
    screen = render_material_detail(entry)
    assert screen.text == (
        "⚱️ <b>Resíduo do Ocaso</b>\n\n"
        "<i>Resíduo condensado das forças que atravessam as Terras do Ocaso. Ele é recolhido "
        "ao fim da jornada pela região, até nos destroços do Prólogo. Complementa o ferro e "
        "outros materiais nos trabalhos de ofício. Brilha fraco, como brasa que esqueceu de "
        "apagar. Ninguém sabe dizer de onde a região o tira, só que ele reaparece onde algo "
        "acabou de cair.</i>\n\n"
        "✨ <b>Grau</b> · <code>I</code>\n"
        "📦 <b>Quantidade</b> · <code>1</code>\n"
        "🏷️ <b>Tipo</b> · <code>Material</code>\n"
        "🔗 <b>Vínculo</b> · <code>Vinculado</code>"
    )
    assert _labels(screen) == [["📥 Guardar", "🗑️ Descartar"], ["↩️ Retornar"], ["🏠 Menu Principal"]]
    assert screen.keyboard.inline_keyboard[0][0].callback_data == (
        "warehouse:deposit:material:0f0f0f0f000000000000000000000001:i"
    )
    assert screen.image_key == "character"
    listing = InventoryView(
        "inventory_category", uuid4(), 2, category="materials", entries=(entry,)
    )
    from asterion.bot.inventory_ui import render_inventory

    materials = render_inventory(listing)
    assert "⚱️ <b>Resíduo do Ocaso</b>\n" in materials.text
    assert "📦 <b>Quantidade</b> · <code>1</code>" in materials.text
    assert _labels(materials)[0] == ["⚱️ Resíduo do Ocaso"]


# --- Artes (Parte I §7–§9) ---------------------------------------------------------


def _arts_view(**overrides) -> ActiveArtCharacterView:
    golpe = SENTINEL_ART_IDS["golpe_de_guarda"]
    data = dict(
        character_id=uuid4(),
        character_name="Olev",
        character_class="sentinela",
        level=1,
        selected_path=None,
        combat_configuration_version=0,
        slots=(),
        available_art_ids=(golpe,),
        foreground=False,
    )
    data.update(overrides)
    return ActiveArtCharacterView(**data)


_ARTS_HEADER = (
    "<b>🧿 Artes</b>\n\n<i>Uma Arte é um gesto treinado até virar instinto: o corpo lembra "
    "antes da cabeça. Você só consegue manter algumas prontas de cada vez; escolha as que vão "
    "com você para a luta.</i>\n\n"
)
_EMPTY_SLOTS = (
    "📜 <b>Artes Equipadas:</b>\n\n"
    "🚫 <code>Vazio</code>\n🚫 <code>Vazio</code>\n🚫 <code>Vazio</code>"
)
_NAV = [["↩️ Retornar"], ["🏠 Menu Principal"]]


def _art_item(icon: str, name: str, level: int, status: str) -> str:
    """Cartão da lista de Artes: Desbloqueio só aparece enquanto a Arte está bloqueada (v1.66)."""
    card = (
        f"{icon} <b>{name}</b>\n"
        f"📊 <code>Nv. {level}</code>\n"
        f"🏷️ <b>Status</b> · <code>{status}</code>"
    )
    if status == "Bloqueada":
        card += f"\n🔓 <b>Desbloqueio</b> · <code>Nv. {level}</code>"
    return card


def test_arts_page_one_lists_all_class_arts_with_lock_state():
    """Fase C1: um botão por Arte, com o nome."""
    screen = render_art_root(_arts_view())
    items = [
        _art_item("🛡️", "Golpe de Guarda", 1, "Desbloqueada"),
        _art_item("🪨", "Quebra-Postura", 4, "Bloqueada"),
        _art_item("🧱", "Muralha Breve", 7, "Bloqueada"),
        _art_item("🔨", "Impacto Resoluto", 9, "Bloqueada"),
        _art_item("🏔️", "Firmeza", 18, "Bloqueada"),
        _art_item("↩️", "Golpe de Rechaço", 34, "Bloqueada"),
    ]
    assert screen.text == (
        _ARTS_HEADER
        + "<i>Estas são as Artes da sua classe, Sentinela: o que se aprende antes de qualquer "
        "escolha de Caminho.</i>\n\n"
        + "\n\n".join(items)
        + "\n\n"
        + _EMPTY_SLOTS
    )
    assert _labels(screen) == [
        ["🛡️ Golpe de Guarda"],
        ["🪨 Quebra-Postura"],
        ["🧱 Muralha Breve"],
        ["🔨 Impacto Resoluto"],
        ["🏔️ Firmeza"],
        ["↩️ Golpe de Rechaço"],
        *_NAV,
    ]
    assert screen.image_key == "character"


def test_arts_path_page_is_hidden_until_path_is_chosen():
    plain = render_art_root(_arts_view(level=52))
    assert "Página" not in plain.text
    assert "Artes do Caminho" not in plain.text
    assert not any("Próxima" in label for row in _labels(plain) for label in row)


def test_arts_path_page_lists_only_the_chosen_path():
    view = _arts_view(level=52, selected_path="bastiao")
    second = render_art_root(view, 1)
    assert "📄 <b>Página</b> · <code>2/2</code>" in second.text
    assert "Estas são as Artes do seu Caminho, Bastião" in second.text
    assert "Aríete" not in second.text
    assert [row for row in _labels(second)[:4]] == [
        ["🔘 Escudo de Cinzas"],
        ["🤺 Interpor"],
        ["🥊 Contra-Golpe"],
        ["🏯 Última Muralha"],
    ]


def test_arts_equipped_state_fills_slot_and_marks_the_list():
    golpe = SENTINEL_ART_IDS["golpe_de_guarda"]
    screen = render_art_root(_arts_view(slots=(ActiveArtSlotSnapshot(2, golpe),)))
    assert (
        "📜 <b>Artes Equipadas:</b>\n"
        "\n"
        "🚫 <code>Vazio</code>\n"
        "🛡️ <code>Golpe de Guarda</code>\n"
        "🚫 <code>Vazio</code>"
    ) in screen.text
    assert _art_item("🛡️", "Golpe de Guarda", 1, "Desbloqueada") in screen.text


def test_unchosen_path_arts_stay_hidden_after_level_12():
    escudo = "path_art.sentinela.bastiao.escudo_de_cinzas"
    golpe = SENTINEL_ART_IDS["golpe_de_guarda"]
    unchosen = render_art_root(_arts_view(level=20, available_art_ids=(golpe, escudo)))
    assert "Escudo de Cinzas" not in unchosen.text
    assert "Aríete" not in unchosen.text
    chosen = render_art_root(
        _arts_view(level=20, selected_path="bastiao", available_art_ids=(golpe, escudo)), 1
    ).text
    assert "<b>Escudo de Cinzas</b>" in chosen
    assert "Aríete" not in chosen


def test_locked_art_detail_is_read_only_and_returns_to_its_page():
    # Com o Caminho Devastador escolhido, a página dele é a 2 (índice 1).
    screen = render_art_detail(
        _arts_view(selected_path="devastador"), "path_art.sentinela.devastador.ariete"
    )
    assert _labels(screen) == _NAV
    assert screen.keyboard.inline_keyboard[0][0].callback_data == "art:p:1"
    assert "🔓 <b>Desbloqueio</b> · <code>Nv. 12</code>" in screen.text


def test_art_detail_chooses_the_slot_directly():
    screen = render_art_detail(_arts_view(), SENTINEL_ART_IDS["golpe_de_guarda"])
    assert screen.text == (
        "🛡️ <b>Golpe de Guarda</b>\n\n<i>"
        + ART_DESCRIPTIONS[SENTINEL_ART_IDS["golpe_de_guarda"]]
        + " Se houver Retaliação ativa, a Arte a consome.</i>\n\n"
        "⚔️ <b>Dano</b> · <code>130% ATQ</code>\n🎯 <b>Alvo</b> · <code>1 Inimigo</code>\n"
        "⏳ <b>Recarga</b> · <code>2 Rodadas</code>\n\n"
        "🏷️ <b>Status</b> · <code>Desbloqueada</code>\n"
        "🔓 <b>Desbloqueio</b> · <code>Nv. 1</code>"
    )
    assert _labels(screen) == [
        ["1️⃣ Equipar na Arte I"],
        ["2️⃣ Equipar na Arte II"],
        ["3️⃣ Equipar na Arte III"],
        *_NAV,
    ]


@pytest.mark.asyncio
async def test_equipping_an_art_returns_to_arts_and_incompatible_weapon_alerts():
    art_id = VIGIA_ART_IDS["disparo_preciso"]
    compatible = _arts_view(character_class="vigia", available_art_ids=(art_id,))
    equipped = _arts_view(
        character_class="vigia",
        available_art_ids=(art_id,),
        slots=(ActiveArtSlotSnapshot(2, art_id),),
        combat_configuration_version=1,
    )
    arts = AsyncMock()
    arts.view.side_effect = [compatible, equipped]
    dispatcher = Dispatcher(disable_fsm=True)
    dispatcher.include_router(character_progression_router(AsyncMock(), arts, {}))
    bot = Bot("123456:local-test-token")
    bot.session.make_request = AsyncMock(return_value=True)
    callback = render_art_detail(compatible, art_id).keyboard.inline_keyboard[1][0].callback_data
    await dispatcher.feed_raw_update(bot, callback_update(callback, actor=55, update_id=1))
    arts.equip_art.assert_awaited_once()
    assert arts.equip_art.await_args.args[1:3] == (2, art_id)
    screen = next(
        call.args[1]
        for call in reversed(bot.session.make_request.call_args_list)
        if isinstance(call.args[1], EditMessageText)
    )
    assert "<b>🧿 Artes</b>" in screen.text
    assert "🚫 <code>Vazio</code>\n🎯 <code>Disparo Preciso</code>" in screen.text

    incompatible = _arts_view(
        character_class="vigia",
        available_art_ids=(art_id,),
        weapon_incompatible_art_ids=(art_id,),
    )
    arts.reset_mock()
    arts.view.side_effect = [incompatible]
    bot.session.make_request.reset_mock()
    await dispatcher.feed_raw_update(bot, callback_update(callback, actor=55, update_id=2))
    arts.equip_art.assert_not_awaited()
    answer = next(
        call.args[1]
        for call in bot.session.make_request.call_args_list
        if isinstance(call.args[1], AnswerCallbackQuery)
    )
    assert answer.show_alert and "arma à distância" in answer.text


# --- Fluxos completos no Telegram (banco descartável) ------------------------------


def _bot(actor: int) -> Bot:
    bot = Bot("123456:local-test-token")
    ids = iter(range(5000, 5100))

    async def response(_bot, method, **_kwargs):
        if isinstance(method, (SendMessage, EditMessageText)):
            return TelegramMessage(
                message_id=getattr(method, "message_id", None) or next(ids),
                date=1,
                chat=Chat(id=actor, type="private"),
                from_user=User(id=123456, is_bot=True, first_name="Asterion"),
                text=method.text,
            )
        return True

    bot.session.make_request = AsyncMock(side_effect=response)
    return bot


@pytest.mark.asyncio
async def test_doctrines_seed_activate_for_free_and_apply_edits_of_the_active_one(database):
    actor, _ = await _seed_road(database, actor=893401)
    sessions = database[1]
    async with sessions.begin() as session:
        character = await session.scalar(select(Character).where(Character.telegram_id == actor))
        character.level = 15
        character.crowns = 0
    service = DoctrineService(sessions, "ocaso")
    dispatcher = Dispatcher(disable_fsm=True)
    dispatcher.include_router(doctrines_router(service, {}))
    bot = _bot(actor)
    update = iter(range(1, 200))

    async def tap(data):
        await dispatcher.feed_raw_update(
            bot, callback_update(data, actor=actor, update_id=next(update))
        )
        return _last_screen(bot)

    async def tap_label(screen, label):
        return await tap(_button(screen, label).callback_data)

    async def talents_of_character():
        async with sessions() as session:
            character = await session.scalar(
                select(Character).where(Character.telegram_id == actor)
            )
            return character.crowns, [
                row.talent_id
                for row in (
                    await session.scalars(
                        select(CharacterTalentChoice).where(
                            CharacterTalentChoice.character_id == character.id
                        )
                    )
                ).all()
            ]

    root = await tap("character:doctrines")
    assert "<b>🗂️ Doutrinas</b>" in root.text
    names = [item.name for item in (await service.view(actor)).doctrines]
    assert names == ["Doutrina I", "Doutrina II", "Doutrina III"]
    assert [label.split(" ", 1)[1] for label in _flat(root)[:3]] == names
    assert _labels(root)[-2:] == [["↩️ Retornar"], ["🏠 Menu Principal"]]

    # Doutrina II: edita os Talentos (inativa) e só então ativa — grátis, sem local.
    detail = await tap_label(root, next(label for label in _flat(root) if label.endswith(" II")))
    editor = await tap_label(detail, "✏️ Editar")
    # v1.92: o botão Talentos só aparece na página 3 do editor.
    page_three = await tap_label(await tap_label(editor, "▶️ Próxima"), "▶️ Próxima")
    talents = await tap_label(page_three, "🌳 Talentos")
    talents = await tap_label(talents, "✨ ⚙️ Aço Desperto")
    talents = await tap_label(talents, "✅ Ativar talento")
    assert "<b>Status</b> · <code>Adquirido</code>" in talents.text
    talents = await tap_label(talents, "↩️ Retornar")
    editor = await tap_label(talents, "↩️ Retornar")
    detail = await tap_label(editor, "↩️ Retornar")
    assert (await talents_of_character())[1] == []
    activated = await tap_label(detail, "✅ Ativar")
    assert "✅ <b>Status</b> · <code>Ativada</code>" in activated.text
    crowns, chosen = await talents_of_character()
    assert crowns == 0 and chosen == [_talent("Aço Desperto")]
    view = await service.view(actor)
    assert [item.is_active for item in view.doctrines] == [False, True, False]

    # Editar a Doutrina ativa vale já para o personagem e ela continua ativada.
    editor = await tap_label(activated, "✏️ Editar")
    # v1.92: o botão Talentos só aparece na página 3 do editor.
    page_three = await tap_label(await tap_label(editor, "▶️ Próxima"), "▶️ Próxima")
    talents = await tap_label(page_three, "🌳 Talentos")
    talents = await tap_label(talents, "✨ 🪨 Carne de Pedra")
    await tap_label(talents, "✅ Ativar talento")
    assert sorted((await talents_of_character())[1]) == sorted(
        [_talent("Aço Desperto"), _talent("Carne de Pedra")]
    )
    assert [item.is_active for item in (await service.view(actor)).doctrines] == [
        False,
        True,
        False,
    ]
    # Ativar outra Doutrina troca a ativa e a configuração do personagem.
    root = await tap("doc:r")
    other = await tap_label(root, "🚫 Doutrina I")
    await tap_label(other, "✅ Ativar")
    assert (await talents_of_character())[1] == []
    assert [item.is_active for item in (await service.view(actor)).doctrines] == [
        True,
        False,
        False,
    ]
    for call in bot.session.make_request.call_args_list:
        markup = getattr(call.args[1], "reply_markup", None)
        for row in getattr(markup, "inline_keyboard", None) or ():
            for button in row:
                assert len(button.callback_data.encode()) <= 64


@pytest.mark.asyncio
async def test_history_prompt_replaces_a_pending_doctrine_name_prompt(database):
    actor, _ = await _seed_road(database, actor=893402)
    sessions = database[1]
    doctrines = DoctrineService(sessions, "ocaso")
    surfaces = CharacterSurfacesService(sessions, "ocaso")
    view = await doctrines.view(actor)
    assert await doctrines.begin_name_input(actor, "create", 700, view.configuration_version)
    # O pedido mais recente vence: a História não fica presa ao pedido de nome.
    assert await surfaces.begin_history_input(actor, 0, 701)
    assert await surfaces.save_history_title(actor, 701, "Estrada") == "title_saved"
    assert await surfaces.save_history(actor, 701, "Uma estrada. " * 50) == "saved"
    assert await doctrines.begin_name_input(actor, "create", 702, view.configuration_version)
    mutation = await doctrines.save_name_reply(actor, 702, "Nova")
    assert mutation is not None and mutation.changed
    assert (await surfaces.profile(actor)).history == ("Uma estrada. " * 50).strip()


@pytest.mark.asyncio
async def test_feats_and_titles_reach_details_through_real_callbacks(database):
    actor, _ = await _seed_road(database, actor=893403)
    sessions = database[1]
    from asterion.infrastructure.db.models import Achievement

    async with sessions.begin() as session:
        character = await session.scalar(select(Character).where(Character.telegram_id == actor))
        session.add(
            Achievement(character_id=character.id, achievement_id="feat.tdo.cinzas_na_estrada")
        )
    dispatcher = Dispatcher(disable_fsm=True)
    dispatcher.include_router(
        character_surfaces_router(CharacterSurfacesService(sessions, "ocaso"), {})
    )
    bot = _bot(actor)
    await dispatcher.feed_raw_update(bot, callback_update("kb:a", actor=actor, update_id=1))
    root = _last_screen(bot)
    await dispatcher.feed_raw_update(
        bot, callback_update(_button(root, "🧭 Exploração").callback_data, actor=actor, update_id=2)
    )
    category = _last_screen(bot)
    assert "🧭 <b>Cinzas na Estrada</b>\n🔔 <code>Resgatável</code>" in category.text
    await dispatcher.feed_raw_update(bot, callback_update("kb:cm:0", actor=actor, update_id=20))
    waiting = _last_screen(bot)
    await dispatcher.feed_raw_update(
        bot,
        callback_update(
            _button(waiting, "🧭 Cinzas na Estrada").callback_data, actor=actor, update_id=21
        ),
    )
    claim = _button(_last_screen(bot), "✅ Concluir").callback_data
    await dispatcher.feed_raw_update(bot, callback_update(claim, actor=actor, update_id=22))
    assert "✅ <b>Status</b> · <code>Concluído</code>" in _last_screen(bot).text
    again = _button(root, "🧭 Exploração").callback_data
    await dispatcher.feed_raw_update(bot, callback_update(again, actor=actor, update_id=23))
    category = _last_screen(bot)
    assert "🧭 <b>Cinzas na Estrada</b>\n✅ <code>Concluído</code>" in category.text
    await dispatcher.feed_raw_update(
        bot,
        callback_update(
            _button(category, "🧭 Cinzas na Estrada").callback_data, actor=actor, update_id=3
        ),
    )
    detail = _last_screen(bot)
    assert "Raridade" not in detail.text
    assert "✅ <b>Status</b> · <code>Concluído</code>" in detail.text
    assert "✅ Equipar" not in _flat(detail)


def test_v15_resource_is_merged_into_description_and_stats_have_full_names():
    from asterion.bot.character_progression_ui import _merge_extra, stat_names

    merged = _merge_extra("🪄 Recurso · Gera Trama, ou consome uma Trama ativa: +10%")
    assert merged == (
        "Se já houver Trama ativa, a Arte a consome e recebe +10%; sem ela, a Arte gera Trama."
    )
    assert ":" not in merged
    assert stat_names("+2% CRIT e +3% PER") == "+2% Crítico e +3% Precisão"


def test_doctrine_talent_page_explains_empty_state_and_lists_acquired_heading():
    doctrine = _doctrine("Doutrina I")
    screen = render_talent_page(_collection(doctrine), doctrine, 0)
    assert "<i>Nenhum talento foi adquirido nesta Doutrina ainda." in screen.text
    assert "🌿 <b>Pontos de Talento</b> · <code>" in screen.text
    assert (
        "📜 <b>Talentos Adquiridos:</b>\n\n"
        "🚫 <code>Vazio</code>\n🚫 <code>Vazio</code>\n🚫 <code>Vazio</code>"
    ) in screen.text


async def test_deactivated_doctrine_stays_deactivated(database):
    # v1.92: desativar desmarca a Doutrina e o jogo não a marca de volta sozinho.
    actor, _ = await _seed_road(database, actor=893402)
    service = DoctrineService(database[1], "ocaso")
    await service.ensure_doctrines(actor)
    view = await service.view(actor)
    active = next(item for item in view.doctrines if item.is_active)
    await service.deactivate(actor, active.doctrine_id, active.revision, view.configuration_version)
    await service.ensure_doctrines(actor)
    view = await service.view(actor)
    assert not any(item.is_active for item in view.doctrines)


def test_shared_history_ends_with_the_author_signature():
    plain = ProfileView("Olev", 7, "sentinela", None, "Veio do sul.", 1)
    assert history_post_text(plain).endswith(
        "</blockquote>\n\n🛡️ <b>Olev</b>\n✨ <code>Nv. 7</code>"
    )
    legacy = replace(plain, legacy_level=2, guild_tag="CIN")
    post = history_post_text(legacy, max_visible=1024)
    assert post.endswith(
        "\n\n🛡️ <code>[CIN]</code> <b>Olev</b>\n🏛️ Legado II · <code>Nv. 7</code>"
    )
    long = replace(legacy, history="a" * 2000)
    assert "Legado II" in history_post_text(long, max_visible=1024)
