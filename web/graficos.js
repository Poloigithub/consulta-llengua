/* Gráficos SVG de la web (sin dependencias externas).
 * Tipos: apiladas (100 % valenciano vs castellano), barras (horizontales con línea de referencia opcional),
 * grupos (barras agrupadas por red escolar) y lineas (evolución por curso con marcas de etapa).
 * Datos: window.DATOS (web/datos.js), generado por src/04_web.py. */
(function () {
  const NS = "http://www.w3.org/2000/svg";
  const css = (v) => getComputedStyle(document.documentElement).getPropertyValue(v).trim();
  const color = (i) => css(`--serie-${i + 1}`);
  const fmt = (v, dec = 1) =>
    v == null ? "—" : v.toLocaleString("es-ES", { minimumFractionDigits: dec, maximumFractionDigits: dec });
  const fmtN = (n) => (n == null ? "" : Math.round(n).toLocaleString("es-ES"));

  const tip = document.createElement("div");
  tip.className = "tooltip";
  tip.setAttribute("role", "status");
  document.body.appendChild(tip);

  function mostrar(ev, html) {
    tip.innerHTML = html;
    tip.style.opacity = 1;
    const p = ev.touches ? ev.touches[0] : ev;
    const x = Math.min(p.clientX + 14, window.innerWidth - tip.offsetWidth - 8);
    const y = Math.max(p.clientY - tip.offsetHeight - 12, 8);
    tip.style.left = Math.max(8, x) + "px";
    tip.style.top = y + "px";
  }
  const ocultar = () => (tip.style.opacity = 0);

  function el(tag, attrs, parent) {
    const e = document.createElementNS(NS, tag);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  }
  function texto(parent, x, y, t, attrs = {}) {
    const e = el("text", Object.assign({ x, y }, attrs), parent);
    e.textContent = t;
    return e;
  }
  const medir = (cont) => Math.max(280, Math.round(cont.getBoundingClientRect().width) || 740);

  function lienzo(cont, alto, etiqueta, anchoFijo) {
    cont.innerHTML = "";
    const ancho = anchoFijo || medir(cont);
    const svg = el("svg", { viewBox: `0 0 ${ancho} ${alto}`, role: "img", "aria-label": etiqueta || "" }, cont);
    return { svg, ancho };
  }

  function leyenda(cont, nombres, colores) {
    const l = document.createElement("div");
    l.className = "leyenda";
    nombres.forEach((n, i) => {
      const s = document.createElement("span");
      s.innerHTML = `<i style="background:${colores[i]}"></i>${n}`;
      l.appendChild(s);
    });
    cont.prepend(l);
  }

  function bindTip(nodo, html) {
    nodo.addEventListener("mousemove", (e) => mostrar(e, html));
    nodo.addEventListener("touchstart", (e) => mostrar(e, html), { passive: true });
    nodo.addEventListener("mouseleave", ocultar);
  }

  /* ---------- Barras apiladas al 100 % (Valenciano vs Castellano) ---------- */
  function apiladas(cont, datos, o = {}) {
    if (!cont) return;
    const ancho0 = medir(cont);
    const arriba = (o.izq || 175) > ancho0 * 0.42;
    const sube = arriba ? 16 : 0;
    const altoB = o.altoBarra || 22;
    const fila = altoB + (o.sep || 10) + sube;
    const m = { t: 8, r: 12, b: 26, l: arriba ? 4 : o.izq || 175 };
    const alto = m.t + m.b + datos.length * fila;
    const { svg, ancho } = lienzo(cont, alto, o.etiqueta, ancho0);
    const X = (v) => m.l + (v / 100) * (ancho - m.l - m.r);
    const cVal = color(0), cCas = color(1);

    [0, 25, 50, 75, 100].forEach((v) => {
      el("line", { x1: X(v), x2: X(v), y1: m.t, y2: alto - m.b, class: v === 50 ? "ref" : "rejilla" }, svg);
      texto(svg, X(v), alto - m.b + 16, v + " %", { class: "eje", "text-anchor": v === 100 ? "end" : v === 0 ? "start" : "middle" });
    });

    datos.forEach((d, i) => {
      const yc = m.t + i * fila, y = yc + sube;
      const g = el("g", { class: "barra" }, svg);
      el("rect", { x: 0, y: yc, width: ancho, height: fila, fill: "transparent" }, g);
      const clsEtq = "etiqueta" + (d.destacar ? " destacada" : "");
      if (arriba) texto(g, m.l, yc + 13, d.l, { class: clsEtq });
      else texto(g, m.l - 8, y + altoB / 2 + 4, d.l, { class: clsEtq, "text-anchor": "end" });

      const wVal = Math.max(0, X(d.v) - m.l);
      const wCas = Math.max(0, X(100) - X(d.v));
      el("rect", { x: m.l, y, width: wVal, height: altoB, rx: 3, fill: cVal, class: "activo" }, g);
      el("rect", { x: X(d.v), y, width: wCas, height: altoB, rx: 3, fill: cCas, class: "activo" }, g);

      if (wVal > 46) texto(g, m.l + wVal / 2, y + altoB / 2 + 4, fmt(d.v, 1) + " %", { class: "valor blanco", "text-anchor": "middle" });
      if (wCas > 46) texto(g, X(d.v) + wCas / 2, y + altoB / 2 + 4, fmt(100 - d.v, 1) + " %", { class: "valor blanco", "text-anchor": "middle" });

      const detVotos = d.votos_val != null
        ? `<br>Valenciano: <b>${fmt(d.v, 2)} %</b> (${fmtN(d.votos_val)} votos)<br>Castellano: <b>${fmt(100 - d.v, 2)} %</b> (${fmtN(d.votos_cas)} votos)<br>Total: ${fmtN(d.n)} votos`
        : `<br>Valenciano: <b>${fmt(d.v, 2)} %</b> · Castellano: <b>${fmt(100 - d.v, 2)} %</b>`;
      const extra = d.pred ? `<br>Predominio legal: ${d.pred}` : "";
      bindTip(g, `<b>${d.l}</b>${d.prov ? " (" + d.prov + ")" : ""}${detVotos}${extra}`);
    });

    // Redibujar la línea del 50 % por encima de las barras para lectura inmediata
    el("line", { x1: X(50), x2: X(50), y1: m.t, y2: alto - m.b, class: "ref" }, svg);
    leyenda(cont, ["Valenciano", "Castellano"], [cVal, cCas]);
  }

  /* ---------- Barras horizontales simples ---------- */
  function barras(cont, datos, o = {}) {
    if (!cont) return;
    const ancho0 = medir(cont);
    const arriba = (o.izq || 195) > ancho0 * 0.42;
    const sube = arriba ? 15 : 0;
    const altoB = o.altoBarra || 18;
    const fila = altoB + (o.sep || 8) + sube;
    const m = { t: 6, r: 64, b: 26, l: arriba ? 4 : o.izq || 195 };
    const alto = m.t + m.b + datos.length * fila;
    const { svg, ancho } = lienzo(cont, alto, o.etiqueta, ancho0);
    const vmax = o.max ?? Math.min(100, Math.ceil(Math.max(...datos.map((d) => d.v), 10) / 10) * 10);
    const X = (v) => m.l + (v / vmax) * (ancho - m.l - m.r);
    const paso = o.paso || (vmax >= 80 ? 25 : vmax >= 40 ? 10 : 5);

    for (let v = 0; v <= vmax + 1e-9; v += paso) {
      el("line", { x1: X(v), x2: X(v), y1: m.t, y2: alto - m.b, class: v === o.ref ? "ref" : "rejilla" }, svg);
      texto(svg, X(v), alto - m.b + 16, fmt(v, 0) + (o.unidad ?? " %"), { class: "eje", "text-anchor": "middle" });
    }
    if (o.ref != null && o.ref <= vmax) {
      el("line", { x1: X(o.ref), x2: X(o.ref), y1: m.t, y2: alto - m.b, class: "ref" }, svg);
    }

    datos.forEach((d, i) => {
      const yc = m.t + i * fila, y = yc + sube;
      const g = el("g", { class: "barra" }, svg);
      el("rect", { x: 0, y: yc, width: ancho, height: fila, fill: "transparent" }, g);
      const clsEtq = "etiqueta" + (d.destacar ? " destacada" : "");
      const halo = "paint-order:stroke;stroke:var(--fondo);stroke-width:3px;stroke-linejoin:round;";
      if (arriba) texto(g, m.l, yc + 12, d.l, { class: clsEtq, style: halo });
      else texto(g, m.l - 8, y + altoB / 2 + 4, d.l, { class: clsEtq, "text-anchor": "end" });

      const c = d.col != null ? color(d.col) : o.colorear50 ? (d.v >= 50 ? color(0) : color(1)) : color(0);
      el("rect", { x: m.l, y: y + 1, width: Math.max(0, X(d.v) - m.l), height: altoB - 2, rx: 2.5, fill: c, class: "activo" }, g);
      texto(g, X(d.v) + 6, y + altoB / 2 + 4, fmt(d.v, o.dec ?? 1) + (o.unidad ?? " %"), {
        class: "valor pequeno" + (d.destacar ? " destacada" : ""),
      });

      const nInfo = d.votos_val != null
        ? `<br>Valenciano: ${fmtN(d.votos_val)} · Castellano: ${fmtN(d.votos_cas)} (${fmtN(d.n)} votos)`
        : d.n != null
        ? `<br>n = ${fmtN(d.n)}${o.nSufijo || ""}`
        : "";
      bindTip(g, `<b>${d.l}</b><br><b>${fmt(d.v, 2)}${o.unidad ?? " %"}</b>${nInfo}`);
    });
  }

  /* ---------- Barras agrupadas (Pública vs Privada/Concertada) ---------- */
  function grupos(cont, datos, o = {}) {
    if (!cont) return;
    const ancho0 = medir(cont);
    const arriba = (o.izq || 170) > ancho0 * 0.42;
    const sube = arriba ? 16 : 0;
    const ns = datos.series.length, altoB = o.altoBarra || 15, sep = 12;
    const fila = ns * altoB + sep + sube;
    const m = { t: 6, r: 64, b: 26, l: arriba ? 4 : o.izq || 170 };
    const alto = m.t + m.b + datos.categorias.length * fila;
    const { svg, ancho } = lienzo(cont, alto, o.etiqueta, ancho0);
    const vmax = o.max ?? 100;
    const unidad = o.unidad ?? " %";
    const X = (v) => m.l + (v / vmax) * (ancho - m.l - m.r);
    const pasoG = o.paso || (vmax >= 80 ? 25 : 20);

    for (let v = 0; v <= vmax + 1e-9; v += pasoG) {
      el("line", { x1: X(v), x2: X(v), y1: m.t, y2: alto - m.b, class: v === 50 && unidad === " %" ? "ref" : "rejilla" }, svg);
      texto(svg, X(v), alto - m.b + 16, (o.prefijoMas && v > 0 ? "+" : "") + fmt(v, 0) + unidad, { class: "eje", "text-anchor": "middle" });
    }

    const cols = datos.series.map((_, i) => color(o.colores ? o.colores[i] : i));
    datos.categorias.forEach((cat, i) => {
      const yc = m.t + i * fila, y0 = yc + sube;
      const halo = "paint-order:stroke;stroke:var(--fondo);stroke-width:3px;stroke-linejoin:round;";
      if (arriba) texto(svg, m.l, yc + 13, cat, { class: "etiqueta", style: halo });
      else texto(svg, m.l - 8, y0 + (ns * altoB) / 2 + 4, cat, { class: "etiqueta", "text-anchor": "end" });

      datos.series.forEach((s, j) => {
        const d = s.valores[i];
        if (!d || d.v == null) return;
        const y = y0 + j * altoB;
        const g = el("g", { class: "barra" }, svg);
        el("rect", { x: m.l, y, width: ancho - m.l, height: altoB, fill: "transparent" }, g);
        el("rect", { x: m.l, y: y + 1, width: Math.max(0, X(d.v) - m.l), height: altoB - 2, rx: 2, fill: cols[j], class: "activo" }, g);
        const txtVal = (o.prefijoMas && d.v > 0 ? "+" : "") + fmt(d.v, 1) + unidad;
        texto(g, X(d.v) + 5, y + altoB / 2 + 4, txtVal, { class: "valor pequeno" });
        const extra = d.extra ? `<br>${d.extra}` : "";
        const nTxt = d.n != null ? `<br>${fmtN(d.n)} centros` : "";
        bindTip(g, `<b>${cat}</b> · ${s.nombre}<br><b>${(o.prefijoMas && d.v > 0 ? "+" : "") + fmt(d.v, 2) + unidad}</b>${nTxt}${extra}`);
      });
    });
    leyenda(cont, datos.series.map((s) => s.nombre), cols);
  }

  /* ---------- Líneas (evolución 2INF a 3ESO) ---------- */
  function lineas(cont, series, o = {}) {
    if (!cont) return;
    const alto = o.alto || 320;
    const m = { t: 18, r: 22, b: 36, l: 44 };
    const { svg, ancho } = lienzo(cont, alto, o.etiqueta);
    const pts = series.flatMap((s) => s.puntos);
    const x0 = o.xmin ?? Math.min(...pts.map((p) => p.x));
    const x1 = o.xmax ?? Math.max(...pts.map((p) => p.x));
    const ymin = o.ymin ?? 20, ymax = o.ymax ?? 70;
    const X = (v) => m.l + ((v - x0) / (x1 - x0)) * (ancho - m.l - m.r);
    const Y = (v) => alto - m.b - ((v - ymin) / (ymax - ymin)) * (alto - m.t - m.b);

    for (let v = ymin; v <= ymax + 1e-9; v += (o.paso || 10)) {
      el("line", { x1: m.l, x2: ancho - m.r, y1: Y(v), y2: Y(v), class: v === 50 ? "ref" : "rejilla" }, svg);
      texto(svg, m.l - 6, Y(v) + 4, v + " %", { class: "eje", "text-anchor": "end" });
    }

    const etiquetasX = o.etiquetasX || [];
    etiquetasX.forEach((etq, idx) => {
      const xv = idx + 1;
      if (ancho < 460 && idx % 2 === 1 && idx !== etiquetasX.length - 1) return;
      texto(svg, X(xv), alto - m.b + 18, etq, { class: "eje", "text-anchor": "middle" });
    });

    (o.marcas || []).forEach((mk) => {
      el("line", { x1: X(mk.x), x2: X(mk.x), y1: m.t, y2: alto - m.b, class: "marca" }, svg);
      texto(svg, X(mk.x) + 5, m.t + 11, mk.t, { class: "eje nota" });
    });

    const cols = series.map((_, i) => color(o.colores ? o.colores[i] : i));
    series.forEach((s, i) => {
      const c = cols[i];
      const dPath = s.puntos.map((p, k) => `${k === 0 ? "M" : "L"}${X(p.x).toFixed(1)},${Y(p.y).toFixed(1)}`).join(" ");
      el("path", {
        d: dPath, fill: "none", stroke: c, "stroke-width": o.punteada && o.punteada[i] ? 2.1 : 2.5,
        "stroke-dasharray": o.punteada && o.punteada[i] ? "5 3" : "",
      }, svg);
      s.puntos.forEach((p) => {
        const g = el("g", { class: "punto" }, svg);
        el("circle", { cx: X(p.x), cy: Y(p.y), r: 11, fill: "transparent" }, g);
        el("circle", { cx: X(p.x), cy: Y(p.y), r: 3.8, fill: c, stroke: css("--fondo"), "stroke-width": 1.5 }, g);
        const nomCurso = etiquetasX[p.x - 1] || p.x;
        bindTip(g, `<b>${nomCurso}</b> · ${s.nombre}<br>Valenciano medio: <b>${fmt(p.y, 2)} %</b>`);
      });
    });
    leyenda(cont, series.map((s) => s.nombre), cols);
  }

  /* ---------- Mapas coropléticos SVG (Comunitat Valenciana y València ciudad) ---------- */
  function colorVoto(v) {
    if (v == null) return css("--fondo-2");
    // Escala divergente suave: naranja (#eb6834) en 0 % -> neutro (#e9e6de) en 50 % -> azul (#2a78d6) en 100 %
    const t = Math.max(0, Math.min(1, v / 100));
    const lerp = (a, b, f) => Math.round(a + (b - a) * f);
    let r, g, b;
    if (t < 0.5) {
      const f = t / 0.5;
      r = lerp(235, 232, f); g = lerp(104, 229, f); b = lerp(52, 222, f);
    } else {
      const f = (t - 0.5) / 0.5;
      r = lerp(232, 42, f); g = lerp(229, 120, f); b = lerp(222, 214, f);
    }
    return `rgb(${r},${g},${b})`;
  }

  function colorRenta(ren, rMin, rMax) {
    if (ren == null) return css("--fondo-2");
    const f = Math.max(0, Math.min(1, (ren - rMin) / (rMax - rMin || 1)));
    const lerp = (a, b, t) => Math.round(a + (b - a) * t);
    const r = lerp(237, 17, f), g = lerp(244, 118, f), b = lerp(236, 92, f);
    return `rgb(${r},${g},${b})`;
  }

  function proyectar(items, ancho, alto, pad) {
    let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
    items.forEach((it) =>
      it.r.forEach((ring) =>
        ring.forEach(([lon, lat]) => {
          if (lon < minX) minX = lon;
          if (lon > maxX) maxX = lon;
          if (lat < minY) minY = lat;
          if (lat > maxY) maxY = lat;
        })
      )
    );
    const cosLat = Math.cos((((minY + maxY) / 2) * Math.PI) / 180);
    const wGeo = (maxX - minX) * cosLat;
    const hGeo = maxY - minY;
    const esc = Math.min((ancho - 2 * pad) / wGeo, (alto - 2 * pad) / hGeo);
    const ox = (ancho - wGeo * esc) / 2;
    const oy = (alto - hGeo * esc) / 2;
    const P = (lon, lat) => [
      ox + (lon - minX) * cosLat * esc,
      alto - oy - (lat - minY) * esc,
    ];
    return { P, minY, maxY };
  }

  function ringsToPath(rings, P) {
    return rings
      .map((ring) =>
        ring
          .map(([lon, lat], i) => {
            const [x, y] = P(lon, lat);
            return `${i === 0 ? "M" : "L"}${x.toFixed(1)},${y.toFixed(1)}`;
          })
          .join("") + "Z"
      )
      .join(" ");
  }

  function colorDerecha(v) {
    if (v == null) return css("--fondo-2");
    // Divergente centrada en 50 %: 25 % izquierda (#c9533b) -> 50 % neutro (#e8e5de) -> 75 % derecha (#3456a8)
    const t = Math.max(0, Math.min(1, (v - 25) / 50));
    const lerp = (a, b, f) => Math.round(a + (b - a) * f);
    let r, g, b;
    if (t < 0.5) {
      const f = t / 0.5;
      r = lerp(201, 232, f); g = lerp(83, 229, f); b = lerp(59, 222, f);
    } else {
      const f = (t - 0.5) / 0.5;
      r = lerp(232, 52, f); g = lerp(229, 86, f); b = lerp(222, 168, f);
    }
    return `rgb(${r},${g},${b})`;
  }

  function mapaCV(cont, items, o = {}) {
    if (!cont || !items || !items.length) return;
    const ancho0 = medir(cont);
    const ancho = Math.min(ancho0, 740);
    const alto = Math.round(ancho * (o.propAlto || 0.92));
    const { svg } = lienzo(cont, alto, o.etiqueta, ancho);
    const { P } = proyectar(items, ancho, alto, 14);
    const vMode = o.variable || "voto";
    const rMin = o.rMin ?? 10500, rMax = o.rMax ?? 19000;

    items.forEach((d) => {
      const fill =
        vMode === "renta" ? colorRenta(d.ren, rMin, rMax) :
        vMode === "ext" ? colorRenta(d.ext, o.eMin ?? 3, o.eMax ?? 35) :
        vMode === "der" ? colorDerecha(d.der) :
        vMode === "comp" ? colorRenta(d.comp, 3, 30) :
        vMode === "hab" ? colorVoto(d.hab) :
        colorVoto(d.v);
      const p = el(
        "path",
        {
          d: ringsToPath(d.r, P),
          fill,
          stroke: css("--fondo"),
          "stroke-width": items.length > 100 ? 0.55 : 1.15,
          class: "poligono-mapa" + (o.alClic ? " clicable" : ""),
        },
        svg
      );
      const votoTxt =
        d.v != null
          ? `<br>Consulta 2025: <b>${fmt(d.v, 1)} % val.</b> · ${fmt(100 - d.v, 1)} % cas. (${fmtN(d.n)} votos)`
          : "<br>Sin centro propio en el resumen municipal";
      const cortsTxt =
        d.der != null
          ? `<br>Corts 2023: <b>${fmt(d.der, 1)} % PP+Vox+Cs</b> · ${fmt(d.comp, 1)} % Compromís`
          : "";
      const habTxt = d.hab != null ? `<br>Sabe hablar valenciano (Censo): <b>${fmt(d.hab, 1)} %</b>` : "";
      const renTxt = d.ren != null ? `<br>Renta neta media 2024: <b>${fmtN(d.ren)} €/pers.</b>` : "";
      const extTxt = d.ext != null ? `<br>Población extranjera 2024: <b>${fmt(d.ext, 1)} %</b>` : "";
      bindTip(p, `<b>${d.l}</b> (${d.prov})${votoTxt}${cortsTxt}${habTxt}${renTxt}${extTxt}`);
      if (o.alClic && d.v != null) {
        p.addEventListener("click", () => o.alClic(d));
      }
    });

    const ley = document.createElement("div");
    ley.className = "leyenda-escala";
    if (vMode === "renta") {
      ley.innerHTML =
        `<span>Menor renta (~11.000 €)</span>` +
        `<i class="barra-grad" style="background:linear-gradient(90deg,rgb(237,244,236),rgb(17,118,92))"></i>` +
        `<span>Mayor renta (~19.000 €+)</span>`;
    } else if (vMode === "ext") {
      ley.innerHTML =
        `<span>Menor % extranjera (~3 %)</span>` +
        `<i class="barra-grad" style="background:linear-gradient(90deg,rgb(237,244,236),rgb(17,118,92))"></i>` +
        `<span>Mayor % extranjera (~35 %+)</span>`;
    } else if (vMode === "der") {
      ley.innerHTML =
        `<span>≤ 25 % PP+Vox+Cs</span>` +
        `<i class="barra-grad" style="background:linear-gradient(90deg,#c9533b,#e8e5de 50%,#3456a8)"></i>` +
        `<span>≥ 75 % PP+Vox+Cs (Corts 2023)</span>`;
    } else if (vMode === "comp") {
      ley.innerHTML =
        `<span>Menor voto Compromís (~3 %)</span>` +
        `<i class="barra-grad" style="background:linear-gradient(90deg,rgb(237,244,236),rgb(17,118,92))"></i>` +
        `<span>Mayor voto Compromís (~30 %+)</span>`;
    } else if (vMode === "hab") {
      ley.innerHTML =
        `<span>0 % sabe hablar val.</span>` +
        `<i class="barra-grad" style="background:linear-gradient(90deg,#eb6834,#e8e5de 50%,#2a78d6)"></i>` +
        `<span>100 % sabe hablar val. (Censo BDT)</span>`;
    } else {
      ley.innerHTML =
        `<span>100 % Castellano</span>` +
        `<i class="barra-grad" style="background:linear-gradient(90deg,#eb6834,#e8e5de 50%,#2a78d6)"></i>` +
        `<span>100 % Valenciano</span>`;
    }
    cont.prepend(ley);
  }

  function centroideRing(ring) {
    let sx = 0, sy = 0;
    ring.forEach(([x, y]) => { sx += x; sy += y; });
    return [sx / ring.length, sy / ring.length];
  }

  function mapaValencia(cont, distritos, barrios, centros, o = {}) {
    if (!cont || !distritos || !distritos.length) return;
    cont.innerHTML = "";
    const modo = o.modo || "dual"; // "dual" | "distritos" | "barrios"
    const soloUrbano = o.zoomCentro !== false;
    const baseDis = soloUrbano ? distritos.filter((d) => d.c !== "19") : distritos;

    if (modo === "dual") {
      // Dos mapas limpios lado a lado: Red pública vs Privada/Concertada sobre contorno neutro
      const grid = document.createElement("div");
      grid.className = "dos";
      const c1 = document.createElement("div");
      const c2 = document.createElement("div");
      grid.appendChild(c1);
      grid.appendChild(c2);

      const ley = document.createElement("div");
      ley.className = "leyenda-escala";
      ley.innerHTML =
        `<span>0 % val. (100 % cast.)</span>` +
        `<i class="barra-grad" style="background:linear-gradient(90deg,#eb6834,#e8e5de 50%,#2a78d6)"></i>` +
        `<span>100 % valenciano</span>`;
      cont.appendChild(ley);
      cont.appendChild(grid);

      const dibujarPanel = (panel, titulo, esPub) => {
        const tit = document.createElement("p");
        tit.className = "titulo-graf";
        tit.style.margin = "4px 0 6px";
        tit.textContent = titulo;
        panel.appendChild(tit);
        const box = document.createElement("div");
        panel.appendChild(box);

        const ancho = Math.min(medir(box), 420);
        const alto = Math.round(ancho * 0.92);
        const { svg } = lienzo(box, alto, titulo, ancho);
        const { P } = proyectar(baseDis, ancho, alto, 10);

        baseDis.forEach((d) => {
          const p = el(
            "path",
            { d: ringsToPath(d.r, P), fill: css("--fondo-2"), stroke: css("--linea"), "stroke-width": 1.1, class: "poligono-mapa" },
            svg
          );
          const vRed = esPub ? d.vp : d.vpr;
          const vTxt = vRed != null ? `<b>${fmt(vRed, 1)} % val.</b>` : "Sin centros de esta red";
          const renTxt = d.ren != null ? `<br>Renta media: ${fmtN(d.ren)} €/pers.` : "";
          bindTip(p, `<b>${d.l}</b><br>${esPub ? "Red pública" : "Priv./Conc."}: ${vTxt}${renTxt}`);
        });

        centros.forEach((c) => {
          if ((esPub && !c.pub) || (!esPub && c.pub)) return;
          if (soloUrbano && c.lat < 39.42) return;
          const [x, y] = P(c.lon, c.lat);
          const fill = colorVoto(c.v);
          const nodo = el(
            "circle",
            { cx: x.toFixed(1), cy: y.toFixed(1), r: 5.0, fill, stroke: "#111", "stroke-width": 1.0, class: "punto-mapa" },
            svg
          );
          const renC = c.ren != null ? `<br>Renta sección: <b>${fmtN(c.ren)} €/pers.</b>` : "";
          bindTip(nodo, `<b>${c.l}</b><br>${c.bar} (${c.dis})<br>Valenciano: <b>${fmt(c.v, 1)} %</b>${renC}<br><i>Pulsa para ver curso a curso</i>`);
          if (o.alClicCentro) nodo.addEventListener("click", () => o.alClicCentro(c.c));
        });
      };

      dibujarPanel(c1, "Red pública (124 centros)", true);
      dibujarPanel(c2, "Privada / concertada (85 centros)", false);
      return;
    }

    // Vista coroplética limpia (por 19 distritos o por 88 barrios, sin puntos superpuestos)
    const items =
      modo === "barrios"
        ? (soloUrbano ? barrios.filter((b) => b.c !== "19") : barrios)
        : baseDis;
    const ancho = Math.min(medir(cont), 740);
    const alto = Math.round(ancho * 0.72);
    const { svg } = lienzo(cont, alto, o.etiqueta, ancho);
    const { P } = proyectar(items, ancho, alto, 14);
    const varMap = o.fondo || "renta";

    const colorPoligono = (d) => {
      if (varMap === "renta") return colorRenta(d.ren, 11500, 26500);
      if (varMap === "ext") return colorRenta(d.ext, 5, 28);
      if (varMap === "brecha") return d.br == null ? css("--fondo-2") : colorRenta(d.br, 0, 75);
      if (varMap === "pub") return colorVoto(d.vp);
      if (varMap === "priv") return colorVoto(d.vpr);
      return colorVoto(d.v);
    };

    items.forEach((d) => {
      const p = el(
        "path",
        { d: ringsToPath(d.r, P), fill: colorPoligono(d), stroke: css("--fondo"), "stroke-width": modo === "barrios" ? 0.8 : 1.2, class: "poligono-mapa" },
        svg
      );
      const det = [
        d.v != null ? `Media centros: <b>${fmt(d.v, 1)} % val.</b> (${d.n} centros)` : "Sin centros en la consulta",
        d.vp != null ? `Pública: <b>${fmt(d.vp, 1)} %</b>` : "",
        d.vpr != null ? `Concertada: <b>${fmt(d.vpr, 1)} %</b>` : "",
        d.br != null ? `Brecha pub − conc: <b>+${fmt(d.br, 1)} p.</b>` : "",
        d.ren != null ? `Renta 2024: <b>${fmtN(d.ren)} €/pers.</b>` : "",
        d.ext != null ? `Población extranjera: <b>${fmt(d.ext, 1)} %</b>` : "",
      ].filter(Boolean).join("<br>");
      bindTip(p, `<b>${d.l}</b><br>${det}`);

      // En vista por distritos, escribir el valor numérico en el centroide del polígono principal
      if (modo === "distritos" && d.r && d.r.length) {
        let bestRing = d.r[0];
        d.r.forEach((rg) => { if (rg.length > bestRing.length) bestRing = rg; });
        const [clon, clat] = centroideRing(bestRing);
        const [tx, ty] = P(clon, clat);
        const valShow =
          varMap === "renta" ? (d.ren != null ? fmt(d.ren / 1000, 1) + "k" : "") :
          varMap === "ext" ? (d.ext != null ? fmt(d.ext, 0) + "%" : "") :
          varMap === "brecha" ? (d.br != null ? "+" + fmt(d.br, 0) : "") :
          varMap === "pub" ? (d.vp != null ? fmt(d.vp, 0) + "%" : "") :
          varMap === "priv" ? (d.vpr != null ? fmt(d.vpr, 0) + "%" : "") :
          (d.v != null ? fmt(d.v, 0) + "%" : "");
        if (valShow) {
          texto(svg, tx, ty + 4, valShow, {
            class: "valor pequeno",
            "text-anchor": "middle",
            "pointer-events": "none",
            style: "font-weight:700;paint-order:stroke;stroke:var(--fondo);stroke-width:3px;stroke-linejoin:round;",
          });
        }
      }
    });

    const ley = document.createElement("div");
    ley.className = "leyenda-escala";
    if (varMap === "renta" || varMap === "ext" || varMap === "brecha") {
      const etq =
        varMap === "renta" ? ["Menor renta (~11.500 €)", "Mayor renta (~26.500 €)"] :
        varMap === "ext" ? ["Menor % extranjera (~5 %)", "Mayor % extranjera (~28 %)"] :
        ["Menor brecha (0 p.)", "Mayor brecha (+75 p.)"];
      ley.innerHTML =
        `<span>${etq[0]}</span>` +
        `<i class="barra-grad" style="background:linear-gradient(90deg,rgb(237,244,236),rgb(17,118,92))"></i>` +
        `<span>${etq[1]}</span>`;
    } else {
      ley.innerHTML =
        `<span>100 % Castellano</span>` +
        `<i class="barra-grad" style="background:linear-gradient(90deg,#eb6834,#e8e5de 50%,#2a78d6)"></i>` +
        `<span>100 % Valenciano</span>`;
    }
    cont.prepend(ley);
  }

  function mapaCastelloCiudad(cont, contorno, centros, o = {}) {
    if (!cont || !contorno || !centros) return;
    cont.innerHTML = "";
    const grid = document.createElement("div");
    grid.className = "dos";
    const c1 = document.createElement("div");
    const c2 = document.createElement("div");
    grid.appendChild(c1);
    grid.appendChild(c2);

    const ley = document.createElement("div");
    ley.className = "leyenda-escala";
    ley.innerHTML =
      `<span>0 % val. (100 % cast.)</span>` +
      `<i class="barra-grad" style="background:linear-gradient(90deg,#eb6834,#e8e5de 50%,#2a78d6)"></i>` +
      `<span>100 % valenciano · ◆ religioso · ● público / laico</span>`;
    cont.appendChild(ley);
    cont.appendChild(grid);

    // Encuadre centrado en la zona habitada (casco urbano + Grau de Castelló)
    const minX = -0.106, maxX = 0.032, minY = 39.954, maxY = 40.024;
    const cosLat = Math.cos((39.988 * Math.PI) / 180);

    const dibujarPanel = (panel, titulo, esPub) => {
      const tit = document.createElement("p");
      tit.className = "titulo-graf";
      tit.style.margin = "4px 0 6px";
      tit.textContent = titulo;
      panel.appendChild(tit);
      const box = document.createElement("div");
      panel.appendChild(box);

      const ancho = Math.min(medir(box), 420);
      const wGeo = (maxX - minX) * cosLat;
      const hGeo = maxY - minY;
      const alto = Math.round(ancho * (hGeo / wGeo));
      const { svg } = lienzo(box, alto, titulo, ancho);
      const pad = 10;
      const esc = Math.min((ancho - 2 * pad) / wGeo, (alto - 2 * pad) / hGeo);
      const ox = (ancho - wGeo * esc) / 2;
      const oy = (alto - hGeo * esc) / 2;
      const P = (lon, lat) => [ox + (lon - minX) * cosLat * esc, alto - oy - (lat - minY) * esc];

      // Recorte SVG para mostrar limpio el contorno municipal dentro del encuadre urbano + Grau
      const clipId = "clip-cs-" + (esPub ? "pub" : "priv");
      const defs = el("defs", {}, svg);
      const cp = el("clipPath", { id: clipId }, defs);
      el("rect", { x: 0, y: 0, width: ancho, height: alto, rx: 6 }, cp);

      const gFondo = el("g", { "clip-path": `url(#${clipId})` }, svg);
      el("rect", { x: 0, y: 0, width: ancho, height: alto, rx: 6, fill: css("--fondo-2"), "fill-opacity": 0.28 }, gFondo);
      el(
        "path",
        { d: ringsToPath(contorno.rings, P), fill: css("--fondo-2"), stroke: css("--linea"), "stroke-width": 1.3 },
        gFondo
      );
      if (o.secciones && o.secciones.length) {
        o.secciones.forEach((ringsSec) => {
          el(
            "path",
            { d: ringsToPath(ringsSec, P), fill: "none", stroke: css("--linea"), "stroke-width": 0.65, "stroke-opacity": 0.85 },
            gFondo
          );
        });
      }

      const [ux, uy] = P(-0.045, 40.014);
      const [gx, gy] = P(0.012, 39.989);
      const haloM = "paint-order:stroke;stroke:var(--fondo-2);stroke-width:3px;stroke-linejoin:round;";
      texto(gFondo, ux, uy, "Casco urbano", { class: "eje nota", "text-anchor": "middle", style: haloM });
      texto(gFondo, gx, gy, "Grau", { class: "eje nota", "text-anchor": "middle", style: haloM });

      centros.forEach((c) => {
        if ((esPub && !c.pub) || (!esPub && c.pub)) return;
        const [x, y] = P(c.lon, c.lat);
        if (x < 0 || x > ancho || y < 0 || y > alto) return;
        const fill = colorVoto(c.v);
        let nodo;
        if (!esPub && c.sub === "Concertado religioso") {
          const s = 6.2;
          nodo = el("polygon", { points: `${x},${y - s} ${x + s},${y} ${x},${y + s} ${x - s},${y}`, fill, stroke: "#111", "stroke-width": 1.2, class: "punto-mapa" }, svg);
        } else {
          nodo = el("circle", { cx: x.toFixed(1), cy: y.toFixed(1), r: esPub ? 4.9 : 5.8, fill, stroke: "#111", "stroke-width": 1.1, class: "punto-mapa" }, svg);
        }
        const zona = c.grau ? "Grau de Castelló" : "Casco urbano";
        const renTxt = c.ren != null ? `<br>Renta sección 2024: <b>${fmtN(c.ren)} €/pers.</b>` : "";
        bindTip(
          nodo,
          `<b>${c.l}</b><br>${zona} (CP ${c.cp}) · ${c.sub}<br>Valenciano medio: <b>${fmt(c.v, 1)} %</b> (${c.n_cur} cursos)${renTxt}<br><i>Pulsa para ver curso a curso</i>`
        );
        if (o.alClicCentro) nodo.addEventListener("click", () => o.alClicCentro(c.c));
      });
    };

    dibujarPanel(c1, "Red pública (50 centros: 69,7 % ciudad · 74,9 % Grau)", true);
    dibujarPanel(c2, "Privada / concertada (8 centros: 9,0 % relig. · 37,0 % laica)", false);
  }

  /* ---------- Gráfico de dispersión 2D (municipios o comarcas) ---------- */
  function dispersion(cont, puntos, o = {}) {
    if (!cont || !puntos || !puntos.length) return;
    const xKey = o.xKey || "der";
    const yKey = o.yKey || "v";
    const validos = puntos.filter((d) => d[xKey] != null && d[yKey] != null);
    const alto = o.alto || 405;
    const m = { t: 26, r: 22, b: 42, l: 46 };
    const { svg, ancho } = lienzo(cont, alto, o.etiqueta);

    texto(svg, 4, 13, o.etiquetaY || "↑ % Voto a lengua base valenciano (2025)", { class: "eje nota" });

    const xmin = o.xmin ?? 0;
    const xmax = o.xmax ?? 100;
    const ymin = o.ymin ?? 0;
    const ymax = o.ymax ?? 100;
    const X = (v) => m.l + ((v - xmin) / (xmax - xmin)) * (ancho - m.l - m.r);
    const Y = (v) => alto - m.b - ((v - ymin) / (ymax - ymin)) * (alto - m.t - m.b);

    if (o.cuadranteTransversal && xmin < 50 && xmax > 50) {
      el(
        "rect",
        {
          x: X(50),
          y: Y(ymax),
          width: X(xmax) - X(50),
          height: Y(50) - Y(ymax),
          fill: color(2),
          "fill-opacity": 0.09,
        },
        svg
      );
    }

    const pasoX = o.pasoX || (xmax - xmin <= 50 ? 10 : 20);
    for (let v = Math.ceil(xmin / pasoX) * pasoX; v <= xmax + 1e-9; v += pasoX) {
      el("line", { x1: X(v), x2: X(v), y1: m.t, y2: alto - m.b, class: v === o.xRef ? "ref" : "rejilla" }, svg);
      texto(svg, X(v), alto - m.b + 16, v + " %", { class: "eje", "text-anchor": "middle" });
    }
    for (let v = 0; v <= 100; v += 25) {
      if (v < ymin || v > ymax) continue;
      el("line", { x1: m.l, x2: ancho - m.r, y1: Y(v), y2: Y(v), class: v === o.yRef ? "ref" : "rejilla" }, svg);
      texto(svg, m.l - 6, Y(v) + 4, v + " %", { class: "eje", "text-anchor": "end" });
    }
    if (o.xRef != null && o.xRef >= xmin && o.xRef <= xmax) {
      el("line", { x1: X(o.xRef), x2: X(o.xRef), y1: m.t, y2: alto - m.b, class: "ref" }, svg);
    }
    if (o.diagonal) {
      const d0 = Math.max(xmin, ymin), d1 = Math.min(xmax, ymax);
      el("line", { x1: X(d0), y1: Y(d0), x2: X(d1), y2: Y(d1), class: "ref" }, svg);
      texto(svg, X(d1) - 6, Y(d1) + 14, "Voto 2025 = Censo hablantes", { class: "eje nota", "text-anchor": "end" });
    }
    if (o.etiquetaX) {
      texto(svg, (m.l + ancho - m.r) / 2, alto - 6, o.etiquetaX, { class: "eje", "text-anchor": "middle" });
    }
    if (o.cuadranteTransversal) {
      texto(svg, ancho - m.r - 6, m.t + 14, o.textoCuadrante || "Derecha > 50 % y Valenciano > 50 %", {
        class: "eje nota",
        "text-anchor": "end",
        style: `fill:${color(2)};font-weight:700;`,
      });
    }

    const maxN = Math.max(...validos.map((d) => d.n || 1), 1);
    const ordenados = validos.slice().sort((a, b) => (b.n || 0) - (a.n || 0));
    ordenados.forEach((d) => {
      const xv = d[xKey], yv = d[yKey];
      const cx = X(xv), cy = Y(yv);
      const r = 3.5 + 11.5 * Math.sqrt((d.n || 1) / maxN);
      const esTrans = o.cuadranteTransversal && xv > 50 && yv > 50;
      const fill = esTrans ? color(2) : yv >= 50 ? color(0) : color(1);
      const nodo = el(
        "circle",
        {
          cx: cx.toFixed(1),
          cy: cy.toFixed(1),
          r: r.toFixed(1),
          fill,
          "fill-opacity": 0.78,
          stroke: css("--fondo"),
          "stroke-width": 1.1,
          class: o.alClic && d.loc ? "punto-mapa" : "",
        },
        svg
      );
      const extraHab = d.hab != null ? `<br>Sabe hablar valenciano (Censo BDT): <b>${fmt(d.hab, 1)} %</b>` : "";
      const clicHint = o.alClic && d.loc ? "<br><i>Pulsa para abrir sus centros en el explorador</i>" : "";
      bindTip(
        nodo,
        `<b>${d.l}</b> (${d.prov})<br>` +
          `Voto valenciano 2025: <b>${fmt(d.v, 1)} %</b> (${fmtN(d.n)} votos)<br>` +
          `Corts 2023: <b>${fmt(d.der, 1)} % PP+Vox+Cs</b> · <b>${fmt(d.comp, 1)} % Compromís</b>` +
          extraHab +
          clicHint
      );
      if (o.alClic && d.loc) {
        nodo.addEventListener("click", () => o.alClic(d));
      }
    });

    // Etiquetas legibles con halo sobre los municipios/comarcas destacados
    ordenados
      .filter((d) => d.dest)
      .forEach((d) => {
        const cx = X(d[xKey]), cy = Y(d[yKey]);
        const alIzq = cx > ancho - 95;
        texto(svg, alIzq ? cx - 6 : cx + 6, cy - 4, d.l.replace("Castelló de la Plana", "Castelló"), {
          class: "valor pequeno",
          "text-anchor": alIzq ? "end" : "start",
          "pointer-events": "none",
          style: "font-weight:700;paint-order:stroke;stroke:var(--fondo);stroke-width:3px;stroke-linejoin:round;",
        });
      });

    if (o.cuadranteTransversal) {
      leyenda(
        cont,
        ["Mayoría valenciano y derecha > 50 % (transversal)", "Mayoría valenciano (izquierda ≥ 50 %)", "Mayoría castellano (< 50 % val.)"],
        [color(2), color(0), color(1)]
      );
    } else {
      leyenda(cont, ["Mayoría valenciano (≥ 50 %)", "Mayoría castellano (< 50 %)"], [color(0), color(1)]);
    }
  }

  window.G = { apiladas, barras, grupos, lineas, mapaCV, mapaValencia, mapaCastelloCiudad, dispersion, fmt, fmtN };
})();
