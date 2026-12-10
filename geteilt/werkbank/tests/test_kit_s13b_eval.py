"""Skizze H, Welle S13b (BL-411): Kein Befehl aus einer Zeichenkette — auch nicht gequotet über eval oder bash -c.

DER ANLASS (2026-12-10)
    Im vierten Plan in Bash in `Feld J` (Kaskade 1, lokal) legte Stufe 2 eine Variable an, deren Vorgabe der ganze
    Aufruf war, apt list --upgradable, und rief sie mit eval "$APT_UPGRADABLE_CMD". Das ist der Befehl in einer
    Zeichenkette, den Welle S10a abweisen sollte, nur gequotet; ihre Prüfung sah nur eine ungequotete Variable als
    Befehl. Stufe 3 legte dazu APT für apt an, eine zweite Variable für dasselbe Programm. Der Owner, wörtlich: „Kit
    verbessern (S13), heute neu planen (Recommended)“.

WAS HIER GEPRUEFT WIRD
    (1) bashteile.befehle_aus_ketten findet eval an der Stelle eines Befehls und bash -c oder sh -c mit einer Variable
        als Befehl; nicht in einem Kommentar, im Rumpf eines Heredocs, als Wort in einem Text oder mit festem Text.
    (2) plan weist so eine Vorlage ab, mit der Regel aus S10a; die Karte „Umgebung und Attrappen“ nennt es.
"""
import shutil

import pytest

import bashteile
import planer
import wege
import wissen

MIT_BASH = pytest.mark.skipif(shutil.which("bash") is None, reason="bash fehlt")
BASH = wege.SPRACHEN["bash"]
Z = "`" * 3

# der Fall aus `Feld J`, Stufe 2
FELD = ('APT_UPGRADABLE_CMD="${WERKZEUG_APT_UPGRADABLE_CMD:-apt list --upgradable}"\n\n'
        '# Zählt die Zeilen mit „upgradable" in der apt-Ausgabe; bei Fehlschlag 0.\npending_updates() {\n'
        '    local ausgabe\n    ausgabe="$(LC_ALL=C eval "$APT_UPGRADABLE_CMD" 2>/dev/null)" || ausgabe=""\n'
        "    awk '/upgradable/ { n++ } END { print n + 0 }' <<<\"$ausgabe\"\n}\n")


# --- (1) bashteile.befehle_aus_ketten -------------------------------------------------------------------------------

def test_eval_und_bash_c_mit_variable_sind_befehle_aus_ketten():
    assert bashteile.befehle_aus_ketten(FELD) == ["Zeile 6: eval"]
    code = ('f() {\n    eval "$CMD"\n    x="$(bash -c "$CMD")"\n    true && sh -c "${CMD}" 2>/dev/null\n'
            '    if eval "$PRUEFUNG"; then\n        :\n    fi\n    bash -c $CMD\n}\n')
    assert bashteile.befehle_aus_ketten(code) == ["Zeile 2: eval", "Zeile 3: bash -c", "Zeile 4: sh -c",
                                                  "Zeile 5: eval", "Zeile 8: bash -c"]


def test_kommentar_heredoc_text_und_fester_text_sind_keine():
    code = ("# eval \"$CMD\" wäre falsch\nf() {\n    echo \"eval und bash -c sind hier Text\"\n    cat <<EOF\n"
            'eval "$CMD"\nEOF\n    bash -c \'source "$1" && g\' _ "$SKRIPT"\n    medieval_eval=1\n'
            '    "$APT" list --upgradable 2>/dev/null\n}\n')
    assert bashteile.befehle_aus_ketten(code) == []
    assert bashteile.befehle_in_variablen(FELD) == [], "Gequotet: Das sah S10a nicht."


# --- (2) plan weist es ab -------------------------------------------------------------------------------------------

@MIT_BASH
def test_plan_weist_eine_vorlage_mit_eval_ab():
    vorlage = f"**Umsetzung:** die Updates.\n\n{Z}bash\n{FELD}{Z}\n"
    with pytest.raises(planer.NichtInForm) as fehler:
        planer.vorlage_lesen(vorlage, False, BASH)
    assert str(fehler.value) == (
        "Zeile 6 des Codes: eval führt eine Zeichenkette als Befehl aus; in der Variable steht nur das Programm, wie in "
        "den Regeln oben, und der Aufruf trägt Argumente und Umleitungen: \"$APT\" list --upgradable 2>/dev/null")
    gut = FELD.replace("APT_UPGRADABLE_CMD=\"${WERKZEUG_APT_UPGRADABLE_CMD:-apt list --upgradable}\"",
                       'APT="${WERKZEUG_APT:-apt}"').replace('eval "$APT_UPGRADABLE_CMD"', '"$APT" list --upgradable')
    assert planer.vorlage_lesen(f"**Umsetzung:** die Updates.\n\n{Z}bash\n{gut}{Z}\n", False, BASH)


def test_die_karte_sagt_es():
    umgebung = wissen.lesen("bash", next(k for k in wissen.index("bash") if k.datei == "umgebung.md"))
    assert ('`APT_CMD="${WERKZEUG_APT_CMD:-apt list --upgradable}"` mit `eval "$APT_CMD"` oder `bash -c "$APT_CMD"`: '
            "wieder ein Befehl in einer Zeichenkette. `plan` weist auch das ab.") in " ".join(umgebung.split())
