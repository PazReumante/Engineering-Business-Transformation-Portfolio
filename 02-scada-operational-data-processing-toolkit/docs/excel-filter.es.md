# SCADA-02 — Filtro con macros de Excel

Implementa en VBA, desde cero, la regla de modo exacto de
[temporal-contract.md](temporal-contract.md). Se escribió contra datos de
prueba sintéticos y funciona con cualquier exportación CSV o XLSX, como la
muestra pública de NREL en `data/nrel_2h.csv`.

## El panel (cuadro de macro de 2018)

El libro [`scada-reconstructed-workbook.xlsm`](../version-2018-excel-filter/scada-reconstructed-workbook.xlsm)
abre en la hoja `Filter`, con la forma de la herramienta de 2018: **Load file**
lee la exportación en bruto, dos listas definen el intervalo en horas y/o
minutos, una ventana opcional limita el rango de tiempo y **Accept** escribe la
hoja filtrada. Los botones ejecutan `PanelLoadFile` y `PanelAccept` (módulo
`ScadaPanel`), que usan el mismo motor descrito abajo.

## Macro paso a paso

`RunScadaFilter` (`Alt+F8`):

1. Pide un archivo CSV o XLSX (se lee, nunca se modifica).
2. Busca la cabecera en las primeras 50 líneas y la columna temporal. Si hay
   varias candidatas (`timestamp` y `datetime`, `date`+`time`...) pregunta
   cuál usar.
3. Pide el intervalo: 10, 60 o cualquier número entero de minutos.
4. Rango opcional de inicio / fin (fin excluido). Vacío = día de la primera
   fila válida, 24 h.
5. Conserva solo las filas cuya marca temporal es exactamente una marca. Nunca
   elige la fila más cercana. Las marcas sin dato quedan `missing`; los
   duplicados contradictorios quedan `conflict`.
6. Escribe una **hoja nueva** con un resumen (leídas, esperadas, retenidas,
   faltantes, conflictos, marcas temporales descartadas) y las marcas.

Si algo falla, se restaura la configuración de Excel y se muestra un mensaje.

## Equivalencia con los oráculos

`RunScadaSelfTests` repite, con valores escritos a mano desde el contrato:
144/24/72/12 marcas, medianoche, turnos que cruzan medianoche, segundos
fraccionarios, cabecera desplazada, pares fecha+hora, ambigüedad, duplicados,
valores inválidos y ventanas incorrectas. Son los mismos casos que
`tests/test_oracles.py`.

## Construcción y límites

Ver [../version-2018-excel-filter/BUILD.md](../version-2018-excel-filter/BUILD.md). La autoprueba aún no se ha
ejecutado en Excel de escritorio.
