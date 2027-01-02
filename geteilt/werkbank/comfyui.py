"""ComfyUI, das Programm, in dem das Zeichenmodell arbeitet (Skizze H, Welle S132, Kit-BL-801). Es zeichnet für das Kit
(Zeichner; der Berater ruft werkbank.py spezialist) und für den Menschen von Hand (starten).

DER ANLASS
    Der Owner am 2027-01-01: „Ich möchte einen dedizierten Ordner im HOME Verzeichnis für ComfyUi und deren Stab Diff
    Modelle haben in der Praxis. Wenn es wirklich schneller ist dann ruft das Kit nur darüber auf.“ Es ist schneller:
    Mit demselben Modell und demselben Auftrag brauchten drei Bilder in ComfyUI samt Start 80 Sekunden, mit
    stable-diffusion.cpp, dem Weg davor, 184. Darum gibt es nur diesen Weg, einen Ordner und ein Modell.

WO ES LIEGT (heim), einmal je Rechner und nie im Projekt
    ~/ComfyUI/                 das Programm in einer festen Fassung, so, wie es jede Anleitung im Netz voraussetzt
    ~/ComfyUI/.venv/           seine Python-Pakete, in den Fassungen, mit denen es geprüft ist
    ~/ComfyUI/models/          Modelle; eigene des Menschen liegen daneben, etwa unter checkpoints/
    ~/ComfyUI/output/          seine Bilder
    VOM-KIT.txt darin sagt, dass der Ordner vom Kit ist. Fehlt sie, gehört er dem Menschen, und es fasst ihn nicht an.

    Alles läuft auf diesem Rechner: Es hört nur auf 127.0.0.1, seine Oberfläche spricht nicht mit dem Netz, und die
    bezahlten Dienste sind aus. Neben ihm passt kein zweites Modell auf die Karte. Startet es der Mensch, hält es darum
    die Sperre der Werkbank, und der Berater läuft nicht zugleich; mit Strg+C ist die Karte wieder frei.
"""
import contextlib
import hashlib
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path

import flutterapp
import kitpfade
import lmsteuerung
import meldung

EXIT_OK, EXIT_FALSCH, EXIT_LM = 0, 3, 4
VERB = "team/werkbank/werkbank.py spezialist"

# --- Was es dafür braucht ---------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Stueck:
    """Eine Datei aus dem Netz, fest mit Fassung, Größe und Prüfsumme."""
    datei: str
    adresse: str
    groesse: int
    summe: str


NAME = "Ming-Image-0.2-Design"  # inclusionAI, MIT-Lizenz; die Dateien in der Form für ComfyUI macht Comfy-Org
_HF = "https://huggingface.co/Comfy-Org/Ming-Image/resolve/6d403d8d73dcad7de33d60c856ceeb1e6a90e591/"
ZEICHNER = Stueck("models/diffusion_models/ming_image_0.2_design_int8_convrot.safetensors",
                  _HF + "diffusion_models/ming_image_0.2_design_int8_convrot.safetensors", 6175239953,
                  "40732a86d99e47df8decc99acdee45ee42fd5d7ea6d3c70d5b6d40ec999a55a1")
TEXTTEIL = Stueck("models/text_encoders/ming_image_0.2_ling_mini_2.0_w4a8.safetensors",
                  _HF + "text_encoders/ming_image_0.2_ling_mini_2.0_w4a8.safetensors", 12813574339,
                  "568f398909e5333877f8eae6167f97550541b6b568cf130da7b6900083c20cb0")
VAE = Stueck("models/vae/ming_image_vae_bf16.safetensors", _HF + "vae/ming_image_vae_bf16.safetensors", 253816696,
             "7f5bed402dc8c77dc2e0ab1929a85d4df433b7cf7b599dfa8c353da98db0b90a")
MODELL = (ZEICHNER, TEXTTEIL, VAE)
KARTE_GB, RAM_GB = 15, 30  # so viel Speicher haben Karte und Rechner mindestens; eine Karte mit 16 GB meldet 15,9
FREI_GB = 11  # so viel davon ist frei, wenn das Kit zeichnen lässt

