---
name: qgis-gis-workflow
description: >-
  SOP end-to-end dan guardrail profesional untuk proyek analisis GIS di QGIS (via QGIS MCP),
  persiapan data GeoPackage, standarisasi CRS Indonesia (UTM & dual-track titik WGS84),
  pembersihan geometri & tabel atribut, simbologi standar (KLHK, MapBiomas, Esri, RTRW, BIG,
  Simpangan Ruang), analisis hidrologi/DAS/banjir, integrasi Google Earth Engine (GEE),
  Print Layout (SOP AMDAL/RTRW, Riset, Eksekutif, Lapangan), hingga handoff database WebGIS
  (GeoJSON/PMTiles & PostGIS). Gunakan skill ini setiap kali merancang, mengaudit, mengolah,
  menata simbologi, membuat layout, atau mengekspor proyek GIS di QGIS maupun GEE.
---

# QGIS & Geospatial Analysis Workflow (`qgis-gis-workflow`)

Playbook kerja GIS terstruktur agar setiap proyek spasial **rapi sejak awal, bisa diaudit, bebas kerja 2x**, dan siap berlanjut ke cetak peta maupun WebGIS.

## Panduan Referensi Modular (Baca Sesuai Kebutuhan)

Jangan muat semua file sekaligus. Baca file referensi yang relevan dengan tugas aktif:

| Topik / Tugas | Referensi |
|---|---|
| Penentuan zona UTM Indonesia, titik WGS84↔UTM, wilayah lintas zona | [crs-indonesia.md](./references/crs-indonesia.md) |
| Skema kolom atribut `snake_case`, tipe data ketat, pembersihan sebelum overlay | [attribute-schema.md](./references/attribute-schema.md) |
| Guardrail `fid` GeoPackage, hitung ulang `Luas_Ha`, sliver, Raster/DEM, template `ANALYSIS_LOG.md` | [geoprocessing-qa.md](./references/geoprocessing-qa.md) |
| Preset warna (KLHK, MapBiomas, Esri, RTRW, BIG, Simpangan), auto-`.qml`, `style_tokens.json` | [symbology-palettes.md](./references/symbology-palettes.md) |
| Deliniasi DAS, DEMNAS/FABDEM, GRASS/Whitebox, snap pour point, 3 level analisis banjir | [hydrology-flood.md](./references/hydrology-flood.md) |
| Integrasi Google Earth Engine (Python API / JS Editor), Sentinel/SAR/CHIRPS, aturan export | [gee-integration.md](./references/gee-integration.md) |
| Standar Print Layout (SOP AMDAL/RTRW, Jurnal/Riset, Eksekutif, Survei Lapangan/GeoPDF) | [layout-standards.md](./references/layout-standards.md) |
| Handoff ke WebGIS (Statis GeoJSON/PMTiles & Dinamis PostgreSQL/PostGIS + MVT/MapLibre) | [webgis-handoff.md](./references/webgis-handoff.md) |
| **Skrip Utilitas:** Scaffold 5 folder + `ANALYSIS_LOG.md`, inspeksi `.gpkg`, & audit QA `.xlsx` | [init_gis_project.sh](./scripts/init_gis_project.sh), [inspect_gpkg.py](./scripts/inspect_gpkg.py), [audit_excel_outputs.py](./scripts/audit_excel_outputs.py) |

> **Style `.qml` Resmi Instansi:** Jika ada file `.qml`/`.xml` resmi milik pengguna di `./styles/`, prioritaskan file tersebut melalui `apply_style_qml`.

---

## Struktur Folder Baku Proyek GIS

Setiap proyek berdiri sendiri dalam satu folder induk (contoh: `~/Projects/Project_GIS/<nama_proyek>/`):

```text
<nama_proyek>/
├── <nama_proyek>.qgz             # Proyek QGIS (Save paths = Relative)
├── 01_Raw_Data/                  # Data mentah asli (READ-ONLY — jangan pernah diedit/ditimpa)
│   └── gee/                      # (Opsional) Output GeoTIFF/CSV unduhan Google Earth Engine
├── 02_Working_Data/              # Data bersih UTM siap analisis (working.gpkg)
│   └── styles/                   # Style .qml hasil simpan proyek & Map Themes
├── 03_Output/                    # Hasil akhir (output.gpkg, rekap .csv/.xlsx)
│   ├── attribute_tables/         # Tabel atribut lengkap per fitur dari layer kerja/output (attr_*.csv/.xlsx)
│   └── webgis/                   # (Opsional) Ekspor GeoJSON/PMTiles + style_tokens.json
├── 04_Layout/                    # Template .qpt & hasil ekspor peta (.png / .pdf / .tiff)
└── 05_Models_Scripts/            # Graphical Modeler (.model3), skrip PyQGIS/GEE, & ANALYSIS_LOG.md
```

