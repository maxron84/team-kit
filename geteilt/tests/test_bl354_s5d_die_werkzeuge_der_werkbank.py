#!/usr/bin/env python3
"""Skizze H, Welle S5d: die Werkzeuge rund ums Modell in der Werkbank des Kits, samt Messstand.

DIE ENTSCHEIDE (Owner, 2026-12-07, vor S5d)
    „Verstanden, deine Empfehlung.“ (nach der Rueckfrage „Erkläre mir mal die genauen Konsequenzen jeweils.“):
    Variante 1 — alle Werkzeuge (notiz, textmass, ausschau, interview, stresstest, benchmark, durchsicht), der
    Messstand und Sieb und Stichprobe aus K5 ziehen ein; die Datensaetze der Benchmarks laedt ein Lader je
    Maschine nach ~/.werkbank/, nie ins Repo. „Bleibt in Feld H (Recommended)“: Die Fenster-Messung braucht das
    Python-Paket von LM Studio, Windows und ein festes Modell; sie bleibt in `Feld H` (Kit-BL-383).

WAS HIER GEPRUEFT WIRD
    (1) Der Installer: --lokal legt den Messstand samt Ergebnissen aus K5 an, der Kit-Stand kennt ihn, und
        werkbank.toml traegt die Tabellen der Werkzeuge ohne einen Pfad der Maschine.
    (2) Die Verben, durchs Programm und ohne Karte: die Hilfe nennt sie; `stresstest fenster` endet ohne
        Pruefstand mit Exit 3 und nennt den Grund; der Lader prueft unter WERKBANK_HEIM und schreibt nichts ins
        Projekt; `benchmark` ohne Daten nennt den Lader; `interview` legt die Fragen unter den Plan-Ordner der
        Konfiguration; `durchsicht` sieht den Produktivcode der Konfiguration.
"""
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_bl354_s5a_die_werkbank_im_kit as h5a  # noqa: E402

WURZEL = Path(__file__).resolve().parents[2]
WERKZEUGE = ("notiz", "textmass", "ausschau", "interview", "stresstest", "benchmark", "durchsicht")
MESSSTAND = ("messstand/messstand.py", "messstand/messen.py", "messstand/sieb.py", "messstand/benchmarks_laden.py",
             "messstand/benchmarks.md", "messstand/ergebnisse/sieb-k5.json", "messstand/ergebnisse/stichprobe-k5.json")


def _git(repo, *args):
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", check=True).stdout.strip()


def _repo(tmp_path, dateien=None):
    repo = tmp_path / "projekt"
    repo.mkdir()
    for name, text in (dateien or {}).items():
        (repo / name).parent.mkdir(parents=True, exist_ok=True)
        (repo / name).write_text(text, encoding="utf-8", newline="\n")
    (repo / ".gitignore").write_text("/notizen/\n__pycache__/\n", encoding="utf-8")
    for befehl in (["init", "-q"], ["config", "user.email", "t@l"], ["config", "user.name", "T"],
                   ["add", "-A"], ["commit", "-qm", "Projekt"]):
        _git(repo, *befehl)
    return repo


