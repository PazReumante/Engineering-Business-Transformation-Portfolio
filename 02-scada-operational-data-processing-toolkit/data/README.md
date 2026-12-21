# Data

[Español](README.es.md)

Every file here comes from a public dataset under an open licence, either built from it by this project or copied from it. None comes from a private source, and every cell has a value.

| File | Origin | Licence |
|---|---|---|
| `nrel_export.csv.gz` | Built from the NREL wave-desalination runs by `scada_toolkit.nrel_export` (240,041 readings, 0.25 s). | CC BY 4.0, NREL |
| `nrel_2h.csv` | First two hours of the same export, uncompressed, to try the macro workbook (27,605 readings). | CC BY 4.0, NREL |
| `eswrt/derived_daily_indicator_table.csv` | Copied from the ESWRT reproducibility deposit v1.3: daily indicators per train. One change, described below. | CC BY 4.0, Su (2026) |
| `eswrt/cip_campaign_ledger.csv` | Copied unchanged from the same deposit: the real clean-in-place events per train. | CC BY 4.0, Su (2026) |

## NREL export

Source: Sitterley, K., Jenne, S. and Binger, Z. (2025). *Experimental Wave Desalination Data with Variable Feed and Pressure Input*. Marine and Hydrokinetic Data Repository (MHKDR), submission 649, National Renewable Energy Laboratory. <https://mhkdr.openei.org/submissions/649>. Licence CC BY 4.0.

Changes made by `scada_toolkit.nrel_export`, each one documented in the module:

- The 30 runs (steady state, ramps, sines and wave-driven pressure profiles) come as separate files with relative time. They are laid end to end on one timeline that starts on 2026-01-05 08:00:00, an arbitrary date, because the source has none. Each run starts at the next 10-minute mark, so there are gaps without data between runs.
- Units: psi to bar and mS/cm to uS/cm. Column names follow [the data dictionary](../docs/data-dictionary.md#nrel-export-public-seawater-ro-membrane).
- `feed_tds_est_mg_l` is estimated with the source README relation TDS [g/L] = 0.6638 x conductivity [mS/cm].

No value was invented or smoothed. To rebuild the export, download the submission, unzip the four run folders into one folder and run:

```bash
PYTHONPATH=src python -m scada_toolkit.nrel_export <folder> data/nrel_export.csv.gz
PYTHONPATH=src python -m scada_toolkit.nrel_export <folder> data/nrel_2h.csv --hours 2
```

## ESWRT

Source: Su, Y. H. (2026). *Auditable clean-in-place decision support from routine single-plant SWRO SCADA: reproducibility deposit*, v1.3. Zenodo. <https://doi.org/10.5281/zenodo.21055948>. Data CC BY 4.0, code MIT. The plant and its trains are anonymised by the deposit itself.

Only two of its files are used. The cleaning ledger is copied unchanged. In the daily table, 448 cells of `days_since_cip` and `days_to_next_cip` are blank in the deposit, exactly on the days when the train has no cleaning before, or after, in the ledger; they now say so, `no earlier cleaning in the log` or `no later cleaning in the log`. No number was changed. `scada_toolkit.cleaning_rule` reads the `n3` basis rows and the `dp_pct` column (normalised differential pressure against a fixed baseline); the deposit's column dictionary does not state the sign convention of the other indicators, so they are not used.