### Dua Mode Kerja
1. **Proyek Baru:** Buat 5 folder baku + `02_Working_Data/working.gpkg` + proyek `<nama_proyek>.qgz` dengan `Save paths = Relative` sebelum memuat atau mengolah data.
2. **Proyek Eksisting (atau Lanjutan Proyek Sebelumnya):** Audit dulu kondisi proyek (struktur file, CRS setiap layer, validitas geometri, dan layer aktif di `.qgz`). **Jangan memindahkan atau mengganti nama file mentah yang sedang dirujuk `.qgz` tanpa persetujuan pengguna** agar path layer tidak putus. Jika meneruskan proyek sebelumnya, catat asal data/proyek rujukan di `05_Models_Scripts/ANALYSIS_LOG.md`.

---

## Guardrail Wajib Eksekusi (QGIS MCP & Mode Stand-Alone)

Terapkan aturan ini di setiap sesi kerja bersama **QGIS MCP** *(catatan: jika QGIS MCP belum terpasang, seluruh SOP tetap dapat dijalankan melalui PyQGIS Console, Processing Toolbox, dan GDAL/Python CLI dengan menerapkan prinsip checkpoint, backup layer, serta inspeksi visual yang sama)*:

1. **Verifikasi Koneksi Awal:** Pastikan QGIS MCP sehat (`diagnose` / `get_project_info`) saat mulai sesi.
2. **Auto-Checkpoint:** Wajib panggil `create_checkpoint` sebelum geoprocessing besar, edit fitur/atribut massal, perubahan struktur proyek, atau penggantian simbologi menyeluruh.
3. **Auto-Deselect:** Wajib panggil `clear_selection` pada layer input sebelum menjalankan algoritma geoprocessing agar tidak tanpa sengaja memproses sebagian fitur saja.
4. **Temporary Layer untuk Eksperimen:** Gunakan memory/temporary layer selama uji coba parameter; tulis permanen ke `02_Working_Data/working.gpkg` atau `03_Output/output.gpkg` hanya setelah hasil tervalidasi.
5. **Visual QA Gate:** Setelah setiap tahap penting (clip, overlay, simbologi, zoom, layout), wajib panggil `render_map` atau `get_canvas_screenshot` dan periksa gambar hasilnya secara langsung — jangan hanya mengandalkan status `"success"`.
6. **Jangan Simpan Proyek Diam-Diam saat Eksperimen:** Konfirmasi sebelum menimpa `.qgz` jika perubahan bersifat uji coba; simpan eksplisit setelah pengguna menyetujui hasil fase.

---

## Alur Kerja 6-Tahap

### Tahap 0 — Alignment Singkat (Sebelum Mulai Geoprocessing)
Jika pengguna belum menyebutkan salah satu hal berikut, tanyakan ringkas di awal:
1. **Tujuan & Output:** AMDAL/KLHS/RTRW, riset/jurnal, presentasi eksekutif, survei lapangan, atau WebGIS?
2. **CRS Analisis:** Deteksi zona UTM otomatis dari AOI (baca [crs-indonesia.md](./references/crs-indonesia.md)) lalu konfirmasi.
3. **Preset Simbologi:** KLHK, MapBiomas, Esri, RTRW, BIG/RBI, atau Simpangan Ruang?
4. **Kebutuhan Cetak / WebGIS:** Perlu Print Layout (style mana — **default ekspor 2 versi sekaligus: `_ID` & `_EN`**) dan/atau paket ekspor WebGIS?

### Tahap 1 — Persiapan Struktur & GeoPackage
- Pisahkan `01_Raw_Data` (read-only) dari `02_Working_Data/working.gpkg`. Hindari memecah output ke puluhan Shapefile (`.shp`).
- Pastikan pengaturan proyek `Save paths = Relative`.
- Sertakan `.vscode/extensions.json` (kompatibel Open VSX & VS Code, otomatis dibuat oleh [init_gis_project.sh](./scripts/init_gis_project.sh)) dengan ekstensi inti skrip Python/GIS/GEE (`ms-python.python`, `charliermarsh.ruff`, `detachhead.basedpyright`, `ms-toolsai.jupyter`, `EditorConfig.EditorConfig`).
- **Verifikasi:** Semua data asli tetap utuh di `01_Raw_Data` dan proyek `.qgz` bebas path absolut yang rapuh.

### Tahap 2 — Standarisasi Sistem Koordinat (CRS)
Baca detail di [crs-indonesia.md](./references/crs-indonesia.md).
- **Jangan mengandalkan On-the-Fly CRS** untuk analisis. Reproject semua layer analisis ke satu CRS terproyeksi bersatuan **meter** (UTM sesuai zona studi, atau Equal-Area untuk wilayah lintas 2+ zona UTM) lalu simpan ke `02_Working_Data/working.gpkg`.
- **Aturan Dual-Track untuk Data Titik (GPS / Excel / Google Maps):**
  - Biarkan data mentah `EPSG:4326` tetap asli di `01_Raw_Data`.
  - **Reproject** (bukan *Set CRS*) ke UTM studi di `working.gpkg` agar Buffer/Distance/Spatial Join akurat dalam meter.
  - Pertahankan atau hitung ulang kolom `lon_wgs84` & `lat_wgs84` (6 desimal) di tabel atribut agar siap untuk laporan/Google Maps.
