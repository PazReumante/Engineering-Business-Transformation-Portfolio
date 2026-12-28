# Automatización de procesos de negocio

Quien opera varias plantas de tratamiento responde dos preguntas cada mes: si cada planta cumple su permiso de descarga y reporta a tiempo, y con qué frecuencia y gravedad se lesionan las personas en el trabajo. Las respuestas salen de fuentes con estructuras distintas, y un cruce o un promedio mal hecho cambia la cifra sobre la que decide un responsable. Este caso construye ese proceso de reporte con registros públicos, 100.185 valores mensuales de descarga de 23 plantas de aguas servidas de Nevada (EPA, FY2013 a FY2019) y los resúmenes de seguridad de 2019 de 863 establecimientos de agua y aguas servidas de Estados Unidos (OSHA), de modo que cada cifra pueda recalcularse a mano.

**ID del proyecto:** BPA  
**Contribución individual:** síntesis de mi experiencia profesional en reportes y KPI de operación y mantenimiento; autora de este caso.  
**Naturaleza del trabajo:** síntesis de experiencia profesional, reconstruida con datos públicos. Véanse las [etiquetas de evidencia](#etiquetas-de-evidencia).  
**Estado del proyecto:** en curso  
**Demo:** no iniciada. No hay ninguna demo en vivo.  
**Evidencia principal:** [Diccionario de KPI](docs/kpi-dictionary.es.md) · [ETL, migración y código de KPI con pruebas](docs/etl-migracion.es.md) · [Fuentes de datos](data/README.es.md) · [Cuadro de KPIs por contrato con datos públicos de OSHA y NACWA](contract-kpi-scorecard/README.es.md)  
**Versión en inglés:** [README.md](README.md)

## Problema y restricciones

Las dos fuentes describen cosas distintas: la EPA registra un valor por permiso, parámetro y mes, y OSHA un resumen por establecimiento y año. Cada una trae sus propios errores. La EPA publica algunos valores dos veces, una por cada incumplimiento; marca los valores faltantes con códigos que significan cosas muy distintas (sin descarga, bajo el límite de detección, muestra perdida); y su marca de incumplimiento no siempre coincide con el límite tal como está escrito. Algunos resúmenes de OSHA informan más horas de las que su dotación podría trabajar. Promediar ratios entre plantas, un atajo habitual, mueve varios puntos la cifra del portafolio.

## Enfoque y decisión

```mermaid
flowchart LR
    A[EPA DMR<br/>23 plantas, 100.185 valores] --> E[ETL<br/>decimales exactos, códigos,<br/>reglas de coherencia]
    B[OSHA 300A 2019<br/>867 establecimientos] --> E
    E -- no válida --> R[Tabla de rechazos<br/>con motivo y fila]
    E -- válida --> D[Migración idempotente<br/>SQLite, deduplicación,<br/>mapeo versionado]
    D --> C[Conciliación<br/>leídas = cargadas + duplicadas<br/>+ fusionadas + rechazadas]
    D --> F[KPI-01 a KPI-06<br/>suma de numeradores /<br/>suma de denominadores]
```

Decisiones documentadas:

- Los KPI de ratio se agregan como suma de numeradores sobre suma de denominadores. En FY2017 eso da un 97,6 % de cumplimiento de los límites de descarga; el promedio de los ratios por planta daría un 91,9 % ([ejemplo](docs/kpi-dictionary.es.md#3-regla-de-agregación)).
- Los valores se guardan como decimales exactos y nada se redondea al cargar; los KPI se redondean solo al escribirlos.
- Un valor que la EPA publica dos veces, una por cada incumplimiento, se fusiona en un solo valor con ambos códigos; cualquier otra diferencia con la misma clave rechaza todas las copias.
- Repetir la carga sobre archivos sin cambios no cambia nada, así que el proceso puede repetirse con seguridad.
- Los extractos no conservan nombres, números tributarios ni direcciones, y dejan fuera los establecimientos de mis antiguos empleadores.

## Resultado y validación

Las dos fuentes concilian: EPA, 100.185 filas leídas, 100.175 valores cargados y 10 fusionados; OSHA, 867 resúmenes leídos, 863 cargados y 4 rechazados por informar más horas de las que permite su tramo de tamaño. En FY2019 las 23 plantas cumplieron el 98,3 % de sus límites exigibles, informaron a tiempo el 93,2 % de sus valores y midieron el 94,6 % de lo que correspondía. En 2019 los establecimientos de OSHA registraron 11,1 casos con días perdidos y 372,7 días perdidos por millón de horas trabajadas.

Las 30 pruebas de BPA-02 comprueban cada regla de fila, la fusión de los valores publicados dos veces, la conciliación, la idempotencia, cada KPI frente a un conteo independiente y que los archivos de resultados del repositorio se reproducen byte a byte (`python -m pytest -q tests`, desde esta carpeta).

## Documentación

1. [Diccionario de KPI](docs/kpi-dictionary.es.md) (BPA-01, [EN](docs/kpi-dictionary.md))
2. [ETL, migración y cálculo de KPI](docs/etl-migracion.es.md) (BPA-02, [EN](docs/etl-migration.md))
3. [Fuentes de datos, licencias y reglas de selección](data/README.es.md) ([EN](data/README.md))
4. [Caso anónimo de recuperación de acceso, AS-IS/TO-BE](docs/service-recovery-case.md) (BPA-03). Su reconstrucción con datos públicos espera que se confirme el caso de origen.
5. [Cuadro de KPIs por contrato, versión 2019 y versión de hoy](contract-kpi-scorecard/README.es.md) (BPA-04, [EN](contract-kpi-scorecard/README.md)). Reconstrucción de un archivo mío perdido, con datos públicos de OSHA y NACWA.

Las doce secciones estándar de documentación (véanse las [convenciones](../docs/conventions.md)) aún no están escritas.

## Etiquetas de evidencia

Cada afirmación de este caso pertenece a una de estas categorías. Cada documento indica cuál aplica.

- **Trabajo original:** lo que hice en su momento, mostrado con el artefacto original o, cuando el artefacto es privado, con su método y un resumen.
- **Reconstrucción con datos públicos:** el mismo método aplicado hoy sobre un conjunto de datos público y real, con su fuente, licencia y fecha de descarga.
- **Mejora de hoy:** lo que haría ahora con el mismo problema, junto al original.

## Confidencialidad

Este caso reúne mi experiencia profesional en reportes de operación y mantenimiento. Para respetar la confidencialidad de empleadores y clientes, no se publica ningún nombre de empresa, archivo original, cifra ni dato personal de ellos. BPA-01 y BPA-02 trabajan con registros públicos de la EPA y de OSHA, citados en [data/README.es.md](data/README.es.md) con su fuente, licencia y fecha de descarga. BPA-04 usa registros públicos de OSHA y NACWA de siete plantas de aguas servidas de Estados Unidos, citados en [su archivo de datos](contract-kpi-scorecard/data/README.md).
