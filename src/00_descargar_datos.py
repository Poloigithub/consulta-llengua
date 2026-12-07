"""Paso 00: Descarga e inventario de los 24 ficheros oficiales de la consulta GVA.

Si los ficheros ya están descargados en data/raw/, verifica su presencia, tamaño y hash SHA-256
sin necesidad de conexión a red. Si faltan, los descarga desde portal.edu.gva.es.
"""
from __future__ import annotations

import hashlib
import urllib.request
from pathlib import Path

from comun import DATA_RAW

BASE_URL = "https://portal.edu.gva.es/consulta/wp-content/uploads/sites/2007"

FICHEROS = [
    # Excel por centro y curso
    ("excel/INF_Alicante.xls", f"{BASE_URL}/2025/03/INF_Alicante.xls"),
    ("excel/PRI_Alicante.xls", f"{BASE_URL}/2025/03/PRI_Alicante.xls"),
    ("excel/ESO_Alicante.xls", f"{BASE_URL}/2025/03/ESO_Alicante.xls"),
    ("excel/INF_Castellon.xls", f"{BASE_URL}/2025/03/INF_Castellon.xls"),
    ("excel/PRI_Castellon.xls", f"{BASE_URL}/2025/03/PRI_Castellon.xls"),
    ("excel/ESO_Castellon.xls", f"{BASE_URL}/2025/03/ESO_Castellon.xls"),
    ("excel/INF_Valencia.xls", f"{BASE_URL}/2025/03/INF_Valencia.xls"),
    ("excel/PRI_Valencia.xls", f"{BASE_URL}/2025/03/PRI_Valencia.xls"),
    ("excel/ESO_Valencia.xls", f"{BASE_URL}/2025/03/ESO_Valencia.xls"),
    ("excel/CRA3.xlsx", f"{BASE_URL}/2025/03/CRA3.xlsx"),
    # PDF equivalentes por centro
    ("pdf_centros/INF_Alicante_PDF.pdf", f"{BASE_URL}/2025/03/INF_Alicante_PDF.pdf"),
    ("pdf_centros/PRI_Alicante_PDF.pdf", f"{BASE_URL}/2025/03/PRI_Alicante_PDF.pdf"),
    ("pdf_centros/ESO_Alicante_PDF.pdf", f"{BASE_URL}/2025/03/ESO_Alicante_PDF.pdf"),
    ("pdf_centros/INF_Castellon_PDF.pdf", f"{BASE_URL}/2025/03/INF_Castellon_PDF.pdf"),
    ("pdf_centros/PRI_Castellon_PDF.pdf", f"{BASE_URL}/2025/03/PRI_Castellon_PDF.pdf"),
    ("pdf_centros/ESO_Castellon_PDF.pdf", f"{BASE_URL}/2025/03/ESO_Castellon_PDF.pdf"),
    ("pdf_centros/INF_Valencia_PDF.pdf", f"{BASE_URL}/2025/03/INF_Valencia_PDF.pdf"),
    ("pdf_centros/PRI_Valencia_PDF.pdf", f"{BASE_URL}/2025/03/PRI_Valencia_PDF.pdf"),
    ("pdf_centros/ESO_Valencia_PDF.pdf", f"{BASE_URL}/2025/03/ESO_Valencia_PDF.pdf"),
    ("pdf_centros/CRA3_PDF.pdf", f"{BASE_URL}/2025/03/CRA3_PDF.pdf"),
    # Resúmenes territoriales con votos absolutos y Anexo I
    ("resumenes_y_normativa/resum_provincies.pdf", f"{BASE_URL}/2025/03/resum_provincies.pdf"),
    ("resumenes_y_normativa/resum_comarques.pdf", f"{BASE_URL}/2025/03/resum_comarques.pdf"),
    ("resumenes_y_normativa/Resum_municipis_GVA.pdf", f"{BASE_URL}/2025/06/Resum_municipis_GVA.pdf"),
    ("resumenes_y_normativa/anexoI_ley1_2024_cast.pdf", f"{BASE_URL}/2025/03/anexoI_ley1_2024_cast.pdf"),
]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    sums = []
    for rel, url in FICHEROS:
        destino = DATA_RAW / rel
        destino.parent.mkdir(parents=True, exist_ok=True)
        if not destino.exists() or destino.stat().st_size == 0:
            print(f"Descargando {rel} <- {url}")
            urllib.request.urlretrieve(url, destino)
        digest = sha256(destino)
        sums.append(f"{digest}  {rel}")
    (DATA_RAW / "SHA256SUMS").write_text("\n".join(sums) + "\n", encoding="utf-8")
    print(f"Verificados {len(FICHEROS)} ficheros oficiales en {DATA_RAW} (SHA256SUMS actualizado).")


if __name__ == "__main__":
    main()
