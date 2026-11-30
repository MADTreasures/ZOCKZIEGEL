#!/usr/bin/env python3
"""Zeichnet den Bestueckungsplan der Tastenplatine (docs/img/tastenplatine.svg).
Die Positionen sind dieselben Rasterkoordinaten wie in cad/zockziegel.scad."""
import os

P = 2.54
COLS, ROWS = 24, 18
S = 9.0            # Pixel je Millimeter
MX, MY = 5.79, 3.41
W, H = 70.0, 50.0


def xy(col, row):
    return (MX + col * P) * S, (MY + row * P) * S


out = []
add = out.append
add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-10 -40 {W * S + 20} {H * S + 110}" font-family="DejaVu Sans, Arial, sans-serif">')
add(f'<rect x="-10" y="-40" width="{W * S + 20}" height="{H * S + 110}" fill="#ffffff"/>')
add(f'<text x="0" y="-16" font-size="17" font-weight="bold">Tastenplatine – Bestückungsseite, von der Gerätefront gesehen</text>')
add(f'<rect x="0" y="0" width="{W * S}" height="{H * S}" rx="6" fill="#d9b25a" stroke="#7a5a12" stroke-width="2"/>')
for c in range(COLS):
    x, _ = xy(c, 0)
    add(f'<text x="{x}" y="{H * S + 16}" font-size="10" text-anchor="middle" fill="#333">{c}</text>')
for r in range(ROWS):
    _, y = xy(0, r)
    add(f'<text x="-4" y="{y + 3.5}" font-size="10" text-anchor="end" fill="#333">{r}</text>')
for c in range(COLS):
    for r in range(ROWS):
        x, y = xy(c, r)
        add(f'<circle cx="{x}" cy="{y}" r="2.6" fill="#f5e6b8" stroke="#8a6a1a" stroke-width="0.6"/>')


def tact(name, col, row, orient, color="#333"):
    """orient A: Beinchen in Spalten col±1,5 / Reihen row±1; B: Spalten col±1 / Reihen row±1,5"""
    x, y = xy(col, row)
    add(f'<rect x="{x - 3 * S}" y="{y - 3 * S}" width="{6 * S}" height="{6 * S}" rx="4" fill="#222" fill-opacity="0.82"/>')
    add(f'<circle cx="{x}" cy="{y}" r="{1.75 * S}" fill="#555"/>')
    add(f'<text x="{x}" y="{y + 4}" font-size="11" font-weight="bold" text-anchor="middle" fill="#fff">{name}</text>')
    dx, dy = (1.5, 1) if orient == "A" else (1, 1.5)
    pins = [(col - dx, row - dy), (col + dx, row - dy), (col - dx, row + dy), (col + dx, row + dy)]
    for i, (pc, pr) in enumerate(pins):
        px, py = xy(pc, pr)
        fill = "#d33" if i == 0 else "#111" if i == 3 else "#bbb"   # Diagonale: Signal (rot) und GND (schwarz)
        add(f'<circle cx="{px}" cy="{py}" r="3.4" fill="{fill}" stroke="#000" stroke-width="0.6"/>')
    return pins


R = 3.5
table = []
for name, col, row, orient in [
    ("LEFT", 5 - R, 6, "A"), ("RIGHT", 5 + R, 6, "A"), ("UP", 5, 6 - R, "B"), ("DOWN", 5, 6 + R, "B"),
    ("Y", 18 - R, 6, "A"), ("A", 18 + R, 6, "A"), ("X", 18, 6 - R, "B"), ("B", 18, 6 + R, "B"),
    ("SEL", 6.5, 14, "A"), ("MENU", 11.5, 14, "A"), ("START", 16.5, 14, "A"),
]:
    pins = tact(name, col, row, orient)
    table.append((name, pins))

# Kippgelenk, Befestigungsloecher, Schiebeschalter, Mittelfeld
x, y = xy(5, 6)
add(f'<circle cx="{x}" cy="{y}" r="{1.9 * S}" fill="none" stroke="#06c" stroke-width="2" stroke-dasharray="5 3"/>')
add(f'<text x="{x}" y="{y + 30}" font-size="9" text-anchor="middle" fill="#06c">Schraubenkopf Steuerkreuz</text>')
for c, r in [(0, 0), (23, 0), (0, 17), (23, 17)]:
    x, y = xy(c, r)
    add(f'<circle cx="{x}" cy="{y}" r="{1.1 * S}" fill="#fff" stroke="#c00" stroke-width="2.5"/>')
x, y = xy(4, 17)
add(f'<rect x="{x - 4.25 * S}" y="{y - 1.75 * S}" width="{8.5 * S}" height="{3.5 * S}" fill="#444" fill-opacity="0.85"/>')
for c, f in [(3, "#111"), (4, "#d33"), (5, "#bbb")]:
    px, py = xy(c, 17)
    add(f'<circle cx="{px}" cy="{py}" r="3.4" fill="{f}" stroke="#000" stroke-width="0.6"/>')
add(f'<text x="{x}" y="{y - 20}" font-size="10" text-anchor="middle">Schiebeschalter (Spalten 3–5, Reihe 17)</text>')
x0, y0 = xy(10.6, 0.5)
x1, y1 = xy(12.4, 11.5)
add(f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="#0a7" fill-opacity="0.18" stroke="#0a7" stroke-dasharray="6 3"/>')
add(f'<text transform="translate({(x0 + x1) / 2 + 4},{(y0 + y1) / 2}) rotate(-90)" font-size="10" text-anchor="middle" fill="#064">Tonfilter + Spannungsteiler</text>')
ly = H * S + 38
add(f'<circle cx="8" cy="{ly}" r="{1.1 * S * 0.7}" fill="#fff" stroke="#c00" stroke-width="2.5"/><text x="22" y="{ly + 4}" font-size="12">auf 2,2 mm aufbohren (4 Befestigungslöcher)</text>')
add(f'<circle cx="310" cy="{ly}" r="4" fill="#d33" stroke="#000"/><text x="320" y="{ly + 4}" font-size="12">Signal zum Pico</text>')
add(f'<circle cx="440" cy="{ly}" r="4" fill="#111" stroke="#000"/><text x="450" y="{ly + 4}" font-size="12">GND (alle verbinden)</text>')
add(f'<text x="0" y="{ly + 24}" font-size="12">Spalten 0–23 von links, Reihen 0–17 von oben. Platine 50 × 70 mm, 18 × 24 Löcher, Raster 2,54 mm.</text>')
add('</svg>')
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "img", "tastenplatine.svg")
open(path, "w", encoding="utf-8").write("\n".join(out))
print("geschrieben:", os.path.normpath(path))
for name, pins in table:
    sig, gnd = pins[0], pins[3]
    print(f"| {name} | Spalte {sig[0]:g}, Reihe {sig[1]:g} | Spalte {gnd[0]:g}, Reihe {gnd[1]:g} |")
