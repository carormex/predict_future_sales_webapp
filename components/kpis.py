"""Tarjetas de KPIs con variación contra el total."""

import streamlit as st


def _abreviar(valor: float) -> str:
    """Formatea números grandes: 3.4e9 -> '3.40 mil M'."""
    if abs(valor) >= 1e9:
        return f"{valor / 1e9:,.2f} mil M"
    if abs(valor) >= 1e6:
        return f"{valor / 1e6:,.2f} M"
    if abs(valor) >= 1e3:
        return f"{valor / 1e3:,.1f} mil"
    return f"{valor:,.0f}"


def _variacion(valor: float, total: float, activo: bool) -> str | None:
    """Texto de variación porcentual contra el total."""
    if not activo or not total:
        return None
    return f"{(valor / total - 1) * 100:+.1f}% vs total"


def mostrar_kpis(filtrado: dict, total: dict, hay_filtros: bool) -> None:
    """Dibuja los cuatro KPIs en una cuadrícula de 2 x 2.

    Args:
        filtrado: KPIs con filtros.
        total: KPIs de todos los datos.
        hay_filtros: Si hay algún filtro activo.
    """
    fila1 = st.columns(2)
    fila2 = st.columns(2)
    fila1[0].metric(
        "Unidades vendidas", _abreviar(filtrado["unidades"]),
        _variacion(filtrado["unidades"], total["unidades"], hay_filtros),
        delta_color="off", border=True,
        help=f"{filtrado['unidades']:,.0f} unidades",
    )
    fila1[1].metric(
        "Ingresos (rublos)", _abreviar(filtrado["ingresos"]),
        _variacion(filtrado["ingresos"], total["ingresos"], hay_filtros),
        delta_color="off", border=True,
        help=f"{filtrado['ingresos']:,.0f} rublos",
    )
    fila2[0].metric(
        "Ventas mensuales promedio", _abreviar(filtrado["promedio"]),
        _variacion(filtrado["promedio"], total["promedio"], hay_filtros),
        delta_color="off", border=True,
        help=f"{filtrado['promedio']:,.0f} unidades por mes",
    )
    participacion = filtrado["tienda_top_unidades"] / filtrado["unidades"]
    id_tienda = filtrado["tienda_top"].split(" · ")[0]
    fila2[1].metric(
        "Tienda con más ventas", f"Tienda {id_tienda}",
        f"{participacion * 100:.1f}% de las unidades",
        delta_color="off", border=True, help=filtrado["tienda_top"],
    )