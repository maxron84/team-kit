"""Abnahme K10, Stufe 1 (BL-16): `bausteine.abnahme` verdichtet die Testausgabe. Ein Zeilenblock,
der direkt hintereinander mindestens dreimal steht, bleibt einmal stehen, dazu ein Vermerk mit der
Anzahl; sonst bleibt die Ausgabe Zeichen für Zeichen. Vorbild: `[Previous line repeated …]` in
Pythons eigener Rückverfolgung."""
import os
import re
import subprocess
import sys
from pathlib import Path

import bausteine

WURZEL = Path(__file__).resolve().parent.parent
PLAN = "plans/plan.md"
VERMERK = re.compile(r"^\[… die \d+ Zeilen davor wiederholen sich noch \d+-mal\]\r?$", re.M)

# Wie `mergesort` aus QuixBugs: Bei einem Element ruft sich die Funktion endlos selbst. Die innere
# Funktion ist je Aufruf ein neues Objekt; pytest erkennt die Rekursion deshalb nicht und schreibt
# je Testfall rund 1.000 gleiche Einträge (pytest 9: Fundstelle, Quelltextzeile, Markierung ^^^).
SORTIEREN = '''def sortiere(arr):
    def mische(links, rechts):
        ergebnis = []
        while links and rechts:
            ergebnis.append(links.pop(0) if links[0] <= rechts[0] else rechts.pop(0))
        return ergebnis + links + rechts

    if len(arr) == 0:
        return arr
    mitte = len(arr) // 2
    links = sortiere(arr[:mitte])
    rechts = sortiere(arr[mitte:])
    return mische(links, rechts)
'''

TEST_SORTIEREN = '''import pytest

from sortieren import sortiere


@pytest.mark.parametrize("arr", [[1], [2, 1], [3, 1, 2], [5, 4, 3, 2, 1], [9, 7, 8], [6, 6, 1]])
def test_sortiere(arr):
    assert sortiere(arr) == sorted(arr)
'''


def test_block_steht_einmal_mit_vermerk():
    block = ["src/sortieren.py:12: in sortiere", "    rechts = sortiere(arr[mitte:])"]
    text = "\n".join(["kopf"] + block * 1000 + ["E   RecursionError: maximum recursion depth exceeded", ""])
    assert bausteine.verdichte(text) == "\n".join(
        ["kopf"] + block + ["[… die 2 Zeilen davor wiederholen sich noch 999-mal]",
                            "E   RecursionError: maximum recursion depth exceeded", ""])


def test_eine_zeile_und_die_grenzen():
    assert bausteine.verdichte("a\n" + "x\n" * 5 + "b\n") == \
        "a\nx\n[… die Zeile davor wiederholt sich noch 4-mal]\nb\n"
    assert bausteine.verdichte("x\nx\n") == "x\nx\n"
    assert bausteine.verdichte("a\nb\na\nb\n") == "a\nb\na\nb\n"
    assert bausteine.verdichte("x\nx\nx\n") == "x\n[… die Zeile davor wiederholt sich noch 2-mal]\n"
    zehn = [f"z{i}" for i in range(10)]
    elf = [f"z{i}" for i in range(11)]
    assert bausteine.verdichte("\n".join(zehn * 3)) == \
        "\n".join(zehn + ["[… die 10 Zeilen davor wiederholen sich noch 2-mal]"])
    assert bausteine.verdichte("\n".join(elf * 3)) == "\n".join(elf * 3)


def test_zeilenenden_bleiben():
    text = "kopf\r\n" + "zeile\r\n" * 4 + "ende\r\n"
    assert bausteine.verdichte(text) == \
        "kopf\r\nzeile\r\n[… die Zeile davor wiederholt sich noch 3-mal]\r\nende\r\n"
    ohne = "kopf\r\nE   assert 1 == 0\r\nende"
    assert bausteine.verdichte(ohne) == ohne


def test_abnahme_verdichtet_die_rekursion(tmp_path):
    (tmp_path / "sortieren.py").write_text(SORTIEREN, encoding="utf-8")
    (tmp_path / "test_sortieren.py").write_text(TEST_SORTIEREN, encoding="utf-8")
    erg = bausteine.abnahme(tmp_path, ["test_sortieren.py"])
    assert (erg["code"], erg["gesammelt"], erg["gescheitert"]) == (1, 6, 6)
    aus = erg["ausgabe"]
    assert "RecursionError" in aus
    assert len(VERMERK.findall(aus)) == 6
    assert len(aus.encode("utf-8")) < 20000


def test_abnahme_laesst_normale_ausgabe_stehen(tmp_path):
    (tmp_path / "test_x.py").write_text(
        "import pytest\n\n\n@pytest.mark.parametrize('n', [1, 2, 3])\n"
        "def test_x(n):\n    assert n == 0\n", encoding="utf-8")
    aus = bausteine.abnahme(tmp_path, ["test_x.py"])["ausgabe"]
    assert "[… " not in aus
    assert all(f"assert {n} == 0" in aus for n in (1, 2, 3))


def _schreibe(wurzel, name, inhalt):
    pfad = Path(wurzel) / name
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_text(inhalt, encoding="utf-8")


def test_bau_trocken_auftrag_passt(git_repo):
    for name, inhalt in {
        "pyproject.toml": '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n',
        "src/sortieren.py": SORTIEREN,
        "tests/test_alt.py": "def test_alt():\n    assert True\n",
        PLAN: ("# Plan\n\n## Stufe 1 — Sortieren\n\nSortieren.\n\n"
               "```bauauftrag\naendern: src/sortieren.py\nabnahme: tests/test_sortieren.py\n```\n"),
        "plans/plan/stufe-1/tests/test_sortieren.py": TEST_SORTIEREN,
    }.items():
        _schreibe(git_repo, name, inhalt)
    for args in (["add", "-A"], ["commit", "-q", "-m", "projekt"]):
        subprocess.run(["git", "-C", str(git_repo), *args], check=True, capture_output=True)
    env = {k: v for k, v in os.environ.items() if k.upper() != "PYTHONPATH"}
    env["WERKBANK_URL"] = "http://127.0.0.1:9"
    r = subprocess.run([sys.executable, str(WURZEL / "werkbank.py"), "bau", PLAN, "1", "--trocken"],
                       cwd=git_repo, env=env, capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    assert r.returncode == 0, r.stderr
    kopf = r.stdout.split("\n", 1)[0]
    assert kopf.endswith("— passt"), kopf
    assert len(VERMERK.findall(r.stdout)) == 6