- **Data Raster & DEM:** Wajib seragam CRS, ukuran piksel, grid alignment (`Align Rasters`), nilai `NoData`, serta metode resampling tepat (`Nearest Neighbour` untuk kelas/kategorikal; `Bilinear`/`Cubic` untuk DEM/kontinu).
- **Verifikasi:** Cek `get_layer_crs` setiap layer di `02_Working_Data` — kode EPSG dan satuan meter harus 100% identik.

### Tahap 3 — Pembersihan Geometri, AOI & Atribut
Baca detail di [attribute-schema.md](./references/attribute-schema.md) dan [geoprocessing-qa.md](./references/geoprocessing-qa.md).
- **Clip ke AOI:** Potong data skala besar ke batas wilayah studi (untuk DEM hidrologi, beri **buffer 2–5 km** lebih lebar dari AOI).
- **Perbaikan Geometri:** Jalankan `native:fixgeometries` pada seluruh layer vektor (terutama data publik RBI/OSM/RTRW).
- **Hygiene Atribut & Anti-Bentrok `fid`:**
  - Terapkan nama kolom `snake_case`, tipe data ketat (kode BPS/berawalan nol wajib `String`, luas/angka wajib `Real/Integer`), dan bersihkan spasi ganda/inkonsistensi teks (`trim`).
  - Sebelum `Intersect`/`Union`, jalankan `Refactor fields` untuk memilih kolom inti saja dan **menghapus/rename kolom `fid` lama** agar tidak gagal *UNIQUE constraint* di GeoPackage.
- **Hitung Ulang Metrik Pasca-Overlay:** Wajib hitung ulang `luas_ha` (`$area / 10000`) setelah `Clip`/`Intersect`/`Dissolve`, lakukan **cek neraca luas** sebelum vs sesudah, dan periksa *sliver polygons*.
- **Verifikasi:** Jalankan `qgis:checkvalidity` — jumlah fitur di *Invalid output* wajib **0**; cek jumlah fitur & total luas masuk akal.

### Tahap 4 — Manajemen Workspace, Otomatisasi & Simbologi
Baca detail di [symbology-palettes.md](./references/symbology-palettes.md).
- Kelompokkan panel Layers secara rapi ke grup tahap: `01_Data_Dasar`, `02_Proses`, `03_Final` (dan grup `00_Basemap` di paling bawah).
- Terapkan penamaan layer deskriptif proses: `<tema>_<crs>_<proses>` (mis. `tutupan_lahan_utm48s_clip`, `lereng_utm48s_reclass`).
- Untuk alur berulang/multi-langkah, simpan sebagai Graphical Modeler (`.model3`) atau skrip PyQGIS di `05_Models_Scripts/`.
- Terapkan palet simbologi konsisten lintas-layer, simpan style `.qml` ke `02_Working_Data/styles/`, dan buat **Map Themes** bila proyek memiliki beberapa sudut pandang (mis. `Tutupan Lahan`, `Pola Ruang RTRW`, `Simpangan Ruang`).
- **Verifikasi:** Cek visual via `render_map` — stroke bersih, warna konsisten antar-sektor, label tidak bertabrakan, dan urutan layer benar (titik di atas → garis → poligon → basemap).

### Tahap 5 — Output, Print Layout & Handoff WebGIS
- Simpan hasil analitik bersih ke `03_Output/output.gpkg` dan tabel rekap (`.csv` & `.xlsx` polos hitam-putih berbingkai penuh sesuai standar di [geoprocessing-qa.md](./references/geoprocessing-qa.md)).
- Jika membuat peta cetak, ikuti preset di [layout-standards.md](./references/layout-standards.md), ekspor **2 versi bahasa (`_ID` & `_EN`)** secara default ke `04_Layout/` dengan grid simetris anti-mepet sudut & inset bersih, lalu verifikasi kedua hasil render secara visual sebelum diserahkan.
- Jika hasil disiapkan untuk WebGIS atau database peta, ikuti [webgis-handoff.md](./references/webgis-handoff.md) — ekspor paket siap pakai ke `03_Output/webgis/` (GeoJSON/PMTiles + `style_tokens.json`) atau push terstruktur ke PostgreSQL/PostGIS.

### Tahap 6 — Audit Trail (`05_Models_Scripts/ANALYSIS_LOG.md`)
Setiap selesai fase analisis, perbarui `05_Models_Scripts/ANALYSIS_LOG.md` memakai template di [geoprocessing-qa.md](./references/geoprocessing-qa.md) yang mencatat: daftar input (`01_Raw_Data`), CRS & transformasi, parameter persis setiap alat/skrip (termasuk metadata GEE jika ada), hasil QA (invalid = 0, neraca luas, sliver), dan daftar output final.
