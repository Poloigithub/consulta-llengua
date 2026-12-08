"""Paso 01b: Cruce geográfico y socioeconómico (coordenadas GVA, INE ADRH 2024 y barrios/secciones de València).

Genera en data/processed/:
  - centros_geolocalizados.csv            (1.753 centros con coordenadas, código postal y municipio INE)
  - municipios_renta_2024.csv             (municipios INE con votos en la consulta y renta neta 2024)
  - valencia_centros_barrios_renta.csv    (209 centros de València ciudad con barrio, distrito, sección censal y renta 2024)
"""
from __future__ import annotations

import json
import unicodedata

import numpy as np
import pandas as pd

from comun import DATA_PROC, DATA_RAW

RAW_SOC = DATA_RAW / "socioeconomico"


def parse_ine_num(s) -> float:
    if pd.isna(s):
        return np.nan
    s = str(s).strip().replace(".", "").replace(",", ".")
    if s in ("", ".", "..", "-"):
        return np.nan
    try:
        return float(s)
    except ValueError:
        return np.nan


def norm(s: str) -> str:
    s = unicodedata.normalize("NFD", str(s).lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    if "(" in s and ")" in s:
        base, art = s.split("(", 1)
        art = art.split(")")[0].strip()
        s = (art + " " + base).strip()
    return " ".join(s.replace("-", " ").replace("'", " ").split())


def pip_ring(x: float, y: float, ring: list) -> bool:
    inside = False
    n = len(ring)
    j = n - 1
    for i in range(n):
        xi, yi = ring[i][0], ring[i][1]
        xj, yj = ring[j][0], ring[j][1]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-18) + xi):
            inside = not inside
        j = i
    return inside


def add_bbox_rings(items: list[dict], key_rings: str = "rings"):
    out = []
    for it in items:
        pts = [p for r in it[key_rings] for p in r]
        if not pts:
            continue
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        out.append(((min(xs), min(ys), max(xs), max(ys)), it))
    return out


def find_in_rings(lon: float, lat: float, bbox_items) -> dict | None:
    for (x0, y0, x1, y1), it in bbox_items:
        if x0 <= lon <= x1 and y0 <= lat <= y1:
            if any(pip_ring(lon, lat, r) for r in it["rings"]):
                return it
    return None


def add_bbox_gj(features: list[dict]):
    out = []
    for f in features:
        g = f["geometry"]
        pts = g["coordinates"][0] if g["type"] == "Polygon" else [p for poly in g["coordinates"] for p in poly[0]]
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        out.append(((min(xs), min(ys), max(xs), max(ys)), f))
    return out


def find_in_gj(lon: float, lat: float, bbox_features) -> dict | None:
    for (x0, y0, x1, y1), f in bbox_features:
        if x0 <= lon <= x1 and y0 <= lat <= y1:
            g = f["geometry"]
            polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
            for poly in polys:
                if pip_ring(lon, lat, poly[0]) and not any(pip_ring(lon, lat, h) for h in poly[1:]):
                    return f["properties"]
    return None


def clasificar_subtipo(row) -> str:
    if row["titularidad"] == "Público":
        return "Público"
    cif = str(row.get("cif") or "")
    tit = str(row.get("titular") or "").upper()
    if cif.startswith("R") or any(
        k in tit
        for k in (
            "ARZOBISP", "OBISP", "PARROQ", "RELIG", "HERMAN", "HIJAS", "COMPAÑ",
            "ESCOLAP", "SALESIAN", "MARIST", "JESUIT", "FRANCISCAN", "DOMINIC",
            "CARMELIT", "AGUSTIN", "TERESIAN", "DIOCES", "CONGREG", "INST. SECULAR",
        )
    ):
        return "Concertado religioso"
    if "COOP" in tit:
        return "Cooperativa de enseñanza"
    return "Otro privado/concertado"


