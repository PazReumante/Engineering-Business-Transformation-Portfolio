# SCADA-01 — Contrato temporal del filtro de muestreo

[English](temporal-contract.md)

Estado: propuesto (revisión: Data & AI Engineer; aprobación y fusión: dueña del proyecto)
Forma ejecutable: [`tests/test_oracles.py`](../tests/test_oracles.py).

Este documento define **qué** debe devolver el filtro de muestreo SCADA (SCADA-02) cuando reduce una serie de alta frecuencia (normalmente 1 Hz) a marcas fijas cada 10 o 60 minutos. No define la implementación. Se prueba con casos escritos a mano y con el export público de NREL (ver [data-dictionary.es.md](data-dictionary.es.md)).

Si este documento y el oráculo no coinciden, manda el documento y el oráculo es el defecto que hay que corregir.

## 1. Definiciones

| Término | Significado |
|---|---|
| Marca de tiempo | Fecha y hora de reloj sin zona horaria, con resolución de segundo o menor |
| Ventana | Intervalo semiabierto `[inicio, inicio + duración)` |
| Paso | Distancia entre marcas: 600 s (10 min) o 3600 s (60 min) |
| Marca | `inicio + k × paso`, `k = 0 … duración/paso − 1` |
| Día | Ventana de 24 h que empieza en `D 00:00:00` |
| Turno | Ventana de 12 h que empieza en un ancla alineada con el paso (por ejemplo 00:00/12:00 o 20:00/08:00) |

## 2. Ventana y conteos esperados

La ventana es **semiabierta**: `inicio` se incluye y `inicio + duración` no. Para un día `D`: `[D 00:00:00, D+1 00:00:00)`, que por convención se escribe `[00:00:00, 24:00:00)`.

| Ventana | Paso | Marcas | Primera | Última |
|---|---|---|---|---|
| Día (24 h) | 10 min | **144** | 00:00:00 | 23:50:00 |
| Día (24 h) | 60 min | **24** | 00:00:00 | 23:00:00 |
| Turno (12 h) | 10 min | **72** | ancla | ancla + 11:50:00 |
| Turno (12 h) | 60 min | **12** | ancla | ancla + 11:00:00 |

Consecuencias:

- `D+1 00:00:00` pertenece al día `D+1`, nunca a `D`. Dos turnos seguidos reparten el día sin solaparse (72 + 72 = 144; 12 + 12 = 24).
- Un turno puede cruzar la medianoche (por ejemplo 20:00 → 08:00) y conserva 72 / 12 marcas.
- El paso debe dividir la duración y el inicio debe estar alineado con el paso; si no, la petición se rechaza (`ValueError`) y nunca se redondea.
- Las anclas de turno son un parámetro de configuración. Ningún ancla por defecto pretende representar el sistema de turnos de una planta real.

## 3. Lectura de la entrada

### 3.1 Cabecera (puede estar desplazada)

Los exports suelen traer líneas de preámbulo antes de la cabecera. La cabecera es la **primera línea, entre las 50 primeras**, que contiene una fuente de marca de tiempo (3.2). Las líneas anteriores se ignoran, y también las líneas en blanco posteriores. Si no existe esa línea, la lectura falla con `HeaderNotFoundError`, sin adivinar.

### 3.2 Fuente de la marca de tiempo

Los nombres de columna se comparan sin distinguir mayúsculas y sin espacios en los extremos.

- Una sola columna: `timestamp`, `datetime`, `date_time`, `fecha_hora`.
- Par de fecha y hora separadas: `date` + `time`, o `fecha` + `hora`.

Si la cabecera tiene **más de una** fuente (dos columnas únicas, o una columna única y un par) y quien llama no eligió una, la lectura falla con `AmbiguousTimestampError`. Cuando se nombra una fuente, solo se usa esa; nombrar una fuente que no está en la cabecera es un error.

### 3.3 Formatos aceptados

| Parte | Formatos |
|---|---|
| Fecha | `YYYY-MM-DD`, `DD/MM/YYYY` (día primero) |
| Hora | `HH:MM:SS`, `HH:MM:SS.ffffff` |
| Columna única | fecha + (espacio o `T`) + hora |

Cualquier otra cosa es una **marca de tiempo inválida**: la fila se descarta y se cuenta (`invalid_timestamp`). Esto incluye `24:00:00`, fechas imposibles (`2026-02-30`), horas sin segundos (`00:10`), celdas vacías y fechas con el mes primero (`03/14/2026` falla como día 3, mes 14). Una marca de tiempo inválida nunca se reinterpreta.

## 4. Modo exacto (el modo por defecto y, por ahora, el único)

Para cada marca `m`, el filtro solo mira las filas cuya marca de tiempo leída es **exactamente igual** a `m` (con toda su precisión: `00:10:00.000` coincide; `00:10:00.4` y `00:10:01` no). **Nunca** toma la fila más cercana, la anterior, la siguiente ni una interpolada.

Cada marca recibe exactamente un estado:

| Estado | Regla | Valores devueltos |
|---|---|---|
| `ok` | Al menos una fila en `m`, todas iguales y todos los valores válidos | Los valores de la fila |
| `missing` | Ninguna fila con marca de tiempo válida en `m` | Ninguno |
| `conflict` | Dos o más filas en `m` con valores distintos | Ninguno |
| `invalid_value` | Como `ok`, pero con uno o más valores inválidos (4.1) | Los valores tal como se leyeron, más la lista de columnas inválidas |

