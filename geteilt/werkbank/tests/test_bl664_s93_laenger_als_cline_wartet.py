"""Skizze H, Welle S93 (Kit-BL-664): Ein Befehl des Beraters, der länger braucht, als Cline ihn laufen lässt.

DER ANLASS (2026-12-28, nachts)
    Das Briefing schickt den Berater bei einem gemeldeten Absturz zur App-Probe. Sie braucht 12 bis 47 Sekunden,
    höchstens 90; Cline beendet jeden seiner Befehle nach 30 („Command timed out“).
    (1) Der Befehl wartet höchstens 20 s. Ist der Lauf dann fertig, kommt sein Ergebnis wie sonst auch.
    (2) Sonst sagt er, dass derselbe Befehl noch einmal zu fahren ist, und der hängt sich an denselben Lauf.
    (3) Hat sich der Code geändert, beginnt ein neuer Lauf; ein alter bringt kein Ergebnis mehr.
    (4) Im Terminal des Menschen läuft er in einem Stück.
"""
import os
import subprocess
import sys
import time
from pathlib import Path

import absturzprobe
import langlauf
import pytest
import werkbank

KIT = Path(langlauf.__file__).resolve().parents[2]


@pytest.fixture
def ort(tmp_path, monkeypatch):
    monkeypatch.delenv("WERKBANK_NOTIZEN", raising=False)
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "main.dart").write_text("void main() {}\n", encoding="utf-8")
    return tmp_path


def _befehl(ort, dauer, code=6, aus="Grüße: 1 Fehler\n", fehler=""):
    """Ein Programm, das sich je Lauf einmal in laeufe.txt einträgt, dauer Sekunden rechnet und dann antwortet."""
    return [sys.executable, "-B", "-c",
            f"import sys, time\nopen({str(ort / 'laeufe.txt')!r}, 'a').write('x')\ntime.sleep({dauer})\n"
            f"sys.stdout.reconfigure(encoding='utf-8')\nprint({aus!r}, end='')\nprint({fehler!r}, end='', "
            f"file=sys.stderr)\nsys.exit({code})"]


def _laeufe(ort):
    return len((ort / "laeufe.txt").read_text()) if (ort / "laeufe.txt").is_file() else 0


def _bis(tun, frist=15):
    ende = time.monotonic() + frist
    while not tun():
        assert time.monotonic() < ende, "zu lange gewartet"
        time.sleep(0.05)


def _abholen(ort):
    """Der Lauf ist hier ein Kind dieses Prozesses; bei Cline ist der Befehl, der ihn startete, längst zu Ende."""
    if os.name != "nt":
        os.waitpid(langlauf._lies(ort / "notizen" / "laeufe" / "probe.json")["pid"], 0)


def test_ein_kurzer_lauf_antwortet_wie_sonst_auch(ort):
    erwartet = (6, "Grüße: 1 Fehler\n", "Hinweis\n")
    assert langlauf.fahre(ort, "probe", _befehl(ort, 0, fehler="Hinweis\n"), 15) == erwartet
    assert list((ort / "notizen" / "laeufe").iterdir()) == [], "nichts bleibt liegen"


def test_ein_langer_lauf_kommt_in_stuecken(ort):
    code, satz, fehler = langlauf.fahre(ort, "probe", _befehl(ort, 2), 0.3)
    assert (code, fehler) == (7, "") and "Läuft noch" in satz and "denselben Befehl gleich noch einmal" in satz
    assert langlauf.fahre(ort, "probe", _befehl(ort, 2), 0.3)[0] == 7, "derselbe Lauf, immer noch"
    assert langlauf.fahre(ort, "probe", _befehl(ort, 2), 15) == (6, "Grüße: 1 Fehler\n", "")
    assert _laeufe(ort) == 1, "es war ein einziger Lauf"


