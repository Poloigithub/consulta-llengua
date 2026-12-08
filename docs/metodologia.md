# Metodología

[← README](../README.md) · [Fuentes](fuentes.md) · [Variables](variables.md) · [Decisiones](decisiones.md) · [Validación](validacion.md)

## 1. Dos unidades de análisis distintas: votos frente a cursos

La distinción metodológica central de este estudio —y el error más frecuente al interpretar los datos publicados por la Conselleria— es que existen **dos unidades de observación con propiedades distintas**:

1. **Votos individuales agregados por territorio** (`resum_provincies.pdf`, `resum_comarques.pdf`, `Resum_municipis_GVA.pdf`): recogen las **338.843 papeletas válidas** emitidas por los representantes legales del alumnado (`171.226` a valenciano y `167.617` a castellano). Todas las tasas autonómicas, provinciales, comarcales y por localidad o tamaño urbano de este proyecto se calculan **exactamente sobre votos emitidos** ($\sum V_{\text{val}} / \sum V_{\text{tot}}$).
2. **Porcentajes por centro y curso** (`INF_*.xls`, `PRI_*.xls`, `ESO_*.xls` y `CRA3.xlsx`): recogen **14.489 registros de `centro × curso`** (de 2 años de Infantil a 3.º de ESO en 1.753 centros), pero **sin publicar el número de votos ni de alumnos matriculados en cada curso**. En consecuencia, un curso rural con 6 votos pesa igual en la tabla por centros que un curso urbano de cuatro líneas con 100 votos.

Por esta razón:
- Nunca se presenta la media simple de los 14.489 cursos (**51,78 %** de valenciano) como sustituto del resultado electoral en votos (**50,53 %**).
- Cuando se analizan dimensiones que solo existen en los ficheros por centro (**titularidad pública frente a privada-concertada**, **evolución entre cursos de Infantil a ESO** y **grado de consenso o división en las aulas**), se explicita siempre que la unidad es el **promedio por curso (`centro × curso`)** y se aplican controles de composición geográfica e intra-municipal para evitar sesgos ecológicos.

## 2. Armonización territorial y detección de duplicidades

Al cruzar las 531 filas de `Resum_municipis_GVA.pdf` con los códigos postales y localidades de los ficheros Excel se detectaron dos particularidades de la publicación oficial:

1. **Son localidades (núcleos/pedanías con centro escolar), no solo municipios INE**: el propio portal rotula el enlace como *«Por localidades – PDF»* aunque el archivo se llame `Resum_municipis_GVA.pdf`. Por ello aparecen desglosadas entidades singulares como *El Altet*, *Las Bayas*, *Algoda-Matola*, *Grau de Castelló* o *Castellar-Oliveral*.
2. **Partición bilingüe de Castelló de la Plana**: la capital de la Plana Alta aparece dividida en dos filas distintas tanto en el PDF de localidades como en las hojas Excel de centros:
   - `CASTELLÓ DE LA PLANA`: 5.649 votos valenciano y 3.617 castellano (9.266 votos; 60,96 % valenciano).
   - `CASTELLÓN DE LA PLANA`: 1.956 votos valenciano y 1.306 castellano (3.262 votos; 59,96 % valenciano).
   - Al tratarse de la misma ciudad (con centros adscritos a una u otra grafía administrativa), `src/01_extraer_y_limpiar.py` conserva el fichero literal (`votos_por_localidad.csv`, 531 filas) y genera la tabla armonizada (`votos_por_localidad_armonizada.csv`, **530 localidades**), donde **Castelló de la Plana suma 12.528 votos (60,70 % valenciano)** y pasa al grupo de las cuatro grandes urbes de más de 10.000 votos junto con València, Alacant y Elx.

## 3. Clasificación de la titularidad de los centros

Los ficheros de resultados de la consulta incluyen el código oficial de 8 dígitos y la denominación del centro, pero no una columna explícita de titularidad. La red escolar se clasifica de forma determinista a partir de la nomenclatura oficial normalizada del Registro de Centros Docentes de la GVA:

- **Red pública (1.384 centros; 10.545 cursos)**:
  - `CEIP`, `CEI`, `CEP`, `EI` y `CENTRE PÚBLIC INTEGRAT` → Infantil y Primaria pública (9.004 cursos).
  - `IES`, `IESO`, `SECCIÓ DE L'IES` / `SECCIÓN DEL IES` y `SECCIÓ EDUCACIÓ SECUNDÀRIA` → Secundaria pública (1.088 cursos).
  - `CRA` → Centros Rurales Agrupados públicos (453 cursos en la tabla agregada; 1.009 en la tabla por aularios).
- **Red privada / concertada (369 centros; 3.944 cursos)**:
  - `CENTRE PRIVAT`, `CENTRE PRIV.` y `CENTRE INTEGRAT UNIÓN MUSICAL DE LIRIA`. Los datos de la consulta no separan centros privados concertados de privados puros, si bien la consulta de la Ley 1/2024 se celebró únicamente en centros sostenidos con fondos públicos (públicos y privados concertados).

## 4. Estimación de la brecha intra-localidad entre redes

Como los centros privados-concertados se concentran mucho más en las grandes ciudades —donde el voto al castellano es mayor—, comparar la media autonómica bruta de la pública (**59,91 %** de valenciano) con la de la concertada (**30,30 %**, diferencia bruta de **+29,61 puntos**) podría mezclar efecto red y efecto ciudad.

Para aislar el efecto de la red escolar del efecto geográfico se restringe la comparación a las **118 localidades mixtas** que cuentan simultáneamente con al menos un centro público y un centro privado-concertado en la consulta, calculando para cada localidad $m$:

