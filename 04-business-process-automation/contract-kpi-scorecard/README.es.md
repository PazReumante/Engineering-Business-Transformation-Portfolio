# Cuadro de KPIs por contrato

Versión en inglés: [README.md](README.md). Forma parte de [Automatización de procesos de negocio](../README.es.md) (BPA-04).

En 2018 y 2019, en una empresa de tratamiento de aguas cuyo nombre se mantiene en reserva, diseñé un archivo mensual de KPIs de los contratos de operación y mantenimiento y lo alimenté cada mes. Mi jefe directo, el subgerente de O&M, lo usaba para evaluar a cada administrador de contrato mes a mes y en el año. El archivo se perdió. Este caso lo reconstruye en dos versiones: una fiel al libro de 2019 y otra como lo haría hoy.

## Dos versiones

| Carpeta | Qué contiene | Etiqueta de evidencia |
|---|---|---|
| [`version-2019-excel-dashboard/`](version-2019-excel-dashboard/README.es.md) | Libro Excel con macros y la estructura de 2019: una portada que lleva a siete hojas de contrato, cada una con su administrador y sus KPIs, alimentadas con fórmulas desde una hoja maestra, con botones para moverse entre hojas y cargar los datos del mes | Reconstrucción con datos públicos |
| [`version-today-pipeline/`](version-today-pipeline/README.es.md) | Tabla larga, validación y código Python que calculan los mismos KPIs, y un tablero HTML autocontenido | Prototipo con datos públicos |

Cómo funcionaba el archivo original y cómo se usaba es **histórico (declarado)**: es mi relato y no se publica ningún original.

![Índices de frecuencia y de gravedad de los siete contratos en 2019, cada uno con el índice de la cartera como línea discontinua](version-today-pipeline/dashboard-today.png)

## Los once KPIs

El archivo original tenía diez KPIs en cinco áreas: ingresos, costos, mantenimiento, cumplimiento del sistema de gestión integrado (SGI) y seguridad. Su KPI del SGI cubría dos cosas, el Plan de Normalización y las muestras dentro de norma. Aquí son dos KPIs, por eso el caso tiene once.

| Código | KPI | Fórmula | Meta | Datos públicos |
|---|---|---|---|---|
| K01 | Ingresos vs. presupuesto | Ingresos reales / ingresos presupuestados x 100 | Por definir | No hay |
| K02 | Costos vs. presupuesto | Costos reales / costos presupuestados x 100 | Por definir | No hay |
| K03 | Margen EBITDA vs. P&L del contrato | EBITDA / ingresos x 100 | Margen del P&L replanteado del contrato | No hay |
| K04 | Cumplimiento del plan preventivo | Mantenciones preventivas ejecutadas / programadas x 100 | Por definir | No hay |
| K05 | Disponibilidad de equipos críticos | Horas disponibles / horas del período x 100 | Por definir | No hay |
| K06 | Cierre de órdenes de trabajo | OT cerradas / OT creadas x 100 | Por definir | No hay |
| K07 | Cumplimiento del Plan de Normalización | Promedio del cumplimiento de los tres componentes del plan, en % | Sobre 90 % | No hay |
| K08 | Muestras dentro de norma | Muestras dentro del límite / muestras analizadas x 100 | Por definir | Fuente pendiente (EPA ECHO) |
| K09 | Cierre de hallazgos | Hallazgos cerrados / abiertos x 100, y acciones abiertas por más de 60 días | Umbral de 60 días; meta de % por definir | No hay |
| K10 | Índice de frecuencia | Casos con días perdidos x 1.000.000 / horas trabajadas | Por definir | OSHA |
| K11 | Índice de gravedad | Días perdidos x 1.000.000 / horas trabajadas | Por definir | OSHA |

Las metas de K03, K07 y K09 vienen del material de formación de la empresa para administradores de contrato, que revisé; solo se publican estos resúmenes (**artefacto inspeccionado**). No encontré una fuente pública de cifras de finanzas, mantenimiento o sistema de gestión por planta, así que K01 a K06 y K09 tienen fórmula, frecuencia y meta, pero no cifras. Ninguna de las dos versiones las rellena con valores inventados.

## Datos

Los siete contratos, A a G, son siete plantas de tratamiento de aguas servidas de EE. UU., una por contrato. Sus cifras de seguridad vienen de los registros públicos que cada planta presentó a OSHA para 2019 (formulario 300A). La regla de selección, las columnas y la licencia están en [`data/README.md`](data/README.md).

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

Los índices son por millón de horas trabajadas. El índice de la cartera es la suma de numeradores sobre la suma de denominadores (45 casos x 1.000.000 / 4.336.782 horas), no el promedio de los siete índices, que daría 10,1.

## Cómo ejecutarlo

Desde `04-business-process-automation`:

```bash
pip install -r requirements.txt
PYTHONPATH=src python -m contract_kpis                                # reconstruye las dos versiones desde data/
PYTHONPATH=src python -m contract_kpis --select "ITA Data CY 2019.csv"  # antes reconstruye data/ desde el archivo nacional de OSHA
python -m pytest -q tests/test_contract_kpis.py
```

El código está en [`../src/contract_kpis/`](../src/contract_kpis/): `catalogue` (los once KPIs), `sources` (extracto de OSHA), `pipeline` (tabla larga, validación, cartera), `workbook_2019` (Excel), `vba_build` (proyecto VBA de las macros) y `dashboard` (HTML y PNG).

## Límites

- El archivo de 2019 era mensual. OSHA publica una cifra por planta y año, así que aquí K10 y K11 son anuales.
- OSHA cuenta lesiones y enfermedades con días de ausencia y limita los días a 180 por caso. Sus índices no son comparables con los que informaba el archivo original.
- K08 espera los registros de muestreo de las plantas en EPA ECHO, que no se pudieron descargar desde este entorno.
- Las plantas son reales; los contratos, los administradores (ADC A a ADC G) y el vínculo entre ellos no lo son.
