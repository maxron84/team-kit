"""Welle S122 (Kit-BL-777): Das Kit sieht sich jede Seite im echten Browser an, bevor der Mensch es tut.

DER ANLASS (2026-12-31, `Feld Q`, vier Kaskaden)
    Die fertige Seite hatte am PC kein Menü: Das Programm versteckte es mit hidden, der Knopf zum Öffnen stand nur auf
    dem Handy da. Jeder Test war grün, und niemand merkte es. Zwei Kaskaden davor schrieb der Owner: „Es ist nicht
    schlecht, aber mobile first vor allem sieht für mich anders aus, und die Menüklappe oben verdeckt alles“. Daraus
    wurde ein Frank-Fix, nach dem die Schrift im Menü dieselbe Farbe hatte wie ihr Grund, und eine ganze Kaskade. Die
    Brücke zu Node (seitenprobe) bedient eine Seite, weiß aber nicht, wie sie aussieht.

WAS DAS MODUL TUT, ohne Modell, in der Kopie der Seitenprobe, ohne Netz und ohne die Grafikkarte
    js/browserblick.py lädt jede Seite in Firefox, ohne Fenster: so breit wie ein Handy, ein Tablet und ein PC, hell und
    dunkel, drückt ihre Knöpfe und misst. Hier wird aus seinen Befunden je Seite und Art eine Panne der Seitenprobe: mit
    Titel, einem Fund, der sagt, woran es liegt und wie es sich richten lässt, und einem Test für Frank. So gelten dafür
    dieselben Wege: im Plan an der Stufe, die es richtet (planer.app_vorab), nach dem Bau als Fund (absturzprobe.harry),
    nach einem Frank-Fix (nach_fix) und von Hand (werkbank.py absturzprobe).

GRENZEN
    Gemeldet wird nur, was sich ohne Geschmack sagen lässt. Ob eine Seite schön ist, sagt der Mensch. Ohne Firefox, oder
    solange der Helfer nicht unter tests/ liegt (jedes Update legt ihn hin), sagt der Satz der Probe, dass niemand
    hinsah.
"""
import importlib.util
import json
import posixpath
import re
import sys
import time
from pathlib import Path

import jsteile
import kitpfade

ARTEN = {"browser": "kritisch", "klein": "hoch", "breite": "hoch", "leiste": "hoch", "verdeckt": "hoch", "durch": "hoch",
         "kontrast": "hoch", "quer": "mittel", "wort": "mittel", "hell": "mittel", "sprung": "mittel", "luecke": "mittel"}
URSACHEN = ("start", "weg", "laden", "bedienen", "haengt", "tot")  # dann geht ein Menü deshalb nicht auf (seitenprobe)
WO = {360: "auf dem Handy", 768: "auf dem Tablet", 1280: "am PC"}
ZEIT_S = 60  # so lange sieht das Kit sich höchstens Seiten an; eine dauert rund eine Sekunde
_BLICK = []


def blick():
    """js/browserblick.py als eigenes Modul, nie das unter tests/ (wie seitenprobe._bruecke)."""
    if not _BLICK:
        pfad = Path(__file__).resolve().parent / "js" / jsteile.BLICK[0]
        spec = importlib.util.spec_from_file_location("werkbank_browserblick", pfad)
        modul = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = modul
        spec.loader.exec_module(modul)
        _BLICK.append(modul)
    return _BLICK[0]


def da(wurzel):
    """Ob der Helfer unter dem Testordner des Projekts liegt; ohne ihn fände ein Test für Frank ihn nicht."""
    return all((Path(wurzel) / kitpfade.testordner() / n).is_file() for n in jsteile.BLICK)


def _lies(pfad):
    return pfad.read_text(encoding="utf-8", errors="replace") if pfad.is_file() else ""


