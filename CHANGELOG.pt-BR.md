# Changelog

[English](CHANGELOG.md) | Português (Brasil)

Todas as alterações notáveis neste projeto serão documentadas neste arquivo.

O formato é baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/),
e este projeto adere ao [Versionamento Semântico](https://semver.org/lang/pt-BR/).

## [Unreleased]

## [0.2.2] - 2026-12-21

### Adicionado
- Painel de detalhes: arraste a alça sob a imagem de prévia para deixá-la mais alta (até 160 px a mais, nunca mais larga que o painel). Duplo clique volta ao padrão. A altura fica salva.

### Alterado
- Os controles seguem uma escala só: botões e campos de 32 px, ícones de 16 px, pílulas de 25 px na barra superior. Os botões Favoritos e Configurações no pé da lateral, e os de voltar, avançar e subir, seguem a mesma escala.
- A faixa de Configurações tem a mesma altura da barra superior, com o título numa pílula pequena.

### Corrigido
- Os botões das pontas do filtro de tipo mantêm a borda do grupo ao passar o mouse e ao ficar marcados.
- O tipo "Documentos" marcado não é mais cortado a 1280 px.
- A imagem de prévia e as informações abaixo acompanham a largura do painel ao estreitá-lo.

## [0.2.1] - 2026-12-20

### Alterado
- O bloco da marca no canto da barra superior saiu; a gravura ASCII começa na borda da janela.
- Configurações: a faixa mostra só o título "Configurações" e ficou mais baixa; os títulos de cada página saíram.
- O botão Favoritos virou um botão pequeno, só com o ícone, no pé da lateral, ao lado de Configurações. As listas de pastas, tags e coleções ganham a altura liberada.
- O painel de detalhes pode ser alargado até 400 px (era 280 px).

### Corrigido
- Os nomes dos tipos de asset no popup de filtros e duas dicas de filtro estão traduzidos em inglês.
- As bolinhas de cor no popup do filtro de cor não encostam mais na borda do popup.

## [0.2.0] - 2026-12-10

### Alterado
- Novo visual (substitui as cores e os detalhes de cabeçalho dos passos D1 a D8 abaixo onde houver diferença): fontes Inter e JetBrains Mono, botões e item ativo da lateral em azul com texto branco, controles de 32 px, textos mais claros, só o ícone na barra superior, gravura ASCII na barra superior, nos cabeçalhos de diálogo e numa faixa larga em Configurações, e o controle de tamanho das miniaturas na linha dos filtros.
- Redesign visual, primeira etapa (D1): o destaque passa a ser azul (claro e escuro). Texto sobre o azul é escuro, para manter contraste AA. A pastilha de item ativo continua cinza, com texto escuro. Avisos passam de âmbar para cinza. Novos tokens de tema para contorno de controle e raios de item, menu e diálogo (ainda sem uso na tela).
- Redesign visual, controles e foco (D2): botões, pílulas de filtro e campos têm contorno mais suave em repouso e mais forte no hover. O anel de foco do teclado é azul nos dois modos. No botão principal (azul) o anel de foco é escuro, porque um anel azul não apareceria sobre ele.
- Redesign visual, barra superior (D3): a barra superior tem 42 px de altura (antes 58 px). A marca e o seletor de biblioteca continuam centralizados nela.
- Redesign visual, cabeçalho da página (D4): a linha de navegação acima da grade não repete mais o nome da biblioteca. Ela mostra só o caminho ("Toda a biblioteca" na raiz, depois "Modelos › Cadeiras" dentro de pastas). O nome continua no título da página, e o caminho completo fica na dica de ferramenta.
- Redesign visual, cabeçalho da grade: na raiz da biblioteca, o título "Toda a biblioteca" acima da grade fica oculto. O controle de tamanho continua na mesma linha. Dentro de uma pasta, ainda aparece "Nesta pasta". Sem biblioteca, a linha de navegação fica vazia.
- Redesign visual, lateral (D5): os títulos de grupo (Pastas, Tags, Coleções, Smart Collections) são cinza secundário, 11 px, peso 600, e os contadores têm peso normal. As linhas de pastas, tags, coleções e smart collections e os botões de navegação da lateral têm raio de 5 px. O item selecionado continua em pastilha cinza.
- Redesign visual, painel de detalhes (D6): o painel tem 264 px de largura por padrão (antes 244). Os rótulos da ficha técnica ficam numa coluna fixa de 88 px, com os valores alinhados à direita. Uma largura salva no padrão antigo (244) passa para a nova na próxima abertura; qualquer outra largura que você tiver escolhido é mantida.
- Redesign visual, campos de propriedade (D6, pendência): no painel de detalhes, os campos de propriedade não têm contorno em repouso e mostram o contorno ao passar o mouse. O fundo deles continua visível em repouso, nos dois modos. O foco do teclado desenha um contorno azul de 2 px sem mudar o tamanho do campo.
- Redesign visual, barra de status (D7): a barra tem 26 px de altura (antes 34). Recados curtos somem em 4 segundos. Recados sobre algo que ainda está em andamento (checagem da biblioteca, varredura, geração de capas, encerramento durante a varredura) e erros que pedem ação ficam até o estado mudar. Um recado curto mostrado nesse meio tempo não apaga esses recados: o estado volta quando o recado curto some.
- Redesign visual, painel de detalhes: o conteúdo não é mais cortado na borda direita quando os campos de propriedade estão abertos. Nomes longos de propriedade são cortados com reticências (o nome inteiro fica na dica de ferramenta), e o campo desce para baixo do rótulo quando não cabe. Vale na largura padrão e no mínimo de 224 px.
- Redesign visual, menus (D8): menus de contexto, popups dos filtros e categorias da barra e popups de combo têm cantos de 9 px; os itens, cantos de 5 px. Os cantos continuam desenhados só pelo tema, então num desktop sem compositor eles podem aparecer retos.
- Redesign visual, diálogos e janela única de configurações (D9): diálogos usam raio inferior de 12 px e verbos nos botões no lugar de "OK", "Sim" e "Não" genéricos (incluindo confirmações e entradas de texto), com Cancelar como padrão seguro em ações destrutivas. O seletor de cores do sistema e os diálogos de arquivo não mudaram e continuam com "OK". O diálogo separado de Preferências foi incorporado à janela de Configurações: a iluminação das capas fica em Blender e o seletor de idioma em Sistema, e cada alteração recarrega a configuração atual antes de salvar.

### Corrigido
- Renomear em lote: Enter volta a renomear quando o botão Renomear está habilitado.
- Configurações: o seletor de idioma mostra o idioma em uso quando o idioma salvo está vazio (segue o sistema). Antes, mostrava Português em sistema em inglês.
- As setas dos campos de data e de número (painel de detalhes e configurações) são desenhadas nas cores do tema. Antes eram um bloco branco com borda escura. Um campo de número de propriedade não alarga mais o painel: um valor muito longo é cortado na borda de um painel estreito.
- A janela agora abre na hora mesmo quando a pasta da biblioteca está num compartilhamento de rede fora do ar. A checagem da biblioteca roda em segundo plano; os diálogos de "biblioteca mudou de lugar" ou "não encontrada" aparecem sobre a janela quando ela termina, e a varredura automática só começa depois que a biblioteca é confirmada.
- Varrer um ponto de montagem vazio não marca mais todos os assets como sumidos.

## [0.1.2] - 2026-12-02

### Corrigido
- O seletor de pasta lista `/mnt`, `/media` e `/run/media/<usuário>` na lateral, no Linux, para dar para escolher NAS e discos montados sob demanda (fstab `x-systemd.automount`).

## [0.1.1] - 2026-12-02

### Corrigido
- Sessões Wayland: o app abre pelo XWayland (`xcb;wayland`) quando `WAYLAND_DISPLAY` e `DISPLAY` existem, para a janela aparecer. `QT_QPA_PLATFORM` definido pelo usuário continua valendo.
- Pasta de rede da biblioteca que não responde não trava mais a abertura; a checagem espera no máximo 30 s e mostra o diálogo de "não encontrada".
- Previews idênticos passam a ocupar um único arquivo em disco.
- O teste de prioridade da varredura não falha mais em sistemas cuja sessão começa com nice negativo (ex.: CachyOS).

### Alterado
- Dependências atualizadas: opencv-python-headless 5.1.0.95, numpy 2.5.5, OpenEXR 3.5.5.
- As releases de Linux passam a incluir também um AppImage.

## [0.1.0] - 2026-10-31

### Adicionado
- Gerenciador de assets 2D e 3D local para Linux, Windows e macOS (texturas, HDRIs, modelos 3D, materiais PBR, LUTs, perfis de luz IES e vetores).
- Filosofia 100% offline: sem telemetria, sem contas de usuário e sem dependência de serviços externos ou nuvem.
- Biblioteca de arquivos estritamente somente-leitura por padrão, garantindo que o acervo original não seja modificado sem autorização explícita.
- Indexação e varredura de diretórios em segundo plano acionada sob demanda pelo usuário.
- Agrupamento automático de texturas de conjuntos de materiais PBR (`_basecolor`, `_normal`, `_roughness`, etc.) em um único card na grade.
- Geração e cache de miniaturas de alta qualidade, incluindo suporte a tonemap para imagens de alto alcance dinâmico (`.hdr` e `.exr`).
- Detecção de duplicatas por hash perceptual de conteúdo visual (identifica imagens semelhantes mesmo com redimensionamento ou mudança de formato).
- Sistema de organização com tags hierárquicas (com suporte a cores e apelidos), coleções manuais, coleções inteligentes por regras de filtro, favoritos e avaliação por estrelas.
- Armazenamento de metadados em banco de dados SQLite local, com rotina de backup automático e espelho `.json` sidecar ao lado de cada asset para recuperação de dados.
- Busca avançada por texto com operadores booleanos (`E`, `OU`, `NÃO`) e filtragem combinada por tipo de asset, extensão de arquivo, avaliação, resolução e cor dominante.
- Visualizador interativo integrado de HDRIs (projeção esférica 360° e esfera de reflexo espelhada) e modelos 3D (`.blend`, `.fbx`, `.obj`) com órbita de câmera e enquadramento.
- Associação automática de arquivos de capa a modelos 3D por correspondência de nome (`Cadeira.blend` + `Cadeira.jpg`) e suporte a variações numeradas.
- Ferramenta de renomeação em lote de arquivos com regras de substituição de texto e pré-visualização das alterações em disco.
- Funcionalidade de movimentação de assets arrastando cards da grade para pastas da árvore, movendo dependências (texturas e sidecars) com diálogo de confirmação.
- Ponte local com o Blender via socket TCP em `127.0.0.1` com autenticação por token seguro:
  - Add-on do Blender para inserção direta de HDRIs no World, materiais PBR com node groups configurados e modelos por Append/Link.
  - Renderização headless de capas e miniaturas diretamente através do executável do Blender.
- Suporte a múltiplos diretórios raiz de biblioteca com seletor rápido no topo da janela.
- Interface gráfica construída em PySide6/Qt com suporte nativo a modo claro e modo escuro.
