"""CategoryBar (Fatia 31 refeita): fileira de botões por categoria.

Substitui o test_type_filter.py — o widget antigo (um botão só, sem
rótulo) foi reprovado pelo Rafael na tela.
"""

import pytest

from assetdeck.ui.categories import CATEGORIES, category_of
from assetdeck.ui.category_bar import CategoryBar

CONTAGEM = {"modelos": 85, "materiais": 127, "imagens": 148,
            "hdris": 7, "vetores": 14, "documentos": 0}
EXTS = {"modelos": {"blend": 85}, "imagens": {"jpg": 122, "png": 25, "tiff": 1}}


@pytest.fixture
def barra(qapp):
    b = CategoryBar()
    for key, botao in b.buttons.items():
        botao.reload(EXTS.get(key, {}), CONTAGEM[key])
    b.update_counts(CONTAGEM)
    return b


def test_um_botao_por_categoria(barra):
    assert list(barra.buttons) == [c.key for c in CATEGORIES]


def test_botao_mostra_nome_e_contagem_em_todos_os_estados(barra):
    """Redesign v2: cada chip exibe sempre o ícone, o nome e a contagem em mono."""
    botao = barra.buttons["modelos"]
    assert botao.text().strip() == "Modelos"
    assert botao._count_label.text() == "85"
    assert barra.all_btn.isChecked() is True
    assert barra.all_btn._count_label.text() == str(sum(CONTAGEM.values()))
    assert botao.toolTip() == "Modelos — 85 assets (todas as extensões)"


def test_chip_tudo_desmarca_categorias_e_acompanha_selecao(barra):
    botao = barra.buttons["modelos"]
    botao.setChecked(True)
    assert botao.text().strip() == "Modelos"
    assert botao._count_label.text() == "85"
    assert barra.all_btn.isChecked() is False

    barra.all_btn.click()
    assert botao.isChecked() is False
    assert barra.all_btn.isChecked() is True


def _imagem_do_icone(botao):
    """A IMAGEM do ícone, não o `cacheKey()`.

    `cacheKey()` é por instância de QIcon: `icons.icon()` devolve um QIcon
    novo a cada chamada, então comparar cacheKey acusa "mudou" mesmo quando a
    cor é idêntica — um teste que passa sozinho, sem provar nada.
    """
    return botao.icon().pixmap(20, 20).toImage()


def test_o_icone_acompanha_o_estado_do_botao(barra):
    """O QSS pinta o TEXTO do botão marcado de destaque, mas `color:` não
    alcança um QIcon: sem retingir em Python, a pastilha ativa ficava com o
    nome azul e o glifo cinza ao lado, parecendo desligada pela metade."""
    botao = barra.buttons["modelos"]
    desligado = _imagem_do_icone(botao)

    botao.setChecked(True)
    assert _imagem_do_icone(botao) != desligado, "o ícone não mudou de cor"

    botao.setChecked(False)
    assert _imagem_do_icone(botao) == desligado


def test_tooltip_lista_as_extensoes_marcadas(barra):
    barra.buttons["imagens"]._ext_checks["jpg"].setChecked(True)
    assert barra.buttons["imagens"].toolTip() == "Imagens — 148 assets (.jpg)"


def test_categoria_vazia_fica_desabilitada(barra):
    assert barra.buttons["documentos"].isEnabled() is False
    assert barra.buttons["modelos"].isEnabled() is True


def test_sem_selecao_nao_filtra_nada(barra):
    assert barra.selection() == []


def test_marcar_categoria_seleciona_os_tipos_dela(barra):
    barra.buttons["imagens"].setChecked(True)
    assert barra.selection() == [
        {"asset_types": ["texture", "cutout"], "extensions": []}
    ]


def test_marcar_extensao_liga_a_categoria_sozinha(barra):
    """Escolher .jpg sem a categoria ligada deixaria o filtro inerte."""
    botao = barra.buttons["imagens"]
    assert botao.isChecked() is False
    botao._ext_checks["jpg"].setChecked(True)

    assert botao.isChecked() is True
    assert barra.selection() == [
        {"asset_types": ["texture", "cutout"], "extensions": ["jpg"]}
    ]


