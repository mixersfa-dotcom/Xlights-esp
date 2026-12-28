"""Generate KiCad 7 project: symbol lib, footprint, schematic (label-connected)."""
import math, os, re, sys, uuid
sys.path.insert(0, os.path.dirname(__file__))
from design import PROJECT, WT32_PINS, parts, VARIANT

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
SYMDIR = "/usr/share/kicad/symbols"
import random
_rng = random.Random(int(os.environ.get("SEED", "0"))) if VARIANT in ("V5", "PWR", "PWR4") else None    # feste UUIDs
U = lambda: str(uuid.UUID(int=_rng.getrandbits(128), version=4) if _rng else uuid.uuid4())
ROOT = U()


def block(text, start):
    depth = 0
    i = start
    instr = False
    while True:
        c = text[i]
        if instr:
            if c == "\\":
                i += 1
            elif c == '"':
                instr = False
        elif c == '"':
            instr = True
        elif c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                return text[start:i + 1]
        i += 1


def lib_symbol(lib, name):
    if lib == "pixelctl":
        return {"WT32-ETH01": wt32_symbol, "LM74800": lm74800_symbol, "S13V10F5": s13v_symbol}[name]()
    t = open(f"{SYMDIR}/{lib}.kicad_sym").read()
    m = re.search(r'\n  \(symbol "%s"' % re.escape(name), t)
    return block(t, m.start() + 3)


def wt32_symbol():
    pins = []
    for n, (nm, typ) in WT32_PINS.items():
        if n <= 13:
            x, y, a = -15.24, 15.24 - (n - 1) * 2.54, 0
        else:
            x, y, a = 15.24, -15.24 + (n - 14) * 2.54, 180
        pins.append(f'(pin {typ} line (at {x} {y:.2f} {a}) (length 2.54) '
                    f'(name "{nm}" (effects (font (size 1.27 1.27)))) '
                    f'(number "{n}" (effects (font (size 1.27 1.27)))))')
    return f'''(symbol "WT32-ETH01" (pin_names (offset 1.016)) (in_bom yes) (on_board yes)
    (property "Reference" "U" (at 0 19.05 0) (effects (font (size 1.27 1.27))))
    (property "Value" "WT32-ETH01" (at 0 -19.05 0) (effects (font (size 1.27 1.27))))
    (property "Footprint" "pixelctl:WT32-ETH01_Socket" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (property "Datasheet" "https://github.com/egnor/wt32-eth01" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (symbol "WT32-ETH01_0_1" (rectangle (start -12.7 17.78) (end 12.7 -17.78) (stroke (width 0.254) (type default)) (fill (type background))))
    (symbol "WT32-ETH01_1_1"
      {chr(10).join(pins)}
    )
  )'''


def box_symbol(name, ref, fp, ds, left, right, w, h):
    pins = []
    for side, lst in ((0, left), (180, right)):
        for i, (n, nm, typ) in enumerate(lst):
            pins.append(f'(pin {typ} line (at {-w - 2.54 if side == 0 else w + 2.54:.2f} {h - 2.54 - i * 2.54:.2f} {side}) (length 2.54) '
                        f'(name "{nm}" (effects (font (size 1.27 1.27)))) (number "{n}" (effects (font (size 1.27 1.27)))))')
    e = "(effects (font (size 1.27 1.27))"
    return f'''(symbol "{name}" (pin_names (offset 1.016)) (in_bom yes) (on_board yes)
    (property "Reference" "{ref}" (at 0 {h + 1.27} 0) {e}))
    (property "Value" "{name}" (at 0 {-h - 1.27} 0) {e}))
    (property "Footprint" "{fp}" (at 0 0 0) {e} hide))
    (property "Datasheet" "{ds}" (at 0 0 0) {e} hide))
    (symbol "{name}_0_1" (rectangle (start {-w} {h}) (end {w} {-h}) (stroke (width 0.254) (type default)) (fill (type background))))
    (symbol "{name}_1_1"
      {chr(10).join(pins)}
    )
  )'''


def lm74800_symbol():
    from design_v5 import LM_PINS as L
    g = lambda ns: [(n, *L[n]) for n in ns]
    return box_symbol("LM74800", "U", "pixelctl:TI_WSON-12_DRR0012E", "https://www.ti.com/lit/gpn/lm7480-q1", g(range(1, 7)), g((12, 11, 10, 9, 8, 7, 13)), 10.16, 10.16)


