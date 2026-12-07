"""Ausschau nach neuen Modellen (BL-8, BL-14): Fakten aus Hugging Face und OpenRouter, kein Urteil, kein Sieb."""
import http.client
import json
import re
import sys
import tomllib
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import wege

HF = "https://huggingface.co/api/models"
OPENROUTER = "https://openrouter.ai/api/v1/models"
FRIST_S = 30
VORGABE = {"tage": 30, "je_suche": 30}
GRENZEN = {"tage": (1, 365), "je_suche": (1, 100)}


class AusschauFalsch(Exception):
    """werkbank.toml, Tabelle [ausschau], passt nicht (Exit 3)."""


class AusschauWeg(Exception):
    """Eine Quelle ist nicht erreichbar oder ihre Antwort unlesbar (Exit 4)."""


def einstellung(wurzel):
    """tage und je_suche aus werkbank.toml, Tabelle [ausschau]; was fehlt, nimmt VORGABE."""
    werte = dict(VORGABE)
    p = Path(wurzel) / wege.DATEI
    if not p.exists():
        return werte
    try:
        daten = tomllib.loads(p.read_text(encoding="utf-8-sig"))
    except (tomllib.TOMLDecodeError, UnicodeDecodeError, OSError) as e:
        raise AusschauFalsch(f"{wege.DATEI} nicht lesbar: {e}")
    tabelle = daten.get("ausschau", {})
    if not isinstance(tabelle, dict):
        raise AusschauFalsch(f"{wege.DATEI}: [ausschau] muss eine Tabelle sein")
    for name, wert in tabelle.items():
        if name not in GRENZEN:
            raise AusschauFalsch(f"{wege.DATEI}: [ausschau] kennt {name} nicht")
        unten, oben = GRENZEN[name]
        if type(wert) is not int or not unten <= wert <= oben:
            raise AusschauFalsch(f"{wege.DATEI}: [ausschau] {name} muss {unten} bis {oben} sein, steht {wert!r}")
        werte[name] = wert
    return werte


def holen(url):
    """GET ohne Schlüssel, die Antwort als JSON; jeder Fehler laut als AusschauWeg."""
    anfrage = urllib.request.Request(url, headers={"Accept": "application/json"}, method="GET")
    try:
        with urllib.request.urlopen(anfrage, timeout=FRIST_S) as antwort:
            return json.loads(antwort.read().decode("utf-8"))
    except urllib.error.HTTPError as fehler:
        raise AusschauWeg(f"{url}: HTTP {fehler.code}") from None
    except (urllib.error.URLError, OSError, ValueError, http.client.HTTPException,
            RecursionError) as fehler:
        raise AusschauWeg(f"{url}: nicht erreichbar oder unlesbar ({fehler})") from None


GRENZE_GANZ = 10 ** 18  # darüber ist es kein Maß mehr (HM-94): wie unlesbar


def _ganz(wert):
    """Eine ganze Zahl von 0 bis GRENZE_GANZ aus fremden Daten, sonst None (kein bool, kein NaN, kein Text)."""
    return wert if type(wert) is int and 0 <= wert <= GRENZE_GANZ else None


def _datum(text):
    """Das Datum aus einem Zeitstempel wie 2026-10-26T21:50:25.000Z, sonst None."""
    try:
        return datetime.fromisoformat(text).date()
    except (TypeError, ValueError):
        return None


SUCHEN = {
    "Sprache": [("filter", "gguf")],
    "Embedding": [("filter", "gguf"), ("pipeline_tag", "feature-extraction")],
    "Decision": [("filter", "gguf"), ("filter", "decision-model")],
}
FELDER = ("gguf", "createdAt", "tags", "pipeline_tag")


def hf_url(art, je_suche):
    """Die meistbeachteten GGUF-Repos einer Art (trendingScore, absteigend) mit den Feldern aus FELDER."""
    teile = SUCHEN[art] + [("sort", "trendingScore"), ("direction", "-1"), ("limit", str(je_suche))]
    return HF + "?" + urllib.parse.urlencode(teile + [("expand", f) for f in FELDER])


def _art(tags, pipeline):
    if "decision-model" in tags:
        return "Decision"
    if pipeline in ("feature-extraction", "sentence-similarity") or "sentence-similarity" in tags:
        return "Embedding"
    return "Sprache"


