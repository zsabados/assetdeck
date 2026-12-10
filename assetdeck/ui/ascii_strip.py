"""Faixa decorativa de ASCII no meio da barra superior (mockup v4).

Fica sobre a barra de menus, entre a marca (canto esquerdo) e o seletor de
biblioteca (canto direito). Não entra em layout nenhum: por isso não muda a
largura mínima da janela, e `WA_TransparentForMouseEvents` a deixa invisível
para o mouse. Some sozinha quando não há espaço livre suficiente.
"""

from __future__ import annotations

from PySide6.QtCore import QEvent, QObject, Qt, QTimer
from PySide6.QtWidgets import QLabel, QMenuBar, QWidget

_CARACTERES = " .:-=+*#"
_LINHAS = 3
_COLUNAS = 150
_FOLGA = 24          # respiro entre a faixa e os cantos
_MIN_LARGURA = 80    # abaixo disso a faixa só atrapalha: esconde


def _gravura() -> str:
    """Padrão de ondas em ASCII, determinístico (mesma fórmula do mockup)."""
    import math

    linhas = []
    for y in range(_LINHAS):
        s = ""
        for x in range(_COLUNAS):
            v = (math.sin(x / 9 + y) + math.cos(x / 23 - y * 1.7) + 2) * 1.9
            s += _CARACTERES[min(len(_CARACTERES) - 1, max(0, int(v)))]
        linhas.append(s)
    return "\n".join(linhas)


class AsciiStrip(QLabel):
    """Faixa de ASCII posicionada à mão sobre a barra de menus."""

    def __init__(self, barra: QMenuBar, marca: QWidget, contexto: QWidget) -> None:
        super().__init__(barra)
        self.setObjectName("asciiStrip")
        self.setText(_gravura())
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, False)
        self._barra = barra
        self._marca = marca
        self._contexto = contexto
        self._filtro = _Reposiciona(self)
        barra.installEventFilter(self._filtro)
        self.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        self._reposicionar()

    def _reposicionar(self) -> None:
        esquerda = self._marca.geometry().right() + _FOLGA
        direita = self._contexto.geometry().left() - _FOLGA
        largura = direita - esquerda
        if largura < _MIN_LARGURA:
            self.hide()
            return
        self.setGeometry(esquerda, 0, largura, self._barra.height())
        self.show()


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
