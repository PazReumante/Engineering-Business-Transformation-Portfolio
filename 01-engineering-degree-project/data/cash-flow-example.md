# Flujo de caja del primer año con las cifras de la tesis

**Etiqueta de evidencia:** trabajo original (flujo de caja de la tesis, Tabla 6.12.2) y mejora de hoy (recálculo y sensibilidad).

## Español

### Trabajo original

El flujo de caja de la tesis evalúa el primer año de un proyecto de 15 meses, con una tasa de descuento de 15 % y un impuesto de primera categoría de 7 % sobre la utilidad antes de impuestos. Los valores son los escritos en la Tabla 6.12.2.

| Concepto | Año 0 (CLP) | Año 1 (CLP) |
| --- | ---: | ---: |
| Ingreso por ventas: 3.420 t a 53.819 CLP/t y 24 t a 152.432 CLP/t | 0 | 187.719.336 |
| Costos variables: 3.800 t extraídas a 8.488 CLP/t | 0 | −32.253.260 |
| Costos fijos: salarios, alimentación, habitación y EPP | 0 | −76.450.020 |
| Utilidad antes de impuestos | 0 | 79.016.056 |
| Impuesto (7 %) | 0 | −5.531.124 |
| Utilidad después de impuestos | 0 | 73.484.932 |
| Inversión inicial: reparación de caminos y campamento | −26.832.870 | 0 |

| Indicador | Valor |
| --- | ---: |
| VAN al 15 % (CLP) | 37.067.071 |
| TIR | 174 % |

### Mejora de hoy

**Recálculo.** Con las ventas y los costos variables recalculados desde sus productos (187.719.348 y 32.254.400 CLP; véase [método](../docs/method.md), D5 y D6), el VAN es 37.066.159 CLP y la TIR, 173,9 %. La diferencia con la tabla es de 912 CLP y no cambia la conclusión.

**Sensibilidad a las ventas.** La tesis no la incluye. Las ventas cambian por precio o por tonelaje, con los costos variables, los costos fijos y la inversión de la tabla:

| Ventas | Ventas (CLP) | Utilidad después de impuestos (CLP) | VAN (CLP) | TIR |
| --- | ---: | ---: | ---: | ---: |
| 100 % | 187.719.348 | 73.483.883 | 37.066.159 | 173,9 % |
| 90 % | 168.947.413 | 56.025.984 | 21.885.377 | 108,8 % |
| 80 % | 150.175.478 | 38.568.084 | 6.704.595 | 43,7 % |
| 70 % | 131.403.544 | 21.110.185 | −8.476.187 | −21,3 % |

El VAN llega a cero con una caída de 24,4 % en las ventas. Con las ventas de la tabla, los costos fijos pueden subir 60,0 %, hasta 122.284.517 CLP, antes de que el VAN llegue a cero. Los costos fijos son el egreso mayor del año, como dice la conclusión de la tesis, y por eso son el primer supuesto que conviene confirmar.

En una hoja de cálculo, con ventas en B2, costos variables en B3, costos fijos en B4 e inversión en B5, el VAN es `=-B5+(B2-B3-B4)*(1-7%)/(1+15%)` y la TIR, `=(B2-B3-B4)*(1-7%)/B5-1`. El mismo cálculo está en `first_year` de [model.py](../src/deg_feasibility/model.py) y lo comprueban las pruebas del caso.

## English

**Evidence label:** original work (the thesis cash flow, Table 6.12.2) and today's improvement (recomputation and sensitivity).

### Original work

The thesis cash flow evaluates the first year of a 15-month project, with a 15 % discount rate and a 7 % first-category tax on profit before tax. The values are those written in Table 6.12.2.

| Item | Year 0 (CLP) | Year 1 (CLP) |
| --- | ---: | ---: |
| Sales: 3,420 t at 53,819 CLP/t and 24 t at 152,432 CLP/t | 0 | 187,719,336 |
| Variable costs: 3,800 t extracted at 8,488 CLP/t | 0 | −32,253,260 |
| Fixed costs: wages, food, housing and PPE | 0 | −76,450,020 |
| Profit before tax | 0 | 79,016,056 |
| Tax (7 %) | 0 | −5,531,124 |
| Profit after tax | 0 | 73,484,932 |
| Initial investment: repair of roads and camp | −26,832,870 | 0 |

| Indicator | Value |
| --- | ---: |
| NPV at 15 % (CLP) | 37,067,071 |
| IRR | 174 % |

### Today's improvement

**Recomputation.** With sales and variable costs recomputed from their products (187,719,348 and 32,254,400 CLP; see [method](../docs/method.md), D5 and D6), NPV is CLP 37,066,159 and IRR is 173.9 %. The difference from the table is CLP 912 and does not change the conclusion.

**Sales sensitivity.** The thesis does not include one. Sales change through price or tonnage, with the variable costs, fixed costs and investment of the table:

| Sales | Sales (CLP) | Profit after tax (CLP) | NPV (CLP) | IRR |
| --- | ---: | ---: | ---: | ---: |
| 100 % | 187,719,348 | 73,483,883 | 37,066,159 | 173.9 % |
| 90 % | 168,947,413 | 56,025,984 | 21,885,377 | 108.8 % |
| 80 % | 150,175,478 | 38,568,084 | 6,704,595 | 43.7 % |
| 70 % | 131,403,544 | 21,110,185 | −8,476,187 | −21.3 % |

NPV reaches zero with a 24.4 % fall in sales. With the table's sales, fixed costs can rise 60.0 %, to CLP 122,284,517, before NPV reaches zero. Fixed costs are the largest outflow of the year, as the thesis conclusion says, so they are the first assumption to confirm.

In a spreadsheet, with sales in B2, variable costs in B3, fixed costs in B4 and investment in B5, NPV is `=-B5+(B2-B3-B4)*(1-7%)/(1+15%)` and IRR is `=(B2-B3-B4)*(1-7%)/B5-1`. The same calculation is `first_year` in [model.py](../src/deg_feasibility/model.py), and the case tests check it.
