/* Lógica interactiva de la web: gráficos, filtros, simulador del Anexo I y explorador con fichas curso a curso. */
(function () {
  const D = window.DATOS;
  const $ = (id) => document.getElementById(id);
  const norm = (s) =>
    String(s || "")
      .toLowerCase()
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "");

  let estadoComarcas = "Todas";
  let estadoOrdenComarcas = "val";
  let estadoMapaNivel = "comarcas";
  let estadoMapaVar = "voto";
  let estadoVlcModo = "dual";
  let estadoVlcZoom = "centro";
  let estadoVlcFondo = "renta";
  let estadoCsMapaNivel = "comarcas";
  let estadoCsMapaVar = "voto";
  let estadoCsFiltroCentros = "todos";
  let estadoTijera4c = "brechas";
  let estadoIdeoNivel = "municipios";
  let estadoIdeoEje = "der";
  let estadoConocVista = "ciudades15";
  let estadoGrupoMixtas = "grandes";
  let estadoPolarizacion = "total";
  let estadoLineas = 3;
  let estadoModoBuscador = "localidades";
  let estadoProvBuscador = "Todas";
  let estadoTitBuscador = "Todas";
  let fichaActiva = { tipo: "localidad", id: "ALCOI", verTodos: false };

  const mapaLoc = {};
  D.localidades.forEach((r) => {
    mapaLoc[r[1]] = r;
  });
  const mapaCen = {};
  const centrosPorLoc = {};
  D.centros.forEach((c) => {
    mapaCen[c[2]] = c;
    if (!centrosPorLoc[c[1]]) centrosPorLoc[c[1]] = [];
    centrosPorLoc[c[1]].push(c);
  });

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

  function dibujarMapaCV() {
    const items = estadoMapaNivel === "municipios" ? D.mapa_municipios : D.mapa_comarcas;
    const soloMun = estadoMapaVar === "renta" || estadoMapaVar === "ext";
    const varMapa = estadoMapaNivel === "comarcas" && soloMun ? "voto" : estadoMapaVar;
    const contVar = $("b-mapa-var");
    if (contVar) {
      contVar.querySelectorAll("button").forEach((btn, idx) => {
        // Los botones 4 y 5 (Renta y % extranjera) aplican a municipios; los otros 4 funcionan en comarcas y municipios
        if (idx >= 4) btn.style.display = estadoMapaNivel === "municipios" ? "inline-block" : "none";
      });
    }
    G.mapaCV($("g-mapa-cv"), items, {
      variable: varMapa,
      etiqueta: "Mapa coroplético de resultados de la consulta lingüística, Corts 2023 y Censo",
      alClic:
        estadoMapaNivel === "municipios"
          ? (d) => {
              const nom = d.l.toUpperCase();
              const match = D.localidades.find((x) => norm(x[1]) === norm(nom));
              if (match) abrirLocalidad(match[1], true);
            }
          : null,
    });
  }

  function dibujarMapaVlc() {
    const contFondo = $("b-vlc-fondo");
    if (contFondo) contFondo.style.display = estadoVlcModo === "dual" ? "none" : "flex";
    G.mapaValencia($("g-mapa-vlc"), D.mapa_vlc_distritos, D.mapa_vlc_barrios, D.mapa_vlc_centros, {
      modo: estadoVlcModo,
      zoomCentro: estadoVlcZoom === "centro",
      fondo: estadoVlcFondo,
      etiqueta: "Mapa de distritos, barrios, renta y centros educativos de València ciudad",
      alClicCentro: (cod) => abrirCentro(cod, true),
    });
  }

  function dibujarMapaCastelloProv() {
    const items =
      estadoCsMapaNivel === "municipios"
        ? D.mapa_municipios.filter((d) => d.prov === "Castelló")
        : D.mapa_comarcas.filter((d) => d.prov === "Castelló");
    const soloMunCs = estadoCsMapaVar === "renta" || estadoCsMapaVar === "ext";
    const varMapa = estadoCsMapaNivel === "comarcas" && soloMunCs ? "voto" : estadoCsMapaVar;
    const contVar = $("b-cs-mapa-var");
    if (contVar) {
      contVar.style.display = "flex";
      contVar.querySelectorAll("button").forEach((btn, idx) => {
        if (idx >= 3) btn.style.display = estadoCsMapaNivel === "municipios" ? "inline-block" : "none";
      });
    }
    G.mapaCV($("g-mapa-cs"), items, {
      variable: varMapa,
      propAlto: 0.78,
      etiqueta: "Mapa coroplético de la provincia de Castelló",
      alClic:
        estadoCsMapaNivel === "municipios"
          ? (d) => {
              const nom = d.l.toUpperCase();
              const match = D.localidades.find((x) => norm(x[1]) === norm(nom));
              if (match) abrirLocalidad(match[1], true);
            }
          : null,
    });
  }

  function renderTablaCastelloCentros() {
    const cont = $("tabla-cs-centros");
    if (!cont || !D.castello) return;
    let filas = D.castello.ciudad_centros.slice();
    if (estadoCsFiltroCentros === "pub_urb") filas = filas.filter((c) => c.pub && !c.grau);
    else if (estadoCsFiltroCentros === "grau") filas = filas.filter((c) => c.grau);
    else if (estadoCsFiltroCentros === "relig") filas = filas.filter((c) => c.sub === "Concertado religioso");
    else if (estadoCsFiltroCentros === "laico") filas = filas.filter((c) => !c.pub && c.sub !== "Concertado religioso");

    let html =
      '<table class="datos"><thead><tr><th>Centro en Castelló / Grau (pulsa para ver curso a curso)</th><th>Zona / CP</th><th>Tipo</th><th>Cursos</th><th>% Valenciano</th></tr></thead><tbody>';
    filas.forEach((c) => {
      html +=
        `<tr class="clicable" data-cs-cod="${c.c}">` +
        `<td><b>${c.l}</b> <span style="font-size:12px;color:var(--texto-2)">(${c.c})</span></td>` +
        `<td>${c.grau ? "Grau" : "Urbano"} · ${c.cp}</td>` +
        `<td><span class="insignia">${c.sub === "Concertado religioso" ? "Conc. religioso" : c.pub ? "Público" : "Conc. laico/coop."}</span></td>` +
        `<td>${c.n_cur}</td>` +
        `<td><b>${G.fmt(c.v, 1)} %</b><span class="minibarra"><span style="width:${c.v}%"></span></span></td></tr>`;
    });
    html += "</tbody></table>";
    cont.innerHTML = html;
    cont.querySelectorAll("tr[data-cs-cod]").forEach((tr) => {
      tr.addEventListener("click", () => abrirCentro(tr.getAttribute("data-cs-cod"), true));
    });
  }

  function dibujarSeccionCastello() {
    if (!D.castello) return;
    dibujarMapaCastelloProv();
    G.apiladas($("g-cs-ciudades"), D.castello.ciudades15, {
      izq: 185,
      altoBarra: 19,
      sep: 7,
      etiqueta: "Resultados en las 15 localidades con más votos de la provincia de Castelló",
    });
    G.mapaCastelloCiudad($("g-mapa-cs-ciudad"), D.castello.ciudad_contorno, D.castello.ciudad_centros, {
      secciones: D.castello.ciudad_secciones,
      alClicCentro: (cod) => abrirCentro(cod, true),
    });
    G.barras($("g-cs-subtipos"), D.castello.ciudad_subtipos, {
      izq: 205,
      max: 100,
      paso: 25,
      ref: 50,
      nSufijo: " centros",
      etiqueta: "Porcentaje medio de valenciano por tipo de centro en Castelló de la Plana",
    });
    G.grupos($("g-cs-cp"), D.castello.ciudad_cp, {
      izq: 205,
      max: 100,
      colores: [0, 1],
      etiqueta: "Red pública frente a privada-concertada por código postal en Castelló de la Plana",
    });
  }

  function dibujarComarcas() {
    let lista = D.comarcas.slice();
    if (estadoComarcas === "PredVal") lista = lista.filter((d) => d.pred === "Valenciano");
    else if (estadoComarcas === "PredCas") lista = lista.filter((d) => d.pred !== "Valenciano");
    else if (estadoComarcas !== "Todas") lista = lista.filter((d) => d.prov === estadoComarcas);
    if (estadoOrdenComarcas === "votos") lista.sort((a, b) => b.n - a.n);
    else lista.sort((a, b) => b.v - a.v);

    G.apiladas($("g-comarcas"), lista, {
      izq: 225,
      altoBarra: 19,
      sep: 7,
      etiqueta: "Porcentaje de votos a valenciano y castellano por comarca",
    });
  }

  function dibujarCiudadesMixtas() {
    if (estadoGrupoMixtas === "grandes") {
      G.grupos($("g-titularidad-ciudades"), D.titularidad_ciudades, {
        izq: 155,
        max: 100,
        colores: [0, 1],
        etiqueta: "Pública frente a privada-concertada dentro de las 12 principales ciudades",
      });
      return;
    }
    let lista = (D.localidades_mixtas || []).slice();
    if (estadoGrupoMixtas === "brecha") {
      lista = lista.filter((d) => d.votos >= 500).sort((a, b) => b.brecha - a.brecha).slice(0, 15);
    } else {
      lista = lista.filter((d) => d.prov === estadoGrupoMixtas).sort((a, b) => b.votos - a.votos).slice(0, 14);
    }
    const datos = {
      categorias: lista.map((d) => d.l),
      series: [
        {
          nombre: "Red pública",
          valores: lista.map((d) => ({
            v: d.pub,
            n: d.n_pub,
            extra: `Brecha: ${d.brecha >= 0 ? "+" : ""}${G.fmt(d.brecha, 1)} p.`,
          })),
        },
        {
          nombre: "Privada / concertada",
          valores: lista.map((d) => ({
            v: d.priv,
            n: d.n_priv,
            extra: `${G.fmtN(d.votos)} votos en la localidad`,
          })),
        },
      ],
    };
    G.grupos($("g-titularidad-ciudades"), datos, {
      izq: 165,
      max: 100,
      colores: [0, 1],
      etiqueta: "Comparación entre red pública y privada-concertada por municipio",
    });
  }

  function dibujarTijera4c() {
    if (!D.tijera_4ciudades || !$("g-tijera-4c")) return;
    const tit = $("t-tijera-4c");
    if (estadoTijera4c === "brechas") {
      if (tit) tit.textContent = "Brecha pública − concertada según la renta de la sección censal en las 4 grandes urbes";
      G.grupos($("g-tijera-4c"), D.tijera_4ciudades.brechas, {
        izq: 205,
        max: 70,
        paso: 20,
        unidad: " p.",
        prefijoMas: true,
        colores: [3, 0],
        etiqueta: "Brecha entre escuela pública y concertada en barrios bajo y sobre la mediana de renta",
      });
    } else if (estadoTijera4c === "vlc_q4") {
      if (tit) tit.textContent = "València ciudad (209 centros): voto al valenciano por cuartil de renta de la sección censal";
      G.grupos($("g-tijera-4c"), D.vlc_cuartiles_renta, {
        izq: 215,
        max: 80,
        colores: [0, 1],
        etiqueta: "Voto al valenciano por cuartil de renta de sección censal y red en València ciudad",
      });
    } else {
      const infoC = D.tijera_4ciudades.ciudades[estadoTijera4c];
      if (!infoC) return;
      if (tit) tit.textContent = infoC.titulo;
      G.grupos($("g-tijera-4c"), infoC, {
        izq: 220,
        max: 85,
        colores: [0, 1],
        etiqueta: "Voto al valenciano por red y tramo de renta en " + infoC.titulo,
      });
    }
  }

  function dibujarDispersionIdeologia() {
    if (!D.ideologia_lengua || !$("g-ideo-dispersion")) return;
    const pts =
      estadoIdeoNivel === "comarcas"
        ? D.ideologia_lengua.comarcas_puntos
        : D.ideologia_lengua.municipios_puntos;
    const cfgEje = {
      der: {
        xKey: "der",
        xmin: 15,
        xmax: 85,
        pasoX: 15,
        xRef: 50,
        cuadranteTransversal: true,
        textoCuadrante:
          estadoIdeoNivel === "comarcas"
            ? "Derecha > 50 % y Valenciano > 50 % (6 comarcas)"
            : "Derecha > 50 % y Valenciano > 50 % (108 de 191 mun.)",
        etiquetaX: "% Voto a PP + Vox + Cs en Les Corts Valencianes (mayo 2023)",
      },
      comp: {
        xKey: "comp",
        xmin: 0,
        xmax: 45,
        pasoX: 10,
        xRef: null,
        cuadranteTransversal: false,
        etiquetaX: "% Voto a Compromís en Les Corts Valencianes (mayo 2023)",
      },
      hab: {
        xKey: "hab",
        xmin: 0,
        xmax: 100,
        pasoX: 25,
        xRef: 50,
        diagonal: true,
        cuadranteTransversal: false,
        etiquetaX: "% Población de 3+ años que sabe hablar valenciano (Censo BDT)",
      },
    }[estadoIdeoEje];

    G.dispersion($("g-ideo-dispersion"), pts, Object.assign({
      yKey: "v",
      ymin: 0,
      ymax: 100,
      yRef: 50,
      etiqueta: "Relación entre voto autonómico 2023, conocimiento del valenciano y consulta escolar 2025",
      alClic:
        estadoIdeoNivel === "municipios"
          ? (d) => {
              if (d.loc && mapaLoc[d.loc]) abrirLocalidad(d.loc, true);
            }
          : null,
    }, cfgEje));
  }

  function renderTablaTransversales() {
    const cont = $("tabla-transversales");
    if (!cont || !D.ideologia_lengua) return;
    let html =
      '<table class="datos"><thead><tr><th>Municipio</th><th>Der. 23</th><th>Val. 25</th><th>Votos</th></tr></thead><tbody>';
    D.ideologia_lengua.transversales_top.slice(0, 10).forEach((r) => {
      const match = D.localidades.find((x) => norm(x[1]) === norm(r.l));
      const attr = match ? ` class="clicable" data-tr-loc="${match[1]}"` : "";
      html +=
        `<tr${attr}><td><b>${r.l}</b> <span style="font-size:11.5px;color:var(--texto-2)">(${r.prov})</span></td>` +
        `<td>${G.fmt(r.der, 1)} %</td>` +
        `<td><b style="color:var(--serie-1)">${G.fmt(r.v, 1)} %</b></td>` +
        `<td>${G.fmtN(r.n)}</td></tr>`;
    });
    html += "</tbody></table>";
    cont.innerHTML = html;
    cont.querySelectorAll("tr[data-tr-loc]").forEach((tr) => {
      tr.addEventListener("click", () => abrirLocalidad(tr.getAttribute("data-tr-loc"), true));
    });
  }

  function dibujarConocimiento() {
    if (!D.ideologia_lengua || !$("g-conocimiento")) return;
    if (estadoConocVista === "ciudades15") {
      G.grupos($("g-conocimiento"), D.ideologia_lengua.ciudades15_conocimiento, {
        izq: 185,
        max: 100,
        altoBarra: 12,
        colores: [0, 2, 3],
        etiqueta: "Las 15 ciudades de más de 50.000 habitantes: voto 2025 frente a Censo BDT e INE ECEPOV 2021",
      });
    } else {
      G.grupos($("g-conocimiento"), D.ideologia_lengua.comarcas_conocimiento, {
        izq: 195,
        max: 100,
        altoBarra: 14,
        colores: [0, 2],
        etiqueta: "Comarcas con mayor sobrecumplimiento o brecha entre voto 2025 y Censo de hablantes",
      });
    }
  }

  function dibujarSeccionIdeologia() {
    if (!D.ideologia_lengua) return;
    dibujarDispersionIdeologia();
    G.apiladas($("g-ideo-cuartiles"), D.ideologia_lengua.cuartiles_derecha, {
      izq: 185,
      altoBarra: 20,
      sep: 8,
      etiqueta: "Elección de lengua base por cuartil municipal de voto a PP+Vox+Cs en 2023",
    });
    dibujarConocimiento();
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

  function unidadesAnexo1(n, pctVal) {
    const mayorVal = pctVal >= 50;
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

  /* ---------- Ficha interactiva de localidad o centro curso a curso ---------- */
  function abrirLocalidad(nomLoc, hacerScroll) {
    if (!mapaLoc[nomLoc]) return;
    fichaActiva = { tipo: "localidad", id: nomLoc, verTodos: false };
    // Sincronizar pastillas rápidas
    const contRap = $("b-ejemplos-rapidos");
    if (contRap) {
      contRap.querySelectorAll("button").forEach((b) => {
        b.setAttribute("aria-pressed", b.dataset.clave === nomLoc ? "true" : "false");
      });
    }
    dibujarFicha();
    if (hacerScroll && $("ficha-explorador")) {
      $("ficha-explorador").scrollIntoView({ behavior: "smooth", block: "nearest" });
    }
  }

  function abrirCentro(codCentro, hacerScroll) {
    if (!mapaCen[codCentro]) return;
    fichaActiva = { tipo: "centro", id: codCentro, verTodos: false };
    const contRap = $("b-ejemplos-rapidos");
    if (contRap) contRap.querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", "false"));
    dibujarFicha();
    if (hacerScroll && $("ficha-explorador")) {
      $("ficha-explorador").scrollIntoView({ behavior: "smooth", block: "nearest" });
    }
  }

  function dibujarFicha() {
    const panel = $("ficha-explorador");
    if (!panel || !fichaActiva) return;

    if (fichaActiva.tipo === "localidad") {
      const loc = mapaLoc[fichaActiva.id];
      if (!loc) return;
      const totVotos = loc[2] + loc[3];
      const listaCen = (centrosPorLoc[loc[1]] || []).slice().sort((a, b) => b[6] - a[6]);
      const pubC = listaCen.filter((c) => c[4] === "Público");
      const privC = listaCen.filter((c) => c[4] !== "Público");
      const limite = fichaActiva.verTodos ? listaCen.length : 18;
      const recorte = listaCen.slice(0, limite);

      const txtRedes =
        pubC.length && privC.length
          ? ` · Media centros públicos: <b>${G.fmt(pubC.reduce((s, x) => s + x[6], 0) / pubC.length, 1)} %</b> (${pubC.length}) frente a privados/concertados: <b>${G.fmt(privC.reduce((s, x) => s + x[6], 0) / privC.length, 1)} %</b> (${privC.length})`
          : ` · ${listaCen.length} ${listaCen.length === 1 ? "centro" : "centros"} en la consulta`;

      panel.innerHTML =
        `<div class="ficha-detalle">` +
        `<div class="ficha-cabecera">` +
        `<div><h3>Localidad: ${loc[1]} (${loc[0]})</h3>` +
        `<p class="ficha-sub"><b>${G.fmt(loc[4], 2)} % valenciano</b> (${G.fmtN(loc[2])} votos) · <b>${G.fmt(100 - loc[4], 2)} % castellano</b> (${G.fmtN(loc[3])} votos) · Total: ${G.fmtN(totVotos)} votos${txtRedes}</p></div>` +
        `<div class="ficha-acciones">` +
        (listaCen.length > 18
          ? `<button type="button" class="btn-ficha" id="btn-mas-centros">${fichaActiva.verTodos ? "Mostrar primeros 18" : "Ver los " + listaCen.length + " centros"}</button>`
          : "") +
        `</div></div>` +
        (recorte.length
          ? `<p class="nota" style="margin:4px 0 8px">Centros de ${loc[1]} ordenados por % medio de valenciano (pulsa un centro abajo en el buscador o elige uno aquí):</p>` +
            `<div class="grafico" id="g-ficha-svg"></div>` +
            `<div class="botones" id="b-saltar-centro" style="margin-top:8px"></div>`
          : `<p class="nota">Los votos de esta localidad proceden de aularios rurales o centros adscritos.</p>`) +
        `</div>`;

      if (recorte.length) {
        const datosGraf = recorte.map((c) => ({
          l: c[3].replace("CENTRE PRIVAT ", "C.P. ").slice(0, 32) + (c[4] === "Público" ? " (Púb.)" : " (Conc.)"),
          v: c[6],
          cas: round2(100 - c[6]),
        }));
        G.apiladas($("g-ficha-svg"), datosGraf, {
          izq: 245,
          altoBarra: 18,
          sep: 6,
          etiqueta: "Comparación de centros educativos en " + loc[1],
        });
        const contSaltar = $("b-saltar-centro");
        const sp = document.createElement("span");
        sp.className = "etq-filtro";
        sp.textContent = "Ver curso a curso:";
        contSaltar.appendChild(sp);
        recorte.slice(0, 10).forEach((c) => {
          const b = document.createElement("button");
          b.type = "button";
          b.textContent = c[3].replace("CENTRE PRIVAT ", "C.P. ").slice(0, 26);
          b.addEventListener("click", () => abrirCentro(c[2], false));
          contSaltar.appendChild(b);
        });
      }
      if ($("btn-mas-centros")) {
        $("btn-mas-centros").addEventListener("click", () => {
          fichaActiva.verTodos = !fichaActiva.verTodos;
          dibujarFicha();
        });
      }
    } else if (fichaActiva.tipo === "centro") {
      const c = mapaCen[fichaActiva.id];
      if (!c) return;
      const loc = mapaLoc[c[1]];
      const cursos = (D.cursos_centro && D.cursos_centro[c[2]]) || [];
      const refMun = loc ? ` · Media en votos de ${c[1]}: <b>${G.fmt(loc[4], 1)} %</b>` : "";

      panel.innerHTML =
        `<div class="ficha-detalle">` +
        `<div class="ficha-cabecera">` +
        `<div><h3>${c[3]}</h3>` +
        `<p class="ficha-sub">${c[1]} (${c[0]}) · Código <code>${c[2]}</code> · Red: <b>${c[4]}</b> · Media centro: <b>${G.fmt(c[6], 1)} % valenciano</b> (${c[5]} cursos)${refMun}</p></div>` +
        `<div class="ficha-acciones">` +
        (loc ? `<button type="button" class="btn-ficha" id="btn-volver-loc">← Todos los centros de ${c[1]}</button>` : "") +
        `<button type="button" class="btn-ficha" id="btn-llevar-anexo">Simular ${G.fmt(c[6], 1)} % en Anexo I</button>` +
        `</div></div>` +
        `<div class="grafico" id="g-ficha-svg"></div>` +
        `</div>`;

      const datosCursos = cursos.map((par) => ({
        l: par[0],
        v: par[1],
        cas: round2(100 - par[1]),
      }));
      G.apiladas($("g-ficha-svg"), datosCursos, {
        izq: 80,
        altoBarra: 20,
        sep: 6,
        etiqueta: "Resultados curso a curso de " + c[3],
      });

      if ($("btn-volver-loc")) {
        $("btn-volver-loc").addEventListener("click", () => abrirLocalidad(c[1], false));
      }
      if ($("btn-llevar-anexo")) {
        $("btn-llevar-anexo").addEventListener("click", () => {
          const sl = $("sim-pct");
          if (sl) {
            sl.value = Math.round(c[6] * 2) / 2;
            actualizarSimulador();
            sl.scrollIntoView({ behavior: "smooth", block: "center" });
          }
        });
      }
    }
  }

  function round2(x) {
    return Math.round(x * 100) / 100;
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
        (totalCoinciden === D.localidades.length
          ? `Mostrando las ${mostrar.length} localidades con más votos de ${totalCoinciden}. `
          : `${totalCoinciden} ${totalCoinciden === 1 ? "localidad encontrada" : "localidades encontradas"}${totalCoinciden > 35 ? " (mostrando 35)" : ""}. `) +
        "Pulsa cualquier fila para abrir su gráfico de centros.";

      let html =
        '<table class="datos"><thead><tr><th>Localidad (pulsa para explorar)</th><th>Prov.</th><th>Votos val.</th><th>Votos cas.</th><th>% Valenciano</th></tr></thead><tbody>';
      mostrar.forEach((r) => {
        html +=
          `<tr class="clicable" data-loc="${r[1]}"><td><b>${r[1]}</b></td><td>${r[0]}</td><td>${G.fmtN(r[2])}</td><td>${G.fmtN(r[3])}</td>` +
          `<td><b>${G.fmt(r[4], 1)} %</b><span class="minibarra"><span style="width:${r[4]}%"></span></span></td></tr>`;
      });
      if (!mostrar.length) html += '<tr><td colspan="5">Sin coincidencias para esa búsqueda.</td></tr>';
      html += "</tbody></table>";
      cont.innerHTML = html;
      cont.querySelectorAll("tr[data-loc]").forEach((tr) => {
        tr.addEventListener("click", () => abrirLocalidad(tr.getAttribute("data-loc"), true));
      });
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
        `${totalCoinciden > 35 ? " (mostrando los primeros 35)" : ""}. Pulsa cualquier centro para abrir su gráfico curso a curso.`;

      const fEt = (v) => (v == null ? "—" : G.fmt(v, 1) + " %");
      let html =
        '<table class="datos"><thead><tr><th>Centro (pulsa para ver curso a curso)</th><th>Red</th><th>Inf.</th><th>Pri.</th><th>ESO</th><th>Media val.</th></tr></thead><tbody>';
      mostrar.forEach((r) => {
        html +=
          `<tr class="clicable" data-cod="${r[2]}"><td><b>${r[3]}</b><br><span style="font-size:12px;color:var(--texto-2)">${r[1]} (${r[0]}) · cód. ${r[2]} · ${r[5]} cursos</span></td>` +
          `<td><span class="insignia">${r[4]}</span></td>` +
          `<td>${fEt(r[7])}</td><td>${fEt(r[8])}</td><td>${fEt(r[9])}</td>` +
          `<td><b>${G.fmt(r[6], 1)} %</b><span class="minibarra"><span style="width:${r[6]}%"></span></span></td></tr>`;
      });
      if (!mostrar.length) html += '<tr><td colspan="6">Sin coincidencias para esa búsqueda.</td></tr>';
      html += "</tbody></table>";
      cont.innerHTML = html;
      cont.querySelectorAll("tr[data-cod]").forEach((tr) => {
        tr.addEventListener("click", () => abrirCentro(tr.getAttribute("data-cod"), true));
      });
    }
  }

  function dibujarTodo() {
    G.apiladas($("g-provincias"), D.provincias, {
      izq: 170,
      altoBarra: 26,
      sep: 11,
      etiqueta: "Resultados en votos por provincia y total autonómico",
    });
    dibujarMapaCV();
    dibujarComarcas();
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
    G.grupos($("g-titularidad-prov"), D.titularidad_ambito, {
      izq: 170,
      max: 90,
      colores: [0, 1],
      etiqueta: "Media de voto al valenciano por curso según titularidad y provincia",
    });
    dibujarCiudadesMixtas();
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
    G.apiladas($("g-cv-renta"), D.cv_renta_cuartiles, {
      izq: 225,
      altoBarra: 20,
      sep: 8,
      etiqueta: "Voto por cuartil de renta neta municipal (INE 2024)",
    });
    dibujarTijera4c();
    dibujarMapaVlc();
    G.barras($("g-subtipos"), D.subtipo_centros, {
      izq: 185,
      max: 75,
      paso: 25,
      nSufijo: " centros",
      etiqueta: "Voto al valenciano según subtipo jurídico del centro",
    });
    G.barras($("g-cv-extranjera"), D.cv_extranjera_cuartiles, {
      izq: 195,
      max: 75,
      paso: 25,
      ref: 50,
      colorear50: true,
      nSufijo: " votos",
      etiqueta: "Voto al valenciano por cuartil de población extranjera municipal",
    });
    dibujarSeccionIdeologia();
    dibujarSeccionCastello();
    dibujarPolarizacion();
    G.barras($("g-pueblos-c"), D.pueblos_interior_c, {
      izq: 235,
      max: 100,
      ref: 50,
      colorear50: true,
      etiqueta: "Municipios rurales de ámbito lingüístico castellano con mayoría de voto al valenciano",
    });
    dibujarFicha();
  }

  crearBotones(
    "b-mapa-nivel",
    [
      ["comarcas", "33 comarcas"],
      ["municipios", "542 municipios"],
    ],
    estadoMapaNivel,
    (k) => {
      estadoMapaNivel = k;
      dibujarMapaCV();
    },
    "Mapa:"
  );

  crearBotones(
    "b-mapa-var",
    [
      ["voto", "% Consulta 2025"],
      ["der", "% PP+Vox+Cs (Corts 23)"],
      ["comp", "% Compromís (Corts 23)"],
      ["hab", "% Sabe hablar val. (Censo)"],
      ["renta", "Renta neta 2024 (INE)"],
      ["ext", "% Pob. extranjera (INE)"],
    ],
    estadoMapaVar,
    (k) => {
      estadoMapaVar = k;
      dibujarMapaCV();
    },
    "Color:"
  );

  crearBotones(
    "b-cs-mapa-nivel",
    [
      ["comarcas", "8 comarcas de Castelló"],
      ["municipios", "135 municipios de Castelló"],
    ],
    estadoCsMapaNivel,
    (k) => {
      estadoCsMapaNivel = k;
      dibujarMapaCastelloProv();
    },
    "Mapa:"
  );

  crearBotones(
    "b-cs-mapa-var",
    [
      ["voto", "% Consulta 2025"],
      ["der", "% PP+Vox+Cs (Corts 23)"],
      ["hab", "% Sabe hablar val. (Censo)"],
      ["renta", "Renta neta 2024 (INE)"],
      ["ext", "% Pob. extranjera (INE)"],
    ],
    estadoCsMapaVar,
    (k) => {
      estadoCsMapaVar = k;
      dibujarMapaCastelloProv();
    },
    "Color:"
  );

  crearBotones(
    "b-cs-filtro-centros",
    [
      ["todos", "Todos los centros (58)"],
      ["pub_urb", "Públicos casco urbano (45)"],
      ["grau", "Grau de Castelló (5)"],
      ["relig", "Concertados religiosos (4)"],
      ["laico", "Concertados laicos / coop. (4)"],
    ],
    estadoCsFiltroCentros,
    (k) => {
      estadoCsFiltroCentros = k;
      renderTablaCastelloCentros();
    },
    "Mostrar:"
  );

  crearBotones(
    "b-tijera-4c",
    [
      ["brechas", "Comparativa 4 ciudades (brechas)"],
      ["vlc_q4", "València · 4 cuartiles (209)"],
      ["cs", "Castelló de la Plana (57)"],
      ["elx", "Elx (72)"],
      ["alc", "Alacant (98)"],
    ],
    estadoTijera4c,
    (k) => {
      estadoTijera4c = k;
      dibujarTijera4c();
    },
    "Vista:"
  );

  crearBotones(
    "b-ideo-nivel",
    [
      ["municipios", "459 municipios"],
      ["comarcas", "33 comarcas"],
    ],
    estadoIdeoNivel,
    (k) => {
      estadoIdeoNivel = k;
      dibujarDispersionIdeologia();
    },
    "Nivel:"
  );

  crearBotones(
    "b-ideo-eje",
    [
      ["der", "% PP + Vox + Cs (Corts 2023)"],
      ["comp", "% Compromís (Corts 2023)"],
      ["hab", "% Sabe hablar valenciano (Censo BDT)"],
    ],
    estadoIdeoEje,
    (k) => {
      estadoIdeoEje = k;
      dibujarDispersionIdeologia();
    },
    "Eje horizontal:"
  );

  crearBotones(
    "b-conoc-vista",
    [
      ["ciudades15", "15 ciudades > 50.000 hab. (Censo + INE ECEPOV 2021)"],
      ["comarcas", "Comarcas donde más difieren voto y habla (Censo)"],
    ],
    estadoConocVista,
    (k) => {
      estadoConocVista = k;
      dibujarConocimiento();
    },
    "Comparar:"
  );

  crearBotones(
    "b-vlc-modo",
    [
      ["dual", "Doble mapa: Pública vs. Concertada"],
      ["distritos", "19 distritos (valores en mapa)"],
      ["barrios", "88 barrios"],
    ],
    estadoVlcModo,
    (k) => {
      estadoVlcModo = k;
      dibujarMapaVlc();
    },
    "Vista:"
  );

  crearBotones(
    "b-vlc-fondo",
    [
      ["renta", "Renta media 2024"],
      ["pub", "% Pública"],
      ["priv", "% Concertada"],
      ["brecha", "Brecha pub − conc"],
      ["ext", "% Pob. extranjera"],
    ],
    estadoVlcFondo,
    (k) => {
      estadoVlcFondo = k;
      dibujarMapaVlc();
    },
    "Variable:"
  );

  crearBotones(
    "b-vlc-zoom",
    [
      ["centro", "Casco urbano"],
      ["todo", "Todo el término (incl. Albufera)"],
    ],
    estadoVlcZoom,
    (k) => {
      estadoVlcZoom = k;
      dibujarMapaVlc();
    },
    "Encuadre:"
  );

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
    },
    "Filtrar:"
  );

  crearBotones(
    "b-orden-comarcas",
    [
      ["val", "Por % valenciano"],
      ["votos", "Por volumen de votos"],
    ],
    estadoOrdenComarcas,
    (k) => {
      estadoOrdenComarcas = k;
      dibujarComarcas();
    },
    "Ordenar:"
  );

  crearBotones(
    "b-ciudades-mixtas",
    [
      ["grandes", "12 grandes ciudades"],
      ["brecha", "Mayores brechas pública − concertada"],
      ["València", "Provincia de València"],
      ["Alacant", "Provincia de Alacant"],
      ["Castelló", "Provincia de Castelló"],
    ],
    estadoGrupoMixtas,
    (k) => {
      estadoGrupoMixtas = k;
      dibujarCiudadesMixtas();
    },
    "Explorar:"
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

  // Botones rápidos de ciudades para explorar de un clic
  const contRap = $("b-ejemplos-rapidos");
  if (contRap) {
    const sp = document.createElement("span");
    sp.className = "etq-filtro";
    sp.textContent = "Explorar municipio:";
    contRap.appendChild(sp);
    [
      ["ALCOI", "Alcoi"],
      ["VALÈNCIA", "València"],
      ["ALACANT", "Alacant"],
      ["ELX", "Elx"],
      ["CASTELLÓ DE LA PLANA", "Castelló"],
      ["GANDIA", "Gandia"],
      ["TORRENT", "Torrent"],
      ["VILA-REAL", "Vila-real"],
      ["SAGUNT", "Sagunt"],
      ["BENIDORM", "Benidorm"],
    ].forEach(([raw, etq]) => {
      const b = document.createElement("button");
      b.type = "button";
      b.dataset.clave = raw;
      b.textContent = etq;
      b.setAttribute("aria-pressed", raw === fichaActiva.id ? "true" : "false");
      b.addEventListener("click", () => abrirLocalidad(raw, false));
      contRap.appendChild(b);
    });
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
  renderTablaCastelloCentros();
  renderTablaTransversales();
  renderBuscador();

  // Resaltar sección activa en la barra superior fija al hacer scroll
  const enlacesIndice = Array.from(document.querySelectorAll("nav.indice a[href^='#']"));
  if ("IntersectionObserver" in window && enlacesIndice.length) {
    const mapaEnlaces = {};
    enlacesIndice.forEach((a) => { mapaEnlaces[a.getAttribute("href").slice(1)] = a; });
    const obs = new IntersectionObserver(
      (entradas) => {
        entradas.forEach((e) => {
          if (e.isIntersecting && mapaEnlaces[e.target.id]) {
            enlacesIndice.forEach((x) => x.classList.remove("activa"));
            mapaEnlaces[e.target.id].classList.add("activa");
          }
        });
      },
      { rootMargin: "-20% 0px -68% 0px" }
    );
    Object.keys(mapaEnlaces).forEach((idSec) => {
      if ($(idSec)) obs.observe($(idSec));
    });
  }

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
