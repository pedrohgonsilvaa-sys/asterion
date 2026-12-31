"""O botão de Arte usa índice: a ordem não pode mudar quando o combate é relido do banco."""

from types import SimpleNamespace

from asterion.bot import combat_ui


def test_indice_da_arte_nao_depende_da_ordem_do_dicionario(monkeypatch):
    equipped = ("class_art.vigia.tiro_calculado", "class_art.vigia.marca_da_presa")
    ids = []
    for order in (equipped, equipped[::-1]):
        monkeypatch.setattr(combat_ui, "allowed_actions", lambda *_, o=order: (*o, "defend"))
        monkeypatch.setattr(
            combat_ui, "player_actions_for", lambda *_, o=order: dict.fromkeys(o, object())
        )
        monkeypatch.setattr(combat_ui, "action_target_ids", lambda *_, **__: ("x",))
        ids.append(combat_ui.class_trial_action_ids(SimpleNamespace(), actor_key="player"))

    assert ids[0] == ids[1]
