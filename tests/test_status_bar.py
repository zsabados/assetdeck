"""Barra de status (Redesign D7): recado some, estado em andamento volta."""

from PySide6.QtTest import QTest

from assetdeck.ui.status_bar import BarraDeStatus


def test_recado_passageiro_some_e_o_estado_em_andamento_volta(qapp):
    barra = BarraDeStatus()
    barra.showMessage("recado comum")
    assert barra._fim.interval() == 4000  # 4 s, o tempo do requisito D7
    barra.clearMessage()
    barra.showMessage("Indexando… 3/10", 0)
    barra.showMessage("Propriedade salva", 40)
    assert barra.currentMessage() == "Propriedade salva"

    QTest.qWait(200)
    assert barra.currentMessage() == "Indexando… 3/10"

    barra.clearMessage()
    barra.showMessage("Propriedade salva", 40)
    QTest.qWait(200)
    assert barra.currentMessage() == ""
