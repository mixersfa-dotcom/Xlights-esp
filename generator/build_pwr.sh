#!/bin/bash
# PixelPower10 (Standard) oder PixelPower4 (VARIANT=PWR4): Schaltplan, Platine, Fertigungsdaten
set -e
cd /home/claude; export VARIANT=${VARIANT:-PWR} SEED=0; O=${OUT:-out_$VARIANT}; N=PixelPower10; [ $VARIANT = PWR4 ] && N=PixelPower4; P=$O/PixelCtl8/$N.kicad_pcb
rm -rf $O; mkdir -p $O/PixelCtl8 $O/fab/gerber
python3 gen/gen_sch.py $O/PixelCtl8 >/dev/null
rm -f $O/PixelCtl8/pixelctl.kicad_sym $O/PixelCtl8/*-lib-table
kicad-cli sch export netlist -o /tmp/net_pwr.xml --format kicadxml $O/PixelCtl8/$N.kicad_sch >/dev/null 2>&1
/usr/bin/python3 gen/gen_pcb_$(echo $VARIANT | tr A-Z a-z).py $O/PixelCtl8 /tmp/net_pwr.xml
grep -E "^\*\* Found" /tmp/drc_pwr.rpt; grep -E "^\[" /tmp/drc_pwr.rpt | sed 's/\].*//' | sort | uniq -c
cd $O; mv PixelCtl8 $N; P=$N/$N.kicad_pcb
kicad-cli pcb export gerbers -o fab/gerber/ -l "F.Cu,B.Cu,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts" --subtract-soldermask $P >/dev/null 2>&1
kicad-cli pcb export drill -o fab/gerber/ --format excellon --excellon-separate-th $P >/dev/null 2>&1
kicad-cli sch export pdf -o fab/${N}_Schaltplan.pdf $N/$N.kicad_sch >/dev/null 2>&1
kicad-cli pcb export pdf -l "F.Cu,F.Silkscreen,Edge.Cuts" -o fab/${N}_Bestueckung.pdf $P >/dev/null 2>&1
for s in "F.Cu,F.Silkscreen,Edge.Cuts:Oberseite" "B.Cu,Edge.Cuts:Unterseite"; do
  kicad-cli pcb export svg -l "${s%%:*}" --page-size-mode 2 --exclude-drawing-sheet -o /tmp/p.svg $P >/dev/null 2>&1
  rsvg-convert -w 1800 -b white /tmp/p.svg -o fab/Vorschau_${s##*:}.png; done
(cd fab/gerber && zip -q ../${N}_Gerber_JLCPCB.zip *); cp /tmp/drc_pwr.rpt fab/DRC_Report.txt
python3 /home/claude/gen/bom.py fab/${N}_BOM.csv
