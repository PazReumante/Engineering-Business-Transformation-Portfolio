# SCADA-03 — Medición de velocidad reproducible

[English](benchmark.md)

Script: [`benchmarks/bench_filter.py`](../benchmarks/bench_filter.py). Entrada: `data/nrel_export.csv.gz`, el export público de NREL (240.041 lecturas cada 0,25 s, 12 variables medidas, ventana del 2026-01-05 08:00 al 2026-01-06 04:00). Cada paso se ejecuta 5 veces; la tabla da la mediana y la ejecución más rápida.

```bash
pip install -r requirements.txt
python benchmarks/bench_filter.py   # desde 02-scada-operational-data-processing-toolkit/
```

Entorno de la ejecución registrada: 4 vCPU Intel Xeon a 2,10 GHz, Linux x86_64, Python 3.13.18, pandas 3.1.2, numpy 2.5.5.

| Paso | Marcas | ok | Faltantes | Mediana | Más rápida |
|---|---|---|---|---|---|
| `read_scada_csv` (240.041 filas) | no aplica | no aplica | no aplica | 1,902 s | 1,684 s |
| `select_exact`, 10 min | 120 | 119 | 1 | 0,550 s | 0,387 s |
| `select_exact`, 60 min | 20 | 20 | 0 | 0,360 s | 0,353 s |

Los conteos son los mismos en cualquier equipo; los tiempos son los del entorno indicado. La marca de 10 minutos que falta cae en uno de los intervalos entre ensayos de NREL, donde la fuente no tiene lecturas. Ningún valor queda fuera de los límites físicos de validez, que son los mismos que aplica el analizador.

El mismo filtro se contrasta con el oráculo de la biblioteca estándar sobre las dos primeras horas del export en `tests/test_filter.py` (`test_nrel_2h_matches_oracle`).
