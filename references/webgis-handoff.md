# Handoff Database Peta QGIS ke WebGIS (`03_Output/webgis/` & PostGIS)

Analisis spasial tetap dilakukan di **QGIS dalam CRS UTM (meter)** di `02_Working_Data/`. Penyesuaian WebGIS dilakukan **hanya pada tahap handoff akhir** agar akurasi analitik tidak terganggu sekaligus performa browser optimal.

---

## 1. Memilih Jalur Arsitektur WebGIS

| Kriteria | Jalur A — Statis / Ringan (GeoJSON / PMTiles) | Jalur B — Dinamis / Multi-Role (PostgreSQL + PostGIS) |
|---|---|---|
| **Cocok untuk** | Peta publikasi, dashboard read-only, portal ringan tanpa backend spasial | Aplikasi full-stack (CRUD, filter kompleks, query spasial live, multi-tenant/RBAC) |
| **Volume fitur** | GeoJSON: `< 5–10 MB` (< ~3.000 fitur)<br>PMTiles: puluhan ribu – jutaan fitur | Bebas (hingga jutaan fitur dengan `GIST` index & Vector Tiles `MVT`) |
| **Biaya infrastruktur** | Sangat rendah (file statis di Nginx / CDN / R2 / S3) | Database PostgreSQL + PostGIS (+ opsional tile server Martin / pg_tileserv) |
| **Frontend rekomendasi** | MapLibre GL JS (utama) atau Leaflet | MapLibre GL JS + backend API (Laravel / Node / FastAPI) |

---

## 2. Jalur A — Paket Ekspor Statis (`03_Output/webgis/`)

Sebelum mengekspor layer dari `03_Output/output.gpkg` ke WebGIS:

1. **Reproject ke `EPSG:4326` (WGS 84):** Wajib sesuai standar RFC 7946 GeoJSON & Vector Tiles.
2. **Sederhanakan Geometri (*Simplify*):** Untuk poligon detail tinggi, jalankan `native:simplifygeometries` (metode Douglas-Peucker, toleransi `1–3 m` dalam UTM **sebelum** reproject ke `4326`, lalu `native:fixgeometries`).
3. **Kurangi Presisi Koordinat:** Ekspor GeoJSON dengan `COORDINATE_PRECISION=5` (~1,1 m) atau `6` (~11 cm) — mengurangi ukuran file 40–60% tanpa kehilangan kejelasan visual.
4. **Buang Kolom Internal:** Sertakan hanya kolom yang benar-benar dipakai oleh popup, filter, atau styling (`kode_kelas`, `ttp_lahan`, `wadmkc`, `luas_ha`, `simpangan`).
5. **Konversi ke PMTiles (untuk Data Besar):** Jika ukuran GeoJSON `> 5–10 MB`, bangun `.pmtiles` menggunakan `tippecanoe` (mis. `tippecanoe -o layer.pmtiles -zg --drop-densest-as-needed --extend-zooms-if-still-dropping layer.geojson`).
6. **Ekspor `style_tokens.json` (Single Source of Truth Warna):**
   Simpan file JSON palet di samping data agar frontend langsung mewarnai peta identik dengan QGIS:
   ```json
   {
     "preset": "klhk-carto",
     "field": "ttp_lahan",
     "classes": [
       { "code": "2001", "label": "Hutan", "color": "#1B7837", "order": 1 },
       { "code": "20093", "label": "Sawah", "color": "#B8E186", "order": 2 },
       { "code": "2012", "label": "Kawasan Permukiman", "color": "#E6550D", "order": 3 }
     ]
   }
   ```

---

## 3. Jalur B — Database Peta PostgreSQL + PostGIS

QGIS MCP memiliki tool PostGIS bawaan (`create_postgresql_connection`, `import_layer_to_connection`, `execute_connection_sql`) sehingga layer bersih dapat didorong langsung dari QGIS ke database.

### 6 Aturan Wajib Skema Tabel PostGIS
1. **Nama Tabel & Kolom `snake_case` Lowercase:** PostgreSQL melipat nama tanpa kutip ke huruf kecil — hindari kapital/spasi agar query ORM/SQL bersih.
2. **CRS Penyimpanan `SRID 4326`:** Simpan kolom `geom` di `EPSG:4326` agar langsung kompatibel dengan `ST_AsGeoJSON`, `ST_AsMVT`, dan MapLibre/Leaflet. Pertahankan `luas_ha` hasil hitungan UTM dari QGIS (atau hitung real-time via `ST_Area(geom::geography) / 10000.0` / `ST_Area(ST_Transform(geom, 32748)) / 10000.0`).
3. **Tipe Geometri Konsisten (`Multi*`):** Paksa tipe seragam per tabel (`geometry(MultiPolygon, 4326)`, `geometry(MultiLineString, 4326)`, atau `geometry(Point, 4326)`). Jangan mencampur `Polygon` dan `MultiPolygon` (gunakan `ST_Multi(ST_MakeValid(geom))`).
4. **Primary Key & Audit Column Bersih:** Gunakan `id BIGSERIAL PRIMARY KEY`, `created_at TIMESTAMPTZ`, `updated_at TIMESTAMPTZ` (bukan `fid` acak dari shapefile). Jika aplikasi multi-tenant (selaras dengan `fullstack-project-blueprint`), wajib tambahkan `tenant_id` dengan indeks dan isolasi query.
5. **Spatial Index `GIST` & Filter Index Wajib:**
   ```sql
   CREATE INDEX idx_das_tutupan_lahan_geom ON das_tutupan_lahan USING GIST (geom);
   CREATE INDEX idx_das_tutupan_lahan_filter ON das_tutupan_lahan (wadmkc, kode_kelas, simpangan);
   ANALYZE das_tutupan_lahan;
   ```
6. **Tabel Master Referensi (*Single Source of Truth*):**
   Pisahkan definisi kelas, warna, dan urutan legenda ke tabel master agar peta WebGIS, legenda, grafik dashboard, dan ekspor Excel selalu seragam:
   ```sql
   CREATE TABLE ref_tutupan_lahan (
     kode        VARCHAR(20) PRIMARY KEY,
     nama        VARCHAR(120) NOT NULL,
     warna_hex   CHAR(7) NOT NULL,
     urutan      SMALLINT NOT NULL DEFAULT 0,
     preset      VARCHAR(40) NOT NULL
   );
   ```

### Strategi Pengiriman Data ke Frontend WebGIS
- **`< 2.000` fitur sederhana:** Endpoint API GeoJSON dengan filter *bounding box* (`WHERE geom && ST_MakeEnvelope(minx, miny, maxx, maxy, 4326)`).
- **`> 2.000` fitur / poligon rapat:** Sajikan sebagai **Mapbox Vector Tiles (`MVT`, `.pbf`)** lewat query `ST_AsMVT` di PostGIS atau tile server ringan (**Martin** / **pg_tileserv**), lalu render di frontend memakai **MapLibre GL JS** (`match` expression dari `ref_tutupan_lahan` / `style_tokens.json`). **Jangan pernah mengirim GeoJSON puluhan MB langsung ke browser.**
