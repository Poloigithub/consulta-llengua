# Consulta de la lengua base en la Comunitat Valenciana

Análisis empírico, base de datos limpia y web interactiva sobre los resultados oficiales de la consulta a las familias para la elección de la lengua base escolar (valenciano o castellano) en la Comunitat Valenciana (Ley 1/2024 y Orden 2/2025, con efectos en el curso 2025-2026).

- **Web interactiva (GitHub Pages):** <https://poloigithub.github.io/consulta-llengua/>
- **Informe completo en Markdown:** [`output/informe.md`](output/informe.md)
- **Documentación metodológica:** [`docs/fuentes.md`](docs/fuentes.md) · [`docs/metodologia.md`](docs/metodologia.md) · [`docs/variables.md`](docs/variables.md) · [`docs/decisiones.md`](docs/decisiones.md) · [`docs/validacion.md`](docs/validacion.md)
- **Historial de cambios:** [`CHANGELOG.md`](CHANGELOG.md)

## Principales conclusiones

1. **Un empate autonómico casi perfecto que esconde tres mapas opuestos.** Sobre **338.843 votos válidos**, el valenciano obtiene **171.226 votos (50,53 %)** y el castellano **167.617 votos (49,47 %)**: apenas **3.609 papeletas** (1,07 puntos) de diferencia. Sin embargo, ese equilibrio global nace de sumar tres provincias muy distintas: **Castelló** elige mayoritariamente valenciano (**70,50 %**), **València** lo hace por un margen moderado (**57,84 %**) y **Alacant** se inclina por el castellano (**65,89 %**, aportando casi la mitad de todo el voto en castellano de la comunidad).
2. **El gradiente urbano y el contraste entre capitales y áreas metropolitanas.** El valenciano es mayoritario en **369 de las 530 localidades armonizadas (69,6 %)** y alcanza el **66,7 %** en los municipios de menos de 100 votos, el **62,8 %** entre 100 y 499 votos y el **60,6 %** entre 500 y 1.999 votos. En cambio, en las cuatro ciudades de más de 10.000 votos cae al **34,8 %** conjunto: **16,55 % en Alacant**, **34,26 % en València** y **42,79 % en Elx** (con **Castelló de la Plana** como única gran capital de mayoría valenciana, **60,70 %**). El contraste es especialmente marcado entre la ciudad de València (**34,3 %**) y su propio cinturón metropolitano (**64,9 % en L'Horta Sud**, **55,3 % en L'Horta Nord** y **59,4 % en El Camp de Túria**).
3. **La brecha más profunda dentro de cada ciudad: +31,7 puntos entre pública y concertada-privada.** El promedio de voto al valenciano por curso es del **59,91 %** en los 1.384 centros públicos frente al **30,30 %** en los 369 centros privados-concertados. Comparando exclusivamente **dentro de las mismas 118 localidades que tienen ambas redes**, la escuela pública supera a la privada-concertada en **+31,72 puntos de media** (+34,5 p. en València ciudad, +34,3 p. en Elx, +43,5 p. en Sagunt y +41,9 p. en Alcoi).
4. **La caída de Infantil a la ESO es un efecto de composición, no de edad.** A primera vista, el promedio bruto por curso baja del **55,27 %** en Infantil de 3 años (`3INF`) al **44,48 %** en la ESO (-10,8 puntos). Pero esa caída se debe casi por completo a que en la ESO los ~1.000 colegios públicos se concentran en 368 institutos comarcales mientras casi todos los centros concertados continúan, elevando el peso de la concertada del **25 %** de los cursos en Primaria al **46,5 %** en la ESO. Comparando la red pública dentro de los mismos municipios que tienen instituto, Primaria (**57,58 %**) y ESO (**57,44 %**) son prácticamente idénticas.
5. **Sorpresa en la escuela rural del interior castellanohablante.** En los Centros Rurales Agrupados (`CRA3.xlsx`) situados en municipios de predominio lingüístico legal castellano (`Ámbito C`), el valenciano alcanza una media del **43,01 %** por curso, y en la comarca de **La Serranía** llega a ganar en votos (**51,97 %** valenciano), con mayorías claras en pueblos como *Bugarra* (84,0 %), *Aras de los Olmos* (75,0 %), *Alcublas* (74,1 %), *Alpuente* (67,9 %), *Casas Bajas* (87,5 %) o *Sot de Ferrer* (100 %).

## Estructura del repositorio

| Ruta | Contenido |
|---|---|
| `data/raw/` | Los 24 ficheros oficiales descargados de `portal.edu.gva.es` (10 Excel, 10 PDF de centros, 3 PDF de resúmenes territoriales y el Anexo I de la Ley 1/2024) + `SHA256SUMS`. |
| `data/processed/` | Cinco tablas CSV limpias, tipadas y validadas (provincias, comarcas, localidades literales y armonizadas, `centro × curso` y `CRA × aulario × curso`). |
| `src/00`–`05` | Pipeline reproducible en Python: descarga/verificación, extracción y limpieza, tablas analíticas, gráficos PNG, generación de `web/datos.js` y miniatura Open Graph. |
| `output/tablas/` | Nueve tablas analíticas en doble formato (`.csv` y `.md`). |
| `output/graficos/` | Seis gráficos estáticos PNG de alta resolución para el informe. |
| `output/informe.md` | Informe analítico completo en Markdown. |
| `docs/` | Documentación detallada de fuentes, metodología, variables, registro de decisiones y validación cruzada. |
| `web/` | Aplicación web estática sin dependencias externas lista para GitHub Pages (incluye buscador de las 530 localidades y 1.753 centros). |
| `.github/workflows/pages.yml` | Despliegue automático de `web/` en GitHub Pages en cada push a `main`. |

## Instalación y reproducción

Con [uv](https://docs.astral.sh/uv/) o cualquier entorno Python ≥ 3.9:

```bash
uv venv --python 3.11 .venv
uv pip install --python .venv/bin/python -r requirements.txt
```

Para ejecutar todo el pipeline de principio a fin (verificación de ficheros, limpieza, validación cruzada, tablas, gráficos, `web/datos.js` y `web/miniatura.png`):

```bash
./run_pipeline.sh
```

| Script | Paso | Salida principal |
|---|---|---|
| `src/00_descargar_datos.py` | Descarga (si faltan) y verificación SHA-256 de los 24 ficheros oficiales | `data/raw/SHA256SUMS` |
| `src/01_extraer_y_limpiar.py` | Extracción de Excel y PDF, armonización y validación matemática | `data/processed/*.csv` |
| `src/02_analisis_tablas.py` | Cálculo de las 9 tablas analíticas | `output/tablas/01..09.{csv,md}` |
| `src/03_graficos_estaticos.py` | Gráficos estáticos para el informe escrito | `output/graficos/01..06.png` |
| `src/04_web.py` | Compilación de series y buscador de localidades/centros | `web/datos.js` |
| `src/05_miniatura.py` | Tarjeta de previsualización (1200 × 630 px) para redes sociales | `web/miniatura.png` |
