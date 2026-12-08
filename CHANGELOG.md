# Changelog

[← README](README.md)

## 2026-12-08

### Cruce electoral (Les Corts 2023), conocimiento del valenciano (Censo BDT / ECEPOV 2021), efecto tijera en las 4 grandes ciudades, corrección cartográfica de La Plana Alta y enlaces sociales
- **Voto autonómico en Les Corts 2023 (`src/01b_socioeconomico.py`, `tablas 18` y `18b`, `09_corts2023_transversal.png`):** integración de las 3.510 secciones censales y 459 municipios. Identificación del **voto transversal al valenciano** en 108 de los 191 municipios con mayoría absoluta de `PP + Vox + Cs` en 2023 (56,5 %).
- **Conocimiento declarado del valenciano frente a elección escolar (`tablas 19` y `20`):** cruce con el Censo BDT (`C3D3293`, capacidad oral activa en las 33 comarcas y 239 municipios: 51,18 % autonómico frente al 50,53 % de voto) y con la `ECEPOV 2021` del INE (`tabla 55778`, 15 ciudades > 50.000 hab.).
- **Efecto tijera por sección censal en las 4 grandes ciudades (`tabla 17`, `08_tijera_4ciudades.png`):** enlace espacial UTM (`EPSG:25830`) de los 1.728 centros geolocalizados con su sección censal, demostrando que la renta del barrio amplía la brecha entre red pública y concertada en **València**, **Castelló de la Plana**, **Elx** y **Alacant**.
- **Corrección cartográfica y de homónimos provinciales:** restauración íntegra del contorno continental de **La Plana Alta** (excluido por error al recortar las Columbretes con un umbral de longitud demasiado bajo) y de los micromunicipios de *Emperador* y *Llocnou de la Corona*; desambiguación por prefijo provincial (`03`/`12`/`46`) de localidades homónimas (*La Cañada* y *Puçol*).
- **Web interactiva (`web/`):** nueva sección interactiva **Ideología y conocimiento del idioma** (gráfico de dispersión interactivo de 459 municipios y 33 comarcas con cuadrantes 50/50 + comparativa censal/ECEPOV), selector del efecto tijera en las 4 grandes ciudades, nuevas capas en el mapa municipal/comarcal (`% voto derecha Corts 2023`, `% Compromís 2023` y `% sabe hablar valenciano`) y enlaces del autor a X/Twitter, Bluesky y Substack.

### Nueva sección interactiva en la web: foco en la provincia de Castelló y Castelló de la Plana
- **Sección 7 en `web/` (`#castello`):** mapa coroplético exclusivo de la provincia de Castelló (8 comarcas y 135 municipios alternando voto, renta 2024 y `% población extranjera`, con recorte de los islotes de las Columbretes para maximizar la escala continental), ranking de las 15 mayores localidades con análisis del «caso Betxí» (movilidad escolar hacia centros concertados supracomarcales), **doble mapa espacial de los 58 centros de Castelló de la Plana y el Grau** (*Red pública* vs. *Privada/concertada*), gráficos por subtipo jurídico y código postal (`12001`–`12006` y `12100`) y tabla interactiva filtrable de los 58 centros conectada a las fichas curso a curso.
- Nuevas tablas analíticas `15_castello_principales_localidades` y `16_castello_plana_redes` e incorporación al informe en `output/informe.md`.
- Limpieza de ficheros laterales `.metadata.json` y duplicados temporales en el repositorio.

### Rediseño del mapa de València, cooperativas de enseñanza y demografía INE 2024
- **Nuevo mapa dual de València ciudad (`web/graficos.js`, `web/app.js`):** dos mapas lado a lado (*Red pública* vs. *Privada/concertada*) sobre contorno neutro sin mezclar escalas de color, más vistas coropléticas limpias por **19 distritos** (con etiquetas numéricas) y por **88 barrios** para renta, voto público, voto concertado, brecha y `% población extranjera`.
- **Nuevos cruces de variables (`src/01b_socioeconomico.py`, `src/02_analisis_tablas.py`):**
  - **Subtipo jurídico en la concertada:** las 29 cooperativas de enseñanza alcanzan un 55,8 % de valenciano (casi como la pública), frente al 29,5 % en los 205 concertados religiosos y 27,4 % en los 135 mercantiles/laicos (`tabla 13`).
  - **Población extranjera (INE 2024):** en los municipios de mayor proporción de población extranjera (Q4), el valenciano cae al 42,2 % frente al 59,5 % en Q2 (`tabla 14`); en València ciudad el efecto tijera de la renta persiste al controlar por `% extranjera` y edad media ($R^2 = 0,417$).

