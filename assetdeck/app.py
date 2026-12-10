"""Bootstrap do app: config → logging → banco → backup → janela."""

from __future__ import annotations

import argparse
import logging
import os
import sys
import threading
from pathlib import Path

import shiboken6
from PySide6.QtCore import QObject, Qt, Signal

from assetdeck import __version__, config, library_root
from assetdeck.backup.rotate import daily_backup
from assetdeck.db.connection import connect
from assetdeck.db.migrate import apply_migrations
from assetdeck.logging_setup import setup_logging

log = logging.getLogger(__name__)


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="assetdeck", description="AssetDeck — DAM local")
    parser.add_argument("--screenshot", metavar="PATH",
                        help="salva um screenshot da janela em PATH e sai")
    parser.add_argument("--screenshot-delay", type=int, default=400, metavar="MS",
                        help="espera MS milissegundos antes do screenshot (padrão: 400)")
    parser.add_argument("--theme-preview", action="store_true",
                        help="abre a vitrine do tema (F4) em vez da janela do app")
    parser.add_argument("--version", action="version", version=f"assetdeck {__version__}")
    return parser.parse_args(argv)


# Basename de install_desktop_entry.py's DEST (assetdeck.desktop, sem a
# extensão) — é o "nome" que o GNOME usa pra casar a janela aberta com o
# ícone fixado no dock. Tem que bater com os dois lugares.
DESKTOP_FILE_ID = "assetdeck"


def _preferir_x11() -> None:
    """Em sessão Wayland, abre pelo XWayland (`xcb`), com Wayland de reserva.

    No Wayland nativo o app já ficou rodando sem mostrar janela nenhuma
    (GNOME, duas placas NVIDIA); por X11 ela aparece. A causa exata não foi
    isolada. Quem quiser o Wayland nativo define `QT_QPA_PLATFORM`. Tem de
    rodar antes do QApplication.
    """
    if (sys.platform.startswith("linux") and os.environ.get("WAYLAND_DISPLAY")
            and os.environ.get("DISPLAY")):
        os.environ.setdefault("QT_QPA_PLATFORM", "xcb;wayland")


def _set_app_icon(app) -> None:
    """Identidade da janela pro sistema: ícone (barra de tarefas, alt-tab) E
    o nome que o GNOME usa pra achar o `.desktop` correspondente.

    Bug relatado pelo Rafael: fixar o app no dock e abrir mostrava OUTRO
    ícone (o de engrenagem genérico) em vez do do AssetDeck — o dock abria
    uma instância nova, sem reconhecer que era o app fixado. Causa: sem
    `setDesktopFileName`, o Qt identifica a janela pelo nome do PROCESSO
    (`python`, já que o app roda via `.venv/bin/python -m assetdeck`, não
    instalado via pip) — o GNOME tenta casar isso com `assetdeck.desktop`
    e não bate. `setDesktopFileName` resolve pela raiz: manda o Qt anunciar
    a janela com o MESMO nome do `.desktop` (WM_CLASS no X11).
    """
    from PySide6.QtGui import QIcon

    app.setDesktopFileName(DESKTOP_FILE_ID)

    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        caminho = Path(sys._MEIPASS) / "assetdeck" / "ui" / "icons" / "app-icon.png"
    else:
        caminho = Path(__file__).parent / "ui" / "icons" / "app-icon.png"
    if not caminho.exists():
        log.warning("Ícone do app não encontrado em %s", caminho)
        return
    app.setWindowIcon(QIcon(str(caminho)))


def _schedule_screenshot(app, win, args) -> None:
    """Agenda a captura da janela e o encerramento, se --screenshot foi pedido."""
    if not args.screenshot:
        return

    from PySide6.QtCore import QTimer

    def _grab() -> None:
        ok = win.grab().save(args.screenshot)
        if ok:
            log.info("Screenshot salvo em %s", args.screenshot)
        else:
            log.error("Não consegui salvar o screenshot em %s", args.screenshot)
        win.close()  # encerra a thread de varredura com segurança
        app.exit(0 if ok else 1)

    QTimer.singleShot(args.screenshot_delay, _grab)  # espera a janela desenhar


def _run_theme_preview(args) -> int:
    """Vitrine do tema (F4): não abre banco nem indexa — só desenha widgets."""
    import sys as _sys

    from PySide6.QtWidgets import QApplication

    from assetdeck import i18n
    from assetdeck.ui.theme_gallery import ThemeGallery

    app = QApplication(_sys.argv[:1])
    i18n.install_translator(app)
    _set_app_icon(app)
    win = ThemeGallery()
    win.show()
    log.info("Vitrine do tema aberta (--theme-preview).")
    _schedule_screenshot(app, win, args)
    return app.exec()


class _ResultadoChecagem(QObject):
    """Leva o resultado da checagem da thread de fundo até a thread da UI."""

    pronto = Signal(object)


