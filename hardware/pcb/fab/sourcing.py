"""Write sourcing.md: every part of one remote, grouped by where it is
bought.

    scripts/build-fab.sh            # runs this

Parts on the board come from KiCad's BOM export and are JLCPCB's unless
sourcing.tsv says otherwise. The same file lists what the BOM leaves
out: the battery contacts, the screws and the tools.
"""

import csv
import sys
from pathlib import Path

LIBRARY = "JLCPCB parts library"


def main():
    bom_in, table, out = (Path(a) for a in sys.argv[1:4])
    moved, groups, notes = {}, {}, {}
    extras = []
    for line in table.read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        cells = line.split("\t")
        if cells[0] == "board":
            moved[cells[1]] = (cells[2], cells[3])
        else:
            extras.append(cells[1:] + [""] * (6 - len(cells)))

    parts = {}
    for row in csv.DictReader(bom_in.open()):
        if row["LCSC"]:
            entry = parts.setdefault(row["LCSC"], {"refs": [], "values": set(), "row": row})
            entry["refs"].append(row["Reference"])
            entry["values"].add(row["Value"])
    unknown = set(moved) - set(parts)
    if unknown:
        sys.exit(f"sourcing.tsv names parts the board does not have: {', '.join(sorted(unknown))}")
    for lcsc, entry in parts.items():
        supplier, note = moved.get(lcsc, (LIBRARY, ""))
        row = entry["row"]
        refs = entry["refs"]
        what = ", ".join(refs) if len(refs) < 4 else f"{refs[0]} to {refs[-1]}"
        # The value says something when the parts share it and it is not
        # the part number again.
        if len(entry["values"]) == 1 and row["Value"] not in row["MPN"]:
            what = f'{row["Value"]}, {what}'
        groups.setdefault(supplier, []).append((row["MPN"], what, str(len(refs)), f"LCSC {lcsc}", note))
    for supplier, number, what, quantity, note in extras:
        groups.setdefault(supplier, []).append((number, what, quantity, "", note))

    fitted = {LIBRARY: "fitted by JLCPCB", "JLCPCB Global Sourcing": "fitted by JLCPCB"}
    lines = ["# Where the parts come from", "",
             "One remote. Written by `scripts/build-fab.sh` from the schematic and",
             "`hardware/pcb/fab/sourcing.tsv`; change those, not this file.", ""]
    lines += ["| Supplier | Lines | Pieces per remote |", "|---|---|---|"]
    for supplier, rows in groups.items():
        pieces = sum(int(r[2]) for r in rows if r[2].isdigit())
        tools = sum(1 for r in rows if r[2] == "once")
        count = f"{pieces}" + (f", and {tools} bought once" if tools else "")
        lines.append(f"| {supplier} | {len(rows)} | {count} |")
    for supplier, rows in groups.items():
        how = fitted.get(supplier, "fitted at home")
        lines += ["", f"## {supplier}, {how}", "",
                  "| Part | What | Quantity | Order number | Note |", "|---|---|---|---|---|"]
        for row in rows:
            lines.append("| " + " | ".join(row) + " |")
    (out / "sourcing.md").write_text("\n".join(lines) + "\n")
    print(f"sourcing.md: {sum(len(r) for r in groups.values())} lines from {len(groups)} suppliers")


if __name__ == "__main__":
    main()
