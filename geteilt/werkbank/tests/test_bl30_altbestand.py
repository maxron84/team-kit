"""Abnahme K15, Stufe 1 (BL-30): Im Textmaß zählen Pläne und Abschluss-Docs jeder Kaskade vor der
jüngsten abgeschlossenen und das Prüfstand-Material als Archiv, ohne Grenze."""
import subprocess

import textmass

GROSS = "Ein Satz.\n" * 4000  # 40.000 Byte, 13.334 Token


def _commit(repo, dateien, nachricht):
    for name, inhalt in dateien.items():
        pfad = repo / name
        pfad.parent.mkdir(parents=True, exist_ok=True)
        pfad.write_text(inhalt, encoding="utf-8", newline="\n")
    subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m", nachricht], check=True, capture_output=True)


def _m(token=10, wjs=5.0):
    return {"token": token, "woerter": 0, "saetze": 0, "woerter_je_satz": wjs}


def test_kaskade():
    assert textmass.kaskade("plans/team-kaskade-13-lokale-aushaertung.md") == 13
    assert textmass.kaskade("plans/team-kaskade-13-lokale-aushaertung/sequenz.md") == 13
    assert textmass.kaskade("plans/kaskade-2-abschluss.md") == 2
    assert textmass.kaskade("plans\\kaskade-12-abschluss-fragen.md") == 12
    assert textmass.kaskade("plans/team-kaskade-1-werkbank-notizen.md") == 1
    assert textmass.kaskade("plans/kit-meldungen/2026-11-02-a.md") is None
    assert textmass.kaskade("plans/backlog.md") is None
    assert textmass.kaskade("kaskade-3-abschluss.md") is None
    assert textmass.kaskade("plans/kaskade-x-abschluss.md") is None


def test_juengste():
    pfade = ["plans/kaskade-1-abschluss.md", "plans/kaskade-14-abschluss.md", "plans/kaskade-9-abschluss.md",
             "plans/kaskade-15-abschluss-fragen.md", "plans/team-kaskade-16-neu.md", "CHANGELOG.md"]
    assert textmass.juengste(pfade) == 14
    assert textmass.juengste(["plans\\kaskade-3-abschluss.md"]) == 3
    assert textmass.juengste([]) == 0
    assert textmass.juengste(["plans/team-kaskade-3-x.md", "plans/kaskade-3-abschluss-fragen.md"]) == 0


def test_art_mit_archiv_bis():
    assert textmass.art("plans/team-kaskade-13-lokale-aushaertung.md", 14) == "archiv"
    assert textmass.art("plans/team-kaskade-13-lokale-aushaertung/sequenz.md", 14) == "archiv"
    assert textmass.art("plans/kaskade-13-abschluss.md", 14) == "archiv"
    assert textmass.art("plans/kaskade-2-abschluss-fragen.md", 14) == "archiv"
    assert textmass.art("plans/team-kaskade-14-textmass.md", 14) == "wissen"
    assert textmass.art("plans/kaskade-14-abschluss.md", 14) == "kurz"
    assert textmass.art("plans/team-kaskade-15-neu.md", 14) == "wissen"
    assert textmass.art("plans/kit-meldungen/2026-10-26-a.md", 14) == "kurz"
    assert textmass.art("plans/kaskade-13-abschluss.md") == "kurz"


def test_art_pruefstand_material():
    assert textmass.art("pruefstand/material/fremd/gesetze/vwvfg.md") == "archiv"
    assert textmass.art("pruefstand/ergebnisse/uebergabe-k2-bericht.md") == "archiv"
    assert textmass.art("pruefstand\\material\\QUELLEN.md") == "archiv"
    assert textmass.art("pruefstand/README.md") == "wissen"
    assert textmass.art("pruefstand/bau/aufgaben/dauer/aufgabe.md") == "wissen"


def test_hinweise_mit_archiv_bis():
    assert textmass.hinweise("plans/kaskade-2-abschluss.md", _m(token=10369, wjs=21.2), 14) == []
    assert textmass.hinweise("plans/team-kaskade-5-benchmarks.md", _m(token=10539, wjs=24.3), 6) == []
    assert textmass.hinweise("plans/kaskade-14-abschluss.md", _m(token=4097), 14) == [
        "plans/kaskade-14-abschluss.md: 4097 Token, höchstens 4096"]
    assert textmass.hinweise("pruefstand/material/eigen/vwvfg-mit-pruefangaben.md", _m(token=42307)) == []


def test_bericht_archiviert_den_altbestand(git_repo):
    _commit(git_repo, {
        "plans/team-kaskade-1-alt.md": GROSS,
        "plans/kaskade-1-abschluss.md": GROSS,
        "plans/team-kaskade-2-neu.md": GROSS,
        "plans/kaskade-2-abschluss.md": GROSS,
        "pruefstand/material/gesetz.md": GROSS,
        "CHANGELOG.md": "Kurz.\n",
    }, "eins")
    zeilen = {z["pfad"]: z for z in textmass.bericht(git_repo)}
    for pfad in ("plans/team-kaskade-1-alt.md", "plans/kaskade-1-abschluss.md", "pruefstand/material/gesetz.md"):
        assert (zeilen[pfad]["art"], zeilen[pfad]["grenze"], zeilen[pfad]["hinweise"]) == ("archiv", None, []), pfad
    assert (zeilen["plans/team-kaskade-2-neu.md"]["art"], zeilen["plans/kaskade-2-abschluss.md"]["art"]) == (
        "wissen", "kurz")
    assert zeilen["plans/team-kaskade-2-neu.md"]["hinweise"] == [
        "plans/team-kaskade-2-neu.md: 13334 Token, höchstens 8192"]


def test_bericht_mit_genannten_pfaden(git_repo):
    _commit(git_repo, {"plans/kaskade-1-abschluss.md": GROSS, "plans/kaskade-2-abschluss.md": "Kurz.\n"}, "eins")
    (zeile,) = textmass.bericht(git_repo, ["plans/kaskade-1-abschluss.md"])
    assert (zeile["art"], zeile["grenze"], zeile["hinweise"]) == ("archiv", None, [])
