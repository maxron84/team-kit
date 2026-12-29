#!/usr/bin/env python3
"""BL-355 und BL-357: der Rueckkanal fuer fremde Nutzer — und die Feldspanne
im Werkzeug.

BL-355 (Rueckfrage des Owners, 2026-10-28)
    Ein fremder Nutzer meldet ueber `kit-melden senden` als Pull Request. Den
    Weg bis zum PR fuhr kein Test (den Positivfall haelt jetzt
    `test_bl153_rueckkanal_meldung.py`), und angekommen waere er ungesehen:
    Die Triage las `plans/meldungen/` im eigenen Klon. Gebaut ist
    `geteilt/kit-eingang.py`: Es zaehlt offene PRs und Issues des Kit-Repos und
    ordnet jeden PR ein — `Meldung` (genau eine neue Datei unter
    `plans/meldungen/`, sonst nichts) oder `anderes`. Mit `gh`, sonst ueber die
    oeffentliche API; ohne Netz „nicht geprueft", nie „nichts offen". Kein
    Fall hier greift ins Netz: Die API spielt ein Server auf 127.0.0.1.

BL-357 (Beifang der Triage zu BL-356)
    Die Meldungsvorlage, die Namensregel in `pruefen` und der Modulkopf von
    `kit_meldung.py` nannten eine Spanne, die bei `Feld D` endete; vergeben
    sind Kuerzel bis `Feld I`. Eine vierte Stelle stand in `TEAM.md`. Alle
    vier sind jetzt offen geschrieben — dann veraltet nichts mit dem
    naechsten Feld.
"""
import importlib.util
import json
import os
import re
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from conftest import REPO_ROOT, kit_pfad  # noqa: E402

EINGANG = REPO_ROOT / "geteilt" / "kit-eingang.py"
WAECHTER = REPO_ROOT / "geteilt" / "kit-readme-pruefen.py"


def _modul(pfad, name):
    spec = importlib.util.spec_from_file_location(name, pfad)
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


def _ist_kit():
    """Das Werkzeug liegt nur im Kit; eine installierte Ablage hat es nicht.
    Fehlt es IM Kit, ist das der Befund, kein Grund zum Ueberspringen."""
    return (REPO_ROOT / "bootstrap" / "CLAUDE.md.vorlage").is_file()


def _verlange_eingang():
    if not _ist_kit():
        pytest.skip("kit-eingang.py liegt nur im Kit")
    assert EINGANG.is_file(), "geteilt/kit-eingang.py fehlt im Kit (BL-355)"


def _eingang_modul():
    _verlange_eingang()
    return _modul(EINGANG, "kit_eingang")


# --- BL-355: das Einordnen, als reine Funktion ---------------------------------

NEUE_MELDUNG = {"filename": "plans/meldungen/2026-12-04-x.md", "status": "added"}


@pytest.mark.parametrize("dateien, erwartet", [
    ([NEUE_MELDUNG], "Meldung"),
    ([NEUE_MELDUNG, {"filename": "README.md", "status": "modified"}], "anderes"),
    ([{"filename": "plans/meldungen/2026-10-01-alt.md", "status": "modified"}],
     "anderes"),
    ([{"filename": "plans/meldungen/unter/x.md", "status": "added"}], "anderes"),
    ([{"filename": "plans/backlog.md", "status": "added"}], "anderes"),
    ([NEUE_MELDUNG, dict(NEUE_MELDUNG, filename="plans/meldungen/y.md")], "anderes"),
    ([], "anderes"),
], ids=["neue-meldung", "plus-geaendert", "geaenderte-meldung", "unterordner",
        "anderer-ordner", "zwei-meldungen", "leer"])
def test_einordnen(dateien, erwartet):
    assert _eingang_modul().einordnen(dateien) == erwartet


# --- BL-355: der Eingang gegen eine API auf 127.0.0.1 --------------------------

def _server(antworten):
    """Ein HTTP-Server, der Pfade (ohne Query) auf JSON abbildet."""
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802
            pfad = self.path.split("?")[0].lstrip("/")
            if pfad not in antworten:
                self.send_response(404)
                self.end_headers()
                return
            rumpf = json.dumps(antworten[pfad]).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(rumpf)

        def log_message(self, *_):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def _umgebung(**mehr):
    umgebung = {k: v for k, v in os.environ.items()
                if k.lower() not in ("http_proxy", "https_proxy", "all_proxy")}
    umgebung["NO_PROXY"] = umgebung["no_proxy"] = "127.0.0.1,localhost"
    umgebung.update(mehr)
    return umgebung


def _lauf(*args, **mehr):
    _verlange_eingang()
    return subprocess.run([sys.executable, str(EINGANG), *args],
                          capture_output=True, text=True, encoding="utf-8",
                          errors="replace", env=_umgebung(**mehr), timeout=60)


