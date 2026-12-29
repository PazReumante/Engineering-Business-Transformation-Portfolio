# Manual de usuario

Versión en inglés: [README.md](README.md).

Este manual es para quien quiere explorar el portafolio: leer un caso, ejecutar una demo y revisar la evidencia que la respalda. Tiene una sección por proyecto. **Todavía no hay ninguna demo publicada.** Cada sección indica el estado real de su proyecto y de su demo, y qué podrás hacer cuando la demo exista. Las secciones de uso se completan a medida que se publica cada demo; mientras tanto lo dicen en lugar de describir funciones que no existen.

Los estados de abajo provienen de [`projects.yaml`](../../projects.yaml), la única fuente de verdad (revisado el 2026-12-10). Si este manual y `projects.yaml` discrepan, tiene razón `projects.yaml`.

## Estado de un vistazo

| Proyecto | Estado del proyecto | Estado de la demo | Caso publicado | Control de calidad |
|---|---|---|---|---|
| [DEG: Proyecto de Titulación de Ingeniería](#deg-proyecto-de-titulación-de-ingeniería) | en curso | no iniciada | no | no iniciado |
| [SCADA: Kit de Procesamiento de Datos Operacionales](#scada-kit-de-procesamiento-de-datos-operacionales) | en curso | no iniciada | no | no iniciado |
| [RE: Optimización de Operaciones Inmobiliarias](#re-optimización-de-operaciones-inmobiliarias) | en curso | no iniciada | no | no iniciado |
| [BPA: Automatización de Procesos de Negocio](#bpa-automatización-de-procesos-de-negocio) | en curso | no iniciada | no | no iniciado |
| [AI: IA Aplicada a Operaciones de Negocio](#ai-ia-aplicada-a-operaciones-de-negocio) | continuo | no iniciada | no | no iniciado |

## Cómo leer el portafolio

- Cada carpeta de proyecto tiene un `README.md` con el resumen del caso y enlaces a sus documentos.
- Cada afirmación está etiquetada como **trabajo original**, **reconstrucción con datos públicos** o **mejora de hoy**.
- Todos los datos del repositorio son reales: públicos, con su fuente y su licencia, o mi propio trabajo sin nombres. Los originales privados nunca se publican.
- Una demo solo se publica tras cumplir todos los requisitos aplicables del [contrato de demos](../demo-contract.md) (en inglés). Se accederá a ella desde su proyecto en este repositorio y enlazará a su caso y a su código fuente. No necesitará inicio de sesión, datos personales ni subir archivos: carga una muestra de los datos reales del caso.

## DEG: Proyecto de Titulación de Ingeniería

- **Estado:** proyecto en curso. Demo no iniciada. Caso no publicado.
- **Qué existe hoy:** el caso de un estudio académico de factibilidad de 2018, con sus doce secciones de documentación en español e inglés, y una nota técnica, una descripción del flujo de trabajo, notas de evidencia de campo y una nota de método en español. El motor DEG-03 reproduce los costos unitarios del estudio y el flujo de caja del primer año con los cuadros de la tesis (VAN 37.067.071 CLP, TIR 174 %) y agrega una sensibilidad a las ventas. Empieza por [el README del proyecto](../../01-engineering-degree-project/README.md).
- **Qué podrás hacer cuando exista la demo:** aún no está definido: el repositorio no define un alcance de demo para este proyecto. El resultado del estudio es una proyección académica; la documentación no confirma que la propuesta se ejecutara.
- **Instrucciones de uso:** se escribirán cuando exista una demo.

## SCADA: Kit de Procesamiento de Datos Operacionales

- **Estado:** proyecto en curso. Demo no iniciada. Caso no publicado.
- **Qué existe hoy:** el filtro de 2018 recreado como libro de Excel con macros y en Python, un analizador web con indicadores normalizados, datos públicos de osmosis inversa (NREL, ESWRT), un diccionario de datos y una suite de tests. Ver [el README del proyecto](../../02-scada-operational-data-processing-toolkit/README.md). El analizador web se ejecuta en local desde la carpeta del proyecto; todavía no hay una demo publicada.
- **Qué podrás hacer cuando exista la demo:** aún no está definido: el repositorio no define un alcance de demo para este proyecto.
- **Instrucciones de uso:** se escribirán cuando exista una demo. Para ejecutar los tests actuales, consulta la [guía de desarrollo](../developer-guide/README.es.md#tests-de-proyectos).

## RE: Optimización de Operaciones Inmobiliarias

- **Estado:** proyecto en curso. Demo no iniciada. Caso no publicado.
- **Qué existe hoy:** mis archivos de control operativo y financiero de 2026 sin nombres de empresa (dos libros, dos presentaciones, el manual y un informe), y diez controles automáticos sobre un registro público de multas de tráfico que generan un archivo de hallazgos. Los archivos se abren en Excel, PowerPoint o Word, y GitHub muestra el manual; los controles se ejecutan desde la línea de comandos. Ver [el README del proyecto](../../03-real-estate-operations-optimisation/README.md).
- **Qué podrás hacer cuando exista la demo:** aún no está definido. No hay ninguna demo activa.
- **Instrucciones de uso:** se escribirán cuando exista una demo.

## BPA: Automatización de Procesos de Negocio

- **Estado:** proyecto en curso. Demo no iniciada. Caso no publicado.
- **Qué existe hoy:** un diccionario de KPI de cumplimiento y seguridad de plantas, y el código de ETL, migración y KPI que lo calcula con registros públicos de la EPA y de OSHA, con pruebas automáticas. Véase [el README del proyecto](../../04-business-process-automation/README.es.md).
- **Qué podrás hacer cuando exista la demo:** aún no está definido. El diccionario busca que cada cifra de una demo posterior pueda recalcularse a mano.
- **Instrucciones de uso:** se escribirán cuando exista una demo.

## AI: IA Aplicada a Operaciones de Negocio

- **Estado:** proyecto continuo. Demo no iniciada. Caso no publicado.
- **Qué existe hoy:** un documento de evidencia académica sobre un proyecto grupal de 2024 y un caso de negocio sobre un registro público de multas de tráfico: una regla y un modelo que ordenan las multas sin pagar para su seguimiento, con código, pruebas y resultados. La demo aún no está escrita. Ver [el README del proyecto](../../05-applied-ai-for-business-operations/README.md).
- **Qué podrás hacer cuando exista la demo:** ver la lista de seguimiento de un año de multas reales, con el motivo de cada posición, y comparar la regla con el modelo.
- **Instrucciones de uso:** se escribirán cuando exista una demo.

## Fuera de alcance en la etapa actual

El portafolio tiene exactamente estos cinco proyectos. En esta etapa no hay integración con el sitio web personal, chatbot ni función de búsqueda de empleo, y este manual no describe ninguna.
