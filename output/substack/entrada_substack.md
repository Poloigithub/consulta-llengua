# ¿Qué votaron de verdad las familias en la consulta de la lengua base?

*Fuera de las comarcas castellanohablantes y de las grandes capitales —y muy especialmente en Castellón— arrasó el valenciano, la mayor brecha pasa por la red escolar y el barrio, y más de la mitad de los municipios donde ganaron PP y Vox votaron valenciano.*

---

Este análisis llega casi dos años tarde respecto a cuando se celebró la consulta en los colegios y, de hecho, es una entrada un poco extra que no tenía pensada en un principio. Ha salido porque estos días he estado probando **Antigravity**, la herramienta de Google, intentando replicar el flujo de análisis de datos y publicación web que normalmente hago en **Claude** (ha sido una buena forma de exprimirlo con un proyecto real de principio a fin, aunque ya adelanto veredicto: me sigo quedando con Claude y su modelo Opus).

La excusa me ha servido para quitarme una espina que tenía clavada desde entonces. Cuando salieron los resultados vi muchas lecturas de carácter estrictamente político —que está muy bien—, pero eché en falta un análisis a fondo bajando al detalle de los números. Fue una pena, porque rascar en los datos habría enriquecido muchísimo el propio análisis político de lo que pasó: descontando las zonas históricamente muy castellanohablantes (donde era lógico y normal el resultado) y las grandes capitales, en el resto del territorio —y sobre todo en la **provincia de Castellón**, que es la que más me toca— hubo un voto rotundo a favor del valenciano.

De hecho, creo que en las lecturas políticas de aquel momento no se llegó a valorar en toda su dimensión que aquella consulta fue **la primera gran derrota del gobierno valenciano de derechas frente a la sociedad civil organizada**, articulada colegio a colegio en torno a **Famílies pel Valencià**. Sin ese músculo previo en los centros seguramente no se entendería parte del arranque de lo que acabó siendo la **huelga indefinida del profesorado en 2026**; aunque, visto ahora, sigue costando entender —y fue una lástima— que no se echara mano de toda esa red de familias construida durante la consulta para socializar la huelga más allá de las salas de profesores.

Además, merece la pena dejar estos datos limpios y ordenados cara al futuro. Más allá de la intención evidente del Consell de pasar al castellano todas las líneas escolares posibles, la consulta fue también un **experimento sociológico** inédito: por primera vez se hizo una especie de referéndum directo a madres y padres para que eligieran cómo tenía que ser una parte de la educación de sus hijos e hijas. Hacer algo así por sistema sería un rollo insufrible, pero si algún día se repitiera con otras asignaturas o decisiones escolares seguramente nos llevaríamos más de una sorpresa.

---

En toda la Comunitat Valenciana se emitieron **338.843 votos válidos**: **50,53 % a favor del valenciano (171.226)** y **49,47 % a favor del castellano (167.617)**. Apenas **3.609 papeletas** de diferencia. Hemos querido mirar qué hay detrás de ese empate aparente.

### Cómo lo hemos hecho

Todos los datos son públicos y proceden de registros oficiales:

- **Conselleria d'Educació (GVA):** los 24 ficheros oficiales de la consulta, que recogen los 338.843 votos válidos en las 3 provincias, 33 comarcas y 530 localidades, más los porcentajes de **14.489 cursos en 1.753 centros educativos** (de Infantil de 2 años a 3.º de ESO y 138 aularios rurales CRA).
- **Renta, elecciones y uso real del idioma:** cruzamos las coordenadas de cada colegio con las **3.510 secciones censales** de la Comunitat Valenciana para incorporar la renta neta y demografía del **INE (2024)**, el voto en las elecciones a **Les Corts Valencianes de 2023** y el conocimiento declarado del valenciano en el **Censo (Banc de Dades Territorial e INE ECEPOV 2021)**.

