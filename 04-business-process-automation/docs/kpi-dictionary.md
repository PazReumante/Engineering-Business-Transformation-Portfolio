# BPA-01 — Diccionario de KPI de 7 contratos ficticios

> **Naturaleza de los datos:** todo el contenido de este documento es **simulado y 100 % sintético**.
> Los contratos, plantas, umbrales y cifras de ejemplo se inventaron desde cero para ilustrar
> el método. No proceden de ningún empleo, cliente o planta real, y no deben leerse como
> resultados históricos de nadie. Ver `docs/PRIVACY.md`.

- **Proyecto:** BPA (Business Process Automation)
- **Fase / tarea:** Fase 03 · FRO-22
- **Versión:** 0.3 (corrección tras dictámenes QA sobre PR #18 y rama v3; pendiente de nueva QA)
- **Estado de evidencia:** simulación (no es histórico declarado, ni artefacto inspeccionado)

## 1. Propósito y alcance

Definir de forma inequívoca los KPI con los que un proceso de reporte operativo y de
facturación automatizado mediría siete contratos de servicios industriales ficticios. El
diccionario permite que cualquier cálculo del demo sea reproducible: cada KPI declara
fórmula, numerador, denominador, unidad, granularidad, periodo, fuente y regla de excepción.

Fuera de alcance: valores reales, límites regulatorios reales, nombres de empresas, clientes,
plantas o personas.

## 2. Contratos y plantas ficticios

Los umbrales son parámetros sintéticos (columna «Objetivo SLA»), elegidos solo para el demo.

| ID contrato | Planta ficticia | Tipo de servicio (genérico) | Horas programadas/mes | Objetivo SLA resolución (h) | Peso contractual |
| --- | --- | --- | --- | --- | --- |
| C-01 | Planta Aurora | Operación de planta de tratamiento de agua | 720 | 8 | 0,20 |
| C-02 | Planta Brisa | Operación de planta de tratamiento de agua | 720 | 12 | 0,15 |
| C-03 | Planta Cumbre | Mantenimiento de equipos de proceso | 600 | 24 | 0,10 |
| C-04 | Planta Delta | Operación y mantenimiento de bombeo | 720 | 6 | 0,20 |
| C-05 | Planta Estero | Mantenimiento de equipos de proceso | 500 | 24 | 0,10 |
| C-06 | Planta Faro | Operación de planta de tratamiento de agua | 720 | 12 | 0,15 |
| C-07 | Planta Gaviota | Operación y mantenimiento de bombeo | 650 | 8 | 0,10 |

El «peso contractual» suma 1,00 y se usa **solo** para el KPI compuesto de la sección 5
cuando no existe un denominador natural común. Los ratios individuales se ponderan por su
propio denominador (sección 4).

## 3. Convenciones

| Convención | Regla |
| --- | --- |
| Periodo base | Mes calendario, zona horaria de la planta ficticia; corte al último segundo del mes. |
| Granularidades | `evento` (ticket, OT, factura), `planta-día`, `contrato-mes`, `portafolio-mes`. |
| Unidades | Porcentaje en [0, 100] con un decimal; horas con dos decimales; días con un decimal. |
| Nulos | Un KPI con denominador 0 se reporta `N/A`, nunca 0 % ni 100 %. |
| Parámetros | Los de la sección 3.1 son obligatorios; si falta alguno, el KPI afectado se reporta `N/A` con estado `CONFIG_FALTANTE`. No hay valores por defecto implícitos. |
| Trazabilidad | Cada KPI cita su fuente lógica (sección 6) y la versión del diccionario. |
| Datos | Solo datos sintéticos generados desde cero para el demo. |

### 3.1 Parámetros sintéticos obligatorios

Contrato de configuración del demo. Todos los valores son ficticios.

| Parámetro | Usado en | Valor sintético | Si falta |
| --- | --- | --- | --- |
| Zona horaria de corte | Periodo base, todos | UTC−03:00 fija, sin horario de verano, para las 7 plantas | Los KPI del contrato son `N/A` / `CONFIG_FALTANTE` |
| Tolerancia de ventana de OT | KPI-04 | ± 2 días corridos | KPI-04 `N/A` / `CONFIG_FALTANTE` |
| Plazo de entrega del informe | KPI-06 | Hasta las 23:59:59 del 5.º día laborable del mes siguiente | KPI-06 `N/A` / `CONFIG_FALTANTE` |
| Calendario laborable | KPI-06, KPI-08 | Lunes a viernes, sin festivos (lista de festivos sintética vacía) | KPI-06 y KPI-08 `N/A` / `CONFIG_FALTANTE` |
| Rango de control de calidad | KPI-09 | Índice sintético adimensional: [40, 60] en C-01, C-02, C-06; [30, 70] en C-04, C-07; no aplica en C-03 y C-05 | C-03 y C-05: KPI-09 no aplicable por diseño (`N/A`, estado `NO_APLICA`, no es defecto). En contratos aplicables, falta de rango en cualquier muestra o parte del contrato = configuración ausente: el KPI del contrato es `N/A` / `CONFIG_FALTANTE` (no se calcula con las muestras restantes). Casos: C-01 con rango en todas las muestras → se calcula; C-01 con rango ausente en parte o en todas las muestras → `N/A` / `CONFIG_FALTANTE`. |

## 4. Reglas de agregación (ponderación de ratios)

Regla general: **un ratio agregado = Σ numeradores / Σ denominadores**. Está prohibido
promediar ratios por contrato sin ponderar, porque ocultaría el tamaño de cada contrato.

Ejemplo sintético: C-01 cumple 90 de 100 tickets (90,0 %) y C-03 cumple 4 de 5 (80,0 %).

- Correcto (ponderado por tickets): (90 + 4) / (100 + 5) = 89,5 %.
- Incorrecto (promedio simple): (90,0 + 80,0) / 2 = 85,0 %.

Esta regla se aplica a **todos** los ratios, incluido KPI-06. El peso contractual de la
sección 2 no sustituye al denominador en ningún ratio.

Ejemplo preventivo (KPI-06): siete contratos, un informe exigible cada uno, y solo C-01
entregado en plazo. Correcto: 1 / 7 = 14,2857 %. Incorrecto (peso contractual de C-01):
20,0 %.

Para KPI en horas o días (no ratios), la agregación es la media ponderada por el número de
eventos: Σ(valor × eventos) / Σ eventos.

## 5. Catálogo de KPI

Formato común: cada ficha incluye ID, nombre, tipo, fórmula, numerador, denominador, unidad,
granularidad, periodo, fuente, ponderación y regla de excepción.

### KPI-01 — Cumplimiento de SLA de resolución

| Campo | Definición |
| --- | --- |
| Tipo | Ratio |
| Fórmula | `KPI-01 = tickets_resueltos_en_plazo / tickets_cerrados × 100` |
| Numerador | Tickets cerrados en el mes cuyo tiempo de resolución neto ≤ objetivo SLA del contrato |
| Denominador | Tickets cerrados en el mes, excluidos solo los «cancelado» y los duplicados |
| Unidad | % |
| Granularidad | Calculado por contrato-mes; agregado a portafolio-mes |
| Periodo | Mes calendario, por fecha de cierre del ticket |
| Fuente | Registro de tickets de operación (S1) |
| Ponderación | Por número de tickets cerrados (denominador) |
| Excepción | Población única: se excluyen solo los tickets «cancelado» y duplicados. Los tickets con pausa por causa del cliente siguen siendo elegibles: entran siempre al denominador y solo entran al numerador si su tiempo neto (tiempo abierto − tiempo pausado) ≤ objetivo SLA. Caso: objetivo 8 h, abierto 10 h con 3 h pausadas → neto 7 h, cumple (numerador y denominador). Caso: abierto 13 h con 3 h pausadas → neto 10 h > 8 h, solo denominador. Caso: ticket cancelado → fuera de ambos. |

### KPI-02 — Disponibilidad de planta

| Campo | Definición |
| --- | --- |
| Tipo | Ratio |
| Fórmula | `KPI-02 = (horas_programadas − horas_parada_no_planificada) / horas_programadas × 100` |
| Numerador | Horas programadas menos horas de parada no planificada |
| Denominador | Horas programadas de operación en el mes (sección 2) |
| Unidad | % |
| Granularidad | Planta-día, consolidado a contrato-mes |
| Periodo | Mes calendario |
| Fuente | Registro de estados de equipo y paradas (S2) |
| Ponderación | Por horas programadas (denominador) |
| Excepción | Paradas planificadas, fuerza mayor documentada y paradas por indicación del cliente no restan disponibilidad. |

### KPI-03 — Tiempo medio de resolución (MTTR)

| Campo | Definición |
| --- | --- |
| Tipo | Promedio (no ratio) |
| Fórmula | `KPI-03 = Σ horas_resolución_neta / n_incidentes_resueltos` |
| Numerador | Suma de horas netas de resolución de incidentes cerrados |
| Denominador | Número de incidentes cerrados |
| Unidad | horas |
| Granularidad | Contrato-mes |
| Periodo | Mes calendario, por fecha de cierre |
| Fuente | Registro de tickets de operación (S1) |
| Ponderación | Media ponderada por número de incidentes al agregar a portafolio |
| Excepción | Se excluyen incidentes con tiempo neto ≤ 0 (error de captura, enviados a revisión de calidad de datos) y los de prioridad «consulta». |

### KPI-04 — Cumplimiento de mantenimiento preventivo

| Campo | Definición |
| --- | --- |
| Tipo | Ratio |
| Fórmula | `KPI-04 = OT_preventivas_ejecutadas_en_ventana / OT_preventivas_programadas × 100` |
| Numerador | Órdenes de trabajo preventivas ejecutadas dentro de su ventana (± tolerancia fijada por contrato) |
| Denominador | Órdenes de trabajo preventivas programadas con vencimiento en el mes |
| Unidad | % |
| Granularidad | Contrato-mes |
| Periodo | Mes calendario, por fecha de vencimiento de la OT |
| Fuente | Sistema de órdenes de trabajo (S3) |
| Ponderación | Por número de OT programadas |
| Excepción | OT reprogramadas por el cliente con evidencia se mueven al mes nuevo; OT sin equipo asociado se excluyen y se registran como defecto de datos. |

### KPI-05 — Antigüedad del backlog de órdenes vencidas

| Campo | Definición |
| --- | --- |
| Tipo | Ratio |
| Fórmula | `KPI-05 = OT_abiertas_vencidas_más_de_30_días / OT_abiertas_totales × 100` |
| Numerador | OT abiertas al cierre de mes con más de 30 días de vencimiento |
| Denominador | OT abiertas al cierre de mes |
| Unidad | % (menor es mejor) |
| Granularidad | Contrato-mes (foto al último día) |
| Periodo | Corte al cierre del mes |
| Fuente | Sistema de órdenes de trabajo (S3) |
| Ponderación | Por OT abiertas |
| Excepción | OT en espera de repuesto con pedido confirmado se excluyen del numerador hasta 60 días. |

### KPI-06 — Puntualidad del informe mensual

| Campo | Definición |
| --- | --- |
| Tipo | Ratio |
| Fórmula | `KPI-06 = informes_entregados_en_plazo / informes_exigibles × 100` |
| Numerador | Informes exigibles entregados dentro del plazo (sección 3.1) |
| Denominador | Informes exigibles en el periodo (1 por contrato-mes más los adicionales pactados), sin los aplazados |
| Unidad | % |
| Granularidad | Contrato-mes; agregado a portafolio |
| Periodo | Mes calendario |
| Fuente | Registro de entregables (S4) |
| Ponderación | Siempre por informes exigibles (denominador): Σ numeradores / Σ denominadores. No se usa el peso contractual. |
| Excepción | Un informe aplazado por escrito por el cliente se excluye del numerador y del denominador, aunque se entregue después; así numerador ≤ denominador y el resultado nunca supera 100 %. Caso: 7 exigibles, 1 aplazado, 3 en plazo → 3 / 6 = 50,0 %. Si todos están aplazados, denominador 0 → `N/A`. |

### KPI-07 — Exactitud de facturación

| Campo | Definición |
| --- | --- |
| Tipo | Ratio |
| Fórmula | `KPI-07 = facturas_sin_ajuste / facturas_emitidas × 100` |
| Numerador | Facturas emitidas en el mes que no requirieron nota de corrección en los 60 días siguientes |
| Denominador | Facturas emitidas en el mes |
| Unidad | % |
| Granularidad | Contrato-mes |
| Periodo | Mes de emisión, con ventana de observación de 60 días (el KPI se consolida con retraso) |
| Fuente | Registro de facturación (S5) |
| Ponderación | Por número de facturas emitidas |
| Excepción | Ajustes por cambios de tarifa pactados posteriormente no cuentan como error. Mientras la ventana siga abierta el valor se marca `PROVISIONAL`. |

### KPI-08 — Plazo de cierre de facturación

| Campo | Definición |
| --- | --- |
| Tipo | Promedio (no ratio) |
| Fórmula | `KPI-08 = Σ días_(emisión − cierre_de_periodo) / n_facturas` |
| Numerador | Suma de días laborables entre el cierre del periodo y la emisión de cada factura |
| Denominador | Número de facturas emitidas |
| Unidad | días laborables |
| Granularidad | Contrato-mes |
| Periodo | Mes de emisión |
| Fuente | Registro de facturación (S5) |
| Ponderación | Media ponderada por número de facturas |
| Excepción | Facturas bloqueadas por falta de datos del cliente se excluyen y se cuentan aparte (`facturas_bloqueadas`). |

### KPI-09 — Cobertura de controles de calidad dentro de rango

| Campo | Definición |
| --- | --- |
| Tipo | Ratio |
| Fórmula | `KPI-09 = muestras_dentro_de_rango / muestras_analizadas × 100` |
| Numerador | Muestras de control cuyo resultado queda dentro del rango sintético definido en el parámetro del contrato |
| Denominador | Muestras de control analizadas en el mes |
| Unidad | % |
| Granularidad | Planta-día, consolidado a contrato-mes |
| Periodo | Mes calendario, por fecha de toma de muestra |
| Fuente | Registro de resultados de control (S6) |
| Ponderación | Por número de muestras analizadas |
| Excepción | Muestras invalidadas por error de laboratorio documentado se excluyen. Los rangos son parámetros ficticios, nunca límites reales. |

### KPI-10 — Cobertura de automatización del proceso

| Campo | Definición |
| --- | --- |
| Tipo | Ratio (KPI del propio proyecto BPA) |
| Fórmula | `KPI-10 = pasos_automatizados / pasos_totales_del_proceso × 100` |
| Numerador | Pasos del proceso AS-IS ejecutados sin intervención manual en el TO-BE |
| Denominador | Pasos totales del proceso en el mapa |
| Unidad | % |
| Granularidad | Proceso (reporte mensual, facturación) |
| Periodo | Por versión del mapa de proceso |
| Fuente | Mapa de proceso AS-IS/TO-BE del proyecto (S7) |
| Ponderación | Por pasos; ponderación opcional por tiempo manual estimado si está declarado |
| Excepción | Pasos de aprobación humana obligatoria (control) se cuentan como no automatizables y salen del denominador. |

### KPI-C — Índice compuesto de desempeño contractual (opcional)

| Campo | Definición |
| --- | --- |
| Tipo | Índice ponderado |
| Fórmula | `KPI-C = Σ_c∈E (w_c × S_c) / Σ_c∈E w_c`, con `S_c = Σ_k∈D_c (v_k × KPI_k) / Σ_k∈D_c v_k` y pesos base `v` = 0,35 (KPI-01), 0,25 (KPI-02), 0,20 (KPI-04), 0,10 (KPI-06), 0,10 (KPI-07) |
| Numerador | Suma de puntuaciones `S_c` ponderadas por `w_c` (sección 2) sobre los contratos incluidos `E` |
| Denominador | Σ w_c de los contratos incluidos `E` (pesos efectivos; vale 1,00 solo si no se excluye ninguno) |
| Unidad | puntos 0–100 |
| Granularidad | Portafolio-mes |
| Periodo | Mes calendario |
| Fuente | Derivado de KPI-01, 02, 04, 06 y 07 |
| Ponderación | Los pesos internos 0,35/0,25/0,20/0,10/0,10 son supuestos del demo; suman 1,00 |
| Excepción | `D_c` = componentes de C no `N/A`; si faltan algunos, sus pesos `v` se renormalizan entre los restantes y se marca `REDISTRIBUIDO`. Si todos los componentes de un contrato son `N/A`, `S_c` es `N/A` y el contrato sale de `E`. Los contratos `PARCIAL` también salen de `E`. Si `E` queda vacío, `KPI-C` = `N/A`. Estado `PROVISIONAL`: si algún componente incluido es `PROVISIONAL` (KPI-07 con ventana abierta), `KPI-C` es `PROVISIONAL`. Caso: C-01 `PARCIAL`, los demás S_c = 100 → (0,80 × 100) / 0,80 = 100 (no 80). Caso: solo KPI-07 de C-02 `N/A`, resto 100 → S_c = 100 con `REDISTRIBUIDO`. |

## 6. Fuentes lógicas de datos

| ID | Fuente | Contenido | Origen en el demo |
| --- | --- | --- | --- |
| S1 | Registro de tickets de operación | Ticket, apertura, cierre, pausas, estado | Generador sintético |
| S2 | Registro de estados de equipo | Horas de operación y paradas | Generador sintético |
| S3 | Sistema de órdenes de trabajo | OT, tipo, vencimiento, ejecución | Generador sintético |
| S4 | Registro de entregables | Informes, fecha de entrega, plazo | Generador sintético |
| S5 | Registro de facturación | Facturas, emisión, notas de corrección | Generador sintético |
| S6 | Registro de resultados de control | Muestras, resultado, rango | Generador sintético |
| S7 | Mapa de proceso AS-IS/TO-BE | Pasos y su grado de automatización | Documentación del proyecto |

## 7. Reglas de excepción transversales

1. **Defecto de datos:** un registro con campos obligatorios vacíos o incoherentes (fechas
   invertidas, valores negativos) se aparta, se cuenta en `registros_rechazados` y no entra
   en numerador ni denominador.
2. **Cambio de definición:** cualquier cambio de fórmula incrementa la versión del diccionario
   y recalcula el histórico del demo; no se comparan periodos con versiones distintas.
3. **Valores atípicos:** no se eliminan; se marcan y se reportan con y sin el valor atípico.
4. **Periodos incompletos:** un contrato con menos del 50 % del periodo observado se marca
   `PARCIAL` y se excluye del agregado de portafolio.
5. **Redondeo:** solo al presentar; los cálculos intermedios conservan precisión completa.

## 8. Trazabilidad y reglas de uso

| Regla | Fuente / justificación |
| --- | --- |
| Datos 100 % sintéticos, sin nombres reales | `docs/PRIVACY.md` (decisión de privacidad del Board) |
| Ratios agregados como Σ numeradores / Σ denominadores | Criterio de calidad del entregable: «ponderar ratios» |
| Cada KPI con fórmula, numerador, denominador, unidad, granularidad, periodo, fuente y excepción | Descripción de la tarea FRO-22 |
| Contenido marcado como simulación | Regla común: distinguir histórico, reconstrucción, simulación y prototipo |
| Pesos del índice compuesto y rangos de calidad | Supuestos ficticios del demo, sin respaldo en datos reales |

## 9. Limitaciones

- Es un diccionario de definiciones: no incluye datos ni resultados medidos.
- Los umbrales, pesos y plazos son supuestos de demostración; no deben usarse como referencia
  de ningún contrato o regulación real.
- Aún no ha pasado la nueva revisión QA (QG-01…QG-06) tras la corrección v0.2.
- La verificación de términos privados requiere la lista privada configurada por un
  responsable autorizado; este documento no la contiene ni la publica.

## 10. Registro de cambios y medidas preventivas

| Defecto QA | Corrección v0.2 | Medida preventiva |
| --- | --- | --- |
| D1 · KPI-06 con peso contractual | Ponderación por denominador y ejemplo 1/7 frente a 20 % | Toda ficha de ratio debe declarar `Σ num / Σ den`; revisar que ninguna ficha contradiga la sección 4 |
| D2 · Población ambigua en KPI-01 y KPI-06 | Población única y casos con resultado esperado | Cada regla de excepción lleva un caso con resultado esperado y comprueba numerador ≤ denominador |
| D3 · KPI-C sin tratar exclusiones y estados | Pesos efectivos, renormalización, `N/A` y `PROVISIONAL` con ejemplos | Todo índice compuesto define denominador efectivo, ausencia total y propagación de estados |
| D4 · Parámetros sin declarar | Sección 3.1 y regla `CONFIG_FALTANTE`; v0.3 unifica KPI-09 (`NO_APLICA` frente a `CONFIG_FALTANTE`) y aclara numerador de KPI-01 | Cada parámetro citado en una ficha debe aparecer en la sección 3.1 |
