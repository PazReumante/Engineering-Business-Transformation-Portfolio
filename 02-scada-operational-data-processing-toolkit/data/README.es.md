# Datos

[English](README.md)

Cada archivo de esta carpeta viene de un dataset público con licencia abierta: este proyecto lo construyó a partir de él o lo copió de él. Ninguno viene de una fuente privada, y todas las celdas tienen valor.

| Archivo | Origen | Licencia |
|---|---|---|
| `nrel_export.csv.gz` | Construido por `scada_toolkit.nrel_export` a partir de los ensayos de desalación por oleaje de NREL (240.041 lecturas, cada 0,25 s). | CC BY 4.0, NREL |
| `nrel_2h.csv` | Las dos primeras horas del mismo export, sin comprimir, para probar el libro con macros (27.605 lecturas). | CC BY 4.0, NREL |
| `eswrt/derived_daily_indicator_table.csv` | Copiado del depósito de reproducibilidad ESWRT v1.3: indicadores diarios por tren. Tiene un cambio, que se describe más abajo. | CC BY 4.0, Su (2026) |
| `eswrt/cip_campaign_ledger.csv` | Copiado sin cambios del mismo depósito: las limpiezas químicas (CIP) reales de cada tren. | CC BY 4.0, Su (2026) |

## Export de NREL

Fuente: Sitterley, K., Jenne, S. y Binger, Z. (2025). *Experimental Wave Desalination Data with Variable Feed and Pressure Input*. Marine and Hydrokinetic Data Repository (MHKDR), envío 649, National Renewable Energy Laboratory. <https://mhkdr.openei.org/submissions/649>. Licencia CC BY 4.0.

Cambios que hace `scada_toolkit.nrel_export`, cada uno documentado en el módulo:

- Los 30 ensayos (régimen estable, rampas, senos y perfiles de presión generados por oleaje) vienen en archivos separados con tiempo relativo. Se encadenan en una sola línea de tiempo que empieza el 2026-01-05 08:00:00, una fecha elegida porque la fuente no trae ninguna. Cada ensayo empieza en la siguiente marca de 10 minutos, así que entre ensayos quedan intervalos sin datos.
- Unidades: de psi a bar y de mS/cm a uS/cm. Los nombres de columna siguen [el diccionario de datos](../docs/data-dictionary.es.md#export-de-nrel-membrana-pública-de-osmosis-inversa-de-agua-de-mar).
- `feed_tds_est_mg_l` se estima con la relación del README de la fuente: TDS [g/L] = 0,6638 x conductividad [mS/cm].

Ningún valor se inventó ni se suavizó. Para reconstruir el export, descargar el envío, descomprimir las cuatro carpetas de ensayos en una sola carpeta y ejecutar:

```bash
PYTHONPATH=src python -m scada_toolkit.nrel_export <carpeta> data/nrel_export.csv.gz
PYTHONPATH=src python -m scada_toolkit.nrel_export <carpeta> data/nrel_2h.csv --hours 2
```

## ESWRT

Fuente: Su, Y. H. (2026). *Auditable clean-in-place decision support from routine single-plant SWRO SCADA: reproducibility deposit*, v1.3. Zenodo. <https://doi.org/10.5281/zenodo.21055948>. Datos CC BY 4.0, código MIT. El propio depósito anonimiza la planta y sus trenes.

Solo se usan dos de sus archivos. El registro de limpiezas se copia sin cambios. En la tabla diaria, 448 celdas de `days_since_cip` y `days_to_next_cip` vienen vacías en el depósito, justo en los días en que el tren no tiene una limpieza anterior, o posterior, en el registro; ahora lo dicen, `no earlier cleaning in the log` o `no later cleaning in the log`. No se cambió ningún número. `scada_toolkit.cleaning_rule` lee las filas con base `n3` y la columna `dp_pct` (presión diferencial normalizada frente a una línea base fija); el diccionario de columnas del depósito no indica la convención de signo de los demás indicadores, así que no se usan.
