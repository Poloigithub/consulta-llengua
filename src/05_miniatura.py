"""Paso 05: Imagen de miniatura (1200 × 630 px) para compartir en redes (Open Graph y X).

Sigue el mismo diseño editorial que afiliacion-sindical/web/miniatura.png.
"""
from __future__ import annotations

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from comun import AZUL, FONDO, FONDO2, FUENTE, LINEA, NARANJA, TABLAS, TEXTO, TEXTO2, WEB


def main() -> None:
    plt.rcParams["font.family"] = FUENTE
    t = pd.read_csv(TABLAS / "01_resumen_provincias.csv")

    fig = plt.figure(figsize=(12, 6.3), dpi=100, facecolor=FONDO)
    fig.add_artist(plt.Rectangle((0, 0), 0.012, 1, color=AZUL, transform=fig.transFigure))

    fig.text(0.055, 0.86, "CONSULTA DE LA LENGUA BASE · COMUNITAT VALENCIANA", fontsize=13.5, color=AZUL, weight="bold")
    fig.text(
        0.055, 0.575,
        "¿Qué lengua base\neligieron las familias?",
        fontsize=36, color=TEXTO, weight="bold", linespacing=1.08, va="bottom",
    )
    fig.text(0.055, 0.365, "50,5 % vs. 49,5 %", fontsize=41, color=AZUL, weight="bold", va="bottom")
    fig.text(
        0.055, 0.335,
        "3.609 votos separan al valenciano (171.226)\ndel castellano (167.617), pero el mapa se parte\npor provincia, tamaño urbano y red escolar.",
        fontsize=15.5, color=TEXTO2, va="top", linespacing=1.34,
    )
    fig.text(0.055, 0.07, "poloigithub.github.io/consulta-llengua", fontsize=14, color=TEXTO, weight="bold")
    fig.text(
        0.055, 0.035,
        "338.843 votos · 33 comarcas · 530 localidades · 1.753 centros · @poloi",
        fontsize=12, color=TEXTO2,
    )

    ax = fig.add_axes((0.605, 0.22, 0.355, 0.58), facecolor=FONDO2)
    for lado in ax.spines.values():
        lado.set_visible(False)

    etiquetas = ["Alacant", "València", "Castelló", "Total CV"]
    mapa = {
        "Alacant": t[t["provincia"].str.contains("Alacant")].iloc[0],
        "València": t[t["provincia"].str.contains("València")].iloc[0],
        "Castelló": t[t["provincia"].str.contains("Castelló")].iloc[0],
        "Total CV": t[t["provincia"].str.contains("Total")].iloc[0],
    }
    y = np.arange(len(etiquetas))
    vals_v = [mapa[k]["pct_valenciano"] for k in etiquetas]
    vals_c = [mapa[k]["pct_castellano"] for k in etiquetas]

    ax.barh(y, vals_v, color=AZUL, height=0.52)
    ax.barh(y, vals_c, left=vals_v, color=NARANJA, height=0.52)
    ax.axvline(50, color=TEXTO, lw=1.2, ls="--", alpha=0.65)
    ax.set_yticks(y, etiquetas)
    ax.set_xlim(0, 100)
    ax.set_xticks([0, 50, 100], ["0 %", "50 %", "100 %"])
    ax.tick_params(colors=TEXTO, labelsize=13, length=0)
    for i, (vv, vc) in enumerate(zip(vals_v, vals_c)):
        ax.text(vv / 2, i, f"{vv:.1f}%".replace(".", ","), color="white", weight="bold", ha="center", va="center", fontsize=12)
        ax.text(vv + vc / 2, i, f"{vc:.1f}%".replace(".", ","), color="white", weight="bold", ha="center", va="center", fontsize=12)
    ax.set_title("Valenciano (azul) vs. castellano (naranja)", loc="left", fontsize=13.5, color=TEXTO2, pad=12)

    salida = WEB / "miniatura.png"
    fig.savefig(salida, facecolor=FONDO)
    plt.close(fig)
    print(f"Guardado: {salida}")


if __name__ == "__main__":
    main()
