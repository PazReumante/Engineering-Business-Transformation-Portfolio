# SCADA-00 — Data dictionary

[Español](data-dictionary.es.md)

Every file in [`data/`](../data/) comes from a public dataset under an open licence. Provenance, licence and every transformation: [data/README.md](../data/README.md).

## NREL export (public seawater RO membrane)

One seawater RO membrane tested by NREL under steady, ramped, sinusoidal and wave-driven pressure (CC BY 4.0).

Sampling: 4 Hz (0.25 s), naive timestamps with milliseconds, `YYYY-MM-DD HH:MM:SS.fff`. Files: `data/nrel_export.csv.gz` (240,041 rows, 30 runs) and `data/nrel_2h.csv` (first two hours, 27,605 rows). Every cell has a value.

| Column | Unit | Source column | Validity limits |
|---|---|---|---|
| `timestamp` | not applicable | Run `Index` x 0.25 s on the assembled timeline | not applicable |
| `feed_flow_l_min` | L/min | Feed Flowrate | 0 or more |
| `feed_pressure_bar` | bar | Feed Pressure (psi x 0.0689476) | 0 to 85 |
| `feed_conductivity_uscm` | uS/cm | Feed Conductivity (mS/cm x 1000) | 0 or more |
| `feed_temperature_c` | degC | Feed Temperature | 0 to 45 |
| `permeate_flux_lmh` | L/(m2·h) | Water Flux | 0 or more |
| `permeate_conductivity_uscm` | uS/cm | Permeate 1 Conductivity | 0 or more |
| `permeate_flow_l_min` | L/min | Permeate 1 Flowrate | 0 or more |
| `reject_conductivity_uscm` | uS/cm | Reject Conductivity (mS/cm x 1000) | 0 or more |
| `reject_flow_l_min` | L/min | Reject Flowrate | 0 or more |
| `reject_pressure_bar` | bar | Reject Pressure (psi x 0.0689476) | 0 to 85 |
| `backpressure_valve_pct` | % | Backpressure Valve Open | 0 to 100 |
| `feed_tds_est_mg_l` | mg/L | Estimated: feed conductivity [mS/cm] x 0.6638 x 1000 | 0 or more |
| `run` | not applicable | Name of the source run file | not applicable |

The validity limits are physical bounds, not equipment specifications. The web analyzer applies the same limits to its nine variables (`version-today-analyzer/motor.js`), and the Excel macro uses them when asked to flag values (`DictionaryRange` in `version-2018-excel-filter/vba/ScadaMain.bas`). None of the 240,041 readings falls outside them.

Known quirk, reported by `scada_toolkit.ro_kpis` and not corrected: reject pressure reads above feed pressure in 99 % of readings, so the channel pressure drop of this membrane cannot be computed from these sensors.

## ESWRT plant log (public seawater RO plant)

Daily indicators and the real clean-in-place events of one anonymised SWRO plant with three trains (CC BY 4.0).

`data/eswrt/derived_daily_indicator_table.csv`, 1,340 rows:

| Column | Meaning | Used by |
|---|---|---|
| `train` | Train of the plant: A, B or C | `cleaning_rule`, analyzer |
| `day_index` | Day number on the deposit's own timeline | `cleaning_rule`, analyzer |
| `n_10min_samples` | 10-minute samples behind the daily value | not used |
| `basis` | Calculation basis; the rule uses the `n3` rows | `cleaning_rule`, analyzer |
| `dp_pct` | Normalised differential pressure against a fixed baseline | `cleaning_rule`, analyzer |
| `ndp_pct`, `flux_pct`, `sp_pct` | Other daily indicators of the deposit | not used |
| `days_since_cip` | Days since the last cleaning; `no earlier cleaning in the log` when there is none | not used |
| `days_to_next_cip` | Days to the next cleaning; `no later cleaning in the log` when there is none | not used |
| `state` | Label of the deposit: `pre`, `mid` or `post` | not used |

`data/eswrt/cip_campaign_ledger.csv`, 18 rows: `train`, `episode` (for example `A#1`), `day_index` of the cleaning and `stage` (chemical step as recorded, `unspecified` when the log does not say).