def main() -> None:
    df_cen = pd.read_csv(DATA_PROC / "resultados_centros_cursos.csv", dtype={"cod_centro": str})
    df_mun = pd.read_csv(DATA_PROC / "votos_por_localidad_armonizada.csv")
    df_gva = pd.read_csv(RAW_SOC / "centros_docentes_gva.csv", sep=";", dtype={"codigo": str, "codigo_postal": str})
    df_gva["cod_centro"] = df_gva["codigo"].str.zfill(8)

    df_ine = pd.read_csv(RAW_SOC / "ine_adrh_2024_cv.csv", sep=";", dtype=str)
    df_ine["valor"] = df_ine["Total"].apply(parse_ine_num)
    df_demo = pd.read_csv(RAW_SOC / "ine_demo_2024_cv.csv", sep=";", dtype=str)
    df_demo["valor"] = df_demo["Total"].apply(parse_ine_num)

    # 1. Renta municipal INE 2024
    ine_mun = df_ine[df_ine["Distritos"].isna() & df_ine["Secciones"].isna()].copy()
    ine_mun["cod_ine"] = ine_mun["Municipios"].str.extract(r"^(\d{5})")[0]
    ine_mun["nom_ine"] = ine_mun["Municipios"].str.replace(r"^\d{5}\s+", "", regex=True).str.strip()
    piv_ine_mun = (
        ine_mun.pivot_table(
            index=["cod_ine", "nom_ine"],
            columns="Indicadores de renta media y mediana",
            values="valor",
            aggfunc="first",
        )
        .reset_index()
        .rename(columns={
            "Renta neta media por persona": "renta_persona",
            "Renta neta media por hogar": "renta_hogar",
            "Mediana de la renta por unidad de consumo": "mediana_renta_uc",
        })
    )

    # 1b. Demografía municipal INE 2024
    demo_mun = df_demo[df_demo["Distritos"].isna() & df_demo["Secciones"].isna()].copy()
    demo_mun["cod_ine"] = demo_mun["Municipios"].str.extract(r"^(\d{5})")[0]
    piv_demo_mun = (
        demo_mun.pivot_table(index="cod_ine", columns="Indicadores demográficos", values="valor", aggfunc="first")
        .reset_index()
        .rename(columns={
            "Edad media de la población": "edad_media",
            "Porcentaje de población menor de 18 años": "pct_menores_18",
            "Porcentaje de población española": "pct_espanola",
            "Población": "poblacion_ine",
        })
    )
    piv_demo_mun["pct_extranjera"] = (100.0 - piv_demo_mun["pct_espanola"]).round(2)

    # 2. Centros geolocalizados + asignación a municipio INE + subtipo titularidad
    mun_simp = json.loads((RAW_SOC / "municipios_cv_simplificado.json").read_text(encoding="utf-8"))
    mun_bbox = add_bbox_rings(mun_simp)

    centros_meta = (
        df_cen.groupby("cod_centro", as_index=False)
        .agg(
            provincia=("provincia", "first"),
            comarca=("comarca", "first"),
            localidad=("localidad", "first"),
            nombre=("nombre_centro", "first"),
            titularidad=("titularidad", "first"),
            n_cursos=("curso", "count"),
            media_val=("pct_valenciano", "mean"),
        )
        .merge(df_gva[["cod_centro", "longitud", "latitud", "codigo_postal", "regimen", "titular", "cif"]], on="cod_centro", how="left")
    )
    centros_meta["subtipo_centro"] = centros_meta.apply(clasificar_subtipo, axis=1)

    centros_meta["cod_ine"] = [
        (find_in_rings(float(r["longitud"]), float(r["latitud"]), mun_bbox) or {}).get("cod_ine")
        if pd.notna(r["longitud"]) and pd.notna(r["latitud"]) else None
        for _, r in centros_meta.iterrows()
    ]
    centros_meta.to_csv(DATA_PROC / "centros_geolocalizados.csv", index=False)

    # 3. Emparejar localidades de la consulta con cod_ine y renta INE 2024
    name_to_ine = {norm(m["nombre"]): m["cod_ine"] for m in mun_simp}
    for _, r in piv_ine_mun.iterrows():
        name_to_ine.setdefault(norm(r["nom_ine"]), r["cod_ine"])

    loc_to_ine = (
        centros_meta.dropna(subset=["cod_ine"])
        .groupby("localidad")["cod_ine"]
        .agg(lambda s: s.value_counts().index[0])
        .to_dict()
    )
    df_mun["cod_ine"] = df_mun["localidad"].map(loc_to_ine)
    mask_na = df_mun["cod_ine"].isna()
    df_mun.loc[mask_na, "cod_ine"] = df_mun.loc[mask_na, "localidad"].map(lambda x: name_to_ine.get(norm(x)))

    mun_agg = (
        df_mun.dropna(subset=["cod_ine"])
        .groupby("cod_ine", as_index=False)
        .agg(
            provincia=("provincia", "first"),
            votos_valenciano=("votos_valenciano", "sum"),
            votos_castellano=("votos_castellano", "sum"),
            votos_totales=("votos_totales", "sum"),
        )
    )
    mun_agg["pct_valenciano"] = (mun_agg["votos_valenciano"] / mun_agg["votos_totales"] * 100).round(2)
    mun_agg["pct_castellano"] = (mun_agg["votos_castellano"] / mun_agg["votos_totales"] * 100).round(2)
    mun_renta = mun_agg.merge(piv_ine_mun, on="cod_ine", how="left").merge(piv_demo_mun, on="cod_ine", how="left")
    mun_renta.to_csv(DATA_PROC / "municipios_renta_2024.csv", index=False)

    # 4. València ciudad: cruce por barrio, distrito y sección censal (209 centros)
    ine_vlc_sec = df_ine[df_ine["Municipios"].str.startswith("46250") & df_ine["Secciones"].notna()].copy()
    ine_vlc_sec["cod_secc_10"] = ine_vlc_sec["Secciones"].str.extract(r"^(\d{10})")[0]
    piv_vlc_sec = (
        ine_vlc_sec.pivot_table(
            index="cod_secc_10",
            columns="Indicadores de renta media y mediana",
            values="valor",
            aggfunc="first",
        )
        .reset_index()
        .rename(columns={
            "Renta neta media por persona": "renta_persona_secc",
            "Renta neta media por hogar": "renta_hogar_secc",
            "Mediana de la renta por unidad de consumo": "mediana_uc_secc",
        })
    )

    # 4b. Demografía por sección censal de València ciudad
    demo_vlc = df_demo[df_demo["Municipios"].str.startswith("46250") & df_demo["Secciones"].notna()].copy()
    demo_vlc["cod_secc_10"] = demo_vlc["Secciones"].str.extract(r"^(\d{10})")[0]
    piv_demo_vlc = (
        demo_vlc.pivot_table(index="cod_secc_10", columns="Indicadores demográficos", values="valor", aggfunc="first")
        .reset_index()
        .rename(columns={
            "Edad media de la población": "edad_media_secc",
            "Porcentaje de población española": "pct_espanola_secc",
            "Porcentaje de población menor de 18 años": "pct_menores_18_secc",
        })
    )
    piv_demo_vlc["pct_extranjera_secc"] = (100.0 - piv_demo_vlc["pct_espanola_secc"]).round(2)

    gj_bar = add_bbox_gj(json.loads((RAW_SOC / "valencia_barrios.geojson").read_text(encoding="utf-8"))["features"])
    dis_simp = json.loads((RAW_SOC / "valencia_distritos_simplificado.json").read_text(encoding="utf-8"))
    dis_bbox = add_bbox_rings(dis_simp)
    gj_sec = add_bbox_gj(json.loads((RAW_SOC / "valencia_secciones.geojson").read_text(encoding="utf-8"))["features"])

    vlc = centros_meta[centros_meta["cod_ine"] == "46250"].copy()
    barrios, distritos, cod_distritos, seccs = [], [], [], []
    for _, r in vlc.iterrows():
        lon, lat = float(r["longitud"]), float(r["latitud"])
        pb = find_in_gj(lon, lat, gj_bar)
        pd_ = find_in_rings(lon, lat, dis_bbox)
        ps = find_in_gj(lon, lat, gj_sec)
        barrios.append(pb["nombre"] if pb else None)
        distritos.append(pd_["nombre"] if pd_ else None)
        cod_distritos.append(pd_["cod"] if pd_ else None)
        seccs.append("46250" + str(ps["coddistrit"]).zfill(2) + str(ps["codsecc"]).zfill(3) if ps else None)

    vlc["barrio"] = barrios
    vlc["distrito"] = distritos
    vlc["cod_distrito"] = cod_distritos
    vlc["cod_secc_10"] = seccs
    vlc = vlc.merge(piv_vlc_sec, on="cod_secc_10", how="left").merge(piv_demo_vlc, on="cod_secc_10", how="left")
    vlc.to_csv(DATA_PROC / "valencia_centros_barrios_renta.csv", index=False)

    print(
        f"OK socioeconómico: {centros_meta['cod_ine'].notna().sum()}/{len(centros_meta)} centros geocodificados, "
        f"{mun_renta['renta_persona'].notna().sum()} municipios con renta 2024 y "
        f"{vlc['renta_persona_secc'].notna().sum()}/{len(vlc)} centros de València con sección censal y renta."
    )


if __name__ == "__main__":
    main()
