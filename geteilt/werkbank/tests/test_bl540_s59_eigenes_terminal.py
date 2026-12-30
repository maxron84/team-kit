"""Skizze H, Welle S59 (Kit-BL-540): Der Berater zieht von selbst in tmux, und Cline startet ihn nur in seinem Terminal.

DER ANLASS (2026-12-20)
    Im nächsten Feld des local kit lief der Berater in einem Terminal von VSCodium ohne tmux. Nach 30 Minuten ohne
    Anfrage beendete er sich und versprach, die nächste Nachricht in Cline starte ihn wieder; ohne tmux tippte der
    Hook nichts, Cline zeigte „Aborted“. Der Owner: „Problem, consultant startet HIER im terminal und nicht in seinem
    eigenen drüben!“ und „Problem behoben, lag daran dass tmux nicht lief, sollte aber nicht so sein.“ Seine Wahl:
    „2A“ — der Berater startet sich selbst in tmux, im selben Terminal, mit demselben Befehl; er merkt sich sein
    Terminal, und Cline startet ihn nur dort neu.

WAS HIER GEPRUEFT WIRD
    (1) Berater und Hook nennen dieselbe Sitzung berater-<Ordner>; der Berater merkt seinen Bereich, ohne tmux nicht.
    (2) umzug: wann er umzieht und mit welcher Befehlszeile (neue Sitzung im Ordner, Umgebung ohne Geheimnisse), und
        dass er sich an eine Sitzung hängt, die es schon gibt, und dort den Befehl tippt, wenn eine Shell wartet.
    (3) Der Hook tippt nur in den gemerkten Bereich oder in die Sitzung des Beraters, nie in einen anderen freien
        Bereich des Projekts, auch mit echtem tmux. Seit Welle S62 (Kit-BL-548) gilt, wenn keins von beiden
        erreichbar ist, das einzige Terminal mit tmux im Projekt als seins
        (test_bl548_s62_das_einzige_terminal_mit_tmux.py).
    (4) Ohne tmux verspricht der Berater beim Ende nicht mehr, dass Cline ihn wieder startet; werkbank.py consultant
        zieht um (exec) oder merkt sich den Bereich; die Anleitung sagt es.
"""
import json
import os
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

import berater_terminal
import cline_hook
import consultant
import werkbank
from test_bl451_s28_berater_startet import (_Attrappen, _bereich, _bildschirm, _echtes_tmux, _freier_port, _hook,
                                            _projekt)
from test_bl507_bl512_s50_was_die_handabnahme_von_k11_zeigte import sitzung  # noqa: F401 (Fixture für lokal)
from test_bl513_bl515_s51_was_der_lauf_von_k12_zeigte import lokal  # noqa: F401 (Fixture)

pytestmark = pytest.mark.skipif(sys.platform == "win32", reason="tmux gibt es unter Windows nicht")
WURZEL = Path(__file__).resolve().parents[3]
TMUX_ATTRAPPE = r'''
import json, sys
from pathlib import Path
k = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
args = sys.argv[2:]
with open(k["log"], "a", encoding="utf-8") as log:
    log.write(json.dumps(args) + "\n")
if args[:1] == ["has-session"]:
    sys.exit(0 if k["da"] else 1)
if args[:1] == ["list-panes"]:
    print(k.get("bereiche", ""))
sys.exit(0)
'''


def _attrappe(tmp_path, da, bereiche=""):
    """Eine Attrappe von tmux für umzug: has-session nach da, list-panes mit bereiche; liefert (Umgebung, Log)."""
    (tmp_path / "tmux.py").write_text(TMUX_ATTRAPPE, encoding="utf-8")
    log = tmp_path / "tmux.log"
    (tmp_path / "tmux.json").write_text(json.dumps({"log": str(log), "da": da, "bereiche": bereiche}),
                                        encoding="utf-8")
    tmux = shlex.join([sys.executable, str(tmp_path / "tmux.py"), str(tmp_path / "tmux.json")])
    return {"WERKBANK_TMUX": tmux, "PATH": os.environ.get("PATH", ""), "SHELL": "/bin/bash"}, log


