# Datos

Dos extractos públicos alimentan BPA-02, y el pipeline escribe junto a ellos dos archivos de resultados. Los cuatro son registros reales: ninguno se genera.

| Archivo | Qué contiene | Filas |
|---|---|---|
| `epa_dmr_nv_fy2013_2019_sanitary.csv.gz` | Valores mensuales de monitoreo de descargas de las 23 plantas de tratamiento de aguas servidas de Nevada con permiso NPDES, años fiscales 2013 a 2019 | 100.185 |
| `osha_300a_2019_naics2213.csv` | Resúmenes anuales de lesiones y enfermedades laborales de establecimientos de suministro de agua y tratamiento de aguas servidas de Estados Unidos (NAICS 2213), año 2019 | 867 |
| `load_report.csv` | Carga y conciliación de cada fuente, escrito por `python -m bpa run` | 2 |
| `kpi_values.csv` | KPI-01 a KPI-06 por planta, código de industria y portafolio, escrito por `python -m bpa run` | 2.955 |

`PYTHONPATH=src python -m bpa extract --epa-dir DIR --osha-csv ARCHIVO` reconstruye los dos extractos desde los archivos que distribuyen los organismos, y falla si el SHA-256 de un archivo no coincide con el registrado abajo. Los dos extractos se escriben siempre igual, así que una reconstrucción se puede comparar byte a byte.

## EPA: informes de monitoreo de descargas (DMR), Nevada

### Fuente y licencia

