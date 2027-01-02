"""BL-816 bis BL-818 (Skizze H, Welle S134): das gewählte Aussehen kommt im Plan an, ein roter Plan nicht in den Bau.

WAS DAS FELD ZEIGTE (`Feld Q`, 2027-01-02)
    1. Der Mensch hatte einen Entwurf gewählt, und das Hausmodell hatte ihn in Worte gefasst. Der Berater nannte die
       Datei im Auftrag nur unter Vorbild, statt sie anzuhängen. Plan und Bau lesen den Auftrag: Keine Farbe daraus kam
       im Plan vor, und die alten Tests zum alten Stil galten weiter.
    2. Der Lauf von plan endete rot, und der Berater committete den Plan trotzdem. Danach sah stand nur noch einen
       fertigen Plan, und niemand hätte den Bau aufgehalten.
    3. Die Wünsche an das Zeichenmodell standen als Liste unter der Zeile **Wünsche:**. Gelesen wurde nur der Rest der
       Zeile, und der war leer.
    4. In der Probe danach versprach ein Schritt der Handabnahme „Orange für die kleinen Icons“ (BL-828). Der Berater hatte
       die Farben der Vorlage abgeschrieben; die Icons hatte der Auftrag weggelassen, und orange war auf der Seite nichts.
    5. Verlangt der Auftrag, was ein alter Test ausschließt, schreibt das Modell den Satz dazu ab (BL-634). In vier von vier
       erfundenen Projekten nahm es einen aus seinem eigenen Schnitt, nach jeder Meldung wieder, und der Plan blieb offen
       (BL-830).
    6. In einem davon lag eine leere __init__.py. Der Schnitt erfand, was darin steht, und ließ es entfernen; der Bau konnte
       in die leere Datei dann nichts schreiben und scheiterte dreimal (BL-831).
    7. In einem anderen beschrieb der Plan die Ausgabe eines Skripts ungenau, und Harry meldete die richtige als Fehler. Ein
       Test verlangte sie genau so, aber die Gegenprobe kannte ihn nicht: Frank scheiterte fünfmal daran (BL-832).
    8. Der Aufruf mit den Schritten zum Ausprobieren brach mitten im Satz ab, und das Kit machte einen Leitfaden daraus. Der
       Berater merkte es und schrieb sie noch einmal, diesmal ohne Umlaute (BL-833).
"""
import json
import os

import pytest

import aenderung
import aushaertung
import handabnahme
import planer
import spezialist
import stand
import sweep
import testanpassung
import test_bl452_bl454_s29_was_kaskade3_zeigte as s29
from test_bl444_bl445_s25_testdatei_und_roter_plan import (AUFTRAG, ENTWURF, OHNE_TESTDATEI, PLAN, _git, _projekt,
                                                           _roter_plan, _schreibe, _stand)

WORTE = ("## Aussehen\nSo sieht die Seite aus, abgelesen vom Entwurf, den der Mensch gewählt hat.\n\n"
         "- Farben: Grund #101214, Akzent #d8a93e\n- Karten ohne Rahmen\n")
KOPF = "**Plan:** Kaskade 2 — Neu\n**Typ:** Bau\n**Auftrag:** Ein neues Aussehen.\n**Vorbild:** {vorbild}\n---\n\n"
LAGE = "## Lage\n\n- Die Werkstatt bekommt ein neues Aussehen.\n"


def _mit_entwurf(repo, vorbild="keins", rumpf=LAGE, **worte):
    """Ein Projekt mit Entwürfen in Worten (r2_1 heißt: Runde 2, Entwurf 1) und einem Auftrag dazu."""
    for name, text in worte.items():
        runde, nr = name[1:].split("_")
        _schreibe(repo, f"notizen/entwurf/{runde}/worte-{nr}.md", text)
        _schreibe(repo, f"notizen/entwurf/{runde}/stand.json", '{"titel": "x", "entwuerfe": [{"nr": 1, "richtung": "ruhig"}]}')
    _schreibe(repo, AUFTRAG, KOPF.format(vorbild=vorbild) + rumpf)
    return planer.auftrag_lesen(repo, AUFTRAG)


@pytest.fixture(autouse=True)
def _notizen(monkeypatch):
    monkeypatch.delenv("WERKBANK_NOTIZEN", raising=False)


# --- BL-816: das Aussehen aus dem gewählten Entwurf -----------------------------------------------------------------

