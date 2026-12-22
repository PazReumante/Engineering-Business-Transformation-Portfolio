# 08 Implementación

**Etiqueta de evidencia:** trabajo original para el estudio; mejora de hoy para DEG-03.

## Pasos

1. El estudio de 2018 siguió sus ocho hitos (véase [metodología](05-metodologia.md)).
2. El caso de portafolio documenta ese estudio: nota de método ([método](../method.md)), [nota técnica](../technical-analysis.md), [evidencia de terreno](../field-evidence.md) y el flujo de caja del primer año.
3. **Motor DEG-03 (prototipo).** [`model.py`](../../src/deg_feasibility/model.py) implementa las fórmulas de costo unitario y VAN del método con aritmética `Decimal`, validación de entradas y una función de sensibilidad de una variable. Sus 23 pruebas están en [tests/](../../tests/test_model.py). No reproduce el flujo de caja original.

## Herramientas

Las herramientas del estudio original no se declaran en el material disponible para este caso. Esta documentación usa Markdown; el motor DEG-03 usa Python y su biblioteca estándar, con `pytest` para las pruebas.

## Cómo reproducir

Los artefactos originales son privados, así que el estudio no puede volver a ejecutarse. Sí pueden reproducirse dos elementos: el flujo de caja del primer año con las cifras de la tesis, con la fórmula de hoja de cálculo del [flujo de caja](../../data/cash-flow-example.md), y el motor DEG-03, con los comandos del [resumen del caso](../../README.es.md#código-y-datos).

Anterior: [Arquitectura de datos](07-arquitectura-de-datos.md). Siguiente: [Validación y pruebas](09-validacion-y-pruebas.md).

English: [08-implementation.md](../08-implementation.md)
