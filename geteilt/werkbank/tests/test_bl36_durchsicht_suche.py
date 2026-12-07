"""Abnahme K29, Stufe 17 (BL-36): Die Suche der Durchsicht liest die versionierten Dateien unter src/, tests/,
messstand/ und pruefstand/ ohne Ergebnisse, findet alte Namen als ganzes Wort, Funktionen ohne Aufruf im Code und
Zeilen mit einer Marke unter tests/. Die alten Namen und die Marken stehen hier zusammengesetzt, damit die Suche
diese Datei nicht trifft.

Im Kit (Skizze H, Welle S5d) kommt der Bereich aus der Konfiguration: messstand/ und pruefstand/ sind dort
weiterer Code (TEAM_WEITERER_CODE), wie in `Feld H`, wenn es die Werkbank des Kits faehrt."""
import subprocess

import durchsicht

ALT32 = "MODELL_" + "32K"
ALT64 = "MODELL_" + "64K"


def _repo(git_repo, dateien):
    for name, inhalt in dateien.items():
        pfad = git_repo / name
        pfad.parent.mkdir(parents=True, exist_ok=True)
        pfad.write_bytes(inhalt.encode("utf-8") if isinstance(inhalt, str) else inhalt)
    subprocess.run(["git", "-C", str(git_repo), "add", "-A"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(git_repo), "commit", "-q", "-m", "x"], check=True, capture_output=True)
    return git_repo


def test_die_liste_der_namen():
    assert durchsicht.ALT_NEU == ((ALT32, "MODELL_TURBO"), (ALT64, "MODELL_GROSS"),
                                  ("GRENZE_" + "32K_TOKEN", "GRENZE_TURBO_TOKEN"),
                                  ("GRENZE_" + "64K_TOKEN", "GRENZE_GROSS_TOKEN"))


def test_dateien_nur_im_bereich_und_lesbar(git_repo, monkeypatch):
    monkeypatch.setenv("TEAM_WEITERER_CODE", "messstand pruefstand")
    _repo(git_repo, {"src/a.py": "x = 1\n", "plans/p.md": ALT32 + "\n", "pruefstand/ergebnisse/e.md": ALT32 + "\n",
                     "pruefstand/b.txt": "b\r\n", "tests/bild.bin": b"\xff\xfe\x00", "CHANGELOG.md": "c\n"})
    assert durchsicht.dateien(git_repo) == [("pruefstand/b.txt", "b\r\n"), ("src/a.py", "x = 1\n")]


def test_alte_namen_als_ganzes_wort():
    texte = [("src/a.py", f"x = {ALT32}\ny = {ALT32}_X\nz = X{ALT64}\nw = ({ALT64}, {ALT32})\n")]
    assert durchsicht.alte_namen(texte) == [("src/a.py", 1, ALT32), ("src/a.py", 4, ALT32), ("src/a.py", 4, ALT64)]


def test_funktionen_ohne_aufruf():
    texte = [("src/a.py", "def gebraucht():\n    return 1\n\n\ndef nur_test():\n    return 2\n\n\n"
                          "def nie():\n    return 3\n\n\ndef __dunder__():\n    pass\n"),
             ("src/b.py", "import a\n\na.gebraucht()\n"),
             ("tests/test_a.py", "import a\n\n\ndef test_x():\n    assert a.nur_test() == 2\n"),
             ("src/kaputt.py", "def (\n")]
    assert durchsicht.ohne_aufruf(texte) == [("src/a.py", "nur_test", ["tests/test_a.py"]), ("src/a.py", "nie", [])]


def test_marken_nur_unter_tests():
    eins = "# K26: " + "Alt Oder " + "Neu"
    zwei = "# K16: vorher wie " + "nachher grün"
    texte = [("tests/test_a.py", "x = 1\n    " + eins + "\n"), ("tests/test_b.py", zwei + "\n"),
             ("src/a.py", "# alt oder " + "neu\n")]
    assert durchsicht.marken(texte) == [("tests/test_a.py", 2, eins), ("tests/test_b.py", 1, zwei)]