### Cruce socioeconómico (INE ADRH 2024) y mapas interactivos SVG
- `src/01b_socioeconomico.py`: cruce espacial exacto de los centros docentes (coordenadas GVA) con las delimitaciones municipales (ICV), los 88 barrios, 19 distritos y 587 secciones censales de València ciudad, y el Atlas de Distribución de Renta de los Hogares 2024 del INE.
- Nuevas tablas analíticas (`10_renta_municipal_cv`, `11_valencia_distritos_renta`, `12_valencia_cuartiles_barrio_ols`) y gráfico `07_renta_valencia_barrios.png`: identificación del «efecto tijera» en València ciudad (la concertada cae del 25 % al 11,8 % al subir la renta del barrio, mientras la pública sube del 45 % al 64 %, ampliando la brecha de 20,4 a 43,0 puntos).
- Mapas interactivos en SVG puro en `web/graficos.js`: mapa coroplético de la Comunitat Valenciana (33 comarcas y 542 municipios, alternando voto y renta 2024) y mapa de los distritos y 209 centros de València ciudad con clic directo a la ficha curso a curso.

## 2026-12-07

### Web: activación de GitHub Actions en Pages y fichas interactivas curso a curso
- Configuración de GitHub Pages cambiada de `legacy` (raíz de `main`, que servía el `README.md` plano) a `workflow` (`.github/workflows/pages.yml` → carpeta `web/`).
- Nuevo explorador interactivo con gráficos dinámicos al pulsar cualquier localidad (comparativa visual de todos los colegios e institutos del municipio) o cualquier centro educativo (gráfico curso a curso de `2INF` a `3ESO` y envío directo al simulador del Anexo I).
- Nuevos selectores para reordenar comarcas por volumen de votos y explorar las 118 localidades mixtas por magnitud de brecha o provincia.

### Web interactiva para GitHub Pages (`web/`)
- Creación de la publicación web siguiendo el diseño editorial y la arquitectura SVG sin dependencias de `afiliacion-sindical` (modo claro y oscuro automáticos, índice fijo, notas metodológicas, selectores interactivos y tooltips táctiles/ratón).
- Siete secciones narrativas con gráficos interactivos: resultado global y provincial, explorador de las 33 comarcas (filtrable por provincia y predominio lingüístico), gradiente por tamaño urbano y áreas metropolitanas, brecha entre red pública y concertada-privada, descomposición de la evolución de Infantil a ESO, distribución por aulas según los umbrales del Anexo I (más escuela rural CRA) y **buscador instantáneo de las 530 localidades y los 1.753 centros educativos**.
- `src/05_miniatura.py` genera `web/miniatura.png` (1200 × 630 px) para Open Graph y X (`summary_large_image`).
- `.github/workflows/pages.yml` configurado para publicar automáticamente `web/` en `https://poloigithub.github.io/consulta-llengua/`.

### Análisis estadístico, tablas e informe (`src/02`, `src/03`, `output/`)
- Nueve tablas analíticas en CSV y Markdown (`output/tablas/01` a `09`) y seis gráficos estáticos (`output/graficos/01` a `06`).
- Estimación de la brecha intra-localidad entre escuela pública y privada-concertada en las 118 localidades con presencia de ambas redes (+31,72 puntos a favor del valenciano en la pública).
- Descomposición de la caída bruta del valenciano entre Infantil/Primaria y la ESO: identificación del efecto composición por concentración de IES comarcales y aumento del peso relativo de centros concertados en secundaria (del 25 % al 46,5 % de los cursos).
- Análisis de los 46 Centros Rurales Agrupados (138 aularios) por ámbito lingüístico (`V` vs. `C`) y verificación cruzada del voto mayoritario al valenciano en municipios rurales de La Serranía y Alto Palancia.
- Redacción del informe completo en [`output/informe.md`](output/informe.md).

### Descarga, extracción, limpieza y validación (`src/00`, `src/01`, `docs/`)
- Descarga de los 24 ficheros oficiales publicados por la Conselleria en `https://portal.edu.gva.es/consulta/es/resultados/` y generación de sumas criptográficas en `data/raw/SHA256SUMS`.
- Extracción automatizada de los 3 resúmenes territoriales en PDF (`338.843` votos), los 9 libros `.xls` por provincia y etapa (`14.489` registros de `1.753` centros) y `CRA3.xlsx` (`1.009` registros en `138` aularios).
- Detección y armonización de la partición oficial `CASTELLÓ DE LA PLANA` / `CASTELLÓN DE LA PLANA` (9.266 + 3.262 = 12.528 votos) y control de no duplicación de los 46 CRA entre tablas generales y tabla de aularios.
- Documentación completa en [`docs/fuentes.md`](docs/fuentes.md), [`docs/metodologia.md`](docs/metodologia.md), [`docs/variables.md`](docs/variables.md), [`docs/decisiones.md`](docs/decisiones.md) y [`docs/validacion.md`](docs/validacion.md).
