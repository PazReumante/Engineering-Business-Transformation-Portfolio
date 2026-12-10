# ADR-002: Pyodide para demos estáticas — medición de carga y criterio

Estado: Aceptado (2026-12-10), sujeto a la fusión de este PR por Paz. Sustituye a la decisión provisional del PR #5.
Tarea: FRO-8 (P02-006)
Revisión técnica previa: Software Architect (comentario en FRO-8, 2026-12-10).

## Contexto

Las demos son estáticas y se ejecutan en el navegador; Pyodide permitiría correr Python sin enviar datos de visitantes a terceros. Hay que medir el coste de carga antes de comprometerse.

## Alternativas

| Alternativa | Coste | Decisión |
|---|---|---|
| TS/JS puro | Sin runtime extra; hay que reescribir la lógica Python en TS | Se mantiene como alternativa obligatoria cuando una demo no cumpla el criterio |
| Resultados precalculados (estático, sin runtime) | Peso mínimo; la demo no recalcula con entradas del visitante | Válida para demos que solo muestran resultados fijos |
| Pyodide | ≈5,8 MB transferidos en frío (medido), un runtime completo | Se adopta bajo el criterio de abajo |
| Runtime Python reducido (MicroPython/PyScript-lite) | Menor peso, pero compatibilidad de librerías y pruebas no evaluadas en este spike | No evaluado; queda como opción futura, sin medición |
| Backend en servidor | Excluido: las demos son estáticas y no hay gasto aprobado; además implicaría enviar datos de visitantes a un servidor | Descartada |

## Entorno de medición

- Navegador: Microsoft Edge 158.0.4370.61 (Chromium), headless, vía puppeteer-core.
- Pyodide 0.27.7, ficheros descargados de jsDelivr una vez y **servidos desde el mismo origen** (`127.0.0.1`), con gzip (nivel 9) salvo `python_stdlib.zip`, y `Cache-Control: public, max-age=31536000, immutable`.
- macOS (darwin arm64), Node v24.22.3, equipo de desarrollo sin throttling de CPU.
- Throttling de red por CDP (`Network.emulateNetworkConditions`), que limita ancho de banda y latencia de los bytes en el cable. Perfiles:
  - sin throttling;
  - 4G rápida: 9 Mbps bajada, 1,5 Mbps subida, 170 ms de latencia;
  - 4G lenta: 1,6 Mbps bajada, 0,75 Mbps subida, 150 ms de latencia.
- Caché fría = contexto de navegador nuevo; caché caliente = segunda carga en el mismo contexto. n = 3 por perfil y condición; se informa la mediana.
- Métrica «Python listo»: desde el inicio de `loadPyodide()` hasta que resuelve la promesa y un `runPython('sum(range(10))')` termina sin error (`pyodide.js` ya cargado: 6,2 KB transferidos, despreciable).
- Peso transferido: `encodedDataLength` de cada respuesta (bytes en el cable), con su `Content-Encoding`.
- Datos brutos: `docs/adr/evidence/ADR-002-browser-measurement.json`. Script: `scripts/bench-pyodide/`.

## Resultados (navegador real)

| Perfil | Python listo, caché fría (mediana; muestras) | Python listo, caché caliente (mediana) | Transferido en frío |
|---|---|---|---|
| Sin throttling | 1,36 s (1,46; 1,36; 1,35) | 0,58 s | 5,77 MB |
| 4G rápida | 5,86 s (5,86; 5,83; 5,87) | 0,60 s | 5,77 MB |
| 4G lenta | 29,5 s (29,5; 29,5; 29,5) | 0,58 s | 5,77 MB |

Memoria (sin paquetes extra): heap de JS ≈17–18 MB y memoria WASM ≈21 MB tras `Python listo`.

Peso transferido por fichero (medido, 1.ª carga en frío):

| Recurso | Cable | Encoding |
|---|---|---|
| pyodide.asm.wasm | 3,14 MB | gzip |
| python_stdlib.zip | 2,36 MB | ninguno (ya es zip) |
| pyodide.asm.js | 0,24 MB | gzip |
| pyodide-lock.json | 26 KB | gzip |
| pyodide.js | 6 KB | gzip |

