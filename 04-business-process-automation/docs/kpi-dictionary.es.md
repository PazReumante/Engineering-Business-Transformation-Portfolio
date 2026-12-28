# BPA-01: Diccionario de KPI de cumplimiento y seguridad de plantas

- **Proyecto:** BPA (Business Process Automation)
- **Versión:** 1.0. Reemplaza a la versión 0.3, que definía KPI para siete contratos con datos de diseño.
- **Etiqueta de evidencia:** reconstrucción con datos públicos. Los KPI vienen de mi experiencia en reportes de operación y mantenimiento; las cifras, de registros públicos de la EPA y de OSHA ([fuentes de datos](../data/README.es.md)).
- **Versión en inglés:** [kpi-dictionary.md](kpi-dictionary.md)

## 1. Propósito y alcance

El diccionario fija, para cada KPI, su fórmula, numerador, denominador, unidad, granularidad, periodo, columnas de origen y excepciones, de modo que cada cifra que BPA-02 escribe en [`kpi_values.csv`](../data/kpi_values.csv) se pueda recalcular a mano desde las filas de origen.

Responde dos preguntas que un responsable de operación de varias plantas contesta cada mes: si cada planta cumple su permiso de descarga y reporta a tiempo, y con qué frecuencia y gravedad se lesionan las personas en el trabajo. Dos fuentes públicas, con estructuras distintas, las responden:

| Fuente | Unidad de análisis | Periodo | Alcance |
|---|---|---|---|
| Informes de monitoreo de descargas (DMR) de la EPA | Un valor informado: permiso, punto de descarga, parámetro, estadístico y periodo de monitoreo | Año fiscal de Estados Unidos (octubre a septiembre) | 23 plantas de aguas servidas de Nevada, FY2013 a FY2019 |
| Formulario 300A de OSHA | El resumen anual de un establecimiento | Año calendario | 863 establecimientos de suministro de agua y tratamiento de aguas servidas de Estados Unidos (NAICS 2213), 2019 |

La versión 0.3 también cubría tickets, mantenimiento preventivo, entregables y facturación. Ningún conjunto de datos público registra esos procesos en plantas reales, por eso quedan fuera de la versión 1.0.

## 2. Convenciones

- Cada ratio se calcula de forma exacta con conteos enteros; solo se redondea al escribirlo, a un decimal y hacia arriba en el punto medio.
- Un KPI con denominador 0 no se escribe. Ninguna celda de `kpi_values.csv` queda vacía.
- Granularidad: **planta** (un permiso de la EPA o un establecimiento de OSHA), **naics** (código de industria de OSHA) y **portafolio** (todas las plantas de la fuente).
- Un periodo de monitoreo de la EPA pertenece al año fiscal en que termina.

## 3. Regla de agregación

Un KPI de ratio para un grupo de plantas es la suma de los numeradores dividida por la suma de los denominadores. Nunca es el promedio de los ratios de cada planta, porque el promedio da a una planta con 9 valores el mismo peso que a una con 376.

Ejemplo con KPI-01 en FY2017. Diecinueve plantas tuvieron ese año valores con límite exigible. Una de ellas, NV0023574, cumplió 0 de sus 9 valores con límite; las otras dieciocho cumplieron entre el 80,0 % y el 100 %.

| Método | Resultado |
|---|---|
| Suma de numeradores sobre suma de denominadores: 2.891 de 2.961 valores | **97,6 %** |
| Promedio de los 19 ratios por planta | 91,9 % |

El promedio subestima el portafolio en 5,7 puntos por una planta que aporta el 0,3 % de los valores. `test_portfolio_is_weighted_not_averaged` comprueba las dos cifras.

## 4. Catálogo de KPI

### KPI-01: Cumplimiento de los límites de descarga

| Campo | Definición |
|---|---|
| Pregunta | De los valores que debían cumplir un límite, ¿cuántos lo cumplieron? |
| Fórmula | numerador / denominador × 100 |
| Denominador | Valores con límite exigible (`LIMIT_TYPE_CODE` = `ENF` y un valor de límite) y con valor informado |
| Numerador | Esos valores sin incumplimiento del límite de descarga (`E90`) |
| Unidad y granularidad | % por planta y año fiscal, y portafolio |
| Excepciones | Los límites de alerta (`ALR`) quedan fuera: según la definición de la EPA, nunca generan incumplimiento. También quedan fuera los valores que solo se informan, sin límite. |

### KPI-02: Reporte a tiempo

| Campo | Definición |
|---|---|
| Pregunta | De todos los valores que exigía un permiso, ¿cuántos llegaron a tiempo a la EPA? |
| Fórmula | numerador / denominador × 100 |
| Denominador | Todos los valores de monitoreo de la planta en el periodo |
| Numerador | Valores recibidos con `DAYS_LATE` = 0 (un campo vacío cuenta como 0), con valor o con código NODI, y sin incumplimiento por falta de entrega (`D80` o `D90`) |
| Unidad y granularidad | % por planta y año fiscal, y portafolio |
| Excepciones | Ninguna. Un valor que nunca llegó cuenta solo en el denominador. |

### KPI-03: Cobertura de medición

