"""Das Sieb: je Aufgabe `bau --trocken`, Muster-Antwort und ein Bau mit der Server-Attrappe (Stufe 1)."""
import json
import locale
import os
import re
import shutil
import stat
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

import aufgabe as modell
import kitpfade

PROJEKT = Path(__file__).resolve().parent.parent  # der Ordner der Werkbank (in `Feld H` die Wurzel des Projekts)
FRIST_BAU_S = 3600
ABGELEHNT = "werkbank: bau: abgelehnt: "
GRUENDE = (("Auftrag zu groß", "zu groß"), ("ohne Änderung grün", "ohne Änderung grün"),
           ("Bestand rot", "Bestand rot"), ("keine Tests gesammelt", "keine Tests"))


def dekodiere(roh):
    """Ausgabe von `bau`: UTF-8, sonst die Kodierung der Konsole (unter Windows cp1252 auf einer Pipe)."""
    try:
        return roh.decode("utf-8")
    except UnicodeDecodeError:
        return roh.decode(locale.getpreferredencoding(False), errors="replace")


def _loeschen(pfad):
    def frei(funktion, p, _fehler):
        os.chmod(p, stat.S_IWRITE)
        funktion(p)
    if Path(pfad).exists():
        shutil.rmtree(pfad, onerror=frei)


def _umgebung(notizen, sperre, **extra):
    # Im Kit ohne die Ordner des Projekts (Welle S5d): Die Aufgabe ist ein eigenes Repo mit src/, tests/, plans/.
    env = {k: v for k, v in kitpfade.ohne_projekt(os.environ).items()
           if k.upper() != "PYTHONPATH" and not k.upper().startswith(("WERKBANK_", "ATTRAPPE_"))}
    env.update(WERKBANK_NOTIZEN=str(notizen), WERKBANK_SPERRE=str(sperre), PYTHONIOENCODING="utf-8:replace")
    env.update({k: str(v) for k, v in extra.items()})
    return env


def _bau(repo, env, trocken):
    befehl = [sys.executable, str(PROJEKT / "werkbank.py"), "bau", "plans/aufgabe.md", "1"]
    if trocken:
        befehl.append("--trocken")
    try:
        r = subprocess.run(befehl, cwd=repo, env=env, capture_output=True, timeout=FRIST_BAU_S)
    except subprocess.TimeoutExpired:
        return 124, "", "werkbank: bau: Frist überschritten"
    return r.returncode, dekodiere(r.stdout), dekodiere(r.stderr)


def _letzte_zeile(text):
    zeilen = [z.strip() for z in text.splitlines() if z.strip()]
    return zeilen[-1] if zeilen else ""


def _referenz_detail(stderr):
    """Eine Zeile zum Grund „Referenz rot“, aus dem Übergabe-Bericht (Vertrag der Stufe 1)."""
    m = re.search(r"^werkbank: bau: Bericht: (.+)$", stderr, flags=re.M)
    bericht = Path(m.group(1).strip()) if m else None
    if bericht is None or not bericht.is_file():
        return _letzte_zeile(stderr)
    zeilen = bericht.read_text(encoding="utf-8").splitlines()
    for stichwort in ("ModuleNotFoundError", "ImportError"):
        for z in zeilen:
            if stichwort in z:
                return z.strip()
    if "## Letzter Grund" in zeilen:
        rest = []
        for z in zeilen[zeilen.index("## Letzter Grund") + 1:]:
            if z.startswith("## "):
                break
            rest.append(z)
        for z in rest:
            if z.startswith("E "):
                return z.strip()
        gefuellt = [z.strip() for z in rest if z.strip() and not z.startswith(("```", "~~~"))]
        if gefuellt:
            return gefuellt[0]
    return _letzte_zeile(stderr)


