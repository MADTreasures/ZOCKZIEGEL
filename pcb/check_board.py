#!/usr/bin/env python3
# =====================================================================
#  ZOCKZIEGEL-Hauptplatine – Pruefungen (alles nur RECHNERISCH am PC)
#
#   1. KiCad-Regelpruefung (DRC): Abstaende, Kurzschluesse, unverbundene
#      Anschluesse, Bohrungen, Platinenrand.
#   2. Abgleich mit dem Gehaeuse (cad/zockziegel.scad): Tastermitten,
#      Befestigungsloecher, Umriss und Freiraeume zu Domen und Wand.
#   3. Abgleich der Pico-Loetflaechen mit den Zahlen aus dem Pico-Datenblatt
#      (Abb. 5, Ursprung unten links) – unabhaengig von der Umrechnung im
#      Erzeugerskript.
#   4. Abgleich mit der Tastenfirmware (software/pico/code.py): Taster ->
#      GPIO -> Pico-Pin.
#   5. Verbindungstest: jede Leitung wird im fertigen Kupferbild von Stift
#      zu Stift nachverfolgt (eigene Rechnung, nicht KiCad).
#
#  Aufruf:  python3 pcb/check_board.py      Ergebnis: pcb/pruefbericht_platine.json
#  NICHT abgedeckt: die gefertigte Platine, Loetbarkeit, echte Bauteile.
# =====================================================================
import json
import math
import os
import re
import sys

import pcbnew
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
PCB = os.path.join(HERE, "zockziegel_hauptplatine.kicad_pcb")
OX, OY = 60.0, 160.0
def XY(v): return (v.x / 1e6 - OX, OY - v.y / 1e6)

report = {"pruefungen": [], "bestanden": True}
def check(name, ok, detail=""):
    report["pruefungen"].append({"pruefung": name, "ergebnis": "bestanden" if ok else "FEHLER", "detail": detail})
    if not ok:
        report["bestanden"] = False
    print(("  ok     " if ok else "  FEHLER ") + name + (f"  [{detail}]" if detail else ""))

S = {}
for m in re.finditer(r"\b([A-Za-z_]\w*)\s*=\s*(-?\d+(?:\.\d+)?)\s*;", open(os.path.join(ROOT, "cad", "zockziegel.scad"), encoding="utf-8").read()):
    S.setdefault(m.group(1), float(m.group(2)))
net = json.load(open(os.path.join(HERE, "netzliste.json"), encoding="utf-8"))

board = pcbnew.LoadBoard(PCB)
pads = {}
for fp in board.GetFootprints():
    for p in fp.Pads():
        key = f"{fp.GetReference()}.{p.GetNumber()}"
        while key in pads:
            key += "b"
        pads[key] = p

# ----------------------------------------------------------- 1. KiCad-DRC --
print("1. KiCad-Regelpruefung")
drc_path = os.path.join(HERE, "drc_bericht.txt")
pcbnew.WriteDRCReport(board, drc_path, pcbnew.EDA_UNITS_MILLIMETRES, True)
txt = open(drc_path, encoding="utf-8").read()
m_v = re.search(r"Found (\d+) DRC violations", txt)
m_u = re.search(r"Found (\d+) unconnected pads", txt)
m_f = re.search(r"Found (\d+) Footprint errors", txt)
kinds = {}
for m in re.finditer(r"^\[(\w+)\]: (.*)$", txt, flags=re.M):
    kinds[m.group(1)] = kinds.get(m.group(1), 0) + 1
errors = len(re.findall(r"; error$", txt, flags=re.M)) if "; error" in txt else None
sev = {"error": len(re.findall(r"^\s+Rule: .*; error\s*$", txt, flags=re.M)),
       "warning": len(re.findall(r"^\s+Rule: .*; warning\s*$", txt, flags=re.M))}
report["drc"] = {"verstoesse": int(m_v.group(1)) if m_v else None, "unverbunden": int(m_u.group(1)) if m_u else None,
                 "footprint_fehler": int(m_f.group(1)) if m_f else None, "arten": kinds, "schwere": sev}
check("DRC: keine Regelverstoesse", m_v is not None and int(m_v.group(1)) == 0, f"{m_v.group(1) if m_v else '?'} Verstoesse {kinds if kinds else ''}")
check("DRC: keine unverbundenen Anschluesse", m_u is not None and int(m_u.group(1)) == 0, f"{m_u.group(1) if m_u else '?'}")

