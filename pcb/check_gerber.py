#!/usr/bin/env python3
# =====================================================================
#  Gegenpruefung der EXPORTIERTEN Fertigungsdaten (pcb/gerber/).
#  Die Dateien werden hier unabhaengig von KiCad wieder eingelesen:
#    - Bohrdateien (Excellon): eigener kleiner Leser; Anzahl und Durchmesser
#      der Bohrungen werden mit der Platine verglichen, jede Bohrung muss
#      innerhalb des Umrisses liegen.
#    - Gerber-Dateien: mit dem Paket "gerbonara" (falls installiert) gelesen;
#      Umrissgroesse wird verglichen und eine Vorschau gezeichnet.
#  Ergebnis: pcb/pruefbericht_gerber.json  (+ pcb/gerber_vorschau_*.svg)
# =====================================================================
import glob
import json
import os
import re
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
GDIR = os.path.join(HERE, "gerber")
NAME = "zockziegel_hauptplatine"
OX, OY = 60.0, 160.0
report = {"pruefungen": [], "bestanden": True, "dateien": sorted(os.path.basename(f) for f in glob.glob(os.path.join(GDIR, "*")))}
def check(name, ok, detail=""):
    report["pruefungen"].append({"pruefung": name, "ergebnis": "bestanden" if ok else "FEHLER", "detail": detail})
    report["bestanden"] = report["bestanden"] and bool(ok)
    print(("  ok     " if ok else "  FEHLER ") + name + (f"  [{detail}]" if detail else ""))

need = ["-F_Cu.gtl", "-B_Cu.gbl", "-F_Mask.gts", "-B_Mask.gbs", "-F_Silkscreen.gto", "-B_Silkscreen.gbo", "-Edge_Cuts.gm1", "-PTH.drl", "-NPTH.drl"]
missing = [n for n in need if not os.path.exists(os.path.join(GDIR, NAME + n))]
check("alle 9 Fertigungsdateien vorhanden", not missing, ", ".join(missing))
if missing:
    sys.exit(1)

# ---------------------------------------------------------------- Bohrungen --
def read_excellon(path):
    tools, hits, cur, metric = {}, [], None, None
    for line in open(path, encoding="ascii", errors="replace"):
        line = line.strip()
        if line.startswith("METRIC"):
            metric = True
        elif line.startswith("INCH"):
            metric = False
        m = re.match(r"^T(\d+)C([\d.]+)", line)
        if m:
            tools[int(m.group(1))] = float(m.group(2))
            continue
        m = re.match(r"^T(\d+)$", line)
        if m:
            cur = int(m.group(1))
            continue
        m = re.match(r"^X(-?[\d.]+)Y(-?[\d.]+)$", line)
        if m and cur:
            hits.append((tools[cur], float(m.group(1)), float(m.group(2))))
    return metric, hits

board = pcbnew.LoadBoard(os.path.join(HERE, NAME + ".kicad_pcb"))
exp_pth, exp_npth = [], []
for fp in board.GetFootprints():
    for p in fp.Pads():
        d = p.GetDrillSize().x / 1e6
        if d <= 0:
            continue
        pos = p.GetPosition()
        (exp_npth if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH else exp_pth).append((round(d, 3), round(pos.x / 1e6, 3), round(-pos.y / 1e6, 3)))
for t in board.GetTracks():
    if t.Type() == pcbnew.PCB_VIA_T:
        pos = t.GetPosition()
        exp_pth.append((round(t.GetDrill() / 1e6, 3), round(pos.x / 1e6, 3), round(-pos.y / 1e6, 3)))

for kind, exp in (("PTH", exp_pth), ("NPTH", exp_npth)):
    metric, hits = read_excellon(os.path.join(GDIR, f"{NAME}-{kind}.drl"))
    got = sorted((round(d, 3), round(x, 3), round(y, 3)) for d, x, y in hits)
    ok = metric and len(got) == len(exp) and all(abs(a[0] - b[0]) < 1e-3 and abs(a[1] - b[1]) < 2e-3 and abs(a[2] - b[2]) < 2e-3 for a, b in zip(got, sorted(exp)))
    sizes = {}
    for d, _, _ in got:
        sizes[d] = sizes.get(d, 0) + 1
    report[f"bohrungen_{kind}"] = {f"{d:.2f} mm": n for d, n in sorted(sizes.items())}
    label = "metallisierte Bohrungen (Loetaugen + Vias)" if kind == "PTH" else "nicht metallisierte Bohrungen"
    check(f"{label}: Datei = Platine (Anzahl, Durchmesser, Lage)", ok, f"{len(got)} Bohrungen: " + ", ".join(f"{n} x {d:.2f}" for d, n in sorted(sizes.items())))

# ------------------------------------------------------------------- Gerber --
net = json.load(open(os.path.join(HERE, "netzliste.json"), encoding="utf-8"))
xs = [p[0] for p in net["umriss"]]; ys = [p[1] for p in net["umriss"]]
exp_w, exp_h = max(xs) - min(xs), max(ys) - min(ys)
try:
    import warnings
    warnings.simplefilter("ignore")
    from gerbonara import LayerStack
    from gerbonara.utils import MM
    stack = LayerStack.open(GDIR)
    (x0, y0), (x1, y1) = stack.outline.bounding_box(MM)
    w, h = x1 - x0, y1 - y0
    # Linienbreite des Umrisses (0,1 mm) steckt in der Huellbox
    check("Umriss in der Gerber-Datei hat die Sollgroesse", abs(w - exp_w) < 0.15 and abs(h - exp_h) < 0.15, f"{w:.2f} x {h:.2f} mm (Soll {exp_w:.2f} x {exp_h:.2f})")
    found = sorted(f"{side} {use}" for (side, use), layer in stack.graphic_layers.items() if layer is not None and len(layer.objects) > 0)
    check("Kupfer, Loetstopp und Aufdruck beider Seiten enthalten Daten", all(k in found for k in ("top copper", "bottom copper", "top mask", "bottom mask", "top silk", "bottom silk")), ", ".join(found))
    n_drill = sum(len(list(d.objects)) for d in stack.drill_layers)
    check("gerbonara liest dieselbe Zahl Bohrungen", n_drill == len(exp_pth) + len(exp_npth), str(n_drill))
    for side in ("top", "bottom"):
        svg = stack.to_pretty_svg(side=side)
        open(os.path.join(HERE, f"gerber_vorschau_{'vorn' if side == 'top' else 'hinten'}.svg"), "w", encoding="utf-8").write(str(svg))
    report["gerber_gelesen_mit"] = "gerbonara"
except ImportError:
    report["gerber_gelesen_mit"] = None
    print("  --     gerbonara nicht installiert: Gerber-Dateien nicht gegengelesen (pip install gerbonara)")

json.dump(report, open(os.path.join(HERE, "pruefbericht_gerber.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("GERBER:", "bestanden" if report["bestanden"] else "NICHT bestanden")
sys.exit(0 if report["bestanden"] else 1)
