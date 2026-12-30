"""Skizze H, Welle S64 (Kit-BL-552): spontane Frank-Fixes im local kit, ein Fehler ohne Kaskade behoben.

DER ANLASS (2026-12-21)
    Der Owner während Welle S63: „Info: Das lokale teamkit scheint noch keine spontanen Frankfixes zu kennen, das muss
    als nächstes Feature rein, Prio 1.“ Und: „Also das Feature einbauen meine ich“. Am Tag davor, nach der Handabnahme
    von Kaskade 2 in `Feld L`, zum Ort der Datenbank: „C, dafür musst du aber keine extra Kaskade starten.“ Es wurde
    trotzdem Kaskade 3, denn ohne Kaskade änderte im local kit niemand den Code.

WAS HIER GEPRUEFT WIRD
    (1) Die Datei <Plan-Ordner>/frankfix.md: Zeilen Aus: <Notiz> und Blöcke mit Gemeldet: davor, in ihrer Folge.
    (2) Der Fund aus einer Notiz (ihr Block, ohne Nummer) oder aus dem Block des Beraters; der Ort des Fixes ist Pflicht.
    (3) frankfix: der Fund im Beutebuch (nächste Nummer, Angreifer), Franks Auftrag mit rotem Test (frank.pruefe nimmt
        den Block), Frank; scheitert er, Axel und Frank noch einmal. Ohne roten Test kein Fund. Erledigtes verschwindet
        aus der Datei, die Notiz trägt Frank-Fix:. Ist LM Studio weg, bleibt alles stehen.
    (4) stand: zwischen zwei Kaskaden ist der Frank-Fix der nächste Lauf, mit Zeile und Satz; während einer Kaskade
        wartet er. Zwischen zwei Kaskaden nennt stand die Vermutungen ohne Prüfung; --verwerfen nimmt sie heraus.
    (5) Der Vermittler kennt die Zeile; fakten empfiehlt den Frank-Fix; Briefing des Beraters und Anleitung sagen es.
"""
import os
import subprocess
import sys
from datetime import date
from pathlib import Path

import pytest

import axel
import consultant
import fakten
import frank
import frankfix
import stand
import sweep
from test_bl487_s43_handabnahme import _antworten, _kaskade, _schritt
from test_bl536_s58_das_diagramm import _commit, _schreibe

WERKBANK = Path(__file__).resolve().parents[1]
LIGA = ('"""liga: die Liga."""\nimport argparse\n\n\ndef main(argv=None):\n    """Der Einstieg."""\n'
        '    parser = argparse.ArgumentParser(prog="liga")\n'
        '    parser.add_argument("--datenbank", help="Pfad (Vorgabe: liga.db im Projektordner)")\n'
        "    parser.parse_args(argv)\n    return 0\n")
BUCH = ("# Beutebuch\n\n## Funde\n\n### HM-7 — alt\n- **Status**: erledigt (Frank-Fix, 1234567)\n"
        "- **Reproducer-Test**: `tests/test_hm7_x.py`\n")
MENSCH = ('### Die Hilfe nennt den alten Ort\n- **Schweregrad**: klein\n- **Reproschritte**:\n'
          '  1. `python3 src/liga.py --help`\n'
          '- **Erwartung**: Zusicherung "die Hilfe nennt data/liga.db": Die Hilfe von `--datenbank` nennt data/liga.db\n'
          "- **Realität**: Sie nennt liga.db im Projektordner\n- **Ort des Fixes**: `src/liga.py`\n")