def _stile(ort, seite):
    """Die Dateien mit dem Stil einer Seite, relativ zur Wurzel."""
    ordner, raus = posixpath.dirname(seite), []
    for tag in re.findall(r"<link\b[^>]*>", _lies(Path(ort) / seite), re.IGNORECASE):
        m = re.search(r"\bhref\s*=\s*[\"']([^\"'#?:]+)", tag)
        if m and "stylesheet" in tag:
            wurzel = kitpfade.produktivcode() if m.group(1).startswith("/") else ordner
            pfad = posixpath.normpath(posixpath.join(wurzel, m.group(1).lstrip("/")))
            if (Path(ort) / pfad).is_file():
                raus.append(pfad)
    return raus


def _dateien(ort, seite, art, befunde, module):
    """Die Dateien, in denen es sich richten lässt, die beste zuerst."""
    stile = _stile(ort, seite)
    if art == "browser":
        genannt = [f"{kitpfade.produktivcode()}/{b.mehr['stelle'].rpartition(':')[0]}" for b in befunde
                   if b.mehr.get("stelle")]
        return [d for d in dict.fromkeys([*genannt, *module, seite]) if (Path(ort) / d).is_file()]
    if art == "klein" or not stile:
        return [seite]
    letzter = re.findall(r"[#.]?[\w-]+", befunde[0].wahl or "")[-1:]  # steht im Stil eine Regel dafür, liegt es dort
    stile.sort(key=lambda d: not (letzter and re.search(rf"{re.escape(letzter[0])}(?![\w-])", _lies(Path(ort) / d))))
    return [*stile, *([m for m in module if "hidden" in _lies(Path(ort) / m)] if art == "breite" else []), seite]


def probe(ort, seiten, module, speicher=None):
    """([(Art, Seite, Befunde, Dateien)], ein Satz dazu). ort ist die Kopie der Seitenprobe, module und speicher je
    Seite: was sie lädt und was sie nach einem Eintrag gespeichert hat; ein Befund, den es nur damit gibt, trägt es bei
    sich (mehr), denn eine leere Liste passt auf jedes Handy."""
    b, raus, bis, rest = blick(), [], time.monotonic() + ZEIT_S, 0
    if not da(ort):
        return [], (f"nicht im Browser angesehen, {kitpfade.testordner()}/{jsteile.BLICK[0]} fehlt (das nächste Update "
                    "legt es hin)")
    ordner = kitpfade.produktivcode()
    try:
        with b.Browserblick(Path(ort) / ordner) as auge:
            for seite in seiten:
                if time.monotonic() > bis:
                    rest += 1
                    continue
                arten, da_war = {}, (speicher or {}).get(seite)
                for gemerkt in (None, da_war) if da_war else (None,):
                    for befund in b.schau(auge, posixpath.relpath(seite, ordner), gemerkt):
                        befund.mehr["speicher"] = gemerkt
                        arten.setdefault(befund.art, {}).setdefault((befund.wahl, befund.name), befund)
                ab = _ab("".join(_lies(Path(ort) / d) for d in _stile(ort, seite)))
                for art, befunde in arten.items():
                    befunde = list(befunde.values())
                    befunde[0].mehr["ab"] = ab
                    raus.append((art, seite, befunde, _dateien(ort, seite, art, befunde, module.get(seite, []))))
            satz = f"im Browser {auge.ansichten} Ansichten" + (
                f" (nach {ZEIT_S} s beendet, {rest} {'Seite' if rest == 1 else 'Seiten'} nicht angesehen)" if rest else "")
    except b.KeinBrowser as e:
        return raus, f"nicht im Browser angesehen, {e}"
    return raus, satz


# --- Was sie sagt ----------------------------------------------------------------------------------------------------

def _namen(namen, hoechstens=3):
    namen = [f"„{n}“" for n in dict.fromkeys(namen)]
    if len(namen) > hoechstens + 1:
        namen = [*namen[:hoechstens], f"{len(namen) - hoechstens} weitere"]
    return blick().und(namen)


