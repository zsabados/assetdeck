"""Gravura ASCII oficial: recorte denso com os glifos certos e cabeçalhos que a usam."""

from assetdeck.ui import ascii_art


def test_recorte_tem_12_linhas_iguais_so_com_glifos_da_arte_oficial():
    linhas = ascii_art.ARTE_DENSA
    assert len(linhas) == 12
    assert len({len(linha) for linha in linhas}) == 1
    texto = "".join(linhas)
    assert set(texto) <= set("+#·@ ")
    assert texto.count(" ") <= 0.02 * len(texto)  # denso: quase sem espaço vazio
    for glifo in "+#·":
        assert glifo in texto


def test_cabecalho_ascii_tem_altura_para_tres_linhas(qapp):
    cabecalho = ascii_art.CabecalhoAscii("Título")
    assert cabecalho.minimumHeight() >= 3 * 8
    assert cabecalho.text() == "Título"
