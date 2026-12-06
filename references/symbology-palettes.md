# 6 Preset Palet Simbologi Standar & Ekspor Style (`.qml` & `style_tokens.json`)

Gunakan kamus warna di bawah ini agar simbologi konsisten lintas-layer, lintas-sektor, dan identik antara QGIS Desktop dan WebGIS.

## Prinsip Penerapan Simbologi

1. **Prioritas File Resmi Pengguna:** Jika ada file `.qml`/`.xml` resmi instansi di `~/.gemini/config/skills/qgis-gis-workflow/styles/` atau `02_Working_Data/styles/`, terapkan langsung dengan `apply_style_qml`.
2. **Stroke Poligon Bersih:** Untuk layer tutupan lahan/pola ruang yang padat poligon kecil, **hindari stroke hitam tebal**. Gunakan stroke halus semi-transparan (`rgba(30,41,59,55)`, `0.08 mm`) atau `no pen` agar warna kelas terbaca bersih saat zoom out maupun zoom in.
3. **Konsisten Antar-Layer / Antar-Sektor:** Jika satu tema terpecah ke beberapa layer (mis. Sektor 1–4), seluruh layer **wajib memakai kamus warna identik** (jangan pakai color ramp otomatis yang menggeser warna saat jumlah kelas tiap layer berbeda).
4. **Simpan Otomatis Dua Format:**
   - Simpan `.qml` ke `02_Working_Data/styles/<nama_layer>_<preset>.qml` via `save_style_qml`.
   - Jika proyek berlanjut ke WebGIS, simpan juga `03_Output/webgis/style_tokens.json` berisi `{ "preset": "...", "field": "...", "classes": [{ "code": "...", "label": "...", "color": "#..." }] }`.
5. **Map Themes:** Untuk proyek multi-tema (mis. Tutupan Lahan + Pola Ruang + Simpangan), simpan masing-masing tampilan sebagai **Map Theme** (`add_map_theme`) agar bisa diganti dalam 1 klik.
6. **Basemap Tenang:** Saat menumpuk poligon tematik di atas OpenStreetMap/basemap berwarna, redam saturasi basemap (`saturation -40..-50`, `opacity 0.75..0.82`) agar data tematik menjadi fokus utama.

---

## Preset 1 — KLHK / SNI Penutupan Lahan (23 Kelas Standar Indonesia)

Acuan: Klasifikasi Penutupan Lahan KLHK (23 kelas, kode `2001`–`50011`). Cocok untuk AMDAL, KLHS, kehutanan, dan kajian DAS.

| Kode | Kelas Penutupan Lahan | RGB | Hex | Alias Umum di Data Lokal |
|---|---|---|---|---|
| `2001` | Hutan Lahan Kering Primer | `96, 230, 99` | `#60E663` | Hutan Primer, Hutan |
| `2002` | Hutan Lahan Kering Sekunder | `114, 255, 0` | `#72FF00` | Hutan Sekunder |
| `2004` | Hutan Mangrove Primer | `142, 167, 4` | `#8EA704` | Mangrove Primer, Mangrove |
| `20041` | Hutan Mangrove Sekunder | `193, 167, 0` | `#C1A700` | Mangrove Sekunder |
| `2005` | Hutan Rawa Primer | `96, 230, 99` | `#60E663` | Hutan Rawa *(tambah pola garis/titik biru tipis)* |
| `20051` | Hutan Rawa Sekunder | `114, 255, 0` | `#72FF00` | Hutan Rawa Sekunder *(tambah pola biru tipis)* |
| `2006` | Hutan Tanaman | `211, 229, 152` | `#D3E598` | Hutan Tanaman Industri, HTI |
| `2007` | Semak Belukar | `235, 192, 167` | `#EBC0A7` | Belukar, Semak |
| `20071` | Semak Belukar Rawa | `235, 192, 167` | `#EBC0A7` | Belukar Rawa *(tambah pola rawa)* |
| `20091` | Pertanian Lahan Kering | `246, 255, 167` | `#F6FFA7` | Tegal/Ladang, Tegalan, Ladang |
| `20092` | Pertanian Lahan Kering Campur | `237, 245, 0` | `#EDF500` | Kebun Campur, Pertanian Campur |
| `20093` | Sawah | `168, 214, 255` | `#A8D6FF` | Sawah Irigasi, Sawah Tadah Hujan |
| `20094` | Tambak | `122, 244, 244` | `#7AF4F4` | Empang, Perikanan Budidaya |
| `2010` | Perkebunan | `229, 210, 152` | `#E5D298` | Kebun, Sawit, Teh, Karet |
| `2012` | Permukiman / Lahan Terbangun | `104, 104, 104` | `#686868` | Kawasan Permukiman, Pemukiman *(alternatif kartografi kontras: `#E6550D`)* |
| `20121` | Bandara / Pelabuhan | `214, 0, 115` | `#D60073` | Bandara, Pelabuhan |
| `20122` | Transmigrasi | `114, 142, 167` | `#728EA7` | Permukiman Transmigrasi |
| `2014` | Tanah Terbuka | `214, 0, 115` | `#D60073` | Tanah Kosong, Lahan Terbuka *(alternatif lembut: `#C8A27A`)* |
| `20141` | Pertambangan | `167, 4, 0` | `#A70400` | Tambang |
| `3000` | Savana / Padang Rumput | `213, 255, 2` | `#D5FF02` | Padang Rumput, Savana |
| `5001` | Tubuh Air | `212, 252, 247` | `#D4FCF7` | Sungai, Danau/Waduk *(alternatif kontras: Sungai `#2B8CBE`, Danau `#08519C`)* |
| `50011` | Rawa | `152, 229, 229` | `#98E5E5` | Rawa |
| `2500` | Awan | `209, 209, 209` | `#D1D1D1` | Awan / No Data |

