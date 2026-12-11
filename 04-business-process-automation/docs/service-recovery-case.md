# BPA-03 — Caso anónimo de recuperación de acceso (AS-IS / TO-BE)

> **Naturaleza:** simulación y reconstrucción **100 % sintética y anónima**. No es un incidente
> demostrado, ni un fraude, ni una prueba de seguridad. No contiene nombre, teléfono, ruta,
> captura ni ningún identificador de entidad alguna. Ver `docs/PRIVACY.md`.

- **Proyecto:** BPA (Business Process Automation)
- **Fase / tarea:** Fase 03 · FRO-35
- **Versión:** 0.1 (autoverificación del autor; pendiente de revisión QA de anonimato)
- **Estado de evidencia:** simulación / prototipo de proceso (ver sección 1)

**English summary.** Anonymous, fully synthetic case of a customer losing access to a digital
service account and recovering it. The document gives an AS-IS customer journey, a TO-BE service
blueprint, a risk matrix, controls and an escalation path. It is a process design exercise: it
does not describe a proven incident, fraud or security test, and it identifies no organisation.
Every figure is an invented example parameter, not a measurement.

## 1. Alcance y etiquetas de evidencia

| Elemento | Etiqueta | Nota |
| --- | --- | --- |
| Situación de partida (una persona pierde acceso a su cuenta de un servicio) | Hipótesis | Escenario genérico plantado por el autor; no se afirma que ocurriera. |
| Pasos AS-IS (sección 3) | Hipótesis / simulación | Modelo plausible de un proceso manual por correo y llamada. No es observación directa. |
| Diseño TO-BE (sección 4) | Prototipo | Propuesta nueva, nunca usada en operación. |
| Cifras de tiempo y volumen | Simulación | Parámetros inventados (sección 7). |
| Observación directa | Ninguna | No se publica ninguna observación directa. |
| Fuente pública | Ninguna citada | Las prácticas genéricas de verificación de identidad no se atribuyen a una fuente concreta en esta versión. |
| Declaración no verificada | Ninguna incorporada | Cualquier relato original privado queda fuera del repositorio público. |

**Fuentes de la tarea.** El documento maestro (§11.4 caso C) y los documentos FIN-RISK-01 de
FRO-14 no estaban disponibles en el repositorio al redactar esta versión. El caso se construyó
solo con el enunciado de la tarea; la trazabilidad a esas fuentes queda **pendiente** y la
verifica el revisor (ver sección 9).

**Fuera de alcance:** identificar a una entidad, atribuir el escenario a un empleo real,
valorar la seguridad de un sistema real, o estimar pérdidas.

## 2. Actores sintéticos

| ID | Rol | Descripción |
| --- | --- | --- |
| A-01 | Persona usuaria | Titular de una cuenta en el «Servicio Ficticio Alfa». |
| A-02 | Agente de primera línea | Atiende solicitudes por canal de contacto. |
| A-03 | Agente de verificación | Revisa la identidad con criterios definidos. |
| A-04 | Responsable de riesgo | Decide sobre casos con señales de alerta. |
| S-01 | Sistema de cuentas | Restablece credenciales y registra eventos. |

## 3. Customer journey AS-IS (manual)

| Paso | Actor | Acción | Punto de dolor / riesgo | Evidencia |
| --- | --- | --- | --- | --- |
| 1 | A-01 | Detecta que no puede entrar y escribe al canal general. | Canal sin formulario; datos incompletos. | Hipótesis |
| 2 | A-02 | Responde pidiendo datos personales por el mismo canal. | Datos sensibles viajan por canal no seguro. | Hipótesis |
| 3 | A-02 | Decide a criterio propio si la persona «parece» la titular. | Verificación subjetiva; sin criterios escritos. | Hipótesis |
| 4 | A-02 | Pide el restablecimiento a S-01 por mensaje interno. | Sin registro estructurado de quién autorizó. | Hipótesis |
| 5 | A-01 | Recibe una credencial temporal por el canal original. | Se envía al mismo canal que pudo estar comprometido. | Hipótesis |
| 6 | A-01 | Entra, cambia la clave; no hay confirmación posterior. | La titular real no se entera si alguien más pidió el cambio. | Hipótesis |

**Problemas agregados (hipótesis):** tiempos de resolución variables, criterios no auditables,
ausencia de escalamiento y de rastro de decisión.

## 4. Service blueprint TO-BE (prototipo)

Líneas: **evidencia visible** (lo que ve la persona), **acción de la persona**, **acción de
primera línea (visible)**, **acción interna (invisible)** y **soporte (sistemas)**.

| Etapa | Acción de la persona | Primera línea (visible) | Interna (invisible) | Soporte | Control |
| --- | --- | --- | --- | --- | --- |
| 1. Solicitud | Abre el formulario guiado de recuperación. | Confirma recepción con un número de caso. | Crea el caso con estado `recibido`. | Formulario, registro de casos | C-01 |
| 2. Verificación | Aporta dos factores definidos de antemano. | Indica qué falta, sin revelar qué dato es correcto. | Aplica la lista de criterios y puntúa el caso. | Reglas de verificación | C-02, C-03 |
| 3. Decisión | Espera. | Informa del plazo objetivo. | Aprueba, rechaza o escala según la puntuación. | Matriz de decisión | C-04 |
| 4. Restablecimiento | Usa un enlace de un solo uso. | No ve ni maneja la credencial. | S-01 emite el enlace de un solo uso con caducidad. | Sistema de cuentas | C-05 |
| 5. Notificación | Recibe aviso por el canal registrado anteriormente. | — | Avisa por el contacto previo al cambio. | Mensajería | C-06 |
| 6. Cierre y aprendizaje | Puede valorar la atención. | Cierra el caso con motivo codificado. | Registra tiempos y motivo para revisión. | Registro de casos | C-07 |