def _resolver_biblioteca_fora_do_lugar(win, conn, configurado: Path, res) -> bool:
    """Diálogos da biblioteca que não está no caminho gravado, com a janela
    como pai. Devolve True se o caminho foi trocado.

    A `MainWindow` já foi montada sobre a raiz antiga, então quem chama fecha
    a janela: só reabrir aplica a troca (mesmo caminho de
    `MainWindow._on_switch_library`).
    """
    from PySide6.QtCore import QCoreApplication

    from assetdeck.ui import dialog_chrome
    from assetdeck.ui.escolher_pasta import escolher_pasta

    if res.moved:
        confirmou = dialog_chrome.confirm(
            win,
            QCoreApplication.translate("App", "A biblioteca mudou de lugar"),
            QCoreApplication.translate(
                "App",
                "O AssetDeck procurava a biblioteca em:\n%1\n\n"
                "Ela não está lá, mas eu encontrei em:\n%2\n\n"
                "Isso costuma acontecer quando o disco externo é montado num "
                "caminho diferente do da última vez.\n\n"
                "Passar a usar o caminho novo? Ao confirmar, o AssetDeck "
                "fecha e precisa ser aberto de novo. "
                "(nada é movido nem renomeado no disco)",
            ).arg(configurado).arg(res.found),
            QCoreApplication.translate("App", "Usar caminho novo"),
            cancel_label=QCoreApplication.translate("App", "Manter caminho atual"),
            default_cancel=False,
        )
        if not confirmou:
            log.warning("Usuário recusou repontar a biblioteca para %s", res.found)
            return False
        novo = res.found
    else:
        dialog_chrome.warn(
            win,
            QCoreApplication.translate("App", "Biblioteca não encontrada"),
            QCoreApplication.translate(
                "App",
                "O AssetDeck não achou a biblioteca em:\n%1\n\n"
                "Procurei também nos discos montados e não estava em nenhum.\n\n"
                "Se o disco externo estiver desconectado, feche o app, conecte "
                "e abra de novo. Se ela mudou de pasta, escolha a nova pasta na "
                "próxima tela: ao escolher, o AssetDeck fecha e precisa ser "
                "aberto de novo. Se cancelar, a janela continua aberta, mas nada "
                "que leia os arquivos vai funcionar até a biblioteca voltar.",
            ).arg(configurado),
            accept_label=QCoreApplication.translate("App", "Escolher pasta…"),
        )
        escolhido = escolher_pasta(
            win,
            QCoreApplication.translate("App", "Onde está a biblioteca?"),
            str(Path.home()),
        )
        if not escolhido:
            log.warning("Usuário cancelou a escolha da biblioteca — seguindo com %s",
                        configurado)
            return False
        novo = Path(escolhido)

    linhas = library_root.repoint(conn, configurado, novo)
    # Relê o config: o usuário pode ter mudado outra coisa enquanto o diálogo estava aberto
    cfg = config.load_config()
    cfg["library_root"] = str(novo)
    config.save_config(cfg)
    log.info("Biblioteca repontada para %s (%d linha(s) no banco)", novo, linhas)
    return True


def _varrer_se_pedido(win, cfg: dict) -> None:
    if varrer_na_abertura(cfg):
        win.start_scan()
    else:
        log.info("Varredura automática desligada — a biblioteca só é varrida "
                 "quando o usuário pedir (botão Atualizar biblioteca).")


def _ao_checar_biblioteca(win, conn, cfg: dict, configurado: Path, res) -> None:
    """Resultado da checagem, já na thread da UI. Só varre se a biblioteca
    estiver no lugar: biblioteca fora do lugar não é varrida nem marca nada.

    Não age enquanto há diálogo modal ou menu aberto: repontar fecha o app,
    e um diálogo aberto poderia salvar por cima.
    """
    from PySide6.QtWidgets import QApplication
    from PySide6.QtCore import QTimer

    if not shiboken6.isValid(win):
        log.warning("Checagem da biblioteca chegou depois de a janela fechar: %s", configurado)
        return
    if res is None:  # a checagem falhou (logada na thread de fundo)
        win.definir_estado_biblioteca("indisponivel")
        return
    if QApplication.activeModalWidget() or QApplication.activePopupWidget():
        QTimer.singleShot(500, lambda: _ao_checar_biblioteca(win, conn, cfg, configurado, res))
        return
    if res.ok:
        win.definir_estado_biblioteca("ok")
        _varrer_se_pedido(win, cfg)
        return
    if _resolver_biblioteca_fora_do_lugar(win, conn, configurado, res):
        win.close()
    else:
        win.definir_estado_biblioteca("indisponivel")


