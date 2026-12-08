"""Paso 02: Generación de todas las tablas analíticas (CSV y Markdown) en output/tablas/."""
from __future__ import annotations

import numpy as np
import pandas as pd

from comun import DATA_PROC, guardar_tabla


def main() -> None:
    df_prov = pd.read_csv(DATA_PROC / "votos_por_provincia.csv")
    df_com = pd.read_csv(DATA_PROC / "votos_por_comarca.csv")
    df_mun_arm = pd.read_csv(DATA_PROC / "votos_por_localidad_armonizada.csv")
    df_cen = pd.read_csv(DATA_PROC / "resultados_centros_cursos.csv", dtype={"cod_centro": str})
    df_cra = pd.read_csv(DATA_PROC / "resultados_cra_aularios.csv", dtype={"cod_centro": str, "cod_aulario": str})

    # 1. Resumen autonómico y provincial
    tot_val = int(df_prov["votos_valenciano"].sum())
    tot_cas = int(df_prov["votos_castellano"].sum())
    tot = tot_val + tot_cas
    t_prov = pd.concat([
        df_prov,
        pd.DataFrame([{
            "provincia": "Total Comunitat Valenciana",
            "votos_valenciano": tot_val,
            "votos_castellano": tot_cas,
            "votos_totales": tot,
            "pct_valenciano": round(tot_val / tot * 100, 2),
            "pct_castellano": round(tot_cas / tot * 100, 2),
        }]),
    ], ignore_index=True)
    t_prov["peso_sobre_total_pct"] = (t_prov["votos_totales"] / tot * 100).round(2)
    t_prov["diferencia_votos_val_menos_cas"] = t_prov["votos_valenciano"] - t_prov["votos_castellano"]
    guardar_tabla(
        t_prov,
        "01_resumen_provincias",
        "Resultados oficiales por provincia y total de la Comunitat Valenciana",
        "Fuente: Conselleria d'Educació, Cultura, Universitats i Ocupació (`resum_provincies.pdf`). Votos individuales válidos emitidos.",
    )

    # 2. Las 33 comarcas ordenadas por % valenciano
    t_com = df_com.sort_values("pct_valenciano", ascending=False).reset_index(drop=True)
    t_com["peso_autonomico_pct"] = (t_com["votos_totales"] / tot * 100).round(2)
    guardar_tabla(
        t_com,
        "02_resumen_comarcas",
        "Resultados por comarca (33 demarcaciones comarcales)",
        "Fuente: `resum_comarques.pdf`. Nota: la fuente oficial publica la ciudad de València separada del resto de L'Horta.",
    )

    # 3. Resultados según predominio lingüístico comarcal
    t_pred = (
        df_com.groupby("predominio_comarca", as_index=False)
        .agg(
            n_comarcas=("comarca", "count"),
            votos_valenciano=("votos_valenciano", "sum"),
            votos_castellano=("votos_castellano", "sum"),
            votos_totales=("votos_totales", "sum"),
        )
    )
    t_pred["pct_valenciano"] = (t_pred["votos_valenciano"] / t_pred["votos_totales"] * 100).round(2)
    t_pred["pct_castellano"] = (t_pred["votos_castellano"] / t_pred["votos_totales"] * 100).round(2)
    t_pred = t_pred.sort_values("pct_valenciano", ascending=False)
    guardar_tabla(
        t_pred,
        "03_predominio_comarcal",
        "Resultados agregados según el predominio lingüístico histórico de la comarca",
        "Clasificación comarcal según el Título V de la Ley 4/1983 (LUEV). El Vinalopó Mitjà figura como mixta al integrar municipios de ambos predominios.",
    )

    # 4. Gradiente por tamaño electoral de la localidad (armonizada)
    bins = [0, 100, 500, 2000, 10000, 100000]
    labels = [
        "Menos de 100 votos (pequeño/rural)",
        "De 100 a 499 votos",
        "De 500 a 1.999 votos",
        "De 2.000 a 9.999 votos (ciudad media)",
        "10.000 o más votos (4 grandes ciudades)",
    ]
    df_mun_arm["tramo_tamano"] = pd.cut(df_mun_arm["votos_totales"], bins=bins, labels=labels)
    t_tam = (
        df_mun_arm.groupby("tramo_tamano", observed=False, as_index=False)
        .agg(
            n_localidades=("localidad", "count"),
            localidades_mayoria_val=("pct_valenciano", lambda s: int((s > 50).sum())),
            votos_valenciano=("votos_valenciano", "sum"),
            votos_castellano=("votos_castellano", "sum"),
            votos_totales=("votos_totales", "sum"),
        )
    )
    t_tam["pct_valenciano"] = (t_tam["votos_valenciano"] / t_tam["votos_totales"] * 100).round(2)
    t_tam["pct_castellano"] = (t_tam["votos_castellano"] / t_tam["votos_totales"] * 100).round(2)
    t_tam["peso_votos_pct"] = (t_tam["votos_totales"] / tot * 100).round(2)
    guardar_tabla(
        t_tam,
        "04_gradiente_tamano_localidad",
        "Elección de lengua base según el tamaño de la localidad",
        "Fuente: `Resum_municipis_GVA.pdf` armonizado (unificando las entradas `CASTELLÓ DE LA PLANA` y `CASTELLÓN DE LA PLANA`, que suman 12.528 votos).",
    )

    # 5. Las 20 mayores localidades por volumen de votos
    t_top20 = (
        df_mun_arm.sort_values("votos_totales", ascending=False)
        .head(20)[["provincia", "localidad", "votos_valenciano", "votos_castellano", "votos_totales", "pct_valenciano", "pct_castellano"]]
        .reset_index(drop=True)
    )
    guardar_tabla(
        t_top20,
        "05_veinte_mayores_ciudades",
        "Resultados en las 20 localidades con mayor número de votos emitidos",
        "Fuente: `Resum_municipis_GVA.pdf` armonizado.",
    )

    # 6. Brecha por titularidad (Público vs Privado/Concertado): global, provincial e intra-localidad
    rows_tit = []
    for ambito, sub in [("Total Comunitat Valenciana", df_cen)] + [
        (f"Provincia: {p}", df_cen[df_cen["provincia"] == p]) for p in ["Alacant", "Castelló", "València"]
    ]:
        pub = sub[sub["titularidad"] == "Público"]["pct_valenciano"]
        priv = sub[sub["titularidad"] == "Privado/Concertado"]["pct_valenciano"]
        piv = sub.pivot_table(index="localidad", columns="titularidad", values="pct_valenciano", aggfunc="mean").dropna()
        intra = (piv["Público"] - piv["Privado/Concertado"]).mean() if len(piv) else np.nan
        rows_tit.append({
            "ambito": ambito,
            "centros_publicos": int(sub[sub["titularidad"] == "Público"]["cod_centro"].nunique()),
            "centros_priv_conc": int(sub[sub["titularidad"] == "Privado/Concertado"]["cod_centro"].nunique()),
            "media_val_publico": round(pub.mean(), 2),
            "media_val_priv_conc": round(priv.mean(), 2),
            "brecha_bruta_pp": round(pub.mean() - priv.mean(), 2),
            "localidades_mixtas": int(len(piv)),
            "brecha_intralocalidad_pp": round(float(intra), 2),
        })
    t_tit = pd.DataFrame(rows_tit)
    guardar_tabla(
        t_tit,
        "06_brecha_titularidad",
        "Comparación entre red pública y privada-concertada (bruta e intra-localidad)",
        "Unidad: promedio de `% votos valenciano` por `centro × curso`. La brecha intra-localidad compara centros públicos y privados/concertados ubicados en la misma localidad.",
    )

    # 7. Evolución por etapa y curso + descomposición del efecto composición
    locs_con_ies = set(df_cen[(df_cen["nivel"] == "ESO") & (df_cen["titularidad"] == "Público")]["localidad"])
    centros_3etapas = set(
        df_cen.groupby("cod_centro")["nivel"].nunique().loc[lambda s: s == 3].index
    )
    rows_cur = []
    for (orden, nivel, curso), g in df_cen.groupby(["orden_curso", "nivel", "curso"]):
        pub = g[g["titularidad"] == "Público"]
        priv = g[g["titularidad"] == "Privado/Concertado"]
        pub_mismas_loc = pub[pub["localidad"].isin(locs_con_ies)]
        priv_3e = priv[priv["cod_centro"].isin(centros_3etapas)]
        rows_cur.append({
            "orden_curso": int(orden),
            "nivel": nivel,
            "curso": curso,
            "n_cursos_total": int(len(g)),
            "peso_privada_pct": round(len(priv) / len(g) * 100, 2),
            "media_val_bruta": round(g["pct_valenciano"].mean(), 2),
            "media_val_publica": round(pub["pct_valenciano"].mean(), 2),
            "media_val_publica_municipios_con_ies": round(pub_mismas_loc["pct_valenciano"].mean(), 2),
            "media_val_privada": round(priv["pct_valenciano"].mean(), 2) if len(priv) else np.nan,
            "media_val_privada_3etapas": round(priv_3e["pct_valenciano"].mean(), 2) if len(priv_3e) else np.nan,
        })
    t_cur = pd.DataFrame(rows_cur).sort_values("orden_curso")
    guardar_tabla(
        t_cur,
        "07_evolucion_cursos_y_composicion",
        "Evolución de Infantil (2 años) a 3.º de ESO y control del efecto composición",
        "Muestra cómo la caída bruta en la ESO (-11 puntos respecto a 3 años) se explica casi por completo por el aumento del peso de los centros concertados (del 25 % al 46,5 % de los registros) y la concentración de los IES en cabeceras comarcales.",
    )

    # 8. Distribución por tramos en aulas y umbrales del Anexo I (Ley 1/2024)
    bins_p = [-0.01, 0.0, 12.5, 25.0, 49.999, 50.0, 74.999, 87.499, 99.999, 100.0]
    labels_p = [
        "0 % valenciano (100 % castellano)",
        "0,1 % – 12,5 % valenciano",
        "12,5 % – 25,0 % valenciano",
        "25,0 % – 49,9 % valenciano",
        "50,0 % empate exacto",
        "50,1 % – 74,9 % valenciano",
        "75,0 % – 87,4 % valenciano",
        "87,5 % – 99,9 % valenciano",
        "100 % valenciano (0 % castellano)",
    ]
    tramos = pd.cut(df_cen["pct_valenciano"], bins=bins_p, labels=labels_p)
    t_pol = (
        df_cen.assign(tramo=tramos)
        .groupby("tramo", observed=False, as_index=False)
        .agg(
            cursos_total=("pct_valenciano", "count"),
            cursos_publicos=("titularidad", lambda s: int((s == "Público").sum())),
            cursos_priv_conc=("titularidad", lambda s: int((s == "Privado/Concertado").sum())),
        )
    )
    t_pol["pct_sobre_total"] = (t_pol["cursos_total"] / len(df_cen) * 100).round(2)
    guardar_tabla(
        t_pol,
        "08_distribucion_aulas_anexo1",
        "Distribución de los 14.489 cursos por tramos de consenso y umbrales del Anexo I",
        "Los cortes del 12,5 %, 25 %, 50 %, 75 % y 87,5 % corresponden a los umbrales de asignación de unidades para niveles de 1, 2 y 4 líneas según el Anexo I de la Ley 1/2024.",
    )

    # 9. Centros Rurales Agrupados (CRA) por ámbito lingüístico y provincia
    t_cra = (
        df_cra.groupby(["ambito_linguistico", "provincia"], as_index=False)
        .agg(
            n_cras=("cod_centro", "nunique"),
            n_aularios=("cod_aulario", "nunique"),
            n_cursos=("pct_valenciano", "count"),
            media_pct_valenciano=("pct_valenciano", lambda s: round(s.mean(), 2)),
            mediana_pct_valenciano=("pct_valenciano", lambda s: round(s.median(), 2)),
            cursos_mayoria_val_pct=("pct_valenciano", lambda s: round((s > 50).mean() * 100, 2)),
        )
    )
    guardar_tabla(
        t_cra,
        "09_cra_ambito_linguistico",
        "Resultados en los Centros Rurales Agrupados (CRA) por ámbito lingüístico y provincia",
        "Fuente: `CRA3.xlsx` (46 CRA desglosados en 138 aularios municipales). `V` = predominio lingüístico valenciano; `C` = predominio lingüístico castellano.",
    )

    # 10. Renta municipal INE 2024 vs voto al valenciano en toda la Comunitat Valenciana
    mun_r = pd.read_csv(DATA_PROC / "municipios_renta_2024.csv").dropna(subset=["renta_persona"]).copy()
    mun_r["cuartil_renta"] = pd.qcut(
        mun_r["renta_persona"],
        4,
        labels=["Q1 (menor renta)", "Q2 (renta media-baja)", "Q3 (renta media-alta)", "Q4 (mayor renta)"],
    )
    t_mren = (
        mun_r.groupby("cuartil_renta", observed=False, as_index=False)
        .agg(
            n_municipios=("cod_ine", "count"),
            renta_media_persona=("renta_persona", lambda s: round(s.mean(), 0)),
            votos_valenciano=("votos_valenciano", "sum"),
            votos_castellano=("votos_castellano", "sum"),
            votos_totales=("votos_totales", "sum"),
            media_simple_pct_val=("pct_valenciano", lambda s: round(s.mean(), 2)),
        )
    )
    t_mren["pct_val_ponderado"] = (t_mren["votos_valenciano"] / t_mren["votos_totales"] * 100).round(2)
    guardar_tabla(
        t_mren,
        "10_renta_municipal_cv",
        "Elección de lengua base por cuartil de renta neta municipal (INE ADRH 2024)",
        "Cruce de 460 municipios con datos completos de renta 2024 del INE y votos válidos en la consulta.",
    )

    # 11. València ciudad: los 19 distritos por renta media de sus centros y % valenciano por red
    vlc = pd.read_csv(DATA_PROC / "valencia_centros_barrios_renta.csv").dropna(subset=["renta_persona_secc"]).copy()
    t_dis = (
        vlc.groupby(["cod_distrito", "distrito"], as_index=False)
        .agg(
            n_centros=("cod_centro", "count"),
            n_publicos=("titularidad", lambda s: int((s == "Público").sum())),
            n_priv_conc=("titularidad", lambda s: int((s != "Público").sum())),
            renta_media_persona=("renta_persona_secc", lambda s: round(s.mean(), 0)),
            renta_media_hogar=("renta_hogar_secc", lambda s: round(s.mean(), 0)),
            media_val_total=("media_val", lambda s: round(s.mean(), 2)),
            media_val_publico=("media_val", lambda s: round(s[vlc.loc[s.index, "titularidad"] == "Público"].mean(), 2) if (vlc.loc[s.index, "titularidad"] == "Público").any() else np.nan),
            media_val_priv_conc=("media_val", lambda s: round(s[vlc.loc[s.index, "titularidad"] != "Público"].mean(), 2) if (vlc.loc[s.index, "titularidad"] != "Público").any() else np.nan),
        )
        .sort_values("renta_media_persona", ascending=False)
    )
    guardar_tabla(
        t_dis,
        "11_valencia_distritos_renta",
        "València ciudad: 19 distritos por renta neta media (2024) y voto al valenciano según red",
        "Fuente: cruce espacial de los 209 centros de València ciudad (coordenadas GVA) con las secciones censales y renta 2024 del INE.",
    )

    # 12. València ciudad: efecto tijera por cuartil de renta de la sección censal × titularidad
    vlc["cuartil_renta"] = pd.qcut(
        vlc["renta_persona_secc"],
        4,
        labels=["Q1 (menor renta)", "Q2 (renta media-baja)", "Q3 (renta media-alta)", "Q4 (mayor renta)"],
    )
    rows_q = []
    for q_lbl, g in vlc.groupby("cuartil_renta", observed=False):
        pub = g[g["titularidad"] == "Público"]
        priv = g[g["titularidad"] != "Público"]
        m_pub = round(float(pub["media_val"].mean()), 2)
        m_priv = round(float(priv["media_val"].mean()), 2)
        rows_q.append({
            "cuartil_renta_secc": q_lbl,
            "renta_media_persona": round(float(g["renta_persona_secc"].mean()), 0),
            "centros_publicos": int(len(pub)),
            "centros_priv_conc": int(len(priv)),
            "pct_val_publico": m_pub,
            "pct_val_priv_conc": m_priv,
            "brecha_pub_menos_priv_pp": round(m_pub - m_priv, 2),
        })
    t_vlc_q = pd.DataFrame(rows_q)
    guardar_tabla(
        t_vlc_q,
        "12_valencia_cuartiles_barrio_ols",
        "València ciudad: efecto tijera entre renta de la sección censal y red escolar",
        "En las secciones de mayor renta (Q4), la brecha entre pública y concertada-privada alcanza 43,0 puntos, más del doble que en Q1 (20,4 puntos). Modelo OLS (n=209, R2=0,408): pendiente concertada = -0,99 p./1.000€ (t=-2,13); interacción pública = +1,84 p./1.000€ (t=+2,77).",
    )

    # 13. Subtipo de titularidad (cooperativas vs concertados religiosos vs otros privados) y % extranjeros
    cen_geo = pd.read_csv(DATA_PROC / "centros_geolocalizados.csv", dtype={"cod_centro": str, "cod_ine": str})
    t_sub = (
        cen_geo.groupby("subtipo_centro", as_index=False)
        .agg(
            n_centros=("cod_centro", "count"),
            media_val=("media_val", lambda s: round(s.mean(), 2)),
            mediana_val=("media_val", lambda s: round(s.median(), 2)),
        )
        .sort_values("media_val", ascending=False)
    )
    guardar_tabla(
        t_sub,
        "13_subtipo_titularidad_cooperativas",
        "Voto al valenciano según subtipo jurídico del centro (público, cooperativa, religioso, otros)",
        "Fuente: Registro de Centros Docentes GVA (`titular` y `cif`). Las 29 cooperativas de enseñanza promedian un 55,8 % de valenciano, casi el doble que los concertados religiosos (29,5 %) y mercantiles (27,4 %).",
    )

    mun_ext = mun_r.dropna(subset=["pct_extranjera"]).copy()
    mun_ext["cuartil_extranjera"] = pd.qcut(
        mun_ext["pct_extranjera"],
        4,
        labels=["Q1 (menor % extranjera)", "Q2", "Q3", "Q4 (mayor % extranjera)"],
    )
    t_ext = (
        mun_ext.groupby("cuartil_extranjera", observed=False, as_index=False)
        .agg(
            n_municipios=("cod_ine", "count"),
            pct_extranjera_medio=("pct_extranjera", lambda s: round(s.mean(), 2)),
            votos_valenciano=("votos_valenciano", "sum"),
            votos_totales=("votos_totales", "sum"),
            media_simple_pct_val=("pct_valenciano", lambda s: round(s.mean(), 2)),
        )
    )
    t_ext["pct_val_ponderado"] = (t_ext["votos_valenciano"] / t_ext["votos_totales"] * 100).round(2)
    guardar_tabla(
        t_ext,
        "14_demografia_extranjera_municipios",
        "Elección de lengua base por cuartil de población extranjera en el municipio (INE 2024)",
        "Fuente: INE ADRH Indicadores demográficos 2024 (455 municipios).",
    )

    # 15. Foco provincia de Castelló: 15 principales localidades
    t_cs15 = (
        df_mun_arm[df_mun_arm["provincia"].str.contains("Castell")]
        .sort_values("votos_totales", ascending=False)
        .head(15)[["localidad", "votos_valenciano", "votos_castellano", "votos_totales", "pct_valenciano", "pct_castellano"]]
        .reset_index(drop=True)
    )
    guardar_tabla(
        t_cs15,
        "15_castello_principales_localidades",
        "Provincia de Castelló: resultados en las 15 localidades con más votos emitidos",
        "Fuente: `Resum_municipis_GVA.pdf` armonizado. Betxí (45,0 % valenciano) es la única gran localidad de predominio valenciano de la provincia con mayoría en castellano debido a la ubicación en su término de dos centros concertados supracomarcales (Torrenova 1,8 % y Miralvent 4,3 %, frente al 92,8 % y 88,1 % de sus centros públicos).",
    )

    # 16. Castelló de la Plana (+Grau): desglose de sus 58 centros por zona y subtipo jurídico
    ids_cas = df_cen[df_cen["localidad_original"].isin(["CASTELLÓ DE LA PLANA", "CASTELLÓN DE LA PLANA", "GRAU DE CASTELLÓ"])]["cod_centro"].unique()
    ids_grau = set(df_cen[df_cen["localidad_original"] == "GRAU DE CASTELLÓ"]["cod_centro"].unique())
    cas_geo = cen_geo[cen_geo["cod_centro"].isin(ids_cas)].copy()
    cas_geo["zona"] = cas_geo["cod_centro"].apply(lambda c: "Grau de Castelló" if c in ids_grau else "Casco urbano")
    t_cas_sub = (
        cas_geo.groupby(["zona", "subtipo_centro"], as_index=False)
        .agg(
            n_centros=("cod_centro", "count"),
            media_pct_val=("media_val", lambda s: round(s.mean(), 2)),
            mediana_pct_val=("media_val", lambda s: round(s.median(), 2)),
            min_pct_val=("media_val", lambda s: round(s.min(), 2)),
            max_pct_val=("media_val", lambda s: round(s.max(), 2)),
        )
        .sort_values(["zona", "media_pct_val"], ascending=[True, False])
    )
    guardar_tabla(
        t_cas_sub,
        "16_castello_plana_redes",
        "Castelló de la Plana y Grau: resultados de sus 58 centros por zona y subtipo jurídico",
        "En el casco urbano, la red pública promedia un 69,65 % de valenciano (45 centros) frente al 9,00 % de los 4 concertados religiosos (+60,65 puntos de brecha).",
    )

    # 17. Efecto tijera renta sección censal × red escolar en las 4 grandes ciudades (>10.000 votos)
    rows_4c = []
    for cod_c, nom_c in [
        ("46250", "València"),
        ("12040", "Castelló de la Plana (+Grau)"),
        ("03065", "Elx"),
        ("03014", "Alacant"),
    ]:
        sub_c = cen_geo[(cen_geo["cod_ine"] == cod_c) & cen_geo["renta_persona_secc"].notna()].copy()
        med_r = float(sub_c["renta_persona_secc"].median())
        baja = sub_c[sub_c["renta_persona_secc"] <= med_r]
        alta = sub_c[sub_c["renta_persona_secc"] > med_r]
        pub_all = sub_c[sub_c["titularidad"] == "Público"]
        priv_all = sub_c[sub_c["titularidad"] != "Público"]

        pb = float(baja[baja["titularidad"] == "Público"]["media_val"].mean())
        pa = float(alta[alta["titularidad"] == "Público"]["media_val"].mean())
        cb = float(baja[baja["titularidad"] != "Público"]["media_val"].mean())
        ca = float(alta[alta["titularidad"] != "Público"]["media_val"].mean())
        r_pub = float(pub_all["renta_persona_secc"].corr(pub_all["media_val"])) if len(pub_all) >= 3 else np.nan
        r_priv = float(priv_all["renta_persona_secc"].corr(priv_all["media_val"])) if len(priv_all) >= 3 else np.nan
        rows_4c.append({
            "ciudad": nom_c,
            "n_centros": int(len(sub_c)),
            "mediana_renta_secc_eur": int(round(med_r)),
            "val_pub_renta_baja": round(pb, 2),
            "val_pub_renta_alta": round(pa, 2),
            "val_conc_renta_baja": round(cb, 2),
            "val_conc_renta_alta": round(ca, 2),
            "brecha_renta_baja_pp": round(pb - cb, 2),
            "brecha_renta_alta_pp": round(pa - ca, 2),
            "ampliacion_brecha_pp": round((pa - ca) - (pb - cb), 2),
            "r_renta_publica": round(r_pub, 3),
            "r_renta_concertada": round(r_priv, 3),
        })
    t_4c = pd.DataFrame(rows_4c)
    guardar_tabla(
        t_4c,
        "17_efecto_tijera_cuatro_grandes_ciudades",
        "Efecto tijera intra-urbano (renta de la sección censal × titularidad) en las 4 grandes ciudades",
        "División de los centros de cada ciudad según la mediana local de renta neta por persona (INE ADRH 2024) de sus secciones censales. En las cuatro grandes urbes, pasar de barrios bajo la mediana a barrios sobre la mediana amplía sistemáticamente la brecha lingüística entre red pública y concertada-privada.",
    )

    # 18. Cruce electoral Corts Valencianes 2023 vs elección de lengua base 2025
    mun_full = pd.read_csv(DATA_PROC / "municipios_renta_2024.csv", dtype={"cod_ine": str})
    mun_el = mun_full.dropna(subset=["pct_derecha_23"]).copy()
    mun_el["cuartil_derecha_23"] = pd.qcut(
        mun_el["pct_derecha_23"],
        4,
        labels=["Q1 (menor voto derecha 23)", "Q2", "Q3", "Q4 (mayor voto derecha 23)"],
    )
    t_el = (
        mun_el.groupby("cuartil_derecha_23", observed=False, as_index=False)
        .agg(
            n_municipios=("cod_ine", "count"),
            municipios_mayoria_val=("pct_valenciano", lambda s: int((s > 50).sum())),
            media_pct_derecha_23=("pct_derecha_23", lambda s: round(s.mean(), 2)),
            media_pct_comp_23=("pct_comp_23", lambda s: round(s.mean(), 2)),
            votos_valenciano=("votos_valenciano", "sum"),
            votos_totales=("votos_totales", "sum"),
            media_simple_pct_val=("pct_valenciano", lambda s: round(s.mean(), 2)),
        )
    )
    t_el["pct_val_ponderado"] = (t_el["votos_valenciano"] / t_el["votos_totales"] * 100).round(2)
    r_comp = float(mun_el["pct_comp_23"].corr(mun_el["pct_valenciano"]))
    r_der = float(mun_el["pct_derecha_23"].corr(mun_el["pct_valenciano"]))
    r_psoe = float(mun_el["pct_psoe_23"].corr(mun_el["pct_valenciano"]))
    der_may = mun_el[mun_el["pct_derecha_23"] > 50]
    n_der = int(len(der_may))
    n_trans = int((der_may["pct_valenciano"] > 50).sum())
    guardar_tabla(
        t_el,
        "18_cruce_electoral_corts2023_municipios",
        "Elección de lengua base por cuartil municipal de voto a PP+Vox+Cs en Les Corts 2023",
        f"Cruce sobre {len(mun_el)} municipios. Correlaciones lineales con `% valenciano`: `% Compromís` r = {r_comp:+.3f}, `% PP+Vox+Cs` r = {r_der:+.3f}, `% PSPV` r = {r_psoe:+.3f}. De los {n_der} municipios con mayoría absoluta de voto a la derecha (>50 %) en Corts 2023, el valenciano ganó la consulta escolar (>50 %) en {n_trans} ({n_trans/n_der*100:.1f} %).",
    )

    t_trans = (
        der_may[der_may["pct_valenciano"] > 50]
        .sort_values("votos_totales", ascending=False)
        .head(20)[[
            "provincia", "nom_ine", "votos_totales", "pct_valenciano",
            "pct_derecha_23", "pct_pp_23", "pct_vox_23", "pct_comp_23", "pct_psoe_23",
        ]]
        .reset_index(drop=True)
    )
    guardar_tabla(
        t_trans,
        "18b_municipios_voto_transversal",
        "Los 20 mayores municipios con mayoría de derecha en Corts 2023 (>50 %) y victoria del valenciano en 2025 (>50 %)",
        "Evidencia del voto transversal al valenciano en ciudades medias y capitales comarcales gobernadas o ganadas por el bloque PP+Vox+Cs en mayo de 2023.",
    )

    # 19. Conocimiento del valenciano (Censo BDT + INE ECEPOV 2021) frente a la consulta 2025
    com_full = pd.read_csv(DATA_PROC / "comarcas_electoral_conocimiento.csv")
    t_com_hab = (
        com_full[[
            "provincia", "comarca", "predominio_comarca", "votos_totales",
            "pct_valenciano", "pct_sabe_hablar_bdt", "pct_entiende_bdt",
            "brecha_voto_menos_habla_bdt", "pct_derecha_23", "pct_comp_23",
        ]]
        .sort_values("brecha_voto_menos_habla_bdt", ascending=False)
        .reset_index(drop=True)
    )
    guardar_tabla(
        t_com_hab,
        "19_conocimiento_valenciano_comarcas",
        "Las 33 comarcas: competencia oral en valenciano (Censo BDT), voto Corts 2023 y elección escolar 2025",
        "En el conjunto de la Comunitat Valenciana, el porcentaje que declara saber hablar valenciano en el Censo BDT (51,18 %) coincide casi exactamente con el voto al valenciano en la consulta (50,53 %). Una brecha positiva (`% voto - % sabe hablar > 0`) indica comarcas donde la elección educativa supera la competencia oral censal.",
    )

    t_ec15 = (
        mun_full.dropna(subset=["pct_habla_val_ecepov21"])
        .sort_values("votos_totales", ascending=False)[[
            "provincia", "nom_ine", "votos_totales", "pct_valenciano",
            "pct_sabe_hablar_bdt", "brecha_voto_menos_habla_bdt",
            "pct_habla_val_ecepov21", "brecha_voto_menos_ecepov21", "pct_derecha_23",
        ]]
        .reset_index(drop=True)
    )
    guardar_tabla(
        t_ec15,
        "20_conocimiento_valenciano_grandes_ciudades",
        "Las 15 ciudades de más de 50.000 habitantes: Censo BDT (sabe hablar), INE ECEPOV 2021 (bien o con dificultad) y voto 2025",
        "Fuente: GVA Banc de Dades Territorial (`C3D3293`, población de 3+ años que sabe hablar valenciano) e INE Encuesta de Características Esenciales de la Población y las Viviendas (`ECEPOV 2021`, tabla 55778, personas que hablan valenciano bien o con dificultad sobre hablantes de castellano).",
    )

    print("Generadas 21 tablas analíticas (CSV + Markdown) en output/tablas/.")


if __name__ == "__main__":
    main()
