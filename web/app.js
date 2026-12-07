/* Lógica interactiva de la web: gráficos, filtros, simulador del Anexo I y buscador completo. */
(function () {
  const D = window.DATOS;
  const $ = (id) => document.getElementById(id);
  const norm = (s) =>
    String(s || "")
      .toLowerCase()
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "");

  let estadoComarcas = "Todas";
  let estadoPolarizacion = "total";
  let estadoLineas = 3;
  let estadoModoBuscador = "localidades";
  let estadoProvBuscador = "Todas";
  let estadoTitBuscador = "Todas";

  function crearBotones(idCont, opciones, valorInicial, alCambiar, etiquetaPrevia) {
    const cont = $(idCont);
    if (!cont) return;
    cont.innerHTML = "";
    if (etiquetaPrevia) {
      const sp = document.createElement("span");
      sp.className = "etq-filtro";
      sp.textContent = etiquetaPrevia;
      cont.appendChild(sp);
    }
    opciones.forEach(([clave, texto]) => {
      const b = document.createElement("button");
      b.type = "button";
      b.textContent = texto;
      b.setAttribute("aria-pressed", clave === valorInicial ? "true" : "false");
      b.addEventListener("click", () => {
        cont.querySelectorAll("button").forEach((x) => x.setAttribute("aria-pressed", "false"));
        b.setAttribute("aria-pressed", "true");
        alCambiar(clave);
      });
      cont.appendChild(b);
    });
  }

  function dibujarComarcas() {
    let lista = D.comarcas;
    if (estadoComarcas === "PredVal") lista = lista.filter((d) => d.pred === "Valenciano");
    else if (estadoComarcas === "PredCas") lista = lista.filter((d) => d.pred !== "Valenciano");
    else if (estadoComarcas !== "Todas") lista = lista.filter((d) => d.prov === estadoComarcas);
    G.apiladas($("g-comarcas"), lista, {
      izq: 225,
      altoBarra: 19,
      sep: 7,
      etiqueta: "Porcentaje de votos a valenciano y castellano por comarca",
    });
  }

  function dibujarPolarizacion() {
    const serie = D.polarizacion[estadoPolarizacion] || D.polarizacion.total;
    G.barras($("g-polarizacion"), serie, {
      izq: 225,
      max: 35,
      paso: 10,
      nSufijo: " cursos",
      etiqueta: "Distribución de los cursos por tramo de voto al valenciano",
    });
  }

  /* Cálculo exacto de unidades según la tabla oficial del Anexo I (Ley 1/2024) */
  function unidadesAnexo1(n, pctVal) {
    const mayorVal = pctVal >= 50; // En empate 50 % en zona valenciana predomina valenciano
    const pB = mayorVal ? 100 - pctVal : pctVal;
    const Cortes = {
      1: [],
      2: [25],
      3: [16.67],
      4: [12.5, 37.5],
      5: [10, 30],
      6: [8.33, 25, 41.67],
    };
    let uB = 0;
    (Cortes[n] || []).forEach((umbral) => {
      if (pB + 1e-9 >= umbral) uB += 1;
    });
    const uA = n - uB;
    return mayorVal ? { val: uA, cas: uB } : { val: uB, cas: uA };
  }

  function actualizarSimulador() {
    const slider = $("sim-pct");
    if (!slider) return;
    const pctVal = parseFloat(slider.value);
    const pctCas = 100 - pctVal;
    $("sim-lectura").innerHTML =
      `<b style="color:var(--serie-1)">${G.fmt(pctVal, 1)} % valenciano</b> · ` +
      `<b style="color:var(--serie-2)">${G.fmt(pctCas, 1)} % castellano</b>`;
    const res = unidadesAnexo1(estadoLineas, pctVal);
    $("sim-resumen").innerHTML =
      `Con <b>${estadoLineas} ${estadoLineas === 1 ? "unidad" : "unidades"}</b> en el nivel: ` +
      `<b>${res.val} en valenciano</b> y <b>${res.cas} en castellano</b>.`;
    const contCajas = $("sim-cajas");
    contCajas.innerHTML = "";
    for (let i = 0; i < res.val; i++) {
      const d = document.createElement("div");
      d.className = "unidad-caja val";
      d.textContent = `Aula ${i + 1}: Val.`;
      contCajas.appendChild(d);
    }
    for (let j = 0; j < res.cas; j++) {
      const d = document.createElement("div");
      d.className = "unidad-caja cas";
      d.textContent = `Aula ${res.val + j + 1}: Cas.`;
      contCajas.appendChild(d);
    }
  }

  function renderBuscador() {
    const q = norm($("q-buscador") ? $("q-buscador").value.trim() : "");
    const cont = $("tabla-buscador");
    const info = $("info-buscador");
    if (!cont) return;

    const filtroTit = $("b-tit-buscador");
    if (filtroTit) filtroTit.style.display = estadoModoBuscador === "centros" ? "flex" : "none";

    if (estadoModoBuscador === "localidades") {
      let filas = D.localidades.filter((r) => {
        if (estadoProvBuscador !== "Todas" && r[0] !== estadoProvBuscador) return false;
        if (q && !norm(r[1]).includes(q)) return false;
        return true;
      });
      const totalCoinciden = filas.length;
      const mostrar = filas.slice(0, 35);
      info.textContent =
        totalCoinciden === D.localidades.length
          ? `Mostrando las ${mostrar.length} localidades con más votos de ${totalCoinciden} (escribe para filtrar cualquiera).`
          : `${totalCoinciden} ${totalCoinciden === 1 ? "localidad encontrada" : "localidades encontradas"}${totalCoinciden > 35 ? " (mostrando las 35 con más votos)" : ""}.`;

      let html =
        '<table class="datos"><thead><tr><th>Localidad</th><th>Prov.</th><th>Votos val.</th><th>Votos cas.</th><th>% Valenciano</th></tr></thead><tbody>';
      mostrar.forEach((r) => {
        html +=
          `<tr><td><b>${r[1]}</b></td><td>${r[0]}</td><td>${G.fmtN(r[2])}</td><td>${G.fmtN(r[3])}</td>` +
          `<td><b>${G.fmt(r[4], 1)} %</b><span class="minibarra"><span style="width:${r[4]}%"></span></span></td></tr>`;
      });
      if (!mostrar.length) html += '<tr><td colspan="5">Sin coincidencias para esa búsqueda.</td></tr>';
      html += "</tbody></table>";
      cont.innerHTML = html;
    } else {
      let filas = D.centros.filter((r) => {
        if (estadoProvBuscador !== "Todas" && r[0] !== estadoProvBuscador) return false;
        if (estadoTitBuscador !== "Todas" && r[4] !== estadoTitBuscador) return false;
        if (q && !norm(r[3] + " " + r[1] + " " + r[2]).includes(q)) return false;
        return true;
      });
      const totalCoinciden = filas.length;
      const mostrar = filas.slice(0, 35);
      info.textContent =
        `${totalCoinciden.toLocaleString("es-ES")} ${totalCoinciden === 1 ? "centro encontrado" : "centros encontrados"}` +
        `${totalCoinciden > 35 ? " (mostrando los primeros 35; escribe localidad, nombre o código para acotar)" : ""}.`;

      const fEt = (v) => (v == null ? "—" : G.fmt(v, 1) + " %");
      let html =
        '<table class="datos"><thead><tr><th>Centro (código y localidad)</th><th>Red</th><th>Inf.</th><th>Pri.</th><th>ESO</th><th>Media val.</th></tr></thead><tbody>';
      mostrar.forEach((r) => {
        html +=
          `<tr><td><b>${r[3]}</b><br><span style="font-size:12px;color:var(--texto-2)">${r[1]} (${r[0]}) · cód. ${r[2]} · ${r[5]} cursos</span></td>` +
          `<td><span class="insignia">${r[4]}</span></td>` +
          `<td>${fEt(r[7])}</td><td>${fEt(r[8])}</td><td>${fEt(r[9])}</td>` +
          `<td><b>${G.fmt(r[6], 1)} %</b><span class="minibarra"><span style="width:${r[6]}%"></span></span></td></tr>`;
      });
      if (!mostrar.length) html += '<tr><td colspan="6">Sin coincidencias para esa búsqueda.</td></tr>';
      html += "</tbody></table>";
      cont.innerHTML = html;
    }
  }

  function dibujarTodo() {
    // 1. Provincias
    G.apiladas($("g-provincias"), D.provincias, {
      izq: 170,
      altoBarra: 26,
      sep: 11,
      etiqueta: "Resultados en votos por provincia y total autonómico",
    });

    // 2. Comarcas
    dibujarComarcas();

    // 3. Gradiente urbano, grandes ciudades y áreas metropolitanas
    G.apiladas($("g-tamano"), D.tamano, {
      izq: 220,
      altoBarra: 22,
      sep: 9,
      etiqueta: "Resultados por tamaño de la localidad",
    });
    G.apiladas($("g-ciudades"), D.ciudades15, {
      izq: 185,
      altoBarra: 19,
      sep: 7,
      etiqueta: "Resultados en las 15 localidades con más votos",
    });
    G.barras($("g-areas-metro"), D.areas_metro, {
      izq: 195,
      max: 100,
      ref: 50,
      colorear50: true,
      etiqueta: "Comparación entre capitales y sus coronas metropolitanas",
    });

    // 4. Pública vs Concertada-Privada
    G.grupos($("g-titularidad-prov"), D.titularidad_ambito, {
      izq: 170,
      max: 90,
      colores: [0, 1],
      etiqueta: "Media de voto al valenciano por curso según titularidad y provincia",
    });
    G.grupos($("g-titularidad-ciudades"), D.titularidad_ciudades, {
      izq: 155,
      max: 100,
      colores: [0, 1],
      etiqueta: "Pública frente a privada-concertada dentro de las principales ciudades",
    });

    // 5. Evolución Infantil -> ESO y peso de la concertada
    G.lineas($("g-cursos"), D.series_cursos, {
      ymin: 20,
      ymax: 70,
      paso: 10,
      xmin: 1,
      xmax: 13,
      etiquetasX: D.cursos_etiquetas,
      colores: [3, 0, 2, 1],
      punteada: [false, false, true, false],
      marcas: [
        { x: 4.5, t: "Primaria →" },
        { x: 10.5, t: "ESO →" },
      ],
      etiqueta: "Evolución del porcentaje medio de valenciano desde 2 años hasta 3.º de ESO",
    });
    G.barras($("g-peso-privada"), D.peso_privada_etapa, {
      izq: 180,
      max: 60,
      paso: 20,
      etiqueta: "Porcentaje de cursos pertenecientes a centros privados-concertados en cada etapa",
    });

    // 6. Polarización y CRA
    dibujarPolarizacion();
    G.barras($("g-pueblos-c"), D.pueblos_interior_c, {
      izq: 235,
      max: 100,
      ref: 50,
      colorear50: true,
      etiqueta: "Municipios rurales de ámbito lingüístico castellano con mayoría de voto al valenciano",
    });
  }

  // Inicializar controles interactivos
  crearBotones(
    "b-comarcas",
    [
      ["Todas", "Las 33 comarcas"],
      ["Castelló", "Castelló (8)"],
      ["València", "València (16)"],
      ["Alacant", "Alacant (9)"],
      ["PredVal", "Predominio valenciano (22)"],
      ["PredCas", "Predominio castellano / mixto (11)"],
    ],
    estadoComarcas,
    (k) => {
      estadoComarcas = k;
      dibujarComarcas();
    }
  );

  crearBotones(
    "b-polarizacion",
    [
      ["total", "Todos los cursos (14.489)"],
      ["publico", "Red pública (10.545)"],
      ["privado", "Privada / concertada (3.944)"],
    ],
    estadoPolarizacion,
    (k) => {
      estadoPolarizacion = k;
      dibujarPolarizacion();
    }
  );

  crearBotones(
    "b-sim-lineas",
    [
      [1, "1 línea"],
      [2, "2 líneas"],
      [3, "3 líneas"],
      [4, "4 líneas"],
      [5, "5 líneas"],
      [6, "6 líneas"],
    ],
    estadoLineas,
    (k) => {
      estadoLineas = Number(k);
      actualizarSimulador();
    },
    "Unidades del nivel:"
  );

  if ($("sim-pct")) {
    $("sim-pct").addEventListener("input", actualizarSimulador);
  }

  crearBotones(
    "b-modo-buscador",
    [
      ["localidades", "530 localidades (votos exactos)"],
      ["centros", "1.753 centros educativos (% por etapa)"],
    ],
    estadoModoBuscador,
    (k) => {
      estadoModoBuscador = k;
      renderBuscador();
    }
  );

  crearBotones(
    "b-prov-buscador",
    [
      ["Todas", "Toda la C. Valenciana"],
      ["València", "València"],
      ["Alacant", "Alacant"],
      ["Castelló", "Castelló"],
    ],
    estadoProvBuscador,
    (k) => {
      estadoProvBuscador = k;
      renderBuscador();
    },
    "Provincia:"
  );

  crearBotones(
    "b-tit-buscador",
    [
      ["Todas", "Todas las redes"],
      ["Público", "Pública"],
      ["Priv./Conc.", "Privada / concertada"],
    ],
    estadoTitBuscador,
    (k) => {
      estadoTitBuscador = k;
      renderBuscador();
    },
    "Red:"
  );

  if ($("q-buscador")) {
    $("q-buscador").addEventListener("input", renderBuscador);
  }

  dibujarTodo();
  actualizarSimulador();
  renderBuscador();

  window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", dibujarTodo);
  let anchoPrevio = window.innerWidth, temporizador;
  window.addEventListener("resize", () => {
    clearTimeout(temporizador);
    temporizador = setTimeout(() => {
      if (Math.abs(window.innerWidth - anchoPrevio) > 40) {
        anchoPrevio = window.innerWidth;
        dibujarTodo();
      }
    }, 180);
  });
})();
