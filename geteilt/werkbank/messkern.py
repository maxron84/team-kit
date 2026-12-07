"""Messkern (K27, BL-35): Werte der ersten NVIDIA-Karte über nvidia-smi, einmal oder laufend im Hintergrund, und
der Grafikspeicher des geladenen Modells (nur Windows). Fehlt nvidia-smi, gibt es keine Proben; der Bericht nennt
das."""
import math
import os
import subprocess
import sys
import threading
import time

WINDOWS = sys.platform == "win32"
FELDER = ("power.draw", "temperature.gpu", "clocks.sm", "utilization.gpu", "memory.used", "memory.total",
          "clocks_throttle_reasons.sw_power_cap", "clocks_throttle_reasons.hw_slowdown",
          "clocks_throttle_reasons.hw_power_brake_slowdown", "clocks_throttle_reasons.sw_thermal_slowdown",
          "clocks_throttle_reasons.hw_thermal_slowdown")


def befehl():
    """nvidia-smi für die erste Karte mit FELDER als CSV ohne Kopf und Einheiten. Der Pfad kommt aus
    WERKBANK_NVIDIA_SMI (Vorgabe nvidia-smi); eine .py-Datei startet mit diesem Python (Tests)."""
    smi = os.environ.get("WERKBANK_NVIDIA_SMI") or "nvidia-smi"
    kopf = [sys.executable, smi] if smi.lower().endswith(".py") else [smi]
    return kopf + ["-i", "0", "--query-gpu=" + ",".join(FELDER), "--format=csv,noheader,nounits"]


def _zahl(text):
    try:
        wert = float(text)
    except ValueError:
        return None
    return wert if math.isfinite(wert) else None


def lies_zeile(zeile):
    """Eine Zeile von nvidia-smi als dict; None, wenn sie nicht genau so viele Werte wie FELDER hat. Eine Zahl ohne
    Wert wie [N/A] ist None. Ein Grund zum Drosseln zählt nur, wo Active steht: leistungsgrenze ist sw_power_cap,
    strombremse hw_slowdown oder hw_power_brake_slowdown, hitze sw_thermal_slowdown oder hw_thermal_slowdown."""
    werte = [w.strip() for w in zeile.split(",")]
    if len(werte) != len(FELDER):
        return None
    zahl = [_zahl(w) for w in werte[:6]]
    aktiv = [w == "Active" for w in werte[6:]]
    return {"leistung": zahl[0], "temperatur": zahl[1], "takt": zahl[2], "auslastung": zahl[3],
            "speicher": zahl[4], "speicher_gesamt": zahl[5], "leistungsgrenze": aktiv[0],
            "strombremse": aktiv[1] or aktiv[2], "hitze": aktiv[3] or aktiv[4]}


def einmal():
    """Eine Probe sofort, für die Lage vorab; None, wenn nvidia-smi fehlt, scheitert oder nichts Lesbares schreibt."""
    try:
        r = subprocess.run(befehl(), capture_output=True, text=True, encoding="utf-8", errors="replace",
                           timeout=30)
    except (OSError, subprocess.SubprocessError):
        return None
    for zeile in r.stdout.splitlines():
        probe = lies_zeile(zeile)
        if probe is not None:
            return probe
    return None


def karte_name():
    """Der Name der ersten Karte, wie nvidia-smi ihn schreibt (K31), etwa NVIDIA GeForce RTX 5060 Ti. None, wenn
    nvidia-smi fehlt, nicht mit 0 endet oder keine Zeile ohne Komma schreibt: Die Abfrage hat genau ein Feld, eine
    Zeile mit Komma antwortet auf eine andere."""
    smi = os.environ.get("WERKBANK_NVIDIA_SMI") or "nvidia-smi"
    kopf = [sys.executable, smi] if smi.lower().endswith(".py") else [smi]
    try:
        r = subprocess.run(kopf + ["-i", "0", "--query-gpu=name", "--format=csv,noheader"], capture_output=True,
                           text=True, encoding="utf-8", errors="replace", timeout=30)
    except (OSError, subprocess.SubprocessError):
        return None
    if r.returncode != 0:
        return None
    for zeile in r.stdout.splitlines():
        name = zeile.strip()
        if name and "," not in name:
            return name
    return None


