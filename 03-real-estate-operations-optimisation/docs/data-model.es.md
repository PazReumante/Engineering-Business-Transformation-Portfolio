# Modelo de datos y dataset sintético (RE-02)

[English version](data-model.md)

**Naturaleza:** prototipo. El modelo es un diseño para el caso simulado; no copia ningún sistema real. Todos los registros del dataset son sintéticos, generados desde cero por `src/re_ops/fixtures.py`.
**Código:** `src/re_ops/schema.py` (entidades, claves, relaciones, reglas de integridad) y `src/re_ops/fixtures.py` (dataset determinista).
**Depende de:** [AS-IS / TO-BE y máquina de estados](as-is-to-be.md) (RE-01). El ciclo de vida del caso es la máquina de estados de RE-01; este modelo no lo redefine.

Si este documento y el código discrepan, prevalece este documento y el código es el defecto. La versión inglesa es la de referencia.

## 1. Convenciones

| Regla | Detalle |
| --- | --- |
| Importes | Céntimos de euro enteros (`int`), en campos terminados en `_cents`. Se rechazan `float` y booleanos. Importes netos; los impuestos quedan fuera de alcance. |
| Identificadores | Todo `*_id` empieza por `SYN-`, de modo que el dato sintético se rotula solo. |
| Fechas | `datetime.date` (sin hora). Ninguna fecha puede ser posterior al corte del dataset `as_of`. |
| Personas | Nunca se guardan. Las acciones se atribuyen a un rol: `operations`, `billing`, `finance` o `system`. |
| Nombres | Los proveedores llevan una etiqueta sintética ("Synthetic appraisal firm A"). No aparece ningún nombre de empresa, entidad financiera, persona ni lugar. |
| Registros | Inmutables (dataclasses congeladas). Los cambios son eventos nuevos, no ediciones. |
| Dependencias | Solo biblioteca estándar de Python. |

## 2. Entidades

Dieciséis entidades, agrupadas por dominio. PK = clave primaria.

### Operaciones

| Entidad | PK | Campos principales | Significado |
| --- | --- | --- | --- |
| `asset` | `asset_id` | `asset_type`, `protected_housing`, `has_parking` | El inmueble que se tasa. Los dos indicadores deciden qué documentos aplican. |
| `case` | `case_id` | `asset_id`, `opened_on`, `state`, `urgency`, `works` | Una solicitud de tasación. `state`, `urgency` y `works` son las tres dimensiones independientes de RE-01. |
| `document_requirement` | `requirement_id` | `code`, `mandatory`, `applies_when`, `max_age_days` | Catálogo de documentos necesarios antes de la consulta de valor (RE-01, A-03). |
| `document_status` | (`case_id`, `requirement_id`) | `status` (`missing`, `received`, `expired`), `received_on` | Estado de cada documento aplicable en cada caso. |
| `appraisal_order` | `order_id` | `case_id`, `vendor_id`, `order_date`, `fee_cents` | El alta con la sociedad de tasación. `order_date` es el único puente entre operaciones y facturación (RE-01, A-05). |
| `operational_event` | `event_id` | `case_id`, `occurred_on`, `from_state`, `to_state` | Una transición de estado de un caso. |
| `valuation_report` | `report_id` | `order_id`, `received_on`, `appraised_value_cents`, `agreed_price_cents`, `value_validated`, `systems_updated` | El informe y las dos comprobaciones de cierre que dependen de él. |

### Facturación

| Entidad | PK | Campos principales | Significado |
| --- | --- | --- | --- |
| `vendor` | `vendor_id` | `label`, `lender_approved` | Una sociedad de tasación (etiqueta sintética). |
| `invoice` | `invoice_id` | `vendor_id`, `invoice_number`, `issued_on` | Cabecera de factura. El total es la suma de sus líneas; no se guarda. |
| `invoice_line` | `line_id` | `invoice_id`, `line_no`, `order_ref`, `description`, `amount_cents` | Un concepto facturado. `order_ref` es texto libre tal como lo escribe el proveedor y puede citar un alta inexistente. |
| `cost_allocation` | `allocation_id` | `line_id`, `order_id`, `amount_cents` | El vínculo resuelto entre una línea y un alta. Una línea sin imputaciones aún no está conciliada. |
| `approval_event` | `approval_id` | `invoice_id`, `decided_on`, `decision`, `role` | Aprobación o rechazo de una factura. Prevalece la última decisión vigente. |
| `payment_event` | `payment_id` | `invoice_id`, `paid_on`, `amount_cents` | Un pago, total o parcial. |
| `rebate` | `rebate_id` | `vendor_id`, `period_start`, `period_end`, `rate_bp`, `base_cents`, `amount_cents`, `status`, `settled_on` | Rappel por volumen que debe un proveedor por un periodo. `amount_cents = base_cents * rate_bp // 10000` (puntos básicos, redondeo hacia abajo). |

