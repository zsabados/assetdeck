"""Gravura ASCII oficial (design/refs/ascii-art-01.svg) em tamanho de cabeçalho.

Um único recorte denso (6 linhas de `+ # ·`) é pintado em três lugares: a faixa
da barra superior (6 linhas), o cabeçalho de Configurações e os cabeçalhos de
diálogo (3 linhas). Nunca vai dentro de menu flutuante nem de QMessageBox.
"""

from __future__ import annotations

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QFont, QFontMetricsF, QPainter
from PySide6.QtWidgets import QLabel

from assetdeck.ui import theme

ARTE_DENSA = (
    "###############################################+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++",
    "#####################################################+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++",
    "############################################################++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++",
    "##################################################################++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++",
    "########################################################################++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++",
    "############################################################################++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++###@##",
)

_TAMANHO_FONTE_PX = 8


def desenhar_arte(pintor: QPainter, area: QRectF, linhas: int = len(ARTE_DENSA)) -> None:
    """Pinta as primeiras `linhas` do recorte, esticado na altura de `area`.

    A cor vem do token `ascii_fg` do tema (claro e escuro). A arte é repetida na
    horizontal quando a área é mais larga que o recorte.
    """
    fonte = QFont(theme.MONO_FONT)
    fonte.setPixelSize(_TAMANHO_FONTE_PX)
    fg = theme.current_colors()["ascii_fg"]
    pintor.save()
    pintor.setClipRect(area)
    pintor.setFont(fonte)
    pintor.setPen(QColor(*_rgba(fg)))
    passo = area.height() / linhas
    largura_char = QFontMetricsF(fonte).horizontalAdvance("+")
    colunas = int(area.width() / largura_char) + 1
    for i, linha in enumerate(ARTE_DENSA[:linhas]):
        texto = (linha * (colunas // len(linha) + 1))[:colunas]
        pintor.drawText(
            QRectF(area.left(), area.top() + i * passo, area.width(), passo),
            int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter),
            texto,
        )
    pintor.restore()


def _rgba(cor) -> tuple[int, int, int, int]:
    """Aceita a tupla (r, g, b, alfa 0..1) da paleta e devolve inteiros 0..255."""
    r, g, b, a = cor
    return int(r), int(g), int(b), int(round(a * 255))


class CabecalhoAscii(QLabel):
    """Texto de cabeçalho com a gravura de 3 linhas atrás (diálogos e Configurações)."""

    def __init__(self, texto: str = "") -> None:
        super().__init__(texto)
        # 3 linhas de 8 px precisam de altura: abaixo disso as linhas se sobrepõem ao texto.
        self.setMinimumHeight(30)

    def paintEvent(self, evento) -> None:
        pintor = QPainter(self)
        desenhar_arte(pintor, QRectF(self.rect()), linhas=3)
        pintor.end()
        super().paintEvent(evento)
