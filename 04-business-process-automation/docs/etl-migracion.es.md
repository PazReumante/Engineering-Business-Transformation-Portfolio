# BPA-02 — ETL, migración de datos y cálculo de KPI

> **Naturaleza de los datos: simulación, 100 % sintéticos.** Los siete contratos, plantas,
> ficheros y cifras están inventados desde cero. No proceden de ningún empleo, cliente o
> planta, y no deben leerse como resultados históricos de nadie. Ver `docs/PRIVACY.md`.
> English version: [etl-migration.md](etl-migration.md).

- **Tarea:** FRO-32 (fase 03) · depende de BPA-01 ([diccionario de KPI](kpi-dictionary.md) v0.3)
- **Estado de evidencia:** simulación + código prototipo con tests automáticos. No se ha ejecutado con datos reales.

## Qué hace

| Módulo (`src/bpa/`) | Función |
| --- | --- |
| `etl.py` | Lee fuentes CSV/XLSX y las estandariza. Cada fuente tiene un `SourceSpec` con cabeceras, delimitador, codificación de fecha (ISO, `dd/mm/aaaa`, epoch, serie Excel), unidad de pausa (horas/minutos), separador decimal y vocabulario de estados. |
| `migration.py` | Mapeo origen→destino versionado (`MAPPING_VERSION = "map-v1"`), destino SQLite, deduplicación explícita, rechazos, conciliación y carga idempotente. |
| `kpis.py` | KPI-01, KPI-03, KPI-07 y KPI-08 según el diccionario; los ratios de portafolio son Σ numeradores / Σ denominadores. |
| `synthetic.py` | Genera las 14 fuentes sintéticas (7 de tickets + 7 de facturas, 7 esquemas distintos, variantes CSV y 3 XLSX). |
| `xlsx.py` | Lector/escritor XLSX con biblioteca estándar. Los XLSX no se versionan (política del repo); los tests los generan en ejecución. |

## Reglas

- **Importes:** céntimos enteros. Un importe con más de dos decimales se **rechaza**
  (`AMOUNT_PRECISION`), nunca se redondea.
- **Tiempo:** fecha-hora local sin zona en UTC−03:00 fija (diccionario §3.1).
- **Claves:** `(contract_id, ticket_id)` y `(contract_id, invoice_id)`.
- **Deduplicación:** filas idénticas con la misma clave → se conserva la primera y las demás se
  cuentan como `duplicates`. Misma clave con contenido distinto → **se rechazan todas las
  copias** (`KEY_CONFLICT`).
- **Rechazos** (tabla `rejects`, con motivo y número de fila): clave/fecha/importe ausente, fecha
  o número ilegible, estado desconocido, cierre anterior a la apertura, tiempo neto ≤ 0, pausa o
  importe negativos, factura emitida antes del cierre del periodo.
- **Semántica de instantánea:** cada fuente es el estado completo de su (contrato, entidad). Las
  filas que ya no están se eliminan y se cuentan como `removed`; los rechazos antiguos se reemplazan.
- **Conciliación por fuente:** `leídas = cargadas + duplicadas + rechazadas` (filas y céntimos);
  el recuento y el total en céntimos del destino coinciden con lo cargado (`SourceReport.reconciled`).
- **Idempotencia:** repetir la carga con las mismas fuentes da `inserted = updated = removed = 0`
  y un destino idéntico.
- **Estado de KPI:** `N/A` con denominador 0; `CONFIG_FALTANTE` para un contrato sin configuración
  (fuera del portafolio); KPI-07 es `PROVISIONAL` mientras la ventana de 60 días siga abierta.

## Cómo verificar

```sh
cd 04-business-process-automation
python3 -m unittest discover -s tests -v          # 21 tests
PYTHONPATH=src python3 -m bpa.synthetic /tmp/bpa   # exporta las fuentes sintéticas (crear antes la carpeta)
```

## Limitaciones

- Solo se implementan KPI-01, 03, 07 y 08; faltan KPI-02, 04, 05, 06, 09, 10 y KPI-C.
- No se implementan la regla `PARCIAL` (§7.4), las facturas bloqueadas (KPI-08) ni el marcado de atípicos.
- Pendiente de revisión QA (QG-01…QG-06).
