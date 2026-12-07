"""Abnahme K27, Stufe 6 (BL-35): messkern.Karte sammelt im Hintergrund Proben von nvidia-smi (Zeit aus
time.monotonic) und beendet es beim Austritt; ohne nvidia-smi bleibt die Liste leer und fehlt nennt den Grund.
auslagern liest pid, dedizierten und geteilten Grafikspeicher und Rechenzeit aus einer Zeile, nur unter Windows."""
import subprocess
import time

import messkern

ZEILE = "250, 65, 2700, 98, 15000, 16303, Not Active, Not Active, Not Active, Not Active, Not Active"


def _smi(tmp_path):
    smi = tmp_path / "smi.py"
    smi.write_text("import sys, time\n"
                   f"zeile = {ZEILE!r}\n"
                   "while True:\n"
                   "    print(zeile, flush=True)\n"
                   "    if '-l' not in sys.argv:\n"
                   "        break\n"
                   "    time.sleep(0.05)\n", encoding="utf-8")
    return smi


def test_karte_sammelt_proben_und_endet(tmp_path, monkeypatch):
    monkeypatch.setenv("WERKBANK_NVIDIA_SMI", str(_smi(tmp_path)))
    with messkern.Karte() as karte:
        frist = time.monotonic() + 60
        while len(karte.proben) < 3 and time.monotonic() < frist:
            time.sleep(0.05)
    assert len(karte.proben) >= 3 and karte.fehlt is None
    zeit, probe = karte.proben[0]
    assert isinstance(zeit, float) and probe["leistung"] == 250.0 and probe["hitze"] is False
    anzahl = len(karte.proben)
    time.sleep(0.5)
    assert len(karte.proben) == anzahl


def test_ohne_nvidia_smi(tmp_path, monkeypatch):
    monkeypatch.setenv("WERKBANK_NVIDIA_SMI", str(tmp_path / "fehlt" / "nvidia-smi"))
    with messkern.Karte() as karte:
        pass
    assert karte.proben == [] and "nvidia-smi" in karte.fehlt


def test_auslagern_liest_die_zeile(monkeypatch):
    monkeypatch.setattr(messkern, "WINDOWS", True)
    aufrufe = []

    def antwort(text):
        def run(befehl, **_):
            aufrufe.append(befehl)
            return subprocess.CompletedProcess(befehl, 0, stdout=text, stderr="")
        return run

    monkeypatch.setattr(messkern.subprocess, "run", antwort("4242;15170000000;190000000;83000\n"))
    assert messkern.auslagern() == {"pid": 4242, "dediziert": 15170000000, "geteilt": 190000000, "cpu_ms": 83000}
    assert aufrufe[0][:4] == ["powershell", "-NoProfile", "-NonInteractive", "-Command"]
    assert aufrufe[0][4] == messkern.AUSLAGERN and "GPUProcessMemory" in messkern.AUSLAGERN
    for kaputt in ("0;;;\n", "", "1;2;3\n", "a;b;c;d\n"):
        monkeypatch.setattr(messkern.subprocess, "run", antwort(kaputt))
        assert messkern.auslagern() is None, kaputt


def test_auslagern_nur_unter_windows(monkeypatch):
    monkeypatch.setattr(messkern, "WINDOWS", False)
    assert messkern.auslagern() is None
