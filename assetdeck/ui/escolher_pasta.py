"""Seletor de pasta que mostra onde o Linux monta discos e NAS.

O diálogo do Qt só lista no painel lateral a home e os volumes já montados.
Um NAS no fstab com `x-systemd.automount` (ex.: /mnt/nas) só é montado no
primeiro acesso, então nunca aparecia. Aqui acrescentamos as pastas-pai
(/mnt, /media, /run/media/<usuário>) sem olhar o que há dentro delas: abrir
a subpasta é que dispara a montagem, e uma montagem de rede fora do ar não
pode travar o diálogo.
"""

from __future__ import annotations

import getpass
import sys
from pathlib import Path


def pastas_de_montagem(candidatas: list[Path] | None = None) -> list[Path]:
    """Pastas-pai de montagem que existem nesta máquina (só Linux)."""
    if not sys.platform.startswith("linux"):
        return []
    if candidatas is None:
        candidatas = [Path("/mnt"), Path("/media"), Path("/run/media") / getpass.getuser()]
    return [p for p in candidatas if p.is_dir()]


def escolher_pasta(parent, titulo: str, inicio: str) -> str:
    """Como QFileDialog.getExistingDirectory, com as pastas de montagem na lateral.

    Devolve "" se o usuário cancelar.
    """
    from PySide6.QtCore import QUrl
    from PySide6.QtWidgets import QFileDialog

    dialogo = QFileDialog(parent, titulo, inicio)
    dialogo.setFileMode(QFileDialog.FileMode.Directory)
    dialogo.setOption(QFileDialog.Option.ShowDirsOnly, True)
    montagens = pastas_de_montagem()
    if montagens:
        # setSidebarUrls só vale no diálogo do Qt, não no nativo do desktop.
        dialogo.setOption(QFileDialog.Option.DontUseNativeDialog, True)
        urls = dialogo.sidebarUrls()
        urls += [QUrl.fromLocalFile(str(p)) for p in montagens]
        dialogo.setSidebarUrls(urls)
    if dialogo.exec() != QFileDialog.DialogCode.Accepted:
        return ""
    return dialogo.selectedFiles()[0]
