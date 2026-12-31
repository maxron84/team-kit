"""Welle S124 (Kit-BL-783, BL-784): was der erste Durchlauf mit dem lokalen Modell nach S121 bis S123 zeigte.

An einer Kopie von `Feld Q` sagte der Mensch „Am PC fehlt oben das Menü.“ und zweimal A; nach viereinhalb Minuten waren
alle vier Fehler behoben. Danach las der Berater in stand „committen, falls nicht committet“, hielt an einem leeren
Arbeitsbaum die fertige Kaskade für nicht committet und fragte den Menschen, ob er sie jetzt abschließen soll (BL-783).
Und er nannte zu jedem Fehler einen Commit, aber nicht, wie der Mensch es sich ansieht (BL-784).
"""
import subprocess
from pathlib import Path

import consultant
import frankfix
import handabnahme
import stand
import test_bl487_s43_handabnahme as s43

PLAN = "plans/team-kaskade-4-probe.md"
FALLS = "falls nicht committet"
SEITE = """# Handabnahme nach Kaskade {n}

## Schritte

1. Im Terminal des Projekts den kleinen Server starten.

   ```bash
   python3 -m http.server -d src 8000
   ```

   Dann im Browser öffnen: `http://localhost:8000/`. Die Seite zeigt oben „Backstube Korn“.

2. Oben auf „Brote“ klicken: Die Seite springt zu den Broten.

## Ergebnis

Antwort: A — passt.
"""


# --- BL-783: committet heißt committet ------------------------------------------------------------------------------

def test_an_einem_leeren_baum_ist_die_kaskade_fertig(git_repo, capsys):
    s43._kaskade(git_repo, 1)
    s43._antworten(git_repo, 1, "A — passt.")
    aus = s43._stand(git_repo, capsys)
    schritt = s43._schritt(aus)
    assert "Arbeitsbaum: leer" in aus, aus
    assert schritt.startswith("Schritt 4: Die Kosten von Kaskade 1 sind gebucht, nicht noch einmal buchen"), schritt
    assert ("Doc, Fragen und .budget-ledger sind committet: An Kaskade 1 ist nichts mehr zu tun. Was dann kommt, sagt "
            "der Mensch.") in schritt, schritt
    assert FALLS not in schritt and "git add" not in schritt, schritt


def test_liegt_etwas_offen_nennt_stand_das_committen(git_repo, capsys):
    s43._kaskade(git_repo, 1)
    s43._antworten(git_repo, 1, "A — passt.")
    s43._schreibe(git_repo, "plans/kaskade-1-abschluss.md", "\nnoch ein Satz\n", anhaengen=True)
    schritt = s43._schritt(s43._stand(git_repo, capsys))
    assert "Doc, Fragen und .budget-ledger committen, falls nicht committet: git add .budget-ledger" in schritt, schritt
    assert "nichts mehr zu tun" not in schritt, schritt


def test_auch_vor_der_handabnahme(git_repo, capsys):
    s43._kaskade(git_repo, 1)
    schritt = s43._schritt(s43._stand(git_repo, capsys))
    assert schritt.startswith("Schritt 5: die Handabnahme nach Kaskade 1."), schritt
    assert "Doc, Fragen und .budget-ledger sind committet; hast du ihm noch nicht vorgelegt" in schritt, schritt
    assert FALLS not in schritt, schritt
    s43._schreibe(git_repo, ".budget-ledger", s43.LEDGER.format(n=1, rolle="harry"), anhaengen=True)
    offen = s43._schritt(s43._stand(git_repo, capsys))
    assert "Doc, Fragen und .budget-ledger vorher committen, falls nicht committet; hast du ihm" in offen, offen


