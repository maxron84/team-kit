"""Welle S121 (Kit-BL-774): Antworten, Schritte und die Antwort des Menschen trägt der Berater per Befehl ein.

DER ANLASS (2026-12-31, vier Kaskaden an einem Tag)
    Die Antworten des Abschlusses, die Schritte der Handabnahme und das A des Menschen schrieb der Berater mit Clines
    Editor in die Dateien: old_text, new_text. Zehnmal hieß es „text not found“ (die Zeile heißt „Antwort:“, er suchte
    „antwort:“), in jeder Kaskade ersetzte er die Überschrift einer Frage mit, und einmal stand das ganze Blatt der
    Handabnahme zweimal in der Datei: Die Antwort galt nicht, und er brauchte für ein „A“ vierzehn Aufrufe.

WAS HIER GEPRUEFT WIRD
    (1) Der Aufruf, den fakten und handabnahme drucken, tut in einer echten Shell genau das: Der Text kommt Zeichen für
        Zeichen an, auch mit Backticks, $, Anführungszeichen und Umlauten.
    (2) fakten --antwort trägt ein, ersetzt, repariert und zeigt gleich die nächsten Belege; ohne Text ändert es nichts.
    (3) handabnahme --schritte prüft sie im selben Aufruf und macht den Leitfaden; --antwort committet genau das Blatt
        und das Diagramm.
    (4) Was der Berater doch mit dem Editor schrieb, wird gelesen: klein, fett, das Blatt zweimal.
    (5) Der Vermittler hält den Text hinter einem Befehl nicht für Befehle.
"""
import io
import json
import os
import re
import shutil
import subprocess

import pytest

import abschluss
import consultant
import diagramm
import fakten
import handabnahme
import kitpfade
import leitfaden
import stand
from test_bl487_s43_handabnahme import WERKBANK, _git, _schreibe
from test_bl487_s43_handabnahme import _kaskade as _abgeschlossen
from test_kit_s5c_architekt import PLAN, _kaskade

FRAGEN = "plans/kaskade-10-abschluss-fragen.md"
BLATT = "plans/kaskade-1-handabnahme.md"
BASH = pytest.mark.skipif(os.name == "nt" or shutil.which("bash") is None, reason="braucht bash")
PWSH = pytest.mark.skipif(shutil.which("pwsh") is None and shutil.which("powershell") is None, reason="pwsh fehlt")
SCHWIERIG = ("- „Größe“ steht in `src/seite.html`, $HOME bleibt $HOME, $(date) auch.\n"
             "- Er sagte: \"Das ist's.\" 100 % \\n kein Umbruch.\n\n```\nEin Zaun\n```")
SCHRITTE = ("1. So startest du es:\n\n   ```\n   bash src/werkzeug.sh --hilfe\n   ```\n\n   Du siehst die Hilfe.\n"
            "2. Ein leerer Wert, `bash src/werkzeug.sh \"\"`, endet mit einer Meldung.")


@pytest.fixture(autouse=True)
def _kein_editor(monkeypatch):
    monkeypatch.setenv(leitfaden.EDITOR, "aus")


@pytest.fixture
def dahinter(monkeypatch):
    """Setzt den Text, der hinter dem nächsten Aufruf steht."""
    def setze(text):
        monkeypatch.setattr("sys.stdin", io.TextIOWrapper(io.BytesIO(text.encode("utf-8")), encoding="utf-8"))
    setze("")
    return setze


def _fragen(repo, kit="keine", lokal=True):
    _schreibe(repo, FRAGEN, abschluss.fragen(10, "Probe fuer den Abschluss", lokal=lokal, kit=(kit, "")))


def _antworten(repo):
    return abschluss.antworten((repo / FRAGEN).read_text(encoding="utf-8"))


def _bloecke(aus):
    return re.findall(r"^```\n(.*?)\n```$", aus, re.M | re.S)


