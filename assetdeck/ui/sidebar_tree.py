"""Base compartilhada para árvores e listas do Navegador (Redesign v2).

Desenha linhas-guia de 1px, barra azul cheia de ponta a ponta no item ativo,
contadores tabulares em JetBrains Mono à direita e elimina as faixas escuras
dos ramos no modo escuro sem usar `setStyleSheet`.
"""

from __future__ import annotations

from PySide6.QtCore import QModelIndex, QRect, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QFontMetrics, QIcon, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import (
    QListWidget,
    QStyle,
    QStyledItemDelegate,
    QTreeWidget,
)

from assetdeck.ui import icons, theme

COUNT_ROLE = Qt.ItemDataRole.UserRole + 10
ICON_NAME_ROLE = Qt.ItemDataRole.UserRole + 11
SYNTHETIC_ROLE = Qt.ItemDataRole.UserRole + 12

_ROW_HEIGHT = 24
_INDENT = 14
_ROW_RADIUS = 5.0


class SidebarItemDelegate(QStyledItemDelegate):
    """Pinta ícone, rótulo e contador mono à direita para itens da lateral."""

    def __init__(self, parent=None, *, paint_row_bg: bool = False) -> None:
        super().__init__(parent)
        self._paint_row_bg = paint_row_bg
        self._font_normal = theme.sans_font(12, weight=400)
        self._font_selected = theme.sans_font(12, weight=500)
        self._font_mono = theme.mono_font(10, bold=False)
        self._fm_normal = QFontMetrics(self._font_normal)
        self._fm_mono = QFontMetrics(self._font_mono)
        self.refresh_theme()

    def refresh_theme(self) -> None:
        pal = theme.current_colors()
        self._col_bg_selected = QColor(pal["accent"])
        self._col_bg_hover = QColor(pal["surface_raised"])
        self._pen_text = QPen(QColor(pal["text"]))
        self._pen_muted = QPen(QColor(pal["text_muted"]))
        self._pen_selected = QPen(QColor(pal["on_accent"]))
        self._color_icon = pal["text_secondary"]
        self._color_icon_muted = pal["text_muted"]
        self._color_icon_selected = pal["on_accent"]

    def sizeHint(self, option, index) -> QSize:  # noqa: N802
        base = super().sizeHint(option, index)
        return QSize(base.width(), _ROW_HEIGHT)

    def paint(self, painter: QPainter, option, index) -> None:  # noqa: N802
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        view = self.parent()
        selected = bool(option.state & QStyle.StateFlag.State_Selected)
        if not selected and view is not None and view.selectionModel() is not None:
            selected = view.selectionModel().isSelected(index)
        hovered = bool(option.state & QStyle.StateFlag.State_MouseOver)
        if not hovered and view is not None and hasattr(view, "_hover_index"):
            hovered = view._hover_index == index

        count_val = index.data(COUNT_ROLE)
        count_text = str(count_val) if count_val is not None else ""
        is_zero = count_val == 0
        is_synthetic = bool(index.data(SYNTHETIC_ROLE))
        accent_active = selected and not is_synthetic

        if self._paint_row_bg and (accent_active or hovered):
            bg_rect = QRectF(option.rect.adjusted(2, 1, -2, -1))
            painter.setPen(Qt.PenStyle.NoPen)
            if accent_active:
                painter.setBrush(self._col_bg_selected)
            else:
                painter.setBrush(self._col_bg_hover)
            painter.drawRoundedRect(bg_rect, _ROW_RADIUS, _ROW_RADIUS)

        rect = option.rect.adjusted(4, 0, -6, 0)
        x = rect.x()

        # Ícone (monocromático recolorido ou ícone próprio colorido de tag)
        icon_name = index.data(ICON_NAME_ROLE)
        deco = index.data(Qt.ItemDataRole.DecorationRole)
        icon_pix = None
        if icon_name:
            ic_color = (
                self._color_icon_selected
                if accent_active
                else (self._color_icon_muted if (is_zero or is_synthetic) else self._color_icon)
            )
            icon_pix = icons.pixmap(icon_name, ic_color, 13)
        elif isinstance(deco, QIcon) and not deco.isNull():
            icon_pix = deco.pixmap(QSize(13, 13))

        if icon_pix is not None and not icon_pix.isNull():
            iy = rect.y() + (rect.height() - 13) // 2
            painter.drawPixmap(x, iy, 13, 13, icon_pix)
            x += 18

        # Contador mono alinhado à direita
        right_limit = rect.right()
        if count_text:
            cw = self._fm_mono.horizontalAdvance(count_text)
            c_rect = QRect(rect.right() - cw, rect.y(), cw, rect.height())
            painter.setFont(self._font_mono)
            painter.setPen(self._pen_selected if accent_active else self._pen_muted)
            painter.drawText(c_rect, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, count_text)
            right_limit = c_rect.left() - 6

        # Rótulo principal
        label = index.data(Qt.ItemDataRole.DisplayRole) or ""
        avail_w = max(12, right_limit - x)
        text_rect = QRect(x, rect.y(), avail_w, rect.height())
        painter.setFont(self._font_selected if accent_active else self._font_normal)
        if accent_active:
            painter.setPen(self._pen_selected)
        elif is_zero or is_synthetic:
            painter.setPen(self._pen_muted)
        else:
            painter.setPen(self._pen_text)
        elided = self._fm_normal.elidedText(label, Qt.TextElideMode.ElideRight, avail_w)
        painter.drawText(text_rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, elided)

        painter.restore()


