# SCADA-02 — Filtro con macros de Excel

Tarea: FRO-31. Implementa en VBA, desde cero y solo con datos sintéticos, la
regla de modo exacto de [temporal-contract.md](temporal-contract.md).

## Qué hace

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

Ver [../excel/BUILD.md](../excel/BUILD.md). Aún no ejecutado en Excel de
escritorio (bloqueo registrado allí).
