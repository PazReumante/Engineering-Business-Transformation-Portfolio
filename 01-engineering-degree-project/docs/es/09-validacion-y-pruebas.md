# 09 Validación y pruebas

**Etiqueta de evidencia:** histórico (declarado) y reconstrucción (contraste documental).

## Cómo se validó el resultado

- En su momento: evaluación académica de la tesis (declarado). Su contenido no se publica.
- En este portafolio: los cálculos de costo unitario se recalcularon a mano en [método](../method.md); el total publicado y el recalculado difieren por un monto de redondeo. Es un contraste documental, no una prueba automatizada.

## Cobertura de requisitos

| ID de requisito | Verificación | Resultado | Evidencia |
|---|---|---|---|
| R-01 a R-08 | Revisión documental contra el texto de la tesis | parcial: R-06 tiene pendientes (cuadros solo en imagen) | [método](../method.md) |
| R-09 | Pruebas automáticas: caso de referencia dentro de las tolerancias del método, consistencia de unidades, VAN | aprobado | [test_model.py](../../tests/test_model.py) |
| R-10 | Revisión: el motor contiene solo los valores de referencia del estudio; ningún nombre de faena ni archivo original | aprobado (revisión) | [model.py](../../src/deg_feasibility/model.py) |
| R-11 | Prueba automática: la sensibilidad es monótona y valida sus entradas | aprobado | [test_model.py](../../tests/test_model.py) |

## Limitaciones conocidas

- Ocho discrepancias de la fuente registradas; dos sin resolver.
- La fuente no contiene análisis de sensibilidad.
- La aprobación regulatoria y la ejecución del cierre no están documentadas.
- Este caso aún no tiene dictamen de QA. Esta autoverificación no es una aprobación de QA.

Anterior: [Implementación](08-implementacion.md). Siguiente: [Impacto de negocio](10-impacto-de-negocio.md).

English: [09-validation-and-testing.md](../09-validation-and-testing.md)
