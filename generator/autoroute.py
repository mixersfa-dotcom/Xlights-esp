"""Grid autorouter for the generated board (uses librouter.so)."""
import ctypes, math, os, sys
import numpy as np, cv2
import pcbnew as P

PCBF = sys.argv[1]
SRC = sys.argv[3] if len(sys.argv) > 3 else PCBF
PREF = int(os.environ.get("PREF", "6"))
RES, CLR, VIA_D, VIA_DRILL = 0.2, 0.25, 0.8, 0.4
b = P.LoadBoard(SRC)
bb = b.GetBoardEdgesBoundingBox()
BW, BH = P.ToMM(bb.GetWidth()), P.ToMM(bb.GetHeight())
GW, GH = int(BW / RES) + 1, int(BH / RES) + 1
lib = ctypes.CDLL(os.path.join(os.path.dirname(__file__), "librouter.so"))
u8p = np.ctypeslib.ndpointer(np.uint8, flags="C")
lib.route.argtypes = [u8p, u8p, u8p, u8p, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
                      ctypes.c_int, ctypes.c_int, np.ctypeslib.ndpointer(np.int32, flags="C"), ctypes.c_int]
g = lambda v: v / RES                       # mm -> grid (float)
LAYERS = [P.F_Cu, P.B_Cu]

netmap = np.zeros((2, GH, GW), np.int32)
keep = np.zeros((2, GH, GW), np.uint8)
padmask = {}                                 # pad id -> (2,GH,GW) bool


def disk(r):
    r = max(int(math.ceil(r)), 0)
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def draw_pad(img, pad, val, grow=0.0):
    c = pad.GetPosition(); cx, cy = g(P.ToMM(c.x)), g(P.ToMM(c.y))
    sx, sy = P.ToMM(pad.GetSize().x) + 2 * grow, P.ToMM(pad.GetSize().y) + 2 * grow
    if pad.GetAttribute() == P.PAD_ATTRIB_NPTH:
        sx = sy = P.ToMM(pad.GetDrillSize().x) + 2 * grow
    a = math.radians(-pad.GetOrientationDegrees())
    sh = pad.GetShape()
    S = 8  # subpixel shift
    if sh == P.PAD_SHAPE_CIRCLE or (sh == P.PAD_SHAPE_OVAL and abs(sx - sy) < 1e-3) or pad.GetAttribute() == P.PAD_ATTRIB_NPTH:
        cv2.circle(img, (int(cx * S), int(cy * S)), int(g(sx / 2) * S), val, -1, shift=3)
    elif sh == P.PAD_SHAPE_OVAL:
        L = abs(sx - sy) / 2; w = min(sx, sy)
        dx, dy = (L, 0) if sx > sy else (0, L)
        rx, ry = dx * math.cos(a) - dy * math.sin(a), dx * math.sin(a) + dy * math.cos(a)
        p1 = (int((cx + g(rx)) * S), int((cy + g(ry)) * S)); p2 = (int((cx - g(rx)) * S), int((cy - g(ry)) * S))
        cv2.line(img, p1, p2, val, max(1, int(round(g(w)))), shift=3)
        cv2.circle(img, p1, int(g(w / 2) * S), val, -1, shift=3); cv2.circle(img, p2, int(g(w / 2) * S), val, -1, shift=3)
    else:
        pts = []
        for ux, uy in ((-sx / 2, -sy / 2), (sx / 2, -sy / 2), (sx / 2, sy / 2), (-sx / 2, sy / 2)):
            rx, ry = ux * math.cos(a) - uy * math.sin(a), ux * math.sin(a) + uy * math.cos(a)
            pts.append((int((cx + g(rx)) * S), int((cy + g(ry)) * S)))
        cv2.fillPoly(img, [np.array(pts, np.int32)], val, shift=3)


