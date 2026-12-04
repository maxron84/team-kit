#!/usr/bin/env python3
"""BL-332: `sitzungen-pruefen` hielt die juengste ungebuchte Sitzung 15
Minuten lang fuer "diese Sitzung" — auch wenn der Aufruf aus einem anderen
Terminal kam, und genau dann laeuft die Scharfschalt-Sequenz.

DER FELDBEFUND (`Feld G`, 2026-10-13)
    Der Architekt sicherte den Plan-Commit mit `sitzungen-pruefen && git
    commit …`. Der Stakeholder fuhr die Sequenz kurz nach der letzten Antwort
    der Planungssitzung in einem eigenen Terminal; die Buchung kam nicht im
    Ledger an, `sitzungen-pruefen` meldete "laeuft noch (vermutlich diese
    Sitzung)" mit Exit 0, der Commit lief durch, und die Vollautomatik
    startete ohne Architekten-Zeile. "Diese Sitzung" bestimmte allein das
    Alter des Transkripts.

WAS GEBAUT IST (Entscheid des Owners, 2026-12-04: wie empfohlen)
    Die Ausnahme gilt der Sitzung, deren Kennung in `CLAUDE_CODE_SESSION_ID`
    steht — die setzt die CLI ihren Kindprozessen, und sie ist der Dateiname
    des Transkripts (auf der Bau-Maschine an CLI 2.1.332 in der IDE
    nachgesehen). Ohne die Variable bleibt die alte Regel nur bei
    `CLAUDECODE=1`, sonst gibt es keine Ausnahme. Neu ist `--kaskade N`: Die
    juengste interaktive Sitzung braucht eine Architekten-Zeile fuer Kaskade
    N mit ihrer Kennung; "nicht gebucht" ist dort immer eine Luecke, ein
    Zuwachs nicht, und eine Buchung unter einer anderen Kaskade wird benannt.
    In der Scharfschalt-Sequenz ist das der Riegel vor dem Commit.
"""
import os
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_bl247_ledger_traegt_die_messung as h  # noqa: E402

KOSTEN_PY = h.KOSTEN_PY


