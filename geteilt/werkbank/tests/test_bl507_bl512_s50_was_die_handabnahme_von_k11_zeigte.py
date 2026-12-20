"""Welle S50 (Kit-BL-507 bis Kit-BL-512): was die Handabnahme von Kaskade 11 in `Feld K` zeigte. Der Owner am
2026-12-18: „Bitte analysiere den letzten Lauf, besonders am Schluss besteht der Consultant auf eine Tatsache, die so
nicht wahr ist.“

Für die Handabnahme beendete der Owner den Berater; das Kit entlud dabei das Modell und stoppte den Server von LM
Studio, den es gestartet hatte. Was er danach ausprobierte, fand LM Studio aus. Seine nächste Nachricht startete den
Berater neu; der fand LM Studio wieder an, lud das Modell ein zweites Mal, und neben seinem passte keins auf die Karte
(cudaMalloc failed: out of memory, SIGABRT). Diese Meldung nannte er dreimal als Ursache dessen, was der Owner sah,
auch als der Owner es ihm noch einmal erklärte.
(1) Kit-BL-507: Die erste Anfrage nach dem Start sagt dem Berater, wie LM Studio bis eben war.
(2) Kit-BL-508: LM Studio steuert nur das Kit. Fährt der Berater einen Befehl, der ein Modell lädt oder entlädt oder
    den Server startet oder stoppt, sagt ihm die nächste Anfrage, dass er das nicht tut und was die Meldung heißt.
(3) Kit-BL-509: Was der Mensch von seinem eigenen Lauf berichtet, ist die Tatsache (Briefing).
(4) Kit-BL-510: Die Antwort der Handabnahme ist alles, was der Mensch seit der Vorlage schreibt; sagt eine Nachricht
    nach seinem Buchstaben, dass etwas nicht geht, ist es B. Der Berater hatte A eingetragen.
(5) Kit-BL-511: Schritt 1 rief ein Skript mit ./ auf, das nicht ausführbar ist; die Prüfung der Schritte erkennt das.
(6) Kit-BL-512: Fährt der Berater pytest selbst, sagt ihm die nächste Anfrage: werkbank.py suite (Kit-BL-502).
"""
import json
import sys
from pathlib import Path

import pytest

import consultant
import handabnahme
import lmsteuerung
import lmzeiten
from modellwahl import MODELL_GROSS
from test_bl430_s19_berater import MIT_TEXT, _gespraech, _strom
from test_bl487_s43_handabnahme import _antworten, _kaskade, _stand


@pytest.fixture(autouse=True)
def _programm_mit_modell(monkeypatch):
    """Welle S61 (Kit-BL-545): Die Zeiten ohne LM Studio gibt das Kit nur für ein Programm, das ein Modell anspricht;
    das Feld dieser Tests war so eins."""
    monkeypatch.setattr(lmzeiten, "programm_nutzt_modell", lambda wurzel: True)

WURZEL = Path(__file__).resolve().parents[3]
LADEN = ("cd /home/x/projekt && curl -s --max-time 8 -X POST http://localhost:1234/api/v1/models/load -H "
         "'Content-Type: application/json' -d '{\"model\":\"lokal/qwen3.8-27b-gsq-rco-72k\"}' | head -c 400; echo")


# --- Kit-BL-507: wie LM Studio bis eben war ---------------------------------------------------------------------------

class _Sitzung:
    """Wie lmsteuerung.Sitzung nach dem Eintritt: server_gestartet, vorher (geladen, nicht vom Kit) und benutzt (vom
    Kit geladen und noch da), aus lage."""
    lage = {}

    def __init__(self, url=None, **_):
        self.url, self.modelle = url, []
        self.server_gestartet, self.vorher, self.benutzt = False, set(), []

    def __enter__(self):
        self.server_gestartet = _Sitzung.lage["server_gestartet"]
        self.vorher, self.benutzt = set(_Sitzung.lage["vorher"]), list(_Sitzung.lage["benutzt"])
        return self

    def __exit__(self, *a):
        return False

    def modell(self, schluessel):
        self.modelle.append(schluessel)
        return 0.0

    def abbruch(self):
        pass


