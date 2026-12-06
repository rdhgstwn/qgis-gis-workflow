# Integrasi Google Earth Engine (GEE) dengan QGIS & Antigravity

Gunakan GEE untuk mengakses dan mengolah citra satelit serta dataset spasial skala besar (Sentinel-2, Sentinel-1 SAR, Landsat, CHIRPS, FABDEM, MapBiomas, Esri 10m, Dynamic World) tanpa mengunduh ratusan GB data mentah secara manual.

---

## 1. Tiga Pola Kerja Integrasi

### Pola 1 — GEE Python API via Terminal Antigravity → QGIS MCP *(Jalur Utama)*
Paling stabil untuk **QGIS 4 + Python 3.14**, mudah diotomatisasi, dan 100% terdokumentasi di `05_Models_Scripts/`.
- **Alur:**
  1. Baca batas AOI proyek dari `02_Working_Data/working.gpkg` (ubah ke `EPSG:4326` untuk query geometri GEE).
  2. Tulis & jalankan skrip Python (`earthengine-api` / `geemap`) di `05_Models_Scripts/gee_<tugas>.py`.
  3. Unduh hasil langsung ke `01_Raw_Data/gee/<nama_file>.tif` (untuk area kecil–menengah `< 32 MB`) atau kirim ke Google Drive (untuk area besar/resolusi tinggi).
  4. Muat hasil ke QGIS menggunakan MCP `add_raster_layer`, lakukan QA, styling, dan overlay dengan layer lokal.

### Pola 2 — Skrip GEE Code Editor (`*.js`)
Dipakai saat proses sangat berat (klasifikasi Random Forest multi-tahun skala provinsi) atau saat butuh inspeksi visual interaktif di browser `code.earthengine.google.com`.
- Simpan selalu salinan skripnya di `05_Models_Scripts/gee_<tugas>.js` agar audit trail tetap utuh.
- Taruh hasil export (GeoTIFF/CSV) dari Google Drive ke `01_Raw_Data/gee/`.

### Pola 3 — Plugin GEE di QGIS Desktop *(Opsional)*
Hanya untuk preview cepat tile GEE di kanvas; tidak disarankan sebagai tulang punggung analisis utama di QGIS 4 karena sensitif terhadap pembaruan Qt6/Python.

---

## 2. Dataset GEE Paling Berguna untuk Proyek GIS Indonesia

| Kebutuhan | Collection / Asset ID GEE | Skala Baku | Catatan Penting |
|---|---|---|---|
| **Citra Optik Bebas Awan** | `COPERNICUS/S2_SR_HARMONIZED` + `GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED` | `10 m` | Gunakan Cloud Score+ (lebih akurat daripada QA60 untuk awan tipis tropis); kalikan band SR dengan `0.0001`. |
| **Deteksi Banjir Tembus Awan (Radar)** | `COPERNICUS/S1_GRD` (`IW`, polarisasi `VV`/`VH`) | `10 m` | Bandingkan komposit *Before Flood* vs *During Flood* + filter speckle (`focal_median`) + mask lereng curam (bayangan radar). |
| **Curah Hujan Harian/Tahunan** | `UCSB-CHG/CHIRPS/DAILY` atau `NASA/GPM_L3/IMERG_V07` | `~5.5 km` / `~11 km` | Sangat cepat untuk rekap curah hujan tahunan, bulanan, dan kejadian hujan ekstrem per sub-DAS. |
| **DEM Bebas Kanopi & Bangunan** | `projects/sat-io/open-datasets/FABDEM` | `30 m` | Unggul untuk analisis banjir dibanding SRTM biasa. |
| **Tutupan Lahan 10m Real-Time** | `GOOGLE/DYNAMICWORLD/V1` | `10 m` | 9 kelas probabilistik near-real-time (bisa ambil `mode` tahunan). |
| **Tutupan Lahan Tahunan Esri** | `projects/sat-io/open-datasets/landcover/ESRI_Global-LULC_10m_TS` | `10 m` | 9 kelas standar Esri (2017–terbaru). |
| **Tutupan Lahan Indonesia Time-Series** | `projects/mapbiomas-public/assets/indonesia/lulc/collection3/mapbiomas_indonesia_collection3_integration_v1` *(cek koleksi terbaru)* | `30 m` | Sangat ideal untuk analisis perubahan tutupan lahan multi-dekade di Indonesia. |
| **Permukaan Air Historis** | `JRC/GSW1_4/GlobalSurfaceWater` | `30 m` | Band `occurrence` & `seasonality` bagus untuk membedakan badan air permanen vs genangan musiman. |

---

## 3. Indeks Spektral Baku (Sentinel-2 SR)

- **NDVI (Vegetasi):** `(B8 - B4) / (B8 + B4)` — deteksi kerapatan vegetasi/hutan.
- **MNDWI (Badan Air & Genangan):** `(B3 - B11) / (B3 + B11)` — lebih bersih memisahkan air dari bayangan bangunan dibanding NDWI biasa.
- **NDBI (Lahan Terbangun):** `(B11 - B8) / (B11 + B8)` — deteksi ekspansi permukiman/industri.

---

## 4. 5 Aturan Emas Export GEE (Wajib Dipatuhi)

1. **Kunci CRS UTM & `scale` Sejak Export:** Selalu set `crs='EPSG:327xx'` (sama dengan proyek QGIS) dan `scale=10` (atau `30`) saat export GeoTIFF agar tidak perlu reproject ulang di QGIS.
2. **Clip ke `AOI + Buffer`:** Jangan pernah export tanpa `.clip(aoi.buffer(2000))` — menghemat kuota, waktu, dan ukuran file.
3. **Skala Nilai & Tipe Data Bersih:**
   - Band reflektan Sentinel-2 SR dikali `0.0001` (`Float32`) atau tetap `UInt16` (catat eksplisit).
   - Indeks spektral (`NDVI`, `MNDWI`) disimpan `Float32`.
   - Raster klasifikasi (tutupan lahan, masker banjir `0/1`) disimpan `UInt8` / `Int16`.
4. **Set `NoData` Eksplisit:** Gunakan `-9999` untuk raster kontinu (`Float32`) atau `0`/`255` untuk kategorikal.
5. **Catat Metadata ke `05_Models_Scripts/ANALYSIS_LOG.md`:** Wajib tulis Asset/Collection ID, rentang tanggal (`start_date` – `end_date`), metode cloud masking, `scale`, dan CRS export (berguna langsung untuk bab Metodologi AMDAL/Jurnal).

---

## 5. Prasyarat & Lingkungan Python GEE Lokal

- **Virtual Environment:** `~/.local/share/gee_env` (dibuat dengan `--system-site-packages`, berisi `earthengine-api`, `requests`, serta akses `osgeo.gdal` sistem).
- **Cloud Project ID:** Gunakan Project ID Google Cloud yang terdaftar di Earth Engine (`ee.Initialize(project='<YOUR_GEE_PROJECT_ID>')`). Simpan Project ID lokal mesin di file `AGENTS.md` workspace atau environment variable agar tidak masuk ke repositori publik.
- **Autentikasi (1 kali atau saat token kadaluarsa):** Jalankan `~/.local/share/gee_env/bin/earthengine authenticate --auth_mode=localhost` (atau `--auth_mode=notebook` jika browser tidak auto-redirect). Token tersimpan di `~/.config/earthengine/credentials`.
