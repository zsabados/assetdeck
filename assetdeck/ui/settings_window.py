"""Janela única de configurações/ferramentas (Fatia 67), acessada pelo
ícone de engrenagem na barra de menus — substitui os 5 menus de topo
(Arquivo/Editar/Ferramentas/Configurações/Janela). Pedido do Rafael:
"todas as opções numa janela só", com categorias numa lateral (mockup
aprovado por ele antes de programar).

Não-modal (`setModal(False)`): dá pra deixar aberta enquanto mexe na
janela principal — importante pros toggles de painel/filtro, onde o
Rafael quer ver o efeito na hora, sem fechar a janela pra cada clique.

Os botões/checkboxes daqui são atribuídos DIRETO na `MainWindow` (`mw.x =
...`), não guardados só aqui dentro: é o jeito mais simples de manter
todo o código que já lia `self.group_check`/`self.render_action`/etc.
funcionando sem mudar uma linha — a Fatia 43 já tinha usado o mesmo
truque trocando QCheckBox por QAction (a API `isChecked()`/`setChecked()`/
`toggled` é idêntica); aqui é o caminho inverso, QAction/QMenu vira
QPushButton/QCheckBox comuns.

**Fatia 80 (Fase 7, Etapa 2):** cada opção deixou de ser um botão
esticado de ponta a ponta e virou uma LINHA — título, uma frase dizendo
o que faz, e o controle à direita. Antes "Assinalar previews
automaticamente por nome agora" era um botão de 460px sem explicação
nenhuma. As categorias também mudaram (mockup aprovado): "Ferramentas"
virou "Manutenção", "Geral" virou "Sistema", "Painéis e filtros" se
partiu em dois — são perguntas diferentes ("quais painéis aparecem" e "o
que a grade mostra") — e a página "Preferências", cujo único conteúdo era
um botão que abria OUTRA janela, deixou de existir: o conteúdo dela se
distribuiu entre Blender e Sistema.
"""

from __future__ import annotations

