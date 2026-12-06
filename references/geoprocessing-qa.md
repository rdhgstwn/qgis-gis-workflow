# Guardrail Geoprocessing, QA Raster/DEM & Template Audit Log

Dokumen ini merangkum jebakan teknis paling umum di QGIS + GeoPackage beserta prosedur verifikasi dan pencatatan audit.

---

## 1. Guardrail Geoprocessing Vektor

### A. Jebakan `fid` GeoPackage Saat Overlay
- GeoPackage menyimpan primary key integer unik pada kolom `fid`.
- Saat menjalankan `Intersect`, `Union`, atau `Merge` pada layer dari `.gpkg`, kolom `fid` input yang terbawa sering memicu error **`UNIQUE constraint failed: <layer>.fid`** atau membuat kolom duplikat `fid_2`.
- **Solusi wajib:** Hapus/kecualikan `fid` melalui `native:refactorfields` (atau opsi `FIELDS_TO_KEEP` pada tool overlay) sebelum menulis output ke `.gpkg`.

### B. Perbaikan Geometri & Verifikasi Topologi
1. Jalankan `native:fixgeometries` pada semua data vektor mentah (terutama RBI, OSM, RTRW, shapefile instansi).
2. Verifikasi dengan `qgis:checkvalidity` (metode `GEOS`):
   - Output **`Invalid output` wajib `0` fitur**.
   - Jika masih ada fitur invalid, inspeksi fitur tersebut (biasanya *ring self-intersection*, koordinat `NaN`, atau poligon 2 vertex), perbaiki, lalu validasi ulang.
3. **Multipart vs Singlepart:** Jika analisis membutuhkan penghitungan atau identifikasi per poligon terpisah (mis. luasan blok permukiman atau deteksi sliver), jalankan `native:multiparttosingleparts`.

### C. Wajib Hitung Ulang `luas_ha` & Cek Neraca Luas (*Mass-Balance Check*)
- Kolom `Luas_Ha` bawaan dari data asal **tidak pernah berubah otomatis** setelah `Clip`, `Intersect`, `Difference`, atau `Dissolve`.
- Setelah setiap operasi yang mengubah bentuk geometri poligon:
  1. Hitung ulang: `luas_m2 = $area` dan `luas_ha = $area / 10000` (wajib pada CRS UTM bersatuan meter).
  2. Bandingkan **Total Luas Sebelum vs Sesudah**:
     - Pada `Dissolve`: `abs(total_sesudah - total_sebelum) / total_sebelum < 0.001` (selisih < 0.1%).
     - Pada `Clip`: `total_sesudah <= total_AOI` (selisih nol jika cakupan input menutupi penuh AOI).
     - Pada `Intersect` (2 poligon penuh bertampalan): `total_sesudah` harus mendekati luas irisan kedua poligon.
  3. Jika terjadi penyusutan atau pembengkakan luas yang tidak wajar (sering akibat *overlapping polygons* di layer input!), berhenti dan audit dulu sebelum lanjut.

### D. Penanganan *Sliver Polygons* (Poligon Remah)
- Overlay dua sumber batas berbeda (mis. Tutupan Lahan KLHK vs Pola Ruang RTRW) hampir pasti menghasilkan poligon remah super sempit (mis. `< 0.01 Ha` atau `< 0.001 Ha`).
- **Prosedur:**
  1. Hitung jumlah dan total luas fitur di bawah ambang batas (mis. `luas_ha < 0.01` untuk skala 1:25.000, atau `< 0.001` untuk skala 1:5.000).
  2. Laporkan temuan ke pengguna beserta proporsinya terhadap total luas studi.
  3. Hanya bersihkan dengan `qgis:eliminateselectedpolygons` (mode *Largest common boundary*) **setelah disetujui pengguna** (jangan menghapus sliver secara diam-diam pada kajian hukum/tata ruang yang mewajibkan transparansi penuh).

### E. Kebiasaan Anti-Error Saat Eksekusi
- **Selalu `clear_selection`** sebelum geoprocessing agar tidak memproses sebagian fitur saja.
- **Gunakan Temporary Layer** saat uji coba parameter; simpan ke `working.gpkg` / `output.gpkg` hanya setelah tervalidasi.
- **Hati-hati dengan Spatial Index:** Setelah menyimpan layer vektor besar ke `.gpkg`, pastikan spatial index aktif (`native:createspatialindex`) agar overlay dan render jauh lebih cepat.

---

## 2. Guardrail Raster & DEM

Sebelum menjalankan `Raster Calculator`, `Zonal Statistics`, atau overlay multi-raster:

