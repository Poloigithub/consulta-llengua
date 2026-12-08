#!/usr/bin/env bash
# Ejecuta el pipeline completo en orden. Uso: ./run_pipeline.sh
set -euo pipefail
cd "$(dirname "$0")"

if [ -x ".venv/bin/python" ]; then
  PY=".venv/bin/python"
else
  PY="python3"
fi

for s in 00_descargar_datos 01_extraer_y_limpiar 01b_socioeconomico 02_analisis_tablas 03_graficos_estaticos 04_web 05_miniatura; do
  echo "== src/${s}.py"
  "$PY" "src/${s}.py"
done