@pytest.mark.parametrize("vorbild, rumpf", [
    ("notizen/entwurf/2/worte-3.md (Entwurf 3, hell)", LAGE),
    ("keins", LAGE + "- Gewählt: `notizen/entwurf/2/worte-3.md`, wie besprochen.\n"),
    ("der Entwurf 3", LAGE),
    ("keins", LAGE + "- Der Mensch nahm Entwurf 3.\n")])
def test_das_aussehen_kommt_aus_dem_genannten_entwurf(git_repo, vorbild, rumpf):
    a = _mit_entwurf(git_repo, vorbild, rumpf, r1_3="## Aussehen\n- aus der ersten Runde\n", r2_3=WORTE, r2_1="## Aussehen\nx\n")
    assert a["entwurf"] == "notizen/entwurf/2/worte-3.md"
    dazu = f"{WORTE.strip()}\n\nWas der Auftrag weiter oben anders sagt, geht vor."
    assert a["rumpf"] == f"{rumpf.strip()}\n\n{dazu}" and a["text"].endswith(f"\n\n{dazu}\n")
    assert planer._AUSSEHEN.search(a["rumpf"]).group(1).count("#d8a93e") == 1
    plan = planer.plan_text(a, [], [], ["naht: x.y: z."])
    assert "Akzent #d8a93e" in plan
    assert ("- Das Aussehen stand nicht im Auftrag, er nannte nur den Entwurf: Es kommt aus notizen/entwurf/2/worte-3.md "
            "(Kit-BL-816).\n") in plan


def test_steht_es_schon_da_bleibt_der_auftrag_wie_er_ist(git_repo):
    eigen = LAGE + "\n## Aussehen\n\n- Alles in Grün.\n"
    a = _mit_entwurf(git_repo, "notizen/entwurf/1/worte-1.md", eigen, r1_1=WORTE)
    assert a["entwurf"] == "" and a["rumpf"] == eigen.strip()
    assert "BL-816" not in planer.plan_text(a, [], [], ["naht: x.y: z."])


@pytest.mark.parametrize("vorbild", ["keins", "notizen/entwurf/1/worte-2.md", "Entwurf 2", "der Entwurf von gestern",
                                     "notizen/entwurf/1/1.png"])
def test_ohne_einen_genannten_entwurf_raet_das_kit_nicht(git_repo, vorbild):
    a = _mit_entwurf(git_repo, vorbild, r1_1=WORTE)
    assert (a["entwurf"], a["rumpf"]) == ("", LAGE.strip())


def test_nennt_er_zwei_haelt_es_mit_dem_befehl_an(git_repo, monkeypatch, capsys):
    with pytest.raises(planer.PlanFalsch) as fehler:
        _mit_entwurf(git_repo, "Entwurf 1, nicht Entwurf 2", r1_1=WORTE, r1_2=WORTE)
    satz = (f"{AUFTRAG}: Er nennt mehrere Entwürfe (notizen/entwurf/1/worte-1.md, notizen/entwurf/1/worte-2.md), und der "
            f"Abschnitt ## Aussehen fehlt. Häng den an, den der Mensch gewählt hat: cat <Datei> >> {AUFTRAG} (Kit-BL-816)")
    assert str(fehler.value) == satz
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-qm", "auftrag")
    assert satz in _stand(git_repo, monkeypatch, capsys), "stand sagt es, bevor ein Modell lädt"


def test_was_der_mensch_fuer_alles_festlegt_steht_dahinter(git_repo, monkeypatch):
    monkeypatch.setattr(planer.projektregeln, "fuer_den_plan", lambda wurzel: "## Regeln\n\n- Immer groß.")
    a = _mit_entwurf(git_repo, "Entwurf 1", r1_1=WORTE)
    assert a["rumpf"].endswith("anders sagt, geht vor.\n\n## Regeln\n\n- Immer groß.")
    assert "Regeln" not in planer._AUSSEHEN.search(a["rumpf"]).group(1)


def test_der_lauf_sagt_es_gleich_am_anfang(git_repo, monkeypatch, capsys):
    _mit_entwurf(git_repo, "Entwurf 1", r1_1=WORTE)
    monkeypatch.chdir(git_repo)
    monkeypatch.setattr(planer, "_lauf", lambda wurzel, a, *rest: (0, a["rumpf"]))
    code, rumpf = planer.lauf(git_repo, AUFTRAG)
    assert code == 0 and "#d8a93e" in rumpf
    assert ("werkbank: plan: Das Aussehen kommt aus notizen/entwurf/1/worte-1.md, der Auftrag nennt den Entwurf nur "
            "(Kit-BL-816)") in capsys.readouterr().err


# --- BL-817: ein Plan aus einem roten Lauf ---------------------------------------------------------------------------