GEMELDET = "Die Hilfe nennt noch den alten Ort der Datenbank."
HARRY = ("# Vermutung Harry lokal: Punkt 1 aus plans/team-kaskade-3-daten.md\n\n"
         "Grund: kein roter Test (Code 6): HM-2: kein Test geschrieben (Code 6): Der Test sammelt nicht oder scheitert "
         "im Setup: Er muss laufen und an einer Prüfung scheitern.\n\n## Punkt\n\nliga.main: die Hilfe\n\n"
         "## Antwort\n\n### HM-2 — Falsche Vorgabe im Hilfe-Text\n- **Angreifer**: Harry (lokal)\n"
         "- **Schweregrad**: klein\n- **Status**: an Frank übergeben\n- **Stand**: 2026-12-20 — lokal\n"
         "- **Reproschritte**: 1. `python3 src/liga.py --help`\n"
         '- **Erwartung**: Zusicherung "die Hilfe nennt den Standardpfad": Die Hilfe nennt data/liga.db\n'
         "- **Realität**: Die Hilfe nennt liga.db\n- **Ort des Fixes**: `src/liga.py`\n"
         "- **Reproducer-Test**: `tests/test_hm2_liga.py`\n")


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


@pytest.fixture
def projekt(git_repo):
    _schreibe(git_repo, "src/liga.py", LIGA)
    _schreibe(git_repo, "plans/beutebuch.md", BUCH)
    _commit(git_repo, "liga")
    return git_repo


def _notiz(name="team-kaskade-3-daten-punkt-1.md", rolle="harry", text=HARRY):
    pfad = Path(os.environ["WERKBANK_NOTIZEN"]) / rolle / name  # conftest: eigene Notizen
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_text(text, encoding="utf-8")
    return pfad


def _frankfix(repo, inhalt, committen=True):
    _schreibe(repo, frankfix.pfad(), inhalt)
    if committen:
        _commit(repo, "docs(plan): Frank-Fix angelegt")


def _status_setzen(repo, hm, status, nachricht):
    buch = Path(repo) / "plans" / "beutebuch.md"
    text = buch.read_text(encoding="utf-8")
    alt = frank.fund(text, hm)["status"]
    if status == alt:  # etwa ein Lauf, der LM Studio nicht erreicht: nichts zu committen
        return
    kopf = f"### {hm} — "
    i = text.index(kopf)
    j = text.index(f"- **Status**: {alt}", i)
    buch.write_text(text[:j] + f"- **Status**: {status}" + text[j + len(f"- **Status**: {alt}"):], encoding="utf-8")
    _commit(repo, nachricht)


@pytest.fixture
def attrappen(monkeypatch):
    """auftrag_anlegen, frank und axel als Attrappen; die Antworten je Aufruf in der Folge der Listen."""
    spur = {"anlegen": [], "frank": [], "axel": [], "antworten": {"anlegen": [], "frank": [], "axel": []}}

    def auftrag_anlegen(wurzel, f, aendern, lesen):
        spur["anlegen"].append((f["hm"], aendern, lesen))
        return spur["antworten"]["anlegen"].pop(0) if spur["antworten"]["anlegen"] else (0, "")

    def frank_fake(wurzel, hm=None):
        spur["frank"].append(hm)
        status, code = (spur["antworten"]["frank"].pop(0) if spur["antworten"]["frank"]
                        else ("erledigt (Frank-Fix, abc1234)", 0))
        _status_setzen(wurzel, hm, status, f"fix(frank): {hm}")
        return code, f"{hm}: {status}"

    def axel_fake(wurzel, hm=None):
        spur["axel"].append(hm)
        status, code = spur["antworten"]["axel"].pop(0) if spur["antworten"]["axel"] else (frank.FIX_PLAN, 0)
        _status_setzen(wurzel, hm, status, f"docs(axel): {hm}")
        return code, f"AX-1: {status}"

    monkeypatch.setattr(frank, "auftrag_anlegen", auftrag_anlegen)
    monkeypatch.setattr(frank, "frank", frank_fake)
    monkeypatch.setattr(axel, "axel", axel_fake)
    return spur


# --- (1) die Datei --------------------------------------------------------------------------------------------------

