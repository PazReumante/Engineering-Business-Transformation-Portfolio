# Filtro de datos SCADA: 2018 y hoy

Versión en inglés: [case-2018-then-and-now.md](case-2018-then-and-now.md).

## 2018: lo que construí

*Evidencia: histórica (declarada). El libro original no se conserva; los hechos son el relato de la autora.*

**Problema.** El SCADA de una planta de ósmosis inversa y de una planta de aguas servidas del mismo cliente entregaba sus datos en un Excel sin formato, con millones de registros. Los ingenieros de proceso filtraban esos datos a mano para revisar el estado de las membranas, y el trabajo tomaba alrededor de una semana.

**Qué construí.** Un filtro en Excel con un cuadro de macro: un botón cargaba el archivo en bruto, una lista definía cada cuántos minutos u horas filtrar y, al aceptar, devolvía una hoja nueva con todas las variables de análisis en marcas de tiempo fijas (por ejemplo cada 10 minutos o cada hora). Además automaticé con macros un dashboard de resumen ejecutivo que estructuraba los datos para su análisis.

**Variables.** Ósmosis inversa: pH, temperatura, conductividad, turbiedad, TDS, caudal de entrada y caudal acumulado. Aguas servidas: DBO5, DQO, SST, fósforo total, NKT, coliformes, oxígeno disuelto, sólidos sedimentables, SSVLM, SSTLM, IVL y relación F/M, entre otras. Una tabla de prioridades ordenaba los indicadores, con conductividad y TDS como críticos.

**Quién lo usaba.** Los ingenieros de proceso de la planta graficaban la salida; el ingeniero de proceso y el jefe de procesos decidían con ella si limpiar o cambiar membranas. El dashboard lo usaba la gerencia de O&M: gerentes, jefes e ingenieros de proceso.

**Resultado.** El filtrado pasó de alrededor de una semana de trabajo manual a 10 o 15 minutos.

## La recreación

*Evidencia: reconstrucción con datos públicos.*

El mismo método (una fila por marca exacta de tiempo) está reconstruido en Python, `scada_toolkit.filter.select_exact`, y en VBA. La recreación cubre solo la planta de ósmosis inversa; las variables de aguas servidas no se recrearon. Datos: NREL, *Experimental Wave Desalination Data* (2025), una membrana de agua de mar leída cada 0,25 s, licencia CC BY 4.0 (ver [data/README.md](../data/README.md)).

- 240.041 lecturas se reducen a 119 marcas de 10 minutos y 20 de una hora, todas completas.
- Leer la exportación toma menos de 2 segundos y cada filtrado menos de medio segundo en un portátil.
- La salida es un libro con una hoja por intervalo y un gráfico, como el que recibían los ingenieros: [`excel/output-2018-exact-marks.xlsx`](../excel/output-2018-exact-marks.xlsx), creado con `python -m scada_toolkit.exact_workbook`.
- El cuadro de macro está recreado en [`excel/scada-reconstructed-workbook.xlsm`](../excel/scada-reconstructed-workbook.xlsm): botón **Load file**, listas de horas y minutos, ventana de tiempo opcional y botón **Accept**, que crea la hoja filtrada. Es un panel en una hoja, con el mismo código VBA de filtrado del proyecto. Ver [excel/BUILD.md](../excel/BUILD.md).

![El cuadro de macro: botones Load file y Accept, casillas de horas y minutos, ventana de tiempo opcional y casilla de estado](../assets/panel-2018-recreation.png)

![Las primeras marcas de la hoja de 10 minutos en una tabla, con la presión de alimentación y el caudal de permeado del ensayo](../assets/output-2018-exact-marks.png)

## Hoy: qué cambiaría

*Evidencia: prototipo con datos públicos (`scada_toolkit.ro_kpis`, `scada_toolkit.cleaning_rule`).*

