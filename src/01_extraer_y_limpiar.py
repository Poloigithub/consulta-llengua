"""Paso 01: Extracción, limpieza, armonización y validación cruzada de los datos oficiales.

Genera en data/processed/:
  - votos_por_provincia.csv
  - votos_por_comarca.csv
  - votos_por_localidad.csv              (531 entradas literales del PDF oficial)
  - votos_por_localidad_armonizada.csv   (530 localidades: une CASTELLÓ/CASTELLÓN DE LA PLANA)
  - resultados_centros_cursos.csv        (14.489 registros centro × curso de 1.753 centros)
  - resultados_cra_aularios.csv          (1.009 registros aulario × curso de 46 CRA y 138 aularios)
"""
from __future__ import annotations

import re

from comun import DATA_PROC, DATA_RAW

import numpy as np
import pandas as pd
import pypdf
import xlrd

ORDEN_CURSO = {
    "2INF": 1, "3INF": 2, "4INF": 3, "5INF": 4,
    "1PRI": 5, "2PRI": 6, "3PRI": 7, "4PRI": 8, "5PRI": 9, "6PRI": 10,
    "1ESO": 11, "2ESO": 12, "3ESO": 13, "4ESO": 14,
}

# Comarcas según predominio lingüístico histórico/legal (Título V de la LUEV 4/1983)
PREDOMINIO_COMARCA = {
    # Predominio castellano
    "El La Vega Baja/ El Baix Segura": "Castellano",
    "El Alto Vinalopó/ L'Alt Vinalopó": "Castellano",
    "El Alto Mijares": "Castellano",
    "El Alto Palancia": "Castellano",
    "El Rincón de Ademúz": "Castellano",
    "El Valle de Cofrentes-Ayora": "Castellano",
    "La Canal de Navarrés": "Castellano",
    "La Hoya de Buñol": "Castellano",
    "La Plana de Utiel-Requena": "Castellano",
    "La Serranía": "Castellano",
    # Mixta (Elda, Aspe, Monforte del Cid C; Novelda, Petrer, Monòver, Pinoso, Hondón, Algueña, La Romana V)
    "El Vinalopó Medio/ El Vinalopó Mitjà": "Mixta",
}


def parse_pct(val) -> float:
    if isinstance(val, (int, float)):
        return float(val)
    s = str(val).strip().replace("%", "").replace("\u2005", "").replace(",", ".")
    return float(s) if s else np.nan


def clasificar_centro(nombre: str) -> tuple[str, str]:
    n = str(nombre).upper().strip()
    if any(k in n for k in ("PRIVAT", "PRIV.", "PRIVADO", "INTEGRAT UNIÓN MUSICAL")):
        return "Privado/Concertado", "Privado / Concertado"
    if any(k in n for k in ("IES ", "IESO ", "SECCIÓ", "SECCIÓN", "SECUNDÀRIA")):
        return "Público", "Público (IES / Sección)"
    if "CRA " in n:
        return "Público", "Público (CRA)"
    if "CEE " in n:
        return "Público", "Público (CEE)"
    if any(k in n for k in ("CEIP", "CEI ", "CEP ", "EI ", "PÚBLIC")):
        return "Público", "Público (CEIP / EI)"
    return "Público", "Otro Público"


def extraer_provincias() -> pd.DataFrame:
    pdf = pypdf.PdfReader(str(DATA_RAW / "resumenes_y_normativa" / "resum_provincies.pdf"))
    rows = []
    for line in pdf.pages[0].extract_text().splitlines():
        line = line.strip()
        if not line or line.startswith(("Etiquetas", "Total")):
            continue
        m = re.match(r"^(.+?)\s+(\d+)\s+(\d+)\s+([\d,]+)%\s+([\d,]+)%$", line)
        if m:
            v_val, v_cas = int(m.group(2)), int(m.group(3))
            rows.append({
                "provincia": m.group(1).strip(),
                "votos_valenciano": v_val,
                "votos_castellano": v_cas,
                "votos_totales": v_val + v_cas,
                "pct_valenciano": parse_pct(m.group(4)),
                "pct_castellano": parse_pct(m.group(5)),
            })
    df = pd.DataFrame(rows)
    df.to_csv(DATA_PROC / "votos_por_provincia.csv", index=False)
    return df


