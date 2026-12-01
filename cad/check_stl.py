#!/usr/bin/env python3
"""ZOCKZIEGEL – rechnerische Pruefung der STL-Dateien und der virtuellen Montage.

Geprueft wird
  A) jede Druckdatei in cad/stl/:
     - geschlossener Volumenkoerper (jede Kante gehoert zu genau zwei Dreiecken)
     - keine offenen Kanten, keine nicht-manifolden Kanten
     - einheitliche Flaechenausrichtung, positives Volumen (Normalen nach aussen)
     - keine entarteten Dreiecke, keine doppelt belegten Flaechen (Flaechen ohne Dicke)
     - keine Selbstueberschneidungen (Dreieck-Dreieck-Test aller Paare mit
       ueberlappenden Huellquadern, die keinen Eckpunkt teilen)
     - Anzahl getrennter Koerper, Aussenmasse, Auflage auf dem Druckbett (z = 0)
  B) die virtuelle Montage in cad/check/ (Druckteile in Einbaulage + Attrappen
     der gekauften Bauteile): Schnittvolumen jedes Paares.

Das ist eine RECHNERISCHE Pruefung der Dateien. Sie ersetzt keinen Probedruck.

Aufruf:  python3 cad/check_stl.py          (benoetigt: pip install trimesh manifold3d rtree numpy)
"""
from __future__ import annotations

import itertools
import json
import os
import sys

import numpy as np
import trimesh
import manifold3d as m3d
from rtree import index

HERE = os.path.dirname(os.path.abspath(__file__))
STL_DIR = os.path.join(HERE, "stl")
CHK_DIR = os.path.join(HERE, "check")
EPS = 1e-7

PARTS = {  # Dateiname -> (Stueckzahl, Bezeichnung)
    "zockziegel_front.stl": (1, "Frontschale"),
    "zockziegel_back.stl": (1, "Rückschale"),
    "zockziegel_dpad.stl": (1, "Steuerkreuz"),
    "zockziegel_action_button.stl": (4, "Aktionstaste A/B/X/Y"),
    "zockziegel_pill_button.stl": (2, "Taste START/SELECT"),
    "zockziegel_menu_button.stl": (1, "Taste MENU"),
    "zockziegel_lower_tray.stl": (1, "Unterer Träger (Akku + Pico)"),
    "zockziegel_upper_tray.stl": (1, "Oberer Träger (Ladeplatine + Verstärker)"),
    "zockziegel_spacer.stl": (4, "Distanzhülse"),
    "zockziegel_test_button.stl": (1, "Teststück Tastenpassung"),
    "zockziegel_test_fit.stl": (1, "Teststück Bohrungen/Schlitze"),
    "zockziegel_test_lip.stl": (1, "Teststück Falz (2 Hälften)"),
    "zockziegel_front_ohne_einsaetze.stl": (0, "Variante: Frontschale ohne Gewindeeinsätze (statt front.stl)"),
    "zockziegel_test_button_ohne_einsaetze.stl": (0, "Variante: Teststück Tastenpassung ohne Gewindeeinsätze"),
}
EXPECTED_BODIES = {"zockziegel_test_lip.stl": 2}