FASSUNG, COMMIT = "v0.50.0", "908b255d84823bcd8449ce149bdd1ef3706a6490"
QUELLE = "https://github.com/Comfy-Org/ComfyUI.git"
TORCH_QUELLE = "https://download.pytorch.org/whl/cu130"
TORCH = ("torch==2.14.1+cu130", "torchvision==0.29.1+cu130", "torchaudio==2.11.0+cu130")
# Die Fassungen vom 2027-01-01; ComfyUI nennt für die meisten nur eine Untergrenze
PAKETE = """
aiohappyeyeballs==2.7.1 aiohttp==3.14.5 aiosignal==1.4.0 alembic==1.20.1 annotated-types==0.9.0 anyio==4.17.0
attrs==26.2.0 av==19.2.0 blake3==1.0.12 certifi==2026.11.20 charset-normalizer==3.5.3 click==8.5.1 einops==0.8.2
frozenlist==1.8.0 h11==0.16.0 hf-xet==1.8.2 huggingface_hub==2.9.0 idna==3.22 kornia==0.10.0 kornia_rs==0.2.1
Mako==1.4.3 MarkupSafe==3.0.3 multidict==7.3.0 numpy==2.5.5 packaging==26.4 pillow==13.0.0 propcache==0.5.4
psutil==7.2.2 pydantic==2.14.4 pydantic-settings==2.17.0 pydantic_core==2.50.5 PyOpenGL==4.0.0 python-dotenv==1.2.5
PyYAML==6.0.5 regex==2026.12.32 requests==2.34.2 rich==15.0.0 safetensors==0.8.0 scipy==1.18.1 sentencepiece==0.2.3
simpleeval==1.0.8 spandrel==0.4.2 SQLAlchemy==2.1.10 tokenizers==0.23.3 torchsde==0.2.6 tqdm==4.70.2
trampoline==0.1.2 transformers==5.27.1 typer==0.35.0 typing-inspection==0.4.5 typing_extensions==4.16.0
urllib3==2.8.1 yarl==1.25.1"""
PROGRAMM_GB = 7.4  # Programm und Pakete, ausgepackt
# Torch übersetzt für manche Rechnung beim ersten Mal ein Stück C und braucht dafür Python.h, ein Systempaket, das nur
# root einrichtet; in der Probe scheiterte daran jedes Bild. So rechnet es ohne, wie vor Fassung 2.14
OHNE_UEBERSETZER = {"TORCH_DISABLE_NATIVE_JIT": "1"}
# genau diese Form nahm den Weg über den Übersetzer
RECHNE = ("import sys, torch\nif not torch.cuda.is_available(): sys.exit('Torch findet die Grafikkarte nicht')\n"
          "print(int((torch.ones(1, 64, 1, device='cuda') @ torch.ones(1, 1, 64, device='cuda')).sum()))")
MARKE = "VOM-KIT.txt"
MARKE_TEXT = """Dieses ComfyUI ({fassung}) hat das local kit eingerichtet: werkbank.py spezialist einrichten

models/   die Modelle. Eigene legst du dazu, etwa nach models/checkpoints/; das Kit fasst sie nicht an.
output/   deine Bilder

Starten, in einem Projekt des Kits; der Berater läuft dabei nicht, denn beide brauchen die Karte:
  {ruf} comfyui

Löschst du den ganzen Ordner, ist alles wieder weg.
"""


def sag_(text):
    print(text, flush=True)


def heim():
    """Der Ordner von ComfyUI: WERKBANK_COMFYUI, sonst ~/ComfyUI."""
    return Path(os.environ.get("WERKBANK_COMFYUI") or Path.home() / "ComfyUI")


def gb(zahl):
    return f"{zahl / 1e9:.1f} GB".replace(".", ",")


def karte():
    """(frei, gesamt) der ersten Karte von NVIDIA in MiB, sonst None."""
    with contextlib.suppress(OSError, ValueError, subprocess.SubprocessError, IndexError):
        aus = subprocess.run(["nvidia-smi", "--query-gpu=memory.free,memory.total", "--format=csv,noheader,nounits"],
                             capture_output=True, text=True, timeout=20, check=True).stdout
        frei, gesamt = (int(z) for z in aus.splitlines()[0].split(","))
        return frei, gesamt
    return None


def _ram_gb():
    with contextlib.suppress(OSError, ValueError, AttributeError):
        return os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 1024 ** 3
    return None


def geeignet():
    """Warum es auf diesem Rechner nicht geht, als Satz; leer, wenn es geht."""
    if sys.platform != "linux":
        return "Entwürfe zeichnet das Kit bisher nur unter Linux (Kit-BL-801)."
    k, ram = karte(), _ram_gb()
    if k is None:
        return "Das Zeichenmodell braucht eine Grafikkarte von NVIDIA; nvidia-smi nennt keine."
    if k[1] < KARTE_GB * 1024:
        return f"Das Zeichenmodell braucht eine Grafikkarte mit 16 GB Speicher, diese hat {k[1] / 1024:.0f}."
    if ram is not None and ram < RAM_GB:
        return f"Das Zeichenmodell braucht 32 GB Arbeitsspeicher, dieser Rechner hat {ram:.0f}."
    return ""


def zu_wenig_frei():
    """Warum gerade nicht genug Platz auf der Karte ist, als Satzteil; leer, wenn es reicht."""
    k = karte()
    if k is None:
        return "nvidia-smi nennt keine Karte"
    if k[0] >= FREI_GB * 1024:
        return ""
    return (f"auf der Karte sind nur {k[0] / 1024:.1f} von {k[1] / 1024:.0f} GB frei. Schließ, was sie sonst braucht, "
            "etwa ein Spiel, LM Studio mit einem eigenen Modell oder ComfyUI").replace(".", ",", 1)


