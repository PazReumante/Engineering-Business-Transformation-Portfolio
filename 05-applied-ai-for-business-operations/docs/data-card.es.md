# Data card: multas de tráfico enviadas y sin pagar

**Etiqueta de evidencia:** reconstrucción con datos públicos. Versión en inglés: [data-card.md](data-card.md).

## Fuente

de Leoni, M. y Mannhardt, F. (2015). *Road Traffic Fine Management Process*. 4TU.ResearchData. <https://doi.org/10.4121/uuid:270fd440-1057-4fb9-89a9-b699b47990f5>. Los metadatos del registro lo describen como un registro real de una fuente gubernamental, con derechos declarados como "Public".

El caso lee la copia que guarda el caso 03, [`events.csv.gz`](../../03-real-estate-operations-optimisation/data/road-traffic-fines/README.es.md) (561.470 eventos en 150.370 multas, sha256 `9a1f0bd2720c6f95784c5c840b2e6bc7e0412a18b7d46139b094b68bc1f7de1b`). Esa página indica la descarga, el commit y cada paso de la conversión. Aquí no se guarda una segunda copia.

## Qué multas

`src/ai_ops/dataset.py` construye un registro por cada multa que cumple tres condiciones:

1. Se envió por correo (`Send Fine`).
2. No se anuló al crearse (`dismissal` es `NIL`).
3. No consta ningún pago hasta la fecha del envío, incluida.

Quedan 102.914 multas. Son la cola que tendría un equipo: la carta ya salió y el dinero no ha llegado.

## Campos

Cada variable se conoce en la fecha del envío; la etiqueta es lo que el registro anota después.

| Campo | Significado |
|---|---|
| `case_id` | Identificador de la multa en el registro |
| `year` | Año en que se creó la multa |
| `amount` | Importe de la multa, euros |
| `expense` | Gasto postal cargado en el envío, euros |
| `points` | Puntos del carné |
| `days_to_send` | Días desde la creación hasta el envío |
| `vehicle_class` | Clase de vehículo, tal como se publicó |
| `article` | Artículo legal, tal como se publicó |
| `collection` | 1 si la multa llegó después a `Send for Credit Collection`; si no, 0 |

## División por tiempo

| Parte | Años de creación | Multas | Terminaron en cobro |
|---|---|---|---|
| Entrenamiento | 2000-2007 | 71.316 | 58,8 % |
| Validación | 2008 | 8.106 | 54,4 % |
| Prueba | 2009 | 8.422 | 56,5 % |

El modelo siempre se evalúa con multas posteriores a las que usó para aprender. Las multas creadas desde 2010 quedan fuera: el registro termina el 2013-06-18 y muchas de ellas aún no habían llegado a su final. Para las multas de 2009 el registro abarca al menos 1.265 días más; en los años anteriores, el 2,0 % de las multas que llegaron a cobro lo hicieron después de ese plazo, lo que acota la parte de los desenlaces de 2009 que el registro podría no recoger todavía.

## Límites conocidos

- El registro anota lo que hizo el sistema, no por qué una persona pagó o no. No describe al infractor, así que las variables describen solo la multa.
- Una administración y una década: el resultado es evidencia sobre este proceso, no una regla para cualquier proceso de cobro.

## Privacidad

Los casos solo llevan un código. La conversión elimina las columnas `org:resource` y `matricola`. No se nombra a ninguna persona.

## Reproducir

```bash
cd 05-applied-ai-for-business-operations
PYTHONPATH=src python -m ai_ops.evaluate
```
