"""Welle S42 (Kit-BL-482 bis Kit-BL-486): Was der Abschluss von Kaskade 7 in `Feld K` zeigte. Der Owner nach dem
Lauf: „K7 ist laut Berater abgeschlossen, bitte analysieren und wie vorher bereits unaufgefordert handeln.“

(1) BL-482: Der Berater startete den zweiten Abschluss selbst, statt ihn mit werkbank.py fahren zu fahren (Exit 42);
    die belegte Sperre sagte ihm nur, er solle sich mit Strg+C beenden. Sie nennt ihm jetzt fahren.
(2) BL-483: Die Kaskade behob einen eskalierten Fund. stand bewies es, fakten nicht, und beide ließen ihn gegen die
    Entscheide lesen: Im Doc steht, er widerspreche dem Entscheid, der ihn beheben ließ.
(3) BL-484: Ein Fund stand auf „ueberholt“, ohne Umlaut, außerhalb der Status-Kette; stand nannte ihn seither in
    jedem Lauf als offen.
(4) BL-485: Am Ende gab der Berater dem Menschen einen Befehl zum Abtippen und zwei Fragen ohne Empfehlung, eine davon
    zu einer falschen Vermutung, die er ins Beutebuch hätte schreiben sollen, was er nicht darf.
(5) BL-486: Der Auftrag verlangte einen Test des Ablaufs, die Suite hat keinen. Franks Test zum Fund prüft genau ihn,
    lag aber nur im Plan-Ordner: doppel --setzen nimmt ihn jetzt in den Testordner, wenn die Suite mit ihm grün bleibt
    und er nichts im Projektordner anlegt.
"""
import os
import subprocess
import sys
from pathlib import Path

import pytest

import abschluss
import fakten
import frank
import lmsteuerung
import stand
import test_bl438_bl439_s22_abschluss as s22
import test_bl442_bl443_s24_proper_guidance as s24
import werkbank

SPUR = ("from pathlib import Path\n\nfrom probe import wert\n\n\ndef test_wert_ist_eins():\n"
        "    Path('spur.txt').write_text('x', encoding='utf-8')\n    assert wert() == 1\n")


# --- BL-482: die belegte Sperre nennt dem Berater fahren -------------------------------------------------------------

def test_die_belegte_sperre_nennt_dem_berater_fahren(monkeypatch):
    monkeypatch.setattr(lmsteuerung, "berater_laeuft", lambda port=None: True)
    text = lmsteuerung.belegt("s.lock")
    assert text.startswith("ein anderer Werkbank-Lauf nutzt LM Studio (Sperre s.lock); danach erneut starten. Der "
                           "Berater läuft und hält die Sperre: Beende ihn mit Strg+C in seinem Terminal"), text
    assert text.endswith("dann starte den Berater neu. Bist du der Berater: Starte den Lauf nicht selbst; werkbank.py "
                         "fahren fährt die Zeile von stand, auf die Freigabe des Menschen (Kit-BL-482)"), text


# --- BL-483: ein bewiesen behobener Fund ----------------------------------------------------------------------------

def test_stand_fragt_nach_dem_behobenen_fund_statt_die_entscheide_lesen_zu_lassen(git_repo, monkeypatch, capsys):
    ids = s24._projekt(git_repo)
    s24._kaskaden(git_repo, "**Plan:** Kaskade 2 — Neu\n**Auftrag:** Ein leerer Wert endet mit Exit 1.\n")
    s24._schreibe(git_repo, "plans/ermittlungsakten/AX-1.md", "# AX-1 — wert (Bezug: HM-3)\n\nUrsache: Code. Alt.\n")
    s24._commit(git_repo, "docs(akte): AX-1 zu HM-3")
    monkeypatch.setattr(stand, "letzter_eintrag", lambda: None)
    assert stand.stand(git_repo) == 0
    aus = capsys.readouterr().out
    zeile = next(z for z in aus.split("\n") if z.startswith("Offen im Beutebuch: HM-3 "))
    assert zeile.endswith(
        "Vorschlag: werkbank.py doppel HM-3 --setzen (setzt ihn auf überholt). Frag den Menschen, als A empfohlen: "
        f"HM-3 auf „überholt (Doppel von HM-2, Fix {ids['fix']})“ setzen; auf sein Ja fährst du werkbank.py doppel "
        "HM-3 --setzen selbst, er tippt nichts. Der Fund ist behoben: Gegen die Entscheide liest du ihn nicht "
        "(Kit-BL-483)."), zeile
    assert "Akte AX-1" not in aus and "Kit-BL-471" not in aus, "die Akte und die Entscheide gelten ihm nicht mehr"


