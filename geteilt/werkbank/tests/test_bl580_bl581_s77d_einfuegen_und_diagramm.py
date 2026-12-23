"""Skizze H, Welle S77d (Kit-BL-580, Kit-BL-581): In der Handabnahme darf der Mensch einfügen, was er sieht; ein
Diagramm ohne Neues bleibt, wie es committet ist.

DER ANLASS (2026-12-23)
    Nach Kaskade 2 in `Feld M` fügte der Owner in der Handabnahme statt A, B oder C die Ausgabe seines Terminals ein;
    der Berater verglich sie und buchte A. Der Owner danach: „In diesem Projekt soll ja noch Präsentation im Browser
    stattfinden, es wäre daher auch nützlich einfach meine Sicht der Dinge zu pasten ob Bild oder Text.“ Das Hausmodell
    sieht Bilder, und Cline nimmt ein Bild aus der Zwischenablage. Danach fuhr der Berater werkbank.py diagramm noch
    einmal, nach dem Commit der Handabnahme: Die Datei verlor ihr Grün und lag offen im Baum.

WAS HIER GEPRUEFT WIRD
    (1) Die Vorlage für den Menschen bietet das Einfügen an, Text oder Bild; der Berater liest A oder B daraus und
        schreibt, was er sieht; stand, die Datei, die Seite im Browser und das Briefing sagen es.
    (2) diagramm: Ist der Aufbau wie im committeten Diagramm, bleibt es Byte für Byte, mit seinem Grün, auch wenn die
        Datei im Baum verändert war; ohne Satz zum Committen. Kommt etwas dazu, wie vorher.
    (3) Ein Bild, das der Mensch in Cline einfügt, geht durch den Vermittler unverändert zu LM Studio, auch wenn der
        Vermittler der Nachricht einen Hinweis anhängt.
"""
import http.client
import json
import subprocess
from pathlib import Path

import pytest

import consultant
import diagramm
import handabnahme
from test_bl463_s37_der_berater_faehrt import _LmStudio, _mensch, lm_studio  # noqa: F401
from test_bl487_s43_handabnahme import _kaskade
from test_bl536_s58_das_diagramm import _commit, _schreibe

WERKBANK = Path(__file__).resolve().parents[1]
KIT = WERKBANK.parents[1]


# --- (1) einfügen statt eines Buchstabens ---------------------------------------------------------------------------

def test_die_vorlage_bietet_das_einfuegen_an(git_repo, capsys):
    _kaskade(git_repo, 1)
    assert handabnahme.main(wurzel=git_repo) == handabnahme.EXIT_OK
    aus = capsys.readouterr().out
    c = aus.index(handabnahme.ANTWORTEN[2])
    assert aus.index(handabnahme.EINFUEGEN) > c, "nach A, B und C, in der Vorlage für den Menschen"
    assert handabnahme.EINFUEGEN.startswith("Oder füg einfach ein, was du siehst: die Ausgabe aus dem Terminal")
    assert "ein Bildschirmfoto (Druck-Taste, dann hier mit Strg+V)" in handabnahme.EINFUEGEN
    vier = aus.split("\n4. ", 1)[1]
    assert f"\n   {handabnahme.VERGLEICH}\n" in vier and vier.index(handabnahme.ALLES) < vier.index(handabnahme.VERGLEICH)
    for teil in ("vergleichst du es je Schritt mit dem, was er sehen soll: Passt alles, ist es A, sonst B",
                 "„aus seiner Ausgabe“ oder „aus seinem Bild“", "ein Bild steht nicht in der Datei",
                 "fragst du ihn mit A und B, statt zu raten (Kit-BL-580)"):
        assert teil in handabnahme.VERGLEICH, teil
    assert 'git commit -m "docs(plan): Handabnahme nach Kaskade 1"' in vier


def test_stand_die_datei_und_die_seite_sagen_es():
    h = {"n": 3, "umfasst": [3], "datei": handabnahme.datei(3)}
    assert ("fügt er statt dessen ein, was er sieht (Text oder Bild), liest du A oder B daraus (Kit-BL-580)"
            in handabnahme.schritt(h))
    assert ("Fügt er ein, was er sieht (Text oder Bild), steht vorn der Buchstabe, den der Berater daraus liest, und "
            "dahinter, was er darin sieht.") in handabnahme.vorlage(h)
    assert handabnahme.vorlage(h).rstrip().endswith(handabnahme.ANTWORT), "die Datei endet wie vorher mit Antwort:"
    assert "Was die Seite zeigt, darf er dir als Bildschirmfoto einfügen; du siehst es dir an (Kit-BL-580)." \
           in handabnahme.SEITE