def _iniciar_checagem_biblioteca(win, conn, cfg: dict, silencioso: bool) -> None:
    """Confere a biblioteca sem segurar a janela, que já está na tela.

    Motivo: o NAS pode estar fora do ar e um `stat` nele trava por dezenas de
    segundos. A checagem roda em thread de fundo; o resultado volta à thread
    da UI por sinal, e o sqlite e os diálogos ficam todos nela.

    `silencioso` (--screenshot): sem checagem nem diálogo, segue com o caminho
    gravado, como antes.
    """
    raw = str(cfg.get("library_root") or "").strip()
    if not raw or raw == ".":
        log.info("Nenhuma biblioteca configurada.")
        return
    if silencioso:
        _varrer_se_pedido(win, cfg)
        return

    configurado = Path(raw)
    win.definir_estado_biblioteca("checando")
    sinal = _ResultadoChecagem(win)
    sinal.pronto.connect(
        lambda res: _ao_checar_biblioteca(win, conn, cfg, configurado, res),
        Qt.ConnectionType.QueuedConnection,
    )

    def _trabalho() -> None:
        try:
            res = library_root.resolve(configurado)
        except Exception:
            log.exception("Checagem da biblioteca falhou em %s — biblioteca fica indisponível.",
                          configurado)
            res = None
        try:
            sinal.pronto.emit(res)
        except Exception:
            log.exception("Não consegui entregar o resultado da checagem de %s à janela.",
                          configurado)

    threading.Thread(target=_trabalho, name="checagem-biblioteca", daemon=True).start()


def varrer_na_abertura(cfg: dict) -> bool:
    """A biblioteca deve ser varrida sozinha ao abrir o app?

    **Desligado por padrão** desde 2026-08-19, a pedido do Rafael. Antes o
    app varria a biblioteca inteira em TODA abertura — 102 mil assets,
    alguns minutos de 4 processos moendo hash e metadados sem ninguém ter
    pedido. Mesmo com a varredura já comportada (uma thread por processo e
    `nice`, Fatia 91), gastar a máquina dele sem ordem não se justifica:
    quem sabe que copiou arquivos novos pra biblioteca é ele, e o botão
    "Atualizar biblioteca" está na barra de cima.

    Continua sendo uma CHAVE, não uma remoção: quem quiser a sincronia
    automática liga em Configurações › Manutenção.
    """
    return bool(cfg.get("scan_on_startup", False))


def run(argv: list[str]) -> int:
    args = parse_args(argv)
    _preferir_x11()

    config.ensure_dirs()
    setup_logging(config.logs_dir())

    if args.theme_preview:
        return _run_theme_preview(args)

    cfg = config.load_config()
    log.info("AssetDeck %s iniciando — biblioteca: %s", __version__, cfg.get("library_root") or "(nenhuma)")

    conn = connect(config.db_path())
    version = apply_migrations(conn)
    log.info("Banco na versão %d (%s)", version, config.db_path())

    created = daily_backup(config.db_path(), config.backups_dir(), keep=cfg["backup_keep"])
    if created is None:
        log.info("Backup de hoje já existia — nada a fazer.")

    # Import tardio: os testes de banco/backup/scanner rodam sem Qt carregado.
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QApplication

    from assetdeck.ui.hdri_viewer import ensure_gl_format
    from assetdeck.ui.main_window import MainWindow

    # Tem de vir ANTES do QApplication: o visualizador de HDRI (Fatia 34)
    # usa shaders #version 330, que não compilam num contexto de
    # compatibilidade antigo — e o formato padrão é imutável depois.
    ensure_gl_format()

    # Também tem de vir ANTES do QApplication. Candidato pro "piscar" do
    # visualizador de HDRI (Fatia 65, nunca resolvido de verdade — e agora
    # o visualizador de modelo 3D, Fatia 71, tem o mesmo sintoma): sem
    # isso, CADA janela de topo paga sozinha o custo de negociar sua
    # própria superfície OpenGL a primeira vez que um QOpenGLWidget
    # aparece nela — é essa negociação que o Rafael vê como "pisca".
    # AA_ShareOpenGLContexts é a flag padrão do Qt pra isso: monta UM
    # contexto GL compartilhado cedo, pras janelas de topo seguintes
    # (a `VisualizadorWindow`) reusarem em vez de negociar do zero.
    QApplication.setAttribute(Qt.ApplicationAttribute.AA_ShareOpenGLContexts, True)

    app = QApplication(sys.argv[:1])

    from assetdeck import i18n

    i18n.install_translator(app, cfg.get("language"))

    from assetdeck.ui import theme

    theme.apply_theme(app, theme.Variant(mode=cfg.get("theme_mode", "claro")))
    _set_app_icon(app)

    win = MainWindow(conn=conn, library_root=str(cfg.get("library_root") or ""),
                     db_path=config.db_path(), thumbs_dir=config.thumbs_dir())
    win.show()
    if not args.screenshot:
        # Fora do modo --screenshot: evita a janelinha de pré-aquecimento
        # (mesmo que fora da tela) interferir na captura determinística.
        win.prewarm_gl_viewers()
    # Depois de mostrar a janela: a biblioteca pode estar num NAS fora do ar.
    _iniciar_checagem_biblioteca(win, conn, cfg, silencioso=bool(args.screenshot))

    _schedule_screenshot(app, win, args)

    return app.exec()