def _roter_plan_committet(repo):
    _projekt(repo, OHNE_TESTDATEI)
    _roter_plan(repo)
    _git(repo, "add", "plans")
    _git(repo, "commit", "-qm", "docs(plan): Kaskade 2")


def test_stand_erkennt_ihn_auch_committet(git_repo, monkeypatch, capsys):
    _roter_plan_committet(git_repo)
    aus = _stand(git_repo, monkeypatch, capsys)
    assert (f"Der Plan ist committet, stammt aber aus einem Lauf, der nicht grün endete (Entwurf {ENTWURF}): So baut ihn "
            "niemand zu Ende; verwerfen (Kit-BL-817).") in aus
    assert (f"Nächster Schritt laut Briefing: Schritt 2: den Plan verwerfen (werkbank.py verwerfen {PLAN}), die Ursache "
            "aus dem Entwurf") in aus
    assert planer.verwerfen(git_repo, PLAN)[1] and "nicht grün endete" not in _stand(git_repo, monkeypatch, capsys)


@pytest.mark.parametrize("zeit, gleich_neu", [("2026-12-12T10:09:57+01:00", True), ("2099-12-12T10:09:57+01:00", False)],
                         ids=["Update nach dem Halt", "Halt nach dem Update"])
def test_nach_einem_update_plant_er_gleich_neu(git_repo, monkeypatch, capsys, zeit, gleich_neu):
    """Kit-BL-826: In der Probe zerlegte der Berater auf „Hallo“ hin sieben Minuten lang den alten Plan, suchte die Ursache
    und schrieb den Auftrag um. Der Halt lief mit dem alten Kit, und mit dem neuen gab es sie nicht mehr."""
    _projekt(git_repo, OHNE_TESTDATEI)
    _roter_plan(git_repo)
    _schreibe(git_repo, "team/.kit-stand", "neu\n")
    _git(git_repo, "add", "team")
    _git(git_repo, "commit", "-qm", "chore: T.E.A.M. aktualisiert")
    _stand(git_repo, monkeypatch, capsys)
    monkeypatch.setattr(stand, "letzter_eintrag", lambda: {
        "zeit": zeit, "art": "plan", "ergebnis": "fehler", "exit": 7, "grund": "Die Vorlagen machen vorhandene Tests rot"})
    assert stand.stand(git_repo) == 0
    aus = capsys.readouterr().out
    assert ("Nach diesem Halt kam ein Update des Kits" in aus) is gleich_neu
    assert (f"Nächster Schritt laut Briefing: Schritt 2: den Plan verwerfen (werkbank.py verwerfen {PLAN}) und mit demselben "
            "Auftrag neu planen. Den alten Entwurf liest du nicht, und die Ursache suchst du nicht" in aus) is gleich_neu, aus
    assert ("die Ursache aus dem Entwurf" in aus) is not gleich_neu


@pytest.mark.parametrize("danach, gilt", [
    (None, True),
    (("", "fehler", "PlanFalsch: den Plan gibt es schon"), True),  # der Lauf hielt an, bevor er etwas schrieb
    (("#schnitt", "ok", ""), False),
    (("", "ok", ""), False)], ids=["nichts danach", "nicht geschrieben", "neuer Schnitt", "neuer Plan"])
