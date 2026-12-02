



def test_p1_metadata_constraints_match_models():
    from asterion.infrastructure.db.models import Character as C
    from asterion.infrastructure.db.models import CodexEntry
    from asterion.infrastructure.db.models import Quest as Q

    assert any(getattr(x, "name", None) == "ck_character_crowns" for x in C.__table__.constraints)
    assert any(
        getattr(x, "name", None) == "ck_quest_state_version" for x in Q.__table__.constraints
    )
    assert any(
        getattr(x, "name", None) == "uq_character_codex" for x in CodexEntry.__table__.constraints
    )


