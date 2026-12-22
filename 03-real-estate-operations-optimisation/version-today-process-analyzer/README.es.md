# Versión actual: analizador de procesos

Versión en inglés: [README.md](README.md). Versión de 2026: [`../version-2026-excel-control/`](../version-2026-excel-control/README.es.md). Controles automáticos en Python: [`../version-today-control-checks/`](../version-today-control-checks/README.es.md).

Una página web que aplica el método de mi control operativo de 2026 a cualquier proceso que deje un registro de eventos, sea una venta, un pedido, un expediente o una orden de trabajo. El registro basta con tres columnas: el caso, la etapa y la fecha. La página evalúa la calidad del dato, ordena los casos en una cola de prioridad con una regla de alertas que se configura por etapa, mide cuánto tarda cada paso y qué caminos sigue el proceso, y concilia dos tablas por una clave y un importe. El archivo se procesa en el navegador y no se envía a ningún servidor.

## Archivos

| Archivo | Contenido |
|---|---|
| [`index.html`](index.html) | La página del analizador, en español e inglés. |
| [`motor.js`](motor.js) | Motor de cálculo: lectura de CSV y Excel, detección de columnas, controles de calidad, regla de alertas, tiempos entre etapas, caminos y conciliación. |
| [`demo/`](demo/) | Datos de ejemplo que carga la página: las multas creadas entre enero y marzo de 2009 del registro público de [`../data/road-traffic-fines/`](../data/road-traffic-fines/README.md), con todos sus eventos. |
| [`build_demo.py`](build_demo.py) | Reconstruye los tres archivos de `demo/` a partir del registro público. |

## Cómo usarlo

Los navegadores no permiten que una página abierta desde el disco lea otros archivos, así que hay que servir la carpeta del proyecto:

```bash
cd 03-real-estate-operations-optimisation
python -m http.server 8000
```

Luego abre <http://localhost:8000/version-today-process-analyzer/>.

1. **Usar datos de ejemplo** carga la cohorte de 2009 con la regla ya configurada. Para otro proceso, carga su registro en CSV o Excel.
2. En **Columnas y regla de alertas**, revisa qué columna es el caso, la etapa y la fecha. Cada etapa se marca como en curso, cerrada o bloqueada, y puede tener un plazo propio.
3. La regla es la de 2026: un caso en una etapa bloqueada es **Bloqueado**; en una etapa cerrada, **OK**; si le quedan tantos días o menos como el margen para cumplir el plazo de su etapa, **Urgente**; en otro caso, **Seguimiento**.
4. La cola de prioridad, la calidad del dato y la conciliación se exportan a CSV. Las tipografías y la librería de Excel se cargan desde internet.

## Resultados con datos públicos

*Medidos con los archivos de este repositorio, con fecha de corte 30 de junio de 2009.*

- La cohorte tiene 2.611 casos y 9.218 eventos. Ninguno de los seis controles de calidad encuentra filas con problemas. 3.006 eventos son posteriores a la fecha de corte y no entran en el cálculo.
- Con un plazo de 90 días para la creación, 60 días para el resto de las etapas y un margen de 10 días, la cola queda así: 244 casos urgentes, 19 bloqueados, 1.399 en seguimiento y 949 cerrados.
- El paso más largo es de la creación de la multa a su envío: 1.455 veces, con una mediana de 104 días y un percentil 90 de 124 días. La mediana supera el plazo de 90 días que usa la regla.
- El proceso sigue 13 caminos distintos. Los tres más frecuentes son creación, envío y notificación (1.020 casos, 39,1 %), creación y pago (941 casos, 36,0 %), y creación y envío (357 casos, 13,7 %).
- La conciliación entre el total pagado que registró el sistema y la suma de los pagos encuentra una diferencia en 1 de los 2.611 casos. Es el mismo caso que señala el control C08 de [`../version-today-control-checks/`](../version-today-control-checks/README.es.md).

*Interpretación.* La regla y los plazos son parámetros de la página, no las normas del organismo que gestionó estas multas. Los resultados muestran cómo se comporta el método sobre un proceso real; no evalúan a ese organismo.

## Código y pruebas

`../tests/test_process_analyzer.py` comprueba que los archivos de `demo/` coinciden con el registro público, que existen todos los archivos que carga la página, que la página no envía datos a ningún servidor y que los textos en español e inglés usan las mismas claves. Con Node, ejecuta además el motor sobre la cohorte: las alertas suman todos los casos, la conciliación encuentra los mismos casos que el control C08, y la lectura de fechas e importes, los controles de calidad y los tipos de diferencia de la conciliación dan lo esperado. La página completa no se ejecuta en la integración continua.

## Fuente

de Leoni, M. y Mannhardt, F. (2015). *Road Traffic Fine Management Process*. 4TU.ResearchData. <https://doi.org/10.4121/uuid:270fd440-1057-4fb9-89a9-b699b47990f5>. Detalle de la copia usada y de su conversión en [`../data/road-traffic-fines/README.md`](../data/road-traffic-fines/README.md).
