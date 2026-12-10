"""Faixa de ASCII da barra superior (mockup v4, ref 03).

Ocupa da marca (canto esquerdo) até a borda direita da barra, ATRÁS dos
controles da direita (`lower()`): as pílulas têm fundo quase opaco e cobrem a
gravura. Não entra em layout nenhum, então não muda a largura mínima da janela.
`WA_TransparentForMouseEvents` a deixa invisível para o mouse. Some sozinha
quando sobra pouco espaço.
"""

from __future__ import annotations

from PySide6.QtCore import QEvent, QObject, QRectF, Qt, QTimer
from PySide6.QtGui import QPainter
from PySide6.QtWidgets import QMenuBar, QWidget

from assetdeck.ui.ascii_art import desenhar_arte

_MIN_LARGURA = 80    # abaixo disso a faixa só atrapalha: esconde


class AsciiStrip(QWidget):
    """Gravura de 6 linhas posicionada à mão sobre a barra de menus."""

    def __init__(self, barra: QMenuBar, marca: QWidget) -> None:
        super().__init__(barra)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self._barra = barra
        self._marca = marca
        self._filtro = _Reposiciona(self)
        barra.installEventFilter(self._filtro)
        self._reposicionar()
        self.lower()

    def paintEvent(self, evento) -> None:
        pintor = QPainter(self)
        desenhar_arte(pintor, QRectF(self.rect()))
        pintor.end()

    def _reposicionar(self) -> None:
        esquerda = self._marca.width()  # marca tem largura fixa (41 px)
        largura = self._barra.width() - esquerda
        if largura < _MIN_LARGURA:
            self.hide()
            return
        self.setGeometry(esquerda, 0, largura, self._barra.height())
        self.show()
        self.lower()


class _Reposiciona(QObject):
    def __init__(self, faixa: AsciiStrip) -> None:
        super().__init__(faixa)
        self._faixa = faixa

    def eventFilter(self, obj, evento) -> bool:
        if evento.type() in (QEvent.Type.Resize, QEvent.Type.Show):
            # Adiado: o QMenuBar só posiciona os cantos depois do próprio resize.
            # Com a faixa como contexto, o Qt descarta o disparo se ela já foi destruída.
            QTimer.singleShot(0, self._faixa, self._faixa._reposicionar)
        return False
