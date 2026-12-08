"""Paso 01b: Cruce geográfico, socioeconómico, electoral (Corts 2023) y sociolingüístico (Censo BDT / INE ECEPOV 2021).

Genera en data/processed/:
  - centros_geolocalizados.csv             (1.753 centros con coordenadas, CP, municipio INE, sección censal CV, renta, % extranjera y voto Corts 2023)
  - municipios_renta_2024.csv              (municipios INE con votos en la consulta, renta/demografía 2024, Corts 2023 y conocimiento del valenciano)
  - valencia_centros_barrios_renta.csv     (209 centros de València ciudad con barrio, distrito, sección censal, renta, demografía y voto Corts 2023)
  - comarcas_electoral_conocimiento.csv    (33 comarcas con consulta 2025, voto Corts 2023 y conocimiento censal del valenciano)
"""
from __future__ import annotations

import json
import unicodedata

import numpy as np
import pandas as pd

from comun import DATA_PROC, DATA_RAW

RAW_SOC = DATA_RAW / "socioeconomico"

ECEPOV_COD_INE = {
    "Alcoy/Alcoi": "03009",
    "Alicante/Alacant": "03014",
    "Benidorm": "03031",
    "Elche/Elx": "03065",
    "Elda": "03066",
    "Orihuela": "03099",
    "San Vicente del Raspeig/SantVicent del Raspeig": "03122",
    "Torrevieja": "03133",
    "Castelló de la Plana": "12040",
    "Vila-real": "12135",
    "Gandia": "46131",
    "Paterna": "46190",
    "Sagunto/Sagunt": "46220",
    "Torrent": "46244",
    "València": "46250",
}


