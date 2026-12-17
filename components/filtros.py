"""Filtros horizontales del dashboard."""

import pandas as pd
import streamlit as st

from core.config import ULTIMO_MES_DATOS
from services.data import etiqueta_mes


def mostrar_filtros(catalogos: dict[str, pd.DataFrame],
                    tiendas_activas: list[int]) -> dict:
    """Dibuja los filtros en una fila y devuelve la selección.

    Args:
        catalogos: Catálogos de tiendas y categorías.
        tiendas_activas: IDs de tienda con ventas.

    Returns:
        Diccionario con tiendas, categorías y rango de meses.
    """
    nom_tienda = catalogos["tiendas"].set_index("shop_id")["etiqueta"]
    nom_cat = catalogos["categorias"].set_index(
        "item_category_id")["etiqueta"]
    col1, col2, col3 = st.columns([2, 2, 3])
    tiendas = col1.multiselect(
        "Tienda", options=tiendas_activas,
        format_func=lambda i: nom_tienda.get(i, str(i)),
        placeholder="Todas las tiendas",
    )
    categorias = col2.multiselect(
        "Categoría de producto", options=list(nom_cat.index),
        format_func=lambda i: nom_cat.get(i, str(i)),
        placeholder="Todas las categorías",
    )
    rango = col3.select_slider(
        "Rango de meses", options=list(range(ULTIMO_MES_DATOS + 1)),
        value=(0, ULTIMO_MES_DATOS), format_func=etiqueta_mes,
    )
    return {"tiendas": tiendas, "categorias": categorias, "rango": rango}