def hf_zeile(eintrag):
    """Eine Zeile aus einem Eintrag der Liste von Hugging Face; None ohne Kennung."""
    if not isinstance(eintrag, dict) or not isinstance(eintrag.get("id"), str):
        return None
    gguf = eintrag.get("gguf") if isinstance(eintrag.get("gguf"), dict) else {}
    tags = eintrag.get("tags")
    tags = [t for t in tags if isinstance(t, str)] if isinstance(tags, list) else []
    pipeline = eintrag.get("pipeline_tag")
    lizenz = next((t[len("license:"):] for t in tags if t.startswith("license:")), None)
    return {"quelle": "HF", "modell": eintrag["id"], "neu": _datum(eintrag.get("createdAt")),
            "parameter": _ganz(gguf.get("total")), "fenster": _ganz(gguf.get("context_length")),
            "datei": None, "bild": pipeline == "image-text-to-text" or "vision" in tags,
            "art": _art(tags, pipeline), "lizenz": lizenz, "de": "de" in tags, "hf": None}


_TEIL = re.compile(r"-\d{5}-of-\d{5}(?=\.gguf$)", re.I)


_ZUSATZ = {"dspark", "draft", "patch", "lora", "adapter", "eagle", "medusa"}  # ganze Wörter im Pfad; "mtp" bleibt Modell


def dateien(info):
    """(kleinste Modelldatei in Byte oder None, mmproj da) aus der Antwort mit blobs=true. Zählt nur .gguf
    ohne mmproj und imatrix; geteilte Dateien (-00001-of-00002) als Summe, eine Gruppe ohne Größe zählt nicht."""
    liste = info.get("siblings") if isinstance(info, dict) else None
    summen, ohne, mmproj = {}, set(), False
    for eintrag in liste if isinstance(liste, list) else []:
        name = eintrag.get("rfilename") if isinstance(eintrag, dict) else None
        if not isinstance(name, str) or not name.lower().endswith(".gguf"):
            continue
        kurz = name.rsplit("/", 1)[-1].lower()
        if "mmproj" in kurz:
            mmproj = True
            continue
        if "imatrix" in kurz or _ZUSATZ.intersection(re.split(r"[^a-z0-9]+", name.lower())):
            continue  # HM-98: Entwurfsmodell, Patch, Adapter sind keine Modelldatei
        gruppe = _TEIL.sub("", name)
        groesse = _ganz(eintrag.get("size"))
        if not groesse:  # None und 0: kein Maß (HM-96)
            ohne.add(gruppe)
        else:
            summen[gruppe] = summen.get(gruppe, 0) + groesse
    groessen = [s for g, s in summen.items() if g not in ohne]
    return (min(groessen) if groessen else None), mmproj


def or_zeilen(antwort, seit):
    """Zeilen für Modelle bei OpenRouter mit offenen Gewichten (hugging_face_id), erschienen ab dem Tag seit."""
    liste = antwort.get("data") if isinstance(antwort, dict) else None
    if not isinstance(liste, list):
        raise AusschauWeg("OpenRouter: Antwort ohne Liste data")
    zeilen = []
    for m in liste:
        if not isinstance(m, dict) or not isinstance(m.get("id"), str):
            continue
        hf, erschienen = m.get("hugging_face_id"), _ganz(m.get("created"))
        if not isinstance(hf, str) or not hf.strip() or erschienen is None:
            continue
        try:
            neu = datetime.fromtimestamp(erschienen, timezone.utc).date()
        except (OverflowError, OSError, ValueError):
            continue
        if neu < seit:
            continue
        arch = m.get("architecture") if isinstance(m.get("architecture"), dict) else {}
        ein = arch.get("input_modalities") if isinstance(arch.get("input_modalities"), list) else []
        aus = arch.get("output_modalities") if isinstance(arch.get("output_modalities"), list) else []
        art = "Embedding" if "embeddings" in aus else "Decision" if "decisions" in aus else "Sprache"
        zeilen.append({"quelle": "OR", "modell": m["id"], "neu": neu, "parameter": None,
                       "fenster": _ganz(m.get("context_length")), "datei": None, "bild": "image" in ein,
                       "art": art, "lizenz": None, "de": False, "hf": hf.strip()})
    return zeilen


VORHANDEN = {
    "Sprache": {"fenster": 262144, "datei": 12120016960, "bild": True, "lizenz": "apache-2.0",
                "neu": date(2026, 8, 28)},
    "Embedding": {"fenster": 2048, "datei": 84000000, "bild": False, "lizenz": None, "neu": None},
}


def _tausend(n):
    if n > GRENZE_GANZ:
        return "unlesbar"
    return f"{n:,}".replace(",", ".")


def _groesse(byte):
    if byte > GRENZE_GANZ:
        return "unlesbar"
    return f"{byte / 1e9:.1f} GB".replace(".", ",") if byte >= 1e9 else f"{round(byte / 1e6)} MB"


