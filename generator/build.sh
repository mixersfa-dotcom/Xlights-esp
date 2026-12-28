#!/bin/bash
set -e
cd /home/claude
[ "$VARIANT" = V5 ] && export SEED=${SEED:-11}   # V5: Startwert fuers Routing; Ergebnis immer per DRC pruefen, sonst anderen SEED nehmen
python3 gen/gen_sch.py ${OUT:-out}/PixelCtl8 > /dev/null
python3 gen/gen_fp.py ${OUT:-out}/PixelCtl8 > /dev/null
kicad-cli sch export netlist -o /tmp/net.xml --format kicadxml ${OUT:-out}/PixelCtl8/PixelCtl8.kicad_sch > /dev/null 2>&1
/usr/bin/python3 gen/gen_pcb.py ${OUT:-out}/PixelCtl8 /tmp/net.xml place | tail -1
cp ${OUT:-out}/PixelCtl8/PixelCtl8.kicad_pcb /tmp/placed.kicad_pcb
gen/drive.sh ${OUT:-out}/PixelCtl8/PixelCtl8.kicad_pcb /tmp/placed.kicad_pcb
/usr/bin/python3 gen/gen_pcb.py ${OUT:-out}/PixelCtl8 /tmp/net.xml finish
/usr/bin/python3 -c "
import pcbnew as P
b = P.LoadBoard('${OUT:-out}/PixelCtl8/PixelCtl8.kicad_pcb')
P.WriteDRCReport(b, '/tmp/drc.rpt', P.EDA_UNITS_MILLIMETRES, True)"
if [ "$VARIANT" = V5 ]; then /usr/bin/python3 gen/cleanup.py ${OUT:-out}/PixelCtl8/PixelCtl8.kicad_pcb /tmp/drc.rpt; fi
grep -E "^\*\* Found" /tmp/drc.rpt; grep -E "^\[" /tmp/drc.rpt | sed 's/\].*//' | sort | uniq -c
