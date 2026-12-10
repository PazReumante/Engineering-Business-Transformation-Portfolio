# bench-pyodide

Reproduce la medición de ADR-002 (Pyodide autoalojado, navegador real, caché fría/caliente, 3 perfiles de red).

```sh
mkdir -p /tmp/pyodide && cd /tmp/pyodide
for f in pyodide.asm.wasm python_stdlib.zip pyodide.asm.js pyodide-lock.json pyodide.js; do
  curl -fLO https://cdn.jsdelivr.net/pyodide/v0.27.7/full/$f; done
shasum -a 256 *            # comparar con los hashes del ADR
cd <directorio-de-trabajo-fuera-del-repo> && npm i puppeteer-core
BROWSER_PATH="/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge" \
  node <repo>/scripts/bench-pyodide/bench.mjs /tmp/pyodide > resultado.json
```

El script sirve los ficheros desde `127.0.0.1` (mismo origen, gzip salvo `.zip`) y no contacta con terceros.
