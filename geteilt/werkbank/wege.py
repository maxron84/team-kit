"""werkbank.toml: der Stack des Projekts — und kein Weg.

In `Feld H` trug werkbank.toml auch die Wege je Rolle (Tabelle [wege]). Im Kit
gibt den Weg nur das Kit: die Konfiguration (`TEAM_WEG_<ROLLE>`) oder ein
Zuruf, an die Werkbank weitergereicht als `--entfernt` bzw. als Schalter
`WERKBANK_OPENROUTER` (Skizze H, Welle S3; Entscheid des Owners vor S5:
„werkbank.toml ohne [wege]“). Steht die Tabelle noch in einer Datei, gilt sie
nicht — `alte_wege` sagt das, statt sie still zu uebergehen.
"""
import tomllib
from pathlib import Path

DATEI = "werkbank.toml"


class WegFalsch(Exception):
    """werkbank.toml passt nicht (Exit 3)."""


def _lies(wurzel):
    """Die Tabellen der Datei, {} ohne Datei; WegFalsch, wenn sie sich nicht lesen laesst."""
    p = Path(wurzel) / DATEI
    if not p.exists():
        return {}
    try:
        return tomllib.loads(p.read_text(encoding="utf-8-sig"))
    except (tomllib.TOMLDecodeError, UnicodeDecodeError, OSError) as e:
        raise WegFalsch(f"{DATEI} nicht lesbar: {e}")


def stack(wurzel):
    """Stack aus werkbank.toml, Tabelle [techstack], Schlüssel stack: ohne Datei, Tabelle oder Schlüssel
    python; dart oder flutter der Wert; jeder andere Wert WegFalsch."""
    tabelle = _lies(wurzel).get("techstack")
    if not isinstance(tabelle, dict):
        return "python"
    wert = tabelle.get("stack")
    if wert is None:
        return "python"
    if wert in ("dart", "flutter"):
        return wert
    raise WegFalsch(f"{DATEI}: stack = {wert}: erlaubt sind python, dart, flutter")


def alte_wege(wurzel):
    """Ein Satz, wenn werkbank.toml noch eine Tabelle [wege] traegt, sonst None. Eine unlesbare Datei
    meldet stack(), nicht diese Pruefung."""
    try:
        daten = _lies(wurzel)
    except WegFalsch:
        return None
    if "wege" not in daten:
        return None
    return (f"{DATEI}: Die Tabelle [wege] gilt im Kit nicht — den Weg gibt das Kit "
            f"(TEAM_WEG_<ROLLE> in team.config oder ein Zuruf); die Tabelle kann weg.")