def test_fakten_nennt_den_beweis_fuer_einen_fund_einer_frueheren_kaskade(git_repo, monkeypatch, capsys):
    """Der Fall aus dem Feld: Der Fund ist in einer früheren Kaskade an den Menschen gegangen, diese hat ihn behoben."""
    s22._projekt(git_repo)
    monkeypatch.setattr(abschluss, "funde", lambda wurzel, plan: [])
    aus = s22._fakten(git_repo, capsys, "3")
    assert "- Vom Kit bewiesen (es gilt vor dem Closeout oben): HM-3 ist behoben: Franks Test ist rot beim Auftrag (" \
           in aus, aus[-2500:]
    assert "der Fix ist ein Commit dieser Kaskade: eingelöst (Kit-BL-483).\n" in aus, aus[-2500:]
    aus = s22._fakten(git_repo, capsys, "5")
    assert "- Fund HM-3: an Mensch eskaliert, vom Kit bewiesen behoben: Franks Test ist rot beim Auftrag (" in aus, \
        aus[-2500:]
    assert "Frag den Menschen, als A empfohlen: HM-3 auf „überholt (Doppel von HM-2, Fix " in aus, aus[-2500:]
    assert s22._git(git_repo, "status", "--porcelain", "--untracked-files=all") == "", "fakten liest nur"


def test_ein_fund_dieser_kaskade_steht_nicht_doppelt_da(git_repo, capsys):
    s22._projekt(git_repo)
    aus = s22._fakten(git_repo, capsys, "5")
    assert aus.count("Fund HM-3:") == 1, aus[-2500:]
    assert "Vom Kit bewiesen" not in s22._fakten(git_repo, capsys, "3")


# --- BL-484: ueberholt ohne Umlaut ------------------------------------------------------------------------------------

def _buch(repo, status):
    s24._schreibe(repo, "plans/beutebuch.md", "# Beutebuch\n\n## Funde\n\n### HM-8 — Dritte Abfrage\n"
                                              f"- **Status**: {status}\n- **Erwartung**: x\n"
                                              "- **Reproducer-Test**: `tests/test_hm8.py`\n")
    return repo / "plans" / "beutebuch.md"


def _werkzeug(buch, *args):
    return subprocess.run([sys.executable, str(frank.WERKZEUG), "--pfad", str(buch), *args], capture_output=True,
                          text=True, encoding="utf-8", errors="replace")


def test_set_schreibt_die_schreibweise_der_kette(git_repo):
    buch = _buch(git_repo, "an Mensch eskaliert")
    r = _werkzeug(buch, "set", "HM-8", "ueberholt (Entscheid 3: A)")
    assert r.returncode == 0, r.stderr
    assert "- **Status**: überholt (Entscheid 3: A)\n" in buch.read_text(encoding="utf-8")
    r = _werkzeug(buch, "set", "HM-8", "an Frank uebergeben")
    assert "- **Status**: an Frank übergeben\n" in buch.read_text(encoding="utf-8"), r.stderr
    r = _werkzeug(buch, "set", "HM-8", "ueberholt-ish")
    assert "- **Status**: ueberholt-ish\n" in buch.read_text(encoding="utf-8"), "ein fremder Wert bleibt, wie er ist"


def test_was_schon_ohne_umlaut_dasteht_zaehlt_als_ueberholt(git_repo):
    buch = _buch(git_repo, "ueberholt")
    assert stand.offene_funde(git_repo) == []
    assert _werkzeug(buch, "first", "überholt").stdout.strip() == "HM-8"
    assert "kein Wert der Status-Kette" not in _werkzeug(buch, "lint", "HM-8").stdout
    assert "ueberholt".startswith(fakten.ENDGUELTIG)


# --- BL-485: vorlegen statt abtippen ----------------------------------------------------------------------------------

def test_schritt_4_laesst_vorlegen_statt_abtippen():
    for gebucht in (False, True):
        schritt = stand.naechster_schritt("plans/team-kaskade-7-x.md", {"doc": True}, 1, 1, [], False, 7,
                                          domaene="produkt", gebucht=gebucht)
        # Welle S53 (Kit-BL-521): eine Frage je Nachricht statt „je Punkt eine Frage mit A, B, C“; abtippen bleibt aus
        assert schritt.endswith(" Bevor die nächste beginnt, legst du dem Menschen vor, was Antwort 5 offen lässt, "
                                "eine Frage je Nachricht, nur mit den Buchstaben, die es gibt, deine Empfehlung als A; "
                                "sind es mehrere Punkte, fragst du zuerst: A — alle wie empfohlen, B — einzeln "
                                "(Kit-BL-521). Nach der Frage wartest du auf seine Antwort; einen Befehl, den du "
                                "darfst, fährst du danach selbst, abtippen lässt du ihn keinen (Kit-BL-485)."), schritt


