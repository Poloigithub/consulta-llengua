"""Rutas comunes, constantes editoriales y utilidades de formato."""
from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/tmp/mplconfig_consulta_llengua")

# Añadir caché local de xlrd si no está instalado en el entorno activo
_XLRD_CACHE = Path.home() / ".cache/uv/wheels-v6/pypi/xlrd/2.0.2-py2.py3-none-any"
if _XLRD_CACHE.exists() and str(_XLRD_CACHE) not in sys.path:
    sys.path.append(str(_XLRD_CACHE))

RAIZ = Path(__file__).resolve().parent.parent
DATA_RAW = RAIZ / "data" / "raw"
DATA_PROC = RAIZ / "data" / "processed"
TABLAS = RAIZ / "output" / "tablas"
GRAFICOS = RAIZ / "output" / "graficos"
WEB = RAIZ / "web"

for _d in (DATA_RAW, DATA_PROC, TABLAS, GRAFICOS, WEB):
    _d.mkdir(parents=True, exist_ok=True)

# Paleta editorial (misma gama que afiliacion-sindical)
FONDO = "#fcfcfb"
FONDO2 = "#f3f2ee"
TEXTO = "#0b0b0b"
TEXTO2 = "#52514e"
LINEA = "#e4e2dc"
AZUL = "#2a78d6"      # Valenciano
NARANJA = "#eb6834"   # Castellano
VERDE = "#1baf7a"     # Tercera serie / diferencial
AVISO = "#a3471f"

FUENTE = ["Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"]


def coma(x: float | int | None, dec: int = 2) -> str:
    if x is None:
        return "—"
    return f"{x:.{dec}f}".replace(".", ",")


def entero(n: int | float | None) -> str:
    if n is None:
        return "—"
    return f"{int(round(n)):,}".replace(",", ".")


def guardar_tabla(df, nombre: str, titulo: str, nota: str = "") -> None:
    """Guarda un DataFrame como CSV y como tabla Markdown documentada en output/tablas/."""
    csv_path = TABLAS / f"{nombre}.csv"
    md_path = TABLAS / f"{nombre}.md"
    df.to_csv(csv_path, index=False)

    cols = list(df.columns)
    lines = [f"# {titulo}", ""]
    if nota:
        lines.extend([nota, ""])
    lines.append("| " + " | ".join(cols) + " |")
    lines.append("| " + " | ".join(["---"] * len(cols)) + " |")
    for _, row in df.iterrows():
        vals = []
        for v in row:
            if isinstance(v, float):
                vals.append(coma(v, 2))
            else:
                vals.append(str(v))
        lines.append("| " + " | ".join(vals) + " |")
    lines.append("")
    md_path.write_text("\n".join(lines), encoding="utf-8")
