# Diccionario de variables

[← README](../README.md) · [Fuentes](fuentes.md) · [Metodología](metodologia.md) · [Decisiones](decisiones.md) · [Validación](validacion.md)

Todas las tablas limpias generadas por `src/01_extraer_y_limpiar.py` se guardan en `data/processed/` en formato CSV codificado en UTF-8.

## 1. `votos_por_provincia.csv` (3 filas)

| Variable | Tipo | Descripción |
|---|---|---|
| `provincia` | texto | Denominación bilingüe oficial (`Alacant/Alicante`, `Castelló/Castellón`, `València/Valencia`). |
| `votos_valenciano` | entero | Votos válidos emitidos a favor del valenciano como lengua base. |
| `votos_castellano` | entero | Votos válidos emitidos a favor del castellano como lengua base. |
| `votos_totales` | entero | Suma `votos_valenciano + votos_castellano`. |
| `pct_valenciano` | decimal | Porcentaje de votos a valenciano (`0` a `100`, 2 decimales). |
| `pct_castellano` | decimal | Porcentaje de votos a castellano (`0` a `100`, 2 decimales). |

## 2. `votos_por_comarca.csv` (33 filas)

| Variable | Tipo | Descripción |
|---|---|---|
| `provincia` | texto | Provincia a la que pertenece la comarca. |
| `comarca` | texto | Nombre de la demarcación comarcal según `resum_comarques.pdf` (incluye `Valencia` ciudad separada de `L'Horta Nord` y `L'Horta Sud`). |
| `predominio_comarca` | texto | Predominio lingüístico legal de los municipios de la comarca según la LUEV 4/1983: `Valenciano` (22), `Castellano` (10) o `Mixta` (1, *El Vinalopó Mitjà*). |
| `votos_valenciano` | entero | Votos válidos a valenciano en la comarca. |
| `votos_castellano` | entero | Votos válidos a castellano en la comarca. |
| `votos_totales` | entero | Total de votos válidos en la comarca. |
| `pct_valenciano` | decimal | Porcentaje de votos a valenciano. |
| `pct_castellano` | decimal | Porcentaje de votos a castellano. |

## 3. `votos_por_localidad.csv` (531 filas) y `votos_por_localidad_armonizada.csv` (530 filas)

| Variable | Tipo | Descripción |
|---|---|---|
| `provincia` | texto | Provincia (`Alacant/Alicante`, `Castelló/Castellón`, `València/Valencia`). |
| `localidad` | texto | Nombre de la localidad en mayúsculas. En la versión armonizada se unifican `CASTELLÓ DE LA PLANA` y `CASTELLÓN DE LA PLANA` en `CASTELLÓ DE LA PLANA`. |
| `votos_valenciano` | entero | Votos válidos a valenciano en la localidad. |
| `votos_castellano` | entero | Votos válidos a castellano en la localidad. |
| `votos_totales` | entero | Total de votos válidos en la localidad. |
| `pct_valenciano` | decimal | Porcentaje de votos a valenciano (recalculado exactamente tras armonizar). |
| `pct_castellano` | decimal | Porcentaje de votos a castellano. |

## 4. `resultados_centros_cursos.csv` (14.489 filas)

| Variable | Tipo | Descripción |
|---|---|---|
| `provincia` | texto | Provincia (`Alacant`, `Castelló`, `València`). |
| `comarca` | texto | Comarca del centro educativo. |
| `localidad_original` | texto | Localidad literal publicada en el fichero `.xls`. |
| `localidad` | texto | Localidad armonizada (`CASTELLÓN DE LA PLANA` → `CASTELLÓ DE LA PLANA`). |
| `cod_centro` | texto (8 dígitos) | Código oficial de centro docente (con cero inicial conservado: `03...`, `12...`, `46...`). |
| `nombre_centro` | texto | Denominación oficial del centro en la tabla de resultados. |
| `titularidad` | texto | `Público` o `Privado/Concertado`. |
| `tipo_centro` | texto | Subtipo inferido: `Público (CEIP / EI)`, `Público (IES / Sección)`, `Público (CRA)` o `Privado / Concertado`. |
| `nivel` | texto | Etapa educativa: `INF` (Infantil), `PRI` (Primaria) o `ESO` (Secundaria Obligatoria). |
| `curso` | texto | Nivel concreto objeto de consulta: `2INF`, `3INF`, `4INF`, `5INF`, `1PRI`..`6PRI`, `1ESO`..`3ESO`. |
| `orden_curso` | entero | Índice numérico secuencial de `1` (`2INF`) a `13` (`3ESO`) para ordenar series longitudinales. |
| `pct_valenciano` | decimal | Porcentaje de votos a lengua base valenciano en ese centro y curso (`0` a `100`). |
| `pct_castellano` | decimal | Porcentaje de votos a lengua base castellano en ese centro y curso (`0` a `100`). |
| `fichero_origen` | texto | Nombre del archivo `.xls` del que procede la fila. |

## 5. `resultados_cra_aularios.csv` (1.009 filas)

| Variable | Tipo | Descripción |
|---|---|---|
| `provincia` | texto | Provincia (`ALICANTE`, `CASTELLÓN`, `VALENCIA`). |
| `municipio_cra` | texto | Municipio sede de la dirección del CRA. |
| `cod_centro` | texto (8 dígitos) | Código oficial del CRA matriz (coincide con los 46 CRA de `resultados_centros_cursos.csv`). |
| `nombre_centro` | texto | Denominación específica del CRA (`CRA AZAHAR`, `CRA EL SABINAR`, etc.). |
| `curso` | texto | Curso (`2INF` a `6PRI`). |
| `ambito_linguistico` | texto | Predominio lingüístico legal del aulario: `V` (valenciano) o `C` (castellano). |
| `cod_aulario` | texto (8 dígitos) | Código específico del aulario municipal integrado en el CRA. |
| `tipo_aulario` | texto | Tipología administrativa del aulario. |
| `localidad_aulario` | texto | Localidad donde se ubica físicamente el aulario. |
| `municipio_aulario` | texto | Municipio al que pertenece el aulario. |
| `pct_valenciano` | decimal | Porcentaje de votos a lengua base valenciano en ese aulario y curso. |
| `pct_castellano` | decimal | Porcentaje de votos a lengua base castellano en ese aulario y curso. |
| `nivel` | texto | Etapa derivada (`INF` o `PRI`). |
| `orden_curso` | entero | Orden secuencial del curso (`1` a `10`). |
