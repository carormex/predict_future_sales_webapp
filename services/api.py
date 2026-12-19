"""Cliente HTTP del API de predicción y manejo de errores."""

from datetime import datetime
from typing import Any

import requests

from core.config import API_TIMEOUT, API_URL


class ErrorAPI(Exception):
    """Error del API con un mensaje claro en español."""


def _post(ruta: str, cuerpo: Any) -> Any:
    """Envía un POST al API y traduce los errores.

    Args:
        ruta: Ruta del endpoint.
        cuerpo: JSON a enviar.

    Returns:
        Respuesta del API ya convertida desde JSON.

    Raises:
        ErrorAPI: Si el API no corre, tarda demasiado o rechaza los datos.
    """
    try:
        resp = requests.post(f"{API_URL}{ruta}", json=cuerpo,
                             timeout=API_TIMEOUT)
    except requests.exceptions.ConnectionError as err:
        raise ErrorAPI(
            f"No se pudo conectar con el API en {API_URL}. Verifica que "
            "esté corriendo (uvicorn app.main:app --reload)."
        ) from err
    except requests.exceptions.Timeout as err:
        raise ErrorAPI(
            f"El API tardó más de {API_TIMEOUT} segundos en responder. "
            "Intenta de nuevo en un momento."
        ) from err
    if resp.status_code == 422:
        detalle = resp.json().get("detail", "datos inválidos")
        raise ErrorAPI(f"El API rechazó los datos (422): {detalle}")
    if resp.status_code >= 400:
        raise ErrorAPI(
            f"El API respondió con error {resp.status_code}: "
            f"{resp.text[:200]}"
        )
    return resp.json()


def api_activa() -> bool:
    """Indica si el API responde en /health con el modelo cargado."""
    try:
        resp = requests.get(f"{API_URL}/health", timeout=3)
        return resp.ok and resp.json().get("modelo_cargado", False)
    except requests.exceptions.RequestException:
        return False


def predecir_una(fila: dict[str, int | None]) -> dict[str, Any]:
    """Llama a /predict_one_row."""
    return _post("/predict_one_row", fila)


def predecir_varias(
    filas: list[dict[str, int | None]],
) -> list[dict[str, Any]]:
    """Llama a /predict_multiple_rows."""
    return _post("/predict_multiple_rows", filas)


def formatear_fecha(timestamp: str) -> str:
    """Convierte 'YYYY-MM-DD HH:MM:SS' en 'dd/mm/aaaa - HH:mm:ss'."""
    fecha = datetime.strptime(timestamp, "%Y-%m-%d %H:%M:%S")
    return fecha.strftime("%d/%m/%Y - %H:%M:%S")