"""Abnahme K25, Stufe 18 (BL-34): sweep.teiltexte zerlegt einen Punkt: bei zwei und mehr Dateien je Datei mit ihrem
Diff, bei einer Datei je Funktion oder Klasse, die der Punkt nennt (nennt er keine: alle), mit den Hunks, die sie
berühren; höchstens TEILE, TEIL am Ende. Eine Datei mit weniger als zwei Funktionen: keine Teile. Ohne Karte."""
import sweep

CODE = "import os\n\n\ndef a():\n    return 1\n\n\ndef b():\n    return 2\n\n\nclass C:\n    pass\n"
DIFF = ("diff --git a/src/m.py b/src/m.py\nindex 1..2 100644\n--- a/src/m.py\n+++ b/src/m.py\n"
        "@@ -4,2 +4,2 @@\n def a():\n-    return 0\n+    return 1\n@@ -12,2 +12,2 @@\n class C:\n-    x = 1\n+    pass\n")
ZWEI = ("diff --git a/src/x.py b/src/x.py\n--- a/src/x.py\n+++ b/src/x.py\n@@ -1 +1 @@\n-x = 0\n+x = 1\n"
        "diff --git a/src/y.py b/src/y.py\n--- a/src/y.py\n+++ b/src/y.py\n@@ -1 +1 @@\n-y = 0\n+y = 1\n")


def test_eine_datei_je_genannter_funktion():
    texte = sweep.teiltexte("harry", "m: a und C", ([], []), DIFF, {"src/m.py": CODE})
    assert len(texte) == 2
    assert "--- src/m.py (a) ---" in texte[0] and "def a():\n    return 1\n" in texte[0] and "def b()" not in texte[0]
    assert "@@ -4,2 +4,2 @@" in texte[0] and "@@ -12,2" not in texte[0]
    assert texte[0].endswith(sweep.TEIL.format(k=1, n=2, was="src/m.py (a)"))
    assert "@@ -12,2 +12,2 @@" in texte[1] and texte[1].endswith(sweep.TEIL.format(k=2, n=2, was="src/m.py (C)"))


def test_ohne_genannte_alle_und_marv_zusatz():
    texte = sweep.teiltexte("marv", "m", ([], ["leere Eingabe"]), "", {"src/m.py": CODE})
    assert len(texte) == 3 and "ZUSATZPUNKTE" in texte[0] and "nur neue Dateien" in texte[0]


def test_zwei_dateien_je_datei():
    inhalte = {"src/x.py": "x = 1\n", "src/y.py": "y = 1\n"}
    texte = sweep.teiltexte("harry", "x und y", ([], []), ZWEI, inhalte)
    assert len(texte) == 2
    assert "--- src/x.py ---" in texte[0] and "--- src/y.py ---" not in texte[0] and "+x = 1" in texte[0]
    assert "+y = 1" in texte[1] and "+x = 1" not in texte[1]


def test_keine_teile():
    assert sweep.teiltexte("harry", "m", ([], []), "", {"src/m.py": "def a():\n    pass\n"}) == []
    assert sweep.teiltexte("harry", "m", ([], []), "", {"src/m.py": "def a(:\n"}) == []
