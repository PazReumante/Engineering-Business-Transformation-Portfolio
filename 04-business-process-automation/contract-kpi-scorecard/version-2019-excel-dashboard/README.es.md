# Versión 2019: tablero en Excel con macros

Versión en inglés: [README.md](README.md). Versión de hoy: [`../version-today-pipeline/`](../version-today-pipeline/README.es.md).

El archivo de 2019 era un solo libro. Una portada listaba los siete contratos y llevaba a la hoja de cada uno; cada hoja mostraba el nombre del administrador de contrato y los KPIs, y cada cifra salía directamente de una hoja maestra. Sus macros movían entre esas hojas y cargaban los datos de cada mes en la hoja maestra. Este libro reconstruye esa estructura y esas dos macros con código nuevo, sobre datos públicos de OSHA. El original se perdió, así que la disposición sigue mi relato y mi propia revisión de esta reconstrucción.

## Archivos

| Archivo | Qué contiene |
|---|---|
| [`kpi-scorecard-2019.xlsm`](kpi-scorecard-2019.xlsm) | El libro con macros: **Dashboard**, hojas **Contrato A** a **Contrato G**, **Maestra**, **KPIs** y **Fuentes**. Las etiquetas están en español, como en 2019. |
| [`vba/`](vba/) | Código de los dos módulos de macros, `KpiNav.bas` (navegación) y `KpiCarga.bas` (carga de datos), tal como están guardados en el libro. |
| `dashboard-2019.png` | Vista de la hoja Dashboard con sus valores. |

GitHub no muestra archivos Excel, así que la imagen enseña la hoja Dashboard. La genera `contract_kpis.dashboard`.

![Hoja Dashboard: para cada uno de los siete contratos, su administrador, porcentaje de KPIs que cumplen la meta, índice de frecuencia, índice de gravedad, número de KPIs con dato y un enlace a su hoja; debajo, el resumen general con la meta y el valor de los cuatro KPIs por contrato, en verde si cumple la meta y en rojo si no](dashboard-2019.png)

## Cómo funciona el libro

- **Maestra** tiene una fila por contrato y KPI (28 filas): contrato, código del KPI, período, numerador, denominador y fuente.
- Cada hoja **Contrato** muestra al administrador (ADC A a ADC G) y los cuatro KPIs del caso, K08 a K11, con los códigos del archivo original. Sus valores son fórmulas `SUMIFS` sobre Maestra: numerador x factor / denominador. Un KPI con índice dice *Cumple* o *No cumple*; K09 de una planta sin hallazgos dice *Sin hallazgos (0 de 0)* y no se evalúa. Si Maestra no tuviera la fila, la celda diría *Por cargar*. Valor y estado se ven en verde cuando el KPI cumple la meta y en rojo cuando no. La celda D4 da el estado de cumplimiento: el porcentaje de KPIs evaluados que cumplen la meta.
- **Dashboard** tiene una columna por contrato: administrador, estado de cumplimiento, índices de frecuencia y de gravedad, KPIs con dato y enlace a la hoja. Su columna *Cartera* suma numeradores y denominadores desde Maestra. Debajo, **RESUMEN GENERAL** muestra la meta de cada KPI y su valor en cada contrato, con los mismos colores de las hojas de contrato.
- **KPIs** lista la fórmula, la frecuencia, la meta y la fuente de cada meta, y explica por qué K01 a K07 quedan fuera. **Fuentes** da la fuente de OSHA, su licencia y qué planta alimenta cada contrato, los totales del sector en que se basan las metas de seguridad y las listas de premios NACWA de K08.

## Macros

Excel pregunta al abrir el archivo si se habilitan las macros. Sin ellas, las fórmulas y los enlaces siguen funcionando; solo dejan de funcionar los botones.

| Botón | Hoja | Qué hace |
|---|---|---|
| **Cargar datos** | Dashboard | Pide un archivo CSV y escribe período, numerador, denominador y fuente en las filas que corresponden de Maestra, y luego recalcula. Informa en la celda A3 cuántas filas cargó, cuántas no tenían su contrato o KPI en Maestra y cuántas traían cifras que no eran números. |
| **Hoja maestra** | Dashboard | Abre Maestra. |
| **Dashboard** | cada hoja Contrato y Maestra | Vuelve al Dashboard. |
| **Contrato anterior** / **Contrato siguiente** | cada hoja Contrato | Pasa al contrato anterior o al siguiente, y de G vuelve a A. |

El CSV de **Cargar datos** tiene una fila por contrato y KPI. Sus columnas se buscan por el encabezado, en inglés o en español: `contract`/`Contrato`, `kpi`/`Código KPI`, `numerator`/`Numerador` y `denominator`/`Denominador` son obligatorias; `period`/`Período` y `source`/`Fuente` son opcionales. Los números usan punto como separador decimal. La tabla que escribe la versión de hoy, [`kpi_long.csv`](../version-today-pipeline/kpi_long.csv), se carga tal cual.

Las macros solo leen el CSV que elige quien usa el libro, se mueven entre hojas y escriben en Maestra. No se ejecutan al abrir el archivo y no usan llamadas a la API de Windows, objetos externos, comandos del sistema ni red; una prueba lo comprueba.

## Cómo se genera

`python -m contract_kpis` (desde `src/`) escribe el libro con XlsxWriter. El proyecto VBA que lleva dentro se arma a partir de los archivos de `vba/` con `contract_kpis.vba_build`, que sigue el formato de archivo publicado (MS-OVBA) y no necesita Excel. La misma entrada da siempre el mismo archivo, y una prueba comprueba que el libro del repositorio coincide con uno recién generado.

El libro se recalcula al abrirse. Sus valores se comprobaron contra el código Python recalculándolo en LibreOffice.

## Límites

- K08, K10 y K11 son anuales: NACWA y OSHA publican una cifra por planta y año. K09 cubre las inspecciones de OSHA de 2015 a 2019, porque una planta no tiene inspecciones todos los años; A, F y G muestran *Sin hallazgos (0 de 0)*.
- Finanzas, mantenimiento y Plan de Normalización (K01 a K07) quedan fuera: ninguna planta los publica.
- No se conservaron el formato, las fórmulas ni el código de macros exactos del archivo original, así que aquí no se afirman.
- Las macros se comprobaron con pruebas sobre su código y sobre el proyecto guardado en el archivo, no ejecutándolas en Excel. LibreOffice abre el libro y sus valores, pero no ejecuta estas macros.
