#!/usr/bin/env python3
"""Automated Excel QA auditor for GIS tabular outputs (03_Output/ & attribute_tables/).

Checks every .xlsx workbook against qgis-gis-workflow standards:
  1. Plain black-and-white styling: zero colored cell fills (colored == 0).
  2. Formula integrity: catches broken references (e.g. bash '$'-expansion artifacts).
  3. Clean numeric cells: flags unit suffixes ('Ha', 'm2', '%') accidentally embedded in numbers.

Usage:
  python3 scripts/audit_excel_outputs.py path/to/03_Output
  python3 scripts/audit_excel_outputs.py file1.xlsx file2.xlsx
"""

import os
import re
import sys

try:
    import openpyxl
except ImportError:
    print("Error: 'openpyxl' is required. Install with: pip install openpyxl (or python-openpyxl).", file=sys.stderr)
    sys.exit(2)

UNIT_IN_NUM_RE = re.compile(r"^\s*[\d.,]+\s*(ha|m2|km2|m|%)\s*$", re.I)


def collect_xlsx(targets: list[str]) -> list[str]:
    files = []
    for t in targets:
        if not os.path.exists(t):
            print(f"[WARN] Path not found, skipped: {t}", file=sys.stderr)
            continue
        if os.path.isfile(t) and t.endswith(".xlsx"):
            files.append(t)
        elif os.path.isdir(t):
            for dp, _, fns in sorted(os.walk(t)):
                for fn in sorted(fns):
                    if fn.endswith(".xlsx") and not fn.startswith("~$"):
                        files.append(os.path.join(dp, fn))
    return files


def audit_workbook(path: str) -> tuple[bool, dict]:
    wb = openpyxl.load_workbook(path, data_only=False)
    colored = 0
    formulas = 0
    broken_formulas = []
    unit_strings = []

    for sname in wb.sheetnames:
        ws = wb[sname]
        for r_idx, row in enumerate(ws.iter_rows(), start=1):
            for cell in row:
                if cell.fill and cell.fill.fill_type not in (None, "none"):
                    colored += 1
                v = cell.value
                if isinstance(v, str):
                    if v.startswith("="):
                        formulas += 1
                        if (
                            "(:" in v
                            or ",:" in v
                            or "$$" in v
                            or "/*" in v
                            or "/)" in v
                            or re.search(r"SUMIFS?\([^A-Z$]", v)
                            or re.search(r"[:/,+]\s*[\),*]", v)
                        ):
                            broken_formulas.append((sname, cell.coordinate, v))
                    elif r_idx > 1 and UNIT_IN_NUM_RE.match(v):
                        unit_strings.append((sname, cell.coordinate, v))

    ok = (colored == 0) and (not broken_formulas) and (not unit_strings)
    return ok, {
        "sheets": len(wb.sheetnames),
        "colored": colored,
        "formulas": formulas,
        "broken_formulas": broken_formulas,
        "unit_strings": unit_strings,
    }


def main() -> None:
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print("Usage: python3 scripts/audit_excel_outputs.py <03_Output_dir_or_xlsx_files...>")
        sys.exit(0)

    files = collect_xlsx(sys.argv[1:])
    if not files:
        print("No .xlsx files found.")
        sys.exit(1)

    failed = 0
    for f in files:
        ok, info = audit_workbook(f)
        badge = "PASS" if ok else "FAIL"
        print(
            f"[{badge}] {os.path.basename(f):50s} | sheets={info['sheets']:2d} | "
            f"colored={info['colored']:3d} | formulas={info['formulas']:4d} | "
            f"broken={len(info['broken_formulas'])} | unit_text={len(info['unit_strings'])}"
        )
        if not ok:
            failed += 1
            if info["broken_formulas"]:
                print("   Broken formulas:", info["broken_formulas"][:5])
            if info["unit_strings"]:
                print("   Unit strings in numeric cells:", info["unit_strings"][:5])

    print(f"\nSummary: {len(files) - failed}/{len(files)} workbooks passed.")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