### 4.1 Máquina de estados del caso

`recibido → en_verificacion → aprobado → restablecido → cerrado`;
`en_verificacion → rechazado → cerrado`; `en_verificacion → escalado → aprobado | rechazado`.
Todo cambio de estado registra actor, fecha-hora (sintética en el demo) y motivo. Transiciones
no listadas están prohibidas.

## 5. Matriz de riesgos

Escala sintética: probabilidad (P) e impacto (I) de 1 a 3; severidad = P × I. Valores
**ilustrativos**, no medidos.

| ID | Riesgo (hipótesis) | P | I | Sev. | Control | Residual |
| --- | --- | --- | --- | --- | --- | --- |
| R-01 | Suplantación de la persona titular al pedir recuperación. | 2 | 3 | 6 | C-02, C-03, C-06 | Media |
| R-02 | Datos personales expuestos en canal no seguro. | 3 | 2 | 6 | C-01 | Baja |
| R-03 | Decisión subjetiva e inconsistente de la primera línea. | 3 | 2 | 6 | C-03, C-04 | Baja |
| R-04 | Credencial temporal interceptada. | 2 | 3 | 6 | C-05 | Baja |
| R-05 | Abuso interno: restablecimiento sin autorización. | 1 | 3 | 3 | C-04, C-07 | Baja |
| R-06 | Cierre sin rastro, imposible de auditar. | 2 | 2 | 4 | C-07 | Baja |
| R-07 | Persona legítima rechazada y sin vía de apelación. | 2 | 2 | 4 | C-08 | Baja |

## 6. Controles

| ID | Control | Tipo | Responsable | Frecuencia | Indicador de ejecución |
| --- | --- | --- | --- | --- | --- |
| C-01 | Canal único con formulario; no se piden datos por correo libre. | Preventivo | A-02 | Cada caso | % de casos creados por formulario |
| C-02 | Verificación con dos factores definidos de antemano. | Preventivo | A-03 | Cada caso | % de casos con 2 factores verificados |
| C-03 | Lista de criterios escrita y puntuación objetiva. | Preventivo | A-03 | Cada caso | % de casos con puntuación registrada |
| C-04 | Aprobación por una persona distinta de quien recibió la solicitud (cuatro ojos) en casos de severidad alta. | Preventivo | A-04 | Cada caso alto | % de casos altos con segunda firma |
| C-05 | Enlace de un solo uso con caducidad corta. | Preventivo | S-01 | Cada caso | % de enlaces usados una sola vez |
| C-06 | Aviso al contacto previo al cambio. | Detectivo | S-01 | Cada caso | % de casos con aviso enviado |
| C-07 | Registro inmutable de estados y motivos; revisión por muestreo. | Detectivo | A-04 | Mensual | Muestra revisada / muestra definida |
| C-08 | Vía de apelación con revisión humana. | Correctivo | A-04 | Cada rechazo | % de rechazos con opción de apelar |

## 7. Parámetros sintéticos y KPI de ejemplo

Todos los valores son **parámetros inventados** para ilustrar cómo se calcularían los
indicadores; no son resultados de nadie.

| KPI | Fórmula | Unidad | Granularidad | Ejemplo sintético |
| --- | --- | --- | --- | --- |
| Tiempo medio de resolución | suma(horas de resolución) / nº de casos cerrados | horas | mensual, por tipo de caso | AS-IS asumido 30 h; TO-BE objetivo 8 h (supuestos) |
| Tasa de escalamiento | casos escalados / casos recibidos | % | mensual | objetivo 10 % (supuesto) |
| Tasa de casos con control completo | casos con C-01…C-06 ejecutados / casos cerrados | % | mensual | objetivo 100 % |

Los ratios se agregan como suma de numeradores sobre suma de denominadores, igual que en el
[diccionario de KPI](kpi-dictionary.md). Las cifras AS-IS y TO-BE son supuestos de diseño, no
una mejora medida.

## 8. Escalamiento

| Nivel | Disparador | Quién | Plazo objetivo (sintético) |
| --- | --- | --- | --- |
| N1 | Caso con puntuación completa y sin alertas. | A-03 | 8 h |
| N2 | Puntuación parcial, o intentos repetidos. | A-04 | 4 h tras escalar |
| N3 | Señal de posible suplantación o abuso interno. | A-04 + responsable de seguridad del servicio | Inmediato; se congela la cuenta |

Un escalamiento nunca se interpreta como acusación; es una decisión de proceso con motivo
codificado.

## 9. Verificación de anonimato (autoverificación)

La revisión de anonimato por QA es obligatoria. Comprobaciones del autor, **no** un dictamen:

```bash
python3 scripts/ci/scan_forbidden.py
python3 scripts/ci/scan_secrets.py
python3 scripts/ci/check_structure.py
grep -n -i -E '[0-9]{3}[ -]?[0-9]{3}[ -]?[0-9]{3,4}|https?://|/Users/|@' 04-business-process-automation/docs/service-recovery-case.md
```

Limitación: el escáner no conoce los nombres privados (secreto `FORBIDDEN_TERMS_PRIVATE`); el
revisor debe contrastarlos.

## 10. Pendientes

1. Trazar el caso al documento maestro §11.4 caso C y a FRO-14 cuando estén disponibles.
2. Confirmar si se publica una versión completa en inglés (hoy solo hay resumen EN).
