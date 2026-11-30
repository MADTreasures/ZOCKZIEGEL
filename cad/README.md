# CAD

Ausführliche Beschreibung: [`../docs/05_gehaeuse_druck.md`](../docs/05_gehaeuse_druck.md).

| Datei | Zweck |
|---|---|
| `zockziegel.scad` | parametrische OpenSCAD-Quelle für alle Teile (Einheit: Millimeter) |
| `stl/` | fertige STL-Dateien in Druckausrichtung |
| `check/` | Teile in Einbaulage, vereinfachte Bauteil-Körper, `pruefbericht.json` |
| `export_stl.sh` | exportiert alles neu |
| `check_stl.py` | rechnerische Geometrie- und Kollisionsprüfung |
| `tools/render_views.mjs` | erzeugt die Bilder in `docs/img/` |

## Neu exportieren

Mit installiertem OpenSCAD:

```bash
./export_stl.sh
python3 check_stl.py        # pip install trimesh manifold3d rtree numpy
```

Ohne installiertes OpenSCAD (so sind die beiliegenden Dateien entstanden – OpenSCAD 2025.01.19 als WebAssembly, braucht nur Node.js):

```bash
cd tools && npm install openscad-wasm-prebuilt@1.2.0 && cd ..
OPENSCAD="node tools/oscad.mjs" ./export_stl.sh
```

## Wichtige Parameter

| Parameter | Bedeutung | Standard |
|---|---|---|
| `tol` | Spiel der Tasten in ihren Öffnungen | 0,25 mm |
| `btn_play` | Luft über dem Tastenkragen | 0,3 mm |
| `sw_h` | Höhe der Taster über der Platine | 5,0 mm |
| `insert_d` | Bohrung für Gewindeeinsatz M2 | 3,2 mm |
| `lip_gap` | Luft im Falz zwischen den Schalen | 0,2 mm |
| `spk_d`, `spk_h` | Lautsprecher | 28 / 5,5 mm |
| `bat_l`, `bat_w`, `bat_t` | Akku | 62,5 / 50,5 / 8,1 mm |
| `pi_hdr_base`, `pi_t` | Sockelhöhe der Stiftleiste, Platinendicke des Pi (Annahmen) | 2,54 / 1,5 mm |
| `dp_*` | Maße des Displays | siehe Datei |
| `wall`, `face_t`, `floor_t` | Wandstärken | 2,4 / 2,0 / 2,0 mm |