def test_duas_categorias_ao_mesmo_tempo_nao_misturam_extensao(barra):
    barra.buttons["imagens"]._ext_checks["jpg"].setChecked(True)
    barra.buttons["modelos"].setChecked(True)

    assert barra.selection() == [
        {"asset_types": ["model", "scene"], "extensions": []},
        {"asset_types": ["texture", "cutout"], "extensions": ["jpg"]},
    ]


def test_set_selection_restaura_sem_emitir_changed(barra):
    recebidos = []
    barra.changed.connect(lambda: recebidos.append(1))

    barra.set_selection([{"asset_types": ["texture"], "extensions": ["png"]}])

    assert barra.buttons["imagens"].isChecked() is True
    assert barra.buttons["imagens"].selected_extensions() == ["png"]
    assert recebidos == []


def test_set_selection_from_types_mapeia_query_antiga(barra):
    """Smart Collection salva antes da Fatia 31 só tem asset_types crus."""
    barra.set_selection_from_types(["texture"])
    assert barra.buttons["imagens"].isChecked() is True
    assert barra.buttons["modelos"].isChecked() is False


def test_limpar_extensoes_mantem_a_categoria(barra):
    botao = barra.buttons["imagens"]
    botao._ext_checks["jpg"].setChecked(True)
    botao._clear_extensions()

    assert botao.isChecked() is True
    assert botao.selected_extensions() == []


def test_update_counts_so_mexe_no_numero(barra):
    barra.buttons["imagens"]._ext_checks["jpg"].setChecked(True)
    barra.update_counts({**CONTAGEM, "imagens": 3})

    assert barra.buttons["imagens"].toolTip() == "Imagens — 3 assets (.jpg)"
    assert barra.buttons["imagens"].selected_extensions() == ["jpg"]


def test_todo_asset_type_do_schema_cai_em_uma_categoria():
    """Trava contra tipo novo no schema ficar órfão da barra."""
    do_schema = {"texture", "pbr_set", "hdri", "cutout", "reference", "model",
                 "scene", "vector", "ies", "lut", "psd", "other"}
    for t in do_schema:
        assert category_of(t) is not None, f"{t} não tem categoria"

    cobertos = [t for c in CATEGORIES for t in c.asset_types]
    assert sorted(cobertos) == sorted(do_schema)  # nenhum tipo em duas categorias


def test_outros_programas_caem_em_modelos(qapp):
    """Fatia 37: .rvt/.skp/.usd*/.abc entram como asset_type='model' no
    scanner — prova de ponta a ponta que caem na categoria certa sem
    precisar tocar em categories.py."""
    from pathlib import Path

    from assetdeck.indexer.scanner import classify

    for nome in ("Projeto.rvt", "fachada.skp", "cena.usd", "cena.usda",
                 "cena.usdc", "cena.usdz", "anim.abc"):
        tipo = classify(Path(nome))
        assert category_of(tipo).key == "modelos", f"{nome} -> {tipo}"


def test_contagem_de_seis_digitos_fica_dentro_da_pastilha(qapp):
    """Bug na tela: a moldura do chip era desenhada só até onde começava o
    número, e a contagem saía pela borda ("Tudo 140"). Com a biblioteca de
    70k+ o número tem 5 ou 6 dígitos. Prova por pixel: logo à direita da
    contagem, o chip marcado tem que estar pintado com o acento, não vazado."""
    from PySide6.QtGui import QColor

    from assetdeck.ui import theme

    b = CategoryBar()
    b.setStyleSheet(theme.build_qss())
    for botao in b.buttons.values():
        botao.reload({}, 0)
    b.update_counts({"modelos": 123456, "materiais": 654321, "imagens": 0,
                     "hdris": 0, "vetores": 0, "documentos": 0})
    b.resize(1400, 40)
    b.show()
    qapp.processEvents()

    acento = QColor(theme.current_colors()["accent"]).name()
    for botao in (b.all_btn, b.buttons["modelos"]):
        botao.setChecked(True)
        qapp.processEvents()
        img = botao.grab().toImage()
        x = botao._count_label.geometry().right() + 2
        y = botao.height() // 2
        assert QColor(img.pixelColor(x, y)).name() == acento, botao.text()
