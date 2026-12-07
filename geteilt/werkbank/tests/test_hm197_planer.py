from pathlib import Path

import planer


def test_dateien_liegen_unter_wurzel(tmp_path):
    """HM-197: dateien enthält nur Dateien, die unter wurzel liegen – kein ../-Pfad darf durchrutschen."""
    wurzel = tmp_path / "projekt"
    auftrag_ordner = wurzel / "plans" / "team-kaskade-1-test"
    auftrag_ordner.mkdir(parents=True)

    # Datei außerhalb von wurzel (direkt in tmp_path)
    (tmp_path / "geheim.txt").write_text("geheimer Inhalt", encoding="utf-8")

    # Gültiger Auftrag mit ../geheim.txt in Backticks im Rumpf
    text = (
        "Plan: Kaskade 1 \u2014 Test\n"
        "Typ: Neu\n"
        "Auftrag: Etwas bauen\n"
        "Vorbild: Beipiegel\n"
        "---\n"
        "Siehe `../geheim.txt` f\u00fcr Details.\n"
    )
    (auftrag_ordner / "auftrag.md").write_text(text, encoding="utf-8")

    ergebnis = planer.auftrag_lesen(wurzel, "plans/team-kaskade-1-test/auftrag.md")
    wurzel_res = Path(wurzel).resolve()
    assert all(
        (Path(wurzel) / d).resolve().is_relative_to(wurzel_res)
        for d in ergebnis["dateien"]
    ), (
        "Dateien au\u00df\u00dferhalb von wurzel in dateien: "
        f"{[d for d in ergebnis['dateien'] if not (Path(wurzel) / d).resolve().is_relative_to(wurzel_res)]}"
    )
