"""Barra de status com recado passageiro e estado em andamento.

Recado comum some em `TEMPO_RECADO_MS`. Estado que ainda vale (checagem da
biblioteca, varredura, geração de capas) é mostrado com `timeout=0`: fica até
ser trocado ou limpo com `clearMessage()`. Se um recado passageiro cobrir o
estado, o estado volta quando o recado some.
"""

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QStatusBar

TEMPO_RECADO_MS = 4000


class BarraDeStatus(QStatusBar):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._estado = ""
        self._fim = QTimer(self)
        self._fim.setSingleShot(True)
        self._fim.timeout.connect(self._volta_ao_estado)

    def showMessage(self, texto: str, timeout: int = TEMPO_RECADO_MS) -> None:  # noqa: N802
        # O tempo é controlado aqui, não pelo Qt: o Qt apagaria o estado junto.
        self._fim.stop()
        super().showMessage(texto, 0)
        if timeout == 0:
            self._estado = texto
        else:
            self._fim.start(timeout)

    def clearMessage(self) -> None:  # noqa: N802
        self._fim.stop()
        self._estado = ""
        super().clearMessage()

    def _volta_ao_estado(self) -> None:
        if self._estado:
            super().showMessage(self._estado, 0)
        else:
            super().clearMessage()
