"""Recalculate T08 in temporary copies. Requires Python 3.9+ and LibreOffice Calc.

Run from the repository root with python3 -I -B scripts/check_t08.py.
An optional positional path can point to a previous version for comparison.
"""

from copy import deepcopy
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
from zipfile import ZipFile


SOURCE = Path(__file__).resolve().parents[1] / "tools" / "T08_event_run_sheet_raci_and_readiness_gates.xlsx"
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
SHEETS = ("xl/worksheets/sheet1.xml", "xl/worksheets/sheet3.xml")
READY = "READY FOR PROMOTER"
CHECK = "CHECK GATES"
SIGNED = {f"F{i}": "SIGNED" for i in range(5, 10)}
# Each scenario gives changed Readiness cells, changed Release decision cells
# and the expected decision. F10 is intentionally pending and non-critical.
CASES = {
    "original": ({}, {}, "HOLD"),
    "signed": (SIGNED, {}, READY),
    "one_pending": ({**SIGNED, "F6": "PENDING"}, {}, "HOLD"),
    "unsigned": ({**SIGNED, "F7": None}, {}, "HOLD"),
    "no_critical": ({f"E{i}": "N" for i in range(5, 10)}, {}, CHECK),
    "missing": ({**SIGNED, "E8": None}, {}, CHECK),
    "invalid": ({**SIGNED, "E10": "?"}, {}, CHECK),
    # The original aggregate counted six names and six classifications.
    # The pending gate in row 5 lost its Y, which now sits on an empty row.
    "shifted": ({**SIGNED, "F5": "PENDING", "E5": None, "E11": "Y"}, {}, CHECK),
    "orphan": ({**SIGNED, "F11": "SIGNED"}, {}, CHECK),
    "no_name": ({**SIGNED, "A6": None}, {}, CHECK),
    "spaces": ({**SIGNED, "A7": "   "}, {}, CHECK),
    "no_site": (SIGNED, {"B5": None}, CHECK),
    "last_pending": ({**SIGNED, "A16": "Extra", "E16": "Y", "F16": "PENDING"}, {}, "HOLD"),
    "last_signed": ({**SIGNED, "A16": "Extra", "E16": "Y", "F16": "SIGNED"}, {}, READY),
    "last_orphan": ({**SIGNED, "E16": "N"}, {}, CHECK),
    "empty": ({f"{col}{row}": None for col in "ABCDEF" for row in range(5, 11)}, {}, CHECK),
}


# Copy the two linked grids down in matching 20-row blocks. T08 uses only
# relative references and has no cell addresses in quoted formula text.
STRIDE = 20


def shift(text, offset):
    def moved(match):
        return match[1] + str(int(match[2]) + offset)
    return re.sub(r"\b([A-Z]+)([1-9][0-9]*)\b", moved, text)


def scenarios(data, which):
    """Make disposable input copies. All results must be calculated from scratch."""
    root = ET.fromstring(data)
    original = root.find(NS + "sheetData")
    test = ET.Element(NS + "worksheet")
    rows = ET.SubElement(test, NS + "sheetData")
    for n, case in enumerate(CASES.values()):
        edits = case[which]
        offset = n * STRIDE
        for row in deepcopy(original):
            row.set("r", str(int(row.get("r")) + offset))
            for cell in row.findall(NS + "c"):
                address = cell.get("r")
                formula = cell.find(NS + "f")
                if formula is not None:
                    if "$" in formula.text:
                        raise ValueError("Recheck fixture offsets for absolute references.")
                    formula.text = shift(formula.text, offset)
                    cached = cell.find(NS + "v")
                    if cached is not None:
                        cell.remove(cached)
                if address in edits:
                    val = edits[address]
                    cell.clear()
                    if val is not None:
                        cell.set("t", "inlineStr")
                        text = ET.SubElement(ET.SubElement(cell, NS + "is"), NS + "t")
                        text.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
                        text.text = val
                cell.set("r", shift(address, offset))
            rows.append(row)
    return ET.tostring(test, encoding="utf-8", xml_declaration=True)


def main(source):
    calc = shutil.which("soffice") or shutil.which("libreoffice")
    if not calc:
        raise SystemExit("Install LibreOffice Calc and put soffice on the executable search path.")
    with TemporaryDirectory() as dirname:
        base = Path(dirname).resolve()
        out = base / "results"
        out.mkdir()
        fixture = base / "scenarios.xlsx"
        with ZipFile(source) as src, ZipFile(fixture, "w") as dst:
            for part in src.namelist():
                data = src.read(part)
                if part in SHEETS:
                    data = scenarios(data, SHEETS.index(part))
                dst.writestr(part, data)
        subprocess.run(
            [calc, f"-env:UserInstallation={(base / 'profile').as_uri()}", "--headless",
             "--convert-to", "xlsx", "--outdir", str(out), str(fixture)],
            check=True, stdout=subprocess.PIPE, timeout=120,
        )
        failures = []
        with ZipFile(out / fixture.name) as z:
            sheet = ET.fromstring(z.read(SHEETS[1]))
            for n, (name, (_, _, expected)) in enumerate(CASES.items()):
                address = f"B{10 + n * STRIDE}"
                cell = sheet.find(f".//{NS}c[@r='{address}']")
                if cell is None or cell.find(NS + "f") is None:
                    raise ValueError(f"{name} has no release formula at {address}")
                actual = cell.findtext(NS + "v")
                if cell.get("t") == "s":
                    table = ET.fromstring(z.read("xl/sharedStrings.xml"))
                    actual = "".join(table[int(actual)].itertext())
                if actual != expected:
                    failures.append(f"{name} expected {expected!r}, got {actual!r}")
        if failures:
            raise SystemExit("\n".join(failures))
        print(f"T08 passed all {len(CASES)} scenarios after recalculation in LibreOffice Calc.")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else SOURCE)
