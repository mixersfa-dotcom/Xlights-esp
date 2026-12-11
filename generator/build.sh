#!/bin/bash
set -e
cd /home/claude
python3 gen/gen_sch.py out/PixelCtl8 > /dev/null
python3 gen/gen_fp.py out/PixelCtl8 > /dev/null
kicad-cli sch export netlist -o /tmp/net.xml --format kicadxml out/PixelCtl8/PixelCtl8.kicad_sch > /dev/null 2>&1
/usr/bin/python3 gen/gen_pcb.py out/PixelCtl8 /tmp/net.xml place | tail -1
cp out/PixelCtl8/PixelCtl8.kicad_pcb /tmp/placed.kicad_pcb
gen/drive.sh out/PixelCtl8/PixelCtl8.kicad_pcb /tmp/placed.kicad_pcb
/usr/bin/python3 gen/gen_pcb.py out/PixelCtl8 /tmp/net.xml finish
/usr/bin/python3 -c "
import pcbnew as P
b = P.LoadBoard('out/PixelCtl8/PixelCtl8.kicad_pcb')
P.WriteDRCReport(b, '/tmp/drc.rpt', P.EDA_UNITS_MILLIMETRES, True)"
grep -E "^\*\* Found" /tmp/drc.rpt; grep -E "^\[" /tmp/drc.rpt | sed 's/\].*//' | sort | uniq -c
