# SCADA-00 — Diccionario de datos

[English](data-dictionary.md)

Todos los archivos de [`data/`](../data/) vienen de un dataset público con licencia abierta. Origen, licencia y cada transformación: [data/README.es.md](../data/README.es.md).

## Export de NREL (membrana pública de osmosis inversa de agua de mar)

Una membrana de osmosis inversa de agua de mar ensayada por NREL con presión constante, en rampa, sinusoidal y generada por oleaje (CC BY 4.0).

Muestreo: 4 Hz (0,25 s), marcas de tiempo sin zona horaria y con milisegundos, `YYYY-MM-DD HH:MM:SS.fff`. Archivos: `data/nrel_export.csv.gz` (240.041 filas, 30 ensayos) y `data/nrel_2h.csv` (dos primeras horas, 27.605 filas). Todas las celdas tienen valor.

| Columna | Unidad | Columna de origen | Límites de validez |
|---|---|---|---|
| `timestamp` | no aplica | `Index` del ensayo x 0,25 s sobre la línea de tiempo armada | no aplica |
| `feed_flow_l_min` | L/min | Feed Flowrate | 0 o más |
| `feed_pressure_bar` | bar | Feed Pressure (psi x 0,0689476) | 0 a 85 |
| `feed_conductivity_uscm` | uS/cm | Feed Conductivity (mS/cm x 1000) | 0 o más |
| `feed_temperature_c` | °C | Feed Temperature | 0 a 45 |
| `permeate_flux_lmh` | L/(m2·h) | Water Flux | 0 o más |
| `permeate_conductivity_uscm` | uS/cm | Permeate 1 Conductivity | 0 o más |
| `permeate_flow_l_min` | L/min | Permeate 1 Flowrate | 0 o más |
| `reject_conductivity_uscm` | uS/cm | Reject Conductivity (mS/cm x 1000) | 0 o más |
| `reject_flow_l_min` | L/min | Reject Flowrate | 0 o más |
| `reject_pressure_bar` | bar | Reject Pressure (psi x 0,0689476) | 0 a 85 |
| `backpressure_valve_pct` | % | Backpressure Valve Open | 0 a 100 |
| `feed_tds_est_mg_l` | mg/L | Estimado: conductividad de alimentación [mS/cm] x 0,6638 x 1000 | 0 o más |
| `run` | no aplica | Nombre del archivo del ensayo de origen | no aplica |

Los límites de validez son cotas físicas, no especificaciones de un equipo. El analizador web aplica los mismos límites a sus nueve variables (`version-today-analyzer/motor.js`), y la macro de Excel los usa cuando se le pide marcar valores (`DictionaryRange` en `version-2018-excel-filter/vba/ScadaMain.bas`). Ninguna de las 240.041 lecturas queda fuera de ellos.

Particularidad conocida, que `scada_toolkit.ro_kpis` informa y no corrige: la presión de rechazo marca más que la de alimentación en el 99 % de las lecturas, así que con estos sensores no se puede calcular la caída de presión en el canal de esta membrana.

## Registro de planta ESWRT (planta pública de osmosis inversa de agua de mar)

Indicadores diarios y limpiezas químicas reales (CIP) de una planta SWRO anonimizada con tres trenes (CC BY 4.0).

`data/eswrt/derived_daily_indicator_table.csv`, 1.340 filas:

| Columna | Significado | Lo usa |
|---|---|---|
| `train` | Tren de la planta: A, B o C | `cleaning_rule`, analizador |
| `day_index` | Número de día en la línea de tiempo propia del depósito | `cleaning_rule`, analizador |
| `n_10min_samples` | Muestras de 10 minutos detrás del valor diario | no se usa |
| `basis` | Base de cálculo; la regla usa las filas `n3` | `cleaning_rule`, analizador |
| `dp_pct` | Presión diferencial normalizada frente a una línea base fija | `cleaning_rule`, analizador |
| `ndp_pct`, `flux_pct`, `sp_pct` | Otros indicadores diarios del depósito | no se usan |
| `days_since_cip` | Días desde la última limpieza; `no earlier cleaning in the log` cuando no hay una anterior | no se usa |
| `days_to_next_cip` | Días hasta la siguiente limpieza; `no later cleaning in the log` cuando no hay una posterior | no se usa |
| `state` | Etiqueta del depósito: `pre`, `mid` o `post` | no se usa |

`data/eswrt/cip_campaign_ledger.csv`, 18 filas: `train`, `episode` (por ejemplo `A#1`), `day_index` de la limpieza y `stage` (etapa química registrada; `unspecified` cuando el registro no la indica).
