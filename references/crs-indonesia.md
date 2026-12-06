# Standar Sistem Koordinat (CRS) Indonesia & Dual-Track Titik

## 1. Aturan Inti CRS

- **Analisis Spasial (Buffer, Luas, Jarak, Overlay, Hidrologi):** Wajib memakai CRS terproyeksi bersatuan **meter** (UTM zona wilayah studi) yang disimpan fisik di `02_Working_Data/working.gpkg` melalui `native:reprojectlayer` (vektor) atau `gdal:warpreproject` (raster).
- **Larangan:** Jangan mengandalkan *On-the-Fly CRS* untuk analisis, dan jangan memakai *Set Layer CRS* untuk "mengubah" proyeksi data yang sudah punya CRS benar (*Set CRS* hanya mengganti label metadata tanpa mengubah koordinat sehingga posisi meleset).
- **Ekspor Web / Google Earth / GPS:** Reproject ke `EPSG:4326` (WGS 84 Geographic) **hanya di tahap ekspor akhir** (`03_Output/webgis/` atau `.kml`/`.geojson`).

---

## 2. Tabel Zona UTM Indonesia (Datum WGS 84)

Indonesia membentang dari bujur `95° BT` sampai `141° BT` (Zona 46–54), terbelah Khatulistiwa (`0°`) menjadi **Utara (N: `EPSG:326xx`)** dan **Selatan (S: `EPSG:327xx`)**:

| Zona UTM | Rentang Bujur (BT) | Utara Khatulistiwa (N) | Selatan Khatulistiwa (S) | Contoh Wilayah Utama |
|---|---|---|---|---|
| **46** | 90° – 96° | `EPSG:32646` | `EPSG:32746` | Aceh barat, Sabang |
| **47** | 96° – 102° | `EPSG:32647` | `EPSG:32747` | Sumut, Sumbar, Riau, Kepri barat, Bengkulu |
| **48** | 102° – 108° | `EPSG:32648` | `EPSG:32748` | Jambi, Sumsel, Lampung, Banten, DKI Jakarta, **Jawa Barat (Bandung/Citarum)**, Kalbar barat |
| **49** | 108° – 114° | `EPSG:32649` | `EPSG:32749` | Jawa Tengah, DIY, Jawa Timur, Kalbar timur, Kalteng, Kalsel barat |
| **50** | 114° – 120° | `EPSG:32650` | `EPSG:32750` | Bali, NTB, Kalsel timur, Kaltim, Kaltara, Sulbar, Sulsel |
| **51** | 120° – 126° | `EPSG:32651` | `EPSG:32751` | NTT, Sulteng, Sultra, Gorontalo, Sulut, Maluku Utara barat |
| **52** | 126° – 132° | `EPSG:32652` | `EPSG:32752` | Maluku Utara, Maluku, sebagian NTT timur |
| **53** | 132° – 138° | `EPSG:32653` | `EPSG:32753` | Papua Barat, Papua Barat Daya, Papua Tengah |
| **54** | 138° – 144° | `EPSG:32654` | `EPSG:32754` | Papua, Papua Pegunungan, Papua Selatan |

### Rumus Otomatis Menentukan Kode EPSG UTM dari Titik Tengah AOI `(lon, lat)`
```python
zone = int((lon + 180) // 6) + 1
epsg = (32600 if lat >= 0 else 32700) + zone  # misal (-7.1, 107.7) -> EPSG:32748
```

### Kasus Khusus Wilayah Lintas Zona
- **Lintas sedikit perbatasan zona (< ~1° dari batas zona):** Umumnya masih dapat memakai zona UTM tempat mayoritas luas AOI berada (catat di `ANALYSIS_LOG.md`).
- **Lintas 2+ zona UTM (mis. seluruh Pulau Jawa, Sumatera, Kalimantan, atau Nasional):** Jangan paksa satu zona UTM untuk perhitungan luas/jarak. Gunakan proyeksi Equal-Area seperti **`EPSG:6933` (WGS 84 / NSIDC EASE-Grid 2.0 Global)** untuk perhitungan luas akurat, atau pengukuran ellipsoidal WGS84 (`$area` pada mode ellipsoidal) sambil tetap mendokumentasikan metodenya.
- **Standar BPN / Kadastral Pertanahan (TM-3°):** Jika proyek khusus kadastral/BPN meminta TM-3° (DGN95 / SRGI2013), gunakan kode EPSG TM-3° zona resmi (`EPSG:23830`–`EPSG:23845`) sesuai dokumen proyek.

---

## 3. Aturan Dual-Track untuk Data Titik (GPS / Excel / Google Maps)

Data titik survei, sampel kualitas air, fasilitas, atau koordinat dari Google Maps hampir selalu datang dalam **WGS 84 (`EPSG:4326`, derajat desimal `lat/lon`)**.

Ikuti alur 4 langkah berikut:

1. **Simpan Asli di `01_Raw_Data/`:** File `.csv`, `.xlsx`, `.gpx`, atau `.shp` titik dalam `EPSG:4326` tidak diubah.
2. **Import & Validasi Kolom:** Pastikan `X = Longitude` (di Indonesia positif `~95` s.d. `141`) dan `Y = Latitude` (sekitar `-11` s.d. `+6`). Jika tertukar, posisi akan jatuh di Afrika/Samudra Hindia.
3. **Reproject ke UTM Studi (`02_Working_Data/working.gpkg`):**
   - Jalankan `native:reprojectlayer` ke UTM proyek (mis. `EPSG:32748`), simpan dengan nama `<tema>_utm48s` (mis. `titik_lokasi_utm48s`).
   - Geometri UTM membuat Buffer (meter), Nearest Hub, dan Spatial Join 100% akurat.
4. **Pertahankan Koordinat WGS84 di Tabel Atribut:**
   - Tambahkan atau perbarui kolom atribut `lon_wgs84`, `lat_wgs84` (dan opsional `easting_utm`, `northing_utm`) langsung dari geometri UTM memakai Field Calculator QGIS:
     - `lon_wgs84`: `round(x(transform($geometry, @layer_crs, 'EPSG:4326')), 6)`
     - `lat_wgs84`: `round(y(transform($geometry, @layer_crs, 'EPSG:4326')), 6)`
     - `easting_utm`: `round($x, 2)`
     - `northing_utm`: `round($y, 2)`
   - Dengan pola ini: **geometri siap geoprocessing meter**, sekaligus **tabel siap dicopy ke Google Maps / laporan / peta lapangan**.

---

## 4. Checklist Verifikasi CRS

- [ ] Seluruh layer vektor & raster di `02_Working_Data` memiliki kode EPSG yang sama dan satuan unit `meters`.
- [ ] CRS Proyek QGIS (`QgsProject.instance().crs()`) diset sama dengan CRS kerja UTM (kecuali kanvas khusus memakai basemap tile `EPSG:3857` yang sudah diverifikasi tampilannya).
- [ ] Layer titik memiliki kolom `lon_wgs84` & `lat_wgs84` terisi valid (rentang koordinat Indonesia).