def test_ein_neuer_plan_erbt_das_urteil_ueber_den_alten_nicht(git_repo, monkeypatch, capsys, danach, gilt):
    """Kit-BL-827: Der Bau des ersten Plans war an einem alten Test gescheitert. Der neue Plan war grün, und stand riet
    trotzdem, ihn zu verwerfen; der Berater tat es und plante noch einmal."""
    s29._committeter_plan(git_repo)
    _schreibe(git_repo, s29.PLAN, "# Kaskade 3 — Text\n\n## Stufe 1 — Gruß\n\n" + s29.Z + "bauauftrag\naendern: src/text.py\n"
                                  "abnahme: tests/test_k3_stufe1.py\n" + s29.Z + "\n")
    _schreibe(git_repo, s29.AUFTRAG, s29.KOPF + "## Lage\n\n- Der Gruß wird neu.\n- Geänderte Datei: tests/test_text.py\n")
    _schreibe(git_repo, ".ralph-plan", s29.PLAN + "\n")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-qm", "docs(plan): Kaskade 3 - Plan und Zeiger")
    bau = {"zeit": "2027-01-02T10:18:37+01:00", "quelle": f"{s29.PLAN}#stufe-1", "art": "bau", "exit": 6}
    rot = dict(bau, ergebnis="fehler", grund="Versuch 3: Abnahme grün, aber die Tests der geänderten Dateien sind rot (Code 1)\n"
                                             "tests/test_text.py:9: AssertionError")
    gruen = dict(bau, ergebnis="abgelehnt", grund="Abnahmetests ohne Änderung grün — sie prüfen nichts")
    spaeter = [dict(zeit="2027-01-02T13:10:07+01:00", art="plan", quelle=s29.PLAN + danach[0], ergebnis=danach[1],
                    grund=danach[2], exit=0 if danach[1] == "ok" else None)] if danach else []

    def protokoll(eintrag):
        _schreibe(git_repo, "notizen/protokoll.jsonl", "".join(json.dumps(z) + "\n" for z in [eintrag, *spaeter]))
    monkeypatch.chdir(git_repo)
    monkeypatch.setenv("WERKBANK_NOTIZEN", "notizen")
    protokoll(gruen)
    assert stand.bau_abgelehnt(git_repo, s29.PLAN) == (1 if gilt else None)
    protokoll(rot)
    assert stand.bestand_rot(git_repo, s29.PLAN, 1) == (["tests/test_text.py"] if gilt else [])
    assert stand.stand(git_repo) == 0
    aus = capsys.readouterr().out
    assert ("Stufe 1: bau scheiterte an vorhandenen Tests (tests/test_text.py)" in aus) is gilt
    assert (f"der Plan ist veraltet, die Sequenz noch einmal zu fahren endet wieder so, auch nach einem Update. Den Plan "
            f"verwerfen (werkbank.py verwerfen {s29.PLAN}" in aus) is gilt, aus
    assert ("Schritt 3: " in aus) is not gilt


def test_ist_eine_stufe_gebaut_gilt_der_plan(git_repo, monkeypatch, capsys):
    _roter_plan_committet(git_repo)
    _git(git_repo, "commit", "--allow-empty", "-qm", "feat(stufe1): Wert")
    assert "nicht grün endete" not in _stand(git_repo, monkeypatch, capsys)


def test_die_aushaertung_nimmt_ihn_nicht_an(git_repo, monkeypatch, capsys):
    _roter_plan_committet(git_repo)
    monkeypatch.chdir(git_repo)
    assert aushaertung.verb(PLAN, lokal=True) == 3
    assert (f"werkbank: aushaertung: {PLAN} stammt aus einem Lauf, der nicht grün endete (Entwurf {ENTWURF}), auch wenn er "
            f"committet ist. Verwirf ihn: werkbank.py verwerfen {PLAN}; was fehlte, steht im Entwurf, und der Auftrag "
            "bleibt (Kit-BL-817)") in capsys.readouterr().err
    # Im Cloud-Team richtet der Architekt einen Plan selbst; dort prüft aushaertung wie bisher, was im Plan steht
    assert aushaertung.verb(PLAN, lokal=False) != 0 and "BL-817" not in capsys.readouterr().err


def test_ein_plan_nach_dem_entwurf_ist_keiner(git_repo, monkeypatch, capsys):
    """Nach dem roten Lauf schrieb plan ihn neu, und der Lauf endete grün: Der Entwurf ist älter."""
    _roter_plan_committet(git_repo)
    os.utime(git_repo / ENTWURF, (1, 1))
    monkeypatch.chdir(git_repo)
    aushaertung.verb(PLAN, lokal=True)
    assert "BL-817" not in capsys.readouterr().err and "nicht grün endete" not in _stand(git_repo, monkeypatch, capsys)


# --- BL-818: Wünsche über mehrere Zeilen -----------------------------------------------------------------------------

INHALT = "\n## Inhalt\nLeiste oben: links „Speiche“, rechts „Preise“\nAnfang: „Dein Rad“, „Komm vorbei“\n"


@pytest.mark.parametrize("kopf, seite, wuensche", [
    ("**Seite:** Eine Werkstatt.\n**Wünsche:** dunkel, viel Platz\n", "Eine Werkstatt.", "dunkel, viel Platz"),
    ("**Seite:** Eine Werkstatt,\nfür alle.\n\n**Wünsche:**\n- dunkel\n\n- viel Platz\n", "Eine Werkstatt,\nfür alle.",
     "- dunkel\n- viel Platz"),
    ("**Wünsche:** dunkel\nund groß\n**Seite:** Eine Werkstatt.\n", "Eine Werkstatt.", "dunkel\nund groß"),
    ("**Seite:** Eine Werkstatt.\n", "Eine Werkstatt.", ""),
    ("**Seite:** Eine Werkstatt.\n**Wünsche:** keine\n### Notiz\nnicht für den Zeichner\n", "Eine Werkstatt.", "keine")])
