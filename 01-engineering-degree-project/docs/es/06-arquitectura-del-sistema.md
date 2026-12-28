# 06 Arquitectura del sistema

**Etiqueta de evidencia:** trabajo original (la lógica del estudio) y mejora de hoy (el motor DEG-03).

El estudio original no incluyó un sistema de software. La «arquitectura» es la cadena de decisiones técnicas:

1. Caracterizar el yacimiento (levantamiento y observaciones geotécnicas).
2. Seleccionar el enfoque de extracción (geometría, selectividad, macizo rocoso).
3. Planificar la operación (alcance productivo, supuestos de equipamiento).
4. Calcular costos unitarios por operación: perforación, tronadura, carguío y acarreo, transporte.
5. Evaluar el flujo de caja (ingresos por tramo de ley, costos variables y fijos, impuesto, tasa de descuento).
6. Añadir evaluación ambiental y cierre.

**Motor DEG-03 (prototipo):** un módulo de cálculo que implementa los costos unitarios del paso 4 y la fórmula del VAN, siguiendo las fórmulas y la tabla de tolerancias de [método](../method.md) ([model.py](../../src/deg_feasibility/model.py)). El flujo de caja completo del paso 5 no está implementado, porque sus cuadros fuente solo existen como imagen.

Anterior: [Metodología](05-metodologia.md). Siguiente: [Arquitectura de datos](07-arquitectura-de-datos.md).

English: [06-system-architecture.md](../06-system-architecture.md)
