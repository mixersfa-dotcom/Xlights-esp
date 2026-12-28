"""Unabhaengige Pruefung: Netzliste (Schaltplan) + Platine gegen eine getrennt formulierte Soll-Tabelle."""
import sys, xml.etree.ElementTree as ET, pcbnew as P
net={}; 
for n in ET.parse(sys.argv[1]).getroot().iter("net"):
    for nd in n.iter("node"): net[(nd.get("ref"),nd.get("pin"))]=n.get("name").lstrip("/")
b=P.LoadBoard(sys.argv[2]); pcb={}
for f in b.GetFootprints():
    for p in f.Pads():
        if p.GetNumber(): pcb.setdefault((f.GetReference(),p.GetNumber()),set()).add(p.GetNetname())
bad=0
for k,v in net.items():
    a=pcb.get(k)
    if v.startswith("unconnected"): ok = a is not None and all((not x) or x.startswith("unconnected") for x in a)
    else: ok = a=={v}
    if not ok: bad+=1; print("ABWEICHUNG",k,v,a)
print("Pins verglichen:",len(net),"Abweichungen:",bad)
N=lambda r,p: net[(r,str(p))]
def same(*x): 
    v={N(*i) for i in x}; ok=len(v)==1; print("OK " if ok else "FEHLER",x,v); return ok
r=[]
r=[same(("J6",1),("J1",2)),same(("J6",2),("U1",3),("R41",1),("R42",1),("R43",1)),same(("J6",3),("U1",26),("R42",2),("J3",4)),same(("J6",4),("U1",8),("R41",2),("J3",3)),
   same(("U1",17),("SW3",1),("R43",2),("C37",1),("J3",5)),same(("U1",21),("R37",2),("R38",1),("C35",1)),same(("U1",22),("R39",2),("R40",1),("C36",1)),same(("R37",1),("D13",1)),same(("R39",1),("D14",1)),same(("R38",2),("R40",2),("C35",2),("C36",2),("SW3",2),("J1",2)),
   same(("U5",5),("R35",1)),same(("U6",5),("R36",1)),same(("R35",2),("J5",1)),same(("R36",2),("J5",3)),same(("J5",2),("J5",4),("J1",2)),N("J5",1)!=N("J5",3),N("J5",1)!="GND"]
for J,plus,F,U,A,B,Rt,Rb,Cc,Cv,Do,Di,Cb,ports in (("J1",1,"F9","U5","Q3","Q4","R31","R32","C31","C32","D13","D18","C1",(1,2,3,4)),("J2",2,"F10","U6","Q5","Q6","R33","R34","C33","C34","D14","D19","C30",(5,6,7,8))):
    r+=[same((J,plus),(F,1)), same((J,3-plus),(U,7),(Cb,2),(Rb,2)), same((F,2),(A,3),(U,2),(Di,2)), same((U,1),(A,1)), same((U,8),(B,1)),
        same((A,2),(B,2),(U,3),(U,4),(U,6),(U,10),(U,12),(Rt,1),(Cc,2),(Cv,1)), same((U,11),(Cc,1)), same((U,5),(Rt,2),(Rb,1)),
        same((B,3),(U,9),(Do,1),(Cb,1),*[(f"F{k}",1) for k in ports])]
    r+=[same((f"F{k}",2),(f"J1{k}",1)) for k in ports]
    print(U,"RTN:",N(U,13)); r.append(N(U,13).startswith("unconnected"))
gp={1:20,2:19,3:18,4:16,5:15,6:7,7:6,8:5}
for k,pin in gp.items():
    u="U2" if k<5 else "U7"
    r+=[same(("U1",pin),(u,10-k),("RN1",10-k)), same((u,10+k),(f"R{k}",1)), same((f"R{k}",2),(f"J1{k}",2)), same((f"J1{k}",3),("J1",2))]
for u,q,rs,rp,pw in (("U2","Q7","R25","R29","D13"),("U7","Q8","R26","R30","D14")):
    r+=[same((u,19),(q,3),(rp,2)), same((q,1),(rs,2)), same((rs,1),(pw,1)), same((u,1),(u,20),("PS1",3),(rp,1)), same((q,2),(u,10),("J1",2))]
r+=[same(("D16",1),("D17",1),("PS1",1)), same(("D16",2),("D13",1)), same(("D17",2),("D14",1)), same(("D12",2),("PS1",3)), same(("D12",1),("D11",1),("U1",12))]
r.append(N("D13",1)!=N("D14",1) and N("J1",1)!=N("J2",2)); 
# kein Kupfer verschiedener Plusnetze naeher als 0.35 mm
pw=[z for z in b.Zones() if z.GetNetname()!="GND"]; m=9
for i,z in enumerate(pw):
    for w in pw[i+1:]:
        if z.GetNetname()==w.GetNetname(): continue
        for L in (P.F_Cu,P.B_Cu):
            if z.IsOnLayer(L) and w.IsOnLayer(L):
                a=z.GetFilledPolysList(L); c=w.GetFilledPolysList(L)
                d=min((((p.x-q.x)**2+(p.y-q.y)**2)**.5 for p in [a.CVertex(k) for k in range(a.TotalVertices())] for q in [c.CVertex(k) for k in range(c.TotalVertices())]),default=9e9)/1e6
                m=min(m,d)
print("kleinster Eckabstand Plusflaechen: %.2f mm"%m)
print("ALLES OK" if all(r) and not bad else "PRUEFEN!", len(r),"Regeln")