@pytest.fixture
def attrappen(tmp_path):
    a = _Attrappen(tmp_path)
    yield a
    a.weg()


def _merken(projekt, umgebung, bereich):
    """Schreibt den gemerkten Bereich dorthin, wo der Hook mit dieser Umgebung ihn sucht."""
    pfad = cline_hook.bereich_datei(projekt, umgebung)
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_text(bereich + "\n", encoding="utf-8")


def _aufrufe(log):
    return [json.loads(z) for z in log.read_text(encoding="utf-8").splitlines()] if log.is_file() else []


# --- (1) Sitzung und Bereich ----------------------------------------------------------------------------------------

@pytest.mark.parametrize("ordner, name", [("meine-liga", "berater-meine-liga"), ("a.b c:d", "berater-a-b-c-d"),
                                          ("haus_assistent", "berater-haus_assistent")])
def test_berater_und_hook_nennen_dieselbe_sitzung(tmp_path, ordner, name):
    wurzel = tmp_path / ordner
    wurzel.mkdir()
    assert berater_terminal.sitzung(wurzel) == cline_hook.sitzung(wurzel) == name


def test_der_berater_merkt_seinen_bereich_nur_in_tmux(tmp_path, monkeypatch):
    monkeypatch.delenv("WERKBANK_NOTIZEN", raising=False)
    umgebung = {"TMUX": "/tmp/tmux-1000/default,1,0", "TMUX_PANE": "%7"}
    assert berater_terminal.merken(tmp_path, umgebung) == "%7"
    assert (tmp_path / "notizen" / "consultant" / "bereich").read_text(encoding="utf-8") == "%7\n"
    assert cline_hook.gemerkt(tmp_path) == "%7"
    assert berater_terminal.merken(tmp_path, {}) is None
    # Seit Welle S62 (Kit-BL-548) vermerkt er ohne tmux genau das, statt die Datei zu löschen: Dann rät der Hook nicht.
    assert cline_hook.gemerkt(tmp_path) == "" and cline_hook.merkzettel(tmp_path) == cline_hook.OHNE_TMUX


# --- (2) der Umzug --------------------------------------------------------------------------------------------------

def test_wann_er_bleibt(tmp_path):
    umgebung, _ = _attrappe(tmp_path, da=False)
    assert berater_terminal.bleibt(dict(umgebung, TMUX="x"), True) == "tmux"
    assert berater_terminal.bleibt(dict(umgebung, WERKBANK_OHNE_TMUX="1"), True) == "abgeschaltet"
    assert berater_terminal.bleibt(umgebung, False) == "kein terminal"
    assert berater_terminal.bleibt({"WERKBANK_TMUX": str(tmp_path / "fehlt" / "tmux")}, True) == "fehlt"
    assert berater_terminal.bleibt(umgebung, True) is None
    assert "apt install tmux" in berater_terminal.hinweis("fehlt") and berater_terminal.hinweis("tmux") == ""


def test_ohne_sitzung_zieht_er_in_eine_neue_im_ordner(tmp_path):
    umgebung, log = _attrappe(tmp_path, da=False)
    umgebung.update(WERKBANK_URL="http://127.0.0.1:1234", WERKBANK_API_SCHLUESSEL="geheim", TEAM_PLAN_ORDNER="plans",
                    OPENROUTER_API_KEY="geheim", HOME="/home/x")
    wurzel = tmp_path / "projekt"
    wurzel.mkdir()
    argv = berater_terminal.umzug(wurzel, ["consultant"], umgebung, terminal=True, laeuft=False)
    tmux = shlex.split(umgebung["WERKBANK_TMUX"])
    werkbank_py = str(Path(berater_terminal.__file__).resolve().parent / "werkbank.py")
    assert argv == [*tmux, "new-session", "-s", "berater-projekt", "-c", str(wurzel.resolve()),
                    "-e", "TEAM_PLAN_ORDNER=plans", "-e", f"WERKBANK_TMUX={umgebung['WERKBANK_TMUX']}",
                    "-e", "WERKBANK_URL=http://127.0.0.1:1234",
                    f"{shlex.join([sys.executable, werkbank_py, 'consultant'])}; exec /bin/bash"], argv
    assert "geheim" not in " ".join(argv), "kein Schlüssel in der Befehlszeile von tmux"
    assert _aufrufe(log) == [["has-session", "-t", "=berater-projekt"]]


