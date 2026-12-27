"""All BOMs (base, V1, V4, V5) in one Excel workbook."""
import csv, os, subprocess, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.comments import Comment

out = sys.argv[1]
SHEETS = [("Basis rev 1.2", "base", "Basis ohne Verpolungsschutz (rev 1.2)"),
          ("V1 Sicherung+TVS", "V1", "Variante V1: Hauptsicherung 30A + TVS SMCJ15A"),
          ("V4 Ideal-Diode", "V4", "Variante V4: LM74700-Q1 + 2x N-FET"),
          ("V5 5V oder 12V", "V5", "Variante V5: ganze Platine 5 V oder 12 V (Steckbrücken J5)"),
          ("PixelPower10", "PWR", "Einspeiseplatine PixelPower10 (5 V oder 12 V)"),
          ("PixelPower4", "PWR4", "Injektor PixelPower4, 4 Kanäle mit Datendurchgang")]
F = "Arial"
hdr_fill = PatternFill("solid", start_color="1F3864")
inp_fill = PatternFill("solid", start_color="FFFF00")
thin = Side(style="thin", color="BFBFBF")
wb = Workbook(); wb.remove(wb.active)
for name, var, title in SHEETS:
    tmp = f"/tmp/bom_{var}.csv"
    subprocess.run([sys.executable, "/home/claude/gen/bom.py", tmp], env=dict(os.environ, VARIANT=var), check=True)
    rows = list(csv.reader(open(tmp), delimiter=";"))[1:]
    ws = wb.create_sheet(name)
    ws["A1"] = f"Stückliste – {title}"; ws["A1"].font = Font(name=F, bold=True, size=13)
    ws["A2"] = "Anzahl Platinen:"; ws["A2"].font = Font(name=F, bold=True)
    ws["C2"] = 1; ws["C2"].font = Font(name=F, color="0000FF", bold=True); ws["C2"].fill = inp_fill
    ws["C2"].comment = Comment("Eingabe: Anzahl zu bauender Platinen. Die Spalte 'Gesamt' rechnet damit.", "PixelCtl8")
    ws["D2"] = "← gelbe Zelle anpassen"; ws["D2"].font = Font(name=F, italic=True, color="7F7F7F")
    head = ["Pos", "Anzahl je Platine", "Gesamt", "Referenzen", "Wert", "Beschreibung", "Footprint (KiCad)"]
    for c, h in enumerate(head, 1):
        cell = ws.cell(row=4, column=c, value=h)
        cell.font = Font(name=F, bold=True, color="FFFFFF"); cell.fill = hdr_fill
        cell.alignment = Alignment(vertical="center", wrap_text=True)
    r0 = 5
    for i, (qty, refs, val, desc, fp) in enumerate(rows):
        r = r0 + i
        vals = [i + 1, int(qty), f"=B{r}*$C$2", refs, val, desc, fp]
        for c, v in enumerate(vals, 1):
            cell = ws.cell(row=r, column=c, value=v)
            cell.font = Font(name=F, color="0000FF" if c == 2 else "000000")
            cell.alignment = Alignment(vertical="top", wrap_text=c in (4, 6))
            cell.border = Border(bottom=thin)
            if c in (2, 3):
                cell.number_format = "0"
    rl = r0 + len(rows) - 1
    ws.cell(row=rl + 1, column=1, value="Summe Bauteile").font = Font(name=F, bold=True)
    for c in (2, 3):
        L = "B" if c == 2 else "C"
        cell = ws.cell(row=rl + 1, column=c, value=f"=SUM({L}{r0}:{L}{rl})")
        cell.font = Font(name=F, bold=True); cell.number_format = "0"
    ws.cell(row=rl + 3, column=1, value="Quelle: generiert aus dem KiCad-Schaltplan (generator/design.py). "
            "Befestigungslöcher H1–H4 sind keine Bauteile. Werte in Spalte B (blau) sind aus dem Schaltplan.").font = Font(name=F, italic=True, size=9, color="7F7F7F")
    for col, w in zip("ABCDEFG", (6, 11, 9, 30, 16, 62, 44)):
        ws.column_dimensions[col].width = w
    ws.freeze_panes = "A5"
    ws.auto_filter.ref = f"A4:G{rl}"
wb.save(out)
print("ok", out)
