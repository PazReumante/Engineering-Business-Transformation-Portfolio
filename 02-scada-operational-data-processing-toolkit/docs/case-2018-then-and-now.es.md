# Filtro de datos SCADA: 2018 y hoy

Versión en inglés: [case-2018-then-and-now.md](case-2018-then-and-now.md).

Las dos versiones están en carpetas separadas: el filtro de 2018 en [`version-2018-excel-filter/`](../version-2018-excel-filter/) y el analizador actual en [`version-today-analyzer/`](../version-today-analyzer/).

## 2018: lo que construí

*Evidencia: histórica, mi propio trabajo de 2018. El libro original no se conserva; esta sección lo describe, y la reconstrucción de la sección siguiente recrea su método con datos públicos.*

**Problema.** El SCADA de una planta de ósmosis inversa y de una planta de aguas servidas del mismo cliente entregaba sus datos en un Excel sin formato, con millones de registros. Los ingenieros de proceso filtraban esos datos a mano para revisar el estado de las membranas, y el trabajo tomaba alrededor de una semana.

**Qué construí.** Un filtro en Excel con un cuadro de macro: un botón cargaba el archivo en bruto, una lista definía cada cuántos minutos u horas filtrar y, al aceptar, devolvía una hoja nueva con todas las variables de análisis en marcas de tiempo fijas (por ejemplo cada 10 minutos o cada hora). Además automaticé con macros un dashboard de resumen ejecutivo que estructuraba los datos para su análisis.

**Variables.** Ósmosis inversa: pH, temperatura, conductividad, turbiedad, TDS, caudal de entrada y caudal acumulado. Aguas servidas: DBO5, DQO, SST, fósforo total, NKT, coliformes, oxígeno disuelto, sólidos sedimentables, SSVLM, SSTLM, IVL y relación F/M, entre otras. Una tabla de prioridades ordenaba los indicadores, con conductividad y TDS como críticos.

**Quién lo usaba.** Los ingenieros de proceso de la planta graficaban la salida; el ingeniero de proceso y el jefe de procesos decidían con ella si limpiar o cambiar membranas. El dashboard lo usaba la gerencia de O&M: gerentes, jefes e ingenieros de proceso.

**Resultado.** El filtrado pasó de alrededor de una semana de trabajo manual a 10 o 15 minutos.

## La recreación

*Evidencia: reconstrucción con datos públicos.*

El mismo método (una fila por marca exacta de tiempo) está reconstruido en Python, `scada_toolkit.filter.select_exact`, y en VBA. La recreación cubre solo la planta de ósmosis inversa; las variables de aguas servidas no se recrearon. Datos: NREL, *Experimental Wave Desalination Data* (2025), una membrana de agua de mar leída cada 0,25 s, licencia CC BY 4.0 (ver [data/README.md](../data/README.md)).

- 240.041 lecturas se reducen a 119 marcas de 10 minutos y 20 de una hora, todas completas.
- En las ejecuciones registradas para este caso, leer la exportación tomó entre 1,4 y 2,1 segundos y cada filtrado menos de medio segundo, en una máquina de desarrollo en la nube. Los tiempos dependen del equipo.
- El libro de salida tiene una hoja por intervalo, como en 2018, y suma el gráfico que antes hacían los propios ingenieros a partir de ella: [`version-2018-excel-filter/output-2018-exact-marks.xlsx`](../version-2018-excel-filter/output-2018-exact-marks.xlsx), creado con `python -m scada_toolkit.exact_workbook`.
- El cuadro de macro está recreado en [`version-2018-excel-filter/scada-reconstructed-workbook.xlsm`](../version-2018-excel-filter/scada-reconstructed-workbook.xlsm): botón **Load file**, listas de horas y minutos, ventana de tiempo opcional y botón **Accept**, que crea la hoja filtrada. Es un panel en una hoja, con el mismo código VBA de filtrado del proyecto. Ver [version-2018-excel-filter/BUILD.md](../version-2018-excel-filter/BUILD.md).

![El cuadro de macro: botones Load file y Accept, casillas de horas y minutos, ventana de tiempo opcional y casilla de estado](../version-2018-excel-filter/panel-2018-recreation.png)

![Las primeras marcas de la hoja de 10 minutos en una tabla, con la presión de alimentación y el caudal de permeado del ensayo](../version-2018-excel-filter/output-2018-exact-marks.png)

## Hoy: qué cambiaría

*Evidencia: prototipo con datos públicos (`scada_toolkit.ro_kpis`, `scada_toolkit.cleaning_rule`).*

**1. Resumir la ventana completa, no una sola lectura.** Una marca exacta toma un instante y descarta el resto de la ventana. En los datos de NREL, la diferencia absoluta mediana entre el caudal de permeado en la marca y la media de su ventana de 10 minutos va de 6 % a 44 % según el tipo de ensayo, y llega a 85 % en la peor ventana. Estos ensayos de laboratorio varían la alimentación a propósito, así que las cifras muestran el riesgo del método, no su error en la planta de 2018. La versión nueva entrega media, mínimo, máximo y cobertura de cada ventana.

