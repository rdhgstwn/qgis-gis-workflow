#!/usr/bin/env python3
"""Quick zero-dependency GeoPackage (.gpkg) inspector using Python stdlib sqlite3.

Lists every spatial layer, geometry type, EPSG/SRS code, feature count, attribute columns,
and total planar area (if a 'luas_ha' column is present).

Usage:
  python3 scripts/inspect_gpkg.py path/to/working.gpkg [path/to/output.gpkg ...]
"""

import os
import sqlite3
import sys


def inspect_gpkg(path: str) -> None:
    if not os.path.isfile(path):
        print(f"[ERROR] File not found: {path}", file=sys.stderr)
        sys.exit(1)

    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    cur = conn.cursor()

    cur.execute(
        """
        SELECT c.table_name, g.geometry_type_name, g.srs_id, g.column_name
        FROM gpkg_contents c
        LEFT JOIN gpkg_geometry_columns g ON c.table_name = g.table_name
        WHERE c.data_type IN ('features', 'attributes')
        ORDER BY c.table_name
        """
    )
    layers = cur.fetchall()
    size_mb = os.path.getsize(path) / (1024 * 1024)
    print(f"=== {os.path.basename(path)} ({size_mb:.2f} MB | {len(layers)} layers) ===")

    for tbl, gtype, srs_id, gcol in layers:
        cur.execute(f'SELECT COUNT(*) FROM "{tbl}"')
        n_feats = cur.fetchone()[0]

        cur.execute(f'PRAGMA table_info("{tbl}")')
        cols = [r[1] for r in cur.fetchall() if r[1] != gcol]

        area_str = ""
        ha_col = next((c for c in cols if c.lower() == "luas_ha"), None)
        if ha_col:
            cur.execute(f'SELECT SUM("{ha_col}") FROM "{tbl}"')
            tot_ha = cur.fetchone()[0]
            if tot_ha is not None:
                area_str = f" | sum({ha_col})={tot_ha:,.6f} Ha"

        crs_lbl = f"EPSG:{srs_id}" if srs_id else "NONE"
        geom_lbl = gtype or "TABLE"
        print(f"  - {tbl}")
        print(f"      geom={geom_lbl} | crs={crs_lbl} | feats={n_feats:,}{area_str}")
        print(f"      cols({len(cols)}): {', '.join(cols)}")

    conn.close()


def main() -> None:
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print("Usage: python3 scripts/inspect_gpkg.py <file1.gpkg> [file2.gpkg ...]")
        sys.exit(0)
    for p in sys.argv[1:]:
        inspect_gpkg(p)


if __name__ == "__main__":
    main()