def test_eine_vermutung_kommt_mit_empfehlung(git_repo, capsys):
    """Seit Welle S63 (Kit-BL-551) hängt die Empfehlung davon ab, ob ihr Test lief: Diese kam nicht am Gegenleser
    vorbei (fehlt: x), ist also ungeprüft und wird nicht mehr als „nicht weiter verfolgen“ empfohlen, ohne dass der
    Berater ihre Reproschritte ausprobiert. Den Fall mit grünem Test prüft test_bl549_bl551_s63."""
    s22._projekt(git_repo)
    stamm = Path(s22.PLAN).stem
    notiz = Path(os.environ["WERKBANK_NOTIZEN"]) / "marv" / f"{stamm}-punkt-2.md"  # conftest: eigene Notizen
    notiz.parent.mkdir(parents=True, exist_ok=True)
    notiz.write_text("# Vermutung Marv lokal: Punkt 2\n\nGrund: kein roter Test (Code 6): fehlt: x\n\n## Antwort\n\n"
                     "### HM-14 — Leerzeichen umgehen den Fallback\n- **Status**: an Frank übergeben\n",
                     encoding="utf-8")
    aus = s22._fakten(git_repo, capsys, "5")
    zeile = next(z for z in aus.split("\n") if z.startswith(f"- marv/{stamm}-punkt-2.md: "))
    assert zeile.endswith(f"nicht im Beutebuch. {fakten.UNGEPRUEFT_FRAGE}"), zeile
    assert zeile.endswith("Ins Beutebuch schreibst du sie nie (Kit-BL-551)"), zeile


# --- BL-486: Franks Test als Regressionstest --------------------------------------------------------------------------

def test_doppel_setzen_nimmt_franks_test_in_den_testordner(git_repo, monkeypatch, capsys):
    ids = s24._projekt(git_repo)
    monkeypatch.chdir(git_repo)
    assert werkbank.main(["doppel", "HM-3", "--setzen"]) == 0
    aus = capsys.readouterr().out
    assert (f"HM-3: Franks Test {s24.REPRO} ist jetzt Regressionstest, im selben Commit; die Suite prüft damit, was "
            "der Fund zusagt.") in aus, aus
    assert (git_repo / s24.REPRO).read_text(encoding="utf-8") == s24.TEST
    assert s24._git(git_repo, "log", "-1", "--format=%s") == (f"docs(beute): HM-3 überholt, Doppel von HM-2, Fix "
                                                              f"{ids['fix']}\n"), "der Betreff bleibt"
    dateien = s24._git(git_repo, "diff-tree", "--no-commit-id", "--name-only", "-r", "HEAD").split()
    assert sorted(dateien) == ["plans/beutebuch.md", s24.REPRO], dateien
    assert s24._git(git_repo, "status", "--porcelain", "--untracked-files=all") == ""


def test_ein_test_der_ins_projekt_schreibt_bleibt_im_plan_ordner(git_repo, monkeypatch, capsys):
    s24._projekt(git_repo, test=SPUR)
    monkeypatch.chdir(git_repo)
    assert werkbank.main(["doppel", "HM-3", "--setzen"]) == 0
    aus = capsys.readouterr().out
    assert "HM-3: Franks Test bleibt im Plan-Ordner: er legt im Projektordner an: spur.txt.\n" in aus, aus
    assert not (git_repo / s24.REPRO).exists()
    assert s24._git(git_repo, "diff-tree", "--no-commit-id", "--name-only", "-r", "HEAD").split() == \
        ["plans/beutebuch.md"]
    assert s24._git(git_repo, "status", "--porcelain", "--untracked-files=all") == ""


# --- das Briefing ---------------------------------------------------------------------------------------------------

def test_das_briefing_sagt_es():
    briefing = Path(__file__).resolve().parents[3] / "bootstrap" / "consultant.md"
    if not briefing.is_file():
        pytest.skip("Briefing liegt hier nicht (Installation des Projekts)")
    text = " ".join(briefing.read_text(encoding="utf-8").split())
    assert ("Nennen die Belege ihn als behoben (vom Kit bewiesen), gilt das nicht: Du schlägst als A vor, was sie "
            "sagen.") in text
    # Welle S53 (Kit-BL-521): eine Frage je Nachricht statt „je Punkt eine Frage mit A, B, C“
    assert ("Am Ende legst du ihm vor, was Antwort 5 offen lässt, eine Frage je Nachricht wie jede Entscheidung: Sind "
            "es mehrere Punkte, zuerst A — alle wie empfohlen, B — einzeln (Kit-BL-521). Einen Befehl, den du darfst "
            "(etwa einen Status setzen), fährst du nach seiner Antwort selbst; abtippen lässt du ihn keinen.") in text