pads = []
for fp in b.GetFootprints():
    for pad in fp.Pads():
        pads.append(pad)
        nc = pad.GetNetCode() if pad.GetNetCode() > 0 else -1
        m = np.zeros((GH, GW), np.uint8)
        draw_pad(m, pad, 1)
        on = [pad.IsOnLayer(l) for l in LAYERS] if pad.GetAttribute() != P.PAD_ATTRIB_NPTH else [True, True]
        pm = np.zeros((2, GH, GW), bool)
        for i in range(2):
            if on[i]:
                netmap[i][m > 0] = nc; pm[i] = m > 0
        padmask[id(pad)] = pm


def draw_track(L, pts, w, val):
    img = netmap[L].astype(np.int32)
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        cv2.line(netmap[L], (int(round(g(x1))), int(round(g(y1)))), (int(round(g(x2))), int(round(g(y2)))),
                 int(val), max(1, int(round(g(w)))))


hand = {}
hvias = {}
origmask = {k: v.copy() for k, v in padmask.items()}
for t in b.GetTracks():
    s, e = t.GetStart(), t.GetEnd()
    if t.Type() == P.PCB_VIA_T:
        hvias.setdefault(t.GetNetCode(), []).append((P.ToMM(s.x), P.ToMM(s.y)))
        for i in range(2):
            cv2.circle(netmap[i], (int(round(g(P.ToMM(s.x)))), int(round(g(P.ToMM(s.y))))), int(round(g(P.ToMM(t.GetWidth()) / 2))), t.GetNetCode(), -1)
        continue
    L = 0 if t.GetLayer() == P.F_Cu else 1
    seg = (L, P.ToMM(s.x), P.ToMM(s.y), P.ToMM(e.x), P.ToMM(e.y))
    hand.setdefault(t.GetNetCode(), []).append(seg)
    draw_track(L, [seg[1:3], seg[3:5]], P.ToMM(t.GetWidth()), t.GetNetCode())

# hand-routed stubs extend the pad they start from (router may connect anywhere on them)
def cell(x, y):
    return min(GH - 1, int(round(g(y)))), min(GW - 1, int(round(g(x))))
changed = True
while changed:
    changed = False
    for nc, segs in hand.items():
        npads = [p for p in pads if p.GetNetCode() == nc]
        for vx, vy in hvias.get(nc, []) if os.environ.get('VARIANT') == 'V5' else []:   # Handvia: Pad auf beiden Lagen erreichbar
            for p in npads:
                m = padmask[id(p)]; c = cell(vx, vy)
                if m[(0,) + c] != m[(1,) + c]:
                    m[(0,) + c] = m[(1,) + c] = True; changed = True
        for L, x1, y1, x2, y2 in segs:
            for p in npads:
                m = padmask[id(p)]
                if m[(L,) + cell(x1, y1)] or m[(L,) + cell(x2, y2)]:
                    tmp = np.zeros((GH, GW), np.uint8)
                    cv2.line(tmp, cell(x1, y1)[::-1], cell(x2, y2)[::-1], 1, 1)
                    if not np.all(m[L][tmp > 0]):
                        m[L] |= tmp > 0; changed = True
                    break


def snap(pad, L, y, x):
    if origmask[id(pad)][L, y, x]:
        c = pad.GetPosition(); return (P.ToMM(c.x), P.ToMM(c.y))
    px, py = float(x) * RES, float(y) * RES
    best = None
    for sL, x1, y1, x2, y2 in hand.get(pad.GetNetCode(), []):
        dx, dy = x2 - x1, y2 - y1
        t = 0 if dx == dy == 0 else max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)))
        q = (x1 + t * dx, y1 + t * dy); d = (q[0] - px) ** 2 + (q[1] - py) ** 2
        if best is None or d < best[0]:
            best = (d, q)
    return best[1]

