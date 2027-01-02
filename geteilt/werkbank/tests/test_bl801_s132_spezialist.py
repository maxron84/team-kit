"""Der Spezialist für Entwürfe (Skizze H, Welle S132, Kit-BL-801): Ein Zeichenmodell malt in ComfyUI drei Entwürfe einer
Webseite, der Mensch wählt, und das Hausmodell fasst die Wahl in Worte. Hier ohne beide Modelle: ComfyUI und die Antworten
des Hausmodells sind Attrappen, die Inhalte erfunden."""
import contextlib
import hashlib
import http.client
import http.server
import io
import json
import os
import re
import socket
import subprocess
import sys
import threading
import types
from pathlib import Path

import pytest

import bildmass
import comfyui
import consultant
import lmsteuerung
import spezialist

WERKBANK = Path(spezialist.__file__).resolve().parent
NUR_LINUX = pytest.mark.skipif(sys.platform != "linux", reason="das Zeichnen übers Kit gibt es nur für Linux")

AUFTRAG = """# Entwurf: Radwerkstatt Speiche

**Seite:** die Website einer Fahrradwerkstatt, für Leute aus der Nachbarschaft
**Wünsche:** warm, nicht bunt

## Inhalt
Leiste oben: links „Radwerkstatt Speiche“, rechts die Verweise „Leistungen“, „Kontakt“
Anfang: große Überschrift „Dein Rad fährt morgen wieder“, Knopf „Preise ansehen“
Abschnitt „Leistungen“, zwei Karten:
- „Inspektion“: „Bremsen, Schaltung und Licht.“
- „Laufräder“: „Speichen ersetzen.“
Ganz unten: „Impressum“
"""
TEXTE = ["Radwerkstatt Speiche", "Leistungen", "Kontakt", "Dein Rad fährt morgen wieder", "Preise ansehen", "Inspektion",
         "Bremsen, Schaltung und Licht.", "Laufräder", "Speichen ersetzen.", "Impressum"]
# ein PNG mit einem Bildpunkt
PUNKT = bytes.fromhex("89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c4890000000d49444154789c6360f8cf"
                      "c0000003010100c9fe92ef0000000049454e44ae426082")


def _ebene(text, oben, unten, links=0.05, rechts=0.95):
    return {"description": text, "coordinates": f"cx: {(links + rechts) / 2:.3f}, cy: {(oben + unten) / 2:.3f}, "
            f"w: {rechts - links:.3f}, h: {unten - oben:.3f}", "hierarchy_and_relation": "stacked",
            "color_specs": ["#F6F0E3"]}


def _antwort(hoehe=0.95):
    """Ein Auftrag fürs Zeichenmodell, wie das Hausmodell ihn schreibt: Grund und je Text eine Ebene."""
    schritt = hoehe / len(TEXTE)
    ebenen = [_ebene("warm paper", 0, 1, 0, 1)] + [_ebene(f"Text '{t}', bold", i * schritt, (i + 0.9) * schritt)
                                                   for i, t in enumerate(TEXTE)]
    return json.dumps({"canvas_settings": {"aspect_ratio": "2:3"}, "layers": ebenen}, ensure_ascii=False)


WORTE = ("- Gedanke: ein Plakat in Creme und Braun, zuerst die große Überschrift „Dein Rad fährt morgen wieder“\n"
         "## Farben\n- Grund #F6F0E3, Flächen #EFE6D4, Schrift #1C1A17, Linien #D9CDB6\n"
         + "- Abschnitt mit Karten in einer Reihe, am Handy untereinander, Abstand 16 Pixel, Rand 1 Pixel\n" * 10)


ATTRAPPE = f"""import http.server, json, os, pathlib, sys
port, mehr = int(sys.argv[1]), sys.argv[2:]
bilder = pathlib.Path(mehr[mehr.index("--output-directory") + 1]) if "--output-directory" in mehr else None
art, verlauf = os.environ.get("ATTRAPPE", ""), {{}}
if art == "startet nicht":
    sys.exit("ImportError: torch fehlt")


class A(http.server.BaseHTTPRequestHandler):
    def sag(self, daten, status=200):
        roh = json.dumps(daten).encode()
        self.send_response(status)
        self.send_header("Content-Length", str(len(roh)))
        self.end_headers()
        self.wfile.write(roh)

    def do_GET(self):
        nr = self.path.rpartition("/")[2]
        if self.path.startswith("/history/") and art == "stirbt":
            print("RuntimeError: die Karte ist weg", flush=True)
            os._exit(1)
        self.sag({{nr: verlauf[nr]}} if nr in verlauf else {{}})

    def do_POST(self):
        prompt = json.loads(self.rfile.read(int(self.headers["Content-Length"])))["prompt"]
        with open(pathlib.Path(__file__).with_name("gerufen"), "a", encoding="utf-8") as datei:
            datei.write(json.dumps({{"mehr": mehr, "prompt": prompt}}) + "\\n")
        if art == "nimmt nicht an":
            return self.sag({{"error": "Value not in list: unet_name"}}, 400)
        nr = str(len(verlauf) + 1)
        if art == "scheitert":
            verlauf[nr] = {{"outputs": {{}}, "status": {{"status_str": "error", "messages": [["execution_start", {{}}], [
                "execution_error", {{"node_type": "SamplerCustomAdvanced", "exception_message": "Allocation on device"}}]]}}}}
        else:
            (bilder / f"b{{nr}}.png").write_bytes(bytes.fromhex({PUNKT.hex()!r}))
            verlauf[nr] = {{"status": {{"status_str": "success"}}, "outputs": {{"17": {{"images": [
                {{"filename": f"b{{nr}}.png", "subfolder": ""}}]}}}}}}
        self.sag({{"prompt_id": nr}})

    def log_message(self, *a):
        pass


http.server.ThreadingHTTPServer(("127.0.0.1", port), A).serve_forever()
"""


