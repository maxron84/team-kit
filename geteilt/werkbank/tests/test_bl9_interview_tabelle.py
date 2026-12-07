"""Abnahme K20, Stufe 4 (BL-9): interview.eintragen schreibt [techstack] nach werkbank.toml, ersetzt eine alte
Tabelle und laesst alles andere stehen. Laut bei kaputter Datei.

Im Kit (Skizze H, Welle S5d): Ohne Datei steht nur [techstack] darin — werkbank.toml traegt keinen Weg (Entscheid
des Owners vor S5); in `Feld H` kam [wege] mit der Vorgabe dazu. Eine alte Tabelle [wege] bleibt stehen wie jede
andere."""
import tomllib

import pytest

import ausschau
import interview
import openrouter

DATEN = {"aufgabe": "A", "plattform": "kommandozeile", "kenntnis": {"csharp": 2, "python": 3},
         "unbekannt": ["delphi"], "vorlieben": "", "gewicht": "stark", "entscheid": "python"}
TABELLE = {"stack": "python", "plattform": "kommandozeile", "gewicht": "stark",
           "kenntnis": {"python": 3, "csharp": 2}}


def _text(tmp_path):
    return (tmp_path / "werkbank.toml").read_bytes().decode("utf-8")


def test_tabelle_als_toml():
    text = interview.tabelle(DATEN)
    assert text.startswith("[techstack]\n") and text.endswith("\n")
    assert "kenntnis = {python = 3, csharp = 2}\n" in text
    assert tomllib.loads(text) == {"techstack": TABELLE}
    assert tomllib.loads(interview.tabelle(dict(DATEN, kenntnis={})))["techstack"]["kenntnis"] == {}


def test_ohne_datei_ohne_wege(tmp_path):
    interview.eintragen(tmp_path, DATEN)
    assert tomllib.loads(_text(tmp_path)) == {"techstack": TABELLE}
    assert _text(tmp_path).startswith("[techstack]\n")


def test_alte_tabelle_ersetzt_rest_bleibt(tmp_path):
    alt = ('# Kopf\n[wege]\nralph = "gemischt"\n\n[techstack]\nstack = "go"\nalt = 1\n\n'
           '[ausschau]\ntage = 7\n\n[openrouter]\nmodell = "a/b"\n')
    (tmp_path / "werkbank.toml").write_bytes(alt.replace("\n", "\r\n").encode("utf-8"))
    interview.eintragen(tmp_path, DATEN)
    text = _text(tmp_path)
    assert text.startswith('# Kopf\n[wege]\nralph = "gemischt"\n') and "\r" not in text
    assert 'stack = "go"' not in text and "alt = 1" not in text
    assert tomllib.loads(text)["techstack"] == TABELLE
    assert tomllib.loads(text)["wege"]["ralph"] == "gemischt"
    assert ausschau.einstellung(tmp_path)["tage"] == 7 and openrouter.einstellung(tmp_path) == "a/b"
    interview.eintragen(tmp_path, dict(DATEN, entscheid="csharp"))
    assert tomllib.loads(_text(tmp_path))["techstack"]["stack"] == "csharp"
    assert _text(tmp_path).count("[techstack]") == 1


@pytest.mark.parametrize("inhalt", [b"[wege\n", b"techstack = 1\n", b"[techstack.mehr]\nx = 1\n",
                                    b'[techstack] # alt\nstack = "go"\n'])
def test_laut_statt_kaputt(tmp_path, inhalt):
    (tmp_path / "werkbank.toml").write_bytes(inhalt)
    with pytest.raises(interview.InterviewFalsch) as e:
        interview.eintragen(tmp_path, DATEN)
    assert str(e.value).startswith("werkbank.toml")
    assert (tmp_path / "werkbank.toml").read_bytes() == inhalt


def test_ordner_statt_datei(tmp_path):
    (tmp_path / "werkbank.toml").mkdir()
    with pytest.raises(interview.InterviewFalsch):
        interview.eintragen(tmp_path, DATEN)
