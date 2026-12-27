"""Welle S92 (Kit-BL-644): In einer Generalprobe rechnete der Testschreiber dreimal dieselbe Reihenfolge falsch aus. Der
Gegenleser hatte jedes Mal recht, und plan hielt nach 18 Minuten an: Alle sechs Stufen waren fertig, strittig war eine
einzige von fünf Testfunktionen, und der nächste Lauf hätte ganz von vorn begonnen. Jetzt fällt eine solche Funktion
weg, und ist kein Test zu retten, beginnt der Testschreiber einmal frisch."""
import json

import pytest

import abnahmetest
import planer
from attrappe_server import Attrappe, stueck
from modellwahl import MODELL_TURBO
from test_k31_planer_lauf import ORT, PLAN, projekt  # noqa: F401

AUFGABE = "Die offenen stehen vorn, sonst bleibt die Reihenfolge. Ohne Posten steht dort ein Satz.\n"
TEST = '''import pytest

import zettel

EIER = "Eier"


def test_ohne_posten():
    assert zettel.satz([]) == "Der Zettel ist leer."


@pytest.mark.parametrize("n", [1, 2])
@pytest.mark.usefixtures("tmp_path")
def test_die_reihenfolge(n):
    """Zwei Zeilen

    mit einer leeren dazwischen."""
    assert zettel.umgeschaltet([EIER], n) == [EIER]


def test_einer_fehlt():
    assert zettel.satz([EIER]) == "Noch 1"
'''
EINWAND = 'test_die_reihenfolge: "sonst bleibt die Reihenfolge" Milch steht vor Eier.'
ALLE = [EINWAND, 'test_ohne_posten: "Ohne Posten steht dort ein Satz" anderer Satz.',
        'test_einer_fehlt: "Ohne Posten steht dort ein Satz" nicht zugesagt.']


def _antwort(text):
    return [stueck({"content": text}), stueck({}, finish="stop"),
            stueck(usage={"prompt_tokens": 100, "completion_tokens": 20,
                          "completion_tokens_details": {"reasoning_tokens": 5}}), b"data: [DONE]\n\n"]


def _schreiben(antworten, **weiter):
    with Attrappe("drehbuch", drehbuch=[_antwort(t) for t in antworten]) as a:
        erg = abnahmetest.test_schreiben(a.url, MODELL_TURBO, "Schreib den Test.\n", aufgabe=AUFGABE, **weiter)
        return erg, len(a.anfragen)


def test_die_strittige_funktion_faellt_weg():
    rest, namen = abnahmetest.ohne_tests(TEST, [EINWAND, EINWAND])
    assert namen == ["test_die_reihenfolge"]
    assert rest == TEST[:TEST.index("@pytest.mark.param")] + TEST[TEST.index("def test_einer_fehlt"):]
    rest, namen = abnahmetest.ohne_tests(TEST, ALLE[1:])
    assert namen == ["test_einer_fehlt", "test_ohne_posten"]
    assert rest == TEST[:TEST.index("def test_ohne_posten")] + TEST[TEST.index("@pytest.mark.param"):
                                                                    TEST.index("\n\ndef test_einer_fehlt")]


@pytest.mark.parametrize("test, fehler", [
    (TEST, ALLE),  # keine bliebe
    (TEST, [EINWAND, 'fehlt: "Ohne Posten steht dort ein Satz"']),  # nennt keine Funktion
    ("class TestZettel:\n    def test_a(self):\n        assert 1\n\n\ndef test_b():\n    assert 1\n",
     ["test_a: \"x\""]),
], ids=["keine-bliebe", "ohne-namen", "in-einer-klasse"])
def test_was_sich_nicht_retten_laesst(test, fehler):
    assert abnahmetest.ohne_tests(test, fehler) == (None, [])


def test_nach_drei_versuchen_gelten_die_uebrigen():
    erg, anfragen = _schreiben([TEST, EINWAND] * 3)
    assert (erg["fehler"], erg["versuche"], anfragen) == ([], 3, 6)
    assert erg["weg"] == ["test_die_reihenfolge"] and erg["text"] == abnahmetest.ohne_tests(TEST, [EINWAND])[0]
    # der letzte Versuch ist gar kein Python: Es gilt der letzte, gegen den nur ein Einwand stand
    erg, _ = _schreiben([TEST, EINWAND, TEST, EINWAND, "def test_a(:\n"])
    assert erg["weg"] == ["test_die_reihenfolge"] and "test_einer_fehlt" in erg["text"]


def test_ein_guter_versuch_bleibt_wie_er_ist():
    erg, anfragen = _schreiben([TEST, EINWAND, TEST, "OK"])
    assert (erg["text"], erg["versuche"], anfragen) == (TEST, 2, 4) and "weg" not in erg


