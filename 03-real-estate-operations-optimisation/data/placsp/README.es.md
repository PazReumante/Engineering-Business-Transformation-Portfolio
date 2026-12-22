# Datos: Plataforma de Contratación del Sector Público

Las fechas, los estados y los importes de los dos libros de 2026 vienen de contratos públicos reales de España. Ningún valor es de la empresa ni se inventó. Versión en inglés: [README.md](README.md).

| Archivo | Qué es |
|---|---|
| `convert_placsp.py` | Convierte las páginas del feed (CODICE, `.atom`) en un CSV plano, una fila por lote adjudicado. |
| `operations_contracts.csv` | Los 117 contratos usados en el libro operativo, con la hoja y la fila donde está cada uno. |
| `billing_lots.csv` | Los 54 lotes usados en el libro de facturación, con la hoja y la fila donde está cada uno. |

## Fuente

Ministerio de Hacienda. *Licitaciones publicadas en los perfiles del contratante ubicados en la Plataforma de Contratación del Sector Público, excluyendo los contratos menores*. Ficha del catálogo nacional de datos abiertos: <https://datos.gob.es/es/catalogo/e05250001-licitaciones-publicadas-en-los-perfiles-del-contratante-ubicados-en-la-plataforma-de-contratacion-del-sector-publico-excluyendo-los-contratos-menores>. Las condiciones de uso son las del aviso legal del Ministerio, enlazado desde esa ficha.

Páginas del feed `licitacionesPerfilesContratanteCompleto3` que se usaron:

- Libro operativo: la página principal del feed, actualizada el 14-12-2026 a las 20:18 (hora de Madrid).
- Libro de facturación: `…_20200701_202323_4`, `_5`, `_8` y `_9`, y `…_20201021_202312`, `_1` y `_2`.

Las páginas no están en el repositorio por su tamaño. Traen nombres, correos y teléfonos de los órganos de contratación y de las empresas adjudicatarias; el conversor no escribe ninguno de esos campos.

## Cómo se usaron

### Libro operativo (`Control_Operativo_Tasaciones_2026.xlsx`)

Un registro por contrato, ordenados por fecha de publicación. Cuando un contrato tiene lotes, se toma la fecha de adjudicación más temprana entre ellos.

| Hoja | Columna | Dato del contrato |
|---|---|---|
| Control Operativo Tasaciones | Fecha consulta | Primera publicación (diciembre de 2026) |
| | Fecha ALTA encargo | Adjudicación; «Pendiente» si el contrato aún no está adjudicado |
| | Estado y Estado arras | Estado del expediente (tabla siguiente) |
| ARRAS VENTA 01-07 | Fecha firma | Primera publicación (noviembre de 2026) |
| | Fecha consulta mail | Fin del plazo de ofertas; «pendiente» si el feed no lo trae |
| | Fecha alta | Adjudicación; «pendiente» si el contrato aún no está adjudicado |
| | Reporte alta / Comentarios | Estado del expediente en palabras |
| | Documento de referencia | Número de expediente |

| Estado en el feed | Estado en el libro | Estado arras |
|---|---|---|
| PRE (anuncio previo) | Pendiente consulta | Pendiente |
| PUB (publicada) | Consulta enviada | Pendiente |
| EV (en evaluación) | Informe en curso | Pendiente |
| ADJ (adjudicada) | Informe recibido | Firmadas |
| RES (resuelta) | Completado | Firmadas |

Los códigos internos, las direcciones y las referencias de precio siguen viniendo de [idealista18](../idealista18/README.es.md). Las fórmulas, el panel y las reglas de alerta son los del libro.

### Libro de facturación (`Control_Facturacion_Tasaciones_2026.xlsx`)

Se tomaron los lotes adjudicados con un importe sin IVA entre 100 y 700 €, un rango que cubre los honorarios del libro original, y se ordenaron por fecha de adjudicación. Los 51 primeros van a TASACIONES_BUY y los 3 siguientes a PARTICULAR_SELL.

| Columna del libro | Dato del lote |
|---|---|
| Valor neto (las dos hojas) | Importe adjudicado sin IVA |
| fecha factura tasadora (TASACIONES_BUY) y fecha (PARTICULAR_SELL) | Fecha de adjudicación |
| fecha emisión TS (TASACIONES_BUY) | Fecha del último registro del lote: la más reciente entre adjudicación, formalización y actualización |

Los lotes en ese rango están en las páginas de 2019 y 2020, así que las facturas llevan fechas de esos años.

IVA y total se calculan con las fórmulas del libro (21 %). Los códigos, las direcciones, los números de factura, las entidades, los estados y las marcas de registro son los del libro. El rappel se quitó del libro: su calculadora, su tabla dinámica y sus seis columnas. Ningún dataset público trae un dato equivalente.

Con esto, TASACIONES_BUY suma 20.452,67 € netos y 24.747,73 € con IVA en 51 facturas, y PARTICULAR_SELL 1.281,14 € netos.

## Columnas de los CSV

En `operations_contracts.csv`, `lots` cuenta los lotes del contrato y `awarded` es la adjudicación más temprana. En `billing_lots.csv`, `lot` es `single` cuando el contrato no tiene lotes. En ambos, `none in feed` marca un dato que el feed no trae: no hay celdas vacías.

## Regenerar el CSV del feed

```bash
python -I convert_placsp.py placsp-2020.csv licitacionesPerfilesContratanteCompleto3_2020*.atom
```

Si un mismo contrato aparece en varias páginas, se conserva la versión con la fecha `updated` más reciente. La columna `missing` del resultado lista los campos que el feed no trae; el conversor no rellena ninguno.

El script que escribió los valores en los libros no está aquí, porque lee mis archivos originales, que siguen siendo privados.
