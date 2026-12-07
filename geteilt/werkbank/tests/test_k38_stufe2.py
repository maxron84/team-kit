import types

import pytest

import aushaertung
import bauauftrag


def _fokus_plan(tmp_path, plan_name, naehten=("alpha",)):
    """Schreibt eine minimale Plan-Datei mit genau einem fokus-Zaun."""
    zeilen = ["```fokus"]
    for n in naehten:
        zeilen.append(f"naht: {n}")
    zeilen.append("```")
    (tmp_path / plan_name).write_text("\n".join(zeilen) + "\n", encoding="utf-8")


def test_naht_pruefen_ohne_staemme_liefert_leere_liste(tmp_path, monkeypatch):
    """Ohne .py-Dateien in aendern und neu liefert naht_pruefen eine leere Liste."""
    plan = "kaskade_038.md"
    _fokus_plan(tmp_path, plan, naehten=("foo",))

    monkeypatch.setattr(aushaertung, "stufen", lambda text: [1])
    auftrag = types.SimpleNamespace(aendern=["README.md"], neu=["notizen.txt"])
    monkeypatch.setattr(bauauftrag, "lies", lambda w, p, n: auftrag)

    assert aushaertung.naht_pruefen(tmp_path, plan) == []


def test_naht_pruefen_sammelt_staemme_und_ruft_naht_fehler(tmp_path, monkeypatch):
    """Sammelt Stämme aller .py-Dateien aus aendern und neu und übergibt sie an naht_fehler."""
    plan = "kaskade_038.md"
    _fokus_plan(tmp_path, plan, naehten=("alpha", "beta"))

    monkeypatch.setattr(aushaertung, "stufen", lambda text: [1, 2])

    auftrag1 = types.SimpleNamespace(aendern=["src/foo.py", "README.md"], neu=["src/bar.py"])
    auftrag2 = types.SimpleNamespace(aendern=["src/baz.py"], neu=[])

    def fake_lies(w, p, n):
        return {1: auftrag1, 2: auftrag2}[n]
    monkeypatch.setattr(bauauftrag, "lies", fake_lies)

    aufrufe = []
    def fake_naht_fehler(naehte, staemme):
        aufrufe.append((naehte, staemme))
        return ["nadel_fehler"]
    monkeypatch.setattr(aushaertung, "naht_fehler", fake_naht_fehler)

    ergebnis = aushaertung.naht_pruefen(tmp_path, plan)

    assert ergebnis == ["nadel_fehler"]
    assert len(aufrufe) == 1
    naehte_arg, staemme_arg = aufrufe[0]
    assert naehte_arg == ["alpha", "beta"]
    assert staemme_arg == {"foo", "bar", "baz"}


def test_naht_pruefen_stufe_ohne_bauauftrag_traegt_nichts_bei(tmp_path, monkeypatch):
    """Eine Stufe, bei der bauauftrag.lies AuftragFalsch wirft, trägt nichts bei."""
    plan = "kaskade_038.md"
    _fokus_plan(tmp_path, plan, naehten=("gamma",))

    monkeypatch.setattr(aushaertung, "stufen", lambda text: [1, 2])

    auftrag1 = types.SimpleNamespace(aendern=["src/ok.py"], neu=[])

    def fake_lies(w, p, n):
        if n == 1:
            return auftrag1
        raise bauauftrag.AuftragFalsch("kein Zaun")
    monkeypatch.setattr(bauauftrag, "lies", fake_lies)

    aufrufe = []
    def fake_naht_fehler(naehte, staemme):
        aufrufe.append((naehte, staemme))
        return ["test_fehler"]
    monkeypatch.setattr(aushaertung, "naht_fehler", fake_naht_fehler)

    ergebnis = aushaertung.naht_pruefen(tmp_path, plan)

    assert ergebnis == ["test_fehler"]
    assert aufrufe[0][1] == {"ok"}


def test_naht_pruefen_ignoriert_nicht_py_dateien(tmp_path, monkeypatch):
    """Nur Pfade mit Endung .py liefern Stämme; andere Endungen werden ignoriert."""
    plan = "kaskade_038.md"
    _fokus_plan(tmp_path, plan, naehten=("delta",))

    monkeypatch.setattr(aushaertung, "stufen", lambda text: [1])
    auftrag = types.SimpleNamespace(
        aendern=["src/modul.py", "docs/readme.md", "config.yaml"],
        neu=["src/neu.py"],
    )
    monkeypatch.setattr(bauauftrag, "lies", lambda w, p, n: auftrag)

    aufrufe = []
    def fake_naht_fehler(naehte, staemme):
        aufrufe.append((naehte, staemme))
        return []
    monkeypatch.setattr(aushaertung, "naht_fehler", fake_naht_fehler)

    aushaertung.naht_pruefen(tmp_path, plan)

    assert aufrufe[0][1] == {"modul", "neu"}
