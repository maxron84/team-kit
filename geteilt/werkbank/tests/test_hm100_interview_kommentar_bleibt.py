"""HM-100: interview.eintragen ersetzt nur die eigene Tabelle [techstack]; Kommentare und Leerzeilen vor der
naechsten Tabelle und eine Zeile [techstack] in einer mehrzeiligen Zeichenkette bleiben stehen."""
import tomllib

import interview

DATEN = {"aufgabe": "A", "plattform": "kommandozeile", "kenntnis": {"python": 3},
         "unbekannt": [], "vorlieben": "", "gewicht": "stark", "entscheid": "python"}


def test_kommentar_vor_naechster_tabelle_bleibt(tmp_path):
    (tmp_path / "werkbank.toml").write_text(
        '[wege]\nralph = "lokal"\n\n' + interview.tabelle(DATEN) + "\n# Hinweis zu ausschau\n[ausschau]\ntage = 7\n",
        encoding="utf-8", newline="\n")
    interview.eintragen(tmp_path, DATEN)
    text = (tmp_path / "werkbank.toml").read_text(encoding="utf-8")
    assert "# Hinweis zu ausschau\n[ausschau]\ntage = 7\n" in text
    d = tomllib.loads(text)
    assert d["techstack"]["stack"] == "python" and d["ausschau"] == {"tage": 7} and text.count("[techstack]") == 1


def test_kommentar_direkt_nach_tabelle_bleibt(tmp_path):
    (tmp_path / "werkbank.toml").write_text(
        interview.tabelle(DATEN) + "# Hinweis zu ausschau\n[ausschau]\ntage = 7\n", encoding="utf-8", newline="\n")
    interview.eintragen(tmp_path, DATEN)
    assert "# Hinweis zu ausschau\n[ausschau]" in (tmp_path / "werkbank.toml").read_text(encoding="utf-8")


def test_techstack_in_mehrzeiliger_zeichenkette_bleibt(tmp_path):
    alt = '[wege]\nnotiz = """\nerste\n[techstack]\nstack = "go"\nletzte\n"""\n'
    (tmp_path / "werkbank.toml").write_text(alt, encoding="utf-8", newline="\n")
    interview.eintragen(tmp_path, DATEN)
    d = tomllib.loads((tmp_path / "werkbank.toml").read_text(encoding="utf-8"))
    assert d["wege"]["notiz"] == 'erste\n[techstack]\nstack = "go"\nletzte\n'
    assert d["techstack"]["stack"] == "python"