class NavegadorTreeWidget(QTreeWidget):
    """QTreeWidget com linhas-guia de 1px e barra azul cheia de ponta a ponta."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setIndentation(_INDENT)
        self.setUniformRowHeights(True)
        self.setIconSize(QSize(16, 16))
        self.setMouseTracking(True)
        self.setRootIsDecorated(True)
        self._hover_index = QModelIndex()
        self._delegate = SidebarItemDelegate(self, paint_row_bg=False)
        self.setItemDelegate(self._delegate)
        self.refresh_theme()

    def refresh_theme(self) -> None:
        self._delegate.refresh_theme()
        self.viewport().update()

    def mouseMoveEvent(self, event) -> None:  # noqa: N802
        super().mouseMoveEvent(event)
        idx = self.indexAt(event.position().toPoint())
        if idx != self._hover_index:
            self._hover_index = idx
            self.viewport().update()

    def leaveEvent(self, event) -> None:  # noqa: N802
        super().leaveEvent(event)
        if self._hover_index.isValid():
            self._hover_index = QModelIndex()
            self.viewport().update()

    def drawRow(self, painter: QPainter, option, index: QModelIndex) -> None:  # noqa: N802
        selected = (
            self.selectionModel() is not None
            and self.selectionModel().isSelected(index)
            and not bool(index.data(SYNTHETIC_ROLE))
        )
        hovered = index == self._hover_index
        is_synthetic = bool(index.data(SYNTHETIC_ROLE))
        accent_active = selected and not is_synthetic

        if accent_active or hovered:
            pal = theme.current_colors()
            painter.save()
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            row_rect = QRectF(
                2.0,
                option.rect.top() + 1.0,
                max(0.0, self.viewport().width() - 4.0),
                max(0.0, option.rect.height() - 2.0),
            )
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(pal["accent"] if accent_active else pal["surface_raised"]))
            path = QPainterPath()
            path.addRoundedRect(row_rect, _ROW_RADIUS, _ROW_RADIUS)
            painter.drawPath(path)
            painter.restore()

        # Limpa flags nativos para o QSS não pintar retângulos duplicados.
        from PySide6.QtWidgets import QStyleOptionViewItem

        clean_opt = QStyleOptionViewItem(option)
        clean_opt.state &= ~QStyle.StateFlag.State_Selected
        clean_opt.state &= ~QStyle.StateFlag.State_MouseOver
        clean_opt.state &= ~QStyle.StateFlag.State_HasFocus
        super().drawRow(painter, clean_opt, index)

    def drawBranches(self, painter: QPainter, rect: QRect, index: QModelIndex) -> None:  # noqa: N802
        if rect.width() <= 0 or rect.height() <= 0:
            return
        pal = theme.current_colors()
        selected = (
            self.selectionModel() is not None
            and self.selectionModel().isSelected(index)
            and not bool(index.data(SYNTHETIC_ROLE))
        )
        model = self.model()

        # Cadeia de ancestrais do nível mais externo até o item atual
        chain: list[QModelIndex] = []
        cur = index
        while cur.isValid():
            chain.append(cur)
            cur = cur.parent()
        chain.reverse()
        depth = len(chain) - 1  # 0 = topo

        painter.save()
        guide_color = QColor(pal["on_accent"]) if selected else QColor(pal["border_frame"])
        if selected:
            guide_color.setAlpha(90)
        pen = QPen(guide_color, 1)
        painter.setPen(pen)

        # Desenha linhas-guia para níveis aninhados (depth >= 1)
        for lvl in range(depth):
            anc = chain[lvl + 1]
            anc_parent = anc.parent()
            sib_count = model.rowCount(anc_parent)
            is_last = anc.row() >= sib_count - 1
            cx = rect.left() + lvl * _INDENT + _INDENT // 2
            cy = rect.center().y()

            if lvl < depth - 1:
                if not is_last:
                    painter.drawLine(cx, rect.top(), cx, rect.bottom())
            else:
                bottom_y = cy if is_last else rect.bottom()
                painter.drawLine(cx, rect.top(), cx, bottom_y)
                horiz_end = rect.left() + (lvl + 1) * _INDENT - 2
                painter.drawLine(cx, cy, horiz_end, cy)

        # Seta de expandir/recolher quando o item tem filhos
        if model.hasChildren(index):
            slot_x = rect.left() + depth * _INDENT
            if slot_x + _INDENT <= rect.right() + 2:
                chev_name = "chevron-down" if self.isExpanded(index) else "chevron-right"
                chev_color = pal["on_accent"] if selected else pal["text_muted"]
                pix = icons.pixmap(chev_name, chev_color, 10)
                px = slot_x + (_INDENT - 10) // 2
                py = rect.y() + (rect.height() - 10) // 2
                painter.drawPixmap(px, py, 10, 10, pix)

        painter.restore()


class NavegadorListWidget(QListWidget):
    """QListWidget com barra azul cheia de ponta a ponta e contador opcional."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setMouseTracking(True)
        self.setUniformItemSizes(True)
        self._hover_index = QModelIndex()
        self._delegate = SidebarItemDelegate(self, paint_row_bg=True)
        self.setItemDelegate(self._delegate)
        self.refresh_theme()

    def refresh_theme(self) -> None:
        self._delegate.refresh_theme()
        self.viewport().update()

    def mouseMoveEvent(self, event) -> None:  # noqa: N802
        super().mouseMoveEvent(event)
        idx = self.indexAt(event.position().toPoint())
        if idx != self._hover_index:
            self._hover_index = idx
            self.viewport().update()

    def leaveEvent(self, event) -> None:  # noqa: N802
        super().leaveEvent(event)
        if self._hover_index.isValid():
            self._hover_index = QModelIndex()
            self.viewport().update()
