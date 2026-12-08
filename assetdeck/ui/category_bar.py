"""Barra de categorias (Fatia 31, refeita) — estilo Connecter.

Uma fileira de botões, um por categoria de asset, com ícone próprio,
rótulo legível e contador. Clicar no CORPO liga/desliga a categoria
inteira; clicar na SETINHA abre o checklist de extensões só daquela
categoria (`MenuButtonPopup`).

Substitui o `TypeFilter` (um botão só, ícone sem rótulo, todos os tipos
espremidos num popup) que o Rafael reprovou vendo na tela: não dava pra
saber o que estava filtrando, e tipo com uma extensão só ficava sem
controle nenhum.
"""

from __future__ import annotations

import sqlite3

from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtGui import QColor, QIcon, QPalette
from PySide6.QtWidgets import (
    QCheckBox,
    QHBoxLayout,
    QLabel,
    QMenu,
    QPushButton,
    QToolButton,
    QVBoxLayout,
    QWidget,
    QWidgetAction,
)

from assetdeck.db.repos import assets as assets_repo
from assetdeck.ui import icons, theme
from assetdeck.ui.categories import CATEGORIES, Category


def _set_label_color(label: QLabel, hex_color: str) -> None:
    pal = label.palette()
    pal.setColor(QPalette.ColorRole.WindowText, QColor(hex_color))
    label.setPalette(pal)


def _pinta_chip(botao: QToolButton, reserva: int) -> None:
    """Moldura e seta na área inteira do chip; só ícone e texto recuam `reserva`
    pixels pela direita, para caber a contagem. Recuar o retângulo todo fazia
    a borda parar antes do número."""
    from PySide6.QtWidgets import QStyle, QStyleOptionToolButton, QStylePainter

    p = QStylePainter(botao)
    moldura = QStyleOptionToolButton()
    botao.initStyleOption(moldura)
    moldura.text = ""
    moldura.icon = QIcon()
    p.drawComplexControl(QStyle.ComplexControl.CC_ToolButton, moldura)

    conteudo = QStyleOptionToolButton()
    botao.initStyleOption(conteudo)
    conteudo.rect = conteudo.rect.adjusted(0, 0, -reserva, 0)
    p.drawControl(QStyle.ControlElement.CE_ToolButtonLabel, conteudo)


