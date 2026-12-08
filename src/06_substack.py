"""Paso 06: Genera la imagen de portada (16:9, 2400×1350 px) y lámina de 4 claves para Substack en output/substack/."""
from __future__ import annotations

import os
os.environ.setdefault("MPLCONFIGDIR", "/tmp/mplconfig_consulta_llengua")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np
import pandas as pd

from comun import AZUL, DATA_PROC, FONDO, FONDO2, FUENTE, LINEA, NARANJA, TABLAS, TEXTO, TEXTO2, VERDE

SUBSTACK_DIR = TABLAS.parent / "substack"


def fnum(val: float, dec: int = 1, plus: bool = False) -> str:
    fmt = f"{val:+.{dec}f}" if plus else f"{val:.{dec}f}"
    return fmt.replace(".", ",")


def generar_portada() -> None:
    plt.rcParams["font.family"] = FUENTE
    t_prov = pd.read_csv(TABLAS / "01_resumen_provincias.csv")

    # 2400 x 1350 px (16:9 exacto de Substack)
    fig = plt.figure(figsize=(12, 6.75), dpi=200, facecolor=FONDO)
    ax_bg = fig.add_axes((0, 0, 1, 1), facecolor="none")
    ax_bg.set_xlim(0, 1)
    ax_bg.set_ylim(0, 1)
    ax_bg.axis("off")
    ax_bg.add_patch(plt.Rectangle((0, 0), 0.012, 1, color=AZUL, zorder=1))

    # Columna izquierda: titular y cifra central
    fig.text(0.050, 0.895, "APUNTES · DATOS DE LA CONSULTA ESCOLAR EN LA C. VALENCIANA", fontsize=11.2, color=AZUL, weight="bold")
    fig.text(
        0.050, 0.625,
        "¿Qué votaron de verdad\nlas familias en la consulta\nde la lengua base?",
        fontsize=30.5, color=TEXTO, weight="bold", linespacing=1.10, va="bottom",
    )
    fig.text(0.050, 0.455, "50,5 %  vs.  49,5 %", fontsize=35.5, color=AZUL, weight="bold", va="bottom")
    fig.text(
        0.050, 0.425,
        "Solo 3.609 votos separaron al valenciano (171.226)\n"
        "del castellano (167.617), pero detrás del empate hay\n"
        "tres provincias opuestas, un vuelco transversal en\n"
        "feudos de PP y Vox y una fractura interna por barrio.",
        fontsize=13.0, color=TEXTO2, va="top", linespacing=1.38,
    )

    fig.text(0.050, 0.085, "poloigithub.github.io/consulta-llengua", fontsize=13, color=TEXTO, weight="bold")
    fig.text(
        0.050, 0.045,
        "338.843 votos · 33 comarcas · 530 localidades · 1.753 centros · @poloi",
        fontsize=11, color=TEXTO2,
    )

    # Tarjeta 1 (fondo dibujado en ax_bg debajo de ax)
    ax_bg.add_patch(FancyBboxPatch(
        (0.548, 0.475), 0.414, 0.430,
        boxstyle="round,pad=0.008,rounding_size=0.018",
        facecolor=FONDO2, edgecolor=LINEA, linewidth=1.0, zorder=1,
    ))
    fig.text(0.568, 0.868, "1. Tres provincias, tres mayorías (% votos)", fontsize=11.8, color=TEXTO, weight="bold")

    ax = fig.add_axes((0.635, 0.525, 0.308, 0.305), facecolor=FONDO2)
    for lado in ax.spines.values():
        lado.set_visible(False)

    etiquetas = ["Alacant", "València", "Castelló", "Total CV"]
    mapa = {
        "Alacant": t_prov[t_prov["provincia"].str.contains("Alacant")].iloc[0],
        "València": t_prov[t_prov["provincia"].str.contains("València")].iloc[0],
        "Castelló": t_prov[t_prov["provincia"].str.contains("Castelló")].iloc[0],
        "Total CV": t_prov[t_prov["provincia"].str.contains("Total")].iloc[0],
    }
    y = np.arange(len(etiquetas))
    vals_v = [float(mapa[k]["pct_valenciano"]) for k in etiquetas]
    vals_c = [float(mapa[k]["pct_castellano"]) for k in etiquetas]

    ax.barh(y, vals_v, color=AZUL, height=0.56)
    ax.barh(y, vals_c, left=vals_v, color=NARANJA, height=0.56)
    ax.axvline(50, color=TEXTO, lw=1.1, ls="--", alpha=0.65)
    ax.set_yticks(y, etiquetas)
    ax.set_xlim(0, 100)
    ax.set_xticks([0, 50, 100], ["0 %", "50 %", "100 %"])
    ax.tick_params(colors=TEXTO, labelsize=11, length=0)
    ax.xaxis.set_tick_params(colors=TEXTO2, labelsize=9.5)
    for i, (vv, vc) in enumerate(zip(vals_v, vals_c)):
        ax.text(vv / 2, i, fnum(vv, 1) + "%", color="white", weight="bold", ha="center", va="center", fontsize=10.2)
        ax.text(vv + vc / 2, i, fnum(vc, 1) + "%", color="white", weight="bold", ha="center", va="center", fontsize=10.2)

    # Tres tarjetas KPI inferiores a la derecha
    y_positions = [0.332, 0.190, 0.048]
    titles_kpi = [
        ("2. Pública frente a concertada", "+31,7 p.", "59,9 % pública vs. 30,3 % conc. (coop. 55,8 %)", AZUL),
        ("3. Municipios con mayoría PP+Vox", "56,5 %", "En 108 de 191 ganó el valenciano (Onda 81,4 %)", VERDE),
        ("4. Voto 2025 vs. Censo hablantes", "51,2 %", "Calca quién sabe hablarlo; 18 comarcas votan más", TEXTO),
    ]
    for yp, (lbl_top, big_num, sub_txt, col_num) in zip(y_positions, titles_kpi):
        ax_bg.add_patch(FancyBboxPatch(
            (0.548, yp), 0.414, 0.112,
            boxstyle="round,pad=0.008,rounding_size=0.015",
            facecolor=FONDO2, edgecolor=LINEA, linewidth=1.0, zorder=1,
        ))
        fig.text(0.568, yp + 0.075, lbl_top, fontsize=10.8, color=TEXTO, weight="bold", va="center")
        fig.text(0.568, yp + 0.031, sub_txt, fontsize=9.6, color=TEXTO2, va="center")
        fig.text(0.946, yp + 0.056, big_num, fontsize=18.0, color=col_num, weight="bold", ha="right", va="center")

    SUBSTACK_DIR.mkdir(parents=True, exist_ok=True)
    salida = SUBSTACK_DIR / "portada_substack.png"
    fig.savefig(salida, facecolor=FONDO)
    plt.close(fig)
    print(f"Guardada portada Substack: {salida}")