- Organismo: Agencia de Protección Ambiental de Estados Unidos (EPA), ECHO (Enforcement and Compliance History Online).
- Conjunto de datos: [ICIS-NPDES Permit Limit and Discharge Monitoring Report (DMR) Datasets](https://echo.epa.gov/node/552), por estado y año fiscal. Archivos `NV_FY2013_NPDES_DMRS.csv` a `NV_FY2019_NPDES_DMRS.csv`, descargados el 21-12-2026.
- Definición de los campos: [ICIS-NPDES DMR Summary and Data Element Dictionary](https://echo.epa.gov/node/206) y [códigos NODI de los DMR](https://www.epa.gov/system/files/documents/2022-10/EPA%20DMR%20NODI%20CODES.pdf).
- Licencia: obra del gobierno federal de Estados Unidos, sin derechos de autor en ese país (17 U.S.C. § 105).

| Archivo | Filas | SHA-256 |
|---|---|---|
| `NV_FY2013_NPDES_DMRS.csv` | 13.314 | `b8726aee6b951da46f992dac251c95f7937cc7513a1084a223cf528b166fd7f3` |
| `NV_FY2014_NPDES_DMRS.csv` | 14.050 | `061a02c85a3a7c11f60a824910b6a70c2f8ce1881a1cdc3546f878027981e420` |
| `NV_FY2015_NPDES_DMRS.csv` | 18.280 | `488c313bb25f0c236d4af14da764d46676d48711ea41823de5da909ee7eaed93` |
| `NV_FY2016_NPDES_DMRS.csv` | 26.956 | `1158d58020965afd5520d9b69ca74597b961bc050720c5a8fac55fbad06d98f3` |
| `NV_FY2017_NPDES_DMRS.csv` | 35.585 | `70c42f8891d9227e084c0a2742547a2ad0a8f334cc6f81a5e2e36c73cf716f09` |
| `NV_FY2018_NPDES_DMRS.csv` | 34.699 | `a7d6b70e018f6c33c5672354e837bf4a3ca99e35181a2083a68a271958eb4e9e` |
| `NV_FY2019_NPDES_DMRS.csv` | 34.209 | `967dd9a42149cb7c8ce213dbd2c35c287fe77bf3f25b4c0bcff2072c995174c1` |

Los siete archivos suman 177.093 filas de 103 permisos. El año fiscal va de octubre a septiembre y lleva el nombre del año en que termina: FY2013 cubre los periodos que terminan entre el 31-10-2012 y el 30-09-2013.

### Regla de selección

1. Conservar los permisos que reportan demanda bioquímica de oxígeno a 5 días (`PARAMETER_DESC` que empieza por `BOD, 5-day`). Ese parámetro identifica una planta de aguas servidas: 23 permisos.
2. Conservar todas las filas de esos permisos, de todos los parámetros: 100.185 filas.
3. Conservar 19 de las 57 columnas, con sus valores sin cambios.

El archivo DMR ya trae en cada fila el límite del permiso, por eso no hacen falta los archivos de límites que la EPA publica aparte.

### Columnas

| Columna | Significado |
|---|---|
| `EXTERNAL_PERMIT_NMBR` | Número de permiso; un permiso por planta |
| `PERM_FEATURE_NMBR`, `LIMIT_SET_DESIGNATOR`, `MONITORING_LOCATION_CODE` | Punto de descarga, conjunto de límites y punto de monitoreo |
| `PARAMETER_CODE`, `PARAMETER_DESC` | Qué se mide |
| `STATISTICAL_BASE_CODE`, `LIMIT_VALUE_TYPE_CODE` | Cómo se expresa el valor (por ejemplo, promedio mensual) |
| `LIMIT_TYPE_CODE` | `ENF` límite exigible o `ALR` límite de alerta; un límite de alerta nunca genera incumplimiento |
| `LIMIT_VALUE_QUALIFIER_CODE`, `LIMIT_VALUE_STANDARD_UNITS`, `STANDARD_UNIT_DESC` | Operador, valor y unidad del límite; sin límite, el valor solo se informa |
| `MONITORING_PERIOD_END_DATE` | Fin del periodo de monitoreo (MM/DD/AAAA) |
| `DMR_VALUE_QUALIFIER_CODE`, `DMR_VALUE_STANDARD_UNITS` | Valor informado y su calificador |
| `NODI_CODE` | Motivo cuando no se informa un valor (por ejemplo, `C` sin descarga, `B` bajo el límite de detección) |
| `VALUE_RECEIVED_DATE`, `DAYS_LATE` | Cuándo recibió la EPA el valor y cuántos días después del vencimiento |
| `VIOLATION_CODE` | `D80` valor de monitoreo no recibido, `D90` valor con límite vencido, `E90` incumplimiento del límite de descarga |

## OSHA: resúmenes del formulario 300A, 2019

### Fuente y licencia

- Organismo: Departamento de Trabajo de Estados Unidos, Administración de Seguridad y Salud Ocupacional (OSHA).
- Conjunto de datos: Injury Tracking Application (ITA), resúmenes del formulario 300A, año 2019, archivo `ITA Data CY 2019.csv` (84.468.579 bytes, SHA-256 `2c6c51b520cdd40a2aa5b01381528b7baa5c8780f02c0ca1fd2dc37751f196ec`). Sus filas con código NAICS 2213 se guardaron sin cambios el 18-12-2026 como `osha_ita_300a_2019_naics2213.csv` (920 filas, SHA-256 `9d37fabfe58c094ac4158483fcf369aabf4ca1bb60b14cfbde4a617ae9de33f1`). El paso de extracción acepta cualquiera de los dos.
- Definición de los campos: [diccionario de datos de los resúmenes ITA de OSHA](https://osha.gov/sites/default/files/summary_data_dictionary.pdf).
- Licencia: obra del gobierno federal de Estados Unidos, sin derechos de autor en ese país (17 U.S.C. § 105).

### Regla de selección

1. Conservar los establecimientos con código NAICS que empieza por 2213: 920 (554 de suministro de agua y riego, 366 de tratamiento de aguas servidas).
2. Excluir 53 establecimientos, por la regla del portafolio de no publicar datos de los empleadores de la autora. La lista de identificadores de OSHA está en `src/bpa/extract.py`; ningún nombre aparece en el repositorio.
3. Conservar 12 de las 31 columnas. El nombre del establecimiento y de la empresa, el número tributario (EIN) y la dirección no salen del paso de extracción.

### Columnas

| Columna | Significado |
|---|---|
| `establishment_id` | Identificador del establecimiento en OSHA |
| `state`, `naics_code` | Estado y código de industria |
| `size` | Tramo de tamaño según la dotación máxima del año: 1 menos de 20, 2 de 20 a 249, 3 250 o más |
| `year_filing_for` | Año del resumen |
| `annual_average_employees`, `total_hours_worked` | Promedio de trabajadores y horas trabajadas por todos ellos |
| `total_deaths` | Fallecimientos |
| `total_dafw_cases`, `total_djtr_cases`, `total_other_cases` | Casos con días perdidos, con traslado o restricción, y otros casos registrables |
| `total_dafw_days` | Días perdidos |