def test_die_datei_nennt_die_fehler_in_ihrer_folge():
    inhalt = (f"# Frank-Fix\n\nAus: notizen/harry/a-punkt-1.md\n\nGemeldet: {GEMELDET}\n{MENSCH}\n"
              "Aus: notizen/marv/b-punkt-2.md\n")
    liste = frankfix.eintraege(inhalt)
    assert [e["art"] for e in liste] == ["notiz", "block", "notiz"]
    assert [e["notiz"] for e in liste] == ["notizen/harry/a-punkt-1.md", "", "notizen/marv/b-punkt-2.md"]
    assert liste[1]["gemeldet"] == GEMELDET and liste[1]["block"] == MENSCH.strip()
    assert liste[1]["text"] == f"Gemeldet: {GEMELDET}\n{MENSCH.strip()}"


def test_ohne_datei_oder_ohne_fehler(projekt):
    with pytest.raises(frankfix.FrankfixFalsch, match="kein Frank-Fix angelegt: plans/frankfix.md fehlt"):
        frankfix.lesen(projekt)
    _frankfix(projekt, "# Frank-Fix\n\nnichts\n")
    with pytest.raises(frankfix.FrankfixFalsch, match="nennt keinen Fehler"):
        frankfix.lesen(projekt)


# --- (2) der Fund ---------------------------------------------------------------------------------------------------

def test_der_fund_aus_der_notiz_von_harry(projekt):
    notiz = _notiz()
    block, rolle = frankfix.quelle(projekt, {"art": "notiz", "notiz": str(notiz)})
    fund, eigene = frankfix.fund_aus(block, projekt)
    assert rolle == "harry" and fund["titel"] == "Falsche Vorgabe im Hilfe-Text", fund
    assert fund["Schweregrad"] == "klein" and eigene == ["src/liga.py"]


@pytest.mark.parametrize("ort, grund", [("", "nennt keine vorhandene Datei"), ("`src/fehlt.py`", "nennt keine"),
                                        ("`tests/test_x.py`", "unter src/")])
def test_ohne_ort_des_fixes_kein_fund(projekt, ort, grund):
    _schreibe(projekt, "tests/test_x.py", "def test_x():\n    pass\n")  # es gibt sie, sie liegt nur nicht unter src
    block = MENSCH.replace("- **Ort des Fixes**: `src/liga.py`", f"- **Ort des Fixes**: {ort}")
    with pytest.raises(frankfix.FrankfixFalsch, match=grund):
        frankfix.fund_aus(block, projekt)


def test_eine_notiz_ohne_vermutung_oder_antwort(projekt):
    for text, grund in (("# Notiz\n", "keine Vermutung"), ("# Vermutung Harry lokal\n\nGrund: x\n", "## Antwort")):
        notiz = _notiz(text=text)
        with pytest.raises(frankfix.FrankfixFalsch, match=grund):
            frankfix.quelle(projekt, {"art": "notiz", "notiz": str(notiz)})


# --- (3) frankfix ---------------------------------------------------------------------------------------------------

def test_der_fehler_des_menschen_wird_ein_fund_und_frank_behebt_ihn(projekt, attrappen, capsys):
    _frankfix(projekt, f"# Frank-Fix\n\nGemeldet: {GEMELDET}\n{MENSCH}")
    assert frankfix.main([], projekt) == 0
    aus = capsys.readouterr().out
    assert "Fehler 1 (Die Hilfe nennt den alten Ort): HM-8, erledigt (Frank-Fix, abc1234)" in aus, aus
    assert attrappen["anlegen"] == [("HM-8", ["src/liga.py"], [])] and attrappen["frank"] == ["HM-8"]
    buch = (projekt / "plans" / "beutebuch.md").read_text(encoding="utf-8")
    assert "\n### HM-8 — Die Hilfe nennt den alten Ort\n- **Angreifer**: Mensch (Frank-Fix)\n" in buch, buch
    block = frank.fund(buch, "HM-8")["block"]
    assert (f"- **Stand**: {date.today().isoformat()} — Frank-Fix (werkbank.py frankfix), gemeldet vom Menschen: "
            f"„{GEMELDET}“") in block
    assert "- **Ort des Fixes**: `src/liga.py`\n" in block and "`tests/test_hm8_liga.py`" in block
    assert not (projekt / frankfix.pfad()).exists() and not _git(projekt, "ls-files", "--", frankfix.pfad())
    assert _git(projekt, "status", "--short") == ""
    log = _git(projekt, "log", "--format=%s")
    assert "docs(beute): Frank-Fix: HM-8 — Die Hilfe nennt den alten Ort" in log
    assert "docs(frank): Frank-Fix: HM-8 erledigt, keiner bleibt" in log


