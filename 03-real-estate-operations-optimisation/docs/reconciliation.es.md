# Conciliación e indicadores (RE-03)

[English version](reconciliation.md)

**Naturaleza:** prototipo. Las reglas son un diseño para el caso simulado y solo se ejecutan sobre el dataset sintético de `src/re_ops/fixtures.py`. Aquí no aparece ninguna factura, proveedor ni importe real.
**Código:** `src/re_ops/reconcile.py` (conciliación bidireccional encargo y factura) y `src/re_ops/kpis.py` (indicadores operativos y financieros).
**Depende de:** [Modelo de datos y dataset sintético](data-model.es.md) (RE-02) y la [máquina de estados](as-is-to-be.md) (RE-01).

Si este documento y el código no coinciden, manda el documento y el código es el defecto.

## 1. Qué hace la conciliación

Lee un dataset y compara los dos lados del proceso de facturación:

- **Lado encargos:** encargos de tasación, su honorario acordado y si ya llegó el informe de tasación.
- **Lado facturas:** facturas del proveedor, sus líneas, el encargo que cita cada línea, las imputaciones de coste, las aprobaciones y los pagos.

El resultado es una lista de hallazgos. Un hallazgo es una pregunta para una persona con rol `billing` o `finance`. El código nunca modifica el dataset, nunca aprueba, rechaza ni paga, y nunca resuelve una excepción.

Los importes son siempre céntimos enteros. Las diferencias se informan al céntimo; nada se redondea.

## 2. Reglas

Cada regla genera como máximo un hallazgo por sujeto. El campo sujeto es el que fija el modelo de datos para cada tipo de excepción (`EXCEPTION_SUBJECT` en `schema.py`).

| Tipo | Sujeto | Se detecta cuando | Diferencia informada |
| --- | --- | --- | --- |
| `duplicate_invoice` | `invoice_id` | Dos o más facturas comparten proveedor y número (el número se compara sin espacios y en mayúsculas). La original es la emitida primero y, a igualdad, la de id menor; cada una posterior es un hallazgo. | ninguna |
| `orphan_invoice_line` | `line_id` | El encargo citado en la línea no coincide con ningún encargo. | ninguna |
| `amount_mismatch` | `line_id` | El importe de la línea difiere del honorario acordado del encargo citado. | facturado menos acordado |
| `misallocation` | `line_id` | El coste de la línea está imputado a otro encargo distinto del citado, o una línea pagada y no rechazada no está imputada por completo. | línea menos imputado (segundo caso) |
| `state_out_of_sync` | `order_id` | Hay coste imputado a un encargo cuyo informe de tasación aún no ha llegado. | ninguna |
| `order_without_invoice` | `order_id` | El informe de tasación llegó, pero ninguna imputación ni línea de factura válida se refiere al encargo. | ninguna |
| `rebate_pending` | `rebate_id` | Un rappel sigue pendiente y su periodo terminó en la fecha de corte o antes. | importe del rappel |

Precedencia y exclusiones:

1. Las líneas de una factura ya informada como duplicada no se revisan de nuevo: un problema, un hallazgo.
2. A una línea huérfana no se le revisa importe ni imputación: no hay encargo con el que comparar.
3. Las facturas rechazadas o duplicadas no cuentan como facturación del encargo para `order_without_invoice`.
4. Un encargo sin informe todavía no debe facturarse, así que nunca genera `order_without_invoice`.

El informe se ordena por tipo, en el orden de la tabla, y luego por id del sujeto. El mismo dataset da siempre el mismo informe.

### Excepciones registradas

El dataset puede contener excepciones ya registradas por una persona. `reconcile()` las compara con los hallazgos:

- **confirmed:** detectada y registrada.
- **new:** detectada pero aún no registrada. Una persona debe registrarla y revisarla.
- **stale:** registrada y abierta, pero ya no se detecta. Una persona debe comprobar si puede resolverse.

En el dataset por defecto hay tres hallazgos confirmados, ninguno nuevo y ninguno obsoleto.

## 3. Indicadores

Todos los indicadores describen el dataset en su fecha de corte (`as_of`). Las duraciones son días enteros. Los percentiles usan el método del rango más cercano. Las proporciones se devuelven como numerador y denominador, nunca como un porcentaje ya calculado.

| Indicador | Fórmula | Población |
| --- | --- | --- |
| `cases_open`, `cases_closed`, `cases_total` | número de expedientes | todos los expedientes |
| `backlog_by_state` | expedientes abiertos por estado | expedientes no en `cierre` |
| `cases_blocked` | expedientes abiertos con al menos un documento obligatorio aplicable no recibido | expedientes abiertos |
| `open_age_days` | mediana y p90 de fecha de corte menos fecha de apertura | expedientes abiertos |
| `cycle_time_days` | mediana y p90 de fecha de cierre menos fecha de apertura | expedientes cerrados con evento de cierre |
| `document_completeness` | documentos obligatorios aplicables recibidos / esperados | todos los expedientes |
| `invoices_by_status` | facturas por estado: `paid`, `approved_unpaid`, `pending_approval`, `rejected` (manda la última decisión) | todas las facturas |
| `reconciled_cents` | suma de imputaciones en líneas pagadas sin hallazgo | facturas pagadas |
| `unreconciled_cents` | suma de importes de líneas o facturas con hallazgo | todas las líneas |
| `exceptions_open_by_kind` | excepciones registradas sin fecha de resolución | excepciones registradas |
| `findings` | número de hallazgos de la sección 2 | dataset |
| `rebate_pending_cents` | suma de rappels pendientes | rappels |

## 4. Cómo ejecutarlo

Desde la carpeta de este proyecto:

```bash
python -m unittest discover -s tests
PYTHONPATH=src python -m re_ops.kpis
```

El segundo comando imprime los indicadores en JSON y después una línea por hallazgo. Su salida sobre el dataset por defecto es sintética e ilustra las reglas; no es un resultado sobre ningún proceso real.

## 5. Verificación

`tests/test_reconcile.py` comprueba que:

- el dataset por defecto da exactamente las tres anomalías previstas, también con otras semillas;
- las excepciones registradas coinciden con los hallazgos;
- cada regla salta en un dataset modificado para romperla, incluida una diferencia de un céntimo;
- los indicadores cuadran (backlog igual a expedientes abiertos, importes `int`).

## 6. Límites

- El cruce usa la referencia de encargo escrita en la línea. El cruce aproximado de referencias mal escritas queda fuera de alcance.
- Del rappel solo se revisa si está liquidado; su base e importe los valida el modelo de datos (RE-02).
- No se modelan otras monedas distintas de céntimos de euro ni pagos parciales.
