# Ficha del modelo: priorización de excepciones operativas

**Etiqueta de evidencia:** prototipo sobre datos sintéticos (no usado en operación). Versión en inglés: [model-card.md](model-card.md).

## Propósito y uso

Proponer qué excepciones operativas debe mirar primero una persona. La salida es una propuesta con motivos; **siempre una persona revisa y decide**. No se toma ninguna acción automática.

## Candidatos

1. `majority`: nunca crítico (referencia).
2. `severity_only`: crítico si severidad >= 4 (referencia).
3. `protocol_rules` (**baseline**): el protocolo escrito, reglas transparentes con motivos (`baseline.py`).
4. `logistic_model`: regresión logística en Python puro (`model.py`), 6 indicadores de tipo y 4 variables numéricas.

## Método

- Partición 60/20/20 (entrenamiento/validación/prueba), estratificada, **antes** de escalar o ajustar. Las estadísticas de escalado salen solo de entrenamiento.
- El umbral del modelo se ajusta en validación (F2, favorece recall). La prueba se usa una vez para reportar.
- Métrica primaria: recall de la clase crítica; con precisión, falsos positivos e intervalo bootstrap del 95 % del recall.
- Regla de selección fijada antes de ver resultados: el modelo reemplaza al baseline solo si su recall en prueba es mayor **y** su precisión no es más de 0,05 menor. Si no, se usa el baseline.

## Resultados (semilla 42, 6000 filas, prueba = 1202 filas, 45 críticas)

| Candidato | Recall | Precisión | Falsos positivos | Falsos negativos |
|---|---|---|---|---|
| majority | 0,000 | 0,000 | 0 | 45 |
| severity_only | 0,867 | 0,200 | 156 | 6 |
| **protocol_rules (baseline)** | 0,778 | 0,614 | 22 | 10 |
| logistic_model | 0,778 | 0,547 | 29 | 10 |

Intervalo del 95 % del recall: baseline 0,64-0,91, modelo 0,64-0,89.

**Decisión: se usa el baseline.** El modelo empata en recall y tiene menor precisión (más falsos positivos). `severity_only` logra más recall pero con 156 falsos positivos (precisión 0,20), por lo que no se elige.

## Limitaciones

- Datos sintéticos: la etiqueta viene de la misma familia de reglas del baseline, que queda favorecido. El resultado no dice nada sobre operaciones reales.
- 45 casos críticos en prueba: los intervalos son amplios; diferencias pequeñas no son significativas.
- Los 10 críticos no detectados muestran por qué la revisión humana sigue siendo obligatoria.
- Se reporta una sola semilla; el comando acepta otras.

## Reproducir

```bash
cd 05-applied-ai-for-business-operations
PYTHONPATH=src python -m ai_ops.evaluate --seed 42
python -m pytest tests
```
