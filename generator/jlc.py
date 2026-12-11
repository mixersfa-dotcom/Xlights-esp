"""JLCPCB assembly files (SMD parts only): BOM (Comment, Designator, Footprint, LCSC Part #) and CPL."""
import csv, sys, collections
pos, out_bom, out_cpl = sys.argv[1:4]
rows = list(csv.DictReader(open(pos)))
with open(out_cpl, "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
    for r in rows:
        w.writerow([r["Ref"], f'{float(r["PosX"]):.4f}mm', f'{float(r["PosY"]):.4f}mm', "Top" if r["Side"] == "top" else "Bottom", f'{float(r["Rot"]) % 360:.0f}'])
g = collections.OrderedDict()
for r in rows:
    g.setdefault((r["Val"], r["Package"]), []).append(r["Ref"])
with open(out_bom, "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
    for (v, pk), refs in g.items():
        w.writerow([v, ",".join(refs), pk, ""])
