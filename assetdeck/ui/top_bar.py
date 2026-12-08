"""Barra superior de 36px com monograma e gravura ASCII azul (Redesign v2).

Pinta a faixa recortada de `ascii-art-01.svg` (viewBox y=430..502) em Qt
via `QPainter` + `QSvgRenderer` com cache por `(largura, altura, modo)`.
"""

from __future__ import annotations

import logging

from PySide6.QtCore import QRect, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QToolButton,
    QWidget,
)

from assetdeck.ui import icons, theme

log = logging.getLogger(__name__)

TOP_BAR_HEIGHT = 36
BRAND_CELL_WIDTH = 40
_ASCII_VIEWBOX = QRectF(0.0, 430.0, 2088.0, 72.0)


class TopBar(QFrame):
    """Faixa superior de 36px com monograma à esquerda e gravura ASCII azul."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("topBar")
        self.setFixedHeight(TOP_BAR_HEIGHT)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

        self._svg_renderer: QSvgRenderer | None = None
        self._ascii_cache_key: tuple[int, int, str] | None = None
        self._ascii_cache_pix: QPixmap | None = None

        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self.brand_cell = QFrame(self)
        self.brand_cell.setObjectName("brandCell")
        self.brand_cell.setFixedWidth(BRAND_CELL_WIDTH)
        self.brand_cell.setFixedHeight(TOP_BAR_HEIGHT - 1)
        self.brand_cell.setToolTip("AssetDeck")
        self.brand_cell.setAccessibleName("AssetDeck")

        brand_lay = QHBoxLayout(self.brand_cell)
        brand_lay.setContentsMargins(0, 0, 0, 0)
        brand_lay.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.brand_icon = QLabel(self.brand_cell)
        self.brand_icon.setObjectName("brandMonogram")
        self.brand_icon.setFixedSize(20, 20)
        self.brand_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        brand_lay.addWidget(self.brand_icon)

        self.strip_host = QWidget(self)
        self.strip_host.setObjectName("topBarStrip")
        self.strip_layout = QHBoxLayout(self.strip_host)
        self.strip_layout.setContentsMargins(8, 0, 10, 0)
        self.strip_layout.setSpacing(6)

        self.settings_btn = QToolButton(self.strip_host)
        self.settings_btn.setObjectName("topIconPill")
        self.settings_btn.setFixedSize(24, 24)
        self.settings_btn.setIconSize(QSize(13, 13))
        self.settings_btn.setToolTip(self.tr("Configurações (Ctrl+,)"))
        self.settings_btn.setAccessibleName(self.tr("Configurações"))

        root.addWidget(self.brand_cell)
        root.addWidget(self.strip_host, 1)

        self.refresh_theme()

    def populate_controls(
        self,
        rescan_btn: QWidget,
        progress: QWidget,
        library_switcher: QWidget,
        search_box: QWidget,
    ) -> None:
        """Organiza os controles existentes sobre a faixa ASCII."""
        while self.strip_layout.count():
            self.strip_layout.takeAt(0)

        self.strip_layout.addWidget(rescan_btn, 0, Qt.AlignmentFlag.AlignVCenter)
        self.strip_layout.addWidget(progress, 0, Qt.AlignmentFlag.AlignVCenter)
        self.strip_layout.addStretch(1)
        self.strip_layout.addWidget(library_switcher, 0, Qt.AlignmentFlag.AlignVCenter)
        self.strip_layout.addStretch(1)
        self.strip_layout.addWidget(search_box, 0, Qt.AlignmentFlag.AlignVCenter)
        self.strip_layout.addWidget(self.settings_btn, 0, Qt.AlignmentFlag.AlignVCenter)

    def refresh_theme(self) -> None:
        pal = theme.current_colors()
        self.brand_icon.setPixmap(icons.pixmap("brand", pal["title"], 20))
        self.settings_btn.setIcon(icons.icon("settings", pal["text"], 13))
        self._ascii_cache_key = None
        self._ascii_cache_pix = None
        self.update()

    def _ensure_renderer(self) -> QSvgRenderer | None:
        if self._svg_renderer is None:
            svg_path = theme.ASCII_ART_SVG
            if not svg_path.is_file():
                log.error("Arte ASCII não encontrada em %s", svg_path)
                return None
            renderer = QSvgRenderer(str(svg_path), self)
            if not renderer.isValid():
                log.error("SVG inválido para barra superior: %s", svg_path)
                return None
            renderer.setViewBox(_ASCII_VIEWBOX)
            self._svg_renderer = renderer
        return self._svg_renderer

    def _ascii_pixmap(self, width: int, height: int) -> QPixmap | None:
        if width <= 0 or height <= 0:
            return None
        pal = theme.current_colors()
        color = pal["ascii_fg"]
        key = (width, height, color)
        if self._ascii_cache_key == key and self._ascii_cache_pix is not None:
            return self._ascii_cache_pix

        renderer = self._ensure_renderer()
        if renderer is None:
            return None

        pix = QPixmap(width, height)
        pix.fill(Qt.GlobalColor.transparent)
        p = QPainter(pix)
        # preserveAspectRatio="xMidYMid slice"
        vb_w = _ASCII_VIEWBOX.width()
        vb_h = _ASCII_VIEWBOX.height()
        scale = max(width / vb_w, height / vb_h)
        draw_w = vb_w * scale
        draw_h = vb_h * scale
        dx = (width - draw_w) / 2.0
        dy = (height - draw_h) / 2.0
        renderer.render(p, QRectF(dx, dy, draw_w, draw_h))
        p.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceIn)
        p.fillRect(pix.rect(), QColor(color))
        p.end()

        self._ascii_cache_key = key
        self._ascii_cache_pix = pix
        return pix

    def paintEvent(self, event) -> None:  # noqa: N802
        super().paintEvent(event)
        strip_w = self.width() - BRAND_CELL_WIDTH
        strip_h = self.height() - 1
        pix = self._ascii_pixmap(strip_w, strip_h)
        if pix is None:
            return
        painter = QPainter(self)
        mode = theme.current_variant().mode
        painter.setOpacity(0.62 if mode == "claro" else 0.40)
        painter.drawPixmap(QRect(BRAND_CELL_WIDTH, 0, strip_w, strip_h), pix)
        painter.end()
