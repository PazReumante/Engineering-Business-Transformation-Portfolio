# Versión 2026: mis archivos de control operativo y financiero

Los seis archivos que hice en 2026, tal como los construí: mismas hojas, fórmulas, tablas, listas de validación, tablas dinámicas, segmentaciones, escalas de tiempo y gráficos. Para este portafolio cambiaron cuatro cosas: no aparece ningún nombre de empresa, cliente, proveedor ni persona; los datos de los casos se reemplazaron por datos públicos reales (anuncios de venta y contratos del sector público de España), el rappel salió del libro de facturación, y los colores siguen mi paleta, sin imágenes. Versión en inglés: [README.md](README.md).

## Archivos

| Archivo | Qué es |
|---|---|
| [`Control_Operativo_Tasaciones_2026.xlsx`](Control_Operativo_Tasaciones_2026.xlsx) | Control operativo: una fila por caso, desde la primera consulta hasta el cierre, con un panel. |
| [`Control_Facturacion_Tasaciones_2026.xlsx`](Control_Facturacion_Tasaciones_2026.xlsx) | Control financiero: facturas de proveedores, facturas propias y consolidados. |
| [`presentations/Control_Operativo_Tasaciones_2026.pptx`](presentations/Control_Operativo_Tasaciones_2026.pptx) | El control operativo explicado en 12 diapositivas: propósito, flujo, estados, reglas y uso diario. |
| [`presentations/Control_Facturacion_Tasaciones_2026.pptx`](presentations/Control_Facturacion_Tasaciones_2026.pptx) | El control financiero en 11 diapositivas: factura del proveedor, aprobación, conciliación y cierre. |
| [`manual/Modelo_y_procedimiento_de_Control_Operativo_y_Financiero_2026.pdf`](manual/Modelo_y_procedimiento_de_Control_Operativo_y_Financiero_2026.pdf) | El modelo y procedimiento de uso, dos páginas: qué hace cada control, qué detiene y cómo encaja con los sistemas de la empresa. |
| [`report/Informe_Dashboard_Control_Facturacion_Tasaciones.docx`](report/Informe_Dashboard_Control_Facturacion_Tasaciones.docx) | Mi diagnóstico de la hoja compartida que usaba el equipo antes. |

GitHub muestra el PDF; los demás archivos se abren tras descargarlos en Excel, PowerPoint o Word. Las presentaciones tienen espacios vacíos donde estaban las imágenes originales.

## Control operativo

| Hoja | Qué hace |
|---|---|
| Control Operativo Tasaciones | 56 casos. Contadores en la cabecera (total, urgentes, bloqueados, seguimiento) y la regla diaria: primero urgentes y bloqueados, luego seguimiento por antigüedad. |
| ARRAS VENTA 01-07 | Casos con arras de venta firmadas, días en balance desde la firma y entradas duplicadas marcadas. |
| Hoja2 | Las listas de los desplegables: estados, proveedores y estado de las arras. |
| Dashboard | Filtros por mes, proveedor y estado, con dos gráficos. |

Las columnas que llevan el método:

| Columna | Regla |
|---|---|
| Días desde consulta / desde alta | `HOY()` menos la fecha, solo cuando la celda tiene una fecha; vacío mientras el paso no ha ocurrido. |
| Alerta | **Bloqueado** si el estado es una incidencia u obra en curso; **OK** si el informe está recibido o el caso completado; **Urgente** a partir de 10 días desde la consulta; en otro caso, **Seguimiento**. |
| Acción sugerida | Urgente: contactar al proveedor y priorizar la gestión. Bloqueado: revisar la incidencia y escalar. Seguimiento: hacer seguimiento. OK: cerrar o archivar. |
| Prioridad | 1 para urgente o bloqueado, 2 para seguimiento, 4 para OK. |

## Control financiero

| Hoja | Qué hace |
|---|---|
| TASACIONES_BUY | Una fila por factura de proveedor: valor neto, IVA, total, línea de negocio, factura propia, estado y si el caso está registrado en los sistemas de la empresa. |
| COD_SOCIEDAD | Código del caso frente a su ubicación, para las búsquedas. |
| CON_TAS | Tabla dinámica de facturas por mes y proveedor, con segmentaciones y escala de tiempo. |
| PARTICULAR_SELL | Facturas a clientes particulares, con totales cobrado, emitido y pendiente. |
| Lista validación datos | Las listas de los desplegables: proveedores, estados de factura y estados de registro. |

## Procedimiento de uso

1. Actualizar primero el control operativo: casos nuevos, cambios de estado, fechas e incidencias del día.
2. Avanzar un caso solo cuando su información crítica esté completa.
3. Trabajar desde la prioridad 1; cada caso bloqueado tiene responsable y siguiente paso.
4. Registrar cada factura recibida contra su caso: todo caso dado de alta debe tener factura.
5. Revisar importes, IVA e imputación.
6. Pasar los datos a los sistemas de la empresa solo una vez verificados, y cerrar un caso en lo financiero solo cuando su factura esté aprobada.

## Datos de los archivos

- Los códigos de caso, las ubicaciones y los precios de referencia provienen de anuncios reales de venta de 2018 en Madrid, Barcelona y Valencia, del dataset idealista18 (ODbL 1.0). Fuente y campos: [data/idealista18](../data/idealista18/README.es.md).
- Las fechas y los estados del control operativo, y los importes y las fechas de las facturas, son de contratos públicos reales de la Plataforma de Contratación del Sector Público: 56 contratos de diciembre de 2026 en el control, 61 de noviembre de 2026 en ARRAS y 54 lotes adjudicados de 2019 y 2020, de entre 100 y 700 € sin IVA, en las facturas. Fuente, reglas y lista de contratos por fila: [data/placsp](../data/placsp/README.es.md).
- El rappel salió del libro de facturación con su calculadora, su tabla dinámica y sus seis columnas, porque sus tramos eran cifras de empresa y ningún dataset público trae un dato equivalente.
- Proveedores, sociedades del grupo y clientes particulares aparecen como TASADORA A a L, SOCIEDAD 1 y 2 y CLIENTE PARTICULAR 1 a 3. Los números de identidad dicen «anonimizado» y los números de factura son correlativos neutros.
- Ninguna celda de los registros queda vacía, y no se inventó ninguna fecha ni importe para completarlas. El propio estado de cada caso dice por qué falta un valor: **Pendiente** (el paso aún no ocurre o el contrato aún no está adjudicado), **Sin asignar** (aún sin tasadora), **Pendiente de emisión** (factura propia aún no emitida) y **No aplica** (entrada duplicada o compra al contado).
- Para que estas etiquetas no alteren ningún conteo, los días y el conteo de altas del Dashboard leen solo celdas con fecha. Con mis datos originales, ese cambio no alteró ningún resultado; las únicas fórmulas nuevas son 14 cálculos de días en balance que faltaban.

## Límites

- Los días se calculan con `HOY()`, así que crecen cada vez que se abre el libro y las alertas cambian con ellos.
- Los filtros por mes o estado del Dashboard ahora cuentan los casos sin tasadora asignada; antes esos casos quedaban fuera de las vistas filtradas.
- El manual sigue describiendo el rappel como parte del procedimiento original, sin cifras; el libro publicado ya no lo trae.
- Los colores de alerta (rojo, ámbar, verde y escalas de color) se mantienen como los definí, porque tienen significado.