def _python(ort):
    return ort / ".venv" / "bin" / "python"


def _stempel():
    """Woran das Kit erkennt, dass Programm und Pakete in dieser Fassung eingerichtet sind."""
    return hashlib.sha256(" ".join((COMMIT, *TORCH, *PAKETE.split())).encode("utf-8")).hexdigest()


def _umgebung_heil(ort):
    """Ob die Python-Umgebung noch zu ihrem Python passt. Bringt ein Update des Systems ein neues, zeigt sie darauf, und
    ihre Pakete liegen unter dem alten."""
    python = _python(ort).resolve()
    fassung = re.search(r"(\d+\.\d+)$", python.name)
    return python.is_file() and (not fassung or (ort / ".venv" / "lib" / f"python{fassung[1]}").is_dir())


def programm_da(ort):
    with contextlib.suppress(OSError):
        return ((ort / ".venv" / "werkbank-stand").read_text(encoding="utf-8").strip() == _stempel()
                and (ort / "main.py").is_file() and _umgebung_heil(ort))
    return False


def fremd(ort):
    """Ob dort etwas liegt, das nicht vom Kit ist, etwa ein ComfyUI, das der Mensch selbst eingerichtet hat."""
    with contextlib.suppress(OSError):
        return any(ort.iterdir()) and not (ort / MARKE).is_file()
    return False


def da(ort, stueck):
    with contextlib.suppress(OSError):
        return (ort / stueck.datei).stat().st_size == stueck.groesse
    return False


def fehlt(ort=None):
    """Was zum Zeichnen noch fehlt, als Liste: "programm" und die Stücke des Modells."""
    ort = ort or heim()
    return ([] if programm_da(ort) else ["programm"]) + [s for s in MODELL if not da(ort, s)]


# --- Einrichten -------------------------------------------------------------------------------------------------------

class LadenFalsch(Exception):
    """Etwas kam nicht oder nicht richtig an; der Text sagt es dem Menschen."""


def lade(stueck, ort, sag=sag_, oeffne=urllib.request.urlopen, versuche=5, takt_s=15):
    """Lädt ein Stück nach ort und prüft Größe und Prüfsumme. Bricht die Verbindung ab, geht es dort weiter, wo es
    war, auch beim nächsten Aufruf (die Datei heißt so lange .teil)."""
    ziel = ort / stueck.datei
    ziel.parent.mkdir(parents=True, exist_ok=True)
    teil, grund = ziel.with_name(ziel.name + ".teil"), ""
    for versuch in range(versuche):
        habe = teil.stat().st_size if teil.exists() else 0
        if habe == stueck.groesse:
            break
        if habe > stueck.groesse:
            teil.unlink()
            habe = 0
        kopf = {"User-Agent": "Mozilla/5.0", **({"Range": f"bytes={habe}-"} if habe else {})}
        try:
            with oeffne(urllib.request.Request(stueck.adresse, headers=kopf), timeout=60) as antwort:
                weiter = habe and antwort.status == 206
                with open(teil, "ab" if weiter else "wb") as datei:
                    habe, zuletzt = habe if weiter else 0, time.monotonic()
                    while block := antwort.read(1 << 20):
                        datei.write(block)
                        habe += len(block)
                        if time.monotonic() - zuletzt >= takt_s:
                            zuletzt = time.monotonic()
                            sag(f"  {ziel.name}: {gb(habe)} von {gb(stueck.groesse)}")
        except (OSError, urllib.error.URLError) as fehler:
            grund = f" ({fehler})"
            time.sleep(min(versuch, 3))
    if not teil.exists() or teil.stat().st_size != stueck.groesse:
        raise LadenFalsch(f"{ziel.name} kam nicht ganz an{grund}. Ruf den Befehl noch einmal auf, dann geht es dort "
                          "weiter.")
    summe = hashlib.sha256()
    with open(teil, "rb") as datei:
        while block := datei.read(1 << 22):
            summe.update(block)
    if summe.hexdigest() != stueck.summe:
        teil.unlink()
        raise LadenFalsch(f"{ziel.name} hat nicht die erwartete Prüfsumme; die Datei ist wieder weg.")
    teil.replace(ziel)


def frage_ja(frage):
    """Ob der Mensch am Terminal ja sagt; ohne Terminal nein."""
    if not sys.stdin.isatty():
        return False
    try:
        return input(frage).strip().lower() in ("j", "ja", "y", "yes")
    except EOFError:
        return False