> **Catatan Kartografi Modern:** Jika peta KLHK digunakan untuk presentasi/publikasi yang membutuhkan pembedaan visual lebih nyaman bagi mata (tanpa warna neon/sawah biru muda yang mirip air), tawarkan varian **KLHK-Carto** (Hutan `#1B7837`, Kebun Campur `#66A61E`, Semak `#A6BD54`, Sawah `#B8E186`, Ladang `#F7DC6F`, Tanah Kosong `#C8A27A`, Permukiman `#E6550D`, Industri `#88419D`, Sungai `#2B8CBE`, Danau/Waduk `#08519C`).

---

## Preset 2 — MapBiomas Indonesia (Collection 3/4)

Sangat kuat untuk analisis **perubahan tutupan lahan multi-tahun (*time-series*)**.

| Pixel ID | Kelas MapBiomas Indonesia | Hex |
|---|---|---|
| `3` | Formasi Hutan (*Forest Formation*) | `#1F8D49` |
| `5` | Mangrove | `#04381D` |
| `76` | Hutan Rawa Gambut (*Peat Swamp Forest*) | `#2F7360` |
| `13` | Tumbuhan Non-Hutan Lainnya (*Other Natural Veg*) | `#D89F5C` |
| `9` | Kebun Kayu / Hutan Tanaman (*Forest Plantation*) | `#7A5900` |
| `35` | Kelapa Sawit (*Oil Palm*) | `#9065D0` |
| `40` | Sawah (*Rice Paddy*) | `#C71585` |
| `21` | Pertanian Lainnya (*Other Agriculture*) | `#FFEFC3` |
| `24` | Permukiman / Perkotaan (*Urban Area*) | `#D4271E` |
| `30` | Lubang Tambang (*Mining Pit*) | `#9C0027` |
| `25` | Non-Vegetasi Lainnya (*Other Non-Veg*) | `#DB4D4F` |
| `31` | Tambak (*Aquaculture*) | `#091077` |
| `33` | Sungai, Danau, Laut (*Water Body*) | `#2532E4` |
| `27` | Awan / Tidak Teramati (*Not Observed*) | `#FFFFFF` |

---

## Preset 3 — Esri 10m Annual Land Cover (Sentinel-2)

### A. Standar Terbaru (9 Kelas, Time-Series 2017–Sekarang)
| Kode | Kelas | Hex | Pemetaan Umum ke Indonesia |
|---|---|---|---|
| `1` | Water | `#419BDF` | Sungai, Danau/Waduk, Tambak |
| `2` | Trees | `#397D49` | Hutan, Kebun Campur Rapat |
| `4` | Flooded Vegetation | `#7A87C6` | Mangrove, Rawa Bervegetasi |
| `5` | Crops | `#E49635` | Sawah, Tegal/Ladang, Pertanian |
| `7` | Built Area | `#C4281B` | Kawasan Permukiman, Industri |
| `8` | Bare Ground | `#A59B8F` | Tanah Kosong, Tambang |
| `9` | Snow / Ice | `#A8EBFF` | Salju (Puncak Jaya) |
| `10` | Clouds | `#616161` | Awan |
| `11` | Rangeland | `#E3E2C3` | Semak Belukar, Savana, Rumput |

### B. Varian Klasik 2020 (10 Kelas — Memisahkan Grass & Scrub)
- Water `#1A5BAB` | Trees `#358221` | Grass `#A7D282` | Flooded Veg `#87D19E` | Crops `#FFDB5C` | Scrub/Shrub `#EECFA8` | Built Area `#ED022A` | Bare Ground `#EDE9E4` | Clouds `#C8C8C8`.

---

## Preset 4 — Pola Ruang RTRW / RDTR (Acuan Permen ATR/BPN No. 14 Tahun 2021)

Skema warna inti kawasan lindung & budidaya. Untuk pengesahan resmi instansi, selalu verifikasi ulang terhadap Lampiran Permen ATR/BPN No. 14/2021 atau muat `.qml` resmi GISTARU ATR/BPN.

