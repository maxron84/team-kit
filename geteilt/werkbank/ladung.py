"""Wie die Werkbank ihr Modell in LM Studio lädt und was davon wirklich da ist (Welle S96, Kit-BL-694, Kit-BL-696).

WARUM
    Der Owner am 2026-12-28: „Sicherstellen, dass CPU und GPU jeweils passend ausgelastet werden, das scheint mir nicht
    mehr der Fall zu sein“, dann: „das lokale Teamkit soll erkennen welches Modell gerade läuft und wieviel
    Kontextfenster es zur Verfügung hat.“ „Und entsprechend ausreizen können.“ Gemessen auf einer RTX 5080 (16 GB) mit
    Qwen3.8 27B: Eine Anfrage nach der anderen brachte 58 Token/s (plan, Berater) oder 107 (Turbo). Ohne den Teil für
    Bilder, 0,9 GB auf der Karte, den außer einem Bild niemand braucht, sind es 111 mit einer Anfrage und 186 mit
    dreien zugleich.

WIE
    - Zwilling: LM Studio lädt den Teil für Bilder (mmproj) immer mit, wenn er neben der Modelldatei liegt. Die Werkbank
      legt darum einmal einen zweiten Namen derselben Datei an (ein harter Link, er braucht keinen Platz) und einen
      Eintrag dazu, abgeschrieben vom Eintrag der Einstellungen, ohne Bilder. Beides heißt werkbank…, sie schreibt nur
      dort. Geladen wird er unter dem Namen, den jeder kennt; ein Bild bekommt den Eintrag mit dem Teil für Bilder.
    - Formen: Wie viel zugleich auf die Karte passt, zeigt erst das Laden. formen nennt die Arten, die beste zuerst;
      scheitert eine, kommt die nächste, zuletzt die schlichte wie bis Welle S95. Was nicht ging, gilt GEMERKT_S lang.
    - Ohne LM Studio unter dem Ordner, zu dem lms gehört (Attrappen, eine andere Einrichtung), bleibt alles schlicht.
"""

import ctypes
import json
import os
import re
import time
from dataclasses import dataclass
from pathlib import Path

import einstellungen
import meldung
import strom

EINTRAEGE = "werkbank"  # hub/models/werkbank/<Name>/model.yaml
DATEIEN = "werkbank-text"  # models/werkbank-text/<Name>/<Datei>.gguf
PLAETZE = 3  # so viele Anfragen zugleich; vier passten auf 16 GB nicht mehr
GEMERKT_S = 24 * 3600
ANZEIGEN_S = 30  # so lange darf LM Studio brauchen, bis es einen neuen Eintrag kennt
KNAPP_MIB = 250  # so viel muss nach dem Laden frei sein, wenn einstellen ein Fenster sucht; im Lauf braucht es mehr
FENSTER_STUFEN = (131072, 98304, 73728, 57344, 45056, 32768, 24576)
GENUG = 45056  # ab diesem Fenster zählen mehr Plätze mehr als ein noch größeres Fenster
KOPF = ("# Angelegt von der Werkbank (Kit-BL-694) aus {von}: dieselbe Modelldatei ohne den Teil für Bilder.\n"
        "# Ändere {von}; diese Datei schreibt die Werkbank danach neu.\n")


@dataclass(frozen=True)
class Form:
    """Eine Art zu laden: lade ist der Eintrag für lms; schlicht heißt ohne jede Angabe, wie bis Welle S95."""
    lade: str
    fenster: int | None = None
    plaetze: int = 1
    turbo: bool = False
    schlicht: bool = True

    def argumente(self, name):
        """Was hinter lms load steht, außer --yes und --ttl; name ist der Name, unter dem die Werkbank es anspricht."""
        if self.schlicht:
            return [self.lade]
        return [self.lade, *(["--identifier", name] if self.lade != name else []), "--gpu", "max",
                *(["-c", str(self.fenster)] if self.fenster else []), "--parallel", str(self.plaetze),
                *(["--speculative-draft-mtp"] if self.turbo else [])]

    def gilt(self, eintrag):
        """Ob das geladene Modell (sein Eintrag aus lms ps --json) mindestens so gut ist wie diese Form."""
        return self.schlicht or (eintrag.get("modelKey") == self.lade and (eintrag.get("parallel") or 1) >= self.plaetze
                                 and (eintrag.get("contextLength") or 0) >= (self.fenster or 0))