def test_was_inzwischen_fertig_wurde_kommt_sofort(ort):
    assert langlauf.fahre(ort, "probe", _befehl(ort, 0.5), 0)[0] == 7
    _bis(lambda: list((ort / "notizen" / "laeufe").glob("probe-*.fertig")))
    _abholen(ort)
    assert langlauf.fahre(ort, "probe", _befehl(ort, 0.5), 0) == (6, "Grüße: 1 Fehler\n", "")
    assert _laeufe(ort) == 1
    langlauf.fahre(ort, "probe", _befehl(ort, 0), 15)
    assert _laeufe(ort) == 2, "abgeholt ist abgeholt: der nächste Aufruf fährt neu"


def test_mit_neuem_code_beginnt_ein_neuer_lauf(ort):
    """Der alte wird erst fertig, während der neue noch rechnet: Sein Ergebnis gilt nicht mehr."""
    assert langlauf.fahre(ort, "probe", _befehl(ort, 1, aus="alt"), 0)[0] == 7
    (ort / "src" / "main.dart").write_text("void main() {;\n", encoding="utf-8")  # gleich lang
    assert langlauf.fahre(ort, "probe", _befehl(ort, 3, aus="neu"), 0)[0] == 7
    _bis(lambda: list((ort / "notizen" / "laeufe").glob("probe-*.fertig")))
    assert langlauf.fahre(ort, "probe", _befehl(ort, 0, aus="neuer"), 0.3)[0] == 7, "nie das des alten"
    assert langlauf.fahre(ort, "probe", _befehl(ort, 0, aus="neuer"), 15) == (6, "neu", "")
    assert langlauf.fahre(ort, "probe", _befehl(ort, 0, aus="danach"), 15) == (6, "danach", "")
    assert list((ort / "notizen" / "laeufe").iterdir()) == [], "auch das des alten ist weg"


@pytest.mark.parametrize("was", ["src/logik/neu.dart", ".ralph-plan"])
def test_der_stand_ist_der_code_und_die_kaskade(ort, was):
    vorher = langlauf.stand(ort)
    assert vorher == langlauf.stand(ort)
    (ort / "tests").mkdir()
    (ort / "tests" / "test_x.py").write_text("x", encoding="utf-8")
    assert langlauf.stand(ort) == vorher, "Tests und Notizen ändern an der App nichts"
    (ort / was).parent.mkdir(exist_ok=True)
    (ort / was).write_text("y", encoding="utf-8")
    assert langlauf.stand(ort) != vorher


def test_ein_lauf_der_verschwand_haelt_niemanden_auf(ort):
    """Der Rechner ging aus, bevor er fertig war."""
    assert langlauf.fahre(ort, "probe", _befehl(ort, 60), 0)[0] == 7
    _bis(lambda: _laeufe(ort))
    pid = langlauf._lies(ort / "notizen" / "laeufe" / "probe.json")["pid"]
    os.killpg(pid, 9) if os.name != "nt" else os.kill(pid, 9)
    _abholen(ort)
    assert langlauf.fahre(ort, "probe", _befehl(ort, 0), 15)[0] == 6
    assert _laeufe(ort) == 2


def test_ein_lauf_ohne_ergebnis_sagt_es(ort, monkeypatch):
    monkeypatch.setattr(langlauf, "__file__", str(ort / "gibt-es-nicht.py"))
    ohne = "werkbank: probe: der Lauf endete ohne Ergebnis"
    assert langlauf.fahre(ort, "probe", _befehl(ort, 0), 15) == (1, "", ohne)


@pytest.mark.parametrize("lauf, lebt", [
    ({}, False), ({"beginn": 0, "pid": os.getpid()}, False), ({"beginn": time.time() + 60, "pid": os.getpid()}, True),
    ({"beginn": time.time() + 60}, os.name == "nt"), ({"beginn": time.time() + 60, "pid": 2 ** 40}, os.name == "nt"),
])
def test_wer_noch_lebt(lauf, lebt):
    assert langlauf._lebt(lauf) is lebt


def test_eine_kaputte_notiz_ist_keine(ort):
    ordner = ort / "notizen" / "laeufe"
    ordner.mkdir(parents=True)
    (ordner / "probe.json").write_text("{", encoding="utf-8")
    (ordner / "probe-None.fertig").write_text("[1]", encoding="utf-8")
    assert langlauf.fahre(ort, "probe", _befehl(ort, 0), 15)[0] == 6