def test_ein_feld_reicht_bis_zum_naechsten(kopf, seite, wuensche):
    a = spezialist.auftrag_aus(f"# Entwurf: Speiche\n\n{kopf}{INHALT}")
    assert (a["seite"], a["wuensche"]) == (seite, wuensche)


def test_eine_leere_seite_faellt_weiter_auf():
    with pytest.raises(spezialist.EntwurfFalsch, match="sagt in einem Satz, was für eine Seite das ist"):
        spezialist.auftrag_aus(f"# Entwurf: Speiche\n\n**Seite:**\n**Wünsche:** dunkel\n{INHALT}")


def test_die_wuensche_kommen_beim_zeichner_an():
    a = spezialist.auftrag_aus(f"# Entwurf: Speiche\n\n**Seite:** Eine Werkstatt.\n**Wünsche:**\n- dunkel wie Schiefer\n{INHALT}")
    assert spezialist.FARBE.search(a["wuensche"]), "dann gilt seine Farbe statt der Vorgabe der Richtung"


# --- BL-828: die Schritte versprechen keine Farbe, die es auf der Seite nicht gibt ---------------------------------------

STIL = ":root { --grund: #fdf6ec; --akzent: #0f766e; }\na:focus { outline: 2px solid #1d4ed8; }\n"
SEITE = "<!doctype html>\n<title>Speiche</title>\n<h1>Rad &#8203;und mehr</h1>\n"


def _schritte(repo, satz, stack="js", **dateien):
    """Was das Kit an zwei Schritten auszusetzen hat; der zweite sagt satz. dateien legt es dazu (stil=… ist style.css)."""
    _schreibe(repo, "werkbank.toml", f'[techstack]\nstack = "{stack}"\n')
    _schreibe(repo, "src/index.html", SEITE)
    _schreibe(repo, "src/style.css", dateien.pop("stil", STIL))
    for name, text in dateien.items():
        _schreibe(repo, "src/" + name.replace("_", "."), text)
    return handabnahme.schritte_fehler(f"## Schritte\n\n1. Öffne die Seite. Sie hat einen hellen Grund.\n2. Schau dir die "
                                       f"Farben an: {satz}\n\n## Antwort\n", repo)


FEHLT = ("Schritt 2 verspricht {}, und in der Seite steht nirgends eine solche Farbe: Nimm sie heraus; verlangt der Auftrag sie, "
         "sag dem Menschen dazu, dass sie fehlt")


@pytest.mark.parametrize("satz, farben", [
    ("Petrol als Hauptfarbe, Orange für die kleinen Icons.", ["Orange"]),
    ("Die Knöpfe sind orange, die Leiste ist hellgelb.", ["Orange", "Gelb"]),
    ("Grüne Leiste, rosafarbene Karten und ein pinker Rand.", ["Rosa", "Pink"]),
    ("Der Knopf ist türkis, und die Schrift ist dunkelgrün.", []),
    ("Die Knöpfe sind nicht mehr orange. Kein Orange, kein Gelb.", []),
    ("Oben steht „Orange“, im Feld `gelb`, auf dem Knopf \"Rosa\".", []),
    ("Trag Orangen in die Liste ein.", []),
    ("Ein leeres Feld bekommt einen roten Rand, ein Link ist blau.", [])])
def test_ein_schritt_verspricht_keine_fremde_farbe(git_repo, satz, farben):
    assert _schritte(git_repo, satz) == [FEHLT.format(f) for f in farben]


@pytest.mark.parametrize("dateien", [
    {"stil": "h1 { color: #f08a24; }"}, {"stil": "h1 { color: #f82; }"}, {"stil": "h1 { color: rgb(240 138 36 / 90%); }"},
    {"stil": "h1 { color: rgba(94%, 80%, 66%, 1); }"}, {"stil": "h1 { color: hsl(29, 87%, 54%); }"},
    {"stil": "h1 { color: orange; }"}, {"stil": "h1 { color: oklch(0.7 0.16 55); }"},
    {"stil": "h1 { color: rgb(var(--akzent)); }"}, {"zeichen_svg": '<svg><path fill="#f08a24"/></svg>'},
    {"karte_js": 'stift.fillStyle = "#f08a24";\n'}, {"foto_png": "x"}, {"mehr_html": "<p>🔧 Reparatur</p>\n"}])
def test_wo_die_farbe_herkommen_kann_schweigt_das_kit(git_repo, dateien):
    assert _schritte(git_repo, "Die kleinen Icons sind orange.", **dateien) == []


