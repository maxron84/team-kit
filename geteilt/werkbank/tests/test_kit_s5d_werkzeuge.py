"""Skizze H, Welle S5d: die Werkzeuge rund ums Modell und der Messstand in der Werkbank des Kits.

Die Entscheide des Owners vor S5d, woertlich: „Verstanden, deine Empfehlung.“ — alle Werkzeuge samt Messstand, die
Datensaetze je Maschine unter ~/.werkbank/, nie im Repo — und „Bleibt in Feld H (Recommended)“ fuer die
Fenster-Messung. Hier die Pfade: die Daten der Maschine unter WERKBANK_HEIM, Sieb und Stichprobe aus K5 neben dem
Messstand, und der innere bau einer Aufgabe ohne die Ordner des Projekts — die Aufgabe ist ein eigenes Repo mit
src/, tests/ und plans/.
"""
import json
import sys
from pathlib import Path

import kitpfade

WERKBANK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WERKBANK / "messstand"))
import messen  # noqa: E402
import messstand  # noqa: E402
import sieb  # noqa: E402

ORDNER = {"TEAM_PRODUKTIVCODE": "app/", "TEAM_TEST_ORDNER": "pruefungen/", "TEAM_PLAN_ORDNER": "plaene/",
          "TEAM_WEITERER_CODE": "werkzeug/", "TEAM_BEUTEBUCH": "plaene/b.md", "TEAM_ERMITTLUNGSAKTEN": "plaene/a",
          "TEAM_CHANGELOG": "AENDERUNGEN.md", "TEAM_FIX_PRAEFIX": "fix(x)"}


def test_die_daten_der_maschine_liegen_unter_werkbank_heim(tmp_path, monkeypatch):
    monkeypatch.setenv("WERKBANK_HEIM", str(tmp_path / "heim"))
    vorgabe = messstand.vorgabe()
    assert Path(vorgabe["daten"]) == tmp_path / "heim" / "benchmarks"
    assert Path(vorgabe["arbeit"]) == tmp_path / "heim" / "arbeit" / "messstand"
    assert Path(vorgabe["messlauf"]) == tmp_path / "heim" / "messlauf-k5.jsonl"
    monkeypatch.delenv("WERKBANK_HEIM")
    assert kitpfade.heim() == Path.home() / ".werkbank"


def test_sieb_und_stichprobe_aus_k5_liegen_dem_messstand_bei():
    vorgabe = messstand.vorgabe()
    for name in ("sieb", "stichprobe"):
        pfad = Path(vorgabe[name])
        assert pfad.parent == WERKBANK / "messstand" / "ergebnisse" and pfad.is_file(), pfad
    stichprobe = json.loads(Path(vorgabe["stichprobe"]).read_text(encoding="utf-8"))
    assert len(stichprobe["aufgaben"]) == 120, "die Stichprobe aus K5, mit der benchmark lang arbeitet"


def test_der_innere_bau_erbt_keine_ordner_des_projekts(tmp_path, monkeypatch):
    for name, wert in ORDNER.items():
        monkeypatch.setenv(name, wert)
    assert set(ORDNER) == set(kitpfade.VARIABLEN)
    for env in (sieb._umgebung(tmp_path / "n", tmp_path / "s"), messen._lauf_umgebung(tmp_path / "n", tmp_path / "s", {})):
        assert not set(ORDNER) & set(env), sorted(set(ORDNER) & set(env))
        assert env["WERKBANK_NOTIZEN"] == str(tmp_path / "n")


def test_der_innere_bau_ruft_die_werkbank_des_kits():
    quelle = (WERKBANK / "messstand" / "sieb.py").read_text(encoding="utf-8")
    assert 'str(PROJEKT / "werkbank.py"), "bau"' in quelle and sieb.PROJEKT == WERKBANK
