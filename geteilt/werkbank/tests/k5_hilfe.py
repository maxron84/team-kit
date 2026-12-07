"""Hilfen der Abnahmetests zu Kaskade 5 (plans/team-kaskade-5-benchmarks.md): der dokumentierte
Aufruf `python -I messstand/messstand.py …` aus der Projektwurzel, ohne Karte. Testdaten sind
nachgebaute Mini-Aufgaben, die jeder Test selbst unter tmp_path anlegt."""
import json
import os
import subprocess
import sys
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
SKRIPT = WURZEL / "messstand" / "messstand.py"
ATTRAPPE_LMS = WURZEL / "tests" / "attrappe_lms.py"


def baue(tmp_path, baum):
    """Legt {Pfad: Text} unter tmp_path/daten an (LF, UTF-8); liefert den Ordner."""
    daten = tmp_path / "daten"
    for pfad, text in baum.items():
        ziel = daten / pfad
        ziel.parent.mkdir(parents=True, exist_ok=True)
        ziel.write_bytes(text.encode("utf-8"))
    return daten


def jsonl(zeilen):
    return "".join(json.dumps(z, ensure_ascii=False) + "\n" for z in zeilen)


def umgebung(tmp_path, **extra):
    """Umgebung des Aufrufers ohne Werkbank-Ziele; ein `lms` im PATH ist ein Stolperdraht."""
    env = {k: v for k, v in os.environ.items()
           if k not in ("WERKBANK_NOTIZEN", "WERKBANK_URL", "WERKBANK_LMS", "PYTHONPATH")
           and not k.startswith("ATTRAPPE_")}
    draht = tmp_path / "stolperdraht"
    draht.mkdir(exist_ok=True)
    marke = draht / "gerufen.txt"
    (draht / "lms.bat").write_text(f'@echo off\r\necho %* >> "{marke}"\r\nexit /b 99\r\n', encoding="ascii")
    (draht / "lms").write_text(f'#!/bin/sh\necho "$@" >> "{marke}"\nexit 99\n', encoding="ascii")
    (draht / "lms").chmod(0o755)
    env["PATH"] = str(draht) + os.pathsep + env.get("PATH", "")
    env.update({k: str(v) for k, v in extra.items()})
    return env


def lms_gerufen(tmp_path):
    marke = tmp_path / "stolperdraht" / "gerufen.txt"
    return marke.read_text() if marke.exists() else ""


def messstand(tmp_path, *args, env=None, frist=900):
    return subprocess.run([sys.executable, "-I", str(SKRIPT), *map(str, args)], cwd=WURZEL,
                          env=env or umgebung(tmp_path), capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=frist)


def aufgaben(tmp_path, benchmark, daten):
    r = messstand(tmp_path, "aufgaben", benchmark, "--daten", daten)
    assert r.returncode == 0, r.stderr[-2000:]
    liste = json.loads(r.stdout)
    return {a["name"]: a for a in liste}


def sieben(tmp_path, benchmark, daten):
    """`sieben --nur <benchmark>`; liefert (Lauf, Sieb-Datei, Aufgaben nach Name)."""
    sieb = tmp_path / "sieb.json"
    r = messstand(tmp_path, "sieben", "--nur", benchmark, "--daten", daten, "--arbeit", tmp_path / "arbeit",
                  "--sieb", sieb)
    assert r.returncode == 0, r.stderr[-2000:]
    assert lms_gerufen(tmp_path) == "", "das Sieb hat das echte lms gerufen"
    inhalt = json.loads(sieb.read_text(encoding="utf-8"))
    return r, inhalt, {a["name"]: a for a in inhalt["aufgaben"] if a["benchmark"] == benchmark}


def repo(tmp_path, benchmark, name, daten):
    ziel = tmp_path / "repo"
    r = messstand(tmp_path, "repo", benchmark, name, ziel, "--daten", daten)
    assert r.returncode == 0, r.stderr[-2000:]
    return ziel


def git(ordner, *args):
    return subprocess.run(["git", "-C", str(ordner), *args], capture_output=True, text=True, encoding="utf-8",
                          check=True).stdout


def abnahme_einsetzen(ziel_repo, *ziele):
    """Kopiert die Quellen der Abnahme an ihr Ziel, wie `bau` es tut."""
    for z in ziele:
        quelle = ziel_repo / "plans" / "aufgabe" / "stufe-1" / z
        (ziel_repo / z).parent.mkdir(parents=True, exist_ok=True)
        (ziel_repo / z).write_bytes(quelle.read_bytes())


def pytest_code(ordner, *ziele):
    env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *ziele], cwd=ordner,
                          env=env, capture_output=True, timeout=300).returncode
