# Optimización de operaciones inmobiliarias

Cómo tomar el control diario de un proceso en el que cada caso avanza por varios pasos y termina en dinero adeudado, pagado o reclamado. El método viene de un control que diseñé en 2026 para encargos a proveedores externos facturados por encargo: diagnostiqué el libro compartido que usaba el equipo, lo separé en un control operativo y un control financiero unidos por una clave, y escribí el procedimiento para usarlos. Esta carpeta reconstruye ese método sobre un registro público de eventos y añade lo que construiría hoy: controles automáticos que cruzan operación, finanzas y pagos.

**ID del proyecto:** RE  
**Contribución individual:** diagnóstico, diseño de ambos controles y procedimiento de uso (2026); la reconstrucción con datos públicos y los controles de hoy se hicieron para este portafolio.  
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
| [`version-2026-excel-control/`](version-2026-excel-control/README.es.md) | Los dos libros de 2026 reconstruidos con fórmulas vivas: lista de estados, días transcurridos, alerta, acción sugerida, prioridad, clave puente y un panel con filtros; un registro de facturas con total, saldo y estado por fórmula, y un consolidado mensual. |
| [`version-today-control-checks/`](version-today-control-checks/README.es.md) | Diez controles automáticos sobre todo el registro, con el archivo de hallazgos y un resumen por control. |

## Resultado con datos públicos

Los datos son el registro Road Traffic Fine Management Process: 150.370 multas y 561.470 eventos, de 2000 a 2013. Cada multa se crea, se envía y se notifica; si no se paga en los 60 días siguientes a la notificación recibe un recargo, y puede pagarse, recurrirse o enviarse a cobro. Tiene la forma del proceso original: un caso, una secuencia de pasos, un importe adeudado y los pagos realizados. Fuente y condiciones: [data/road-traffic-fines/README.md](data/road-traffic-fines/README.md).

- **Control de 2026**, sobre las 5.906 multas creadas entre julio y diciembre de 2011, con fecha de corte 31 de marzo de 2012: 3.624 urgentes (61,4 %), 1.804 cerradas, 289 en seguimiento y 189 bloqueadas. De las 3.624 urgentes, 2.523 ya habían superado su plazo de pago: la alerta no distingue lo vencido de lo que está por vencer.
- **Controles de hoy**, sobre todo el registro: 10.846 hallazgos en 10.795 casos, 10.680 para finanzas y 166 para operaciones. Al final del registro, 1.188 de ellos recaen en casos que la alerta de 2026 marca como cerrados, y 1.152 de esos son pagos de más: el control por fila muestra el caso como terminado y no ve el dinero que queda por devolver.

## Cómo ejecutarlo

Desde esta carpeta, con Python 3.12 y los paquetes fijados:

```bash
python -m pip install -r requirements.txt
python -m pytest -q tests
PYTHONPATH=src python -m opcontrol.build --v2026 out --today out
```

Las pruebas comparan cada celda calculada de los libros publicados con las reglas en Python. `opcontrol.build` escribe los dos libros y los hallazgos en `out/`; un libro recién generado guarda las fórmulas sin valores calculados hasta que Excel o LibreOffice lo abre. [BUILD.md](version-2026-excel-control/BUILD.md) explica los pasos usados para actualizar los archivos publicados.

## Código

| Módulo | Función |
|---|---|
| `opcontrol.log` | Lee el archivo de eventos y arma un registro por caso, en céntimos. |
| `opcontrol.rules_2026` | El método de 2026 fila a fila: estado a una fecha de corte, alerta, acción, prioridad y estado financiero. |
| `opcontrol.workbooks` | Escribe los dos libros de 2026 con fórmulas, listas de validación, formato condicional y el panel. |
| `opcontrol.checks` | Los diez controles de hoy. |
| `opcontrol.build` | Regenera todas las salidas publicadas. |

Las doce secciones estándar de documentación (ver [convenciones](../docs/conventions.md)) aún no están escritas.

## Confidencialidad

El método de 2026 se describe a partir de mis propios archivos de trabajo. No se publica ninguna empresa, cliente, proveedor, persona, dirección, número de factura, importe ni tarifa de ellos, y ninguno de los archivos originales está en este repositorio. Todas las cifras anteriores provienen del registro público.
