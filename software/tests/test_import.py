#!/usr/bin/env python3
"""Selbsttest fuer import_games.py.  Aufruf: python3 software/tests/test_import.py"""
import json
import os
import sys
import tempfile
import zipfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "zockziegel"))
import import_games as ig  # noqa: E402

assert ig.slug("Mein Spiel (v2)") == "mein-spiel-v2"
assert ig.slug("Größenwahn_Ä") == "groessenwahn-ae"
assert ig.slug("---") == ""

with tempfile.TemporaryDirectory() as root:
    src, dst = os.path.join(root, "src"), os.path.join(root, "dst")
    os.makedirs(os.path.join(src, "Ordner Spiel", "js"))
    open(os.path.join(src, "Ordner Spiel", "index.html"), "w").write("<p>a</p>")
    open(os.path.join(src, "Ordner Spiel", "js", "a.js"), "w").write("1")
    # ZIP mit einem Oberordner
    with zipfile.ZipFile(os.path.join(src, "Zip-Spiel.zip"), "w") as z:
        z.writestr("irgendwas/index.html", "<p>z</p>")
        z.writestr("irgendwas/game.json", json.dumps({"title": "Zip"}))
        z.writestr("__MACOSX/irgendwas/._index.html", "x")
    # ZIP ohne Oberordner, eigene Startdatei
    with zipfile.ZipFile(os.path.join(src, "flach.zip"), "w") as z:
        z.writestr("start.html", "<p>f</p>")
        z.writestr("game.json", json.dumps({"entry": "start.html"}))
    # boesartiges ZIP (Zip-Slip)
    with zipfile.ZipFile(os.path.join(src, "boese.zip"), "w") as z:
        z.writestr("index.html", "x")
        z.writestr("../../ausbruch.txt", "x")
    # ZIP ohne Startdatei
    with zipfile.ZipFile(os.path.join(src, "leer.zip"), "w") as z:
        z.writestr("liesmich.txt", "x")
    open(os.path.join(src, "kaputt.zip"), "w").write("kein zip")

    assert ig.main(["--src", src, "--dst", dst]) == 0
    got = sorted(n for n in os.listdir(dst) if not n.startswith("."))
    assert got == ["flach", "ordner-spiel", "zip-spiel"], got
    assert os.path.isfile(os.path.join(dst, "zip-spiel", "index.html"))
    assert os.path.isfile(os.path.join(dst, "zip-spiel", "game.json"))
    assert not os.path.exists(os.path.join(dst, "zip-spiel", "__MACOSX"))
    assert os.path.isfile(os.path.join(dst, "ordner-spiel", "js", "a.js"))
    assert not os.path.exists(os.path.join(root, "ausbruch.txt"))
    assert not os.path.exists(os.path.join(dst, "boese"))
    log = open(os.path.join(src, "import-protokoll.txt"), encoding="utf-8").read()
    assert "FEHLER 'boese.zip'" in log and "FEHLER 'leer.zip'" in log and "FEHLER 'kaputt.zip'" in log, log
    assert log.count("INSTALLIERT") == 3

    # Zweiter Lauf: nichts geaendert -> nichts neu kopiert
    marker = os.path.join(dst, "ordner-spiel", "spielstand-marker")
    open(marker, "w").close()
    ig.main(["--src", src, "--dst", dst])
    assert os.path.exists(marker), "unveraendertes Spiel wurde ueberschrieben"

    # Quelle geaendert -> wird ersetzt
    open(os.path.join(src, "Ordner Spiel", "index.html"), "w").write("<p>neu und laenger</p>")
    ig.main(["--src", src, "--dst", dst])
    assert open(os.path.join(dst, "ordner-spiel", "index.html")).read() == "<p>neu und laenger</p>"
    assert not os.path.exists(marker)
    assert not [n for n in os.listdir(dst) if n.startswith(".")], os.listdir(dst)

print("OK – Import-Selbsttest bestanden")
