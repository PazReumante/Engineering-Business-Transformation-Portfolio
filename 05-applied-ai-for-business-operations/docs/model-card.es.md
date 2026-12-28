# Model card: orden de seguimiento de multas sin pagar

**Etiqueta de evidencia:** reconstrucción con datos públicos (no usada en operación). Versión en inglés: [model-card.md](model-card.md).

## Propósito y uso

Proponer el orden en que una persona sigue las multas enviadas y sin pagar, para que primero aparezcan las que van camino del cobro ejecutivo. El resultado es una lista ordenada con motivos; **una persona siempre revisa y decide** hasta dónde avanzar en la lista. No se toma ninguna acción automática.

## Candidatos

1. `amount_rule` (**referencia**): primero el importe más alto, con el importe como motivo (`baseline.py`).
2. `logistic_model`: regresión logística en Python puro (`model.py`) con el importe y el gasto postal (como logaritmo de euros), los puntos del carné, los días hasta el envío, la clase de vehículo y los diez artículos legales más frecuentes de los años de entrenamiento.

## Método

- División por el año en que se creó la multa, **antes** de cualquier ajuste: entrenamiento 2000-2007, validación 2008, prueba 2009. Las estadísticas de escala y la lista de artículos salen solo del entrenamiento.
- La validación se usa como primera comprobación; la prueba se evalúa una vez, para el informe.
- Métrica principal: área bajo la curva ROC (AUC), la probabilidad de que una multa que terminó en cobro quede por encima de una que no. También se informa la proporción de multas que terminaron en cobro en el primer 10, 20 y 30 % de la lista.
- Regla de selección fijada antes de mirar el año de prueba: el modelo sustituye a la regla solo si el intervalo bootstrap del 95 % de AUC(modelo) menos AUC(regla) queda por encima de cero (200 remuestreos, semilla 42).

## Resultados (año de prueba 2009: 8.422 multas, 4.762 terminaron en cobro)

| Candidato | AUC | Terminan en cobro en el primer 10 % (842) | Primer 20 % (1.684) | Primer 30 % (2.526) |
|---|---|---|---|---|
| **amount_rule (referencia)** | 0,535 | 581 (69,0 %) | 1.090 (64,7 %) | 1.574 (62,3 %) |
| logistic_model | 0,526 | 522 (62,0 %) | 1.007 (59,8 %) | 1.489 (58,9 %) |
| Sin orden (proporción en todo el año) | 0,500 | 56,5 % | 56,5 % | 56,5 % |

AUC(modelo) menos AUC(regla), intervalo del 95 %: de -0,022 a 0,004. En validación (2008) la regla obtiene 0,524 y el modelo 0,476.

**Decisión: se usa la regla.** El intervalo incluye el cero y se inclina por debajo, y el modelo también queda atrás en validación: lo que aprendió de 2000-2007 no se sostiene en los años siguientes.

## Qué significa el resultado

- Seguir primero los importes más altos sube la proporción de multas que terminan en cobro, en la primera décima parte de la lista, del 56,5 % al 69,0 %. Es una mejora modesta y sale de una regla que cualquiera puede leer.
- Un AUC cercano a 0,5 en ambos indica que lo que el sistema sabe en la fecha del envío separa los dos desenlaces solo débilmente. Que un infractor pague depende de cosas que el registro no anota.

## Limitaciones

- Una administración, una década, un año de prueba.
- Hasta cerca del 2 % de los desenlaces de 2009 puede caer después del cierre del registro (véase la [data card](data-card.es.md)).
- La lista solo ordena el trabajo. Una persona sigue decidiendo qué multas seguir y cómo.

## Reproducir

```bash
cd 05-applied-ai-for-business-operations
PYTHONPATH=src python -m ai_ops.evaluate
python -m pytest tests
```