def _tu(sag, was, *befehl, **werte):
    """Fährt einen Schritt der Einrichtung und liefert seine Ausgabe; scheitert er, LadenFalsch mit ihrem Ende."""
    if sag:
        sag(was)
    try:
        r = subprocess.run([str(b) for b in befehl], capture_output=True, text=True, encoding="utf-8", errors="replace",
                           check=False, **werte)
    except OSError as fehler:
        raise LadenFalsch(f"{was}: {fehler}") from None
    if r.returncode:
        ende = "\n".join((r.stderr or r.stdout).strip().splitlines()[-4:])
        raise LadenFalsch(f"Das ging nicht: {was}\n{ende}\nRuf den Befehl noch einmal auf; was schon da ist, bleibt.")
    return r.stdout


def _programm_laden(ort, sag):
    """Holt ComfyUI in genau der Fassung COMMIT und richtet seine Pakete in einer eigenen Python-Umgebung ein."""
    git = ("git", "-c", "advice.detachedHead=false")
    if not (ort / ".git").exists():
        with contextlib.suppress(FileNotFoundError):
            if any(p.name != MARKE for p in ort.iterdir()):
                raise LadenFalsch(f"In {ort} fehlt das Programm, anderes liegt noch da. Verschieb den Ordner oder lösch "
                                  "ihn, dann richtet das Kit ihn neu ein.")
        neu = ort.with_name(f".{ort.name}.vom-kit")  # erst fertig an seinen Platz; der Rest eines Abbruchs ist vom Kit
        shutil.rmtree(neu, ignore_errors=True)
        ort.parent.mkdir(parents=True, exist_ok=True)
        _tu(sag, f"ComfyUI {FASSUNG} laden", *git, "clone", "-q", "--depth", "1", "--branch", FASSUNG, QUELLE, neu)
        (neu / MARKE).write_text(MARKE_TEXT.format(fassung=FASSUNG, ruf=f"{kitpfade.PYTHON} {VERB}"), encoding="utf-8",
                                 newline="\n")
        with contextlib.suppress(FileNotFoundError):
            (ort / MARKE).unlink()
            ort.rmdir()
        neu.replace(ort)
    elif _tu(None, "ComfyUI ansehen", *git, "-C", ort, "rev-parse", "HEAD").strip() != COMMIT:
        _tu(sag, f"ComfyUI auf {FASSUNG} bringen", *git, "-C", ort, "fetch", "-q", "--depth", "1", "origin", "tag",
            FASSUNG)
        _tu(sag, "ComfyUI umstellen", *git, "-C", ort, "checkout", "-q", FASSUNG)
    if _tu(None, "ComfyUI prüfen", *git, "-C", ort, "rev-parse", "HEAD").strip() != COMMIT:
        raise LadenFalsch(f"ComfyUI {FASSUNG} ist nicht der Stand, den das Kit geprüft hat; es bleibt ungenutzt.")
    if not _umgebung_heil(ort):
        _tu(sag, "Eine Python-Umgebung für ComfyUI anlegen", sys.executable, "-m", "venv", "--clear", ort / ".venv")
    pip = (_python(ort), "-m", "pip", "install", "-q", "--disable-pip-version-check")
    _tu(sag, "Torch laden, rund 3 GB, das dauert einige Minuten", *pip, *TORCH, "--index-url", TORCH_QUELLE)
    fassungen = ort / ".venv" / "werkbank-fassungen.txt"
    fassungen.write_text("\n".join(PAKETE.split()) + "\n", encoding="utf-8", newline="\n")
    _tu(sag, "Die übrigen Pakete laden", *pip, "-r", ort / "requirements.txt", "-c", fassungen)
    _tu(sag, "Auf der Karte rechnen", _python(ort), "-c", RECHNE, env={**os.environ, **OHNE_UEBERSETZER})
    (ort / ".venv" / "werkbank-stand").write_text(_stempel() + "\n", encoding="utf-8", newline="\n")


def einrichten(ja=False, sag=sag_):
    """werkbank.py spezialist einrichten: lädt, was noch fehlt, und fragt vorher."""
    ort, grund = heim(), geeignet()
    if not grund and fremd(ort):
        grund = (f"Unter {ort} liegt schon etwas, das nicht vom Kit ist; es bleibt, wie es ist. Nenn dem Kit mit "
                 "WERKBANK_COMFYUI einen anderen Ordner für sein ComfyUI.")
    if grund:
        sag(grund)
        return EXIT_FALSCH
    offen = fehlt(ort)
    if offen:
        gross = sum(PROGRAMM_GB * 1e9 if s == "programm" else s.groesse for s in offen)
        platz = shutil.disk_usage(ort if ort.exists() else Path.home()).free
        if platz < gross + 5e9:
            sag(f"Es braucht {gb(gross + 5e9)} Platz unter {ort}, frei sind {gb(platz)}.")
            return EXIT_FALSCH
        sag(f"Das Kit richtet ComfyUI {FASSUNG} mit dem Zeichenmodell {NAME} ein: {gb(gross)} nach {ort}, ohne "
            "Root-Rechte. Löschst du den Ordner, ist alles wieder weg.")
        if not ja and not frage_ja("Soll es jetzt laden? [j/N] "):
            sag("Nichts geladen.")
            return EXIT_FALSCH
    try:
        for stueck in offen:
            if stueck == "programm":
                _programm_laden(ort, sag)
            else:
                sag(f"{Path(stueck.datei).name}, {gb(stueck.groesse)}")
                lade(stueck, ort, sag)
    except LadenFalsch as fehler:
        sag(str(fehler))
        return EXIT_LM
    sag(f"ComfyUI und das Zeichenmodell sind bereit ({ort}). Sag dem Berater, dass du Entwürfe für deine Seite sehen "
        f"möchtest. Von Hand zeichnen: {kitpfade.PYTHON} {VERB} comfyui; echo \"Exit $?\"")
    return EXIT_OK