def _in_bash(repo, zeile):
    """Der gedruckte Aufruf in bash wie bei Cline: ohne Terminal, die Eingabe sofort zu Ende."""
    zeile = re.sub(r"(?<![\w./-])team/werkbank/werkbank\.py", lambda m: str(WERKBANK / "werkbank.py"), zeile)
    return subprocess.run(["bash", "-c", zeile], cwd=repo, input="", capture_output=True, text=True, encoding="utf-8",
                          timeout=60, env={**os.environ, leitfaden.EDITOR: "aus"})


# --- (1) Der gedruckte Aufruf in einer echten Shell -------------------------------------------------------------------

@BASH
def test_jede_antwort_kommt_so_an_wie_sie_dasteht(git_repo):
    _kaskade(git_repo)
    _fragen(git_repo, kit="")
    aus = _in_bash(git_repo, f"{kitpfade.PYTHON} team/werkbank/werkbank.py fakten {PLAN}").stdout
    kit, = _bloecke(aus)
    assert kit.endswith(f'{PLAN} --antwort kit "<keine, gemeldet (Datei) oder abgelegt (Datei)>"'), aus
    r = _in_bash(git_repo, kit.replace("<keine, gemeldet (Datei) oder abgelegt (Datei)>", "gemeldet (plans/x.md)"))
    aus = r.stdout
    assert r.returncode == 0 and aus.startswith("Die Zeile „Kit-Meldungen dieser Kaskade:“ ist eingetragen"), aus + r.stderr
    for k in range(1, 6):
        assert f"Belege für Antwort {k} (" in aus, "derselbe Aufruf zeigt gleich, was die nächste braucht"
        zeile = _bloecke(aus)[-1]
        assert zeile.endswith(f"--antwort {k} <<'ENDE'\n<deine Antwort>\nENDE"), zeile
        r = _in_bash(git_repo, zeile.replace("<deine Antwort>", f"{SCHWIERIG}\nAntwort {k}."))
        aus = r.stdout
        assert r.returncode == 0 and aus.startswith(f"Antwort {k} ist eingetragen ("), aus + r.stderr
    assert "alle Antworten stehen" in aus and f"Der Mensch: architekt abschluss {PLAN}" in aus, aus
    assert _antworten(git_repo) == {k: f"{SCHWIERIG}\nAntwort {k}." for k in range(1, 6)}
    assert abschluss.kit_meldungen((git_repo / FRAGEN).read_text(encoding="utf-8")) == "gemeldet (plans/x.md)"


@BASH
def test_schritte_und_antwort_in_einer_echten_shell(git_repo):
    _abgeschlossen(git_repo, 1)
    zeile = _bloecke(_in_bash(git_repo, f"{kitpfade.PYTHON} team/werkbank/werkbank.py handabnahme").stdout)[-1]
    assert zeile.endswith(f"handabnahme --schritte <<'ENDE'\n{handabnahme.SCHRITTE_BEISPIEL}\nENDE"), zeile
    aus = _in_bash(git_repo, zeile.replace(handabnahme.SCHRITTE_BEISPIEL, SCHRITTE)).stdout
    assert "Die Schritte passen (Kit-BL-504)." in aus and "(2 Schritte)" in aus, aus
    passt, sonst = _bloecke(aus)[-2:]
    assert passt == (f"{kitpfade.PYTHON} team/werkbank/werkbank.py handabnahme --antwort A && {kitpfade.PYTHON} "
                     "team/werkbank/werkbank.py stand")
    satz = "B — \"Größe\" fehlt, `--hilfe` kostet $5, und 'das' auch."
    r = _in_bash(git_repo, sonst.replace(handabnahme.SATZ_BEISPIEL, satz))
    assert r.returncode == 0 and "Eingetragen in plans/kaskade-1-handabnahme.md und committet." in r.stdout, r.stdout
    assert handabnahme.ergebnis(git_repo, 1) == ("B", satz)
    r = _in_bash(git_repo, passt)
    assert r.returncode == 0 and "Handabnahme nach Kaskade 1: A, passt — „A“" in r.stdout, r.stdout + r.stderr
    assert "Nächster Schritt laut Briefing:" in r.stdout and handabnahme.ergebnis(git_repo, 1) == ("A", "A")