def plaetze_soll():
    """Wie viele Anfragen zugleich die Werkbank will: WERKBANK_ZUGLEICH, Vorgabe PLAETZE; 1 heißt wie bis Welle S95."""
    try:
        return max(1, min(8, int(os.environ.get("WERKBANK_ZUGLEICH") or PLAETZE)))
    except ValueError:
        return PLAETZE


def heim(lms):
    """Der Ordner von LM Studio, zu dem dieses lms gehört (~/.lmstudio, mit bin/ und hub/); None, wenn es keiner ist."""
    datei = Path(str(lms))
    if datei.suffix == ".py" or not datei.is_file():
        return None
    ort = datei.resolve().parent.parent
    return ort if (ort / "hub" / "models").is_dir() else None


def _modellordner(h):
    try:
        ort = json.loads((h / "settings.json").read_text(encoding="utf-8")).get("downloadsFolder")
    except (OSError, ValueError, AttributeError):
        ort = None
    return Path(ort) if isinstance(ort, str) and ort else h / "models"


def _eintrag(h, name):
    """Der Text des Eintrags name (hub/models/<Besitzer>/<Name>/model.yaml); None ohne ihn."""
    teile = name.split("/")
    if len(teile) != 2 or not all(re.fullmatch(r"\w[\w.-]*", t) for t in teile):
        return None
    try:
        return (h / "hub" / "models" / teile[0] / teile[1] / "model.yaml").read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return None


def _quelle(text):
    """(Nutzer, Repo) der Modelldatei aus dem Eintrag; None, wenn er sie nicht nennt."""
    nutzer, repo = (re.search(rf"^\s*{wort}:\s*([\w.-]+)\s*$", text, re.M) for wort in ("user", "repo"))
    return (nutzer.group(1), repo.group(1)) if nutzer and repo else None


def _turbo(text):
    """Ob der Eintrag den Turbo (MTP) der Modelldatei nutzt."""
    return re.search(r"draftMtp\s*\n\s*value:\s*true", text or "") is not None


def _ohne_bild(text, von, name, basis):
    """Der Eintrag für den Zwilling: der Text von von mit eigenem Namen, der Datei basis und ohne Bilder; None, wenn
    der Text nicht die Form hat, die LM Studio schreibt."""
    koerper = re.sub(r"\A(?:#.*\n)+", "", text.replace("\r\n", "\n"))
    koerper, namen = re.subn(r"^model:.*$", f"model: {name}", koerper, count=1, flags=re.M)
    koerper, basen = re.subn(r"^base:.*\n(?:[ \t]+.*\n)*", f"base:\n  - key: {basis}\n    sources: []\n", koerper,
                             count=1, flags=re.M)
    if not namen or not basen:
        return None
    return KOPF.format(von=von) + re.sub(r"^([ \t]+vision:[ \t]*)true\b", r"\1false", koerper, flags=re.M)


def _schreiben(datei, text):
    datei.parent.mkdir(parents=True, exist_ok=True)
    neu = datei.with_name(datei.name + ".neu")
    neu.write_text(text, encoding="utf-8", newline="\n")
    os.replace(neu, datei)


def _verzeichnis(lms):
    """Was LM Studio auf der Platte kennt, die Einträge aus lms ls --json; leer, wenn es nicht antwortet."""
    import lmsteuerung  # spät: lmsteuerung lädt über dieses Modul
    try:
        daten = json.loads(lmsteuerung._lms(lms, "ls", "--json", pruefen=False) or "[]")
    except (lmsteuerung.LmStudioFehler, ValueError):
        return []
    return [e for e in daten if isinstance(e, dict)] if isinstance(daten, list) else []


