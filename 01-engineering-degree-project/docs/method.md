# Método, fórmulas y caso de referencia de factibilidad

**Tipo de evidencia:** reconstrucción documental. Las fórmulas y los parámetros salen de la lectura del texto de un seminario de título de Ingeniería en Minas (2018, faena minera de cobre a pequeña escala), que es una fuente privada y no se incluye en este repositorio. Este documento no atribuye a ningún empleo real resultados simulados ni identifica personas, empresas o la faena.

**Convenciones de trazabilidad.** Cada regla cita la sección del texto de la tesis (`Tesis §`). Los cuadros de la tesis que son imágenes (régimen de explotación, tarifas, flujo de caja) se transcribieron a mano desde la tesis (Tablas 6.12, 6.12.1 y 6.12.2).

## 1. Método de estudio

La tesis define su método por hitos (Tesis §1.5):

1. Dimensionar la mina y estimar las operaciones necesarias.
2. Seleccionar el método de extracción según geología y resistencia del macizo.
3. Elaborar el plan minero, con un estudio separado por operación unitaria.
4. Definir equipamiento e infraestructura y cuantificarlos económicamente.
5. Fijar el costo de comercialización (valor de las reservas).
6. Analizar flujo de caja y rentabilidad para decidir si conviene invertir.
7. Plan de impacto ambiental.
8. Conclusiones y recomendaciones.

Datos de plan de producción (Tesis §3.1): 4.750 t de mineral en 15 meses; 317 t/mes; 15,9 t/día; 20 días de trabajo al mes; un turno diario.

## 2. Costos unitarios por operación (CLP/t)

Los costos variables se expresan por tonelada y cubren cuatro operaciones unitarias: perforación, tronadura, carguío y transporte (Tesis §6.6–6.10).

### 2.1 Tonelaje por malla

`t_malla = largo × ancho × avance × densidad × (11/12)`

- Parámetros (Tesis §6.7): 2,5 m × 2,5 m × 1,5 m; densidad 2,7 t/m³.
- Cálculo: 2,5 × 2,5 × 1,5 × 2,7 = 25,3125 t; el factor 11/12 se usa en la tesis para aproximar un túnel y no una malla cuadrada → **23,2031 t**.

### 2.2 Perforación

1. `t_barreno = longitud_barreno / velocidad_perforación` = 1.500 mm / 300 mm/min = 5 min.
2. `t_total = n_barrenos × t_barreno` = 27 × 5 = 135 min = 2,25 h.
3. `litros_malla = t_total × consumo_compresor` = 2,25 h × 10,22 l/h = 22,995 l.
4. `costo_malla = litros_malla × precio_diésel` = 22,995 × 536 CLP/l = 12.325,32 CLP (valor publicado en la tesis).
5. `costo_perforación = costo_malla / t_malla` = 12.325,32 / 23,2031 = **531 CLP/t**.

### 2.3 Tronadura

1. `ANFO_malla = factor_carga × n_pozos` = 1,25 kg/pozo × 23 pozos = 28,75 kg.
2. `costo_malla = ANFO_malla × precio_kg` = 28,75 × 427 CLP/kg = 12.276,25 CLP (saco de 25 kg a 10.676 CLP).
3. `costo_tronadura = costo_malla / t_malla` = 12.276,25 / 23,2031 = **529 CLP/t**.

### 2.4 Carguío y acarreo

1. Ciclo del minicargador (distancia máxima 70 m): ida 0,07 km / 12,5 km/h × 3.600 = 20,16 s; vuelta 0,07 km / 10,5 km/h × 3.600 = 24 s; maniobra 50 s; total 94,16 s por ciclo.
2. Capacidad útil del balde = capacidad nominal × 90 % = 0,878 t; 25 ciclos para 23,2 t → 39,23 min.
3. Carga del camión (20 t): 20 / 0,878 = 22,78 pases × 22,5 s = 512,53 s = 8,54 min.
4. `t_ciclo = 2 × t_acarreo + t_carga` = 2 × 39,23 + 8,54 = 87 min ≈ 1,45 h.
5. `consumo_h = HP × 0,04 gal/h` = 72,9 × 0,04 = 2,916 gal/h ≈ 11,01 l/h.
6. `litros = t_ciclo × consumo_h` = 1,45 × 11,01 = 15,96 l → 15,96 × 536 = 8.554,56 CLP.
7. `costo_carguío = costo / capacidad_camión` = 8.554,56 / 20 = **427,73 CLP/t**.

### 2.5 Transporte

Cotización de un proveedor externo por tonelada (Tesis §6.10): **7.000 CLP/t**.

### 2.6 Total de costos unitarios

`C_u = perforación + tronadura + carguío + transporte`

| Operación | CLP/t | Fuente |
| --- | ---: | --- |
| Perforación | 531,00 | Tesis §6.7 |
| Tronadura | 529,00 | Tesis §6.8 |
| Carguío y acarreo | 427,73 | Tesis §6.9 |
| Transporte | 7.000,00 | Tesis §6.10 |
| **Total** | **8.487,73** | Tesis §6.11 (resumen) |

El flujo de caja usa el valor redondeado 8.488 CLP/t (Tesis §6.12).

## 3. Evaluación económica

Insumos del flujo (Tesis §6.12, Tablas 6.12, 6.12.1 y 6.12.2). Todos los importes se publican en el [flujo de caja](../data/cash-flow-example.md).

