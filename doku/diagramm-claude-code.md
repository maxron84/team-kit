# So arbeitet das Kit mit Claude Code

Du sagst, was du willst. Der Architekt plant es mit dir, danach baut und prüft das Team allein. Ein solcher Durchgang
heißt Kaskade. **Gelb bist du, blau arbeitet das Team.**

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 330}}}%%
flowchart TD
    DU(["Du sagst, was du willst"])
    ARCH["<b>Architekt</b> (Claude Code im Gespräch)<br/>fragt nach und schreibt den Plan"]
    JA{"Du: Plan gut?"}

    subgraph ALLEIN[" "]
        START["./vollautomatik.sh startet, ab hier läuft es allein"]
        RALPH["<b>Ralph</b> baut Stufe für Stufe,<br/>je Stufe ein Commit"]
        ANGRIFF["<b>Harry und Marv</b> suchen Fehler<br/>und ändern nichts"]
        BUCH[/"Beutebuch: die Liste der Funde"/]
        FRANK["<b>Frank</b> behebt die Funde"]
        AXEL["<b>Axel</b> ermittelt,<br/>woran Frank scheiterte"]
        START --> RALPH --> ANGRIFF --> BUCH --> FRANK
        FRANK -- "gescheitert" --> AXEL -- "Ursache" --> FRANK
    end

    FERTIG["<b>Architekt</b> schließt mit dir ab:<br/>Protokoll geschrieben, Kosten gebucht"]
    WEITER(["Nächster Wunsch: wieder von oben"])

    DU --> ARCH --> JA
    JA -- "etwas anders" --> ARCH
    JA -- "ja" --> START
    FRANK -- "fertig" --> FERTIG --> WEITER

    classDef mensch fill:#ffe8a3,stroke:#b8860b,color:#222
    classDef rolle fill:#dbeafe,stroke:#3b6fb5,color:#222
    classDef datei fill:#eeeeee,stroke:#777,color:#222
    class DU,JA,WEITER mensch
    class ARCH,RALPH,ANGRIFF,FRANK,AXEL,FERTIG rolle
    class BUCH,START datei
    style ALLEIN fill:none,stroke:#3b6fb5,stroke-dasharray:6 4
```

## Was zwischen Kit und Modell hin und her geht

Das Kit gibt Rolle, Aufgabe und Rechte vor. Das Modell liest, ändert, testet und committet über Claude Code selbst, und
das Kit prüft danach. **Rot ist jeder Austausch mit dem Modell, blau alles andere; gestrichelt sind Antworten.**

![Ablauf einer Kaskade in vier Spalten: du, Kit, Claude Code, Claude-Modell](wechselwirkung-claude-code.svg)

Die Modelle im Bild sind die Vorgaben des Kits. Scheitert ein Aufruf über das Abo, etwa am Limit, versucht das Kit es
einmal über die API, falls ein Schlüssel hinterlegt ist. Hilft das nicht, wartet es auf das Ende des Limits oder hält an;
der Stand bleibt erhalten.

## Wer ist wer

| Rolle | Was sie tut | Einzeln starten |
|---|---|---|
| Architekt | plant mit dir und schließt die Kaskade ab | Claude Code öffnen und schreiben: „Du bist unser Architekt, lies team/prompts/rolle-architekt.md.“ |
| Ralph | baut den Plan | `./ralph.sh` |
| Harry und Marv | suchen Fehler, ändern nichts | `./harry.sh`, `./marv.sh` |
| Frank | behebt, was im Beutebuch steht | `./frank.sh` |
| Axel | ermittelt die Ursache; seine Akten liegen in `plans/ermittlungsakten/` | `./axel.sh` |

Die Rollen rufen Claude mit `claude -p`. Welches Modell sie nehmen, sagen `TEAM_MODEL_LOOP` (Vorgabe sonnet) und
`TEAM_MODEL_STRONG` (Vorgabe opus, etwa für Axel).

## Was du sonst brauchst

| Befehl | Wozu |
|---|---|
| `./vollautomatik.sh --pruefen` | sagt vorher, ob der Start gelingt, und baut nichts |
| `./team-status.sh` | zeigt, wo die Kaskade steht; mit `--budget` die Kosten |
| `./team-test.sh` | fährt die Tests |
| `./kit-melden.sh` | meldet einen Fehler des Kits |

Daneben gibt es `./halbautomatik.sh` und `./fixphase.sh`; was sie tun, sagen sie mit `--hilfe`.
