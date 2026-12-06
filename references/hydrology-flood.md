# SOP Analisis Hidrologi, DAS & Pemetaan Banjir

Di QGIS 4 (dengan provider **GRASS** dan **GDAL** aktif native), utamakan algoritma GRASS (`grass:r.*`) yang stabil dan akurat untuk DEM resolusi menengah–tinggi. *(Jika WhiteboxTools terpasang, alat `BreachDepressionsLeastCost` dan `ElevationAboveStream` sangat direkomendasikan untuk dataran aluvial datar.)*

---

## 1. Persiapan DEM (Tahap Kritis Anti-DAS Putus)

### A. Pemilihan Sumber DEM Indonesia
| Sumber DEM | Resolusi | Kapan Dipakai |
|---|---|---|
| **DEMNAS (BIG)** | ~8.3 m | Pilihan utama studi sub-DAS, kabupaten, dan analisis lereng lokal |
| **FABDEM** (tersedia di GEE) | 30 m | Terbaik untuk **pemodelan banjir skala DAS** karena kanopi hutan & bangunan sudah dibersihkan |
| **SRTM / Copernicus GLO-30** | 30 m | Alternatif cepat skala regional (waspada bias elevasi di area hutan lebat & padat bangunan) |
| **LiDAR / DTM Drone** | < 1–2 m | Skala sangat detail (sempadan sungai, drainase perkotaan, desain teknis tanggul) |

