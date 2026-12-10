"""Árvore da lateral com linhas-guia de 1 px (mockup v4).

Porta só o desenho dos ramos de `sidebar_tree.py` (commit 283c2a3, redesign/v2):
as linhas-guia e a seta de expandir. A linha de cada item continua sendo
pintada pelo Qt, com o QSS (`QTreeWidget#folderTree::item`). O viewport não
pinta fundo, porque o branco de paleta era o retângulo que aparecia à esquerda
dos itens sobre a lateral #FAFAFA.
"""

from __future__ import annotations

from PySide6.QtCore import QModelIndex, QRect, Qt
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QTreeWidget

from assetdeck.ui import icons, theme

_INDENT = 14   # largura de um nível, em px
_SETA = 10     # lado da seta de expandir/recolher


class GuideTreeWidget(QTreeWidget):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setIndentation(_INDENT)
        self.viewport().setAutoFillBackground(False)
        self.setRootIsDecorated(True)  # sem isto, o Qt não pinta a faixa do ramo nos itens de topo

    def drawBranches(self, painter: QPainter, rect: QRect, index: QModelIndex) -> None:  # noqa: N802
        if rect.width() <= 0 or rect.height() <= 0:
            return
        pal = theme.current_colors()
        model = self.model()
        selecionado = self.selectionModel() is not None and self.selectionModel().isSelected(index)

        # Cadeia de ancestrais do topo até o item.
        cadeia = []
        atual = index
        while atual.isValid():
            cadeia.append(atual)
            atual = atual.parent()
        cadeia.reverse()
        profundidade = len(cadeia) - 1

        painter.save()
        # Apaga o realce do item (a faixa de ramo herda a seleção azul) com o fundo da lateral.
        painter.fillRect(rect, QColor(pal["bg_subtle"]))
        cor = QColor(pal["on_accent"] if selecionado else pal["border_frame"])
        if selecionado:
            cor.setAlpha(90)
        painter.setPen(QPen(cor, 1))
        cy = rect.center().y()
        for nivel in range(profundidade):
            ancestral = cadeia[nivel + 1]
            ultimo = ancestral.row() >= model.rowCount(ancestral.parent()) - 1
            cx = rect.left() + nivel * _INDENT + _INDENT // 2
            if nivel < profundidade - 1:
                if not ultimo:
                    painter.drawLine(cx, rect.top(), cx, rect.bottom())
            else:
                painter.drawLine(cx, rect.top(), cx, cy if ultimo else rect.bottom())
                painter.drawLine(cx, cy, rect.left() + (nivel + 1) * _INDENT - 2, cy)

        if model.hasChildren(index):
            nome = "chevron-down" if self.isExpanded(index) else "chevron-right"
            cor_seta = pal["text_muted"]  # a faixa do ramo fica no fundo da lateral, mesmo com o item ativo
            pix = icons.pixmap(nome, cor_seta, _SETA)
            px = rect.left() + profundidade * _INDENT + (_INDENT - _SETA) // 2
            py = rect.y() + (rect.height() - _SETA) // 2
            painter.drawPixmap(px, py, _SETA, _SETA, pix)
        painter.restore()
