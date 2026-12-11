# Ficha de datos: excepciones operativas sintéticas

**Etiqueta de evidencia:** simulación (datos 100 % sintéticos generados desde cero; sin afirmaciones sobre ningún sistema real). Versión en inglés: [data-card.md](data-card.md).

## Resumen

Cada fila es una excepción operativa (incidencia). Las genera `src/ai_ops/dataset.py` con semilla fija (por defecto 42, 6000 filas). No se publica ningún archivo de datos: se regenera con el comando de abajo.

## Campos

| Campo | Tipo | Generación |
|---|---|---|
| `incident_id` | texto `SYN-nnnnn` | secuencial, marca la fila como sintética |
| `incident_type` | 1 de 6 tipos genéricos | uniforme |
| `age_days` | entero 0-60 | exponencial, media 6 días |
| `severity` | entero 1-5 | pesos 30/28/24/13/5 |
| `completeness` | decimal 0-1 | Beta(5,2), 2 decimales |
| `dependency_count` | entero 0-6 | exponencial, media 1,2 |
| `critical` | 0/1 | etiqueta, ver abajo |
| `synthetic` | booleano | siempre `true` |

## Etiqueta y ruido justificado

La etiqueta sale de un protocolo escrito (`protocol_score`): puntos por severidad (0/0/1/2/4), antigüedad (>=7 días: 1, >=14: 2), dependientes (>=1: 1, >=3: 2) y completitud menor a 0,5 (1). Un caso es crítico si la puntuación más el ruido llega a 5. El ruido es gaussiano (desviación 0,8 puntos) y modela dos revisores que discrepan cerca del umbral. Se suma a la puntuación, no a la etiqueta, así que solo cambian los casos límite. Cerca del 4 % de las filas son críticas.

## Limitaciones conocidas

- La etiqueta viene de la misma familia de reglas que el baseline, que queda favorecido por construcción. Los resultados no muestran cómo funcionarían reglas o modelos en operaciones reales.
- Distribuciones, pesos y la prevalencia del 4 % son supuestos, no mediciones.
- Variables independientes; sin orden temporal ni estacionalidad.

## Privacidad

No se nombra ni modela ninguna empresa, sitio, entidad o persona real. No se usó ningún original privado.

## Regenerar

```bash
cd 05-applied-ai-for-business-operations
PYTHONPATH=src python -m ai_ops.evaluate --n 6000 --seed 42
```
