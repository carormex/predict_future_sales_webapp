"""Configuración de la web app: rutas, API, menú, textos y paleta."""

import os
from pathlib import Path

BASE_DIR: Path = Path(__file__).resolve().parent.parent
DATA_DIR: Path = BASE_DIR / "data"

API_URL: str = os.getenv("SALES_API_URL", "http://127.0.0.1:8000")
API_TIMEOUT: int = 30

TITULO: str = "Predict Future Sales"

MENU: dict[str, dict[str, str]] = {
    "dashboard": {
        "icono": "📊",
        "nombre": "Dashboard",
        "frase": "Analítica de las ventas históricas",
    },
    "prediccion": {
        "icono": "🔮",
        "nombre": "Predicción",
        "frase": "Estimación con el API, una o varias combinaciones "
                 "tienda-producto",
    },
}

MESES: list[str] = [
    "Ene", "Feb", "Mar", "Abr", "May", "Jun",
    "Jul", "Ago", "Sep", "Oct", "Nov", "Dic",
]
ULTIMO_MES_DATOS: int = 33  # octubre 2015
MES_PREDICCION: int = 34    # noviembre 2015

PALETA: dict[str, dict] = {
    "light": {
        "plantilla": "plotly_white",
        "principal": "#1F4E79",
        "secundario": "#C8553D",
        "texto": "#1B1F24",
        "escala": [[0, "#F2F5F8"], [1, "#1F4E79"]],
    },
    "dark": {
        "plantilla": "plotly_dark",
        "principal": "#6FA8DC",
        "secundario": "#F28F3B",
        "texto": "#E6E9EF",
        "escala": [[0, "#1A1F2B"], [1, "#6FA8DC"]],
    },
}