from PySide6.QtCore import QRectF, QSize, Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPixmap
from PySide6.QtWidgets import (
    QCheckBox,
    QColorDialog,
    QComboBox,
    QDialog,
    QDoubleSpinBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from assetdeck import config
from assetdeck.ui import icons, theme
from assetdeck.ui.ascii_art import desenhar_arte

# hide_preview_source (Fatia 10b): "ask" pergunta toda vez, "always"/"never"
# lembram a escolha — ver _on_asset_preview_dropped em main_window.py.
_ORIGEM_LABEL = {
    "ask": "Perguntar sempre",
    "always": "Sempre ocultar a origem",
    "never": "Nunca ocultar a origem",
}
_LABEL_ORIGEM = {v: k for k, v in _ORIGEM_LABEL.items()}

_ORIGEM_ROTULOS = list(_ORIGEM_LABEL.values())
_ORIGEM_VALORES = _LABEL_ORIGEM


def _amostra_de_cor(hex_color: str, tam: int = 18) -> QIcon:
    """Ícone de cor sólida pro botão — nunca setStyleSheet (regra do projeto)."""
    pix = QPixmap(tam, tam)
    pix.fill(QColor(hex_color))
    return QIcon(pix)


_LARGURA_BOTAO = 150


def _linha(titulo: str, descricao: str, controle: QWidget) -> QWidget:
    """Uma opção: texto à esquerda, controle à direita (Fatia 80).

    A descrição não é enfeite — é o que faltava. Um botão sozinho chamado
    "Assinalar previews automaticamente por nome agora" não diz o que vai
    acontecer com a biblioteca quando for clicado.
    """
    linha = QWidget()
    linha.setObjectName("cfgRow")
    linha.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
    lay = QHBoxLayout(linha)
    lay.setContentsMargins(10, 8, 10, 8)
    lay.setSpacing(14)

    textos = QVBoxLayout()
    textos.setContentsMargins(0, 0, 0, 0)
    textos.setSpacing(1)
    rot = QLabel(titulo)
    rot.setObjectName("cfgTitulo")
    textos.addWidget(rot)
    if descricao:
        sub = QLabel(descricao)
        sub.setObjectName("cfgDesc")
        sub.setWordWrap(True)
        textos.addWidget(sub)
    lay.addLayout(textos, 1)
    if isinstance(controle, QPushButton):
        controle.setFixedWidth(_LARGURA_BOTAO)  # todos os botões do painel com a mesma largura
    lay.addWidget(controle, 0, Qt.AlignmentFlag.AlignVCenter)
    return linha


def _indice_idioma(cfg: dict) -> int:
    """Índice do seletor de idioma para o idioma realmente em uso (config vazio = sistema)."""
    from assetdeck.i18n import get_effective_language

    return 1 if get_effective_language(cfg) == "en" else 0


def _icone_categoria(nome: str) -> QIcon:
    """Ícone da lateral de Configurações nas duas cores: cinza em repouso e
    branco quando o item está selecionado (modo Selected do QIcon). Refeito a
    cada troca de tema, porque é pintado à mão e não passa pelo QSS."""
    pal = theme.current_colors()
    icone = QIcon()
    icone.addPixmap(icons.pixmap(nome, pal["text_muted"], 15), QIcon.Mode.Normal)
    icone.addPixmap(icons.pixmap(nome, pal["on_accent"], 15), QIcon.Mode.Selected)
    return icone


def _grupo(texto: str) -> QLabel:
    rot = QLabel(texto)
    rot.setObjectName("cfgGrupo")
    return rot


class _FaixaConfiguracoes(QWidget):
    """Faixa do topo das Configurações (ref 11): a gravura ASCII inteira atrás de
    dois blocos sólidos, um com o nome da janela (lado da lateral) e outro com o
    título e o subtítulo da categoria (lado do conteúdo). Não rola com a página."""

    ALTURA = 96

    def __init__(self, largura_lateral: int) -> None:
        super().__init__()
        self.setFixedHeight(self.ALTURA)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, False)
        self._icone = QLabel()
        self._nome = QLabel(self.tr("Configurações"))
        self._nome.setObjectName("cfgFaixaNome")
        self._titulo = QLabel()
        self._titulo.setObjectName("pageTitle")
        self._descricao = QLabel()
        self._descricao.setObjectName("cfgDesc")

        bloco_lateral = QWidget()
        bloco_lateral.setObjectName("cfgBloco")
        lateral = QHBoxLayout(bloco_lateral)
        lateral.setContentsMargins(12, 0, 14, 0)
        lateral.setSpacing(8)
        lateral.addWidget(self._icone)
        lateral.addWidget(self._nome)

        bloco_pagina = QWidget()
        bloco_pagina.setObjectName("cfgBloco")
        pagina = QVBoxLayout(bloco_pagina)
        pagina.setContentsMargins(14, 6, 14, 6)
        pagina.setSpacing(0)
        pagina.addWidget(self._titulo)
        pagina.addWidget(self._descricao)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 0, 16, 0)
        layout.setSpacing(16)
        layout.addWidget(bloco_lateral, 0, Qt.AlignmentFlag.AlignVCenter)
        layout.addWidget(bloco_pagina, 1, Qt.AlignmentFlag.AlignVCenter)
        bloco_lateral.setFixedWidth(largura_lateral - 32)
        self.atualizar_icone()

    def atualizar_icone(self) -> None:
        """O ícone é pintado à mão: refeito na troca de tema."""
        self._icone.setPixmap(icons.pixmap("settings", theme.current_colors()["title"], 16))

    def definir_categoria(self, titulo: str, descricao: str) -> None:
        self._titulo.setText(titulo)
        self._descricao.setText(descricao)
        self._descricao.setVisible(bool(descricao))

    def paintEvent(self, evento) -> None:
        pintor = QPainter(self)
        desenhar_arte(pintor, QRectF(self.rect()), alfa=0.45, linhas=12)
        pintor.end()
        super().paintEvent(evento)