def zusammenfassen(proben, von, bis):
    """Die Proben (Zeit, dict) mit von <= Zeit <= bis als dict: anzahl; Mittel von Leistung, Auslastung und Takt;
    Spitze von Leistung, Temperatur und Speicher; wie viele Proben Leistungsgrenze, Strombremse oder Hitze meldeten.
    Ohne Proben ist anzahl 0, Mittel und Spitzen sind None."""
    teil = [p for t, p in proben if von <= t <= bis]

    def werte(name):
        return [p[name] for p in teil if p[name] is not None]

    def mittel(name):
        w = werte(name)
        return round(sum(w) / len(w), 1) if w else None

    def spitze(name):
        w = werte(name)
        return max(w) if w else None

    return {"anzahl": len(teil), "leistung_mittel": mittel("leistung"), "leistung_spitze": spitze("leistung"),
            "temperatur_spitze": spitze("temperatur"), "auslastung_mittel": mittel("auslastung"),
            "takt_mittel": mittel("takt"), "speicher_spitze": spitze("speicher"),
            "leistungsgrenze": sum(1 for p in teil if p["leistungsgrenze"]),
            "strombremse": sum(1 for p in teil if p["strombremse"]), "hitze": sum(1 for p in teil if p["hitze"])}


class Karte:
    """Liest nvidia-smi im Hintergrund, eine Probe je Sekunde: proben ist eine Liste von (Zeit, dict) mit der Zeit aus
    time.monotonic(). Startet nvidia-smi nicht, steht der Grund in fehlt, und proben bleibt leer. Der Austritt
    beendet nvidia-smi."""

    def __init__(self):
        self.proben = []
        self.fehlt = None
        self._prozess = None
        self._faden = None

    def __enter__(self):
        try:
            self._prozess = subprocess.Popen(befehl() + ["-l", "1"], stdout=subprocess.PIPE,
                                             stderr=subprocess.DEVNULL, text=True, encoding="utf-8",
                                             errors="replace")
        except OSError as fehler:
            self.fehlt = f"nvidia-smi nicht startbar: {fehler}"
            return self
        self._faden = threading.Thread(target=self._lesen, daemon=True)
        self._faden.start()
        return self

    def _lesen(self):
        for zeile in self._prozess.stdout:
            probe = lies_zeile(zeile)
            if probe is not None:
                self.proben.append((time.monotonic(), probe))

    def __exit__(self, *_):
        if self._prozess is not None:
            self._prozess.terminate()
            try:
                self._prozess.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self._prozess.kill()
        if self._faden is not None:
            self._faden.join(timeout=10)
        return False


AUSLAGERN = ("$m = Get-CimInstance Win32_PerfFormattedData_GPUPerformanceCounters_GPUProcessMemory | "
             "Sort-Object DedicatedUsage -Descending | Select-Object -First 1; "
             "$id = [int]($m.Name -replace '^pid_([0-9]+)_.*$', '$1'); "
             "'{0};{1};{2};{3}' -f $id, $m.DedicatedUsage, $m.SharedUsage, "
             "[int64](Get-Process -Id $id).TotalProcessorTime.TotalMilliseconds")


def auslagern():
    """Der Prozess mit dem meisten dedizierten Grafikspeicher, also das geladene Modell (nur Windows, über WMI): dict
    mit pid, dediziert und geteilt in Byte und cpu_ms, der Rechenzeit seit seinem Start; sonst None."""
    if not WINDOWS:
        return None
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", AUSLAGERN],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
    except (OSError, subprocess.SubprocessError):
        return None
    teile = r.stdout.strip().split(";")
    if len(teile) != 4 or not all(t.isdigit() for t in teile):
        return None
    pid, dediziert, geteilt, cpu_ms = (int(t) for t in teile)
    return {"pid": pid, "dediziert": dediziert, "geteilt": geteilt, "cpu_ms": cpu_ms}
