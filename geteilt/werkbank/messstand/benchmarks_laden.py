#!/usr/bin/env python3
"""BL-15 in `Feld H`: lädt die Aufgabendaten der Benchmarks aus QUELLEN nach ~/.werkbank/benchmarks/ (im Kit
seit Skizze H, Welle S5d: je Maschine unter WERKBANK_HEIM, nie im Repo). Nur Daten, keine Umgebungen; ausgeführt
wird davon nichts. Jede Quelle hat einen festen Stand und wird gegen eine zweite Quelle geprüft: Git-Commit,
SHA-256 laut Hugging Face, Git-Blob laut GitHub. Aufgaben, Lizenzen und Herkunft stehen in benchmarks.md daneben.

    python -I team/werkbank/messstand/benchmarks_laden.py             lädt, was fehlt, und prüft alles
    python -I team/werkbank/messstand/benchmarks_laden.py --pruefen   prüft nur, lädt nichts

Dasselbe wie das erste: `werkbank.py benchmark laden`. Exit 0: alles da und geprüft; 1: etwas fehlt oder
weicht ab (Grund auf stderr).

HumanEvalFix und CanItEdit gibt es nur als Parquet; der Messstand (Kaskade 5) liest JSONL. Die
Umsetzung braucht einmalig pyarrow, das dem System-Python oft fehlt — dann in einer eigenen Umgebung
(unter Windows Scripts\python.exe statt bin/python):

    python3 -m venv ~/.werkbank/venv
    ~/.werkbank/venv/bin/python -m pip install pyarrow
    ~/.werkbank/venv/bin/python -I team/werkbank/messstand/benchmarks_laden.py
"""
import hashlib
import json
import subprocess
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # die Werkbank; -I lässt den Skriptordner weg
import kitpfade  # noqa: E402

KOPF = {"User-Agent": "team-kit-werkbank"}


def ziel():
    """Der Ordner der Datensätze: <WERKBANK_HEIM>/benchmarks, Vorgabe ~/.werkbank/benchmarks (Welle S5d)."""
    return kitpfade.heim() / "benchmarks"

# (name, art, ort, stand, datei, soll) — soll: SHA-256 (hf) oder Git-Blob (github), bei git der Commit selbst
QUELLEN = [
    ("aider-polyglot", "git", "https://github.com/Aider-AI/polyglot-benchmark",
     "7e0611e77b54e2dea774cdc0aa00cf9f7ed6144f", None, None),
    ("quixbugs", "git", "https://github.com/jkoppel/QuixBugs", "4257f44b0ff1181dedaedee6a447e133219fcebf", None, None),
    ("humanevalfix", "hf", "bigcode/humanevalpack", "9a41762f73a8cb23bb5811b73d5aab164efcf378",
     "python/test-00000-of-00001.parquet", "ed5f15d789156e21222bfcd556c425a39042355c84ae1e8b058abd6a3d7f8075"),
    ("canitedit", "hf", "nuprl/CanItEdit", "3c07f38b1f9385f3214fcea94d4664c79df0d36a",
     "data/test-00000-of-00001.parquet", "9f78b1a2378b96b24d158a6fe83d69aa18e43a360ae3b7d0891c02f660cc6222"),
    ("classeval", "github", "FudanSELab/ClassEval", "eaeac44d0d5dcd8a95feec50726d66fedc73a98f",
     "data/ClassEval_data.json", "c14afc8d12cf7d8515bc44fbe809bc98c77cac0a"),
    ("aider-refactor", "git", "https://github.com/Aider-AI/refactor-benchmark",
     "c90dfb67d829f4da2759955a69111fc5f3b0e0fd", None, None),
    ("swe-rebench-leaderboard", "hf", "nebius/SWE-rebench-leaderboard", "34d5a58864acf91613740a09ec5d205228dcfa39",
     "data/test-00000-of-00001.parquet", "1497b218db0a8259d22471812f0de12b779c699daf741b930d68bc717636f0bf"),
    ("swe-bench-pro", "hf", "ScaleAI/SWE-bench_Pro", "2d52cb3df914a3fcf80c7f66738b3a88ae37fc50",
     "data/default/test-00000-of-00001.parquet", "1067f72c1f43bbc578276888625db3b836cebb535546c9eaf824c5d5dd104a7f"),
    ("swe-bench-verified", "hf", "princeton-nlp/SWE-bench_Verified", "c104f840cc67f8b6eec6f759ebc8b2693d585d4a",
     "data/test-00000-of-00001.parquet", "a45b1fe4e2f0c8390b2b2938ac83e92ed5979000856808f3679c07812e9e6dcd"),
    ("swe-bench-multilingual", "hf", "SWE-bench/SWE-bench_Multilingual", "846e647b9f33c0b51b739d005d13d85493c9af09",
     "data/test-00000-of-00001.parquet", "92abca7cb527b41a9f66d03a26ce441ff7319e3a49f985998fd56be4bb9b08b2"),
]

