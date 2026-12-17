# Optimización de operaciones inmobiliarias

Cómo mantener el control diario de las solicitudes de tasación, desde la primera consulta de valor hasta el cierre, y asegurar que cada factura corresponda a una orden. El punto de partida es un procedimiento de operaciones revisado de primera mano: el estado vive en una columna libre de una hoja de cálculo, así que nada impide saltarse o retroceder un paso, y un cierre puede registrarse con una comprobación pendiente. Esta carpeta contiene el análisis AS-IS/TO-BE, una máquina de estados ejecutable, un modelo de datos con un conjunto generado con semilla y una conciliación con KPI, todo construido para este portafolio y probado con datos sintéticos.

**ID del proyecto:** RE  
**Contribución individual:** aún no declarada; no se afirma ningún resultado histórico.  
**Naturaleza del trabajo:** el AS-IS es un resumen anonimizado de un procedimiento interno inspeccionado; el TO-BE y el código son un prototipo.  
**Estado del proyecto:** en curso  
**Demo:** no iniciada. No hay ninguna demo en vivo.  
**Evidencia principal:** [AS-IS / TO-BE y máquina de estados](docs/as-is-to-be.md) (en inglés)  
**Versión en inglés:** [README.md](README.md)

## Cómo funciona

Cada solicitud de tasación avanza por siete estados, de uno en uno. Saltarse un estado o retroceder se rechaza.

```mermaid
stateDiagram-v2
    direction LR
    [*] --> pendiente_consulta
    pendiente_consulta --> consulta_enviada
    consulta_enviada --> pendiente_alta
    pendiente_alta --> pendiente_cita
    pendiente_cita --> cita_agendada
    cita_agendada --> informe_en_curso
    informe_en_curso --> cierre: informe recibido, valor validado, sistemas actualizados
    cierre --> [*]
```

Después, órdenes y facturas se concilian en ambos sentidos. Cada diferencia se convierte en un hallazgo que revisa una persona; el código nunca aprueba, rechaza ni paga nada.

```mermaid
flowchart LR
    A[Órdenes] --> C[Conciliación en ambos sentidos<br/>exacta al céntimo]
    B[Facturas] --> C
    C --> D[Hallazgos<br/>siete tipos explicados]
    C --> E[KPI operativos y financieros]
    D --> F[Revisa una persona con rol de facturación o finanzas]
```

## Resultado y validación

La máquina de estados, el modelo de datos y la conciliación se prueban con datos sintéticos de prueba (`python -m pytest -q tests`, desde esta carpeta). El diseño no se ha usado en operación, así que no tiene resultados operativos que informar.

## Documentación

1. [AS-IS / TO-BE y máquina de estados](docs/as-is-to-be.md) (RE-01, en inglés)
2. [Modelo de datos y conjunto sintético](docs/data-model.es.md) ([EN](docs/data-model.md)) (RE-02): dieciséis entidades, claves, cardinalidades, reglas de integridad y un conjunto determinista generado con semilla (escenarios de éxito, bloqueo, factura duplicada, factura huérfana y rappel pendiente).
3. [Conciliación y KPI](docs/reconciliation.es.md) ([EN](docs/reconciliation.md)) (RE-03): conciliación de órdenes y facturas en ambos sentidos, con siete tipos de excepción explicados, exacta al céntimo, y KPI operativos y financieros.

Las doce secciones estándar de documentación (véanse las [convenciones](../docs/conventions.md)) aún no están escritas.

## Confidencialidad

El proceso actual (AS-IS) se basa en un procedimiento interno revisado de primera mano. Para proteger la confidencialidad de la empresa y de sus clientes, no se publica ningún nombre de empresa, cliente, entidad financiera, persona o sistema, ni ningún documento original; el modelo de datos y el conjunto de datos se construyeron para este portafolio a partir de ese proceso.
