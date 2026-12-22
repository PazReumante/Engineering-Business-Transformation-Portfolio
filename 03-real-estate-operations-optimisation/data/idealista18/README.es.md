# Datos: idealista18

Los archivos de 2026 de este caso llevan los datos reales de los casos reemplazados por anuncios reales de venta del dataset idealista18. Versión en inglés: [README.md](README.md).

## Fuente

Rey-Blanco, D., Arbués, P., López, F. A. y Páez, A. *idealista18: Idealista 2018 Data Package*, paquete de R versión 0.1.2. <https://github.com/paezha/idealista18>.

El paquete reúne anuncios reales de viviendas en venta publicados en idealista.com en 2018 en Madrid, Barcelona y Valencia, con los límites de los barrios de cada ciudad. Se distribuye bajo la Open Database License (ODbL) v1.0. Este caso usa un extracto derivado bajo la misma licencia: contiene información de idealista18, disponible bajo la ODbL.

## Campos usados

| Campo | Uso |
|---|---|
| `ASSETID` | Código del caso |
| `LONGITUDE`, `LATITUDE` con los polígonos de barrio | Barrio escrito como ubicación («Barrio … Pl:NN CIUDAD») |
| `FLOORCLEAN` | Planta en la ubicación |
| `PRICE` (o `PARKINGSPACEPRICE` para una plaza de garaje) | Precio de referencia, tomado de un anuncio con un precio cercano a la referencia original |

Cada caso original se asigna a un anuncio de Madrid, Barcelona o Valencia, y ningún anuncio se usa dos veces. No se inventa ningún valor. El dataset no trae nombres de calle, así que la ubicación llega hasta el barrio.

## Qué no está aquí

El script que hizo el reemplazo no está en este repositorio, porque lee mis archivos originales, que siguen siendo privados. Tampoco se publica un extracto del dataset: los valores usados son los que están dentro de los archivos de 2026.
