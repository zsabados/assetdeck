"""Peças comuns para cabeçalho e faixa de ações dos diálogos."""

from __future__ import annotations

from PySide6.QtCore import QCoreApplication
from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QInputDialog,
    QLabel,
    QMessageBox,
    QPushButton,
    QWidget,
)

from assetdeck.ui.ascii_art import CabecalhoAscii


def add_heading(layout, title: str, description: str = "") -> tuple[QLabel, QLabel | None]:
    """Insere um título interno e uma descrição com nomes QSS partilhados."""
    heading = CabecalhoAscii(title)
    heading.setObjectName("dialogHeading")
    _insert(layout, heading)

    subtitle = None
    if description:
        subtitle = QLabel(description)
        subtitle.setObjectName("dialogDescription")
        subtitle.setWordWrap(True)
        _insert(layout, subtitle)
    return heading, subtitle


def _insert(layout, widget: QWidget) -> None:
    """Insere em layouts de formulário ou verticais sem impor um tipo."""
    add_row = getattr(layout, "addRow", None)
    if callable(add_row):
        add_row(widget)
    else:
        layout.addWidget(widget)


def prepare_actions(buttons: QDialogButtonBox) -> QDialogButtonBox:
    """Dá a cada caixa de ações o mesmo separador e espaçamento visual."""
    buttons.setObjectName("dialogActions")
    return buttons


def build_message_box(
    parent,
    title: str,
    text: str,
    *,
    icon: QMessageBox.Icon = QMessageBox.Icon.Information,
    accept_label: str | None = None,
) -> QMessageBox:
    """Monta uma QMessageBox sem botões genéricos (usa verbo ou Fechar)."""
    box = QMessageBox(parent)
    box.setObjectName("assetdeckMessageBox")
    box.setWindowTitle(title)
    box.setIcon(icon)
    box.setText(text)
    if accept_label:
        btn = QPushButton(accept_label)
        btn.setObjectName("primary")
        box.addButton(btn, QMessageBox.ButtonRole.AcceptRole)
    else:
        btn = box.addButton(QMessageBox.StandardButton.Close)
        btn.setText(QCoreApplication.translate("DialogChrome", "Fechar"))
    box.setDefaultButton(btn)
    box.setEscapeButton(btn)
    return box


def inform(parent, title: str, text: str) -> None:
    """Exibe mensagem informativa com botão 'Fechar' (nunca 'OK')."""
    build_message_box(parent, title, text, icon=QMessageBox.Icon.Information).exec()


def warn(parent, title: str, text: str, *, accept_label: str | None = None) -> None:
    """Exibe alerta com verbo claro ou 'Fechar' (nunca 'OK')."""
    build_message_box(
        parent,
        title,
        text,
        icon=QMessageBox.Icon.Warning,
        accept_label=accept_label,
    ).exec()


def build_confirm_box(
    parent,
    title: str,
    text: str,
    confirm_label: str,
    *,
    cancel_label: str | None = None,
    destructive: bool = False,
    default_cancel: bool | None = None,
    icon: QMessageBox.Icon = QMessageBox.Icon.Question,
) -> tuple[QMessageBox, QPushButton, QPushButton]:
    """Monta confirmação modal com verbos claros; ações destrutivas têm Cancelar padrão."""
    box = QMessageBox(parent)
    box.setObjectName("assetdeckMessageBox")
    box.setWindowTitle(title)
    box.setIcon(icon)
    box.setText(text)
    role = (
        QMessageBox.ButtonRole.DestructiveRole
        if destructive
        else QMessageBox.ButtonRole.AcceptRole
    )
    confirm_btn = QPushButton(confirm_label)
    confirm_btn.setObjectName("danger" if destructive else "primary")
    box.addButton(confirm_btn, role)
    if cancel_label is not None:
        cancel_btn = box.addButton(cancel_label, QMessageBox.ButtonRole.RejectRole)
    else:
        cancel_btn = box.addButton(QMessageBox.StandardButton.Cancel)
        cancel_btn.setText(QCoreApplication.translate("DialogChrome", "Cancelar"))
    if default_cancel is None:
        default_cancel = destructive
    box.setDefaultButton(cancel_btn if default_cancel else confirm_btn)
    box.setEscapeButton(cancel_btn)
    return box, confirm_btn, cancel_btn


def confirm(
    parent,
    title: str,
    text: str,
    confirm_label: str,
    *,
    cancel_label: str | None = None,
    destructive: bool = False,
    default_cancel: bool | None = None,
    icon: QMessageBox.Icon = QMessageBox.Icon.Question,
) -> bool:
    """Executa confirmação modal com verbos claros e retorna True apenas ao confirmar."""
    box, confirm_btn, _cancel_btn = build_confirm_box(
        parent,
        title,
        text,
        confirm_label,
        cancel_label=cancel_label,
        destructive=destructive,
        default_cancel=default_cancel,
        icon=icon,
    )
    box.exec()
    return box.clickedButton() is confirm_btn


def ask_text(
    parent,
    title: str,
    label: str,
    confirm_label: str,
    *,
    text: str = "",
) -> tuple[str, bool]:
    """Entrada de texto modal com verbo no botão de confirmação (sem 'OK')."""
    dlg = QInputDialog(parent)
    dlg.setWindowTitle(title)
    dlg.setLabelText(label)
    dlg.setTextValue(text)
    dlg.setOkButtonText(confirm_label)
    dlg.setCancelButtonText(QCoreApplication.translate("DialogChrome", "Cancelar"))
    accepted = dlg.exec() == QDialog.DialogCode.Accepted
    return dlg.textValue(), accepted


def ask_choice(
    parent,
    title: str,
    label: str,
    items: list[str],
    confirm_label: str,
    *,
    current: int = 0,
) -> tuple[str, bool]:
    """Seleção em lista modal com verbo no botão de confirmação (sem 'OK')."""
    dlg = QInputDialog(parent)
    dlg.setWindowTitle(title)
    dlg.setLabelText(label)
    dlg.setComboBoxItems(items)
    dlg.setComboBoxEditable(False)
    if 0 <= current < len(items):
        dlg.setTextValue(items[current])
    dlg.setOkButtonText(confirm_label)
    dlg.setCancelButtonText(QCoreApplication.translate("DialogChrome", "Cancelar"))
    accepted = dlg.exec() == QDialog.DialogCode.Accepted
    return dlg.textValue(), accepted
