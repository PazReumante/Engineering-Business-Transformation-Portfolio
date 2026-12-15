# 07 Arquitectura de datos

**Etiqueta de evidencia:** artefacto inspeccionado (datos privados de origen) y simulación (ejemplo público).

- **Datos originales:** información técnica y observaciones de terreno, privadas. No se publica ninguna ([nota de datos](../../data/metadata.md)).
- **Cuadros que existen solo como imagen** en la fuente (resumen de costos, tarifas, flujo de caja) no se pudieron extraer como texto. Lo que depende solo de ellos queda pendiente en [método](../method.md).
- **Datos públicos:** un ejemplo sintético de flujo de caja en unidades neutras ([ejemplo](../../data/cash-flow-example.md)). Ilustra la lógica de descuento y no es el caso real.
- **Para DEG-03:** los insumos de referencia del motor son los valores documentados en la nota de [método](../method.md), con la unidad y el rango de plausibilidad de cada uno declarados en [model.py](../../src/deg_feasibility/model.py). No se usa ningún archivo privado.

Anterior: [Arquitectura del sistema](06-arquitectura-del-sistema.md). Siguiente: [Implementación](08-implementacion.md).

English: [07-data-architecture.md](../07-data-architecture.md)
