#!/bin/bash
set -e
cd /home/claude/${OUT:-out}
rm -rf fab && mkdir -p fab/gerber
P=PixelCtl8/PixelCtl8.kicad_pcb
kicad-cli pcb export gerbers -o fab/gerber/ -l "F.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts" --subtract-soldermask $P >/dev/null 2>&1
kicad-cli pcb export drill -o fab/gerber/ --format excellon --excellon-separate-th $P >/dev/null 2>&1
kicad-cli sch export pdf -o fab/PixelCtl8_Schaltplan.pdf PixelCtl8/PixelCtl8.kicad_sch >/dev/null 2>&1
kicad-cli pcb export pdf -l "F.Cu,F.Silkscreen,Edge.Cuts" -o fab/PixelCtl8_Bestueckung.pdf $P >/dev/null 2>&1
kicad-cli pcb export svg -l "F.Cu,F.Silkscreen,Edge.Cuts" --page-size-mode 2 --exclude-drawing-sheet -o /tmp/front.svg $P >/dev/null 2>&1
kicad-cli pcb export svg -l "B.Cu,Edge.Cuts" --page-size-mode 2 --exclude-drawing-sheet -o /tmp/back.svg $P >/dev/null 2>&1
rsvg-convert -w 2000 -b white /tmp/front.svg -o fab/Vorschau_Oberseite.png
rsvg-convert -w 2000 -b white /tmp/back.svg -o fab/Vorschau_Unterseite.png
(cd fab/gerber && zip -q ../PixelCtl8_Gerber_JLCPCB.zip *)
cp /tmp/drc.rpt fab/DRC_Report.txt
kicad-cli pcb export pos --format csv --units mm --smd-only --side front -o fab/PixelCtl8_Bestueckung_SMD.csv $P >/dev/null 2>&1
python3 /home/claude/gen/bom.py fab/PixelCtl8_BOM.csv
python3 /home/claude/gen/jlc.py fab/PixelCtl8_Bestueckung_SMD.csv fab/JLCPCB_BOM.csv fab/JLCPCB_CPL.csv
