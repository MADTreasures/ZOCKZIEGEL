#!/usr/bin/env python3
"""ZOCKZIEGEL – Spiele von der Boot-Partition der microSD-Karte uebernehmen.

Die Boot-Partition ("bootfs") ist FAT32 und damit an jedem Windows-, macOS- und
Linux-Rechner lesbar. Neue Spiele legt man dort in den Ordner
    bootfs/zockziegel-spiele/
ab – entweder als Ordner (mit index.html) oder als ZIP-Datei. Beim naechsten
Start kopiert dieses Skript sie nach /opt/zockziegel/games/<name>/.

Regeln
* Ordner-/ZIP-Name wird zum Spielnamen: nur a-z, 0-9 und "-" (wird automatisch
  umgewandelt, z. B. "Mein Spiel.zip" -> "mein-spiel").
* Ein ZIP darf die Dateien direkt oder in genau einem Oberordner enthalten.
* Es wird nur kopiert, wenn sich die Quelle geaendert hat (Groesse/Aenderungszeit).
* Dateien ausserhalb des Zielordners werden nie geschrieben (Schutz vor "Zip-Slip").

Aufruf:  import_games.py --src /boot/firmware/zockziegel-spiele --dst /opt/zockziegel/games [--owner NAME]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
import zipfile

MAX_UNPACKED = 1024 * 1024 * 1024      # 1 GB je Spiel
MAX_FILES = 20000
STAMP = ".zockziegel-import.json"


def slug(name: str) -> str:
    table = str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss"})
    text = re.sub(r"[^a-z0-9]+", "-", name.lower().translate(table)).strip("-")
    return text[:40].strip("-")


def fingerprint(path: str) -> dict:
    """Groesse und neueste Aenderungszeit einer Datei oder eines Ordnerbaums."""
    if os.path.isfile(path):
        st = os.stat(path)
        return {"size": st.st_size, "mtime": int(st.st_mtime), "files": 1}
    size = files = newest = 0
    for root, _dirs, names in os.walk(path):
        for name in names:
            st = os.stat(os.path.join(root, name))
            size += st.st_size
            files += 1
            newest = max(newest, int(st.st_mtime))
    return {"size": size, "mtime": newest, "files": files}


def unchanged(target: str, stamp: dict) -> bool:
    try:
        with open(os.path.join(target, STAMP), encoding="utf-8") as fh:
            return json.load(fh) == stamp
    except (OSError, ValueError):
        return False


def inside(root: str, path: str) -> bool:
    root = os.path.realpath(root)
    full = os.path.realpath(path)
    return full == root or full.startswith(root + os.sep)


def extract_zip(src: str, tmp: str) -> None:
    with zipfile.ZipFile(src) as archive:
        infos = [i for i in archive.infolist() if not i.is_dir()]
        if len(infos) > MAX_FILES:
            raise ValueError(f"zu viele Dateien ({len(infos)})")
        if sum(i.file_size for i in infos) > MAX_UNPACKED:
            raise ValueError("entpackt groesser als 1 GB")
        names = [i.filename.replace("\\", "/") for i in infos]
        names = [n for n in names if not n.startswith("__MACOSX/") and not n.endswith(".DS_Store")]
        tops = {n.split("/", 1)[0] for n in names}
        # genau ein Oberordner und keine Datei auf oberster Ebene -> Oberordner weglassen
        strip = len(tops) == 1 and all("/" in n for n in names)
        for info in infos:
            name = info.filename.replace("\\", "/")
            if name not in names:
                continue
            rel = name.split("/", 1)[1] if strip else name
            if not rel or rel.startswith("/") or ".." in rel.split("/"):
                raise ValueError(f"unzulaessiger Pfad im ZIP: {info.filename!r}")
            dest = os.path.join(tmp, *rel.split("/"))
            if not inside(tmp, dest):
                raise ValueError(f"unzulaessiger Pfad im ZIP: {info.filename!r}")
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with archive.open(info) as inp, open(dest, "wb") as out:
                shutil.copyfileobj(inp, out)


def import_one(src: str, dst_root: str, log) -> str | None:
    base = os.path.basename(src.rstrip("/"))
    is_zip = os.path.isfile(src) and base.lower().endswith(".zip")
    if not is_zip and not os.path.isdir(src):
        return None
    game_id = slug(base[:-4] if is_zip else base)
    if not game_id:
        log(f"UEBERSPRUNGEN {base!r}: kein gueltiger Name")
        return None
    target = os.path.join(dst_root, game_id)
    stamp = {"source": base, **fingerprint(src)}
    if unchanged(target, stamp):
        return None
    tmp = os.path.join(dst_root, f".tmp-{game_id}")
    shutil.rmtree(tmp, ignore_errors=True)
    try:
        if is_zip:
            os.makedirs(tmp)
            extract_zip(src, tmp)
        else:
            shutil.copytree(src, tmp, symlinks=False)
        entry = "index.html"
        manifest = os.path.join(tmp, "game.json")
        if os.path.isfile(manifest):
            try:
                with open(manifest, encoding="utf-8") as fh:
                    entry = str(json.load(fh).get("entry", entry))
            except (OSError, ValueError, AttributeError):
                pass
        if not os.path.isfile(os.path.join(tmp, *entry.split("/"))):
            raise ValueError(f"Startdatei {entry!r} fehlt")
        with open(os.path.join(tmp, STAMP), "w", encoding="utf-8") as fh:
            json.dump(stamp, fh)
        old = os.path.join(dst_root, f".alt-{game_id}")
        shutil.rmtree(old, ignore_errors=True)
        if os.path.exists(target):
            os.replace(target, old)
        os.replace(tmp, target)
        shutil.rmtree(old, ignore_errors=True)
        log(f"INSTALLIERT {game_id} (aus {base})")
        return game_id
    except (OSError, ValueError, zipfile.BadZipFile) as exc:
        shutil.rmtree(tmp, ignore_errors=True)
        log(f"FEHLER {base!r}: {exc}")
        return None


def chown_tree(path: str, owner: str) -> None:
    import pwd
    info = pwd.getpwnam(owner)
    for root, dirs, names in os.walk(path):
        for name in dirs + names:
            os.chown(os.path.join(root, name), info.pw_uid, info.pw_gid, follow_symlinks=False)
    os.chown(path, info.pw_uid, info.pw_gid)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Spiele von der Boot-Partition uebernehmen")
    parser.add_argument("--src", default="/boot/firmware/zockziegel-spiele")
    parser.add_argument("--dst", default="/opt/zockziegel/games")
    parser.add_argument("--owner", help="Benutzer, dem die kopierten Dateien gehoeren sollen")
    args = parser.parse_args(argv)
    if not os.path.isdir(args.src):
        return 0
    os.makedirs(args.dst, exist_ok=True)
    lines: list[str] = []

    def log(text: str) -> None:
        lines.append(text)
        print(text, file=sys.stderr)

    done = []
    for name in sorted(os.listdir(args.src)):
        if name.startswith((".", "_")) or name.lower() in ("lies-mich.txt", "import-protokoll.txt"):
            continue
        game = import_one(os.path.join(args.src, name), args.dst, log)
        if game:
            done.append(game)
            if args.owner:
                chown_tree(os.path.join(args.dst, game), args.owner)
    if lines:
        try:   # Protokoll neben die Quellen legen – am PC lesbar
            with open(os.path.join(args.src, "import-protokoll.txt"), "w", encoding="utf-8") as fh:
                fh.write("\r\n".join(lines) + "\r\n")
        except OSError:
            pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
