"""Paso 04: Genera web/datos.js con todas las series, tablas y el buscador de municipios y centros."""
from __future__ import annotations

import json
import unicodedata

import numpy as np
import pandas as pd

from comun import DATA_PROC, DATA_RAW, TABLAS, WEB


def norm_geo(s: str) -> str:
    s = unicodedata.normalize("NFD", str(s).lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return " ".join(s.replace("’", "'").replace("´", "'").replace("-", " ").split())

PROV_CORTA = {
    "Alacant/Alicante": "Alacant",
    "Castelló/Castellón": "Castelló",
    "València/Valencia": "València",
    "Alacant": "Alacant",
    "Castelló": "Castelló",
    "València": "València",
    "ALICANTE": "Alacant",
    "CASTELLÓN": "Castelló",
    "VALENCIA": "València",
}


def main() -> None:
    df_prov = pd.read_csv(DATA_PROC / "votos_por_provincia.csv")
    df_com = pd.read_csv(DATA_PROC / "votos_por_comarca.csv")
    df_mun_arm = pd.read_csv(DATA_PROC / "votos_por_localidad_armonizada.csv")
    df_cen = pd.read_csv(DATA_PROC / "resultados_centros_cursos.csv")
    df_cra = pd.read_csv(DATA_PROC / "resultados_cra_aularios.csv")

    t_tam = pd.read_csv(TABLAS / "04_gradiente_tamano_localidad.csv")
    t_tit = pd.read_csv(TABLAS / "06_brecha_titularidad.csv")
    t_cur = pd.read_csv(TABLAS / "07_evolucion_cursos_y_composicion.csv")
    t_pol = pd.read_csv(TABLAS / "08_distribucion_aulas_anexo1.csv")

    tot_val = int(df_prov["votos_valenciano"].sum())
    tot_cas = int(df_prov["votos_castellano"].sum())
    tot = tot_val + tot_cas

    # 1. Provincias + Total
    provincias = [
        {
            "l": "Comunitat Valenciana",
            "v": round(tot_val / tot * 100, 2),
            "cas": round(tot_cas / tot * 100, 2),
            "votos_val": tot_val,
            "votos_cas": tot_cas,
            "n": tot,
            "destacar": True,
        }
    ]
    for _, r in df_prov.sort_values("pct_valenciano", ascending=False).iterrows():
        provincias.append({
            "l": PROV_CORTA[r["provincia"]],
            "v": round(float(r["pct_valenciano"]), 2),
            "cas": round(float(r["pct_castellano"]), 2),
            "votos_val": int(r["votos_valenciano"]),
            "votos_cas": int(r["votos_castellano"]),
            "n": int(r["votos_totales"]),
            "destacar": False,
        })

    # 2. Comarcas (33)
    comarcas = []
    for _, r in df_com.sort_values("pct_valenciano", ascending=False).iterrows():
        comarcas.append({
            "l": r["comarca"],
            "prov": PROV_CORTA[r["provincia"]],
            "pred": r["predominio_comarca"],
            "v": round(float(r["pct_valenciano"]), 2),
            "cas": round(float(r["pct_castellano"]), 2),
            "votos_val": int(r["votos_valenciano"]),
            "votos_cas": int(r["votos_castellano"]),
            "n": int(r["votos_totales"]),
        })

    # 3. Gradiente tamaño localidad
    etiquetas_cortas_tam = [
        "< 100 votos (245 pueblos)",
        "100 – 499 votos (148 loc.)",
        "500 – 1.999 votos (102 loc.)",
        "2.000 – 9.999 votos (30 ciudades)",
        "≥ 10.000 votos (4 grandes urbes)",
    ]
    tamano = []
    for etq, (_, r) in zip(etiquetas_cortas_tam, t_tam.iterrows()):
        tamano.append({
            "l": etq,
            "v": round(float(r["pct_valenciano"]), 2),
            "cas": round(float(r["pct_castellano"]), 2),
            "votos_val": int(r["votos_valenciano"]),
            "votos_cas": int(r["votos_castellano"]),
            "n": int(r["votos_totales"]),
            "n_loc": int(r["n_localidades"]),
            "mayoria_val": int(r["localidades_mayoria_val"]),
            "peso": round(float(r["peso_votos_pct"]), 2),
        })

    # 4. Las 15 mayores ciudades (armonizadas)
    ciudades15 = []
    for _, r in df_mun_arm.sort_values("votos_totales", ascending=False).head(15).iterrows():
        ciudades15.append({
            "l": r["localidad"].title().replace("De La", "de la").replace("Del ", "del ").replace("D'", "d'"),
            "raw": r["localidad"],
            "prov": PROV_CORTA[r["provincia"]],
            "v": round(float(r["pct_valenciano"]), 2),
            "cas": round(float(r["pct_castellano"]), 2),
            "votos_val": int(r["votos_valenciano"]),
            "votos_cas": int(r["votos_castellano"]),
            "n": int(r["votos_totales"]),
        })

    # Contraste áreas metropolitanas: capital vs entorno comarcal
    areas_metro = [
        {"grupo": "Área de València", "l": "València (ciudad)", "v": 34.26, "n": 45498, "destacar": True},
        {"grupo": "Área de València", "l": "L'Horta Nord", "v": 55.26, "n": 21452, "destacar": False},
        {"grupo": "Área de València", "l": "El Camp de Túria", "v": 59.41, "n": 11115, "destacar": False},
        {"grupo": "Área de València", "l": "L'Horta Sud", "v": 64.92, "n": 32846, "destacar": False},
        {"grupo": "Área de Alacant-Elx", "l": "Alacant (ciudad)", "v": 16.55, "n": 23144, "destacar": True},
        {"grupo": "Área de Alacant-Elx", "l": "Resto de L'Alacantí", "v": 40.58, "n": 11211, "destacar": False},
        {"grupo": "Área de Alacant-Elx", "l": "Elx (municipio)", "v": 42.79, "n": 15336, "destacar": False},
        {"grupo": "Área de Alacant-Elx", "l": "L'Alcoià (interior)", "v": 60.09, "n": 8858, "destacar": False},
        {"grupo": "Área de Castelló", "l": "Castelló de la Plana", "v": 60.70, "n": 12528, "destacar": True},
        {"grupo": "Área de Castelló", "l": "Resto de La Plana Alta", "v": 78.15, "n": 6481, "destacar": False},
        {"grupo": "Área de Castelló", "l": "La Plana Baixa", "v": 75.74, "n": 14379, "destacar": False},
    ]

    # 5. Titularidad por provincia y en 12 grandes ciudades mixtas
    titularidad_ambito = {
        "categorias": ["Comunitat Valenciana", "Castelló", "València", "Alacant"],
        "series": [
            {"nombre": "Red pública", "valores": []},
            {"nombre": "Privada / concertada", "valores": []},
        ],
    }
    mapa_tit = {r["ambito"]: r for _, r in t_tit.iterrows()}
    for clave, etq in [
        ("Total Comunitat Valenciana", "Comunitat Valenciana"),
        ("Provincia: Castelló", "Castelló"),
        ("Provincia: València", "València"),
        ("Provincia: Alacant", "Alacant"),
    ]:
        r = mapa_tit[clave]
        titularidad_ambito["series"][0]["valores"].append({
            "v": float(r["media_val_publico"]),
            "n": int(r["centros_publicos"]),
            "extra": f"Brecha intra-localidad: +{r['brecha_intralocalidad_pp']:.1f} p.".replace(".", ","),
        })
        titularidad_ambito["series"][1]["valores"].append({
            "v": float(r["media_val_priv_conc"]),
            "n": int(r["centros_priv_conc"]),
            "extra": f"En {int(r['localidades_mixtas'])} localidades con ambas redes",
        })

    # Todas las localidades mixtas (con pública y concertada) para explorador de brecha en sección 4
    piv_loc = df_cen.pivot_table(
        index=["provincia", "localidad"], columns="titularidad", values="pct_valenciano", aggfunc="mean"
    ).dropna()
    cnt_loc = df_cen.pivot_table(
        index=["provincia", "localidad"], columns="titularidad", values="cod_centro", aggfunc="nunique"
    ).reindex(piv_loc.index)
    votos_map = df_mun_arm.set_index("localidad")["votos_totales"].to_dict()
    localidades_mixtas = []
    for (prov_l, loc_l), row_p in piv_loc.iterrows():
        pub_v = round(float(row_p["Público"]), 2)
        priv_v = round(float(row_p["Privado/Concertado"]), 2)
        localidades_mixtas.append({
            "prov": PROV_CORTA[prov_l],
            "raw": loc_l,
            "l": loc_l.title().replace("De La", "de la").replace("Del ", "del ").replace("D'", "d'"),
            "pub": pub_v,
            "priv": priv_v,
            "brecha": round(pub_v - priv_v, 2),
            "n_pub": int(cnt_loc.loc[(prov_l, loc_l), "Público"]),
            "n_priv": int(cnt_loc.loc[(prov_l, loc_l), "Privado/Concertado"]),
            "votos": int(votos_map.get(loc_l, 0)),
        })

    # Cursos detallados por centro: cod_centro -> lista de [curso, pct_val]
    cursos_por_centro = {}
    for cod, g in df_cen.sort_values("orden_curso").groupby("cod_centro"):
        cursos_por_centro[cod] = [[r["curso"], round(float(r["pct_valenciano"]), 2)] for _, r in g.iterrows()]

    ciudades_clave = [
        ("VALÈNCIA", "València"),
        ("ALACANT", "Alacant"),
        ("ELX", "Elx"),
        ("CASTELLÓ DE LA PLANA", "Castelló de la Plana"),
        ("TORRENT", "Torrent"),
        ("ALCOI", "Alcoi"),
        ("GANDIA", "Gandia"),
        ("VILA-REAL", "Vila-real"),
        ("BENIDORM", "Benidorm"),
        ("SAGUNT", "Sagunt"),
        ("PATERNA", "Paterna"),
        ("ONTINYENT", "Ontinyent"),
    ]
    tit_ciudades = {
        "categorias": [],
        "series": [
            {"nombre": "Red pública", "valores": []},
            {"nombre": "Privada / concertada", "valores": []},
        ],
    }
    for raw_c, nombre_c in ciudades_clave:
        sub = df_cen[df_cen["localidad"] == raw_c]
        pub = sub[sub["titularidad"] == "Público"]
        priv = sub[sub["titularidad"] == "Privado/Concertado"]
        if len(pub) and len(priv):
            tit_ciudades["categorias"].append(nombre_c)
            tit_ciudades["series"][0]["valores"].append({
                "v": round(float(pub["pct_valenciano"].mean()), 2),
                "n": int(pub["cod_centro"].nunique()),
            })
            tit_ciudades["series"][1]["valores"].append({
                "v": round(float(priv["pct_valenciano"].mean()), 2),
                "n": int(priv["cod_centro"].nunique()),
            })

    # 6. Evolución cursos (1..13)
    cursos_etiquetas = list(t_cur["curso"])
    series_cursos = [
        {
            "nombre": "Media bruta (todos)",
            "puntos": [
                {"x": int(r["orden_curso"]), "y": float(r["media_val_bruta"]), "n": int(r["n_cursos_total"])}
                for _, r in t_cur.iterrows()
            ],
        },
        {
            "nombre": "Red pública",
            "puntos": [
                {"x": int(r["orden_curso"]), "y": float(r["media_val_publica"])}
                for _, r in t_cur.iterrows()
            ],
        },
        {
            "nombre": "Pública (municipios con IES)",
            "puntos": [
                {"x": int(r["orden_curso"]), "y": float(r["media_val_publica_municipios_con_ies"])}
                for _, r in t_cur.iterrows()
            ],
        },
        {
            "nombre": "Privada / concertada",
            "puntos": [
                {"x": int(r["orden_curso"]), "y": float(r["media_val_privada"])}
                for _, r in t_cur.iterrows()
                if not pd.isna(r["media_val_privada"])
            ],
        },
    ]
    peso_privada_etapa = [
        {"l": "Infantil (2 a 5 años)", "v": round(float((df_cen[df_cen["nivel"] == "INF"]["titularidad"] == "Privado/Concertado").mean() * 100), 2)},
        {"l": "Primaria (1.º a 6.º)", "v": round(float((df_cen[df_cen["nivel"] == "PRI"]["titularidad"] == "Privado/Concertado").mean() * 100), 2)},
        {"l": "ESO (1.º a 3.º)", "v": round(float((df_cen[df_cen["nivel"] == "ESO"]["titularidad"] == "Privado/Concertado").mean() * 100), 2)},
    ]

    # 7. Polarización en las aulas (total, pública y privada)
    tot_pub = int(t_pol["cursos_publicos"].sum())
    tot_priv = int(t_pol["cursos_priv_conc"].sum())
    polarizacion = {
        "total": [
            {"l": r["tramo"], "v": round(float(r["pct_sobre_total"]), 2), "n": int(r["cursos_total"]),
             "col": 1 if i < 4 else (2 if i == 4 else 0)}
            for i, (_, r) in enumerate(t_pol.iterrows())
        ],
        "publico": [
            {"l": r["tramo"], "v": round(int(r["cursos_publicos"]) / tot_pub * 100, 2), "n": int(r["cursos_publicos"]),
             "col": 1 if i < 4 else (2 if i == 4 else 0)}
            for i, (_, r) in enumerate(t_pol.iterrows())
        ],
        "privado": [
            {"l": r["tramo"], "v": round(int(r["cursos_priv_conc"]) / tot_priv * 100, 2), "n": int(r["cursos_priv_conc"]),
             "col": 1 if i < 4 else (2 if i == 4 else 0)}
            for i, (_, r) in enumerate(t_pol.iterrows())
        ],
    }

    # 8. CRA por ámbito lingüístico + ejemplos rurales de zona castellana con mayoría valenciana
    cra_resumen = []
    for amb, etq in [("V", "CRA en ámbito valenciano (88 aularios)"), ("C", "CRA en ámbito castellano (50 aularios)")]:
        sub = df_cra[df_cra["ambito_linguistico"] == amb]
        cra_resumen.append({
            "l": etq,
            "v": round(float(sub["pct_valenciano"].mean()), 2),
            "mediana": round(float(sub["pct_valenciano"].median()), 2),
            "n": int(len(sub)),
        })
    pueblos_interior_c = []
    for loc_name, com_label in [
        ("SOT DE FERRER", "Sot de Ferrer (Alto Palancia)"),
        ("CORTES DE PALLÁS", "Cortes de Pallás (Cofrentes-Ayora)"),
        ("CASAS BAJAS", "Casas Bajas (Rincón de Ademuz)"),
        ("BUGARRA", "Bugarra (La Serranía)"),
        ("ARAS DE LOS OLMOS", "Aras de los Olmos (La Serranía)"),
        ("ALCUBLAS", "Alcublas (La Serranía)"),
        ("ALPUENTE", "Alpuente (La Serranía)"),
    ]:
        fila = df_mun_arm[df_mun_arm["localidad"] == loc_name]
        if len(fila):
            r = fila.iloc[0]
            pueblos_interior_c.append({
                "l": com_label,
                "v": round(float(r["pct_valenciano"]), 2),
                "n": int(r["votos_totales"]),
                "votos_val": int(r["votos_valenciano"]),
                "votos_cas": int(r["votos_castellano"]),
            })

    # 9. Buscador ligero: 530 localidades armonizadas y 1.753 centros educativos
    buscador_loc = []
    for _, r in df_mun_arm.sort_values("votos_totales", ascending=False).iterrows():
        buscador_loc.append([
            PROV_CORTA[r["provincia"]],
            r["localidad"],
            int(r["votos_valenciano"]),
            int(r["votos_castellano"]),
            round(float(r["pct_valenciano"]), 2),
        ])

    piv_etapa = df_cen.pivot_table(index="cod_centro", columns="nivel", values="pct_valenciano", aggfunc="mean")
    meta_cen = (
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
        .sort_values(["provincia", "localidad", "nombre"])
    )
    buscador_cen = []
    for _, r in meta_cen.iterrows():
        cod = r["cod_centro"]
        inf_v = round(float(piv_etapa.loc[cod, "INF"]), 1) if "INF" in piv_etapa.columns and not pd.isna(piv_etapa.loc[cod, "INF"]) else None
        pri_v = round(float(piv_etapa.loc[cod, "PRI"]), 1) if "PRI" in piv_etapa.columns and not pd.isna(piv_etapa.loc[cod, "PRI"]) else None
        eso_v = round(float(piv_etapa.loc[cod, "ESO"]), 1) if "ESO" in piv_etapa.columns and not pd.isna(piv_etapa.loc[cod, "ESO"]) else None
        buscador_cen.append([
            PROV_CORTA[r["provincia"]],
            r["localidad"],
            cod,
            r["nombre"],
            "Público" if r["titularidad"] == "Público" else "Priv./Conc.",
            int(r["n_cursos"]),
            round(float(r["media_val"]), 1),
            inf_v,
            pri_v,
            eso_v,
        ])

    # 10. Mapas y datos socioeconómicos (comarcas, municipios y València ciudad)
    raw_soc = DATA_RAW / "socioeconomico"
    mun_renta = pd.read_csv(DATA_PROC / "municipios_renta_2024.csv", dtype={"cod_ine": str})
    vlc_cen = pd.read_csv(DATA_PROC / "valencia_centros_barrios_renta.csv", dtype={"cod_centro": str, "cod_distrito": str})
    t_mren = pd.read_csv(TABLAS / "10_renta_municipal_cv.csv")
    t_vq = pd.read_csv(TABLAS / "12_valencia_cuartiles_barrio_ols.csv")

    # Mapear cada comarca del GeoJSON a la fila de df_com
    com_gj = json.loads((raw_soc / "comarcas_cv_simplificado.json").read_text(encoding="utf-8"))
    com_lookup = {}
    for _, r in df_com.iterrows():
        k = norm_geo(r["comarca"])
        com_lookup[k] = r
        if "/" in k:
            for part in k.split("/"):
                com_lookup[part.strip()] = r
    com_lookup["valencia"] = com_lookup.get("valencia")
    com_lookup["el vinalopo mitja"] = com_lookup.get("el vinalopo medio/ el vinalopo mitja")
    com_lookup["l'alt vinalopo"] = com_lookup.get("el alto vinalopo/ l'alt vinalopo")
    com_lookup["el baix segura"] = com_lookup.get("el la vega baja/ el baix segura")

    mapa_comarcas = []
    for f in com_gj:
        k = norm_geo(f["comarca"])
        r = com_lookup.get(k)
        if r is None and "/" in k:
            for part in k.split("/"):
                if part.strip() in com_lookup:
                    r = com_lookup[part.strip()]
                    break
        mapa_comarcas.append({
            "l": str(r["comarca"]) if r is not None else f["comarca"],
            "prov": PROV_CORTA.get(f["provincia"], f["provincia"]),
            "v": round(float(r["pct_valenciano"]), 2) if r is not None else None,
            "n": int(r["votos_totales"]) if r is not None else 0,
            "vv": int(r["votos_valenciano"]) if r is not None else 0,
            "vc": int(r["votos_castellano"]) if r is not None else 0,
            "r": f["rings"],
        })

    # Mapa de municipios (542) con votos y renta 2024
    mun_gj = json.loads((raw_soc / "municipios_cv_simplificado.json").read_text(encoding="utf-8"))
    mr_lookup = mun_renta.set_index("cod_ine").to_dict(orient="index")
    mapa_municipios = []
    for f in mun_gj:
        m_info = mr_lookup.get(f["cod_ine"], {})
        rp = m_info.get("renta_persona")
        ep = m_info.get("pct_extranjera")
        mapa_municipios.append({
            "c": f["cod_ine"],
            "l": f["nombre"],
            "prov": PROV_CORTA.get(f["provincia"], f["provincia"]),
            "v": round(float(m_info["pct_valenciano"]), 2) if pd.notna(m_info.get("pct_valenciano")) else None,
            "n": int(m_info["votos_totales"]) if pd.notna(m_info.get("votos_totales")) else 0,
            "ren": int(round(rp)) if pd.notna(rp) else None,
            "ext": round(float(ep), 1) if pd.notna(ep) else None,
            "r": f["rings"],
        })

    # València ciudad: distritos (19) + centros geolocalizados (209)
    dis_gj = json.loads((raw_soc / "valencia_distritos_simplificado.json").read_text(encoding="utf-8"))
    dis_agg = vlc_cen.groupby("cod_distrito").agg(
        ren=("renta_persona_secc", "mean"),
        ext=("pct_extranjera_secc", "mean"),
        val=("media_val", "mean"),
        val_pub=("media_val", lambda s: s[vlc_cen.loc[s.index, "titularidad"] == "Público"].mean() if (vlc_cen.loc[s.index, "titularidad"] == "Público").any() else np.nan),
        val_priv=("media_val", lambda s: s[vlc_cen.loc[s.index, "titularidad"] != "Público"].mean() if (vlc_cen.loc[s.index, "titularidad"] != "Público").any() else np.nan),
        n=("cod_centro", "count"),
    ).to_dict(orient="index")
    mapa_vlc_distritos = []
    for f in dis_gj:
        d_info = dis_agg.get(f["cod"], {})
        vp = d_info.get("val_pub")
        vpr = d_info.get("val_priv")
        brecha = (vp - vpr) if (pd.notna(vp) and pd.notna(vpr)) else np.nan
        mapa_vlc_distritos.append({
            "c": f["cod"],
            "l": f["nombre"].title(),
            "ren": int(round(d_info["ren"])) if pd.notna(d_info.get("ren")) else None,
            "ext": round(float(d_info["ext"]), 1) if pd.notna(d_info.get("ext")) else None,
            "v": round(float(d_info["val"]), 1) if pd.notna(d_info.get("val")) else None,
            "vp": round(float(vp), 1) if pd.notna(vp) else None,
            "vpr": round(float(vpr), 1) if pd.notna(vpr) else None,
            "br": round(float(brecha), 1) if pd.notna(brecha) else None,
            "n": int(d_info.get("n", 0)),
            "r": f["rings"],
        })

    # 88 barrios de València simplificados
    bar_gj = json.loads((raw_soc / "valencia_barrios.geojson").read_text(encoding="utf-8"))["features"]
    bar_agg = vlc_cen.groupby("barrio").agg(
        ren=("renta_persona_secc", "mean"),
        ext=("pct_extranjera_secc", "mean"),
        val=("media_val", "mean"),
        n=("cod_centro", "count"),
    ).to_dict(orient="index")

    def simp_bar_geom(geom):
        polys = [geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]
        res = []
        for poly in polys:
            ring = poly[0]
            out = [ring[0]]
            for p in ring[1:-1]:
                if abs(p[0] - out[-1][0]) + abs(p[1] - out[-1][1]) >= 0.0007:
                    out.append(p)
            out.append(ring[-1])
            if len(out) >= 4:
                res.append([[round(p[0], 4), round(p[1], 4)] for p in out])
        return res

    mapa_vlc_barrios = []
    for f in bar_gj:
        nom_b = f["properties"]["nombre"]
        b_info = bar_agg.get(nom_b, {})
        mapa_vlc_barrios.append({
            "l": nom_b.title(),
            "c": str(f["properties"]["coddistrit"]).zfill(2),
            "v": round(float(b_info["val"]), 1) if pd.notna(b_info.get("val")) else None,
            "ren": int(round(b_info["ren"])) if pd.notna(b_info.get("ren")) else None,
            "ext": round(float(b_info["ext"]), 1) if pd.notna(b_info.get("ext")) else None,
            "n": int(b_info.get("n", 0)),
            "r": simp_bar_geom(f["geometry"]),
        })

    mapa_vlc_centros = []
    for _, r in vlc_cen.iterrows():
        mapa_vlc_centros.append({
            "c": r["cod_centro"],
            "l": r["nombre"],
            "bar": r["barrio"] or "",
            "dis": r["distrito"] or "",
            "pub": 1 if r["titularidad"] == "Público" else 0,
            "lon": round(float(r["longitud"]), 5),
            "lat": round(float(r["latitud"]), 5),
            "v": round(float(r["media_val"]), 1),
            "ren": int(round(r["renta_persona_secc"])) if pd.notna(r["renta_persona_secc"]) else None,
            "ext": round(float(r["pct_extranjera_secc"]), 1) if pd.notna(r["pct_extranjera_secc"]) else None,
        })

    vlc_cuartiles_renta = {
        "categorias": [f"{r['cuartil_renta_secc']} (~{int(r['renta_media_persona']):,} €)".replace(",", ".") for _, r in t_vq.iterrows()],
        "series": [
            {"nombre": "Red pública", "valores": [{"v": float(r["pct_val_publico"]), "n": int(r["centros_publicos"]), "extra": f"Brecha: +{r['brecha_pub_menos_priv_pp']:.1f} p.".replace(".", ",")} for _, r in t_vq.iterrows()]},
            {"nombre": "Privada / concertada", "valores": [{"v": float(r["pct_val_priv_conc"]), "n": int(r["centros_priv_conc"])} for _, r in t_vq.iterrows()]},
        ],
    }

    cv_renta_cuartiles = [
        {
            "l": f"{r['cuartil_renta']} (~{int(r['renta_media_persona']):,} €)".replace(",", "."),
            "v": float(r["pct_val_ponderado"]),
            "n": int(r["votos_totales"]),
            "votos_val": int(r["votos_valenciano"]),
            "votos_cas": int(r["votos_castellano"]),
        }
        for _, r in t_mren.iterrows()
    ]

    t_sub = pd.read_csv(TABLAS / "13_subtipo_titularidad_cooperativas.csv")
    subtipo_centros = [
        {
            "l": f"{r['subtipo_centro']} ({int(r['n_centros'])})",
            "v": float(r["media_val"]),
            "n": int(r["n_centros"]),
            "col": 0 if r["media_val"] >= 50 else 1,
        }
        for _, r in t_sub.iterrows()
    ]

    t_ext = pd.read_csv(TABLAS / "14_demografia_extranjera_municipios.csv")
    cv_extranjera_cuartiles = [
        {
            "l": f"{r['cuartil_extranjera']} (~{r['pct_extranjera_medio']:.1f} %)".replace(".", ","),
            "v": float(r["pct_val_ponderado"]),
            "n": int(r["votos_totales"]),
        }
        for _, r in t_ext.iterrows()
    ]

    # 11. Foco específico: Provincia de Castelló y Castelló de la Plana (+Grau)
    cen_geo_all = pd.read_csv(DATA_PROC / "centros_geolocalizados.csv", dtype={"cod_centro": str, "codigo_postal": str})
    cs_ciudades15 = []
    for _, r in (
        df_mun_arm[df_mun_arm["provincia"].str.contains("Castell")]
        .sort_values("votos_totales", ascending=False)
        .head(15)
        .iterrows()
    ):
        cs_ciudades15.append({
            "l": r["localidad"].title().replace("De ", "de ").replace("D'", "d'").replace("(La)", "(la)").replace("(L')", "(l')"),
            "raw": r["localidad"],
            "prov": "Castelló",
            "v": round(float(r["pct_valenciano"]), 2),
            "cas": round(float(r["pct_castellano"]), 2),
            "votos_val": int(r["votos_valenciano"]),
            "votos_cas": int(r["votos_castellano"]),
            "n": int(r["votos_totales"]),
            "destacar": r["localidad"] in ("CASTELLÓ DE LA PLANA", "GRAU DE CASTELLÓ", "BETXÍ"),
        })

    cs_prov_subtipos = []
    cs_geo_prov = cen_geo_all[cen_geo_all["provincia"] == "Castelló"]
    for st_nom, g in cs_geo_prov.groupby("subtipo_centro"):
        cs_prov_subtipos.append({
            "l": f"{st_nom} ({len(g)})",
            "v": round(float(g["media_val"].mean()), 2),
            "n": int(len(g)),
            "col": 0 if g["media_val"].mean() >= 50 else 1,
        })
    cs_prov_subtipos.sort(key=lambda x: -x["v"])

    # Castelló de la Plana (+Grau): 58 centros, contorno continental, subtipos y códigos postales
    cas_contorno = json.loads((raw_soc / "castello_ciudad_contorno.json").read_text(encoding="utf-8"))
    ids_cas = df_cen[df_cen["localidad_original"].isin(["CASTELLÓ DE LA PLANA", "CASTELLÓN DE LA PLANA", "GRAU DE CASTELLÓ"])]["cod_centro"].unique()
    ids_grau = set(df_cen[df_cen["localidad_original"] == "GRAU DE CASTELLÓ"]["cod_centro"].unique())
    cas_geo = cen_geo_all[cen_geo_all["cod_centro"].isin(ids_cas)].copy()

    # Coordenada de respaldo para la Sección del IES Matilde Salvador (mismo recinto/hospital o IES matriz 12005261)
    matilde = cas_geo[cas_geo["cod_centro"] == "12005261"]
    if len(matilde):
        m_lon, m_lat = float(matilde.iloc[0]["longitud"]), float(matilde.iloc[0]["latitud"])
        cas_geo.loc[cas_geo["longitud"].isna(), "longitud"] = m_lon + 0.001
        cas_geo.loc[cas_geo["latitud"].isna(), "latitud"] = m_lat + 0.001
        cas_geo.loc[cas_geo["codigo_postal"].isna(), "codigo_postal"] = "12005"

    cas_geo["es_grau"] = cas_geo["cod_centro"].isin(ids_grau)

    cas_subtipos = [
        {
            "l": "Público · Grau (5)",
            "v": round(float(cas_geo[cas_geo["es_grau"]]["media_val"].mean()), 2),
            "n": 5,
            "col": 0,
        },
        {
            "l": "Público · Casco urbano (45)",
            "v": round(float(cas_geo[(~cas_geo["es_grau"]) & (cas_geo["titularidad"] == "Público")]["media_val"].mean()), 2),
            "n": 45,
            "col": 0,
        },
        {
            "l": "Concertado laico / coop. (4)",
            "v": round(float(cas_geo[cas_geo["subtipo_centro"].isin(["Cooperativa de enseñanza", "Otro privado/concertado"])]["media_val"].mean()), 2),
            "n": 4,
            "col": 1,
        },
        {
            "l": "Concertado religioso (4)",
            "v": round(float(cas_geo[cas_geo["subtipo_centro"] == "Concertado religioso"]["media_val"].mean()), 2),
            "n": 4,
            "col": 1,
        },
    ]

    cps_orden = ["12100", "12003", "12006", "12005", "12004", "12002", "12001"]
    etq_cp = {
        "12100": "12100 (Grau)",
        "12001": "12001 (Centro)",
        "12002": "12002 (Centro-Oeste)",
        "12003": "12003 (Este / Rafalafena)",
        "12004": "12004 (Norte / Tombatossals)",
        "12005": "12005 (Sur / Sensal)",
        "12006": "12006 (Oeste / Raval-UJI)",
    }
    cas_cp = {
        "categorias": [],
        "series": [
            {"nombre": "Red pública", "valores": []},
            {"nombre": "Privada / concertada", "valores": []},
        ],
    }
    for cp in cps_orden:
        sub_cp = cas_geo[cas_geo["codigo_postal"] == cp]
        if not len(sub_cp):
            continue
        pub_cp = sub_cp[sub_cp["titularidad"] == "Público"]
        priv_cp = sub_cp[sub_cp["titularidad"] != "Público"]
        cas_cp["categorias"].append(etq_cp.get(cp, cp))
        cas_cp["series"][0]["valores"].append({
            "v": round(float(pub_cp["media_val"].mean()), 1) if len(pub_cp) else None,
            "n": int(len(pub_cp)),
        })
        cas_cp["series"][1]["valores"].append({
            "v": round(float(priv_cp["media_val"].mean()), 1) if len(priv_cp) else None,
            "n": int(len(priv_cp)),
        })

    cas_centros_mapa = []
    for _, r in cas_geo.sort_values("media_val", ascending=False).iterrows():
        cas_centros_mapa.append({
            "c": r["cod_centro"],
            "l": r["nombre"],
            "cp": str(r["codigo_postal"] or ""),
            "grau": 1 if r["es_grau"] else 0,
            "pub": 1 if r["titularidad"] == "Público" else 0,
            "sub": r["subtipo_centro"],
            "n_cur": int(r["n_cursos"]),
            "lon": round(float(r["longitud"]), 5),
            "lat": round(float(r["latitud"]), 5),
            "v": round(float(r["media_val"]), 1),
        })

    datos = {
        "resumen": {
            "votos_val": tot_val,
            "votos_cas": tot_cas,
            "votos_tot": tot,
            "pct_val": round(tot_val / tot * 100, 2),
            "pct_cas": round(tot_cas / tot * 100, 2),
            "dif_votos": tot_val - tot_cas,
            "n_centros": int(df_cen["cod_centro"].nunique()),
            "n_cursos": int(len(df_cen)),
            "n_localidades": int(len(df_mun_arm)),
            "n_localidades_val": int((df_mun_arm["pct_valenciano"] > 50).sum()),
            "n_comarcas": int(len(df_com)),
            "n_comarcas_val": int((df_com["pct_valenciano"] > 50).sum()),
        },
        "provincias": provincias,
        "comarcas": comarcas,
        "tamano": tamano,
        "ciudades15": ciudades15,
        "areas_metro": areas_metro,
        "titularidad_ambito": titularidad_ambito,
        "titularidad_ciudades": tit_ciudades,
        "localidades_mixtas": localidades_mixtas,
        "cursos_etiquetas": cursos_etiquetas,
        "series_cursos": series_cursos,
        "peso_privada_etapa": peso_privada_etapa,
        "polarizacion": polarizacion,
        "cra_resumen": cra_resumen,
        "pueblos_interior_c": pueblos_interior_c,
        "localidades": buscador_loc,
        "centros": buscador_cen,
        "cursos_centro": cursos_por_centro,
        "mapa_comarcas": mapa_comarcas,
        "mapa_municipios": mapa_municipios,
        "mapa_vlc_distritos": mapa_vlc_distritos,
        "mapa_vlc_barrios": mapa_vlc_barrios,
        "mapa_vlc_centros": mapa_vlc_centros,
        "vlc_cuartiles_renta": vlc_cuartiles_renta,
        "cv_renta_cuartiles": cv_renta_cuartiles,
        "subtipo_centros": subtipo_centros,
        "cv_extranjera_cuartiles": cv_extranjera_cuartiles,
        "castello": {
            "ciudades15": cs_ciudades15,
            "prov_subtipos": cs_prov_subtipos,
            "ciudad_contorno": cas_contorno,
            "ciudad_subtipos": cas_subtipos,
            "ciudad_cp": cas_cp,
            "ciudad_centros": cas_centros_mapa,
        },
    }

    contenido = "/* Generado automáticamente por src/04_web.py — no editar a mano. */\nwindow.DATOS = " + json.dumps(
        datos, ensure_ascii=False, separators=(",", ":")
    ) + ";\n"
    salida = WEB / "datos.js"
    salida.write_text(contenido, encoding="utf-8")
    print(f"Generado {salida} ({salida.stat().st_size:,} bytes).")


if __name__ == "__main__":
    main()
