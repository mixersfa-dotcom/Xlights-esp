"""Layout PixelPower10, komplett von Hand (kein Autorouter). usage: gen_pcb_pwr.py <projdir> <netlist.xml>"""
import json, math, sys, xml.etree.ElementTree as ET, pcbnew as P
from design import PROJECT, parts
from design_pwr import N
D, NX = sys.argv[1:3]
mm = P.FromMM; V = lambda x, y: P.VECTOR2I(mm(x), mm(y))
W, H, PIT, X0 = 150.0, 98.0, 13.2, 13.6
X = lambda k: X0 + PIT * (k - 1)
b = P.BOARD(); ds = b.GetDesignSettings(); b.SetCopperLayerCount(2)
ds.m_TrackMinWidth = ds.m_MinClearance = ds.m_ViasMinAnnularWidth = mm(.2); ds.m_ViasMinSize = mm(.7)
ds.m_MinThroughDrill = mm(.3); ds.m_HoleToHoleMin = mm(.5); ds.m_CopperEdgeClearance = mm(.3)
nc = ds.m_NetSettings.m_DefaultNetClass
nc.SetClearance(mm(.2)); nc.SetTrackWidth(mm(.3)); nc.SetViaDiameter(mm(.8)); nc.SetViaDrill(mm(.4))
nets, pin = {}, {}
for n in ET.parse(NX).getroot().iter("net"):
    nm = n.get("name").lstrip("/"); ni = P.NETINFO_ITEM(b, nm); b.Add(ni); nets[nm] = ni
    for nd in n.iter("node"): pin[(nd.get("ref"), nd.get("pin"))] = ni
uu = json.load(open(f"{D}/.uuids.json"))
pl = {"J1": (52, 10, 180), "F1": (42, 24, 180), "C1": (70, 21, 0), "D1": (86, 26, 90), "R1": (95, 26, 90), "D2": (97.54, 10.5, 180),
      "H1": (4, 4, 0), "H2": (W - 4, 4, 0), "H3": (4, H - 4, 0), "H4": (W - 4, H - 4, 0)}
for k in range(1, N + 1):
    x = X(k)
    pl[f"F{10+k}"] = (x, 42, 270); pl[f"R{10+k}"] = (x + 4.8, 59.5, 270)
    pl[f"D{10+k}"] = (x + 7.34, 74.2, 180); pl[f"J{10+k}"] = (x, 84, 0)


def text(s, x, y, size=1.2, rot=0, bold=False, layer=P.F_SilkS):
    t = P.PCB_TEXT(b); t.SetText(s); t.SetPosition(V(x, y)); t.SetLayer(layer); t.SetTextSize(V(size, size))
    t.SetTextThickness(mm(max(.16, size * (.2 if bold else .16)))); t.SetTextAngleDegrees(rot); t.SetMirrored(layer == P.B_SilkS); b.Add(t)


def track(net, pts, w, layer=P.F_Cu):
    for a, c in zip(pts, pts[1:]):
        t = P.PCB_TRACK(b); t.SetStart(V(*a)); t.SetEnd(V(*c)); t.SetWidth(mm(w)); t.SetLayer(layer); t.SetNet(nets[net]); b.Add(t)


KEEP = []
def zone(net, pts, layer, prio):
    z = P.ZONE(b); z.SetLayer(layer); ol = P.SHAPE_POLY_SET(); ol.NewOutline()
    for p in pts: ol.Append(mm(p[0]), mm(p[1]))
    KEEP.append(ol); z.SetOutline(ol); z.SetNetCode(nets[net].GetNetCode()); z.SetAssignedPriority(prio)
    z.SetLocalClearance(mm(.4)); z.SetMinThickness(mm(.3)); z.SetThermalReliefGap(mm(.4)); z.SetThermalReliefSpokeWidth(mm(.8))
    z.SetPadConnection(P.ZONE_CONNECTION_THERMAL if net == "GND" else P.ZONE_CONNECTION_FULL); z.SetZoneName(net); b.Add(z)


REFPOS = {"J1": (62, 16.5, 0), "F1": (28.5, 21.2, 0), "C1": (72.5, 27.4, 0), "D1": (89.6, 21, 90), "R1": (92.6, 21, 90)}
for p in parts():
    if p["ref"][0] == "#": continue
    lib, name = p["fp"].split(":"); ref = p["ref"]
    fp = P.FootprintLoad(f"/usr/share/kicad/footprints/{lib}.pretty", name)
    fp.SetFPID(P.LIB_ID(lib, name)); fp.SetReference(ref); fp.SetValue(p["value"])
    x, y, r = pl[ref]; fp.SetPosition(V(x, y)); fp.SetOrientationDegrees(r); fp.SetPath(P.KIID_PATH("/" + uu[ref]))
    for pad in fp.Pads():
        ni = pin.get((ref, pad.GetNumber()))
        if ni: pad.SetNet(ni)
        if ref == "J1" or (ref[0] == "J" and pad.GetNumber() == "2"): pad.SetZoneConnection(P.ZONE_CONNECTION_FULL)
    b.Add(fp); R = fp.Reference(); R.SetTextSize(V(.9, .9)); R.SetTextThickness(mm(.16)); R.SetKeepUpright(True)
    k = int(ref[1:]) - 10 if ref[0] in "FRDJ" and len(ref) == 3 else 0
    pos = REFPOS.get(ref) or ({"F": (X(k) - 1.2, 58.3, 0), "R": (X(k) + 7.3, 64.6, 90), "D": (X(k) + 6, 71.4, 0)}.get(ref[0]) if k else None)
    if pos: R.SetPosition(V(*pos[:2])); R.SetTextAngleDegrees((pos[2] - r) % 360)
    if ref[0] == "H" or ref == "D2" or (k and ref[0] == "J"): R.SetVisible(False)
