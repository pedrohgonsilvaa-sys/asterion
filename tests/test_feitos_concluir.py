"""Feitos concluídos à mão, textos de Cosméticos e Ofícios pelo menu Personagem."""

from asterion.application.character_surfaces import AchievementView, KnowledgeView
from asterion.application.cosmetic_catalog import COSMETICS
from asterion.application.knowledge_catalog import ACHIEVEMENTS
from asterion.bot.achievement_notice import render_notice
from asterion.bot.achievement_notice_texts import NOTICE_LORE
from asterion.bot.character_surfaces_ui import (
    render_achievement_claims,
    render_achievement_detail,
    render_achievement_root,
)
from asterion.bot.flagelo_handlers import CAPTION_LIMIT, visible_length


def _view(claimable: bool) -> KnowledgeView:
    entry = ACHIEVEMENTS[0]
    feat = AchievementView(
        entry.achievement_id,
        entry.name,
        entry.category,
        entry.description,
        entry.reward,
        None,
        True,
        claimable,
    )
    return KnowledgeView(
        character_class="vigia",
        codex_entries=(),
        bestiary=(),
        achievements=(feat,),
        known_locations=frozenset(),
    )


def _callbacks(screen) -> list[str]:
    return [button.callback_data for row in screen.keyboard.inline_keyboard for button in row]


def test_feito_a_concluir_aparece_na_lista_e_tem_botao_concluir() -> None:
    view = _view(True)
    assert "kb:cm:0" in _callbacks(render_achievement_root(view))
    assert "kb:ae:0" in _callbacks(render_achievement_claims(view))
    detail = render_achievement_detail(view, ACHIEVEMENTS[0].achievement_id)
    assert "kb:cl:0" in _callbacks(detail)
    assert "<code>Resgatável</code>" in detail.text


def test_feito_concluido_nao_tem_o_que_concluir() -> None:
    view = _view(False)
    assert "kb:cm:0" not in _callbacks(render_achievement_root(view))
    assert "kb:cl:0" not in _callbacks(
        render_achievement_detail(view, ACHIEVEMENTS[0].achievement_id)
    )


def test_tela_concluida_troca_a_descricao() -> None:
    screen = render_achievement_detail(_view(False), ACHIEVEMENTS[0].achievement_id)
    assert "A estrada reconheceu o que você fez." in screen.text
    assert "✅ <b>Status</b> · <code>Concluído</code>" in screen.text


def test_aviso_do_grupo_tem_narracao_nome_nivel_e_premio() -> None:
    text = render_notice(
        "Fulano <x>",
        "feat.tdo.a_ultima_guarda",
        character_class="vigia",
        guild_tag="ASH",
        level=42,
    )
    assert "desbloqueou" not in text
    assert "🏹 <b>[ASH] Fulano &lt;x&gt;</b>\n✨ <code>Nv. 42</code>" in text
    assert "🎖️ <b>Título</b> · <code>Vigia das Cinzas</code>" in text
    assert "<b>Raridade</b>" in text


def test_aviso_com_legado_e_narracao_para_todo_feito_anunciado() -> None:
    text = render_notice("Fulano", "feat.tdo.a_ultima_guarda", level=12, legacy_level=2)
    assert "🏛️ <code>Legado II · Nv. 12</code>" in text
    visible = {item.achievement_id for item in ACHIEVEMENTS if item.player_facing}
    announced = visible & {item.achievement_id for item in COSMETICS}
    assert announced <= set(NOTICE_LORE)
    assert max(len(lore) for lore in NOTICE_LORE.values()) < 600


def test_aviso_conta_o_premio_e_cabe_na_legenda_da_foto() -> None:
    text = render_notice("Fulano", "feat.nareth.andarilho_de_nareth")
    assert text.index("Nv. 1") < text.index("Nas Planícies de Nareth, os marcos")
    for achievement_id in NOTICE_LORE:
        worst = render_notice(
            "M" * 16, achievement_id, guild_tag="ABCDE", level=60, legacy_level=5
        )
        assert visible_length(worst) <= CAPTION_LIMIT, achievement_id
