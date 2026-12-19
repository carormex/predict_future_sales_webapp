"""Formularios y modales de la vista Predicción."""

import pandas as pd
import streamlit as st

from core.config import MES_PREDICCION
from services.api import formatear_fecha
from services.data import etiqueta_mes, historial_par

NA = "NA"
MESES_VALIDOS: list = [NA] + list(range(12, MES_PREDICCION + 1))
MAX_PARES: int = 8


def _texto_mes(mes: int | str) -> str:
    """Etiqueta del selector de mes, incluida la opción 'No disponible'."""
    if mes == NA:
        return "No disponible (null → Nov 2015)"
    return f"{etiqueta_mes(mes)} (mes {mes})"


def _nombres(catalogos: dict[str, pd.DataFrame]) -> tuple[pd.Series,
                                                          pd.Series]:
    """Series ID → etiqueta de tiendas y categorías."""
    nom_tienda = catalogos["tiendas"].set_index("shop_id")["etiqueta"]
    nom_cat = catalogos["categorias"].set_index(
        "item_category_id")["etiqueta"]
    return nom_tienda, nom_cat


def _productos_de(catalogos: dict[str, pd.DataFrame],
                  categoria: int) -> pd.Series:
    """Productos de una categoría (evita combinaciones imposibles)."""
    productos = catalogos["productos"]
    de_cat = productos[productos["item_category_id"] == categoria]
    return de_cat.set_index("item_id")["etiqueta"]


def _a_json(tienda: int, producto: int, mes: int | str) -> dict:
    """Arma el JSON del API; 'NA' se envía como null."""
    return {"shop_id": int(tienda), "item_id": int(producto),
            "date_block_num": None if mes == NA else int(mes)}


# ---------------------------------------------------------------- una --
def formulario_una(catalogos: dict[str, pd.DataFrame],
                   tiendas_activas: list[int],
                   tipicos: dict[str, int]) -> tuple[dict, str]:
    """Formulario de una combinación tienda-producto.

    Args:
        catalogos: Tiendas, categorías y productos.
        tiendas_activas: Tiendas con ventas (sin duplicadas).
        tipicos: Combinación por defecto.

    Returns:
        JSON para el API y descripción legible.
    """
    nom_tienda, nom_cat = _nombres(catalogos)
    cats = list(nom_cat.index)

    with st.expander("🏬 Tienda y producto", expanded=True):
        c1, c2 = st.columns(2)
        tienda = c1.selectbox(
            "Tienda", tiendas_activas,
            index=tiendas_activas.index(tipicos["shop_id"]),
            format_func=lambda i: nom_tienda.get(i, str(i)), key="u_tienda",
        )
        categoria = c2.selectbox(
            "Categoría", cats, index=cats.index(tipicos["item_category_id"]),
            format_func=lambda i: nom_cat.get(i, str(i)), key="u_cat",
        )
        nom_prod = _productos_de(catalogos, categoria)
        opciones = list(nom_prod.index)
        inicial = (opciones.index(tipicos["item_id"])
                   if tipicos["item_id"] in opciones else 0)
        producto = st.selectbox(
            "Producto (solo los de la categoría elegida)", opciones,
            index=inicial, format_func=lambda i: nom_prod.get(i, str(i)),
            key=f"u_prod_{categoria}",
        )

    with st.expander("📅 Mes a predecir", expanded=True):
        mes = st.selectbox("Mes", MESES_VALIDOS,
                           index=MESES_VALIDOS.index(MES_PREDICCION),
                           format_func=_texto_mes, key="u_mes")

    with st.expander("📈 Historial de ventas (calculado automáticamente)"):
        st.caption("El pipeline calcula estos rezagos con el histórico; "
                   "no se piden al usuario. Se muestran como referencia.")
        mes_ref = MES_PREDICCION if mes == NA else mes
        historial = historial_par(tienda, producto, mes_ref)
        columnas = st.columns(len(historial))
        for col, (nombre, valor) in zip(columnas, historial.items()):
            if nombre == "Precio promedio":
                texto = "Sin ventas" if valor is None else f"{valor:,.0f} ₽"
            else:
                texto = f"{valor:,.0f} u."
            col.metric(nombre, texto)

    descripcion = (f"{nom_tienda.get(tienda)} | {nom_prod.get(producto)} | "
                   f"{_texto_mes(mes)}")
    return _a_json(tienda, producto, mes), descripcion


@st.dialog("Resultado de la predicción")
def modal_una(respuesta: dict, descripcion: str) -> None:
    """Modal con la predicción, la fecha y el UUID."""
    st.metric("Ventas estimadas del mes",
              f"{respuesta['item_cnt_month']:.2f} unidades")
    st.write(f"**Combinación:** {descripcion}")
    st.write(f"**Fecha y hora:** {formatear_fecha(respuesta['timestamp'])}")
    st.write(f"**UUID de la solicitud:** `{respuesta['uuid']}`")