for a, c in [((0, 0), (W, 0)), ((W, 0), (W, H)), ((W, H), (0, H)), ((0, H), (0, 0))]:
    s = P.PCB_SHAPE(b); s.SetShape(P.SHAPE_T_SEGMENT); s.SetStart(V(*a)); s.SetEnd(V(*c)); s.SetLayer(P.Edge_Cuts); s.SetWidth(mm(.1)); b.Add(s)
for k in range(1, N + 1):
    x = X(k)
    track(f"O{k}", [(x, 51.2), (x, 84)], 3.0); track(f"O{k}", [(x, 59.5), (x + 4.8, 59.5)], .8)
    track(f"LED{k}", [(x + 4.8, 69.66), (x + 4.8, 74.2)], .4)
    text(f"OUT {k}", x + 2.54, 96, 1.2, bold=True); text("+", x, 79.6, 1.3); text("-", x + 5.08, 79.6, 1.3)
track("PWRLED", [(95, 15.84), (95, 10.5)], .4)
for x in (56.4, 58.2, 60): 
    for y in (6, 8.5, 11, 13.5):
        v = P.PCB_VIA(b); v.SetPosition(V(x, y)); v.SetWidth(mm(.7)); v.SetDrill(mm(.3)); v.SetNet(nets["GND"]); b.Add(v)
b.Save(f"{D}/{PROJECT}.kicad_pcb"); placed = b                 # Flaechen auf der neu geladenen Platine fuellen
b = P.LoadBoard(f"{D}/{PROJECT}.kicad_pcb"); nets = {n: b.FindNet(n) for n in nets}
IN = [(36.5, 3), (47, 3), (47, 27.5), (36.5, 27.5)]
BUS = [(4, 20), (35.9, 20), (35.9, 30), (64, 30), (64, 15), (81, 15), (81, 22), (100, 22), (100, 30), (W - 4, 30), (W - 4, 46.2), (4, 46.2)]
for l in (P.F_Cu, P.B_Cu): zone("IN", IN, l, 5)
zone("+V", BUS, P.F_Cu, 4)
zone("+V", [(25, 20), (35.9, 20), (35.9, 38), (25, 38)], P.B_Cu, 4)          # Verstaerkung am Sicherungsausgang
for i in range(6):
    for j in range(4):
        v = P.PCB_VIA(b); v.SetPosition(V(26.4 + 1.6 * i, 29.4 + 1.5 * j)); v.SetWidth(mm(.8)); v.SetDrill(mm(.4)); v.SetNet(nets["+V"]); b.Add(v)
E = [(.5, .5), (W - .5, .5), (W - .5, H - .5), (.5, H - .5)]
for l in (P.F_Cu, P.B_Cu): zone("GND", E, l, 0)
text("PIXELPOWER10", 122, 9, 2.2, bold=True); text("10x FUSED POWER INJECTION", 122, 12.8, 1.2)
text("5V OR 12V - SEE LABEL", 122, 15.2, 1.2); text("MAX 24A TOTAL / 5A PER OUT", 122, 17.6, 1.2); text("rev 1.0", 122, 20, 1.1)
text("[  ] 5V     [  ] 12V", 122, 24.5, 1.6, bold=True)
text("DC IN", 24, 6, 1.8, bold=True); text("+", 33, 10, 2.4, bold=True); text("GND", 66, 10, 1.6, bold=True); text("30A", 37.4, 28.6, 1.1)
text("PWR", 97.5, 6.9, 1.0)
text("JLCJLCJLCJLC", 60, 88, 1.0, layer=P.B_SilkS)
fl = P.ZONE_FILLER(b); b.BuildConnectivity(); fl.Fill(b.Zones())
gz = {z.GetLayer(): z.GetFilledPolysList(z.GetLayer()) for z in b.Zones() if z.GetNetname() == "GND"}
holes = [(P.ToMM(q.GetPosition().x), P.ToMM(q.GetPosition().y), P.ToMM(q.GetDrillSize().x) / 2) for f in b.GetFootprints() for q in f.Pads() if q.GetDrillSize().x]
holes += [(P.ToMM(t.GetPosition().x), P.ToMM(t.GetPosition().y), .2) for t in b.GetTracks() if t.Type() == P.PCB_VIA_T]
ring = lambda x, y: [(x, y)] + [(x + .75 * math.cos(a * math.pi / 4), y + .75 * math.sin(a * math.pi / 4)) for a in range(8)]
y = 2.5; n = 0
while y < H - 2:
    x = 2.5
    while x < W - 2:
        if all(math.hypot(x - a, y - c) > r + .65 for a, c, r in holes) and all(g.Contains(V(*q)) for g in gz.values() for q in ring(x, y)):
            v = P.PCB_VIA(b); v.SetPosition(V(x, y)); v.SetWidth(mm(.7)); v.SetDrill(mm(.3)); v.SetNet(nets["GND"]); b.Add(v); n += 1
        x += 3.3
    y += 4
fl.Fill(b.Zones()); b.Save(f"{D}/{PROJECT}.kicad_pcb"); print("vias", n)
final = P.LoadBoard(f"{D}/{PROJECT}.kicad_pcb")
P.WriteDRCReport(final, "/tmp/drc_pwr.rpt", P.EDA_UNITS_MILLIMETRES, True)
