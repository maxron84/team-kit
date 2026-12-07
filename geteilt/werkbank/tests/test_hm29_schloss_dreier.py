"""HM-29: Das Lauf-Schloss ist eine Dateisperre des Betriebssystems — höchstens ein Halter, auch bei
vielen gleichzeitigen Starts; ein toter Halter gibt es von selbst frei; ein abgelehnter Lauf fasst
das Schloss des anderen nicht an."""
import subprocess
import sys
import time

import pytest

import bau
import lmsteuerung


@pytest.fixture
def repo(tmp_path):
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    return tmp_path


def test_zweiter_halter_wird_abgelehnt_und_nennt_die_datei(repo):
    erster, zweiter = bau._Schloss(repo), bau._Schloss(repo)
    erster.nehmen()
    try:
        with pytest.raises(bau.Ablehnung) as fehler:
            zweiter.nehmen()
        assert str(zweiter.pfad) in str(fehler.value)
        assert "anderer bau" in str(fehler.value)
        assert not zweiter.gehalten
        zweiter.freigeben()  # abgelehnt: gibt nichts frei
        with pytest.raises(bau.Ablehnung):
            bau._Schloss(repo).nehmen()  # das Schloss des ersten hält noch
    finally:
        erster.freigeben()
    nach = bau._Schloss(repo)
    nach.nehmen()  # frei, obwohl die Datei liegen bleibt
    nach.freigeben()


def test_vier_gleichzeitige_prozesse_hoechstens_ein_halter(repo):
    code = (
        "import sys, time; sys.path.insert(0, sys.argv[2]); import bau\n"
        "s = bau._Schloss(sys.argv[1])\n"
        "try:\n"
        "    s.nehmen()\n"
        "except bau.Ablehnung:\n"
        "    print('abgelehnt'); sys.exit(0)\n"
        "print('gehalten', flush=True); sys.stdin.readline()\n"  # hält, bis der Test freigibt (HM-31)
    )
    src = str(__import__("pathlib").Path(bau.__file__).parent)
    kinder = [subprocess.Popen([sys.executable, "-c", code, str(repo), src], stdin=subprocess.PIPE,
                               stdout=subprocess.PIPE, text=True) for _ in range(4)]
    try:
        # erste Zeile jedes Kindes = sein Versuch ist entschieden; erst danach gibt der Halter frei
        ersten = [k.stdout.readline().strip() for k in kinder]
    finally:
        for k in kinder:
            k.stdin.close()  # der Halter liest EOF und endet
    for k in kinder:
        k.wait(timeout=60)
    assert ersten.count("gehalten") == 1, ersten
    assert ersten.count("abgelehnt") == 3, ersten


def test_abgelehntes_nehmen_ruft_kein_os_kill(repo, monkeypatch):
    """HM-25: Strg+C in der Konsole — os.kill(pid, 0) bricht unter Windows den Testlauf ab."""
    erster = bau._Schloss(repo)
    erster.nehmen()
    aufrufe = []
    monkeypatch.setattr(bau.os, "kill", lambda *a: aufrufe.append(a))
    try:
        with pytest.raises(bau.Ablehnung):
            bau._Schloss(repo).nehmen()
    finally:
        erster.freigeben()
    frei = bau._Schloss(repo)
    frei.nehmen()
    frei.freigeben()
    assert aufrufe == []


def test_toter_halter_blockiert_nicht(repo):
    kind = subprocess.Popen([sys.executable, "-c",
                             "import sys, time; sys.path.insert(0, sys.argv[2]); import bau\n"
                             "s = bau._Schloss(sys.argv[1]); s.nehmen(); print('ok', flush=True); time.sleep(60)",
                             str(repo), str(__import__("pathlib").Path(bau.__file__).parent)],
                            stdout=subprocess.PIPE, text=True)
    try:
        assert kind.stdout.readline().strip() == "ok"
        with pytest.raises(bau.Ablehnung):
            bau._Schloss(repo).nehmen()
    finally:
        kind.kill()
        kind.wait()
    for _ in range(50):  # das Betriebssystem löst die Sperre nach dem Ende
        s = bau._Schloss(repo)
        try:
            s.nehmen()
            break
        except bau.Ablehnung:
            time.sleep(0.1)
    assert s.gehalten
    s.freigeben()


def test_schloss_nutzt_die_betriebssystem_sperre(repo, monkeypatch):
    aufrufe = []
    echte = lmsteuerung._sperre_nehmen
    monkeypatch.setattr(lmsteuerung, "_sperre_nehmen", lambda p: aufrufe.append(p) or echte(p))
    s = bau._Schloss(repo)
    s.nehmen()
    s.freigeben()
    assert aufrufe == [s.pfad]