class SettingsWindow(QDialog):
    def __init__(self, mw, parent=None) -> None:
        super().__init__(parent)
        self._mw = mw
        self._cabecalhos: list[tuple[str, str]] = []  # (título, subtítulo) de cada página
        self.setWindowTitle(self.tr("Configurações"))
        self.setModal(False)
        self.resize(780, 520)
        self.setMinimumSize(720, 480)

        self._lista = QListWidget()
        self._lista.setObjectName("cfgLista")
        self._paginas = QStackedWidget()

        # (rótulo, ícone, construtor). O ícone é tingido à mão, então a
        # lista é reconstruída em `refresh_theme()` quando o modo troca.
        self._categorias = [
            (self.tr("Manutenção"), "refresh", self._pagina_manutencao),
            (self.tr("Blender"), "cat-modelos", self._pagina_blender),
            (self.tr("Aparência"), "palette", self._pagina_aparencia),
            (self.tr("Painéis"), "nav-pastas", self._pagina_paineis),
            (self.tr("Filtros"), "filter", self._pagina_filtros),
            (self.tr("Sistema"), "settings", self._pagina_sistema),
        ]
        for nome, icone, builder in self._categorias:
            item = QListWidgetItem(nome)
            item.setIcon(_icone_categoria(icone))
            item.setSizeHint(QSize(0, 30))
            self._lista.addItem(item)
            self._paginas.addWidget(self._rolavel(builder()))
        self._lista.currentRowChanged.connect(self._trocar_categoria)

        self._faixa = _FaixaConfiguracoes(202)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self._faixa)
        fio = QFrame()
        fio.setObjectName("cfgFaixaFio")
        fio.setFixedHeight(1)
        layout.addWidget(fio)

        corpo = QHBoxLayout()
        corpo.setContentsMargins(0, 0, 0, 0)
        corpo.setSpacing(0)
        self.nav_panel = QWidget()
        self.nav_panel.setObjectName("settingsNavPanel")
        self.nav_panel.setFixedWidth(202)
        nav_layout = QVBoxLayout(self.nav_panel)
        nav_layout.setContentsMargins(12, 12, 12, 16)
        nav_layout.setSpacing(0)
        nav_layout.addWidget(self._lista, 1)
        corpo.addWidget(self.nav_panel)
        corpo.addWidget(self._paginas, stretch=1)
        layout.addLayout(corpo, 1)
        self._lista.setCurrentRow(0)
        self._trocar_categoria(0)

    def _trocar_categoria(self, indice: int) -> None:
        """Mostra a página e troca o título da faixa do topo."""
        self._paginas.setCurrentIndex(indice)
        if 0 <= indice < len(self._cabecalhos):
            self._faixa.definir_categoria(*self._cabecalhos[indice])

    def showEvent(self, event) -> None:
        self.sync_from_config()
        super().showEvent(event)

    def sync_from_config(self) -> None:
        """Recarrega os controles a partir do config.json atual sem regravar."""
        cfg = config.load_config()
        widgets = (
            self.scan_on_startup,
            self.scan_workers,
            self.bridge_enabled,
            self.bridge_port,
            self.render_bg_strength,
            self.render_sun_energy,
            self._mw.dark_mode_action,
            self._mw.reduce_motion_check,
            self.auto_match_previews,
            self.auto_match_hide_source,
            self.hide_preview_source,
            self.language_combo,
            self.backup_keep,
        )
        for w in widgets:
            w.blockSignals(True)
        try:
            self.scan_on_startup.setChecked(bool(cfg.get("scan_on_startup", False)))
            idx_w = self.scan_workers.findData(cfg.get("scan_workers", 4))
            self.scan_workers.setCurrentIndex(idx_w if idx_w >= 0 else 2)

            self.bridge_enabled.setChecked(bool(cfg.get("bridge_enabled", True)))
            self.bridge_port.setValue(int(cfg.get("bridge_port", 45017)))

            self._render_bg_color = str(cfg.get("render_bg_color", "#959599"))
            self.render_bg_color_btn.setIcon(_amostra_de_cor(self._render_bg_color))
            self.render_bg_strength.setValue(float(cfg.get("render_bg_strength", 1.8)))
            self.render_sun_energy.setValue(float(cfg.get("render_sun_energy", 3.0)))

            self._mw.dark_mode_action.setChecked(cfg.get("theme_mode") == "escuro")
            self._mw.reduce_motion_check.setChecked(bool(cfg.get("reduce_motion", False)))

            auto_on = bool(cfg.get("auto_match_previews_by_name", False))
            self.auto_match_previews.setChecked(auto_on)
            self.auto_match_hide_source.setChecked(bool(cfg.get("auto_match_hide_source", False)))
            self.auto_match_hide_source.setEnabled(auto_on)

            idx_origem = self.hide_preview_source.findData(cfg.get("hide_preview_source", "ask"))
            if idx_origem >= 0:
                self.hide_preview_source.setCurrentIndex(idx_origem)

            self.language_combo.setCurrentIndex(_indice_idioma(cfg))
            self.backup_keep.setValue(int(cfg.get("backup_keep", 14)))
        finally:
            for w in widgets:
                w.blockSignals(False)

    def refresh_theme(self) -> None:
        self._faixa.atualizar_icone()
        """Reaplica os ícones da lateral na cor do modo atual (Fatia 80) —
        eles são tingidos em Python e não passam pelo QSS."""
        for i, (_nome, icone, _b) in enumerate(self._categorias):
            item = self._lista.item(i)
            if item is not None:
                item.setIcon(_icone_categoria(icone))

    # ---- montagem ----

    @staticmethod
    def _rolavel(pagina: QWidget) -> QWidget:
        """Cada página rola por conta própria: as de Painéis e Filtros já
        passam da altura da janela quando a biblioteca tem muitas seções."""
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.verticalScrollBar().setObjectName("cfgScroll")  # barra fina (QSS)
        scroll.setWidget(pagina)
        return scroll

    def _pagina(self, titulo: str, descricao: str = "") -> tuple[QWidget, QVBoxLayout]:
        """Página sem título próprio: o título e o subtítulo vão para a faixa do topo."""
        self._cabecalhos.append((titulo, descricao))
        pagina = QWidget()
        lay = QVBoxLayout(pagina)
        lay.setContentsMargins(24, 20, 24, 24)
        lay.setSpacing(6)
        return pagina, lay

    def _salvar(self, chave: str, valor) -> None:
        """Grava uma chave do config na hora (Fatia 80).

        A janela é NÃO-MODAL: não existe "OK/Cancelar" aqui, então cada
        controle aplica ao mudar — que é como os toggles de painel/filtro já
        se comportavam antes desta fatia.
        """
        from assetdeck import config

        cfg = config.load_config()
        cfg[chave] = valor
        config.save_config(cfg)

    # ---- categorias ----

    def _pagina_manutencao(self) -> QWidget:
        pagina, lay = self._pagina(self.tr("Manutenção"), self.tr("Indexação e organização."))
        mw = self._mw

        from assetdeck import config

        cfg = config.load_config()
        self.scan_on_startup = QCheckBox()
        self.scan_on_startup.setChecked(bool(cfg.get("scan_on_startup", False)))
        self.scan_on_startup.toggled.connect(
            lambda v: self._salvar("scan_on_startup", v))

        self.scan_workers = QComboBox()
        for quantidade in (1, 2, 4, 8):
            self.scan_workers.addItem(self.tr("%1 processo(s)").arg(quantidade), quantidade)
        valor_workers = cfg.get("scan_workers", 4)
        indice_workers = self.scan_workers.findData(valor_workers)
        self.scan_workers.setCurrentIndex(indice_workers if indice_workers >= 0 else 2)
        self.scan_workers.currentIndexChanged.connect(
            lambda indice: self._salvar(
                "scan_workers", self.scan_workers.itemData(indice)))

        mw.relocate_action = QPushButton(self.tr("Abrir…"))
        mw.relocate_action.clicked.connect(mw._relocate_lost_assets)
        btn_esquecer = QPushButton(self.tr("Esquecer…"))
        btn_esquecer.clicked.connect(mw._esquecer_assets_sumidos)
        mw.duplicates_action = QPushButton(self.tr("Procurar…"))
        mw.duplicates_action.clicked.connect(mw._find_duplicates)
        mw.purge_previews_action = QPushButton(self.tr("Analisar…"))
        mw.purge_previews_action.clicked.connect(mw._purgar_previews_orfaos)
        btn_template = QPushButton(self.tr("Aplicar…"))
        btn_template.clicked.connect(mw.tags.apply_template_dialog)
        btn_previews = QPushButton(self.tr("Rodar agora"))
        btn_previews.clicked.connect(mw._assinalar_previews_automaticamente)
        btn_props = QPushButton(self.tr("Gerenciar…"))
        btn_props.clicked.connect(mw._manage_properties)

        lay.addWidget(_grupo(self.tr("Varredura")))
        lay.addWidget(_linha(
            self.tr("Varrer a biblioteca ao abrir"),
            self.tr("Indexa a biblioteca ao iniciar. Pode levar alguns minutos."),
            self.scan_on_startup))
        lay.addWidget(_linha(
            self.tr("Processos para calcular fingerprints"),
            self.tr("Afeta arquivos novos ou alterados; a escolha vale na próxima varredura."),
            self.scan_workers))

        lay.addWidget(_grupo(self.tr("Arquivos")))
        lay.addWidget(_linha(
            self.tr("Relocalizar assets perdidos"),
            self.tr("Religa arquivos que mudaram de pasta."),
            mw.relocate_action))
        lay.addWidget(_linha(
            self.tr("Esquecer assets sumidos"),
            self.tr("Oculta da grade assets ausentes. Não altera o disco."),
            btn_esquecer))
        lay.addWidget(_linha(
            self.tr("Duplicados por conteúdo visual"),
            self.tr("Encontra imagens iguais com nomes diferentes."),
            mw.duplicates_action))
        lay.addWidget(_linha(
            self.tr("Previews órfãos"),
            self.tr("Remove previews sem asset associado."),
            mw.purge_previews_action))

        lay.addWidget(_grupo(self.tr("Organização")))
        lay.addWidget(_linha(
            self.tr("Template de tags"),
            self.tr("Aplica um conjunto de tags à biblioteca."),
            btn_template))
        lay.addWidget(_linha(
            self.tr("Assinalar previews por nome"),
            self.tr("Associa imagem e modelo com o mesmo nome."),
            btn_previews))
        lay.addWidget(_linha(
            self.tr("Propriedades customizadas"),
            self.tr("Adiciona campos como fabricante e coleção."),
            btn_props))
        lay.addStretch(1)
        return pagina

    def _pagina_blender(self) -> QWidget:
        from assetdeck import config

        pagina, lay = self._pagina(self.tr("Blender"), self.tr("Ponte e geração de capas."))
        mw = self._mw
        cfg = config.load_config()

        btn_addon = QPushButton(self.tr("Instalar…"))
        btn_addon.clicked.connect(mw._install_addon)
        btn_ajuda = QPushButton(self.tr("Como usar"))
        btn_ajuda.clicked.connect(mw._bridge_help)
        mw.render_action = QPushButton(self.tr("Gerar…"))
        mw.render_action.setObjectName("primary")
        mw.render_action.clicked.connect(mw._start_render)
        mw.cancel_render_action = QPushButton(self.tr("Parar"))
        mw.cancel_render_action.clicked.connect(mw._stop_render)
        mw.cancel_render_action.setEnabled(False)

        # Iluminação das capas (migrada do antigo PreferencesDialog na D9).
        self._render_bg_color = str(cfg.get("render_bg_color", "#959599"))
        self.render_bg_color_btn = QPushButton(self.tr("Escolher…"))
        self.render_bg_color_btn.setIcon(_amostra_de_cor(self._render_bg_color))
        self.render_bg_color_btn.clicked.connect(self._escolher_cor_luz_ambiente)

        self.render_bg_strength = QDoubleSpinBox()
        self.render_bg_strength.setRange(0.1, 10.0)
        self.render_bg_strength.setSingleStep(0.1)
        self.render_bg_strength.setValue(float(cfg.get("render_bg_strength", 1.8)))
        self.render_bg_strength.valueChanged.connect(
            lambda v: self._salvar("render_bg_strength", float(v)))

        self.render_sun_energy = QDoubleSpinBox()
        self.render_sun_energy.setRange(0.1, 20.0)
        self.render_sun_energy.setSingleStep(0.5)
        self.render_sun_energy.setValue(float(cfg.get("render_sun_energy", 3.0)))
        self.render_sun_energy.valueChanged.connect(
            lambda v: self._salvar("render_sun_energy", float(v)))

        # Vindos da antiga janela de Preferências (Fatia 80).
        self.bridge_enabled = QCheckBox()
        self.bridge_enabled.setChecked(bool(cfg.get("bridge_enabled", True)))
        self.bridge_enabled.toggled.connect(
            lambda v: self._salvar("bridge_enabled", v))
        self.bridge_port = QSpinBox()
        self.bridge_port.setRange(1024, 65535)
        self.bridge_port.setValue(int(cfg.get("bridge_port", 45017)))
        self.bridge_port.valueChanged.connect(
            lambda v: self._salvar("bridge_port", v))

        lay.addWidget(_grupo(self.tr("Conexão")))
        lay.addWidget(_linha(
            self.tr("Ponte com o Blender"),
            self.tr("Vale depois de reabrir o AssetDeck."),
            self.bridge_enabled))
        lay.addWidget(_linha(self.tr("Porta da ponte"), "", self.bridge_port))
        lay.addWidget(_linha(
            self.tr("Add-on no Blender"),
            self.tr("Instala ou atualiza o add-on receptor."),
            btn_addon))
        lay.addWidget(_linha(self.tr("Como a ponte funciona"), "", btn_ajuda))

        lay.addWidget(_grupo(self.tr("Capas dos modelos")))
        lay.addWidget(_linha(
            self.tr("Gerar capas (render)"),
            self.tr("Renderiza modelos sem capa."),
            mw.render_action))
        lay.addWidget(_linha(
            self.tr("Interromper geração"), "", mw.cancel_render_action))
        lay.addWidget(_linha(
            self.tr("Cor da luz ambiente"),
            self.tr("Vale na próxima vez que gerar capas — não precisa reabrir o app."),
            self.render_bg_color_btn))
        lay.addWidget(_linha(
            self.tr("Intensidade da luz ambiente"), "", self.render_bg_strength))
        lay.addWidget(_linha(
            self.tr("Intensidade da luz principal"), "", self.render_sun_energy))
        lay.addStretch(1)
        return pagina

    def _escolher_cor_luz_ambiente(self) -> None:
        cor = QColorDialog.getColor(
            QColor(self._render_bg_color),
            self,
            self.tr("Cor da luz ambiente"),
        )
        if cor.isValid():
            self._render_bg_color = cor.name()
            self.render_bg_color_btn.setIcon(_amostra_de_cor(self._render_bg_color))
            self._salvar("render_bg_color", self._render_bg_color)

    def _pagina_aparencia(self) -> QWidget:
        from assetdeck import config

        pagina, lay = self._pagina(self.tr("Aparência"), self.tr("Tema e movimento."))
        mw = self._mw
        mw.dark_mode_action = QCheckBox()
        mw.dark_mode_action.setChecked(
            config.load_config().get("theme_mode") == "escuro")
        mw.dark_mode_action.toggled.connect(mw._toggle_dark_mode)

        mw.reduce_motion_check = QCheckBox()
        mw.reduce_motion_check.setAccessibleName(self.tr("Reduzir movimento"))
        mw.reduce_motion_check.setChecked(
            bool(config.load_config().get("reduce_motion", False)))
        mw.reduce_motion_check.toggled.connect(mw._toggle_reduce_motion)

        lay.addWidget(_grupo(self.tr("Tema")))
        lay.addWidget(_linha(
            self.tr("Modo escuro"),
            self.tr("Aplicado imediatamente."),
            mw.dark_mode_action))
        lay.addWidget(_linha(
            self.tr("Reduzir movimento"),
            self.tr("Desativa as transições da interface."),
            mw.reduce_motion_check))
        lay.addStretch(1)
        return pagina

    def _pagina_paineis(self) -> QWidget:
        pagina, lay = self._pagina(
            self.tr("Painéis"), self.tr("Áreas visíveis na biblioteca."))
        mw = self._mw

        mw._secoes_do_menu = [
            ("pastas", self.tr("Pastas")),
            ("tags", self.tr("Tags")),
            ("colecoes", self.tr("Coleções")),
            ("smart", self.tr("Coleções inteligentes")),
        ]
        mw._panel_toggles = [
            (mw.sidebar.section_widget(chave), rotulo)
            for chave, rotulo in mw._secoes_do_menu
        ] + [(mw.details, self.tr("Painel de detalhes"))]

        mw._window_menu_actions = []
        mw._acoes_por_secao: dict[str, object] = {}
        chaves = [chave for chave, _r in mw._secoes_do_menu] + [None]

        lay.addWidget(_grupo(self.tr("Lateral")))
        for chave, (widget, rotulo) in zip(chaves, mw._panel_toggles):
            check = QCheckBox()
            check.setChecked(True)
            if chave is None:
                check.toggled.connect(widget.setVisible)
                lay.addWidget(_grupo(self.tr("Direita")))
            else:
                check.toggled.connect(
                    lambda visivel, k=chave: mw.sidebar.set_section_visible(k, visivel)
                )
                mw._acoes_por_secao[chave] = check
            mw._window_menu_actions.append(check)
            lay.addWidget(_linha(rotulo, "", check))

        # Rail → aqui: sem isto, desligar uma seção pelo ícone deixaria o
        # checkbox marcado, mentindo sobre o estado.
        mw.sidebar.rail.section_toggled.connect(mw._on_secao_alternada_pelo_rail)

        btn_restaurar = QPushButton(self.tr("Restaurar"))
        btn_restaurar.clicked.connect(mw._restaurar_layout)
        lay.addWidget(_grupo(self.tr("Layout")))
        lay.addWidget(_linha(
            self.tr("Restaurar layout padrão"),
            self.tr("Restaura tamanhos e visibilidade padrão."),
            btn_restaurar))
        lay.addStretch(1)
        return pagina

    def _pagina_filtros(self) -> QWidget:
        from assetdeck import config

        pagina, lay = self._pagina(
            self.tr("Filtros"), self.tr("Preferências de exibição."))
        mw = self._mw
        cfg = config.load_config()

        mw.group_check = QCheckBox()
        mw.group_check.setChecked(True)
        mw.group_check.toggled.connect(
            lambda c: (mw.model.set_expand_sets(not c), mw.refresh_count())
        )
        mw.fav_check = QCheckBox()
        mw.fav_check.toggled.connect(lambda _c: mw._apply_filters())
        mw.deps_check = QCheckBox()
        mw.deps_check.toggled.connect(lambda _c: mw._apply_filters())
        mw.hidden_check = QCheckBox()
        mw.hidden_check.toggled.connect(lambda _c: mw._apply_filters())
        mw.missing_check = QCheckBox()
        mw.missing_check.toggled.connect(lambda _c: mw._apply_filters())

        lay.addWidget(_grupo(self.tr("O que aparece na grade")))
        lay.addWidget(_linha(
            self.tr("Agrupar PBR"),
            self.tr("Agrupa os mapas de cada material."),
            mw.group_check))
        lay.addWidget(_linha(
            self.tr("Só favoritos"), self.tr("Oculta assets não favoritados."), mw.fav_check))
        lay.addWidget(_linha(
            self.tr("Mostrar dependências"),
            self.tr("Inclui texturas associadas aos modelos."),
            mw.deps_check))
        lay.addWidget(_linha(
            self.tr("Mostrar assets sumidos"),
            self.tr("Arquivos não encontrados na última varredura."),
            mw.missing_check))
        lay.addWidget(_linha(
            self.tr("Mostrar ocultos"),
            self.tr("Inclui imagens usadas como previews."),
            mw.hidden_check))

        # Vindos da antiga janela de Preferências (Fatia 80).
        self.auto_match_previews = QCheckBox()
        self.auto_match_previews.setChecked(
            bool(cfg.get("auto_match_previews_by_name", False)))
        self.auto_match_previews.toggled.connect(self._on_auto_match)

        self.auto_match_hide_source = QCheckBox()
        self.auto_match_hide_source.setChecked(
            bool(cfg.get("auto_match_hide_source", False)))
        # Só faz sentido com o de cima ligado — ocultar a origem de um
        # casamento que não acontece não quer dizer nada.
        self.auto_match_hide_source.setEnabled(self.auto_match_previews.isChecked())
        self.auto_match_hide_source.toggled.connect(
            lambda v: self._salvar("auto_match_hide_source", v))

        self.hide_preview_source = QComboBox()
        _itens_origem = [
            ("ask", self.tr("Perguntar sempre")),
            ("always", self.tr("Sempre ocultar a origem")),
            ("never", self.tr("Nunca ocultar a origem")),
        ]
        for val, rotulo in _itens_origem:
            self.hide_preview_source.addItem(rotulo, val)
        atual = cfg.get("hide_preview_source", "ask")
        for i in range(self.hide_preview_source.count()):
            if self.hide_preview_source.itemData(i) == atual:
                self.hide_preview_source.setCurrentIndex(i)
                break
        self.hide_preview_source.currentIndexChanged.connect(
            lambda i: self._salvar("hide_preview_source", self.hide_preview_source.itemData(i)))

        lay.addWidget(_grupo(self.tr("Previews automáticos")))
        lay.addWidget(_linha(
            self.tr("Assinalar previews por nome igual"),
            self.tr("Associa imagens e modelos com nomes iguais."),
            self.auto_match_previews))
        lay.addWidget(_linha(
            self.tr("Ocultar a imagem usada como preview"),
            self.tr("Oculta da grade a imagem usada como preview."),
            self.auto_match_hide_source))
        lay.addWidget(_linha(
            self.tr("Ao usar imagem da biblioteca como preview"),
            self.tr("Pergunta, oculta ou mantém a imagem."),
            self.hide_preview_source))
        lay.addStretch(1)
        return pagina

    def _on_auto_match(self, ligado: bool) -> None:
        self._salvar("auto_match_previews_by_name", ligado)
        self.auto_match_hide_source.setEnabled(ligado)

    def _pagina_sistema(self) -> QWidget:
        from assetdeck import config

        pagina, lay = self._pagina(
            self.tr("Sistema"), self.tr("Idioma, pastas e backups."))
        mw = self._mw
        cfg = config.load_config()

        # Seletor de idioma (migrado do antigo PreferencesDialog na D9).
        self.language_combo = QComboBox()
        self.language_combo.addItem("Português", "pt_BR")
        self.language_combo.addItem("English", "en")
        self.language_combo.setCurrentIndex(_indice_idioma(cfg))
        self.language_combo.currentIndexChanged.connect(
            lambda i: self._salvar("language", self.language_combo.itemData(i)))

        lay.addWidget(_grupo(self.tr("Idioma")))
        lay.addWidget(_linha(
            self.tr("Idioma da interface"),
            self.tr("Vale depois de reabrir o AssetDeck."),
            self.language_combo))

        btn_config = QPushButton(self.tr("Abrir"))
        btn_config.clicked.connect(mw._abrir_pasta_config)
        btn_logs = QPushButton(self.tr("Abrir"))
        btn_logs.clicked.connect(mw._abrir_pasta_logs)

        lay.addWidget(_grupo(self.tr("Pastas")))
        lay.addWidget(_linha(
            self.tr("Configuração"), str(config.config_dir()), btn_config))
        lay.addWidget(_linha(self.tr("Logs"), str(config.logs_dir()), btn_logs))

        # Vindo da antiga janela de Preferências (Fatia 80).
        self.backup_keep = QSpinBox()
        self.backup_keep.setRange(1, 90)
        self.backup_keep.setValue(int(cfg.get("backup_keep", 14)))
        self.backup_keep.setSuffix(self.tr(" dias"))
        self.backup_keep.valueChanged.connect(
            lambda v: self._salvar("backup_keep", v))

        lay.addWidget(_grupo(self.tr("Backups do banco")))
        lay.addWidget(_linha(
            self.tr("Manter backups diários"),
            self.tr("Mantém um por dia e remove os mais antigos."),
            self.backup_keep))

        btn_sair = QPushButton(self.tr("Sair"))
        btn_sair.setObjectName("danger")
        btn_sair.clicked.connect(mw.close)
        # Zona própria (Fatia 80): antes "Sair do AssetDeck" ficava encostado
        # em "Abrir pasta de logs" — a ação que fecha o app não devia dividir
        # bloco com um utilitário.
        rot_risco = _grupo(self.tr("Zona de risco"))
        rot_risco.setObjectName("cfgGrupoRisco")
        lay.addWidget(rot_risco)
        lay.addWidget(_linha(
            self.tr("Sair do AssetDeck"),
            self.tr("Salva o estado da janela e fecha o app."),
            btn_sair))
        lay.addStretch(1)
        return pagina
