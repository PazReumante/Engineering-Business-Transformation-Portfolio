# AI-01 — Evidencia académica: Asteroid Prediction (MOID)

> Etiqueta de evidencia: **trabajo original** (proyecto grupal; aquí se describen su repositorio y su README).
> No se reproduce ni se reentrena nada aquí. No se citan métricas: no se verificaron.

## 1. Qué es

Proyecto grupal de ciencia de datos realizado en el bootcamp de 4Geeks Academy (2024), en un equipo de varias personas (no se nombra a las demás). Repositorio: <https://github.com/PazReumante/asteroid_prediction> (creado el 2024-06-19, rama `main`).

El repositorio contiene (inspeccionado en el commit `9405e22`): `README.md`, `app.py`, `requirements.txt`, `moid_model.pkl`, CSV limpios (`clean_train.csv`, `clean_test.csv`), el dataset troceado en 5 partes (`Data/`), un cuaderno de EDA (`Project/explore_base.ipynb`) y una muestra (`Project/sampled_dataset.csv`). El README enlaza una aplicación desplegada en un servicio de alojamiento externo; su disponibilidad actual no se ha verificado.

## 2. Corrección MOID (obligatoria)

**El objetivo del proyecto es estimar el MOID (Minimum Orbit Intersection Distance), una variable continua: la distancia mínima entre las órbitas de un asteroide y de la Tierra. No es una probabilidad de colisión.**

- El README del repo está titulado "Orbital Minimum Intersection Distance Analysis MOID" y el artefacto se llama `moid_model.pkl`.
- El README menciona "riesgo de colisión" como motivación del MOID, pero eso es contexto de dominio, no la variable objetivo.
- Un MOID pequeño no implica colisión: no considera la posición temporal de los cuerpos en sus órbitas. En el portfolio no debe describirse como "predicción de colisión" ni "probabilidad de impacto".
- Formulación correcta: **regresión supervisada sobre elementos orbitales para estimar MOID**.

## 3. Licencias (verificación)

| Elemento | Resultado | Fecha | Consecuencia |
|---|---|---|---|
| Repo `PazReumante/asteroid_prediction` | **Sin archivo LICENSE** en la raíz (listado del contenido) ni licencia declarada en los metadatos | 2026-12-10 | Sin licencia = todos los derechos reservados por defecto. **Solo se enlaza; no se copia código, modelo ni datos.** |
| Dataset de origen (README enlaza `gitlab.com/mirsakhawathossain/pha-ml`, `Dataset/dataset.csv`) | El repo GitLab no tiene `LICENSE`/`LICENSE.md` (HTTP 404) y su README solo dice "PHA detection ML project". **El repositorio de origen no declara licencia; por eso solo se enlaza y no se redistribuye.** | 2026-12-10 | **No se redistribuye ni se copia.** Pendiente: identificar la fuente primaria y sus términos antes de cualquier uso. |
| Autoría del código grupal | Colaborativa; la parte individual propia no está delimitada en este documento. | — | No atribuirse el trabajo completo; declarar "proyecto grupal". |

Nota: además, el repo versiona un `moid_model.pkl` (~56 MB). **No se carga** (regla: sin pickles no confiables).

## 4. Qué se hará en AI-01 con esto

- La evidencia académica queda como **enlace** con la etiqueta "proyecto grupal 4Geeks 2024".
- El caso de negocio de IA (AI-02) usa un registro público real de multas de tráfico, con regla de referencia, división por tiempo antes de cualquier ajuste y model/data card; no depende de este dataset.

## 5. Limitaciones y pendientes

- Métricas, calidad del modelo y reproducibilidad del repo grupal: **no evaluadas**.
- Licencia/procedencia del dataset: **pendiente** (acción: Paz o Data & AI Engineer localizan la fuente primaria; si no hay licencia, se mantiene solo el enlace).
- App desplegada: no se enlaza hasta confirmar su dirección pública.
- Sin nombres de compañeros, empleadores, clientes ni terceros en este documento.
