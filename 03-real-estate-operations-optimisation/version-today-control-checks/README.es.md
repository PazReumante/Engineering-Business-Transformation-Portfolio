# Versión de hoy: controles automáticos que cruzan operación, finanzas y pagos

El control de 2026 lee una fila a la vez: un estado, dos conteos de días y una alerta. No puede ver una diferencia entre dos registros del mismo caso, ni entre el estado de un caso y su dinero. La versión de hoy mira el caso completo y todas sus fuentes: pasos, importes, pagos y el total que registró el sistema. Cada inconsistencia se convierte en un hallazgo con una pregunta y un responsable; el código no cambia nada ni decide nada. Versión en inglés: [README.md](README.md).

## Archivos

| Archivo | Qué es |
|---|---|
| [`findings.csv`](findings.csv) | Una fila por hallazgo: control, responsable, caso y detalle. |
| [`findings-summary.csv`](findings-summary.csv) | Una fila por control: hallazgos, y hallazgos en casos que la alerta de 2026 marca como cerrados. |

El código es `opcontrol.checks`, en [`src/`](../src/opcontrol/checks.py).

## Controles y resultados sobre todo el registro

| Id | Control | Pregunta para el responsable | Responsable | Hallazgos | En casos cerrados en 2026 |
|---|---|---|---|---|---|
| C01 | Importe base ausente o cero | ¿Falta registrar el importe de la obligación? | operaciones | 36 | 14 |
| C02 | Evento repetido | ¿Se registró dos veces el mismo paso con la misma fecha e importes? | operaciones | 0 | 0 |
| C03 | Recargo fuera de plazo | ¿El recargo se aplicó sin notificación o fuera del plazo de pago? | operaciones | 0 | 0 |
| C04 | Cobro con deuda saldada | ¿Se envió a cobro una obligación ya pagada? | finanzas | 3 | 0 |
| C05 | Cobro tras pago parcial | ¿El importe enviado a cobro descuenta lo ya pagado? | finanzas | 2.124 | 0 |
| C06 | Sobrepago | ¿Corresponde devolver o compensar lo pagado de más? | finanzas | 1.186 | 1.152 |
| C07 | Pago parcial sin cierre | ¿Qué paso sigue para el saldo que quedó abierto? | finanzas | 7.300 | 0 |
| C08 | Pagos distintos del total registrado | ¿Cuál de los dos registros de pago es el correcto? | finanzas | 50 | 18 |
| C09 | Anulada con pago o cobro | ¿Se devolvió el pago o se retiró el cobro de una obligación anulada? | finanzas | 17 | 4 |
| C10 | Cobro durante un recurso | ¿Se envió a cobro antes de resolver el recurso? | operaciones | 130 | 0 |
| | **Total** | | | **10.846** | **1.188** |

La última columna aplica la alerta de 2026 al final del registro (18 de junio de 2013). 1.188 hallazgos recaen en casos que esa alerta marca OK, y 1.152 de ellos son pagos de más: la fila dice que el caso está terminado y el dinero dice otra cosa. C02 y C03 no encuentran nada en este registro; se mantienen porque un control que se cumple también es evidencia.

## Qué cambia respecto de 2026

| 2026 | Hoy |
|---|---|
| Una fila por caso, leída sola | Todos los registros del caso, comparados entre sí |
| El estado se escribe y se da por bueno | El estado se contrasta con el dinero |
| Duplicados y vacíos señalados por color | Cada inconsistencia listada con una pregunta y un responsable |
| Una alerta por fila | Un hallazgo por diferencia, ordenado por control y caso |
| Totales mensuales con tabla dinámica | Totales por control, regenerados desde la fuente en segundos |

## Límites

- Los controles leen el registro tal como se publicó. Un hallazgo es una pregunta, no un error: un pago de más puede haberse devuelto fuera del registro.
- C07 cuenta los saldos abiertos al final del registro; los casos creados cerca de esa fecha no tuvieron tiempo de llegar a cobro.
- El código de anulación se toma tal como está registrado; el registro no explica cada código.
