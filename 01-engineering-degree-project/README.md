# Factibilidad técnica y económica en pequeña minería de cobre

Seminario de título de Ingeniería en Minas realizado en Chile en 2018. El equipo estudió si un yacimiento vetiforme de óxidos de cobre podía explotarse a pequeña escala tras intentos previos que no prosperaron. La propuesta integró caracterización geológica y geotécnica, planificación minera, evaluación económica y un plan de cierre.

**Rol:** coautora del seminario de título.  
**Estado:** estudio académico de factibilidad con propuesta evaluada.  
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

El [levantamiento geológico documentado](docs/field-evidence.md) explica qué observaciones respaldaron el enfoque subterráneo y dónde terminaba la evidencia. El [ejemplo reproducible de flujo de caja](data/cash-flow-example.md) muestra cuánto puede cambiar la conclusión si cae el flujo esperado. Usa datos ficticios.

La principal lección fue tratar la continuidad de la veta y el rendimiento económico como supuestos que requieren comprobaciones distintas. El mapeo permite acotar el diseño conceptual. Una proyección de caja permite evaluar el escenario antes de comprometer inversión.

## Motor de factibilidad (DEG-03)

Implementación en Python de las fórmulas de [docs/method.md](docs/method.md) (costos unitarios en CLP/t y VAN). Usa solo parámetros sintéticos de referencia y la biblioteca estándar; no incluye datos privados. Los costos de referencia salen de los parámetros publicados y se verifican contra las tolerancias de la sección 4 del método (total ≈ 8.488 CLP/t).

English: `src/deg_feasibility/model.py` implements the unit-cost and NPV formulas from `docs/method.md` with Decimal arithmetic, input validation (types, finiteness, ranges, units) and a one-variable sensitivity helper. Reference inputs are synthetic.

```bash
cd 01-engineering-degree-project
python3.12 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python -m pytest tests -v
PYTHONPATH=src python -c "from deg_feasibility import *; print(unit_costs()['total'])"
```

API:

- `unit_costs(params=None) -> dict`: perforación, tronadura, carguío, transporte y total (`Decimal`, CLP/t). Sin argumento usa `REFERENCE_PARAMS`.
- `npv(cashflows, rate) -> Decimal`: `CF₀` en t = 0; `rate` como fracción (0,10 = 10 %).
- `sensitivity(params, var, values) -> list`: recalcula el total variando un parámetro; devuelve `value`, `total` y `delta_vs_base`.

Entradas inválidas (faltantes, desconocidas, no numéricas, no finitas, booleanos o fuera de rango) lanzan `ValidationError`.

Límites: el motor no reproduce el flujo de caja real (cuadros pendientes, ver método §3 y §5) ni sustituye una evaluación económica; las discrepancias D1–D8 de la fuente se mantienen sin corregir.
