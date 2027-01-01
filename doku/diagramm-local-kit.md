# So arbeitet das local kit

Du sprichst nur mit dem Berater in Cline. Er schreibt den Auftrag und startet nach deiner Freigabe alles Weitere. Ein
Durchgang heißt Kaskade. **Gelb bist du, blau arbeitet das Kit.**

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 330}}}%%
flowchart TD
    DU(["Du sagst, was du willst"])
    BERATER["<b>Berater</b> (Cline in VSCodium)<br/>fragt nach und schreibt den Auftrag"]
    FREI{"Du: Auftrag gut?"}
    ARCH["<b>Architekt</b> schreibt den Plan<br/>und je Stufe einen Test, der noch rot ist"]
    BAUEN{"Du: Bauen?"}

    subgraph SEQUENZ[" "]
        START["sequenz.sh startet, ab hier läuft es allein"]
        RALPH["<b>Ralph</b> baut Stufe für Stufe,<br/>bis jeder Test grün ist"]
        ANGRIFF["<b>Harry und Marv</b> suchen Fehler<br/>und belegen jeden mit einem Test"]
        BUCH[/"Beutebuch: die Liste der Funde"/]
        FRANK["<b>Frank</b> behebt die Funde"]
        AXEL["<b>Axel</b> ermittelt,<br/>woran Frank scheiterte"]
        FRAGEN["<b>Architekt</b> prüft alles noch einmal<br/>und stellt die Fragen zum Abschluss"]
        START --> RALPH --> ANGRIFF --> BUCH --> FRANK
        FRANK -- "gescheitert" --> AXEL -- "Ursache" --> FRANK
        FRANK -- "fertig" --> FRAGEN
    end

    ABSCHLUSS["<b>Berater</b> beantwortet die Fragen,<br/>bucht die Kosten, schreibt das Diagramm"]
    HAND{"Du: Ausprobiert, passt es?"}
    FIX["<b>Frank-Fix</b>: Frank behebt es gleich,<br/>ohne neue Kaskade"]
    WEITER(["Nächster Wunsch: wieder von oben"])

    DU --> BERATER --> FREI
    FREI -- "etwas anders" --> BERATER
    FREI -- "ja" --> ARCH --> BAUEN
    BAUEN -- "ja" --> START
    FRAGEN --> ABSCHLUSS --> HAND
    HAND -- "ein Fehler" --> FIX --> HAND
    HAND -- "passt" --> WEITER

    classDef mensch fill:#ffe8a3,stroke:#b8860b,color:#222
    classDef rolle fill:#dbeafe,stroke:#3b6fb5,color:#222
    classDef datei fill:#eeeeee,stroke:#777,color:#222
    class DU,FREI,BAUEN,HAND,WEITER mensch
    class BERATER,ARCH,RALPH,ANGRIFF,FRANK,AXEL,FRAGEN,ABSCHLUSS,FIX rolle
    class BUCH,START datei
    style SEQUENZ fill:none,stroke:#3b6fb5,stroke-dasharray:6 4
```

In jedem blauen Kasten rechnet dasselbe Modell, in LM Studio auf deiner Grafikkarte. Die Werkbank (`team/werkbank/`)
gibt ihm eine kleine Aufgabe nach der anderen und prüft jede Antwort; in dein Projekt kommt nur, was die Tests besteht.
Nur Entwürfe für eine Website zeichnet vorher ein anderes, in ComfyUI auf derselben Karte.

## Was zwischen Kit und Modell hin und her geht

Nur der Berater in Cline benutzt Werkzeuge. Beim Planen, Bauen, Angreifen und Beheben schickt das Kit dem Modell alles
Nötige in einer Nachricht und bekommt nur Text zurück; einsetzen, testen und committen macht das Kit. **Rot ist jeder
Austausch mit dem Modell, blau alles andere; gestrichelt sind Antworten.**

![Ablauf einer Kaskade in vier Spalten: du, Cline, Kit, lokales Modell](wechselwirkung-local-kit.svg)

Der Berater läuft mit dem großen Fenster (72K). Alles andere geht an die schnellere Turbo-Fassung (44K), solange es
hineinpasst. Statt LM Studio geht auch vLLM.

## Wer ist wer

Alle Befehle der Werkbank beginnen mit `python3 team/werkbank/werkbank.py`.

| Wer | Was er tut | Der Befehl dahinter |
|---|---|---|
| Berater | spricht mit dir und startet die Läufe | `consultant` im Terminal starten, dann in Cline schreiben |
| Architekt | plant, prüft den Plan, schließt ab | `./architekt.sh plan`, `./architekt.sh aushaertung`, `./architekt.sh abschluss` |
| Ralph | baut den Plan | `bau` |
| Harry und Marv | suchen Fehler, ändern nichts | `harry`, `marv` |
| Frank | behebt, was im Beutebuch steht oder du gemeldet hast | `frank`, ohne Kaskade `frankfix` |
| Axel | ermittelt, woran Frank scheiterte | `axel` |
| Spezialist | zeichnet Entwürfe für eine Website, bevor der Auftrag steht | `spezialist` |

Selbst brauchst du davon nur `consultant`. Den Rest starten der Berater und die Sequenz.

## Wo du nachsiehst

| Du willst wissen | Dann |
|---|---|
| wo die Kaskade steht | `python3 team/werkbank/werkbank.py stand` |
| wie dein Programm aufgebaut ist | `plans/diagramm.md` öffnen |
| was du ausprobieren sollst | `notizen/leitfaden.md` öffnen, oder `python3 team/werkbank/werkbank.py leitfaden` |
| was der Strom gekostet hat | `python3 team/werkbank/werkbank.py strom` |
