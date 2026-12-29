# Cuadro de KPIs por contrato

Versión en inglés: [README.md](README.md). Forma parte de [Automatización de procesos de negocio](../README.es.md) (BPA-04).

En 2018 y 2019, en una empresa de tratamiento de aguas cuyo nombre se mantiene en reserva, diseñé un archivo mensual de KPIs de los contratos de operación y mantenimiento y lo alimenté cada mes. Mi jefe directo, el subgerente de O&M, lo usaba para evaluar a cada administrador de contrato mes a mes y en el año. El archivo se perdió. Este caso lo reconstruye en dos versiones: una fiel al libro de 2019 y otra como lo haría hoy.

## Dos versiones

| Carpeta | Qué contiene | Etiqueta de evidencia |
|---|---|---|
| [`version-2019-excel-dashboard/`](version-2019-excel-dashboard/README.es.md) | Libro Excel con macros y la estructura de 2019: una portada que lleva a siete hojas de contrato, cada una con su administrador y sus KPIs, alimentadas con fórmulas desde una hoja maestra, con botones para moverse entre hojas y cargar los datos del mes | Reconstrucción con datos públicos |
| [`version-today-pipeline/`](version-today-pipeline/README.es.md) | Tabla larga, validación y código Python que calculan los mismos KPIs, y un tablero HTML autocontenido | Mejora de hoy, con datos públicos |

Cómo funcionaba el archivo original y cómo se usaba es **trabajo original**, contado por mí; el archivo original se perdió.

![Índices de frecuencia y de gravedad de los siete contratos en 2019, cada uno con el índice de la cartera como línea discontinua](version-today-pipeline/dashboard-today.png)

## El diseño original: once KPIs

El archivo original tenía diez KPIs en cinco áreas: ingresos, costos, mantenimiento, cumplimiento del sistema de gestión integrado (SGI) y seguridad. Su KPI del SGI cubría dos cosas, el Plan de Normalización y las muestras dentro de norma, así que la reconstrucción los define como once, K01 a K11. Con ellos se evaluaba a cada administrador de contrato mes a mes y en el año.

| Código | Área | KPI | Fórmula | Frecuencia | En este caso |
|---|---|---|---|---|---|
| K01 | Ingresos y costos | Ingresos vs. presupuesto | Ingresos reales / ingresos presupuestados x 100 | Mensual y acumulado | No |
| K02 | Ingresos y costos | Costos vs. presupuesto | Costos reales / costos presupuestados x 100 | Mensual y acumulado | No |
| K03 | Ingresos y costos | Margen EBITDA vs. P&L del contrato | EBITDA / ingresos x 100 | Mensual y acumulado | No |
| K04 | Mantenimiento | Cumplimiento del plan preventivo | Mantenciones preventivas ejecutadas / programadas x 100 | Mensual | No |
| K05 | Mantenimiento | Disponibilidad de equipos críticos | Horas disponibles / horas del período x 100 | Mensual | No |
| K06 | Mantenimiento | Cierre de órdenes de trabajo | Órdenes de trabajo cerradas / creadas x 100 | Mensual | No |
| K07 | SGI | Cumplimiento del Plan de Normalización | Promedio del cumplimiento de los tres componentes del plan, en % | Mensual | No |
| K08 | SGI | Muestras dentro de norma | Muestras dentro del límite / muestras analizadas x 100 | Mensual | Sí |
| K09 | SGI | Cierre de hallazgos | Hallazgos cerrados / abiertos x 100, y acciones abiertas por más de 60 días | Mensual | Sí |
| K10 | Seguridad | Índice de frecuencia | Casos con días perdidos x 1.000.000 / horas trabajadas | Mensual | Sí |
| K11 | Seguridad | Índice de gravedad | Días perdidos x 1.000.000 / horas trabajadas | Mensual | Sí |

## Los cuatro KPIs del caso

Este caso publica solo los KPIs que se pueden alimentar con registros públicos de cada planta, y conserva sus códigos originales:

| Código | KPI | Fórmula | Meta | Datos |
|---|---|---|---|---|
| K08 | Muestras dentro de norma | Muestras dentro del límite / muestras analizadas x 100 | 100 % | Premios NACWA 2020, que cubren 2019 |
| K09 | Cierre de hallazgos | Citaciones cerradas / citaciones emitidas x 100 | 100 % | Inspecciones de OSHA a cada planta, 2015 a 2019 |
| K10 | Índice de frecuencia | Casos con días perdidos x 1.000.000 / horas trabajadas | 8,6 o menos | OSHA Form 300A 2019 |
| K11 | Índice de gravedad | Días perdidos x 1.000.000 / horas trabajadas | 435,2 o menos | OSHA Form 300A 2019 |

