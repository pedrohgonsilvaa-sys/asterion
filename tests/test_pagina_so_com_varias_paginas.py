"""A linha "📄 Página · X/Y" some quando há só uma página e volta com 2 ou mais."""

from asterion.bot.inventory_ui import page_line
from asterion.bot.npc_shop_ui import _page_line as npc_page_line
from asterion.bot.pvp_ui import _page_line as pvp_page_line


def test_uma_pagina_nao_mostra_a_linha_de_pagina() -> None:
    assert page_line(0, 1) == []
    assert pvp_page_line(1, 1) is None
    assert npc_page_line(0, 1) is None


def test_duas_ou_mais_paginas_mostram_a_linha_de_pagina() -> None:
    assert page_line(0, 2) == ["📄 <b>Página</b> · <code>1/2</code>"]
    assert pvp_page_line(2, 3) == "📄 <b>Página</b> · <code>2/3</code>"
    assert "1/2" in npc_page_line(0, 2)