def s13v_symbol():
    return box_symbol("S13V10F5", "PS", "pixelctl:Pololu_S13VxF5", "https://www.pololu.com/product/4083",
                      [(1, "VIN", "power_in"), (2, "GND", "power_in")], [(3, "VOUT", "passive")], 7.62, 5.08)


PIN_RE = re.compile(r'\(pin \S+ \S+ \(at ([-\d.]+) ([-\d.]+) ?([-\d.]*)\).*?\(number "([^"]+)"', re.S)

parts_ = parts()
libsyms = {}
pinpos = {}
for p in parts_:
    key = f'{p["lib"]}:{p["sym"]}'
    if key not in libsyms:
        raw = lib_symbol(p["lib"], p["sym"])
        pinpos[key] = {m.group(4): (float(m.group(1)), float(m.group(2)), float(m.group(3) or 0))
                       for m in PIN_RE.finditer(raw)}
        libsyms[key] = raw.replace(f'(symbol "{p["sym"]}"', f'(symbol "{key}"', 1)

# write project symbol lib
with open(f"{OUT}/pixelctl.kicad_sym", "w") as f:
    f.write('(kicad_symbol_lib (version 20220914) (generator kicad_symbol_editor)\n  '
            + wt32_symbol() + ("\n  " + lm74800_symbol() + "\n  " + s13v_symbol() if VARIANT == "V5" else "") + "\n)\n")

items = []
nets_check = {}
f2 = lambda v: f"{v:.2f}"
for p in parts_:
    key = f'{p["lib"]}:{p["sym"]}'
    sx, sy = p["pos"]
    r = p["rot"]
    pu = U()
    p["uuid"] = pu
    is_pwr = p["ref"].startswith("#")
    pins_txt = "".join(f'\n    (pin "{n}" (uuid {U()}))' for n in pinpos[key])
    hide_fp = "hide"
    items.append(f'''  (symbol (lib_id "{key}") (at {f2(sx)} {f2(sy)} {r}) (unit 1)
    (in_bom {"no" if is_pwr else "yes"}) (on_board {"no" if is_pwr else "yes"}) (dnp no) (fields_autoplaced)
    (uuid {pu})
    (property "Reference" "{p["ref"]}" (at {f2(sx)} {f2(sy - 8.89)} 0) (effects (font (size 1.27 1.27)){" hide" if is_pwr else ""}))
    (property "Value" "{p["value"]}" (at {f2(sx)} {f2(sy + 8.89 if not p["lib"]=="pixelctl" else sy+22.86)} 0) (effects (font (size 1.27 1.27))))
    (property "Footprint" "{p["fp"]}" (at {f2(sx)} {f2(sy)} 0) (effects (font (size 1.27 1.27)) {hide_fp}))
    (property "Datasheet" "~" (at {f2(sx)} {f2(sy)} 0) (effects (font (size 1.27 1.27)) hide)){pins_txt}
    (instances (project "{PROJECT}" (path "/{ROOT}" (reference "{p["ref"]}") (unit 1))))
  )''')
    for n, (px, py, pa) in pinpos[key].items():
        net = p["pins"].get(int(n)) if n.isdigit() else p["pins"].get(n)
        c, s = math.cos(math.radians(r)), math.sin(math.radians(r))
        xr, yr = px * c - py * s, px * s + py * c
        X, Y = round(sx + xr, 2), round(sy - yr, 2)
        if net is None:
            if not is_pwr and p["lib"] != "Mechanical":
                items.append(f'  (no_connect (at {f2(X)} {f2(Y)}) (uuid {U()}))')
            continue
        la = (int(pa) + r + 180) % 360
        just = "right" if la in (180, 270) else "left"
        items.append(f'  (label "{net}" (at {f2(X)} {f2(Y)} {la}) (fields_autoplaced)\n'
                     f'    (effects (font (size 1.27 1.27)) (justify {just} bottom)) (uuid {U()}))')
        nets_check.setdefault(net, []).append(f'{p["ref"]}.{n}')

