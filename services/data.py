"""Carga de datos con caché, filtros y agregaciones (sin dibujar)."""

import pandas as pd
import streamlit as st

from core.config import DATA_DIR, MESES


def etiqueta_mes(bloque: int) -> str:
    """Convierte date_block_num en texto, por ejemplo 'Ene 2013'.

    Args:
        bloque: Número de mes (0 = enero 2013).

    Returns:
        Mes y año en español.
    """
    return f"{MESES[bloque % 12]} {2013 + bloque // 12}"


@st.cache_data
def cargar_catalogos() -> dict[str, pd.DataFrame]:
    """Carga tiendas, categorías y productos con su etiqueta 'ID · nombre'.

    Returns:
        Diccionario con los tres catálogos.
    """
    tiendas = pd.read_csv(DATA_DIR / "tiendas.csv")
    tiendas["etiqueta"] = (
        tiendas["shop_id"].astype(str) + " · "
        + tiendas["tienda_nombre"].astype(str)
    )
    categorias = pd.read_csv(DATA_DIR / "categorias.csv")
    categorias["etiqueta"] = (
        categorias["item_category_id"].astype(str) + " · "
        + categorias["categoria_nombre"].astype(str)
    )
    productos = pd.read_csv(DATA_DIR / "productos.csv")
    productos["etiqueta"] = (
        productos["item_id"].astype(str) + " · "
        + productos["item_name"].astype(str).str.slice(0, 60)
    )
    return {"tiendas": tiendas, "categorias": categorias,
            "productos": productos}


@st.cache_data
def cargar_mensual() -> pd.DataFrame:
    """Carga las ventas por mes, tienda y categoría.

    Returns:
        DataFrame con columnas de año y mes del año.
    """
    df = pd.read_parquet(DATA_DIR / "ventas_mensuales.parquet")
    df["anio"] = 2013 + df["date_block_num"] // 12
    df["mes"] = df["date_block_num"] % 12 + 1
    return df


@st.cache_data
def cargar_por_producto() -> pd.DataFrame:
    """Carga las ventas por mes, tienda, categoría y producto.

    Returns:
        DataFrame agregado por producto.
    """
    return pd.read_parquet(DATA_DIR / "ventas_producto.parquet")


def filtrar(df: pd.DataFrame, tiendas: list[int], categorias: list[int],
            rango: tuple[int, int]) -> pd.DataFrame:
    """Aplica los filtros de tienda, categoría y rango de meses.

    Args:
        df: Ventas agregadas.
        tiendas: IDs de tienda (vacío = todas).
        categorias: IDs de categoría (vacío = todas).
        rango: Primer y último date_block_num.

    Returns:
        Ventas filtradas.
    """
    mascara = df["date_block_num"].between(rango[0], rango[1])
    if tiendas:
        mascara &= df["shop_id"].isin(tiendas)
    if categorias:
        mascara &= df["item_category_id"].isin(categorias)
    return df[mascara]


def calcular_kpis(df: pd.DataFrame,
                  tiendas: pd.DataFrame) -> dict[str, float | str]:
    """Calcula unidades, ingresos, promedio mensual y tienda líder.

    Args:
        df: Ventas mensuales (filtradas o totales).
        tiendas: Catálogo de tiendas.

    Returns:
        Diccionario con los KPIs.
    """
    por_mes = df.groupby("date_block_num")["unidades"].sum()
    por_tienda = df.groupby("shop_id")["unidades"].sum()
    top_id = int(por_tienda.idxmax())
    nombres = tiendas.set_index("shop_id")["etiqueta"]
    return {
        "unidades": float(df["unidades"].sum()),
        "ingresos": float(df["ingresos"].sum()),
        "promedio": float(por_mes.mean()),
        "tienda_top": str(nombres.get(top_id, top_id)),
        "tienda_top_unidades": float(por_tienda.max()),
    }


def serie_mensual(df: pd.DataFrame) -> pd.DataFrame:
    """Suma las ventas por mes.

    Args:
        df: Ventas mensuales filtradas.

    Returns:
        Una fila por mes con su etiqueta.
    """
    serie = df.groupby("date_block_num", as_index=False)[
        ["unidades", "ingresos"]
    ].sum()
    serie["etiqueta"] = serie["date_block_num"].map(etiqueta_mes)
    return serie


