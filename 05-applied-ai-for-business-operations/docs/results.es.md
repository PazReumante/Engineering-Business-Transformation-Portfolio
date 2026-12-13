# Resultados de un vistazo: priorización de excepciones

**Etiqueta de evidencia:** prototipo con datos sintéticos. Nada de lo que aparece aquí describe una operación real. Versión en inglés: [results.md](results.md). Método completo y límites: [model card](model-card.es.md).

## La pregunta

Un equipo de operaciones recibe un flujo de excepciones. ¿Cuáles debe mirar primero una persona para no dejar pasar los casos críticos sin saturar a quienes revisan?

## Qué muestra la comparación

Conjunto de prueba: 1.202 excepciones sintéticas, 45 de ellas críticas (semilla 42). Cada candidato se ajustó con datos separados y se evaluó una sola vez sobre este conjunto.

| Candidato | Casos críticos detectados (de 45) | Excepciones enviadas a revisión | De ellas, falsas alarmas |
|---|---|---|---|
| No marcar nada | 0 | 0 | 0 |
| Solo puntuación de severidad (severidad ≥ 4) | 39 | 195 | 156 |
| **Protocolo escrito como reglas transparentes (elegido)** | **35** | **57** | **22** |
| Modelo de regresión logística | 35 | 64 | 29 |

```mermaid
xychart-beta
    title "Excepciones enviadas a revisión (prueba de 1.202)"
    x-axis ["Solo severidad", "Reglas (elegido)", "Modelo ML"]
    y-axis "Excepciones" 0 --> 200
    bar [195, 57, 64]
```

```mermaid
xychart-beta
    title "Casos críticos detectados (de 45)"
    x-axis ["Solo severidad", "Reglas (elegido)", "Modelo ML"]
    y-axis "Casos" 0 --> 45
    bar [39, 35, 35]
```

## La decisión y por qué

- **Se mantienen las reglas transparentes.** El modelo detecta los mismos 35 casos críticos, pero envía 7 falsas alarmas más a revisión. La regla de selección se fijó antes de ver los resultados: el modelo sustituye a las reglas solo si detecta más casos críticos sin perder más de 0,05 de precisión.
- **La severidad sola detecta 4 casos críticos más, pero envía 3,4 veces más excepciones a una persona** (195 frente a 57). Ese equilibrio de carga de trabajo es una decisión de negocio, no de modelado, por eso se muestra en lugar de ocultarlo.
- **Ni las reglas ni el modelo detectan 10 casos críticos.** Por eso una persona siempre revisa y decide; la herramienta solo propone un orden.

## Qué demuestra

- Partir de una línea base que el negocio ya entiende y añadir aprendizaje automático solo si la supera.
- Separar los datos antes de cualquier ajuste, ajustar en validación y usar la prueba una sola vez.
- Informar un resultado negativo: aquí el modelo no se ganó su lugar.

## Reproducir

```bash
cd 05-applied-ai-for-business-operations
PYTHONPATH=src python -m ai_ops.evaluate --seed 42
```

El comando imprime los conteos de la matriz de confusión que respaldan cada número de esta página (`tp`, `false_positives`, `false_negatives`).
