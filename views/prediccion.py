"""Vista Predicción: estimación con el API (una o varias combinaciones)."""

import streamlit as st

from components.formularios import (
    controles_pares, formulario_una, formulario_varias, modal_una,
    modal_varias,
)
from core.config import API_URL
from services.api import ErrorAPI, api_activa, predecir_una, predecir_varias
from services.data import cargar_catalogos, cargar_mensual, valores_tipicos


def mostrar() -> None:
    """Arma la pantalla de Predicción."""
    st.title("🔮 Predicción de ventas")
    st.caption("Estima las unidades que venderá un producto en una tienda "
               "durante un mes, usando el modelo LightGBM del API.")

    if api_activa():
        st.success(f"API conectada en {API_URL}", icon="✅")
    else:
        st.warning(f"El API no responde en {API_URL}. Puedes llenar el "
                   "formulario, pero la predicción fallará hasta que el "
                   "API esté corriendo.", icon="⚠️")

    catalogos = cargar_catalogos()
    activas = sorted(int(t) for t in cargar_mensual()["shop_id"].unique())
    tipicos = valores_tipicos()

    tab_una, tab_varias = st.tabs(["Una combinación",
                                   "Varias combinaciones"])
    with tab_una:
        fila, descripcion = formulario_una(catalogos, activas, tipicos)
        if st.button("Predecir", type="primary", key="btn_una"):
            try:
                with st.spinner("Consultando el API..."):
                    respuesta = predecir_una(fila)
                modal_una(respuesta, descripcion)
            except ErrorAPI as err:
                st.error(str(err), icon="🚫")

    with tab_varias:
        n = controles_pares()
        filas, descripciones = formulario_varias(catalogos, activas,
                                                 tipicos, n)
        claves = {tuple(f.values()) for f in filas}
        if len(claves) < len(filas):
            st.warning("Hay pares repetidos: revisa tienda, producto y mes.",
                       icon="⚠️")
        if st.button(f"Predecir {n} pares", type="primary",
                     key="btn_varias"):
            try:
                with st.spinner("Consultando el API..."):
                    respuestas = predecir_varias(filas)
                modal_varias(respuestas, descripciones)
            except ErrorAPI as err:
                st.error(str(err), icon="🚫")