# -------------------------------------------------------------- varias --
def _limpiar_par(i: int) -> None:
    """Borra el estado de un par para que, al volver a agregarlo, sea típico."""
    for clave in list(st.session_state):
        partes = str(clave).split("_")
        if partes[0] == "m" and len(partes) > 2 and partes[2] == str(i):
            del st.session_state[clave]


def controles_pares() -> int:
    """Botones + y - (de 1 a 8 pares).

    Returns:
        Número de pares activos.
    """
    if "n_pares" not in st.session_state:
        st.session_state.n_pares = 2
    n = st.session_state.n_pares
    c1, c2, c3 = st.columns([1, 1, 8])
    if c1.button("➕", help="Agregar un par típico al final",
                 disabled=n >= MAX_PARES, key="btn_mas"):
        st.session_state.n_pares += 1
        st.rerun()
    if c2.button("➖", help="Quitar el último par", disabled=n <= 1,
                 key="btn_menos"):
        _limpiar_par(n - 1)
        st.session_state.n_pares -= 1
        st.rerun()
    c3.caption(f"{n} de {MAX_PARES} pares")
    return n


def _encabezado(anchos: list[float], n: int) -> None:
    """Fila de títulos: Variable | Par 1 | Par 2 | ..."""
    cols = st.columns(anchos)
    cols[0].markdown("**Variable**")
    for i in range(n):
        cols[i + 1].markdown(f"**Par {i + 1}**")


def formulario_varias(catalogos: dict[str, pd.DataFrame],
                      tiendas_activas: list[int], tipicos: dict[str, int],
                      n: int) -> tuple[list[dict], list[str]]:
    """Matriz: cada fila es una variable y cada columna un par.

    Args:
        catalogos: Tiendas, categorías y productos.
        tiendas_activas: Tiendas con ventas.
        tipicos: Combinación por defecto.
        n: Número de pares.

    Returns:
        Lista de JSON para el API y descripciones por par.
    """
    nom_tienda, nom_cat = _nombres(catalogos)
    cats = list(nom_cat.index)
    anchos = [1.2] + [1] * n
    tiendas, categorias, productos, meses = [], [], [], []

    with st.expander("🏬 Tienda y producto", expanded=True):
        _encabezado(anchos, n)
        fila = st.columns(anchos)
        fila[0].write("Tienda")
        for i in range(n):
            tiendas.append(fila[i + 1].selectbox(
                f"Tienda {i + 1}", tiendas_activas,
                index=tiendas_activas.index(tipicos["shop_id"]),
                format_func=lambda t: nom_tienda.get(t, str(t)),
                key=f"m_tienda_{i}", label_visibility="collapsed"))
        fila = st.columns(anchos)
        fila[0].write("Categoría")
        for i in range(n):
            categorias.append(fila[i + 1].selectbox(
                f"Categoría {i + 1}", cats,
                index=cats.index(tipicos["item_category_id"]),
                format_func=lambda c: nom_cat.get(c, str(c)),
                key=f"m_cat_{i}", label_visibility="collapsed"))
        fila = st.columns(anchos)
        fila[0].write("Producto")
        for i in range(n):
            nom_prod = _productos_de(catalogos, categorias[i])
            opciones = list(nom_prod.index)
            inicial = (opciones.index(tipicos["item_id"])
                       if tipicos["item_id"] in opciones else 0)
            productos.append(fila[i + 1].selectbox(
                f"Producto {i + 1}", opciones, index=inicial,
                format_func=lambda p, s=nom_prod: s.get(p, str(p)),
                key=f"m_prod_{i}_{categorias[i]}",
                label_visibility="collapsed"))

    with st.expander("📅 Mes a predecir", expanded=True):
        _encabezado(anchos, n)
        fila = st.columns(anchos)
        fila[0].write("Mes")
        for i in range(n):
            meses.append(fila[i + 1].selectbox(
                f"Mes {i + 1}", MESES_VALIDOS,
                index=MESES_VALIDOS.index(MES_PREDICCION),
                format_func=_texto_mes, key=f"m_mes_{i}",
                label_visibility="collapsed"))

    filas = [_a_json(t, p, m)
             for t, p, m in zip(tiendas, productos, meses)]
    descripciones = [f"Tienda {t} · Producto {p} · {_texto_mes(m)}"
                     for t, p, m in zip(tiendas, productos, meses)]
    return filas, descripciones


@st.dialog("Resultado de las predicciones", width="large")
def modal_varias(respuestas: list[dict], descripciones: list[str]) -> None:
    """Modal con una tabla: par, predicción, fecha, UUID y error."""
    tabla = pd.DataFrame({
        "Par": [f"Par {i + 1}" for i in range(len(respuestas))],
        "Combinación": descripciones,
        "Predicción (unidades)": [
            None if r["item_cnt_month"] is None
            else round(r["item_cnt_month"], 2) for r in respuestas],
        "Fecha y hora": [formatear_fecha(r["timestamp"])
                         for r in respuestas],
        "UUID": [r["uuid"] for r in respuestas],
        "Error": [r["error"] or "" for r in respuestas],
    })
    st.dataframe(tabla, hide_index=True, width="stretch")