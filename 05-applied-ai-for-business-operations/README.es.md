# IA aplicada a operaciones de negocio

Un modelo se gana un lugar en una operación cuando lo hace mejor que una regla más simple, y la decisión sigue en manos de una persona. Este caso lo pone a prueba en un problema concreto, la priorización de excepciones operativas: reglas escritas como referencia, un modelo entrenado, una evaluación sobre un conjunto de prueba que se usa una sola vez y revisión humana de cada propuesta. Un proyecto académico en grupo (2024) se conserva como evidencia complementaria.

**ID del proyecto:** AI  
**Contribución individual:** integrante de un proyecto académico en grupo (2024); autora de este caso.  
**Naturaleza del trabajo:** histórico (declarado) para la evidencia académica; el caso de negocio (priorización de excepciones) es un prototipo con datos sintéticos. Véanse las [etiquetas de evidencia](#etiquetas-de-evidencia).  
**Estado del proyecto:** continuo.  
**Demo:** no iniciada.  
**Resultados de un vistazo:** [página de resultados](docs/results.es.md) ([EN](docs/results.md))  
**Evidencia principal:** [Evidencia académica: predicción de asteroides (MOID)](docs/academic-evidence.md) (borrador); [model card](docs/model-card.es.md) ([EN](docs/model-card.md)) y [data card](docs/data-card.es.md) ([EN](docs/data-card.md)) del caso sintético de priorización.  
**Versión en inglés:** [README.md](README.md)

## Estado y funcionamiento

Existen dos piezas: la evidencia académica (AI-01) y el caso de priorización de excepciones (AI-02), con un conjunto de datos sintético, reglas de referencia, un modelo, una evaluación y pruebas. Las reglas se mantienen porque el modelo no las supera en el conjunto de prueba; la [página de resultados](docs/results.es.md) muestra la comparación.

```mermaid
flowchart LR
    A[Excepciones sintéticas<br/>6.000 filas] --> B[División 60/20/20<br/>antes de cualquier ajuste]
    B --> C[Reglas de referencia<br/>protocolo escrito]
    B --> D[Modelo logístico<br/>umbral ajustado en validación]
    C --> E{Regla de selección fijada de antemano<br/>sobre el conjunto de prueba, usado una vez}
    D --> E
    E --> F[Propuesta ordenada<br/>con motivos]
    F --> G[Una persona revisa<br/>y decide]
```

Se ejecuta desde esta carpeta (solo biblioteca estándar; Python 3.9 o superior):

```bash
PYTHONPATH=src python -m ai_ops.evaluate
python -m pytest tests
```

Aún no escritas: las doce secciones estándar de documentación y la demo en vivo.

## Etiquetas de evidencia

Cada afirmación de este caso pertenece a una de estas categorías. Cada documento indica cuál aplica.

- **Histórico (declarado):** lo que ocurrió, según lo declara la autora. No se publica ningún artefacto original.
- **Artefacto inspeccionado:** se revisó un artefacto original; solo se publica un resumen anonimizado.
- **Reconstrucción:** una reconstrucción nueva de un artefacto privado o perdido, con datos sintéticos.
- **Simulación:** datos y proceso sintéticos que modelan la situación. No se afirma nada sobre el sistema real.
- **Prototipo:** una propuesta nueva que no se ha usado en operación.

## Confidencialidad

No se publican archivos, nombres, cifras ni datos personales originales de ninguna empresa. Los integrantes del grupo no se nombran. El código, los modelos y los datos del repositorio académico se enlazan, no se copian.
