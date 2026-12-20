"""Categorias da barra de filtro (Fatia 31).

Agrupa os `asset_type` do schema em rótulos que fazem sentido pro Rafael —
`pbr_set`/`other` viram "Materiais", `ies`/`lut`/`psd`/`reference` viram
"Documentos". É mapa de UI: o banco continua guardando o asset_type cru.
"""

from __future__ import annotations

from typing import NamedTuple


class Category(NamedTuple):
    key: str
    label: str
    icon: str
    asset_types: tuple[str, ...]


CATEGORIES: tuple[Category, ...] = (
    Category("modelos", "Modelos", "cat-modelos", ("model", "scene")),
    Category("materiais", "Materiais", "cat-materiais", ("pbr_set", "other")),
    Category("imagens", "Imagens", "cat-imagens", ("texture", "cutout")),
    Category("hdris", "HDRIs", "cat-hdris", ("hdri",)),
    Category("vetores", "Vetores", "cat-vetores", ("vector",)),
    Category("documentos", "Documentos", "cat-documentos",
             ("reference", "psd", "ies", "lut")),
)

BY_KEY: dict[str, Category] = {c.key: c for c in CATEGORIES}

def category_of(asset_type: str) -> Category | None:
    """Em qual categoria este asset_type cai (None se for tipo desconhecido)."""
    for c in CATEGORIES:
        if asset_type in c.asset_types:
            return c
    return None


def nome_categoria(key: str) -> str:
    """Nome traduzido da categoria. Strings literais: o lupdate só acha o que está
    escrito direto no `translate`, não o que vem de variável."""
    from PySide6.QtCore import QCoreApplication

    nomes = {
        "modelos": QCoreApplication.translate("Categories", "Modelos"),
        "materiais": QCoreApplication.translate("Categories", "Materiais"),
        "imagens": QCoreApplication.translate("Categories", "Imagens"),
        "hdris": QCoreApplication.translate("Categories", "HDRIs"),
        "vetores": QCoreApplication.translate("Categories", "Vetores"),
        "documentos": QCoreApplication.translate("Categories", "Documentos"),
    }
    return nomes.get(key, key)


def _nome_tipo(asset_type: str) -> str:
    """Nome traduzido de cada tipo cru do schema (literais para o lupdate)."""
    from PySide6.QtCore import QCoreApplication

    nomes = {
        "model": QCoreApplication.translate("Categories", "Modelo 3D"),
        "scene": QCoreApplication.translate("Categories", "Cena 3D"),
        "pbr_set": QCoreApplication.translate("Categories", "Material PBR"),
        "other": QCoreApplication.translate("Categories", "Outro material"),
        "texture": QCoreApplication.translate("Categories", "Textura"),
        "cutout": QCoreApplication.translate("Categories", "Recorte"),
        "hdri": QCoreApplication.translate("Categories", "HDRI"),
        "vector": QCoreApplication.translate("Categories", "Vetor"),
        "reference": QCoreApplication.translate("Categories", "Referência"),
        "psd": QCoreApplication.translate("Categories", "Photoshop"),
        "ies": QCoreApplication.translate("Categories", "Perfil IES"),
        "lut": QCoreApplication.translate("Categories", "LUT"),
    }
    return nomes.get(asset_type, asset_type)


def type_label_of(asset_type: str) -> str:
    """Rótulo de tela mais específico que a categoria de filtro."""
    return _nome_tipo(asset_type)
