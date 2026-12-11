"""WT32-ETH01 socket footprint (2x13, 22.86 mm row spacing), own drawing."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from design import WT32_PINS

out = sys.argv[1] + "/pixelctl.pretty"
os.makedirs(out, exist_ok=True)
L = ['(footprint "WT32-ETH01_Socket" (version 20221018) (generator pcbnew) (layer "F.Cu")',
     '  (descr "WT32-ETH01 ESP32 Ethernet module on 2x 1x13 female headers, 2.54mm pitch, 22.86mm row spacing")',
     '  (tags "WT32-ETH01 ESP32 Ethernet LAN8720")',
     '  (attr through_hole)',
     '  (fp_text reference "REF**" (at 0 -29.5) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))',
     '  (fp_text value "WT32-ETH01" (at 0 0 90) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))']
for n, (nm, _) in WT32_PINS.items():
    if n <= 13:
        x, y = -11.43, -19.05 + (n - 1) * 2.54
    else:
        x, y = 11.43, 11.43 - (n - 14) * 2.54
    shape = "rect" if n == 1 else "oval"
    L.append(f'  (pad "{n}" thru_hole {shape} (at {x} {y:.2f}) (size 1.7 1.7) (drill 1.0) (layers "*.Cu" "*.Mask"))')
    lx = x + (2.2 if x < 0 else -2.2)
    lab = nm.replace("_TXD0", "").replace("_RXD0", "").replace("CLK_EN", "CKEN")
    L.append(f'  (fp_text user "{lab}" (at {lx:.2f} {y:.2f} 90) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12)) (justify {"left" if x < 0 else "right"})))')


def rect(layer, x1, y1, x2, y2, w):
    return f'  (fp_rect (start {x1} {y1}) (end {x2} {y2}) (stroke (width {w}) (type solid)) (fill none) (layer "{layer}"))'


L += [rect("F.SilkS", -13.11, -27.61, 13.11, 27.61, 0.12),
      rect("F.Fab", -13, -27.5, 13, 27.5, 0.1),
      rect("F.Fab", -8.89, 12.7, 8.89, 35.56, 0.1),
      '  (fp_poly (pts (xy -13.25 -27.75) (xy 13.25 -27.75) (xy 13.25 27.75) (xy 9.14 27.75) (xy 9.14 35.81) (xy -9.14 35.81) (xy -9.14 27.75) (xy -13.25 27.75)) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))',
      '  (fp_text user "ANTENNE" (at 0 -24.5) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))',
      '  (fp_text user "RJ45" (at 0 24.5) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))',
      '  (fp_text user "${REFERENCE}" (at 0 0 90) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))',
      ')']
open(out + "/WT32-ETH01_Socket.kicad_mod", "w").write("\n".join(L) + "\n")
print("ok")