def extraer_comarcas() -> pd.DataFrame:
    pdf = pypdf.PdfReader(str(DATA_RAW / "resumenes_y_normativa" / "resum_comarques.pdf"))
    rows = []
    prov_actual = None
    for page in pdf.pages:
        for line in page.extract_text().splitlines():
            line = line.strip()
            if not line or line.startswith("Total"):
                continue
            if "Valencià/Valenciano" in line:
                prov_actual = line.split("Valencià/Valenciano")[0].strip()
                continue
            m = re.match(r"^(.+?)\s*(\d+)\s+(\d+)\s+([\d,]+)%\s+([\d,]+)%$", line)
            if m:
                com = m.group(1).strip()
                v_val, v_cas = int(m.group(2)), int(m.group(3))
                rows.append({
                    "provincia": prov_actual,
                    "comarca": com,
                    "predominio_comarca": PREDOMINIO_COMARCA.get(com, "Valenciano"),
                    "votos_valenciano": v_val,
                    "votos_castellano": v_cas,
                    "votos_totales": v_val + v_cas,
                    "pct_valenciano": parse_pct(m.group(4)),
                    "pct_castellano": parse_pct(m.group(5)),
                })
    df = pd.DataFrame(rows)
    df.to_csv(DATA_PROC / "votos_por_comarca.csv", index=False)
    return df


def extraer_localidades() -> tuple[pd.DataFrame, pd.DataFrame]:
    pdf = pypdf.PdfReader(str(DATA_RAW / "resumenes_y_normativa" / "Resum_municipis_GVA.pdf"))
    rows = []
    prov_actual = None
    for page in pdf.pages:
        for line in page.extract_text().splitlines():
            line = line.strip()
            if not line or line.startswith("Total") or re.match(r"^\d+$", line):
                continue
            if "Valencià/Valenciano" in line:
                pref = line.split("Valencià/Valenciano")[0].strip()
                if pref:
                    prov_actual = pref
                continue
            m = re.match(r"^(.+?)\s+(\d+)\s+(\d+)\s+([\d,]+)%?\s+([\d,]+)%?$", line)
            if not m:
                raise ValueError(f"Línea no reconocida en Resum_municipis_GVA.pdf: {line!r}")
            v_val, v_cas = int(m.group(2)), int(m.group(3))
            rows.append({
                "provincia": prov_actual,
                "localidad": m.group(1).strip(),
                "votos_valenciano": v_val,
                "votos_castellano": v_cas,
                "votos_totales": v_val + v_cas,
                "pct_valenciano": parse_pct(m.group(4)),
                "pct_castellano": parse_pct(m.group(5)),
            })
    df = pd.DataFrame(rows)
    df.to_csv(DATA_PROC / "votos_por_localidad.csv", index=False)

    # Versión armonizada: unifica la doble entrada CASTELLÓ DE LA PLANA / CASTELLÓN DE LA PLANA
    df_arm = df.copy()
    df_arm["localidad"] = df_arm["localidad"].replace({"CASTELLÓN DE LA PLANA": "CASTELLÓ DE LA PLANA"})
    df_arm = (
        df_arm.groupby(["provincia", "localidad"], as_index=False)[
            ["votos_valenciano", "votos_castellano", "votos_totales"]
        ]
        .sum()
    )
    df_arm["pct_valenciano"] = (df_arm["votos_valenciano"] / df_arm["votos_totales"] * 100).round(2)
    df_arm["pct_castellano"] = (df_arm["votos_castellano"] / df_arm["votos_totales"] * 100).round(2)
    df_arm.to_csv(DATA_PROC / "votos_por_localidad_armonizada.csv", index=False)
    return df, df_arm