# --- Der Ablauf -------------------------------------------------------------------------------------------------------

BREITE, HOEHE, SCHRITTE = 1664, 2496, 12  # das Format eines PCs; andere kennt spezialist.FORMATE
ABLAUF = "entwurf"  # so heißen der Ablauf, sein Ordner unter custom_nodes und die Bilder
NOTIZ = """## So geht es
1. Im Feld **Auftrag** steht, was zu sehen ist. Ändere Texte, Farben oder Beschreibungen, oder schreib etwas ganz Eigenes.
2. Oben rechts auf **Run**. Ein Bild dauert rund eine halbe Minute, das erste etwas länger.
3. Das Bild erscheint rechts. Noch einmal **Run** gibt ein anderes zum selben Auftrag; soll die Zahl bleiben, stell **Zufall** auf fixed.

Die Bilder liegen unter `{bilder}`.

**Gefällt dir eines?** Beende ComfyUI im Terminal mit Strg+C, starte den Berater und sag ihm, dass er das letzte Bild aus ComfyUI nehmen soll."""
_NUR_SICHTBAR = None  # ein Wert, den nur die Oberfläche kennt, etwa was mit der Zufallszahl nach einem Bild geschieht
# Nummer, Art, Titel, Ort, Größe, Werte (Name, Wert), Eingänge (Name, Art, von Knoten), Ausgänge. Mit Titel ist ein
# Knoten ausgeklappt; eingeklappt ist, was niemand ändert
_KNOTEN = (
    (1, "MarkdownNote", "So geht es", (0, 0), (620, 330), (("", "{notiz}"),), (), ()),
    (2, "PrimitiveStringMultiline", "Auftrag", (0, 380), (620, 820), (("value", "{auftrag}"),), (), ("STRING",)),
    (3, "PrimitiveInt", "Breite", (660, 0), (300, 90), (("value", "{breite}"), (_NUR_SICHTBAR, "fixed")), (), ("INT",)),
    (4, "PrimitiveInt", "Höhe", (660, 140), (300, 90), (("value", "{hoehe}"), (_NUR_SICHTBAR, "fixed")), (), ("INT",)),
    (5, "RandomNoise", "Zufall", (660, 280), (300, 90), (("noise_seed", "{zufall}"), (_NUR_SICHTBAR, "randomize")), (),
     ("NOISE",)),
    (17, "SaveImage", "Bild", (1000, 0), (800, 1200), (("filename_prefix", ABLAUF),), (("images", "IMAGE", 16),), ()),
    (6, "CLIPLoader", None, (660, 480), (300, 110), (("clip_name", Path(TEXTTEIL.datei).name), ("type", "qwen_image"),
                                                     ("device", "default")), (), ("CLIP",)),
    (7, "CLIPTextEncode", None, (660, 540), (300, 100), (("text", ""),), (("clip", "CLIP", 6), ("text", "STRING", 2)),
     ("CONDITIONING",)),
    (8, "UNETLoader", None, (660, 600), (300, 90), (("unet_name", Path(ZEICHNER.datei).name),
                                                    ("weight_dtype", "default")), (), ("MODEL",)),
    (9, "ModelSamplingFlux", None, (660, 660), (300, 130), (("max_shift", 1.15), ("base_shift", 0.5), ("width", "{breite}"),
                                                            ("height", "{hoehe}")),
     (("model", "MODEL", 8), ("width", "INT", 3), ("height", "INT", 4)), ("MODEL",)),
    (10, "BasicScheduler", None, (660, 720), (300, 110), (("scheduler", "simple"), ("steps", SCHRITTE), ("denoise", 1)),
     (("model", "MODEL", 9),), ("SIGMAS",)),
    (11, "KSamplerSelect", None, (660, 780), (300, 60), (("sampler_name", "euler"),), (), ("SAMPLER",)),
    (12, "BasicGuider", None, (660, 840), (300, 60), (), (("model", "MODEL", 9), ("conditioning", "CONDITIONING", 7)),
     ("GUIDER",)),
    (13, "EmptyLatentImage", None, (660, 900), (300, 110), (("width", "{breite}"), ("height", "{hoehe}"), ("batch_size", 1)),
     (("width", "INT", 3), ("height", "INT", 4)), ("LATENT",)),
    (14, "SamplerCustomAdvanced", None, (660, 960), (300, 110), (),
     (("noise", "NOISE", 5), ("guider", "GUIDER", 12), ("sampler", "SAMPLER", 11), ("sigmas", "SIGMAS", 10),
      ("latent_image", "LATENT", 13)), ("LATENT", "LATENT")),
    (15, "VAELoader", None, (660, 1020), (300, 60), (("vae_name", Path(VAE.datei).name),), (), ("VAE",)),
    (16, "VAEDecode", None, (660, 1080), (300, 50), (), (("samples", "LATENT", 14), ("vae", "VAE", 15)), ("IMAGE",)),
)