### Control

| Entidad | PK | Campos principales | Significado |
| --- | --- | --- | --- |
| `reconciliation_exception` | `exception_id` | `kind`, `opened_on`, `resolved_on`, `note`, un campo sujeto | Un hallazgo de la conciliación. El campo sujeto depende de `kind` (sección 4). |
| `audit_event` | `audit_id` | `recorded_on`, `entity`, `entity_id`, `action`, `role` | Traza de quién (por rol) creó cada registro. Las claves compuestas se unen con `/`. |

## 3. Relaciones y cardinalidades

Cada fila se lee "un padre tiene *N* hijos; cada hijo referencia exactamente un padre (o ninguno, si es opcional)".

| Clave foránea | Padre | Hijos por padre | Opcional | Nota |
| --- | --- | --- | --- | --- |
| `case.asset_id` | `asset` | 0..N | no | Un inmueble puede tasarse más de una vez. |
| `document_status.case_id` | `case` | 1..N | no | Exactamente una fila por requisito aplicable (regla D1). |
| `document_status.requirement_id` | `document_requirement` | 0..N | no | |
| `appraisal_order.case_id` | `case` | 0..1 | no | Como máximo un alta por caso; solo existe cuando el caso está dado de alta (regla C3). |
| `appraisal_order.vendor_id` | `vendor` | 0..N | no | |
| `operational_event.case_id` | `case` | 0..N | no | Un caso aún en el primer estado no tiene eventos. |
| `valuation_report.order_id` | `appraisal_order` | 0..1 | no | |
| `invoice.vendor_id` | `vendor` | 0..N | no | |
| `invoice_line.invoice_id` | `invoice` | 1..N | no | No puede existir una factura sin líneas. |
| `cost_allocation.line_id` | `invoice_line` | 0..N | no | Una línea puede repartirse entre altas. |
| `cost_allocation.order_id` | `appraisal_order` | 0..N | no | Un alta puede facturarse en varias líneas. |
| `approval_event.invoice_id` | `invoice` | 0..N | no | |
| `payment_event.invoice_id` | `invoice` | 0..N | no | |
| `rebate.vendor_id` | `vendor` | 0..N | no | |
| `reconciliation_exception.order_id` | `appraisal_order` | 0..N | sí | Solo en los tipos que apuntan a un alta. |
| `reconciliation_exception.invoice_id` | `invoice` | 0..N | sí | Solo en los tipos que apuntan a una factura. |
| `reconciliation_exception.line_id` | `invoice_line` | 0..N | sí | Solo en los tipos que apuntan a una línea. |
| `reconciliation_exception.rebate_id` | `rebate` | 0..N | sí | Solo en los tipos que apuntan a un rappel. |

`invoice_line.order_ref` **no** es clave foránea a propósito: es lo que escribió el proveedor. El vínculo comprobado es `cost_allocation.order_id`. `audit_event.entity_id` es una referencia polimórfica que comprueba la regla A1.

```text
asset 1──N case 1──N document_status N──1 document_requirement
              │ 1──N operational_event
              │ 1──0..1 appraisal_order 1──0..1 valuation_report
              │              │ 1──N cost_allocation N──1 invoice_line N──1 invoice
vendor 1──N appraisal_order                                              │
vendor 1──N invoice 1──N approval_event / payment_event                  │
vendor 1──N rebate          reconciliation_exception ──0..1 order / invoice / line / rebate
```

### Restricciones de unicidad además de la clave primaria

| Entidad | Campos únicos |
| --- | --- |
| `document_requirement` | `code` |
| `invoice_line` | (`invoice_id`, `line_no`) |
| `audit_event` | (`entity`, `entity_id`, `action`) |

(`invoice.vendor_id`, `invoice.invoice_number`) **no** es único a propósito: un proveedor puede enviar dos veces la misma factura, y el modelo debe poder guardarlo para que la conciliación lo detecte.

## 4. Reglas de integridad

`schema.validate(dataset)` devuelve la lista de incumplimientos (vacía = válido) y nunca lanza excepciones. Solo rechaza datos que **no pueden existir**. Las anomalías que sí ocurren en la operación siguen siendo datos válidos para que la conciliación (RE-03) las detecte: números de factura duplicados, líneas huérfanas, líneas sin imputar o imputadas en parte, rappels pendientes e importes distintos de la tarifa del alta.