LAGE = {
    "repos/o/r/pulls": [{"number": 7, "title": "Meldung: CRLF"},
                        {"number": 8, "title": "Tippfehler und Meldung"}],
    "repos/o/r/pulls/7/files": [NEUE_MELDUNG],
    "repos/o/r/pulls/8/files": [dict(NEUE_MELDUNG, filename="plans/meldungen/z.md"),
                                {"filename": "README.md", "status": "modified"}],
    "repos/o/r/issues": [{"number": 7, "title": "Meldung: CRLF",
                          "pull_request": {}},
                         {"number": 8, "title": "Tippfehler und Meldung",
                          "pull_request": {}},
                         {"number": 9, "title": "Frage zum Installer"}],
}


def test_der_eingang_nennt_was_anliegt():
    server = _server(LAGE)
    try:
        r = _lauf("--repo", "o/r", "--api",
                  f"http://127.0.0.1:{server.server_address[1]}")
    finally:
        server.shutdown()
    assert r.returncode == 3, r.stdout + r.stderr
    aus = r.stdout
    assert "2 offene(r) Pull Request(s), 1 offene(s) Issue(s)" in aus, aus
    assert "PR #7" in aus and "Meldung: plans/meldungen/2026-12-04-x.md" in aus, aus
    assert "PR #8" in aus and "anderes: 2 Datei(en)" in aus, aus
    assert "Issue #9" in aus and "Issue #7" not in aus, (
        "Ein PR steht auch in der Issue-Liste der API — er darf nicht doppelt "
        "zaehlen")
    assert "liest nur" in aus, aus


def test_ein_leerer_eingang_ist_nichts_offen():
    server = _server({"repos/o/r/pulls": [], "repos/o/r/issues": []})
    try:
        r = _lauf("--repo", "o/r", "--api",
                  f"http://127.0.0.1:{server.server_address[1]}")
    finally:
        server.shutdown()
    assert r.returncode == 0, r.stdout + r.stderr
    assert "nichts offen" in r.stdout, r.stdout


def test_ohne_netz_ist_nicht_geprueft_nie_nichts_offen():
    """Ein Port, auf dem niemand lauscht: die Lage ohne Netz."""
    import socket
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    r = _lauf("--repo", "o/r", "--api", f"http://127.0.0.1:{port}")
    assert r.returncode == 2, r.stdout + r.stderr
    assert "NICHT geprüft" in r.stderr and "keine Entwarnung" in r.stderr, r.stderr
    assert "nichts offen" not in r.stdout + r.stderr


def test_eine_gescheiterte_abfrage_ist_nicht_geprueft():
    """Die PR-Liste kommt, die Dateien eines PRs nicht (404)."""
    lage = dict(LAGE)
    del lage["repos/o/r/pulls/8/files"]
    server = _server(lage)
    try:
        r = _lauf("--repo", "o/r", "--api",
                  f"http://127.0.0.1:{server.server_address[1]}")
    finally:
        server.shutdown()
    assert r.returncode == 2 and "HTTP 404" in r.stderr, r.stdout + r.stderr


@pytest.mark.skipif(os.name == "nt", reason="die gh-Attrappe ist ein sh-Skript")
def test_mit_angemeldetem_gh_fragt_es_ueber_gh(tmp_path):
    _verlange_eingang()
    for name, pfad in (("pulls", "repos/o/r/pulls"),
                       ("files7", "repos/o/r/pulls/7/files"),
                       ("issues", "repos/o/r/issues")):
        (tmp_path / f"{name}.json").write_text(
            json.dumps(LAGE[pfad] if name != "pulls" else LAGE[pfad][:1]),
            encoding="utf-8")
    protokoll = tmp_path / "gh-aufrufe.txt"
    bin_ordner = tmp_path / "bin"
    bin_ordner.mkdir()
    gh = bin_ordner / "gh"
    gh.write_text(
        "#!/bin/sh\n"
        f'echo "$@" >> "{protokoll}"\n'
        'case "$1 $2" in "auth status") exit 0 ;; esac\n'
        '[ "$1" = api ] || exit 1\n'
        'case "$2" in\n'
        f'  repos/o/r/pulls\\?*) cat "{tmp_path}/pulls.json" ;;\n'
        f'  repos/o/r/pulls/7/files\\?*) cat "{tmp_path}/files7.json" ;;\n'
        f'  repos/o/r/issues\\?*) cat "{tmp_path}/issues.json" ;;\n'
        '  *) echo "unbekannt: $2" >&2; exit 1 ;;\n'
        'esac\n', encoding="utf-8")
    gh.chmod(0o755)
    r = _lauf("--repo", "o/r",
              PATH=f"{bin_ordner}{os.pathsep}{os.environ['PATH']}")
    assert r.returncode == 3, r.stdout + r.stderr
    assert "über gh" in r.stdout and "PR #7" in r.stdout, r.stdout
    aufrufe = protokoll.read_text(encoding="utf-8")
    for verb in ("pr ", "issue ", "repo "):
        assert not re.search(rf"^{verb}", aufrufe, re.M), (
            f"Das Werkzeug liest nur — es hat `gh {verb}…` gerufen:\n{aufrufe}")


