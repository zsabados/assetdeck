"""Colunas da grade ocupam a largura toda (pedido do Rafael, mockup v2).

Antes, com a largura livre sobrando, a célula ficava no tamanho nominal e
sobrava uma faixa vazia à direita. A célula agora estica para fechar a
largura, e o slider de tamanho continua valendo.
"""

from PySide6.QtGui import QStandardItem, QStandardItemModel

from assetdeck.ui import asset_grid


def _grade(qapp, largura: int, itens: int = 20):
    view = asset_grid.AssetGridView()
    modelo = QStandardItemModel()
    for i in range(itens):
        modelo.appendRow(QStandardItem(f"asset {i}"))
    view.setModel(modelo)
    view.resize(largura, 600)
    view.show()
    qapp.processEvents()
    return view, modelo


def _borda_direita(view, modelo) -> int:
    return max(view.visualRect(modelo.index(i, 0)).right() for i in range(modelo.rowCount()))


def _colunas(view, modelo) -> int:
    y0 = view.visualRect(modelo.index(0, 0)).y()
    return sum(1 for i in range(modelo.rowCount()) if view.visualRect(modelo.index(i, 0)).y() == y0)


def _sobra_a_direita(view, modelo) -> int:
    """Espaço entre a última coluna e a borda. Com o passo esticado, ele é
    menor que a folga entre duas colunas (passo menos card)."""
    return view.viewport().width() - _borda_direita(view, modelo)


def _folga(view) -> int:
    return view.gridSize().width() - view._cell_nominal.width()


def test_colunas_fecham_a_largura_livre(qapp):
    view, modelo = _grade(qapp, 1000)
    assert 0 <= _sobra_a_direita(view, modelo) < _folga(view)


def test_slider_muda_colunas_e_continua_enchendo(qapp):
    view, modelo = _grade(qapp, 1000)
    antes = _colunas(view, modelo)

    view.set_icon_size(240)
    qapp.processEvents()

    assert _colunas(view, modelo) < antes
    assert 0 <= _sobra_a_direita(view, modelo) < _folga(view)