def titel(p):
    """Bleibt gleich, solange es dieselbe Ursache ist: keine Messwerte, denn absturzprobe.neue vergleicht ihn."""
    kopf, erster, viele = p.seite.rpartition("/")[2], p.was[0], len(p.was) > 1
    if p.art == "browser":
        wann = f"nach „{erster.druck}“" if erster.druck else "beim Öffnen"
        satz = f"Der Browser meldet {wann} einen Fehler im Code: {erster.mehr['klasse']}"
    elif p.art == "klein":
        satz = "Auf dem Handy ist die ganze Seite winzig"
    elif p.art == "breite":
        wo = blick().und(WO[b] for b in erster.mehr["breiten"])
        satz = (f"{wo[:1].upper()}{wo[1:]} {'sind' if len(erster.mehr['namen']) > 1 else 'ist'} "
                f"{_namen(erster.mehr['namen'])} nicht zu erreichen")
    elif p.art == "leiste":
        satz = f"Auf dem Handy verdeckt {erster.wahl} dauernd einen großen Teil der Seite"
    elif p.art == "verdeckt":
        satz = f"{_namen(b.name for b in p.was)} {'liegen' if viele else 'liegt'} unter {erster.mehr['decke']}"
    elif p.art == "durch":
        satz = ("Der Text der Seite scheint durch "
                + (_namen(b.name for b in p.was) if erster.mehr["einzeln"] else erster.wahl))
    elif p.art == "quer":
        wo = WO[erster.breite]
        satz = f"{wo[:1].upper()}{wo[1:]} ragt {_namen(b.name for b in p.was)} über den Rand"
    elif p.art == "wort":
        wo = WO[erster.breite]
        satz = f"{wo[:1].upper()}{wo[1:]} {'brechen' if viele else 'bricht'} {_namen(b.name for b in p.was)} mitten durch"
    elif p.art == "kontrast":
        satz = f"{_namen(b.name for b in p.was)} {'sind' if viele else 'ist'} kaum zu lesen"
    elif p.art == "hell":
        satz = f"Im dunklen Design bleibt {blick().und(dict.fromkeys(b.wahl for b in p.was))} hell"
    elif p.art == "luecke":
        satz = f"Am PC klafft unter {erster.wahl} eine Lücke"
    else:
        satz = f"Ein Sprung zu {_namen(x['name'] for x in erster.mehr['ziele'])} endet unter {erster.wahl}"
    return f"{kopf}: {satz}"


def _ab(stil):
    """Ab wie vielen Pixeln der Stil die breite Ansicht beginnt."""
    breiten = [int(z) for z in re.findall(r"@media[^{]*min-width\s*:\s*(\d+)px", stil)]
    return next((z for z in sorted(breiten, reverse=True) if 480 <= z <= 1280), 768)


