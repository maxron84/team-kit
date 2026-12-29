"""BL-741: Die Zeilen am Ende der Suite liest der Mensch, und zwar im Installer.

DER ANLASS
    Beim Windows-Nachweis stand am Ende des Selbsttests `(--nur-pwsh) <kaputtes Zeichen> --update --beide-bahnen holt
    sie zurueck`. Zwei Fehler in einer Zeile: Python schreibt unter Windows in ein Rohr die Zeichentabelle des Systems,
    und der Installer liest UTF-8; der Gedankenstrich kam als Ersatzzeichen an. Und den Schalter `--beide-bahnen` kennt
    install.ps1 nicht, dort heisst er -BeideBahnen.

WAS HIER GEPRUEFT WIRD
    (1) Jede Zeile der Zusammenfassung kommt mit reinem ASCII aus.
    (2) Jede Zeile, die eine fehlende Bahn nennt, traegt den Weg zurueck, wie ihn der Installer dieser Maschine schreibt.
"""
import os

import conftest


def _zeilen(monkeypatch):
    zeilen = []

    class Schreiber:
        write_line = staticmethod(zeilen.append)
        write_sep = staticmethod(lambda *_: None)

    monkeypatch.setattr(conftest, "_QUOTE", {
        "beide": {"a"}, "uebersprungen": {"b"}, "nur_bash": {"c"}, "ohne_bash": {"d"}, "einbahnig": {"pwsh"},
        "fehlende_bahn": {"bash": {"wo": {"pwsh"}, "faelle": {"e"}}}})
    monkeypatch.setattr(conftest, "bahnen_in_der_ablage", lambda: {"pwsh"})
    monkeypatch.setattr(conftest, "_bash_bereit",
                        lambda: (False, conftest._fehlt_oder_abgewaehlt("bash", "team/lib.sh")))
    conftest.pytest_terminal_summary(Schreiber)
    return zeilen


def test_jede_zeile_ist_ascii(monkeypatch):
    zeilen = _zeilen(monkeypatch)
    assert len(zeilen) == 7, zeilen
    assert [z for z in zeilen if not z.isascii()] == []


def test_der_weg_zurueck_ist_der_des_installers(monkeypatch):
    weg = "-Update -BeideBahnen" if os.name == "nt" else "--update --beide-bahnen"
    zeilen = _zeilen(monkeypatch)
    assert sum(f"{weg} holt sie zurueck" in z for z in zeilen) == 3, zeilen
    # Diese Worte zaehlt der grosse Selbsttest beider Bahnen
    assert sum("in dieser Ablage abgewaehlt (--nur-pwsh)" in z for z in zeilen) == 1
    assert sum("einbahnige Ablage" in z for z in zeilen) == 1
