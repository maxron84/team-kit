"""Welle S104 (Kit-BL-712): Hält Harry oder Marv mitten im Lauf an, fragt der nächste Lauf nur noch, was offen ist. Bis
dahin begann er bei Punkt 1, und bis zu acht Minuten Rechenzeit waren verloren."""
import json

import pytest

import frank
import lmrest
import sweep
from test_bl694_s96_plan_und_sweep import PLAN, _lm_studio, dateien, pruefen  # noqa: F401


class Weg(lmrest.ServerNichtErreichbar):
    pass


def _punkte(modell):
    """Welche Punkte das Modell gefragt wurde, ohne Gegenproben."""
    return [n for f in modell.fragen if not f.startswith(sweep.GEGENPROBE) for n in (1, 2, 3)
            if f"Punkt {n}: teil{n}.py" in f]


@pytest.fixture
def angehalten(pruefen, tmp_path, monkeypatch, capsys):  # noqa: F811
    """Ein Projekt, in dem Harry bei Punkt 3 anhielt; liefert (wurzel, zettel, modell), das Modell antwortet wieder."""
    def bereite(plaetze=1, befunde=(), art=Weg):
        pruefen(plaetze, befunde)  # legt Projekt und Attrappe an und läuft einmal durch
        wurzel, notizen = tmp_path / str(plaetze) / "projekt", tmp_path / str(plaetze) / "notizen"
        zettel = notizen / "harry" / "angefangen.json"
        assert not zettel.exists(), "ein Lauf bis zum Ende lässt nichts liegen"
        modell = lmrest.auftrag
        sweep.bausteine.git(wurzel, "reset", "-q", "--hard", "HEAD~" + str(len(befunde))) if befunde else None
        monkeypatch.setattr(frank, "auftrag_anlegen", lambda w, f: (0, "ok"))

        def bricht_ab(url, name, text, **werte):
            if "Punkt 3: teil3.py" in text:
                raise art("LM Studio ist weg")
            return modell(url, name, text, **werte)

        monkeypatch.setattr(lmrest, "auftrag", bricht_ab)
        if art is KeyboardInterrupt:
            with pytest.raises(KeyboardInterrupt):
                sweep.sweep(wurzel, "harry", PLAN, "HEAD~1")
        else:
            assert sweep.sweep(wurzel, "harry", PLAN, "HEAD~1")[0] == 4
        assert len(json.loads(zettel.read_text(encoding="utf-8"))) == 2
        monkeypatch.setattr(lmrest, "auftrag", modell)
        modell.fragen.clear()
        capsys.readouterr()
        return wurzel, zettel, modell
    return bereite


@pytest.mark.parametrize("art", [Weg, KeyboardInterrupt])
def test_der_naechste_lauf_fragt_nur_was_offen_ist(angehalten, art, capsys):
    wurzel, zettel, modell = angehalten(art=art)
    code, bilanz = sweep.sweep(wurzel, "harry", PLAN, "HEAD~1")
    aus = capsys.readouterr().out
    assert code == 0 and _punkte(modell) == [3] and "ohne Befund 3" in bilanz
    assert "Punkt 1: geprüft, ohne Befund (schon vor dem Halt geprüft)\nPunkt 2: " in aus
    assert "Punkt 3: geprüft, ohne Befund\n" in aus and not zettel.exists()


def test_auch_mit_mehreren_anfragen_zugleich(angehalten):
    wurzel, _, modell = angehalten(plaetze=3)
    assert sweep.sweep(wurzel, "harry", PLAN, "HEAD~1")[0] == 0 and _punkte(modell) == [3]


def test_ein_fund_zaehlt_mit_und_steht_nur_einmal_im_beutebuch(angehalten):
    wurzel, _, modell = angehalten(befunde=(1,))
    code, bilanz = sweep.sweep(wurzel, "harry", PLAN, sweep.bausteine.git(wurzel, "rev-parse", "HEAD~2").strip())
    assert code == 0 and "Funde 1" in bilanz and _punkte(modell) == [3]
    assert dateien(wurzel)["plans/beutebuch.md"].count("### HM-1 ") == 1


def test_geaenderter_code_wird_neu_gefragt(angehalten):
    wurzel, _, modell = angehalten()
    von = sweep.bausteine.git(wurzel, "rev-parse", "HEAD~1").strip()
    (wurzel / "src" / "teil1.py").write_text("def f1():\n    return 5\n", encoding="utf-8")
    sweep.bausteine.git(wurzel, "commit", "-qam", "anders")
    assert sweep.sweep(wurzel, "harry", PLAN, von)[0] == 0 and _punkte(modell) == [1, 3]


def test_ein_kaputter_zettel_haelt_nichts_auf(angehalten):
    wurzel, zettel, modell = angehalten()
    zettel.write_text("{kaputt", encoding="utf-8")
    assert sweep.sweep(wurzel, "harry", PLAN, "HEAD~1")[0] == 0 and _punkte(modell) == [1, 2, 3]