def test_der_block_passt_zu_frank(projekt, attrappen):
    """frank.pruefe nimmt den Block: Status, Reproducer und Datei unter src (sonst endete anlegen mit Exit 3)."""
    _frankfix(projekt, f"Gemeldet: {GEMELDET}\n{MENSCH}")
    frankfix.main([], projekt)
    f = frank.fund((projekt / "plans" / "beutebuch.md").read_text(encoding="utf-8"), "HM-8")
    assert f["reproducer"] == "tests/test_hm8_liga.py" and "src/liga.py" in f["dateien"]


def test_ohne_roten_test_kein_fund(projekt, attrappen, capsys):
    attrappen["antworten"]["anlegen"] = [(6, "HM-8: der Test schlägt ohne Fix nicht fehl oder sammelt nicht")]
    _frankfix(projekt, f"Gemeldet: {GEMELDET}\n{MENSCH}")
    assert frankfix.main([], projekt) == 6
    aus = capsys.readouterr().out
    assert ("Fehler 1 (Die Hilfe nennt den alten Ort): kein Fund: HM-8: der Test schlägt ohne Fix nicht fehl oder "
            "sammelt nicht. Ohne roten Test kommt nichts ins Beutebuch") in aus, aus
    assert (projekt / "plans" / "beutebuch.md").read_text(encoding="utf-8") == BUCH and attrappen["frank"] == []
    assert not (projekt / frankfix.pfad()).exists() and _git(projekt, "status", "--short") == ""


def test_scheitert_frank_kommen_axel_und_frank_noch_einmal(projekt, attrappen, capsys):
    attrappen["antworten"]["frank"] = [(frank.AN_AXEL, 6), ("erledigt (Frank-Fix, def5678)", 0)]
    _frankfix(projekt, f"Gemeldet: {GEMELDET}\n{MENSCH}")
    assert frankfix.main([], projekt) == 0
    assert attrappen["frank"] == ["HM-8", "HM-8"] and attrappen["axel"] == ["HM-8"]
    assert "HM-8, erledigt (Frank-Fix, def5678)" in capsys.readouterr().out


def test_bleibt_er_an_axel_haengen_endet_es_mit_6(projekt, attrappen, capsys):
    attrappen["antworten"]["frank"] = [(frank.AN_AXEL, 6)]
    attrappen["antworten"]["axel"] = [(frank.AN_MENSCH, 6)]
    _frankfix(projekt, f"Gemeldet: {GEMELDET}\n{MENSCH}")
    assert frankfix.main([], projekt) == 6
    assert attrappen["frank"] == ["HM-8"] and "HM-8, an Mensch eskaliert" in capsys.readouterr().out


