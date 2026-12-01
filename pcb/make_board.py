#!/usr/bin/env python3
# =====================================================================
#  ZOCKZIEGEL-Hauptplatine Rev A  –  erzeugt die Leiterplatte fuer KiCad
#
#  Die Platine ersetzt die Lochrasterplatine: gleiche Lage, gleiche Taster-
#  positionen, gleiche vier Befestigungsloecher. Alle Masse stammen aus
#  cad/zockziegel.scad (eine Quelle fuer Gehaeuse UND Platine).
#
#  Aufruf:   python3 pcb/make_board.py
#  Braucht:  KiCad 7 (Python-Modul "pcbnew"), numpy, shapely
#  Ergebnis: pcb/zockziegel_hauptplatine.kicad_pcb  +  pcb/netzliste.json
#
#  Koordinaten im Skript = Geraetekoordinaten von VORN gesehen (X nach
#  rechts, Y nach oben, Millimeter). "F" = Vorderseite (Taster), "B" =
#  Rueckseite (Pico). Die Leiterbahnen verlegt ein kleiner Rasterverleger
#  (A*); geprueft wird das Ergebnis danach von KiCad selbst (check_board.py).
# =====================================================================
import heapq
import json
import math
import os
import re
import sys

import numpy as np
import pcbnew
import shapely
from pcbnew import FromMM, VECTOR2I
from shapely.geometry import LineString, Point, Polygon, box

HERE = os.path.dirname(os.path.abspath(__file__))
SCAD = os.path.join(HERE, "..", "cad", "zockziegel.scad")
OUT = os.path.join(HERE, "zockziegel_hauptplatine.kicad_pcb")
REV = "Rev A"

# ------------------------------------------------ Parameter aus dem CAD ---
def scad_params(path):
    vals = {}
    for m in re.finditer(r"\b([A-Za-z_]\w*)\s*=\s*(-?\d+(?:\.\d+)?)\s*;", open(path, encoding="utf-8").read()):
        vals.setdefault(m.group(1), float(m.group(2)))
    return vals

S = scad_params(SCAD)
W, PITCH = S["W"], S["P"]
def col_x(c): return W / 2 + (c - (S["pb_cols"] - 1) / 2) * PITCH
def row_y(r): return S["row0_y"] - r * PITCH
PB_X0 = W / 2 - S["pb_w"] / 2
PB_X1 = PB_X0 + S["pb_w"]
PB_Y1 = S["row0_y"] + (S["pb_h"] - (S["pb_rows"] - 1) * PITCH) / 2
PB_Y0 = PB_Y1 - S["pb_h"]
TAB_X0, TAB_X1, TAB_Y0, RAD = S["mb_tab_x0"], S["mb_tab_x1"], S["mb_tab_y0"], S["mb_r"]
R35 = 3.5 * PITCH
DPAD_C = (col_x(5), row_y(6))
ABXY_C = (col_x(18), row_y(6))
HOLES = [(col_x(0), row_y(0)), (col_x(23), row_y(0)), (col_x(0), row_y(17)), (col_x(23), row_y(17))]
SLIDE_C = (col_x(4), row_y(17))

# Taster: Name, Mitte, Drehung (0 = 6,5 mm waagrecht), Pico-Pin, GPIO, Tastaturcode (nur zur Doku)
SWITCHES = [
    ("UP",     (DPAD_C[0], DPAD_C[1] + R35), 90,  4, "GP2",  "Pfeil hoch"),
    ("DOWN",   (DPAD_C[0], DPAD_C[1] - R35), 90,  5, "GP3",  "Pfeil runter"),
    ("LEFT",   (DPAD_C[0] - R35, DPAD_C[1]),  0,  6, "GP4",  "Pfeil links"),
    ("RIGHT",  (DPAD_C[0] + R35, DPAD_C[1]),  0,  7, "GP5",  "Pfeil rechts"),
    ("A",      (ABXY_C[0] + R35, ABXY_C[1]),  0,  9, "GP6",  "Leertaste"),
    ("B",      (ABXY_C[0], ABXY_C[1] - R35), 90, 10, "GP7",  "Z"),
    ("X",      (ABXY_C[0], ABXY_C[1] + R35), 90, 11, "GP8",  "X"),
    ("Y",      (ABXY_C[0] - R35, ABXY_C[1]),  0, 12, "GP9",  "C"),
    ("START",  (col_x(16.5), row_y(14)),      0, 14, "GP10", "Enter"),
    ("SELECT", (col_x(6.5), row_y(14)),       0, 15, "GP11", "Escape"),
    ("MENU",   (col_x(11.5), row_y(14)),      0, 16, "GP12", "F13"),
]
PICO_GND_PINS = [3, 8, 13, 18, 23, 28, 33, 38]
PICO_VBUS_PIN = 40
PICO_C = (S["mb_pico_x0"] + 25.5, S["mb_pico_yc"])          # Mitte des Pico (51 x 21 mm)
PAM_X0, PAM_Y1 = S["mb_pam_x0"], S["mb_pam_y1"]
J1_X, J1_Y0 = S["mb_j1_x"], S["mb_j1_y0"]
# Reihenfolge von oben nach unten: was weit nach rechts muss, liegt oben; die vier USB-Adern
# (5V, D+, D-, GND) liegen unten nebeneinander - wie in einem USB-Kabel.
J1 = [("LBO", "LBO"), ("BAT", "BATLOW"), ("AUD", "AUD_PWM"), ("EN", "EN"), ("GND", "GND"),
      ("5V", "+5V"), ("D+", "USB_DP"), ("D-", "USB_DM"), ("GND", "GND")]
PAS_X0, PAS_Y1, PAS_Y2 = S["mb_pas_x0"], S["mb_pas_y1"], S["mb_pas_y2"]

# ------------------------------------------------------ Fertigungsregeln ---
TRACK_W = 0.40      # alle Leiterbahnen
VIA_D, VIA_DRILL = 0.90, 0.50
CLR = 0.30          # Abstand, den der Verleger einhaelt
CLR_MIN = 0.20      # Mindestabstand in den KiCad-Regeln (Fertiger: 0,127 mm und weniger)
EDGE_CLR = 0.40     # Kupfer bis Platinenkante
HOLE_CLR = 0.30     # Kupfer bis Bohrung
GRID = 0.25
MARGIN = 0.05       # Reserve fuer die Rasterung
GND_EXTRA = 0.55    # zusaetzlicher Abstand der Leiterbahnen zu GND-Augen (Platz fuer die Stege der Masseflaeche)