@pytest.fixture
def kiste(tmp_path, monkeypatch):
    """Ein eingerichteter Spezialist mit Attrappen: ComfyUI schreibt mit, was es bekam, und malt einen Punkt."""
    ort, wurzel = tmp_path / "ComfyUI", tmp_path / "projekt"
    (ort / ".venv" / "bin").mkdir(parents=True)
    (ort / ".venv" / "bin" / "python").touch()
    (wurzel / "notizen" / "entwurf").mkdir(parents=True)
    monkeypatch.setenv("WERKBANK_COMFYUI", str(ort))
    monkeypatch.delenv("WERKBANK_NOTIZEN", raising=False)  # conftest lenkt sie um; hier geht es um die Pfade im Projekt
    monkeypatch.delenv("ATTRAPPE", raising=False)
    (ort / comfyui.MARKE).write_text("vom Kit", encoding="utf-8")
    (ort / ".venv" / "werkbank-stand").write_text(comfyui._stempel(), encoding="utf-8")
    (ort / "main.py").write_text(ATTRAPPE, encoding="utf-8")
    for stueck in comfyui.MODELL:
        datei = ort / stueck.datei
        datei.parent.mkdir(parents=True, exist_ok=True)
        with open(datei, "wb") as d:
            d.truncate(stueck.groesse)  # nur die Größe, kein Platz auf der Platte
    monkeypatch.setattr(comfyui, "befehl", lambda wo, port, *mehr: [sys.executable, str(wo / "main.py"), str(port),
                                                                    *(str(m) for m in mehr)])
    monkeypatch.setattr(comfyui, "geeignet", lambda: "")
    monkeypatch.setattr(comfyui, "karte", lambda: (15900, 16303))
    monkeypatch.setattr(lmsteuerung, "berater_laeuft", lambda port=None: False)
    k = types.SimpleNamespace(ort=ort, wurzel=wurzel, geoeffnet=[], ablauf=[], fragen=[], antworten=[], gesagt=[])
    monkeypatch.setattr(comfyui.flutterapp, "oeffnen", lambda adresse: k.geoeffnet.append(adresse) or True)

    class Sitzung:
        bild = False

        def modell(self, schluessel):
            k.ablauf.append(("modell", schluessel, self.bild))

        def leeren(self):
            k.ablauf.append("leeren")

    @contextlib.contextmanager
    def sitzung(url):
        yield Sitzung()

    def auftrag(url, modell, text, **werte):
        k.fragen.append((modell, text, werte))
        k.ablauf.append("frage")
        antwort = k.antworten.pop(0) if k.antworten else _antwort()
        if isinstance(antwort, Exception):
            raise antwort
        return types.SimpleNamespace(text=antwort)

    monkeypatch.setattr(spezialist.openrouter, "sitzung", sitzung)
    monkeypatch.setattr(spezialist.openrouter, "auftrag", auftrag)
    k.sag = lambda text: k.gesagt.append(text)
    (wurzel / "notizen" / "entwurf" / "auftrag.md").write_text(AUFTRAG, encoding="utf-8")
    k.gerufen = lambda: [json.loads(z) for z in (ort / "gerufen").read_text(encoding="utf-8").splitlines()]
    return k


# --- der Auftrag des Beraters ---------------------------------------------------------------------------------------

def test_der_auftrag_in_form():
    a = spezialist.auftrag_aus(AUFTRAG)
    assert (a["titel"], a["wuensche"], a["texte"]) == ("Radwerkstatt Speiche", "warm, nicht bunt", TEXTE)
    assert a["seite"].startswith("die Website einer Fahrradwerkstatt") and a["inhalt"].startswith("Leiste oben")


@pytest.mark.parametrize("alt, neu, sagt", [
    ("# Entwurf: Radwerkstatt Speiche", "# Radwerkstatt", "# Entwurf: <Name der Seite>"),
    ("**Seite:** die Website", "**Zweck:** die Website", "**Seite:** sagt in einem Satz"),
    ("## Inhalt", "## Texte", "unter „## Inhalt“ steht von oben nach unten"),
    ("„", "", "in „…“, mindestens 4"),
    ("Ganz unten", "x" * 7000 + "Ganz unten", "höchstens 7000 Zeichen"),
    ("Leiste oben: links „Radwerkstatt Speiche“, rechts die Verweise „Leistungen“, „Kontakt“\n", "",
     "steht zuerst die Leiste oben mit dem Namen und den Verweisen; soll die Seite keine haben, schreib: Ohne Leiste oben"),
])
def test_was_fehlt_steht_in_der_meldung(kiste, alt, neu, sagt):
    datei = kiste.wurzel / "notizen" / "entwurf" / "auftrag.md"
    datei.write_text(AUFTRAG.replace(alt, neu), encoding="utf-8")
    assert spezialist.design(kiste.wurzel, "notizen/entwurf/auftrag.md", kiste.sag) == 3
    assert sagt in kiste.gesagt[0] and spezialist.FORM in kiste.gesagt[0], "die Form steht gleich dabei"
    assert not spezialist.runden(kiste.wurzel) and not kiste.fragen


@pytest.mark.parametrize("leiste", ["Ohne Leiste oben", "Kopfzeile: „Radwerkstatt Speiche“", "Navigation: „Leistungen“"])
def test_eine_seite_ohne_leiste_geht_auch(leiste):
    zeilen = AUFTRAG.split("\n")
    zeilen[6] = leiste
    assert spezialist.auftrag_aus("\n".join(zeilen))["inhalt"].startswith(leiste)


def test_ohne_das_modell_sagt_es_wie(kiste):
    (kiste.ort / comfyui.ZEICHNER.datei).unlink()
    assert spezialist.design(kiste.wurzel, "notizen/entwurf/auftrag.md", kiste.sag) == 3
    assert "spezialist einrichten; echo" in kiste.gesagt[0] and f"rund 27 GB nach {kiste.ort}" in kiste.gesagt[0]
    assert not spezialist.runden(kiste.wurzel), "kein leerer Ordner bleibt"


# --- der Auftrag fürs Zeichenmodell ---------------------------------------------------------------------------------

def test_die_antwort_des_hausmodells():
    d = spezialist.zeichenauftrag_aus("```json\n" + _antwort() + "\n```", TEXTE)
    assert set(d) == {"canvas_settings", "layers"} and len(d["layers"]) == 11


@pytest.mark.parametrize("antwort, grund", [
    ("Gern, hier ist er.", "keine Klammern"),
    ('{"layers": []}', "fehlt"),
    (json.dumps({"canvas_settings": {}, "layers": [_ebene("a", 0, 0.1)] * 3}), "3 Ebenen"),
    (json.dumps({"canvas_settings": {}, "layers": [_ebene("a", 0, 0.1)] * 50}), "50 Ebenen"),
    (json.dumps({"canvas_settings": {}, "layers": [{"description": "a"}] * 9}), "eine Ebene ist nicht in Form"),
    # in der Probe übersetzte das Hausmodell die Texte der Seite ins Englische
    (_antwort().replace("Dein Rad fährt morgen wieder", "Your bike runs tomorrow").replace("Speichen ersetzen.", "Spokes")
     .replace("Leistungen", "Services").replace("Preise ansehen", "See prices").replace("Bremsen", "Brakes"), "Texten"),
])
def test_was_nicht_in_form_ist(antwort, grund):
    with pytest.raises(ValueError) as fehler:
        spezialist.zeichenauftrag_aus(antwort, TEXTE)
    assert grund in str(fehler.value)


def test_eine_zu_hohe_seite_passt_danach_ins_bild():
    """In der Probe reichte ein Auftrag bis 1.14: Preise und Kontakt lagen im Bild ineinander."""
    d = spezialist.zeichenauftrag_aus(_antwort(1.14), TEXTE)
    kaesten = [spezialist._kasten(e) for e in d["layers"]]
    assert kaesten[0] == pytest.approx((0, 0, 1, 1)), "der Grund füllt weiter das Bild"
    assert max(k[3] for k in kaesten[1:]) == pytest.approx(0.99, abs=0.002)
    assert all(a[3] <= b[1] + 0.002 for a, b in zip(kaesten[1:], kaesten[2:])), "die Reihenfolge bleibt"


def test_was_seitlich_uebersteht_rueckt_herein():
    links, rechts = spezialist.zurechtgerueckt([_ebene("Titel", 0.3, 0.33, -0.02, 0.18), _ebene("x", 0.5, 0.6, 0.9, 1.1)])
    assert spezialist._kasten(links)[0] == pytest.approx(0.02) and spezialist._kasten(rechts)[2] == pytest.approx(0.98)


