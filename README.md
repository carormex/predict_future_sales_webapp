# Web app - Predict Future Sales

Aplicación en **Streamlit** para el equipo de negocio: un **Dashboard** con
la analítica de las ventas históricas y una sección de **Predicción** que
consume el API del modelo (no carga el modelo).

- API: https://github.com/carormex/predict_future_sales_api
- Autora: Ingrid Carolina Ortíz Mejicanos

## Cómo ejecutarla

```bash
conda create -n pfs_web python=3.13.9 -y
conda activate pfs_web
cd predict_future_sales_webapp
pip install -r requirements.txt
streamlit run app.py          # http://localhost:8501
```

- El **Dashboard** funciona sin el API.
- La **Predicción** necesita el API corriendo (`uvicorn app.main:app`
  en el repositorio del API).
- La URL del API se configura en `core/config.py` o con la variable de
  entorno `SALES_API_URL` (por defecto `http://127.0.0.1:8000`).

## Datos

`sales_train.csv` pesa más de 100 MB y no se sube al repositorio. El
script `scripts/generar_datos.py` lo resume en archivos livianos (9 MB en
total), que sí están en `data/`:

| Archivo | Contenido |
|---|---|
| `ventas_mensuales.parquet` | Unidades e ingresos por mes, tienda y categoría |
| `ventas_producto.parquet` | Unidades e ingresos por mes, tienda y producto |
| `tiendas.csv`, `categorias.csv`, `productos.csv` | Catálogos con nombres en ruso y traducidos |

Para regenerarlos (necesita el repositorio de los Proyectos 1 y 2):

```bash
pip install scikit-learn==1.7.2 loguru python-dotenv
python scripts/generar_datos.py RUTA_DEL_PROYECTO_2
```

## Secciones

**Dashboard**
- Filtros en una fila: tienda, categoría y rango de meses.
- KPIs: unidades, ingresos, ventas mensuales promedio y tienda líder, con
  variación porcentual contra el total cuando hay filtros.
- Gráficas: evolución mensual, ventas por tienda, por categoría, productos
  más vendidos, heatmap tienda × mes y estacionalidad (dos paneles).
- Tabla desplegable con los datos filtrados.

**Predicción**
- *Una combinación:* tienda, categoría, producto y mes en secciones
  plegables. Modal con unidades, fecha (dd/mm/aaaa - HH:mm:ss) y UUID.
- *Varias combinaciones:* matriz de 1 a 8 pares (botones + y −). Modal con
  una tabla: par, predicción, fecha, UUID y error.

## Decisiones de diseño

- **Lags automáticos.** El pipeline del Proyecto 2 solo necesita
  `shop_id`, `item_id` y `date_block_num`; los rezagos (1, 2, 3, 5 y 12),
  el precio y las banderas de producto nuevo se calculan dentro del
  pipeline con el histórico. Por eso el formulario no los pide. El
  historial del par se muestra solo como referencia.
- **Coherencia entre columnas.** El producto se elige después de la
  categoría y solo se listan los de esa categoría, así no se pueden
  enviar combinaciones imposibles. Las tiendas duplicadas (0, 1 y 11) no
  se muestran. Se avisa si hay pares repetidos.
- **Valores iniciales:** tienda, categoría y producto con más ventas, y el
  mes 34 (noviembre 2015).
- **"No disponible"** en el mes se envía como `null` (el API usa el mes 34).
- **Errores:** mensajes en español para API apagado, tiempo agotado y
  datos rechazados (422).

## Estructura

```
app.py                  # Entrada: página, menú y vista activa
.streamlit/config.toml  # Tema claro y oscuro
core/config.py          # Rutas, URL del API, menú, textos y paleta
services/data.py        # Carga con caché, filtros y agregaciones
services/api.py         # Cliente HTTP del API y manejo de errores
components/             # Menú, filtros, KPIs, gráficas y formularios
views/dashboard.py      # Vista Dashboard
views/prediccion.py     # Vista Predicción
data/                   # Datos agregados
scripts/                # Generación de datos
```