def extraer_centros() -> pd.DataFrame:
    rows = []
    for path in sorted((DATA_RAW / "excel").glob("*.xls")):
        wb = xlrd.open_workbook(str(path))
        sh = wb.sheet_by_index(0)
        for r in range(2, sh.nrows):
            vals = sh.row_values(r)
            if not str(vals[0]).strip() or vals[0] in ("PROVINCIA", "PROVÍNCIA"):
                continue
            tit, tipo = clasificar_centro(str(vals[4]))
            loc_raw = str(vals[2]).strip()
            loc_arm = "CASTELLÓ DE LA PLANA" if loc_raw == "CASTELLÓN DE LA PLANA" else loc_raw
            curso = str(vals[6]).strip()
            rows.append({
                "provincia": str(vals[0]).strip(),
                "comarca": str(vals[1]).strip(),
                "localidad_original": loc_raw,
                "localidad": loc_arm,
                "cod_centro": str(vals[3]).strip().zfill(8),
                "nombre_centro": str(vals[4]).strip(),
                "titularidad": tit,
                "tipo_centro": tipo,
                "nivel": str(vals[5]).strip(),
                "curso": curso,
                "orden_curso": ORDEN_CURSO.get(curso, 99),
                "pct_valenciano": parse_pct(vals[7]),
                "pct_castellano": parse_pct(vals[8]),
                "fichero_origen": path.name,
            })
    df = pd.DataFrame(rows)
    df.to_csv(DATA_PROC / "resultados_centros_cursos.csv", index=False)
    return df


def extraer_cra() -> pd.DataFrame:
    df = pd.read_excel(DATA_RAW / "excel" / "CRA3.xlsx")
    df.columns = [
        "provincia", "municipio_cra", "cod_centro", "nombre_centro", "curso",
        "ambito_linguistico", "cod_aulario", "tipo_aulario", "localidad_aulario",
        "municipio_aulario", "pct_valenciano", "pct_castellano",
    ]
    df["cod_centro"] = df["cod_centro"].astype(str).str.zfill(8)
    df["cod_aulario"] = df["cod_aulario"].astype(str).str.zfill(8)
    df["pct_valenciano"] = df["pct_valenciano"].apply(parse_pct)
    df["pct_castellano"] = df["pct_castellano"].apply(parse_pct)
    df["nivel"] = df["curso"].str.replace(r"^\d+", "", regex=True)
    df["orden_curso"] = df["curso"].map(ORDEN_CURSO).fillna(99).astype(int)
    df.to_csv(DATA_PROC / "resultados_cra_aularios.csv", index=False)
    return df


def main() -> None:
    df_prov = extraer_provincias()
    df_com = extraer_comarcas()
    df_mun, df_mun_arm = extraer_localidades()
    df_cen = extraer_centros()
    df_cra = extraer_cra()

    # Validación matemática estricta entre los tres niveles territoriales
    val_p, cas_p = df_prov["votos_valenciano"].sum(), df_prov["votos_castellano"].sum()
    val_c, cas_c = df_com["votos_valenciano"].sum(), df_com["votos_castellano"].sum()
    val_m, cas_m = df_mun["votos_valenciano"].sum(), df_mun["votos_castellano"].sum()
    assert (val_p, cas_p) == (171226, 167617), f"Totales inesperados: {val_p}, {cas_p}"
    assert (val_p, cas_p) == (val_c, cas_c) == (val_m, cas_m), "Descuadre entre niveles territoriales"

    # Validación de sumas 100 % en centros
    desv = (df_cen["pct_valenciano"] + df_cen["pct_castellano"] - 100.0).abs().max()
    assert desv < 0.05, f"Suma de porcentajes desviada: {desv}"

    print(
        f"OK: {val_p + cas_p:,} votos validados en 3 provincias, {len(df_com)} comarcas y "
        f"{len(df_mun)} localidades ({len(df_mun_arm)} armonizadas); "
        f"{len(df_cen):,} cursos en {df_cen['cod_centro'].nunique():,} centros y "
        f"{len(df_cra):,} registros CRA en {df_cra['cod_aulario'].nunique()} aularios."
    )


if __name__ == "__main__":
    main()
