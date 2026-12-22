# Guía de desarrollo

Versión en inglés: [README.md](README.md).

Esta guía explica cómo trabajar en este repositorio: prepararlo, ejecutar los checks que ejecuta el CI, seguir las reglas de ramas y pull requests, entender `projects.yaml` y añadir contenido a un proyecto. Todos los comandos se ejecutaron desde un clon limpio de `main` el 2026-12-14 con Python 3.13 (el CI usa 3.12), y los conteos indicados son los que se obtuvieron.

Es una guía práctica. Las reglas de fondo están en [docs/conventions.md](../conventions.md), [docs/registry.md](../registry.md) y [docs/demo-contract.md](../demo-contract.md), documentos escritos en inglés; esta guía los enlaza en lugar de repetirlos.

## 1. Requisitos

| Herramienta | Para qué | Notas |
|---|---|---|
| Git | todo | |
| Python 3.12 o superior | escáneres del CI, validador del registro, tests de proyectos, lint y tipos | El CI usa 3.12. Los scripts del CI solo usan la biblioteca estándar; el código de los proyectos necesita 3.10 o superior. |
| Node.js con `npx` | lint de Markdown | El CI ejecuta `markdownlint-cli2` 0.17.2 mediante `npx`. |
| `pip` y `venv` | tests de proyectos y herramientas de calidad | Cada proyecto fija sus dependencias en su `requirements.txt`; `requirements-dev.txt` fija `ruff`, `mypy` y `pytest-cov`. |

## 2. Clonar

```bash
git clone https://github.com/PazReumante/Engineering-Business-Transformation-Portfolio.git
cd Engineering-Business-Transformation-Portfolio
```

## 3. Instalar

Las herramientas de CI del repositorio (`scripts/`, `tests/`) no necesitan instalación: usan la biblioteca estándar de Python.

