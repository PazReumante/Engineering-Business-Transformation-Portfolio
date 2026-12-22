# Versión actual: analizador SCADA de ósmosis inversa

Versión en inglés: [README.md](README.md). Versión de 2018: [`../version-2018-excel-filter/`](../version-2018-excel-filter/).

Una página web que toma el export en bruto del SCADA de una planta de ósmosis inversa y entrega lo que el filtro de 2018 no entregaba: un resumen de cada ventana completa en lugar de una lectura por marca, la calidad del dato de cada ventana, el caudal de permeado y el paso de sales normalizados según ASTM D4516, y alertas con umbrales ajustables. También mide una regla de limpieza frente a las limpiezas reales de una planta, con un umbral fijo y con gráficos de control (Shewhart, EWMA y CUSUM), y exporta los resultados a Excel. El archivo se procesa en el navegador y no se envía a ningún servidor.

## Archivos

| Archivo | Contenido |
|---|---|
| [`index.html`](index.html) | La página del analizador. |
| [`motor.js`](motor.js) | Motor de cálculo: lectura del archivo, detección de columnas, normalización, ventanas y gráficos de control. |
| [`eswrt.json`](eswrt.json) | Historial que carga la página (ESWRT): por tren, la DP normalizada diaria y los tres indicadores diarios (caudal, paso de sales y DP), más las 18 limpiezas reales. |
| [`build_eswrt_json.py`](build_eswrt_json.py) | Reconstruye `eswrt.json` a partir de [`../data/eswrt/`](../data/eswrt/). |
| [`output-today-ro-indicators.xlsx`](output-today-ro-indicators.xlsx) | Indicadores normalizados por ventana sobre el export público de NREL, generados por `scada_toolkit.ro_kpis`. |
| `output-today-ro-indicators.png`, `cleaning-rule-eswrt.png` | Vistas de los indicadores y de la regla de limpieza, generadas por `scada_toolkit.views`. |

![Caudal de permeado y paso de sales, medidos y normalizados, en las 88 ventanas válidas; las líneas normalizadas son mucho más planas](output-today-ro-indicators.png)

![Subida normalizada de la presión diferencial por tren, con el umbral de 15 % y las fechas de las limpiezas reales](cleaning-rule-eswrt.png)

## Cómo usarlo

Los navegadores no permiten que una página abierta desde el disco lea otros archivos, así que hay que servir la carpeta del proyecto:

```bash
cd 02-scada-operational-data-processing-toolkit
python -m http.server 8000
```

Luego abre <http://localhost:8000/version-today-analyzer/>.

1. La página carga como ejemplo el export público de NREL de [`../data/nrel_export.csv.gz`](../data/).
2. Para analizar otra planta, carga su export en CSV o Excel. La página reconoce las columnas por su nombre, en español o inglés, y propone las unidades y el formato de fecha. Si no reconoce una columna, dice cuál falta.
3. El **Intervalo** se escribe a mano, en minutos, horas o días. Con 1 día o más, la sección **Tendencia de 2 años con el intervalo elegido** aplica ese intervalo al historial ESWRT (3 trenes, 772 días, 332 con dato por tren, 18 limpiezas): caudal de permeado, paso de sales y presión diferencial, cada uno como empeoramiento respecto de la referencia de su ciclo entre limpiezas. Con ventanas de 15 días y cobertura mínima de 80 %, quedan 18 de 52 ventanas válidas por tren, porque el registro diario continuo empieza cerca del día 495.
4. Mueve los umbrales para ver su efecto y usa **Exportar a Excel** para los resultados. En el Excel ninguna celda queda vacía: donde no hay cifra, la celda dice por qué, por ejemplo «no aplica: ventana cobertura baja». Las tipografías y la librería de Excel se cargan desde internet.

## Resultados con datos públicos

*Medidos con los archivos de este repositorio.*

- Export de NREL: 240.041 lecturas forman 119 ventanas de 10 minutos, de las que 88 son válidas. Al normalizar, el coeficiente de variación entre ventanas baja del 15,9 % al 4,9 % en el caudal de permeado y del 24,1 % al 13,1 % en el paso de sales. Son las mismas cifras que entrega `scada_toolkit.ro_kpis`.
- Historial de la planta ESWRT, regla «limpiar cuando la DP normalizada sube un 15 %»: 7 de sus 17 avisos terminan en una limpieza registrada (41 %).
- Prueba fuera de muestra (calibración en los días 488 a 629, prueba en los días 630 a 771, 6 limpiezas): la regla fija del 15 % alcanza una precisión del 40 %, frente al 30 % de un aviso al azar, y avisa en los 7 días previos a 6 de 6 limpiezas. Los gráficos de control alcanzan entre el 31 % y el 36 %.

*Interpretación.* En esta planta, los gráficos de control no superaron a la regla fija. Con 6 limpiezas de prueba, una diferencia de pocos puntos no es concluyente, y una sola planta no indica cómo se comportan las reglas en otra.

## Código y pruebas

Los módulos Python de esta versión son `ro_kpis` (indicadores normalizados), `cleaning_rule` (regla frente a limpiezas reales) y `views` (imágenes), en [`../src/scada_toolkit/`](../src/scada_toolkit/). `tests/test_web_analyzer.py` comprueba que `eswrt.json` coincide con el historial público y que existen todos los archivos que carga la página. `tests/js/motor.test.js` prueba con Node el motor de la página, `motor.js`: el lector, la detección de columnas, las cifras de NREL indicadas arriba, la regla de limpieza y la prueba fuera de muestra. `tests/test_motor_js.py` ejecuta esas pruebas en la integración continua.

## Métodos y fuentes

- ASTM D4516, *Standard Practice for Standardizing Reverse Osmosis Performance Data*. Factor de temperatura de DuPont FilmTec (referencia 25 °C); presión osmótica de NaCl por van 't Hoff.
- ISO 7870-2:2023 (gráficos de Shewhart), ISO 7870-4:2021 (gráficos de suma acumulada) e ISO 7870-6:2024 (gráficos EWMA). Montgomery, D. C., *Introduction to Statistical Quality Control*, 8.ª edición, Wiley.
- Sitterley, K., Jenne, S. y Binger, Z. (2025). *Experimental Wave Desalination Data with Variable Feed and Pressure Input*. NREL, MHKDR, envío 649. CC BY 4.0. <https://mhkdr.openei.org/submissions/649>
- Su, Y. H. (2026). *Auditable clean-in-place decision support from routine single-plant SWRO SCADA: reproducibility deposit*. Zenodo. <https://doi.org/10.5281/zenodo.21055948>. Datos CC BY 4.0.