@pytest.mark.parametrize("vorher, nachher", [
    # so kamen sie in der Probe: Der Auftrag nannte nur die Titel der Karten
    ("Card 1 of 4, white fill; a line drawing of a wheel, 72 px; below it the title 'Inspektion', bold, 30 px, color #1C1A17; "
     "below it the text 'Service für E-Bikes', regular, 20 px, color #666666",
     "Card 1 of 4, white fill; a line drawing of a wheel, 72 px; below it the title 'Inspektion', bold, 30 px, color #1C1A17"),
    ("Step 2 of 3, contains number '2' large, title 'Inspektion' bold 24px, text 'Status abfragen' regular 16px",
     "Step 2 of 3, contains number '2' large, title 'Inspektion' bold 24px"),
    ("Card, text 'Alles für dein Rad', regular, 20 px; price '49 €' bold", "Card; price '49 €' bold"),
    ("Footer copyright text '© 2023 Radwerkstatt Speiche' regular 16 px, centered", None),
    # was bleibt: Texte des Auftrags, auch zusammengezogen, und Schriftnamen
    ("Row, text 'Inspektion: 49 €' in 'Georgia', regular", "Row, text 'Inspektion: 49 €' in 'Georgia', regular"),
    ("Title 'Inspektion' in 'Playfair Display', 32 px", "Title 'Inspektion' in 'Playfair Display', 32 px"),
])
def test_einen_erfundenen_untertitel_zeichnet_es_nicht(vorher, nachher):
    ebene = {"description": vorher, "coordinates": "cx: 0.5, cy: 0.5, w: 0.2, h: 0.1", "hierarchy_and_relation": "",
             "color_specs": []}
    raus = spezialist.ohne_erfundenes([ebene], ["Inspektion", "49 €", "Radwerkstatt Speiche"])
    assert [e["description"] for e in raus] == ([nachher] if nachher else [])
    assert all({k: v for k, v in e.items() if k != "description"} == {k: v for k, v in ebene.items() if k != "description"}
               for e in raus)


@pytest.mark.parametrize("wunsch, eigene", [
    ("„Die Seite soll dunkel und edel werden, mit einem warmen Goldton.“", True), ("hell und freundlich", True),
    ("so wie Tannengrün", True), ("unsere Farbe ist #33608c", True), ("viel Dunkelblau", True), ("Erdfarben", True),
    ("viel Weiß", True), ("weiße Flächen", True), ("„Beim Design schlagst du etwas vor.“", False),
    ("edel, nicht verspielt, mehr Angebote", False), ("Weiß ich nicht, mach du.", False), ("ich weiß es nicht", False),
    ("das weißt du besser", False), ("Die Farben suchst du aus.", False), ("", False)])
def test_seine_farben_gelten_in_allen_drei_entwuerfen(wunsch, eigene):
    """In der Probe: „dunkel und edel“, und der zweite Entwurf kam hell wie Papier, denn so stand es in seiner Richtung."""
    a = spezialist.auftrag_aus(AUFTRAG) | {"wuensche": wunsch}
    for nr, (_, richtung, sonst) in enumerate(spezialist.RICHTUNGEN, 1):
        frage = spezialist.zeichenfrage(a, nr)
        assert richtung in frage and (sonst in frage) != eigene
        assert ("only as the client wishes, for the ground and for every section" in frage) == eigene
        assert not re.search("light|dark|paper|warm|earthy", richtung), "die Richtung selbst nennt keine Farben"


def test_was_uebereinander_liegt():
    karte, knopf = _ebene("Karte", 0.1, 0.3), _ebene("Knopf", 0.27, 0.33, 0.4, 0.6)
    assert spezialist.ueberdeckt([karte, knopf]) == 1
    assert spezialist.ueberdeckt([karte, _ebene("darin", 0.15, 0.2, 0.1, 0.3)]) == 0, "was enthalten ist, zählt nicht"
    assert spezialist.ueberdeckt([karte, _ebene("Überschrift", 0.06, 0.11)]) == 0, "ein schmaler Streifen auch nicht"


# --- zeichnen -------------------------------------------------------------------------------------------------------

@NUR_LINUX
def test_drei_entwuerfe(kiste):
    assert spezialist.design(kiste.wurzel, "notizen/entwurf/auftrag.md", kiste.sag) == 0, kiste.gesagt
    ordner = kiste.wurzel / "notizen" / "entwurf" / "1"
    stand = spezialist.stand_lesen(ordner)
    assert [(e["nr"], e["richtung"]) for e in stand["entwuerfe"]] == [
        (n, r[0]) for n, r in enumerate(spezialist.RICHTUNGEN[:3], 1)] and stand["offen"] is True
    assert (ordner / "auftrag.md").read_text(encoding="utf-8") == AUFTRAG
    assert kiste.geoeffnet == [(ordner / "index.html").as_uri()]
    seite = (ordner / "index.html").read_text(encoding="utf-8")
    assert all(f'src="{n}.png"' in seite for n in (1, 2, 3)) and "1: ruhig" in seite
    # erst die drei Aufträge, dann die Karte frei, dann zeichnen
    assert kiste.ablauf == [("modell", spezialist.MODELL_TURBO, False), "frage", "frage", "frage", "leeren"]
    assert {w["denkstufe"] for _, _, w in kiste.fragen} == {"none"}
    for _, text, _ in kiste.fragen:
        assert "warm, nicht bunt" in text and "„Dein Rad fährt morgen wieder“" in text
    rufe = kiste.gerufen()
    assert [r["prompt"]["5"]["inputs"]["noise_seed"] for r in rufe] == [101, 102, 103]
    for n, ruf in enumerate(rufe, 1):  # jeder Auftrag so, wie er im Ordner liegt
        assert ruf["prompt"]["2"]["inputs"]["value"] + "\n" == (ordner / f"{n}.json").read_text(encoding="utf-8")
        assert "--disable-all-custom-nodes" in ruf["mehr"], "die Knoten des Menschen stören nicht"
        assert str(kiste.ort) not in " ".join(ruf["mehr"]), "und seine Bilder bleiben seine"
    assert not Path(rufe[0]["mehr"][rufe[0]["mehr"].index("--output-directory") + 1]).exists(), "danach ist es weg"
    assert not comfyui.neuestes_bild()
    zeile = json.loads((kiste.wurzel / "notizen" / "protokoll.jsonl").read_text(encoding="utf-8").splitlines()[-1])
    assert (zeile["art"], zeile["ergebnis"], zeile["quelle"]) == ("spezialist", "ok", "notizen/entwurf/1#entwuerfe")


@NUR_LINUX
def test_eine_zweite_runde_zeichnet_neu(kiste):
    for _ in range(2):
        spezialist.design(kiste.wurzel, "notizen/entwurf/auftrag.md", kiste.sag)
    assert [r.name for r in spezialist.runden(kiste.wurzel)] == ["1", "2"]
    assert kiste.gerufen()[3]["prompt"]["5"]["inputs"]["noise_seed"] == 201, "andere Zufallszahl, also andere Bilder"


def _nur_einer(kiste):
    datei = kiste.wurzel / "notizen" / "entwurf" / "auftrag.md"
    datei.write_text(AUFTRAG.replace("nicht bunt\n", "nicht bunt\n**Anzahl:** 1\n"), encoding="utf-8")