Duplicados: las filas de una misma marca cuyos valores son numéricamente iguales (`5` = `5.0`) se funden en una; las filas sobrantes se cuentan en `duplicates_collapsed`. Los duplicados en marcas de tiempo que no son marcas no afectan al resultado.

Las filas con marca de tiempo válida fuera de la ventana se cuentan en `out_of_window`.

### 4.1 Valores inválidos

Un valor es inválido cuando está vacío, no es numérico, es `NaN`, es el centinela del PLC `-9999` o queda fuera de los límites de validez de su columna (los límites vienen del diccionario de datos y se pasan al filtro). Los valores inválidos **se informan y no se reemplazan**: limpiar o imputar es un paso posterior y explícito.

## 5. Salida e invariante

El filtro devuelve un resultado por cada marca esperada, en orden, y estos contadores:

`expected, ok, missing, conflict, invalid_value, duplicates_collapsed, invalid_timestamp, out_of_window`

Invariante, que comprueba cada prueba del oráculo:

```text
expected = ok + missing + conflict + invalid_value = número de marcas
```

## 6. Casos límite que cubre el oráculo

| Caso | Comportamiento esperado | Pruebas |
|---|---|---|
| Conteos | 144 / 24 por día, 72 / 12 por turno, 24:00 excluido | `test_mark_counts`, `test_day_is_union_of_two_shifts` |
| Medianoche | 00:00 pertenece al día siguiente; un turno que cruza la medianoche conserva 72 marcas; `24:00:00` literal es inválido | `test_midnight_belongs_to_next_day`, `test_shift_crossing_midnight_has_72_marks`, `test_literal_2400_is_invalid_timestamp` |
| Nunca la más cercana | Filas a ±1 s no llenan una marca; la falta se cuenta | `test_exact_match_never_nearest`, `test_fractional_seconds` |
| Cabecera desplazada | Se salta el preámbulo; sin cabecera en 50 líneas es un error | `test_shifted_header`, `test_header_not_found` |
| Fecha y hora separadas | Mismo resultado que con la columna única (ISO y día primero) | `test_separate_date_time_equals_combined`, `test_spanish_pair_and_ambiguous_dates_not_guessed` |
| Dos columnas candidatas | Error salvo que se nombre una; nombrar una cambia el resultado | `test_two_candidates_*`, `test_single_and_pair_candidates_is_ambiguous` |
| Duplicados | Los iguales se funden; los distintos son `conflict` | `test_identical_duplicates_collapse`, `test_conflicting_duplicates_are_conflict` |
| Inválidos | Las marcas de tiempo malas se descartan y se cuentan; los valores malos se marcan y no se reemplazan | `test_invalid_timestamps_counted_and_mark_missing`, `test_invalid_values_flagged_not_replaced` |
| Serie aleatoria | Se cumplen el invariante y el conteo de faltantes (5 semillas) | `test_invariant_random` |
| Datos públicos de NREL | Dos horas a 0,25 s: marcas, invariante y faltantes contrastados con una búsqueda independiente por conjunto | `test_nrel_2h_cross_check` |

## 7. Decisiones y alternativas

| Decisión | Alternativas consideradas | Por qué esta | Consecuencia |
|---|---|---|---|
| Ventana semiabierta | Cerrada `[00:00, 24:00]` (145 marcas) | Evita contar dos veces entre días o turnos seguidos | Quien lee los informes debe entender 24:00 como las 00:00 del día siguiente |
| Solo coincidencia exacta | La más cercana dentro de una tolerancia; el valor anterior (arrastre) | Una tolerancia oculta huecos e inventa datos; la exactitud se puede auditar | Las series con desfase de reloj muestran muchos `missing`; un modo con tolerancia necesitaría su propio ADR y su oráculo |
| Duplicados distintos → `conflict` | Gana el primero; gana el último; promedio | Cualquier elección sería una suposición | La persona usuaria ve los conflictos y decide |
| Fuente ambigua → error | Tomar la primera columna | Una elección silenciosa puede desplazar todas las marcas | Un parámetro más para archivos con dos candidatas |
| `24:00:00` inválido | Normalizar a las 00:00 del día siguiente | Mantiene el lector estricto y simple | Los exports que escriben `24:00:00` pierden esa fila (contada) |
| Solo `DD/MM/YYYY` con el día primero | También el mes primero; detección automática | Es el formato local de quienes lo usan, y no se adivina | Los archivos con el mes primero deben convertirse antes |
| Oráculo solo con la biblioteca estándar | Oráculo con pandas | Es independiente de la biblioteca que probablemente usa la implementación | El oráculo es más lento (≈15 s para toda la suite), algo aceptable en pruebas |

## 8. Fuera de alcance y límites

- Zonas horarias y cambios de horario: las marcas de tiempo son de reloj sin zona; un día civil de 23 h o 25 h se trata igual como 24 h de marcas de reloj.
- Las agregaciones (medias, mínimos o máximos dentro del paso) no forman parte de este contrato; solo el muestreo puntual en las marcas.
- Los límites de validez de los valores son entradas y no se definen aquí.

## 9. Verificación

```text
pip install pytest
python -m pytest tests/test_oracles.py      # desde 02-scada-operational-data-processing-toolkit/
```

SCADA-02 se acepta frente a este contrato solo si su filtro reproduce los estados, valores y contadores del oráculo en cada caso de `tests/test_oracles.py`.
