"""Abnahme K32, Stufe 1: consultant.cline_abweichungen nennt jede Abweichung in Clines Einstellungen als Warnzeile
(Anbieter, Base URL, Model ID, Context Window Size als ganze Zahl, je Act und Plan) und eine nicht lesbare Datei als
Hinweis; lauf nennt OpenAI Compatible mit der Context Window Size und danach die Warnzeilen. Unter tmp_path."""
import json

import pytest

import consultant
import lmsteuerung
from modellwahl import MODELL_GROSS

# alt oder neu: bis K39 Clines Fenster wie LM Studio, ab K40 consultant.CLINE_FENSTER (61440, Entscheid K40 Nr. 4)
FENSTER = getattr(consultant, "CLINE_FENSTER", lmsteuerung.FENSTER[MODELL_GROSS])


def _richtig(port):
    return {"actModeApiProvider": "openai", "planModeApiProvider": "openai",
            "openAiBaseUrl": f"http://127.0.0.1:{port}/v1",
            "actModeOpenAiModelId": MODELL_GROSS, "planModeOpenAiModelId": MODELL_GROSS,
            "actModeOpenAiModelInfo": {"contextWindow": FENSTER, "supportsImages": True},
            "planModeOpenAiModelInfo": {"contextWindow": FENSTER, "supportsImages": True}}


def _datei(tmp_path, daten):
    pfad = tmp_path / "globalState.json"
    pfad.write_text(json.dumps(daten), encoding="utf-8")
    return pfad


def test_richtige_einstellungen_ohne_zeile(tmp_path):
    assert consultant.cline_abweichungen(_datei(tmp_path, _richtig(1235)), 1235) == []


def test_fenster_mit_punkt_oder_als_text(tmp_path):
    daten = _richtig(1235)
    daten["actModeOpenAiModelInfo"]["contextWindow"] = 73.728
    daten["planModeOpenAiModelInfo"]["contextWindow"] = str(FENSTER)
    assert consultant.cline_abweichungen(_datei(tmp_path, daten), 1235) == [
        f"Warnung: Cline Context Window Size (Act): 73.728, richtig {FENSTER}",
        f'Warnung: Cline Context Window Size (Plan): "{FENSTER}", richtig {FENSTER}']


def test_anbieter_url_und_modell(tmp_path):
    daten = _richtig(1235)
    daten["actModeApiProvider"] = "lmstudio"
    daten["openAiBaseUrl"] = "http://127.0.0.1:1234/v1"
    del daten["planModeOpenAiModelId"]
    assert consultant.cline_abweichungen(_datei(tmp_path, daten), 1235) == [
        'Warnung: Cline API Provider (Act): "lmstudio", richtig OpenAI Compatible',
        'Warnung: Cline Base URL: "http://127.0.0.1:1234/v1", richtig http://127.0.0.1:1235/v1',
        f"Warnung: Cline Model ID (Plan): null, richtig {MODELL_GROSS}"]


@pytest.mark.parametrize("inhalt", [None, "kein json", "[1, 2]", "ordner"])
def test_nicht_lesbar_ist_ein_hinweis(tmp_path, inhalt):
    pfad = tmp_path / "globalState.json"
    if inhalt == "ordner":
        pfad.mkdir()
    elif inhalt is not None:
        pfad.write_text(inhalt, encoding="utf-8")
    assert consultant.cline_abweichungen(pfad, 1235) == [f"Hinweis: Clines Einstellungen nicht lesbar: {pfad}"]


class _Sitzung:
    def __init__(self, url=None, **_):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def modell(self, schluessel):
        return 0.0

    def abbruch(self):
        pass


def test_lauf_nennt_openai_compatible_und_warnt(tmp_path, monkeypatch, capsys, kaefig_attrappe):
    # alt oder neu (K42): ab K42 ruft lauf den Käfig; kaefig_attrappe (conftest) ersetzt ihn, vorher ersetzt sie
    # nichts. CLINE als absoluter Pfad gilt in beiden: ab K42 liest _ansage zuhause / CLINE, und das ist dann CLINE.
    daten = _richtig(1235)
    daten["actModeOpenAiModelInfo"]["contextWindow"] = 73.728
    monkeypatch.setattr(lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(consultant, "PORT", 0)
    monkeypatch.setattr(consultant, "CLINE", _datei(tmp_path, daten))

    def warten():
        raise KeyboardInterrupt

    code, _ = consultant.lauf(tmp_path, warten=warten)
    aus = capsys.readouterr().out
    port = int(aus.split("Base URL http://127.0.0.1:")[1].split("/v1,")[0])
    kopf = (f"Cline: API Provider OpenAI Compatible, Base URL http://127.0.0.1:{port}/v1, Model ID {MODELL_GROSS}, "
            f"Context Window Size {FENSTER}")
    warnung = f"Warnung: Cline Context Window Size (Act): 73.728, richtig {FENSTER}"
    assert code == 0 and kopf in aus and "API Provider LM Studio" not in aus
    assert aus.index(kopf) < aus.index(warnung) < aus.index("Ende mit Strg+C")