# ------------------------------------------------------------ Hilfen ------
OX, OY = 60.0, 160.0            # Lage auf dem KiCad-Blatt
def P(x, y): return VECTOR2I(FromMM(OX + x), FromMM(OY - y))
def MM(v): return FromMM(v)

board = pcbnew.BOARD()
F, B = pcbnew.F_Cu, pcbnew.B_Cu
nets = {}
def net(name):
    if name is None:
        return None
    if name not in nets:
        n = pcbnew.NETINFO_ITEM(board, name)
        board.Add(n)
        nets[name] = n
    return nets[name]

# Geometrie fuer den Verleger: Liste aus (shapely-Flaeche, Netzname|None, Lagen, Art)
copper = []      # Art: "pad_tht", "pad_smd", "npth"
keepouts = []    # (Flaeche, Lagenliste): kein Kupfer
clamp_areas = [] # (Flaeche, Lagenliste): keine Leiterbahnen/Vias (Masseflaeche erlaubt) - dort drueckt Kunststoff auf die Platine
pin_xy = {}      # "REF.PAD" -> (x, y, Lagenliste, Netz)
netlist = {}     # Netz -> ["REF.PAD", ...]
bom_notes = []

def new_fp(ref, value, x, y, back=False, descr=""):
    fp = pcbnew.FOOTPRINT(board)
    fp.SetReference(ref)
    fp.SetValue(value)
    fp.SetDescription(descr)
    fp.SetPosition(P(x, y))
    fp.SetLayer(B if back else F)
    fp.Reference().SetVisible(False)
    fp.Value().SetVisible(False)
    fp.Reference().SetLayer(pcbnew.B_Fab if back else pcbnew.F_Fab)
    fp.Value().SetLayer(pcbnew.B_Fab if back else pcbnew.F_Fab)
    board.Add(fp)
    return fp

def _register(fp, num, x, y, geom, netname, layers, kind):
    copper.append((geom, netname, layers, kind))
    if num:
        key = f"{fp.GetReference()}.{num}"
        if key in pin_xy:                      # zweites Loetauge mit gleicher Nummer
            key += "b"
        pin_xy[key] = (x, y, layers, netname)
        if netname:
            netlist.setdefault(netname, []).append(key)

def pad_tht(fp, num, x, y, drill, dia, netname=None, square=False):
    p = pcbnew.PAD(fp)
    p.SetNumber(str(num))
    p.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
    p.SetShape(pcbnew.PAD_SHAPE_RECT if square else pcbnew.PAD_SHAPE_CIRCLE)
    p.SetLayerSet(p.PTHMask())
    p.SetSize(VECTOR2I(MM(dia), MM(dia)))
    p.SetDrillSize(VECTOR2I(MM(drill), MM(drill)))
    p.SetPosition(P(x, y))
    p.SetLocalCoord()
    if netname:
        p.SetNet(net(netname))
    fp.Add(p)
    geom = box(x - dia / 2, y - dia / 2, x + dia / 2, y + dia / 2) if square else Point(x, y).buffer(dia / 2, 32)
    _register(fp, num, x, y, geom, netname, [F, B], "pad_tht")
    return p

def pad_smd(fp, num, x, y, w, h, back, netname=None):
    p = pcbnew.PAD(fp)
    p.SetNumber(str(num))
    p.SetAttribute(pcbnew.PAD_ATTRIB_SMD)
    p.SetShape(pcbnew.PAD_SHAPE_ROUNDRECT)
    p.SetRoundRectRadiusRatio(0.25)
    ls = pcbnew.LSET()
    ls.AddLayer(B if back else F)
    ls.AddLayer(pcbnew.B_Mask if back else pcbnew.F_Mask)
    p.SetLayerSet(ls)
    p.SetSize(VECTOR2I(MM(w), MM(h)))
    p.SetPosition(P(x, y))
    p.SetLocalCoord()
    if netname:
        p.SetNet(net(netname))
    fp.Add(p)
    _register(fp, num, x, y, box(x - w / 2, y - h / 2, x + w / 2, y + h / 2), netname, [B if back else F], "pad_smd")
    return p

def pad_npth(fp, x, y, d):
    p = pcbnew.PAD(fp)
    p.SetNumber("")
    p.SetAttribute(pcbnew.PAD_ATTRIB_NPTH)
    p.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
    p.SetLayerSet(p.UnplatedHoleMask())
    p.SetSize(VECTOR2I(MM(d), MM(d)))
    p.SetDrillSize(VECTOR2I(MM(d), MM(d)))
    p.SetPosition(P(x, y))
    p.SetLocalCoord()
    fp.Add(p)
    copper.append((Point(x, y).buffer(d / 2, 32), None, [F, B], "npth"))
    return p

def fp_rect(fp, x0, y0, x1, y1, layer, width=0.12):
    s = pcbnew.FP_SHAPE(fp)
    s.SetShape(pcbnew.SHAPE_T_RECT)
    s.SetStart(P(x0, y0))
    s.SetEnd(P(x1, y1))
    s.SetLayer(layer)
    s.SetWidth(MM(width))
    s.SetLocalCoord()
    fp.Add(s)

def courtyard(fp, x0, y0, x1, y1, back=False):
    fp_rect(fp, x0, y0, x1, y1, pcbnew.B_CrtYd if back else pcbnew.F_CrtYd, 0.05)

def line(x0, y0, x1, y1, layer, width=0.15):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(P(x0, y0))
    s.SetEnd(P(x1, y1))
    s.SetLayer(layer)
    s.SetWidth(MM(width))
    board.Add(s)

def rect(x0, y0, x1, y1, layer, width=0.15):
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        line(a[0], a[1], b[0], b[1], layer, width)

def circle(x, y, r, layer, width=0.15):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_CIRCLE)
    s.SetCenter(P(x, y))
    s.SetEnd(P(x + r, y))
    s.SetLayer(layer)
    s.SetWidth(MM(width))
    board.Add(s)

def text(txt, x, y, layer, size=1.0, angle=0, just="c", thick=None):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(txt)
    t.SetLayer(layer)
    t.SetTextSize(VECTOR2I(MM(size), MM(size)))
    t.SetTextThickness(MM(thick if thick else max(0.15, size * 0.15)))
    back = layer in (pcbnew.B_SilkS, pcbnew.B_Fab, pcbnew.B_Cu)
    t.SetMirrored(back)
    if just == "l":
        t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_RIGHT if back else pcbnew.GR_TEXT_H_ALIGN_LEFT)
    elif just == "r":
        t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT if back else pcbnew.GR_TEXT_H_ALIGN_RIGHT)
    t.SetTextAngle(pcbnew.EDA_ANGLE(angle, pcbnew.DEGREES_T))
    t.SetPosition(P(x, y))
    board.Add(t)
    return t

