"""Vista Dashboard: analítica de las ventas históricas."""

import streamlit as st

from components.filtros import mostrar_filtros
from components.graficas import (
    grafica_barras, grafica_estacionalidad, grafica_heatmap,
    grafica_serie,
)
from components.kpis import mostrar_kpis
from core.config import ULTIMO_MES_DATOS
from services.data import (
    calcular_kpis, cargar_catalogos, cargar_mensual, cargar_por_producto,
    estacionalidad, filtrar, matriz_tienda_mes, serie_mensual,
    tabla_detalle, ventas_por,
)


def mostrar() -> None:
    """Arma la pantalla del Dashboard."""
    st.title("📊 Dashboard de ventas")
    st.caption("Ventas históricas de enero 2013 a octubre 2015. "
               "Los nombres de tiendas y productos se muestran con su ID.")

    catalogos = cargar_catalogos()
    mensual = cargar_mensual()
    activas = sorted(int(t) for t in mensual["shop_id"].unique())
    filtros = mostrar_filtros(catalogos, activas)
    datos = filtrar(mensual, **filtros)

    if datos.empty:
        st.warning("No hay ventas con esos filtros.")
        return

    hay_filtros = bool(filtros["tiendas"] or filtros["categorias"]
                       or filtros["rango"] != (0, ULTIMO_MES_DATOS))
    mostrar_kpis(calcular_kpis(datos, catalogos["tiendas"]),
                 calcular_kpis(mensual, catalogos["tiendas"]), hay_filtros)

    grafica_serie(serie_mensual(datos))
    grafica_barras(ventas_por(datos, catalogos["tiendas"], "shop_id"),
                   "2. Ventas por tienda")
    grafica_barras(
        ventas_por(datos, catalogos["categorias"], "item_category_id",
                   top=15),
        "3a. Ventas por categoría (15 principales)")
    productos = filtrar(cargar_por_producto(), **filtros)
    grafica_barras(
        ventas_por(productos, catalogos["productos"], "item_id", top=10),
        "3b. Productos más vendidos (10 principales)", secundario=True)
    grafica_heatmap(matriz_tienda_mes(datos, catalogos["tiendas"]))
    grafica_estacionalidad(estacionalidad(datos))

    with st.expander("📋 Ver datos filtrados"):
        st.dataframe(tabla_detalle(datos, catalogos), width="stretch",
                     hide_index=True)