def test_unter_windows_ein_here_string(monkeypatch):
    monkeypatch.setattr(kitpfade.os, "name", "nt")
    zeile = kitpfade.mit_text("python x.py fakten p.md --antwort 1", "<deine Antwort>")
    monkeypatch.undo()
    assert zeile == ("$OutputEncoding = [Text.UTF8Encoding]::new(); @'\n<deine Antwort>\n'@ | "
                     "python x.py fakten p.md --antwort 1")


@PWSH
def test_der_here_string_kommt_in_powershell_an(tmp_path):
    (tmp_path / "lies.py").write_text("import sys\nopen('da.bin', 'wb').write(sys.stdin.buffer.read())\n")
    zeile = f"$OutputEncoding = [Text.UTF8Encoding]::new(); @'\n{SCHWIERIG}\n'@ | {kitpfade.PYTHON} lies.py"
    shell = "powershell" if os.name == "nt" and shutil.which("powershell") else "pwsh"
    subprocess.run([shell, "-NoProfile", "-Command", zeile], cwd=tmp_path, check=True, capture_output=True, timeout=60)
    roh = (tmp_path / "da.bin").read_bytes().decode("utf-8")
    assert roh.lstrip("\ufeff").replace("\r\n", "\n").strip("\n") == SCHWIERIG


@pytest.mark.parametrize("roh, text", [
    (b"\xef\xbb\xbfeins\r\nzwei\r\n", "eins\nzwei"), (b"", ""), (b"\n\n  eingerueckt\n", "  eingerueckt")])
def test_die_eingabe(monkeypatch, roh, text):
    monkeypatch.setattr("sys.stdin", io.TextIOWrapper(io.BytesIO(roh), encoding="utf-8"))
    assert kitpfade.eingabe() == text


def test_in_einem_terminal_wartet_nichts(monkeypatch):
    class Terminal(io.StringIO):
        def isatty(self):
            return True

        def read(self, *_):
            raise AssertionError("hier wartete der Befehl auf den Menschen")

    monkeypatch.setattr("sys.stdin", Terminal())
    assert kitpfade.eingabe() == ""
    monkeypatch.setattr("sys.stdin", None)
    assert kitpfade.eingabe() == ""


# --- (2) fakten --antwort ---------------------------------------------------------------------------------------------

def test_ersetzen_und_was_das_modell_mitschreibt(git_repo, capsys, dahinter):
    _kaskade(git_repo)
    _fragen(git_repo)
    dahinter("## 3. Closeout-Funde\n\n**Antwort:** Keine.\n\n## 4. Nur ein Satz\nmehr\n")
    assert fakten.main([PLAN], git_repo, ["3"]) == 0
    assert _antworten(git_repo)[3] == "Keine.\n\n### 4. Nur ein Satz\nmehr" and _antworten(git_repo)[4] == ""
    dahinter("Doch einer.")
    assert fakten.main([PLAN], git_repo, ["3"]) == 0
    aus = capsys.readouterr().out
    assert "Antwort 3 ist ersetzt (11 Zeichen)." in aus and "Belege für Antwort 1 (" in aus, aus
    text = (git_repo / FRAGEN).read_text(encoding="utf-8")
    assert _antworten(git_repo)[3] == "Doch einer." and text.count("\nAntwort:") == 5
    assert text.replace("Antwort:\nDoch einer.\n", "Antwort:\n") == abschluss.fragen(
        10, "Probe fuer den Abschluss", lokal=True), "sonst bleibt die Datei, wie sie war"


