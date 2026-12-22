# SCADA Operational Data Processing Toolkit

[English](README.md)

En 2018 construí una macro de Excel que filtraba los exports en bruto del SCADA de una planta de osmosis inversa y de una planta de aguas servidas en marcas de tiempo fijas. El filtrado que los ingenieros de procesos hacían a mano en cerca de una semana pasó a tomar de 10 a 15 minutos. Este proyecto recrea en Python y VBA la parte de osmosis inversa de ese filtro, lo ejecuta con datos públicos de osmosis inversa de agua de mar y muestra lo que agregaría hoy: resúmenes por ventana, marcas de calidad del dato, indicadores normalizados y una regla de limpieza contrastada con las limpiezas reales de una planta.

**ID del proyecto:** SCADA  
**Contribución individual:** trabajo propio en una empresa de tratamiento de agua (nombre reservado): diseñé y construí el filtro original de 2018 y su dashboard ejecutivo. Los archivos originales no se conservaron; todo lo que hay en esta carpeta es código nuevo.  
**Naturaleza del trabajo:** reconstrucción y prototipo de ese trabajo, con datos públicos de planta (NREL, ESWRT). No contiene registros de clientes. Fuentes y licencias: [data/README.es.md](data/README.es.md).  
**Estado del proyecto:** en curso  
**Demo:** sin iniciar. No hay ninguna demo en vivo.  
**Evidencia principal:** [Versión 2018](version-2018-excel-filter/README.es.md) · [Versión de hoy](version-today-analyzer/README.es.md) · [2018 y hoy](docs/case-2018-then-and-now.es.md) · [Filtro de modo exacto](docs/filter.es.md) · [Libro con macros](version-2018-excel-filter/BUILD.es.md) · [Medición de velocidad](docs/benchmark.es.md)

## Las dos versiones

La versión de 2018 y la de hoy están en carpetas separadas, cada una con su README en español e inglés.

| Carpeta | Qué contiene |
|---|---|
| [`version-2018-excel-filter/`](version-2018-excel-filter/) | El método de 2018 recreado: el libro con macros, sus módulos VBA y su salida con datos públicos de NREL, una lectura por marca de tiempo. |
| [`version-today-analyzer/`](version-today-analyzer/) | La mejora: un analizador web que resume cada ventana, informa la calidad del dato, normaliza según ASTM D4516 y contrasta una regla de limpieza con limpiezas reales, más el libro de salida de hoy. |

El código Python de [`src/`](src/), las pruebas de [`tests/`](tests/) y los datos públicos de [`data/`](data/) sirven a las dos versiones. GitHub no muestra archivos de Excel, así que cada libro tiene una imagen de lo que contiene, generada por `scada_toolkit.views`.

**2018: el panel de macros, recreado** ([`scada-reconstructed-workbook.xlsm`](version-2018-excel-filter/scada-reconstructed-workbook.xlsm)): se carga el export en bruto, se eligen horas y minutos y se pulsa Accept.

![El panel de macros: botones Load file y Accept, casillas de horas y minutos, ventana de tiempo opcional y un cuadro de estado](version-2018-excel-filter/panel-2018-recreation.png)

**Hoy: indicadores normalizados** ([`output-today-ro-indicators.xlsx`](version-today-analyzer/output-today-ro-indicators.xlsx)): caudal de permeado y paso de sales, medidos y normalizados, por ventana.

![Caudal de permeado y paso de sales medidos y normalizados en las 88 ventanas válidas; las líneas normalizadas son mucho más planas](version-today-analyzer/output-today-ro-indicators.png)

## Cómo funciona

```mermaid
flowchart LR
    A[Export en bruto<br/>datos públicos de OI de NREL, 0,25 s] --> B[Lector<br/>encuentra la cabecera, une fecha y hora]
    B --> C[Filtro de modo exacto<br/>Python select_exact]
    B --> D[Panel de Excel<br/>VBA, mismas reglas]
    C --> E[Salida 2018<br/>una fila por marca e intervalo]
    D --> E
    A --> G[Hoy<br/>resumen por ventana, marcas de calidad,<br/>caudal y paso de sales normalizados]
    H[Registro de planta ESWRT<br/>18 limpiezas reales] --> I[Regla de limpieza<br/>cuántas veces acertó]
```