def test_aus_der_notiz_und_die_notiz_traegt_es(projekt, attrappen):
    notiz = _notiz()
    _frankfix(projekt, f"# Frank-Fix\n\nAus: {notiz}\n")
    assert frankfix.offene_vermutungen(projekt) == [(str(notiz), "Falsche Vorgabe im Hilfe-Text",
                                                     "1. `python3 src/liga.py --help`")]
    assert frankfix.main([], projekt) == 0
    block = frank.fund((projekt / "plans" / "beutebuch.md").read_text(encoding="utf-8"), "HM-8")["block"]
    assert "- **Angreifer**: Harry (lokal, Frank-Fix)" in block and f"aus {notiz}" in block
    assert notiz.read_text(encoding="utf-8").endswith(
        f"\nFrank-Fix: {date.today().isoformat()} — HM-8, erledigt (Frank-Fix, abc1234)\n")
    assert frankfix.offene_vermutungen(projekt) == []


def test_ist_lm_studio_weg_bleibt_alles_stehen(projekt, attrappen, capsys):
    attrappen["antworten"]["anlegen"] = [(4, "LM Studio nicht erreichbar")]
    inhalt = f"# Frank-Fix\n\nGemeldet: {GEMELDET}\n{MENSCH}\nAus: {_notiz()}\n"
    _frankfix(projekt, inhalt)
    assert frankfix.main([], projekt) == 4
    assert (projekt / frankfix.pfad()).read_text(encoding="utf-8") == inhalt
    assert (projekt / "plans" / "beutebuch.md").read_text(encoding="utf-8") == BUCH
    assert "LM Studio" in capsys.readouterr().err


def test_zwei_fehler_nacheinander_der_erste_verschwindet_zuerst(projekt, attrappen, monkeypatch):
    notiz = _notiz()
    _frankfix(projekt, f"# Frank-Fix\n\nGemeldet: {GEMELDET}\n{MENSCH}\nAus: {notiz}\n")
    gesehen = []
    echt = frankfix.beheben

    def beheben(wurzel, hm):
        gesehen.append((hm, (Path(wurzel) / frankfix.pfad()).read_text(encoding="utf-8")))
        return echt(wurzel, hm)
    monkeypatch.setattr(frankfix, "beheben", beheben)
    assert frankfix.main([], projekt) == 0
    assert [hm for hm, _ in gesehen] == ["HM-8", "HM-9"], "andere Zusage: zwei Funde"
    assert gesehen[1][1] == f"# Frank-Fix\n\nAus: {notiz}\n"
    assert not (projekt / frankfix.pfad()).exists()


def test_ein_offener_fund_nach_einem_abbruch_gilt(projekt, attrappen):
    """Steht derselbe Fund schon offen im Beutebuch (gleiche Zusage, gleicher Ort), etwa weil ein Lauf nach dem
    Anlegen abbrach, behebt Frank diesen, statt einen zweiten anzulegen."""
    fund, eigene = frankfix.fund_aus(MENSCH, projekt)
    block = sweep.block("HM-8", "mensch", fund, eigene, "tests/test_hm8_liga.py", "Frank-Fix",
                        angreifer="Mensch (Frank-Fix)")
    _schreibe(projekt, "plans/beutebuch.md", BUCH + "\n" + block)
    _commit(projekt, "docs(beute): Frank-Fix: HM-8")
    _frankfix(projekt, f"Gemeldet: {GEMELDET}\n{MENSCH}")
    assert frankfix.main([], projekt) == 0
    assert attrappen["anlegen"] == [] and attrappen["frank"] == ["HM-8"]


@pytest.mark.parametrize("werte, code", [(["x"], 2), (["--verwerfen"], 2), ([], 2)])
def test_falsch_aufgerufen(projekt, werte, code):
    assert frankfix.main(werte, projekt) == code


def test_baum_nicht_sauber(projekt, attrappen, capsys):
    _frankfix(projekt, f"Gemeldet: {GEMELDET}\n{MENSCH}", committen=False)
    assert frankfix.main([], projekt) == 3
    assert "Baum nicht sauber: erst committen, auch plans/frankfix.md" in capsys.readouterr().err