| Campo | Definición |
|---|---|
| Pregunta | Cuando había algo que medir, ¿se midió? |
| Fórmula | numerador / denominador × 100 |
| Denominador | Valores cuyo código NODI no indica que la medición no era exigible: `C` sin descarga, `9` monitoreo condicional no exigido, `7` sin afluente, `2` operación detenida, `F` caudal insuficiente |
| Numerador | Los que tienen valor informado, o NODI `B` (bajo el límite de detección) o `Q` (no cuantificable), que indican que la muestra se analizó |
| Unidad y granularidad | % por planta y año fiscal, y portafolio |
| Excepciones | Códigos como `E` no se tomó la muestra, `D` muestra perdida o `G` falla del equipo de muestreo siguen en el denominador: la medición correspondía y no se hizo. |

### KPI-04: Frecuencia de casos con días perdidos

| Campo | Definición |
|---|---|
| Pregunta | ¿Cuántas lesiones o enfermedades alejaron a las personas del trabajo, por millón de horas trabajadas? |
| Fórmula | `total_dafw_cases` × 1.000.000 / `total_hours_worked` |
| Unidad y granularidad | Casos por 1.000.000 h, por establecimiento, código NAICS y portafolio, 2019 |
| Excepciones | El ETL rechaza un resumen sin horas, que no cuenta. También rechaza uno con más horas de las que la dotación máxima de su tramo podría trabajar en un año: 19 personas × 8.760 h en el tramo 1 y 249 × 8.760 h en el tramo 2. Cuatro resúmenes de 2019 no pasan esa prueba. |

### KPI-05: Gravedad por días perdidos

| Campo | Definición |
|---|---|
| Pregunta | ¿Cuántas jornadas se perdieron, por millón de horas trabajadas? |
| Fórmula | `total_dafw_days` × 1.000.000 / `total_hours_worked` |
| Unidad y granularidad | Días por 1.000.000 h, por establecimiento, código NAICS y portafolio, 2019 |
| Excepciones | Las de KPI-04. |

### KPI-06: Frecuencia de casos registrables

| Campo | Definición |
|---|---|
| Pregunta | ¿Cuántas lesiones o enfermedades registrables de cualquier tipo, por millón de horas trabajadas? |
| Fórmula | (`total_dafw_cases` + `total_djtr_cases` + `total_other_cases`) × 1.000.000 / `total_hours_worked` |
| Unidad y granularidad | Casos por 1.000.000 h, por establecimiento, código NAICS y portafolio, 2019 |
| Excepciones | Las de KPI-04. |

## 5. Resultados del portafolio

EPA, 23 plantas de aguas servidas de Nevada:

| Año fiscal | KPI-01 | KPI-02 | KPI-03 |
|---|---|---|---|
| FY2013 | 99,6 % (1.344 / 1.350) | 73,9 % (8.242 / 11.147) | 99,4 % (7.109 / 7.152) |
| FY2014 | 99,9 % (1.350 / 1.352) | 87,1 % (9.472 / 10.874) | 99,7 % (7.086 / 7.108) |
| FY2015 | 99,4 % (1.394 / 1.403) | 88,7 % (9.976 / 11.246) | 99,1 % (7.455 / 7.522) |
| FY2016 | 99,9 % (2.174 / 2.176) | 89,9 % (12.847 / 14.288) | 93,7 % (9.286 / 9.912) |
| FY2017 | 97,6 % (2.891 / 2.961) | 88,9 % (15.695 / 17.656) | 96,6 % (11.901 / 12.314) |
| FY2018 | 97,8 % (2.949 / 3.015) | 91,9 % (16.164 / 17.583) | 93,3 % (12.206 / 13.084) |
| FY2019 | 98,3 % (2.802 / 2.850) | 93,2 % (16.202 / 17.381) | 94,6 % (12.101 / 12.786) |

OSHA, 2019, 134.485.984 horas trabajadas:

| Alcance | KPI-04 | KPI-05 | KPI-06 |
|---|---|---|---|
| NAICS 221310, suministro de agua y riego | 11,7 | 338,7 | 25,3 |
| NAICS 221320, tratamiento de aguas servidas | 9,5 | 454,5 | 24,9 |
| Portafolio | 11,1 (1.487 casos) | 372,7 (50.121 días) | 25,2 (3.390 casos) |

## 6. Control de calidad sobre la marca de incumplimiento de la EPA

KPI-01 usa la marca `E90` de la EPA. BPA-02 además recalcula cada límite exigible con el valor, el operador y el límite, y compara ambos resultados (`kpis.limit_check`):

| Resultado | Valores |
|---|---|
| La marca y el recálculo coinciden | 15.063 |
| Hay `E90`, pero el valor cumple el límite tal como está escrito | 10 |
| El valor no cumple el límite tal como está escrito, pero no hay `E90` | 34 |

Las 44 diferencias son el 0,3 % de los valores comprobados. Se conservan como las publicó la EPA. El control las cuenta para que un analista las revise con el permiso antes de apoyarse en la cifra de una sola planta.

## 7. Trazabilidad

| KPI | Código | Prueba |
|---|---|---|
| KPI-01 a KPI-03 | `kpis.compute_epa` | `test_kpi01_matches_an_independent_count`, `test_portfolio_is_weighted_not_averaged` |
| KPI-04 a KPI-06 | `kpis.compute_osha` | `test_osha_rates` |
| Redondeo | `Kpi.present` | `test_rounding_half_up` |
| Control de la marca de incumplimiento | `kpis.limit_check` | `test_limit_check` |