# JSONL neben dem Parquet: eine Zeile je Datensatz, json.dumps(..., ensure_ascii=False, sort_keys=True); SHA-256
JSONL = {
    "humanevalfix": "71e2b6b09e2bac6e8b5f5b2786deb782c71650b8c43589beda942b8fc5e56f26",
    "canitedit": "6eeb25ddfb7e07b20c28ebc98db040df0605d535d4c9c33f1efd4c472212e92d",
}


def _git(*args):
    # Bytes wie im Commit: keine Umwandlung der Zeilenenden, lange Pfade erlaubt
    lauf = subprocess.run(["git", "-c", "core.autocrlf=false", "-c", "core.longpaths=true", *args],
                          capture_output=True, text=True)
    if lauf.returncode != 0:
        raise OSError(f"git {' '.join(args[:2])}: {lauf.stderr.strip()}")
    return lauf.stdout.strip()


def _datei_laden(url, pfad):
    pfad.parent.mkdir(parents=True, exist_ok=True)
    teil = pfad.with_name(pfad.name + ".teil")
    with urllib.request.urlopen(urllib.request.Request(url, headers=KOPF), timeout=300) as antwort:
        teil.write_bytes(antwort.read())
    teil.replace(pfad)


def _git_quelle(ordner, ort, stand, laden):
    if not ordner.exists():
        if not laden:
            return "fehlt"
        _git("clone", "-q", "--no-checkout", "--config", "core.autocrlf=false", ort, str(ordner))
        _git("-C", str(ordner), "checkout", "-q", "--detach", stand)
    kopf = _git("-C", str(ordner), "rev-parse", "HEAD")
    if kopf != stand:
        return f"Commit {kopf}, erwartet {stand}"
    if _git("-C", str(ordner), "status", "--porcelain"):
        return "Arbeitskopie weicht vom Commit ab"
    return None


def _datei_quelle(pfad, url, soll, pruefsumme, laden):
    if not pfad.exists():
        if not laden:
            return "fehlt"
        _datei_laden(url, pfad)
    ist = pruefsumme(pfad.read_bytes())
    return None if ist == soll else f"Prüfsumme {ist}, erwartet {soll}"


def _jsonl_quelle(ordner, parquet, name, soll, laden):
    ziel = ordner / f"{name}.jsonl"
    if not ziel.exists():
        if not laden:
            return "JSONL fehlt"
        try:
            import pyarrow.parquet as pq
        except ImportError:
            return "JSONL fehlt und pyarrow auch — siehe Kopf dieses Skripts"
        zeilen = pq.read_table(ordner / parquet).to_pylist()
        teil = ziel.with_name(ziel.name + ".teil")
        teil.write_bytes("".join(json.dumps(z, ensure_ascii=False, sort_keys=True) + "\n"
                                 for z in zeilen).encode("utf-8"))
        teil.replace(ziel)
    ist = _sha256(ziel.read_bytes())
    return None if ist == soll else f"JSONL-Prüfsumme {ist}, erwartet {soll}"


def _sha256(daten):
    return hashlib.sha256(daten).hexdigest()


def _git_blob(daten):
    return hashlib.sha1(b"blob %d\0" % len(daten) + daten).hexdigest()


def main(argv):
    laden = "--pruefen" not in argv
    fehler, stand, ZIEL = 0, [], ziel()
    for name, art, ort, rev, datei, soll in QUELLEN:
        ordner = ZIEL / name
        try:
            if art == "git":
                grund = _git_quelle(ordner, ort, rev, laden)
            elif art == "hf":
                url = f"https://huggingface.co/datasets/{ort}/resolve/{rev}/{datei}"
                grund = _datei_quelle(ordner / Path(datei).name, url, soll, _sha256, laden)
                if grund is None and name in JSONL:
                    grund = _jsonl_quelle(ordner, Path(datei).name, name, JSONL[name], laden)
            else:
                url = f"https://raw.githubusercontent.com/{ort}/{rev}/{datei}"
                grund = _datei_quelle(ordner / Path(datei).name, url, soll, _git_blob, laden)
        except OSError as fehler_text:
            grund = str(fehler_text)
        byte = sum(p.stat().st_size for p in ordner.rglob("*") if p.is_file() and ".git" not in p.parts) \
            if ordner.exists() else 0
        print(f"{name:26} {byte / 1e6:8.2f} MB  {'geprüft' if grund is None else 'FEHLER: ' + grund}")
        if grund is not None:
            fehler += 1
            sys.stderr.write(f"benchmarks: {name}: {grund}\n")
        stand.append({"name": name, "art": art, "ort": ort, "stand": rev, "datei": datei, "byte": byte,
                      "geprueft": grund is None})
    if ZIEL.exists():
        (ZIEL / "stand.json").write_text(json.dumps(stand, ensure_ascii=False, indent=1), encoding="utf-8")
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