@pytest.fixture
def sitzung(monkeypatch):
    _Sitzung.lage = {"server_gestartet": False, "vorher": set(), "benutzt": []}
    monkeypatch.setattr(lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(lmsteuerung, "HOSTER", "lmstudio")
    return _Sitzung


@pytest.mark.parametrize("lage, anfang", [
    ({"server_gestartet": True, "vorher": set(), "benutzt": []}, {"server_aus": True, "ohne_modell": True}),
    ({"server_gestartet": False, "vorher": set(), "benutzt": []}, {"server_aus": False, "ohne_modell": True}),
    ({"server_gestartet": False, "vorher": {"anderes"}, "benutzt": []}, {"server_aus": False, "ohne_modell": False}),
    ({"server_gestartet": False, "vorher": set(), "benutzt": [MODELL_GROSS]},
     {"server_aus": False, "ohne_modell": False}),
])
def test_der_halter_merkt_wie_lm_studio_beim_start_war(sitzung, lage, anfang):
    sitzung.lage = lage
    with consultant._Halter("http://x", MODELL_GROSS) as halter:
        assert halter.anfang == anfang
        sitzung.lage = {"server_gestartet": False, "vorher": {MODELL_GROSS}, "benutzt": []}
        halter.frei()
        halter.wieder()
        assert halter.anfang == anfang, "es zählt der Start, nicht die Rückkehr nach einem Lauf"


def test_mit_einem_anderen_server_oder_einer_alten_attrappe_kein_anfang(sitzung, monkeypatch):
    monkeypatch.setattr(lmsteuerung, "HOSTER", "vllm")
    with consultant._Halter("http://x", MODELL_GROSS) as halter:
        assert halter.anfang is None
    monkeypatch.setattr(lmsteuerung, "HOSTER", "lmstudio")
    monkeypatch.setattr(lmsteuerung, "Sitzung", type("Alt", (), {"__init__": lambda self, url=None, **_: None,
                                                                "__enter__": lambda self: self,
                                                                "__exit__": lambda self, *a: False,
                                                                "modell": lambda self, s: 0.0}))
    with consultant._Halter("http://x", MODELL_GROSS) as halter:
        assert halter.anfang is None, "eine Attrappe ohne server_gestartet sagt nichts"


def test_der_hinweis_sagt_wie_lm_studio_bis_eben_war():
    assert consultant.lm_studio_vorher({"server_aus": True, "ohne_modell": True}) == consultant.LM_STUDIO_AUS
    assert consultant.lm_studio_vorher({"server_aus": False, "ohne_modell": True}) == consultant.OHNE_MODELL
    assert consultant.lm_studio_vorher({"server_aus": False, "ohne_modell": False}) is None
    assert consultant.lm_studio_vorher(None) is None
    assert consultant.LM_STUDIO_AUS == (
        "[Hinweis des Kits] Bis eben lief LM Studio nicht (Kit-BL-507): Für dich hat das Kit den Server gestartet und "
        "dein Modell geladen; beendet der Mensch dich oder endest du nach 30 Minuten ohne Anfrage von selbst "
        "(Kit-BL-514), entlädt es das Modell und stoppt den Server wieder. Hat er in der Zeit ein Programm "
        "ausprobiert, das LM Studio braucht, fand es weder Server noch Modell. Das siehst du nicht nach: Solange du "
        "läufst, ist LM Studio an und dein Modell geladen. Was er von seinem Lauf berichtet, ist die Tatsache.")
    assert "fand es den Server, aber kein Modell" in consultant.OHNE_MODELL


@pytest.mark.parametrize("lage, hinweise", [
    ({"server_gestartet": True, "vorher": set(), "benutzt": []}, [consultant.NEU_GESTARTET, consultant.LM_STUDIO_AUS]),
    ({"server_gestartet": False, "vorher": set(), "benutzt": []}, [consultant.NEU_GESTARTET, consultant.OHNE_MODELL]),
    ({"server_gestartet": False, "vorher": {MODELL_GROSS}, "benutzt": []}, [consultant.NEU_GESTARTET]),
])
def test_die_erste_anfrage_nach_dem_start_sagt_es(tmp_path, sitzung, monkeypatch, kaefig_attrappe, lage, hinweise):
    monkeypatch.setattr(consultant, "PORT", 0)
    monkeypatch.setattr(consultant, "CLINE", tmp_path / "cline" / "globalState.json")
    sitzung.lage = lage
    gesehen = {}
    echt = consultant._fahrer_anbinden

    def anbinden(server, fahrer, wurzel):
        gesehen["fahrer"] = fahrer
        return echt(server, fahrer, wurzel)

    def strg_c():
        raise KeyboardInterrupt

    monkeypatch.setattr(consultant, "_fahrer_anbinden", anbinden)
    assert consultant.lauf(tmp_path, warten=strg_c)[0] == 0
    assert gesehen["fahrer"].hinweise_abholen() == hinweise


# --- Kit-BL-508 und BL-512: was der Berater fährt -------------------------------------------------------------------

@pytest.mark.parametrize("zeile", [
    LADEN,
    "KEY='m'; curl -s -X POST -d '{\"instance_id\":\"'$KEY'\"}' http://localhost:1234/api/v1/models/unload",
    "echo '--- Lade-Test ---'; time curl -s --max-time 90 -X POST http://127.0.0.1:1234/api/v1/models/load",
    "if [ \"$n\" = \"0\" ]; then curl -s -X POST http://localhost:1234/api/v1/models/load; fi",
    "curl -s -X PUT http://localhost:1234/v1/models/lokal/x/load -d '{}'",
    "lms unload --all",
    "lms load lokal/x --yes",
    "env -u OPENROUTER_API_KEY lms server stop",
    "lms server start --port 1234",
])
def test_der_waechter_erkennt_was_lm_studio_steuert(zeile):
    assert consultant.steuert_lm_studio(zeile), zeile


@pytest.mark.parametrize("zeile", [
    "curl -s --max-time 6 http://localhost:1234/api/v1/models | head -c 300",
    "curl -s http://localhost:1234/v1/models",
    "grep -rn 'models/load' tests/ src/",
    "lms ps",
    "lms ls",
    "curl -s http://probe.example/api/v1/models/load",
    "python3 team/werkbank/werkbank.py stand; echo \"Exit $?\"",
])
def test_lesen_steuert_nichts(zeile):
    assert not consultant.steuert_lm_studio(zeile), zeile


@pytest.mark.parametrize("zeile, faehrt", [
    ("cd /home/x/projekt && python3 -m pytest -q tests 2>&1 | tail -2", True),
    ("cd /tmp && python3 -m pytest -q /home/x/projekt/tests 2>&1 | tail -2", True),
    ("pytest -q tests/test_a.py", True),
    ("python3 -I -m pytest tests", True),
    ("py -m pytest tests", True),
    ("python3 team/werkbank/werkbank.py suite; echo \"Exit $?\"", False),
    ("grep -n pytest AGENTS.md", False),
    ("ls tests | grep pytest", False),
])
def test_der_waechter_erkennt_pytest(zeile, faehrt):
    assert consultant.faehrt_pytest(zeile) is faehrt, zeile


def test_die_befehle_kommen_aus_den_werkzeugaufrufen():
    lage = {"aufrufe": [("run_commands", json.dumps({"commands": ["a", "b"]})),
                        ("execute_command", json.dumps({"command": "c"})),
                        ("editor", json.dumps({"path": "x", "new_text": "lms unload --all"})),
                        ("run_commands", "{kaputt")]}
    assert consultant.befehle(lage) == ["a", "b", "c"]


def _befehle(*zeilen):
    argumente = json.dumps({"commands": list(zeilen)})
    return _strom({"choices": [{"delta": {"tool_calls": [{"index": 0, "function": {"name": "run_commands",
                                                                                     "arguments": argumente[:30]}}]}}]},
                  {"choices": [{"delta": {"tool_calls": [{"index": 0, "function": {"arguments": argumente[30:]}}]}}]},
                  {"choices": [{"delta": {}, "finish_reason": "tool_calls"}]})


def test_die_naechste_anfrage_sagt_was_fuer_lm_studio_gilt(monkeypatch, capsys):
    monkeypatch.setenv("WERKBANK_BERATER_DENKSTUFE", "aus")
    gesehen = _gespraech([_befehle(LADEN), MIT_TEXT, MIT_TEXT], ["eins", "zwei", "drei"])
    letzte = [g["messages"][-1]["content"] for g in gesehen]
    assert letzte == ["eins", "zwei\n\n" + consultant.LM_STUDIO_SELBST, "drei"]
    fehler = capsys.readouterr().err
    assert fehler.count("WARNING [consultant] Der Berater steuert LM Studio selbst (cd /home/x/projekt && curl") == 1
    assert "Das tut nur das Kit (Kit-BL-508)" in fehler
    assert consultant.LM_STUDIO_SELBST == (
        "[Hinweis des Kits] Dein Befehl lädt oder entlädt ein Modell in LM Studio oder startet oder stoppt den Server "
        "(Kit-BL-508). Das tust du nicht: LM Studio steuert nur das Kit, und du läufst selbst darauf. Neben deinem "
        "passt kein zweites Modell auf die Karte; das Laden bricht dann ab (etwa SIGABRT oder out of memory), und das "
        "liegt an deinem Versuch, nicht am Programm des Projekts. Entladen nimmt dir dein Modell. Wie ein Programm "
        "mit LM Studio umgeht, probiert der Mensch aus.")


def test_die_naechste_anfrage_sagt_werkbank_suite(monkeypatch):
    monkeypatch.setenv("WERKBANK_BERATER_DENKSTUFE", "aus")
    gesehen = _gespraech([_befehle("python3 -m pytest -q tests 2>&1 | tail -2", "lms unload --all"), MIT_TEXT],
                         ["eins", "zwei"])
    assert gesehen[1]["messages"][-1]["content"] == (f"zwei\n\n{consultant.LM_STUDIO_SELBST}\n\n"
                                                     f"{consultant.PYTEST_SELBST}")
    assert "werkbank.py suite, nicht mit pytest selbst (Kit-BL-502, BL-512)" in consultant.PYTEST_SELBST


def test_ohne_solchen_befehl_kein_hinweis(monkeypatch, capsys):
    monkeypatch.setenv("WERKBANK_BERATER_DENKSTUFE", "aus")
    gesehen = _gespraech([_befehle("python3 team/werkbank/werkbank.py suite",
                                   "curl -s http://localhost:1234/v1/models"), MIT_TEXT], ["eins", "zwei"])
    assert [g["messages"][-1]["content"] for g in gesehen] == ["eins", "zwei"]
    assert "steuert LM Studio" not in capsys.readouterr().err


# --- Kit-BL-510: die Antwort ist alles, was er seit der Vorlage schreibt --------------------------------------------

def test_die_antwort_ist_alles_was_er_seit_der_vorlage_schreibt(git_repo, capsys):
    _kaskade(git_repo, 1)
    assert handabnahme.main([], git_repo) == 0
    aus = capsys.readouterr().out
    assert ("4. Seine Antwort schreibst du wörtlich unter „Antwort:“, den Buchstaben vorn (etwa: B — sein Satz). "
            f"{handabnahme.ALLES} Dann committest du: git add plans/kaskade-1-handabnahme.md && git commit -m "
            "\"docs(plan): Handabnahme nach Kaskade 1\"\n") in aus, aus
    assert handabnahme.ALLES == ("Seine Antwort ist alles, was er dir seit der Vorlage dazu schreibt: Sagt eine "
                                 "Nachricht nach seinem Buchstaben, dass etwas nicht geht, ist es B mit ihrem Satz "
                                 "(Kit-BL-510).")
    _antworten(git_repo, 1, "A, passt sehr gut")
    assert handabnahme.main([], git_repo) == 0
    aus = capsys.readouterr().out
    assert aus.endswith("Sie ist beantwortet; ist die Datei committet, nennt stand den nächsten Schritt. "
                        f"{handabnahme.ALLES}\n"), aus
    datei = git_repo / handabnahme.datei(1)
    datei.write_text(datei.read_text(encoding="utf-8").replace("A, passt sehr gut", "B — Es geht nicht."),
                     encoding="utf-8")
    assert handabnahme.main([], git_repo) == 0
    aus = capsys.readouterr().out
    assert "Die Handabnahme nach Kaskade 1 fand: „Es geht nicht.“" in aus and handabnahme.ALLES not in aus, aus


# --- Kit-BL-511: ein Skript, das mit ./ nicht startet ---------------------------------------------------------------

@pytest.mark.skipif(sys.platform == "win32", reason="ausführbar heißt unter Windows etwas anderes")
def test_die_pruefung_erkennt_ein_skript_das_nicht_ausfuehrbar_ist(git_repo, capsys):
    _kaskade(git_repo, 1)
    assert handabnahme.main([], git_repo) == 0
    capsys.readouterr()
    datei = git_repo / handabnahme.datei(1)
    leer = datei.read_text(encoding="utf-8")
    schritte = ("1. Starte es.\n\n```\n./src/werkzeug.sh --hilfe\n```\n\n2. Noch einmal.\n\n```\n./fehlt.sh\n```\n\n"
                "3. So geht es.\n\n```\nbash src/werkzeug.sh --hilfe\n```\n\n")
    datei.write_text(leer.replace("## Schritte\n", "## Schritte\n\n" + schritte), encoding="utf-8")
    satz = ("Schritt 1: ./src/werkzeug.sh endet mit Permission denied, die Datei ist nicht ausführbar; nimm den "
            "Aufruf aus der README oder der Hilfe, etwa bash src/werkzeug.sh")
    text = datei.read_text(encoding="utf-8")
    assert handabnahme.schritte_fehler(text, git_repo) == [satz]
    assert handabnahme.schritte_fehler(text) == [], "ohne Wurzel wie vor S50"
    assert handabnahme.main([], git_repo) == 0
    assert f"\nDie Schritte sind noch keine Handabnahme: {satz}. Schreib sie neu" in capsys.readouterr().out
    zeile = [z for z in _stand(git_repo, capsys).splitlines() if z.startswith("Handabnahme nach Kaskade 1:")]
    assert zeile and satz in zeile[0], zeile
    (git_repo / "src" / "werkzeug.sh").chmod(0o755)
    assert handabnahme.schritte_fehler(text, git_repo) == []


# --- Briefing ---------------------------------------------------------------------------------------------------------

def test_das_briefing_sagt_es():
    pfad = WURZEL / "bootstrap" / "consultant.md"
    if not pfad.is_file():
        pytest.skip("Briefing liegt hier nicht (Installation des Projekts)")
    text = " ".join(pfad.read_text(encoding="utf-8").split())
    assert ("Was der Mensch von seinem eigenen Lauf berichtet (die Ausgabe, was er sah), ist die Tatsache. Passt deine "
            "Erklärung oder dein eigener Versuch nicht dazu, hast du einen anderen Zustand geprüft als er: Sag das und "
            "frag ihn, was er davor tat, statt ihm zu widersprechen. Eine Ursache nennst du nur mit einem Beleg aus "
            "seinem Lauf (Kit-BL-509).") in text
    assert ("LM Studio steuert nur das Kit (Kit-BL-508): Du lädst und entlädst kein Modell und startest oder stoppst "
            "den Server nicht, auch nicht mit `curl` oder `lms`") in text
    assert ("Beendet der Mensch dich, oder endest du nach 30 Minuten ohne Anfrage von selbst (Kit-BL-514), entlädt "
            "das Kit dein Modell und stoppt den Server, wenn es ihn gestartet hat: Was er dann ausprobiert, findet LM "
            "Studio aus (Kit-BL-507).") in text
    assert ("alles, was er seit der Vorlage dazu schreibt; sagt eine Nachricht nach seinem Buchstaben, dass etwas "
            "nicht geht, ist es B mit ihrem Satz (Kit-BL-510).") in text