@pytest.mark.parametrize("worte, text, satz", [
    (["2"], "", "Hinter dem Aufruf steht kein Text. Es ist nichts eingetragen."),
    (["2"], "<deine Antwort>\n", "Hinter dem Aufruf steht kein Text."),
    (["kit"], "", "Hinter dem Aufruf steht kein Text."),
    (["6"], "x", "Eine Antwort 6 gibt es hier nicht, nur 1 bis 5 und kit („Für Menschen“ schreibt das Modell)."),
    (["9"], "x", "Eine Antwort 9 gibt es hier nicht, nur 1 bis 5 und kit."),
])
def test_ohne_text_oder_frage_aendert_sich_nichts(git_repo, capsys, dahinter, worte, text, satz):
    _kaskade(git_repo)
    _fragen(git_repo)
    vorher = (git_repo / FRAGEN).read_bytes()
    dahinter(text)
    assert fakten.main([PLAN], git_repo, worte) == 2
    aus = capsys.readouterr().out
    assert satz in aus and (git_repo / FRAGEN).read_bytes() == vorher, aus
    assert worte[0] in ("6", "9") or f"--antwort {worte[0]}" in _bloecke(aus)[0], "und so geht es"


def test_steht_das_doc_schon_aendert_sich_keine_antwort(git_repo, capsys, dahinter):
    _kaskade(git_repo)
    _fragen(git_repo)
    _schreibe(git_repo, "plans/kaskade-10-abschluss.md", "# Doc\n")
    dahinter("zu spät")
    assert fakten.main([PLAN], git_repo, ["1"]) == 2
    assert "Das Doc von Kaskade 10 steht schon" in capsys.readouterr().out and not _antworten(git_repo)[1]


def test_antwort_6_in_form(git_repo, capsys, dahinter):
    _kaskade(git_repo)
    _fragen(git_repo, lokal=False)
    for k in range(1, 6):
        dahinter(f"Antwort {k}.")
        assert fakten.main([PLAN], git_repo, [str(k)]) == 0
    dahinter("Zu kurz, mit HM-3.")
    capsys.readouterr()
    assert fakten.main([PLAN], git_repo, ["6"]) == 0
    aus = capsys.readouterr().out
    assert "Antwort 6 ist eingetragen" in aus and "Antwort 6 Formfehler: " in aus, aus
    assert fakten.main([PLAN, "6"], git_repo) == 0
    aus = capsys.readouterr().out
    assert "Trag die neue Fassung ein, in einem Aufruf:" in aus and "--antwort 6" in _bloecke(aus)[-1], aus


def test_ein_teil_der_belege_in_der_zeile_stoert_nicht(git_repo, capsys, dahinter):
    """Der Berater hängt --antwort an den Aufruf, den er zuletzt fuhr: mit Nummer und Teil."""
    _kaskade(git_repo)
    _fragen(git_repo)
    dahinter("Ja.")
    assert fakten.main([PLAN, "1", "2"], git_repo, ["1"]) == 0
    assert _antworten(git_repo)[1] == "Ja." and "Belege für Antwort 2 (" in capsys.readouterr().out


def test_die_editor_reste_werden_gelesen():
    text = abschluss.fragen(3, "Probe", lokal=True)
    for zeile in ("antwort: Ja.", "**Antwort:** Ja.", "ANTWORT:\nJa.", "Antwort: Ja."):
        assert abschluss.antworten(text.replace("Antwort:", zeile))[2] == "Ja.", zeile
    assert abschluss.antworten(text.replace("Antwort:", "Antwort auf die Frage: Ja."))[2] == ""


# --- (3) handabnahme --------------------------------------------------------------------------------------------------