def _zusage(p):
    """(was gelten muss, die Sätze dazu: woran es liegt und wie es sich richten lässt)."""
    erster = p.was[0]
    if p.art == "browser":
        return "Die Seite läuft im Browser ohne Fehler", ["Der Code tut nur, was der Browser kann, und fängt ab, was "
                                                          "fehlschlagen darf."]
    if p.art == "klein":
        return "Auf dem Handy ist die Seite so breit wie das Handy", [f"Im head der Seite steht {blick().VIEWPORT}."]
    if p.art == "breite":
        zu, anders, ab = erster.mehr["zu"], erster.mehr["anders"] or "block", erster.mehr["ab"]
        if erster.mehr["hidden"] and min(erster.mehr["breiten"]) >= ab:
            saetze = ["Das Programm setzt hidden, wo es das Menü schließt, und [hidden] { display: none !important; } gilt "
                      "auch in der Breite, in der kein Knopf zum Öffnen da ist. Im Stil gehört darum in den Teil für breite "
                      f"Bildschirme: @media (min-width: {ab}px) {{ {zu}[hidden] {{ display: {anders} !important; }} }}. "
                      "Das Programm bleibt, wie es ist."]
        elif zu:
            saetze = [f"{zu} ist in dieser Breite versteckt, und kein Knopf, der dort zu sehen ist, öffnet es. Entweder "
                      "steht es dort offen da, oder der Knopf dazu ist auch dort zu sehen."]
        else:
            saetze = ["Wo der Platz fehlt, öffnet ein Knopf, was nicht hineinpasst; wo er reicht, steht es offen da."]
        return "In jeder Breite ist alles zu erreichen", saetze
    if p.art == "leiste":
        return "Auf dem Handy bleibt Platz für den Inhalt", [
            "Was am Fenster klebt, ist dort höchstens ein Fünftel hoch, besser um die 60 Pixel: In der Leiste stehen nur "
            "der Name und die Knöpfe in einer Reihe, die Verweise öffnet ein Knopf. Braucht sie mehr, klebt sie auf dem "
            f"Handy nicht (position: static) und erst in @media (min-width: {erster.mehr['ab']}px)."]
    if p.art == "verdeckt" and erster.mehr.get("unten"):  # Welle S124 (Kit-BL-788): padding-top hilft dort nichts
        return "Auch die letzte Zeile lässt sich hervorrollen", [
            f"Unter ihr bleibt Platz für {erster.mehr['decke']}: body hält in jeder Breite unten so viel frei (padding-bottom), "
            f"hier mindestens {erster.mehr['hoch']} Pixel."]
    if p.art == "verdeckt":
        return "Nichts liegt unter der Leiste", [
            "Der Inhalt beginnt unter ihr: body hält in jeder Breite so viel frei, wie sie dort hoch ist (padding-top), hier "
            f"mindestens {erster.mehr['hoch']} Pixel. Oder {erster.mehr['decke']} bekommt position: sticky statt fixed (mit "
            "top: 0), und padding-top entfällt; dann passt es von selbst."]
    if p.art == "durch":
        wer = list(dict.fromkeys(b.wahl for b in p.was))
        return "Was über der Seite schwebt, hat einen eigenen Grund", [
            f"{blick().und(wer[:4])} {'bekommt' if len(wer) == 1 else 'bekommen'} im Stil einen deckenden Grund (background), "
            "denselben wie die Seite: die Variable, die auch body nimmt, damit er im dunklen Design mit dunkel wird."]
    if p.art == "quer":
        return "Die Seite lässt sich nicht zur Seite schieben", [
            "Kein Teil ist breiter als der Bildschirm. Ein langes Wort darf umbrechen (overflow-wrap: anywhere; hyphens: "
            "auto;), eine Breite ist eine Höchstbreite (max-width: 100%), eine Reihe bricht um (flex-wrap: wrap), und eine "
            "Tabelle rollt in ihrem eigenen Kasten (overflow-x: auto)."]
    if p.art == "wort":  # Welle S132 (Kit-BL-808)
        return "Kein Wort bricht ohne Trennstrich", [
            f"{blick().und(list(dict.fromkeys(b.wahl for b in p.was))[:4])}: Dort ist für das Wort zu wenig Platz, und "
            "overflow-wrap oder word-break bricht es an einer beliebigen Stelle. Es bekommt mehr Platz: auf dem Handy eine "
            "Spalte statt zwei, weniger Innenabstand (padding) oder eine kleinere Schrift. Dazu steht im Stil hyphens: auto, "
            "dann trennt der Browser mit Strich, was trotzdem nicht passt; die Sprache nimmt er aus lang an html."]
    if p.art == "kontrast":
        return "Jede Schrift ist zu lesen", [
            "Schrift und Grund haben mindestens 4,5 zu 1. Wer den Grund einer Fläche ändert, ändert die Schrift darin mit, "
            "auch die der Verweise: Eine Regel wie nav a mit einer eigenen Farbe gilt sonst weiter."]
    if p.art == "hell":
        return "Im dunklen Design ist alles dunkel", [
            "Die Fläche nimmt ihren Grund und ihre Schrift aus denselben Variablen wie die Seite, und die Schrift darin, "
            "auch die der Verweise, passt dann dazu."]
    if p.art == "luecke":  # Welle S131 (Kit-BL-803)
        m, luft = erster.mehr, max(erster.mehr["handy"], 24)
        return "Unter der Leiste beginnt gleich der Inhalt", [
            (f"{m['wahl']} nimmt mit position: fixed selbst keinen Platz: Was darunter steht, hält ihn frei (padding-top), "
             f"am PC {m['hoch']} Pixel für die Leiste und dazu so viel Luft wie auf dem Handy, rund {luft} Pixel. Oder sie "
             "bekommt position: sticky (mit top: 0), und dieses padding-top entfällt." if m["klebt"] == "fixed" else
             f"{m['wahl']} nimmt ihren Platz schon selbst ein. Darunter bleibt am PC nur so viel Luft wie auf dem Handy, rund "
             f"{luft} Pixel, etwa als padding-top; was ihn ein zweites Mal frei hält, entfällt.")]
    return "Ein Sprung zeigt den Anfang der Stelle", [
        f"Im Stil steht html {{ scroll-padding-top: {erster.mehr['hoch'] + 8}px; }}: mindestens so viel, wie die Leiste in "
        "der Breite hoch ist, in der sie am höchsten ist."]