def test_das_verb_der_werkbank(projekt):
    r = subprocess.run([sys.executable, str(WERKBANK / "werkbank.py"), "frankfix"], cwd=projekt, capture_output=True,
                       text=True, encoding="utf-8", timeout=60)
    assert r.returncode == 2 and "kein Frank-Fix angelegt: plans/frankfix.md fehlt" in r.stderr, r.stderr
    hilfe = subprocess.run([sys.executable, str(WERKBANK / "werkbank.py"), "--hilfe"], capture_output=True, text=True,
                           encoding="utf-8", timeout=60).stdout
    assert "frankfix [--verwerfen <notiz oder HM-n>]" in hilfe


# --- (4) stand ------------------------------------------------------------------------------------------------------

def _abgeschlossen(repo):
    _kaskade(repo, 1)
    _antworten(repo, 1, "A")


def _stand(repo, capsys):
    assert stand.stand(repo) == 0
    return capsys.readouterr().out


def test_zwischen_zwei_kaskaden_ist_der_frank_fix_der_naechste_lauf(git_repo, capsys):
    _abgeschlossen(git_repo)
    _frankfix(git_repo, f"Gemeldet: {GEMELDET}\n{MENSCH}")
    aus = _stand(git_repo, capsys)
    assert _schritt(aus).startswith("Frank-Fix (Kit-BL-552): Frank behebt, was in plans/frankfix.md steht, ohne "
                                    "Kaskade."), aus
    befehl = ('Remove-Item Env:OPENROUTER_API_KEY -ErrorAction SilentlyContinue; python team/werkbank/werkbank.py '
              'frankfix; "Exit $LASTEXITCODE"' if os.name == "nt" else
              'env -u OPENROUTER_API_KEY python3 team/werkbank/werkbank.py frankfix; echo "Exit $?"')
    assert aus.rstrip().endswith(f"Befehl für den Menschen, wörtlich: {befehl}"), aus[-300:]
    assert stand.WAS_JETZT + "Frank-Fix ohne Kaskade, ein Fehler: Je Fehler schreibt das Modell" in aus
    assert stand.SELBST_FRANKFIX in aus and stand.SELBST not in aus  # seit Welle S65 (Kit-BL-554)


def test_nicht_committet_erst_committen(git_repo, capsys):
    _abgeschlossen(git_repo)
    _frankfix(git_repo, f"Gemeldet: {GEMELDET}\n{MENSCH}", committen=False)
    aus = _stand(git_repo, capsys)
    assert _schritt(aus).startswith("Frank-Fix (Kit-BL-552): plans/frankfix.md committen"), aus
    assert "Befehl für den Menschen" not in aus


def test_waehrend_einer_kaskade_wartet_er(git_repo, capsys):
    _abgeschlossen(git_repo)
    _frankfix(git_repo, f"Gemeldet: {GEMELDET}\n{MENSCH}")
    _kaskade(git_repo, 2, name="mehr", gebucht=False)  # gebaut, Fragen und Doc da, die Kosten noch nicht gebucht
    aus = _stand(git_repo, capsys)
    assert ("Frank-Fix angelegt (plans/frankfix.md): Er kommt dran, wenn diese Kaskade abgeschlossen ist oder die "
            "nächste noch keinen Plan hat (Kit-BL-552).") in aus, aus
    assert "werkbank.py frankfix" not in aus.split("Nächster Schritt laut Briefing: ", 1)[1]


def test_zwischen_zwei_kaskaden_nennt_stand_die_vermutungen_ohne_pruefung(git_repo, capsys):
    _abgeschlossen(git_repo)
    notiz = _notiz()
    aus = _stand(git_repo, capsys)
    assert "Vermutungen ohne Prüfung, ihr Test lief nie (Kit-BL-551, Kit-BL-552):" in aus, aus
    assert f"- {notiz}: Falsche Vorgabe im Hilfe-Text; Reproschritte: 1. `python3 src/liga.py --help`" in aus
    assert ("Vorher die Vermutungen ohne Prüfung (oben), eine nach der anderen: Ihre Reproschritte probierst du aus, "
            "wenn sie nichts im Projekt ändern") in _schritt(aus)
    assert frankfix.main(["--verwerfen", str(notiz)], git_repo) == 0
    assert "nicht weiter verfolgt" in capsys.readouterr().out
    assert "Vermutungen ohne Prüfung" not in _stand(git_repo, capsys)
    assert f"\nVerworfen: {date.today().isoformat()} — Entscheid des Menschen: nicht weiter verfolgen\n" in (
        notiz.read_text(encoding="utf-8"))


