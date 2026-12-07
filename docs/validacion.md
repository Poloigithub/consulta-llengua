# Validación de los datos

[← README](../README.md) · [Fuentes](fuentes.md) · [Metodología](metodologia.md) · [Variables](variables.md) · [Decisiones](decisiones.md)

`src/01_extraer_y_limpiar.py` ejecuta aserciones automáticas que detienen el pipeline si falla cualquiera de las comprobaciones siguientes. Todas pasan con discrepancia cero.

## 1. Cuadre exacto de votos entre los tres niveles territoriales

Los tres documentos PDF de resumen se extrajeron de forma independiente mediante expresiones regulares sobre el texto íntegro de todas sus páginas y se contrastaron sus sumas:

| Fuente extraída | Unidades | Suma votos valenciano | Suma votos castellano | Suma votos totales | % valenciano | % castellano | Diferencia frente al total |
|---|---:|---:|---:|---:|---:|---:|---:|
| `resum_provincies.pdf` | 3 provincias | 171.226 | 167.617 | 338.843 | 50,53 % | 49,47 % | 0 votos |
| `resum_comarques.pdf` | 33 comarcas | 171.226 | 167.617 | 338.843 | 50,53 % | 49,47 % | 0 votos |
| `Resum_municipis_GVA.pdf` | 531 localidades | 171.226 | 167.617 | 338.843 | 50,53 % | 49,47 % | 0 votos |
| `votos_por_localidad_armonizada.csv` | 530 localidades | 171.226 | 167.617 | 338.843 | 50,53 % | 49,47 % | 0 votos |

También cuadran provincia a provincia las sumas de comarcas y localidades con la tabla provincial:
- **Alacant / Alicante**: `43.269` valenciano + `83.569` castellano = `126.838` votos (`34,11 %` / `65,89 %`).
- **Castelló / Castellón**: `29.724` valenciano + `12.435` castellano = `42.159` votos (`70,50 %` / `29,50 %`).
- **València / Valencia**: `98.233` valenciano + `71.613` castellano = `169.846` votos (`57,84 %` / `42,16 %`).

## 2. Integridad de los ficheros por centro y curso (`.xls` y `.xlsx`)

- **Filas no vacías y cabeceras**: en cada uno de los 9 ficheros `.xls` se comprobó que únicamente las filas 0 y 1 contienen cabeceras bilingües (`PROVINCIA` / `PROVÍNCIA`) y que todas las filas desde la índice 2 hasta el final contienen códigos de centro válidos de 8 dígitos (`14.489` registros en total, sin filas subtotal ni saltos de página intercalados).
- **Cierre al 100 % en cada curso**: en los `14.489` registros regulares y en los `1.009` registros de `CRA3.xlsx`, la desviación máxima de `|% valenciano + % castellano - 100|` es **≤ 0,01 puntos** (redondeo a dos decimales de la fuente).
- **Cobertura de clasificación de titularidad**: el 100 % de los `1.753` centros únicos quedó clasificado en una categoría concreta (`1.384` públicos y `369` privados/concertados; `0` centros en categoría residual sin clasificar).

## 3. Comprobación cruzada de hallazgos atípicos (CRA de ámbito castellano)

Al detectar porcentajes elevados de elección del valenciano en varios aularios rurales con `ÁMBITO LINGÜÍSTICO = C` en `CRA3.xlsx` (media del `43,01 %`), se contrastó manualmente una muestra de localidades frente a `CRA3_PDF.pdf` y frente al recuento absoluto de votos de `Resum_municipis_GVA.pdf`, confirmando la coincidencia exacta:

| Localidad | Comarca | % medio cursos en `CRA3.xlsx` | Votos valenciano (`Resum_municipis`) | Votos castellano (`Resum_municipis`) | % votos en `Resum_municipis` |
|---|---|---:|---:|---:|---:|
| Sot de Ferrer | El Alto Palancia | 100,0 % | 16 | 0 | 100,00 % |
| Cortes de Pallás | Valle de Cofrentes-Ayora | 100,0 % | 5 | 0 | 100,00 % |
| Casas Bajas | El Rincón de Ademuz | 90,0 % | 7 | 1 | 87,50 % |
| Bugarra | La Serranía | 81,5 % | 21 | 4 | 84,00 % |
| Aras de los Olmos | La Serranía | 80,2 % | 12 | 4 | 75,00 % |
| Alcublas | La Serranía | 76,1 % | 20 | 7 | 74,07 % |
| Alpuente | La Serranía | 64,8 % | 38 | 18 | 67,86 % |