def siebe_eine(a, arbeit):
    """Prüft eine Aufgabe; liefert das Ergebnis als Wörterbuch (ohne Zeit für die Aufrufer)."""
    start = time.monotonic()
    ergebnis = dict(benchmark=a.benchmark, name=a.name, art=a.art, teil=a.teil, tauglich=False, grund=None,
                    detail=None, token=None, sekunden=0.0)

    def fertig(grund=None, detail=None):
        ergebnis.update(tauglich=grund is None, grund=grund, detail=detail,
                        sekunden=round(time.monotonic() - start, 2))
        return ergebnis

    modul = modell.modulname(a)
    if modul:
        return fertig("Modulname", modul)

    sieb = Path(arbeit) / "sieb"
    notizen = sieb / a.benchmark / a.name
    _loeschen(notizen)
    notizen.mkdir(parents=True)
    sperre = sieb / "bau.sperre"
    trocken, echt = sieb / "repo-trocken", sieb / "repo-echt"

    _loeschen(trocken)
    modell.baue_repo(a, trocken)
    code, _aus, err = _bau(trocken, _umgebung(notizen, sperre), True)
    m = re.search(r"^\[bau\] auftrag token=(\d+)", err, flags=re.M)
    if m:
        ergebnis["token"] = int(m.group(1))
    if code == 3:
        zeile = next((z.strip() for z in err.splitlines() if z.startswith(ABGELEHNT)), _letzte_zeile(err))
        grund = next((g for teil, g in GRUENDE if teil in zeile), "abgelehnt")
        return fertig(grund, zeile)
    if code != 0:
        return fertig(f"Exit {code}", _letzte_zeile(err))

    antwort, marke = modell.muster_antwort(a)
    if antwort is None:
        return fertig("Muster nicht darstellbar", marke)

    sys.path.insert(0, str(PROJEKT / "tests"))
    from attrappe_server import Attrappe, stueck
    import bau as werkbank_bau
    strom = [stueck({"content": antwort}), stueck({}, finish="stop"),
             stueck(usage={"prompt_tokens": 100, "completion_tokens": 20,
                           "completion_tokens_details": {"reasoning_tokens": 0}}),
             b"data: [DONE]\n\n"]
    zustand = notizen / "lms.json"
    zustand.write_text(json.dumps({"server": True, "geladen": [], "aufrufe": []}), encoding="utf-8")
    _loeschen(echt)
    modell.baue_repo(a, echt)
    with Attrappe("drehbuch", drehbuch=[strom] * (werkbank_bau.VERSUCHE + 1)) as server:
        env = _umgebung(notizen, sperre, WERKBANK_URL=server.url,
                        WERKBANK_LMS=PROJEKT / "tests" / "attrappe_lms.py", ATTRAPPE_LMS_ZUSTAND=zustand)
        code, _aus, err = _bau(echt, env, False)
    if code == 0:
        return fertig()
    if code == 6:
        return fertig("Referenz rot", _referenz_detail(err))
    return fertig(f"Referenz: Exit {code}", _letzte_zeile(err))


def siebe(benchmarks, arbeit, sieb_datei, daten, melde=lambda z: None):
    """`benchmarks`: Liste von (Name, Aufgaben). Schreibt `sieb_datei` neu; liefert die stdout-Zeilen."""
    gesamt, ergebnisse, zeilen = {}, [], []
    for name, aufgaben in benchmarks:
        gruende = {}
        tauglich = 0
        for a in aufgaben:
            try:
                e = siebe_eine(a, arbeit)
            except (UnicodeError, OSError, RuntimeError, ValueError) as ex:    # HM-36: eine Aufgabe darf nicht alle verwerfen
                e = dict(benchmark=a.benchmark, name=a.name, art=a.art, teil=a.teil, tauglich=False,
                         grund="Ausnahme", detail=ascii(f"{type(ex).__name__}: {ex}")[:300], token=None, sekunden=0.0)
            melde(f"messstand: sieben: {name}/{a.name}: {'tauglich' if e['tauglich'] else e['grund']}")
            ergebnisse.append(e)
            if e["tauglich"]:
                tauglich += 1
            else:
                gruende[e["grund"]] = gruende.get(e["grund"], 0) + 1
        gesamt[name] = {"aufgaben": len(aufgaben), "tauglich": tauglich, "gruende": gruende}
        zeilen.append(f"{name}: {len(aufgaben)} Aufgaben, {tauglich} tauglich"
                      + "".join(f"; {g} {gruende[g]}" for g in sorted(gruende)))
    try:
        stand = subprocess.run(["git", "-C", str(PROJEKT), "rev-parse", "--short", "HEAD"], capture_output=True,
                               text=True).stdout.strip() or "unbekannt"
    except OSError:
        stand = "unbekannt"
    inhalt = {"stand": stand, "zeit": datetime.now().astimezone().isoformat(timespec="seconds"),
              "daten": str(daten), "benchmarks": gesamt, "aufgaben": ergebnisse}
    ziel = Path(sieb_datei)
    ziel.parent.mkdir(parents=True, exist_ok=True)
    ziel.write_text(json.dumps(inhalt, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    return zeilen