def test_das_briefing_sagt_es():
    briefing = KIT / "bootstrap" / "consultant.md"
    if not briefing.is_file():
        pytest.skip("Das Briefing liegt hier nicht (Installation des Projekts)")
    text = " ".join(briefing.read_text(encoding="utf-8").split())
    assert ("Fügt er statt eines Buchstabens ein, was er sieht (die Ausgabe aus dem Terminal oder ein Bildschirmfoto), "
            "vergleichst du es je Schritt mit dem, was er sehen soll, und schreibst A oder B mit dem, was du darin "
            "siehst; ist auf einem Bild etwas nicht sicher zu erkennen, fragst du nach, statt zu raten "
            "(Kit-BL-580).") in text


# --- (2) das Diagramm ohne Neues ------------------------------------------------------------------------------------

GITTER = ("export function leeresGitter(n) {\n  return Array.from({ length: n }, () => []);\n}\n\n"
          "export function startposition() {\n  return leeresGitter(8);\n}\n")
MEHR = GITTER + "\nexport function zug(g) {\n  return startposition(g);\n}\n"


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True).stdout


def test_ohne_neues_bleibt_das_committete_diagramm(git_repo, capsys):
    _schreibe(git_repo, "src/gitter.js", "export function leeresGitter(n) {\n  return [];\n}\n")
    _commit(git_repo, "k1")
    diagramm.schreiben(git_repo, 1)
    _commit(git_repo, "diagramm k1")
    _schreibe(git_repo, "src/gitter.js", GITTER)
    _commit(git_repo, "k2")
    erg = diagramm.schreiben(git_repo, 2)
    assert not erg.get("gleich") and erg["neu"], erg
    _commit(git_repo, "docs(plan): Handabnahme nach Kaskade 2")
    committet = _git(git_repo, "show", f"HEAD:{diagramm.pfad()}")
    assert b"classDef neu" in committet, "das Grün von Kaskade 2 ist committet"
    pfad = git_repo / diagramm.pfad()
    pfad.write_text(pfad.read_text(encoding="utf-8").replace("classDef neu", "%% weg"), encoding="utf-8")
    assert diagramm.main(wurzel=git_repo) == diagramm.EXIT_OK
    aus = capsys.readouterr().out
    assert pfad.read_bytes() == committet and _git(git_repo, "status", "--short") == b""
    assert aus.startswith(f"Diagramm: {diagramm.pfad()} — unverändert: Der Aufbau ist wie im committeten Diagramm, "
                          "und sein Grün zeigt weiter, was damals dazukam; nichts zu committen (Kit-BL-581).")
    assert "Committen:" not in aus and f"Anzeigen: codium {diagramm.pfad()}, dann Strg+K V." in aus
    erg = diagramm.schreiben(git_repo, 2)
    assert erg == {"pfad": diagramm.pfad(), "erstes": False, "neu": [], "gleich": True}
    assert pfad.read_bytes() == committet


def test_kommt_etwas_dazu_wie_vorher(git_repo, capsys):
    _schreibe(git_repo, "src/gitter.js", GITTER)
    _commit(git_repo, "k1")
    diagramm.schreiben(git_repo, 1)
    _commit(git_repo, "diagramm k1")
    _schreibe(git_repo, "src/gitter.js", MEHR)
    assert diagramm.main(wurzel=git_repo) == diagramm.EXIT_OK
    aus = capsys.readouterr().out
    assert "eben geschrieben, neu seit dem letzten: zug in src/gitter.js" in aus, aus
    assert 'Committen: git add plans/diagramm.md && git commit -m "docs(plan): Diagramm"' in aus
    assert _git(git_repo, "status", "--short") != b""


# --- (3) ein Bild geht durch den Vermittler -------------------------------------------------------------------------

BILD = {"type": "image_url", "image_url": {"url": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAf"
                                                  "FcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="}}


def test_ein_bild_geht_unveraendert_durch_den_vermittler(git_repo, lm_studio, monkeypatch):  # noqa: F811
    monkeypatch.setenv("WERKBANK_BERATER_DENKSTUFE", "aus")
    nachrichten = _mensch("A")[:-1] + [{"role": "user", "content": [
        {"type": "text", "text": '<user_input mode="act">So sieht die Seite aus.</user_input>'}, BILD]}]
    server = consultant.starte(lm_studio, None, port=0, wurzel=git_repo)
    try:
        verbindung = http.client.HTTPConnection("127.0.0.1", server.server_address[1], timeout=30)
        koerper = json.dumps({"model": "x", "stream": True, "messages": nachrichten}).encode("utf-8")
        verbindung.request("POST", "/v1/chat/completions", body=koerper, headers={"Content-Type": "application/json"})
        assert verbindung.getresponse().status == 200
        verbindung.close()
    finally:
        server.shutdown()
        server.server_close()
    letzte = _LmStudio.gesehen[0]["messages"][-1]
    assert letzte["role"] == "user" and BILD in letzte["content"], letzte
