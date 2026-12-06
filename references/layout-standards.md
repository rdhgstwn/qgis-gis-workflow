# 4 Preset Standar Print Layout Kartografi (`04_Layout/`)

Selalu simpan template layout (`.qpt`) dan hasil ekspor akhir di `04_Layout/`. Setelah mengekspor layout (`export_layout`), **wajib baca/inspeksi gambar hasilnya** untuk memastikan tidak ada teks terpotong, legenda meluap, atau angka skala tidak wajar.

---

## Aturan Umum Semua Layout

1. **Skala Kartografi Bulat:** Jangan pernah membiarkan skala angka acak seperti `1 : 37.419`. Bulatkan ke standar kartografi: `1:5.000`, `1:10.000`, `1:25.000`, `1:50.000`, `1:100.000`, `1:125.000`, `1:250.000`.
2. **Ekspor Dual-Language Wajib (Default: 2 Versi `_ID` & `_EN` Sekaligus):**
   Setiap pembuatan & ekspor Print Layout di `04_Layout/` secara default **wajib menghasilkan 2 versi lengkap** yang identik komposisinya (kecuali pengguna meminta satu bahasa saja):
   - **Versi Bahasa Indonesia (`_ID`):** `<Nama_Peta>_ID.png`, `<Nama_Peta>_ID.pdf`, `<nama>_ID.qpt` — menggunakan Map Theme `*_ID` & Named Style `*_id`.
   - **Versi English (`_EN`):** `<Nama_Peta>_EN.png`, `<Nama_Peta>_EN.pdf`, `<nama>_EN.qpt` — menggunakan Map Theme `*_EN` & Named Style `*_en`.
   - Gunakan **Multiple Named Styles** (`layer.styleManager()`) yang dikunci ke masing-masing **Map Theme** (`*_ID` dan `*_EN`) agar kedua layout dapat dibuka bersamaan di satu file `.qgz` tanpa saling menimpa label maupun legenda. Dilarang mencampur bahasa di dalam satu peta; ikuti kamus istilah & format angka baku berikut:

   | Elemen Layout | Bahasa Indonesia (ID) | English (EN) |
   |---|---|---|
   | Judul Legenda | `Legenda` | `Legend` |
   | Skala | `Skala 1:125.000` | `Scale 1:125,000` |
   | Sistem Proyeksi | `Proyeksi: WGS 84 / UTM Zona 48S (EPSG:32748)` | `Projection: WGS 84 / UTM Zone 48S (EPSG:32748)` |
   | Sumber Data | `Sumber: ...` | `Sources: ...` |
   | Inset DAS | `DAS <Nama>` | `<Nama> Watershed` |
   | Batas Administrasi | `Batas Kecamatan` / `Batas Desa` | `District Boundaries` / `Village Boundaries` |
   | Hidrologi | `Sungai Utama` / `Anak Sungai` | `Main River` / `Tributaries` |
   | Titik Pengamatan | `Lokasi Pengamatan` (`Lokasi 1`) | `Field Observation Points` (`POI 1`) |
   | Segmen / Sektor | `Segmen 1` / `Sektor 1` | `Segment 1` / `Sector 1` |
   | Format Angka & Satuan Luas | Ribuan `.`, desimal `,`, satuan `Ha` (`1.483,2 Ha`) | Ribuan `,`, desimal `.`, satuan `ha` (`1,483.2 ha`) |

3. **Legenda Bersih:**
   - Aktifkan *Only show items inside linked map* (atau pilih item eksplisit) agar kelas yang tidak muncul tidak memenuhi legenda.
   - Hapus nama teknis/underscore mentah (gunakan `legend/title-label`, bukan nama file mentah seperti `titik_lokasi_utm48s`).
   - Kunci pojok legenda dengan `ReferencePoint` (mis. `LowerRight`) agar kotak legenda tidak pernah meleset keluar bingkai saat `adjustBoxSize()`.
4. **Kebersihan Peta Inset & Keseimbangan Sudut (*Visual Balance*):**
   - **Larangan kotak label menutupi poligon inset:** Label judul inset (`DAS ...` / `... Watershed`) **dilarang** memakai kotak background opak/semi-opak yang menutupi bentuk poligon inset; letakkan label transparan (`setBackgroundEnabled(False)`) di ruang kosong dalam inset (atau header strip khusus di luar batas poligon) dan beri margin extent inset ≥ 20–25%.
   - **Matikan label tematik di dalam inset** (gunakan layer poligon polos/Map Theme khusus inset) agar label kecil tidak bertumpuk di dalam kotak inset.
   - **Sebar elemen di sudut kosong secara seimbang:** Jangan menumpuk inset + kompas berdempetan di satu sudut jika sudut lain (mis. kanan atas) kosong lega.
