# Factibilidad técnica y económica en pequeña minería de cobre

Seminario de título de Ingeniería en Minas realizado en Chile en 2018. El equipo estudió si un yacimiento vetiforme de óxidos de cobre podía explotarse a pequeña escala tras intentos previos que no prosperaron. La propuesta integró caracterización geológica y geotécnica, planificación minera, evaluación económica y un plan de cierre.

**Rol:** coautora del seminario de título.  
**Enfoque oficial:** Factibilidad Técnica y Económica. **Estado del proyecto:** En curso. **Demo:** no iniciada; no hay ninguna demo en vivo.
**Naturaleza:** trabajo original (un estudio de factibilidad de título) y mejora de hoy: el motor DEG-03 reproduce los costos unitarios del estudio (8.487,73 CLP/t) dentro de las tolerancias del método y el flujo de caja de la tesis (VAN de 37.067.071 CLP, TIR de 174 %), y suma una sensibilidad a las ventas que el estudio no tenía.
**Versión en inglés:** [README](README.md).  
**Evidencia principal:** [Nota técnica pública](docs/technical-analysis.md).

## Problema y restricciones

El equipo debía fundamentar cómo extraer el mineral de forma selectiva y determinar si el proyecto justificaba la inversión bajo los supuestos del estudio. El alcance se concentró en labores de mina y comercialización del mineral. La falta de sondajes limitó la certeza sobre la continuidad del yacimiento.

## Enfoque y decisión

El estudio propuso explotación subterránea siguiendo la veta para favorecer la selectividad y reducir el movimiento de estéril. La decisión consideró la geometría mineralizada y la caracterización del macizo rocoso. El equipo también evaluó los costos y aprovechó como supuesto la disponibilidad de equipos existentes. El [flujo de trabajo](docs/workflow.md) muestra cómo se conectaron estas etapas.

## Resultado y validación

El estudio obtuvo indicadores económicos favorables bajo los supuestos del escenario evaluado en 2018. El resultado corresponde a una proyección académica. La documentación disponible para este caso no confirma la ejecución de la propuesta ni un impacto operativo medido. La [nota técnica](docs/technical-analysis.md) explica los supuestos y los límites de la evaluación.

## Cómo revisar el caso

Empieza por el [resumen ejecutivo](deliverables/executive-summary.md) y revisa la [nota técnica](docs/technical-analysis.md) para seguir la decisión. La [nota sobre datos](data/metadata.md) describe el alcance de la versión pública.

## Evidencia y aprendizajes

El [levantamiento geológico documentado](docs/field-evidence.md) explica qué observaciones respaldaron el enfoque subterráneo y dónde terminaba la evidencia. El [flujo de caja del primer año](data/cash-flow-example.md) transcribe el cuadro de la tesis y muestra cuánto resiste el VAN si caen las ventas o suben los costos fijos.

La principal lección fue tratar la continuidad de la veta y el rendimiento económico como supuestos que requieren comprobaciones distintas. El mapeo permite acotar el diseño conceptual. Una proyección de caja permite evaluar el escenario antes de comprometer inversión.

## Documentación

Las doce secciones están en [docs/es/](docs/es/01-resumen-ejecutivo.md): 1 [Resumen ejecutivo](docs/es/01-resumen-ejecutivo.md), 2 [Contexto de negocio](docs/es/02-contexto-de-negocio.md), 3 [Planteamiento del problema](docs/es/03-planteamiento-del-problema.md), 4 [Requisitos](docs/es/04-requisitos.md), 5 [Metodología](docs/es/05-metodologia.md), 6 [Arquitectura del sistema](docs/es/06-arquitectura-del-sistema.md), 7 [Arquitectura de datos](docs/es/07-arquitectura-de-datos.md), 8 [Implementación](docs/es/08-implementacion.md), 9 [Validación y pruebas](docs/es/09-validacion-y-pruebas.md), 10 [Impacto de negocio](docs/es/10-impacto-de-negocio.md), 11 [Demo en vivo](docs/es/11-demo-en-vivo.md), 12 [Lecciones aprendidas](docs/es/12-lecciones-aprendidas.md). El [método y las fórmulas](docs/method.md) (DEG-01) complementan la sección 5.

## Código y datos

```mermaid
flowchart LR
    A[Insumos de referencia de la nota de método<br/>geometría, equipos, precios unitarios] --> B[Validación<br/>tipos, rangos, unidades]
    B --> C[Costos unitarios, CLP/t<br/>perforación, tronadura, carguío, transporte]
    C --> D[Costo total por tonelada<br/>contrastado con el caso de referencia]
    C --> E[Sensibilidad<br/>una variable a la vez]
    F[Flujos de caja] --> G[VAN]
```

`src/deg_feasibility/model.py` implementa las fórmulas de costos unitarios y VAN de [docs/method.md](docs/method.md) con aritmética `Decimal`, validación de entradas (tipos, valores finitos, rangos y unidades) y una función de sensibilidad de una variable. Los parámetros de referencia son los valores documentados en la nota de método; no usa ningún archivo privado. Los costos de referencia se verifican contra las tolerancias de la sección 4 del método (total ≈ 8.488 CLP/t). Las pruebas están en [tests/](tests/).

```bash
cd 01-engineering-degree-project
python3.12 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python -m pytest tests -v
```

Límites: el motor reproduce el flujo de caja de la tesis y no sustituye una evaluación económica actualizada; las discrepancias D1–D10 de la fuente se mantienen tal como se registraron (método §5).

## Etiquetas de evidencia

Trabajo original (el estudio de la tesis, su método y sus cifras), reconstrucción con datos públicos (no se usa en este caso) y mejora de hoy (el motor DEG-03 y la sensibilidad del primer año a las ventas). Cada sección indica cuál aplica.

## Confidencialidad

Este caso proviene de un estudio minero real. Para resguardar la confidencialidad de la empresa y de la faena, no se publican sus nombres ni los archivos originales. La coautoría se cita sin nombre. El motor de cálculo reproduce los costos unitarios informados en ese estudio (8.487,73 CLP/t) dentro de las tolerancias del método; los insumos son los valores escritos en la tesis.
