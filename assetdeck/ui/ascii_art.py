"""Gravura ASCII oficial (design/refs/ascii-art-01.svg) em tamanho de cabeçalho.

Um único recorte denso (6 linhas de `+ # ·`, faixa das ondas da arte oficial) é
pintado em três lugares: a faixa da barra superior, o cabeçalho de Configurações
e os cabeçalhos de diálogo. Nunca vai dentro de menu flutuante nem de QMessageBox.
"""

from __future__ import annotations

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QFont, QFontMetricsF, QPainter
from PySide6.QtWidgets import QLabel

from assetdeck.ui import theme

# Recorte da arte oficial, linhas 47 a 58 (232 colunas), sem espaço vazio; os
# três glifos (+ # ·) aparecem em cada quarto da largura. Barra superior usa as 6
# primeiras; a faixa de Configurações usa as 12.
ARTE_DENSA = (
    "#################################+++++++++++++++++++++++++++++++++++++++·················+###########++++##+####################+++++++++++++++++++++++++++++++++++++++++++++++·········++++++++++·····++++++++++···+++++++++···········",
    "##############################++++++++++++++++++++++++++++++++++++++++++··+···············+######++++++++++++######++++++++++++++++++++++++++++++++++++++++++++++++++++++·····++++·····++++++····++++++++++··········+++++··············",
    "####################+++++++++++++++++++++++++++++++++++++++++++++++++++++···+··············+##+++++++++++++++++++++++++++++++++++++++++++++++·········++++++++++++++++++++··············+···············································",
    "##############################+++++++++++++++++++++++++++++++++++++++++++++··++·············++++++++++++++++++++++++++++++++++++++···············++++++++++++++++++++++++++++++++++·····················································",
    "############################++++++++++++++++++++++++++++++++++++++++++++++++··+++············+++++++++++++++++++++++++++···················+++++++++++++++++++++++++++++++++++++++++++++················································",
    "#########################++++++++++++++++++++++++++++++++++++++++++++++++++++····+············++++++++++++++++++++·······++++++++++++++++++++++++++++++++++++++++++++++++++++++··++++++++++++···········································",
    "+######################++++++++++++++++++++++++++++++++++++++++++++++++++++++++····+···········+++++++++++++++++++++++++++++++++++++++++++++++++++++++++##+++++++++++++++++++++++++++++++++++++++·······································",
    "#+++##++++++#####+++++++++++++++++#+++++++++++++++++++++++++++++++++++++++++++++·····+·········+++++++++++++++++++++++++++++++++++++++++++++++++++#+++++++++++++++++++++###+++++++++++++++++++++++++····································",
    "++++++++++++++++++++++++##++##################++++++++++++++++++++++++++++++++++++··············++++++++++++++++++++++++++++++++++#++++++++++#++++#+++++##+++++###++++++++++##+++++++++++++++++++++++++·································",
    "··+++·····++++++++++#######+#####################+++++++++++++++++++++++++++++++++++··············++++++++++++++++·····+++++++###++++++++++#######++####+###++###++#++++++++++++++++++++++++++++++++++·+++······························",
    "++++···········++###################################+++++++++++++++++++++++++++++++++++············+++··+++++++·······+++++#+++++++++++++++++++#####################++##++++++++++++++++++++++++++++++++++++····························",
    "++···· ·····+++######################################++++++++++++++++++++++++++++++++++++++············++++++++·++···+++++++····++····++++###++++#######################+####++#+++++++++++++++++++++++++++++++·························",
)

_TAMANHO_FONTE_PX = 8
_RAIO_BLOCO = 6      # = radius_control do theme.py (cantos do bloco do título)
_ALTURA_CABECALHO = 52


def _cor_fg(alfa: float) -> QColor:
    """Token `ascii_fg` (claro/escuro) com o alfa pedido por quem pinta."""
    r, g, b, a = theme.current_colors()["ascii_fg"]
    cor = QColor(int(r), int(g), int(b))
    cor.setAlphaF(a * alfa)
    return cor


def desenhar_arte(pintor: QPainter, area: QRectF, alfa: float = 1.0, linhas: int = 6) -> None:
    """Pinta o recorte esticado na altura de `area` e repetido na horizontal.

    Cada repetição é espelhada na vertical para não formar um bloco idêntico
    que se repete (a largura de 1920 px pede mais de 4 repetições).
    """
    fonte = QFont(theme.MONO_FONT)
    fonte.setPixelSize(_TAMANHO_FONTE_PX)
    pintor.save()
    pintor.setClipRect(area)
    pintor.setFont(fonte)
    pintor.setPen(_cor_fg(alfa))
    passo = area.height() / linhas
    largura_char = QFontMetricsF(fonte).horizontalAdvance("+")
    colunas = int(area.width() / largura_char) + 1
    for i, linha in enumerate(ARTE_DENSA[:linhas]):
        repetida = ""
        k = 0
        while len(repetida) < colunas:
            repetida += linha if k % 2 == 0 else linha[::-1]
            k += 1
        pintor.drawText(
            QRectF(area.left(), area.top() + i * passo, area.width(), passo),
            int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter),
            repetida[:colunas],
        )
    pintor.restore()


class CabecalhoAscii(QLabel):
    """Título sobre um bloco sólido, com a gravura em volta (diálogos e Configurações).

    O bloco ($surface, cantos de controle) fica atrás do texto para que os glifos
    não passem por cima das letras. A gravura é mais fraca que na barra superior.
    """

    def __init__(self, texto: str = "") -> None:
        super().__init__(texto)
        self.setContentsMargins(8, 4, 8, 4)
        self.setMinimumHeight(_ALTURA_CABECALHO)

    def paintEvent(self, evento) -> None:
        pintor = QPainter(self)
        pintor.setRenderHint(QPainter.RenderHint.Antialiasing)
        desenhar_arte(pintor, QRectF(self.rect()), alfa=0.45)
        fm = self.fontMetrics()
        altura = fm.height() + 8
        bloco = QRectF(0, (self.height() - altura) / 2,
                       fm.horizontalAdvance(self.text()) + 16, altura)
        pintor.setPen(Qt.PenStyle.NoPen)
        pintor.setBrush(QColor(theme.current_colors()["surface"]))
        pintor.drawRoundedRect(bloco, _RAIO_BLOCO, _RAIO_BLOCO)
        pintor.end()
        super().paintEvent(evento)
