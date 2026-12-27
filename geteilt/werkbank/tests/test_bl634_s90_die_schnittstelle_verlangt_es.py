"""Welle S90 (Kit-BL-634): Ein alter Test schließt aus, was der Auftrag verlangt; plan hält deshalb nicht mehr an.

DER ANLASS (2026-12-27, Probe mit dem Modell in einer Kopie von `Feld N`)
    Der Auftrag verlangte eine weitere Spalte in einer Tabelle, die es schon gibt. Drei alte Tests prüfen, dass es genau
    die bisherigen sind: in der Datenbank, in den Zeilen einer Funktion und in der Liste der Seite. plan ließ das Modell
    fünf Vorlagen umschreiben (330 s) und hielt nach 14 Minuten an, damit der Berater die Testdateien im Auftrag nennt;
    danach beginnt plan von vorn. Bei jeder späteren Spalte käme das wieder.

WAS DER OWNER SAGTE
    „Vor allem was erheblich Verzögerungen wie heute angeht, und allgemeine unnötige Verzögerungen, das ist
    selbstredend zu beheben.“

GEPRÜFT
    In der Runde, die eine Vorlage ohnehin bekommt, sieht das Modell die roten Fälle im Quelltext und darf statt einer
    neuen Vorlage den Satz der Schnittstelle nennen, der die Änderung verlangt. Das Kit nimmt ihn nur an, wenn er dort
    wörtlich steht, schreibt ihn unter Annahmen in den Plan und passt den Fall an. Ohne so einen Satz bleibt alles, wie
    es war (Kit-BL-500): Der alte Test gilt.
"""
from pathlib import Path

import pytest

import planer
from test_bl496_bl500_s47_was_die_laeufe_von_k10_zeigten import (  # noqa: F401
    GRUSS_BLEIBT,
    GRUSS_NEU,
    KOPF,
    PLAN,
    REST_NEU,
    TEST_ALT,
    _projekt,
    _protokoll,
    _stufe,
    _vorab,
    modell,
)

KIT = Path(planer.__file__).resolve().parents[2]
Z = "`" * 3
FALL, REST = "tests/test_text.py::test_gruss", "tests/test_text.py::test_rest"
SATZ = "`gruss` liefert jetzt „neu“ statt „alt“"
ANGEPASST = TEST_ALT.replace("text.gruss() == 'alt'", "text.gruss() in ('alt', 'neu')")


def _mit_schnittstelle(repo, *saetze):
    a = _projekt(repo)
    a["rumpf"] += "\n## Schnittstelle\n\n" + "".join(f"- {s}\n" for s in saetze)
    a["text"] = KOPF + a["rumpf"]
    return a


def test_den_satz_nennen_statt_die_vorlage_umzuschreiben(git_repo, modell):  # noqa: F811
    """Eine Anfrage, die Vorlage bleibt, der Plan nennt den Satz, und der Testschreiber passt genau diesen Fall an."""
    a = _mit_schnittstelle(git_repo, f"`src/text.py`: {SATZ}.", "Die Tests der Kaskade 9 bleiben dabei grün.")
    schnitt, texte = [_stufe(1, "Gruß", ["gruss"])], [GRUSS_NEU]
    modell.antworten = [f"gewollt: {FALL}: {SATZ}\n"]
    assert _vorab(git_repo, a, schnitt, texte) == (0, "") and texte == [GRUSS_NEU]
    anfrage, = modell.anfragen
    assert "=== DIE FÄLLE ===" in anfrage and "    assert text.gruss() == 'alt'" in anfrage, "der Fall im Quelltext"
    assert "def test_rest" not in anfrage, "nur die roten"
    assert "gewollt: <Datei>::<Fall>: <der Satz>" in anfrage and "Was sie prüfen, gilt weiter." in anfrage
    plan = (git_repo / PLAN).read_text(encoding="utf-8")
    assert f"- Mit Absicht anders {planer.STRICH} {FALL}: Die Schnittstelle verlangt es („{SATZ}“), und `plan`" in plan

    modell.antworten = [f"{Z}python\n{ANGEPASST}{Z}\n"]
    code, satz = planer.bestand_pruefen(git_repo, a, "http://x", git_repo / "notizen", schnitt, texte, schnitt[0], {})
    assert code == 0 and schnitt[0]["bestand"] == ["tests/test_text.py"], satz
    assert (f"=== WARUM SICH DER FALL ÄNDERT ===\n- test_gruss: {SATZ}\n{planer.NUR_DER_SATZ}\n\n=== DER AUFTRAG ==="
            in modell.anfragen[1]), "eine andere Prüfung desselben Falls bleibt"
    assert satz == ("Stufe 1 bringt angepasste vorhandene Tests mit: tests/test_text.py (die Schnittstelle verlangt es, "
                    "siehe Annahmen im Plan; Kit-BL-634)")
    neu = git_repo / "plans" / "team-kaskade-10-x" / "stufe-1" / "tests" / "test_text.py"
    assert "in ('alt', 'neu')" in neu.read_text(encoding="utf-8")
    assert "bestand: tests/test_text.py\n" in planer.plan_text(a, schnitt, texte, ["naht: text.gruss: x."])


