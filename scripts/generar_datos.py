"""Genera los datos agregados y livianos para el dashboard.

Uso:
    python scripts/generar_datos.py RUTA_DEL_PROYECTO_2
"""

import sys
from pathlib import Path

import pandas as pd

DESTINO = Path(__file__).resolve().parent.parent / "data"


def main(raiz: Path) -> None:
    """Resume sales_train.csv por mes, tienda, categoría y producto.

    Args:
        raiz: Carpeta del repositorio de los Proyectos 1 y 2.
    """
    sys.path.insert(0, str(raiz))
    from predict_future_sales_eda.features import limpiar_ventas
    from predict_future_sales_eda.traducciones import (
        traducir_categorias, traducir_tiendas,
    )

    raw = raiz / "data" / "raw"
    ventas = limpiar_ventas(pd.read_csv(raw / "sales_train.csv"))
    items = pd.read_csv(raw / "items.csv")
    categorias = traducir_categorias(
        pd.read_csv(raw / "item_categories.csv")
    )
    tiendas = traducir_tiendas(pd.read_csv(raw / "shops.csv"))

    if "item_category_id" not in ventas.columns:
        ventas = ventas.merge(
            items[["item_id", "item_category_id"]], on="item_id",
            how="left",
        )
    ventas["ingresos"] = ventas["item_price"] * ventas["item_cnt_day"]

    llaves = ["date_block_num", "shop_id", "item_category_id", "item_id"]
    por_producto = ventas.groupby(llaves, as_index=False).agg(
        unidades=("item_cnt_day", "sum"), ingresos=("ingresos", "sum")
    )
    mensual = por_producto.groupby(llaves[:3], as_index=False)[
        ["unidades", "ingresos"]
    ].sum()

    for tabla in (por_producto, mensual):
        for col in ("date_block_num", "shop_id", "item_category_id"):
            tabla[col] = tabla[col].astype("int16")
        tabla[["unidades", "ingresos"]] = tabla[
            ["unidades", "ingresos"]
        ].astype("float32")
    por_producto["item_id"] = por_producto["item_id"].astype("int32")

    DESTINO.mkdir(exist_ok=True)
    mensual.to_parquet(DESTINO / "ventas_mensuales.parquet", index=False)
    por_producto.to_parquet(DESTINO / "ventas_producto.parquet",
                            index=False)
    tiendas.to_csv(DESTINO / "tiendas.csv", index=False)
    categorias.to_csv(DESTINO / "categorias.csv", index=False)
    items[["item_id", "item_name", "item_category_id"]].to_csv(
        DESTINO / "productos.csv", index=False
    )

    print("Archivos generados:")
    for archivo in sorted(DESTINO.iterdir()):
        print(f"  {archivo.name:28s} {archivo.stat().st_size / 1e6:6.1f} MB")
    print("Filas mensual:", len(mensual), "| por producto:",
          len(por_producto))
    print("TIENDAS:", list(tiendas.columns))
    print(tiendas.head(3).to_string())
    print("CATEGORIAS:", list(categorias.columns))
    print(categorias.head(3).to_string())


if __name__ == "__main__":
    main(Path(sys.argv[1]))