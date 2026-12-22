# Resultados de un vistazo: orden de seguimiento de multas sin pagar

**Etiqueta de evidencia:** reconstrucción con datos públicos. Versión en inglés: [results.md](results.md). Método completo y límites: [model card](model-card.es.md).

## La pregunta

Una multa se envió por correo y nadie la ha pagado. Un equipo solo puede seguir una parte de la cola. ¿Qué multas debe tomar primero una persona para que el esfuerzo vaya a las que van camino del cobro ejecutivo?

## Qué muestra la comparación

Año de prueba: 8.422 multas enviadas y sin pagar, creadas en 2009, de las que 4.762 (56,5 %) terminaron en cobro ejecutivo. Los dos candidatos aprendieron de 2000-2007 y se evaluaron una sola vez sobre este año.

| Candidato | Multas que terminan en cobro entre las primeras 842 de la lista (10 %) | Proporción |
|---|---|---|
| Sin orden (cifra esperada con la proporción del año) | 476 | 56,5 % |
| **Primero el importe más alto (elegida)** | **581** | **69,0 %** |
| Modelo de regresión logística | 522 | 62,0 % |

```mermaid
xychart-beta
    title "Multas que terminan en cobro entre las primeras 842 (año de prueba 2009)"
    x-axis ["Sin orden", "Regla de importe (elegida)", "Modelo ML"]
    y-axis "Multas" 0 --> 700
    bar [476, 581, 522]
```

## La decisión y por qué

- **Se mantiene la regla de importe.** Coloca más multas que terminan en cobro al principio de la lista que el modelo, al 10, 20 y 30 % de la cola, y en la lista completa (AUC 0,535 frente a 0,526). La regla de selección se fijó antes de mirar el año de prueba: el modelo sustituye a la regla solo si es mejor más allá del intervalo bootstrap, y no lo es.
- **El modelo aprendió patrones que no duraron.** En 2008 quedó por debajo de un orden al azar (AUC 0,476). Por eso la división sigue el tiempo: una división al azar habría mezclado años y lo habría ocultado.
- **Ninguno de los dos órdenes separa con fuerza los desenlaces.** Lo que el sistema sabe en la fecha del envío dice poco sobre si una persona pagará. La mejora es real pero modesta: 105 multas más que terminan en cobro entre las primeras 842 de las que tendría una lista sin orden.

## Qué demuestra

- Partir de una regla que el negocio ya entiende y añadir aprendizaje automático solo si la supera.
- Dividir por tiempo antes de cualquier ajuste, para que el año de prueba sea de verdad posterior a los de entrenamiento.
- Informar un resultado negativo con datos reales: aquí el modelo no se ganó su lugar, y el caso explica por qué.

## Reproducir

```bash
cd 05-applied-ai-for-business-operations
PYTHONPATH=src python -m ai_ops.evaluate
```

El comando imprime todas las cifras de esta página.
