# BPA-02: ETL, migración de datos y cálculo de KPI

- **Depende de:** BPA-01 ([diccionario de KPI](kpi-dictionary.es.md) v1.0)
- **Etiqueta de evidencia:** reconstrucción con datos públicos, con pruebas automáticas. Fuentes: [data/README.es.md](../data/README.es.md).
- **Versión en inglés:** [etl-migration.md](etl-migration.md)

## Qué hace

BPA-02 une dos fuentes públicas con estructuras distintas en un solo modelo SQLite de indicadores de planta: los valores de monitoreo de descargas de la EPA (una fila por permiso, parámetro y mes) y los resúmenes anuales de seguridad de OSHA (una fila por establecimiento y año). Cada fila se revisa, se estandariza y se carga, o se rechaza con su motivo y su número de fila; cada carga se concilia antes de calcular cualquier KPI.

```mermaid
flowchart LR
    A[EPA DMR Nevada<br/>FY2013-FY2019] --> X[extracción<br/>SHA-256, permisos de aguas<br/>servidas, 19 columnas]
    B[OSHA formulario 300A 2019] --> Y[extracción<br/>NAICS 2213, sin nombres,<br/>EIN ni dirección]
    X --> E[ETL<br/>fechas, decimales,<br/>códigos, coherencia]
    Y --> E
    E -- no válida --> R[rechazos<br/>motivo y fila]
    E -- válida --> M[migración<br/>SQLite, deduplicación,<br/>mapeo versionado]
    M --> C[conciliación<br/>leídas = cargadas + duplicadas<br/>+ fusionadas + rechazadas]
    M --> K[KPI-01 a KPI-06<br/>suma de numeradores /<br/>suma de denominadores]
```

| Módulo (`src/bpa/`) | Función |
|---|---|
| `sources.py` | Columnas que se conservan de cada fuente y listas de códigos que aceptan las reglas (operadores y tipos de límite, códigos NODI y de incumplimiento, tramos de tamaño de OSHA) |
| `extract.py` | Construye los dos extractos del repositorio desde los archivos de los organismos, después de comprobar su SHA-256 |
| `etl.py` | Lee cada archivo (UTF-8, o Latin-1 como lo publica la EPA), interpreta fechas, decimales exactos y conteos enteros, y aplica las reglas de fila |
| `migration.py` | Mapeo versionado (`MAPPING_VERSION = "map-v2"`), destino SQLite, deduplicación, rechazos, conciliación y carga idempotente por instantánea |
| `kpis.py` | KPI-01 a KPI-06 tal como los define el diccionario, y el control de la marca de incumplimiento de la EPA |
| `__main__.py` | `python -m bpa run` y `python -m bpa extract` |

## Reglas

- **Claves naturales:** un valor de la EPA se identifica por permiso, punto de descarga, conjunto de límites, parámetro, punto de monitoreo, base estadística, tipo de valor y fin de periodo; un resumen de OSHA, por establecimiento y año.
- **Números exactos:** valores y límites se guardan como decimales exactos (`0.20000001` sigue siendo `0.20000001`); los conteos de OSHA deben ser enteros y no negativos. Nada se redondea al cargar.
- **Reglas de fila, EPA:** se exige un campo de clave, la fecha de fin de periodo y tipos de límite, códigos NODI y códigos de incumplimiento conocidos; un límite necesita su operador y un operador necesita su límite; una fila no puede traer a la vez valor y código NODI; los días de atraso no pueden ser negativos.
- **Reglas de fila, OSHA:** se exigen establecimiento, estado y un tramo de tamaño conocido; las horas trabajadas deben ser mayores que 0 y no superar lo que podría trabajar en un año la dotación máxima del tramo.
- **Deduplicación:** las filas idénticas con la misma clave conservan una copia y cuentan el resto como `duplicates`. La EPA publica algunos valores dos veces, una por cada incumplimiento (`D90` atraso y `E90` sobre el límite): esas copias se fusionan en un solo valor con ambos códigos y cuentan como `merged`. Cualquier otra diferencia con la misma clave rechaza todas las copias (`KEY_CONFLICT`).
- **Carga por instantánea:** cada archivo es el estado completo y actual de su fuente. Una fila que ya no aparece se elimina y se cuenta; los rechazos anteriores de esa fuente se reemplazan. Cada fuente se carga en una sola transacción.
- **Conciliación:** `leídas = cargadas + duplicadas + fusionadas + rechazadas`, y el destino contiene exactamente las filas cargadas (`SourceReport.reconciled`).
- **Idempotencia:** una segunda ejecución sobre archivos sin cambios no inserta, no actualiza ni elimina nada.

## Resultado sobre los extractos del repositorio

| Fuente | Leídas | Cargadas | Fusionadas | Rechazadas | Conciliada |
|---|---|---|---|---|---|
| EPA DMR | 100.185 | 100.175 | 10 | 0 | sí |
| OSHA 300A | 867 | 863 | 0 | 4 (`HOURS_ABOVE_SIZE_LIMIT`) | sí |

Los cuatro resúmenes de OSHA informan más horas de las que permite su tramo de tamaño. Uno informa 1.878.725 horas con 9 trabajadores y tramo 1 (menos de 20 personas), que como máximo trabajan 166.440 horas al año. Los resultados de los KPI están en el [diccionario](kpi-dictionary.es.md#5-resultados-del-portafolio) y en [`kpi_values.csv`](../data/kpi_values.csv).

## Cómo comprobarlo

```sh
cd 04-business-process-automation
python3 -m pytest -q tests                  # pruebas de BPA-02 y BPA-04
PYTHONPATH=src python3 -m bpa run           # reescribe data/load_report.csv y data/kpi_values.csv
```

`test_run_reproduces_committed_outputs` ejecuta el pipeline en una carpeta temporal y comprueba que los dos archivos de resultados coinciden byte a byte con los del repositorio.
