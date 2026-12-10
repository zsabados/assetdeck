"""Gravura ASCII oficial: recorte denso com os glifos certos e cabeçalhos que a usam."""

from assetdeck.ui import ascii_art


def test_recorte_tem_6_linhas_iguais_so_com_glifos_da_arte_oficial():
    linhas = ascii_art.ARTE_DENSA
    assert len(linhas) == 6
    assert len({len(linha) for linha in linhas}) == 1
    assert set("".join(linhas)) <= set("+#·@")
    assert "+" in "".join(linhas) and "#" in "".join(linhas)


def test_cabecalho_ascii_tem_altura_para_tres_linhas(qapp):
    cabecalho = ascii_art.CabecalhoAscii("Título")
    assert cabecalho.minimumHeight() >= 3 * 8
    assert cabecalho.text() == "Título"