def parse_ine_num(s) -> float:
    if pd.isna(s):
        return np.nan
    s = str(s).strip().replace(".", "").replace(",", ".")
    if s in ("", ".", "..", "...", "-"):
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
    return " ".join(s.replace("’", " ").replace("´", " ").replace("'", " ").replace("-", " ").replace(".", "").split())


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
    df_com = pd.read_csv(DATA_PROC / "votos_por_comarca.csv")
    df_gva = pd.read_csv(RAW_SOC / "centros_docentes_gva.csv", sep=";", dtype={"codigo": str, "codigo_postal": str})
    df_gva["cod_centro"] = df_gva["codigo"].str.zfill(8)

    df_ine = pd.read_csv(RAW_SOC / "ine_adrh_2024_cv.csv", sep=";", dtype=str)
    df_ine["valor"] = df_ine["Total"].apply(parse_ine_num)
    df_demo = pd.read_csv(RAW_SOC / "ine_demo_2024_cv.csv", sep=";", dtype=str)
    df_demo["valor"] = df_demo["Total"].apply(parse_ine_num)

    # 0. Renta, demografía y voto Corts 2023 por sección censal (toda la Comunitat Valenciana)
    ine_sec_all = df_ine[df_ine["Secciones"].notna()].copy()
    ine_sec_all["cod_secc_10"] = ine_sec_all["Secciones"].str.extract(r"^(\d{10})")[0]
    piv_sec_renta = (
        ine_sec_all.pivot_table(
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

    demo_sec_all = df_demo[df_demo["Secciones"].notna()].copy()
    demo_sec_all["cod_secc_10"] = demo_sec_all["Secciones"].str.extract(r"^(\d{10})")[0]
    piv_sec_demo = (
        demo_sec_all.pivot_table(index="cod_secc_10", columns="Indicadores demográficos", values="valor", aggfunc="first")
        .reset_index()
        .rename(columns={
            "Edad media de la población": "edad_media_secc",
            "Porcentaje de población española": "pct_espanola_secc",
            "Porcentaje de población menor de 18 años": "pct_menores_18_secc",
        })
    )
    piv_sec_demo["pct_extranjera_secc"] = (100.0 - piv_sec_demo["pct_espanola_secc"]).round(2)

    corts_sec = pd.read_csv(RAW_SOC / "corts_2023_secciones_cv.csv", dtype={"cod_secc_10": str, "cod_ine": str})
    vc = corts_sec["votos_cand_23"].replace(0, np.nan)
    corts_sec["pct_derecha_secc"] = ((corts_sec["v_pp"] + corts_sec["v_vox"] + corts_sec["v_cs"]) / vc * 100).round(2)
    corts_sec["pct_izquierda_secc"] = ((corts_sec["v_psoe"] + corts_sec["v_comp"] + corts_sec["v_up"]) / vc * 100).round(2)
    corts_sec["pct_pp_secc"] = (corts_sec["v_pp"] / vc * 100).round(2)
    corts_sec["pct_vox_secc"] = (corts_sec["v_vox"] / vc * 100).round(2)
    corts_sec["pct_psoe_secc"] = (corts_sec["v_psoe"] / vc * 100).round(2)
    corts_sec["pct_comp_secc"] = (corts_sec["v_comp"] / vc * 100).round(2)
    piv_sec_corts = corts_sec[[
        "cod_secc_10", "pct_derecha_secc", "pct_izquierda_secc",
        "pct_pp_secc", "pct_vox_secc", "pct_psoe_secc", "pct_comp_secc",
    ]]

    cen_secc_cv = pd.read_csv(RAW_SOC / "centros_secciones_cv.csv", dtype=str)

    # 1. Renta y demografía municipal INE 2024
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

    # 1c. Corts Valencianes 2023 agregado por municipio INE
    corts_mun = (
        corts_sec.groupby("cod_ine", as_index=False)
        .agg(
            comarca_corts=("comarca", "first"),
            censo_23=("censo_23", "sum"),
            votantes_23=("votantes_23", "sum"),
            votos_cand_23=("votos_cand_23", "sum"),
            v_pp=("v_pp", "sum"),
            v_vox=("v_vox", "sum"),
            v_cs=("v_cs", "sum"),
            v_psoe=("v_psoe", "sum"),
            v_comp=("v_comp", "sum"),
            v_up=("v_up", "sum"),
        )
    )
    vcm = corts_mun["votos_cand_23"].replace(0, np.nan)
    corts_mun["pct_pp_23"] = (corts_mun["v_pp"] / vcm * 100).round(2)
    corts_mun["pct_vox_23"] = (corts_mun["v_vox"] / vcm * 100).round(2)
    corts_mun["pct_cs_23"] = (corts_mun["v_cs"] / vcm * 100).round(2)
    corts_mun["pct_psoe_23"] = (corts_mun["v_psoe"] / vcm * 100).round(2)
    corts_mun["pct_comp_23"] = (corts_mun["v_comp"] / vcm * 100).round(2)
    corts_mun["pct_up_23"] = (corts_mun["v_up"] / vcm * 100).round(2)
    corts_mun["pct_derecha_23"] = ((corts_mun["v_pp"] + corts_mun["v_vox"] + corts_mun["v_cs"]) / vcm * 100).round(2)
    corts_mun["pct_izquierda_23"] = ((corts_mun["v_psoe"] + corts_mun["v_comp"] + corts_mun["v_up"]) / vcm * 100).round(2)

    # 1d. Conocimiento del valenciano: Censo BDT (240 municipios + comarcas) e INE ECEPOV 2021 (15 ciudades >50k)
    bdt = pd.read_csv(RAW_SOC / "bdt_conocimiento_valenciano_cv.csv", dtype={"cod_ine": str})
    bdt_mun = (
        bdt[bdt["tipo_terr"] == "municipio"][["cod_ine", "Total", "pct_sabe_hablar", "pct_entiende"]]
        .rename(columns={
            "Total": "pob_censo_bdt",
            "pct_sabe_hablar": "pct_sabe_hablar_bdt",
            "pct_entiende": "pct_entiende_bdt",
        })
    )

    ec = pd.read_csv(RAW_SOC / "ine_ecepov_2021_lenguas_mun50k.csv", sep=";")
    ec_cv = ec[ec["Municipios"].isin(ECEPOV_COD_INE.keys()) & ec["Lengua"].isin(["Castellano", "Valenciano"])].copy()
    ec_cv["val_num"] = ec_cv["Total"].apply(parse_ine_num)
    ec_cv["cod_ine"] = ec_cv["Municipios"].map(ECEPOV_COD_INE)
    piv_ec = ec_cv.pivot_table(index="cod_ine", columns="Lengua", values="val_num", aggfunc="first").reset_index()
    piv_ec["pct_habla_val_ecepov21"] = (piv_ec["Valenciano"] / piv_ec["Castellano"] * 100).round(2)
    piv_ec = piv_ec.rename(columns={"Valenciano": "hablantes_val_ecepov21", "Castellano": "hablantes_cas_ecepov21"})

    # 2. Centros geolocalizados + asignación a municipio INE + sección censal CV + subtipo titularidad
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
        .merge(cen_secc_cv, on="cod_centro", how="left")
    )
    centros_meta["subtipo_centro"] = centros_meta.apply(clasificar_subtipo, axis=1)

    pip_cod_ine = [
        (find_in_rings(float(r["longitud"]), float(r["latitud"]), mun_bbox) or {}).get("cod_ine")
        if pd.notna(r["longitud"]) and pd.notna(r["latitud"]) else None
        for _, r in centros_meta.iterrows()
    ]
    centros_meta["cod_ine"] = [
        c_secc if pd.notna(c_secc) and str(c_secc).strip() else c_pip
        for c_secc, c_pip in zip(centros_meta["cod_ine_secc"], pip_cod_ine)
    ]

    # Respaldo para Sección IES Matilde Salvador (12005556) a partir de su sede matriz (12005261) en Castelló
    m_mat = centros_meta[centros_meta["cod_centro"] == "12005261"]
    if len(m_mat) and (centros_meta["cod_centro"] == "12005556").any():
        r_m = m_mat.iloc[0]
        idx_s = centros_meta["cod_centro"] == "12005556"
        for col_fb in ("cod_ine", "cod_ine_secc", "cod_secc_10", "codigo_postal"):
            centros_meta.loc[idx_s & centros_meta[col_fb].isna(), col_fb] = r_m[col_fb]

    centros_meta = (
        centros_meta
        .merge(piv_sec_renta, on="cod_secc_10", how="left")
        .merge(piv_sec_demo, on="cod_secc_10", how="left")
        .merge(piv_sec_corts, on="cod_secc_10", how="left")
    )
    centros_meta.to_csv(DATA_PROC / "centros_geolocalizados.csv", index=False)

    # 3. Emparejar localidades de la consulta con cod_ine, renta/demografía 2024, Corts 2023 y conocimiento del valenciano
    PROV_TO_PREF = {
        "Alacant": "03", "Alacant/Alicante": "03", "ALICANTE": "03",
        "Castelló": "12", "Castelló/Castellón": "12", "CASTELLÓN": "12",
        "València": "46", "València/Valencia": "46", "VALENCIA": "46",
    }
    PREF_TO_PROV = {
        "03": "Alacant/Alicante",
        "12": "Castelló/Castellón",
        "46": "València/Valencia",
    }

    name_to_ine = {(m["cod_ine"][:2], norm(m["nombre"])): m["cod_ine"] for m in mun_simp}
    for _, r in piv_ine_mun.iterrows():
        for part in str(r["nom_ine"]).split("/"):
            name_to_ine.setdefault((r["cod_ine"][:2], norm(part)), r["cod_ine"])

    centros_meta["prov_pref"] = centros_meta["provincia"].map(PROV_TO_PREF)
    loc_to_ine = (
        centros_meta.dropna(subset=["cod_ine", "prov_pref"])
        .groupby(["prov_pref", "localidad"])["cod_ine"]
        .agg(lambda s: s.value_counts().index[0])
        .to_dict()
    )
    df_mun["prov_pref"] = df_mun["provincia"].map(PROV_TO_PREF)
    df_mun["cod_ine"] = [
        loc_to_ine.get((r["prov_pref"], r["localidad"]))
        or name_to_ine.get((r["prov_pref"], norm(r["localidad"])))
        for _, r in df_mun.iterrows()
    ]

    mun_agg = (
        df_mun.dropna(subset=["cod_ine"])
        .groupby("cod_ine", as_index=False)
        .agg(
            votos_valenciano=("votos_valenciano", "sum"),
            votos_castellano=("votos_castellano", "sum"),
            votos_totales=("votos_totales", "sum"),
        )
    )
    mun_agg["provincia"] = mun_agg["cod_ine"].str.slice(0, 2).map(PREF_TO_PROV)
    mun_agg["pct_valenciano"] = (mun_agg["votos_valenciano"] / mun_agg["votos_totales"] * 100).round(2)
    mun_agg["pct_castellano"] = (mun_agg["votos_castellano"] / mun_agg["votos_totales"] * 100).round(2)
    mun_renta = (
        mun_agg
        .merge(piv_ine_mun, on="cod_ine", how="left")
        .merge(piv_demo_mun, on="cod_ine", how="left")
        .merge(corts_mun, on="cod_ine", how="left")
        .merge(bdt_mun, on="cod_ine", how="left")
        .merge(piv_ec, on="cod_ine", how="left")
    )
    mun_renta["brecha_voto_menos_habla_bdt"] = (mun_renta["pct_valenciano"] - mun_renta["pct_sabe_hablar_bdt"]).round(2)
    mun_renta["brecha_voto_menos_ecepov21"] = (mun_renta["pct_valenciano"] - mun_renta["pct_habla_val_ecepov21"]).round(2)
    mun_renta.to_csv(DATA_PROC / "municipios_renta_2024.csv", index=False)

    # 4. Comarcas (33): cruce con Corts 2023 y conocimiento del valenciano (BDT Censo)
    # Mapear cod_ine -> comarca oficial de la consulta a través de centros_meta y corts_sec
    norm_to_com = {}
    for c_name in df_com["comarca"].unique():
        norm_to_com[norm(c_name)] = c_name
        for part in c_name.split("/"):
            np_ = norm(part)
            norm_to_com[np_] = c_name
            for pref in ("el la ", "el ", "la ", "els ", "les ", "l "):
                if np_.startswith(pref):
                    norm_to_com[np_[len(pref):]] = c_name
    norm_to_com["los serranos"] = [c for c in df_com["comarca"].unique() if "Serran" in c][0]
    norm_to_com["la vega baja"] = [c for c in df_com["comarca"].unique() if "Baix Segura" in c][0]
    norm_to_com["el baix segura"] = norm_to_com["la vega baja"]
    norm_to_com["el vinalopo mitja"] = [c for c in df_com["comarca"].unique() if "Mitj" in c][0]
    norm_to_com["l alt vinalopo"] = [c for c in df_com["comarca"].unique() if "Alt Vinalop" in c][0]

    def resolve_com(v: str) -> str | None:
        nv = norm(v)
        if nv in norm_to_com:
            return norm_to_com[nv]
        for part in str(v).split("/"):
            np_ = norm(part)
            if np_ in norm_to_com:
                return norm_to_com[np_]
            for pref in ("el la ", "el ", "la ", "els ", "les ", "l "):
                if np_.startswith(pref) and np_[len(pref):] in norm_to_com:
                    return norm_to_com[np_[len(pref):]]
        return None

    ine_to_com_consulta = {
        k: resolve_com(v) or v
        for k, v in (
            centros_meta.dropna(subset=["cod_ine", "comarca"])
            .groupby("cod_ine")["comarca"]
            .agg(lambda s: s.value_counts().index[0])
            .to_dict()
        ).items()
    }
    corts_sec_com = corts_sec.copy()
    corts_sec_com["comarca_cons"] = corts_sec_com["cod_ine"].map(ine_to_com_consulta)

    mask_cna = corts_sec_com["comarca_cons"].isna()
    corts_sec_com.loc[mask_cna, "comarca_cons"] = corts_sec_com.loc[mask_cna, "comarca"].map(resolve_com)
    corts_com = (
        corts_sec_com.dropna(subset=["comarca_cons"])
        .groupby("comarca_cons", as_index=False)
        .agg(
            votos_cand_23=("votos_cand_23", "sum"),
            v_pp=("v_pp", "sum"),
            v_vox=("v_vox", "sum"),
            v_cs=("v_cs", "sum"),
            v_psoe=("v_psoe", "sum"),
            v_comp=("v_comp", "sum"),
            v_up=("v_up", "sum"),
        )
    )
    vcc = corts_com["votos_cand_23"].replace(0, np.nan)
    corts_com["pct_derecha_23"] = ((corts_com["v_pp"] + corts_com["v_vox"] + corts_com["v_cs"]) / vcc * 100).round(2)
    corts_com["pct_izquierda_23"] = ((corts_com["v_psoe"] + corts_com["v_comp"] + corts_com["v_up"]) / vcc * 100).round(2)
    corts_com["pct_pp_23"] = (corts_com["v_pp"] / vcc * 100).round(2)
    corts_com["pct_vox_23"] = (corts_com["v_vox"] / vcc * 100).round(2)
    corts_com["pct_psoe_23"] = (corts_com["v_psoe"] / vcc * 100).round(2)
    corts_com["pct_comp_23"] = (corts_com["v_comp"] / vcc * 100).round(2)

    bdt_com_raw = bdt[bdt["tipo_terr"] == "comarca"].copy()
    # Unificar L'Horta Oest + L'Horta Sud en L'Horta Sud (demarcación oficial vigente en 2023-2025)
    def map_bdt_com(t: str) -> str | None:
        nt = norm(t)
        if nt in ("l horta oest", "l horta sud"):
            return "L'Horta Sud"
        if nt in norm_to_com:
            return norm_to_com[nt]
        for part in t.split("/"):
            np_ = norm(part)
            if np_ in norm_to_com:
                return norm_to_com[np_]
        return None

    bdt_com_raw["comarca"] = bdt_com_raw["Territorio"].map(map_bdt_com)
    bdt_com = (
        bdt_com_raw.dropna(subset=["comarca"])
        .groupby("comarca", as_index=False)
        .agg(pob_censo_bdt=("Total", "sum"), habla_n=("habla_n", "sum"), entiende_n=("entiende_n", "sum"))
    )
    bdt_com["pct_sabe_hablar_bdt"] = (bdt_com["habla_n"] / bdt_com["pob_censo_bdt"] * 100).round(2)
    bdt_com["pct_entiende_bdt"] = (bdt_com["entiende_n"] / bdt_com["pob_censo_bdt"] * 100).round(2)

    com_full = (
        df_com.merge(corts_com.rename(columns={"comarca_cons": "comarca"}), on="comarca", how="left")
        .merge(bdt_com[["comarca", "pob_censo_bdt", "pct_sabe_hablar_bdt", "pct_entiende_bdt"]], on="comarca", how="left")
    )
    com_full["brecha_voto_menos_habla_bdt"] = (com_full["pct_valenciano"] - com_full["pct_sabe_hablar_bdt"]).round(2)
    com_full.to_csv(DATA_PROC / "comarcas_electoral_conocimiento.csv", index=False)

    # 5. València ciudad: cruce por barrio, distrito y sección censal (209 centros)
    gj_bar = add_bbox_gj(json.loads((RAW_SOC / "valencia_barrios.geojson").read_text(encoding="utf-8"))["features"])
    dis_simp = json.loads((RAW_SOC / "valencia_distritos_simplificado.json").read_text(encoding="utf-8"))
    dis_bbox = add_bbox_rings(dis_simp)
    gj_sec = add_bbox_gj(json.loads((RAW_SOC / "valencia_secciones.geojson").read_text(encoding="utf-8"))["features"])

    vlc_base = centros_meta[centros_meta["cod_ine"] == "46250"].drop(
        columns=[
            "renta_persona_secc", "renta_hogar_secc", "mediana_uc_secc",
            "edad_media_secc", "pct_espanola_secc", "pct_menores_18_secc", "pct_extranjera_secc",
            "pct_derecha_secc", "pct_izquierda_secc", "pct_pp_secc", "pct_vox_secc", "pct_psoe_secc", "pct_comp_secc",
        ],
        errors="ignore",
    ).copy()
    barrios, distritos, cod_distritos, seccs = [], [], [], []
    for _, r in vlc_base.iterrows():
        lon, lat = float(r["longitud"]), float(r["latitud"])
        pb = find_in_gj(lon, lat, gj_bar)
        pd_ = find_in_rings(lon, lat, dis_bbox)
        ps = find_in_gj(lon, lat, gj_sec)
        barrios.append(pb["nombre"] if pb else None)
        distritos.append(pd_["nombre"] if pd_ else None)
        cod_distritos.append(pd_["cod"] if pd_ else None)
        seccs.append("46250" + str(ps["coddistrit"]).zfill(2) + str(ps["codsecc"]).zfill(3) if ps else r["cod_secc_10"])

    vlc_base["barrio"] = barrios
    vlc_base["distrito"] = distritos
    vlc_base["cod_distrito"] = cod_distritos
    vlc_base["cod_secc_10"] = seccs
    vlc = (
        vlc_base
        .merge(piv_sec_renta, on="cod_secc_10", how="left")
        .merge(piv_sec_demo, on="cod_secc_10", how="left")
        .merge(piv_sec_corts, on="cod_secc_10", how="left")
    )
    vlc.to_csv(DATA_PROC / "valencia_centros_barrios_renta.csv", index=False)

    print(
        f"OK socioeconómico/electoral: {centros_meta['cod_secc_10'].notna().sum()}/{len(centros_meta)} centros con sección censal CV, "
        f"{mun_renta['pct_derecha_23'].notna().sum()} municipios con Corts 2023, "
        f"{mun_renta['pct_sabe_hablar_bdt'].notna().sum()} con Censo BDT, "
        f"{mun_renta['pct_habla_val_ecepov21'].notna().sum()} ciudades ECEPOV 2021 y "
        f"{com_full['pct_derecha_23'].notna().sum()}/{len(com_full)} comarcas completas."
    )


if __name__ == "__main__":
    main()
