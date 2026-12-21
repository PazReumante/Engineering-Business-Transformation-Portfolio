# Versión de 2018: filtro en Excel con macros

Versión en inglés: [README.md](README.md). Versión actual: [`../version-today-analyzer/`](../version-today-analyzer/).

En 2018 construí un filtro en Excel para los datos del SCADA de una planta de ósmosis inversa. El filtro toma una lectura en cada marca de tiempo fija, por ejemplo cada 10 minutos o cada hora, y escribe el resultado en una hoja nueva. Según mi registro, el filtrado pasó de alrededor de una semana de trabajo manual a entre 10 y 15 minutos. El libro original no se conserva: los archivos de esta carpeta reconstruyen el mismo método con código nuevo y lo aplican a datos públicos.

## Archivos

| Archivo | Contenido |
|---|---|
| [`scada-reconstructed-workbook.xlsm`](scada-reconstructed-workbook.xlsm) | El cuadro de macro: **Load file**, listas de horas y minutos, una ventana de tiempo opcional y **Accept**. No contiene datos. |
| [`output-2018-exact-marks.xlsx`](output-2018-exact-marks.xlsx) | La salida del filtro sobre el export público de NREL: una hoja por intervalo (10 minutos y 1 hora), una fila por marca, con su gráfico. Ninguna celda queda vacía: si una marca no tiene lectura válida, la celda dice por qué. |
| `panel-2018-recreation.png` | Vista del cuadro de macro, dibujada a partir de las celdas del propio libro. |
| `output-2018-exact-marks.png` | Vista de las primeras marcas de la hoja de 10 minutos y de su gráfico. |
| [`vba/`](vba/) | Los siete módulos VBA con los que se construye el libro. |
| [`BUILD.md`](BUILD.md) | Cómo se construye el libro a partir de `vba/` y cómo se comprueba (en inglés). |

GitHub no muestra archivos de Excel en el navegador, así que las dos imágenes de abajo muestran lo que contienen los libros. Ambas las genera `scada_toolkit.views`.

![El cuadro de macro: botones Load file y Accept, casillas de horas y minutos, ventana de tiempo opcional y casilla de estado](panel-2018-recreation.png)

![Las primeras marcas de la hoja de 10 minutos en una tabla, con la presión de alimentación y el caudal de permeado del ensayo](output-2018-exact-marks.png)

## Cómo usarlo

1. Abre `scada-reconstructed-workbook.xlsm` en Excel de escritorio (Windows o Mac) y habilita las macros.
2. Pulsa **Load file** y elige un export en bruto, por ejemplo [`../data/nrel_2h.csv`](../data/nrel_2h.csv) (2 horas de datos de NREL).
3. Elige las horas o los minutos y pulsa **Accept**. Aparece una hoja nueva con una fila por marca y un resumen de filas leídas, marcas sin dato y marcas en conflicto.

El mismo método se ejecuta en Python, desde la carpeta del proyecto:

```bash
PYTHONPATH=src python -m scada_toolkit.exact_workbook data/nrel_export.csv.gz version-2018-excel-filter/output-2018-exact-marks.xlsx
PYTHONPATH=src python -m scada_toolkit.vba_project    # reconstruye el .xlsm a partir de vba/
```

## Código y pruebas

El código Python es común a las dos versiones y está en [`../src/scada_toolkit/`](../src/scada_toolkit/). Los módulos de esta versión son `filter` (filtro por marca exacta), `exact_workbook` (libro de salida) y `vba_project` (libro con macros). Pruebas: `tests/test_filter.py`, `tests/test_oracles.py`, `tests/test_exact_workbook.py`, `tests/test_vba_project.py` y `tests/test_excel_vba.py`.

## Límites

- Solo se recrea la parte de ósmosis inversa del filtro de 2018. Las variables de aguas servidas no se recrean.
- La autoprueba del libro aún no se ha ejecutado en Excel de escritorio. `BUILD.md` registra las comprobaciones hechas sin Excel.
- Datos: NREL, *Experimental Wave Desalination Data* (2025), CC BY 4.0. Fuentes y derivación: [`../data/README.md`](../data/README.md).