| Elemento | Regla | Estado |
| --- | --- | --- |
| Ingresos | `Σ (t_vendidas_ley × precio_ley)`, con tarifa por ley de dos tramos (2,5 % y 7 %) de un comprador estatal; el precio sube por cada 1 % de ley adicional | Tarifas de la Tabla 6.12.1: 53.819 CLP/t a 2,5 %, +28.175 CLP/t por cada 1 % adicional y 152.432 CLP/t a 7 %; promedio de las cuatro últimas tarifas del año, con un castigo de 10 % aplicado a las toneladas extraídas |
| Costos variables | `t_extraídas × C_u` (la tesis usa 3.800 t/año × 8.488 CLP/t) | Fórmula trazada (Tesis §6.12) |
| Costos fijos | suma anual de salarios, alimentación, habitación y EPP | 76.450.020 CLP (Tabla 6.12.2) |
| Impuesto | 7 % sobre utilidades brutas (régimen minero 2018–2019) | Tasa trazada (Tesis §6.12) |
| Inversión inicial | reparación de caminos y campamento existentes; sin financiamiento externo | 26.832.870 CLP (Tabla 6.12.2) |
| Tasa de descuento | 15 % anual | Trazada (Tesis §6.12) |
| Horizonte | 15 meses de vida, 20 días por mes, 316,67 t por mes; la evaluación considera el primer año | Trazado (Tabla 6.12) |

### 3.1 VAN y TIR

La tesis no escribe la fórmula del VAN. Se aplica la definición estándar, coherente con sus entradas (inversión inicial y tasa de descuento):

`VAN = −I₀ + Σₜ FCₜ / (1 + r)ᵗ`, con `FCₜ = ingresos − costos variables − costos fijos − impuesto`

Con un solo período, `TIR = FC₁ / I₀ − 1`. Con los valores escritos en la Tabla 6.12.2, el cálculo da un VAN de 37.067.071 CLP y una TIR de 173,9 %, igual a la tabla (174 %). Con ventas y costos variables recalculados desde sus productos (D5, D6), el VAN es 37.066.159 CLP. El detalle está en el [flujo de caja del primer año](../data/cash-flow-example.md) y en `first_year` de [model.py](../src/deg_feasibility/model.py).

### 3.2 Sensibilidad

**No hay análisis de sensibilidad en la fuente.** La tesis no varía precios, costos ni ley. La mejora de hoy varía las ventas entre 100 % y 70 %: el VAN llega a cero con una caída de 24,4 % y los costos fijos pueden subir 60,0 % antes de que eso ocurra (véase el [flujo de caja](../data/cash-flow-example.md)). Precio y ley actúan sobre el VAN a través de las ventas.

## 4. Caso de referencia y tolerancia

| Concepto | Valor esperado | Tolerancia |
| --- | ---: | --- |
| Total de costos unitarios (suma de componentes publicados) | 8.487,73 CLP/t | ±0,01 CLP/t |
| Total recalculado sin redondeos intermedios | 8.488,00 CLP/t | ±0,50 CLP/t |
| Perforación recalculada | 531,19 CLP/t | ±0,50 |
| Tronadura recalculada (23 pozos) | 529,08 CLP/t | ±0,50 |
| Carguío recalculado | 427,73 CLP/t | ±0,25 |
| Transporte | 7.000 CLP/t | exacto |

Los totales publicado y recalculado difieren 0,27 CLP/t por redondeo (0,003 %). Ese margen se asume en la tolerancia del segundo total.

## 5. Discrepancias detectadas en la fuente

Se registran sin corregirlas:

| # | Hallazgo | Efecto |
| --- | --- | --- |
| D1 | Perforación usa 27 barrenos, tronadura usa 23 pozos. Con 27 pozos la tronadura sería ≈ 621 CLP/t | +92 CLP/t sobre el total; no se adopta, se mantiene el valor publicado |
| D2 | `22,995 × 536 = 12.324,72`; la tesis escribe 12.325,32 | 0,6 CLP; efecto < 0,01 CLP/t |
| D3 | El combustible se calcula para el ciclo completo de 87 min y se divide entre 20 t (capacidad del camión), mientras la malla produce 23,2 t | Criterio de la tesis; no se modifica |
| D4 | Consumo del minicargador: 2,916 gal/h = 11,04 l/h, la tesis usa 11,01 | < 0,2 CLP/t |
| D5 | Ventas: `3.420 × 53.819 + 24 × 152.432` da 187.719.348; la tesis escribe 187.719.336 | Diferencia de 12 CLP |
| D6 | Costos variables: 3.800 × 8.488 da 32.254.400; la tesis escribe 32.253.260 | Diferencia de 1.140 CLP |
| D7 | El texto escribe una TIR de 115 %; la Tabla 6.12.2 escribe 174 % | Resuelta: el recálculo da 173,9 %, el valor de la tabla |
| D8 | Se extraen 3.800 t pero se venden 3.444 t en el año | Explicada en parte: el castigo de 10 % de la Tabla 6.12.1 da 316,67 × 0,9 = 285 t/mes, es decir 3.420 t/año a 2,5 %. La tesis no indica de dónde salen las 24 t a 7 % |
| D9 | `53.819 + 4,5 × 28.175` daría 180.607 CLP/t para la ley de 7 %; la tabla escribe 152.432, que corresponde a 3,5 pasos de 1 % | Se mantiene el valor escrito |
| D10 | El texto llama «total de impuestos» a 37.067.071 CLP, que es el VAN de la tabla; el impuesto de la tabla es 5.531.124 CLP | Se usa el valor de la tabla |

## 6. Pendientes y límites

- D8 y D9 dependen de cómo la tesis tomó las tarifas; el modelo usa los valores escritos.
- No existe sensibilidad en la fuente; la de hoy está en §3.2.
- La aprobación regulatoria y la ejecución del plan de cierre no están acreditadas (véase [technical-analysis.md](technical-analysis.md)).