1. **CRS & Ukuran Piksel Identik:** Semua raster analisis wajib berada di CRS UTM yang sama dengan ukuran piksel seragam (mis. `10 m` atau `30 m`).
2. **Grid Alignment (*Snap Raster*):** Gunakan `gdal:warpreproject` dengan target extent & resolusi yang sama (atau tool *Align Rasters*) agar pusat piksel seluruh layer sejajar 100% — mencegah pergeseran setengah piksel saat kalkulasi.
3. **Metode Resampling Wajib Sesuai Tipe Data:**
   - **Data Kategorikal / Diskrit** (tutupan lahan, kelas lereng, kelas tanah, kode DAS): **WAJIB `Nearest Neighbour`** (mencegah munculnya nilai kelas palsu pecahan seperti `2.4`).
   - **Data Kontinu** (DEM/elevasi, curah hujan, NDVI, suhu): **Gunakan `Bilinear` atau `Cubic`** (mencegah efek tangga/*staircasing* pada turunan lereng dan arah aliran).
4. **Seragamkan `NoData`:** Tetapkan nilai `NoData` eksplisit yang tidak bentrok dengan nilai valid (mis. `-9999` untuk `Float32`, `0` atau `255` untuk `Byte` kategorikal) agar statistik zonal tidak terdistorsi.
5. **Kompresi GeoTIFF:** Saat menyimpan raster permanen ke disk, gunakan kompresi lossless `DEFLATE` atau `LZW` (`COMPRESS=DEFLATE`, `TILED=YES`) agar ukuran file hemat dan cepat dibuka di QGIS.

---

## 3. Standar Ekspor Tabel Excel (`.xlsx`) & CSV di `03_Output/`

Agar tabel siap ditempel ke laporan/jurnal, akurat 100% terhadap atribut QGIS, aman dibuka di Excel Regional Indonesia maupun Inggris, dan tidak terlihat seperti "template AI":

- **Hitam-putih polos (tanpa warna fill):** Dilarang memberi warna latar (*fill*) pada header, baris zebra (*alternating row shading*), maupun baris total.
- **Tipografi sederhana:** Teks seluruh sel berwarna hitam (`#000000`), font standar (Calibri/Arial `10–11 pt`), **header bold hitam**, dan baris `TOTAL` bold hitam.
- **Garis tabel penuh (*full grid border*):** Seluruh sel (header, data, dan total) memakai border tipis hitam (`thin`, `#000000`) di keempat sisi, tanpa dekorasi/autofilter tambahan.
- **Presisi penuh di sel, rapi di tampilan (*Full Precision + Display Format*):**
  - **Dilarang membulatkan angka mentah (`round(..., 2)`)** sebelum dimasukkan ke sel Excel/CSV — simpan nilai *floating point* penuh langsung dari geometri/atribut QGIS agar jika sel diklik (Formula Bar) atau di-*Increase Decimal* tetap menampilkan angka penuh dan total `SUM` 100% identik dengan QGIS (nol selisih pembulatan `99,99%` atau beda `0,04 Ha`).
  - Atur **Display Number Format** Excel ke `#,##0.00` (koordinat WGS84 `0.000000`) — kode format ini otomatis menyesuaikan Regional Settings komputer pembuka (tampil koma desimal `1.483,21` di Excel Indonesia dan titik desimal `1,483.21` di Excel Inggris tanpa error).
  - **Dilarang menaruh teks satuan (`"Ha"`, `"%"`) di dalam sel angka** — letakkan satuan di judul kolom header (`Luas (Ha)`, `Persentase (%)`).
  - Gunakan rumus dinamis Excel untuk baris `TOTAL` (`=SUM(...)`) dan persentase (`=D2/SUMIF(...)*100` serta `=D2/$D$<total>*100`).
- **Pemisahan Tabel Rekap vs Tabel Atribut Lengkap (`03_Output/attribute_tables/`):**
  - Simpan tabel agregasi/ringkasan siap laporan di `03_Output/` (`rekap_*.csv`/`.xlsx` dan workbook master).
  - Simpan ekspor **tabel atribut lengkap per fitur** (*feature-level*) dari layer kerja/output bersih di **`03_Output/attribute_tables/`** (`attr_<nama_layer>.csv` & `.xlsx`) sebagai bukti audit & bahan *Pivot Table* klien/reviewer.
  - Wajib sertakan kolom **`fid`** (untuk pelacakan 1-to-1 kembali ke objek di QGIS) dan **tanpa kolom geometri WKT**; pastikan nilai metrik (`luas_ha`, `luas_m2`, koordinat) di GeoPackage disimpan full-float sehingga **Atribut QGIS == `attr_*.xlsx` == `rekap_*.xlsx`** identik 100%.
  - **Ambang batas ukuran `.xlsx`:** Untuk layer `≤ 25.000` baris, ekspor `.csv` + `.xlsx` polos hitam-putih penuh; untuk layer `> 25.000` baris, ekspor `.csv` saja (atau `.xlsx` tanpa border per-sel) agar tetap ringan dan cepat dibuka.
  - **Hindari bug ekspansi `$` pada bash:** Saat menjalankan skrip Python yang menulis formula Excel ber-`$`, selalu simpan sebagai file `.py` atau gunakan *single-quoted heredoc* (`<< 'PYEOF'`), bukan `python3 -c "..."`, lalu verifikasi hasilnya dengan [audit_excel_outputs.py](../scripts/audit_excel_outputs.py).

---

## 3B. Audit Lineage & Metadata Data Mentah (Wajib Sebelum Analisis / Revisi Jurnal)

Saat menerima data warisan dari pihak lain (tanpa dokumentasi proses yang lengkap), audit bukti teknisnya terlebih dahulu:
1. **Lacak Riwayat ArcGIS (`.shp.xml` / `metadata.xml`):** Buka file `.shp.xml` pendamping shapefile atau `metadata.xml` pada raster ArcInfo Grid — tag `<Process>` menyimpan *geoprocessing history* asli (nama tile DEM, sumber RBI/RTRW, tanggal proses, metode proyeksi).
2. **Validasi Isi Raster dengan `gdalinfo -stats`:** Pastikan raster DEM/slope tidak kosong (0 piksel valid / 100% `NoData`), cek `Pixel Size`, tipe bit (`Int16`/`Float32`), serta rentang min–maks yang masuk akal.
3. **Verifikasi Satuan Slope (`%` vs `°`):** Jika menerima layer poligon kemiringan lereng jadi tanpa keterangan satuan, uji silang distribusinya terhadap `gdaldem slope` (persen `-p` vs derajat) agar tidak salah melaporkan `%` padahal hasil asli berasal dari default `DEGREE`.
4. **Bedakan *Acquisition Date* vs *Processing Date* Citra Satelit:** Pada produk Landsat Collection 2 (`LC09_L2SP_PPPRRR_YYYYMMDD_YYYYMMDD_02_T1`), tanggal pertama adalah **tanggal akuisisi satelit** sedangkan tanggal kedua adalah **tanggal pemrosesan USGS** — selalu verifikasi lewat katalog GEE/USGS sebelum menulis tabel sumber data.
5. **Inspeksi Cepat GeoPackage:** Gunakan [inspect_gpkg.py](../scripts/inspect_gpkg.py) untuk mengecek daftar layer, EPSG, jumlah fitur, kolom, dan neraca `luas_ha` tanpa perlu membuka GUI.

---

## 4. Template Audit Trail (`05_Models_Scripts/ANALYSIS_LOG.md`)

Buat atau perbarui file `05_Models_Scripts/ANALYSIS_LOG.md` di setiap proyek GIS dengan struktur ringkas berikut:

```markdown
# Analysis Log — <Nama Proyek>

- **Tanggal Mulai:** YYYY-MM-DD
- **Tujuan Output:** <AMDAL / RTRW / Riset / WebGIS / ...>
- **CRS Kerja:** `EPSG:327xx` (WGS 84 / UTM Zone xxS)
- **Proyek Rujukan (jika lanjutan):** `<path/nama proyek sebelumnya atau ->`

## 1. Inventaris Data Mentah (`01_Raw_Data/`)
| File / Sumber | Tipe | CRS Asal | Tahun | Catatan |
|---|---|---|---|---|
| `...` | Vektor / Raster | `EPSG:...` | 2024 | ... |

## 2. Riwayat Proses & Parameter
### [YYYY-MM-DD] Tahap <Nama Tahap>
- **Alat / Skrip:** `native:reprojectlayer` / `grass:r.watershed` / `05_Models_Scripts/...`
- **Input:** `...`
- **Parameter Penting:** `TARGET_CRS=EPSG:32748`, `threshold=...`
- **Output:** `02_Working_Data/working.gpkg|layername=...`
- **Hasil QA:**
  - `Check validity`: `0` fitur invalid
  - Jumlah fitur: `...`
  - Neraca luas: sebelum `... Ha` → sesudah `... Ha` (selisih `...%`)
  - Sliver (`< 0.01 Ha`): `...` fitur (`... Ha`), tindakan: `<dipertahankan / dieliminasi>`
  - Visual QA: Terverifikasi via `render_map`

## 3. Output Final (`03_Output/` & `04_Layout/`)
- `03_Output/output.gpkg` — ...
- `04_Layout/...` — ...
```
