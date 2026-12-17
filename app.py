"""Entrada de la web app: configuración de página, menú y vista activa."""

import streamlit as st

from components.menu import mostrar_menu
from core.config import TITULO
from views import dashboard, prediccion

st.set_page_config(page_title=TITULO, page_icon="📊", layout="wide")


def main() -> None:
    """Muestra la vista elegida en el menú."""
    if mostrar_menu() == "dashboard":
        dashboard.mostrar()
    else:
        prediccion.mostrar()


main()