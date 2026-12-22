# Versión de hoy: flujo de datos y tablero

Versión en inglés: [README.md](README.md). Versión 2019: [`../version-2019-excel-dashboard/`](../version-2019-excel-dashboard/README.es.md).

Hoy guardaría los datos en una sola tabla larga, los validaría antes de calcular nada y generaría el tablero desde código, para que cada actualización mensual sea un comando y cada cifra lleve su fuente. Esta carpeta contiene esa versión, con los mismos datos públicos de OSHA que el libro de 2019.

## Archivos

| Archivo | Qué contiene |
|---|---|
| [`kpi_long.csv`](kpi_long.csv) | Una fila por contrato y KPI (28), más tres filas de cartera: período, numerador, denominador, valor, unidad, estado del dato y fuente |
| [`dashboard.html`](dashboard.html) | Tablero autocontenido, sin peticiones externas: dos gráficos de barras y la tabla de los cuatro KPIs, en modo claro y oscuro |
| `dashboard-today.png` | Vista estática de los dos gráficos |

![Índices de frecuencia y de gravedad de los siete contratos en 2019, cada uno con el índice de la cartera como línea discontinua](dashboard-today.png)

## Qué cambia respecto de 2019

| Libro de 2019 | Hoy |
|---|---|
| Fórmulas copiadas en cada hoja de contrato | Un solo cálculo en código, cubierto por pruebas |
| Una cifra faltante o errónea aparece como un valor raro | La validación detiene la ejecución y nombra el contrato y el problema: planta faltante, cero horas, conteo negativo, menos días que casos |
| La fuente de una cifra está en la hoja maestra | Cada fila de la tabla larga nombra su fuente y el estado del dato |
| La cartera como una fórmula aparte | La cartera es la suma de numeradores sobre la suma de denominadores, contrastada en las pruebas con el promedio de los índices |

## Estado del dato

Cada fila indica en qué estado está su cifra: hoy todas son `public_data` (K08 de NACWA; K09 de las inspecciones de OSHA; K10 y K11 de OSHA Form 300A). K09 de A, F y G tiene numerador 0, denominador 0 y valor vacío: no hubo hallazgos que cerrar, así que no hay índice que calcular, y la columna de fuente lo dice.

## Código y pruebas

El código está en [`../../src/contract_kpis/`](../../src/contract_kpis/); los módulos de esta versión son `pipeline` y `dashboard`. Pruebas: `tests/test_contract_kpis.py`.