def test_eine_sitzung_mit_wartender_shell_bekommt_den_befehl(tmp_path):
    shell = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
    try:
        umgebung, log = _attrappe(tmp_path, da=True, bereiche=f"%3\t{shell.pid}\tbash")
        argv = berater_terminal.umzug(tmp_path, ["consultant"], umgebung, terminal=True, laeuft=False)
    finally:
        shell.kill()
        shell.wait()
    assert argv[-3:] == ["attach-session", "-t", "=" + berater_terminal.sitzung(tmp_path)], argv
    aufrufe = _aufrufe(log)
    assert ["send-keys", "-t", "%3", "-l", cline_hook.BEFEHL] in aufrufe
    assert ["send-keys", "-t", "%3", "Enter"] in aufrufe


def test_laeuft_der_berater_schon_haengt_er_sich_nur_an(tmp_path):
    umgebung, log = _attrappe(tmp_path, da=True, bereiche="%3\t1\tpython3")
    argv = berater_terminal.umzug(tmp_path, ["consultant"], umgebung, terminal=True, laeuft=True)
    assert argv[-3:] == ["attach-session", "-t", "=" + berater_terminal.sitzung(tmp_path)]
    assert not [a for a in _aufrufe(log) if a[:1] == ["send-keys"]]


# --- (3) der Hook tippt nur ins Terminal des Beraters --------------------------------------------------------------

def test_ein_fremdes_freies_terminal_bekommt_nichts(tmp_path, attrappen):
    """Im Projekt wartet eine Shell, in der der Mensch arbeitet; sie gehört nicht dem Berater, und sein Terminal ist
    belegt (seit Welle S62: Ohne seins gälte das einzige Terminal mit tmux im Projekt als seins, Kit-BL-548)."""
    projekt = _projekt(tmp_path)
    attrappen.bereiche(_bereich(1, attrappen.shell("lauscher"), projekt, sitzung="3"),
                       _bereich(2, attrappen.shell("belegt"), projekt, aktiv=0))
    antwort, _, _ = _hook(projekt, attrappen.umgebung(WERKBANK_SPERRE=str(tmp_path / "sperre.lock")))
    assert antwort["cancel"] is True and attrappen.getippt() == []


def test_der_gemerkte_bereich_bekommt_den_befehl(tmp_path, attrappen):
    projekt = _projekt(tmp_path)
    _merken(projekt, attrappen.umgebung(), "%2")
    attrappen.bereiche(_bereich(1, attrappen.shell("laedt"), projekt),
                       _bereich(2, attrappen.shell("lauscher"), projekt, sitzung="3", aktiv=0))
    antwort, fehler, _ = _hook(projekt, attrappen.umgebung(WERKBANK_SPERRE=str(tmp_path / "sperre.lock")))
    assert antwort["cancel"] is False and "in tmux %2" in fehler, fehler
    assert [a[a.index("-t") + 1] for a in attrappen.getippt()] == ["%2", "%2"]


def test_ist_der_gemerkte_bereich_belegt_bekommt_kein_anderer_den_befehl(tmp_path, attrappen):
    projekt = _projekt(tmp_path)
    _merken(projekt, attrappen.umgebung(), "%2")
    attrappen.bereiche(_bereich(1, attrappen.shell("lauscher"), projekt),
                       _bereich(2, attrappen.shell("belegt"), projekt))
    antwort, _, _ = _hook(projekt, attrappen.umgebung(WERKBANK_SPERRE=str(tmp_path / "sperre.lock")))
    assert antwort["cancel"] is True and attrappen.getippt() == []


