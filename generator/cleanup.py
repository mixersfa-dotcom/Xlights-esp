"""Entfernt frei endende Leiterbahnreste (< 0,5 mm), die der DRC meldet. usage: cleanup.py <pcb> <drc.rpt>"""
import re, sys, pcbnew as P
pcb, rpt = sys.argv[1:3]
for _ in range(4):
    b = P.LoadBoard(pcb); hit = []
    for m in re.finditer(r"\[track_dangling\].*?\n(?:.*\n)*?\s+@\(([\d.]+) mm, ([\d.]+) mm\): Track \[(.+?)\] on ([FB])\.Cu, length ([\d.]+)", open(rpt).read()):
        x, y, n, l, ln = float(m[1]), float(m[2]), m[3], m[4], float(m[5])
        if ln < .5:
            hit += [t for t in b.GetTracks() if t.Type() != P.PCB_VIA_T and t.GetNetname() == n and b.GetLayerName(t.GetLayer())[0] == l
                    and abs(P.ToMM(t.GetStart().x) - x) < .01 and abs(P.ToMM(t.GetStart().y) - y) < .01 and abs(P.ToMM(t.GetLength()) - ln) < .01]
    if not hit:
        break
    for t in hit:
        b.Remove(t)
    P.ZONE_FILLER(b).Fill(b.Zones()); b.Save(pcb); print("Reste entfernt:", len(hit))
    c = P.LoadBoard(pcb); P.WriteDRCReport(c, rpt, P.EDA_UNITS_MILLIMETRES, True)