FS, BS = pcbnew.F_SilkS, pcbnew.B_SilkS

# ------------------------------------------------------------- Umriss -----
OUTLINE = [(PB_X0, PB_Y1), (PB_X0, PB_Y0), (TAB_X0, PB_Y0), (TAB_X0, TAB_Y0), (TAB_X1, TAB_Y0),
           (TAB_X1, PB_Y0), (PB_X1, PB_Y0), (PB_X1, PB_Y1)]          # gegen den Uhrzeigersinn (Y nach oben)
board_poly = Polygon(OUTLINE)
board_round = board_poly.buffer(-RAD, 32).buffer(RAD, 32).buffer(RAD, 32).buffer(-RAD, 32)

def draw_outline():
    n = len(OUTLINE)
    t_in, t_out = [], []
    for i, v in enumerate(OUTLINE):
        a, b = OUTLINE[i - 1], OUTLINE[(i + 1) % n]
        u = ((a[0] - v[0]), (a[1] - v[1])); lu = math.hypot(*u); u = (u[0] / lu, u[1] / lu)
        w = ((b[0] - v[0]), (b[1] - v[1])); lw = math.hypot(*w); w = (w[0] / lw, w[1] / lw)
        t1 = (v[0] + u[0] * RAD, v[1] + u[1] * RAD)
        t2 = (v[0] + w[0] * RAD, v[1] + w[1] * RAD)
        c = (v[0] + (u[0] + w[0]) * RAD, v[1] + (u[1] + w[1]) * RAD)
        d = (u[0] + w[0], u[1] + w[1]); ld = math.hypot(*d)
        mid = (c[0] - d[0] / ld * RAD, c[1] - d[1] / ld * RAD)
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_ARC)
        s.SetArcGeometry(P(*t1), P(*mid), P(*t2))
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetWidth(MM(0.1))
        board.Add(s)
        t_in.append(t1); t_out.append(t2)
    for i in range(n):
        a, b = t_out[i], t_in[(i + 1) % n]
        line(a[0], a[1], b[0], b[1], pcbnew.Edge_Cuts, 0.1)

draw_outline()

# ------------------------------------------------------------ Bauteile ----
# --- Befestigungsloecher (M2, wie bisher die vier aufgebohrten Rasterloecher)
for i, (x, y) in enumerate(HOLES):
    fp = new_fp(f"H{i + 1}", "M2", x, y, descr="Befestigungsloch 2,2 mm, nicht metallisiert")
    pad_npth(fp, x, y, 2.2)
    circle(x, y, 3.2, pcbnew.F_Fab, 0.1)   # Auflage des Doms in der Frontschale (6,4 mm)
    circle(x, y, 2.8, pcbnew.B_Fab, 0.1)   # Distanzhuelse (5,6 mm)
    clamp_areas.append((Point(x, y).buffer(3.3, 32), [F, B]))

# --- Taster 6 x 6 mm, Lochbild 6,5 x 4,5 mm (Omron B3F). Elektrisch benutzt wird nur die
#     Diagonale (oben links = Signal, unten rechts = GND); das funktioniert unabhaengig davon,
#     welche Beinchen im Taster intern verbunden sind. Die beiden anderen Augen sind frei.
for i, (name, (cx, cy), rot, pin, gp, key) in enumerate(SWITCHES):
    dx, dy = (3.25, 2.25) if rot == 0 else (2.25, 3.25)
    fp = new_fp(f"SW{i + 1}", name, cx, cy, descr="Kurzhubtaster 6x6 mm, Hoehe 5,0 mm, bedrahtet")
    pad_tht(fp, 1, cx - dx, cy + dy, 1.1, 2.0, f"BTN_{name}")
    pad_tht(fp, 2, cx + dx, cy - dy, 1.1, 2.0, "GND")
    pad_tht(fp, 3, cx + dx, cy + dy, 1.1, 2.0, None)
    pad_tht(fp, 4, cx - dx, cy - dy, 1.1, 2.0, None)
    courtyard(fp, cx - 3.4, cy - 3.4, cx + 3.4, cy + 3.4)
    a, b = (1.9, 0.9) if rot == 0 else (0.9, 1.9)      # Umriss nur zwischen den Loetaugen andeuten
    for s in (-1, 1):
        line(cx - a, cy + 3.0 * s, cx + a, cy + 3.0 * s, FS, 0.12)
        line(cx + 3.0 * s, cy - b, cx + 3.0 * s, cy + b, FS, 0.12)
    circle(cx, cy, 1.75, FS, 0.12)
    rect(cx - 3.0, cy - 3.0, cx + 3.0, cy + 3.0, pcbnew.F_Fab, 0.1)

# --- Schiebeschalter SS-12D00 (3 Stifte in Reihe, Raster 2,5 mm)
sx, sy = SLIDE_C
fp = new_fp("SW12", "EIN/AUS", sx, sy, descr="Schiebeschalter 1xUM, SS-12D00 G4, Raster 2,5 mm")
pad_tht(fp, 1, sx - 2.5, sy, 1.0, 1.7, "GND")
pad_tht(fp, 2, sx, sy, 1.0, 1.7, "EN")
pad_tht(fp, 3, sx + 2.5, sy, 1.0, 1.7, None)
courtyard(fp, sx - 4.5, sy - 2.0, sx + 4.5, sy + 2.0)
rect(sx - 4.25, sy - 1.75, sx + 4.25, sy + 1.75, FS, 0.12)

# --- Raspberry Pi Pico, flach auf der RUECKSEITE (SMD, Randkontakte).
#     Lage der Flaechen nach Pico-Datenblatt Abb. 5 und KiCad-Bibliothek
#     "RaspberryPi_Pico_SMD": Ursprung Modulmitte, USB-Buchse bei yn = -25,5.
#     Einbau: USB-Buchse links, Pin 1 oben links (von vorn gesehen).
def pico_xy(xn, yn):
    return (PICO_C[0] + yn, PICO_C[1] - xn)

fp = new_fp("U1", "Raspberry Pi Pico", PICO_C[0], PICO_C[1], back=True,
            descr="Raspberry Pi Pico (SC0915) als SMD-Modul, Randkontakte von Hand geloetet")
btn_of_pin = {pin: f"BTN_{name}" for name, _, _, pin, _, _ in SWITCHES}
for n in range(1, 41):
    xn = -9.69 if n <= 20 else 9.69
    yn = -24.13 + 2.54 * (n - 1) if n <= 20 else 24.13 - 2.54 * (n - 21)
    x, y = pico_xy(xn, yn)
    nn = "GND" if n in PICO_GND_PINS else "+5V" if n == PICO_VBUS_PIN else btn_of_pin.get(n)
    pad_smd(fp, n, x, y, 1.6, 3.2, True, nn)