def test_auch_die_naechste_kaskade_vor_der_handabnahme(git_repo, capsys):
    """Liegt der Auftrag der nächsten schon da, sagt der Schritt nichts vom Committen; das bleibt mit leer so."""
    h = {"n": 1, "umfasst": [1], "datei": "plans/kaskade-1-handabnahme.md"}
    assert handabnahme.schritt(h, vor=2) == handabnahme.schritt(h, vor=2, leer=True)
    assert FALLS not in handabnahme.schritt(h, vor=2)


def test_schritt_3_mit_und_ohne_sequenz():
    da = {"auftrag": True, "plan": True, "sequenz": True, "skript": True, "fragen": False, "doc": False}
    fertig = stand.naechster_schritt(PLAN, da, 0, 3, [], False, 4, leer=True)
    assert fertig == ("Schritt 3: Die Sequenz fährt der Mensch mit einem Befehl, der Zeile unten; gebaut sind 0 von 3 "
                      "Stufen. Plan, Abnahmetests, Sequenz und Skript sind committet."), fertig
    weiter = stand.naechster_schritt(PLAN, da, 1, 3, [], False, 4, "2", leer=True)
    assert weiter.endswith("sind committet. Derselbe Befehl fährt ab Stufe 2 weiter, er lässt .ralph-state stehen.")
    da.update(sequenz=False, skript=False)
    assert stand.naechster_schritt(PLAN, da, 0, 3, [], False, 4, leer=True) == (
        "Schritt 3: Der Plan steht, seine Sequenz fehlt noch. Plan und Abnahmetests sind committet; jetzt die "
        "Aushärtung allein, die Zeile unten; ein neuer Plan ist dafür nicht nötig (Kit-BL-691).")


def test_ohne_die_neue_angabe_bleibt_alles_wie_vorher():
    """Feldtests rufen naechster_schritt und schritt mit den alten Argumenten."""
    da = {"auftrag": True, "plan": True, "sequenz": True, "skript": True, "fragen": True, "doc": True}
    assert FALLS in stand.naechster_schritt(PLAN, da, 1, 1, [], False, 4, "2", "", "produkt", gebucht=True)
    da.update(fragen=False, doc=False)
    assert "Vorher Plan, Abnahmetests, Sequenz und Skript committen, falls nicht committet (Kit-BL-460)." in (
        stand.naechster_schritt(PLAN, da, 0, 3, [], False, 4))
    da.update(sequenz=False)
    assert "Plan und Abnahmetests committen, falls nicht committet, dann die Aushärtung allein, die Zeile unten;" in (
        stand.naechster_schritt(PLAN, da, 0, 3, [], False, 4))
    assert FALLS in handabnahme.schritt({"n": 1, "umfasst": [1], "datei": "plans/kaskade-1-handabnahme.md"})


# --- BL-784: nach dem Frank-Fix sagt der Berater, wie man es sich ansieht --------------------------------------------

def _blatt(repo, n, text=SEITE):
    s43._schreibe(repo, f"plans/kaskade-{n}-abschluss.md", "# Doc\n")
    if text:
        s43._schreibe(repo, handabnahme.datei(n), text.format(n=n))


def test_ansehen_nennt_befehl_und_adresse_der_letzten_handabnahme(tmp_path):
    _blatt(tmp_path, 1)
    satz = handabnahme.ansehen(tmp_path)
    assert satz == ("Sag ihm dazu, wie er es sich ansieht. Bei seiner letzten Handabnahme "
                    "(plans/kaskade-1-handabnahme.md) startete er im Terminal des Projekts: python3 -m http.server -d "
                    "src 8000 und öffnete http://localhost:8000/ im Browser; ist die Seite dort noch offen, lädt er "
                    "sie nur neu."), satz


def test_ansehen_nimmt_die_juengste_mit_einem_befehl(tmp_path):
    _blatt(tmp_path, 2)
    _blatt(tmp_path, 9, SEITE.replace("8000", "8123"))
    _blatt(tmp_path, 10, "# Handabnahme\n\n## Schritte\n\n1. Die Seite ansehen.\n\n## Ergebnis\n\nAntwort: A\n")
    _blatt(tmp_path, 11, "")
    satz = handabnahme.ansehen(tmp_path)
    assert "kaskade-9-" in satz and "http.server -d src 8123" in satz and "http://localhost:8123/" in satz, satz