| Kelompok | Zona / Pola Ruang | Kode Umum | RGB / Hex Acuan | Pola Tambahan |
|---|---|---|---|---|
| **Lindung** | Hutan Lindung | `HL` | `50, 95, 40` (`#325F28`) | Solid |
| **Lindung** | Cagar Alam / Suaka Alam / Konservasi | `KS` / `CA` | `50, 50, 155` (`#32329B`) atau `120, 90, 255` | Solid / bingkai konservasi |
| **Lindung** | Perlindungan Setempat / Sempadan Sungai & Danau | `PS` | `5, 215, 215` (`#05D7D7`) | Arsiran diagonal hijau-biru tipis (`45°`) |
| **Lindung** | Ruang Terbuka Hijau (RTH) | `RTH` | `65, 165, 0` (`#41A500`) | Solid |
| **Lindung** | Badan Air | `BA` | `151, 219, 242` (`#97DBF2`) | Solid |
| **Budidaya** | Hutan Produksi / Hutan Rakyat | `HP` / `HPT` | `105, 180, 55` (`#69B437`) | Solid |
| **Budidaya** | Pertanian Lahan Basah / Tanaman Pangan (LP2B) | `P-1` | `200, 245, 70` (`#C8F546`) | Tambahkan arsiran garis tipis bila status LP2B |
| **Budidaya** | Hortikultura / Pertanian Lahan Kering | `P-2` | `230, 255, 75` (`#E6FF4B`) | Solid |
| **Budidaya** | Perkebunan | `P-3` | `175, 175, 55` (`#AFAF37`) | Solid |
| **Budidaya** | Perikanan | `IK` | `130, 185, 210` (`#82B9D2`) | Solid |
| **Budidaya** | Permukiman / Perumahan (R-1 s.d. R-4) | `R` / `PK` | `255, 190, 0` (`#FFBE00`) hingga `#FFDC00` | Gradasi kuning–amber sesuai kepadatan |
| **Budidaya** | Perdagangan & Jasa | `K` | `255, 70, 70` (`#FF4646`) | Solid |
| **Budidaya** | Kawasan Peruntukan Industri | `KPI` | `105, 0, 0` / `#690000` atau ungu `#88419D` | Sesuai lampiran RTRW/RDTR kabupaten |
| **Budidaya** | Pariwisata | `W` | `255, 165, 255` (`#FFA5FF`) | Solid |
| **Budidaya** | Pertambangan | `MB` | `75, 55, 35` (`#4B3723`) | Solid |

---

## Preset 5 — Kesesuaian / Simpangan Ruang (`SESUAI` vs `TIDAK SESUAI`)

Khusus untuk overlay **Tutupan Lahan Eksisting vs Pola Ruang RTRW**:

| Status | Hex | Opacity | Catatan Visual |
|---|---|---|---|
| `SESUAI` | `#4CAF50` (atau hijau netral `#81C784`) | 75% | Tenang agar area pelanggaran langsung menonjol |
| `BERSYARAT` / `TRANSISI` *(jika ada)* | `#FFB300` | 85% | Kuning amber perhatian |
| `TIDAK SESUAI` / `MENYIMPANG` | `#D32F2F` | 90% | Merah tegas; stroke `#7F1D1D` `0.15 mm` |
| `KRITIS` *(mis. Permukiman/Industri di Hutan Lindung/Sempadan)* | `#7F0000` + arsiran diagonal putih/kuning | 95% | Sorotan prioritas penertiban |

---

## Preset 6 — Peta Dasar BIG / RBI (Garis, Titik & Batas Administrasi)

| Unsur RBI | Tipe | Simbol & Warna Baku |
|---|---|---|
| **Sungai Utama / Orde Besar** | Garis / Poligon | `#0077BE` (`0.6 – 1.0 mm` atau poligon fill `#74C2E1`, stroke `#0077BE`) |
| **Anak Sungai / Orde Kecil** | Garis | `#38A3E0` (`0.25 – 0.4 mm`) |
| **Jalan Tol / Arteri** | Garis | `#D92B2B` (`0.8 – 1.0 mm` dengan casing `#FFFFFF` tipis) |
| **Jalan Kolektor** | Garis | `#F28C28` (`0.55 mm`) |
| **Jalan Lokal / Lingkungan** | Garis | `#F7C948` atau `#8C8C8C` (`0.3 mm`) |
| **Batas Provinsi** | Garis | `#222222`, pola *dash-dot-dot* (`0.6 mm`) |
| **Batas Kabupaten / Kota** | Garis | `#333333`, pola *dash-dot* (`0.45 mm`) |
| **Batas Kecamatan** | Garis | `#555555`, pola *dash* (`0.3 mm`) |
| **Batas Desa / Kelurahan** | Garis | `#777777`, pola *dot* (`0.22 mm`) |
| **Garis Kontur** | Garis | Biasa `#B07D4F` (`0.15 mm`); Kontur Indeks `#8B5A2B` (`0.35 mm`, berlabel elevasi) |
| **Titik Pengamatan / Sampel** | Titik | Marker 2-lapis: inti `#DC2626`, outline putih `0.75 mm`, ring luar `#1E293B` `0.35 mm` + label bold ber-buffer putih `1.2 mm` |
