"""Abnahme K23, Stufe 2 (BL-25): Der Sammelaufruf frank macht nach einem Fund, der nicht gelingt, mit dem nächsten
weiter und nennt am Ende alle offenen; er hält nur bei einem Fehler, der jeden Fund trifft (Baum unsauber, Werkzeug
fehlt, Exit 1, 2, 4, 130). behebe ist eine Attrappe; die Halt-Fehler von behebe echt unter tmp_path."""
import subprocess

import pytest

import frank

BUCH = "# Beutebuch\n\n## Funde\n\n" + "".join(
    f"### HM-{n} — `rechner`: Fund {n}\n- **Status**: an Frank übergeben\n"
    f"- **Reproschritte**: `src/rechner.py`.\n- **Reproducer-Test**: `tests/test_hm{n}_x.py`\n\n" for n in (7, 8, 9))


@pytest.fixture
def wurzel(tmp_path):
    (tmp_path / "plans").mkdir()
    (tmp_path / "plans" / "beutebuch.md").write_text(BUCH, encoding="utf-8")
    return tmp_path


def _attrappe(monkeypatch, ergebnisse):
    aufrufe = []

    def behebe(wurzel, hm):
        aufrufe.append(hm)
        e = ergebnisse[hm]
        if isinstance(e, BaseException):
            raise e
        return e
    monkeypatch.setattr(frank, "behebe", behebe)
    return aufrufe


def test_nach_einem_fehlschlag_weiter(wurzel, monkeypatch):
    aufrufe = _attrappe(monkeypatch, {"HM-7": (0, "HM-7 erledigt"), "HM-8": (6, "HM-8: nicht behoben"),
                                      "HM-9": (0, "HM-9 erledigt")})
    assert frank.frank(wurzel) == (6, "HM-7 erledigt\nHM-8: nicht behoben\nHM-9 erledigt\noffen: HM-8")
    assert aufrufe == ["HM-7", "HM-8", "HM-9"]


def test_abgelehnter_fund_exit_3_und_weiter(wurzel, monkeypatch):
    aufrufe = _attrappe(monkeypatch, {"HM-7": frank.FrankFalsch("HM-7: kein Ort"), "HM-8": (6, "HM-8: rot"),
                                      "HM-9": (0, "HM-9 erledigt")})
    assert frank.frank(wurzel) == (3, "HM-7: kein Ort\nHM-8: rot\nHM-9 erledigt\noffen: HM-7, HM-8")
    assert aufrufe == ["HM-7", "HM-8", "HM-9"]


def test_alle_erledigt_ohne_zeile_offen(wurzel, monkeypatch):
    _attrappe(monkeypatch, {f"HM-{n}": (0, f"HM-{n} erledigt") for n in (7, 8, 9)})
    assert frank.frank(wurzel) == (0, "HM-7 erledigt\nHM-8 erledigt\nHM-9 erledigt")


def test_halt_wenn_der_baum_unsauber_ist(wurzel, monkeypatch):
    halt = getattr(frank, "FrankHalt")("Baum nicht sauber: erst committen oder aufräumen")
    aufrufe = _attrappe(monkeypatch, {"HM-7": (0, "HM-7 erledigt"), "HM-8": halt, "HM-9": (0, "HM-9 erledigt")})
    assert frank.frank(wurzel) == (3, "HM-7 erledigt\nBaum nicht sauber: erst committen oder aufräumen\n"
                                      "offen: HM-8, HM-9")
    assert aufrufe == ["HM-7", "HM-8"]


@pytest.mark.parametrize("code", [1, 2, 4, 130])
def test_halt_bei_fehlern_die_jeden_fund_treffen(wurzel, monkeypatch, code):
    aufrufe = _attrappe(monkeypatch, {"HM-7": (code, "HM-7: weg"), "HM-8": (0, "x"), "HM-9": (0, "y")})
    assert frank.frank(wurzel) == (code, "HM-7: weg\noffen: HM-7, HM-8, HM-9")
    assert aufrufe == ["HM-7"]


def test_ein_fund_wie_bisher(wurzel, monkeypatch):
    aufrufe = _attrappe(monkeypatch, {"HM-8": (6, "HM-8: rot")})
    assert frank.frank(wurzel, "hm-8 ") == (6, "HM-8: rot")
    assert aufrufe == ["HM-8"]


def _git(repo, *args):
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)


@pytest.fixture
def projekt(git_repo):
    for name, inhalt in {"plans/beutebuch.md": BUCH, "src/rechner.py": "def add(a, b):\n    return a - b\n",
                         "CHANGELOG.md": "# Changelog\n\n## [Unreleased]\n\n### Fixes\n"}.items():
        (git_repo / name).parent.mkdir(parents=True, exist_ok=True)
        (git_repo / name).write_text(inhalt, encoding="utf-8", newline="\n")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-q", "-m", "projekt")
    return git_repo


def test_behebe_baum_unsauber_ist_halt(projekt):
    (projekt / "neu.txt").write_text("x", encoding="utf-8")
    with pytest.raises(getattr(frank, "FrankHalt"), match="Baum nicht sauber"):
        frank.behebe(projekt, "HM-7")


def test_behebe_werkzeug_fehlt_ist_halt(projekt, monkeypatch, tmp_path):
    monkeypatch.setattr(frank, "WERKZEUG", tmp_path / "fehlt.py")
    with pytest.raises(getattr(frank, "FrankHalt"), match="Werkzeug fehlt"):
        frank.behebe(projekt, "HM-7")