**1. Resumir la ventana completa, no una sola lectura.** Una marca exacta toma un instante y descarta el resto de la ventana. En los datos de NREL, el caudal de permeado en la marca se aleja de la media de su ventana entre 6 % y 44 % según el tipo de ensayo (mediana), y hasta 85 % en la peor ventana. La versión nueva entrega media, mínimo, máximo y cobertura de cada ventana.

**2. Mostrar la calidad del dato en vez de esconderla.** Cada ventana indica qué porcentaje de lecturas tiene y si hay valores fuera de rango. En NREL, por ejemplo, la presión de rechazo marca más que la de alimentación en el 99 % de las lecturas, así que la caída de presión de esa membrana no se puede calcular, y la herramienta lo dice.

**3. Normalizar antes de decidir.** El caudal y el paso de sales cambian con la presión y la temperatura aunque la membrana esté igual. Con una normalización al estilo de ASTM D4516, la variación del caudal de permeado entre ventanas válidas baja de 15,9 % a 4,9 %, y la del paso de sales de 24,1 % a 13,1 %. Lo que queda es lo que sí puede indicar un cambio en la membrana. Libro: [`excel/output-today-ro-indicators.xlsx`](../excel/output-today-ro-indicators.xlsx).

![Caudal de permeado y paso de sales, medidos y normalizados, en las 88 ventanas válidas; las líneas normalizadas son mucho más planas](../assets/output-today-ro-indicators.png)

**4. Medir la regla de limpieza antes de confiarle la decisión.** Probé la regla habitual "limpiar cuando la presión diferencial normalizada sube 15 %" contra el registro real de una desaladora industrial de agua de mar con 18 limpiezas (ESWRT, Su 2026). La regla estaba encendida antes de 12 de las 15 limpiezas con datos, pero también la mitad de todos los días, y solo 7 de sus 17 episodios de aviso terminaron en limpieza (precisión de 41 %). El mismo depósito llega a una conclusión parecida: los umbrales genéricos hay que calibrarlos en cada planta. La herramienta de hoy no reemplaza al ingeniero de proceso; le entrega indicadores normalizados y le muestra cuánto ha acertado cada regla en su propia planta.

| Umbral | Días con la regla encendida | Episodios de aviso | Terminan en limpieza | Precisión |
|---|---|---|---|---|
| 10 % | 72 % | 13 | 4 | 31 % |
| 15 % | 50 % | 17 | 7 | 41 % |
| 20 % | 31 % | 15 | 7 | 47 % |

![Subida normalizada de la presión diferencial por tren, con el umbral de 15 % y las fechas de las limpiezas reales](../assets/cleaning-rule-eswrt.png)

## Reproducir

```bash
cd 02-scada-operational-data-processing-toolkit
pip install -r requirements.txt
export PYTHONPATH=src
python -m scada_toolkit.exact_workbook data/nrel_export.csv.gz excel/output-2018-exact-marks.xlsx
python -m scada_toolkit.ro_kpis data/nrel_export.csv.gz excel/output-today-ro-indicators.xlsx
python -m scada_toolkit.cleaning_rule data/eswrt
python -m scada_toolkit.views    # las vistas PNG en assets/
```

Los dos libros de salida están en [`excel/`](../excel/), para descargarlos y abrirlos sin ejecutar nada. GitHub no muestra archivos de Excel en el navegador, así que las imágenes de arriba muestran lo que contienen.

## Fuentes

- Sitterley, K., Jenne, S. y Binger, Z. (2025). *Experimental Wave Desalination Data with Variable Feed and Pressure Input*. Marine and Hydrokinetic Data Repository, envío 649, National Renewable Energy Laboratory. CC BY 4.0. <https://mhkdr.openei.org/submissions/649>
- Su, Y. H. (2026). *Auditable clean-in-place decision support from routine single-plant SWRO SCADA: reproducibility deposit*. Zenodo. <https://doi.org/10.5281/zenodo.21055948>. Datos CC BY 4.0, código MIT.
- ASTM D4516, *Standard Practice for Standardizing Reverse Osmosis Performance Data*.
