"""Menú lateral con tarjetas por sección."""

import streamlit as st

from core.config import MENU, TITULO


def mostrar_menu() -> str:
    """Dibuja el menú lateral y devuelve la vista activa.

    Returns:
        Clave de la vista seleccionada.
    """
    if "vista" not in st.session_state:
        st.session_state.vista = "dashboard"
    st.sidebar.title(TITULO)
    for clave, item in MENU.items():
        with st.sidebar.container(border=True):
            activo = st.session_state.vista == clave
            if st.button(f"{item['icono']}  {item['nombre']}",
                         key=f"menu_{clave}", width="stretch",
                         type="primary" if activo else "secondary"):
                st.session_state.vista = clave
                st.rerun()
            st.caption(item["frase"])
    return st.session_state.vista