class _AllCategoryButton(QToolButton):
    """Chip 'Tudo' com contador em JetBrains Mono."""

    def __init__(self, label: str, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("toolbarCategoryAll")
        self.setFixedHeight(24)
        self.setCheckable(True)
        self.setChecked(True)
        self.setText(label)
        self._total = 0
        self._count_label = QLabel("0", self)
        self._count_label.setFont(theme.mono_font(10, bold=True))
        self._count_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._count_label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self.toggled.connect(lambda _c: self.refresh_theme())
        self.refresh_theme()

    def set_total(self, total: int) -> None:
        self._total = max(0, int(total))
        self._count_label.setText(str(self._total))
        self._count_label.adjustSize()
        self.updateGeometry()
        self._position_count()

    def sizeHint(self) -> QSize:  # noqa: N802
        base = super().sizeHint()
        cw = self._count_label.sizeHint().width()
        return QSize(base.width() + cw + 8, 24)

    def minimumSizeHint(self) -> QSize:  # noqa: N802
        return self.sizeHint()

    def resizeEvent(self, event) -> None:  # noqa: N802
        super().resizeEvent(event)
        self._position_count()

    def _position_count(self) -> None:
        cs = self._count_label.sizeHint()
        x = max(0, self.width() - cs.width() - 8)
        y = (self.height() - cs.height()) // 2
        self._count_label.setGeometry(x, y, cs.width(), cs.height())

    def paintEvent(self, event) -> None:  # noqa: N802
        _pinta_chip(self, self._count_label.sizeHint().width() + 6)

    def refresh_theme(self) -> None:
        pal = theme.current_colors()
        cor = pal["on_accent"] if self.isChecked() else pal["text_muted"]
        _set_label_color(self._count_label, cor)


class CategoryButton(QToolButton):
    """Um chip de categoria: corpo alterna a categoria, setinha abre as
    extensões. Exibe ícone, nome e contador mono em todos os estados."""

    changed = Signal()

    def __init__(self, categoria: Category, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("toolbarCategory")
        self.categoria = categoria
        self._ext_checks: dict[str, QCheckBox] = {}
        self._total = 0

        self.setIcon(icons.icon(categoria.icon, theme.current_colors()["text_secondary"], 13))
        self.setIconSize(QSize(13, 13))
        self.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        self.setPopupMode(QToolButton.ToolButtonPopupMode.MenuButtonPopup)
        self.setFixedHeight(24)
        self.setCheckable(True)
        self.toggled.connect(self._on_toggled)

        self._count_label = QLabel("0", self)
        self._count_label.setFont(theme.mono_font(10, bold=True))
        self._count_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._count_label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)

        self._menu = QMenu(self)
        self.setMenu(self._menu)
        self._sync_label()

    def refresh_theme(self) -> None:
        """Reaplica ícone e cor do contador com a paleta atual."""
        self._sync_icon()

    def _sync_icon(self) -> None:
        pal = theme.current_colors()
        if self.isChecked():
            cor = pal["on_accent"]
            cor_cnt = pal["on_accent"]
        elif not self.isEnabled():
            cor = pal["text_muted"]
            cor_cnt = pal["text_muted"]
        else:
            cor = pal["text_secondary"]
            cor_cnt = pal["text_muted"]
        self.setIcon(icons.icon(self.categoria.icon, cor, 13))
        _set_label_color(self._count_label, cor_cnt)

    def sizeHint(self) -> QSize:  # noqa: N802
        base = super().sizeHint()
        cw = self._count_label.sizeHint().width()
        return QSize(base.width() + cw + 6, 24)

    def minimumSizeHint(self) -> QSize:  # noqa: N802
        return self.sizeHint()

    def resizeEvent(self, event) -> None:  # noqa: N802
        super().resizeEvent(event)
        self._position_count()

    def _position_count(self) -> None:
        cs = self._count_label.sizeHint()
        # Deixa 16px à direita para o menu-button nativo.
        x = max(0, self.width() - cs.width() - 18)
        y = (self.height() - cs.height()) // 2
        self._count_label.setGeometry(x, y, cs.width(), cs.height())

    def reload(self, ext_counts: dict[str, int], total: int) -> None:
        """Reconstrói o checklist de extensões preservando o que estava
        marcado. `total` alimenta o contador do rótulo."""
        marcadas = set(self.selected_extensions())
        self._total = total
        self._menu.clear()
        self._ext_checks = {}

        box = QWidget()
        layout = QVBoxLayout(box)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(2)
        for ext, n in ext_counts.items():
            cb = QCheckBox(f".{ext}   {n}")
            cb.setChecked(ext in marcadas)
            cb.toggled.connect(self._on_ext_toggled)
            layout.addWidget(cb)
            self._ext_checks[ext] = cb
        if ext_counts:
            limpar = QPushButton(self.tr("Todas as extensões"))
            limpar.clicked.connect(self._clear_extensions)
            layout.addWidget(limpar)

        action = QWidgetAction(self._menu)
        action.setDefaultWidget(box)
        self._menu.addAction(action)

        # Categoria sem nenhum asset fica desabilitada em vez de sumir: a
        # barra não pode dançar de posição quando a biblioteca muda.
        self.setEnabled(total > 0)
        if total == 0 and self.isChecked():
            self.setChecked(False)
        self._sync_label()

    def selected_extensions(self) -> list[str]:
        return [e for e, cb in self._ext_checks.items() if cb.isChecked()]

    def set_state(self, checked: bool, extensions: list[str]) -> None:
        """Restaura estado sem emitir `changed` (mesmo contrato de
        `FilterButton.set_value`)."""
        alvo = {e.lower() for e in extensions}
        self.blockSignals(True)
        self.setChecked(checked and self._total > 0)
        self.blockSignals(False)
        for e, cb in self._ext_checks.items():
            cb.blockSignals(True)
            cb.setChecked(e in alvo)
            cb.blockSignals(False)
        self._sync_label()

    def _on_toggled(self, _checked: bool) -> None:
        self._sync_label()
        self.changed.emit()

    def _on_ext_toggled(self, _checked: bool) -> None:
        if self.selected_extensions() and not self.isChecked():
            self.blockSignals(True)
            self.setChecked(True)
            self.blockSignals(False)
        self._sync_label()
        self.changed.emit()

    def _clear_extensions(self) -> None:
        for cb in self._ext_checks.values():
            cb.blockSignals(True)
            cb.setChecked(False)
            cb.blockSignals(False)
        self._menu.close()
        self._sync_label()
        self.changed.emit()

    def _sync_label(self) -> None:
        """Nome + contador sempre visíveis no chip."""
        exts = self.selected_extensions()
        detalhe = (", ".join(f".{e}" for e in exts) if exts
                   else self.tr("todas as extensões"))
        cat_nome = self.tr(self.categoria.label)
        self.setToolTip(self.tr("%1 — %2 assets (%3)").arg(cat_nome).arg(self._total).arg(detalhe))
        self.setText(cat_nome)
        self._count_label.setText(str(self._total))
        self._count_label.adjustSize()
        self.updateGeometry()
        self._position_count()
        self._sync_icon()

    def paintEvent(self, event) -> None:  # noqa: N802
        # Contador + 4px + setinha (14px) à direita: o texto recua por tudo isso.
        _pinta_chip(self, self._count_label.sizeHint().width() + 18)


class CategoryBar(QWidget):
    """Chip 'Tudo' + os 6 chips de categoria em linha."""

    changed = Signal()

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)
        self.all_btn = _AllCategoryButton(self.tr("Tudo"))
        self.all_btn.clicked.connect(self._on_all_clicked)
        layout.addWidget(self.all_btn)

        self.buttons: dict[str, CategoryButton] = {}
        for categoria in CATEGORIES:
            b = CategoryButton(categoria)
            b.changed.connect(self._on_category_changed)
            layout.addWidget(b)
            self.buttons[categoria.key] = b

    def _on_all_clicked(self) -> None:
        any_checked = any(b.isChecked() for b in self.buttons.values())
        for b in self.buttons.values():
            if b.isChecked():
                b.blockSignals(True)
                b.setChecked(False)
                b.blockSignals(False)
                b._sync_label()
        self.all_btn.blockSignals(True)
        self.all_btn.setChecked(True)
        self.all_btn.blockSignals(False)
        self.all_btn.refresh_theme()
        if any_checked:
            self.changed.emit()

    def _on_category_changed(self) -> None:
        self._sync_all_state()
        self.changed.emit()

    def _sync_all_state(self) -> None:
        any_checked = any(b.isChecked() for b in self.buttons.values())
        self.all_btn.blockSignals(True)
        self.all_btn.setChecked(not any_checked)
        self.all_btn.blockSignals(False)
        self.all_btn.refresh_theme()

    def refresh_theme(self) -> None:
        self.all_btn.refresh_theme()
        for b in self.buttons.values():
            b.refresh_theme()

    def reload(self, conn: sqlite3.Connection, counts: dict[str, int]) -> None:
        """`counts`: contagem por categoria (de `assets_repo.count_by_category`)."""
        por_tipo = assets_repo.extension_counts_by_type(conn)
        for key, b in self.buttons.items():
            ext_counts: dict[str, int] = {}
            for tipo in b.categoria.asset_types:
                for ext, n in por_tipo.get(tipo, {}).items():
                    ext_counts[ext] = ext_counts.get(ext, 0) + n
            b.reload(dict(sorted(ext_counts.items())), counts.get(key, 0))
        self.all_btn.set_total(sum(counts.values()))
        self._sync_all_state()

    def update_counts(self, counts: dict[str, int]) -> None:
        """Só os números — sem remontar os menus (roda a cada filtro aplicado)."""
        for key, b in self.buttons.items():
            b._total = counts.get(key, 0)
            b.setEnabled(b._total > 0 or b.isChecked())
            b._sync_label()
        self.all_btn.set_total(sum(counts.values()))
        self._sync_all_state()

    def selection(self) -> list[dict]:
        """Formato `category_filters` de `assets_repo.list_for_grid`.
        Lista vazia = nenhuma categoria marcada = mostrar tudo."""
        return [
            {"asset_types": list(b.categoria.asset_types),
             "extensions": b.selected_extensions()}
            for b in self.buttons.values() if b.isChecked()
        ]

    def set_selection(self, category_filters: list[dict]) -> None:
        """Restaura de uma Smart Collection. Não emite `changed`."""
        por_tipo = {}
        for grupo in category_filters or []:
            for t in grupo.get("asset_types") or []:
                por_tipo[t] = grupo.get("extensions") or []
        for b in self.buttons.values():
            marcado = any(t in por_tipo for t in b.categoria.asset_types)
            exts: list[str] = []
            for t in b.categoria.asset_types:
                exts.extend(por_tipo.get(t, []))
            b.set_state(marcado, exts)
        self._sync_all_state()

    def set_selection_from_types(self, asset_types: list[str]) -> None:
        """Smart Collection salva ANTES da Fatia 31 guardou só `asset_types`
        crus — remapeia pros botões pra ela não abrir sem filtro nenhum."""
        alvo = set(asset_types or [])
        for b in self.buttons.values():
            b.set_state(any(t in alvo for t in b.categoria.asset_types), [])
        self._sync_all_state()
