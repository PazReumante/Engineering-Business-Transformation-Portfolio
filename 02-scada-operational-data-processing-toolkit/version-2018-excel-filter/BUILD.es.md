# Cómo se construye `scada-reconstructed-workbook.xlsm` (SCADA-02)

[English](BUILD.md)

El libro con macros recrea el cuadro de filtro de 2018 como un panel en la hoja `Filter`: **Load file**, listas de horas y minutos, una ventana de tiempo opcional y **Accept**. Solo contiene el panel y los siete módulos VBA de [`vba/`](vba/): ningún dato y ningún original privado.

## Cómo se construye

Se genera desde las fuentes `.bas`, sin Excel:

```bash
cd 02-scada-operational-data-processing-toolkit
PYTHONPATH=src python -m scada_toolkit.vba_project
```

`scada_toolkit.vba_project` escribe el proyecto VBA (`vbaProject.bin`) desde el código fuente siguiendo [MS-OVBA], sin código compilado, así que Excel compila los módulos al abrir el libro. XlsxWriter escribe la hoja del panel, las listas y los dos botones. La salida es determinista: las mismas fuentes dan los mismos bytes, y `tests/test_vba_project.py` falla si el libro subido no coincide con los archivos `.bas`. **Después de cualquier cambio en `vba/`, hay que reconstruir el libro y subirlo.**

Módulos: `ScadaParse`, `ScadaIO`, `ScadaFilter`, `ScadaMain`, `ScadaSelfTest` (motor del filtro y autopruebas), `ScadaForm` (la lógica detrás del panel) y `ScadaPanel` (las macros de los dos botones).

## Cómo se usa

1. Abrir el libro en Excel de escritorio (Windows o Mac) y habilitar las macros.
2. Pulsar **Load file** y elegir un export en bruto, por ejemplo [`../data/nrel_2h.csv`](../data/nrel_2h.csv). El panel completa la columna de marca de tiempo y propone la ventana de tiempo del archivo.
3. Elegir las horas o los minutos (por ejemplo 0 h y 10 min) y pulsar **Accept**. Aparece una hoja nueva con una fila por marca de tiempo y un resumen de filas leídas, marcas sin datos y marcas en conflicto.
4. Opcional: ejecutar `RunScadaSelfTests` (`Alt+F8`). Resultado esperado: `Failed: 0`.

`RunScadaFilter` sigue funcionando desde `Alt+F8` con los diálogos paso a paso.

## Comprobaciones sin Excel

- `tests/test_vba_project.py`: cada módulo se descomprime de vuelta a su fuente `.bas`, el proyecto se abre con `olefile` y los botones apuntan a `PanelLoadFile` y `PanelAccept`.
- `tests/test_excel_vba.py`: reglas estáticas sobre cada `.bas` (ver más abajo).
- LibreOffice importa los nueve módulos (los siete anteriores más los del libro y la hoja) y enlaza los dos botones. Se comprobó a mano durante el desarrollo; LibreOffice no ejecuta VBA de Excel con fidelidad, así que no es una prueba de comportamiento.

En Excel de escritorio, `RunScadaSelfTests` contrasta el filtro con valores esperados escritos a mano a partir del contrato temporal. El resultado esperado es `Failed: 0`.

## Límites de diseño

- Sin ActiveX, sin `Declare` (API de Windows), sin `CreateObject` y sin `Scripting.Dictionary`: funciona en Windows y en Mac. El panel usa celdas de la hoja y botones de formulario en lugar de un UserForm, así que no necesita archivo de diseñador.
- Solo arreglos; el archivo de origen se abre en solo lectura y nunca se modifica.
- La configuración de la aplicación (actualización de pantalla, cálculo, eventos, alertas y barra de estado) se guarda al empezar y se restaura en todas las salidas, también ante errores.
- La salida siempre es una hoja **nueva** con un nombre único.

[MS-OVBA]: https://learn.microsoft.com/en-us/openspecs/office_file_formats/ms-ovba/