@pytest.fixture(autouse=True)
def _ohne_sitzung(monkeypatch, tmp_path):
    """Laeuft die Suite aus einer Agentensitzung, kaemen deren Kennung und
    `CLAUDECODE` mit — jeder Fall setzt sie hier selbst."""
    for name in ("CLAUDECODE", "CLAUDE_CODE_SESSION_ID", "TEAM_PREISE",
                 "TEAM_DOMAENEN"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.chdir(tmp_path)


def _pruefen(projekt, heim, *args, **umgebung):
    env = dict(os.environ, HOME=str(heim), USERPROFILE=str(heim), **umgebung)
    r = subprocess.run([sys.executable, str(KOSTEN_PY), "sitzungen-pruefen",
                        "--seit", "2026-01-01", *args], cwd=projekt,
                       capture_output=True, text=True, encoding="utf-8",
                       errors="replace", env=env)
    return r.returncode, r.stdout, r.stderr


def _zeile(text, kennung):
    treffer = [z for z in text.splitlines() if kennung[:8] in z]
    assert treffer, f"keine Zeile zu {kennung[:8]}:\n{text}"
    return treffer[0]


def _frisch(ordner, kennung, minuten_her=1, antworten=1):
    t = h._sitzung(ordner / f"{kennung}.jsonl", antworten=antworten)
    h._alter(t, minuten_her / 60)
    return t


def test_eine_eben_geschriebene_sitzung_ohne_kennung_ist_eine_luecke(tmp_path):
    """(a) Der Feldfall: Aufruf aus einem eigenen Terminal, ohne `CLAUDE*`.
    Vorher: "laeuft noch", Exit 0 — und der Commit lief durch."""
    projekt, heim, ordner = h._ablage(tmp_path)
    _frisch(ordner, "aaaa1111")
    rc, out, err = _pruefen(projekt, heim)
    assert rc == 3, out + err
    assert "NICHT gebucht" in _zeile(out, "aaaa1111"), out


def test_eine_fremde_kennung_haelt_die_juengste_nicht_fuer_diese(tmp_path):
    """(b) Die Sequenz laeuft aus einer ANDEREN Sitzung der CLI: Deren
    Kennung trifft die juengste Sitzung nicht. Vorher: Exit 0."""
    projekt, heim, ordner = h._ablage(tmp_path)
    _frisch(ordner, "bbbb2222")
    rc, out, err = _pruefen(projekt, heim, CLAUDECODE="1",
                            CLAUDE_CODE_SESSION_ID="ffff0000-andere")
    assert rc == 3, out + err


def test_die_ausnahme_folgt_der_kennung_nicht_dem_alter(tmp_path):
    """Die eigene Sitzung ist die mit der Kennung — auch wenn eine juengere
    daneben liegt, und auch nach drei Stunden. Vorher entschied das Alter:
    Die juengere galt als "diese", die eigene als Luecke."""
    projekt, heim, ordner = h._ablage(tmp_path)
    _frisch(ordner, "cccc3333", minuten_her=5)
    _frisch(ordner, "dddd4444", minuten_her=1)
    rc, out, err = _pruefen(projekt, heim, CLAUDECODE="1",
                            CLAUDE_CODE_SESSION_ID="cccc3333")
    assert "laeuft noch (diese Sitzung)" in _zeile(out, "cccc3333"), out
    assert "NICHT gebucht" in _zeile(out, "dddd4444"), out
    assert rc == 3, out + err
    h._alter(ordner / "cccc3333.jsonl", 3)
    h._alter(ordner / "dddd4444.jsonl", 4)
    rc, out, err = _pruefen(projekt, heim, CLAUDE_CODE_SESSION_ID="cccc3333")
    assert "laeuft noch" in _zeile(out, "cccc3333"), out


def test_ohne_kennung_gilt_die_alte_regel_nur_in_einer_sitzung(tmp_path):
    """Rueckfall, wenn die CLI keine Kennung setzt: die 15 Minuten nur bei
    `CLAUDECODE=1`. Ohne beides gibt es keine Ausnahme."""
    projekt, heim, ordner = h._ablage(tmp_path)
    _frisch(ordner, "eeee5555")
    rc, out, err = _pruefen(projekt, heim, CLAUDECODE="1")
    assert rc == 0 and "laeuft noch (vermutlich diese Sitzung)" in out, (
        out + err)
    rc, out, err = _pruefen(projekt, heim)
    assert rc == 3, out + err


# --- --kaskade N -------------------------------------------------------------

def _skizze_und_aushaertung(tmp_path):
    """Die Skizze fuer Kaskade 2 ist gebucht (ihre eigene Sitzung), die
    Aushaertung — die juengste Sitzung — noch nicht."""
    projekt, heim, ordner = h._ablage(tmp_path)
    h._sitzung(ordner / "aaaa0001-skizze.jsonl", antworten=2, stunden=5)
    rc, out, err = h._buchen(projekt, heim, "10.0000", "--transkript",
                             "aaaa0001-skizze", "--bis", h._zeit(30),
                             kaskade="2")
    assert rc == 0, out + err
    _frisch(ordner, "bbbb0002-aushaertung", antworten=2)
    return projekt, heim, ordner


def test_kaskade_n_verlangt_die_juengste_sitzung_unter_n(tmp_path):
    """(c) Nur die Skizze fuer K2 gebucht: Exit 3, und genannt wird die
    Aushaertung — auch ohne die 15 Minuten, auch in der eigenen Sitzung.
    Vorher: Exit 1, "unbekanntes Argument"."""
    projekt, heim, _ = _skizze_und_aushaertung(tmp_path)
    rc, out, err = _pruefen(projekt, heim, "--kaskade", "2", CLAUDECODE="1",
                            CLAUDE_CODE_SESSION_ID="bbbb0002-aushaertung")
    assert rc == 3, out + err
    assert "bbbb0002" in out and "NICHT" in out and "Kaskade 2" in out, out


def test_kaskade_n_nennt_eine_buchung_unter_der_vorigen_kaskade(tmp_path):
    """Gebucht, aber unter Kaskade 1 — so bucht `--architekt-abschluss` ohne
    `--kaskade`, solange `.ralph-plan` noch auf die vorige Kaskade zeigt."""
    projekt, heim, _ = _skizze_und_aushaertung(tmp_path)
    rc, out, err = h._buchen(projekt, heim, "4.0000", "--transkript",
                             "bbbb0002-aushaertung", kaskade="1")
    assert rc == 0, out + err
    rc, out, err = _pruefen(projekt, heim, "--kaskade", "2")
    assert rc == 3, out + err
    assert "unter Kaskade 1" in out, out


def test_kaskade_n_gebucht_mit_zuwachs_ist_keine_luecke(tmp_path):
    """Unter K2 gebucht und danach weitergelaufen: Die Sequenz laeuft nach
    der Buchung, die Sitzung schreibt weiter — kein Riegel. Die Skizze steht
    schon unter K2, also bucht die Aushaertung mit `--addieren`."""
    projekt, heim, _ = _skizze_und_aushaertung(tmp_path)
    rc, out, err = h._buchen(projekt, heim, "5.0000", "--transkript",
                             "bbbb0002-aushaertung", "--bis", h._zeit(1),
                             "--addieren", kaskade="2")
    assert rc == 0, out + err
    rc, out, err = _pruefen(projekt, heim, "--kaskade", "2")
    assert rc == 0, out + err
    assert "gebucht" in out and "bbbb0002" in out, out
