"""Skizze H, Welle S98 (Kit-BL-697): Was die Durchsicht von Bau, Frank-Fix und Axel fand.

DER ANLASS (2026-12-28)
    Für die Überarbeitung des ganzen Kits (Kit-BL-687) las das Kit seinen eigenen Weg vom Plan bis zum Abschluss durch.
    (1) Ein Fehler, den ein Test außerhalb der Stufe zeigt, fiel erst vor der nächsten Stufe auf, als „Bestand rot“,
        und der ganze Lauf hielt an. Jetzt läuft die volle Suite gleich nach der grünen Abnahme; das Modell bekommt den
        Grund und repariert es, und vor der nächsten Stufe entfällt der Lauf.
    (2) War LM Studio mitten in einem Frank-Fix nicht zu erreichen, galten alle übrigen Fehler als behandelt und
        standen nicht mehr in frankfix.md.
    (3) Ein Fall, der für Axel zu groß war, und eine Akte nicht in Form hielten den ganzen Lauf an, statt dass der
        Mensch entscheidet und der Abschluss kommt.
    (4) Was ein Test im Hintergrund startete, lief nach dem Ende des Testlaufs weiter.
"""
import json
import os
import subprocess
import sys
import time

import pytest

import axel
import bau
import bauauftrag
import bausteine
import frank
import frankfix
import lmsteuerung
import sweep
from attrappe_server import Attrappe
from test_bau import FIX, PLAN, _commit, _git, _schreibe, antwort_strom, projekt, umg  # noqa: F401
from test_bl25_axel_fall import AKTE, _erg, _protokoll, _Sitzung
from test_bl25_axel_fall import _status as _axel_status
from test_bl25_axel_fall import projekt as axel_projekt  # noqa: F401
from test_bl552_s64_spontane_frank_fixes import (GEMELDET, MENSCH, _frankfix, _notiz, attrappen)  # noqa: F401
from test_bl552_s64_spontane_frank_fixes import projekt as liga  # noqa: F401

# Ein Test, der src/rechner.py prüft, ohne sie zu laden: Die Tests der geänderten Dateien kennen ihn nicht
FERN = ("from pathlib import Path\n\n\ndef test_nichts_offen():\n"
        "    for p in (Path(__file__).resolve().parents[1] / 'src').glob('*.py'):\n"
        "        assert 'OFFEN' not in p.read_text(encoding='utf-8'), 'im Code steht OFFEN'\n")
MIT_BRUCH = FIX.replace("    return a + b\n", "    return a + b  # OFFEN\n")


# --- (1) die volle Suite nach der grünen Abnahme --------------------------------------------------------------------

def test_bricht_eine_stufe_einen_anderen_test_repariert_das_modell_es(umg, monkeypatch):
    repo = umg.repo
    _schreibe(repo, "tests/test_fern.py", FERN)
    _commit(repo, "ein Test, der die Datei nicht lädt")
    with Attrappe("drehbuch", drehbuch=[antwort_strom(MIT_BRUCH), antwort_strom(FIX)]) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 0, r.stderr
    assert "Versuch 1: Abnahme grün, aber andere Tests des Projekts sind jetzt rot (Code 1)" in r.stderr
    zweite = a.anfragen[1]["koerper"]["messages"][-1]["content"]
    zweite = zweite if isinstance(zweite, str) else json.dumps(zweite, ensure_ascii=False)
    assert "tests/test_fern.py::test_nichts_offen" in zweite and "im Code steht OFFEN" in zweite
    assert "OFFEN" not in (repo / "src/rechner.py").read_text(encoding="utf-8")


def test_ein_lauf_je_stand_auch_wenn_danach_das_changelog_kommt(umg, monkeypatch):
    repo = umg.repo
    _schreibe(repo, "tests/test_fern.py", FERN)
    _schreibe(repo, "CHANGELOG.md", "# Changelog\n")
    _commit(repo, "Bestand")
    with Attrappe("eigen", stuecke=antwort_strom(FIX)) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 0, r.stderr
    monkeypatch.chdir(repo)
    assert bau.gemerkt(repo), "die volle Suite lief für diesen Stand"
    _schreibe(repo, "CHANGELOG.md", "# Changelog\n\n- Stufe 1\n")
    assert not bau.gemerkt(repo), "neben HEAD liegt etwas"
    _schreibe(repo, "plans/notiz.md", "x\n")
    _commit(repo, "docs(stufe1): CHANGELOG")
    assert bau.gemerkt(repo), "CHANGELOG und Pläne liest kein Test"
    _schreibe(repo, "tests/test_log.py", "from pathlib import Path\n\n\ndef test_log():\n"
                                         "    assert Path('CHANGELOG.md').is_file()\n")
    _commit(repo, "ein Test, der es liest")
    assert not bau.gemerkt(repo), "eine neue Testdatei"
    bau.merken(repo)
    _schreibe(repo, "CHANGELOG.md", "# Changelog\n\n- Stufe 2\n")
    _commit(repo, "docs(stufe2): CHANGELOG")
    assert not bau.gemerkt(repo), "ein Test nennt das CHANGELOG"