@NUR_LINUX
def test_ein_schlechter_auftrag_wird_noch_einmal_geschrieben(kiste):
    _nur_einer(kiste)
    kiste.antworten = ["Gern.", spezialist.lmrest.AntwortUnbrauchbar("abgeschnitten")]
    assert spezialist.design(kiste.wurzel, "notizen/entwurf/auftrag.md", kiste.sag) == 0
    assert len(kiste.fragen) == 3 and sum("nicht in Form" in g for g in kiste.gesagt) == 2


@NUR_LINUX
def test_der_bessere_auftrag_gilt(kiste):
    """Liegt auch im zweiten Versuch zu viel übereinander, zeichnet das Kit nach dem, in dem es am wenigsten ist; ein
    dritter kostet zwanzig Sekunden und bringt selten mehr."""
    _nur_einer(kiste)

    def mit(anzahl):
        d = json.loads(_antwort())
        d["layers"] += [_ebene("Karte", 0.1, 0.3, 0.1, 0.5)] + [_ebene("Knopf", 0.27, 0.34, 0.1, 0.5)] * anzahl
        return json.dumps(d, ensure_ascii=False)

    kiste.antworten = [mit(6), mit(3), mit(5)]
    assert spezialist.design(kiste.wurzel, "notizen/entwurf/auftrag.md", kiste.sag) == 0
    da = json.loads((kiste.wurzel / "notizen" / "entwurf" / "1" / "1.json").read_text(encoding="utf-8"))
    assert len(kiste.fragen) == 2 and sum(e["description"] == "Knopf" for e in da["layers"]) == 3


@NUR_LINUX
@pytest.mark.parametrize("wie, grund", [
    ("scheitert", "SamplerCustomAdvanced: Allocation on device"), ("stirbt", "abgebrochen: RuntimeError: die Karte ist weg"),
    ("startet nicht", "startet nicht: ImportError: torch fehlt"), ("nimmt nicht an", "Value not in list: unet_name")])
def test_ohne_bild_nennt_es_den_grund(kiste, monkeypatch, wie, grund):
    monkeypatch.setenv("ATTRAPPE", wie)
    assert spezialist.design(kiste.wurzel, "notizen/entwurf/auftrag.md", kiste.sag) == 6
    assert grund in kiste.gesagt[-1], kiste.gesagt
    hinweis = spezialist.hinweis({"was": "zeichne", "ordner": "notizen/entwurf/1", "nr": None}, 6, 60, kiste.wurzel)
    assert grund in hinweis and "Sag dem Menschen" in hinweis and not kiste.geoeffnet


def test_ist_die_karte_belegt_sagt_es_das(kiste, monkeypatch):
    monkeypatch.setattr(comfyui, "karte", lambda: (6000, 16303))
    assert spezialist.design(kiste.wurzel, "notizen/entwurf/auftrag.md", kiste.sag) == 6
    assert "auf der Karte sind nur 5,9 von 16 GB frei" in kiste.gesagt[-1]


# --- die Wahl in Worten ---------------------------------------------------------------------------------------------

def _runde(kiste, nummern=(1, 2)):
    ordner = spezialist.neue_runde(kiste.wurzel)
    (ordner / "auftrag.md").write_text(AUFTRAG, encoding="utf-8")
    for n in nummern:
        (ordner / f"{n}.png").write_bytes(PUNKT)
        (ordner / f"{n}.json").write_text(f'{{"auftrag": {n}}}', encoding="utf-8")
    spezialist._stand_schreiben(ordner, {"titel": "Radwerkstatt Speiche", "grund": "", "offen": True, "entwuerfe": [
        {"nr": n, "richtung": spezialist.RICHTUNGEN[n - 1][0], "bild": f"{n}.png", "s": 60} for n in nummern]})
    return ordner


def test_die_wahl_wird_ein_abschnitt_fuer_den_auftrag(kiste):
    ordner = _runde(kiste)
    kiste.antworten = ["Das Bild zeigt eine Seite.", WORTE]
    assert spezialist.nimm(kiste.wurzel, "2", kiste.sag) == 0, kiste.gesagt
    text = (ordner / "worte-2.md").read_text(encoding="utf-8")
    assert text.startswith("## Aussehen\n") and "#F6F0E3" in text and "**Farben**" in text
    assert not set("„“\"") & set(text), "was in Anführungszeichen steht, verlangt der Plan wörtlich"
    modell, frage, werte = kiste.fragen[-1]
    assert modell == spezialist.MODELL_GROSS and werte["bilder"] == (ordner / "2.png",)
    assert "„Dein Rad fährt morgen wieder“" in frage, "der Inhalt steht dabei, als Maß für verschriebene Wörter"
    assert ("modell", spezialist.MODELL_GROSS, True) in kiste.ablauf, "mit dem Teil für Bilder"


def test_eine_nummer_die_es_nicht_gibt(kiste):
    assert spezialist.nimm(kiste.wurzel, "1", kiste.sag) == 3 and "noch keine Entwürfe" in kiste.gesagt[-1]
    _runde(kiste)
    assert spezialist.nimm(kiste.wurzel, "3", kiste.sag) == 3 and "gibt es Entwurf 1 und 2, nicht 3" in kiste.gesagt[-1]


def test_ein_eigenes_bild(kiste, tmp_path):
    _runde(kiste)
    (tmp_path / "meins.png").write_bytes(PUNKT)
    (tmp_path / "text.png").write_text("kein Bild", encoding="utf-8")
    kiste.antworten = [WORTE]
    assert spezialist.nimm(kiste.wurzel, str(tmp_path / "meins.png"), kiste.sag) == 0, kiste.gesagt
    neu = kiste.wurzel / "notizen" / "entwurf" / "2"
    assert (neu / "1.png").read_bytes() == PUNKT and (neu / "worte-1.md").is_file()
    assert (neu / "auftrag.md").read_text(encoding="utf-8") == AUFTRAG, "der Inhalt der Seite bleibt"
    assert spezialist.nimm(kiste.wurzel, str(tmp_path / "text.png"), kiste.sag) == 3 and "kein PNG" in kiste.gesagt[-1]
    assert spezialist.nimm(kiste.wurzel, "weg.png", kiste.sag) == 3 and "gibt es nicht" in kiste.gesagt[-1]


def test_das_neueste_bild_aus_comfyui(kiste):
    assert spezialist.nimm(kiste.wurzel, "comfyui", kiste.sag) == 3 and "noch kein Bild" in kiste.gesagt[-1]
    bilder = kiste.ort / "output"
    bilder.mkdir()
    for i, name in enumerate(("entwurf_00002_.png", "entwurf_00001_.png")):
        (bilder / name).write_bytes(PUNKT + bytes([i]))
        os.utime(bilder / name, (1000 + i, 1000 + i))
    kiste.antworten = [WORTE]
    assert spezialist.nimm(kiste.wurzel, "comfyui", kiste.sag) == 0
    assert (kiste.wurzel / "notizen" / "entwurf" / "1" / "1.png").read_bytes() == PUNKT + b"\x01"


# --- einrichten -----------------------------------------------------------------------------------------------------

class _Netz:
    """Liefert eine Datei aus dem Speicher, wie urlopen: bricht nach ab Byte einmal ab und kennt Range."""

    def __init__(self, inhalt, ab=None):
        self.inhalt, self.ab, self.gerufen = inhalt, ab, []

    def __call__(self, anfrage, timeout=None):
        bereich = anfrage.headers.get("Range")
        self.gerufen.append(bereich)
        von = int(bereich.split("=")[1].rstrip("-")) if bereich else 0
        bis, self.ab = self.ab, None
        strom = io.BytesIO(self.inhalt[von:bis])
        strom.status = 206 if bereich else 200
        return strom