for z in b.Zones():
    if not z.GetIsRuleArea():
        continue
    ol = z.Outline().Outline(0)
    pts = np.array([[int(g(P.ToMM(ol.CPoint(i).x)) * 8), int(g(P.ToMM(ol.CPoint(i).y)) * 8)] for i in range(ol.PointCount())], np.int32)
    for i, l in enumerate(LAYERS):
        if z.IsOnLayer(l):
            cv2.fillPoly(keep[i], [pts], 1, shift=3)

smd = np.zeros((GH, GW), np.uint8)             # V5: keine Durchkontaktierung in SMD-Pads (JLC-Bestueckung)
if os.environ.get("VARIANT") == "V5":
    for p in pads:
        if p.GetAttribute() == P.PAD_ATTRIB_SMD:
            draw_pad(smd, p, 1)
    smd = cv2.dilate(smd, disk(g(VIA_D / 2)))
edge = np.zeros((GH, GW), np.uint8)
m = int(math.ceil(g(0.8 if os.environ.get("VARIANT") == "V5" else 0.6)))
edge[:m, :] = edge[-m:, :] = 1; edge[:, :m] = edge[:, -m:] = 1

ORDER = (["GATE", "VLOGIC", "OEA", "OEB", "QBA", "QBB", "SEL_A", "SEL_B", "IO35", "IO36", "IO39", "PWRLEDA", "PWRLEDB", "+5V", "+5V_REG", "+3V3", "IO0", "EN", "DTR", "RTS", "QB1", "QB2"] + [f"DIN{k}" for k in range(1, 9)] + [f"DSH{k}" for k in range(1, 9)]
         + [f"DATA{k}" for k in range(1, 9)] + [f"LED{k}" for k in range(1, 9)]
         + ["PWRLED", "TXD0", "RXD0", "IO17"])
WIDTH = {"VLOGIC": 0.8, "+5V": 0.8, "+5V_REG": 0.8, "VBUS": 0.6, "+3V3": 0.5, "USB_DP": 0.25, "USB_DM": 0.25, "CC1": 0.25, "CC2": 0.25}
fails = []
if len(sys.argv) > 2 and os.path.exists(sys.argv[2]):
    ORDER = open(sys.argv[2]).read().split()
path_buf = np.zeros(2 * GW * GH, np.int32)

if os.environ.get("SEED", "0") != "0" and len(sys.argv) > 2 and not os.path.exists(sys.argv[2]):
    import random
    head, tail = ORDER[:14], ORDER[14:]
    random.Random(int(os.environ["SEED"])).shuffle(tail); ORDER = head + tail
if os.environ.get("VARIANT") == "V5":      # 50-MHz-Takt (IO0) immer zuerst, damit er kurz bleibt
    ORDER = ["IO0"] + [n for n in ORDER if n != "IO0"]
