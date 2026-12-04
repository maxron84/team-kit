#!/usr/bin/env python3
# Bahn: beide | Gegenstueck: keines (Kit-Werkzeug, von beiden Bahnen aus aufrufbar)
"""Der Eingang des Kits: was an Pull Requests und Issues offen ist (BL-355).

WARUM ES DIESES WERKZEUG GIBT
    Ein fremder Nutzer meldet ueber `kit-melden senden` — als Pull Request, ohne
    `gh` als vorbefuelltes Issue. Angekommen waere beides, gesehen nicht: Die
    Triage las `plans/meldungen/` im Klon des Owners, und ein PR liegt nicht
    darin, solange ihn niemand merged. Die oeffentliche API nannte fuer das Repo
    null Beobachter; GitHub haette einen fremden PR nicht einmal gemeldet.

WAS ES TUT
    Es zaehlt die offenen Pull Requests und Issues des Kit-Repos und ordnet
    jeden PR ein: `Meldung`, wenn er genau eine neue Datei direkt unter
    `plans/meldungen/` anlegt und sonst nichts — so legt `kit-melden senden`
    ihn an —, sonst `anderes`. Ein PR, der eine Meldung AENDERT oder neben ihr
    etwas anderes anfasst, ist keine Meldung: Er will mehr als gemeldet werden.

    Mit `gh`, wenn es angemeldet ist; sonst ueber die oeffentliche API ohne
    Anmeldung (60 Abfragen je Stunde — fuer einen Eingangsschritt je Triage
    genug, fuer eine Schleife nicht). Es LIEST NUR: Kommentieren, Mergen und
    Schliessen wirken nach aussen und bleiben beim Menschen.

    Ohne Netz sagt es, dass nicht geprueft wurde — nie „nichts offen". Ein
    Waechter, der aus einer unbeantworteten Frage eine Entwarnung macht, ist
    schlimmer als keiner.

NUTZUNG
    python3 geteilt/kit-eingang.py [--repo BESITZER/NAME] [--ohne-gh]

    --repo     das Repo (Vorgabe: `origin` dieses Klons, sonst das Original)
    --ohne-gh  die oeffentliche API, auch wenn `gh` angemeldet ist
    --api URL  eine andere API-Adresse (fuer die Tests; nie ins Netz)

    Exit 0 = nichts offen · 3 = es liegt etwas an · 2 = NICHT geprueft
    (kein Netz, Abfrage gescheitert) · 1 = Bedienfehler
"""
import argparse
import json
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

for _strom in (sys.stdout, sys.stderr):
    try:
        _strom.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError, OSError):
        pass

KIT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KIT / "geteilt" / "tools"))
import kit_meldung  # noqa: E402

API = "https://api.github.com"
ORDNER = "plans/meldungen/"
SEITE = 100


class NichtGeprueft(Exception):
    """Die Frage blieb unbeantwortet — kein Netz, keine Antwort, kein JSON."""


def einordnen(dateien):
    """`Meldung` oder `anderes` — ueber die Dateiliste eines PRs, wie die API
    sie liefert (`filename`, `status`)."""
    if len(dateien) != 1:
        return "anderes"
    d = dateien[0]
    name = d.get("filename") or ""
    rest = name[len(ORDNER):] if name.startswith(ORDNER) else ""
    if d.get("status") == "added" and rest and "/" not in rest:
        return "Meldung"
    return "anderes"


def _gh_bereit():
    try:
        r = subprocess.run(["gh", "auth", "status"], capture_output=True,
                           text=True, encoding="utf-8", errors="replace")
    except OSError:
        return False
    return r.returncode == 0