def test_ein_test_der_nur_manchmal_rot_ist_kostet_keinen_versuch(tmp_path, monkeypatch):
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_fern.py").write_text("def test_x():\n    pass\n", encoding="utf-8")
    codes = [1, 0]
    monkeypatch.setattr(bausteine, "smoke_test", lambda wurzel, stack="python": (codes.pop(0), "FAILED x", 0.1))
    assert bau._ganze_suite(tmp_path, bau._Versuch(1, None), [], "python") is True and codes == []
    assert bau._ganze_suite(tmp_path, bau._Versuch(1, None), ["tests/test_fern.py"], "python") is True, "lief schon"


def test_eine_suite_ueber_der_frist_ist_kein_fehler_des_modells(tmp_path, monkeypatch):
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_fern.py").write_text("def test_x():\n    pass\n", encoding="utf-8")
    monkeypatch.setattr(bausteine, "smoke_test", lambda wurzel, stack="python": (124, "", 600.0))
    assert bau._ganze_suite(tmp_path, bau._Versuch(1, None), [], "python") is False


# --- (2) LM Studio weg mitten im Frank-Fix --------------------------------------------------------------------------

def test_faellt_lm_studio_beim_beheben_aus_bleiben_die_uebrigen_stehen(liga, attrappen, capsys):
    attrappen["antworten"]["frank"] = [(frank.OFFEN, 4)]
    _frankfix(liga, f"# Frank-Fix\n\nGemeldet: {GEMELDET}\n{MENSCH}\nAus: {_notiz()}\n")
    vorher = (liga / frankfix.pfad()).read_text(encoding="utf-8")
    assert frankfix.main([], liga) == 4
    assert (liga / frankfix.pfad()).read_text(encoding="utf-8") == vorher and attrappen["frank"] == ["HM-8"]
    assert f"er und die übrigen bleiben in {frankfix.pfad()}" in capsys.readouterr().out
    assert frankfix.main([], liga) == 0, "der nächste Lauf macht dort weiter"
    assert attrappen["frank"] == ["HM-8", "HM-8", "HM-9"] and not (liga / frankfix.pfad()).exists()


def test_war_der_fund_schon_bei_axel_beginnt_der_naechste_lauf_dort(liga, attrappen):
    attrappen["antworten"]["frank"] = [(frank.AN_AXEL, 6)]
    attrappen["antworten"]["axel"] = [(frank.AN_AXEL, 4)]
    _frankfix(liga, f"Gemeldet: {GEMELDET}\n{MENSCH}")
    assert frankfix.main([], liga) == 4 and (liga / frankfix.pfad()).exists()
    assert frankfix.main([], liga) == 0
    assert attrappen["frank"] == ["HM-8", "HM-8"] and attrappen["axel"] == ["HM-8", "HM-8"], (
        "erst Axel, dann Frank mit der Akte; der gescheiterte Versuch wiederholt sich nicht")


# --- (3) Axel: zu groß, nicht in Form --------------------------------------------------------------------------------