def test_hilfe_und_bedienfehler():
    r = _lauf("--hilfe")
    assert r.returncode == 0 and "kit-eingang.py" in r.stdout, r.stderr
    r = _lauf("--gibt-es-nicht")
    assert r.returncode == 1, (r.returncode, r.stderr)
    assert "Traceback" not in r.stderr and "--hilfe" in r.stderr, r.stderr


def test_der_weg_einer_meldung_beginnt_mit_dem_eingang():
    """`plans/meldungen/README.md`: Vor „Sie kommt als PR an" steht das
    Sichten des Eingangs, mit dem Werkzeug."""
    pfad = REPO_ROOT / "plans" / "meldungen" / "README.md"
    if not _ist_kit() or not pfad.is_file():
        pytest.skip("die Ablage der Meldungen liegt nur im Kit")
    text = pfad.read_text(encoding="utf-8")
    assert "Eingang sichten" in text and "kit-eingang.py" in text, text[:800]
    assert text.index("Eingang sichten") < text.index("Sie kommt als PR an")


# --- BL-740: aus welchem Repo das Kit stammt -------------------------------------

@pytest.mark.parametrize("ursprung, repo", [
    ("https://github.com/o/r.git", "o/r"), ("https://github.com/o/r/", "o/r"),
    ("https://name@github.com/o/r", "o/r"), ("ssh://git@github.com:22/o/r.git", "o/r"),
    ("git@github.com:o/r.git", "o/r"), ("github-arbeit:o/r.git", "o/r"),
    ("C:\\Users\\x\\repos\\team-kit", None), ("C:/Users/x/repos/team-kit", None),
    ("/home/x/repos/team-kit", None), ("file:///home/x/repos/team-kit", None),
    ("../repos/team-kit", None), ("", None)])
def test_ein_ordner_als_ursprung_ist_kein_repo_auf_github(ursprung, repo, monkeypatch):
    """Beim Nachweis unter Windows lag das Kit als Klon eines Ordners da, und
    der Eingang fragte GitHub nach `repos/team-kit` (BL-740)."""
    modul = _modul(kit_pfad("tools", "kit_meldung.py"), "kit_meldung_bl740")
    monkeypatch.setattr(modul, "_git", lambda *_: ursprung + "\n" if ursprung else "")
    assert modul.kit_repo_ermitteln("kit") == (repo or modul.KIT_REPO_DEFAULT)
    assert modul.kit_repo_ermitteln("kit", "vor/gabe") == "vor/gabe"


# --- BL-357: die Feldspanne ------------------------------------------------------

def _feld_spanne():
    """Das Muster des README-Waechters — im Kit von dort, sonst dieselbe
    Zeile (eine installierte Ablage hat den Waechter nicht)."""
    if WAECHTER.is_file():
        return _modul(WAECHTER, "kit_readme_pruefen").FELD_SPANNE
    return re.compile(r"`Feld A`\s*(?:…|\.\.\.|bis|–|-)\s*`Feld ([A-Z]\d?)`")


def _team_md():
    for pfad in (REPO_ROOT / "bootstrap" / "TEAM.md", REPO_ROOT / "TEAM.md"):
        if pfad.is_file():
            return pfad
    return None


def test_keine_geschlossene_feldspanne_im_rueckkanal():
    """Vorher endete die Spanne an vier Stellen bei `Feld D`, und der Waechter
    aus BL-224 las keine davon."""
    dateien = [kit_pfad("tools", "kit_meldung.py"), _team_md()]
    dateien = [d for d in dateien if d and Path(d).is_file()]
    if not dateien:
        pytest.skip("weder kit_meldung.py noch TEAM.md in dieser Ablage")
    muster = _feld_spanne()
    funde = []
    for datei in dateien:
        for nr, zeile in enumerate(
                Path(datei).read_text(encoding="utf-8-sig").splitlines(), 1):
            if muster.search(zeile):
                funde.append(f"{Path(datei).name}:{nr}: {zeile.strip()}")
    assert not funde, (
        "Eine geschlossene Spanne veraltet mit dem naechsten Feld — offen "
        "schreiben (`Feld A` …), wie die uebrigen Stellen (BL-357):\n  "
        + "\n  ".join(funde))


def test_die_vorlage_nennt_die_kuerzel_weiter():
    """Gegenprobe: Die Stellen sind umgeschrieben, nicht gestrichen."""
    pfad = kit_pfad("tools", "kit_meldung.py")
    if not Path(pfad).is_file():
        pytest.skip("kit_meldung.py liegt in dieser Ablage nicht")
    text = Path(pfad).read_text(encoding="utf-8")
    assert text.count("(`Feld A` …)") >= 3, "Modulkopf, Vorlage und Namensregel"


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