def test_ohne_rettung_bleibt_der_grund():
    erg, _ = _schreiben([TEST, "\n".join(ALLE)] * 3)
    assert erg["text"] is None and erg["fehler"] == ALLE and "weg" not in erg
    # der Test zu einem Fund (Frank) sagt genau das eine: Dort fällt nichts weg
    erg, _ = _schreiben([TEST, EINWAND] * 3, gegenleser="Prüfe den Fund.")
    assert erg["text"] is None and erg["fehler"] == [EINWAND]


def test_die_uebrigen_bestehen_dieselbe_pruefung():
    gesehen = []

    def pruefen(text):
        gesehen.append(text)
        return ["gegen die Vorlagen rot"]

    erg, _ = _schreiben([TEST, EINWAND] * 3, pruefen=pruefen)
    assert erg["text"] is None and erg["fehler"] == [EINWAND]
    assert gesehen == [abnahmetest.ohne_tests(TEST, [EINWAND])[0]]


def test_der_plan_geht_weiter_und_sagt_es(projekt, monkeypatch):  # noqa: F811
    echt, rufe = abnahmetest.abnahme_lokal, []

    def abnahme_lokal(wurzel, plan, stufe, **weiter):
        rufe.append((stufe, weiter.get("zusatz", "")))
        if len(rufe) == 1:
            return {"code": 6, "geschrieben": [], "uebersprungen": [], "fehler": ["Ohne Zusicherung: test_a", "Syntax"]}
        return {**echt(wurzel, plan, stufe, **weiter), **({"weg": ["test_die_reihenfolge"]} if stufe == 2 else {})}

    monkeypatch.setattr(abnahmetest, "abnahme_lokal", abnahme_lokal)
    code, meldung = planer.lauf(projekt.wurzel, ORT)
    assert code == 0, meldung
    assert [stufe for stufe, _ in rufe] == [1, 1, 2], "einmal frisch, statt den fertigen Plan zu verlieren"
    assert rufe[0][1] == "" and rufe[1][1] == (
        "=== SCHON VERSUCHT ===\nDrei Fassungen dieses Tests waren unbrauchbar, die letzte darum: Ohne Zusicherung: "
        "test_a; Syntax\n\n")
    assert "Stufe 2 ohne test_die_reihenfolge: Der Einwand dagegen blieb nach drei Versuchen (Kit-BL-644)." in meldung


def test_zweimal_ohne_test_haelt_er_an(projekt, monkeypatch):  # noqa: F811
    rufe = []
    monkeypatch.setattr(abnahmetest, "abnahme_lokal",
                        lambda *a, **k: rufe.append(k) or {"code": 6, "fehler": ["Syntax"]})
    code, meldung = planer.lauf(projekt.wurzel, ORT)
    assert code == 6 and f"Plan geschrieben: {PLAN}; Abnahmetest Stufe 1 nicht geschrieben (Code 6)" in meldung
    assert len(rufe) == 2


def test_das_protokoll_nennt_was_fehlt(projekt, monkeypatch, tmp_path):  # noqa: F811
    """abnahme_lokal schreibt den Test ohne die Funktion und liefert ihren Namen."""
    code, meldung = planer.lauf(projekt.wurzel, ORT)
    assert code == 0, meldung
    (projekt.wurzel / "plans/team-kaskade-20-x/stufe-1/tests/test_k20_stufe1.py").unlink()
    monkeypatch.undo()
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(tmp_path / "notizen"))
    monkeypatch.setattr(abnahmetest.openrouter, "sitzung", lambda *a: _Sitzung())
    monkeypatch.setattr(abnahmetest, "test_schreiben", lambda *a, **k: {
        "text": "def test_b():\n    assert 1\n", "fehler": [], "weg": ["test_a"], "versuche": 3, "prompt_token": 1,
        "ausgabe_token": 1, "denk_token": 1, "einlesen_s": 0.0, "erzeugen_s": 0.0})
    erg = abnahmetest.abnahme_lokal(projekt.wurzel, PLAN, 1, modell=MODELL_TURBO)
    assert erg["code"] == 0 and erg["weg"] == ["test_a"] and len(erg["geschrieben"]) == 1
    zeile = json.loads((tmp_path / "notizen/protokoll.jsonl").read_text(encoding="utf-8").splitlines()[-1])
    assert (zeile["ergebnis"], zeile["grund"]) == ("ok", abnahmetest.ohne_satz(["test_a"]))


class _Sitzung:
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def modell(self, _):
        return 0.0
