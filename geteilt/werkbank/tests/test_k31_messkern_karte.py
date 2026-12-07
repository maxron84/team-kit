"""Abnahme K31, Stufe 1: messkern.karte_name liest den Namen der ersten Karte über nvidia-smi -i 0 --query-gpu=name;
None ohne nvidia-smi, bei Exit ungleich 0, ohne Zeile und bei einer Zeile mit Komma (Antwort auf eine andere
Abfrage)."""
import messkern


def _smi(tmp_path, monkeypatch, rumpf):
    smi = tmp_path / "smi.py"
    smi.write_text("import sys\n" + rumpf, encoding="utf-8")
    monkeypatch.setenv("WERKBANK_NVIDIA_SMI", str(smi))


def test_name_der_karte(tmp_path, monkeypatch):
    _smi(tmp_path, monkeypatch, "if '--query-gpu=name' in sys.argv and sys.argv[1:3] == ['-i', '0']:\n"
                                "    print('NVIDIA GeForce RTX 5060 Ti')\nelse:\n    print('1, 2, 3')\n")
    assert messkern.karte_name() == "NVIDIA GeForce RTX 5060 Ti"


def test_zeile_mit_komma_ist_kein_name(tmp_path, monkeypatch):
    _smi(tmp_path, monkeypatch, "print('250, 65, 2700, 98, 15000, 16303')\n")
    assert messkern.karte_name() is None


def test_exit_ungleich_null(tmp_path, monkeypatch):
    _smi(tmp_path, monkeypatch, "print('NVIDIA-SMI has failed')\nsys.exit(9)\n")
    assert messkern.karte_name() is None


def test_leere_ausgabe(tmp_path, monkeypatch):
    _smi(tmp_path, monkeypatch, "print('')\n")
    assert messkern.karte_name() is None


def test_ohne_nvidia_smi(tmp_path, monkeypatch):
    monkeypatch.setenv("WERKBANK_NVIDIA_SMI", str(tmp_path / "fehlt" / "nvidia-smi"))
    assert messkern.karte_name() is None