**2. Mostrar la calidad del dato en vez de esconderla.** Cada ventana indica qué porcentaje de lecturas tiene y si hay valores fuera de rango. En NREL, por ejemplo, la presión de rechazo marca más que la de alimentación en el 99 % de las lecturas. Como la presión no puede subir a lo largo de una membrana, esto apunta a un desfase de sensor o de calibración que la fuente no documenta. La caída de presión de esa membrana no se puede calcular, y la herramienta lo informa en lugar de entregar un número.

**3. Normalizar antes de decidir.** El caudal y el paso de sales cambian con la presión y la temperatura aunque la membrana esté igual. Con una normalización al estilo de ASTM D4516, el coeficiente de variación del caudal de permeado en las 88 ventanas válidas (de 119) baja de 15,9 % a 4,9 %, y el del paso de sales de 24,1 % a 13,1 %. Se excluyen las ventanas con menos del 80 % de sus lecturas o con menos de 10 bar de presión neta de trabajo, y la base es la mediana de las tres primeras ventanas válidas. El paso de sales se normaliza con la permeabilidad de sal calculada lectura a lectura, una aproximación mía al método de la norma. La variación que queda es la parte que la presión y la temperatura no explican. Es la señal que vale la pena seguir, pero en estos ensayos cortos de laboratorio no debe leerse como envejecimiento de la membrana: las alertas de paso de sales aparecen en un solo tipo de ensayo, y los datos no permiten saber por qué. Libro: [`version-today-analyzer/output-today-ro-indicators.xlsx`](../version-today-analyzer/output-today-ro-indicators.xlsx).

![Caudal de permeado y paso de sales, medidos y normalizados, en las 88 ventanas válidas; las líneas normalizadas son mucho más planas](../version-today-analyzer/output-today-ro-indicators.png)

**4. Medir la regla de limpieza antes de confiarle la decisión.** Probé la regla habitual "limpiar cuando la presión diferencial normalizada sube 15 %" contra el registro de una desaladora industrial de agua de mar, anonimizada, con 18 limpiezas reales (ESWRT, Su 2026). En los 7 días previos a 12 de las 15 limpiezas con datos, la subida mediana de presión superaba el umbral. Pero la regla también estuvo encendida la mitad de todos los días, y solo 7 de sus 17 episodios de aviso terminaron en limpieza (precisión de 41 %). Un episodio agrupa días de aviso separados por menos de 14 días, y cuenta como terminado en limpieza si hay una entre 3 días antes de su inicio y 21 días después de su fin. El análisis del propio depósito llega a la misma conclusión: en esta planta, los umbrales genéricos de 10 a 15 % están encendidos entre el 47 % y el 65 % del tiempo, y el autor recomienda un umbral calibrado para cada planta y presentado junto con su tasa de acierto.

Mi propuesta no es dejar que una regla decida. Es entregar al ingeniero de proceso indicadores normalizados y un registro de cuánto ha acertado cada regla en la historia de su propia planta. Con una sola planta probada, las cifras de precisión de este caso no se trasladan a otra.

| Umbral | Días con la regla encendida | Episodios de aviso | Terminan en limpieza | Precisión |
|---|---|---|---|---|
| 10 % | 72 % | 13 | 4 | 31 % |
| 15 % | 50 % | 17 | 7 | 41 % |
| 20 % | 31 % | 15 | 7 | 47 % |

![Subida normalizada de la presión diferencial por tren, con el umbral de 15 % y las fechas de las limpiezas reales](../version-today-analyzer/cleaning-rule-eswrt.png)

## Reproducir

```bash
cd 02-scada-operational-data-processing-toolkit
pip install -r requirements.txt
export PYTHONPATH=src
python -m scada_toolkit.exact_workbook data/nrel_export.csv.gz version-2018-excel-filter/output-2018-exact-marks.xlsx
python -m scada_toolkit.ro_kpis data/nrel_export.csv.gz version-today-analyzer/output-today-ro-indicators.xlsx
python -m scada_toolkit.cleaning_rule data/eswrt
python -m scada_toolkit.views    # las vistas PNG, en la carpeta de cada versión
```

El libro de salida de 2018 está en [`version-2018-excel-filter/`](../version-2018-excel-filter/) y el de hoy en [`version-today-analyzer/`](../version-today-analyzer/), para descargarlos y abrirlos sin ejecutar nada. GitHub no muestra archivos de Excel en el navegador, así que las imágenes de arriba muestran lo que contienen.

## Fuentes

- Sitterley, K., Jenne, S. y Binger, Z. (2025). *Experimental Wave Desalination Data with Variable Feed and Pressure Input*. Marine and Hydrokinetic Data Repository, envío 649, National Renewable Energy Laboratory. CC BY 4.0. <https://mhkdr.openei.org/submissions/649>
- Su, Y. H. (2026). *Auditable clean-in-place decision support from routine single-plant SWRO SCADA: reproducibility deposit*. Zenodo. <https://doi.org/10.5281/zenodo.21055948>. Datos CC BY 4.0, código MIT.
- ASTM D4516, *Standard Practice for Standardizing Reverse Osmosis Performance Data*.