Separamos siempre los recuentos de votos reales de las medias por curso (para que un aula rural de seis alumnos no pese igual que una urbana de cien), corregimos errores del listado oficial —como la partición del casco urbano de Castelló en dos filas distintas según estuviera escrito en valenciano o en castellano— y dejamos [todos los datos y el código abiertos](https://github.com/Poloigithub/consulta-llengua) para que cualquiera pueda rehacer los cálculos.

### 1. El empate autonómico no existe casi en ningún sitio —y en Castellón el valenciano arrasó

El 50-50 autonómico es una ilusión aritmética de sumar tres provincias que votaron cosas muy distintas: **Castelló** eligió masivamente valenciano (**70,5 %**), **València** también por un margen claro (**57,8 %**) y **Alacant** se inclinó con la misma fuerza por el castellano (**65,9 %**, aportando por sí sola la mitad de todos los votos en castellano de la comunidad).

En realidad, el valenciano ganó en **7 de cada 10 localidades (369 de 530)**, pero cae casi treinta puntos al entrar en las grandes urbes: se queda en el **16,6 % en Alacant** y en el **34,3 % en la ciudad de València**, que vota treinta puntos menos valenciano que sus propios municipios vecinos de **L'Horta Sud (64,9 %)** o veinte menos que **El Camp de Túria (59,4 %)** y **L'Horta Nord (55,3 %)**. Incluso en el interior rural de predominio legal castellano hubo sorpresas llamativas: en toda la comarca de **La Serranía** ganó el valenciano (**52,0 %**), superando el 70 % en pueblos como Bugarra, Alcublas o Aras de los Olmos.

Donde el resultado fue incontestable es en **Castellón**: el valenciano venció en **80 de sus 103 localidades**, superó el 75 % en casi todo su tejido urbano e industrial —**la Vall d'Uixó (89,1 %)**, **Onda (81,4 %)**, **Vinaròs (80,7 %)**, **Benicarló (79,2 %)**, **Almassora (78,8 %)**, **Vila-real (77,6 %)** o **Nules (75,9 %)**— e hizo de **Castelló de la Plana** la única gran ciudad de más de 10.000 votos de toda la comunidad con mayoría valenciana (**60,7 %** en el casco urbano y **61,9 %** sumando el Grau, donde sube al 80,1 %). Hasta la única excepción aparente en mitad de La Plana Baixa (**Betxí, 45,0 %**) tiene truco cuando bajas al nivel de centro: su colegio y su instituto públicos votaron un **92,8 %** y un **88,1 %** a valenciano, pero en su término municipal hay dos concertados supracomarcales (*Torrenova* y *Miralvent*, por debajo del 5 %) que reciben alumnado de fuera y vuelcan el agregado local.

### 2. La mayor frontera pasa por dentro de cada calle: pública, concertada y el «efecto tijera» de la renta

Dentro de una misma ciudad, la elección cambia de golpe según la red escolar. Los cursos de la **escuela pública promedian un 59,9 % de valenciano**; los de la **privada-concertada, un 30,3 %**. Y no se debe a que los concertados estén en grandes ciudades: comparando únicamente colegios públicos y concertados situados en el **mismo municipio**, la pública supera a la concertada en 108 de 118 localidades con una ventaja media de **+31,7 puntos** (+34,5 en València, +34,3 en Elx y más de +60 puntos en Castelló ciudad frente a sus cuatro concertados religiosos, que promedian apenas un 9,0 %). Solo hay una gran excepción dentro del sector privado-concertado: las **29 cooperativas de enseñanza**, que votan un **55,8 %** de valenciano, prácticamente igual que la pública.

Esa diferencia entre redes explica también por qué parece que el valenciano cae en secundaria (del 55,3 % en 3 años al 44,5 % en la ESO): al terminar Primaria, cerca de mil colegios públicos se reagrupan en solo 368 institutos, mientras casi los 320 colegios concertados continúan contando uno a uno. Cuando comparas colegios e institutos públicos de los mismos municipios, Primaria (**57,6 %**) y ESO (**57,4 %**) votan idéntico.

¿Y el barrio donde está el colegio influye? Sí, con un **«efecto tijera»** que se repite sin excepción en las cuatro grandes ciudades (**València, Castelló de la Plana, Elx y Alacant**): cuanto mayor es la renta de la sección censal, **más sube el valenciano en los colegios públicos** del barrio y **más se desploma en los concertados** de esa misma zona. En los barrios más acomodados conviven puerta con puerta dos perfiles familiares opuestos, y la brecha entre la escuela pública y la concertada de la misma acera salta hasta los **48 puntos en València** y los **61 puntos en Castelló**.

### 3. No fue un voto de trincheras partidistas: en más de la mitad de los municipios donde ganaron PP y Vox ganó el valenciano

Si la consulta hubiera funcionado como un plebiscito partidista calcado de las elecciones autonómicas, el mapa habría salido parecido al de mayo de 2023. Al cruzar ambos recuentos municipio a municipio ocurre justo lo que descolocó al Consell: **de los 191 municipios donde PP, Vox y Ciudadanos sumaron mayoría absoluta (> 50 %) en Les Corts de 2023, el valenciano ganó la consulta escolar en 108 (el 56,5 %)**.

No hablamos de aldeas pequeñas, sino de buena parte de las ciudades medias y cabeceras comarcales donde gobierna o gana la derecha: **Carlet** (54,0 % derecha en 2023 → **92,0 % valenciano** en 2025), **Albal** (51,2 % → **86,0 %**), **Algemesí** (51,3 % → **81,8 %**), **Onda** (58,0 % → **81,4 %**), **Benicarló** (51,4 % → **79,2 %**), **Almassora** (53,8 % → **78,8 %**), **La Vila Joiosa** (52,7 % → **77,8 %**), **Alzira** (50,3 % → **75,2 %**) o la propia **Castelló de la Plana** (53,0 % → **61,9 %**). Mientras el voto a Compromís sí acompaña al valenciano (*r* = +0,60) y el del PSPV es estadísticamente neutro (*r* = −0,04, porque obtiene cuotas similares en La Vega Baja y en La Ribera), para miles de familias votantes del PP en comarcas valencianohablantes escolarizar a sus hijos en valenciano forma parte de la normalidad local, no de una etiqueta ideológica.

### 4. Se votó tanto valenciano como se sabe hablar —y en media comunidad, bastante más

Al comparar el resultado de 2025 con el Censo lingüístico aparece una coincidencia llamativa: en el conjunto de la Comunitat Valenciana, el porcentaje de población de tres o más años que declara **saber hablar valenciano es del 51,18 %** (y el 84,8 % lo entiende), prácticamente calcado al **50,53 %** de votos al valenciano en la consulta.

Pero debajo de esa media se cruzan dos curvas opuestas. En **València ciudad** (48,5 % sabe hablarlo → 36,1 % lo vota) y en **Alacant** (32,6 % → 16,9 %), una parte de quienes saben hablar valenciano prefiere el castellano como lengua principal en el colegio. En cambio, en **18 de las 33 comarcas** sucede lo contrario: **las familias eligen más valenciano para la escuela del que hoy se habla activamente en la calle**, con saltos enormes en comarcas del interior y de la costa como *La Serranía* (25,7 % lo habla → 52,0 % lo vota, +26,3 puntos), *El Camp de Morvedre* (+19,8 p.), *El Rincón de Ademuz* (+19,2 p.), *La Marina Alta* (+18,2 p.), *La Marina Baixa* (+15,7 p.) o *L'Horta Sud* (+11,4 p.). Allí muchas familias que no tienen el valenciano como primera lengua en casa siguen viéndolo en la escuela pública como un activo para sus hijos.

---

Todo el análisis completo, con mapas interactivos, el simulador de reparto de aulas y un buscador para consultar cualquiera de las **530 localidades** y de los **1.753 colegios e institutos** curso a curso, está abierto en **[poloigithub.github.io/consulta-llengua](https://poloigithub.github.io/consulta-llengua/)**.