for name in ORDER:
    net = b.FindNet(name)
    if net is None:
        continue
    nc = net.GetNetCode()
    seen, npads = set(), []
    for p in pads:          # duplicate pad numbers (switch legs) are internally connected: route one
        if p.GetNetCode() == nc:
            npads.append(p)
    if len(npads) < 2:
        continue
    w = WIDTH.get(name, 0.3)
    blocked = np.zeros((2, GH, GW), np.uint8)
    obst = []
    for i in range(2):
        o = ((netmap[i] != 0) & (netmap[i] != nc)).astype(np.uint8)
        obst.append(o)
        blocked[i] = cv2.dilate(o, disk(g(CLR + w / 2) + 0.5)) | cv2.dilate(keep[i], disk(g(w / 2) + 0.5)) | edge
    viablk = (cv2.dilate(obst[0] | obst[1], disk(g(CLR + VIA_D / 2) + 0.5))
              | cv2.dilate(keep[0] | keep[1], disk(g(VIA_D / 2) + 0.5)) | edge | smd)
    src = padmask[id(npads[0])].astype(np.uint8)
    todo = npads[1:]
    paths = []
    while todo:
        dst = np.zeros((2, GH, GW), np.uint8)
        for p in todo:
            dst |= padmask[id(p)].astype(np.uint8)
        n = lib.route(np.ascontiguousarray(blocked.ravel()), np.ascontiguousarray(viablk.ravel()),
                      np.ascontiguousarray(src.ravel()), np.ascontiguousarray(dst.ravel()),
                      GW, GH, 60, 4, 12, PREF, path_buf, path_buf.size)
        if n < 0:
            fails.append(name); print("FAIL", name, [p.GetParent().GetReference() + "." + p.GetNumber() for p in todo]); break
        cells = path_buf[:n].copy()
        Ls, rem = cells // (GW * GH), cells % (GW * GH)
        ys, xs = rem // GW, rem % GW
        hit = [p for p in todo if padmask[id(p)][Ls[0], ys[0], xs[0]]][0]
        todo.remove(hit)
        src |= padmask[id(hit)].astype(np.uint8)
        for L, y, x in zip(Ls, ys, xs):
            src[L, y, x] = 1
        start_pad = [p for p in npads if padmask[id(p)][Ls[-1], ys[-1], xs[-1]]]
        paths.append((Ls, ys, xs, hit, start_pad[0] if start_pad else None))

    # convert paths to tracks
    for Ls, ys, xs, endpad, startpad in paths:
        pts = [(int(L), float(x) * RES, float(y) * RES) for L, y, x in zip(Ls, ys, xs)]
        def cen(p):
            c = p.GetPosition(); return (P.ToMM(c.x), P.ToMM(c.y))
        segs, cur = [], [pts[0]]
        for a, c in zip(pts, pts[1:]):
            if c[0] != a[0]:
                segs.append(cur); cur = [c]
                v = P.PCB_VIA(b); v.SetPosition(P.VECTOR2I(P.FromMM(c[1]), P.FromMM(c[2])))
                v.SetWidth(P.FromMM(VIA_D)); v.SetDrill(P.FromMM(VIA_DRILL)); v.SetNet(net); b.Add(v)
                cv2.circle(netmap[0], (int(round(g(c[1]))), int(round(g(c[2])))), int(round(g(VIA_D / 2))), nc, -1)
                cv2.circle(netmap[1], (int(round(g(c[1]))), int(round(g(c[2])))), int(round(g(VIA_D / 2))), nc, -1)
            else:
                cur.append(c)
        segs.append(cur)
        segs[0].insert(0, (segs[0][0][0],) + snap(endpad, int(Ls[0]), int(ys[0]), int(xs[0])))
        if startpad is not None:
            segs[-1].append((segs[-1][-1][0],) + snap(startpad, int(Ls[-1]), int(ys[-1]), int(xs[-1])))
        for sg in segs:
            # simplify collinear
            q = [sg[0]]
            for i in range(1, len(sg) - 1):
                (_, x0, y0), (_, x1, y1), (_, x2, y2) = q[-1], sg[i], sg[i + 1]
                if abs((x1 - x0) * (y2 - y1) - (y1 - y0) * (x2 - x1)) > 1e-6:
                    q.append(sg[i])
            if len(sg) > 1:
                q.append(sg[-1])
            L = q[0][0]
            xy = [(x, y) for _, x, y in q]
            for (x1, y1), (x2, y2) in zip(xy, xy[1:]):
                if abs(x1 - x2) < 1e-6 and abs(y1 - y2) < 1e-6:
                    continue
                t = P.PCB_TRACK(b); t.SetStart(P.VECTOR2I(P.FromMM(x1), P.FromMM(y1)))
                t.SetEnd(P.VECTOR2I(P.FromMM(x2), P.FromMM(y2))); t.SetWidth(P.FromMM(w))
                t.SetLayer(LAYERS[L]); t.SetNet(net); b.Add(t)
            draw_track(L, xy, w, nc)
    print("routed", name, len(paths))

b.Save(PCBF)
print("FAILS:", fails)
open("/tmp/fails.txt", "w").write(" ".join(fails))
open("/tmp/order_used.txt", "w").write(" ".join(ORDER))