# --- das Verb ------------------------------------------------------------------------------------------------------

def test_im_terminal_und_mit_ganz_laeuft_es_in_einem_stueck(ort, monkeypatch):
    monkeypatch.setattr(langlauf, "fahre", lambda *a, **k: pytest.fail("in Stücken"))
    assert langlauf.verb(ort, "absturzprobe", lambda: 6, ganz=True) == 6
    monkeypatch.setattr(langlauf, "im_terminal", lambda: True)
    assert langlauf.verb(ort, "absturzprobe", lambda: 0) == 0


@pytest.mark.parametrize("ergebnis, aus, fehler", [
    ((6, "App-Probe: 1 Fehler\n", ""), "App-Probe: 1 Fehler\n", ""),
    ((3, "", "werkbank: noch keine App"), "", "werkbank: noch keine App\n"),
    ((7, langlauf.NOCH.format(s=20), ""), langlauf.NOCH.format(s=20) + "\n", ""),
])
def test_sonst_in_stuecken(ort, monkeypatch, capsys, ergebnis, aus, fehler):
    befehle = []
    monkeypatch.setattr(langlauf, "im_terminal", lambda: False)
    monkeypatch.setattr(langlauf, "fahre", lambda w, n, b: befehle.append((w, n, b[2:])) or ergebnis)
    assert langlauf.verb(ort, "absturzprobe", lambda: pytest.fail("in einem Stück")) == ergebnis[0]
    assert tuple(capsys.readouterr()) == (aus, fehler)
    assert befehle == [(ort, "absturzprobe", [str(Path(werkbank.__file__).resolve()), "absturzprobe", "--ganz"])]


def test_die_probe_geht_ueber_diesen_weg(ort, monkeypatch):
    """werkbank.py absturzprobe, wie der Berater es fährt: ohne Terminal; der Lauf selbst fährt mit --ganz."""
    monkeypatch.chdir(ort)
    gesehen = []
    monkeypatch.setattr(langlauf, "im_terminal", lambda: False)
    monkeypatch.setattr(langlauf, "fahre", lambda w, n, b: gesehen.append(n) or (6, "", ""))
    monkeypatch.setattr(absturzprobe, "main", lambda w: gesehen.append(w) or 3)
    monkeypatch.setattr(sys, "argv", ["werkbank.py", "absturzprobe"])
    assert werkbank.main() == 6
    monkeypatch.setattr(sys, "argv", ["werkbank.py", "absturzprobe", "--ganz"])
    assert werkbank.main() == 3
    assert gesehen == ["absturzprobe", ort]


def test_der_ganze_weg_ohne_attrappe(tmp_path):
    """Ein leerer Ordner: Die Probe sagt, dass es nichts zu prüfen gibt, mit demselben Exit-Code wie in einem Stück."""
    umgebung = {k: v for k, v in os.environ.items() if not k.startswith(("WERKBANK_", "TEAM_", "CLAUDE"))}
    befehl = [sys.executable, "-B", str(Path(werkbank.__file__).resolve()), "absturzprobe"]
    r, ganz = (subprocess.run([*befehl, *mehr], cwd=tmp_path, env=umgebung, capture_output=True, text=True,
                              encoding="utf-8", timeout=60) for mehr in ([], ["--ganz"]))
    assert (r.returncode, r.stdout, r.stderr) == (ganz.returncode, ganz.stdout, ganz.stderr) and r.returncode == 3


def test_die_frist_passt_zu_cline_und_das_briefing_kennt_sie():
    assert langlauf.WARTE_S + 5 < 30
    pfad = KIT / "bootstrap" / "consultant.md"
    if not pfad.is_file():
        pytest.skip("nur im Kit")
    text = " ".join(pfad.read_text(encoding="utf-8").split())
    assert "werkbank.py absturzprobe`" in text
    assert "Sagt es „Läuft noch“, fährst du denselben Befehl gleich noch einmal" in text