def _antworten(monkeypatch, *texte):
    """sweep.suche antwortet der Reihe nach; die Anfragen in der Liste, die zurückkommt."""
    gefragt, rest = [], list(texte)

    def suche(url, modell, text):
        gefragt.append(text)
        return [(_erg(rest.pop(0)), "", 1.0)]
    monkeypatch.setattr(lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(sweep, "suche", suche)
    monkeypatch.setattr(axel, "neuer_test", lambda *a, **k: (None, None, "kein neuer Test: x"))
    return gefragt


def test_nicht_in_form_fragt_axel_einmal_nach(axel_projekt, monkeypatch, tmp_path):
    gefragt = _antworten(monkeypatch, "Keine Ahnung.", AKTE)
    code, meldung = axel.ermittle(axel_projekt, "HM-7")
    assert code == 0, meldung
    assert "Keine Ahnung." in gefragt[1] and "Antwort nicht in Form" in gefragt[1]
    assert [z["quelle"].split("#")[1] for z in _protokoll(tmp_path)] == ["akte", "akte-form"]
    assert _axel_status(axel_projekt) == frank.FIX_PLAN


def test_zu_gross_als_ganzes_in_teilen(axel_projekt, monkeypatch):
    gefragt = _antworten(monkeypatch, AKTE)
    monkeypatch.setattr(axel, "teiltexte", lambda *a, **k: ["Teil eins", "Teil zwei"])
    echt = bauauftrag.modell_fuer
    monkeypatch.setattr(bauauftrag, "modell_fuer", lambda t: echt(t) if t.startswith("Teil") else None)
    code, meldung = axel.ermittle(axel_projekt, "HM-7")
    assert code == 0 and gefragt == ["Teil eins"], meldung


def test_auch_in_teilen_zu_gross_geht_an_den_menschen(axel_projekt, monkeypatch):
    gefragt = _antworten(monkeypatch)
    monkeypatch.setattr(bauauftrag, "modell_fuer", lambda t: None)
    code, meldung = axel.ermittle(axel_projekt, "HM-7")
    assert code == 7 and "Auftrag zu groß" in meldung and "an den Menschen" in meldung and gefragt == []


# --- (4) Kinder eines Testlaufs ------------------------------------------------------------------------------------

@pytest.mark.skipif(os.name == "nt", reason="unter Windows räumt taskkill /T nur, solange der Lauf lebt")
def test_was_ein_test_im_hintergrund_startet_endet_mit_ihm(tmp_path):
    merk = tmp_path / "kind"
    code, aus, _ = bausteine.pruefe(tmp_path, ["bash", "-c", f"sleep 300 & echo $! > '{merk}'; echo fertig"], 20)
    assert code == 0 and "fertig" in aus
    kind = int(merk.read_text())
    for _ in range(50):
        stand = subprocess.run(["ps", "-o", "stat=", "-p", str(kind)], capture_output=True, text=True).stdout.strip()
        if not stand or stand.startswith("Z"):
            return
        time.sleep(0.05)
    raise AssertionError(f"das Kind {kind} läuft noch: {stand}")


# --- (5) Kleines ----------------------------------------------------------------------------------------------------

def test_liegengebliebene_kopien_raeumt_der_naechste_lauf_weg(tmp_path, monkeypatch):
    """Nach einem hart beendeten Lauf blieben die Kopien im Temp-Ordner; auf der Maschine lagen 40 davon."""
    monkeypatch.setattr(bausteine.tempfile, "gettempdir", lambda: str(tmp_path))
    namen = ("werkbank-kopie-alt", "werkbank-stand-alt", "werkbank-kopie-neu", "fremd-alt")
    for name in namen:
        (tmp_path / name).mkdir()
        (tmp_path / name / "x.txt").write_text("x", encoding="utf-8")
        if name.endswith("-alt"):
            os.utime(tmp_path / name, (time.time() - 2 * 86400,) * 2)
    bausteine._liegengeblieben.cache_clear()
    bausteine._liegengeblieben()
    assert sorted(p.name for p in tmp_path.iterdir()) == ["fremd-alt", "werkbank-kopie-neu"]


def test_der_abschluss_sagt_was_fehlt(git_repo):
    import abschluss
    with pytest.raises(abschluss.AbschlussFalsch, match="ist kein Plan einer Kaskade"):
        abschluss.kaskade("plans/notiz.md")


def test_eine_haengende_suite_heisst_nicht_rot(umg, monkeypatch):
    monkeypatch.chdir(umg.repo)
    monkeypatch.setattr(bausteine, "smoke_test", lambda *a, **k: (124, "tests/test_alt.py .", 600.0))
    lauf = type("Lauf", (), {"stack": "python", "festhalten": lambda self: None})()
    monkeypatch.setattr(bau, "_zustand_pruefen", lambda *a: [])
    with pytest.raises(bau.Ablehnung, match="nach 10 Minuten nicht fertig"):
        bau._ablauf(umg.repo, None, lauf, trocken=True)


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