Cada proyecto declara sus propias dependencias; SCADA es el único que necesita algo más que `pytest`. Usa un solo entorno virtual para todo (`.venv/` está ignorado por Git):

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
for p in 0*/; do .venv/bin/pip install -r "$p/requirements.txt"; done
```

## 4. Ejecutar los checks del CI en local

El CI (`.github/workflows/ci.yml`) tiene nueve jobs; `docs-impact` solo corre en pull requests. Otros dos workflows corren por su cuenta: CodeQL (`codeql.yml`) y OpenSSF Scorecard (`scorecard.yml`), cuyos resultados aparecen en la pestaña Security del repositorio. Ejecuta los comandos de abajo antes de abrir un pull request, desde la raíz del repositorio.

| Job del CI | Comando | Resultado esperado |
|---|---|---|
| `tests` | `python3 -m unittest discover -s tests/ci` | `Ran 37 tests` ... `OK` |
| `registry` (tests) | `python3 -m unittest discover -s tests/registry` | `Ran 43 tests` ... `OK` |
| `registry` (validación) | `python3 scripts/registry/validate_projects.py` | `projects.yaml: OK (5 projects)`, código 0 |
| `secrets-scan` | `python3 scripts/ci/scan_secrets.py` | `secret scan: 0 finding(s)`, código 0 |
| `secrets-scan` (historial) | `python3 scripts/ci/scan_secrets.py --history` | `secret history scan (--all): N commit(s), 0 finding(s)`, código 0. Necesita el historial completo: en un clon superficial ejecuta antes `git fetch --unshallow` |
| `forbidden-terms` | `python3 scripts/ci/scan_forbidden.py` | `forbidden-terms scan: 0 finding(s)`, código 0 |
| `structure` | `python3 scripts/ci/check_structure.py` | `structure: OK`, código 0 |
| `lint` | `npx --yes markdownlint-cli2@0.17.2` | `Summary: 0 error(s)` |
| `lint` (Python) | `ruff check .` (reglas en `ruff.toml`) | `All checks passed!` |
| `links` | `python3 scripts/ci/check_links.py` | `link check: 0 finding(s)`, código 0. Solo enlaces internos y anclas; los enlaces externos no se comprueban |
| `projects-tests` (tipos) | `mypy --ignore-missing-imports src`, dentro de la carpeta de cada proyecto | `Success: no issues found` en los cinco proyectos |
| `projects-tests` (tests) | `python -m pytest -q tests --cov=src --cov-branch --cov-fail-under=90`, dentro de la carpeta de cada proyecto | todos los tests pasan y la cobertura de ramas es de 90 % o más en los cinco proyectos |

Notas:

- `scan_forbidden.py` muestra una advertencia de que `FORBIDDEN_TERMS_PRIVATE` no está definido. Es normal en local: la lista privada de términos es un secreto del CI ([.github/CI-README.md](../../.github/CI-README.md)). En local solo se revisa la lista pública, así que un resultado verde local no demuestra que pase la lista privada.
- Los escáneres y el check de estructura leen `git ls-files`, así que solo ven archivos rastreados. Ejecuta `git add` sobre los archivos nuevos antes de correrlos. La excepción es `scan_secrets.py --history`, que lee el historial confirmado: los cambios sin commit no están en él.
- Un código de salida distinto de cero indica hallazgos. Cada hallazgo se imprime con el ID de su regla.

### Tests de proyectos

El CI ejecuta los tests de todos los proyectos en cada pull request. Para correrlos tú, usa `pytest` desde la carpeta del proyecto; `unittest discover` no encuentra los tests de SCADA.

```bash
for p in 0*/; do (cd "$p" && ../.venv/bin/python -m pytest -q tests); done
```

| Proyecto | Tests al 2026-12-14 | Cobertura de ramas |
|---|---|---|
| DEG | 23 | 98 % |
| SCADA | 77 | 92 % |
| RE | 67 | 96 % |
| BPA | 21 | 94 % |
| AI | 5 | 96 % |

La suite de SCADA tarda alrededor de un minuto y medio; las demás, unos segundos.

## 5. Ramas y pull requests

- Parte siempre de un `origin/main` actualizado, nunca de la rama de otra tarea:

  ```bash
  git fetch origin
  git checkout -b <id-tarea>/<descripcion-corta-en-kebab> origin/main
  ```

- Nombre de rama: `<id-tarea>/<descripcion-corta-en-kebab>`, con el ID de la tarea en minúsculas (por ejemplo `fro-26/doc-01-public-docs`). Ver [conventions §3.1](../conventions.md).
- Los commits siguen Conventional Commits, `tipo(ámbito): resumen`, con el ID de la tarea en el resumen o en el cuerpo.
- Una tarea, una rama, un pull request. No mezcles tareas.
- Antes de abrir el pull request, fusiona o rebasa `origin/main` en tu rama y ejecuta todos los checks de la sección 4.
- Rellena la descripción del pull request: qué cambia, cómo verificar (comandos exactos), impacto para el usuario, impacto para desarrollo y documentación actualizada (o «Documentación: no aplica» con el motivo).
- Cada pull request actualiza en el mismo cambio la documentación que afecta: el README del proyecto, esta guía o el [manual de usuario](../user-manual/README.es.md), en inglés y español.
- El propietario del repositorio revisa, aprueba y fusiona los pull requests. Nadie fusiona en `main` ni publica sin esa aprobación.

## 6. Cómo funciona `projects.yaml`

`projects.yaml`, en la raíz, es la única fuente de verdad de los cinco proyectos del portafolio: `DEG`, `SCADA`, `RE`, `BPA` y `AI`. Otros documentos y futuras demos lo leen en lugar de mantener sus propias listas. Las reglas completas, con la prueba que cubre cada una, están en [docs/registry.md](../registry.md). En resumen:

- Hay exactamente cinco entradas. Añadir o quitar una hace fallar la validación.
- Todos los campos están presentes en todas las entradas. Un valor no verificado es un `null` explícito (o `[]` en listas). No se rellena nada para parecer completo.
- Cuatro estados independientes: `project_status`, `demo_status`, `publication_status`, `quality_gate_status` (más `test_status`).
- Las referencias son `null` hasta que existen: `demo_url` solo cuando `demo_status` es `live`, `case_url` solo cuando `publication_status` es `published`, y ambas exigen `quality_gate_status: pass`.
- `repo_path` debe ser igual al `slug` del proyecto y contener un `README.md`; `docs_path` y `results_evidence_path` deben existir dentro de esa carpeta.
- `results` solo se permite junto con `results_evidence_path`.
- El archivo usa un subconjunto restringido de YAML: sin comentarios en línea, sin anclas, sin estilo de flujo salvo `[]`; las cadenas con caracteres especiales, las fechas y las versiones van entre comillas dobles.

El validador es `scripts/registry/validate_projects.py`:

```bash
python3 scripts/registry/validate_projects.py            # valida ./projects.yaml
python3 scripts/registry/validate_projects.py ruta.yaml  # valida otro archivo
```

Código 0: válido. Código 1: errores de esquema (uno por línea). Código 2: el archivo no se pudo interpretar. Los valores de `title_en`, `industry`, `focus` y `project_status` deben coincidir con el inventario oficial incrustado en el validador; cambiarlo requiere la aprobación de la propietaria del repositorio.

Cuando cambies el estado de un proyecto o añadas su primer artefacto real, actualiza su entrada de `projects.yaml` en el mismo pull request y vuelve a ejecutar el validador.

## 7. Añadir contenido a un proyecto

Sigue [docs/conventions.md](../conventions.md); los pasos son:

1. Busca el `slug` del proyecto en `projects.yaml`.
2. Copia `docs/templates/project/` a `<slug>/` en la raíz del repositorio. Deja fuera `assets/` hasta que el proyecto tenga su primera figura.
3. Sustituye cada marcador `{{...}}` y elimina cada comentario `<!-- TEMPLATE: ... -->`. Un archivo que aún contiene `{{` no está listo para revisión.
4. Añade `src/`, `demo/`, `data/`, `tests/`, `.env.example` y el manifiesto de dependencias solo cuando haya contenido real. Las carpetas se crean junto con su primer archivo real, nunca por adelantado.
5. Fija `repo_path` en `projects.yaml` con el slug.
6. Ejecuta los checks de la sección 4 y abre un pull request.

Reglas que el CI aplica y los revisores comprueban:

- Sin carpetas vacías ni archivos marcador (`.gitkeep`, `.keep`): regla S1 de `check_structure.py`.
- Cada carpeta de proyecto tiene `README.md` (regla S2); la plantilla conserva sus archivos obligatorios (regla S3).
- Sin archivos de Office (`.xlsx`, `.docx`, `.pptx`, `.pdf` y similares), salvo la única excepción listada en [.github/CI-README.md](../../.github/CI-README.md).
- Sin secretos y sin nombres de empresas, lugares o terceros.
- Los datos son reales: un conjunto de datos público con su fuente y licencia, o mi propio trabajo sin nombres, con fuente, licencia y cada transformación en `data/README.md`. Ningún dato se inventa ni se genera.
- Una demo debe cumplir todos los requisitos aplicables del [contrato de demos](../demo-contract.md) antes de que su `demo_status` pase a `in_review` o `live`.
- Indica qué es cada trabajo: trabajo original, reconstrucción con datos públicos o mejora de hoy. No afirmes resultados sin evidencia.

## 8. Dónde está cada cosa

| Ruta | Contenido |
|---|---|
| `projects.yaml` | Registro de proyectos |
| `docs/` | Convenciones, registro, contrato de demos, privacidad, ADR, plantilla de proyecto y estas guías |
| `scripts/ci/`, `scripts/registry/` | Escáneres de CI, check de estructura, validador del registro |
| `tests/ci/`, `tests/registry/` | Tests unitarios de esos scripts |
| `.github/` | Workflow de CI, reglas de los escáneres, notas del CI |
| `01-…` a `05-…` | Una carpeta por proyecto |