# ---------------------------------------------------------------- Geometrie ---
def tri_tri_intersect(t1: np.ndarray, t2: np.ndarray) -> bool:
    """Schneiden sich zwei Dreiecke echt (Moeller 1997, ohne koplanaren Fall)?"""
    def plane(t):
        n = np.cross(t[1] - t[0], t[2] - t[0])
        return n, -np.dot(n, t[0])

    n2, d2 = plane(t2)
    if np.linalg.norm(n2) < EPS:
        return False
    dv1 = t1 @ n2 + d2
    scale = np.linalg.norm(n2) * 1e-9 + EPS
    dv1[np.abs(dv1) < scale] = 0.0
    if np.all(dv1 > 0) or np.all(dv1 < 0):
        return False
    n1, d1 = plane(t1)
    if np.linalg.norm(n1) < EPS:
        return False
    dv2 = t2 @ n1 + d1
    scale = np.linalg.norm(n1) * 1e-9 + EPS
    dv2[np.abs(dv2) < scale] = 0.0
    if np.all(dv2 > 0) or np.all(dv2 < 0):
        return False
    if np.all(dv1 == 0) or np.all(dv2 == 0):
        return False                      # koplanar: wird ueber doppelte Flaechen/Volumen erfasst
    direction = np.cross(n1, n2)
    axis = int(np.argmax(np.abs(direction)))

    def interval(t, dv):
        p = t[:, axis]
        pts = []
        for i, j in ((0, 1), (1, 2), (2, 0)):
            if (dv[i] > 0) != (dv[j] > 0) and dv[i] != dv[j] and (dv[i] != 0 or dv[j] != 0):
                pts.append(p[i] + (p[j] - p[i]) * dv[i] / (dv[i] - dv[j]))
        for i in range(3):
            if dv[i] == 0:
                pts.append(p[i])
        return (min(pts), max(pts)) if pts else None

    i1, i2 = interval(t1, dv1), interval(t2, dv2)
    if i1 is None or i2 is None:
        return False
    tol = 1e-6
    return i1[0] < i2[1] - tol and i2[0] < i1[1] - tol


def self_intersections(mesh: trimesh.Trimesh) -> int:
    tris = mesh.triangles
    faces = mesh.faces
    lo, hi = tris.min(axis=1), tris.max(axis=1)
    props = index.Property(dimension=3)
    tree = index.Index(((i, (*lo[i], *hi[i]), None) for i in range(len(tris))), properties=props)
    count = 0
    for i in range(len(tris)):
        fi = set(faces[i])
        for j in tree.intersection((*lo[i], *hi[i])):
            if j <= i or fi & set(faces[j]):
                continue
            if tri_tri_intersect(tris[i], tris[j]):
                count += 1
    return count


def check_part(path: str) -> dict:
    mesh = trimesh.load(path, force="mesh", process=True)   # process: gleiche Eckpunkte zusammenfuehren
    edges = mesh.edges_sorted
    uniq, counts = np.unique(edges, axis=0, return_counts=True)
    open_edges = int((counts == 1).sum())
    nonmanifold = int((counts > 2).sum())
    areas = mesh.area_faces
    degenerate = int((areas < 1e-9).sum())
    keys = np.sort(mesh.faces, axis=1)
    duplicate = int(len(keys) - len(np.unique(keys, axis=0)))
    bodies = mesh.split(only_watertight=False)
    ext = mesh.extents
    try:
        man = m3d.Manifold(m3d.Mesh(vert_properties=np.asarray(mesh.vertices, dtype=np.float32),
                                    tri_verts=np.asarray(mesh.faces, dtype=np.uint32)))
        man_status = man.status().name
        man_vol = float(man.volume())
    except Exception as exc:  # pragma: no cover
        man_status, man_vol = f"Fehler: {exc}", float("nan")
    res = {
        "datei": os.path.basename(path),
        "dreiecke": int(len(mesh.faces)),
        "geschlossen": bool(mesh.is_watertight),
        "offene_kanten": open_edges,
        "nicht_manifolde_kanten": nonmanifold,
        "ausrichtung_einheitlich": bool(mesh.is_winding_consistent),
        "volumen_mm3": round(float(mesh.volume), 1),
        "entartete_dreiecke": degenerate,
        "doppelte_flaechen": duplicate,
        "selbstueberschneidungen": self_intersections(mesh),
        "koerper": int(len(bodies)),
        "manifold_status": man_status,
        "manifold_volumen_mm3": round(man_vol, 1),
        "masse_mm": [round(float(v), 2) for v in ext],
        "z_min": round(float(mesh.bounds[0][2]), 3),
    }
    name = res["datei"]
    res["ok"] = bool(
        res["geschlossen"] and open_edges == 0 and nonmanifold == 0 and res["ausrichtung_einheitlich"]
        and res["volumen_mm3"] > 0 and degenerate == 0 and duplicate == 0
        and res["selbstueberschneidungen"] == 0 and res["koerper"] == EXPECTED_BODIES.get(name, 1)
        and man_status == "NoError" and abs(man_vol - mesh.volume) < max(1.0, 0.001 * mesh.volume)
        and abs(res["z_min"]) < 0.01
    )
    return res


