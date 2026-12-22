# Data: idealista18

The 2026 files of this case carry real case data replaced with real sale listings from the idealista18 dataset. Spanish version: [README.es.md](README.es.md).

## Source

Rey-Blanco, D., Arbués, P., López, F. A. and Páez, A. *idealista18: Idealista 2018 Data Package*, R package version 0.1.2. <https://github.com/paezha/idealista18>.

The package holds real listings of homes for sale published on idealista.com in 2018 in Madrid, Barcelona and Valencia, with the neighbourhood boundaries of each city. It is distributed under the Open Database License (ODbL) v1.0. This case uses a derived extract of it under the same licence: contains information from idealista18, which is made available under the ODbL.

## Fields used

| Field | Used as |
|---|---|
| `ASSETID` | Case code |
| `LONGITUDE`, `LATITUDE` with the neighbourhood polygons | Neighbourhood written as the location ("Barrio … Pl:NN CITY") |
| `FLOORCLEAN` | Floor in the location |
| `PRICE` (or `PARKINGSPACEPRICE` for a parking space) | Reference price, taken from a listing whose price is close to the original reference |

Each original case is matched to one listing in Madrid, Barcelona or Valencia, and no listing is used twice. No value is invented. Street names are not in the dataset, so the location stops at the neighbourhood.

## What is not here

The script that made the replacement is not in this repository, because it reads my original files, which stay private. No extract of the dataset is committed either: the values used are those inside the 2026 files.