$$\Delta_m = \overline{\%Val}_{\text{Público}, m} - \overline{\%Val}_{\text{Concertado}, m}$$

La brecha media intra-localidad ($\overline{\Delta}_m$) asciende a **+31,72 puntos porcentuales** (con ventaja de la red pública sobre la concertada en **108 de las 118 localidades mixtas**, el 91,5 %), demostrando que la fractura por titularidad no es un artefacto urbano sino una diferenciación interna dentro de los mismos municipios.

## 5. Descomposición del cambio entre Infantil, Primaria y ESO

El promedio bruto de voto al valenciano por curso desciende del **62,56 %** en 2 años (`2INF`) y **55,27 %** en 3 años (`3INF`) hasta el **44,48 %** en la ESO (`1ESO`–`3ESO`). Para separar cuánto se debe a preferencias distintas según la edad del alumnado y cuánto a un **efecto de composición de centros** (paradoja de agregación), se calculan dos paneles balanceados:

1. **Panel territorial público (municipios con IES)**: compara Infantil, Primaria y ESO únicamente dentro de la red pública de aquellas localidades que disponen de instituto público de secundaria (excluyendo pequeños municipios que tienen CEIP o CRA pero cuyo alumnado se desplaza a otra localidad en la ESO).
2. **Panel longitudinal de centros integrados (294 centros con las tres etapas)**: compara Infantil, Primaria y ESO dentro de los mismos códigos de centro que imparten las tres etapas educativas.

## 6. Cruce espacial por sección censal, voto autonómico (Corts 2023) y competencia lingüística

En `src/01b_socioeconomico.py` se amplía el análisis contextual en tres planos:

1. **Efecto tijera intra-urbano en las cuatro grandes ciudades (> 10.000 votos):** mediante intersección punto-en-polígono en coordenadas UTM (`EPSG:25830`) sobre las 3.510 secciones censales de la Comunitat Valenciana, cada centro educativo geolocalizado (`1.728` de `1.753`) recibe la renta neta media por persona (INE ADRH 2024), el porcentaje de población extranjera y el voto en Corts 2023 de su sección censal. Dividir los centros de **València (209)**, **Alacant (98)**, **Elx (72)** y **Castelló de la Plana (57)** por la mediana local de renta de sus secciones censales permite contrastar si la divergencia entre red pública y privada-concertada conforme sube la renta del barrio es exclusiva de València o una regularidad general de las grandes urbes valencianas.
2. **Alineamiento ideológico frente a voto transversal (Elecciones a Les Corts 2023):** los votos a candidaturas de mayo de 2023 se agregan por sección censal, municipio INE (`459` municipios con consulta) y comarca (`33` demarcaciones), agrupando el bloque de derecha (`PP + Vox + Cs`) y el de izquierda (`PSPV-PSOE + Compromís + Unides Podem-EUPV`). Se identifica específicamente el cuadrante de **voto transversal al valenciano**: municipios donde `PP + Vox + Cs > 50 %` en 2023 y, sin embargo, el valenciano supera el `50 %` en la consulta escolar de 2025.
3. **Competencia declarada en valenciano frente a elección escolar:** se utilizan de forma complementaria dos métricas censales con definiciones distintas y bien delimitadas:
   - **Capacidad oral activa (`% sabe hablar`, Censo BDT `C3D3293`, población de 3+ años):** suma de *«Lo sabe hablar»*, *«Lo sabe hablar y leer»* y *«Lo sabe hablar, leer y escribir»* sobre la población total de 3 o más años (excluyendo comprensión meramente pasiva). Permite calcular la brecha `% voto valenciano 2025 − % sabe hablar` en las 33 comarcas y 239 municipios.
   - **Competencia amplia post-escolarización (`ECEPOV 2021`, INE tabla `55778`, 15 ciudades > 50.000 hab.):** recoge a quienes declaran hablar valenciano *«bien o con dificultad»*, expresado como ratio sobre los hablantes de castellano de la misma ciudad en la encuesta.

## 7. Limitaciones

- **Sin censo ni abstención**: la Conselleria publicó los votos válidos emitidos a cada lengua, pero no el censo de familias convocadas por centro o municipio ni la tasa de participación detallada en estos ficheros.
- **Sin tamaño de grupo por centro y curso**: al disponer solo de porcentajes en `centro × curso` y no del número exacto de unidades ofertadas por cada centro en 2025-2026, el análisis del Anexo I caracteriza la distribución de los cursos respecto a los umbrales legales (12,5 %, 16,67 %, 25 %, 50 %, 75 %, 83,33 %, 87,5 %), pero no predice la matrícula administrativa final de cada colegio concreto.
- **Libertad de elección de centro y desfase temporal censal**: las características de la sección censal reflejan el entorno residencial inmediato del colegio (no necesariamente el domicilio de todas las familias matriculadas, especialmente en centros concertados supracomarcales como el caso de *Betxí*), y el desglose municipal completo de capacidad oral activa del BDT corresponde al Censo 2011 (complementado en las 15 grandes ciudades con la ECEPOV 2021 del INE).
- **Efectos jurídicos diferenciados por predominio lingüístico**: conforme al artículo 14 de la Orden 2/2025 y al artículo 8 de la Ley 1/2024, la tabla del Anexo I determina directamente las unidades por lengua base en los municipios de predominio lingüístico valenciano, mientras que en los municipios de predominio lingüístico castellano rige el régimen específico del artículo 8 de la Ley 1/2024 (con posibilidad de habilitar unidades en valenciano si existe demanda suficiente).