# USB-Testpunkte als durchkontaktierte Loecher: von der Vorderseite aus verloeten
tp3 = pico_xy(-1.0, -24.3)   # TP3 = USB D+
tp2 = pico_xy(1.0, -24.3)    # TP2 = USB D-
pad_tht(fp, "TP3", tp3[0], tp3[1], 1.0, 1.6, "USB_DP")
pad_tht(fp, "TP2", tp2[0], tp2[1], 1.0, 1.6, "USB_DM")
# Freibohrungen fuer die Lotperlen unter der USB-Buchse (Datenblatt: Flaechen A-D)
for (xn, yn, d) in ((-2.725, -24.0, 1.3), (2.725, -24.0, 1.3), (-2.425, -20.97, 1.85), (2.425, -20.97, 1.85)):
    pad_npth(fp, *pico_xy(xn, yn), d)
courtyard(fp, PICO_C[0] - 26.8, PICO_C[1] - 11.6, PICO_C[0] + 25.7, PICO_C[1] + 11.6, back=True)
# kupferfreie Zonen unter den unbenutzten Testpunkten (TP1, TP4-TP6) und den SWD-Flaechen
pico_keep = [box(*pico_xy(1.3, -22.3), *pico_xy(-1.3, -19.7)),
             box(*pico_xy(-1.2, -18.8), *pico_xy(-3.8, -11.2)),
             box(*pico_xy(3.7, 21.9), *pico_xy(-3.7, 26.4))]
for k in pico_keep:
    keepouts.append((k, [B]))
# Aufdruck Rueckseite
px0, px1 = PICO_C[0] - 25.5, PICO_C[0] + 25.5
py0, py1 = PICO_C[1] - 10.5, PICO_C[1] + 10.5
for (a, b) in (((px0, py0 + 1.5), (px0, py1 - 1.5)), ((px1, py0 + 1.5), (px1, py1 - 1.5))):
    line(a[0], a[1], b[0], b[1], BS, 0.15)
rect(px0 - 1.3, PICO_C[1] - 4.0, px0 + 4.4, PICO_C[1] + 4.0, pcbnew.B_Fab, 0.1)      # USB-Buchse
rect(px0, py0, px1, py1, pcbnew.B_Fab, 0.1)
# (Texte der Rueckseite sind gespiegelt: man liest sie, wenn man die Platine umdreht)
text("PICO", PICO_C[0] + 4, PICO_C[1] + 3.2, BS, 1.6)
text("Bauteile und Beschriftung sichtbar,", PICO_C[0] + 4, PICO_C[1] + 0.4, BS, 1.0)
text("USB-Buchse an diese Kante  >>>", PICO_C[0] + 2, PICO_C[1] - 1.6, BS, 1.0)
text("alle 40 Randkontakte loeten", PICO_C[0] + 4, PICO_C[1] - 3.6, BS, 1.0)
text("1", pico_xy(-9.69, -24.13)[0], py1 - 3.4, BS, 1.0)
text("20", pico_xy(-9.69, 24.13)[0], py1 - 3.4, BS, 1.0)
text("40", pico_xy(9.69, -24.13)[0], py0 + 3.4, BS, 1.0)
text("21", pico_xy(9.69, 24.13)[0], py0 + 3.4, BS, 1.0)

# --- Verstaerker Adafruit PAM8302A (Art. 2130) hochkant auf der VORDERSEITE, an einer
#     5-poligen Stiftleiste. Masse aus der Eagle-Datei des Herstellers: Platine
#     24,13 x 15,24 mm, Stiftreihe 3,048 mm vom Rand, Stifte GND, Vin, SD, A-, A+.
pam_hy = PAM_Y1 - 3.048
fp = new_fp("U2", "PAM8302A", PAM_X0 + 7.62, pam_hy, descr="Adafruit PAM8302A Mono-Verstaerker, Art. 2130, auf Stiftleiste 1x5")
for k, (lab, nn) in enumerate((("GND", "GND"), ("VIN", "+5V"), ("SD", None), ("A-", "GND"), ("A+", "AUD_K1"))):
    pad_tht(fp, k + 1, PAM_X0 + 2.54 * (k + 1), pam_hy, 1.0, 1.7, nn, square=(k == 0))
courtyard(fp, PAM_X0 - 0.25, PAM_Y1 - 24.13 - 0.25, PAM_X0 + 15.24 + 0.25, PAM_Y1 + 0.25)
rect(PAM_X0, PAM_Y1 - 24.13, PAM_X0 + 15.24, PAM_Y1, FS, 0.15)
for k, lab in enumerate(("GND", "VIN", "SD", "A-", "A+")):
    text(lab, PAM_X0 + 2.54 * (k + 1), pam_hy - 2.6, FS, 0.8, angle=90, just="r")
text("VERSTAERKER", PAM_X0 + 7.62, PAM_Y1 - 13.2, FS, 1.0)
text("PAM8302A", PAM_X0 + 7.62, PAM_Y1 - 15.0, FS, 1.0)
text("auf Stiftleiste", PAM_X0 + 7.62, PAM_Y1 - 16.8, FS, 0.8)
for (dxm, lab) in ((9.293, "+"), (5.793, "-")):                      # Lautsprecher-Augen des Moduls
    circle(PAM_X0 + dxm, PAM_Y1 - 20.447, 0.9, FS, 0.12)
text("Lautsprecher", PAM_X0 + 7.62, PAM_Y1 - 22.6, FS, 0.8)

# --- Loetaugen fuer die Litzen
fp = new_fp("J1", "Litzen", J1_X, J1_Y0, descr="9 Loetaugen fuer Litzen, Bohrung 1,0 mm")
for k, (lab, nn) in enumerate(J1):
    y = J1_Y0 - 2.54 * k
    pad_tht(fp, k + 1, J1_X, y, 1.0, 1.9, nn, square=(k == 0))
    text(lab, J1_X + 1.5, y, FS, 0.8, just="l")
    text(lab, J1_X + 1.5, y, BS, 0.8, just="l")
courtyard(fp, J1_X - 1.2, J1_Y0 - 2.54 * 8 - 1.2, J1_X + 1.2, J1_Y0 + 1.2)

