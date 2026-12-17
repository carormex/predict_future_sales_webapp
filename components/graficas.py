"""Gráficas Plotly del dashboard, con paleta según el tema activo."""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from core.config import PALETA


def _colores() -> dict:
    """Devuelve la paleta del tema activo (claro u oscuro)."""
    try:
        tipo = st.context.theme.type or "light"
    except AttributeError:
        tipo = "light"
    return PALETA.get(tipo, PALETA["light"])


def _mostrar(fig: go.Figure, titulo: str, alto: int = 420) -> None:
    """Aplica el estilo común y dibuja la figura a todo el ancho."""
    c = _colores()
    fig.update_layout(
        title=titulo, template=c["plantilla"], height=alto,
        margin={"l": 10, "r": 10, "t": 60, "b": 10},
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font={"color": c["texto"]}, showlegend=False,
    )
    st.plotly_chart(fig, width="stretch", theme=None)


def grafica_serie(serie: pd.DataFrame) -> None:
    """1. Evolución mensual de las unidades vendidas."""
    c = _colores()
    fig = go.Figure(go.Scatter(
        x=serie["etiqueta"], y=serie["unidades"], mode="lines+markers",
        line={"color": c["principal"], "width": 3},
    ))
    fig.update_yaxes(title="Unidades vendidas")
    _mostrar(fig, "1. Evolución mensual de las ventas")


def grafica_barras(tabla: pd.DataFrame, titulo: str,
                   secundario: bool = False) -> None:
    """Barras horizontales ordenadas (tiendas, categorías o productos)."""
    c = _colores()
    tabla = tabla.sort_values("unidades")
    fig = go.Figure(go.Bar(
        x=tabla["unidades"], y=tabla["etiqueta"], orientation="h",
        marker_color=c["secundario"] if secundario else c["principal"],
    ))
    fig.update_xaxes(title="Unidades vendidas")
    _mostrar(fig, titulo, alto=max(420, 22 * len(tabla)))


def grafica_heatmap(matriz: pd.DataFrame) -> None:
    """4. Heatmap de unidades por tienda y mes."""
    c = _colores()
    fig = go.Figure(go.Heatmap(
        z=matriz.values, x=list(matriz.columns), y=list(matriz.index),
        colorscale=c["escala"], colorbar={"title": "Unidades"},
    ))
    _mostrar(fig, "4. Ventas por tienda y mes",
             alto=max(450, 18 * len(matriz)))


def grafica_estacionalidad(prom: pd.DataFrame) -> None:
    """5. Promedio por mes del año, en dos paneles."""
    c = _colores()
    fig = make_subplots(rows=1, cols=2, subplot_titles=(
        "Unidades promedio", "Ingresos promedio (rublos)"))
    fig.add_trace(go.Bar(x=prom["nombre_mes"], y=prom["unidades"],
                         marker_color=c["principal"]), row=1, col=1)
    fig.add_trace(go.Bar(x=prom["nombre_mes"], y=prom["ingresos"],
                         marker_color=c["secundario"]), row=1, col=2)
    _mostrar(fig, "5. Estacionalidad: promedio por mes del año")