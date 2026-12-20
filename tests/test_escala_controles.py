"""Escala de medidas da interface (theme.ALTURA_CONTROLE, ALTURA_PILULA, ALTURA_FAIXA_TOPO).

Trava a hierarquia da tela: botões de conteúdo na altura de controle, a faixa das
Configurações com a mesma medida da barra superior, e as pontas do grupo de tipos
com a borda por dentro (senão o hover apaga o contorno).
"""

from PySide6.QtWidgets import QWidget

from assetdeck.ui import theme
from assetdeck.ui.category_bar import CategoryBar
from assetdeck.ui.settings_window import _FaixaConfiguracoes


def test_faixa_das_configuracoes_usa_a_medida_da_barra(qapp):
    faixa = _FaixaConfiguracoes("Configurações")
    bloco = faixa.findChild(QWidget, "cfgBloco")
    assert faixa.height() == theme.ALTURA_FAIXA_TOPO
    assert bloco.height() == theme.ALTURA_PILULA


def test_grupo_de_tipos_mantem_a_borda_por_dentro(qapp):
    grupo = CategoryBar()
    margens = grupo.layout().contentsMargins()
    assert (margens.left(), margens.top(), margens.right(), margens.bottom()) == (1, 1, 1, 1)
    botoes = list(grupo.buttons.values())
    assert botoes[0].property("posicao") == "primeiro"
    assert botoes[-1].property("posicao") == "ultimo"
    assert all(b.property("posicao") in ("", None) for b in botoes[1:-1])
    assert all(b.height() == 30 for b in botoes)