@pytest.mark.parametrize("antwort, grund", [
    (f"gewollt: {FALL}: die Stufe ändert den Gruß mit Absicht", "Unter Schnittstelle steht dieser Satz nicht: die"),
    (f"gewollt: {FALL}: gruss liefert jetzt", "mit mindestens vier Wörtern"),
    (f"gewollt: {FALL}: Die Tests der Kaskade 9 bleiben dabei grün", "Unter Schnittstelle steht dieser Satz nicht"),
    (f"gewollt: {FALL}: Geänderte Datei: src/text.py ist der Gruß", "Unter Schnittstelle steht dieser Satz nicht"),
    (f"gewollt: {REST}: {SATZ}", f"{REST} ist kein roter Fall; rot sind {FALL}"),
])
def test_ohne_so_einen_satz_gilt_der_alte_test(git_repo, modell, antwort, grund):  # noqa: F811
    a = _mit_schnittstelle(git_repo, f"`src/text.py`: {SATZ}.", "Die Tests der Kaskade 9 bleiben dabei grün.",
                           "Geänderte Datei: src/text.py ist der Gruß")
    texte = [GRUSS_NEU]
    modell.antworten = [antwort, GRUSS_BLEIBT]
    assert _vorab(git_repo, a, [_stufe(1, "Gruß", ["gruss"])], texte) == (0, "")
    assert grund in modell.anfragen[1] and "gewollt" not in a, modell.anfragen[1][-900:]
    assert "def neu():" in texte[0], "die zweite Antwort richtet die Vorlage"
    assert [z["ergebnis"] for z in _protokoll(git_repo)] == ["fehler", "ok"]


def test_abschreiben_heisst_nicht_dieselben_anfuehrungszeichen():
    rumpf = ("## Lage\n\n- Der Gruß ist kurz und bündig.\n\n## Schnittstelle\n\n- `src/index.php`: jede Zeile der Liste "
             "zeigt hinter dem Text **ihre Kategorie** in Klammern, etwa „Miete (Wohnen)“.\n\n## Später\n\n- Mehr Farbe "
             "auf der Seite.\n")
    fall = "tests/test_k2_stufe8.py::test_liste"
    for satz in ('jede Zeile der Liste zeigt hinter dem Text ihre Kategorie in Klammern, etwa "Miete (Wohnen)".',
                 "„jede Zeile der Liste … ihre Kategorie in Klammern“"):
        for zeile in (f"gewollt: {fall}: {satz}", f"- `gewollt`: `{fall}`: {satz}", f"**gewollt:** {fall}: {satz}"):
            assert planer.gewollt_lesen(zeile, rumpf, [fall]) == ("", {fall: satz}), zeile
    for satz in ("Der Gruß ist kurz und bündig", "Mehr Farbe auf der Seite", "jede Zeile der Liste … eine neue Spalte"):
        with pytest.raises(planer.NichtInForm, match="steht dieser Satz nicht"):  # nur unter Schnittstelle, jeder Teil
            planer.gewollt_lesen(f"gewollt: {fall}: {satz}", rumpf, [fall])


def _gruss(text):
    return GRUSS_NEU.replace("'neu'", repr(text))


BEIDE = f"**Umsetzung:** Gruß und Rest.\n\n{Z}python\ndef gruss():\n    return 'neu'\n\n\ndef rest():\n    return 2\n{Z}\n"


def test_ein_fall_ist_gewollt_der_andere_nicht(git_repo, modell):  # noqa: F811
    """Dann gehört die neue Vorlage dazu, und was danach rot ist, entscheidet wie bisher."""
    a = _mit_schnittstelle(git_repo, f"`src/text.py`: {SATZ}.")
    schnitt, texte = [_stufe(1, "Gruß", ["gruss", "rest"])], [BEIDE]
    modell.antworten = [f"gewollt: {FALL}: {SATZ}\n", f"gewollt: {FALL}: {SATZ}\n\n{GRUSS_NEU}"]
    assert _vorab(git_repo, a, schnitt, texte) == (0, "") and len(modell.anfragen) == 2
    assert f"für {REST} fehlt der neue Text der Stufe" in modell.anfragen[1]
    assert texte[0].strip() == GRUSS_NEU.strip() and list(a["gewollt"]) == [FALL]


def test_ein_fall_mit_zwei_gruenden(git_repo, modell):  # noqa: F811
    """Das eine an ihm ist gewollt, das andere ein Fehler der Vorlage: Beides steht in einer Antwort, und beides zählt."""
    a = _mit_schnittstelle(git_repo, f"`src/text.py`: {SATZ}.")
    texte = [_gruss("kaputt")]
    modell.antworten = [f"gewollt: {FALL}: {SATZ}\n\n{GRUSS_NEU}"]
    assert _vorab(git_repo, a, [_stufe(1, "Gruß", ["gruss"])], texte) == (0, "")
    assert texte[0].strip() == GRUSS_NEU.strip() and list(a["gewollt"]) == [FALL] and len(modell.anfragen) == 1