def _stueck(inhalt, summe=None):
    return comfyui.Stueck("modell/x.bin", "https://example.org/x.bin", len(inhalt),
                          summe or hashlib.sha256(inhalt).hexdigest())


def test_ein_abgebrochener_download_geht_weiter(tmp_path):
    inhalt, netz = b"0123456789" * 50, _Netz(b"0123456789" * 50, ab=120)
    comfyui.lade(_stueck(inhalt), tmp_path, oeffne=netz)
    assert (tmp_path / "modell" / "x.bin").read_bytes() == inhalt and netz.gerufen == [None, "bytes=120-"]
    assert not (tmp_path / "modell" / "x.bin.teil").exists()


def test_eine_falsche_pruefsumme_bleibt_nicht(tmp_path):
    with pytest.raises(comfyui.LadenFalsch, match="nicht die erwartete Prüfsumme"):
        comfyui.lade(_stueck(b"abc", "0" * 64), tmp_path, oeffne=_Netz(b"abc"))
    assert not list((tmp_path / "modell").iterdir())


def test_einrichten_fragt_vorher(kiste, monkeypatch):
    (kiste.ort / comfyui.VAE.datei).unlink()
    monkeypatch.setattr(comfyui, "lade", lambda *a: pytest.fail("ohne ja lädt es nichts"))
    monkeypatch.setattr(comfyui, "frage_ja", lambda frage: False)
    assert comfyui.einrichten(False, kiste.sag) == 3 and kiste.gesagt[-1] == "Nichts geladen."
    geladen = []
    monkeypatch.setattr(comfyui, "lade", lambda stueck, ort, sag: geladen.append(stueck))
    assert comfyui.einrichten(True, kiste.sag) == 0 and geladen == [comfyui.VAE], "nur, was fehlt"
    assert "sind bereit" in kiste.gesagt[-1] and "spezialist comfyui" in kiste.gesagt[-1]


def test_ein_comfyui_des_menschen_bleibt_wie_es_ist(kiste, monkeypatch):
    """Hat er unter ~/ComfyUI schon sein eigenes, fasst das Kit es nicht an, auch nicht, wenn darin etwas fehlt."""
    (kiste.ort / comfyui.MARKE).unlink()
    (kiste.ort / ".venv" / "werkbank-stand").unlink()
    monkeypatch.setattr(comfyui.subprocess, "run", lambda *a, **k: pytest.fail("es ruft nichts auf"))
    assert comfyui.einrichten(True, kiste.sag) == 3
    assert "nicht vom Kit" in kiste.gesagt[0] and "WERKBANK_COMFYUI" in kiste.gesagt[0]


def _git(ordner, *rest):
    return subprocess.run(["git", "-C", str(ordner), "-c", "user.name=Mira Muster", "-c", "user.email=mira@example.org", *rest],
                          capture_output=True, text=True, check=True).stdout.strip()


@NUR_LINUX
def test_das_programm_kommt_in_genau_einer_fassung(tmp_path, monkeypatch):
    quelle, ort, schritte, echt = tmp_path / "quelle", tmp_path / "heim" / "ComfyUI", [], comfyui._tu
    quelle.mkdir()
    _git(quelle, "init", "-q")
    for fassung in ("v1", "v2"):
        (quelle / "main.py").write_text(f"# {fassung}\n", encoding="utf-8")
        _git(quelle, "add", "-A")
        _git(quelle, "commit", "-qm", fassung)
        _git(quelle, "tag", fassung)

    def tu(sag, was, *befehl, **werte):  # git echt, Python-Umgebung und Pakete nur mitgeschrieben
        if befehl[0] == "git":
            return echt(sag, was, *befehl, **werte)
        schritte.append(was)
        (ort / ".venv" / "bin").mkdir(parents=True, exist_ok=True)
        (ort / ".venv" / "bin" / "python").touch()
        return ""

    monkeypatch.setattr(comfyui, "_tu", tu)
    monkeypatch.setattr(comfyui, "QUELLE", quelle.as_uri())
    for fassung in ("v1", "v2"):  # neu, und eine neue Fassung des Kits über die alte
        monkeypatch.setattr(comfyui, "FASSUNG", fassung)
        monkeypatch.setattr(comfyui, "COMMIT", _git(quelle, "rev-parse", fassung))
        assert not comfyui.programm_da(ort) and not comfyui.fremd(ort)
        comfyui._programm_laden(ort, lambda text: None)
        assert (ort / "main.py").read_text(encoding="utf-8") == f"# {fassung}\n" and comfyui.programm_da(ort)
        (ort / "models").mkdir(exist_ok=True)
        (ort / "models" / "meins.safetensors").write_text("vom Menschen", encoding="utf-8")
    assert (ort / "models" / "meins.safetensors").exists() and "models/checkpoints/" in (ort / comfyui.MARKE).read_text(
        encoding="utf-8")
    assert "Auf der Karte rechnen" in schritte and not list(ort.parent.glob(".*"))
    monkeypatch.setattr(comfyui, "COMMIT", "0" * 40)
    with pytest.raises(comfyui.LadenFalsch, match="nicht der Stand, den das Kit geprüft hat"):
        comfyui._programm_laden(ort, lambda text: None)


@NUR_LINUX
def test_nach_einem_neuen_python_im_system_richtet_es_neu_ein(tmp_path):
    """Die Umgebung zeigt auf das Python des Systems. Bringt ein Update ein neues, liegen ihre Pakete unter dem alten."""
    ort, python = tmp_path / "ComfyUI", tmp_path / "python3.13"
    python.touch()
    (ort / ".venv" / "bin").mkdir(parents=True)
    (ort / ".venv" / "lib" / "python3.13").mkdir(parents=True)
    (ort / "main.py").touch()
    (ort / ".venv" / "werkbank-stand").write_text(comfyui._stempel(), encoding="utf-8")
    zeiger = ort / ".venv" / "bin" / "python"
    zeiger.symlink_to(python)
    assert comfyui.programm_da(ort)
    zeiger.unlink()
    zeiger.symlink_to(python.rename(tmp_path / "python3.14"))
    assert not comfyui.programm_da(ort)
    (tmp_path / "python3.14").unlink()
    assert not comfyui.programm_da(ort) and comfyui.fehlt(ort)[0] == "programm"


def test_ein_halb_geloeschter_ordner_bleibt_liegen(tmp_path, monkeypatch):
    monkeypatch.setattr(comfyui, "_tu", lambda *_, **__: pytest.fail("hier lädt es nichts"))
    (tmp_path / "ComfyUI" / "models").mkdir(parents=True)
    (tmp_path / "ComfyUI" / comfyui.MARKE).touch()
    with pytest.raises(comfyui.LadenFalsch, match="fehlt das Programm, anderes liegt noch da"):
        comfyui._programm_laden(tmp_path / "ComfyUI", lambda text: None)
    assert (tmp_path / "ComfyUI" / "models").is_dir()