Los valores inválidos se informan y nunca se reemplazan. Un oráculo de pruebas, escrito a partir del contrato temporal, contrasta el filtro exacto con casos límite escritos a mano y con las dos primeras horas del export de NREL.

| Evidencia | Etiqueta |
|---|---|
| El filtro de 2018, quienes lo usaban y su resultado | histórica: mi propio trabajo de 2018 |
| Filtro de modo exacto en Python y libro con macros | reconstrucción |
| Resumen por ventana, indicadores normalizados, prueba de la regla de limpieza | prototipo con datos públicos |
| Oráculo de pruebas | casos escritos a mano a partir del contrato temporal, contrastados con datos de NREL |

## Documentación

- 2018 y hoy, con las cifras y sus fuentes: [ES](docs/case-2018-then-and-now.es.md), [EN](docs/case-2018-then-and-now.md).
- Archivos de datos, origen y licencias: [ES](data/README.es.md), [EN](data/README.md); columnas: [ES](docs/data-dictionary.es.md), [EN](docs/data-dictionary.md).
- Contrato temporal y oráculo de pruebas: [ES](docs/temporal-contract.es.md), [EN](docs/temporal-contract.md).
- Filtro de modo exacto `scada_toolkit.filter.select_exact`: [ES](docs/filter.es.md), [EN](docs/filter.md); medición de velocidad: [ES](docs/benchmark.es.md), [EN](docs/benchmark.md).

## Cómo ejecutarlo

```bash
pip install -r requirements.txt
python -m pytest tests          # desde esta carpeta (2 a 3 min: el oráculo es lento a propósito)
python benchmarks/bench_filter.py
PYTHONPATH=src python -m scada_toolkit.filter data/nrel_2h.csv out.csv --interval 10 \
  --start "2026-01-05 08:00:00" --end "2026-01-05 10:00:00" --columns feed_flow_l_min,feed_pressure_bar,permeate_flow_l_min

# salida 2018, indicadores de hoy y prueba de la regla de limpieza con datos públicos
PYTHONPATH=src python -m scada_toolkit.exact_workbook data/nrel_export.csv.gz version-2018-excel-filter/output-2018-exact-marks.xlsx
PYTHONPATH=src python -m scada_toolkit.ro_kpis data/nrel_export.csv.gz version-today-analyzer/output-today-ro-indicators.xlsx
PYTHONPATH=src python -m scada_toolkit.cleaning_rule data/eswrt
PYTHONPATH=src python -m scada_toolkit.views    # las imágenes PNG, en la carpeta de cada versión

# analizador web: después abrir http://localhost:8000/version-today-analyzer/
python -m http.server 8000
```

## Filtro con macros de Excel

[`version-2018-excel-filter/scada-reconstructed-workbook.xlsm`](version-2018-excel-filter/scada-reconstructed-workbook.xlsm) recrea el cuadro de macro de 2018 como un panel: **Load file**, horas y minutos, **Accept**. Lo genera `scada_toolkit.vba_project` a partir de los módulos VBA de [`version-2018-excel-filter/vba/`](version-2018-excel-filter/vba/) y no contiene datos. Construcción y uso: [ES](version-2018-excel-filter/BUILD.es.md), [EN](version-2018-excel-filter/BUILD.md). Documentación: [ES](docs/excel-filter.es.md) · [EN](docs/excel-filter.md). En Excel de escritorio, `RunScadaSelfTests` (`Alt+F8`) ejecuta las autopruebas; en la integración continua los módulos se revisan de forma estática y el libro se reconstruye byte a byte.

## Fuentes de datos

- Sitterley, K., Jenne, S. y Binger, Z. (2025). *Experimental Wave Desalination Data with Variable Feed and Pressure Input*. Marine and Hydrokinetic Data Repository, envío 649, National Renewable Energy Laboratory. CC BY 4.0. <https://mhkdr.openei.org/submissions/649>
- Su, Y. H. (2026). *Auditable clean-in-place decision support from routine single-plant SWRO SCADA: reproducibility deposit*. Zenodo. <https://doi.org/10.5281/zenodo.21055948>. Datos CC BY 4.0, código MIT.
- ASTM D4516, *Standard Practice for Standardizing Reverse Osmosis Performance Data* (solo el método, sin datos).

Cómo se derivó cada archivo de [`data/`](data/) a partir de estas fuentes: [data/README.es.md](data/README.es.md). Los dos libros de salida también citan su fuente en la hoja Parameters.