Las cifras de peso son **medidas** (no estimadas) y dependen de que el host sirva gzip o brotli: sin compresión el wasm pesa 10,1 MB.

Hashes SHA-256 de los ficheros de Pyodide 0.27.7 (`full/`):

| Fichero | SHA-256 |
|---|---|
| pyodide.asm.wasm | `a50dd1843f805a0b7c45b61037ee0d7b26dfe85efe0e18ef95a34ad24e401f5f` |
| python_stdlib.zip | `16611534726e5d8ac2bd8f926410b2dcb8d6f49aa24913463533b457a2115c16` |
| pyodide.asm.js | `6b4c90de5b7172873f04f21884d0e9d2274e305fe32116558fe3e4fbe3618d51` |
| pyodide-lock.json | `9c45b916001a750f4102fc287494f3eab215909c7535c626a20db80fd6333e2c` |
| pyodide.js | `b4cb23a53aba19c221659b9fb40a2f18281d685691dc06647fb0afd0681baf98` |

Medición previa del PR #5 (Node, caché de disco caliente, `loadPyodide()` 0,92–1,16 s): se conserva solo como referencia; no sustituye a la medición en navegador.

## Limitaciones (no se cuentan como PASS)

- Un solo navegador (Edge/Chromium) en un equipo de desarrollo: sin Safari ni Firefox, sin dispositivo móvil y sin throttling de CPU. En un móvil medio, compilar el WASM tardará más que aquí.
- El servidor es local: la latencia real de un host de producción y de su CDN no está medida. El throttling por CDP es una simulación.
- Paquetes científicos (numpy, pandas) no medidos; el criterio solo cubre Pyodide base.
- Con 4G lenta el tiempo hasta Python listo (29,5 s) **supera** el umbral de 10 s.

## Criterio

Adoptar Pyodide solo en demos que lo necesiten, con carga diferida (tras interacción del visitante, con indicador de progreso y mensaje de error) si, en navegador real con **4G rápida** (9 Mbps / 170 ms), el tiempo hasta Python listo en caché fría es ≤ 10 s y el peso transferido ≤ 15 MB sin paquetes adicionales. El umbral de 15 MB es un presupuesto de peso por demo; el valor medido es 5,77 MB, así que deja margen para añadir paquetes pequeños, pero cualquier paquete añadido exige repetir la medición. Si no se cumple, esa demo usa TS/JS o resultados precalculados.

## Decisión

Usar Pyodide diferido bajo el criterio anterior. Resultado frente al criterio: 5,86 s ≤ 10 s y 5,77 MB ≤ 15 MB con 4G rápida: **cumple**. Con 4G lenta **no cumple** el tiempo (29,5 s); por eso la carga es siempre diferida y con indicador de progreso, y las demos cuyo valor no dependa de recalcular usarán resultados precalculados. Que el perfil «4G rápida» sea el de referencia es una elección de este ADR y la valida Paz al fusionarlo.

Los artefactos de Pyodide se **autoalojan en el mismo origen** de la demo, con versión fijada (0.27.7) y los hashes SHA-256 de arriba. Cargar desde jsDelivr u otro CDN expone IP y user-agent del visitante a un tercero y queda prohibido salvo decisión explícita aprobada por Paz.

## Verificación

Procedimiento reproducible (`scripts/bench-pyodide/README.md`): servir los ficheros fijados desde el mismo origen, lanzar el navegador, aplicar cada perfil de red, medir 3 cargas en frío y 3 en caliente por perfil y comparar la mediana frente al criterio. Lo ejecuta el Frontend Engineer al introducir Pyodide en una demo y cada vez que cambie la versión o se añada un paquete; el Software Architect revisa el resultado. Pendiente (no medido aquí): repetir en Firefox/Safari y en un móvil real antes del lanzamiento.

## Consecuencias

- Primera carga ≈5,8 MB en el cable con gzip (≈13,7 MB sin comprimir); visitas posteriores usan caché (≈0,6 s).
- Se debe servir con gzip/brotli y cabeceras de caché largas; sin compresión se pierde el cumplimiento del peso.
- Se debe fijar la versión de Pyodide y comprobar los hashes en la build.
- No se encontró ADR-001 en el repositorio: la numeración queda pendiente de confirmar por el Software Architect.