texts = [
    ("8-Port Pixel Controller V5  -  5 V oder 12 V, waehlbar mit J5" if VARIANT == "V5" else "8-Port 12V Pixel Controller  -  WT32-ETH01 (ESP32 + Ethernet), 74HCT245 Pegelwandler, 8x ATO-Sicherung", 20.32, 17.78, 2.5),
    ({"base": "", "V1": "Verpolungsschutz V1: Hauptsicherung F9 (30A) + TVS D13 (SMCJ15A). Bei Verpolung leitet D13 und F9 loest aus.",
      "V4": "Verpolungsschutz V4: Ideal-Diode LM74700-Q1 + 2x N-FET (IRFB7430) parallel im Pluspfad, TVS D13 am Ausgang.",
      "V5": "Einspeisung je Bank: 25-A-Sicherung, LM74800-Q1 mit 2x N-FET (Verpolung + Ueberspannung). Spannungswahl J5: beide Bruecken offen = 5 V (Abschaltung ca. 6,2 V), beide gesteckt = 12 V (ca. 14,8 V). RTN-Pad des LM74800 bleibt offen!", "PWR": "", "PWR4": ""}[VARIANT] or " ", 20.32, 241.3, 1.5),
    ("USB-C: CH340C (3,3V) an UART0, Auto-Reset ueber DTR/RTS. VBUS und Regler-5V per Schottky-Diode ODER-verknuepft.", 20.32, 129.54, 1.5),
    (("Ganze Platine 5 V ODER 12 V. Einspeisung A = Port 1-4, B = Port 5-8.  Ports: Pin1 = +V (abgesichert)" if VARIANT == "V5" else "Ports: Pin1 = +12V (abgesichert)") + ", Pin2 = DATA (5V), Pin3 = GND.  GPIO-Zuordnung: P1 IO15, P2 IO14, P3 IO12, P4 IO4, P5 IO2, P6 IO5, P7 IO33, P8 IO32", 20.32, 124.46, 1.5),
]
if VARIANT == "PWR":
    texts = [("PixelPower10  -  Einspeiseplatine: 1 Netzteil, 10 abgesicherte Ausgaenge", 20.32, 17.78, 2.5),
             ("Bestueckung fuer 5 V ODER 12 V: siehe README. Dauerstrom gesamt max. 24 A, je Ausgang max. 5 A.", 20.32, 24.13, 1.8)]
if VARIANT == "PWR4":
    texts = [("PixelPower4  -  Injektor 4 Kanaele: DATA und GND durchgeschleift, Plus neu eingespeist", 20.32, 17.78, 2.5),
             ("5 V oder 12 V, gleiche Bestueckung. Dauerstrom gesamt max. 20 A, je Kanal max. 5 A. IN Pin 1 (+) ist absichtlich offen.", 20.32, 24.13, 1.8)]
for t, x, y, s in texts:
    items.append(f'  (text "{t}" (at {x} {y} 0) (effects (font (size {s} {s})) (justify left bottom)) (uuid {U()}))')

sch = f'''(kicad_sch (version 20230121) (generator eeschema)
  (uuid {ROOT})
  (paper "{"A2" if VARIANT == "V5" else "A3"}")
  (title_block (title "{"PixelPower4 Injektor mit Datendurchgang" if VARIANT == "PWR4" else "PixelPower10 Einspeiseplatine" if VARIANT == "PWR" else "8-Port Pixel Controller, 5V oder 12V" if VARIANT == "V5" else "8-Port 12V Pixel Controller"}") (rev "{"1.0" if VARIANT in ("PWR", "PWR4") else "2.2-V5" if VARIANT == "V5" else "1.0"}") (date "{"2026-12-27" if VARIANT == "PWR4" else "2026-12-28" if VARIANT == "V5" else "2026-12-26" if VARIANT == "PWR" else "2026-12-11"}"))
  (lib_symbols
{chr(10).join("    " + v for v in libsyms.values())}
  )
{chr(10).join(items)}
  (sheet_instances (path "/" (page "1")))
)
'''
open(f"{OUT}/{PROJECT}.kicad_sch", "w").write(sch)

open(f"{OUT}/sym-lib-table", "w").write(
    '(sym_lib_table\n  (lib (name "pixelctl")(type "KiCad")(uri "${KIPRJMOD}/pixelctl.kicad_sym")(options "")(descr ""))\n)\n')
open(f"{OUT}/fp-lib-table", "w").write(
    '(fp_lib_table\n  (lib (name "pixelctl")(type "KiCad")(uri "${KIPRJMOD}/pixelctl.pretty")(options "")(descr ""))\n)\n')

# uuids for PCB linkage
import json
json.dump({p["ref"]: p["uuid"] for p in parts_}, open(f"{OUT}/.uuids.json", "w"))
json.dump(nets_check, open(f"{OUT}/.nets.json", "w"), indent=0)
print("symbols:", len(parts_), "nets:", len(nets_check))