def test_eine_vermutung_mit_gruenem_test_oder_als_doppel_nennt_stand_nicht(git_repo):
    gruen = HARRY.replace("Der Test sammelt nicht oder scheitert im Setup", "Der Test schlägt ohne Fix nicht fehl "
                          "(Code 0)")
    _notiz("a-punkt-1.md", text=gruen)
    _notiz("b-punkt-1.md", text=HARRY.replace("Grund: kein roter Test", "Grund: Doppel von HM-3: kein roter Test"))
    assert frankfix.offene_vermutungen(git_repo) == []


# --- (5) Vermittler, fakten, Briefing, Anleitung ---------------------------------------------------------------------

def test_der_vermittler_kennt_die_zeile():
    zeile = frankfix.zeile("bash")
    assert consultant.art_der_zeile(zeile, "plans/team-kaskade-1-x.md") == "frankfix"
    assert stand.art_der_zeile(zeile, "plans/team-kaskade-1-x.md") == "frankfix"
    assert consultant.bewertung("frankfix", 0)[0] and not consultant.bewertung("frankfix", 6)[0]
    assert "Frank-Fix" in consultant.bewertung("frankfix", 6)[1]


def test_fakten_empfiehlt_den_frank_fix():
    # seit Welle S101 (Kit-BL-710) heißt C überall dasselbe, in fakten, stand und im Briefing
    assert ("als A empfohlen: Frank behebt sie gleich, ohne Kaskade (Frank-Fix, Kit-BL-552); B: die nächste Kaskade "
            "behebt sie; C: nicht weiter verfolgen") in fakten.UNGEPRUEFT_FRAGE


def test_das_briefing_des_beraters_sagt_es():
    text = (WERKBANK.parents[1] / "bootstrap" / "consultant.md")
    if not text.is_file():
        pytest.skip("Die Vorlage des Briefings liegt nur im Kit.")
    text = " ".join(text.read_text(encoding="utf-8").split())
    for satz in ("## Frank-Fix: ein Fehler ohne Kaskade",
                 "A — Frank behebt es gleich (Frank-Fix); B — die nächste Kaskade behebt es; C — nicht weiter "
                 "verfolgen.",
                 "- **Ort des Fixes**: `{{PRODUKTIVCODE}}<datei>`"):
        assert satz in text, satz


def test_die_anleitung_sagt_es_mit_beispielen():
    howto = WERKBANK.parents[1] / "doku" / "howto-lokal-mit-cline.md"
    if not howto.is_file():
        pytest.skip("Die Anleitung liegt nur im Kit.")
    text = " ".join(howto.read_text(encoding="utf-8").replace("\n> ", "\n").split())
    for satz in ("### Ein Frank-Fix: einen Fehler beheben, ohne Kaskade",
                 ("**A** — Frank behebt es gleich (Frank-Fix); **B** — die nächste Kaskade behebt es; **C** — nicht "
                  "weiter verfolgen."),
                 "Auf A schreibt er den Fehler in `plans/frankfix.md`",
                 "Fehler 1 (Die Hilfe nennt den alten Ort der Datenbank): HM-4, erledigt",
                 "Mehrere Fehler auf einmal gehen auch",
                 "Sagst du „nicht weiter verfolgen“, merkt sich das Kit das und fragt nicht wieder."):
        assert satz in text, satz
