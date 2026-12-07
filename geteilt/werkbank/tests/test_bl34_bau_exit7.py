"""Abnahme K25, Stufe 7 (BL-34): Endet ein Lauf mit ZuLang, gibt bau Exit 7 zurück und schreibt den Bericht wie bei
Exit 6, mit Exit 7 im Kopf; die letzte Zeile im Protokoll trägt exit 7. _ablauf als Attrappe, Repo unter
tmp_path."""
import json

import bau

PLAN = "plans/p.md"


def test_zu_lang_ist_exit_7_mit_bericht(git_repo, monkeypatch, tmp_path):
    (git_repo / "plans").mkdir()
    (git_repo / PLAN).write_text("## Stufe 1 — x\n\nText.\n\n```bauauftrag\naendern: src/a.py\n"
                                 "abnahme: tests/test_a.py\n```\n", encoding="utf-8")

    def ablauf(wurzel, auftrag, lauf, trocken):
        lauf.text = "AUFTRAG"
        v = bau._Versuch(1, None)
        v.grund = "Versuch 1: Antwort unbrauchbar: leere Antwort"
        lauf.versuche.append(v)
        raise bau.ZuLang("Versuch 3, Teil 2 von 2 (g): Antwort unbrauchbar: leere Antwort")
    monkeypatch.setattr(bau, "_ablauf", ablauf)
    assert bau.baue_stufe(PLAN, 1, wurzel=git_repo) == bau.EXIT_ZU_LANG == 7
    berichte = list((tmp_path / "protokoll-notizen" / "bau").glob("p-stufe-1-*.md"))
    assert len(berichte) == 1
    text = berichte[0].read_text(encoding="utf-8")
    assert "- Ergebnis: Exit 7, 1 von 5 Versuchen, nicht grün\n" in text and "Teil 2 von 2 (g)" in text
    pfad = tmp_path / "protokoll-notizen" / "protokoll.jsonl"
    zeilen = [json.loads(z) for z in pfad.read_text(encoding="utf-8").splitlines()]
    assert (zeilen[-1]["exit"], zeilen[-1]["ergebnis"]) == (7, "fehler")


def test_bericht_ohne_code_bleibt_exit_6():
    assert bau._bericht_schreiben.__defaults__ == (bau.EXIT_UEBERGABE,)
    assert bau._bericht_text.__defaults__ == (bau.EXIT_UEBERGABE,)
