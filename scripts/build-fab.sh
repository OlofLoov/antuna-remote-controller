#!/usr/bin/env bash
# Build what a board fab takes, in hardware/pcb/out/: a zip of Gerbers and
# drill files, the BOM and placement files for JLCPCB's assembly, and
# sourcing.md, which lists every part of a remote by where it is bought.
# Stops if DRC fails. Nothing here is committed.
set -euo pipefail
cd "$(dirname "$0")/.."
kicad="kicad-cli"
command -v kicad-cli >/dev/null || kicad=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
quiet() { "$@" 2> >(grep -v -e Fontconfig -e wxApp -e 'memory leak' >&2); }

name=antuna-remote
project="hardware/pcb/$name/$name"
out="${1:-hardware/pcb/out}"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
mkdir -p "$out" "$work/gerbers"

quiet "$kicad" pcb drc --schematic-parity --severity-error --exit-code-violations \
  -o "$work/drc.rpt" "$project.kicad_pcb" >/dev/null || { cat "$work/drc.rpt"; exit 1; }

# Gerbers, drill and placement share the drill origin, the board's top
# left corner.
quiet "$kicad" pcb export gerbers --use-drill-file-origin --subtract-soldermask --no-x2 \
  --layers F.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts \
  -o "$work/gerbers/" "$project.kicad_pcb" >/dev/null
quiet "$kicad" pcb export drill --format excellon --drill-origin plot --excellon-units mm \
  --excellon-separate-th -o "$work/gerbers/" "$project.kicad_pcb" >/dev/null
rm -f "$work/gerbers/"*.gbrjob
rm -f "$out/$name-gerbers.zip"
python3 -m zipfile -c "$out/$name-gerbers.zip" "$work/gerbers/"* >/dev/null

quiet "$kicad" sch export bom --fields 'Reference,Value,Footprint,LCSC,MPN' \
  --ref-range-delimiter '' --exclude-dnp -o "$work/bom.csv" "$project.kicad_sch" >/dev/null
quiet "$kicad" pcb export pos --format csv --units mm --side both --use-drill-file-origin \
  -o "$work/pos.csv" "$project.kicad_pcb" >/dev/null
python3 hardware/pcb/fab/jlcpcb.py "$work/bom.csv" "$work/pos.csv" hardware/pcb/fab/rotations.tsv "$out"
python3 hardware/pcb/fab/sourcing.py "$work/bom.csv" hardware/pcb/fab/sourcing.tsv "$out"

echo "wrote $out/$name-gerbers.zip, bom-jlcpcb.csv, placement-jlcpcb.csv and sourcing.md"
python3 -m zipfile -l "$out/$name-gerbers.zip" | awk 'NR > 1 { print "  " $1 }'