def test_schritte_die_nicht_passen_stehen_drin_und_der_grund_dabei(git_repo, capsys, dahinter):
    _abgeschlossen(git_repo, 1)
    dahinter("1. Fahr `bash -c 'echo x'`.\n")
    assert handabnahme.main([], git_repo, True) == 0
    aus = capsys.readouterr().out
    assert "Schritt 1: bash -c gehört in einen Test" in aus and "Wie war es?" not in aus, aus
    assert "\n1. Fahr `bash -c 'echo x'`.\n\n## Ergebnis" in (git_repo / BLATT).read_text(encoding="utf-8")
    dahinter(SCHRITTE)
    assert handabnahme.main([], git_repo, True) == 0
    aus = capsys.readouterr().out
    assert "Die Schritte passen (Kit-BL-504)." in aus and leitfaden.pfad(git_repo).is_file(), aus
    text = (git_repo / BLATT).read_text(encoding="utf-8")
    assert "echo x" not in text and handabnahme.mit_schritten(handabnahme.vorlage({"n": 1, "umfasst": [1]}), SCHRITTE) == text


def test_schickt_er_das_ganze_blatt_steht_es_nicht_zweimal_da(git_repo, capsys, dahinter):
    _abgeschlossen(git_repo, 1)
    dahinter(f"# Handabnahme nach Kaskade 1\n\nUmfasst: Kaskade 1.\n\n## Schritte\n\n{SCHRITTE}\n\n## Ergebnis\n\nantwort:\n")
    assert handabnahme.main([], git_repo, True) == 0
    text = (git_repo / BLATT).read_text(encoding="utf-8")
    assert text.count("## Schritte") == text.count("## Ergebnis") == text.count("Antwort:") == 1, text
    assert "Die Schritte passen" in capsys.readouterr().out and len(handabnahme.punkte(text)) == 2


@pytest.mark.parametrize("schritte, worte, text, satz", [
    (True, None, "", "Hinter dem Aufruf steht kein Schritt. Es ist nichts eingetragen."),
    (False, [], "", "Vorn steht der Buchstabe: A (passt), B (etwas stimmt nicht) oder C (später)."),
    (False, [], "Sieht super aus", "Vorn steht der Buchstabe"),
    (False, ["B"], "", "Zu B gehört sein Satz, was nicht stimmt."),
    (False, [], handabnahme.SATZ_BEISPIEL, "Zu B gehört sein Satz"),
])
def test_ohne_schritt_oder_buchstaben_aendert_sich_nichts(git_repo, capsys, dahinter, schritte, worte, text, satz):
    _abgeschlossen(git_repo, 1)
    dahinter(text)
    assert handabnahme.main([], git_repo, schritte, worte) == handabnahme.EXIT_AUFRUF
    aus = capsys.readouterr().out
    assert satz in aus and _bloecke(aus) and not (git_repo / BLATT).exists(), aus
    assert _git(git_repo, "status", "--porcelain") == ""


@pytest.mark.parametrize("worte, text, buchstabe, satz", [
    (["A"], "", "A", "A"),
    (["A,", "passt", "sehr", "gut"], "", "A", "A, passt sehr gut"),
    (["B"], "Die Hilfe fehlt.", "B", "B — Die Hilfe fehlt."),
    (["b"], "B — Die Hilfe fehlt.\nUnd der Rand.", "B", "B — Die Hilfe fehlt.\nUnd der Rand."),
    ([], "Antwort: C, heute nicht mehr", "C", "C, heute nicht mehr"),
])
def test_seine_antwort_wird_committet_und_sonst_nichts(git_repo, capsys, dahinter, worte, text, buchstabe, satz):
    _abgeschlossen(git_repo, 1)
    dahinter(SCHRITTE)
    assert handabnahme.main([], git_repo, True) == 0
    _schreibe(git_repo, "src/werkzeug.sh", "echo angefangen\n", anhaengen=True)
    _schreibe(git_repo, "notiz.txt", "vom Menschen\n")
    _git(git_repo, "add", "notiz.txt")
    capsys.readouterr()
    dahinter(text)
    assert handabnahme.main([], git_repo, False, worte) == 0
    aus = capsys.readouterr().out
    assert aus.startswith(f"Eingetragen in {BLATT} und committet.\nHandabnahme nach Kaskade 1: {buchstabe}, "), aus
    assert handabnahme.ergebnis(git_repo, 1) == (buchstabe, satz)
    assert _git(git_repo, "log", "-1", "--format=%s").strip() == "docs(plan): Handabnahme nach Kaskade 1"
    assert sorted(_git(git_repo, "show", "--name-only", "--format=", "HEAD").split()) == sorted([BLATT, diagramm.pfad()])
    offen = [z for z in _git(git_repo, "status", "--porcelain").splitlines() if "notizen/" not in z]
    assert offen == ["A  notiz.txt", " M src/werkzeug.sh"] or sorted(offen) == [" M src/werkzeug.sh", "A  notiz.txt"]