# --- Widerstaende (liegend, Raster 10,16 mm) und Kondensatoren (Raster 2,54 oder 5,08 mm)
def resistor(ref, value, x, y, n1, n2):
    fp = new_fp(ref, value, x + 5.08, y, descr="Widerstand 0,25 W, liegend, Raster 10,16 mm")
    pad_tht(fp, 1, x, y, 0.8, 1.6, n1)
    pad_tht(fp, 2, x + 10.16, y, 0.8, 1.6, n2)
    courtyard(fp, x - 1.0, y - 1.4, x + 11.16, y + 1.4)
    rect(x + 1.93, y - 1.25, x + 8.23, y + 1.25, FS, 0.12)
    text(f"{ref} {value}", x + 5.08, y, FS, 0.8)

def capacitor(ref, value, x_sig, y, direction, n_sig):
    xs = [x_sig, x_sig + 2.54 * direction, x_sig + 5.08 * direction]
    fp = new_fp(ref, value, xs[1], y, descr="Keramikkondensator bedrahtet, Raster 2,54 oder 5,08 mm, Bauhoehe max. 5,5 mm")
    pad_tht(fp, 1, xs[0], y, 0.8, 1.6, n_sig, square=True)
    pad_tht(fp, 2, xs[1], y, 0.8, 1.6, "GND")
    pad_tht(fp, 2, xs[2], y, 0.8, 1.6, "GND")
    courtyard(fp, min(xs) - 1.0, y - 1.4, max(xs) + 1.0, y + 1.4)
    rect(min(xs) - 0.95, y - 1.35, max(xs) + 0.95, y + 1.35, FS, 0.12)

resistor("R1", "270", PAS_X0, PAS_Y1, "AUD_PWM", "AUD_K1")
resistor("R2", "150", PAS_X0, PAS_Y2, "GND", "AUD_K1")
capacitor("C1", "33n", PAS_X0 + 13.0, PAS_Y1, +1, "AUD_K1")
capacitor("C2", "100n", PAS_X0 + 18.08, PAS_Y2, -1, "BATLOW")
resistor("R3", "560k", PAS_X0 + 21.0, PAS_Y1, "BATLOW", "LBO")
resistor("R4", "1M", PAS_X0 + 21.0, PAS_Y2, "BATLOW", "GND")
text("oben C1 33n", PAS_X0 + 15.54, PAS_Y2 - 2.2, FS, 0.8)
text("unten C2 100n", PAS_X0 + 15.54, PAS_Y2 - 3.5, FS, 0.8)

# --- Auflagepunkt der Kippschraube des Steuerkreuzes: kupferfrei, nur Aufdruck
keepouts.append((Point(*DPAD_C).buffer(2.6, 32), [F]))
circle(DPAD_C[0], DPAD_C[1], 2.0, FS, 0.12)

# --- Beschriftung
for i, (name, (cx, cy), rot, pin, gp, key) in enumerate(SWITCHES):
    if name in ("START", "SELECT", "MENU"):
        text(name, cx, cy + 4.3, FS, 0.9)
    else:
        off = {"UP": (5.0, 0), "DOWN": (5.6, 0), "LEFT": (0, -4.2), "RIGHT": (0, -4.2),
               "A": (0, -4.2), "Y": (0, -4.2), "X": (4.6, 0), "B": (4.6, 0)}[name]
        text(name, cx + off[0], cy + off[1], FS, 0.9)
text("AUS", sx - 2.6, sy + 2.7, FS, 0.8)
text("EIN", sx + 2.6, sy + 2.7, FS, 0.8)
text(f"ZOCKZIEGEL  Hauptplatine {REV}  Vorderseite", W / 2, PB_Y1 - 1.5, FS, 1.1, thick=0.18)
text(f"ZOCKZIEGEL  Hauptplatine {REV}  Rueckseite", W / 2, PB_Y1 - 1.5, BS, 1.1, thick=0.18)
circle(S["spk_x"], S["spk_y"], 9.0, FS, 0.12)
text("Lautsprecher:", S["spk_x"], S["spk_y"] + 3.2, FS, 0.9)
text("hier Schaum-", S["spk_x"], S["spk_y"] + 0.8, FS, 0.9)
text("klebeband", S["spk_x"], S["spk_y"] - 0.8, FS, 0.9)
text("aufkleben", S["spk_x"], S["spk_y"] - 2.4, FS, 0.9)
text("D+", tp3[0] + 1.25, tp3[1], FS, 0.8, just="l")          # USB-Testpunkte: von dieser Seite verloeten
text("D-", tp2[0] + 1.25, tp2[1], FS, 0.8, just="l")
text("USB-Punkte", tp3[0] + 1.9, tp3[1] + 5.4, FS, 0.8, angle=90)
text("von vorn loeten", tp3[0] + 3.1, tp3[1] + 7.3, FS, 0.8, angle=90) if False else None

# ----------------------------------------------------- Netze zum Verlegen --
ROUTE_ORDER = ["USB_DM", "USB_DP", "+5V", "EN", "AUD_PWM", "AUD_K1", "BATLOW", "LBO",
               "BTN_LEFT", "BTN_UP", "BTN_DOWN", "BTN_RIGHT", "BTN_SELECT", "BTN_MENU",
               "BTN_START", "BTN_Y", "BTN_X", "BTN_B", "BTN_A"]
net_id = {n: i + 1 for i, n in enumerate(sorted(netlist))}
for n in ROUTE_ORDER:
    assert n in netlist, n
assert set(netlist) == set(ROUTE_ORDER) | {"GND"}, set(netlist) ^ set(ROUTE_ORDER)

# ------------------------------------------------------- Rasterverleger ---
GX0, GY0 = PB_X0 - 0.5, TAB_Y0 - 0.5
NX = int(round((PB_X1 + 0.5 - GX0) / GRID)) + 1
NY = int(round((PB_Y1 + 0.5 - GY0) / GRID)) + 1
XS = GX0 + np.arange(NX) * GRID
YS = GY0 + np.arange(NY) * GRID
XX, YY = np.meshgrid(XS, YS)
LAYERS = [F, B]
trk = {F: np.zeros((NY, NX), np.int16), B: np.zeros((NY, NX), np.int16)}   # 0 frei, -1 gesperrt, n = nur Netz n
via_ok = np.zeros((NY, NX), np.int16)

def mark(arr, geom, owner):
    x0, y0, x1, y1 = geom.bounds
    i0 = max(0, int(math.floor((x0 - GX0) / GRID))); i1 = min(NX, int(math.ceil((x1 - GX0) / GRID)) + 1)
    j0 = max(0, int(math.floor((y0 - GY0) / GRID))); j1 = min(NY, int(math.ceil((y1 - GY0) / GRID)) + 1)
    if i0 >= i1 or j0 >= j1:
        return
    m = shapely.contains_xy(geom, XX[j0:j1, i0:i1], YY[j0:j1, i0:i1])
    cur = arr[j0:j1, i0:i1]
    if owner < 0:
        cur[m] = -1
    else:
        cur[m & (cur == 0)] = owner
        cur[m & (cur != owner)] = -1

