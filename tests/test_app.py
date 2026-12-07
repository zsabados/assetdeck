"""Ícone e identidade do app (Fatia F4 — executável no menu do Zorin)."""

import time
import threading
from pathlib import Path

from PySide6.QtWidgets import QMessageBox

import assetdeck.app as app_mod
from assetdeck import config, library_root
from assetdeck.app import DESKTOP_FILE_ID, _iniciar_checagem_biblioteca, _set_app_icon
from assetdeck.db.connection import connect
from assetdeck.db.migrate import apply_migrations
from assetdeck.ui import escolher_pasta as escolher_pasta_mod
from assetdeck.ui.main_window import MainWindow


def test_set_app_icon_carrega_o_icone_de_verdade(qapp):
    antes = qapp.windowIcon()
    _set_app_icon(qapp)
    try:
        assert not qapp.windowIcon().isNull()
    finally:
        qapp.setWindowIcon(antes)  # não vazar pro resto da suíte


def test_set_app_icon_avisa_o_desktop_file_name(qapp):
    """Bug relatado pelo Rafael: fixar no dock e abrir mostrava OUTRO
    ícone (engrenagem genérica) em vez do do AssetDeck — o GNOME não
    reconhecia a janela como pertencente ao .desktop fixado, porque sem
    isto o Qt identifica a janela pelo nome do PROCESSO (`python`), não
    do app. `DESKTOP_FILE_ID` tem que bater com o basename do arquivo que
    install_desktop_entry.py escreve (assetdeck.desktop)."""
    antes = qapp.desktopFileName()
    _set_app_icon(qapp)
    try:
        assert qapp.desktopFileName() == DESKTOP_FILE_ID == "assetdeck"
    finally:
        qapp.setDesktopFileName(antes)


def test_set_app_icon_nao_quebra_se_o_arquivo_sumir(qapp, monkeypatch):
    monkeypatch.setattr(Path, "exists", lambda self: False)
    antes = qapp.windowIcon().cacheKey()  # QIcon não tem __eq__ útil; cacheKey sim
    _set_app_icon(qapp)  # não pode lançar exceção — só loga e segue
    assert qapp.windowIcon().cacheKey() == antes  # ícone não mudou


def _janela_com_biblioteca(tmp_path, monkeypatch, raiz: Path):
    monkeypatch.setenv("ASSETDECK_CONFIG_DIR", str(tmp_path / "cfg"))
    monkeypatch.setenv("ASSETDECK_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("ASSETDECK_CACHE_DIR", str(tmp_path / "cache"))
    config.ensure_dirs()
    cfg = config.load_config()
    cfg["bridge_port"] = 0
    cfg["library_root"] = str(raiz)
    config.save_config(cfg)
    conn = connect(config.db_path())
    apply_migrations(conn)
    win = MainWindow(conn, str(raiz), config.db_path(), config.thumbs_dir())
    return win, conn, cfg


def _esperar(qapp, condicao, limite: float = 5.0) -> None:
    fim = time.monotonic() + limite
    while not condicao() and time.monotonic() < fim:
        qapp.processEvents()
        time.sleep(0.01)


def test_janela_aparece_enquanto_a_checagem_da_biblioteca_trava(qapp, tmp_path, monkeypatch):
    """NAS fora do ar: `resolve()` não volta. A janela tem de aparecer mesmo assim."""
    lib = tmp_path / "lib"
    lib.mkdir()
    win, conn, cfg = _janela_com_biblioteca(tmp_path, monkeypatch, lib)
    soltar = threading.Event()

    def _resolve_travado(configurado):
        soltar.wait(10)
        return library_root.Resolution(configured=configurado, found=configurado)

    monkeypatch.setattr(library_root, "resolve", _resolve_travado)
    chamadas = []
    monkeypatch.setattr(app_mod, "_ao_checar_biblioteca",
                        lambda *args: chamadas.append(args))
    win.show()
    try:
        inicio = time.monotonic()
        _iniciar_checagem_biblioteca(win, conn, cfg, silencioso=False)
        assert time.monotonic() - inicio < 1.0  # não espera a checagem
        assert win.isVisible()
        qapp.processEvents()
        assert chamadas == []  # ainda travada: nada de resultado ainda
    finally:
        soltar.set()

    _esperar(qapp, lambda: chamadas)
    assert len(chamadas) == 1
    assert chamadas[0][-1].ok
    conn.close()


def test_biblioteca_fora_do_lugar_nao_varre_e_dialogo_usa_a_janela(qapp, tmp_path, monkeypatch):
    lib = tmp_path / "lib"
    lib.mkdir()
    win, conn, cfg = _janela_com_biblioteca(tmp_path, monkeypatch, lib)
    cfg["scan_on_startup"] = True  # mesmo ligado, sem confirmar não varre
    varreduras = []
    win.start_scan = lambda: varreduras.append(1)
    fechamentos = []
    win.close = lambda: fechamentos.append(1)
    pais = []
    monkeypatch.setattr(QMessageBox, "warning", lambda parent, *a: pais.append(parent))
    monkeypatch.setattr(escolher_pasta_mod, "escolher_pasta", lambda *a: "")
    salvos = []
    monkeypatch.setattr(config, "save_config", lambda c: salvos.append(c))
    ausente = library_root.Resolution(configured=lib, found=None)

    app_mod._ao_checar_biblioteca(win, conn, cfg, lib, ausente)

    assert pais == [win]  # diálogo preso à janela
    assert varreduras == []
    assert fechamentos == []  # cancelou: segue navegando
    assert salvos == []
    conn.close()


def test_repontar_salva_config_e_fecha_para_reabrir(qapp, tmp_path, monkeypatch):
    lib = tmp_path / "lib"
    lib.mkdir()
    novo = tmp_path / "novo"
    novo.mkdir()
    win, conn, cfg = _janela_com_biblioteca(tmp_path, monkeypatch, lib)
    varreduras = []
    win.start_scan = lambda: varreduras.append(1)
    fechamentos = []
    win.close = lambda: fechamentos.append(1)
    monkeypatch.setattr(QMessageBox, "question",
                        lambda *a: QMessageBox.StandardButton.Yes)
    repontados = []
    monkeypatch.setattr(library_root, "repoint",
                        lambda c, antigo, novo_: repontados.append((antigo, novo_)) or 1)
    salvos = []
    monkeypatch.setattr(config, "save_config", lambda c: salvos.append(dict(c)))
    movida = library_root.Resolution(configured=lib, found=novo)

    app_mod._ao_checar_biblioteca(win, conn, cfg, lib, movida)

    assert repontados == [(lib, novo)]
    assert salvos[-1]["library_root"] == str(novo)
    assert fechamentos == [1]
    assert varreduras == []
    conn.close()


def test_biblioteca_no_lugar_varre_so_com_scan_on_startup(qapp, tmp_path, monkeypatch):
    lib = tmp_path / "lib"
    lib.mkdir()
    win, conn, cfg = _janela_com_biblioteca(tmp_path, monkeypatch, lib)
    varreduras = []
    win.start_scan = lambda: varreduras.append(1)
    ok = library_root.Resolution(configured=lib, found=lib)

    app_mod._ao_checar_biblioteca(win, conn, cfg, lib, ok)
    assert varreduras == []  # scan_on_startup desligado por padrão

    cfg["scan_on_startup"] = True
    app_mod._ao_checar_biblioteca(win, conn, cfg, lib, ok)
    assert varreduras == [1]
    conn.close()