Finanzas (K01 a K03), mantenimiento (K04 a K06) y Plan de Normalización (K07) quedan fuera del caso. Las agencias publican sus finanzas de toda la agencia, no de cada planta, y el mantenimiento y el Plan de Normalización son registros internos del operador. Busqué presupuestos, órdenes de trabajo y certificaciones de las siete plantas y de sus agencias, y ninguna publica estas cifras por planta para 2019. Dejarlos con fórmula y sin cifra no aporta, y rellenarlos con valores inventados no sería cierto.

De dónde sale cada meta:

- **K08:** [40 CFR 122.41(a)](https://www.law.cornell.edu/cfr/text/40/122.41): el permiso de descarga obliga a cumplir todas sus condiciones.
- **K09:** el 100 % significa que todo hallazgo emitido queda cerrado. En el diseño original, el material de formación de la empresa para administradores de contrato, que revisé, fija además 60 días como plazo máximo de una acción abierta; solo se publica este resumen (**artefacto inspeccionado**). Las inspecciones de OSHA no registran ese plazo, así que el caso no lo mide.
- **K10, K11:** el índice 2019 de los 100 establecimientos de aguas servidas (NAICS 221320) con 100.000 horas o más del mismo archivo de OSHA, sin los de mis empleadores (280 casos y 14.185 días en 32.593.896 horas), el grupo del que salieron las siete plantas.

## Datos

Los siete contratos, A a G, son siete plantas de tratamiento de aguas servidas de EE. UU., una por contrato. Las fuentes, columnas y licencias están en [`data/README.md`](data/README.md).

- **K08:** las siete plantas recibieron el premio Oro o Platino de NACWA en 2020 por su cumplimiento del permiso en 2019. Oro significa ninguna infracción en el año; Platino, 100 % de cumplimiento cinco años seguidos o más. Cada premio se registra como 12 de 12 meses en norma, así que las siete cumplen la meta.
- **K09:** las inspecciones de OSHA abiertas en cada planta entre 2015 y 2019, de la búsqueda de establecimientos de OSHA. B, C, D y E tuvieron 1, 2, 3 y 2 citaciones, y sus casos están cerrados: 100 %. A tuvo una inspección sin infracciones, y F y G no tienen inspecciones en la búsqueda de OSHA: no hubo nada que cerrar, así que muestran *Sin hallazgos (0 de 0)* y no entran en el estado de cumplimiento. La cartera suma 8 de 8 citaciones cerradas.
- **K10, K11:** los registros que cada planta presentó a OSHA para 2019 (formulario 300A).

| Contrato | Índice de frecuencia | Índice de gravedad |
|---|---|---|
| A | 15,0 | 519,4 |
| B | 2,3 | 244,1 |
| C | 8,6 | 80,7 |
| D | 22,2 | 1.235,3 |
| E | 11,3 | 1.028,2 |
| F | 8,0 | 376,4 |
| G | 3,1 | 74,8 |
| Cartera | 10,4 | 490,0 |
| Meta (sector 2019) | 8,6 o menos | 435,2 o menos |

B, C, F y G cumplen las dos metas de seguridad; A, D y E no cumplen ninguna. El contrato C queda justo en la meta de frecuencia (8,6).

Los índices son por millón de horas trabajadas. El índice de la cartera es la suma de numeradores sobre la suma de denominadores (45 casos x 1.000.000 / 4.336.782 horas), no el promedio de los siete índices, que daría 10,1.

## Cómo ejecutarlo

Desde `04-business-process-automation`:

```bash
pip install -r requirements.txt
PYTHONPATH=src python -m contract_kpis                                # reconstruye las dos versiones desde data/
PYTHONPATH=src python -m contract_kpis --select "ITA Data CY 2019.csv"  # antes reconstruye data/ desde el archivo nacional de OSHA
python -m pytest -q tests/test_contract_kpis.py
```

El código está en [`../src/contract_kpis/`](../src/contract_kpis/): `catalogue` (los cuatro KPIs), `sources` (extracto de OSHA), `agencies` (cifras de K08 y K09), `pipeline` (tabla larga, validación, cartera), `workbook_2019` (Excel), `vba_build` (proyecto VBA de las macros) y `dashboard` (HTML y PNG).

## Límites

- El archivo de 2019 era mensual. OSHA publica una cifra por planta y año, así que aquí K10 y K11 son anuales.
- OSHA cuenta lesiones y enfermedades con días de ausencia y limita los días a 180 por caso. Sus índices no son comparables con los que informaba el archivo original.
- K08 lee el premio anual de NACWA, no cada muestra: un premio Oro o Platino equivale a todas las muestras del año dentro del permiso.
- Las plantas son reales; los contratos, los administradores (ADC A a ADC G) y el vínculo entre ellos no lo son.