def test_ansehen_ohne_browser_und_ohne_alles(tmp_path):
    assert handabnahme.ansehen(tmp_path) == ""
    _blatt(tmp_path, 1, "## Schritte\n\n1. Die Hilfe ansehen:\n\n   ```bash\n   bash src/korn.sh --hilfe\n   ```\n")
    satz = handabnahme.ansehen(tmp_path)
    assert satz.endswith("startete er im Terminal des Projekts: bash src/korn.sh --hilfe."), satz


def test_eine_adresse_am_satzende_verliert_den_punkt(tmp_path):
    _blatt(tmp_path, 1, "## Schritte\n\n1. `php -S 127.0.0.1:8080 -t src`, dann http://127.0.0.1:8080/index.php, und "
                        "lesen.\n")
    assert "und öffnete http://127.0.0.1:8080/index.php im Browser;" in handabnahme.ansehen(tmp_path)


def test_der_hinweis_nach_dem_frank_fix_traegt_es():
    auftrag = {"zeile": frankfix.zeile("bash"), "freigabe": "A", "kaskade": 3, "eingabe": (5, "A"), "art": "frankfix"}
    lage = {"kaskade": 3, "plan": "plans/team-kaskade-3-x.md", "schritt": "Schritt 4: …", "zeile": "", "text": "",
            "ansehen": "Sag ihm dazu, wie er es sich ansieht. X."}
    gut = consultant.Fahrer.hinweis(auftrag, "python3 frankfix", 0, 60, False, [], lage)
    assert gut.endswith(consultant.FRANKFIX_ENDE + " Sag ihm dazu, wie er es sich ansieht. X."), gut
    for code, abgebrochen in ((6, False), (130, True)):
        assert "wie er es sich ansieht" not in consultant.Fahrer.hinweis(auftrag, "x", code, 60, abgebrochen, [], lage)
    assert "wie er es sich ansieht" not in consultant.Fahrer.hinweis(
        dict(auftrag, art="sequenz"), "x", 0, 60, False, [], lage)


def test_der_vermittler_gibt_es_nach_dem_lauf_mit(tmp_path, monkeypatch):
    """Durch den echten Fahrer: Der Lauf ist eine Attrappe, der Hinweis danach nennt den Startbefehl aus dem Blatt."""
    _blatt(tmp_path, 1)
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    fahrer = consultant.Fahrer(tmp_path)
    monkeypatch.setattr(fahrer, "lage", lambda: {"kaskade": 1, "plan": "", "schritt": "", "zeile": "", "text": ""})
    monkeypatch.chdir(tmp_path)

    class Halter:
        def frei(self):
            pass

        def wieder(self, frist):
            pass

    auftrag = {"zeile": "true", "freigabe": "A", "kaskade": 1, "eingabe": (1, "A"),
               "art": "frankfix"}
    assert fahrer.fahren(Halter(), auftrag) == 0
    assert "python3 -m http.server -d src 8000" in fahrer.hinweise[-1], fahrer.hinweise
    auftrag["art"] = "sequenz"
    assert fahrer.fahren(Halter(), auftrag) == 0
    assert "http.server" not in fahrer.hinweise[-1], fahrer.hinweise[-1]


def test_das_blatt_aus_dem_feld_hat_diese_form():
    """Die Vorlage des Kits und das Beispiel hier haben dieselben Abschnitte, sonst fände ansehen im Feld nichts."""
    for abschnitt in ("## Schritte", "## Ergebnis", "Antwort:"):
        assert abschnitt in handabnahme.vorlage({"n": 1, "umfasst": [1]}) and abschnitt in SEITE
    assert Path(handabnahme.datei(4)).name == "kaskade-4-handabnahme.md"
