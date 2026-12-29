"""Welle S105 (Kit-BL-713): Die Tests der Werkbank lassen von der Brücke zu Flutter nichts liegen, ein fester Ordner im
Temporären, oft im Arbeitsspeicher, hielt nach zehn Läufen 6,8 GB. Und wer eine Werkstatt nicht mehr braucht, gibt sie
her: Die Probe der App nahm sonst nach jeder Stufe eine neue."""
import importlib.util
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import appprobe
import pytest

CONFTEST = Path(__file__).resolve().parent / "conftest.py"
LADEN = f"""import importlib.util
import sys
angabe = importlib.util.spec_from_file_location("conftest_der_werkbank", {str(CONFTEST)!r})
modul = importlib.util.module_from_spec(angabe)
sys.modules[angabe.name] = modul
angabe.loader.exec_module(modul)
pytest_configure = modul.pytest_configure
"""
EINER = """import os
from pathlib import Path


def test_baut():
    ordner = Path(os.environ["FLUTTERBRUECKE_ORDNER"])
    (ordner / "app" / Path(__file__).stem).mkdir(parents=True)
    (Path(__file__).parent / (Path(__file__).stem + ".txt")).write_text(str(ordner), encoding="utf-8")
"""


@pytest.mark.parametrize("dazu", [(), ("-n", "2")], ids=("einer", "verteilt"))
def test_ein_ordner_je_lauf_und_danach_ist_er_weg(tmp_path, dazu):
    if dazu and importlib.util.find_spec("xdist") is None:
        pytest.skip("pytest-xdist fehlt")
    ort, temp = tmp_path / "suite", tmp_path / "temp"
    ort.mkdir()
    (temp / "flutterbruecke-kit" / "app").mkdir(parents=True)
    (temp / "flutterbruecke-kit-1").mkdir()
    tot = subprocess.Popen([sys.executable, "-c", ""])
    tot.wait()
    (temp / f"flutterbruecke-kit-{tot.pid}" / "app").mkdir(parents=True)
    gestern, vorhin = time.time() - 25 * 3600, time.time() - 2 * 3600
    os.utime(temp / "flutterbruecke-kit", (gestern, gestern))
    for nr in (1, tot.pid):
        os.utime(temp / f"flutterbruecke-kit-{nr}", (vorhin, vorhin))
    (ort / "conftest.py").write_text(LADEN, encoding="utf-8")
    for name in ("test_a.py", "test_b.py"):
        (ort / name).write_text(EINER, encoding="utf-8")
    umgebung = {k: w for k, w in os.environ.items() if not k.startswith("PYTEST_")}
    umgebung.update(TMPDIR=str(temp), TEMP=str(temp), TMP=str(temp), FLUTTERBRUECKE_ORDNER=str(tmp_path / "mensch"))
    lauf = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", *dazu, "."], cwd=ort,
                          env=umgebung, capture_output=True, text=True, encoding="utf-8", timeout=120, check=False)
    assert lauf.returncode == 0 and "2 passed" in lauf.stdout, lauf.stdout + lauf.stderr
    a, b = (Path((ort / f"test_{x}.txt").read_text(encoding="utf-8")) for x in "ab")
    assert a == b and a.parent == temp and not a.exists(), (a, b)
    assert not (tmp_path / "mensch").exists(), "der Ordner des Menschen gehört ihm"
    da = {p.name for p in temp.iterdir() if p.name.startswith("flutterbruecke-kit")}
    soll = {"flutterbruecke-kit-1"} | ({f"flutterbruecke-kit-{tot.pid}"} if os.name != "posix" else set())
    assert da == soll, "der alte Rest und der eines abgeschossenen Laufs sind weg, der eines laufenden bleibt"


def test_kein_test_schreibt_in_die_werkstatt_des_menschen():
    assert Path(os.environ["FLUTTERBRUECKE_ORDNER"]).parent == Path(tempfile.gettempdir())


def test_ein_geraet_gibt_seine_werkstatt_am_ende_her(tmp_path, monkeypatch):
    """Drei Proben in einem Prozess, wie in einem Plan mit drei Stufen: Es bleibt bei zwei Ordnern für zwei Geräte."""
    monkeypatch.setenv("FLUTTERBRUECKE_ORDNER", str(tmp_path / "werkstatt"))
    (tmp_path / "pubspec.yaml").write_text("name: probe\n", encoding="utf-8")
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: subprocess.CompletedProcess(a, 0, "", ""))
    proben = []
    for _ in range(3):
        geraete = [appprobe.Geraet(tmp_path, f"gibt_her_{i}") for i in range(2)]
        for g in geraete:
            monkeypatch.setattr(g.b, "_flutter", lambda: tmp_path / "flutter")
        proben.append([g.b._bruecke().werkstatt.bereit() for g in geraete])
        for g in geraete:
            g.schluss()
            assert g.b._bruecke().werkstatt.ordner is None
    assert proben[0][0] != proben[0][1], "zugleich hat jedes seine eigene"
    assert proben[1] == proben[2] == proben[0]
