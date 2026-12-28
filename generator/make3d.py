"""Data for the three.js 3D viewer: VRML models -> JSON meshes, footprint placements, board textures."""
import json, os, re, subprocess, sys
import numpy as np, cv2
import pcbnew as P

OUT = sys.argv[1]
MODELDIR = "/tmp/p3d/usr/share/kicad/3dmodels"
BOARDS = {"base": "/home/claude/out", "V1": "/home/claude/out_V1", "V4": "/home/claude/out_V4", "V5": "/home/claude/out_V5", "PWR": "/home/claude/out_PWR", "PWR4": "/home/claude/out_PWR4"}
ONLY = os.environ.get("ONLY", "").split()      # z. B. ONLY=V5: nur diese Platine neu, Rest aus OUT uebernehmen
PX = 10            # texture pixels per mm
os.makedirs(OUT, exist_ok=True)


def parse_wrl(path):
    t = open(path).read()
    t = re.sub(r"#[^\n]*", "", t)
    mats, groups = {}, {}
    for m in re.finditer(r"DEF\s+(\S+)\s+Material\s*\{(.*?)\}", t, re.S):
        c = re.search(r"diffuseColor\s+([-\d.e]+)\s+([-\d.e]+)\s+([-\d.e]+)", m.group(2))
        mats[m.group(1)] = tuple(round(float(v), 3) for v in c.groups()) if c else (0.6, 0.6, 0.6)
    # shapes with geometry
    for s in re.split(r"\bShape\s*\{", t)[1:]:
        if "IndexedFaceSet" not in s:
            continue
        mm = re.search(r"material\s+(?:DEF\s+(\S+)\s+Material|USE\s+(\S+))", s)
        name = (mm.group(1) or mm.group(2)) if mm else None
        col = mats.get(name, (0.6, 0.6, 0.6))
        pts = re.search(r"point\s*\[(.*?)\]", s, re.S)
        idx = re.search(r"coordIndex\s*\[(.*?)\]", s, re.S)
        if not pts or not idx:
            continue
        p = np.array([float(v) for v in re.split(r"[\s,]+", pts.group(1).strip()) if v], np.float32).reshape(-1, 3) * 2.54
        ii = [int(v) for v in re.split(r"[\s,]+", idx.group(1).strip()) if v]
        tris, poly = [], []
        for v in ii:
            if v < 0:
                for k in range(1, len(poly) - 1):
                    tris += [poly[0], poly[k], poly[k + 1]]
                poly = []
            else:
                poly.append(v)
        g = groups.setdefault(col, {"p": [], "i": [], "n": 0})
        g["i"] += [x + g["n"] for x in tris]
        g["p"].append(p)
        g["n"] += len(p)
    out = []
    for col, g in groups.items():
        p = np.concatenate(g["p"]) if g["p"] else np.zeros((0, 3))
        out.append({"c": col, "p": [round(float(v), 3) for v in p.ravel()], "i": g["i"]})
    return out


