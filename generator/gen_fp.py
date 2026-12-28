"""WT32-ETH01 socket footprint (2x13, 22.86 mm row spacing), own drawing."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from design import WT32_PINS, VARIANT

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
    pass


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

if VARIANT == "V5":
    # TI DRR0012E: Pads 0.62 x 0.25, Reihenabstand 2.78, Raster 0.5; Pad 13 = RTN (offen)
    L = ['(footprint "TI_WSON-12_DRR0012E" (version 20221018) (generator pcbnew) (layer "F.Cu")',
         '  (descr "TI WSON-12 3x3mm P0.5mm DRR0012E, exposed pad RTN must stay floating")', '  (attr smd)',
         '  (fp_text reference "REF**" (at 0 -2.6) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))',
         '  (fp_text value "LM74800-Q1" (at 0 2.6) (layer "F.Fab") (effects (font (size 0.6 0.6) (thickness 0.1))))']
    for n in range(1, 13):
        x, y = (-1.39, -1.25 + 0.5 * (n - 1)) if n < 7 else (1.39, 1.25 - 0.5 * (n - 7))
        L.append(f'  (pad "{n}" smd roundrect (at {x} {y}) (size 0.62 0.25) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.2) (solder_mask_margin 0.03))')
    L.append('  (pad "13" smd rect (at 0 0) (size 1.3 2.5) (layers "F.Cu" "F.Mask") (solder_mask_margin 0.05))')
    for y in (-0.62, 0.62):
        L.append(f'  (pad "" smd rect (at 0 {y}) (size 1.15 1.05) (layers "F.Paste"))')
    L += [rect("F.Fab", -1.5, -1.5, 1.5, 1.5, 0.1), rect("F.CrtYd", -1.95, -1.75, 1.95, 1.75, 0.05),
          '  (fp_line (start -1.5 -1.72) (end 1.5 -1.72) (stroke (width 0.16) (type solid)) (layer "F.SilkS"))',
          '  (fp_line (start -1.5 1.72) (end 1.5 1.72) (stroke (width 0.16) (type solid)) (layer "F.SilkS"))',
          '  (fp_circle (center -2.1 -1.75) (end -1.98 -1.75) (stroke (width 0.2) (type solid)) (fill solid) (layer "F.SilkS"))', ')']
    open(out + "/TI_WSON-12_DRR0012E.kicad_mod", "w").write("\n".join(L) + "\n")
    # OLED 0,96" SSD1306 (128x64, I2C, 4-polig): Modul 27,3 x 27,8 mm, gesteckt; darunter duerfen flache Teile sitzen
    L = ['(footprint "OLED_0.96_I2C_4Pin" (version 20221018) (generator pcbnew) (layer "F.Cu")',
         '  (descr "OLED 128x64 I2C module, pin order GND VCC SCL SDA")', '  (attr through_hole)',
         '  (fp_text reference "REF**" (at -4 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))',
         '  (fp_text value "OLED" (at 3.81 14) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))']
    for i, nm in enumerate(("GND", "VCC", "SCL", "SDA")):
        L.append(f'  (pad "{i + 1}" thru_hole {"rect" if i == 0 else "oval"} (at {2.54 * i:.2f} 0) (size 1.7 1.7) (drill 1.0) (layers "*.Cu" "*.Mask"))')
        L.append(f'  (fp_text user "{nm}" (at {2.54 * i:.2f} 2.1) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.14))))')
    L += [rect("F.SilkS", -9.84, -1.5, 17.46, 26.3, 0.16), rect("F.Fab", -9.84, -1.5, 17.46, 26.3, 0.1), rect("F.CrtYd", -1.8, -1.8, 9.42, 1.8, 0.05),
          '  (fp_text user "OLED 128x64" (at 3.81 12) (layer "F.SilkS") (effects (font (size 1.2 1.2) (thickness 0.18))))', ')']
    open(out + "/OLED_0.96_I2C_4Pin.kicad_mod", "w").write("\n".join(L) + "\n")
    # Pololu S13V10F5: 1x3 RM2.54, Platine 8.9 x 12.1 mm; Reihenfolge VIN-GND-VOUT
    L = ['(footprint "Pololu_S13VxF5" (version 20221018) (generator pcbnew) (layer "F.Cu")',
         '  (descr "Pololu S13V10F5/S13V15F5/S13V20F5 step-up/step-down 5V, 1x3 P2.54mm")', '  (attr through_hole)',
         '  (fp_text reference "REF**" (at 2.54 -5) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))',
         '  (fp_text value "S13V10F5" (at 2.54 -7) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))']
    for i in range(3):
        L.append(f'  (pad "{i + 1}" thru_hole {"rect" if i == 0 else "oval"} (at {2.54 * i:.2f} 0) (size 1.8 1.8) (drill 1.02) (layers "*.Cu" "*.Mask"))')
    L += [rect("F.SilkS", -1.95, -10.85, 7.03, 1.35, 0.16), rect("F.Fab", -1.91, -10.8, 6.99, 1.3, 0.1), rect("F.CrtYd", -2.2, -11.1, 7.28, 1.6, 0.05), ')']
    open(out + "/Pololu_S13VxF5.kicad_mod", "w").write("\n".join(L) + "\n")
