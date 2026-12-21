# Versión 2026: control operativo y control financiero en Excel

El método tal como lo diseñé en 2026, reconstruido sobre el registro público de gestión de multas. Dos libros, un propósito cada uno, unidos por una clave puente. Versión en inglés: [README.md](README.md).

## Archivos

| Archivo | Qué es |
|---|---|
| [`operational-control-2026.xlsx`](operational-control-2026.xlsx) | Control operativo: una fila por caso, estado desde una lista, días, alerta, acción sugerida, prioridad y clave puente; panel con filtros. |
| [`financial-control-2026.xlsx`](financial-control-2026.xlsx) | Control financiero: una fila por obligación, importe base, gastos, total, pagado, saldo y estado financiero; consolidado por mes y categoría. |
| [`views/`](views/) | Vistas PNG de cada hoja, porque GitHub no muestra archivos Excel. |
| [`BUILD.md`](BUILD.md) | Cómo se generan y recalculan los dos libros. |

## Control operativo

![Control operativo](views/operational-control.png)

Los parámetros de la cabecera sustituyen a `HOY()`, de modo que el archivo da la misma respuesta cada vez que se abre: fecha de corte, plazo de notificación (90 días desde la creación), plazo de pago (60 días desde la notificación, como muestra el registro) y margen de aviso (10 días). El estado se elige de una lista, como hacía el equipo en 2026; aquí se obtiene del registro a la fecha de corte.

| Columna | Regla |
|---|---|
| Días desde alta / desde notificación | Fecha de corte menos la fecha; en blanco mientras el paso no ha ocurrido. |
| Alerta | **Bloqueado** si el caso está en recurso o en cobranza; **OK** si está pagado o anulado; **Urgente** si los días que faltan para el plazo del paso son iguales o menores que el margen de aviso; en otro caso, **Seguimiento**. |
| Acción sugerida | Urgente: contactar y priorizar la gestión. Bloqueado: revisar la incidencia y escalar. Seguimiento: hacer seguimiento. OK: cerrar o archivar. |
| Prioridad | 1 para urgente o bloqueado, 2 para seguimiento, 4 para OK. |
| Clave puente | Código del caso y categoría, igual en ambos libros. |

Las reglas de calidad de 2026 se mantienen como formato condicional: un código repetido se marca en rojo y un campo crítico vacío, en ámbar.

![Panel operativo](views/operational-panel.png)

El panel cuenta los casos por alerta y por estado frente a alerta, filtrados por mes de alta, categoría y estado, con `CONTAR.SI.CONJUNTO` sobre la hoja de control.

## Control financiero

![Registro financiero](views/financial-register.png)

| Columna | Regla |
|---|---|
| Total | Importe base + gastos. En 2026 era importe neto + IVA. |
| Pagado a la fecha | Suma de los pagos hasta la fecha de corte. |
| Saldo | Total menos pagado. |
| Estado financiero | Pendiente si no hay pagos; Parcial si queda saldo; Pagada con saldo cero; Sobrepago si el saldo es negativo. |
| Estado operativo | El estado del control operativo para la misma clave. |

![Consolidado financiero](views/financial-consolidation.png)

El consolidado suma obligaciones, total, pagado y saldo por mes de emisión y categoría, y por estado financiero. En 2026 era una tabla dinámica con segmentaciones; aquí usa `CONTAR.SI.CONJUNTO` y `SUMAR.SI.CONJUNTO`, porque el libro se genera con código y por esa vía no se pueden escribir tablas dinámicas.

## Procedimiento de uso (2026)

1. Actualizar primero el control operativo: casos nuevos, cambios de estado, fechas e incidencias del día.
2. Avanzar un caso solo cuando su información crítica esté completa.
3. Trabajar el panel desde la prioridad 1; cada caso bloqueado tiene responsable y siguiente paso.
4. Registrar cada factura recibida contra su caso: todo caso dado de alta debe tener factura.
5. Revisar importes, impuestos, imputación y, cuando un convenio lo fija, el rappel del proveedor.
6. Pasar los datos a los sistemas de la empresa solo una vez verificados, y cerrar un caso en lo financiero solo cuando su factura esté aprobada.

## Límites

- Cohorte: las 5.906 multas creadas entre el 1 de julio y el 31 de diciembre de 2011, con fecha de corte 31 de marzo de 2012; 4.197 de ellas ya se habían enviado y aparecen en el registro financiero. Las 1.709 restantes no se habían enviado a esa fecha (1.694 ya estaban pagadas) y por eso no tienen fila financiera.
- El plazo de notificación de 90 días es un parámetro elegido para este caso, no una regla leída del registro; el plazo de pago de 60 días es el que muestra el registro entre notificación y recargo.
- La calculadora de rappel de 2026 no se reconstruye, porque sus tarifas son confidenciales.

## Resultados con datos públicos

| Alerta | Casos | Proporción |
|---|---|---|
| Urgente | 3.624 | 61,4 % |
| OK | 1.804 | 30,5 % |
| Seguimiento | 289 | 4,9 % |
| Bloqueado | 189 | 3,2 % |

2.523 de los casos urgentes ya tienen el recargo: el plazo había vencido. Una alerta por fila los pone junto a casos a los que aún les quedan días, y esa es una de las razones de la [versión de hoy](../version-today-control-checks/README.es.md).
