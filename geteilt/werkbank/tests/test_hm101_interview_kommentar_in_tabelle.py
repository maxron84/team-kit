"""HM-101: Leerzeile, eigener Kommentar oder umformulierter Kopfkommentar INNERHALB von [techstack] lassen keinen
Schluessel der alten Tabelle in einer anderen Tabelle zurueck."""
import tomllib

import pytest

import interview

DATEN = {"aufgabe": "A", "plattform": "kommandozeile", "kenntnis": {"python": 3},
         "unbekannt": [], "vorlieben": "", "gewicht": "stark", "entscheid": "python"}

EINSCHUEBE = [
    ("# gewaehlt am 03.11.\n", "kommentar"),
    ("\n", "leerzeile"),
]


def _lesen(tmp_path):
    return (tmp_path / "werkbank.toml").read_text(encoding="utf-8")


@pytest.mark.parametrize("einschub", [e for e, _ in EINSCHUEBE], ids=[n for _, n in EINSCHUEBE])
@pytest.mark.parametrize("davor", ['[wege]\nralph = "lokal"\n\n', '[ausschau]\ntage = 7\n\n'])
def test_einschub_in_techstack(tmp_path, davor, einschub):
    tab = interview.tabelle(DATEN).replace('stack = "python"\n', 'stack = "python"\n' + einschub)
    (tmp_path / "werkbank.toml").write_text(davor + tab, encoding="utf-8", newline="\n")
    vorher = tomllib.loads(davor)
    interview.eintragen(tmp_path, DATEN)
    d = tomllib.loads(_lesen(tmp_path))
    for name, inhalt in vorher.items():
        assert d[name] == inhalt
    assert set(d["techstack"]) == {"stack", "plattform", "gewicht", "kenntnis"}
    assert _lesen(tmp_path).count("[techstack]") == 1


def test_umformulierter_kopfkommentar(tmp_path):
    tab = interview.tabelle(DATEN).replace(interview.EIGENER_KOMMENTAR, "# anders formuliert")
    (tmp_path / "werkbank.toml").write_text('[wege]\nralph = "lokal"\n\n' + tab, encoding="utf-8", newline="\n")
    interview.eintragen(tmp_path, DATEN)
    d = tomllib.loads(_lesen(tmp_path))
    assert d["wege"] == {"ralph": "lokal"}
    assert "anders formuliert" not in _lesen(tmp_path)


def test_kommentar_vor_naechster_tabelle_bleibt_nach_einschub(tmp_path):
    tab = interview.tabelle(DATEN).replace('stack = "python"\n', 'stack = "python"\n\n# mitten\n')
    (tmp_path / "werkbank.toml").write_text(
        tab + "\n# Hinweis\n[ausschau]\ntage = 7\n", encoding="utf-8", newline="\n")
    interview.eintragen(tmp_path, DATEN)
    text = _lesen(tmp_path)
    assert "# Hinweis\n[ausschau]\ntage = 7\n" in text
    assert "mitten" not in text
    assert tomllib.loads(text)["ausschau"] == {"tage": 7}