def generar_cuatro_claves() -> None:
    plt.rcParams["font.family"] = FUENTE
    t_4c = pd.read_csv(TABLAS / "17_efecto_tijera_cuatro_grandes_ciudades.csv")
    mun_el = pd.read_csv(DATA_PROC / "municipios_renta_2024.csv").dropna(subset=["pct_derecha_23", "pct_valenciano"]).copy()
    com_hab = pd.read_csv(DATA_PROC / "comarcas_electoral_conocimiento.csv")

    fig, axes = plt.subplots(2, 2, figsize=(13.0, 8.8), dpi=180, facecolor=FONDO)
    fig.subplots_adjust(left=0.148, right=0.965, top=0.865, bottom=0.085, wspace=0.36, hspace=0.38)

    fig.text(0.035, 0.948, "CUATRO CLAVES EN LOS DATOS DE LA CONSULTA DE LA LENGUA BASE", fontsize=11, color=AZUL, weight="bold")
    fig.text(0.035, 0.910, "Territorio, red escolar y barrio, voto transversal y uso real del idioma", fontsize=17.5, color=TEXTO, weight="bold")

    # Panel 1: Castelló y grandes urbes / coronas
    ax1 = axes[0, 0]
    ax1.set_facecolor(FONDO)
    for s in ("top", "right", "left"):
        ax1.spines[s].set_visible(False)
    ax1.grid(axis="x", color=LINEA, lw=0.8)
    ax1.set_axisbelow(True)
    items1 = [
        ("Alacant (ciudad)", 16.55),
        ("València (ciudad)", 34.26),
        ("Elx (municipio)", 42.79),
        ("Castelló de la Plana", 60.70),
        ("L'Horta Sud (cinturón)", 64.92),
        ("Provincia de Castelló", 70.50),
    ]
    y1 = np.arange(len(items1))
    vals1 = [v for _, v in items1]
    cols1 = [AZUL if v >= 50 else NARANJA for v in vals1]
    ax1.barh(y1, vals1, color=cols1, height=0.56)
    ax1.axvline(50, color=TEXTO2, lw=1, ls="--")
    ax1.set_yticks(y1, [k for k, _ in items1], fontsize=9.2)
    ax1.set_xlim(0, 92)
    ax1.set_xticks([0, 25, 50, 75], ["0 %", "25 %", "50 %", "75 %"])
    ax1.tick_params(length=0, colors=TEXTO2, labelsize=8.8)
    for i, v in enumerate(vals1):
        ax1.text(v + 1.4, i, fnum(v, 1) + " %", va="center", fontsize=8.8, color=TEXTO, weight="bold")
    ax1.set_title("1. Capitales vs. cinturones y bastión de Castelló", loc="left", fontsize=10.8, weight="bold", color=TEXTO, pad=8)

    # Panel 2: Efecto tijera en las 4 grandes ciudades
    ax2 = axes[0, 1]
    ax2.set_facecolor(FONDO)
    for s in ("top", "right", "left"):
        ax2.spines[s].set_visible(False)
    ax2.grid(axis="x", color=LINEA, lw=0.8)
    ax2.set_axisbelow(True)
    ord_4c = t_4c.iloc[::-1].reset_index(drop=True)
    ord_4c["etq"] = ord_4c["ciudad"].str.replace(" (+Grau)", "", regex=False)
    y2 = np.arange(len(ord_4c))
    h = 0.34
    ax2.barh(y2 - h / 2, ord_4c["brecha_renta_baja_pp"], height=h, color=TEXTO2, alpha=0.6, label="Barrios renta baja")
    ax2.barh(y2 + h / 2, ord_4c["brecha_renta_alta_pp"], height=h, color=AZUL, label="Barrios renta alta")
    ax2.set_yticks(y2, ord_4c["etq"], fontsize=9.2)
    ax2.set_xlim(0, 74)
    ax2.set_xticks([0, 20, 40, 60], ["0 p.", "+20 p.", "+40 p.", "+60 p."])
    ax2.tick_params(length=0, colors=TEXTO2, labelsize=8.8)
    for i, r in ord_4c.iterrows():
        ax2.text(r["brecha_renta_baja_pp"] + 1.1, i - h / 2, fnum(r["brecha_renta_baja_pp"], 1, plus=True) + " p.", va="center", fontsize=8.3, color=TEXTO)
        ax2.text(r["brecha_renta_alta_pp"] + 1.1, i + h / 2, fnum(r["brecha_renta_alta_pp"], 1, plus=True) + " p.", va="center", fontsize=8.3, color=TEXTO, weight="bold")
    ax2.legend(frameon=False, loc="lower right", fontsize=8.3)
    ax2.set_title("2. Brecha pública − concertada según renta", loc="left", fontsize=10.8, weight="bold", color=TEXTO, pad=8)

    # Panel 3: Scatter Corts 2023 vs Consulta 2025
    ax3 = axes[1, 0]
    ax3.set_facecolor(FONDO)
    for s in ("top", "right"):
        ax3.spines[s].set_visible(False)
    ax3.grid(True, color=LINEA, lw=0.7)
    ax3.axvspan(50, 90, ymin=0.5, ymax=1.0, color=VERDE, alpha=0.10)
    ax3.axhline(50, color=TEXTO2, lw=1, ls="--", alpha=0.7)
    ax3.axvline(50, color=TEXTO2, lw=1, ls="--", alpha=0.7)
    es_tr = (mun_el["pct_derecha_23"] > 50) & (mun_el["pct_valenciano"] > 50)
    c_sc = np.where(es_tr, VERDE, np.where(mun_el["pct_valenciano"] >= 50, AZUL, NARANJA))
    sz = np.clip(np.sqrt(mun_el["votos_totales"]) * 1.1, 10, 170)
    ax3.scatter(mun_el["pct_derecha_23"], mun_el["pct_valenciano"], s=sz, c=c_sc, alpha=0.72, edgecolors="white", linewidths=0.4)
    for exact_nom, lb, off in [
        ("València", "València", (4, -7)),
        ("Alacant/Alicante", "Alacant", (4, 2)),
        ("Castelló de la Plana/Castellón de la Plana", "Castelló", (4, 2)),
        ("Onda", "Onda", (5, -7)),
        ("Alzira", "Alzira", (4, -7)),
        ("Algemesí", "Algemesí", (3, 5)),
    ]:
        fm = mun_el[mun_el["nom_ine"] == exact_nom]
        if len(fm):
            rm = fm.iloc[0]
            ax3.annotate(lb, (rm["pct_derecha_23"], rm["pct_valenciano"]), xytext=off, textcoords="offset points", fontsize=7.8, weight="bold", color=TEXTO)
    ax3.set_xlim(18, 86)
    ax3.set_ylim(-2, 103)
    ax3.tick_params(length=0, colors=TEXTO2, labelsize=8.5)
    ax3.set_xlabel("% Voto PP + Vox + Cs (Corts 2023)", fontsize=8.6, color=TEXTO2)
    ax3.set_ylabel("% Valenciano (2025)", fontsize=8.6, color=TEXTO2)
    ax3.text(84.5, 97, "108 de 191 mun.\ncon derecha > 50 %\nvotan valenciano", ha="right", va="top", fontsize=7.9, color=VERDE, weight="bold")
    ax3.set_title("3. El voto transversal en municipios PP+Vox", loc="left", fontsize=10.8, weight="bold", color=TEXTO, pad=8)

    # Panel 4: Conocimiento censal vs voto escolar en comarcas seleccionadas
    ax4 = axes[1, 1]
    ax4.set_facecolor(FONDO)
    for s in ("top", "right", "left"):
        ax4.spines[s].set_visible(False)
    ax4.grid(axis="x", color=LINEA, lw=0.8)
    ax4.set_axisbelow(True)
    sel_names = ["L´Alacantí", "Valencia", "La Plana Alta", "La Marina Alta", "El Camp de Morvedre", "La Serranía"]
    sub_ch = com_hab.set_index("comarca").loc[sel_names].reset_index()
    etq4 = ["L'Alacantí", "València (ciudad)", "La Plana Alta", "La Marina Alta", "Camp de Morvedre", "La Serranía"]
    y4 = np.arange(len(sub_ch))
    ax4.barh(y4 - h / 2, sub_ch["pct_sabe_hablar_bdt"], height=h, color=VERDE, alpha=0.75, label="% Sabe hablar (Censo)")
    ax4.barh(y4 + h / 2, sub_ch["pct_valenciano"], height=h, color=AZUL, label="% Voto valenciano (2025)")
    ax4.set_yticks(y4, etq4, fontsize=9.0)
    ax4.set_xlim(0, 95)
    ax4.set_xticks([0, 25, 50, 75], ["0 %", "25 %", "50 %", "75 %"])
    ax4.tick_params(length=0, colors=TEXTO2, labelsize=8.5)
    for i, r in sub_ch.iterrows():
        dif = r["brecha_voto_menos_habla_bdt"]
        ax4.text(max(r["pct_valenciano"], r["pct_sabe_hablar_bdt"]) + 1.3, i, fnum(dif, 1, plus=True) + " p.", va="center", fontsize=8.3, color=TEXTO, weight="bold")
    ax4.legend(frameon=False, loc="lower right", fontsize=8.1)
    ax4.set_title("4. Donde se vota más (o menos) de lo que se habla", loc="left", fontsize=10.8, weight="bold", color=TEXTO, pad=8)

    fig.text(0.035, 0.018, "Fuente: Conselleria d'Educació (GVA), Corts 2023, Censo BDT e INE ADRH 2024 · poloigithub.github.io/consulta-llengua · @poloi", fontsize=8.8, color=TEXTO2)
    salida2 = SUBSTACK_DIR / "resumen_4_claves_substack.png"
    fig.savefig(salida2, facecolor=FONDO)
    plt.close(fig)
    print(f"Guardada lámina 4 claves: {salida2}")


if __name__ == "__main__":
    generar_portada()
    generar_cuatro_claves()
