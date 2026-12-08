# Registro de decisiones

[← README](../README.md) · [Fuentes](fuentes.md) · [Metodología](metodologia.md) · [Variables](variables.md) · [Validación](validacion.md)

Formato: fecha · qué se decide · por qué · alternativas descartadas.

---

### 2026-12-07 · Versionado de los ficheros oficiales en `data/raw/`

- **Qué:** a diferencia de proyectos con microdatos sujetos a registro individual (como ESS o CIS), aquí se conservan en el repositorio tanto el script de descarga (`src/00_descargar_datos.py`) como los 24 ficheros públicos originales en `data/raw/` junto a `SHA256SUMS`.
- **Por qué:** son datos administrativos públicos de resultados agregados (5,1 MB en total) alojados en un subportal temporal de WordPress (`/consulta/es/resultados/`) que habitualmente se retira o archiva en cursos posteriores. Versionarlos garantiza reproducibilidad permanente sin depender de la disponibilidad futura del servidor.
- **Alternativa descartada:** excluir `data/raw/` en `.gitignore` y obligar a descargar de nuevo en cada clon.

### 2026-12-07 · Separación estricta entre totales de votos (PDF) y medias de cursos (Excel)

- **Qué:** todas las cifras territoriales (Comunitat Valenciana, provincias, comarcas, localidades y tramos de tamaño urbano) se calculan sobre los **votos individuales exactos** extraídos de los tres PDF de resumen (`338.843` votos), mientras que los cruces por titularidad, curso y polarización en el aula se calculan sobre los **14.489 registros de `centro × curso`** de los ficheros Excel, advirtiendo explícitamente del cambio de unidad.
- **Por qué:** los libros Excel por centro y curso solo contienen porcentajes (`% VOTOS VALENCIANO`, `% VOTOS CASTELLANO`) sin denominador de votos por aula. Promediar cursos sin ponderar sobreestima ligeramente el valenciano (`51,78 %` frente al `50,53 %` real en votos) porque los colegios rurales y de municipios pequeños tienen menos alumnos por curso y votan más valenciano.
- **Alternativa descartada:** imputar votos por aula dividiendo los votos de la localidad a partes iguales entre todos los cursos del municipio (introduciría un sesgo artificial grave en localidades con colegios públicos de una línea y concertados de tres o cuatro líneas).

### 2026-12-07 · Armonización de `CASTELLÓ DE LA PLANA` y `CASTELLÓN DE LA PLANA`

- **Qué:** se crea `votos_por_localidad_armonizada.csv` (530 localidades) unificando las filas `CASTELLÓ DE LA PLANA` (9.266 votos; 60,96 % valenciano) y `CASTELLÓN DE LA PLANA` (3.262 votos; 59,96 % valenciano), al tiempo que se conserva `votos_por_localidad.csv` (531 filas) con la transcripción literal del PDF oficial y `localidad_original` en la tabla de centros.
- **Por qué:** la inspección de códigos de centro mostró que la Conselleria dividió accidentalmente los centros del casco urbano de la capital castellonense según la grafía con que figuraba su localidad en el registro administrativo (`CASTELLÓ DE LA PLANA` vs. `CASTELLÓN DE LA PLANA`, mientras que *Grau de Castelló* aparece aparte con 828 votos). Sin armonizar, Castelló quedaba artificialmente por debajo del umbral de 10.000 votos (9.266 + 3.262 = **12.528 votos**, cuarta ciudad por volumen electoral).
- **Alternativa descartada:** agregar también las pedanías como *Grau de Castelló*, *El Altet* o *Castellar-Oliveral* dentro de sus municipios matrices (se mantienen como localidades diferenciadas porque así las define explícitamente la publicación «Por localidades» y permite estudiar el comportamiento propio de cada núcleo).

### 2026-12-07 · No duplicar los CRA al analizar el total de centros