T_PAD = CLR + TRACK_W / 2 + MARGIN            # Bahnmitte bis fremdes Kupfer
V_PAD = CLR + VIA_D / 2 + MARGIN              # Via-Mitte bis fremdes Kupfer
inside_t = shapely.contains_xy(board_round.buffer(-(EDGE_CLR + TRACK_W / 2 + MARGIN)), XX, YY)
inside_v = shapely.contains_xy(board_round.buffer(-(EDGE_CLR + VIA_D / 2 + MARGIN)), XX, YY)
for l in LAYERS:
    trk[l][~inside_t] = -1
via_ok[~inside_v] = -1
for geom, nn, layers, kind in copper:
    if kind == "npth":
        for l in LAYERS:
            mark(trk[l], geom.buffer(HOLE_CLR + TRACK_W / 2 + MARGIN), -1)
        mark(via_ok, geom.buffer(HOLE_CLR + 0.2 + VIA_D / 2 + MARGIN), -1)
    else:
        owner = net_id[nn] if nn else -1
        for l in layers:
            # um GND-Augen mehr Platz lassen: dort braucht die Masseflaeche Raum fuer ihre Stege
            mark(trk[l], geom.buffer(T_PAD + (GND_EXTRA if nn == "GND" else 0.0)), owner)
        mark(via_ok, geom.buffer(V_PAD + (0.3 if kind == "pad_tht" else 0.0)), -1)
for geom, layers in keepouts + clamp_areas:
    for l in layers:
        mark(trk[l], geom.buffer(TRACK_W / 2 + MARGIN), -1)
    mark(via_ok, geom.buffer(VIA_D / 2 + MARGIN), -1)

DIRS = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
DCOST = [1.0, 1.4142] * 4
VIA_COST = 10.0
TURN = {0: 0.0, 1: 0.35, 2: 1.2}
# Vorzugsrichtungen: vorn eher waagrecht, hinten eher senkrecht - dann kreuzen sich Leitungen sauber
BIAS = [[1.0, 1.3, 1.8, 1.3, 1.0, 1.3, 1.8, 1.3],
        [1.8, 1.3, 1.0, 1.3, 1.8, 1.3, 1.0, 1.3]]

def node_of(x, y):
    return int(round((x - GX0) / GRID)), int(round((y - GY0) / GRID))

def route(netname, sources, targets):
    """sources/targets: Mengen aus (Lagenindex, iy, ix). Liefert Knotenliste Quelle -> Ziel."""
    nid = net_id[netname]
    ok = [((trk[l] == 0) | (trk[l] == nid)) for l in LAYERS]
    okv = ((via_ok == 0) | (via_ok == nid)) & ok[0] & ok[1]
    ok = [a.tolist() for a in ok]
    okv = okv.tolist()
    tset = set(targets)
    tl = list(tset)
    tx = np.array([t[2] for t in tl]); ty = np.array([t[1] for t in tl])
    if len(tl) > 40:                                   # Heuristik nur gegen eine Auswahl rechnen
        sel = np.linspace(0, len(tl) - 1, 40).astype(int)
        tx, ty = tx[sel], ty[sel]
    def h(iy, ix):
        dx = np.abs(tx - ix); dy = np.abs(ty - iy)
        return float(np.min(np.maximum(dx, dy) + 0.4142 * np.minimum(dx, dy))) * 0.999
    best = {}
    heap = []
    cnt = 0
    for (li, iy, ix) in sources:
        st = (li, iy, ix, 8)
        best[st] = 0.0
        heapq.heappush(heap, (h(iy, ix), cnt, 0.0, st, None)); cnt += 1
    came = {}
    while heap:
        f, _, g, st, prev = heapq.heappop(heap)
        if st in came:
            continue
        came[st] = prev
        li, iy, ix, d = st
        if (li, iy, ix) in tset:
            path = []
            while st is not None:
                path.append(st[:3])
                st = came[st]
            return path[::-1]
        for nd in range(8):
            if d != 8:
                turn = min((nd - d) % 8, (d - nd) % 8)
                if turn > 2:
                    continue
                tc = TURN[turn]
            else:
                tc = 0.0
            dx, dy = DIRS[nd]
            jx, jy = ix + dx, iy + dy
            if not (0 <= jx < NX and 0 <= jy < NY) or not ok[li][jy][jx]:
                continue
            ns = (li, jy, jx, nd)
            ng = g + DCOST[nd] * BIAS[li][nd] + tc
            if ng < best.get(ns, 1e18):
                best[ns] = ng
                heapq.heappush(heap, (ng + h(jy, jx), cnt, ng, ns, st)); cnt += 1
        if okv[iy][ix]:
            ns = (1 - li, iy, ix, 8)
            ng = g + VIA_COST
            if ng < best.get(ns, 1e18):
                best[ns] = ng
                heapq.heappush(heap, (ng + h(iy, ix), cnt, ng, ns, st)); cnt += 1
    return None

tracks = []   # (netz, lage, (x0, y0), (x1, y1))
vias = []     # (netz, (x, y))

def commit(netname, path, start_xy=None, end_xy=None):
    nid = net_id[netname]
    pts = [(p[0], GX0 + p[2] * GRID, GY0 + p[1] * GRID) for p in path]
    segs = []
    i = 0
    while i < len(pts) - 1:
        if pts[i][0] != pts[i + 1][0]:
            vias.append((netname, (pts[i][1], pts[i][2])))
            v = Point(pts[i][1], pts[i][2])
            for l in LAYERS:
                mark(trk[l], v.buffer(VIA_D / 2 + CLR + TRACK_W / 2 + MARGIN), nid)
            mark(via_ok, v.buffer(VIA_D + 0.35), -1)
            i += 1
            continue
        j = i + 1
        d0 = (pts[j][1] - pts[i][1], pts[j][2] - pts[i][2])
        while j + 1 < len(pts) and pts[j + 1][0] == pts[i][0]:
            d1 = (pts[j + 1][1] - pts[j][1], pts[j + 1][2] - pts[j][2])
            if abs(d0[0] * d1[1] - d0[1] * d1[0]) > 1e-9 or d0[0] * d1[0] + d0[1] * d1[1] <= 0:
                break
            j += 1
        segs.append((LAYERS[pts[i][0]], (pts[i][1], pts[i][2]), (pts[j][1], pts[j][2])))
        i = j
    if start_xy is not None and (abs(start_xy[0] - pts[0][1]) > 1e-6 or abs(start_xy[1] - pts[0][2]) > 1e-6):
        segs.insert(0, (LAYERS[pts[0][0]], start_xy, (pts[0][1], pts[0][2])))
    if end_xy is not None and (abs(end_xy[0] - pts[-1][1]) > 1e-6 or abs(end_xy[1] - pts[-1][2]) > 1e-6):
        segs.append((LAYERS[pts[-1][0]], (pts[-1][1], pts[-1][2]), end_xy))
    for l, a, b in segs:
        tracks.append((netname, l, a, b))
        ls = LineString([a, b])
        mark(trk[l], ls.buffer(TRACK_W + CLR + MARGIN), nid)
        mark(via_ok, ls.buffer(TRACK_W / 2 + CLR + VIA_D / 2 + MARGIN), nid)
    return [(LAYERS.index(l), a, b) for l, a, b in segs]

