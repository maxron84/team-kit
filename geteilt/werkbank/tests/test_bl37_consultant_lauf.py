"""Abnahme K30, Stufe 17 (BL-37): consultant.lauf lädt unter einer Sitzung das 72k, startet den Vermittler, nennt
die Einstellungen für Cline und den Mitschnitt und wartet bis Strg+C; danach ist der Vermittler weg, und die Sitzung
räumt auf wie bei Strg+C. Ein falscher Schalter hält vor der Sitzung an. Sitzung als Attrappe, unter tmp_path."""
import socket

import pytest

import consultant
import lmsteuerung
from modellwahl import MODELL_GROSS


class _Sitzung:
    letzte = None

    def __init__(self, url=None, **_):
        self.url, self.modelle, self.abbruch_gerufen, self.offen = url, [], False, False

    def __enter__(self):
        self.offen = True
        _Sitzung.letzte = self
        return self

    def __exit__(self, *a):
        self.offen = False
        return False

    def modell(self, schluessel):
        self.modelle.append(schluessel)
        return 0.0

    def abbruch(self):
        self.abbruch_gerufen = True


@pytest.fixture
def sitzung(monkeypatch, tmp_path, kaefig_attrappe):
    # alt oder neu (K42): ab K42 ruft lauf den Käfig; kaefig_attrappe (conftest) ersetzt ihn, vorher ersetzt sie nichts
    _Sitzung.letzte = None
    monkeypatch.setattr(lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(consultant, "PORT", 0)
    # Clines Einstellungen nur aus tmp_path, nie aus dem Home-Ordner (K32)
    monkeypatch.setattr(consultant, "CLINE", tmp_path / "cline" / "globalState.json")


def _strg_c(gesehen):
    def warten():
        gesehen.append(_Sitzung.letzte.offen)
        raise KeyboardInterrupt
    return warten


def test_lauf_mit_mitschnitt(tmp_path, sitzung, capsys):
    (tmp_path / "werkbank.toml").write_text("[consultant]\nmitschnitt = true\n", encoding="utf-8")
    gesehen = []
    code, meldung = consultant.lauf(tmp_path, warten=_strg_c(gesehen))
    aus = capsys.readouterr().out
    s = _Sitzung.letzte
    assert code == 0 and gesehen == [True] and s.modelle == [MODELL_GROSS]
    assert s.abbruch_gerufen and not s.offen
    # alt oder neu: bis K39 Clines Fenster wie LM Studio, ab K40 consultant.CLINE_FENSTER (61440, Entscheid K40 Nr. 4)
    fenster = getattr(consultant, "CLINE_FENSTER", lmsteuerung.FENSTER[MODELL_GROSS])
    assert f"Model ID {MODELL_GROSS}, Context Window Size {fenster}" in aus
    assert "Mitschnitt: " in aus and "Ende mit Strg+C" in aus
    assert meldung.startswith("consultant beendet, Mitschnitt ")
    port = int(aus.split("Base URL http://127.0.0.1:")[1].split("/v1,")[0])
    with pytest.raises(OSError):
        socket.create_connection(("127.0.0.1", port), timeout=2).close()


def test_lauf_ohne_mitschnitt(tmp_path, sitzung, capsys):
    code, meldung = consultant.lauf(tmp_path, warten=_strg_c([]))
    assert (code, meldung) == (0, "consultant beendet")
    assert "ohne Mitschnitt" in capsys.readouterr().out


def test_falscher_schalter_haelt_vor_der_sitzung(tmp_path, sitzung):
    (tmp_path / "werkbank.toml").write_text("[consultant]\nmitschnitt = 1\n", encoding="utf-8")
    with pytest.raises(consultant.ConsultantFalsch):
        consultant.lauf(tmp_path, warten=_strg_c([]))
    assert _Sitzung.letzte is None
