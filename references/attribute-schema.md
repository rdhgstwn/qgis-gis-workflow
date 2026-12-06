# Standar Struktur Tabel Atribut (`Attribute Hygiene`)

Tabel atribut yang terstruktur sejak `02_Working_Data` membuat seluruh proses lanjutan (overlay, pivot rekap luas, Table Join, simbologi otomatis, hingga migrasi PostGIS/WebGIS) berjalan tanpa error.

---

## 1. Konvensi Penamaan Kolom (Universal GPKG + PostGIS + Python + GeoJSON)

- Gunakan **`snake_case` huruf kecil semua** dan karakter ASCII: `luas_ha`, `ttp_lahan`, `kode_bps` (hindari `Luas (Ha)`, `TTP-LAHAN`, atau spasi).
- Panjang nama kolom ideal **≤ 30 karakter**.
- **Dilarang** membuat kolom buatan sendiri dengan nama *reserved keyword* database/GPKG: `fid`, `gid`, `oid`, `geom`, `geometry`, `order`, `group`, `select`, `table`.
- Saat data mentah memakai nama kapital/campuran (mis. `WADMKC`, `TTP_LAHAN`, `Luas_Ha`), pertahankan aslinya di `01_Raw_Data`, lalu rapikan melalui `native:refactorfields` saat memindahkan ke `02_Working_Data/working.gpkg`.

---

## 2. Anatomi 6 Blok Kolom Baku

Susun kolom layer kerja secara konsisten (hanya sertakan blok yang relevan dengan jenis layer):

| Blok | Nama Kolom Standar | Tipe Data | Keterangan & Contoh |
|---|---|---|---|
| **1. Identitas & Kode** | `kode_fitur`, `kode_kelas` | `String` / `Integer` | **Wajib `String`** jika punya angka nol di depan (mis. `kode_bps = '320405'`, kode zona `'HL'`, `'KPI'`). `Integer` hanya untuk ID numerik murni (`2001`). |
| **2. Klasifikasi Tematik** | `ttp_lahan`, `pola_ruang`, `kelas_std` | `String` | Nilai teks terstandardisasi (bebas spasi ganda/ujung, kapitalisasi konsisten). |
| **3. Hierarki Administrasi (KUGI/BIG)** | `wadmpr`, `wadmkk`, `wadmkc`, `wadmkd`, `kode_bps` | `String` | Provinsi, Kab/Kota, Kecamatan, Desa/Kelurahan, Kode BPS (`String`). |
| **4. Metrik Geometri Terhitung** | Poligon: `luas_m2`, `luas_ha`<br>Garis: `panjang_m`, `panjang_km`<br>Titik: `lon_wgs84`, `lat_wgs84`, `easting_utm`, `northing_utm` | `Real` (`Double`) | **Wajib dihitung ulang** setiap selesai `Clip`, `Intersect`, `Union`, atau `Dissolve` dari geometri UTM. |
| **5. Metadata Sumber** | `sumber_data`, `tahun_data` | `String`, `Integer` | Mis. `sumber_data = 'KLHK_2024'`, `tahun_data = 2024`. |
| **6. Hasil Analisis** | `sektor`, `simpangan`, `skor_risiko`, `kelas_rawan` | `String` / `Real` | Kolom turunan analisis terpisah jelas dari data mentah. |

---

## 3. Aturan Kebersihan Nilai & Tipe Data (*Data Type Hygiene*)

1. **Normalisasi Teks Sebelum Simbologi / Rekap:**
   - Bersihkan spasi ujung & spasi ganda: `regexp_replace(trim("ttp_lahan"), '\\s+', ' ')`.
   - Cek `get_unique_values` pada kolom klasifikasi sebelum styling atau pivot: pastikan tidak ada duplikat beda ejaan/huruf (mis. `"Sawah"`, `"SAWAH"`, `"Sawah "`).
   - Tangani nilai kosong (`NULL` / `''`) secara eksplisit — jangan dibiarkan hilang dari kategori peta; tandai `"Tidak Terklasifikasi"` atau audit sumbernya.
2. **Validasi Tipe Data Sebelum Join & Kalkulasi:**
   - Sebelum `Table Join`, pastikan tipe data kolom kunci di kedua tabel **identik** (`String` dengan `String`, bukan `String` dengan `Integer`).
   - Kolom angka yang tersimpan sebagai `String` (mis. `"12,5"` dengan koma atau `"12.5"`) wajib dikonversi ke `Real/Double` (`to_real(replace("nilai", ',', '.'))`) sebelum klasifikasi graduated atau agregasi.
3. **Format Tanggal:** Gunakan format ISO `YYYY-MM-DD` (`Date` atau `String` ISO) agar pengurutan dan query SQL konsisten.

---

## 4. Pembersihan Atribut Sebelum Overlay (`Intersect` / `Union` / `Spatial Join`)

Untuk mencegah tabel hasil overlay membengkak dengan kolom sampah (`fid_2`, `OBJECTID_1`, `Shape_Area_2`, `Luas_Ha_2`):

1. Jalankan `native:refactorfields` pada masing-masing layer input sebelum overlay.
2. **Hapus kolom `fid` lama** (GeoPackage akan otomatis membuat primary key `fid` baru yang unik pada layer hasil).
3. Hapus kolom geometri lama yang usang (`Shape_Leng`, `Shape_Area`, `Luas_Ha` lama) atau beri prefix sumber bila perlu pembanding (`luas_ha_awal`).
4. Beri prefix singkat jika kedua layer punya nama kolom tematik yang sama (mis. `lu_kelas` dan `rtrw_pola`).
5. Setelah overlay selesai, hitung ulang `luas_ha = round($area / 10000, 4)` pada layer hasil.

---

## 5. Checklist QA Tabel Atribut

- [ ] Tidak ada kolom kembar (`*_2`, `OBJECTID_*`) atau `fid` sisa overlay.
- [ ] Semua kolom numerik bertipe `Integer` atau `Real`, dan kode wilayah berawalan nol bertipe `String`.
- [ ] `get_unique_values` pada kolom klasifikasi tidak mengandung duplikat akibat spasi/huruf besar-kecil atau `NULL` tak terduga.
- [ ] Kolom `luas_ha` / `panjang_km` sudah dihitung ulang dari geometri terakhir.