def ventas_por(df: pd.DataFrame, catalogo: pd.DataFrame, llave: str,
               top: int | None = None) -> pd.DataFrame:
    """Suma las unidades por tienda, categoría o producto.

    Args:
        df: Ventas filtradas.
        catalogo: Catálogo con columnas llave y etiqueta.
        llave: Columna de agrupación.
        top: Cantidad máxima de filas (None = todas).

    Returns:
        Ventas ordenadas de mayor a menor con su etiqueta.
    """
    tabla = df.groupby(llave, as_index=False)["unidades"].sum()
    tabla = tabla.merge(catalogo[[llave, "etiqueta"]], on=llave,
                        how="left")
    tabla = tabla.sort_values("unidades", ascending=False)
    return tabla.head(top) if top else tabla


def matriz_tienda_mes(df: pd.DataFrame,
                      tiendas: pd.DataFrame) -> pd.DataFrame:
    """Arma la matriz de unidades por tienda (filas) y mes (columnas).

    Args:
        df: Ventas mensuales filtradas.
        tiendas: Catálogo de tiendas.

    Returns:
        Matriz para el heatmap.
    """
    matriz = df.pivot_table(index="shop_id", columns="date_block_num",
                            values="unidades", aggfunc="sum",
                            fill_value=0)
    nombres = tiendas.set_index("shop_id")["etiqueta"]
    matriz.index = [nombres.get(i, str(i)) for i in matriz.index]
    matriz.columns = [etiqueta_mes(b) for b in matriz.columns]
    return matriz


def estacionalidad(df: pd.DataFrame) -> pd.DataFrame:
    """Promedio de unidades e ingresos por mes del año.

    Args:
        df: Ventas mensuales filtradas.

    Returns:
        Una fila por mes del año (1 a 12).
    """
    totales = df.groupby(["anio", "mes"], as_index=False)[
        ["unidades", "ingresos"]
    ].sum()
    prom = totales.groupby("mes", as_index=False)[
        ["unidades", "ingresos"]
    ].mean()
    prom["nombre_mes"] = prom["mes"].map(lambda m: MESES[m - 1])
    return prom


def tabla_detalle(df: pd.DataFrame,
                  catalogos: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Prepara la tabla filtrada con nombres en español.

    Args:
        df: Ventas mensuales filtradas.
        catalogos: Catálogos de tiendas y categorías.

    Returns:
        Tabla lista para mostrar.
    """
    tiendas = catalogos["tiendas"][["shop_id", "etiqueta"]]
    categorias = catalogos["categorias"][["item_category_id", "etiqueta"]]
    tabla = (
        df.merge(tiendas.rename(columns={"etiqueta": "Tienda"}),
                 on="shop_id", how="left")
        .merge(categorias.rename(columns={"etiqueta": "Categoría"}),
               on="item_category_id", how="left")
        .sort_values(["date_block_num", "shop_id"])
    )
    tabla["Mes"] = tabla["date_block_num"].map(etiqueta_mes)
    return tabla[["Mes", "Tienda", "Categoría", "unidades",
                  "ingresos"]].rename(columns={
                      "unidades": "Unidades vendidas",
                      "ingresos": "Ingresos (rublos)",
                  })


@st.cache_data
def valores_tipicos() -> dict[str, int]:
    """Combinación típica: tienda, categoría y producto más vendidos.

    Returns:
        IDs de la combinación por defecto del formulario.
    """
    mensual = cargar_mensual()
    tienda = int(mensual.groupby("shop_id")["unidades"].sum().idxmax())
    categoria = int(
        mensual.groupby("item_category_id")["unidades"].sum().idxmax()
    )
    prod = cargar_por_producto()
    de_cat = prod[prod["item_category_id"] == categoria]
    item = int(de_cat.groupby("item_id")["unidades"].sum().idxmax())
    return {"shop_id": tienda, "item_category_id": categoria,
            "item_id": item}


def historial_par(shop_id: int, item_id: int,
                  mes: int) -> dict[str, float | None]:
    """Ventas del par en meses anteriores y precio promedio del producto.

    Args:
        shop_id: Tienda.
        item_id: Producto.
        mes: Mes a predecir (date_block_num).

    Returns:
        Unidades hace 1, 2, 3 y 12 meses, y precio promedio previo.
    """
    prod = cargar_por_producto()
    par = prod[(prod["shop_id"] == shop_id) & (prod["item_id"] == item_id)]
    por_mes = par.set_index("date_block_num")["unidades"]
    historial: dict[str, float | None] = {
        f"Hace {k} mes{'es' if k > 1 else ''}":
            float(por_mes.get(mes - k, 0.0))
        for k in (1, 2, 3, 12)
    }
    previo = prod[(prod["item_id"] == item_id)
                  & (prod["date_block_num"] < mes)]
    unidades = previo["unidades"].sum()
    historial["Precio promedio"] = (
        float(previo["ingresos"].sum() / unidades) if unidades else None
    )
    return historial