def fund(p):
    """Der Fund in der Form von sweep.block, wie seitenprobe.fund."""
    zusage, saetze = _zusage(p)
    erster = p.was[0]
    schritte = [f"{p.seite} im Browser öffnen, so breit wie {WO[erster.breite]} ({erster.breite} Pixel)"]
    if erster.mehr.get("speicher"):
        schritte.append("Etwas eintragen, das die Seite sich merkt, und sie neu laden")
    if erster.schema == "dark":
        schritte.append("Das System steht auf dunkel")
    if erster.druck:
        schritte.append(f"„{erster.druck}“ drücken")
    if p.art == "sprung":
        schritte.append(f"Den Verweis auf {erster.mehr['ziele'][0]['ziel']} drücken")
    return {"titel": titel(p), "Schweregrad": p.schweregrad,
            "Reproschritte": [f"{i}. {s}" for i, s in enumerate(schritte, 1)] if len(schritte) > 1 else schritte,
            "Erwartung": [f'Zusicherung "{zusage}": {saetze[0]}', *saetze[1:]],
            "Realität": [f"{b.satz}." for b in p.was[:5]]}


NAMEN = {"browser": "der_browser_meldet_keinen_fehler", "klein": "auf_dem_handy_passt_die_breite",
         "breite": "in_jeder_breite_ist_alles_zu_erreichen", "leiste": "auf_dem_handy_bleibt_platz",
         "verdeckt": "nichts_liegt_unter_der_leiste", "durch": "was_schwebt_hat_einen_eigenen_grund",
         "quer": "nichts_ragt_ueber_den_rand", "wort": "kein_wort_bricht_mitten_durch",
         "kontrast": "jede_schrift_ist_zu_lesen", "hell": "im_dunklen_design_ist_alles_dunkel",
         "sprung": "ein_sprung_zeigt_den_anfang", "luecke": "unter_der_leiste_beginnt_der_inhalt"}


def reproducer(p, kopf):
    """Der Test zum Fund: Er sieht sich die Seite wieder in Firefox an; ohne Firefox überspringt er sich. Zeigt es sich nur
    mit Einträgen, stehen sie im Test."""
    da = next((b.mehr["speicher"] for b in p.was if b.mehr.get("speicher")), None)
    gemerkt = "# Das hat die Seite nach einem Eintrag im Browser gespeichert\nGEMERKT = {\n" + "".join(
        f"    {json.dumps(k, ensure_ascii=False)}: {json.dumps(w, ensure_ascii=False)},\n"
        for k, w in da.items()) + "}\n" if da else ""
    return (f'{kopf}from browserblick import befunde, braucht_browser\n\nSEITE = "{p.seite}"\n{gemerkt}\n\n@braucht_browser\n'
            f'def test_{NAMEN[p.art]}():\n    assert befunde(SEITE, "{p.art}"{", speicher=GEMERKT" if da else ""}) == []\n')
