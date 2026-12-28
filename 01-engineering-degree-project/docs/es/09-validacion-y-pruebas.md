# 09 Validación y pruebas

**Etiqueta de evidencia:** trabajo original y mejora de hoy (contraste de las cifras de la tesis, D1 a D10).

## Cómo se validó el resultado

- En su momento: evaluación académica de la tesis. Su contenido no se publica.
- En este portafolio: los cálculos de costo unitario se recalcularon a mano en [método](../method.md); el total publicado y el recalculado difieren por un monto de redondeo. Es un contraste documental, no una prueba automatizada.

## Cobertura de requisitos

| ID de requisito | Verificación | Resultado | Evidencia |
|---|---|---|---|
| R-01 a R-08 | Revisión documental contra el texto de la tesis | aprobado: los cuadros imagen se transcribieron y recalcularon | [método](../method.md) |
| R-09 | Pruebas automáticas: caso de referencia dentro de las tolerancias del método, consistencia de unidades, VAN | aprobado | [test_model.py](../../tests/test_model.py) |
| R-10 | Revisión: el motor contiene solo los valores de referencia del estudio; ningún nombre de faena ni archivo original | aprobado (revisión) | [model.py](../../src/deg_feasibility/model.py) |
| R-11 | Prueba automática: la sensibilidad es monótona y valida sus entradas | aprobado | [test_model.py](../../tests/test_model.py) |
| R-12 | Prueba automática: el flujo de caja del primer año reproduce el cuadro de la tesis (VAN de 37.067.071 CLP, TIR de 174 %) | aprobado | [test_model.py](../../tests/test_model.py) |

## Limitaciones conocidas

- Diez discrepancias de la fuente registradas; D8 está explicada solo en parte.
- La fuente no contiene análisis de sensibilidad; la mejora de hoy agrega una para las ventas.
- La aprobación regulatoria y la ejecución del cierre no están documentadas.
- Estas comprobaciones son de la autora; la revisión independiente está pendiente.

Anterior: [Implementación](08-implementacion.md). Siguiente: [Impacto de negocio](10-impacto-de-negocio.md).

English: [09-validation-and-testing.md](../09-validation-and-testing.md)
