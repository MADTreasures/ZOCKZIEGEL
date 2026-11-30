#!/usr/bin/env python3
"""Selbsttest der Tastenlogik und der Hilfsfunktionen des Servers (ohne Hardware).

Aufruf:  python3 software/tests/test_buttonlogic.py
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "zockziegel"))
import server  # noqa: E402

cfg = dict(server.DEFAULT_CONFIG)
logic = server.ButtonLogic(cfg)

# 1) Normale Taste wird unveraendert weitergereicht
assert logic.feed("KEY_SPACE", 1, 0.0) == [("emit", "KEY_SPACE", 1)]
assert logic.feed("KEY_SPACE", 0, 0.1) == [("emit", "KEY_SPACE", 0)]

# 2) MENU-Taste loest genau ein Ereignis beim Druecken aus und wird nicht weitergereicht
assert logic.feed("KEY_F13", 1, 1.0) == [("menu",)]
assert logic.feed("KEY_F13", 2, 1.2) == []
assert logic.feed("KEY_F13", 0, 1.3) == []

# 3) START+SELECT: erst nach der Haltezeit, nur einmal je Halten
logic.feed("KEY_ENTER", 1, 2.0)
logic.feed("KEY_ESC", 1, 2.2)
assert logic.poll(2.5) == []
assert logic.poll(3.25) == [("menu",)]
assert logic.poll(3.5) == []
logic.feed("KEY_ESC", 0, 3.6)
logic.feed("KEY_ESC", 1, 4.0)
assert logic.poll(4.5) == []
assert logic.poll(5.1) == [("menu",)]
logic.feed("KEY_ESC", 0, 5.2)
logic.feed("KEY_ENTER", 0, 5.2)
assert logic.poll(9.0) == []

# 4) Kurzes gemeinsames Druecken loest nichts aus
logic.feed("KEY_ENTER", 1, 10.0)
logic.feed("KEY_ESC", 1, 10.0)
logic.feed("KEY_ENTER", 0, 10.4)
assert logic.poll(12.0) == []
logic.feed("KEY_ESC", 0, 12.1)

# 5) Umbelegung pro Spiel: logischer Name -> neuer Tastencode
remap = logic.set_remap({"A": "KEY_X", "up": "key_w", "B": "KEY_Z", "QUATSCH": "KEY_Q", "X": "nix"})
assert remap == {"KEY_SPACE": "KEY_X", "KEY_UP": "KEY_W"}, remap
assert logic.feed("KEY_SPACE", 1, 20.0) == [("emit", "KEY_X", 1)]
assert logic.feed("KEY_UP", 1, 20.0) == [("emit", "KEY_W", 1)]
assert logic.feed("KEY_LEFT", 1, 20.0) == [("emit", "KEY_LEFT", 1)]
assert logic.set_remap(None) == {}
for key in ("KEY_SPACE", "KEY_UP", "KEY_LEFT"):       # oben gedrueckte Tasten wieder loslassen
    logic.feed(key, 0, 21.0)

# 6) Lautstaerketasten
assert logic.feed("KEY_VOLUMEUP", 1, 30.0) == [("volume", 1)]
assert logic.feed("KEY_VOLUMEDOWN", 2, 30.1) == [("volume", -1)]
assert logic.feed("KEY_VOLUMEDOWN", 0, 30.2) == []

# 6b) Gamepad-Tasten eines Handhelds: logische Taste -> Tastaturcode, immer senden
assert logic.feed_logical("A", 1, 40.0) == [("emit!", "KEY_SPACE", 1)]
assert logic.feed_logical("a", 0, 40.1) == [("emit!", "KEY_SPACE", 0)]
assert logic.feed_logical("MENU", 1, 41.0) == [("menu",)]
assert logic.feed_logical("MENU", 0, 41.1) == []
assert logic.feed_logical("GIBTSNICHT", 1, 41.2) == []
logic.set_remap({"A": "KEY_X"})                       # Umbelegung pro Spiel gilt auch hier
assert logic.feed_logical("A", 1, 42.0) == [("emit!", "KEY_X", 1)]
logic.feed_logical("A", 0, 42.1)
logic.set_remap(None)
logic.feed_logical("START", 1, 43.0)                  # START+SELECT ueber Gamepad -> Menue
logic.feed_logical("SELECT", 1, 43.0)
assert logic.poll(44.2) == [("menu",)]
logic.feed_logical("START", 0, 44.3)
logic.feed_logical("SELECT", 0, 44.3)
# Steuerkreuz als Achse
assert logic.feed_hat("X", -1, 50.0) == [("emit!", "KEY_LEFT", 1)]
assert logic.feed_hat("X", 1, 50.1) == [("emit!", "KEY_LEFT", 0), ("emit!", "KEY_RIGHT", 1)]
assert logic.feed_hat("X", 0, 50.2) == [("emit!", "KEY_RIGHT", 0)]
assert logic.feed_hat("Y", -1, 50.3) == [("emit!", "KEY_UP", 1)]
assert logic.feed_hat("Y", 0, 50.4) == [("emit!", "KEY_UP", 0)]
assert logic.feed_hat("Y", 0, 50.5) == []

# 7) Pfadpruefung
with tempfile.TemporaryDirectory() as root:
    root = os.path.realpath(root)
    os.makedirs(os.path.join(root, "a"))
    assert server.safe_join(root, "a/x.html") == os.path.join(root, "a", "x.html")
    assert server.safe_join(root, "../etc/passwd") == os.path.join(root, "etc", "passwd")
    assert server.safe_join(root, "/a/../../..") == root
    assert server.safe_join(root, "%2e%2e/%2e%2e/etc/passwd").startswith(root + os.sep)
    os.symlink("/etc", os.path.join(root, "raus"))
    assert server.safe_join(root, "raus/passwd") is None

    # 8) Spiele einlesen
    os.makedirs(os.path.join(root, "gut"))
    open(os.path.join(root, "gut", "index.html"), "w").close()
    with open(os.path.join(root, "gut", "game.json"), "w") as fh:
        fh.write('{"title": "Gut", "keys": {"a": "KEY_X"}, "order": 5}')
    os.makedirs(os.path.join(root, "ohne-index"))
    os.makedirs(os.path.join(root, "Gross_Buchstaben"))
    open(os.path.join(root, "Gross_Buchstaben", "index.html"), "w").close()
    os.makedirs(os.path.join(root, "kaputt"))
    open(os.path.join(root, "kaputt", "index.html"), "w").close()
    with open(os.path.join(root, "kaputt", "game.json"), "w") as fh:
        fh.write("{kein json")
    games = server.scan_games(root)
    assert [g["id"] for g in games] == ["gut", "kaputt"], games
    assert games[0]["title"] == "Gut" and games[0]["keys"] == {"A": "KEY_X"}
    assert games[1]["title"] == "kaputt"

print("OK – alle Selbsttests bestanden")
