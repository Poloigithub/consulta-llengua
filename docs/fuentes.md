# Fuentes de datos

[← README](../README.md) · [Metodología](metodologia.md) · [Variables](variables.md) · [Decisiones](decisiones.md) · [Validación](validacion.md)

## Origen oficial

Todos los datos proceden del portal oficial de la **Conselleria d'Educació, Cultura, Universitats i Ocupació** de la Generalitat Valenciana sobre la consulta a las familias para la elección de la lengua base (curso de aplicación 2025-2026), regulada por la **Ley 1/2024, de 27 de junio, de la Generalitat** (por la que se regula la libertad educativa) y convocada mediante la **Orden 2/2025, de 7 de febrero**:

- Portal oficial de resultados: <https://portal.edu.gva.es/consulta/es/resultados/>
- Descarga automatizada y verificación de sumas criptográficas: [`src/00_descargar_datos.py`](../src/00_descargar_datos.py) y [`data/raw/SHA256SUMS`](../data/raw/SHA256SUMS).

## Inventario de los 24 ficheros publicados

La Conselleria publica cuatro bloques de archivos en su página de resultados:

### 1. Resultados por centro y curso (hojas de cálculo Excel)

Nueve libros `.xls` (formato BIFF8) organizados por provincia y etapa educativa, más un libro `.xlsx` específico para los Centros Rurales Agrupados (CRA) desglosados por aulario municipal:

| Fichero local | Ámbito | Etapa | Registros de datos | Unidad de observación |
|---|---|---|---:|---|
| `data/raw/excel/INF_Alicante.xls` | Provincia de Alicante | Infantil (2 a 5 años) | 1.526 | Centro × curso (`%`) |
| `data/raw/excel/PRI_Alicante.xls` | Provincia de Alicante | Primaria (1.º a 6.º) | 2.741 | Centro × curso (`%`) |
| `data/raw/excel/ESO_Alicante.xls` | Provincia de Alicante | ESO (1.º a 3.º) | 658 | Centro × curso (`%`) |
| `data/raw/excel/INF_Castellon.xls` | Provincia de Castellón | Infantil (2 a 5 años) | 616 | Centro × curso (`%`) |
| `data/raw/excel/PRI_Castellon.xls` | Provincia de Castellón | Primaria (1.º a 6.º) | 1.071 | Centro × curso (`%`) |
| `data/raw/excel/ESO_Castellon.xls` | Provincia de Castellón | ESO (1.º a 3.º) | 256 | Centro × curso (`%`) |
| `data/raw/excel/INF_Valencia.xls` | Provincia de València | Infantil (2 a 5 años) | 2.303 | Centro × curso (`%`) |
| `data/raw/excel/PRI_Valencia.xls` | Provincia de València | Primaria (1.º a 6.º) | 4.171 | Centro × curso (`%`) |
| `data/raw/excel/ESO_Valencia.xls` | Provincia de València | ESO (1.º a 3.º) | 1.147 | Centro × curso (`%`) |
| `data/raw/excel/CRA3.xlsx` | Comunitat Valenciana | Infantil y Primaria rural | 1.009 | CRA × aulario × curso (`%`) |

- **Total hojas regulares (`.xls`)**: **14.489 registros** correspondientes a **1.753 centros educativos únicos** (códigos de centro de 8 dígitos).
- **Total CRA (`CRA3.xlsx`)**: **1.009 registros** correspondientes a **46 CRA** desglosados en **138 aularios municipales**. Los 46 CRA figuran también de forma agregada (por código de centro matriz, sin separar aularios) en los ficheros regulares de Infantil y Primaria (453 registros).

### 2. Resultados por centro y curso (espejos en PDF)

Diez documentos PDF en `data/raw/pdf_centros/` (`INF_Alicante_PDF.pdf`, `PRI_Alicante_PDF.pdf`, `ESO_Alicante_PDF.pdf`, `INF_Castellon_PDF.pdf`, `PRI_Castellon_PDF.pdf`, `ESO_Castellon_PDF.pdf`, `INF_Valencia_PDF.pdf`, `PRI_Valencia_PDF.pdf`, `ESO_Valencia_PDF.pdf` y `CRA3_PDF.pdf`) con idéntica tabla que sus equivalentes Excel. Se conservan como respaldo documental y para comprobaciones cruzadas.

### 3. Resúmenes territoriales con recuento absoluto de votos (PDF)

A diferencia de las tablas por centro y curso —que solo informan del porcentaje de votos a cada lengua en cada nivel—, los tres resúmenes territoriales en PDF sí publican el **número exacto de votos válidos emitidos** a favor de cada lengua base:

| Fichero local | Nivel territorial | Unidades | Votos valenciano | Votos castellano | Votos totales |
|---|---|---:|---:|---:|---:|
| `data/raw/resumenes_y_normativa/resum_provincies.pdf` | Provincias | 3 | 171.226 | 167.617 | 338.843 |
| `data/raw/resumenes_y_normativa/resum_comarques.pdf` | Comarcas | 33 | 171.226 | 167.617 | 338.843 |
| `data/raw/resumenes_y_normativa/Resum_municipis_GVA.pdf` | Localidades | 531 (530 armonizadas) | 171.226 | 167.617 | 338.843 |

### 4. Tabla normativa de asignación de unidades

- `data/raw/resumenes_y_normativa/anexoI_ley1_2024_cast.pdf`: **Anexo I de la Ley 1/2024**, que establece cuántas unidades escolares se configuran en la lengua más votada (`L-A`) y en la menos votada (`L-B`) en función del número total de líneas del nivel (de 1 a 10 unidades) y de los porcentajes obtenidos en la consulta.

### 5. Datos geográficos y socioeconómicos (cruce por municipio, barrio y sección censal)

En `data/raw/socioeconomico/` se conservan los ficheros oficiales para el cruce espacial y de renta:
- `centros_docentes_gva.csv`: Registro oficial de Centros Docentes de la Generalitat Valenciana (portal `dadesobertes.gva.es`), con coordenadas (`longitud`, `latitud`), código postal y régimen de titularidad para el 99,5 % de los centros de la consulta.
- `ine_adrh_2024_cv.csv`: Extracto del **Atlas de Distribución de Renta de los Hogares (ADRH, año 2024)** del Instituto Nacional de Estadística (tablas `30833` Alicante, `30962` Castellón y `31250` València), con renta neta media por persona y por hogar a nivel municipal, de distrito y de sección censal.
- `comarcas_cv_simplificado.json` y `municipios_cv_simplificado.json`: Delimitaciones territoriales oficiales del Institut Cartogràfic Valencià (WFS `terramapas.icv.gva.es/0105_Delimitaciones`, 33 comarcas y 542 municipios).
- `valencia_barrios.geojson`, `valencia_secciones.geojson` y `valencia_distritos_simplificado.json`: Capas oficiales del Geoportal del Ayuntamiento de València (88 barrios, 587 secciones censales y 19 distritos).