def test_torch_rechnet_ohne_uebersetzer(kiste, monkeypatch):
    """In der Probe brach jedes Bild ab: Torch wollte ein Stück C übersetzen, und dafür fehlte ein Paket von root."""
    gesehen = []
    monkeypatch.setattr(comfyui.subprocess, "Popen", lambda aufruf, **werte: gesehen.append(werte["env"]))
    comfyui._starte(["x"], kiste.ort, None)
    assert gesehen[0]["TORCH_DISABLE_NATIVE_JIT"] == "1" and "PATH" in gesehen[0]


def test_ohne_passende_karte_sagt_es_das(monkeypatch):
    monkeypatch.setattr(sys, "platform", "linux")
    monkeypatch.setattr(comfyui, "_ram_gb", lambda: 62)
    monkeypatch.setattr(comfyui, "karte", lambda: None)
    assert "Grafikkarte von NVIDIA" in comfyui.geeignet()
    monkeypatch.setattr(comfyui, "karte", lambda: (8000, 8188))
    assert "mit 16 GB Speicher, diese hat 8" in comfyui.geeignet()
    monkeypatch.setattr(comfyui, "karte", lambda: (15900, 16303))
    assert comfyui.geeignet() == ""
    monkeypatch.setattr(comfyui, "_ram_gb", lambda: 16)
    assert "32 GB Arbeitsspeicher, dieser Rechner hat 16" in comfyui.geeignet()
    monkeypatch.setattr(sys, "platform", "win32")
    assert "nur unter Linux" in comfyui.geeignet()


# --- der Vermittler -------------------------------------------------------------------------------------------------

def _mensch(text):
    return [{"role": "system", "content": "s"}, {"role": "user", "content": f'<user_input mode="act">{text}</user_input>'}]


def _bitte(was="zeichne", nr=None, ordner="notizen/entwurf/1"):
    return json.dumps({"was": was, "ordner": ordner, "nr": nr}).encode("utf-8")


def test_auf_eine_eingabe_zeichnet_es_einmal(tmp_path):
    fahrer = consultant.Fahrer(tmp_path)
    fahrer.eingabe_merken(_mensch("Mach die Seite schöner."))
    ok, text = fahrer.annehmen_spezialist(_bitte())
    assert ok and "drei Entwürfe" in text and "spezialist nimm <Nummer>" in text, text
    assert fahrer.belegt() and fahrer.auftrag["aufruf"][-3:] == ["spezialist", "zeichne", "notizen/entwurf/1"]
    assert fahrer.annehmen_spezialist(_bitte()) == (False, consultant.LAEUFT_SCHON), "einer zur Zeit"
    fahrer.laeuft, fahrer.auftrag = False, None
    assert fahrer.annehmen_spezialist(_bitte()) == (False, spezialist.SCHON_GEZEICHNET)
    ok, text = fahrer.annehmen_spezialist(_bitte("lies", 2))
    assert ok and "notizen/entwurf/1/worte-2.md" in text and fahrer.auftrag["aufruf"][-2:] == ["notizen/entwurf/1", "2"]
    fahrer.laeuft, fahrer.auftrag = False, None
    fahrer.eingabe_merken(_mensch("Mehr Grün bitte."))
    assert fahrer.annehmen_spezialist(_bitte())[0], "auf eine neue Eingabe zeichnet es wieder"


@pytest.mark.parametrize("roh", [b"", b"{}", b"[]", b"x", _bitte("bau"), _bitte("lies"), _bitte("zeichne", 1)])
def test_was_sonst_kommt_startet_nichts(tmp_path, roh):
    fahrer = consultant.Fahrer(tmp_path)
    assert fahrer.annehmen_spezialist(roh)[0] is False and not fahrer.belegt()


class _Modell(http.server.BaseHTTPRequestHandler):
    gesehen: list = []

    def do_POST(self):
        self.gesehen.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
        daten = b'data: {"choices":[{"delta":{"content":"ok"}}]}\n\ndata: [DONE]\n\n'
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Content-Length", str(len(daten)))
        self.end_headers()
        self.wfile.write(daten)

    def log_message(self, *a):
        pass


def test_der_berater_ruht_und_bekommt_den_hinweis(git_repo, tmp_path, monkeypatch, capfd):
    """Der ganze Weg: werkbank.py spezialist bittet den Vermittler, der gibt die Karte frei, lässt arbeiten und sagt dem
    Berater mit seiner nächsten Anfrage, was er tut."""
    monkeypatch.setenv("WERKBANK_BERATER_DENKSTUFE", "aus")
    _Modell.gesehen.clear()
    modell = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Modell)
    threading.Thread(target=modell.serve_forever, daemon=True).start()
    attrappe = tmp_path / "attrappe.py"
    attrappe.write_text("import json, pathlib, sys\nassert sys.argv[1:3] == ['spezialist', 'zeichne']\n"
                        "o = pathlib.Path(sys.argv[3]); o.mkdir(parents=True, exist_ok=True)\n"
                        "(o / 'stand.json').write_text(json.dumps({'titel': 'Speiche', 'offen': True, 'entwuerfe': ["
                        "{'nr': 1, 'richtung': 'ruhig'}, {'nr': 3, 'richtung': 'laut'}]}))\n", encoding="utf-8")
    fahrer = consultant.Fahrer(git_repo, attrappe)
    server = consultant.starte(f"http://127.0.0.1:{modell.server_address[1]}", None, port=0, wurzel=git_repo)
    schritte = []
    halter = types.SimpleNamespace(frei=lambda: schritte.append("frei"), wieder=lambda frist: schritte.append("wieder"))

    def frage(nachrichten):
        v = http.client.HTTPConnection("127.0.0.1", server.server_address[1], timeout=30)
        v.request("POST", "/v1/chat/completions", body=json.dumps({"model": "x", "stream": True,
                                                                   "messages": nachrichten}).encode("utf-8"),
                  headers={"Content-Type": "application/json"})
        v.getresponse().read()
        v.close()
        return json.dumps(_Modell.gesehen[-1], ensure_ascii=False)

    try:
        consultant._fahrer_anbinden(server, fahrer, git_repo)
        gespraech = _mensch("Ich will ein neues Aussehen.")
        frage(gespraech)
        code, text = consultant.spezialist_rufen(git_repo, {"was": "zeichne", "ordner": "notizen/entwurf/1", "nr": None})
        assert code == 0 and "Deine nächste Anfrage wartet" in text, text
        assert fahrer.ein_lauf(halter, fahrer.naechster()) == 0 and schritte == ["frei", "wieder"]
        danach = frage(gespraech + [{"role": "assistant", "content": "Ich lasse zeichnen."}])
        assert "Die Entwürfe für „Speiche“ sind da" in danach and "1 (ruhig), 3 (laut)" in danach, danach
        assert "in seinem Browser offen" in danach and "Frag den Menschen jetzt" in danach
        noch = frage(gespraech + [{"role": "assistant", "content": "Welcher gefällt dir?"}])
        assert "Zur Erinnerung (Kit-BL-801)" in noch and "der Mensch wählt" in noch, noch
        assert "Zur Erinnerung (Kit-BL-801)" not in frage(gespraech + [
            {"role": "assistant", "content": "Welcher gefällt dir?"}, _mensch("Die 3.")[1]])
        assert fahrer.letzter is None and not fahrer.zu_ende, "mit der Kaskade hat es nichts zu tun"
    finally:
        server.shutdown()
        server.server_close()
        modell.shutdown()
        modell.server_close()
    assert "Exit 0" in capfd.readouterr().out