def test_eine_fast_weisse_farbe_ist_kein_orange(git_repo):
    """Der Grund #fdf6ec liegt im Farbton von Orange, und niemand nennt ihn so."""
    assert _schritte(git_repo, "Die Karten sind orange.") == [FEHLT.format("Orange")]


def test_nur_bei_einer_seite(git_repo):
    assert _schritte(git_repo, "Die Meldung ist gelb.", stack="php") == [FEHLT.format("Gelb")]
    assert _schritte(git_repo, "Die Meldung ist gelb.", stack="python") == []


# --- BL-830: wer den falschen Satz abschreibt, sieht den nächsten -------------------------------------------------------

FALL = "tests/test_k1_stufe2.py::test_export"
ZIEL = ("## Ziel\n\nDen Export als CSV nutzt keiner. Bitte ganz herausnehmen, auch den Code dahinter.\n\n## Entscheide\n\n"
        "- Alles andere bleibt, wie es ist.\n")
SCHNITTSTELLE = ("## Ziel\n\nDer Export geht als CSV in eine Tabelle.\n\n## Schnittstelle\n\n- `src/main.py`: den Befehl "
                 "`export` gibt es nicht mehr; `neu` und `liste` bleiben.\n- Die Meldung beim Start bleibt kurz.\n")
FALSCH = "Entfernt den Import von `als_csv` und die Verzweigung in `lauf`, die den CSV-Export auslöst."


@pytest.mark.parametrize("rumpf, satz, wo, nah", [
    (ZIEL, FALSCH, "Im Auftrag", "Den Export als CSV nutzt keiner."),
    (SCHNITTSTELLE, FALSCH, "Unter Schnittstelle",
     "`src/main.py`: den Befehl `export` gibt es nicht mehr; `neu` und `liste` bleiben."),
    (SCHNITTSTELLE + "\n## Aussehen\n\n- Die Karten sind rund und hell.\n", "Die Ecken der Karten werden runder gezeichnet.",
     "Unter Schnittstelle oder Aussehen", "Die Karten sind rund und hell."),
    (ZIEL.replace("Export", "Ausdruck"), "Entfernt die Verzweigung in `lauf` und ihren Knopf.", "Im Auftrag", None)])
def test_wer_falsch_abschreibt_sieht_den_naechsten_satz(rumpf, satz, wo, nah):
    with pytest.raises(planer.NichtInForm) as e:
        planer.gewollt_lesen(f"gewollt: {FALL}: {satz}", rumpf, [FALL])
    assert str(e.value) == (
        f"gewollt: {FALL}: {wo} steht dieser Satz nicht: {satz} — schreib ihn Zeichen für Zeichen ab, mit mindestens vier "
        "Wörtern. " + (f"Am nächsten kommt dort: „{nah}“. " if nah else "")
        + "Gibt es keinen, der die Änderung verlangt, richtest du die Vorlage")
    if nah:
        assert planer.gewollt_lesen(f"gewollt: {FALL}: {nah}", rumpf, [FALL]) == ("", {FALL: nah})


@pytest.mark.parametrize("satz, text, nah", [
    ("Das wird nicht mehr so sein, und der Export geht.",
     "Das ist nicht mehr wie es war und wird auch nie so. Der Export endet hier ganz.", "Der Export endet hier ganz."),
    ("Das Protokoll entsteht nicht mehr.", "Die Protokolldatei liest heute niemand.", "Die Protokolldatei liest heute niemand."),
    ("Der Export entfällt.", "Export weg. Den Export braucht hier niemand.", "Den Export braucht hier niemand."),
    ("Die Zeile entfällt hier ganz.", "Den Ausdruck als CSV nutzt keiner. Eine Liste der Exporte sieht niemand.",
     "Eine Liste der Exporte sieht niemand."),
    ("Der Export entfällt.", "## Export als eigene Seite\n\nAlles bleibt so.", "")])
def test_der_naechste_satz(satz, text, nah):
    assert planer._naechster_satz(satz, FALL, text) == nah


def test_die_vorgabe_sagt_woraus_der_satz_kommt():
    mit, ohne = planer._gewollt_vorgabe(SCHNITTSTELLE), planer._gewollt_vorgabe(ZIEL)
    assert mit.startswith(planer.GEWOLLT) and "weil ein Satz im Auftrag genau das verlangt" in ohne
    assert mit.endswith("unter === AUFTRAG ===, dort unter Schnittstelle, nie unter === SCHNITT === oder === DIESE STUFE ===.\n")
    assert ohne.endswith("unter === AUFTRAG ===, nie unter === SCHNITT === oder === DIESE STUFE ===.\n")
    assert "mit dem Satz aus dem Auftrag Zeichen für Zeichen" in ohne and "Satz aus der Schnittstelle" in mit