def unterschied(zeile):
    """Was die Zeile vom vorhandenen Modell ihrer Art unterscheidet: Fenster, Datei, Bild, Lizenz, Alter."""
    da = VORHANDEN.get(zeile["art"])
    if da is None:
        return "kein vorhandenes Modell dieser Art"
    teile = []
    if zeile["fenster"] is None:
        teile.append("Fenster unbekannt")
    elif zeile["fenster"] != da["fenster"]:
        teile.append(f"Fenster {_tausend(zeile['fenster'])} statt {_tausend(da['fenster'])}")
    if zeile["datei"] is None:
        teile.append("Datei unbekannt")
    elif zeile["datei"] != da["datei"]:
        teile.append(f"Datei {_groesse(zeile['datei'])} statt {_groesse(da['datei'])}")
    if zeile["bild"] != da["bild"]:
        teile.append("mit Bild" if zeile["bild"] else "ohne Bild")
    if da["lizenz"] is not None and zeile["lizenz"] != da["lizenz"]:
        teile.append(f"Lizenz {zeile['lizenz'] or 'unbekannt'}")
    if da["neu"] is not None and zeile["neu"] is not None and zeile["neu"] != da["neu"]:
        teile.append("neuer" if zeile["neu"] > da["neu"] else "älter")
    return "; ".join(teile) or "wie vorhanden"


def _zelle(wert):
    """Fremder Text sicher in einer Tabellenzelle: kein | und kein Zeilenende."""
    return re.sub(r"[|\r\n]+", " ", str(wert)).strip() or "–"


def _parameter(n):
    if n is None or n > GRENZE_GANZ:
        return "–"
    return f"{n / 1e9:.1f} Mrd.".replace(".", ",", 1) if n >= 1e9 else f"{round(n / 1e6)} Mio."


def bericht(zeilen, heute, quellen, raus=()):
    """Der Bericht als Markdown: je Art eine Tabelle, neueste zuerst, dann die Quellen. raus sind die Zeilen, die
    das Sieb aussortiert hat; je Art steht nur ihre Zahl im Bericht (zu groß, ohne Größe)."""
    bit = str(BIT_JE_PARAMETER).replace(".", ",")
    text = [f"# Ausschau nach neuen Modellen, {heute.isoformat()}", "",
            "Fakten aus den Quellen, kein Urteil: Ob ein Modell besser ist, zeigt erst der Prüfstand.",
            f"Gesiebt: nur was ganz auf die 5080 passt, Datei höchstens {_groesse(KARTE_BYTE)}; ohne Datei geschätzt "
            f"mit {bit} Bit je Parameter. Heruntergeladen wird nur auf Wort des Menschen.", ""]
    for art in SUCHEN:
        teil = sorted((z for z in zeilen if z["art"] == art), key=lambda z: z["neu"] or date.min, reverse=True)
        text += [f"## {art} ({len(teil)})", ""]
        weg = [z for z in raus if z["art"] == art]
        if weg:
            ohne = sum(1 for z in weg if groesse(z) is None)
            text += [f"Ausgesiebt: {len(weg) - ohne} zu groß, {ohne} ohne Größe.", ""]
        if not teil:
            text += ["Keine neuen Modelle.", ""]
            continue
        text += ["| Quelle | Modell | neu | Parameter | Fenster | kleinste Datei | Bild | de | Lizenz | Unterschied |",
                 "|---|---|---|---|---|---|---|---|---|---|"]
        for z in teil:
            modell = z["modell"] if z["hf"] is None else f"{z['modell']} (HF: {z['hf']})"
            datei = _groesse(z["datei"]) if z["datei"] is not None else "GGUF suchen" if z["quelle"] == "OR" else "–"
            werte = [z["quelle"], modell, z["neu"].isoformat() if z["neu"] else "–", _parameter(z["parameter"]),
                     _tausend(z["fenster"]) if z["fenster"] is not None else "–", datei, "ja" if z["bild"] else "–",
                     "ja" if z["de"] else "–", z["lizenz"] or "–", unterschied(z)]
            text.append("| " + " | ".join(_zelle(w) for w in werte) + " |")
        text.append("")
    text += ["## Quellen", ""] + [f"- {_zelle(q)}" for q in quellen]
    return "\n".join(text) + "\n"