def test_ueberlegt_er_es_sich_anders_zaehlt_die_zweite(git_repo, capsys, dahinter):
    _abgeschlossen(git_repo, 1)
    assert handabnahme.main([], git_repo, False, ["A"]) == 0, "auch ohne das Blatt vorher"
    dahinter("Ohne dich geht es nicht.")
    assert handabnahme.main([], git_repo, False, ["B"]) == 0
    assert handabnahme.ergebnis(git_repo, 1) == ("B", "B — Ohne dich geht es nicht.")
    assert handabnahme.main([], git_repo, False, ["B", "Ohne", "dich", "geht", "es", "nicht."]) == 0
    aus = capsys.readouterr().out
    assert aus.count("und committet.") == 3 and "schlägst du ihn als A vor (Frank-Fix)" in aus, aus
    text = (git_repo / BLATT).read_text(encoding="utf-8")
    assert text.count("Antwort:") == 1 and "Antwort: A" not in text


def test_nimmt_git_den_commit_nicht_sagt_es_warum(git_repo, capsys, dahinter):
    _abgeschlossen(git_repo, 1)
    haken = git_repo / ".git" / "hooks" / "pre-commit"
    haken.parent.mkdir(exist_ok=True)
    haken.write_text("#!/bin/sh\necho 'so nicht' >&2\nexit 1\n", encoding="utf-8")
    haken.chmod(0o755)
    assert handabnahme.main([], git_repo, False, ["A"]) == 0
    assert f"Eingetragen in {BLATT}, aber nicht committet: so nicht\n" in capsys.readouterr().out
    assert handabnahme.ergebnis(git_repo, 1)[0] == "A"


def test_ohne_aenderung_am_programm_ist_nichts_einzutragen(git_repo, capsys, dahinter):
    _abgeschlossen(git_repo, 1, geaendert=False)
    assert handabnahme.main([], git_repo, False, ["A"]) == 0
    assert "nicht nötig" in capsys.readouterr().out and not (git_repo / BLATT).exists()


def test_nennt_er_die_kaskade_steht_sie_auch_im_naechsten_aufruf(git_repo, capsys, dahinter):
    _abgeschlossen(git_repo, 1)
    assert handabnahme.main(["1"], git_repo) == 0
    assert "handabnahme 1 --schritte" in capsys.readouterr().out
    assert handabnahme.main([], git_repo) == 0
    assert "handabnahme --schritte" in capsys.readouterr().out


def test_stand_sagt_es(git_repo, capsys):
    _abgeschlossen(git_repo, 1)
    assert stand.stand(git_repo) == 0
    assert "trägst du wörtlich mit werkbank.py handabnahme --antwort ein, und das Kit committet sie" in capsys.readouterr().out


# --- (4) Reste aus dem Editor -----------------------------------------------------------------------------------------

DOPPELT = (f"# Handabnahme nach Kaskade 1\n\nUmfasst: Kaskade 1.\n\n## Schritte\n\n{SCHRITTE}\n\n## Ergebnis\n\nantwort:\n\n"
           "Umfasst: Kaskade 1\n\nDer Mensch probiert aus, was gebaut ist.\n\n## Schritte\n\n## Ergebnis\n\nAntwort: {}\n")