# ------------------------------------------------------------------ Montage ---
def load_manifold(path: str) -> m3d.Manifold:
    mesh = trimesh.load(path, force="mesh", process=True)
    return m3d.Manifold(m3d.Mesh(vert_properties=np.asarray(mesh.vertices, dtype=np.float32),
                                 tri_verts=np.asarray(mesh.faces, dtype=np.uint32)))


def check_assembly() -> tuple[list[dict], list[str]]:
    files = sorted(f for f in os.listdir(CHK_DIR) if f.endswith(".stl"))
    solids = {f[:-4]: load_manifold(os.path.join(CHK_DIR, f)) for f in files}
    names = list(solids)
    results = []
    for a, b in itertools.combinations(names, 2):
        vol = float((solids[a] ^ solids[b]).volume())
        if vol > 0.05:
            results.append({"a": a, "b": b, "schnittvolumen_mm3": round(vol, 2)})
    return results, names


# Erwartete, gewollte Durchdringungen der vereinfachten Attrappen (keine Fehler):
ERLAUBT = {
    # Stecker ragen bestimmungsgemaess in ihre Buchsen
    frozenset(("mock_plugs", "mock_powerboost")),
    # Der Kopf der Kippschraube (Attrappe auf der Platine) steckt im Steuerkreuz
    frozenset(("asm_dpad", "mock_board")),
    # Stiftleiste des Pi steckt in der Buchsenleiste des Displays (Attrappen beruehren sich flaechig)
    frozenset(("mock_display", "mock_pi")),
}


def main() -> int:
    report = {"druckteile": [], "kollisionen": [], "montage_koerper": []}
    ok = True
    print("A) Druckdateien")
    parts = dict(PARTS)
    if os.path.exists(os.path.join(STL_DIR, "zockziegel_speaker_pad.stl")):      # nur beim Lochraster-Aufbau
        parts["zockziegel_speaker_pad.stl"] = (1, "Druckstück Lautsprecher")
    for name, (qty, label) in parts.items():
        res = check_part(os.path.join(STL_DIR, name))
        res["stueckzahl"], res["bezeichnung"] = qty, label
        report["druckteile"].append(res)
        ok &= res["ok"]
        print(f"  {'OK  ' if res['ok'] else 'FEHL'} {name:34s} {res['masse_mm'][0]:7.2f} x {res['masse_mm'][1]:7.2f} x {res['masse_mm'][2]:6.2f} mm"
              f"  Dreiecke {res['dreiecke']:6d}  Körper {res['koerper']}  Vol {res['volumen_mm3']:9.1f} mm³"
              f"  offen {res['offene_kanten']} nm {res['nicht_manifolde_kanten']} entartet {res['entartete_dreiecke']}"
              f" doppelt {res['doppelte_flaechen']} selbst {res['selbstueberschneidungen']}")
    if os.path.isdir(CHK_DIR):
        print("B) Virtuelle Montage – Schnittvolumen > 0,05 mm³")
        collisions, names = check_assembly()
        report["montage_koerper"] = names
        for c in collisions:
            c["erwartet"] = frozenset((c["a"], c["b"])) in ERLAUBT
            report["kollisionen"].append(c)
            ok &= c["erwartet"]
            print(f"  {'erwartet' if c['erwartet'] else 'KOLLISION'}: {c['a']} / {c['b']}: {c['schnittvolumen_mm3']} mm³")
        if not collisions:
            print("  keine")
        print(f"  ({len(names)} Körper, {len(names) * (len(names) - 1) // 2} Paare geprüft)")
    report["gesamt_ok"] = bool(ok)
    with open(os.path.join(HERE, "check", "pruefbericht.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2, ensure_ascii=False)
    print("\nGESAMT:", "bestanden" if ok else "NICHT bestanden")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
