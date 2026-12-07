# QGIS & Geospatial Analysis Workflow (`qgis-gis-workflow`)

An end-to-end AI agent skill providing structured SOPs, QA guardrails, and helper scripts for GIS projects in **QGIS** (with **QGIS MCP** or standalone PyQGIS/Processing/GDAL), **Google Earth Engine (GEE)**, publication cartography, and **WebGIS / PostGIS** handoffs — tailored for Indonesian geospatial standards (UTM Zones 46N–54S, BIG, KLHK, RTRW, DEMNAS).

## What's Inside

```text
qgis-gis-workflow/
├── SKILL.md                          # Core 6-stage SOP, 5-folder standard, & QGIS MCP / standalone guardrails
├── references/
│   ├── crs-indonesia.md              # Indonesian UTM zones, dual-track WGS84 <-> UTM points
│   ├── attribute-schema.md           # snake_case schema, strict types, pre-overlay cleanup
│   ├── geoprocessing-qa.md           # GeoPackage fid guardrails, lineage audit, plain B&W Excel QA, ANALYSIS_LOG
│   ├── symbology-palettes.md         # KLHK, MapBiomas, Esri, RTRW, BIG, Simpangan presets & QML
│   ├── hydrology-flood.md            # DEMNAS/FABDEM watershed, Left/Right river bank split, multi-ring bands, 3 flood levels
│   ├── gee-integration.md            # GEE Python API / JS Editor, Sentinel/Landsat/SAR, export rules
│   ├── layout-standards.md           # Print Layout presets (AMDAL/RTRW, Research, Executive, Field) & QGIS 4/PyQt6 tips
│   └── webgis-handoff.md             # Static (GeoJSON/PMTiles) & Dynamic (PostGIS/MVT/MapLibre) handoff
├── scripts/
│   ├── init_gis_project.sh           # Scaffolds the 5-folder GIS project structure, ANALYSIS_LOG.md, & .vscode/extensions.json
│   ├── inspect_gpkg.py               # Zero-dependency CLI inspector for GeoPackage layers, CRS, & area sums
│   └── audit_excel_outputs.py        # Automated QA validator for plain B&W Excel workbooks & formula integrity
└── styles/
    └── README.md                     # Drop-in directory for official institutional .qml/.xml styles
```

## Key Guardrails

- **5-Folder Project Standard:** Separates read-only raw data (`01_Raw_Data/`), cleaned GeoPackage working data (`02_Working_Data/`), final outputs & attribute tables (`03_Output/`), dual-language print layouts (`04_Layout/`), and reproducible scripts + `ANALYSIS_LOG.md` (`05_Models_Scripts/`).
- **Zero-Drift QA:** Mandatory checkpoints, `clear_selection` before geoprocessing, `qgis:checkvalidity` (GEOS = `0` invalid), raw metadata/lineage audit (`.shp.xml`, `gdalinfo`, GEE scene verification), planar area mass-balance checks, and visual QA via canvas/layout rendering.
- **Audit-Ready Tabular Exports:** Full-precision floating-point values stored in cells with `#,##0.00` display formatting, dynamic Excel formulas (`SUM`, `SUMIF`, `SUMIFS`), and plain black-and-white academic styling verified via `scripts/audit_excel_outputs.py`.
- **Publication Cartography:** Balanced DMS coordinate grids, clean inset maps, dual-language (`_ID` & `_EN`) 300 DPI PNG/PDF + `.qpt` templates.
- **Works With or Without QGIS MCP:** Designed for seamless automation via QGIS MCP, while every step also runs standalone through PyQGIS Console, Processing Toolbox, and GDAL/Python CLI.

## Helper Scripts Usage

```bash
# 1. Initialize a new 5-folder GIS project + ANALYSIS_LOG.md
./scripts/init_gis_project.sh ~/Projects/Project_GIS/my_watershed EPSG:32748

# 2. Inspect layers, CRS, feature counts, and luas_ha totals in any GeoPackage
python3 scripts/inspect_gpkg.py 02_Working_Data/working.gpkg 03_Output/output.gpkg

# 3. Audit all exported Excel workbooks (zero colored fills, intact formulas, clean numbers)
python3 scripts/audit_excel_outputs.py 03_Output/
```

## Installation

### Option 1: Direct Clone (Antigravity)

```bash
git clone https://github.com/rdhgstwn/qgis-gis-workflow.git ~/.gemini/config/skills/qgis-gis-workflow
```

### Option 2: Clone + Symlink (Recommended if you customize & push updates)

```bash
git clone https://github.com/rdhgstwn/qgis-gis-workflow.git ~/Projects/skills/qgis-gis-workflow
ln -s ~/Projects/skills/qgis-gis-workflow ~/.gemini/config/skills/qgis-gis-workflow
```

### Other Agent Platforms

Follows the standard `SKILL.md` progressive-disclosure format — works across Antigravity, Claude Code, Cursor, Gemini CLI, or per-project under `.agents/skills/qgis-gis-workflow`.

## Local Machine Configuration (Optional)

If you use Google Earth Engine (`references/gee-integration.md`), keep your personal Google Cloud Project ID and local Python venv paths in your local workspace `AGENTS.md` or environment variables rather than inside this repository.

## License

MIT License — see [LICENSE](./LICENSE).
