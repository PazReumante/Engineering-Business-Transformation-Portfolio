# IA aplicada a operaciones de negocio

Un modelo se gana un lugar en una operación cuando lo hace mejor que una regla más simple, y la decisión sigue en manos de una persona. Este caso lo pone a prueba sobre un registro público real: 102.914 multas de tráfico gestionadas por el sistema de información de una administración pública, y una pregunta que un equipo de operaciones enfrenta cada día. Cuando una multa se envía por correo y sigue sin pagar, ¿cuáles debe seguir primero una persona, porque son las que van camino del cobro ejecutivo? Una regla que el equipo ya entiende, un modelo entrenado, una evaluación sobre un año posterior que se usa una sola vez y revisión humana de cada propuesta. Un proyecto académico en grupo (2024) se conserva como evidencia complementaria.

**ID del proyecto:** AI  
**Contribución individual:** integrante de un proyecto académico en grupo (2024); autora de este caso.  
**Naturaleza del trabajo:** trabajo original en la evidencia académica; el caso de negocio es una reconstrucción con datos públicos. Véanse las [etiquetas de evidencia](#etiquetas-de-evidencia).  
**Estado del proyecto:** continuo.  
**Demo:** no iniciada.  
**Resultados de un vistazo:** [página de resultados](docs/results.es.md) ([EN](docs/results.md))  
**Evidencia principal:** [Evidencia académica: predicción de asteroides (MOID)](docs/academic-evidence.md); [model card](docs/model-card.es.md) ([EN](docs/model-card.md)) y [data card](docs/data-card.es.md) ([EN](docs/data-card.md)) del caso de riesgo de cobro.  
**Versión en inglés:** [README.md](README.md)

## Estado y funcionamiento

Existen dos piezas: la evidencia académica (AI-01) y el caso de riesgo de cobro (AI-02), construido sobre el registro público Road Traffic Fine Management Process que también usa el caso 03. Se mantiene la regla que sigue primero los importes más altos, porque el modelo no la supera en el año de prueba; la [página de resultados](docs/results.es.md) muestra la comparación.

```mermaid
flowchart LR
    A[Registro público de eventos<br/>102.914 multas enviadas y sin pagar] --> B[División por año<br/>entrenamiento 2000-2007, validación 2008, prueba 2009]
    B --> C[Regla<br/>primero el importe más alto]
    B --> D[Modelo logístico<br/>ajustado solo con entrenamiento]
    C --> E{Regla de selección fijada de antemano<br/>sobre el año de prueba, usado una vez}
    D --> E
    E --> F[Lista de seguimiento ordenada<br/>con motivos]
    F --> G[Una persona revisa<br/>y decide]
```

Se ejecuta desde esta carpeta (solo biblioteca estándar; Python 3.9+). El archivo de datos es el del [caso 03](../03-real-estate-operations-optimisation/data/road-traffic-fines/README.es.md):

```bash
PYTHONPATH=src python -m ai_ops.evaluate
python -m pytest tests
```

Pendiente de escribir: las doce secciones de documentación estándar y la demo en vivo.

## Etiquetas de evidencia

Cada afirmación de este caso pertenece a una de estas categorías. Cada documento indica cuál aplica.

- **Trabajo original:** lo que hice en su momento, mostrado con el artefacto original o, cuando el artefacto es privado, con su método y un resumen.
- **Reconstrucción con datos públicos:** el mismo método aplicado hoy sobre un conjunto de datos público y real, con su fuente, licencia y fecha de descarga.
- **Mejora de hoy:** lo que haría ahora con el mismo problema, junto al original.

## Confidencialidad

No se publican archivos, nombres, cifras ni datos personales de empresas. No se nombra a las demás personas del grupo. El código, los modelos y los datos del repositorio académico se enlazan, no se copian. El registro de multas identifica los casos solo con un código; no contiene nombres de infractores.