# --- BL-831: eine leere Datei -------------------------------------------------------------------------------------------

def _block(pfad, suche, neu):
    return f"datei: {pfad}\n<<<<<<< SEARCH\n{suche}=======\n{neu}>>>>>>> REPLACE\n"


@pytest.mark.parametrize("inhalt", ["", "\n", "\r\n\n"])
def test_in_eine_leere_datei_schreibt_der_bau_einfach(git_repo, inhalt):
    (git_repo / "src").mkdir()
    (git_repo / "src/__init__.py").write_bytes(inhalt.encode())
    bloecke = aenderung.lies(_block("src/__init__.py", "", "A = 1\n") + "\n" + _block("src/__init__.py", "A = 1\n", "A = 2\n"))
    stand = aenderung.wende_an(git_repo, bloecke, ["src/__init__.py"], [])
    assert (git_repo / "src/__init__.py").read_bytes() == b"A = 2\n"
    assert stand.vorher == {"src/__init__.py": inhalt.encode()} and stand.neu == []
    aenderung.zuruecksetzen(git_repo, stand)
    assert (git_repo / "src/__init__.py").read_bytes() == inhalt.encode()


def test_in_einer_vollen_bleibt_es_verboten(git_repo):
    _schreibe(git_repo, "src/a.py", "A = 1\n")
    _schreibe(git_repo, "src/leer.py", "")
    zweimal = _block("src/leer.py", "", "A = 1\n") + "\n" + _block("src/leer.py", "", "B = 1\n")
    for text in (_block("src/a.py", "", "B = 1\n"), _block("src/a.py", "A = 1\n", "") + "\n" + _block("src/a.py", "", "B = 1\n"),
                 _block("src/fehlt.py", "", "B = 1\n"), zweimal):
        with pytest.raises(aenderung.Unbrauchbar, match="leerer SEARCH-Teil bei einer bestehenden Datei"):
            aenderung.wende_an(git_repo, aenderung.lies(text), ["src/a.py", "src/fehlt.py", "src/leer.py"], [])
    assert [(git_repo / f"src/{n}.py").read_text(encoding="utf-8") for n in ("a", "leer")] == ["A = 1\n", ""]


def test_die_uebersicht_sagt_dass_sie_leer_ist(git_repo):
    _schreibe(git_repo, "src/logik/__init__.py", "")
    _schreibe(git_repo, "src/logik/a.py", '"""Zahlen."""\n')
    assert planer.uebersicht(git_repo) == "src/logik/__init__.py (leer)\nsrc/logik/a.py: Zahlen.\n"


# --- BL-832: die Gegenprobe sieht, was Tests verlangen -------------------------------------------------------------------

FUND = ("### Die Ausgabe trägt ein Präfix\n- **Erwartung**: Zusicherung \"gibt den Namen der Sicherung aus\": nur der Name\n"
        "- **Realität**: Ausgegeben wird `Gesichert: bilder.tar.gz`.\n")
NENNT = ('def test_die_ausgabe_nennt_die_sicherung(tmp_path):\n    assert lauf(tmp_path).startswith("Gesichert: ")\n')
ANDERE = ("import pytest\n\n\ndef lauf(ort):\n    return 'x'\n\n\n"
          "def test_die_quelle_bleibt_liegen(tmp_path):\n    assert lauf(tmp_path)\n\n\n"
          "@pytest.mark.parametrize('tage', [1, 30])\ndef test_alte_gehen_weg(tage):\n    assert tage\n\n\n")


def test_gezeigt_wird_der_testfall_der_vom_selben_handelt(git_repo):
    assert testanpassung.zum_fund(git_repo, FUND, 4000) == "", "ohne Tests nichts"
    _schreibe(git_repo, "tests/test_k1_stufe1.py", ANDERE + NENNT)
    _schreibe(git_repo, "tests/test_k1_stufe2.py", "das ist kein Python (\n")
    _schreibe(git_repo, "tests/hilfe.py", NENNT)
    assert testanpassung.zum_fund(git_repo, FUND, 4000) == f"--- tests/test_k1_stufe1.py ---\n{NENNT.strip()}"
    assert testanpassung.zum_fund(git_repo, FUND, 40) == "", "was nicht hineinpasst, fehlt ganz"
    assert testanpassung.zum_fund(git_repo, "### Zu viele\n- **Realität**: Nach 30 Tagen gehen alte weg.\n", 4000) == (
        "--- tests/test_k1_stufe1.py ---\n@pytest.mark.parametrize('tage', [1, 30])\ndef test_alte_gehen_weg(tage):\n"
        "    assert tage")
    assert testanpassung.zum_fund(git_repo, "### x\n- **Realität**: 12 > 7\n", 4000) == ""