def _abfrage_gh(pfad):
    try:
        r = subprocess.run(["gh", "api", pfad], capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
    except OSError as fehler:
        raise NichtGeprueft(f"gh nicht startbar ({fehler})") from fehler
    if r.returncode != 0:
        grund = (r.stderr.strip().splitlines() or ["ohne Meldung"])[-1]
        raise NichtGeprueft(f"gh api {pfad}: {grund}")
    try:
        return json.loads(r.stdout)
    except ValueError as fehler:
        raise NichtGeprueft(f"gh api {pfad}: keine JSON-Antwort") from fehler


def _abfrage_netz(api, pfad):
    anfrage = urllib.request.Request(
        f"{api.rstrip('/')}/{pfad}",
        headers={"Accept": "application/vnd.github+json",
                 "User-Agent": "team-kit-eingang"})
    try:
        with urllib.request.urlopen(anfrage, timeout=20) as antwort:
            return json.loads(antwort.read().decode("utf-8"))
    except urllib.error.HTTPError as fehler:
        rest = fehler.headers.get("X-RateLimit-Remaining") if fehler.headers else None
        zusatz = " — das Stundenkontingent ohne Anmeldung ist aufgebraucht" \
            if rest == "0" else ""
        raise NichtGeprueft(f"{pfad}: HTTP {fehler.code}{zusatz}") from fehler
    except (urllib.error.URLError, OSError, ValueError) as fehler:
        raise NichtGeprueft(f"{pfad}: {fehler}") from fehler


def eingang(repo, abfrage):
    """(prs, issues) — je PR (nummer, titel, einordnung, dateizahl)."""
    prs = []
    for pr in abfrage(f"repos/{repo}/pulls?state=open&per_page={SEITE}"):
        dateien = abfrage(f"repos/{repo}/pulls/{pr['number']}/files?per_page={SEITE}")
        prs.append((pr["number"], pr.get("title") or "", einordnen(dateien),
                    dateien))
    # Die Issue-Liste der API fuehrt auch jeden PR — der traegt `pull_request`.
    issues = [(i["number"], i.get("title") or "")
              for i in abfrage(f"repos/{repo}/issues?state=open&per_page={SEITE}")
              if "pull_request" not in i]
    return prs, issues


def bericht(repo, weg, prs, issues):
    if not prs and not issues:
        print(f"✓ Eingang von {repo} ({weg}): nichts offen — kein Pull Request, "
              f"kein Issue.")
        return 0
    print(f"⚠ Eingang von {repo} ({weg}): {len(prs)} offene(r) Pull Request(s), "
          f"{len(issues)} offene(s) Issue(s).")
    for nummer, titel, art, dateien in prs:
        if art == "Meldung":
            print(f"  PR #{nummer}  {titel}\n      Meldung: {dateien[0]['filename']}")
        else:
            print(f"  PR #{nummer}  {titel}\n      anderes: {len(dateien)} Datei(en) "
                  f"— mehr als eine neue Meldung, genau ansehen")
    for nummer, titel in issues:
        print(f"  Issue #{nummer}  {titel}")
    if len(prs) >= SEITE or len(issues) >= SEITE:
        print(f"  (je Liste hoechstens {SEITE} — es koennen mehr sein)")
    print("  Kommentieren, mergen, schliessen: auf GitHub, von Hand — dieses "
          "Werkzeug liest nur.")
    return 3


class _Parser(argparse.ArgumentParser):
    """Ein Bedienfehler endet mit 1 und einem Satz — Exit 2 heisst hier
    „nicht geprueft" und darf nicht nach einem Tippfehler aussehen."""

    def error(self, message):
        print(f"kit-eingang.py: {message} — Nutzung: kit-eingang.py --hilfe",
              file=sys.stderr)
        sys.exit(1)


def main(argv):
    if any(x in ("--hilfe", "--help", "-h") for x in argv):
        print(__doc__.strip())
        return 0
    ap = _Parser(prog="kit-eingang.py", add_help=False)
    ap.add_argument("--repo")
    ap.add_argument("--ohne-gh", action="store_true")
    ap.add_argument("--api", default=API)
    a = ap.parse_args(argv)
    repo = kit_meldung.kit_repo_ermitteln(str(KIT), a.repo)
    if not a.ohne_gh and a.api == API and _gh_bereit():
        weg, abfrage = "über gh", _abfrage_gh
    else:
        weg = "über die öffentliche API, ohne Anmeldung"
        abfrage = lambda pfad: _abfrage_netz(a.api, pfad)  # noqa: E731
    try:
        prs, issues = eingang(repo, abfrage)
    except NichtGeprueft as fehler:
        print(f"✗ Eingang von {repo} NICHT geprüft ({weg}): {fehler}\n"
              f"  Das ist keine Entwarnung — später erneut, oder auf GitHub "
              f"nachsehen.", file=sys.stderr)
        return 2
    return bericht(repo, weg, prs, issues)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
