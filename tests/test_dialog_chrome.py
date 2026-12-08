"""Todos os diálogos mantêm o cabeçalho e a faixa de ações compartilhados."""

from pathlib import Path

import pytest
from PySide6.QtWidgets import QDialogButtonBox, QLabel, QMessageBox

from assetdeck import config
from assetdeck.db.connection import connect
from assetdeck.db.migrate import apply_migrations
from assetdeck.ui import dialog_chrome
from assetdeck.ui.batch_rename_dialog import BatchRenameDialog
from assetdeck.ui.duplicates_dialog import DuplicatesDialog
from assetdeck.ui.missing_textures_dialog import MissingTexturesDialog
from assetdeck.ui.property_defs_dialog import PropertyDefsDialog
from assetdeck.ui.relocate_dialog import RelocateDialog
from assetdeck.ui.tag_templates_dialog import TagTemplateDialog
from assetdeck.ui.tag_dialogs import AliasDialog, QuickTagDialog, TagIconDialog
from assetdeck.db.repos import tags as tags_repo


@pytest.fixture
def conn_dialogos(tmp_path):
    conn = connect(tmp_path / "dialogs.db")
    apply_migrations(conn)
    try:
        yield conn
    finally:
        conn.close()


def test_todos_os_dialogos_usam_cabecalho_e_faixa_de_acoes(
        qapp, tmp_path, monkeypatch, conn_dialogos):
    monkeypatch.setenv("ASSETDECK_CONFIG_DIR", str(tmp_path / "cfg"))
    monkeypatch.setenv("ASSETDECK_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("ASSETDECK_CACHE_DIR", str(tmp_path / "cache"))
    config.ensure_dirs()
    tag_id = tags_repo.create(conn_dialogos, "Acabamento")

    dialogos = [
        TagTemplateDialog(conn_dialogos),
        MissingTexturesDialog(Path("modelo.blend"), [], 0),
        RelocateDialog([]),
        PropertyDefsDialog(conn_dialogos),
        DuplicatesDialog([]),
        BatchRenameDialog(conn_dialogos, 1, []),
        QuickTagDialog(conn_dialogos, []),
        AliasDialog(conn_dialogos, tag_id),
        TagIconDialog(conn_dialogos, tag_id),
    ]
    try:
        for dialogo in dialogos:
            assert dialogo.findChild(QLabel, "dialogHeading") is not None
            acoes = dialogo.findChild(QDialogButtonBox, "dialogActions")
            assert acoes is not None
            assert acoes.objectName() == "dialogActions"
            rotulos = {b.text() for b in acoes.buttons()}
            assert not (rotulos & {"OK", "Sim", "Não"}), (dialogo.__class__.__name__, rotulos)
    finally:
        for dialogo in dialogos:
            dialogo.close()


def test_caixas_de_mensagem_têm_acoes_padronizadas_e_em_portugues(qapp):
    from assetdeck.ui.theme import _PopupCornerMask

    caixa = QMessageBox()
    caixa.setStandardButtons(
        QMessageBox.StandardButton.Save
        | QMessageBox.StandardButton.Cancel
        | QMessageBox.StandardButton.Yes
        | QMessageBox.StandardButton.No
        | QMessageBox.StandardButton.Ok
    )
    caixa.button(QMessageBox.StandardButton.Ok).setText("Confirmar")
    _PopupCornerMask._prepare_dialog(caixa, QDialogButtonBox, QMessageBox)

    assert caixa.objectName() == "assetdeckMessageBox"
    assert caixa.button(QMessageBox.StandardButton.Save).text() == "Salvar"
    assert caixa.button(QMessageBox.StandardButton.Cancel).text() == "Cancelar"
    assert caixa.button(QMessageBox.StandardButton.Yes).text() != "Sim"
    assert caixa.button(QMessageBox.StandardButton.No).text() != "Não"
    assert caixa.button(QMessageBox.StandardButton.Ok).text() == "Confirmar"


def test_confirmacoes_destrutivas_usam_verbo_e_cancelar_como_padrao(qapp):
    box, confirm_btn, cancel_btn = dialog_chrome.build_confirm_box(
        None,
        "Excluir item",
        "Remover este item?",
        "Excluir",
        destructive=True,
    )
    assert box.objectName() == "assetdeckMessageBox"
    assert confirm_btn.text() == "Excluir"
    assert confirm_btn.objectName() == "danger"
    assert cancel_btn.text() == "Cancelar"
    assert box.defaultButton() is cancel_btn

    info_box = dialog_chrome.build_message_box(None, "Aviso", "Tudo certo.")
    rotulos_info = {b.text() for b in info_box.buttons()}
    assert rotulos_info == {"Fechar"}
    assert not (rotulos_info & {"OK", "Sim", "Não"})


def test_enter_no_renomear_habilitado_confirma_a_renomeacao(
        qapp, tmp_path, monkeypatch, conn_dialogos):
    from PySide6.QtCore import QTimer, Qt
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QDialog

    monkeypatch.setenv("ASSETDECK_CONFIG_DIR", str(tmp_path / "cfg"))
    monkeypatch.setenv("ASSETDECK_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("ASSETDECK_CACHE_DIR", str(tmp_path / "cache"))
    config.ensure_dirs()
    dlg = BatchRenameDialog(conn_dialogos, 1, [])
    dlg.renomear_btn.setEnabled(True)
    QTimer.singleShot(0, lambda: QTest.keyClick(dlg, Qt.Key.Key_Return))
    try:
        assert dlg.exec() == QDialog.DialogCode.Accepted
    finally:
        dlg.deleteLater()


def test_esc_e_fechar_a_confirmacao_retornam_false(qapp, monkeypatch):
    from PySide6.QtCore import QTimer, Qt
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QApplication

    def esc():
        QTest.keyClick(QApplication.activeModalWidget(), Qt.Key.Key_Escape)

    def fechar():
        QApplication.activeModalWidget().close()

    for acao in (esc, fechar):
        QTimer.singleShot(0, acao)
        assert dialog_chrome.confirm(None, "Excluir", "Tem certeza?", "Excluir",
                                     destructive=True) is False
