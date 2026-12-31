"""Skizze H, Welle S115 (Kit-BL-741): Was der Berater beim ersten Abschluss in PowerShell ausprobierte.

DER ANLASS (2026-12-29)
    In der ersten Kaskade in PowerShell sollte der Berater für Antwort 5 eine Vermutung selbst ausprobieren: eine
    Funktion mit einem Wert aufrufen. Er schrieb pwsh -Command "…; $r = naechster …; $r | Format-List" und bekam die
    Meldung zu einem halben Satz: In "…" setzt sein Terminal $r selbst ein, und dort ist es leer. Erst der fünfte
    Anlauf ging.
    Danach ersetzte er in der Fragen-Datei seine Antwort samt ihrer Überschrift „## 5. …“. fakten nannte Antwort 5
    weiter offen, als wäre sie leer, und zeigte ihm die Stelle „unter „## 5. “. Bei der Handabnahme sollte der
    Mensch das Diagramm mit codium öffnen; auf der Maschine gibt es nur VS Code.

WAS HIER GEPRUEFT WIRD
    (1) Wo der Berater eine Vermutung ausprobieren soll, steht in PowerShell, wie er eine Funktion aufruft: in Antwort 5,
        zwischen zwei Kaskaden, vor einem Auftrag auf eine Vermutung und beim Fund, dessen Test nicht passt. In jeder
        anderen Sprache steht dort nichts dazu.
    (2) So, wie es dasteht, kommt ein $ in PowerShell an; in "…" nicht.
    (3) Fehlt eine Überschrift der Fragen-Datei, setzt fakten sie wieder ein und sagt es (seit Welle S121; bis dahin
        nannte es dem Berater die Stelle für den Editor).
    (4) Das Kit nennt den Editor, den es gibt: code, wenn nur VS Code da ist, sonst codium.
"""
import os
import re
import shutil
import subprocess

import pytest

import abschluss
import fakten
import frankfix
import handabnahme
import kitpfade
import stand
import test_bl438_bl439_s22_abschluss as s22
from test_bl488_bl490_s44_was_kaskade_8_zeigte import AUFTRAG
from test_bl549_bl551_s63_was_kaskade_3_zeigte import NICHT_GESAMMELT, _vermutung
from test_bl552_s64_spontane_frank_fixes import _abgeschlossen, _notiz, _schritt, _stand
from test_kit_s5c_architekt import PLAN

PWSH = pytest.mark.skipif(shutil.which("pwsh") is None, reason="pwsh fehlt")
WINDOWS = os.name == "nt"
ALTER = ("function Get-Alter {\n    param([datetime]$Geboren, [datetime]$Heute)\n    $Heute.Year - $Geboren.Year\n}\n")


def _powershell(wurzel):
    (wurzel / "werkbank.toml").write_text('[techstack]\nstack = "pwsh"\n', encoding="utf-8")
    return wurzel


# --- (1) Der Satz und wo er steht -------------------------------------------------------------------------------------

@pytest.mark.parametrize("stack", ["python", "bash", "js", "php", "flutter"])
def test_nur_in_powershell(tmp_path, stack):
    (tmp_path / "werkbank.toml").write_text(f'[techstack]\nstack = "{stack}"\n', encoding="utf-8")
    assert handabnahme.probieren(tmp_path) == ""


def test_antwort_5_sagt_wie_er_die_funktion_aufruft(git_repo, capsys):
    aus, vorn = _vermutung(_powershell(git_repo), capsys, NICHT_GESAMMELT, "5")
    zeile = next(z for z in aus.split("\n") if z.startswith(vorn))
    satz = handabnahme.probieren(git_repo)
    assert "pwsh -NoProfile -Command " in satz and zeile.endswith(fakten.UNGEPRUEFT_FRAGE + satz), zeile


def test_zwischen_zwei_kaskaden_und_beim_auftrag(git_repo, capsys):
    _abgeschlossen(git_repo)
    _notiz()
    satz = handabnahme.probieren(_powershell(git_repo))
    assert satz and _schritt(_stand(git_repo, capsys)).count(satz.strip()) == 1
    assert stand.vermutung_satz([("", "")], AUFTRAG, satz).endswith("(Kit-BL-489)." + satz)


def test_beim_fund_dessen_test_nicht_passt(tmp_path, monkeypatch):
    monkeypatch.setattr(frankfix.doppel, "beweis", lambda wurzel, hm: None)
    assert frankfix.weg_reproducer(_powershell(tmp_path), "HM-3").endswith(
        "B — die nächste Kaskade." + handabnahme.probieren(tmp_path))


# --- (2) So kommt es an -----------------------------------------------------------------------------------------------