# ------------------------------------------------- 2. Abgleich mit dem CAD --
print("2. Abgleich mit dem Gehaeuse")
W, P_ = S["W"], S["P"]
def col_x(c): return W / 2 + (c - (S["pb_cols"] - 1) / 2) * P_
def row_y(r): return S["row0_y"] - r * P_
R35 = 3.5 * P_
dpad = (col_x(5), row_y(6)); abxy = (col_x(18), row_y(6))
expect = {"UP": (dpad[0], dpad[1] + R35), "DOWN": (dpad[0], dpad[1] - R35), "LEFT": (dpad[0] - R35, dpad[1]),
          "RIGHT": (dpad[0] + R35, dpad[1]), "X": (abxy[0], abxy[1] + R35), "B": (abxy[0], abxy[1] - R35),
          "Y": (abxy[0] - R35, abxy[1]), "A": (abxy[0] + R35, abxy[1]),
          "SELECT": (col_x(6.5), row_y(14)), "MENU": (col_x(11.5), row_y(14)), "START": (col_x(16.5), row_y(14))}
worst = 0.0
for fp in board.GetFootprints():
    if fp.GetReference().startswith("SW") and fp.GetValue() in expect:
        xs = [XY(p.GetPosition()) for p in fp.Pads()]
        cx = sum(x for x, _ in xs) / len(xs); cy = sum(y for _, y in xs) / len(xs)
        ex, ey = expect[fp.GetValue()]
        worst = max(worst, math.hypot(cx - ex, cy - ey))
        spans = sorted([round(max(x for x, _ in xs) - min(x for x, _ in xs), 3), round(max(y for _, y in xs) - min(y for _, y in xs), 3)])
        if spans != [4.5, 6.5]:
            check(f"Lochbild Taster {fp.GetValue()}", False, str(spans))
check("11 Tastermitten = Mitten der Gehaeuseoeffnungen", worst < 0.005, f"groesste Abweichung {worst:.4f} mm")
holes_exp = [(col_x(0), row_y(0)), (col_x(23), row_y(0)), (col_x(0), row_y(17)), (col_x(23), row_y(17))]
holes = [XY(p.GetPosition()) for fp in board.GetFootprints() if fp.GetReference().startswith("H") for p in fp.Pads()]
worst = max(min(math.hypot(h[0] - e[0], h[1] - e[1]) for h in holes) for e in holes_exp)
check("4 Befestigungsloecher = Dome der Frontschale", len(holes) == 4 and worst < 0.005, f"groesste Abweichung {worst:.4f} mm")
sl = [XY(p.GetPosition()) for fp in board.GetFootprints() if fp.GetReference() == "SW12" for p in fp.Pads()]
check("Schiebeschalter mittig unter dem Schlitz", abs(sl[1][0] - col_x(4)) < 0.005 and abs(sl[1][1] - row_y(17)) < 0.005)

# Umriss aus den Edge.Cuts-Elementen
segs = []
for d in board.GetDrawings():
    if d.GetLayer() == pcbnew.Edge_Cuts:
        if d.GetShape() == pcbnew.SHAPE_T_ARC:
            segs.append(LineString([XY(d.GetStart()), XY(d.GetArcMid()), XY(d.GetEnd())]))
        else:
            segs.append(LineString([XY(d.GetStart()), XY(d.GetEnd())]))
minx = min(s.bounds[0] for s in segs); miny = min(s.bounds[1] for s in segs)
maxx = max(s.bounds[2] for s in segs); maxy = max(s.bounds[3] for s in segs)
report["platine_mm"] = [round(maxx - minx, 2), round(maxy - miny, 2)]
check("Platine passt in das guenstigste Fertigungsformat (100 x 100 mm)", maxx - minx <= 100 and maxy - miny <= 100,
      f"{maxx - minx:.2f} x {maxy - miny:.2f} mm")
outline = Polygon(net["umriss"])
wall = S["wall"]
# Hindernisse in der Frontschale auf Hoehe der Platine (aus dem CAD abgeleitet)
obst = {
    "Seitenwand links": box(-5, -5, wall, 200), "Seitenwand rechts": box(W - wall, -5, W + 5, 200), "Boden": box(-5, -5, W + 5, wall),
    "Eckblock unten links": box(0, 0, 6 + 3.4, 6 + 3.4), "Eckblock unten rechts": box(W - 9.4, 0, W, 9.4),
    "Seitendom links": box(wall, 28.5 - 2.9, 5.5 + 2.9, 28.5 + 2.9), "Seitendom rechts": box(W - 5.5 - 2.9, 28.5 - 2.9, W - wall, 28.5 + 2.9),
    "Display-Unterkante": box(0, S["H"] - wall - S["forehead"] - S["dp_pcb_h"], W, 200),
}
worst = min((outline.distance(g), n) for n, g in obst.items())
check("Platinenumriss haelt Abstand zu Wand, Eckbloecken, Seitendomen und Display", worst[0] >= 0.95,
      f"kleinster Abstand {worst[0]:.2f} mm ({worst[1]})")

