# Portafolio de Ingeniería y Transformación de Negocio

**Paz Reumante** · Ingeniera en Minas. Trabajo con datos operativos, automatización de procesos e IA aplicada.
Abierta a roles en Data Science, IA, Business Intelligence, Automatización de Procesos y Transformación de Negocio.
[LinkedIn](https://www.linkedin.com/in/pazreumanteoyanedel/) · [GitHub](https://github.com/PazReumante) · [English](README.md)

## Por dónde empezar

Cinco casos de estudio que salen de mi formación y de mi trabajo profesional, cada uno con código ejecutable y pruebas automáticas. Tres para abrir primero:

- **IA aplicada:** con 8.422 multas de tráfico reales y sin pagar de un registro público, seguir primero los importes más altos puso 581 multas que terminan en cobro entre las primeras 842 de la lista, frente a 522 con un modelo entrenado y 476 sin orden. Me quedé con la regla. [Resultados](05-applied-ai-for-business-operations/docs/results.es.md)
- **Herramienta SCADA:** el filtro en Excel que construí en 2018 para una planta de osmosis inversa, recreado en Python y como libro con macros, aplicado a datos públicos de osmosis de agua de mar, junto con lo que añadiría hoy: indicadores normalizados y una regla de limpieza contrastada con 18 limpiezas reales. [2018 y hoy](02-scada-operational-data-processing-toolkit/docs/case-2018-then-and-now.es.md)
- **Control operativo y financiero:** el método con que en 2026 separé una planilla compartida en un control operativo y un control financiero, con mis archivos originales publicados sin nombres de empresa, más diez controles automáticos sobre un registro público real de 150.370 casos que encuentran lo que el control fila a fila no podía ver. [Qué detecté y qué hice](03-real-estate-operations-optimisation/README.es.md#qué-detecté-qué-hice-y-cómo-lo-mejoraría)

## Proyectos

| Proyecto | Sector | Enfoque principal | Estado | Construido hasta ahora |
|----------|--------|-------------------|--------|------------------------|
| [Proyecto de título de ingeniería](01-engineering-degree-project/README.es.md) | Minería | Factibilidad técnica y económica | En curso | Doce secciones en ES y EN; prototipo del motor de factibilidad con pruebas |
| [Herramienta de procesamiento de datos operativos SCADA](02-scada-operational-data-processing-toolkit/README.md) | Tratamiento de agua | Automatización de datos | En curso | Filtro de 2018 recreado en Python y en un libro con macros, sobre datos públicos de osmosis inversa, con indicadores normalizados y pruebas |
| [Optimización de operaciones inmobiliarias](03-real-estate-operations-optimisation/README.es.md) | Inmobiliario | Operaciones de negocio | En curso | Mis archivos de control operativo y financiero de 2026 sin nombres de empresa, y controles automáticos de hoy sobre un registro de eventos público, con pruebas |
| [Automatización de procesos de negocio](04-business-process-automation/README.es.md) | Varios sectores | Mejora de procesos | En curso | Diccionario de KPI, ETL y migración con registros públicos de la EPA y de OSHA, con pruebas |
| [IA aplicada a operaciones de negocio](05-applied-ai-for-business-operations/README.es.md) | Transversal | Inteligencia artificial | Continuo | Evidencia académica y un orden de seguimiento de multas sin pagar sobre un registro público, con pruebas |

**Estado** es el estado oficial de [projects.yaml](projects.yaml), que siempre recoge exactamente estos cinco proyectos. **Construido hasta ahora** resume la tabla [Lo que existe hoy](#lo-que-existe-hoy). Todos los casos trabajan con datos reales: registros públicos con su fuente y su licencia, como datos de planta, un registro de eventos, multas y registros de la EPA y de OSHA, o las cifras de mi propia tesis.

---

## Presentación

Este repositorio documenta trabajo de ingeniería y de negocio de mi formación y mi trayectoria. Cada caso parte de un problema operativo y muestra el razonamiento: qué se observó, qué se decidió y cómo puede comprobarse el resultado. El código y las pruebas están para que cualquiera pueda volver a calcular las cifras. Hoy no se declara ningún resultado de negocio medido; [Lo que existe hoy](#lo-que-existe-hoy) indica qué demuestra cada caso.

Los casos siguen el recorrido de mi trabajo:

**Ingeniería → Operaciones → Análisis de datos → Mejora de procesos → Automatización → Inteligencia artificial aplicada**

Los registros originales pertenecen a las empresas involucradas y siguen siendo confidenciales. Cuando un caso necesita datos, usa las cifras informadas en su estudio de origen, datos públicos o datos construidos para este portafolio, y cada caso indica cuál. Los hechos históricos, las reconstrucciones, los prototipos y el trabajo pendiente se mantienen separados (véase la tabla de evidencia más abajo).

---

## Cómo trabajo

Entiendo la ingeniería como una forma de comprender cómo se comporta un sistema antes de cambiarlo. En la práctica, eso significa encontrar dónde una operación pierde tiempo, dinero o información, analizar el proceso que hay detrás y mejorarlo para que las decisiones descansen en datos que se puedan comprobar. Mi objetivo es integrar ingeniería, operaciones de negocio, análisis de datos e IA en sistemas operativos cuyo valor pueda medirse.

```text
Comprender
      ↓
Analizar
      ↓
Diseñar
      ↓
Estandarizar
      ↓
Automatizar
      ↓
Medir
      ↓
Mejorar
```

La secuencia parte de la necesidad del negocio, no de una herramienta. La automatización llega después de comprender y estandarizar el proceso, y cada ciclo termina en una medición.

Los principios detrás de los proyectos, y dónde se ve cada uno:

- **Evidencia antes que supuestos.** Cada afirmación lleva una etiqueta: histórico, artefacto inspeccionado, reconstrucción, simulación o prototipo.
- **Estandarizar antes de automatizar.** El flujo de BPA lleva siete formatos de origen a uno solo antes de calcular cualquier KPI.
- **Simplicidad antes que complejidad.** En el caso de IA aplicada, un modelo entrenado no superó a una regla simple con datos reales, así que se quedó la regla.
- **Reproducibilidad antes que demostración.** Las cifras pueden recalcularse con el código y los datos de este repositorio; una demo se publica solo cuando cumple el [contrato de demos](docs/demo-contract.md).
- **Mejora continua.** El caso SCADA pone mi filtro de 2018 junto a lo que construiría hoy.
- **Mantenibilidad desde el diseño.** Dependencias fijadas, pruebas automáticas y verificaciones de CI en cada cambio.
- **Manejo ético de la información de negocio.** No se publican registros, nombres ni cifras originales de ninguna empresa (véase [Confidencialidad](#confidencialidad)).
- **Compartir conocimiento.** Los documentos principales están en español y en inglés, junto con una [guía para desarrollo](docs/developer-guide/README.es.md) y un [manual de uso](docs/user-manual/README.es.md).

---

## Estándares del repositorio

Todos los proyectos siguen la misma estructura, definida en las [convenciones](docs/conventions.md): un README, doce secciones de documentación desde el resumen ejecutivo hasta las lecciones aprendidas, y `src/`, `tests/` y `data/` solo cuando hay contenido real para ellos. Hoy el proyecto de título tiene las doce secciones; las de los otros cuatro están pendientes (véase [Lo que existe hoy](#lo-que-existe-hoy)).

Cada proyecto tendrá además una demo en vivo con alcance y limitaciones explícitos, que se publicará solo cuando cumpla el [contrato de demos](docs/demo-contract.md). Hoy no hay ninguna demo en vivo.

---

## Lo que existe hoy

Contrastado con el árbol del repositorio el 2026-12-14. Etiquetas de estado: **histórico (declarado)**, **reconstrucción**, **prototipo**, **pendiente**. El estado oficial de los proyectos es la línea base declarada y no es evidencia de código, pruebas ni despliegues.

| Afirmación | Evidencia | Estado |
|---|---|---|
| DEG: seminario de título (Chile, 2018) documentado con las doce secciones en ES y EN | [README](01-engineering-degree-project/README.es.md), [docs ES](01-engineering-degree-project/docs/es/), [docs EN](01-engineering-degree-project/docs/) | histórico (declarado) + reconstrucción; borradores, revisión pendiente |
| DEG: método de costos unitarios y caso de referencia recalculados | [Método](01-engineering-degree-project/docs/method.md) | reconstrucción |
| DEG: motor de factibilidad (DEG-03): costos unitarios, VAN y sensibilidad, con pruebas | [Código y datos](01-engineering-degree-project/README.es.md#código-y-datos) | prototipo (insumos de referencia de la nota de método); revisión pendiente |
| SCADA: datos públicos de planta (NREL, ESWRT), diccionario de datos y pruebas | [carpeta](02-scada-operational-data-processing-toolkit/), [diccionario de datos](02-scada-operational-data-processing-toolkit/docs/data-dictionary.es.md), [contrato temporal](02-scada-operational-data-processing-toolkit/docs/temporal-contract.es.md) | prototipo con datos públicos |
| SCADA: filtro de marcas exactas en Python, exportación CSV y medición de velocidad | [Filtro](02-scada-operational-data-processing-toolkit/docs/filter.es.md), [medición de velocidad](02-scada-operational-data-processing-toolkit/docs/benchmark.es.md) | reconstrucción con datos públicos |
| SCADA: filtro Excel/VBA reconstruido desde cero | [Módulos VBA y pasos de construcción](02-scada-operational-data-processing-toolkit/docs/excel-filter.es.md) | reconstrucción; el libro `.xlsm` se genera desde los módulos y se comprueba byte a byte |
| SCADA: el filtro de 2018 y la versión actual sobre datos públicos de osmosis inversa (NREL, ESWRT) | [2018 y hoy](02-scada-operational-data-processing-toolkit/docs/case-2018-then-and-now.es.md), [fuentes de datos](02-scada-operational-data-processing-toolkit/data/README.es.md) | histórico, mi propio trabajo de 2018; reconstrucción y prototipo para el código |
| SCADA: caso de estudio con doce secciones | ninguna | pendiente |
| RE: mis archivos de control operativo y financiero de 2026 (libros, presentaciones, manual, informe) sin nombres de empresa, con datos de reemplazo reales | [README](03-real-estate-operations-optimisation/README.es.md), [versión 2026](03-real-estate-operations-optimisation/version-2026-excel-control/README.es.md), [fuente de datos](03-real-estate-operations-optimisation/data/idealista18/README.es.md) | artefacto inspeccionado (archivos originales, nombres y datos de casos reemplazados); revisión pendiente |
| RE: diez controles automáticos que cruzan operación, finanzas y pagos, con hallazgos y pruebas | [Versión de hoy](03-real-estate-operations-optimisation/version-today-control-checks/README.es.md) | prototipo (datos públicos); revisión pendiente |
| BPA: diccionario de KPI de cumplimiento y seguridad de plantas, ETL, migración y código de KPI con pruebas sobre registros públicos de la EPA y de OSHA | [Diccionario de KPI](04-business-process-automation/docs/kpi-dictionary.es.md), [ETL y migración](04-business-process-automation/docs/etl-migracion.es.md), [fuentes de datos](04-business-process-automation/data/README.es.md) | reconstrucción con datos públicos |
| IA: evidencia de un proyecto académico en grupo (2024) | [Evidencia académica](05-applied-ai-for-business-operations/docs/academic-evidence.md) | histórico (declarado); borrador, revisión pendiente |
| IA: caso de negocio (orden de seguimiento de multas sin pagar): registro público de multas, regla de referencia, modelo y evaluación | [Model card](05-applied-ai-for-business-operations/docs/model-card.es.md), [data card](05-applied-ai-for-business-operations/docs/data-card.es.md) | reconstrucción con datos públicos |
| Casos de estudio con doce secciones para SCADA, RE, BPA e IA | ninguna | pendiente |
| Una demo en vivo por proyecto | ninguna; todos los `demo_status` de [projects.yaml](projects.yaml) están sin iniciar | pendiente |
| Documentación de implementación e impacto de negocio de cada caso | solo donde se enlaza arriba; el resto de secciones no está escrito | pendiente |
| Resultados de negocio medidos | no se declara ninguno | pendiente |

---

## Documentación

- [Guía para desarrollo](docs/developer-guide/README.es.md) ([English](docs/developer-guide/README.md)): instalación, verificaciones de CI en local, reglas de ramas y pull requests, el registro de proyectos y cómo añadir contenido.
- [Manual de uso](docs/user-manual/README.es.md) ([English](docs/user-manual/README.md)): una sección por proyecto con el estado real de su demo (aún no hay ninguna publicada). Véanse también el [registro](docs/registry.md), las [convenciones](docs/conventions.md) y el [contrato de demos](docs/demo-contract.md).

---

## Áreas técnicas

Áreas de experiencia y de interés. Lo que cada proyecto demuestra hoy está en [Lo que existe hoy](#lo-que-existe-hoy).

### Ingeniería

- Ingeniería en Minas
- Ingeniería de operaciones
- Procesos industriales
- Optimización de procesos

### Análisis de datos

- Análisis de datos operativos
- Desarrollo de KPI
- Diseño de dashboards
- Limpieza de datos
- Estandarización de datos

### Automatización y herramientas

- Microsoft Excel
- VBA
- Power Query
- Power BI
- Python
- SQL

### Operaciones de negocio

- Mejora de procesos de negocio
- Excelencia operacional
- Operaciones de CRM
- Documentación de negocio
- Estandarización

### Inteligencia artificial

Áreas que estoy desarrollando ahora:

- Aprendizaje automático para procesos operativos
- Automatización asistida por IA
- Agentes de IA
- Sistemas de apoyo a la decisión

---

## Confidencialidad

Para proteger a empleadores, clientes y socios anteriores:

- Nunca se publica información reservada de ningún empleador o cliente.
- Los conjuntos de datos de demos y ejemplos no contienen registros confidenciales: cada uno recoge las cifras informadas en un estudio de origen, datos públicos o datos construidos para este portafolio, y está etiquetado como tal.
- La documentación sensible para el negocio se reconstruye, no se reproduce.
- No se divulga información operativa propietaria.

El objetivo es mostrar cómo abordo los problemas de ingeniería y de negocio, y lo que ese trabajo produjo, cumpliendo todas las obligaciones de confidencialidad.

---

## Desarrollo continuo

Los nuevos casos e implementaciones se añadirán mediante pull requests revisados; ninguno tiene fecha comprometida. Las próximas áreas que quiero desarrollar son ingeniería de datos, analítica operativa, inteligencia de decisión y agentes de IA.

---

## Licencia

La licencia depende del material; el mapa exacto está en [NOTICE.md](NOTICE.md).

- **Código propio** (scripts, pruebas, demos, configuración): [MIT](LICENSE), © Paz Reumante.
- **Textos de los casos, documentación narrativa, figuras y conjuntos de datos propios**: todos los derechos reservados, © Paz Reumante ([LICENSE-CONTENT.md](LICENSE-CONTENT.md)).
- **Material de terceros citado** (autores de encuestas, coautoría de la tesis, normas): no se licencia aquí; los derechos son de sus autores.

Reportes de seguridad: véase [SECURITY.md](SECURITY.md).

---

## Contacto

- GitHub: [PazReumante](https://github.com/PazReumante)
- Sitio web: frompaz.com (en desarrollo)