5. **Tata Letak Grid Koordinat Simetris & Anti-Mepet Sudut (*Balanced Grid Spacing*):**
   - **Jumlah grid fleksibel sesuai ukuran kertas & proporsi (SOP Kartografi Industri):** Jangan mematok kaku satu pola — sesuaikan kepadatan grid (`3×4`, `4×4`, `4×5`, `5×5`, `6×6`, dst.) dengan ukuran kertas (2-kolom jurnal, A4, A3, A1) dan rasio bingkai peta agar spasi antar-tick merata, mudah dibaca, dan tidak terlalu rapat maupun terlalu renggang.
   - **Wajib *Corner Clearance* (8–12% margin sudut):** Selaraskan titik pusat extent peta (`cx, cy`) dan/atau `offset X/Y` grid terhadap kelipatan interval bulat standar industri (DMS: `1'`, `2'`, `3'`, `5'`, `10'`, `15'`; UTM: `500 m`, `1.000 m`, `2.000 m`, `5.000 m`, `10.000 m`) sehingga tick pertama dan terakhir **tidak pernah jatuh mepet pojok, terlalu ke atas, atau terlalu ke bawah** — jarak margin tepi awal dan akhir harus seimbang.
   - **Wajib *Full-Bleed Raster Coverage*:** Pastikan raster latar (DEM/Hillshade/Citra Satelit) memiliki cakupan minimal **10–15% lebih lebar** dari bingkai peta layout di keempat sisi sehingga **tidak pernah muncul pita putih/kosong (*raster cutoff*)** di tepi bingkai peta.
   - **Verifikasi Visual QA Tepi & Sudut:** Saat memeriksa PNG hasil ekspor, cek khusus keempat tepi dalam dan sudut bingkai peta (bebas pita putih, bebas label grid mepet pojok).
6. **Hierarki Visual, Map Theme & Catatan QGIS 4 (PyQt6):**
   - Area studi menjadi titik fokus utama; kunci item peta layout ke **Map Theme** (`Follow map theme`) agar perubahan di kanvas tidak merusak layout yang sudah jadi.
   - Pada skrip PyQGIS 4: gunakan `QgsLayoutItem.ReferencePoint.LowerRight` saat memosisikan Legenda/Scalebar, `scalebar.update()` (bukan `adjustBoxSize()`), `QgsLayoutItemMapGrid.AnnotationFormat.DegreeMinute` (bukan `DegreeMinuteSuffix`), dan `QFont(family, int_size)` + `textFormat.setSize(float_size)`.

---

## Preset 1 — SOP AMDAL / KLHS / RTRW (Resmi & Instansi Pemerintah)

Mengacu pada kaidah kartografi BIG, Permen ATR/BPN No. 14/2021, dan standar dokumen lingkungan/tata ruang Indonesia.

- **Ukuran & Resolusi:** **A3 Landscape** (`420 × 297 mm`, utama) atau **A4 Landscape** (`297 × 210 mm`), **300 DPI** (PDF + PNG).
- **Struktur Komposisi:**
  - **Kiri (~72% lebar):** Peta Utama dengan bingkai garis ganda + **Grid Koordinat** (UTM meter dan/atau DMS di keempat sisi; teks vertikal di sisi kiri & kanan agar hemat ruang).
  - **Kanan (~28% lebar):** Panel Informasi Vertikal bersekat rapi dari atas ke bawah:
    1. **Header & Judul Peta:** Logo instansi/pemrakarsa + judul formal huruf kapital (`PETA TUTUPAN LAHAN KORIDOR SUNGAI CITARUM ...`) + nama wilayah & tahun.
    2. **Orientasi & Skala:** Arah Utara formal + Skala Angka (`Skala 1 : 25.000`) + Skala Batang (*Scalebar* bersatuan meter/km, maksimal 4–5 segmen).
    3. **Legenda Terkelompok:** Dikelompokkan jelas: *Unsur Utama / Tematik*, *Unsur Dasar (Hidrologi, Transportasi)*, *Batas Administrasi*.
    4. **Peta Inset / Diagram Lokasi:** Posisi wilayah studi dalam lingkup Kabupaten/Provinsi dengan kotak penanda merah (`Overview`).
    5. **Informasi Teknis & Sumber Data:** Sistem Proyeksi (`UTM Zona 48S`), Datum (`WGS 84`), daftar sumber data + tahun (RBI BIG, KLHK, RTRW, Survei Lapangan), serta kotak pembuat/pengesahan (bila diminta).