def _fuellung(auftrag, zufall, groesse):
    return {"{auftrag}": auftrag, "{zufall}": zufall, "{breite}": groesse[0], "{hoehe}": groesse[1]}


def ablauf(auftrag, bilder, groesse=(BREITE, HOEHE)):
    """Der Ablauf für die Oberfläche, wie sie ihn speichert: links Anleitung und Auftrag, rechts das Bild, dazwischen
    Größe und Zufall und eingeklappt der Rest."""
    fuellen = {**_fuellung(auftrag, 1, groesse), "{notiz}": NOTIZ.format(bilder=bilder)}
    knoten, leitungen, wohin = [], [], {}
    for nr, _, _, _, _, _, ein, _ in _KNOTEN:
        for stelle, (name, typ, von) in enumerate(ein):
            leitungen.append([len(leitungen) + 1, von, 0, nr, stelle, typ])
            wohin.setdefault(von, []).append(len(leitungen))
            wohin[nr, name] = len(leitungen)
    for rang, (nr, art, titel, ort, kasten, werte, ein, aus) in enumerate(_KNOTEN):
        felder = {name for name, _ in werte}  # in ein Feld führt eine Leitung, wenn es auch einen Wert hat
        eintrag = {
            "id": nr, "type": art, "pos": list(ort), "size": list(kasten), "order": rang, "mode": 0,
            "flags": {} if titel else {"collapsed": True},
            "inputs": [{"name": name, "type": typ, "link": wohin[nr, name],
                        **({"widget": {"name": name}} if name in felder else {})} for name, typ, _ in ein],
            "outputs": [{"name": typ, "type": typ, "links": wohin.get(nr, []) if i == 0 else []}
                        for i, typ in enumerate(aus)],
            "properties": {"Node name for S&R": art}, "widgets_values": [fuellen.get(w, w) for _, w in werte]}
        if titel:
            eintrag["title"] = titel
        knoten.append(eintrag)
    return {"last_node_id": max(k["id"] for k in knoten), "last_link_id": len(leitungen), "nodes": knoten,
            "links": leitungen, "config": {}, "extra": {}, "version": 0.4, "groups": [
                {"id": 1, "title": "Technik, bleibt so", "bounding": [650, 420, 320, 700], "color": "#3f789e",
                 "font_size": 24, "flags": {}}]}


def anfrage(auftrag, zufall, groesse=(BREITE, HOEHE)):
    """Derselbe Ablauf für die Schnittstelle: je Knoten seine Art und seine Eingänge."""
    fuellen = _fuellung(auftrag, zufall, groesse)
    return {str(nr): {"class_type": art, "inputs": {
        **{name: fuellen.get(wert, wert) for name, wert in werte if name},
        **{name: [str(von), 0] for name, _, von in ein}}}
        for nr, art, _, _, _, werte, ein, _ in _KNOTEN if art != "MarkdownNote"}


def ablauf_schreiben(ort, auftrag, groesse=(BREITE, HOEHE)):
    """Legt den Ablauf dorthin, wo ComfyUI ihn unter ADRESSE gleich öffnet: als Vorlage eines eigenen, leeren
    Knotens."""
    ordner = ort / "custom_nodes" / ABLAUF
    (ordner / "example_workflows").mkdir(parents=True, exist_ok=True)
    (ordner / "__init__.py").write_text('"""Nur die Vorlage unter example_workflows, vom local kit geschrieben."""\n'
                                        "NODE_CLASS_MAPPINGS = {}\n", encoding="utf-8", newline="\n")
    (ordner / "example_workflows" / f"{ABLAUF}.json").write_text(
        json.dumps(ablauf(auftrag, ort / "output", groesse), ensure_ascii=False, indent=1), encoding="utf-8",
        newline="\n")


def neuestes_bild(ort=None):
    """Das zuletzt von Hand gezeichnete Bild, sonst None; was das Kit zeichnet, liegt nicht dort."""
    with contextlib.suppress(OSError):
        return max(((ort or heim()) / "output").rglob("*.png"), key=lambda p: p.stat().st_mtime, default=None)
    return None