def test_ohne_vermittler_sagt_es_das(tmp_path):
    code, text = consultant.spezialist_rufen(tmp_path, {"was": "zeichne", "ordner": "x", "nr": None})
    assert code == 4 and "Vermittler des Beraters ist nicht zu erreichen" in text


def test_laeuft_der_berater_faehrt_es_sein_vermittler(kiste, monkeypatch):
    gebeten = []
    monkeypatch.setattr(lmsteuerung, "berater_laeuft", lambda port=None: True)
    monkeypatch.setattr(consultant, "spezialist_rufen", lambda wurzel, daten: gebeten.append(daten) or (0, "angenommen"))
    assert spezialist.design(kiste.wurzel, "notizen/entwurf/auftrag.md", kiste.sag) == 0 and kiste.gesagt == ["angenommen"]
    assert gebeten == [{"was": "zeichne", "ordner": "notizen/entwurf/1", "nr": None}] and not kiste.fragen
    monkeypatch.setattr(consultant, "spezialist_rufen", lambda wurzel, daten: (3, "nein"))
    assert spezialist.design(kiste.wurzel, "notizen/entwurf/auftrag.md", kiste.sag) == 3
    assert [r.name for r in spezialist.runden(kiste.wurzel)] == ["1"], "abgelehnt: kein leerer Ordner bleibt"


def test_die_hinweise_sagen_was_zu_tun_ist(tmp_path):
    lies = {"was": "lies", "ordner": "notizen/entwurf/2", "nr": 3}
    gut = spezialist.hinweis(lies, 0, 40, tmp_path)
    assert "cat notizen/entwurf/2/worte-3.md >> <Auftrag>" in gut and "Entscheide" in gut
    assert "noch einmal auf" in spezialist.hinweis(lies, 6, 40, tmp_path)
    for auftrag in (lies, {"was": "zeichne", "ordner": "notizen/entwurf/2", "nr": None}):
        assert "mit Strg+C angehalten" in spezialist.hinweis(auftrag, 130, 40, tmp_path)
        assert "Exit 4" in spezialist.erinnern(auftrag, 4, "20:15")
    assert "worte-3.md" in spezialist.erinnern(lies, 0, "20:15")


def test_den_auftrag_fuer_entwuerfe_schreibt_der_berater(tmp_path):
    """Der Vermittler rügt ihn dafür nicht, auch nicht, wenn er in den Worten zum gewählten Entwurf einen Wunsch des
    Menschen nachträgt: In der Probe schrieb und löschte er daraufhin im Kreis, bis er 20 000 Token lang dachte und
    nichts mehr sagte. Alles andere im Notizordner bleibt, was das Kit schreibt."""
    def rugt(pfad, umgebung=None):
        return consultant.bau_bereich(pfad, str(tmp_path), umgebung or {}) is not None
    assert not rugt(spezialist.auftragsdatei(tmp_path)) and not rugt("notizen/entwurf/auftrag.md")
    assert not rugt(f"{tmp_path}/notizen/entwurf/auftrag.md")
    assert not rugt("./notizen/entwurf/1/worte-3.md") and not rugt("n/entwurf/auftrag.md", {"WERKBANK_NOTIZEN": "n"})
    for pfad in ("notizen/entwurf/1/2.png", "notizen/entwurf/1/stand.json", "notizen/bau/auftrag.md",
                 "notizen/entwurf", "notizen/auftrag.md", "src/entwurf/auftrag.md"):
        assert rugt(pfad), pfad


# --- die Karte ------------------------------------------------------------------------------------------------------

@pytest.fixture
def lm(monkeypatch, tmp_path):
    """LM Studio als Attrappe: was geladen ist und was entladen wird."""
    monkeypatch.setattr(lmsteuerung, "HOSTER", "lmstudio")
    da = types.SimpleNamespace(geladen=["lokal/haus", "seins"], entladen=[])

    def entladen(lms, name):
        da.geladen.remove(name)
        da.entladen.append(name)

    monkeypatch.setattr(lmsteuerung, "geladene_modelle", lambda lms: list(da.geladen))
    monkeypatch.setattr(lmsteuerung, "entladen", entladen)
    return da


def test_leeren_macht_die_karte_frei(lm):
    sitzung = lmsteuerung.Sitzung(lms="lms")
    sitzung.benutzt, sitzung.vorher = ["lokal/haus"], {"seins"}
    sitzung.leeren()
    assert lm.geladen == [] and not sitzung.benutzt and not sitzung.vorher
    assert lmsteuerung.zustand_lesen() == {"geladen": [], "verdraengt": ["seins"]}, "seins kommt danach zurück"


def test_karte_frei_haelt_die_sperre(lm):
    lmsteuerung.zustand_schreiben({"geladen": ["lokal/haus"], "verdraengt": []})
    with lmsteuerung.karte_frei("lms"):
        assert lm.geladen == [] and lmsteuerung.zustand_lesen() == {"geladen": [], "verdraengt": ["seins"]}
        with pytest.raises(lmsteuerung.LmStudioFehler), lmsteuerung.karte_frei("lms"):
            pass
    with lmsteuerung.karte_frei("lms"):
        pass


# --- ComfyUI --------------------------------------------------------------------------------------------------------

def test_der_ablauf_haengt_zusammen():
    a = comfyui.ablauf('{"mein": "Auftrag"}', "/bilder")
    knoten = {k["id"]: k for k in a["nodes"]}
    assert len(knoten) == len(a["nodes"]) and a["last_node_id"] == max(knoten)
    for nr, von, stelle, nach, platz, art in a["links"]:
        assert knoten[von]["outputs"][stelle]["type"] == art == knoten[nach]["inputs"][platz]["type"]
        assert nr in knoten[von]["outputs"][stelle]["links"] and knoten[nach]["inputs"][platz]["link"] == nr
    assert all(e["link"] for k in a["nodes"] for e in k["inputs"]), "kein Eingang bleibt offen"
    texte = {k.get("title"): k["widgets_values"] for k in a["nodes"]}
    assert texte["Auftrag"] == ['{"mein": "Auftrag"}'] and "/bilder" in texte["So geht es"][0]
    assert not any(k["flags"] for k in a["nodes"] if k.get("title")), "was der Mensch braucht, ist ausgeklappt"
    json.dumps(a)


def test_das_kit_zeichnet_mit_demselben_ablauf():
    sichtbar = {str(k["id"]): k for k in comfyui.ablauf("Auftrag", "/bilder")["nodes"] if k["type"] != "MarkdownNote"}
    gefragt = comfyui.anfrage("Auftrag", 7)
    assert set(gefragt) == set(sichtbar) and gefragt["5"]["inputs"] == {"noise_seed": 7}
    for nr, knoten in gefragt.items():
        assert knoten["class_type"] == sichtbar[nr]["type"]
        leitungen = {name: wert[0] for name, wert in knoten["inputs"].items() if isinstance(wert, list)}
        assert set(leitungen) == {e["name"] for e in sichtbar[nr]["inputs"]} and set(leitungen.values()) <= set(gefragt)
    assert gefragt["7"]["inputs"] == {"text": ["2", 0], "clip": ["6", 0]}, "der Auftrag geht wörtlich hinein"