---

## Preset 2 — Riset / Jurnal Ilmiah (Scopus / Sinta / Skripsi / Tesis)

Mengutamakan kejelasan ilmiah, kepadatan informasi tinggi, dan keterbacaan saat dicetak di kolom jurnal.

- **Ukuran & Resolusi:** Lebar 2-kolom jurnal (**170–190 mm** atau A4), **300–600 DPI** (TIFF/PNG lossless atau PDF vektor).
- **Ciri Khas:**
  - **Tanpa judul besar di dalam bingkai peta** (judul diletakkan di *Figure caption* pada naskah dokumen).
  - Mendukung **Multi-Panel Figure** (`(a) Tutupan Lahan`, `(b) Pola Ruang RTRW`, `(c) Kesesuaian Ruang`) dengan skala & extent identik dan 1 scalebar/arah utara bersama agar hemat ruang.
  - **Tipografi Bersih:** Font sans-serif (`Arial`, `Helvetica`, `Liberation Sans`), ukuran `7–9 pt` (konsisten antar panel).
  - **Grid Minimalis:** Tick marks + label koordinat derajat desimal/DMS hanya di sisi kiri dan bawah (atau keempat sisi tanpa garis jaring yang mengotori peta).
  - **Aksesibilitas:** Gunakan palet *colorblind-safe* (`Viridis`, `Cividis`, `ColorBrewer`) untuk peta gradasi/kontinu.

---

## Preset 3 — Presentasi / Eksekutif / Laporan Manajemen

Dirancang agar pengambil keputusan menangkap pesan utama dalam 5 detik saat paparan.

- **Ukuran & Resolusi:** **16:9 Widescreen** (`297 × 167 mm` @ 300 DPI atau `1920 × 1080 px` / `3840 × 2160 px` PNG).
- **Ciri Khas:**
  - Judul & subjudul langsung menyampaikan temuan utama (mis. *"Kesesuaian Ruang Koridor Citarum — 18,4% Area Terindikasi Menyimpang"*).
  - Basemap sangat tenang (desaturated/light) agar warna tematik dan sorotan lokasi kritis langsung menonjol.
  - **Panel Ringkasan Angka (KPI Card / Tabel Mini)** langsung di samping peta: total luas (`Ha`), 3 kelas terbesar (`%`), dan daftar lokasi prioritas.
  - Legenda horizontal/ringkas tanpa bingkai berlapis yang berat.

---

## Preset 4 — Peta Kerja Lapangan / Survei (*Field Map* / GeoPDF)

Dirancang untuk dibawa ke lapangan (cetak lipat maupun dibuka di HP lewat **Avenza Maps** / QField).

- **Ukuran & Format:** **A3/A4** diekspor sebagai **Geospatial PDF (GeoPDF)** (aktifkan opsi *Create Geospatial PDF* saat ekspor) agar GPS HP dapat menampilkan posisi langsung di atas peta.
- **Ciri Khas:**
  - Basemap **Citra Satelit resolusi tinggi** (Google Satellite / Esri World Imagery) agar jalan setapak, jembatan, dan atap bangunan dikenali di lapangan.
  - Layer poligon studi menggunakan **outline tegas (tebal `0.6–0.9 mm`) dengan fill sangat transparan (`15–25%`)** agar citra di bawahnya tetap terlihat jelas.
  - Titik survei diberi **nomor urut besar ber-buffer kontras** + **tabel daftar koordinat (`nama`, `lat_wgs84`, `lon_wgs84`)** di sisi/bawah peta untuk navigasi cepat di lapangan.

---

## Catatan Teknis Otomatisasi Print Layout di QGIS 4 / PyQt6

- **Grid DMS:** Gunakan `QgsLayoutItemMapGrid.AnnotationFormat.DegreeMinute` (bukan `DegreeMinuteSuffix`).
- **Ukuran Font Desimal:** Konstruktor `QFont(family, size)` di PyQt6 menolak `float`; isi ukuran `int` terlebih dahulu lalu panggil `textFormat.setSize(float_size)`.
- **Label Legenda Tanpa Mengubah Nama Layer:** Jangan panggil `node.setName(...)` pada `QgsLayerTreeLayer` (karena ikut mengubah nama layer proyek); gunakan `node.setCustomProperty("legend/title-label", "...")`.
- **Urutan Penempatan Legenda & Scalebar:** Tambahkan `QgsLayoutItemLegend` ke layout dan atur `ReferencePoint` sebelum memanggil `adjustBoxSize()`; pada `QgsLayoutItemScaleBar`, panggil `update()`.