# ------------------------------------- 3. Pico-Flaechen gegen das Datenblatt --
print("3. Pico-Loetflaechen gegen Datenblatt Abb. 5")
# Datenblatt: Ursprung = linke untere Ecke des Pico (USB oben), x nach rechts, y nach oben.
# Einbau auf der Rueckseite, USB links, Pin 1 oben links (von vorn):  X = x0 + (51 - y),  Y = yc + (10.5 - x)
px0, pyc = S["mb_pico_x0"], S["mb_pico_yc"]
def ds(x, y): return (px0 + (51.0 - y), pyc + (10.5 - x))
exp_pads = {}
for n in range(1, 21):                       # linke Reihe: Flaechen 3,2 mm lang, von x = -0,79 bis 2,41; unterste Flaeche 0,57 ueber der Kante
    exp_pads[n] = ds(-0.79 + 1.6, 0.57 + 0.8 + 2.54 * (20 - n))
for n in range(21, 41):                      # rechte Reihe, von unten nach oben gezaehlt
    exp_pads[n] = ds(21.0 + 0.79 - 1.6, 0.57 + 0.8 + 2.54 * (n - 21))
worst = max(math.hypot(XY(pads[f"U1.{n}"].GetPosition())[0] - e[0], XY(pads[f"U1.{n}"].GetPosition())[1] - e[1]) for n, e in exp_pads.items())
check("40 Randkontakte an den Stellen aus dem Datenblatt", worst < 0.02, f"groesste Abweichung {worst:.4f} mm")
sz = pads["U1.1"].GetSize()
check("Flaechengroesse 1,6 x 3,2 mm, nur Rueckseite", abs(sz.x / 1e6 - 1.6) < 1e-6 and abs(sz.y / 1e6 - 3.2) < 1e-6 and pads["U1.1"].IsOnLayer(pcbnew.B_Cu) and not pads["U1.1"].IsOnLayer(pcbnew.F_Cu))
for name, (dx, dy) in (("TP3", (9.5, 49.8)), ("TP2", (11.5, 49.8))):
    e = ds(dx, dy); g = XY(pads[f"U1.{name}"].GetPosition())
    check(f"Testpunkt {name} an Datenblatt-Position ({dx} / {dy})", math.hypot(g[0] - e[0], g[1] - e[1]) < 0.01, f"Platine {g[0]:.2f} / {g[1]:.2f}")
check("TP3 = USB D+, TP2 = USB D- (Benennung nach Datenblatt Kap. 2.1 und KiCad-Bibliothek)",
      pads["U1.TP3"].GetNetname() == "USB_DP" and pads["U1.TP2"].GetNetname() == "USB_DM")
check("Pico: USB-Kante liegt hoechstens 1,3 mm hinter der Platinenkante (Stecker passt)", 0 <= px0 - S["mb_tab_x0"] <= 1.3, f"{px0 - S['mb_tab_x0']:.2f} mm")
gnd_ok = all(pads[f"U1.{n}"].GetNetname() == "GND" for n in (3, 8, 13, 18, 23, 28, 33, 38))
check("Pico: Pins 3, 8, 13, 18, 23, 28, 33, 38 an GND; Pin 40 (VBUS) an +5V", gnd_ok and pads["U1.40"].GetNetname() == "+5V")

# ------------------------------------------------- 4. Abgleich mit Firmware --
print("4. Abgleich mit der Tastenfirmware")
fw = dict(re.findall(r'\("(\w+)",\s*board\.(GP\d+),', open(os.path.join(ROOT, "software", "pico", "code.py"), encoding="utf-8").read()))
gp_pin = {f"GP{g}": p for g, p in zip(range(0, 16), (1, 2, 4, 5, 6, 7, 9, 10, 11, 12, 14, 15, 16, 17, 19, 20))}   # Pico-Datenblatt, Pinbelegung
ok = len(fw) == 11
for name, gp in fw.items():
    p = pads[f"U1.{gp_pin[gp]}"]
    sw = [f for f in board.GetFootprints() if f.GetValue() == name and f.GetReference().startswith("SW")]
    good = len(sw) == 1 and p.GetNetname() == f"BTN_{name}" and any(q.GetNetname() == f"BTN_{name}" for q in sw[0].Pads()) and any(q.GetNetname() == "GND" for q in sw[0].Pads())
    ok = ok and good
    if not good:
        print("     Abweichung:", name, gp, p.GetNetname())
check("11 Taster: Firmware-GPIO = Pico-Pin auf der Platine, Gegenkontakt an GND", ok, ", ".join(f"{n}={g}" for n, g in fw.items()))

