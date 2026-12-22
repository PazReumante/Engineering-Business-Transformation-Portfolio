# Flujo de caja del primer año con las cifras de la tesis

**Etiqueta de evidencia:** trabajo original (cifras de la tesis) y mejora de hoy (umbral de equilibrio).

## Español

Las cifras salen del flujo de caja de la tesis (§6.12), recalculadas a partir de sus productos (véase [método](../docs/method.md), D5 y D6). La evaluación considera el primer año, con una tasa de descuento de 15 % y un impuesto de 7 % sobre la utilidad bruta.

| Elemento | Cálculo | CLP |
| --- | --- | ---: |
| Ventas | 3.420 t × 53.819 CLP/t + 24 t × 152.432 CLP/t | 187.719.348 |
| Costos variables | 3.800 t extraídas × 8.488 CLP/t | 32.254.400 |
| Margen de contribución | ventas − costos variables | 155.464.948 |
| Factor de un año | (1 − 0,07) / (1 + 0,15) | 0,8087 |
| Umbral de equilibrio | margen × factor | 125.723.828 |

Con un año de flujos, `VAN = −I₀ + (ventas − costos variables − costos fijos) × (1 − 0,07) / 1,15`. El VAN se mantiene en cero o por encima mientras `I₀ + 0,8087 × costos fijos ≤ 125.723.828 CLP`. Esa es la holgura que el proyecto tenía para cubrir la inversión inicial y los costos fijos del año.

La mejora de hoy prueba el umbral con ventas más bajas, sin cambiar los costos variables:

| Ventas | Ventas (CLP) | Margen (CLP) | Umbral (CLP) |
| --- | ---: | ---: | ---: |
| 100 % | 187.719.348 | 155.464.948 | 125.723.828 |
| 90 % | 168.947.413 | 136.693.013 | 110.543.045 |
| 80 % | 150.175.478 | 117.921.078 | 95.362.263 |

Una caída de 20 % en las ventas reduce la holgura en 30,4 millones de CLP. El margen llega a cero solo si las ventas caen 82,8 %, porque los costos variables equivalen al 17,2 % de las ventas.

En una hoja de cálculo, con las ventas en B2 y los costos variables en B3, el umbral es `=(B2-B3)*(1-7%)/(1+15%)`. El mismo cálculo está en `first_year` de [model.py](../src/deg_feasibility/model.py) y lo comprueban las pruebas del caso.

## English

**Evidence label:** original work (thesis figures) and today's improvement (break-even ceiling).

The figures come from the thesis cash flow (§6.12), recomputed from its products (see [method](../docs/method.md), D5 and D6). The evaluation covers the first year, with a 15 % discount rate and a 7 % tax on gross profit.

| Item | Calculation | CLP |
| --- | --- | ---: |
| Sales | 3,420 t × 53,819 CLP/t + 24 t × 152,432 CLP/t | 187,719,348 |
| Variable costs | 3,800 t extracted × 8,488 CLP/t | 32,254,400 |
| Contribution margin | sales − variable costs | 155,464,948 |
| One-year factor | (1 − 0.07) / (1 + 0.15) | 0.8087 |
| Break-even ceiling | margin × factor | 125,723,828 |

With one year of flows, `NPV = −I₀ + (sales − variable costs − fixed costs) × (1 − 0.07) / 1.15`. NPV stays at or above zero while `I₀ + 0.8087 × fixed costs ≤ 125,723,828 CLP`. That is the room the project had to cover the initial investment and the year's fixed costs.

Today's improvement tests the ceiling with lower sales and the same variable costs:

| Sales | Sales (CLP) | Margin (CLP) | Ceiling (CLP) |
| --- | ---: | ---: | ---: |
| 100 % | 187,719,348 | 155,464,948 | 125,723,828 |
| 90 % | 168,947,413 | 136,693,013 | 110,543,045 |
| 80 % | 150,175,478 | 117,921,078 | 95,362,263 |

A 20 % fall in sales cuts the room by CLP 30.4 million. The margin reaches zero only if sales fall 82.8 %, because variable costs equal 17.2 % of sales.

In a spreadsheet, with sales in B2 and variable costs in B3, the ceiling is `=(B2-B3)*(1-7%)/(1+15%)`. The same calculation is `first_year` in [model.py](../src/deg_feasibility/model.py), and the case tests check it.
