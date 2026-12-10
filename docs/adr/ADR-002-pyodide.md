# ADR-002: Pyodide para demos estáticas — medición de carga y criterio

Estado: Propuesto (pendiente de revisión del Software Architect y aprobación de Paz)
Tarea: FRO-8 (P02-006)

## Contexto

Las demos son estáticas y se ejecutan en el navegador; Pyodide permitiría correr Python sin enviar datos de visitantes a terceros. Hay que medir el coste de carga antes de comprometerse.

## Entorno de medición

- Pyodide 0.27.7, CDN jsdelivr (`/pyodide/v0.27.7/full/`).
- macOS 27.2.1, Node v24.22.3, red doméstica (latencia de conexión al CDN ~13 ms).
- Descargas con `curl` (una muestra por archivo). Inicialización con `loadPyodide()` en Node, 3 ejecuciones.

## Resultados

| Recurso | Tamaño | Descarga |
|---|---|---|
| pyodide.asm.wasm | 10,1 MB (3,16 MB gzip) | 1,77 s |
| python_stdlib.zip | 2,36 MB | 1,48 s |
| pyodide.asm.js | 1,26 MB | 1,35 s |
| pyodide-lock.json | 112 KB | 0,05 s |
| pyodide.js | 15 KB | 0,06 s |

Inicialización `loadPyodide()` (Node, caché de disco caliente): 1157 ms, 924 ms, 929 ms.

## Limitaciones (no se cuentan como PASS)

- **No se midió en navegador real** (no había navegador en el entorno): faltan compilación WASM en navegador, tiempo hasta interactivo y memoria.
- Una sola muestra de red por archivo; sin throttling (3G/4G).
- Paquetes científicos (numpy, pandas) no medidos.

## Criterio propuesto

Adoptar Pyodide solo en demos que lo necesiten, cargado de forma diferida (tras interacción del usuario, con indicador de progreso) si, en navegador real con red 4G simulada, el tiempo hasta Python listo es ≤ 10 s y el peso transferido ≤ 15 MB sin paquetes adicionales. Si no se cumple, esa demo usa lógica en TypeScript/JS.

## Decisión

Provisional: usar Pyodide diferido bajo el criterio anterior. Decisión definitiva pendiente de la medición en navegador (acción de seguimiento) y de la revisión del Software Architect.

## Consecuencias

- Coste de ~13,7 MB sin comprimir (≈6,8 MB gzip estimado: wasm 3,16 MB + stdlib 2,36 MB + js 1,26 MB) en la primera carga.
- Se debe fijar la versión de Pyodide y evaluar autoalojamiento para no depender de terceros (privacidad de visitantes).