def test_das_blatt_zweimal_in_der_datei():
    """So lag es im Feld da: Seine Antwort stand unter dem zweiten „## Ergebnis“ und zählte nicht."""
    assert handabnahme.antwort(DOPPELT.format("A — passt, alles wie beschrieben.")).startswith("A — passt")
    assert handabnahme.antwort(DOPPELT.format("")) == "", "was über der leeren Antwort steht, ist keine"
    assert handabnahme.antwort(DOPPELT.replace("\nantwort:\n", "\nantwort: B — zu hell\n").format("")) .startswith("B — zu hell")
    eingetragen = handabnahme.mit_antwort(DOPPELT.format(""), "A")
    assert handabnahme.antwort(eingetragen) == "A" and eingetragen.endswith("## Ergebnis\n\nAntwort: A\n")


@pytest.mark.parametrize("zeile, wert", [("antwort: A — passt", "A — passt"), ("**Antwort:** B — zu hell", "B — zu hell"),
                                         ("Antwort:\n\nC", "C"), ("Antwort:", ""), ("Seine Antwort: A", "")])
def test_auch_klein_und_fett(zeile, wert):
    assert handabnahme.antwort(f"# X\n\n## Schritte\n\n1. a\n\n## Ergebnis\n\n{zeile}\n") == wert


def test_ein_blatt_ohne_abschnitte_bekommt_sie():
    text = handabnahme.mit_schritten("# Handabnahme nach Kaskade 1\n", SCHRITTE)
    assert len(handabnahme.punkte(text)) == 2 and handabnahme.antwort(handabnahme.mit_antwort(text, "A")) == "A"
    assert handabnahme.antwort(handabnahme.mit_antwort("# X\n", "B — so")) == "B — so"
    assert handabnahme.antwort(handabnahme.mit_antwort("# X\n\n## Ergebnis\n\n## Danach\n\nz\n", "C")) == "C"


# --- (5) Der Text hinter einem Befehl ist keiner -----------------------------------------------------------------------

TEXT = "pytest lief grün.\nlms load modell\ngit grep -n 'a|b' -- src"
EINTRAGEN = "python3 team/werkbank/werkbank.py fakten plans/k.md --antwort 1"


@pytest.mark.parametrize("zeile, faehrt", [
    (f"{EINTRAGEN} <<'ENDE'\n{TEXT}\nENDE", False),
    (f"{EINTRAGEN} <<ENDE\n{TEXT}", False),  # ohne Ende, wie die Zeile ankommt, wenn das Modell es vergisst
    (f"$OutputEncoding = [Text.UTF8Encoding]::new(); @'\n{TEXT}\n'@ | {EINTRAGEN}", False),
    (f"cat > /tmp/probe.sh <<'EOF'\n{TEXT}\nEOF", False),
    (f"{EINTRAGEN} <<'ENDE' && python3 -m pytest -q\nEin Satz.\nENDE", True),
    (f"{EINTRAGEN} <<'ENDE'\nEin Satz.\nENDE\npytest -q", True),
    ("bash -s <<'ENDE'\npytest -q\nENDE", True),  # hier läuft der Text
    ("cat <<'ENDE' | bash\npytest -q\nENDE", True),
    ("@'\npytest -q\n'@ | pwsh -", True),
    ('grep -c x <<< "x"\npytest -q', True)])
def test_ein_wort_in_seiner_antwort_ist_kein_befehl(zeile, faehrt):
    """Sonst trüge die nächste Anfrage den Hinweis „nicht mit pytest selbst“, obwohl der Berater nur eine Antwort
    eintrug, in der das Wort steht."""
    lage = {"aufrufe": [("run_commands", json.dumps({"commands": [zeile]}))]}
    (kurz,) = consultant.befehle(lage)
    assert consultant.faehrt_pytest(kurz) is faehrt, kurz
    if not faehrt:
        assert not consultant.steuert_lm_studio(kurz) and not consultant.sucht_woertlich(kurz), kurz
        assert "werkbank.py fakten" in kurz or kurz.startswith("cat"), kurz
