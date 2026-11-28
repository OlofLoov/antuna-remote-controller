"""Turn KiCad's BOM and placement exports into the two CSV files JLCPCB's
assembly order takes.

    scripts/build-fab.sh            # runs this

BOM: one row per LCSC part number. Parts without one are left out and
listed, since they are fitted by hand.
Placement: KiCad's rotation plus the correction in rotations.tsv, because
JLCPCB turns some packages from a different zero than KiCad does.
"""

import csv
import re
import sys
from pathlib import Path


def corrections(path):
    rows = []
    for line in Path(path).read_text().splitlines():
        if line and not line.startswith("#"):
            pattern, degrees = line.split("\t")[:2]
            rows.append((re.compile(pattern), float(degrees)))
    return rows


def main():
    bom_in, pos_in, turns, out = (Path(a) for a in sys.argv[1:5])
    by_part, by_hand = {}, []
    for row in csv.DictReader(bom_in.open()):
        if not row["LCSC"]:
            by_hand.append(row["Reference"])
            continue
        entry = by_part.setdefault(row["LCSC"], {"refs": [], "row": row})
        entry["refs"].append(row["Reference"])
    with (out / "bom-jlcpcb.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
        for lcsc, entry in by_part.items():
            row = entry["row"]
            w.writerow([row["MPN"], ",".join(entry["refs"]),
                        row["Footprint"].split(":")[-1], lcsc])

    placed = {ref for entry in by_part.values() for ref in entry["refs"]}
    table = corrections(turns)
    turned, seen = [], set()
    with (out / "placement-jlcpcb.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
        for row in csv.DictReader(pos_in.open()):
            if row["Ref"] not in placed:
                continue
            seen.add(row["Ref"])
            rot = float(row["Rot"])
            for pattern, degrees in table:
                if pattern.search(row["Package"]):
                    rot += degrees
                    turned.append(row["Ref"])
                    break
            w.writerow([row["Ref"], f'{float(row["PosX"]):.4f}mm', f'{float(row["PosY"]):.4f}mm',
                        "Top" if row["Side"] == "top" else "Bottom", f"{rot % 360:.0f}"])

    missing = sorted(placed - seen)
    if missing:
        sys.exit(f"in the BOM but not on the board: {', '.join(missing)}")
    print(f"BOM: {len(by_part)} part numbers, {len(placed)} parts placed")
    print(f"fitted by hand, not in the order: {', '.join(by_hand) or 'none'}")
    print(f"rotation corrected for: {', '.join(turned) or 'none'}")


if __name__ == "__main__":
    main()