# -------------------------------------------- 5. Verbindungen nachverfolgen --
print("5. Verbindungstest im Kupferbild")
# Kupfer je Lage als Flaechen: Loetaugen, Leiterbahnen, Vias, gefuellte Masseflaechen.
layers = {pcbnew.F_Cu: [], pcbnew.B_Cu: []}          # (Flaeche, Bezeichnung)
def pad_geom(p):
    x, y = XY(p.GetPosition()); s = p.GetSize()
    if p.GetShape() == pcbnew.PAD_SHAPE_CIRCLE:
        return Point(x, y).buffer(s.x / 2e6, 24)
    return box(x - s.x / 2e6, y - s.y / 2e6, x + s.x / 2e6, y + s.y / 2e6)
plated = []
for key, p in pads.items():
    if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
        continue
    g = pad_geom(p)
    for l in layers:
        if p.IsOnLayer(l):
            layers[l].append((g, key))
    if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
        plated.append(key)
n_trk = n_via = 0
for t in board.GetTracks():
    if t.Type() == pcbnew.PCB_VIA_T:
        x, y = XY(t.GetPosition()); n_via += 1
        g = Point(x, y).buffer(t.GetWidth() / 2e6, 24)
        for l in layers:
            layers[l].append((g, f"via{n_via}"))
        plated.append(f"via{n_via}")
    else:
        n_trk += 1
        g = LineString([XY(t.GetStart()), XY(t.GetEnd())]).buffer(t.GetWidth() / 2e6, 8)
        layers[t.GetLayer()].append((g, f"trk{n_trk}"))
n_isl = 0
for z in board.Zones():
    if z.GetIsRuleArea():
        continue
    l = z.GetLayer()
    polys = z.GetFilledPolysList(l)
    for i in range(polys.OutlineCount()):
        o = polys.Outline(i)
        shell = [XY(o.CPoint(j)) for j in range(o.PointCount())]
        hs = []
        for h in range(polys.HoleCount(i)):
            ho = polys.Hole(i, h)
            hs.append([XY(ho.CPoint(j)) for j in range(ho.PointCount())])
        n_isl += 1
        layers[l].append((Polygon(shell, hs).buffer(0), f"zone{n_isl}"))
# Verbundene Gruppen per Union-Find: Beruehrung auf einer Lage oder dasselbe durchkontaktierte Element
parent = {}
def find(a):
    parent.setdefault(a, a)
    while parent[a] != a:
        parent[a] = parent[parent[a]]
        a = parent[a]
    return a
def union(a, b):
    ra, rb = find(a), find(b)
    if ra != rb:
        parent[ra] = rb
from shapely.strtree import STRtree
for l, items in layers.items():
    geoms = [g for g, _ in items]
    tree = STRtree(geoms)
    for i, (g, name) in enumerate(items):
        find((name, l))
        for j in tree.query(g):
            if j > i and g.intersects(geoms[j]) and g.intersection(geoms[j]).area > 1e-6:
                union((name, l), (items[j][1], l))
for name in plated:
    union((name, pcbnew.F_Cu), (name, pcbnew.B_Cu))
def group(key):
    p = pads[key]
    return find((key, pcbnew.F_Cu if p.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu))
ok = True
groups = {}
for netname, keys in net["netze"].items():
    gs = {group(k) for k in keys}
    if len(gs) != 1:
        ok = False
        print("     nicht durchgehend verbunden:", netname, keys)
    groups[netname] = gs
check("jedes Netz ist von Anschluss zu Anschluss durchgehend verbunden", ok, f"{len(net['netze'])} Netze, {sum(len(v) for v in net['netze'].values())} Anschluesse")
allg = {}
short = []
for netname, gs in groups.items():
    for g in gs:
        if g in allg and allg[g] != netname:
            short.append((allg[g], netname))
        allg[g] = netname
check("kein Kurzschluss zwischen verschiedenen Netzen", not short, str(short) if short else "")
free = [k for k, p in pads.items() if p.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH and p.GetNetname() == ""]
bad = [k for k in free if group(k) in allg]
check("unbenutzte Loetaugen beruehren kein Netz", not bad, f"{len(free)} freie Augen" + (f", FEHLER bei {bad}" if bad else ""))

report["zaehlung"] = {"leiterbahnstuecke": n_trk, "vias": n_via, "loetaugen": len([p for p in pads.values() if p.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH]),
                      "bohrungen_nicht_metallisiert": len([p for p in pads.values() if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH])}
json.dump(report, open(os.path.join(HERE, "pruefbericht_platine.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("GESAMT:", "bestanden" if report["bestanden"] else "NICHT bestanden")
sys.exit(0 if report["bestanden"] else 1)
