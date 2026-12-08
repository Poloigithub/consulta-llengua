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

### 5. Datos geográficos, socioeconómicos, electorales y sociolingüísticos

En `data/raw/socioeconomico/` se conservan los ficheros oficiales para los cruces espaciales, de renta, demografía, voto autonómico y competencia lingüística:
- `centros_docentes_gva.csv`: Registro oficial de Centros Docentes de la Generalitat Valenciana (portal `dadesobertes.gva.es`), con coordenadas (`longitud`, `latitud`), código postal, CIF y régimen de titularidad para el 99,5 % de los centros de la consulta.
- `ine_adrh_2024_cv.csv` e `ine_demo_2024_cv.csv`: Extractos del **Atlas de Distribución de Renta de los Hogares (ADRH, año 2024)** del Instituto Nacional de Estadística (tablas `30833`/`30840` Alicante, `30962`/`30969` Castellón y `31250`/`31257` València), con renta neta media por persona/hogar e indicadores demográficos (`% población extranjera`, edad media) a nivel municipal, de distrito y de sección censal.
- `centros_secciones_cv.csv`: Enlace espacial exacto (proyección `WGS84` → `EPSG:25830` UTM Zona 30N sobre la capa oficial `ca_seccion_censal` de `dadesobertes.gva.es`) que asigna cada centro docente de la Comunitat Valenciana a su sección censal de 10 dígitos (`cod_secc_10`, cubriendo 1.728 de los 1.753 centros de la consulta).
- `corts_2023_secciones_cv.csv`: Resultados oficiales de las **Elecciones a Les Corts Valencianes de mayo de 2023** por sección censal y municipio (portal de Datos Abiertos de la GVA, `resultados-elecciones-autonomicas-1-2023.csv`, compactado a las 3.510 secciones censales con votos a `PP`, `Vox`, `Cs`, `PSPV-PSOE`, `Compromís` y `Unides Podem-EUPV`).
- `bdt_conocimiento_valenciano_cv.csv`: Serie oficial del **Banc de Dades Territorial (Institut Valencià d'Estadística, GVA, consulta `C3D3293`)**, *Población de 3 o más años según el conocimiento del valenciano* (Censo de Población), para el total autonómico, las 3 provincias, las demarcaciones comarcales y 240 municipios.
- `ine_ecepov_2021_lenguas_mun50k.csv`: Tabla oficial `55778` de la **Encuesta de Características Esenciales de la Población y las Viviendas (INE ECEPOV 2021)**, *Personas que hablan bien o con dificultad cada lengua en municipios de más de 50.000 habitantes y capitales de provincia* (cubre las 15 mayores ciudades de la Comunitat Valenciana).
- `comarcas_cv_simplificado.json`, `municipios_cv_simplificado.json` y `castello_ciudad_contorno.json`: Delimitaciones territoriales oficiales del Institut Cartogràfic Valencià (WFS `terramapas.icv.gva.es/0105_Delimitaciones`, 33 comarcas y 542 municipios; se excluyen de la vista general los islotes de las Columbretes, a `lon > 0,55° E`, conservando íntegro el territorio continental de La Plana Alta y los micromunicipios de L'Horta).
- `valencia_barrios.geojson`, `valencia_secciones.geojson` y `valencia_distritos_simplificado.json`: Capas oficiales del Geoportal del Ayuntamiento de València (88 barrios, 587 secciones censales y 19 distritos).