def texture(board, side, path):
    """Black solder mask, HASL pads, white silk, dark drill holes."""
    bb = P.LoadBoard(board).GetBoardEdgesBoundingBox()
    W, H = round(P.ToMM(bb.GetWidth())), round(P.ToMM(bb.GetHeight()))
    w, h = W * PX, H * PX
    RW = 2400
    def render(layers):
        subprocess.run(["kicad-cli", "pcb", "export", "svg", "-l", layers, "--black-and-white",
                        "--page-size-mode", "2", "--exclude-drawing-sheet", "-o", "/tmp/l.svg", board],
                       check=True, capture_output=True)
        subprocess.run(["rsvg-convert", "-w", str(RW), "-b", "white", "/tmp/l.svg", "-o", "/tmp/l.png"], check=True)
        return cv2.imread("/tmp/l.png", cv2.IMREAD_GRAYSCALE) < 128
    e = render("Edge.Cuts")
    ys, xs = np.where(e)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()     # outer edge of the outline stroke
    def layer(name):
        g = render(name)[y0:y1 + 1, x0:x1 + 1].astype(np.uint8) * 255
        return cv2.resize(g, (w, h), interpolation=cv2.INTER_AREA) > 127
    s = "F" if side == "top" else "B"
    cu, mask, silk = layer(f"{s}.Cu"), layer(f"{s}.Mask"), layer(f"{s}.Silkscreen") if s == "F" else None
    img = np.zeros((h, w, 3), np.uint8)
    img[:] = (24, 24, 24)                      # bare laminate under black mask (BGR)
    img[cu] = (52, 52, 52)                     # copper under mask
    img[mask & cu] = (196, 200, 202)           # exposed copper, HASL
    if silk is not None:
        img[silk & ~mask] = (235, 235, 235)
    b = P.LoadBoard(board)
    holes = []
    for fp in b.GetFootprints():
        for pd in fp.Pads():
            if pd.GetDrillSize().x > 0:
                holes.append((pd.GetPosition(), max(pd.GetDrillSize().x, pd.GetDrillSize().y)))
    for t in b.GetTracks():
        if t.Type() == P.PCB_VIA_T:
            holes.append((t.GetPosition(), t.GetDrillValue()))
    for pos, d in holes:
        cv2.circle(img, (int(P.ToMM(pos.x) * PX), int(P.ToMM(pos.y) * PX)), max(1, int(P.ToMM(d) / 2 * PX)), (8, 8, 8), -1, cv2.LINE_AA)
    if side == "bottom":
        img = img[:, ::-1]                     # as seen from below
    cv2.imwrite(path, img, [cv2.IMWRITE_JPEG_QUALITY, 82])


PROC = {"WT32-ETH01_Socket": "wt32", "Fuseholder_Blade_ATO_Littelfuse_Pudenz_2_Pin": "fuse",
        "TerminalBlock_Dinkle_DT-55-B01X-02_P10.00mm": "dinkle", "USB_C_Receptacle_HRO_TYPE-C-31-M-12": "usbc",
        "TI_WSON-12_DRR0012E": "wson", "Pololu_S13VxF5": "pololu", "OLED_0.96_I2C_4Pin": "oled"}
models, boards = {}, {}
if ONLY:
    models, boards = json.load(open(f"{OUT}/models.json")), json.load(open(f"{OUT}/boards.json"))
for key, d in BOARDS.items():
    if ONLY and key not in ONLY:
        continue
    pcb = f"{d}/PixelPower10/PixelPower10.kicad_pcb" if key == "PWR" else f"{d}/PixelPower4/PixelPower4.kicad_pcb" if key == "PWR4" else f"{d}/PixelCtl8/PixelCtl8.kicad_pcb"
    b = P.LoadBoard(pcb)
    fps = []
    for fp in b.GetFootprints():
        name = fp.GetFPID().GetLibItemName().wx_str() if hasattr(fp.GetFPID().GetLibItemName(), "wx_str") else str(fp.GetFPID().GetLibItemName())
        pos = fp.GetPosition()
        e = {"ref": fp.GetReference(), "val": fp.GetValue(), "x": round(P.ToMM(pos.x), 3), "y": round(P.ToMM(pos.y), 3),
             "r": fp.GetOrientationDegrees()}
        if name in PROC:
            e["proc"] = PROC[name]
        if name.startswith("DIP-20"):
            e["chip"] = True
        for m in fp.Models():
            rel = re.sub(r"\$\{KICAD\d_3DMODEL_DIR\}/", "", m.m_Filename)
            f = os.path.join(MODELDIR, rel)
            k = os.path.basename(rel)[:-4]
            if k in models or os.path.exists(f):
                if k not in models:
                    models[k] = parse_wrl(f)
                e["m"] = k
        if "m" in e or "proc" in e:
            fps.append(e)
    texture(pcb, "top", f"{OUT}/{key}_top.jpg")
    texture(pcb, "bottom", f"{OUT}/{key}_bottom.jpg")
    boards[key] = fps
    print(key, len(fps), "parts")
json.dump(models, open(f"{OUT}/models.json", "w"), separators=(",", ":"))
json.dump(boards, open(f"{OUT}/boards.json", "w"), separators=(",", ":"))
print("models", len(models), os.path.getsize(f"{OUT}/models.json") // 1024, "KB")
