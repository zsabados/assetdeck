"""Seletor de pasta: lista as pastas-pai de montagem que existem."""

import sys

import pytest

from assetdeck.ui.escolher_pasta import pastas_de_montagem


@pytest.mark.skipif(not sys.platform.startswith("linux"), reason="só Linux")
def test_so_devolve_pastas_que_existem(tmp_path):
    existe = tmp_path / "mnt"
    existe.mkdir()
    assert pastas_de_montagem([existe, tmp_path / "nao-existe"]) == [existe]


def test_fora_do_linux_nao_acrescenta_nada(monkeypatch, tmp_path):
    monkeypatch.setattr(sys, "platform", "win32")
    assert pastas_de_montagem([tmp_path]) == []
