# SCADA-03 — Filtro temporal exacto

Estado: propuesto. Implementa [temporal-contract.md](temporal-contract.md) (en inglés);
si hay discrepancia, manda el contrato. Versión inglesa: [filter.md](filter.md).

## API

```python
from scada_toolkit.filter import read_scada_csv, select_exact, export_csv

df, time_col = read_scada_csv("data/nrel_2h.csv")             # cabecera desplazada, pares fecha+hora
selected, report = select_exact(df, time_col, 10,             # intervalo en minutos
                                start="2026-01-05 08:00:00",  # ventana [start, end)
                                end="2026-01-05 10:00:00",
                                value_columns=["feed_flow_l_min", "feed_temperature_c"],  # None = todas las no temporales
                                ranges={"feed_temperature_c": (0.0, 45.0)})
export_csv(selected, "marcas_10min.csv")
```

- `select_exact(df, time_col, interval_min, start=None, end=None, *, value_columns=None, ranges=None)`.
  `time_col` es un nombre de columna o un par `(fecha, hora)`. Sin `start` se usa el primer
  timestamp válido redondeado hacia abajo al paso; sin `end`, justo después del último válido.
  Un paso que no divide la ventana, o un inicio no alineado, lanza `ValueError`.
- `selected` tiene una fila por marca: `mark`, `status` (`ok`, `missing`, `conflict`,
  `invalid_value`), `invalid_columns` y las columnas de valores como float (NaN si falta, hay
  conflicto o no es numérico). Los valores inválidos se reportan, nunca se sustituyen.
- `report` (dict): `rows_read`, `rows_retained` (= marcas `ok`), `expected`, `ok`, `missing`,
  `conflict`, `invalid_value`, `duplicates_collapsed`, `invalid_timestamp`, `out_of_window`,
  más `start`, `end`, `interval_min`. Invariante: `expected = ok + missing + conflict + invalid_value`.
- **Modo exacto**: solo se usan filas cuyo timestamp coincide con la marca a precisión completa;
  nunca se elige la más cercana, la anterior, la siguiente ni una interpolada.
- Varias fuentes de timestamp lanzan `AmbiguousTimestampError` salvo que se indique `timestamp=` en
  `read_scada_csv`; sin cabecera en 50 líneas se lanza `HeaderNotFoundError`.

## Verificación

```bash
pip install -r requirements.txt
python -m pytest tests/test_filter.py tests/test_oracles.py
```

`tests/test_filter.py` pasa cada fixture del oráculo por el oráculo y por el filtro de producción y
exige estados, valores y contadores idénticos.

## Limitaciones

Timestamps de reloj de pared sin zona horaria ni cambio horario; solo muestreo puntual (sin
agregación); el lector CSV carga el fichero entero en memoria; los rangos de validez los aporta quien llama.
