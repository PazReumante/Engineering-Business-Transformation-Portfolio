# SCADA-00 — Data dictionary (synthetic RO plant)

**100 % synthetic data**, generated from scratch with a seeded NumPy generator
(`scada_toolkit.generator.generate`). It models a generic single-train
reverse-osmosis (RO) water treatment plant. It does not represent any real
plant, company or person, and no private source was copied.

Sampling: 1 Hz, naive timestamps (no timezone), ISO 8601 `YYYY-MM-DD HH:MM:SS`.
Reference file: `data/sample_24h.csv` — 86 400 rows, seed 42, start
2026-03-14 12:00:00 (midnight crossing at 2026-03-15 00:00:00).

## Columns

| Column | Unit | Description | Nominal | Plausible range |
|---|---|---|---|---|
| `feed_flow_m3h` | m3/h | Feed water flow to the RO train | 120 | 0 – 200 |
| `permeate_flow_m3h` | m3/h | Product (permeate) flow | 84 | 0 – 150 |
| `concentrate_flow_m3h` | m3/h | Reject (concentrate) flow | 36 | 0 – 100 |
| `feed_pressure_bar` | bar | Pressure at membrane inlet | 14 | 0 – 25 |
| `concentrate_pressure_bar` | bar | Pressure at membrane outlet | 12.6 | 0 – 25 |
| `dp_membrane_bar` | bar | Differential pressure across the membrane stage | 1.4 | 0 – 5 |
| `feed_conductivity_uscm` | uS/cm | Feed water conductivity | 1500 | 200 – 5000 |
| `permeate_conductivity_uscm` | uS/cm | Permeate conductivity | 35 | 1 – 300 |
| `feed_temperature_c` | degC | Feed water temperature | 18 | 5 – 35 |
| `feed_ph` | pH | Feed water pH | 7.4 | 5.5 – 9 |
| `permeate_tank_level_pct` | % | Permeate storage tank level | 60 | 0 – 100 |
| `hp_pump_current_a` | A | High-pressure pump motor current | 95 | 0 – 160 |
| `recovery_pct` | % | Recovery = permeate / feed flow x 100 | 70 | 0 – 100 |
| `timestamp` | — | Sample time | — | monotonic, 1 s step (before injection) |
| `injected` | — | Edge-case tag; empty string = clean row | — | see below |

Clean values are clipped to the plausible range. Relationships built into the
model: feed ≈ permeate + concentrate; recovery ≈ 70 %; membrane ΔP grows slowly
(fouling) and with flow; permeate conductivity tracks feed conductivity and
temperature; feed pressure follows salinity (osmotic pressure) and fouling;
feed temperature and pH follow a daily cycle; tank level cycles with demand.

## Injected edge cases (column `injected`)

| Tag | Meaning |
|---|---|
| `midnight` | Row at 00:00:00, day rollover inside the window |
| `gap_before:N` | Row that follows N missing seconds (rows removed) |
| `duplicate` | Exact copy of the previous row (same timestamp) |
| `invalid_sentinel` | One variable replaced by the error code -9999 |
| `invalid_out_of_range` | One variable set to 5× its plausible maximum |
| `invalid_nan` | One variable empty (NaN) |

Tags are joined with `;` if several apply. Number of removed rows equals the
number of duplicates, so the file keeps exactly `hours × 3600` rows. Use
`injection_manifest(df)` to list the injected rows (ground truth for tests of
cleaning code). `generate(..., inject=False)` returns a clean series.

## Reproducibility

```python
from scada_toolkit import generate
df = generate(start="2026-03-14 12:00:00", hours=24, seed=42)
```

Same arguments ⇒ identical output (checked by `tests/test_generator.py`, which
also compares the committed CSV byte for byte).

## Limitations

Simplified process model (no CIP cycles, start/stop sequences or alarms);
noise is AR(1) Gaussian; ranges are plausible orders of magnitude for a generic
plant, not specifications of any real equipment.

## NREL export (public seawater RO membrane)

**Public data**, not synthetic: one seawater RO membrane tested by NREL under steady, ramped, sinusoidal and wave-driven pressure (CC BY 4.0). Provenance, licence and every transformation: [data/README.md](../data/README.md).

Sampling: 4 Hz (0.25 s), naive timestamps with milliseconds, `YYYY-MM-DD HH:MM:SS.fff`. Files: `data/nrel_export.csv.gz` (240,041 rows, 30 runs) and `data/nrel_2h.csv` (first two hours).

| Column | Unit | Source column |
|---|---|---|
| `timestamp` | — | Run `Index` x 0.25 s on the assembled timeline |
| `feed_flow_l_min` | L/min | Feed Flowrate |
| `feed_pressure_bar` | bar | Feed Pressure (psi x 0.0689476) |
| `feed_conductivity_uscm` | uS/cm | Feed Conductivity (mS/cm x 1000) |
| `feed_temperature_c` | degC | Feed Temperature |
| `permeate_flux_lmh` | L/(m2·h) | Water Flux |
| `permeate_conductivity_uscm` | uS/cm | Permeate 1 Conductivity |
| `permeate_flow_l_min` | L/min | Permeate 1 Flowrate |
| `reject_conductivity_uscm` | uS/cm | Reject Conductivity (mS/cm x 1000) |
| `reject_flow_l_min` | L/min | Reject Flowrate |
| `reject_pressure_bar` | bar | Reject Pressure (psi x 0.0689476) |
| `backpressure_valve_pct` | % | Backpressure Valve Open |
| `feed_tds_est_mg_l` | mg/L | Estimated: feed conductivity [mS/cm] x 0.6638 x 1000 |
| `run` | — | Name of the source run file |

Known quirk, reported by `scada_toolkit.ro_kpis` and not corrected: reject pressure reads above feed pressure in 99 % of readings, so the channel pressure drop of this membrane cannot be computed from these sensors.