### B. 4 Aturan Wajib Pra-Pemrosesan DEM
1. **Buffer AOI 2–5 km:** Potong DEM minimal 2–5 km **lebih lebar** dari batas wilayah studi agar alur hulu dan batas DAS tepi tidak terpotong artifisial.
2. **Reproject ke UTM (meter) dengan `Bilinear` / `Cubic`:** Jalankan `gdal:warpreproject` dengan resampling **`bilinear`** atau **`cubic`** (dilarang `near` — memicu efek tangga/*staircasing* yang merusak arah aliran).
3. **Cek Nilai `NoData` & Void:** Pastikan tidak ada piksel kosong/anomali ekstrem di tengah area studi (`gdal:fillnodata` bila perlu).
4. **Hydrological Conditioning:**
   - Di **GRASS**: `grass:r.watershed` memakai pencarian jalur *least-cost* (A*) sehingga tangguh melewati depresi kecil tanpa merusak elevasi secara berlebihan.
   - Jika daerah studi sangat datar (dataran banjir aluvial seperti Majalaya/Cekungan Bandung) dan alur sungai menyimpang dari sungai nyata, lakukan *stream burning* halus memakai jaringan sungai RBI/BIG yang sudah terverifikasi sebelum deliniasi.

---

## 2. Alur Deliniasi Sungai, Sub-DAS & Outlet

1. **Jalankan `grass:r.watershed`:**
   - Input: `elevation` (DEM UTM bersih).
   - Parameter kunci: `threshold` (jumlah minimum piksel akumulasi aliran untuk membentuk hulu sungai — mis. untuk DEMNAS 8.3 m, coba `threshold = 1500`–`5000` piksel ≈ 10–35 Ha, lalu kalibrasi dengan sungai RBI).
   - Output utama: `accumulation` (Flow Accumulation), `drainage` (Flow Direction), `stream` (Raster Sungai), `basin` (Sub-DAS).
2. **Aturan Wajib *Snap Pour Point* Sebelum Deliniasi DAS Outlet:**
   - Jangan langsung memasukkan koordinat mentah titik pengamatan (mis. stasiun AWLR atau `lokasi_1`–`lokasi_8`) ke `grass:r.water.outlet`.
   - **Snap titik ke piksel dengan nilai `Flow Accumulation` tertinggi** dalam radius pencarian (mis. 50–150 m) sepanjang alur sungai target. Meleset 1 piksel saja dari sel sungai utama akan menghasilkan poligon DAS mikro yang salah total.
3. **Ekstraksi Vektor & Orde Sungai:**
   - Konversi batas DAS (`grass:r.to.vect` tipe `area` → `native:fixgeometries` → hitung `luas_ha` & `luas_km2`).
   - Hitung orde sungai Strahler (via `grass:r.stream.order` jika tersedia atau analisis topologi segmen sungai).
4. **QA Visual Wajib:**
   - Overlay sungai ekstraksi DEM dengan **Sungai RBI/BIG dan Citra Satelit** lewat `render_map`. Pastikan percabangan utama, hulu, dan batas DAS menutup area secara logis.

---

## 3. Pemetaan Banjir — 3 Level Kedalaman Analisis

Bedakan secara eksplisit dalam laporan & legenda antara **kerawanan relatif** dan **kedalaman genangan fisik**:

### Level 1 — Kerawanan Banjir Multi-Kriteria (*Weighted Overlay / AHP / Scoring*)
- **Cocok untuk:** RTRW, KLHS, AMDAL, identifikasi zona prioritas cepat.
- **Prasyarat Wajib:** Semua raster parameter harus **100% sejajar (*aligned*)**, CRS UTM sama, resolusi piksel sama, dan `NoData` sama.
- **Parameter Umum:**
  1. Kemiringan Lereng (*Slope*, derajat/persen — dari `gdal:slope`)
  2. Elevasi / Bentuk Lahan (dari DEM)
  3. Jarak dari Sungai (*Proximity / Buffer*)
  4. Curah Hujan Tahunan / Maksimum Harian (stasiun BMKG / CHIRPS GEE)
  5. Tutupan Lahan (koefisien limpasan permukaan)
  6. Jenis Tanah / Infiltrasi / Geologi
- **Output:** 3–5 kelas kerawanan (*Sangat Rendah → Sangat Tinggi*) dengan bobot terdokumentasi jelas di `05_Models_Scripts/ANALYSIS_LOG.md`.
- **Palet Rekomendasi:** `#2B83BA` (Sangat Rendah), `#ABDDA4` (Rendah), `#FFFFBF` (Sedang), `#FDAE61` (Tinggi), `#D7191C` (Sangat Tinggi).

### Level 2 — Potensi Genangan Topografis: HAND & TWI
- **Cocok untuk:** Pemetaan genangan cepat yang jauh lebih realistis daripada buffer sungai seragam (tanpa perlu data hidraulik penuh).
- **HAND (*Height Above Nearest Drainage*):** Menghitung tinggi relatif setiap piksel di atas elevasi sungai terdekat yang mengalirkannya.
  - Skenario simulasi cepat: `HAND <= 1 m` (genangan dangkal/sering), `<= 2 m`, `<= 3 m`, `<= 5 m`.
  - Dapat dihitung di QGIS (WhiteboxTools `ElevationAboveStream` / GRASS `r.stream.distance`) atau diambil/dihitung di GEE (MERIT Hydro / FABDEM).
- **TWI (*Topographic Wetness Index*):** $\text{TWI} = \ln\left(\frac{a}{\tan\beta}\right)$ untuk mendeteksi cekungan lokal rawan genangan air hujan.

### Level 3 — Pemodelan Hidrologi-Hidraulik Kuantitatif (Debit & Kedalaman/Kecepatan)
- **Cocok untuk:** Perencanaan teknis tanggul, jembatan, sempadan ketat, dan kajian banjir rancangan (kala ulang Q2, Q5, Q10, Q25, Q50, Q100).
- **Peran QGIS:**
  - **Pre-processing:** Siapkan DEM/DTM bersih, batas Sub-DAS, panjang sungai utama, slope rata-rata, dan tabel **SCS Curve Number (`CN`)** dari overlay `Tutupan Lahan × Hydrologic Soil Group (HSG)`.
  - **Simulasi:** Jalankan hidrologi di **HEC-HMS** dan hidraulik 1D/2D di **HEC-RAS**.
  - **Post-processing:** Muat raster kedalaman (`Depth.tif`), kecepatan (`Velocity.tif`), atau Mesh `.hdf` ke QGIS untuk overlay dampak (luas permukiman/sawah terdampak per kelas kedalaman) dan Print Layout.

---

## 4. Pembelahan Koridor Sungai Kiri/Kanan & Pita Jarak Multi-Ring

Saat studi koridor sungai memerlukan rekap terpisah antara tepi kiri (*Left Bank*) dan tepi kanan (*Right Bank*) atau per zona jarak dari sungai:

1. **Konvensi Orientasi Hidrologi (*Looking Downstream*):**
   - Gabungkan as sungai utama menjadi satu polyline kontinu (`mergeLines()`) dan pastikan urutan titik mengarah **Hulu → Hilir** (cek elevasi ujung awal > ujung akhir).
   - Menghadap ke hilir: normal kiri `(-dy, dx)` = **Tepi Kiri (*Left Bank*)**; normal kanan `(dy, -dx)` = **Tepi Kanan (*Right Bank*)**. Catat keselarasan terhadap arah kompas peta (mis. Barat/Timur) secara eksplisit di `ANALYSIS_LOG.md`.
2. **Pembelahan 2 *Half-Plane* yang Kokoh:**
   - Perpanjang kedua ujung as sungai mengikuti garis singgung ujung (`~300 m`) cukup jauh (**15–20 km**) hingga pasti keluar dari batas *bounding box* koridor yang sudah diberi margin, dan pastikan segmen perpanjangan tidak memotong balik garis sungai (`isSimple() == True`).
   - Belah poligon *bounding box* dengan `native:splitwithlines` → wajib menghasilkan **tepat 2 poligon valid** (*half-plane* Kiri & Kanan), verifikasi dengan titik probe kiri/kanan pada titik tengah sungai, lalu intersect dengan poligon koridor / segmen / sektor.
   - Verifikasi visual via `render_map` (terutama pada kelokan tajam & kedua ujung hulu/hilir) dan pastikan neraca `Kiri + Kanan == Total Koridor` (selisih `< 0,0001 Ha`).
3. **Zona Pita Jarak Sungai Multi-Ring:**
   - Buat buffer bertingkat (mis. `0–100 m`, `100–200 m`, `200–500 m`, `500–1000 m`) dengan `difference` berurutan (`buf200 - buf100`, dst.).
   - Jika batas poligon koridor melebar melebihi 1.000 m (misalnya di muara anak sungai), tambahkan kelas sisa **`>1000 m`** (`corridor - buf1000`) secara eksplisit agar total neraca luas tetap **100,00%** tanpa hektare tersembunyi.