def test_was_der_fund_zitiert_zaehlt_mehr(git_repo):
    """Sonst gewönne der Fall, der nur die Alltagswörter der Meldung teilt."""
    _schreibe(git_repo, "tests/test_k1_stufe1.py", NENNT + "\n\ndef test_ausgabe():\n    assert trägt(präfix)\n")
    assert "def test_ausgabe()" not in testanpassung.zum_fund(git_repo, FUND, 4000)
    ohne_zitat = FUND.replace("`", "").replace('"', "")
    assert "def test_ausgabe()" in testanpassung.zum_fund(git_repo, ohne_zitat, 4000)


def test_ein_wort_das_fast_jeder_fall_nennt_zaehlt_wenig(git_repo):
    viele = "".join(f"def test_ausgabe_{n}():\n    assert ausgabe({n})\n\n\n" for n in range(3))
    _schreibe(git_repo, "tests/test_k1_stufe1.py", viele + "def test_bilder():\n    assert bilder\n")
    text = testanpassung.zum_fund(git_repo, "### Die Ausgabe der Bilder\n", 4000)
    assert [z for z in text.split("\n") if z.startswith("def ")] == ["def test_bilder():"]


def test_die_gegenprobe_bekommt_ihn_zu_lesen(git_repo):
    plan = "plans/team-kaskade-1-x.md"
    _schreibe(git_repo, plan, "# Kaskade 1 — A\n\n**Auftrag:** Ein Skript sichert.\n\n## Schnittstelle\n\n- Ein Aufruf.\n")
    _schreibe(git_repo, "src/sichern.sh", 'echo "Gesichert: $1.tar.gz"\n')
    dateien = {"src/sichern.sh": 'echo "Gesichert: $1.tar.gz"\n'}
    ohne = sweep.anfrage_gegenprobe(git_repo, plan, FUND, dateien)
    assert "WAS TESTS" not in ohne
    _schreibe(git_repo, "tests/test_k1_stufe1.py", ANDERE + NENNT)
    dazu = f"{sweep.TESTS_DAZU}```python\n--- tests/test_k1_stufe1.py ---\n{NENNT.strip()}\n```\n"
    assert sweep.anfrage_gegenprobe(git_repo, plan, FUND, dateien) == f"{ohne}\n{dazu}"
    assert "Dann gilt der Fund nicht, außer ein Satz des Auftrags verlangt es ausdrücklich anders." in sweep.TESTS_DAZU
    assert sweep.TESTS_DAZU.endswith("Prüft keiner den Fall, sagen sie nichts über den Fund.\n")


# --- BL-833: der Leitfaden ist ganz und richtig geschrieben --------------------------------------------------------------

OHNE = "Umlaute fehlen ({}): Der Mensch liest das so. Schreib alle Schritte noch einmal, mit ä, ö, ü und ß"
AB = ("Der letzte Schritt bricht mitten im Satz ab, an einem geraden Anführungszeichen: Schreib alle noch einmal, jedes Zitat "
      "vorn mit „ und hinten mit “")


@pytest.mark.parametrize("schritte, fehler", [
    ('1. Öffne die Seite.\n2. Im Tab steht „Rad und mehr". Oben steht „Spei', [AB]),
    ("1. Oeffne die Seite.\n2. Im Fuss steht, seit wann sie laeuft.", [OHNE.format("Oeffne → Öffne, laeuft → läuft")]),
    ('1. Öffne die Seite.\n2. Im Tab steht „Rad und mehr“, oben „Speiche".', []),
    ("1. Die Ausgabe ist `laeuft` oder „Der Server laeuft“.\n2. Sonst:\n   ```\n   ./pruefe.sh --fuer alle\n   ```", []),
    ("1. Die neue Quelle steht unter Aktuelles.\n2. Frau Mueller steht darin.", [])])
def test_der_leitfaden_ist_ganz_und_richtig_geschrieben(git_repo, schritte, fehler):
    assert handabnahme.schritte_fehler(f"# Blatt\n\n## Schritte\n\n{schritte}\n\n## Ergebnis\n\nAntwort: „\n") == fehler


def test_der_berater_bekommt_es_gesagt():
    assert handabnahme.pruefsatz([AB]).startswith("Die Schritte sind noch keine Handabnahme: Der letzte Schritt bricht")
