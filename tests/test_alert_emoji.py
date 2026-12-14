from asterion.bot.alert_emoji import ALERT_EMOJI, with_alert_emoji


def test_alert_gets_emoji_unless_it_already_starts_with_one():
    assert with_alert_emoji("Libere espaço no Inventário primeiro.") == (
        f"{ALERT_EMOJI} Libere espaço no Inventário primeiro."
    )
    assert with_alert_emoji("⚠️ Requer a Proficiência desta armadura.") == (
        "⚠️ Requer a Proficiência desta armadura."
    )
    locked = "🔒 Bloqueada pela Principal (2H)"
    assert with_alert_emoji(locked) == locked
    assert with_alert_emoji("") == ""