def pin_nodes(key):
    x, y, layers, nn = pin_xy[key]
    ix, iy = node_of(x, y)
    return {(LAYERS.index(l), iy, ix) for l in layers}

failed = []
for netname in ([] if os.environ.get("ZZ_NO_ROUTE") else ROUTE_ORDER):
    pins = netlist[netname]
    # mit dem Stift beginnen, der am weitesten links unten liegt; danach jeweils den naechsten anhaengen
    todo = sorted(pins, key=lambda k: (pin_xy[k][0] + pin_xy[k][1]))
    tree = set(pin_nodes(todo[0]))
    done = [todo.pop(0)]
    while todo:
        todo.sort(key=lambda k: min(math.hypot(pin_xy[k][0] - pin_xy[d][0], pin_xy[k][1] - pin_xy[d][1]) for d in done))
        k = todo.pop(0)
        path = route(netname, pin_nodes(k), tree)
        if path is None:
            failed.append((netname, k))
            print("NICHT VERLEGT:", netname, k)
            continue
        x, y, _, _ = pin_xy[k]
        commit(netname, path, start_xy=(x, y))
        for p in path:
            tree.add(p)
        tree |= pin_nodes(k)
        done.append(k)
    print(f"verlegt: {netname:11s} Stifte {len(pins)}")
if failed:
    print("FEHLER: nicht alle Netze verlegt:", failed)

# Endpunkte, die auf einem Rasterknoten neben der Lotaugenmitte enden: kurzes Stueck zur Mitte
for netname in ROUTE_ORDER:
    for k in netlist[netname]:
        x, y, layers, _ = pin_xy[k]
        ix, iy = node_of(x, y)
        gx, gy = GX0 + ix * GRID, GY0 + iy * GRID
        if abs(gx - x) < 1e-6 and abs(gy - y) < 1e-6:
            continue
        for l in layers:
            if any(t[0] == netname and t[1] == l and ((abs(t[2][0] - gx) < 1e-6 and abs(t[2][1] - gy) < 1e-6) or
                                                      (abs(t[3][0] - gx) < 1e-6 and abs(t[3][1] - gy) < 1e-6)) for t in tracks):
                if not any(t[0] == netname and t[1] == l and (t[2] == (x, y) or t[3] == (x, y)) for t in tracks):
                    tracks.append((netname, l, (gx, gy), (x, y)))

for netname, l, a, b in tracks:
    t = pcbnew.PCB_TRACK(board)
    t.SetStart(P(*a)); t.SetEnd(P(*b))
    t.SetWidth(MM(TRACK_W)); t.SetLayer(l); t.SetNet(net(netname))
    board.Add(t)
for netname, (x, y) in vias:
    v = pcbnew.PCB_VIA(board)
    v.SetViaType(pcbnew.VIATYPE_THROUGH)
    v.SetPosition(P(x, y)); v.SetWidth(MM(VIA_D)); v.SetDrill(MM(VIA_DRILL))
    v.SetLayerPair(F, B); v.SetNet(net(netname))
    board.Add(v)

# ------------------------------------------- Masseflaechen + Verbindungs-Vias
gnd_id = net_id["GND"]
stitch = []
free = (via_ok == 0) & ((trk[F] == 0) | (trk[F] == gnd_id)) & ((trk[B] == 0) | (trk[B] == gnd_id))
pico_body = box(PICO_C[0] - 27.0, PICO_C[1] - 12.0, PICO_C[0] + 25.6, PICO_C[1] + 12.0)
for y in np.arange(TAB_Y0 + 2.0, PB_Y1 - 1.0, 7.0):
    for x in np.arange(PB_X0 + 2.0, PB_X1 - 1.0, 7.0):
        ix, iy = node_of(x, y)
        if not free[iy, ix]:
            continue
        gx, gy = GX0 + ix * GRID, GY0 + iy * GRID
        if pico_body.contains(Point(gx, gy)):
            continue                                    # keine zusaetzlichen Vias unter dem Pico
        if any(math.hypot(gx - sx_, gy - sy_) < 5.0 for sx_, sy_ in stitch):
            continue
        stitch.append((gx, gy))
for (x, y) in stitch:
    v = pcbnew.PCB_VIA(board)
    v.SetViaType(pcbnew.VIATYPE_THROUGH)
    v.SetPosition(P(x, y)); v.SetWidth(MM(VIA_D)); v.SetDrill(MM(VIA_DRILL))
    v.SetLayerPair(F, B); v.SetNet(net("GND"))
    board.Add(v)

def add_zone(layer, netname=None, poly=None, keepout=False, name=""):
    z = pcbnew.ZONE(board)
    z.SetLayer(layer)
    o = z.Outline()
    o.NewOutline()
    pts = list(poly.exterior.coords)[:-1]
    for (x, y) in pts:
        o.Append(MM(OX + x), MM(OY - y))
    if keepout:
        z.SetIsRuleArea(True)
        z.SetDoNotAllowCopperPour(True)
        z.SetDoNotAllowTracks(True)
        z.SetDoNotAllowVias(True)
        z.SetDoNotAllowPads(False)
        z.SetDoNotAllowFootprints(False)
    else:
        z.SetNet(net(netname))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetLocalClearance(MM(CLR))
        z.SetMinThickness(MM(0.25))
        z.SetThermalReliefGap(MM(0.3))
        z.SetThermalReliefSpokeWidth(MM(0.5))
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    z.SetZoneName(name)
    board.Add(z)
    return z

for geom, layers in keepouts:
    for l in layers:
        add_zone(l, poly=geom.simplify(0.02), keepout=True, name="kupferfrei")
area = box(PB_X0 - 1, TAB_Y0 - 1, PB_X1 + 1, PB_Y1 + 1)
add_zone(F, "GND", area, name="GND vorn")
add_zone(B, "GND", area, name="GND hinten")

