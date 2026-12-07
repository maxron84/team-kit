"""HWiNFO-Protokoll (K27, BL-35): liest die Zeilen, die HWiNFO64 während des Laufs an seine CSV hängt, und prüft
sie. Form nach einer echten Datei (07.11.): Zeichensatz cp1252, Komma als Trenner, Punkt als Dezimalzeichen, vorn
Datum und Uhrzeit, Spaltennamen mit der Einheit in eckigen Klammern; nach Logging Stop folgen Kopf und Gruppen noch
einmal."""
import csv
from pathlib import Path

ROT = ("Throttling", "Failure", "Warning", "High Temperature")
TEMPERATUREN = (("Prozessor", ("CPU (Tctl/Tdie)", "CPU Package")), ("Arbeitsspeicher", ("SPD Hub Temperature",)),
                ("Platte", ("Drive Temperature",)), ("Karte Hotspot", ("GPU Hot Spot Temperature",)),
                ("Karte Speicher", ("GPU Memory Junction Temperature",)),
                ("Spannungswandler", ("CPU VDDCR_VDD VRM (SVI3 TFN)", "MOS")))


def groesse(pfad):
    """Die Größe der Datei in Byte, None ohne Datei; der Lauf merkt sie sich beim Start."""
    try:
        return Path(pfad).stat().st_size
    except OSError:
        return None


def _teile(name):
    """(Name ohne Einheit, Einheit ohne Klammern): aus CPU Package Power [W] wird (CPU Package Power, W)."""
    if name.endswith("]") and " [" in name:
        vorn, einheit = name.rsplit(" [", 1)
        return vorn, einheit[:-1]
    return name, ""


def _zahl(text):
    try:
        return float(text)
    except ValueError:
        return None


def lies(pfad, ab):
    """(kopf, zeilen): die Spaltennamen aus der ersten Zeile der Datei und jede ganze Zeile ab Byte ab, die mit einer
    Ziffer beginnt und mindestens so viele Felder hat wie der Kopf. Kopf- und Gruppenzeilen am Ende zählen nicht,
    ebenso die erste Zeile, wenn ab mitten in ihr liegt. Ohne Datei: ([], [])."""
    try:
        text = Path(pfad).read_bytes().decode("cp1252", errors="replace")
    except OSError:
        return [], []
    kopf = next(csv.reader([text.split("\n", 1)[0]]), [])
    rest = text[ab:]
    if ab and text[ab - 1:ab] != "\n":
        rest = rest.partition("\n")[2]
    zeilen = [z for z in csv.reader(rest.split("\n")) if z and z[0][:1].isdigit() and len(z) >= len(kopf)]
    return kopf, zeilen


def pruefen(kopf, zeilen):
    """Prüft die Zeilen eines Laufs; liefert ein dict. rot nennt jede Spalte mit der Einheit Yes/No, deren Name einen
    Teil aus ROT enthält und die einmal Yes zeigt, und jede Spalte, deren Name auf Errors endet und deren Wert gegen
    die erste Zeile steigt. temperaturen nennt je Eintrag aus TEMPERATUREN (Anzeige, Spitze): die Spitze aller
    Spalten mit dem ersten Namen, den das Protokoll hat, sonst None. zeilen ist die Zahl der Zeilen."""
    rot = []
    for i, spalte in enumerate(kopf):
        name, einheit = _teile(spalte)
        werte = [z[i] for z in zeilen]
        if einheit == "Yes/No" and any(t in name for t in ROT) and "Yes" in werte:
            rot.append(f"{name}: Ja")
        elif name.endswith("Errors") and werte:
            zahlen = [w for w in map(_zahl, werte) if w is not None]
            if zahlen and max(zahlen) > zahlen[0]:
                rot.append(f"{name}: {zahlen[0]:g} bis {max(zahlen):g}")
    temperaturen = []
    for anzeige, namen in TEMPERATUREN:
        spitze = None
        for gesucht in namen:
            werte = []
            for i, spalte in enumerate(kopf):
                if _teile(spalte)[0] == gesucht:
                    werte += [w for w in (_zahl(z[i]) for z in zeilen) if w is not None]
            if werte:
                spitze = max(werte)
                break
        temperaturen.append((anzeige, spitze))
    return {"rot": rot, "temperaturen": temperaturen, "zeilen": len(zeilen)}
