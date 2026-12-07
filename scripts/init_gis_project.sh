#!/usr/bin/env bash
# Scaffold a standard 5-folder GIS project with an initial ANALYSIS_LOG.md.
# Usage: ./scripts/init_gis_project.sh <target_project_dir> [epsg_code]
# Example: ./scripts/init_gis_project.sh ~/Projects/Project_GIS/das_brantas EPSG:32749

set -euo pipefail

if [[ $# -lt 1 || "$1" == "-h" || "$1" == "--help" ]]; then
  echo "Usage: $0 <target_project_dir> [epsg_code]"
  echo "Example: $0 ~/Projects/Project_GIS/das_brantas EPSG:32749"
  exit 0
fi

PROJECT_DIR="$1"
CRS_CODE="${2:-EPSG:32748}"
PROJECT_NAME="$(basename "$PROJECT_DIR")"
TODAY="$(date +%Y-%m-%d)"

mkdir -p \
  "$PROJECT_DIR/01_Raw_Data/gee" \
  "$PROJECT_DIR/02_Working_Data/styles" \
  "$PROJECT_DIR/03_Output/attribute_tables" \
  "$PROJECT_DIR/03_Output/webgis" \
  "$PROJECT_DIR/04_Layout" \
  "$PROJECT_DIR/05_Models_Scripts"

LOG_FILE="$PROJECT_DIR/05_Models_Scripts/ANALYSIS_LOG.md"
if [[ ! -f "$LOG_FILE" ]]; then
  cat > "$LOG_FILE" <<EOF
# Analysis Log — \`$PROJECT_NAME\`

- **Tanggal Mulai:** $TODAY
- **Tujuan Output:** <AMDAL / RTRW / Riset / Eksekutif / WebGIS>
- **CRS Kerja:** \`$CRS_CODE\`
- **Proyek QGIS:** \`${PROJECT_NAME}.qgz\` (\`Save paths = Relative\`)
- **Proyek Rujukan (jika lanjutan):** \`-\`

---

## 1. Inventaris Data Mentah (\`01_Raw_Data/\` — READ-ONLY)

| File / Sumber | Tipe | CRS Asal | Tahun | Catatan |
|---|---|---|---|---|
| \`...\` | Vektor / Raster | \`EPSG:...\` | 2026 | ... |

---

## 2. Riwayat Proses & Parameter

### [$TODAY] Tahap 1 — Inisialisasi Proyek
- **Tindakan:** Pembentukan struktur 5 folder baku GIS.

---

## 3. Output Final (\`03_Output/\` & \`04_Layout/\`)
- \`03_Output/output.gpkg\` — ...
- \`04_Layout/...\` — ...
EOF
  echo "[CREATED] $LOG_FILE"
else
  echo "[KEPT] Existing $LOG_FILE untouched"
fi

mkdir -p "$PROJECT_DIR/.vscode"
EXT_FILE="$PROJECT_DIR/.vscode/extensions.json"
if [[ ! -f "$EXT_FILE" ]]; then
  cat > "$EXT_FILE" <<'EOF'
{
  "recommendations": [
    "ms-python.python",
    "charliermarsh.ruff",
    "detachhead.basedpyright",
    "ms-toolsai.jupyter",
    "EditorConfig.EditorConfig"
  ]
}
EOF
  echo "[CREATED] $EXT_FILE"
else
  echo "[KEPT] Existing $EXT_FILE untouched"
fi

echo "[READY] GIS project scaffolded at: $PROJECT_DIR (CRS: $CRS_CODE)"
