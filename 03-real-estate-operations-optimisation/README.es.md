# Optimización de operaciones inmobiliarias

Cómo tomar el control diario de un proceso en el que cada caso avanza por varios pasos y termina en dinero adeudado, pagado o reclamado. El método viene de un control que diseñé en 2026 para encargos a proveedores externos facturados por encargo: diagnostiqué el libro compartido que usaba el equipo, lo separé en un control operativo y un control financiero unidos por una clave, y escribí el procedimiento para usarlos. Esta carpeta reúne mis archivos de 2026 sin nombres de empresa y añade lo que construiría hoy, ejecutado sobre un registro público de eventos: controles automáticos que cruzan operación, finanzas y pagos.

**ID del proyecto:** RE  
**Contribución individual:** diagnóstico, diseño de ambos controles y procedimiento de uso (2026); la eliminación de nombres, los datos de reemplazo y los controles de hoy se hicieron para este portafolio.  
**Estado del proyecto:** en curso  
**Demo:** no iniciada. No hay demo publicada.  
**Versión en inglés:** [README.md](README.md)

## Qué detecté, qué hice y cómo lo mejoraría

| Etapa | Contenido |
|---|---|
| Qué detecté | Una sola hoja compartida reunía operación, facturación y seguimiento. Arrastraba referencias `#REF!` y columnas que su consulta no podía leer. Su rango usado llegaba al límite de la hoja (1.048.576 filas × 16.384 columnas) mientras los datos reales ocupaban cerca del 0,5 %. Los duplicados, los vacíos y los importes erróneos solo se detectaban a ojo, y los retrasos no eran visibles para el equipo ni para los sistemas posteriores. |
| Qué hice | Dos controles, cada uno con un propósito. El control operativo mantiene el estado real de cada caso hasta el cierre y asegura que la información crítica esté completa antes de avanzar. El control financiero asegura que cada caso tenga factura controlada, imputación correcta y cierre trazable. Una clave puente los une. Reglas de uso: primero se actualiza el control y solo después pasa a los sistemas la información verificada; todo caso dado de alta debe tener factura. |
| Cómo lo mejoraría | El control de 2026 lee una fila a la vez. Hoy añadiría controles que comparan entre sí los registros de un caso: pasos frente a dinero, pagos frente al total que registró el sistema, cierres frente a lo que aún se debe. Cada diferencia se convierte en un hallazgo con responsable, y nada se cambia de forma automática. |

## Las dos versiones

| Carpeta | Contenido |
|---|---|
| [`version-2026-excel-control/`](version-2026-excel-control/README.es.md) | Mis archivos de 2026 tal como los hice, sin nombres de empresa, en mi paleta y sin imágenes: los libros operativo y financiero, sus dos presentaciones, el manual de uso y el informe de diagnóstico. Los datos de los casos vienen de fuentes públicas reales: anuncios de venta (idealista18) y contratos públicos de España (PLACSP). |
| [`version-today-control-checks/`](version-today-control-checks/README.es.md) | Diez controles automáticos sobre todo el registro, con el archivo de hallazgos y un resumen por control. |
| [`version-today-process-analyzer/`](version-today-process-analyzer/README.es.md) | Una página web que aplica el mismo método al registro de eventos de cualquier proceso: calidad del dato, cola de prioridad con una regla de alertas por etapa, tiempos entre etapas, caminos del proceso y conciliación de dos tablas. |

## Versión de hoy con datos públicos

Los datos son el registro Road Traffic Fine Management Process: 150.370 multas y 561.470 eventos, de 2000 a 2013. Cada multa se crea, se envía y se notifica; si no se paga en los 60 días siguientes a la notificación recibe un recargo, y puede pagarse, recurrirse o enviarse a cobro. Tiene la forma del proceso original: un caso, una secuencia de pasos, un importe adeudado y los pagos realizados. La regla de alerta de 2026 se adapta en código a este registro (bloqueado, OK, urgente a 10 días o menos del plazo de un paso, si no seguimiento), para comparar ambos enfoques con un mismo conjunto de datos. Fuente y condiciones: [data/road-traffic-fines/README.md](data/road-traffic-fines/README.md).

- **Regla de alerta de 2026**, sobre las 5.906 multas creadas entre julio y diciembre de 2011, con fecha de corte 31 de marzo de 2012: 3.624 urgentes (61,4 %), 1.804 cerradas, 289 en seguimiento y 189 bloqueadas. De las 3.624 urgentes, 2.523 ya habían superado su plazo de pago: la alerta no distingue lo vencido de lo que está por vencer.
- **Controles de hoy**, sobre todo el registro: 10.846 hallazgos en 10.795 casos, 10.680 para finanzas y 166 para operaciones. Al final del registro, 1.188 de ellos recaen en casos que la alerta de 2026 marca como cerrados, y 1.152 de esos son pagos de más: el control por fila muestra el caso como terminado y no ve el dinero que queda por devolver.

## Cómo ejecutarlo

Desde esta carpeta, con Python 3.12 y los paquetes fijados:

```bash
python -m pip install -r requirements.txt
python -m pytest -q tests
PYTHONPATH=src python -m opcontrol.build --today out
```

`opcontrol.build` escribe los hallazgos de la versión de hoy en `out/`. Las pruebas revisan las reglas y los hallazgos, y comprueban que los seis archivos de 2026 conservan sus hojas, fórmulas, tablas, tablas dinámicas, segmentaciones y escalas de tiempo, no llevan ningún nombre de empresa y solo usan colores de la paleta en las presentaciones.

## Código

| Módulo | Función |
|---|---|
| `opcontrol.log` | Lee el archivo de eventos y arma un registro por caso, en céntimos. |
| `opcontrol.rules_2026` | La regla de alerta de 2026 adaptada al registro público, fila a fila: estado a una fecha de corte, alerta, acción, prioridad y estado financiero. |
| `opcontrol.checks` | Los diez controles de hoy. |
| `opcontrol.build` | Regenera los hallazgos de la versión de hoy. |

Las doce secciones estándar de documentación (ver [convenciones](../docs/conventions.md)) aún no están escritas.

## Confidencialidad

Los archivos de 2026 son míos y se publican sin ningún nombre de empresa, cliente, proveedor ni persona, número de identidad, número de factura, dirección ni ruta de archivo. Los códigos de caso, las ubicaciones y los precios de referencia vienen de anuncios reales de idealista18 ([data/idealista18](data/idealista18/README.es.md), ODbL 1.0). Las fechas, los estados y los importes de las facturas vienen de contratos públicos reales de la Plataforma de Contratación del Sector Público ([data/placsp](data/placsp/README.es.md)). El rappel salió del libro de facturación, porque sus tramos eran cifras de empresa. Los originales siguen siendo privados. Todas las cifras de la versión de hoy provienen del registro público.
