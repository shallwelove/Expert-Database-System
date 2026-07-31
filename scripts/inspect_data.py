"""Inspect expert project data without printing personal sample values.

This script is intended for development planning and data governance. It reports
file-level metadata, column names, row counts, missing-value counts, and duplicate
row counts. It must not print real names, phone numbers, emails, IDs, or row
samples to stdout.
"""

from __future__ import annotations

import argparse
import csv
import json
import zipfile
from collections import Counter
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET


EXCEL_NS = {
    "main": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
    "rel": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}


def inspect_csv(path: Path) -> dict[str, Any]:
    for encoding in ("utf-8-sig", "gb18030", "utf-8"):
        try:
            with path.open("r", encoding=encoding, newline="") as file:
                sample = file.read(4096)
                file.seek(0)
                dialect = csv.Sniffer().sniff(sample)
                reader = csv.DictReader(file, dialect=dialect)
                columns = reader.fieldnames or []
                row_count = 0
                missing = Counter({column: 0 for column in columns})
                duplicate_fingerprints = Counter()

                for row in reader:
                    row_count += 1
                    for column in columns:
                        if not (row.get(column) or "").strip():
                            missing[column] += 1
                    duplicate_fingerprints[tuple((row.get(column) or "").strip() for column in columns)] += 1

            return {
                "file": path.name,
                "type": "csv",
                "encoding": encoding,
                "row_count": row_count,
                "column_count": len(columns),
                "columns": columns,
                "missing_counts": dict(missing),
                "exact_duplicate_rows": sum(count - 1 for count in duplicate_fingerprints.values() if count > 1),
            }
        except Exception:
            continue

    raise ValueError(f"Unable to read CSV file: {path}")


def _load_shared_strings(workbook: zipfile.ZipFile) -> list[str]:
    if "xl/sharedStrings.xml" not in workbook.namelist():
        return []

    root = ET.fromstring(workbook.read("xl/sharedStrings.xml"))
    values: list[str] = []
    for item in root.findall("main:si", EXCEL_NS):
        values.append("".join(text.text or "" for text in item.findall(".//main:t", EXCEL_NS)))
    return values


def _cell_value(cell: ET.Element, shared_strings: list[str]) -> str:
    value = cell.find("main:v", EXCEL_NS)
    if value is None or value.text is None:
        return ""

    raw_value = value.text
    if cell.attrib.get("t") == "s" and raw_value.isdigit():
        index = int(raw_value)
        return shared_strings[index] if index < len(shared_strings) else ""
    return raw_value


def inspect_xlsx(path: Path) -> dict[str, Any]:
    sheets: list[dict[str, Any]] = []
    with zipfile.ZipFile(path) as workbook:
        shared_strings = _load_shared_strings(workbook)
        workbook_root = ET.fromstring(workbook.read("xl/workbook.xml"))
        rels_root = ET.fromstring(workbook.read("xl/_rels/workbook.xml.rels"))
        rel_targets = {rel.attrib["Id"]: rel.attrib["Target"] for rel in rels_root}

        for sheet in workbook_root.findall("main:sheets/main:sheet", EXCEL_NS):
            name = sheet.attrib.get("name", "")
            relation_id = sheet.attrib.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id", "")
            target = rel_targets.get(relation_id, "")
            sheet_path = "xl/" + target.lstrip("/") if not target.startswith("xl/") else target
            root = ET.fromstring(workbook.read(sheet_path))
            dimension = root.find("main:dimension", EXCEL_NS)

            rows = []
            for row in root.findall("main:sheetData/main:row", EXCEL_NS):
                values = [_cell_value(cell, shared_strings).strip() for cell in row.findall("main:c", EXCEL_NS)]
                rows.append(values)

            columns = rows[0] if rows else []
            data_rows = rows[1:] if len(rows) > 1 else []
            missing = Counter({column: 0 for column in columns})
            for row in data_rows:
                for index, column in enumerate(columns):
                    if index >= len(row) or not row[index]:
                        missing[column] += 1

            sheets.append(
                {
                    "name": name,
                    "dimension": dimension.attrib.get("ref", "") if dimension is not None else "",
                    "row_count": len(data_rows),
                    "column_count": len(columns),
                    "columns": columns,
                    "missing_counts": dict(missing),
                }
            )

    return {"file": path.name, "type": "xlsx", "sheets": sheets}


def inspect_file(path: Path) -> dict[str, Any]:
    suffix = path.suffix.lower()
    if suffix == ".csv":
        return inspect_csv(path)
    if suffix == ".xlsx":
        return inspect_xlsx(path)
    raise ValueError(f"Unsupported file type: {path.suffix}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Inspect data files without printing personal sample values.")
    parser.add_argument("paths", nargs="+", type=Path, help="CSV or XLSX files to inspect")
    parser.add_argument("--output", type=Path, help="Optional JSON report path")
    args = parser.parse_args()

    reports = [inspect_file(path) for path in args.paths]
    payload = {"reports": reports}
    text = json.dumps(payload, ensure_ascii=False, indent=2)

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text, encoding="utf-8")
        print(f"Wrote data inspection report to {args.output}")
    else:
        print(text)


if __name__ == "__main__":
    main()