def ausschau(wurzel, notizen, jetzt=None, hol=None):
    """Fragt je Art eine Liste bei Hugging Face, je neuem Repo die Dateien, die Liste von OpenRouter und je
    OpenRouter-Zeile die Parameterzahl bei Hugging Face ab, siebt und schreibt den Bericht nach <notizen>/ausschau/.
    Gibt (Pfad, Zahl der Zeilen im Bericht). Scheitert eine Liste oder eine Dateiliste, bricht der Lauf vorher ab;
    scheitert eine Parameterzahl, ist die Zeile ohne Größe, und der Lauf geht weiter."""
    werte = einstellung(wurzel)
    hol = hol or holen
    jetzt = jetzt or datetime.now()
    seit = jetzt.date() - timedelta(days=werte["tage"])
    zeilen, quellen, gesehen = [], [], set()
    for art in SUCHEN:
        url = hf_url(art, werte["je_suche"])
        quellen.append(url)
        liste = hol(url)
        if not isinstance(liste, list):
            raise AusschauWeg(f"Hugging Face ({art}): Antwort ist keine Liste")
        vorher = len(zeilen)
        for eintrag in liste:
            z = hf_zeile(eintrag)
            if z is None or z["modell"] in gesehen or z["neu"] is None or z["neu"] < seit:
                continue
            gesehen.add(z["modell"])
            z["datei"], mmproj = dateien(hol(f"{HF}/{urllib.parse.quote(z['modell'], safe='/')}?blobs=true"))
            z["bild"] = z["bild"] or mmproj
            zeilen.append(z)
        sys.stderr.write(f"[ausschau] Hugging Face {art}: {len(zeilen) - vorher} neu\n")
    quellen.append(OPENROUTER)
    offen = or_zeilen(hol(OPENROUTER), seit)
    sys.stderr.write(f"[ausschau] OpenRouter: {len(offen)} neu\n")
    bekannt, abrufe = {}, 0  # je Kennung höchstens ein Abruf, insgesamt höchstens MAX_PARAMETER_ABRUFE (HM-97)
    for z in offen:
        if z["hf"] in bekannt:
            z["parameter"] = bekannt[z["hf"]]
            continue
        if abrufe >= MAX_PARAMETER_ABRUFE:
            sys.stderr.write(f"[ausschau] Parameter von {z['hf']!r} nicht abgefragt: Obergrenze {MAX_PARAMETER_ABRUFE}\n")
            continue
        abrufe += 1
        bekannt[z["hf"]] = None
        try:
            z["parameter"] = bekannt[z["hf"]] = hf_parameter(hol(hf_info_url(z["hf"])))
        except AusschauWeg as fehler:
            sys.stderr.write(f"[ausschau] Parameter von {z['hf']!r} nicht lesbar: {fehler}\n")
    passen, raus = sieb(zeilen + offen)
    sys.stderr.write(f"[ausschau] Sieb: {len(passen)} passen, {len(raus)} raus\n")
    ziel = Path(notizen) / "ausschau" / f"ausschau-{jetzt:%Y%m%d-%H%M%S}.md"
    ziel.parent.mkdir(parents=True, exist_ok=True)
    ziel.write_text(bericht(passen, jetzt.date(), quellen, raus), encoding="utf-8", newline="\n")
    return ziel, len(passen)


# Ganz auf der 5080 (Messung 2026-11-03): die Datei des Hausmodells plus die Luft, die es bei 44K ohne Turbo lässt
# (1.165 MiB). Ohne Datei wird geschätzt wie beim Hausmodell, mit BIT_JE_PARAMETER.
KARTE_BYTE = 13341608000
BIT_JE_PARAMETER = 3.5


def groesse(zeile):
    """Byte auf der Karte: die kleinste Datei, sonst aus den Parametern geschätzt; ohne beides None."""
    if zeile["datei"]:  # 0 ist kein Maß (HM-96)
        return zeile["datei"]
    if zeile["parameter"]:
        return round(zeile["parameter"] * BIT_JE_PARAMETER / 8) or None
    return None


def sieb(zeilen):
    """(passen, raus): passen heißt ganz auf die 5080, groesse höchstens KARTE_BYTE; ohne Größe ist raus."""
    passen, raus = [], []
    for z in zeilen:
        g = groesse(z)
        (passen if g is not None and g <= KARTE_BYTE else raus).append(z)
    return passen, raus


MAX_PARAMETER_ABRUFE = 40


def hf_info_url(hf):
    """Die Angaben eines Repos bei Hugging Face samt Parameterzahl (safetensors und gguf).
    Punkt-Segmente (. und ..) führen aus /api/models/ heraus und werden abgewiesen (HM-97)."""
    if not isinstance(hf, str) or any(t in (".", "..") for t in hf.split("/")):
        raise AusschauWeg(f"Kennung {hf!r} enthält Punkt-Segmente")
    return f"{HF}/{urllib.parse.quote(hf, safe='/')}?expand=safetensors&expand=gguf"


def hf_parameter(info):
    """Die Parameterzahl aus der Antwort von hf_info_url: safetensors.total, sonst gguf.total, sonst None."""
    if not isinstance(info, dict):
        return None
    for feld in ("safetensors", "gguf"):
        teil = info.get(feld)
        n = _ganz(teil.get("total")) if isinstance(teil, dict) else None
        if n:  # None und 0: kein Maß (HM-96)
            return n
    return None