def zwilling(lms, name):
    """Der Eintrag ohne den Teil für Bilder zu name, angelegt, wenn er fehlt oder sich name geändert hat; None, wenn es
    nichts zu sparen gibt (kein Eintrag, kein mmproj daneben) oder das Anlegen nicht ging (dann eine WARNING)."""
    h = heim(lms)
    text = _eintrag(h, name) if h else None
    ort = _quelle(text) if text else None
    if ort is None:
        return None
    dateien = sorted((_modellordner(h) / ort[0] / ort[1]).glob("*.gguf"))
    haupt = [d for d in dateien if not d.name.lower().startswith("mmproj")]
    if len(haupt) != 1 or len(dateien) == 1:
        return None
    ordner = re.sub(r"-GGUF$", "", ort[1], flags=re.I) + "-Text"
    zweiter = _modellordner(h) / DATEIEN / ordner / haupt[0].name
    eigen = f"{EINTRAEGE}/{name.split('/')[1]}-text"
    basis = f"{DATEIEN}/{ordner}".lower()
    neu = _ohne_bild(text, name, eigen, basis)
    if neu is None:
        return None
    try:
        frisch = not (zweiter.is_file() and os.path.samefile(zweiter, haupt[0]))
        if frisch:
            zweiter.parent.mkdir(parents=True, exist_ok=True)
            zweiter.unlink(missing_ok=True)
            os.link(haupt[0], zweiter)
        if _eintrag(h, eigen) != neu:
            frisch = True
            ziel = h / "hub" / "models" / EINTRAEGE / eigen.split("/")[1]
            _schreiben(ziel / "manifest.json", json.dumps(
                {"type": "model", "owner": EINTRAEGE, "name": eigen.split("/")[1], "revision": 1,
                 "dependencies": [{"type": "model", "purpose": "baseModel", "modelKeys": [basis], "sources": []}]},
                indent=2) + "\n")
            _schreiben(ziel / "model.yaml", neu)
        if frisch:
            meldung.info("modell", f"Eintrag {eigen} in LM Studio angelegt: dasselbe Modell ohne den Teil für Bilder. "
                                   "Er braucht keinen Platz auf der Platte und macht auf der Karte 0,9 GB frei "
                                   "(Kit-BL-694).")
            ende = time.monotonic() + ANZEIGEN_S
            while not any(e.get("modelKey") == eigen for e in _verzeichnis(lms)):
                if time.monotonic() > ende:
                    raise OSError(f"LM Studio kennt ihn nach {ANZEIGEN_S} s nicht")
                time.sleep(1)
    except OSError as fehler:
        meldung.warnung("modell", f"Eintrag ohne Bilder nicht angelegt, es geht wie bisher weiter: {fehler}")
        return None
    return eigen


def formen(lms, name, fenster=None, plaetze=1, turbo_name=None, bild=False):
    """Die Arten, name zu laden, die beste zuerst, die letzte schlicht. fenster und plaetze sind, was die Werkbank
    will; turbo_name ist der Eintrag, der sagt, ob die Modelldatei den Turbo kann; mit bild nur schlicht."""
    schlicht = Form(name)
    h = heim(lms)
    if h is None or bild:
        return [schlicht]
    text = _eintrag(h, name)
    lade = zwilling(lms, name) or name
    andere = _eintrag(h, turbo_name) if turbo_name else None
    turbo = _turbo(text) or (_turbo(andere) and text is not None and _quelle(text) == _quelle(andere))
    alle = [Form(lade, fenster, p, turbo, False) for p in range(plaetze, 0, -1)] + [schlicht]
    grenze = _gemerkt().get(name)
    if grenze is not None:
        ab = next((i for i, f in enumerate(alle) if [f.lade, f.fenster, f.plaetze, f.schlicht] == grenze), 0)
        alle = alle[ab:]
    return alle