def _im_terminal(wurzel, zeile):
    """Die Zeile so, wie das Terminal des Beraters sie liest: unter Windows PowerShell, sonst Bash."""
    ruf = ["pwsh", "-NoProfile", "-Command", zeile] if WINDOWS else ["bash", "-c", zeile]
    r = subprocess.run(ruf, cwd=wurzel, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
    return r.returncode, r.stdout.strip()


@PWSH
def test_was_dasteht_laeuft(tmp_path):
    (_powershell(tmp_path) / "src" / "logik").mkdir(parents=True)
    (tmp_path / "src" / "logik" / "alter.ps1").write_text(ALTER, encoding="utf-8")
    zeile = re.search(r"pwsh -NoProfile -Command .*(?= \(Kit-BL-741\))", handabnahme.probieren(tmp_path)).group(0)
    q = "'" if WINDOWS else '"'
    tut = f"$r = Get-Alter -Geboren ([datetime]{q}2000-02-29{q}) -Heute ([datetime]{q}2025-06-01{q}); $r + 1"
    zeile = zeile.replace("<datei>", "alter").replace("<Funktion> -<Parameter> <Wert>", tut)
    assert "<" not in zeile and _im_terminal(tmp_path, zeile) == (0, "26"), zeile
    in_anfuehrungszeichen = 'pwsh -NoProfile -Command ". ./src/logik/alter.ps1; $r = 25; $r + 1"'
    assert _im_terminal(tmp_path, in_anfuehrungszeichen)[1] != "26"  # so scheiterte er


# --- (3) Die verlorene Überschrift ------------------------------------------------------------------------------------

ANTWORT = "- **Marvs Vermutung** (`marv/punkt-2.md`): zeigt sich nicht. **Frage an den Menschen:**\n  - **A** — nichts tun."


def _fragen(antworten, ohne=()):
    """Die Fragen-Datei mit diesen Antworten (Nummer: Text); die Überschriften in ohne fehlen."""
    teile = re.split(r"(?=^## \d\. )", abschluss.fragen(10, "Probe", lokal=True), flags=re.M)
    aus = [teile[0]]
    for k, teil in enumerate(teile[1:], 1):
        teil = teil.replace("Antwort:\n", f"Antwort:\n{antworten[k]}\n" if k in antworten else "Antwort:\n", 1)
        aus.append(teil.split("\n", 2)[2] if k in ohne else teil)
    return "".join(aus)


ALLE = {1: "Erfüllt.", 2: "Ja.", 3: "Keine.", 4: "Keine Auslieferung.", 5: ANTWORT}


def test_mit_jeder_ueberschrift_bleibt_die_datei(git_repo, capsys):
    text = _fragen(ALLE)
    assert abschluss.mit_ueberschriften(text) == (text, []) and abschluss.antworten(text)[5] == ANTWORT


def test_die_verlorene_ueberschrift_setzt_das_kit_wieder_ein(git_repo, capsys):
    """Bis Welle S121 (Kit-BL-774) nannte fakten dem Berater die Stelle für den Editor."""
    s22._projekt(git_repo)
    text = _fragen(ALLE, ohne=(5,))
    assert 5 not in abschluss.antworten(text)
    (git_repo / s22.FRAGEN).write_text(text, encoding="utf-8", newline="\n")
    assert fakten.main([PLAN], git_repo) == 0
    aus = capsys.readouterr().out
    assert ("fehlte „## 5. Offene operative Schritte“; ohne sie zählt die Antwort darunter nicht. Das Kit hat es eben "
            "wieder eingesetzt (Kit-BL-741).") in aus and "alle Antworten stehen" in aus, aus
    assert abschluss.antworten((git_repo / s22.FRAGEN).read_text(encoding="utf-8")) == ALLE


def test_mehrere_verlorene_auch_nebeneinander():
    for ohne in ((1,), (2,), (3, 4), (2, 3, 4, 5), (1, 2, 3, 4, 5)):
        neu, wieder_da = abschluss.mit_ueberschriften(_fragen(ALLE, ohne=ohne))
        assert abschluss.antworten(neu) == ALLE and len(wieder_da) == len(ohne), (ohne, neu)


@pytest.mark.parametrize("text", [
    pytest.param(_fragen(ALLE, ohne=(5,)).replace("Antwort:\n" + ANTWORT, ANTWORT), id="auch die Zeile Antwort fehlt"),
    pytest.param(_fragen(ALLE).split("## 5. ")[0], id="der ganze Abschnitt fehlt"),
])
def test_ohne_die_zeile_antwort_ist_die_frage_wieder_offen(text):
    neu, wieder_da = abschluss.mit_ueberschriften(text)
    assert wieder_da == ["## 5. Offene operative Schritte"] and abschluss.antworten(neu)[5] == ""


def test_eine_leere_antwort_unter_ihrer_ueberschrift_bringt_die_belege(git_repo, capsys):
    s22._projekt(git_repo)
    (git_repo / s22.FRAGEN).write_text(_fragen({k: v for k, v in ALLE.items() if k != 5}), encoding="utf-8", newline="\n")
    assert fakten.main([PLAN], git_repo) == 0
    aus = capsys.readouterr().out
    assert "Belege für Antwort 5 (Offene operative Schritte)." in aus and "fehlt in der Datei" not in aus, aus


# --- (4) Der Editor ---------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("da, name", [((), "codium"), (("codium",), "codium"), (("code",), "code"),
                                      (("code", "codium"), "codium")])
def test_der_editor_den_es_gibt(monkeypatch, da, name):
    monkeypatch.setattr(kitpfade.shutil, "which", lambda ruf: ruf if ruf in da else None)
    assert kitpfade.editor() == name