# --- Starten ----------------------------------------------------------------------------------------------------------

PORT = 8188  # für den Menschen; das Kit nimmt beim Zeichnen einen freien
ADRESSE = f"http://127.0.0.1:{PORT}/?template={ABLAUF}&source={ABLAUF}"
START_S, BILD_S = 180, 900  # so lange dürfen Start und ein Bild höchstens dauern; gemessen sind 4 und 20 bis 50


class ZeichnenFalsch(Exception):
    """Es kam kein Bild; der Text ist der Grund, als Satzteil."""


def befehl(ort, port, *mehr):
    return [str(_python(ort)), str(ort / "main.py"), "--listen", "127.0.0.1", "--port", str(port), "--offline",
            "--disable-partner-nodes", "--disable-product-tips", *(str(m) for m in mehr)]


def _starte(aufruf, ort, datei):
    return subprocess.Popen(aufruf, cwd=ort, stdin=subprocess.DEVNULL, stdout=datei, stderr=subprocess.STDOUT,
                            env={**os.environ, **OHNE_UEBERSETZER})


def _rufe(port, pfad, daten=None, frist=20):
    bitte = urllib.request.Request(f"http://127.0.0.1:{port}{pfad}", headers={"Content-Type": "application/json"},
                                   data=None if daten is None else json.dumps(daten).encode("utf-8"))
    with urllib.request.urlopen(bitte, timeout=frist) as antwort:
        return json.loads(antwort.read() or b"{}")


def _warte_auf_start(prozess, port):
    """Ob es antwortet, bevor es endet oder START_S um sind."""
    ende = time.monotonic() + START_S
    while prozess.poll() is None and time.monotonic() < ende:
        with contextlib.suppress(OSError, ValueError):
            _rufe(port, "/api/system_stats", frist=2)
            return True
        time.sleep(0.2)
    return False


def _beende(prozess):
    if prozess.poll() is None:
        prozess.terminate()
        with contextlib.suppress(subprocess.TimeoutExpired):
            prozess.wait(15)
        if prozess.poll() is None:
            prozess.kill()
            prozess.wait(5)


def _letzte_zeile(log):
    """Die letzte Zeile mit einem Fehler aus dem Log, sonst die letzte; ohne Farben und gekürzt."""
    try:
        text = re.sub(r"\x1b\[[0-9;]*m", "", Path(log).read_text(encoding="utf-8", errors="replace"))
    except OSError:
        return "ohne Meldung"
    zeilen = [z.strip() for z in text.splitlines() if z.strip()]
    schlecht = [z for z in zeilen if re.search(r"error|failed|out of memory", z, re.I)]
    return (schlecht or zeilen or ["ohne Meldung"])[-1][:300]


class Zeichner:
    """ComfyUI für das Kit, solange der Block läuft: ohne Oberfläche, an einem freien Port, ohne die Knoten des
    Menschen. Es bleibt zwischen den Bildern geladen; was es schreibt, liegt in einem eigenen Ordner, der danach weg
    ist, nie in dem des Menschen. Wirft ZeichnenFalsch."""

    def __init__(self, log, ort=None):
        self.log, self.ort = Path(log), ort or heim()
        self.port, self.prozess, self.ablage, self._datei = None, None, None, None

    def __enter__(self):
        with socket.socket() as frei:
            frei.bind(("127.0.0.1", 0))
            self.port = frei.getsockname()[1]
        self.ablage = tempfile.TemporaryDirectory(prefix="werkbank-zeichnen-")
        oben = Path(self.ablage.name)
        for name in ("bilder", "nutzer"):
            (oben / name).mkdir()
        self._datei = open(self.log, "wb")
        aufruf = befehl(self.ort, self.port, "--disable-all-custom-nodes", "--output-directory", oben / "bilder",
                        "--temp-directory", oben, "--user-directory", oben / "nutzer", "--database-url",
                        "sqlite:///:memory:")
        self.prozess = _starte(aufruf, self.ort, self._datei)
        try:
            bereit = _warte_auf_start(self.prozess, self.port)
        except BaseException:
            self.__exit__()
            raise
        if not bereit:
            self.__exit__()
            raise ZeichnenFalsch(f"ComfyUI startet nicht: {_letzte_zeile(self.log)}")
        return self

    def __exit__(self, *_):
        _beende(self.prozess)
        self._datei.close()
        self.ablage.cleanup()

    def lebt(self):
        return self.prozess.poll() is None

    def bild(self, auftrag, zufall, ziel, was="Das Bild", groesse=(BREITE, HOEHE)):
        """Zeichnet ein Bild zum Auftrag nach ziel; alle 30 s steht eine Zeile im Terminal."""
        anfang = zuletzt = time.monotonic()
        puls = meldung.puls_s()
        try:
            kennung = _rufe(self.port, "/prompt", {"prompt": anfrage(auftrag, zufall, groesse)})["prompt_id"]
        except urllib.error.HTTPError as fehler:
            raise ZeichnenFalsch(f"ComfyUI nimmt den Auftrag nicht an: {fehler.read()[:300]!r}") from None
        except (OSError, ValueError, KeyError) as fehler:
            raise ZeichnenFalsch(f"ComfyUI antwortet nicht ({fehler}): {_letzte_zeile(self.log)}") from None
        while self.lebt():
            fertig = None
            with contextlib.suppress(OSError, ValueError):  # mitten in der Arbeit antwortet es auch einmal spät
                fertig = _rufe(self.port, f"/history/{kennung}").get(kennung)
            if fertig:
                break
            jetzt = time.monotonic()
            if jetzt - anfang > BILD_S:
                raise ZeichnenFalsch(f"nach {BILD_S // 60} Minuten war noch kein Bild da")
            if puls and jetzt - zuletzt >= puls:
                zuletzt = jetzt
                meldung.info("spezialist", f"{was}: zeichnet seit {jetzt - anfang:.0f} s")
            time.sleep(0.3)
        else:
            raise ZeichnenFalsch(f"ComfyUI ist abgebrochen: {_letzte_zeile(self.log)}")
        bilder = [b for o in fertig.get("outputs", {}).values() for b in o.get("images", [])]
        if fertig.get("status", {}).get("status_str") != "success" or not bilder:
            raise ZeichnenFalsch(_grund(fertig))
        shutil.move(Path(self.ablage.name) / "bilder" / bilder[0].get("subfolder", "") / bilder[0]["filename"], ziel)