- **Qué:** los 46 Centros Rurales Agrupados se analizan dentro del universo general a través de sus 453 filas en `resultados_centros_cursos.csv` y se estudian en detalle (desglosados en sus 138 aularios municipales y por ámbito lingüístico `V`/`C`) en una tabla independiente (`resultados_cra_aularios.csv`), sin concatenar ambos ficheros.
- **Por qué:** la comprobación de códigos de centro (`cod_centro`) demostró un solapamiento del 100 % (46 de 46 CRA): `CRA3.xlsx` no añade centros nuevos, sino el desglose por aulario municipal de los mismos 46 CRA que ya figuran agregados en `INF_*.xls` y `PRI_*.xls`. Concatenarlos habría contado dos veces el mundo rural.

### 2026-12-07 · Arquitectura de la web para GitHub Pages

- **Qué:** se adopta la misma arquitectura editorial sin dependencias externas pesadas de [`afiliacion-sindical`](https://poloigithub.github.io/afiliacion-sindical/): HTML semántico en una columna de lectura (`780 px`), CSS propio con soporte nativo para modo claro y oscuro (`prefers-color-scheme`), gráficos SVG generados en cliente (`web/graficos.js`), datos precalculados por Python (`src/04_web.py` → `web/datos.js`), tarjeta Open Graph (`src/05_miniatura.py` → `web/miniatura.png`) y despliegue automático mediante `.github/workflows/pages.yml`. Se añade además un buscador instantáneo en cliente para consultar cualquiera de las 530 localidades y de los 1.753 centros educativos.
- **Por qué:** carga instantánea (< 200 KB totales sin frameworks ni CDN externos), máxima legibilidad periodística en móvil y escritorio, accesibilidad SVG y mantenimiento 100 % reproducible desde `./run_pipeline.sh`.

### 2026-12-08 · Desambiguación provincial de localidades homónimas y recorte exclusivo de las Columbretes

- **Qué:** al agregar localidades de la consulta a municipios INE (`cod_ine`), el emparejamiento se clavea por `(prefijo_provincia, localidad)` en lugar de solo `localidad`; y en las capas cartográficas simplificadas se filtran únicamente los polígonos insulares cuya longitud mínima supera `0,55° E` (*Illes Columbretes*, `~0,68° E`), conservando íntegros los anillos continentales de *La Plana Alta* (hasta *Torreblanca*, `0,255° E`) y los micromunicipios de *Emperador* y *Llocnou de la Corona*.
- **Por qué:** existen dos pares homónimos entre Alicante y València (*La Cañada* en Alto Vinalopó vs. *La Cañada* de Paterna; pedanía *Puçol* de Elx vs. municipio de *Puçol* en L'Horta Nord), y un corte previo en `max(lon) > 0,25° E` eliminaba accidentalmente el contorno continental de *La Plana Alta*.
- **Alternativa descartada:** unir por cadena de texto sin provincia o mantener las Columbretes a 50 km de la costa (lo que encoge un 35 % la escala útil de la provincia de Castelló).

### 2026-12-08 · Doble indicador oficial para el conocimiento del valenciano (Censo BDT + INE ECEPOV 2021)

- **Qué:** se combinan la serie censal del Banc de Dades Territorial (`C3D3293`, *sabe hablar valenciano*, disponible para 240 municipios y las 33 comarcas) y la encuesta `ECEPOV 2021` del INE (`tabla 55778`, *habla bien o con dificultad*, disponible para las 15 ciudades de más de 50.000 habitantes), sin mezclarlas en una única columna.
- **Por qué:** miden umbrales sociolingüísticos complementarios. El Censo BDT mide fluidez oral activa (`51,18 %` autonómico, prácticamente idéntico al `50,53 %` de voto al valenciano en 2025), mientras que `ECEPOV 2021` incluye a quienes hablan «con dificultad» tras décadas de escolarización obligatoria (entre el 60 % y el 91 % en grandes ciudades), permitiendo cuantificar tanto el sobrecumplimiento escolar respecto al habla habitual como la distancia respecto a la competencia escolar pasiva.
- **Alternativa descartada:** imputar datos de `ECEPOV 2021` a municipios menores de 50.000 habitantes donde el INE no publica desagregación municipal.
