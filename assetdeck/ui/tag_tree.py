"""Árvore de tags: hierarquia, cores, menu de gestão e alvo de drag-and-drop.

Arrastar assets da grid e soltar numa tag = taggear (forma 1 do brief).
"""

from __future__ import annotations

import logging
import sqlite3

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QColorDialog,
    QMenu,
    QTreeWidgetItem,
    QTreeWidgetItemIterator,
)

from assetdeck.db.repos import tags as tags_repo
from assetdeck.ui import dialog_chrome, icons, tag_icons, theme
from assetdeck.ui.sidebar_tree import (
    COUNT_ROLE,
    ICON_NAME_ROLE,
    SYNTHETIC_ROLE,
    NavegadorTreeWidget,
)
from assetdeck.ui.tag_dialogs import AliasDialog, TagIconDialog

log = logging.getLogger(__name__)

_TAG_ROLE = 32  # Qt.UserRole
MIME_ASSETS = "application/x-assetdeck-asset-ids"


class TagTree(NavegadorTreeWidget):
    tag_selected = Signal(object)          # int da tag, ou None = sem filtro
    assets_dropped = Signal(int, list)     # tag_id, [asset_ids]
    structure_changed = Signal()           # criou/renomeou/excluiu/alias

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("tagTree")
        self._conn: sqlite3.Connection | None = None
        # Só a PRIMEIRA carga abre tudo (bom padrão pra árvore vazia/nova).
        # Dali em diante, reload() preserva o que o Rafael abriu/fechou —
        # senão criar ou apagar uma tag reabria a árvore inteira.
        self._primeira_carga = True
        self.setHeaderHidden(True)
        self.setAcceptDrops(True)
        self.currentItemChanged.connect(self._on_current)
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self._menu)

    # ---- dados ----

    def reload(self, conn: sqlite3.Connection, library_id: int | None = None) -> None:
        self._conn = conn
        expandidas = self._tags_expandidas()
        tag_counts = tags_repo.counts_by_tag(conn, library_id=library_id)
        self.blockSignals(True)
        self.clear()
        raiz = QTreeWidgetItem([self.tr("(sem filtro de tag)")])
        raiz.setData(0, _TAG_ROLE, None)
        raiz.setData(0, SYNTHETIC_ROLE, True)
        self.addTopLevelItem(raiz)

        itens: dict[int, QTreeWidgetItem] = {}
        for r in tags_repo.list_tree(conn):
            item = QTreeWidgetItem([r["name"]])
            item.setData(0, _TAG_ROLE, r["id"])
            item.setData(0, COUNT_ROLE, tag_counts.get(r["id"], 0))
            if r["icon"] or r["color"]:
                item.setIcon(0, tag_icons.pixmap_for(r["icon"], r["color"]))
            else:
                item.setData(0, ICON_NAME_ROLE, "nav-tags")
                item.setIcon(
                    0, icons.icon("nav-tags", theme.current_colors()["text_secondary"], 13)
                )
            pai = itens.get(r["parent_id"])
            if pai is not None:
                pai.addChild(item)
            else:
                self.addTopLevelItem(item)
            itens[r["id"]] = item

        if self._primeira_carga:
            # Só quem TEM filho — expandAll() marca folha como expandida
            # também, e esse estado sobra: quando ela ganhasse o primeiro
            # filho depois, apareceria aberta sem o Rafael ter pedido.
            for item in itens.values():
                if item.childCount():
                    item.setExpanded(True)
            self._primeira_carga = False
        else:
            for tag_id, item in itens.items():
                item.setExpanded(tag_id in expandidas)
        self.setCurrentItem(raiz)
        self.blockSignals(False)

    def _tags_expandidas(self) -> set[int]:
        """Ids das tags com o ramo aberto AGORA — capturado antes do
        clear() pra restaurar depois de reconstruir a árvore."""
        expandidas: set[int] = set()
        it = QTreeWidgetItemIterator(self)
        while it.value():
            item = it.value()
            tag_id = item.data(0, _TAG_ROLE)
            if tag_id is not None and item.isExpanded():
                expandidas.add(tag_id)
            it += 1
        return expandidas

    def set_expanded(self, ids: set[int]) -> None:
        """Aplica um conjunto de tags expandidas vindo de fora (Fatia 54:
        restaurar da sessão anterior). Espelho de `_tags_expandidas()` —
        assume que a árvore já foi carregada (chamar depois de `reload`)."""
        it = QTreeWidgetItemIterator(self)
        while it.value():
            item = it.value()
            tag_id = item.data(0, _TAG_ROLE)
            if tag_id is not None:
                item.setExpanded(tag_id in ids)
            it += 1

    def current_tag_id(self) -> int | None:
        item = self.currentItem()
        return item.data(0, _TAG_ROLE) if item else None

    def _on_current(self, current: QTreeWidgetItem | None, _prev) -> None:
        if current is not None:
            self.tag_selected.emit(current.data(0, _TAG_ROLE))

    def select(self, tag_id: int | None) -> None:
        """Seleciona a tag pelo id salvo (ex.: ao aplicar uma Smart
        Collection). Não emite tag_selected — quem chama reaplica o filtro."""
        self.blockSignals(True)
        it = QTreeWidgetItemIterator(self)
        while it.value():
            item = it.value()
            if item.data(0, _TAG_ROLE) == tag_id:
                self.setCurrentItem(item)
                break
            it += 1
        self.blockSignals(False)

    # ---- drag-and-drop de assets ----

    def dragEnterEvent(self, event) -> None:  # noqa: N802
        if event.mimeData().hasFormat(MIME_ASSETS):
            event.acceptProposedAction()

    def dragMoveEvent(self, event) -> None:  # noqa: N802
        if event.mimeData().hasFormat(MIME_ASSETS):
            event.acceptProposedAction()

    def dropEvent(self, event) -> None:  # noqa: N802
        item = self.itemAt(event.position().toPoint())
        tag_id = item.data(0, _TAG_ROLE) if item else None
        if tag_id is None:
            return
        ids = [int(x) for x in
               bytes(event.mimeData().data(MIME_ASSETS)).decode().split(",") if x]
        if ids:
            self.assets_dropped.emit(tag_id, ids)
            event.acceptProposedAction()

    # ---- gestão (menu de contexto) ----

    def _menu(self, pos) -> None:
        if self._conn is None:
            return
        item = self.itemAt(pos)
        tag_id = item.data(0, _TAG_ROLE) if item else None
        menu = QMenu(self)
        menu.addAction(self.tr("Nova tag raiz…"), lambda: self._nova(None))
        # Não depende de ter clicado numa tag, então fica no nível sempre
        # visível do menu.
        menu.addAction(self.tr("Aplicar template…"), self._template)
        if tag_id is not None:
            menu.addAction(self.tr("Nova subtag…"), lambda: self._nova(tag_id))
            menu.addSeparator()
            menu.addAction(self.tr("Renomear…"), lambda: self._renomear(tag_id, item.text(0)))
            menu.addAction(self.tr("Cor…"), lambda: self._cor(tag_id))
            menu.addAction(self.tr("Ícone…"), lambda: self._icone(tag_id))
            menu.addAction(self.tr("Aliases (PT/EN)…"), lambda: self._aliases(tag_id))
            menu.addSeparator()
            menu.addAction(self.tr("Excluir (com subtags)"), lambda: self._excluir(tag_id, item.text(0)))
        menu.exec(self.mapToGlobal(pos))

    def _nova(self, parent_id: int | None) -> None:
        nome, ok = dialog_chrome.ask_text(
            self, self.tr("Nova tag"), self.tr("Nome da tag:"), self.tr("Criar")
        )
        if ok and nome.strip():
            tags_repo.create(self._conn, nome, parent_id=parent_id)
            self.structure_changed.emit()

    def _renomear(self, tag_id: int, atual: str) -> None:
        nome, ok = dialog_chrome.ask_text(
            self, self.tr("Renomear tag"), self.tr("Novo nome:"), self.tr("Renomear"), text=atual
        )
        if ok and nome.strip():
            tags_repo.rename(self._conn, tag_id, nome)
            self.structure_changed.emit()

    def _cor(self, tag_id: int) -> None:
        cor = QColorDialog.getColor(parent=self, title=self.tr("Cor da tag"))
        if cor.isValid():
            tags_repo.set_color(self._conn, tag_id, cor.name())
            self.structure_changed.emit()

    def apply_template_dialog(self) -> None:
        """Ponto de entrada público — usado pelo menu de contexto da árvore
        E pelo menu "Ferramentas" da janela principal (Fatia 36)."""
        self._template()

    def _template(self) -> None:
        from assetdeck.ui.tag_templates_dialog import TagTemplateDialog

        dlg = TagTemplateDialog(self._conn, self)
        if dlg.exec() and dlg.aplicado is not None:
            log.info("Template aplicado: %d criadas, %d já existiam.",
                     dlg.aplicado.criadas, dlg.aplicado.existentes)
            self.structure_changed.emit()

    def _icone(self, tag_id: int) -> None:
        if TagIconDialog(self._conn, tag_id, self).exec():
            self.structure_changed.emit()

    def _aliases(self, tag_id: int) -> None:
        if AliasDialog(self._conn, tag_id, self).exec():
            self.structure_changed.emit()

    def _excluir(self, tag_id: int, nome: str) -> None:
        if dialog_chrome.confirm(
            self,
            self.tr("Excluir tag"),
            self.tr(
                "Excluir a tag '%1' e todas as subtags?\n"
                "(Os assets continuam intactos; é soft delete, como tudo aqui.)"
            ).arg(nome),
            self.tr("Excluir"),
            destructive=True,
        ):
            tags_repo.soft_delete(self._conn, tag_id)
            self.structure_changed.emit()