def test_der_auftrag_fuer_comfyui(kiste):
    text, woher, groesse = spezialist.auftrag_holen(kiste.wurzel)
    assert (woher, groesse) == ("einem Beispiel", (1664, 2496)) and len(json.loads(text)["layers"]) > 4
    assert spezialist.auftrag_holen(kiste.wurzel, 1) is None
    ordner = _runde(kiste)
    assert spezialist.auftrag_holen(kiste.wurzel) == ('{"auftrag": 1}', "Entwurf 1 aus notizen/entwurf/1", (1664, 2496))
    (ordner / "worte-2.md").write_text("## Aussehen\n", encoding="utf-8")
    assert spezialist.auftrag_holen(kiste.wurzel)[0] == '{"auftrag": 2}', "der gewählte zuerst"
    assert spezialist.auftrag_holen(kiste.wurzel, 1)[0] == '{"auftrag": 1}'
    assert spezialist.auftrag_holen(kiste.wurzel, 3) is None


@pytest.fixture
def offen(kiste, monkeypatch):
    """ComfyUI für den Menschen: an einem freien Port, LM Studio ohne Modell."""
    with socket.socket() as frei:
        frei.bind(("127.0.0.1", 0))
        monkeypatch.setattr(comfyui, "PORT", frei.getsockname()[1])
    monkeypatch.setattr(lmsteuerung, "geladene_modelle", lambda lms: [])
    monkeypatch.setattr(lmsteuerung, "finde_lms", lambda umgebung=None: "lms")
    return kiste


def test_comfyui_laeuft_bis_strg_c(offen, monkeypatch):
    kinder, echt = [], subprocess.Popen

    def popen(aufruf, **werte):
        kind = echt(aufruf, **werte)
        kinder.append(kind)

        def warten(frist=None, _ohne=kind.wait):
            if frist is None:
                raise KeyboardInterrupt  # der Mensch drückt Strg+C
            return _ohne(frist)
        kind.wait = warten
        return kind

    monkeypatch.setattr(comfyui.subprocess, "Popen", popen)
    assert spezialist.von_hand(offen.wurzel, None, offen.sag) == 0, offen.gesagt
    assert offen.geoeffnet == [comfyui.ADRESSE] and "einem Beispiel" in offen.gesagt[0]
    assert "ist beendet, die Karte ist wieder frei" in offen.gesagt[-1] and kinder[0].poll() is not None
    vorlage = offen.ort / "custom_nodes" / "entwurf" / "example_workflows" / "entwurf.json"
    assert json.loads(vorlage.read_text(encoding="utf-8"))["nodes"]
    assert spezialist.von_hand(offen.wurzel, 2, offen.sag) == 3 and "Entwurf 2 gibt es" in offen.gesagt[-1]


def test_neben_dem_berater_startet_comfyui_nicht(offen, monkeypatch):
    monkeypatch.setattr(lmsteuerung, "berater_laeuft", lambda port=None: True)
    assert spezialist.von_hand(offen.wurzel, None, offen.sag) == 3 and "Der Berater läuft" in offen.gesagt[0]


def test_startet_es_nicht_steht_der_grund_da(offen, monkeypatch):
    monkeypatch.setenv("ATTRAPPE", "startet nicht")
    assert spezialist.von_hand(offen.wurzel, None, offen.sag) == 4 and "ImportError: torch fehlt" in offen.gesagt[0]


def test_comfyui_bleibt_auf_dem_rechner(tmp_path):
    ruf = comfyui.befehl(tmp_path, 8188)
    assert ruf[ruf.index("--listen") + 1] == "127.0.0.1" and "--offline" in ruf and "--disable-partner-nodes" in ruf


# --- das Verb -------------------------------------------------------------------------------------------------------

def test_das_verb_zeigt_was_geht(tmp_path):
    umgebung = dict(os.environ, WERKBANK_COMFYUI=str(tmp_path / "leer"))
    r = subprocess.run([sys.executable, str(WERKBANK / "werkbank.py"), "spezialist"], cwd=tmp_path, capture_output=True,
                       text=True, encoding="utf-8", env=umgebung, timeout=60)
    assert r.returncode == 0 and r.stdout.startswith("Spezialist design:"), r.stdout + r.stderr
    assert not (tmp_path / "leer").exists() and not (tmp_path / "notizen").exists(), "nachsehen schreibt nichts"


def test_hilfe_nennt_die_letzte_runde(kiste):
    ordner = _runde(kiste)
    spezialist.hilfe(kiste.wurzel, kiste.sag)
    alles = "\n".join(kiste.gesagt)
    assert spezialist.FORM in alles and "notizen/entwurf/1, „Radwerkstatt Speiche“" in alles and "noch keiner gewählt" in alles
    (ordner / "worte-1.md").write_text("## Aussehen\n", encoding="utf-8")
    spezialist.hilfe(kiste.wurzel, kiste.sag)
    gesagt = "\n".join(kiste.gesagt[-4:])
    assert "in Worten: notizen/entwurf/1/worte-1.md." in gesagt and "keiner gewählt" not in gesagt, gesagt


def test_hilfe_sagt_dass_der_befehl_gleich_zurueckkommt(kiste):
    """In der Probe las der Berater „rund drei Minuten“ und rief ihn mit nohup und & auf; die Antwort stand in einer Datei."""
    spezialist.hilfe(kiste.wurzel, kiste.sag)
    schritt = next(z for z in "\n".join(kiste.gesagt).splitlines() if z.startswith("2. "))
    assert " design notizen/entwurf/auftrag.md, genau so, ohne nohup und ohne &: Der Befehl kommt gleich zurück" in schritt
    assert "deine nächste Anfrage wartet so lange" in schritt


@pytest.mark.parametrize("grund, sagt", [("", "Frag ihn: A, er richtet es ein; B, ohne Zeichnung, dann"),
                                         ("Es braucht eine Karte.", "Es braucht eine Karte. Hier schlägst du ihm")])
def test_ohne_zeichenmodell_weiss_der_berater_weiter(kiste, monkeypatch, grund, sagt):
    (kiste.ort / comfyui.VAE.datei).unlink()
    monkeypatch.setattr(comfyui, "geeignet", lambda: grund)
    assert spezialist.hilfe(kiste.wurzel, kiste.sag) == 0
    assert sagt in kiste.gesagt[-1] and "zwei Richtungen in Worten" in kiste.gesagt[-1] and spezialist.FORM not in kiste.gesagt[-1]


@pytest.mark.parametrize("werte", [["bau"], ["design"], ["nimm"], ["lies", "x"], ["comfyui", "x"], ["einrichten", "x"]])
def test_ein_falscher_aufruf(tmp_path, capsys, werte):
    assert spezialist.main(werte, tmp_path) == 2 and "Ohne Angabe zeigt es, was geht" in capsys.readouterr().out


def test_das_bild_passt_ins_hausmodell(monkeypatch):
    """Ein Entwurf in voller Größe sprengte die Karte (Kit-BL-805); halbiert passt er, und die Schrift bleibt lesbar."""
    gross = bildmass._schreibe(comfyui.BREITE, comfyui.HOEHE, 3, [bytes(comfyui.BREITE * 3)] * comfyui.HOEHE)
    klein, masse, alt = bildmass.passend(gross)
    assert alt == (1664, 2496) and masse == (832, 1248) and len(klein) < len(gross)
