# Datos: Road Traffic Fine Management Process

La versión de hoy del caso, y la regla de alerta de 2026 adaptada en código, usan un único registro de eventos público: el registro real de un sistema de información que gestionaba multas de tráfico. Nada viene de una fuente privada, y ningún valor se inventó, filtró ni suavizó.

| Archivo | Qué es |
|---|---|
| `events.csv.gz` | El registro completo en CSV: 561.470 eventos en 150.370 casos, una fila por evento. |
| `convert_log.py` | El script que lo generó a partir del registro publicado. |

## Fuente

de Leoni, M. y Mannhardt, F. (2015). *Road Traffic Fine Management Process*. 4TU.ResearchData. <https://doi.org/10.4121/uuid:270fd440-1057-4fb9-89a9-b699b47990f5>.

Los metadatos del propio registro lo describen como un registro real de una fuente gubernamental, preparado en la Universidad Tecnológica de Eindhoven, con derechos "Public". La reutilización sigue los términos del registro de 4TU que identifica el DOI.

La copia usada es `tests/input_data/roadtraffic.parquet` del repositorio de pm4py, commit `4129361f7b1a4ddd60128a55e999cff0566e463e` (sha256 `0652d3f4eda366fc6c29b129bf192341c58895f31c2055a1e7a201713da65fc1`). Sus conteos de eventos y casos coinciden con los de los metadatos del registro.

## Qué hace la conversión

- Las marcas de tiempo pasan a fecha local de Europe/Rome; todas caen a medianoche local, así que no se pierde información.
- Los eventos se ordenan por caso y luego por tiempo, como en el registro.
- Se eliminan tres columnas que el caso no usa: `org:resource`, `matricola` y `lifecycle:transition` (siempre `complete`). Ninguna otra columna cambia y no se elimina ninguna fila.
- `points` y `article` quedan como enteros; los importes conservan dos decimales.

`events.csv.gz` tiene sha256 `9a1f0bd2720c6f95784c5c840b2e6bc7e0412a18b7d46139b094b68bc1f7de1b`. Para regenerarlo (requiere pandas y pyarrow, que el proyecto no usa):

```bash
python convert_log.py roadtraffic.parquet events.csv.gz
```

## Columnas

| Columna | Significado |
|---|---|
| `case_id` | Identificador de la multa. |
| `activity` | Uno de 11 pasos, de `Create Fine` a `Send for Credit Collection`. |
| `date` | Día del evento. |
| `amount`, `expense` | Importe de la multa y gasto de envío, en euros. |
| `payment_amount`, `total_payment_amount` | Un pago, y el total pagado que registró el sistema. |
| `points`, `article`, `vehicle_class` | Puntos del permiso, artículo legal y clase de vehículo. |
| `dismissal` | `NIL` cuando la multa sigue vigente; otro código cuando se anuló. |
| `notification_type`, `last_sent` | Atributos del paso de notificación, tal como se publicaron. |

Cómo usa el caso estas columnas está en [`src/opcontrol/log.py`](../../src/opcontrol/log.py).