def test_gibt_es_den_gemerkten_bereich_nicht_mehr_gilt_die_sitzung(tmp_path, attrappen):
    projekt = _projekt(tmp_path)
    _merken(projekt, attrappen.umgebung(), "%9")
    attrappen.bereiche(_bereich(1, attrappen.shell("lauscher"), projekt, sitzung="3"),
                       _bereich(2, attrappen.shell("lauscher"), projekt, aktiv=0))
    antwort, fehler, _ = _hook(projekt, attrappen.umgebung(WERKBANK_SPERRE=str(tmp_path / "sperre.lock")))
    assert antwort["cancel"] is False and "in tmux %2" in fehler, fehler


@pytest.mark.skipif(shutil.which("tmux") is None, reason="tmux fehlt")
def test_mit_echtem_tmux_bleibt_ein_fremdes_terminal_unberuehrt(tmp_path):
    projekt = _projekt(tmp_path)
    tmux, umgebung, weg = _echtes_tmux(projekt, _freier_port(), sitzung="arbeit")
    _merken(projekt, umgebung, cline_hook.OHNE_TMUX)  # seit Welle S62: sonst gälte das einzige Terminal als seins
    try:
        antwort, _, _ = _hook(projekt, dict(umgebung, WERKBANK_TMUX=shlex.join(tmux),
                                            WERKBANK_SPERRE=str(tmp_path / "sperre.lock")))
        assert antwort["cancel"] is True
        assert "consultant" not in _bildschirm(tmux, umgebung, "arbeit")
    finally:
        weg()


# --- (4) Meldung, Verb und Anleitung --------------------------------------------------------------------------------

def test_ohne_tmux_verspricht_er_keinen_neustart(tmp_path, lokal):  # noqa: F811 (lokal ist eine Fixture)
    def leerlauf():
        raise consultant.Leerlauf("30 Minuten ohne Anfrage")

    _, text = consultant.lauf(tmp_path, warten=leerlauf)
    assert "Deine nächste Nachricht in Cline startet ihn wieder" not in text
    assert ("Ohne tmux startet Cline ihn nicht von selbst: Starte ihn hier mit demselben Befehl, dann schick die "
            "Nachricht noch einmal (Kit-BL-540).") in text


def test_das_verb_zieht_um_oder_merkt_den_bereich(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    gerufen = []

    class Exec(Exception):
        pass

    def execvp(name, argv):
        gerufen.append(argv)
        raise Exec()

    monkeypatch.setattr(berater_terminal, "umzug", lambda wurzel, argv: ["tmux", "new-session", "-s", "x"])
    monkeypatch.setattr(werkbank.os, "execvp", execvp)
    with pytest.raises(Exec):
        werkbank._consultant()
    assert gerufen == [["tmux", "new-session", "-s", "x"]]
    assert "zieht in tmux um, Sitzung berater-" in capsys.readouterr().out
    monkeypatch.setattr(berater_terminal, "umzug", lambda wurzel, argv: None)
    monkeypatch.setenv("TMUX", "/tmp/tmux-1000/default,1,0")
    monkeypatch.setenv("TMUX_PANE", "%5")
    monkeypatch.setattr(werkbank.consultant, "lauf", lambda wurzel: (0, "consultant beendet"))
    assert werkbank._consultant() == 0
    assert cline_hook.bereich_datei(tmp_path).read_text(encoding="utf-8") == "%5\n"


def test_die_anleitung_sagt_es():
    howto = WURZEL / "doku" / "howto-lokal-mit-cline.md"
    if not howto.is_file():
        pytest.skip("Die Anleitung liegt nur im Kit.")
    text = " ".join(howto.read_text(encoding="utf-8").split())
    for satz in ("Lass dieses Terminal laufen: Es ist das Terminal des Beraters. Zuerst zieht der Befehl darin in tmux "
                 "um, in die Sitzung `berater-NAME`",
                 "Zum Ausprobieren nimmst du ein zweites Terminal.",
                 "| Unter Linux tmux, damit Cline den Berater wieder starten kann; unter Windows brauchst du es "
                 "nicht | `tmux -V` |"):
        assert satz in text, satz
