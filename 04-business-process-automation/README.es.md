# Automatización de procesos de negocio

El reporte operativo y la facturación de contratos de servicio suelen depender de archivos que llegan en formatos distintos, con errores que es fácil trasladar a una factura. Este caso diseña cómo automatizar y medir ese proceso para siete contratos ficticios de varios sectores, de modo que cada cifra pueda recalcularse a mano.

**ID del proyecto:** BPA  
**Contribución individual:** síntesis de mi experiencia profesional en reporte operativo y facturación.  
**Naturaleza del trabajo:** síntesis de experiencia profesional, con datos de diseño. Véanse las [etiquetas de evidencia](#etiquetas-de-evidencia).  
**Estado del proyecto:** en curso  
**Demo:** no iniciada. No hay ninguna demo en vivo.  
**Evidencia principal:** [Diccionario de KPI de 7 contratos ficticios](docs/kpi-dictionary.md) · [ETL, migración y código de KPI con pruebas](docs/etl-migracion.es.md) · [Cuadro de KPIs por contrato con datos públicos de OSHA y NACWA](contract-kpi-scorecard/README.es.md)  
**Versión en inglés:** [README.md](README.md)

## Problema y restricciones

Las fuentes mezclan formatos y traen fechas y números mal formados y filas duplicadas. Dos atajos habituales distorsionan el resultado: promediar KPI de tipo ratio entre contratos y redondear importes durante la carga. El planteamiento completo del problema (sección 3) aún no está escrito.

## Enfoque y decisión

Catorce archivos fuente sintéticos de siete contratos, en siete formatos distintos, se estandarizan, se cargan en una sola base de datos y se convierten en KPI que pueden recalcularse a mano.

```mermaid
flowchart LR
    A[14 fuentes sintéticas<br/>7 formatos, CSV y XLSX] --> B[ETL<br/>fechas, decimales, vocabulario de estados]
    B --> C{Validación}
    C -- inválido --> R[Tabla de rechazos<br/>con motivo y fila]
    C -- válido --> D[Migración idempotente<br/>SQLite, deduplicación, mapeo versionado]
    D --> E[Conciliación<br/>leídos = cargados + duplicados + rechazados]
    D --> F[KPI<br/>suma de numeradores / suma de denominadores]
```

Decisiones documentadas:

- Los KPI de tipo ratio se agregan como la suma de los numeradores sobre la suma de los denominadores, no como un promedio de ratios (ejemplo resuelto en el diccionario de KPI).
- El dinero se guarda en céntimos enteros; un importe con más de dos decimales se rechaza, nunca se redondea.
- Volver a ejecutar la carga sobre fuentes sin cambios no modifica nada, así que el proceso puede repetirse con seguridad.

Las secciones de arquitectura y metodología aún no están escritas.

## Resultado y validación

El diccionario de KPI y el código de BPA-02 trabajan con datos sintéticos o públicos. Sus 21 pruebas automáticas comprueban la conciliación, la idempotencia y los KPI contra datos de prueba (`python -m pytest -q tests`, desde esta carpeta). No se ha ejecutado nada con datos reales, así que no se informa ningún resultado operativo.

## Documentación

1. [Diccionario de KPI de 7 contratos ficticios](docs/kpi-dictionary.md) (BPA-01)
2. [ETL, migración y cálculo de KPI](docs/etl-migracion.es.md) (BPA-02, [EN](docs/etl-migration.md))
3. [Caso anónimo de recuperación de acceso, AS-IS/TO-BE](docs/service-recovery-case.md) (BPA-03). Simulación; no es un incidente comprobado.
4. [Cuadro de KPIs por contrato, versión 2019 y versión de hoy](contract-kpi-scorecard/README.es.md) (BPA-04, [EN](contract-kpi-scorecard/README.md)). Reconstrucción de un archivo mío perdido, con datos públicos de OSHA y NACWA.

Las doce secciones estándar de documentación (véanse las [convenciones](../docs/conventions.md)) aún no están escritas.

## Etiquetas de evidencia

Cada afirmación de este caso pertenece a una de estas categorías. Cada documento indica cuál aplica.

- **Histórico (declarado):** lo que ocurrió, según lo declara la autora. No se publica ningún artefacto original.
- **Artefacto inspeccionado:** se revisó un artefacto original; solo se publica un resumen anonimizado.
- **Reconstrucción:** una reconstrucción nueva de un artefacto privado o perdido, con datos sintéticos.
- **Simulación:** datos y proceso sintéticos que modelan la situación. No se afirma nada sobre el sistema real.
- **Prototipo:** una propuesta nueva que no se ha usado en operación.

## Confidencialidad

Este caso reúne mi experiencia profesional en reporte operativo y facturación. Para respetar la confidencialidad de empleadores y clientes, no se publica ningún nombre de empresa, archivo original, cifra ni dato personal. Los conjuntos de datos son datos de diseño generados con una semilla fija e incluyen los errores típicos de una operación real (formatos mezclados, fechas y números mal formados, duplicados), para que cada resultado pueda recalcularse. No contienen registros de clientes. El cuadro de KPIs por contrato (BPA-04) es la excepción: usa registros públicos de OSHA y NACWA de siete plantas de aguas servidas de EE. UU., citados con su fuente y licencia, y ningún dato de mi empleador.
