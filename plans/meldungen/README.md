# Meldungen aus dem Feld

Hier landen Meldungen fremder Nutzer als **je eine Datei** — angelegt von
`./kit-melden.sh senden` im meldenden Projekt, angekommen als Pull Request.

**Warum eine Datei je Meldung und kein Eintrag in `../backlog.md`:** Der
Backlog ist eine Datei, und jede Meldung hinge an derselben Stelle. Zwei
gleichzeitige Meldungen wären ein garantierter Merge-Konflikt, und der
`BL-n`-Nummernraum wäre ein Wettlauf zwischen Leuten, die voneinander nichts
wissen. Die Nummer vergibt der Maintainer beim Triage.

**Der Weg einer Meldung:**

0. **Eingang sichten** (`BL-355`): Ein PR liegt nicht in diesem Ordner,
   solange ihn niemand merged. Vor jeder Triage darum
   `python3 geteilt/kit-eingang.py` — es zählt die offenen PRs und Issues des
   Kit-Repos und ordnet jeden PR ein: `Meldung` (genau eine neue Datei hier,
   sonst nichts) oder `anderes`. Exit `0` nichts offen, `3` es liegt etwas an,
   `2` **nicht geprüft** (kein Netz) — das ist keine Entwarnung. Es liest nur;
   kommentieren, mergen und schließen bleibt auf GitHub beim Menschen. Der
   Stand-Absatz der Triage nennt das Ergebnis.
1. Sie kommt als PR an und wird hier abgelegt — wörtlich, wie gemeldet.
2. Beim Triage bekommt sie eine `BL-n` und eine Zeile in
   [`../backlog.md`](../backlog.md), die auf sie zeigt.
3. Ist sie abgetragen, steht das im [CHANGELOG](../../CHANGELOG.md) und im
   [Archiv](../backlog-archiv.md). Die Datei hier bleibt als Beleg liegen.

Eine Meldung wird **nicht** umgeschrieben. Was der Melder gesehen hat, ist der
Wert; die Einordnung passiert im Backlog, nicht in seinem Text.

---

## Der Owner meldet anders — ohne Pull Request

Der oben beschriebene Weg gilt fuer **fremde** Nutzer. Der Owner betreibt
selbst Feldprojekte, und fuer ihn ist ein Pull Request gegen das **eigene**
Repo Leerlauf: Er wuerde seine eigene Meldung reviewen und mergen. Entscheid
des Owners, 2026-08-26:

> Pull Requests sollen nur von **fremden** Kit-Nutzern kommen. Vom Owner
> reichen **normale Backlog-Eintraege**.

**Konkret fuer ein Feldprojekt des Owners:**

1. Meldung wie gewohnt anlegen (`neu`) und redaktionell pruefen (`pruefen`) —
   die Datei bleibt der Beleg, woertlich wie gesehen.
2. Sie **direkt hier** ablegen und im Aufwasch eine `BL-n`-Zeile in
   [`../backlog.md`](../backlog.md) schreiben, die auf sie zeigt. Der
   Triage-Schritt entfaellt, weil Melder und Maintainer dieselbe Person sind.
3. **Kein `senden`, kein Zweig, kein PR, kein Issue.**

**Seit 2026-08-26 ist das ein Verb und keine Handarbeit mehr** (`BL-168`):

```
kit-melden ablegen <datei>
```

kopiert die Meldung hierher und committet sie im Kit — **ohne Push** und
**ohne `BL-`Nummer**. Es braucht kein `gh`, sondern nur ein Kit, das laut
`TEAM_KIT_PFAD` daneben liegt; genau das ist die Lage des Owners. Die
Redaktionspruefung laeuft dabei als **Vorbedingung**, nicht als Empfehlung —
was hier landet, ist gleich oeffentlich. Committet wird **pfadgenau**, damit
der Kit-Arbeitsbaum nichts Fremdes mitnimmt.

**Warum committen ja und pushen nein:** Owner zu sein loest die Frage der
**Zustaendigkeit**, nicht die der **Veroeffentlichung**. Dieses Repo ist
oeffentlich, und die Meldung entsteht beim Lesen einer privaten Codebasis.

**Warum es das Verb ueberhaupt brauchte:** Vorher gab es ein Werkzeug fuer den
Weg, den niemand geht (Pull Request ueber `gh`), und keins fuer den, den alle
gehen. Im Feld sind daraufhin **acht** Funde von Hand ins lokale Kit getippt
worden — am Werkzeug vorbei und damit auch an seiner Redaktionspruefung, der
einzigen Stelle, an der ein Projektname vor der Veroeffentlichung auffaellt.

**`senden` sagt es jetzt selbst:** Erkennt es am GitHub-Konto, dass du das Repo
besitzt, bricht es ab und nennt diesen Weg — statt sehenden Auges einen PR
gegen das eigene Repo anzulegen.

**Warum das eine Regel braucht und nicht dem Augenmass ueberlassen bleibt:**
Ohne sie erzeugt jedes Owner-Feldprojekt PRs und Zweige am eigenen Repo. Das
Ergebnis waere eine Vorgangs-Historie, die keine Vorgaenge abbildet — der Owner
nennt es *„Data Pollution"*. Die Nummernvergabe uebernimmt dabei der Owner
selbst und **prueft sie gegen das Archiv**, nicht nur gegen
[`../backlog.md`](../backlog.md); nach einer Rotation liegen belegte Nummern
sonst ausserhalb der Sichtweite (siehe `BL-188`).