| ID | Regla |
| --- | --- |
| K1 | Las claves primarias y las restricciones únicas de la sección 3 son únicas. |
| K2 | Toda clave foránea resuelve; las obligatorias están informadas; se cumplen las cardinalidades 0..1 y 1..N. |
| T1 | Importes en céntimos `int` no negativos; identificadores con prefijo `SYN-`; fechas de tipo fecha y no posteriores a `as_of`. |
| D1 | Cada caso tiene exactamente un `document_status` por requisito aplicable (la aplicabilidad sale de los indicadores del inmueble). |
| D2 | `received_on` está informado si y solo si el documento no está `missing`. `max_age_days`, si existe, es positivo. |
| C1 | Reproducir los eventos de un caso en la máquina de estados de RE-01 es aceptado y termina en `case.state`; las fechas de los eventos no retroceden. |
| C2 | El cierre usa las comprobaciones del informe: recibido, valor validado y sistemas actualizados. |
| C3 | Existe un alta si y solo si el caso llegó a `pendiente_cita`; su `order_date` coincide con la fecha de esa transición. |
| C4 | Solo hay informe desde `informe_en_curso` y no se recibe antes de la fecha del alta. |
| B1 | Líneas, imputaciones y pagos tienen importes positivos. |
| B2 | La fecha del alta imputada no es posterior a la fecha de emisión de la factura (no hay obligación de pago antes del alta, RE-01 A-05). |
| B3 | Las imputaciones a una línea no superan su importe. |
| B4 | Las aprobaciones no tienen fecha anterior a la factura. Un pago necesita una aprobación vigente en la fecha de pago. |
| B5 | Los pagos a una factura no superan su total. |
| R1 | El periodo del rappel está ordenado; `0 <= rate_bp <= 10000`; `amount_cents` sigue la fórmula; `settled_on` está informado si y solo si `settled`, y es posterior al fin del periodo. |
| X1 | Una excepción de conciliación informa exactamente el campo sujeto de su tipo, tiene nota y no se resuelve antes de abrirse. |
| A1 | Todo registro tiene un evento de auditoría `create` y todo evento de auditoría apunta a un registro existente. |

Campo sujeto por tipo de excepción:

| `kind` | Campo sujeto |
| --- | --- |
| `order_without_invoice` | `order_id` |
| `orphan_invoice_line` | `line_id` |
| `duplicate_invoice` | `invoice_id` |
| `amount_mismatch` | `line_id` |
| `state_out_of_sync` | `order_id` |
| `misallocation` | `line_id` |
| `rebate_pending` | `rebate_id` |

## 5. Dataset sintético

`fixtures.build_dataset(seed=20261210, background_cases=6)` construye un dataset con fecha de corte 2026-06-30. Misma semilla y argumentos, mismo dataset. La semilla cambia importes, fechas y casos de fondo; los escenarios con nombre conservan los mismos identificadores con cualquier semilla (`fixtures.SCENARIOS`), para que los tests y RE-03 puedan citarlos.

| Escenario | Identificadores | Qué muestra |
| --- | --- | --- |
| Casos con éxito | `SYN-C-001` a `SYN-C-004` | Cerrados con informe validado, imputados y pagados por completo. |
| Casos sanos en curso | `SYN-C-005` a `SYN-C-007` | Informe en curso, cita agendada, pendiente de alta. |
| Casos bloqueados | `SYN-C-008`, `SYN-C-009` | Consulta de valor no enviada: nota simple ausente (008) o caducada (009). |
| Facturas pagadas | `SYN-I-001` a `SYN-I-003` | Una factura de dos líneas y dos de una línea. |
| Factura duplicada | `SYN-I-004` | Mismo proveedor y número que `SYN-I-002`; rechazada, sin pagar, con excepción `duplicate_invoice`. |
| Factura huérfana | `SYN-I-005` | Su línea cita `SYN-O-999`, que no existe; sin imputación, sin pagar, con excepción `orphan_invoice_line`. |
| Rappel liquidado | `SYN-RB-001` | Proveedor A, primer trimestre. |
| Rappel pendiente | `SYN-RB-002` | Proveedor B, segundo trimestre, sin liquidar a la fecha de corte, con excepción `rebate_pending`. |

El dataset solo registra las excepciones que necesitan los escenarios. Detectarlas es tarea de RE-03, no de este dataset.

## 6. Verificación

```bash
cd 03-real-estate-operations-optimisation
python3 -m unittest discover -s tests -v
```

Los tests comprueban: las dieciséis entidades; que el dataset por defecto y los de las semillas 0–39 pasan `validate`; el determinismo; la estabilidad de los identificadores de escenario; céntimos enteros e identificadores `SYN-`; cada escenario; que cada regla de integridad rechaza una copia corrompida del dataset; y que este documento y su versión inglesa nombran cada entidad y cada clave foránea.

## 7. Límites

- Prototipo sintético: no dice nada de volúmenes, tarifas, precios ni porcentajes de rappel de ninguna operación real.
- Quedan fuera de alcance impuestos, monedas distintas del euro, abonos y aprobaciones parciales.
- La detección de excepciones y el informe de conciliación son RE-03.
