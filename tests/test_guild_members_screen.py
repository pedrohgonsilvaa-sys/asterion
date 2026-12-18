"""Tela Membros: cargos, botões por cargo e avisos (popups) das ações proibidas."""

from asterion.application.guilds import GuildMemberView, GuildView
from asterion.bot.guilds_ui import DENY_MESSAGES, coins, render_members
from asterion.domain.guilds import GuildRole, Recruitment
from tests.test_guilds_telegram import _uid


def _member(role, name, klass="tecelao", level=60, legacy=0):
    return GuildMemberView(
        character_id=_uid(),
        name=name,
        level=level,
        character_class=klass,
        role=role,
        joined_at=None,
        legacy_level=legacy,
    )


def _guild(viewer_index):
    members = (
        _member(GuildRole.MEMBER, "Cedar", "vigia", 12),
        _member(GuildRole.LEADER, "Malethra", legacy=1),
        _member(GuildRole.OFFICER, "Bravo", "errante", 30),
    )
    viewer = members[viewer_index]
    return GuildView(
        guild_id=_uid(),
        name="Rosas",
        tag="ROS",
        recruitment=Recruitment.OPEN,
        revision=0,
        member_count=3,
        capacity=5,
        over_cap=False,
        viewer_character_id=viewer.character_id,
        viewer_role=viewer.role,
        members=members,
    )


def _rows(screen):
    return [[(b.text, b.callback_data) for b in row] for row in screen.keyboard.inline_keyboard]


def test_members_are_listed_leader_first_with_tag_class_and_legacy():
    text = render_members(_guild(1)).text
    assert text.index("Malethra") < text.index("Bravo") < text.index("Cedar")
    assert "#1 👑 <b>[ROS] Malethra</b> · <code>Líder</code>" in text
    assert "🪄 <b>Tecelão</b> · <code>Nv. 60</code>\n🏛️ <b>Legado I</b>" in text
    assert "#2 🎖️ <b>[ROS] Bravo</b> · <code>Vice Líder</code>" in text
    assert "#3 👤 <b>[ROS] Cedar</b> · <code>Membro</code>" in text
    assert text.count("🏛️") == 1  # só quem tem Legado


def test_leader_unlocks_everything_but_cannot_touch_the_leader_row():
    rows = _rows(render_members(_guild(1)))
    leader_row, vice_row, member_row = rows[0], rows[1], rows[2]
    assert [t for t, _ in leader_row] == ["#1 👑", "⬇️", "🚪"]
    assert all(data == "guild:deny:l" for _, data in leader_row)
    assert [d.split(":")[1] for _, d in vice_row] == ["lead", "dem", "kick"]
    assert [d.split(":")[1] for _, d in member_row] == ["lead", "pro", "kick"]
    assert [t for t, _ in member_row] == ["#3 👤", "⬆️", "🚪"]
    assert "Líder não pode ser rebaixado nem expulso" in DENY_MESSAGES["l"]


def test_vice_leader_only_kicks_plain_members():
    rows = _rows(render_members(_guild(2)))
    leader_row, own_row, member_row = rows[0], rows[1], rows[2]
    assert all(d.startswith("guild:deny:") for _, d in leader_row)
    assert all(d == "guild:deny:s" for _, d in own_row)
    assert [d.split(":")[1] for _, d in member_row] == ["deny", "deny", "kick"]
    assert member_row[0][1] == "guild:deny:o" and member_row[2][1].startswith("guild:kick:")


def test_plain_member_sees_no_management_buttons():
    rows = _rows(render_members(_guild(0)))
    assert rows == [[("🚪 Sair", rows[0][0][1])], [("↩️ Retornar", rows[1][0][1])]]
    assert rows[0][0][1].startswith("guild:leave:")


def test_crowns_use_singular_for_one():
    assert coins(1) == "1 Coroa"
    assert coins(0) == "0 Coroas"
    assert coins(1_500) == "1.500 Coroas"