# ------------------------------------------------------- Regeln, Speichern --
ds = board.GetDesignSettings()
ds.m_MinClearance = MM(CLR_MIN)
ds.m_TrackMinWidth = MM(0.2)
ds.m_ViasMinSize = MM(0.6)
ds.m_ViasMinAnnularWidth = MM(0.13)
ds.m_MinThroughDrill = MM(0.3)
ds.m_CopperEdgeClearance = MM(0.3)
ds.m_HoleClearance = MM(0.25)
ds.m_HoleToHoleMin = MM(0.5)
ds.m_SilkClearance = MM(0.0)
ds.m_MinSilkTextHeight = MM(0.8)
ds.m_MinSilkTextThickness = MM(0.12)
ds.SetBoardThickness(MM(1.6))
ds.m_SolderMaskExpansion = MM(0.05)
nc = board.GetAllNetClasses()["Default"]
nc.SetClearance(MM(CLR_MIN))
nc.SetTrackWidth(MM(TRACK_W))
nc.SetViaDiameter(MM(VIA_D))
nc.SetViaDrill(MM(VIA_DRILL))

tb = board.GetTitleBlock()
tb.SetTitle("ZOCKZIEGEL Hauptplatine")
tb.SetRevision(REV)
tb.SetComment(0, "erzeugt von pcb/make_board.py - nicht von Hand aendern")

pcbnew.SaveBoard(OUT, board)
# Masseflaechen fuellen: erst nach dem Speichern und Neuladen (so wie KiCad es selbst tut)
board = pcbnew.LoadBoard(OUT)
board.BuildConnectivity()
pcbnew.ZONE_FILLER(board).Fill(board.Zones())
pcbnew.SaveBoard(OUT, board)

# Regelpruefung: die Bauteil-Grundrisse erzeugt dieses Skript selbst, es gibt keine Bibliothek dazu
pro = OUT.replace(".kicad_pcb", ".kicad_pro")
pj = json.load(open(pro, encoding="utf-8"))
pj["board"]["design_settings"]["rule_severities"]["lib_footprint_issues"] = "ignore"
pj["board"]["design_settings"]["rule_severities"]["lib_footprint_mismatch"] = "ignore"
json.dump(pj, open(pro, "w", encoding="utf-8"), indent=2)

json.dump({
    "rev": REV,
    "netze": {n: sorted(v) for n, v in sorted(netlist.items())},
    "stifte": {k: {"x": round(v[0], 3), "y": round(v[1], 3), "netz": v[3]} for k, v in sorted(pin_xy.items())},
    "taster": [{"name": n, "x": round(c[0], 3), "y": round(c[1], 3), "pico_pin": p, "gpio": g, "taste": k}
               for n, c, r, p, g, k in SWITCHES],
    "umriss": [[round(x, 3), round(y, 3)] for x, y in OUTLINE],
    "leiterbahnen": len(tracks), "vias": len(vias), "masse_vias": len(stitch),
    "nicht_verlegt": failed,
}, open(os.path.join(HERE, "netzliste.json"), "w"), indent=1, ensure_ascii=False)
# ------------------------------------------------ Leiterbahnplan als SVG ---
def write_plan(path):
    sc = 12.0
    x0, y1 = PB_X0 - 2, PB_Y1 + 2
    def tx(x): return (x - x0) * sc
    def ty(y): return (y1 - y) * sc
    wpx, hpx = (PB_X1 - PB_X0 + 4) * sc, (PB_Y1 - TAB_Y0 + 4) * sc
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{wpx:.0f}" height="{hpx:.0f}" viewBox="0 0 {wpx:.0f} {hpx:.0f}" font-family="DejaVu Sans, Arial, sans-serif">',
         f'<rect width="100%" height="100%" fill="#ffffff"/>']
    pts = " ".join(f"{tx(x):.1f},{ty(y):.1f}" for x, y in board_round.exterior.coords)
    o.append(f'<polygon points="{pts}" fill="#e9efe6" stroke="#333" stroke-width="2"/>')
    for geom, layers in keepouts:
        pts = " ".join(f"{tx(x):.1f},{ty(y):.1f}" for x, y in geom.exterior.coords)
        o.append(f'<polygon points="{pts}" fill="none" stroke="#999" stroke-dasharray="4 3"/>')
    col = {F: "#d62828", B: "#1d4ed8"}
    for l in (B, F):
        for nn, tl, a, b in tracks:
            if tl == l:
                o.append(f'<line x1="{tx(a[0]):.1f}" y1="{ty(a[1]):.1f}" x2="{tx(b[0]):.1f}" y2="{ty(b[1]):.1f}" stroke="{col[l]}" stroke-width="{TRACK_W * sc:.1f}" stroke-linecap="round" opacity="0.85"><title>{nn}</title></line>')
    for geom, nn, layers, kind in copper:
        pts = " ".join(f"{tx(x):.1f},{ty(y):.1f}" for x, y in geom.exterior.coords)
        fill = "#ffffff" if kind == "npth" else ("#222222" if nn == "GND" else "#c9a227" if nn else "#b8b8b8")
        o.append(f'<polygon points="{pts}" fill="{fill}" stroke="#333" stroke-width="1" opacity="{0.55 if kind == "pad_smd" else 1}"><title>{nn}</title></polygon>')
    for nn, (x, y) in vias:
        o.append(f'<circle cx="{tx(x):.1f}" cy="{ty(y):.1f}" r="{VIA_D / 2 * sc:.1f}" fill="#111" stroke="#fff" stroke-width="1.5"><title>{nn}</title></circle>')
    for (x, y) in stitch:
        o.append(f'<circle cx="{tx(x):.1f}" cy="{ty(y):.1f}" r="{VIA_D / 2 * sc:.1f}" fill="#777"/>')
    for k, (x, y, layers, nn) in pin_xy.items():
        if nn and nn != "GND" and not k.endswith("b"):
            o.append(f'<text x="{tx(x):.1f}" y="{ty(y) - 14:.1f}" font-size="11" text-anchor="middle" fill="#000">{nn.replace("BTN_", "")}</text>')
    o.append(f'<text x="10" y="{hpx - 10:.0f}" font-size="14">rot = Vorderseite, blau = Rueckseite, schwarz = GND-Augen (ueber die Masseflaechen verbunden), grau = unbenutzt; Ansicht von vorn</text>')
    o.append("</svg>")
    open(path, "w", encoding="utf-8").write("\n".join(o))
write_plan(os.path.join(HERE, "leiterbahnplan.svg"))
print(f"Leiterbahnstuecke: {len(tracks)}, Vias: {len(vias)}, Masse-Vias: {len(stitch)}")
print("gespeichert:", OUT)
sys.exit(1 if failed else 0)