def test_bleibt_der_andere_rot_haelt_plan_an_und_nennt_nur_ihn(git_repo, modell):  # noqa: F811
    a = _mit_schnittstelle(git_repo, f"`src/text.py`: {SATZ}.")
    schnitt, texte = [_stufe(1, "Gruß", ["gruss", "rest"])], [BEIDE]
    modell.antworten = [f"gewollt: {FALL}: {SATZ}\n\n{BEIDE}", BEIDE, BEIDE]
    code, satz = _vorab(git_repo, a, schnitt, texte)
    assert code == 7 and f"Stufe 1 (Gruß): {REST} " in satz and FALL not in satz, satz
    assert len(modell.anfragen) == 2, "die zweite Runde nur für ihn, eine dritte nicht: Er ist noch am selben rot"
    assert "test_gruss" not in modell.anfragen[1].split("=== FEHLER ===")[1]
    code, satz = planer.bestand_pruefen(git_repo, a, "http://x", git_repo / "notizen", schnitt, texte, schnitt[0], {})
    assert code == 7 and satz.startswith(f"Die Vorlage macht vorhandene Tests rot: {REST}."), satz


def test_eine_zweite_runde_nur_wenn_die_erste_etwas_anderes_rot_liess(git_repo, modell):  # noqa: F811
    """In der Probe richtete das Modell die eine Prüfung und brach dabei eine andere desselben Falls; da hielt plan an."""
    a = _mit_schnittstelle(git_repo, f"`src/text.py`: {SATZ}.")
    schnitt, texte = [_stufe(1, "Gruß", ["gruss"])], [_gruss("kaputt")]
    modell.antworten = [GRUSS_NEU, f"gewollt: {FALL}: {SATZ}\n"]
    assert _vorab(git_repo, a, schnitt, texte) == (0, "") and list(a["gewollt"]) == [FALL]
    assert "'neu' == 'alt'" in modell.anfragen[1] and "'kaputt'" not in modell.anfragen[1].split("=== FEHLER ===")[1]


def test_nach_zwei_runden_haelt_plan_an(git_repo, modell):  # noqa: F811
    a, texte = _mit_schnittstelle(git_repo, f"`src/text.py`: {SATZ}."), [_gruss("eins")]
    modell.antworten = [_gruss("zwei"), _gruss("drei"), _gruss("vier")]
    code, satz = _vorab(git_repo, a, [_stufe(1, "Gruß", ["gruss"])], texte)
    assert code == 7 and len(modell.anfragen) == 2 and "auch nach bis zu 2 Runden je Stufe: Stufe 1" in satz, satz


def test_eine_spaetere_stufe_fragt_nicht_noch_einmal(git_repo, modell):  # noqa: F811
    """Bis zum Bau ist der alte Fall in jeder späteren Stufe rot; gefragt ist nur nach ihren eigenen."""
    a = _mit_schnittstelle(git_repo, f"`src/text.py`: {SATZ}.", "`rest` liefert jetzt 2 und nicht mehr 1.")
    schnitt = [_stufe(1, "Gruß", ["gruss"]), _stufe(2, "Rest", ["rest"])]
    modell.antworten = [f"gewollt: {FALL}: {SATZ}\n", f"gewollt: {REST}: `rest` liefert jetzt 2 und nicht mehr 1.\n"]
    assert _vorab(git_repo, a, schnitt, [GRUSS_NEU, REST_NEU]) == (0, "")
    assert len(modell.anfragen) == 2 and "test_gruss" not in modell.anfragen[1].split("=== FEHLER ===")[1]
    assert list(a["gewollt"]) == [FALL, REST]


def test_ein_langer_fall_sprengt_die_anfrage_nicht(tmp_path):
    lang = "def test_lang():\n" + "".join(f"    assert {i} == {i}\n" for i in range(400))
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_a.py").write_text(f"{lang}\n\ndef test_kurz():\n    assert 1 == 2\n", encoding="utf-8")
    faelle = ["tests/test_a.py::test_lang", "tests/test_a.py::test_kurz", "tests/test_weg.py::test_x"]
    text = planer._quelltext(tmp_path, faelle, {})
    assert "assert 1 == 2" in text and "test_lang" not in text and len(text) < planer.FALL_ZEICHEN
    assert planer._quelltext(tmp_path, faelle[2:], {}) == ""
    assert "assert 3 == 4" in planer._quelltext(tmp_path, faelle[1:2], {
        "tests/test_a.py": "def test_kurz():\n    assert 3 == 4\n"}), "die Fassung, die diese Kaskade mitbringt"


def test_das_briefing_sagt_wann_plan_es_selbst_tut():
    briefing = KIT / "bootstrap" / "consultant.md"
    if not briefing.is_file():
        pytest.skip("Briefing liegt hier nicht (Installation des Projekts)")
    text = " ".join(briefing.read_text(encoding="utf-8").split())
    assert ("Fehlt eine Datei, passt `plan` ihren Fall nur an, wenn ein Satz der Schnittstelle genau das verlangt (im "
            "Plan unter Annahmen, Kit-BL-634); sonst hält es nach dem Modell an (Exit 46).") in text
