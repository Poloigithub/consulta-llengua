"""Paso 03: Gráficos estáticos PNG en output/graficos/ para el informe en Markdown."""
from __future__ import annotations

import os
os.environ.setdefault("MPLCONFIGDIR", "/tmp/mplconfig_consulta_llengua")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from comun import AZUL, DATA_PROC, FONDO, FONDO2, FUENTE, GRAFICOS, LINEA, NARANJA, TABLAS, TEXTO, TEXTO2, VERDE


def estilo_base() -> None:
    plt.rcParams["font.family"] = FUENTE
    plt.rcParams["axes.edgecolor"] = LINEA
    plt.rcParams["axes.linewidth"] = 0.8


def limpiar_ejes(ax) -> None:
    ax.set_facecolor(FONDO)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(colors=TEXTO2, length=0, labelsize=10)
    ax.grid(axis="x", color=LINEA, lw=0.8)
    ax.set_axisbelow(True)


def main() -> None:
    estilo_base()
    t_prov = pd.read_csv(TABLAS / "01_resumen_provincias.csv")
    t_com = pd.read_csv(TABLAS / "02_resumen_comarcas.csv")
    t_tam = pd.read_csv(TABLAS / "04_gradiente_tamano_localidad.csv")
    t_tit = pd.read_csv(TABLAS / "06_brecha_titularidad.csv")
    t_cur = pd.read_csv(TABLAS / "07_evolucion_cursos_y_composicion.csv")
    t_pol = pd.read_csv(TABLAS / "08_distribucion_aulas_anexo1.csv")

    # 1. Provincias y total CV
    fig, ax = plt.subplots(figsize=(8.2, 3.6), dpi=150, facecolor=FONDO)
    limpiar_ejes(ax)
    orden = t_prov.iloc[::-1].reset_index(drop=True)
    y = np.arange(len(orden))
    ax.barh(y, orden["pct_valenciano"], color=AZUL, height=0.56, label="Valenciano")
    ax.barh(y, orden["pct_castellano"], left=orden["pct_valenciano"], color=NARANJA, height=0.56, label="Castellano")
    ax.axvline(50, color=TEXTO, lw=1, ls="--", alpha=0.6)
    ax.set_yticks(y, orden["provincia"])
    ax.set_xlim(0, 100)
    ax.set_xticks([0, 25, 50, 75, 100], ["0 %", "25 %", "50 %", "75 %", "100 %"])
    for i, r in orden.iterrows():
        ax.text(r["pct_valenciano"] / 2, i, f"{r['pct_valenciano']:.1f} %".replace(".", ","),
                color="white", weight="bold", ha="center", va="center", fontsize=9.5)
        ax.text(r["pct_valenciano"] + r["pct_castellano"] / 2, i, f"{r['pct_castellano']:.1f} %".replace(".", ","),
                color="white", weight="bold", ha="center", va="center", fontsize=9.5)
    ax.set_title("Elección de lengua base por provincia (% de votos válidos)", loc="left", color=TEXTO, weight="bold", fontsize=12, pad=12)
    ax.legend(frameon=False, loc="lower right", ncol=2, fontsize=9.5)
    fig.tight_layout()
    fig.savefig(GRAFICOS / "01_provincias.png", facecolor=FONDO)
    plt.close(fig)

    # 2. Ranking de las 33 comarcas
    fig, ax = plt.subplots(figsize=(8.6, 10.2), dpi=150, facecolor=FONDO)
    limpiar_ejes(ax)
    c_ord = t_com.sort_values("pct_valenciano", ascending=True).reset_index(drop=True)
    y = np.arange(len(c_ord))
    cols = [AZUL if v >= 50 else NARANJA for v in c_ord["pct_valenciano"]]
    ax.barh(y, c_ord["pct_valenciano"], color=cols, height=0.68)
    ax.axvline(50, color=TEXTO2, lw=1, ls="--")
    ax.set_yticks(y, c_ord["comarca"], fontsize=8.8)
    ax.set_xlim(0, 108)
    ax.set_xticks([0, 25, 50, 75, 100], ["0 %", "25 %", "50 %", "75 %", "100 %"])
    for i, r in c_ord.iterrows():
        ax.text(r["pct_valenciano"] + 1.0, i, f"{r['pct_valenciano']:.1f} %".replace(".", ","),
                va="center", fontsize=8.2, color=TEXTO)
    ax.set_title("Voto a lengua base valenciano en las 33 comarcas (%)", loc="left", color=TEXTO, weight="bold", fontsize=12, pad=10)
    fig.tight_layout()
    fig.savefig(GRAFICOS / "02_comarcas.png", facecolor=FONDO)
    plt.close(fig)

    # 3. Gradiente por tamaño de localidad
    fig, ax = plt.subplots(figsize=(8.2, 3.8), dpi=150, facecolor=FONDO)
    limpiar_ejes(ax)
    tam_ord = t_tam.iloc[::-1].reset_index(drop=True)
    y = np.arange(len(tam_ord))
    ax.barh(y, tam_ord["pct_valenciano"], color=AZUL, height=0.55)
    ax.axvline(50, color=TEXTO2, lw=1, ls="--")
    ax.set_yticks(y, tam_ord["tramo_tamano"])
    ax.set_xlim(0, 85)
    for i, r in tam_ord.iterrows():
        ax.text(r["pct_valenciano"] + 1.2, i, f"{r['pct_valenciano']:.1f} %".replace(".", ","),
                va="center", fontsize=9.5, color=TEXTO, weight="bold")
    ax.set_title("El gradiente urbano: % de voto al valenciano según tamaño de la localidad", loc="left", color=TEXTO, weight="bold", fontsize=11.5, pad=10)
    fig.tight_layout()
    fig.savefig(GRAFICOS / "03_gradiente_urbano.png", facecolor=FONDO)
    plt.close(fig)

    # 4. Brecha Público vs Privado/Concertado
    fig, ax = plt.subplots(figsize=(8.2, 3.8), dpi=150, facecolor=FONDO)
    limpiar_ejes(ax)
    tit_ord = t_tit.iloc[::-1].reset_index(drop=True)
    y = np.arange(len(tit_ord))
    h = 0.34
    ax.barh(y + h / 2, tit_ord["media_val_publico"], height=h, color=AZUL, label="Red pública")
    ax.barh(y - h / 2, tit_ord["media_val_priv_conc"], height=h, color=NARANJA, label="Privada / concertada")
    ax.set_yticks(y, tit_ord["ambito"])
    ax.set_xlim(0, 90)
    for i, r in tit_ord.iterrows():
        ax.text(r["media_val_publico"] + 1.0, i + h / 2, f"{r['media_val_publico']:.1f} %".replace(".", ","), va="center", fontsize=8.8, color=TEXTO)
        ax.text(r["media_val_priv_conc"] + 1.0, i - h / 2, f"{r['media_val_priv_conc']:.1f} %".replace(".", ","), va="center", fontsize=8.8, color=TEXTO)
    ax.set_title("Promedio de % valenciano por curso: red pública frente a privada-concertada", loc="left", color=TEXTO, weight="bold", fontsize=11.5, pad=10)
    ax.legend(frameon=False, loc="lower right", fontsize=9.5)
    fig.tight_layout()
    fig.savefig(GRAFICOS / "04_brecha_titularidad.png", facecolor=FONDO)
    plt.close(fig)

    # 5. Evolución por curso y efecto composición
    fig, ax = plt.subplots(figsize=(8.4, 4.4), dpi=150, facecolor=FONDO)
    ax.set_facecolor(FONDO)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(axis="y", color=LINEA, lw=0.8)
    x = np.arange(len(t_cur))
    ax.plot(x, t_cur["media_val_bruta"], color=TEXTO, lw=2.4, marker="o", ms=5, label="Media bruta (todos los cursos)")
    ax.plot(x, t_cur["media_val_publica"], color=AZUL, lw=2.2, marker="o", ms=4.5, label="Red pública (todos los municipios)")
    ax.plot(x, t_cur["media_val_publica_municipios_con_ies"], color=VERDE, lw=2.0, ls="--", marker="s", ms=4, label="Red pública (mismos municipios con IES)")
    ax.plot(x[1:], t_cur["media_val_privada"].iloc[1:], color=NARANJA, lw=2.2, marker="o", ms=4.5, label="Privada / concertada")
    ax.set_xticks(x, t_cur["curso"], fontsize=9)
    ax.set_ylim(20, 70)
    ax.set_yticks([20, 30, 40, 50, 60, 70], ["20 %", "30 %", "40 %", "50 %", "60 %", "70 %"])
    ax.tick_params(colors=TEXTO2, length=0)
    ax.set_title("De Infantil (2 años) a 3.º de ESO: caída bruta frente a estabilidad por red", loc="left", color=TEXTO, weight="bold", fontsize=11.5, pad=10)
    ax.legend(frameon=False, loc="lower left", fontsize=8.8)
    fig.tight_layout()
    fig.savefig(GRAFICOS / "05_evolucion_etapas.png", facecolor=FONDO)
    plt.close(fig)

    # 6. Polarización en las aulas
    fig, ax = plt.subplots(figsize=(8.4, 4.2), dpi=150, facecolor=FONDO)
    limpiar_ejes(ax)
    y = np.arange(len(t_pol))
    cols_p = [NARANJA]*4 + [TEXTO2] + [AZUL]*4
    ax.barh(y, t_pol["pct_sobre_total"], color=cols_p, height=0.62)
    ax.set_yticks(y, t_pol["tramo"], fontsize=9)
    ax.set_xlim(0, 18)
    for i, r in t_pol.iterrows():
        ax.text(r["pct_sobre_total"] + 0.25, i, f"{r['pct_sobre_total']:.1f} % ({int(r['cursos_total'])})".replace(".", ","), va="center", fontsize=8.5, color=TEXTO)
    ax.set_title("Distribución de los 14.489 cursos por tramos de voto al valenciano", loc="left", color=TEXTO, weight="bold", fontsize=11.5, pad=10)
    fig.tight_layout()
    fig.savefig(GRAFICOS / "06_polarizacion_aulas.png", facecolor=FONDO)
    plt.close(fig)

    # 7. Efecto tijera renta del barrio × titularidad en València ciudad
    t_vq = pd.read_csv(TABLAS / "12_valencia_cuartiles_barrio_ols.csv")
    fig, ax = plt.subplots(figsize=(8.2, 4.0), dpi=150, facecolor=FONDO)
    limpiar_ejes(ax)
    y = np.arange(len(t_vq))
    h = 0.34
    ax.barh(y + h / 2, t_vq["pct_val_publico"], height=h, color=AZUL, label="Red pública")
    ax.barh(y - h / 2, t_vq["pct_val_priv_conc"], height=h, color=NARANJA, label="Privada / concertada")
    ax.set_yticks(y, [f"{r['cuartil_renta_secc']}\n(~{int(r['renta_media_persona']):,} €/pers.)".replace(",", ".") for _, r in t_vq.iterrows()], fontsize=9)
    ax.set_xlim(0, 80)
    for i, r in t_vq.iterrows():
        ax.text(r["pct_val_publico"] + 1.0, i + h / 2, f"{r['pct_val_publico']:.1f} %".replace(".", ","), va="center", fontsize=8.8, color=TEXTO)
        ax.text(r["pct_val_priv_conc"] + 1.0, i - h / 2, f"{r['pct_val_priv_conc']:.1f} %".replace(".", ","), va="center", fontsize=8.8, color=TEXTO)
    ax.set_title("València ciudad: % valenciano según renta de la sección censal y red del centro", loc="left", color=TEXTO, weight="bold", fontsize=11.2, pad=10)
    ax.legend(frameon=False, loc="lower right", fontsize=9.5)
    fig.tight_layout()
    fig.savefig(GRAFICOS / "07_renta_valencia_barrios.png", facecolor=FONDO)
    plt.close(fig)

    # 8. Efecto tijera en las 4 grandes ciudades (brecha pública - concertada según renta de la sección censal)
    t_4c = pd.read_csv(TABLAS / "17_efecto_tijera_cuatro_grandes_ciudades.csv")
    fig, ax = plt.subplots(figsize=(8.4, 4.0), dpi=150, facecolor=FONDO)
    limpiar_ejes(ax)
    ord_4c = t_4c.iloc[::-1].reset_index(drop=True)
    y = np.arange(len(ord_4c))
    h = 0.34
    ax.barh(y - h / 2, ord_4c["brecha_renta_baja_pp"], height=h, color=TEXTO2, alpha=0.65, label="Secciones bajo la mediana de renta")
    ax.barh(y + h / 2, ord_4c["brecha_renta_alta_pp"], height=h, color=AZUL, label="Secciones sobre la mediana de renta")
    ax.set_yticks(y, ord_4c["ciudad"], fontsize=9.5)
    ax.set_xlim(0, 72)
    for i, r in ord_4c.iterrows():
        ax.text(r["brecha_renta_baja_pp"] + 1.0, i - h / 2, f"+{r['brecha_renta_baja_pp']:.1f} p.".replace(".", ","), va="center", fontsize=8.8, color=TEXTO)
        ax.text(r["brecha_renta_alta_pp"] + 1.0, i + h / 2, f"+{r['brecha_renta_alta_pp']:.1f} p.".replace(".", ","), va="center", fontsize=8.8, color=TEXTO, weight="bold")
    ax.set_title("Efecto tijera en las 4 grandes urbes: brecha pública − concertada según renta del barrio", loc="left", color=TEXTO, weight="bold", fontsize=11.0, pad=10)
    ax.legend(frameon=False, loc="lower right", fontsize=9)
    fig.tight_layout()
    fig.savefig(GRAFICOS / "08_tijera_4ciudades.png", facecolor=FONDO)
    plt.close(fig)

    # 9. Voto a PP+Vox+Cs (Corts 2023) frente a voto al valenciano (2025) en 459 municipios
    mun_el = pd.read_csv(DATA_PROC / "municipios_renta_2024.csv").dropna(subset=["pct_derecha_23", "pct_valenciano"]).copy()
    fig, ax = plt.subplots(figsize=(8.6, 5.2), dpi=150, facecolor=FONDO)
    ax.set_facecolor(FONDO)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(True, color=LINEA, lw=0.7)
    ax.axvspan(50, 100, ymin=0.5, ymax=1.0, color=VERDE, alpha=0.08)
    ax.axhline(50, color=TEXTO2, lw=1, ls="--", alpha=0.7)
    ax.axvline(50, color=TEXTO2, lw=1, ls="--", alpha=0.7)
    es_trans = (mun_el["pct_derecha_23"] > 50) & (mun_el["pct_valenciano"] > 50)
    cols_sc = np.where(es_trans, VERDE, np.where(mun_el["pct_valenciano"] >= 50, AZUL, NARANJA))
    sizes = np.clip(np.sqrt(mun_el["votos_totales"]) * 1.4, 14, 240)
    ax.scatter(mun_el["pct_derecha_23"], mun_el["pct_valenciano"], s=sizes, c=cols_sc, alpha=0.72, edgecolors="white", linewidths=0.5)
    for nom_dest in ("València", "Alicante/Alacant", "Elche/Elx", "Castelló de la Plana", "Onda", "Alzira", "Algemesí", "Benicarló", "Vila-real", "Gandia", "Orihuela"):
        f_m = mun_el[mun_el["nom_ine"] == nom_dest]
        if len(f_m):
            rm = f_m.iloc[0]
            etq_c = nom_dest.split("/")[0].replace("Castelló de la Plana", "Castelló")
            ax.annotate(etq_c, (rm["pct_derecha_23"], rm["pct_valenciano"]), xytext=(4, 3), textcoords="offset points", fontsize=8, color=TEXTO, weight="bold")
    ax.set_xlim(15, 88)
    ax.set_ylim(-3, 104)
    ax.set_xlabel("% Voto a PP + Vox + Cs en Les Corts Valencianes (mayo 2023)", fontsize=9.5, color=TEXTO2)
    ax.set_ylabel("% Voto a lengua base valenciano (2025)", fontsize=9.5, color=TEXTO2)
    ax.text(86.5, 97, "Cuadrante transversal\nDerecha > 50 % y Valenciano > 50 %\n(110 de 195 municipios)", ha="right", va="top", fontsize=8.4, color=VERDE, weight="bold")
    ax.set_title("Voto autonómico 2023 frente a elección de lengua base 2025 (459 municipios)", loc="left", color=TEXTO, weight="bold", fontsize=11.5, pad=10)
    fig.tight_layout()
    fig.savefig(GRAFICOS / "09_corts2023_transversal.png", facecolor=FONDO)
    plt.close(fig)

    print("Generados 9 gráficos estáticos PNG en output/graficos/.")


if __name__ == "__main__":
    main()