def _werkbank(repo, tmp_path, *args, **umgebung):
    """Die Werkbank dieser Ablage, gerufen aus der Wurzel des Projekts: ohne Werte aus der Shell, ohne Karte, ohne
    LM Studio; die Daten der Maschine und die Notizen im Wegwerf-Ordner."""
    env = {k: v for k, v in os.environ.items()
           if not k.startswith(("TEAM_", "CLAUDE", "WERKBANK_")) and k not in ("OPENROUTER_API_KEY", "PYTHONPATH")}
    env.update(PYTHONDONTWRITEBYTECODE="1", WERKBANK_HEIM=str(tmp_path / "heim"),
               WERKBANK_NOTIZEN=str(tmp_path / "notizen"), WERKBANK_SPERRE=str(tmp_path / "sperre.lock"),
               WERKBANK_LMS=str(tmp_path / "kein-lm-studio" / "lms"), WERKBANK_URL="http://127.0.0.1:9/kein",
               WERKBANK_NVIDIA_SMI=str(tmp_path / "kein-nvidia-smi" / "nvidia-smi"))
    env.update(umgebung)
    return subprocess.run([sys.executable, *args], cwd=repo, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", env=env, timeout=300)


def _verb(repo, tmp_path, *args, **umgebung):
    return _werkbank(repo, tmp_path, str(h5a._werkbank_quelle() / "werkbank.py"), *args, **umgebung)


# --- (1) Der Installer ---------------------------------------------------------------------------

def test_lokal_legt_den_messstand_mit_den_ergebnissen_aus_k5_an(tmp_path):
    h5a._nur_im_kit()
    quelle = h5a._werkbank_quelle()
    ziel = h5a._ziel(tmp_path)
    rc, aus = h5a._installiere(ziel, "--lokal")
    assert rc == 0, aus
    for name in MESSSTAND + tuple(f"{w}.py" for w in WERKZEUGE):
        assert (ziel / "team" / "werkbank" / name).read_bytes() == (quelle / name).read_bytes(), name
    stand = (ziel / "team" / ".kit-stand").read_text(encoding="utf-8")
    for name in ("team/werkbank/messstand/messstand.py", "team/werkbank/messstand/benchmarks.md",
                 "team/werkbank/messstand/ergebnisse/stichprobe-k5.json", "team/werkbank/stresstest.py"):
        assert name in stand, name
    toml = (ziel / "werkbank.toml").read_text(encoding="utf-8")
    for tabelle in ("[ausschau]", "[stresstest]", "[benchmark]"):
        assert tabelle in toml, tabelle
    assert re.search(r'^hwinfo = ""$', toml, re.M), "Kein Pfad der Maschine in der Vorlage."
    assert not (ziel / "team" / "werkbank" / "messstand" / "benchmarks").exists(), "Die Daten nie ins Projekt."


# --- (2) Die Verben ----------------------------------------------------------------------------------

def test_die_hilfe_nennt_die_werkzeuge_und_die_daten_der_maschine(tmp_path):
    r = _verb(tmp_path, tmp_path, "--hilfe")
    assert r.returncode == 0, r.stderr
    for satz in ("notiz <datei>", "textmass [<datei> ...]", "ausschau ", "interview ", "stresstest [<komponente>",
                 "benchmark kurz|lang", "benchmark laden", "durchsicht ", "WERKBANK_HEIM", "<Plan-Ordner>/techstack.md"):
        assert satz in r.stdout, satz
    assert "stresstest fenster            nicht in der Werkbank des Kits" in r.stdout


def test_die_fenster_messung_bleibt_in_feld_h(tmp_path):
    repo = _repo(tmp_path)
    r = _verb(repo, tmp_path, "stresstest", "fenster")
    assert r.returncode == 3, r.stdout + r.stderr
    meldung = r.stdout + r.stderr
    assert "Python-Paket von LM Studio" in meldung and "Kit-BL-383" in meldung, meldung
    assert not (tmp_path / "heim").exists() and _git(repo, "status", "--porcelain") == ""


def test_der_lader_prueft_unter_werkbank_heim_und_schreibt_nichts_ins_projekt(tmp_path):
    repo = _repo(tmp_path)
    lader = h5a._werkbank_quelle() / "messstand" / "benchmarks_laden.py"
    r = _werkbank(repo, tmp_path, "-I", str(lader), "--pruefen")
    assert r.returncode == 1, r.stdout + r.stderr
    assert "benchmarks: quixbugs: fehlt" in r.stderr, r.stderr
    assert not (tmp_path / "heim").exists(), "--pruefen laedt nichts."
    assert _git(repo, "status", "--porcelain", "--ignored") == "", "Nichts ins Projekt."


def test_benchmark_ohne_daten_nennt_den_lader(tmp_path):
    repo = _repo(tmp_path)
    r = _verb(repo, tmp_path, "benchmark", "kurz")
    assert r.returncode == 3, r.stdout + r.stderr
    assert "Daten fehlen" in r.stderr and "werkbank.py benchmark laden" in r.stderr, r.stderr
    assert str(tmp_path / "heim" / "benchmarks") in r.stderr, r.stderr


def test_interview_legt_die_fragen_unter_den_plan_ordner_der_konfiguration(tmp_path):
    repo = _repo(tmp_path)
    r = _verb(repo, tmp_path, "interview", TEAM_PLAN_ORDNER="plaene/")
    assert r.returncode == 7, r.stdout + r.stderr
    assert (repo / "plaene" / "techstack.md").is_file() and not (repo / "plans").exists()
    assert "Fragen angelegt: plaene/techstack.md" in r.stdout, r.stdout
    assert not (repo / "werkbank.toml").exists()


def test_durchsicht_sieht_den_produktivcode_der_konfiguration(tmp_path):
    repo = _repo(tmp_path, {"app/rest.py": "def ungenutzt_im_app():\n    return 1\n",
                            "src/alt.py": "def ungenutzt_in_src():\n    return 2\n"})
    r = _verb(repo, tmp_path, "durchsicht", TEAM_PRODUKTIVCODE="app/", TEAM_TEST_ORDNER="pruefungen/")
    assert r.returncode == 6, r.stdout + r.stderr
    (bericht,) = (tmp_path / "notizen" / "durchsicht").glob("*.md")
    text = bericht.read_text(encoding="utf-8")
    assert "| app/rest.py | ungenutzt_im_app | - | TOT:" in text, text
    assert "ungenutzt_in_src" not in text, "src/ ist hier kein Produktivcode."


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