def _merkdatei():
    return einstellungen.pfad().with_name("ladung.json")


def _gemerkt():
    """{Name: die Form, ab der es ging} der letzten GEMERKT_S; ohne lesbare Datei leer."""
    try:
        daten = json.loads(_merkdatei().read_text(encoding="utf-8"))
        return {n: w["form"] for n, w in daten.items() if 0 <= time.time() - w["zeit"] < GEMERKT_S}
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return {}


def merken(name, form, grund):
    """Hält fest, dass name erst in form ging; der Grund steht für den Menschen dabei. Wirft nie."""
    try:
        try:
            daten = json.loads(_merkdatei().read_text(encoding="utf-8"))
        except (OSError, ValueError):
            daten = {}
        daten = daten if isinstance(daten, dict) else {}
        daten[name] = {"form": [form.lade, form.fenster, form.plaetze, form.schlicht], "zeit": int(time.time()),
                       "grund": " ".join(str(grund).split())[-300:]}
        _schreiben(_merkdatei(), json.dumps(daten, ensure_ascii=False, indent=1) + "\n")
    except OSError:
        pass


class _Speicher(ctypes.Structure):
    _fields_ = [("total", ctypes.c_ulonglong), ("free", ctypes.c_ulonglong), ("used", ctypes.c_ulonglong)]


def karte_frei():
    """Freier Speicher auf der NVIDIA-Karte mit dem meisten Platz, in MiB; None, wenn keine antwortet."""
    if (os.environ.get(strom.SCHALTER) or "").strip():
        return None
    nvml, griffe = strom._karten()
    werte = []
    for griff in griffe:
        stand = _Speicher()
        try:
            if not nvml.nvmlDeviceGetMemoryInfo(griff, ctypes.byref(stand)):
                werte.append(stand.free // 1048576)
        except AttributeError:
            return None
    return max(werte, default=None)


def satz(eintrag):
    """Was geladen ist, in einem Satz für den Menschen, aus einem Eintrag von lms ps --json: Name, Fenster, Plätze."""
    name = eintrag.get("displayName") or eintrag.get("modelKey") or "?"
    fenster, plaetze = eintrag.get("contextLength"), eintrag.get("parallel") or 1
    platz = f"{fenster:,} Token Fenster".replace(",", ".") if isinstance(fenster, int) else "Fenster unbekannt"
    return f"{name} ({eintrag.get('identifier') or eintrag.get('modelKey')}): {platz}, " + (
        "eine Anfrage nach der anderen" if plaetze == 1 else f"bis zu {plaetze} Anfragen zugleich") + (
        "" if eintrag.get("vision") is not False else ", ohne den Teil für Bilder")


def groesstes_fenster(lms, name, laden, entladen):
    """Das größte Fenster aus FENSTER_STUFEN, mit dem name ganz auf die Karte passt, durch Laden gefunden; danach ist es
    wieder entladen. Zuerst mit so vielen Plätzen, wie die Werkbank will, bis GENUG; geht das nicht, mit einem. None,
    wenn keines ging. laden und entladen kommen von lmsteuerung."""
    grenzen = [e["maxContextLength"] for e in _verzeichnis(lms)
               if e.get("modelKey") == name and isinstance(e.get("maxContextLength"), int)]
    if not grenzen or heim(lms) is None:
        return None
    lade = zwilling(lms, name) or name
    turbo = _turbo(_eintrag(heim(lms), name))
    for plaetze, ab in ((plaetze_soll(), GENUG), (1, 0)):
        for fenster in FENSTER_STUFEN:
            if not ab <= fenster <= min(grenzen):
                continue
            try:
                laden(lms, name, form=Form(lade, fenster, plaetze, turbo, False))
            except Exception:  # passt nicht: das nächste kleinere
                continue
            frei = karte_frei()
            entladen(lms, name)
            if frei is None or frei >= KNAPP_MIB:
                return fenster
    return None
