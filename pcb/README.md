# ZOCKZIEGEL-Hauptplatine (Rev A)

Zweilagige Leiterplatte für Taster, Schiebeschalter, Raspberry Pi Pico und Verstärker.
**Entwurf – am PC geprüft, nicht gefertigt.** Beschreibung, Bestückung, Bestellhinweise und
Risiken stehen in [docs/09_hauptplatine.md](../docs/09_hauptplatine.md).

| Datei | Inhalt |
|---|---|
| `zockziegel_hauptplatine_revA_gerber.zip` | Fertigungsdaten für den Leiterplattenfertiger |
| `zockziegel_hauptplatine.kicad_pcb` | Platine (KiCad 7 oder neuer) |
| `make_board.py` | erzeugt die Platine aus den Maßen in `../cad/zockziegel.scad` |
| `check_board.py`, `check_gerber.py` | Prüfungen; Ergebnisse in `pruefbericht_*.json`, `drc_bericht.txt` |
| `export_fab.sh` | alles in einem Durchlauf |

```bash
./export_fab.sh        # braucht KiCad 7 (kicad-cli, pcbnew), numpy, shapely; optional gerbonara
```