def _grund(fertig):
    """Warum ComfyUI ein Bild abgebrochen hat, in seinen Worten."""
    for art, mehr in fertig.get("status", {}).get("messages", []):
        if art == "execution_error":
            return f"{mehr.get('node_type')}: {str(mehr.get('exception_message')).strip()[:300]}"
    return "ComfyUI lieferte kein Bild"


def laeuft():
    """Hört ComfyUI auf diesem Rechner, vom Menschen gestartet?"""
    with contextlib.suppress(OSError), socket.create_connection(("127.0.0.1", PORT), timeout=0.3):
        return True
    return False


def starten(auftrag, woher, sag=sag_, groesse=(BREITE, HOEHE)):
    """werkbank.py spezialist comfyui: startet es im Vordergrund und öffnet es im Browser, mit dem Auftrag im Feld;
    endet mit Strg+C."""
    ort, grund = heim(), geeignet()
    if grund or fehlt(ort):
        sag(grund or nicht_eingerichtet())
        return EXIT_FALSCH
    if laeuft():
        sag(f"ComfyUI läuft schon, in einem anderen Terminal: {ADRESSE}")
        flutterapp.oeffnen(ADRESSE)
        return EXIT_OK
    if lmsteuerung.berater_laeuft():
        sag("Der Berater läuft und braucht die Karte. Beende ihn mit Strg+C in seinem Terminal, dann ruf den Befehl "
            "noch einmal auf.")
        return EXIT_FALSCH
    ablauf_schreiben(ort, auftrag, groesse)
    log = ort / "user" / "werkbank.log"
    log.parent.mkdir(exist_ok=True)
    try:
        with lmsteuerung.karte_frei(), open(log, "wb") as datei:
            return _im_vordergrund(ort, datei, log, woher, sag)
    except lmsteuerung.LmStudioFehler as fehler:
        sag(f"LM Studio: {fehler}")
        return EXIT_LM


def _im_vordergrund(ort, datei, log, woher, sag):
    prozess = _starte(befehl(ort, PORT), ort, datei)
    try:
        if not _warte_auf_start(prozess, PORT):
            sag(f"ComfyUI startet nicht: {_letzte_zeile(log)}\nMehr steht in {log}")
            return EXIT_LM
        offen = flutterapp.oeffnen(ADRESSE)
        sag(f"ComfyUI läuft, mit dem Auftrag von {woher}: {ADRESSE}{'' if offen else ' (im Browser öffnen)'}\n"
            f"Deine Bilder liegen unter {ort / 'output'}. Strg+C beendet es; erst dann ist die Karte wieder frei für "
            "den Berater.")
        prozess.wait()
        sag(f"ComfyUI hat sich beendet; mehr steht in {log}")
        return EXIT_LM
    except KeyboardInterrupt:
        sag("\nComfyUI ist beendet, die Karte ist wieder frei.")
        return EXIT_OK
    finally:
        _beende(prozess)


def nicht_eingerichtet():
    return ("ComfyUI mit dem Zeichenmodell ist auf diesem Rechner noch nicht da. Der Mensch richtet es einmal ein, rund "
            f"27 GB nach {heim()}, in einem Terminal des Projekts: {kitpfade.PYTHON} {VERB} einrichten; echo \"Exit $?\"")
