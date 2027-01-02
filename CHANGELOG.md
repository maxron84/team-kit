# Changelog — T.E.A.M.-Starterkit

Format nach [Keep a Changelog](https://keepachangelog.com/de/1.1.0/).

> **Feldbelege tragen Kürzel statt Namen** (`Feld A`…`Feld J`).
> Wofür sie stehen, sagt die Profiltabelle im
> [README](README.md#herkunft): Für den Beleg zählt die Lage eines
> Projekts — Plattform, Bahn, Greenfield oder Bestand —, nicht sein Name.

## [Unreleased]

### Added

- **„Die 2, nur dunkel“ geht jetzt** (`BL-823`; Skizze H, Welle S135): Gefällt dir ein Entwurf fast, sagst du, was anders
  werden soll, und das local kit zeichnet dieselbe Seite noch einmal, mit der Änderung, und stellt die alte daneben. Das
  geht auch mit einem Entwurf aus einer früheren Runde. Bisher gab es nur ganz neue, und was „dunkel“ aus deinem machte,
  sahst du erst auf der fertigen Seite.
- **Entwürfe fürs Handy** (`BL-823`; Skizze H, Welle S135): Ist deine Seite zuerst fürs Handy gedacht, zeichnet das Kit sie
  so, wie sie dort aussieht, hoch und schmal. Auch einen Entwurf für den PC überträgt es dorthin, und umgekehrt.
- **So viele Entwürfe, wie du willst, und in der nächsten Runde andere** (`BL-823`; Skizze H, Welle S135): bis zu sechs auf
  einmal. Gefiel dir keiner, kamen bisher dieselben drei Richtungen noch einmal; jetzt sind es drei neue.
- **Was wegfällt, löscht das local kit selbst** (`BL-813`, `BL-820`; Skizze H, Welle S134): Bisher konnte ein Plan
  Dateien nur anlegen und ändern. Sollte eine ganz weg, schrieb das Modell einen Kommentar hinein, und jeder alte Test
  dazu blieb. Jetzt bekommt der Plan am Ende eine Stufe, die das Kit ohne Modell baut: Sie löscht die Dateien und die
  alten Tests, die nur sie prüften. Braucht noch jemand eine davon, bleibt sie liegen, und der Plan sagt es. Auch ein
  alter Testfall zu einem Knopf, den es nirgends mehr gibt, darf entfallen; der Plan nennt jeden.
- **Vor einer neuen Website zeigt dir das local kit drei Entwürfe** (`BL-801`; Skizze H, Welle S132): Der Berater holt
  dafür einen Spezialisten dazu, ein Modell, das Seiten zeichnen kann. Nach rund drei Minuten siehst du die Bilder im
  Browser und nennst ihm eine Nummer, auch mit einem Wunsch dazu, etwa „die 3, aber das Blau ruhiger“. Das Hausmodell
  schreibt auf, wie der Entwurf aussieht, und die Kaskade baut danach. Alles läuft auf deinem Rechner, mit ComfyUI in
  einem eigenen Ordner, `~/ComfyUI`. Dort kannst du auch selbst zeichnen, mit `werkbank.py spezialist comfyui`, und
  eigene Modelle dazulegen. Es braucht Linux, eine Grafikkarte von NVIDIA mit 16 GB, 32 GB Arbeitsspeicher und rund
  27 GB Platz; `werkbank.py spezialist einrichten` lädt alles auf dein Ja. Ohne so eine Karte schlägt der Berater zwei
  Richtungen in Worten vor.
- **Das local kit weiß, was der Browser schon mitbringt** (`BL-802`; Skizze H, Welle S131): Fünfzehn kurze Karten nach
  MDN, der Referenz für das Web, in eigenen Worten. Sie zeigen Menüs und Dialoge, Formulare, die Anordnung am Handy und
  am PC, hell und dunkel, Bewegung, Ansichten, Bausteine, Daten, Dateien, Bilder, Spielschleife, Zeichenfläche,
  Steuerung, Ton und die Bedienung mit der Tastatur. Der Browser ist damit Framework und Engine, ganz ohne Pakete.
  `plan` gibt jeder Stufe, die davon handelt, die passende Karte mit; was in keiner steht, liest der Berater auf MDN
  selbst nach. Jedes Beispiel läuft in den Tests in einem echten Firefox, so breit wie ein Handy und wie ein PC.
  `werkbank.py wissen web` zeigt sie dir.
- **Das Kit sieht, wenn deine Seite am PC viel zu weit unten beginnt** (`BL-803`; Skizze H, Welle S131): Bleibt unter
  der Leiste viel mehr leer als auf dem Handy und als zwischen zwei Abschnitten, meldet es das schon beim Planen und
  behebt es. Bisher fiel so eine Lücke erst dir beim Ausprobieren auf.
- **Das local kit hat Karten für die deutsche Sprache** (`BL-468`; Skizze H, Welle S130), denn nicht jedes lokale
  Modell ist darin gut. Sieben kurze Karten sagen ihm, wie Texte für Menschen aussehen: im Programm, auf einer Website
  und in den Antworten an dich, dazu Zahlen und Datum, Rechtschreibung, Grammatik und Stil. Der Berater liest sie, bevor
  er Texte in einen Auftrag schreibt, und `plan` gibt jeder Stufe, in der jemand etwas liest, die passende mit. Was im
  Auftrag wörtlich steht, bleibt, wie es ist. `werkbank.py wissen deutsch` zeigt sie dir.
- **Zwei neue Bilder zeigen, was zwischen Kit und Modell hin und her geht** (`BL-797`), vom Wunsch bis zum Abschluss, eins
  je Weg. Sie stehen in `doku/diagramm-claude-code.md` und `doku/diagramm-local-kit.md`, unter dem Bild der Rollen.
- **Das Kit sieht sich deine Seite im echten Browser an, bevor du es tust** (`BL-777`; Skizze H, Welle S122): Es öffnet
  sie in Firefox, ohne Fenster, so breit wie ein Handy, ein Tablet und ein PC, hell und dunkel, und drückt ihre Knöpfe.
  Fehlt am PC das Menü, verdeckt die Leiste das halbe Handy, ist eine Schrift nicht zu lesen oder endet ein Klick im Menü
  unter der Leiste, wird es behoben: schon beim Planen, nach dem Bau und nach jedem Frank-Fix. Das dauert wenige
  Sekunden, ohne Modell, ohne Netz und ohne die Grafikkarte. Ohne Firefox läuft alles wie bisher, und das Kit sagt, dass
  niemand hinsah.
- **Ein altes Projekt kommt mit ins neue, zum Nachlesen** (`BL-763`; Skizze H, Welle S120): Soll etwas Altes neu werden,
  sag dem Berater, in welchem Ordner es liegt. `werkbank.py legacy holen` zeigt, was mitkäme, und legt es auf dein Ja
  unter `legacy/` ab: das Programm oder die Website, dazu Backlog, Pläne und Doku. War es schon mit dem Team gebaut,
  bleiben dessen Skripte, Rollen und Tests draußen. Der Berater liest es in Stücken, im Backlog das Offene zuerst. Alles
  läuft auf deiner Maschine, ohne Modell und ohne Netz.
- **Neue Regel für den Berater: Namen, Kunden, Referenzen und Zahlen erfindet er nicht** (`BL-764`; Skizze H, Welle
  S120). Was über dich im Programm oder auf der Seite steht, kommt von dir oder aus dem alten Projekt. Fehlt etwas,
  fragt er.
- **Zum Ausprobieren bekommst du einen Leitfaden, immer am selben Ort** (`BL-754`; Skizze H, Welle S118):
  `notizen/leitfaden.md` sagt dir nach jeder Kaskade Schritt für Schritt, was du tippst, in einem Kasten zum Kopieren,
  und was du dann siehst. Er geht von selbst in deinem Editor auf, in der Nachricht des Beraters steht sein Name zum
  Anklicken, und `werkbank.py leitfaden` holt ihn jederzeit wieder. Bisher standen die Schritte in einer langen
  Nachricht im Chat.
- **Das Kit spielt die Handabnahme vorher selbst durch** (`BL-752`; Skizze H, Welle S117), in Projekten in PowerShell:
  Es startet dein Programm in einer Kopie, tippt ein, was du tippen sollst, und vergleicht, was dann dasteht. Stimmt ein
  Schritt nicht, sieht es der Berater vor dir. Deine Daten bleiben unberührt.
- **Das local kit baut Programme in PowerShell** (`BL-387`; Skizze H, Wellen S110 bis S113). Antworte beim Einrichten
  auf die Frage nach der Sprache mit `powershell`. Es plant, baut, prüft und behebt darin wie in den anderen Sprachen,
  schlägt dafür in zwölf Karten nach und findet mit einem eigenen Prüfer Fehler, die PowerShell erst mitten in der
  Arbeit meldet oder nie. So ein Programm läuft im Terminal, vor allem unter Windows.
- **Unter Windows fährt der Berater die Läufe selbst, und Cline startet ihn wieder** (`BL-387`; Skizze H, Welle S114),
  wie unter Linux. Er läuft dort in dem Terminal, in dem du ihn startest; tmux braucht es nicht. Machst du VSCodium zu
  und wieder auf, startest du ihn einmal selbst. Sein Leittext nennt nur noch Befehle, die es auch in PowerShell gibt.
- **Die Probe für PowerShell** (`BL-387`; Skizze H, Welle S109). `werkbank.py probe pwsh` gibt dem lokalen Modell
  zwölf typische Aufgaben und prüft jede. Es löste zehn, acht im ersten Versuch.
- **Programme für den Browser mit Eingabefeldern, Formularen, Tasten und Uhr** (`BL-715`; Skizze H, Welle S105):
  Bisher konnte das Kit in JavaScript nur Klicks prüfen, und schon ein Feld für eine Zahl hielt den Plan auf. Jetzt
  schreibt, wählt und tippt der Test wie du, und was die Seite im Browser speichert, prüft er auch.
- **Das Kit bedient deine Seite im Browser, bevor du es tust** (`BL-722`; Skizze H, Welle S105): Es lädt sie, drückt
  jeden Knopf und füllt jedes Formular aus, schon beim Planen und nach dem Bau noch einmal. Was beim Laden
  verschwindet, abstürzt oder nichts tut, wird behoben. Im Howto steht, was es findet und was nicht.
- **Änderst du dein Programm von Hand und ein Test wird rot, fragt dich der Berater, was gelten soll** (`BL-699`,
  `BL-724`; Skizze H, Welle S105): Bleibt es wie heute, passt das Kit den Test an; soll es wieder sein wie vorher,
  bringt Frank das Programm zurück. Bisher hielt das Kit an, und du musstest es selbst reparieren.
- **In PHP findet das Kit Abstürze schon beim Planen** (`BL-718`; Skizze H, Welle S105): Es ruft die Seiten auf und
  füllt ihre Formulare aus, bevor etwas gebaut ist. Was abstürzt, schreibt das Modell gleich neu.
- **Eine Meldung, die niemand sieht, ist ein Fund** (`BL-719`; Skizze H, Welle S105): Leitet eine Seite in PHP mit
  „Rezept gelöscht.“ weiter und die nächste zeigt es nicht, merkt es das Kit.
- **In PHP löscht niemand etwas aus Versehen** (`BL-721`; Skizze H, Welle S105): Beim Planen sieht das Kit nach, ob
  schon das Öffnen einer Adresse etwas löscht, etwa beim Neuladen der Seite. Dann baut es einen Knopf, der nur auf
  einen Klick hin löscht.
- In Bash weist `plan` Code ab, in dem ein fremdes Programm zwischen die Zeilen deines Skripts schreibt, etwa `pgrep`
  seine Nummern (`BL-714`; Skizze H, Welle S105). Harry und Marv achten auch darauf.
- **Zwei Bilder zeigen auf einer Seite, wie das Kit arbeitet** (`BL-559`; Skizze H, Welle S103), eins je Weg:
  `doku/diagramm-local-kit.md` und `doku/diagramm-claude-code.md`.
- `werkbank.py <Befehl> --hilfe` zeigt nur den Abschnitt dieses Befehls (`BL-710`; Skizze H, Welle S101).
- **Das Kit sieht, wo in deiner App etwas steht und wie groß es ist** (`BL-690`; Skizze H, Welle S98). Wünschst du dir
  einen Umbau, etwa „Der Knopf unter das Feld, so breit wie das Handy“, prüft das jetzt ein Test. Bisher sahen die Tests
  nur Texte und Abläufe; ein solcher Umbau fiel darum aus, und der Berater nannte ihn sogar schon erledigt. Sieht auch
  jetzt kein Test, was sich ändert, sagt dir das Kit genau das und behauptet nicht mehr, es sei schon gebaut.
- **Was für das ganze Projekt gelten soll, wissen jetzt alle** (`BL-689`; Skizze H, Welle S98). Sagst du dem Berater
  „Die Schrift muss ab jetzt immer groß sein“, lesen es auch der Architekt, Harry, Marv und Frank, in jeder Kaskade.
  Bisher hing es daran, dass der Berater es in jeden Auftrag schrieb.
- **Deine App fürs Handy sieht im Browser aus wie auf dem Handy** (`BL-692`; Skizze H, Welle S98). `werkbank.py app`
  zeigt sie in der Mitte des Fensters, so schmal wie ein Handy; mit `--breit` wie bisher über das ganze Fenster. In der
  Handabnahme steht jetzt auch, dass es ein virtuelles Handy gibt und wie du es einrichtest.
- **Du siehst, was dein Rechner an Strom kostet, nicht nur die Grafikkarte** (`BL-695`; Skizze H, Welle S97).
  `python3 team/werkbank/werkbank.py strom` zählt jetzt auch den Prozessor, das Mainboard und den Verlust im Netzteil,
  und zwar die ganze Zeit, in der das Kit arbeitet, auch während der Tests. Darunter steht, was gemessen und was
  gerechnet ist. Hast du ein Messgerät für die Steckdose, stimmt die Zahl für genau deinen Rechner: „Mein Messgerät
  zeigt 85 Watt.“
- **Das Kit sagt dir, welches Modell gerade läuft und wie groß sein Fenster ist, und nutzt es aus** (`BL-696`;
  Skizze H, Welle S96). Du siehst es am Anfang jedes Laufs, in `stand` und mit `werkbank.py einstellen`. Hast du in LM
  Studio ein anderes Modell geladen, übernimmt es `werkbank.py einstellen --laufendes`; mit
  `werkbank.py einstellen modell=NAME` findet das Kit selbst das größte Fenster, das auf deine Karte passt.
- **Sag dem Berater einfach, was ab jetzt gelten soll** (`BL-686`; Skizze H, Welle S95). Willst du mitten im Projekt
  umstellen, etwa „Ändere die Specs: Mobile First statt Web.“ oder „Die Schrift muss ab jetzt immer groß sein“, trägt er
  es in `AGENTS.md` ein, sichert es und sagt dir in einem Satz, was jetzt dort steht, auch wenn du es an ein „Weiter.“
  hängst. Bisher behielt er es oft nur im laufenden Gespräch, und in der nächsten Aufgabe in Cline war es vergessen.
  Danach fragt er, ob die nächste Kaskade das schon Gebaute anpasst. Im Howto steht dazu ein Kapitel mit Beispielen.
- **Dein Berater sieht selbst nach, was auf dem Handy los ist** (`BL-682`; Skizze H, Welle S94). Bisher musstest du ihm
  beschreiben, was die App dort zeigt, und einen Fehler sah nur das Terminal, aus dem sie gestartet war. Jetzt liest
  `python3 team/werkbank/werkbank.py handy` in ein paar Sekunden vom virtuellen Handy oder von deinem eigenen am Kabel,
  was die App gerade zeigt, als Text und als Bild, und welche Fehler sie gemeldet hat, je mit der Stelle im Code; auch
  nach einem Absturz, und auch wenn du sie über ihr Symbol geöffnet hattest. Es sieht nur hin, tippt nichts an und liest
  nie etwas von einer anderen App. Ist der Code neuer als die App auf dem Handy, sagt es das dazu. Den Tipp von Google,
  `android init` auszuführen, brauchst du nicht: Das legte in jedes KI-Programm auf deinem Rechner eine Anleitung.
- **Das Kit bedient deine App in Flutter selbst, bevor du es tust** (`BL-656`, `BL-657`, `BL-664`; Skizze H, Welle S93).
  In drei von vier Apps, die das lokale Modell in den Proben baute, steckte derselbe Fehler, und keine Prüfrolle
  meldete ihn. Jetzt drückt das Kit nach dem Bau jeden Knopf, setzt jeden Haken, wischt, geht zurück, startet neu und
  tippt in jedes Feld Übliches und Extremes, auf unsichtbaren Handys, ohne Modell, in 10 bis 50 Sekunden: auch bevor
  die App ihre Daten geladen hat, mit Daten, die sie nicht lesen kann, auf einem kleinen und auf einem quer gehaltenen
  Handy. Was vor der Kaskade gespeichert war, muss danach noch zu sehen sein. Je Ursache entsteht ein Fund mit einem
  Test, den das Kit selbst schreibt, und Frank behebt ihn; nach jedem Frank-Fix läuft die Probe noch einmal. Von Hand:
  `python3 team/werkbank/werkbank.py absturzprobe`. Auch der Berater fährt sie, wenn du einen Absturz meldest; weil
  Cline seine Befehle nach 30 Sekunden beendet, kommt ihr Ergebnis dort in Stücken. Dazu kann ein Test die App jetzt im
  Laden anhalten (`app(laedt=True)`, dann `a.geladen()`); ohne das hatten Frank und Axel an einem einzigen Fund mehr
  als eine Viertelstunde verloren, mit ihm brauchte Frank 71 Sekunden.
- **Das Kit bedient die App schon im Plan** (`BL-675`, `BL-676`; Skizze H, Welle S93). `plan` setzt sie aus seinen
  Vorlagen zusammen und probiert sie aus, bevor etwas gebaut ist; was dabei auffällt, schreibt das Modell gleich neu. In
  der Probe mit dem ersten Satz des Owners stürzte die App im ersten Plan beim Laden ab, und im zweiten blieb der Knopf
  „Eintragen“ für immer gesperrt, weil niemand die Seite neu zeichnete, wenn man tippte. Beides merkt das Kit jetzt,
  das zweite auch nach dem Bau: Zeigt die Seite nicht, was sich geändert hat, ist das ein Fund mit einem Test.
- **Ein schneller Doppelklick trägt nichts mehr doppelt ein** (`BL-678`; Skizze H, Welle S93). Speichert ein Handy
  langsam, etwa im Emulator, und leert die App das Feld erst danach, stand die Aufgabe nach einem schnellen zweiten Tipp
  zweimal in der Liste. In zwei von fünf Apps der Probe war das so. Das Kit tippt jetzt selbst doppelt, auf einem
  schnellen und auf einem langsamen Handy, auch schon im Plan: Kommt nicht dasselbe heraus, ist das ein Fund mit einem
  Test. Ein eigener Test kann das auch, mit `app(langsam=True)`.
- **Eine Liste lässt sich auf ein anderes Gerät mitnehmen, und der Berater sagt gleich, was in Flutter noch nicht geht**
  (`BL-659`; Skizze H, Welle S93). Dateien, Erinnerungen bei geschlossener App, Fotos, Ton, Karten und das Internet
  brauchen ein weiteres Paket, und das baut das Kit noch nicht ein (`BL-660`). Bisher versprach der Berater es trotzdem.
  Jetzt sagt er es sofort und bietet an, was dem am nächsten kommt, etwa: die Liste mit einem Knopf kopieren und auf dem
  anderen Gerät einfügen. Dafür gibt es eine neue Karte (`werkbank.py wissen flutter weitergeben`); das Howto sagt
  dasselbe in einer Tabelle.
- **Mehrere Listen in einer App** (`BL-661`, `BL-662`, `BL-666`; Skizze H, Welle S93). Eine neue Karte zeigt, wie eine
  App zwischen mehreren Listen oder Ansichten umschaltet (`werkbank.py wissen flutter reiter`), und die Karte `dialoge`,
  wie sie nach einem Namen fragt. In der Generalprobe war genau das die dritte Kaskade der Todoliste, und an ihr
  scheiterte `plan` zuerst nach 53 Minuten.
- **Das Kit lernt Dart mit Flutter: eine App für Handy und Browser** (`BL-396`; Skizze H, Welle S92). Frage 2 des
  Installers kennt jetzt `flutter`: Das Produkt ist Dart mit Flutter, Regeln und Daten in `src/logik/`, das Speichern
  auf dem Gerät in `src/daten/`, Seiten und Bauteile in `src/oberflaeche/`, der Start in `src/main.dart`. Der
  Installer legt das Gerüst der App an (`pubspec.yaml`, `android/`, `web/`, die Schrift, `lib` als Verweis auf
  `src/`); `python3 team/werkbank/flutterprojekt.py` holt nach, was fehlt. Die Tests bleiben pytest und gehen über die
  Brücke `tests/flutterbruecke.py`: `rufe` ruft eine Funktion, `objekt` hält ein Objekt über mehrere Aufrufe fest,
  `with app() as a:` startet die ganze App ohne Handy und ohne Fenster, tippt, drückt und liest, was da steht, `zeige`
  zeigt ein einzelnes Widget. Jeder Test beginnt mit einem leeren Gerät. Plan, Bau, Testschreiber, Harry, Marv, Frank,
  Axel, Aushärtung, Diagramm und Handabnahme kennen Dart; `plan` übersetzt den Code jeder Stufe, bevor er ihn annimmt.
  Dazu elf Karten (`werkbank.py wissen flutter`), eine Mindestqualität mit zehn eigenen Regeln und `dart analyze`,
  eine Probe mit vierzehn Aufgaben (`werkbank.py probe flutter`) und im Howto zwei Abschnitte mit allen Schritten.
- **`python3 team/werkbank/werkbank.py app` startet die App, `… android` führt zum virtuellen Handy** (`BL-396`;
  Skizze H, Welle S92). `app` öffnet sie im Browser oder auf dem Handy, das läuft oder am Kabel hängt, immer unter
  derselben Adresse: Nur so findet sie im Browser wieder, was sie gespeichert hat. `android` sieht nach, was auf der
  Maschine fehlt, und nennt je Aufruf genau einen nächsten Schritt: Android Studio, seine Teile, die Lizenzen, die
  Beschleunigung, ein virtuelles Handy. Es lädt nichts, nimmt keine Lizenz an und ruft nie root. Der Teil mit Android
  ist nur mit Attrappen geprüft; auf der Maschine, auf der das Kit entsteht, gibt es kein Android Studio.
- **Das Kit sagt, was das lokale Modell an Strom kostet** (`BL-422`; Skizze H, Welle S91). Der Owner: „Außerdem
  brauche ich Hilfe bei der Kostenaufstellung des lokalen Teamkits, also die Energiekosten, wo finde ich diese? Steht
  es im Howto?“ Bis dahin stand es nirgends. Jetzt zeigt `python3 team/werkbank/werkbank.py strom` je Kaskade und für
  die Gespräche mit dem Berater Zeit, kWh und Cent, dazu die Summe und wohin der Strom ging (Planen, Bauen, Prüfen …).
  Gemessen ist die Grafikkarte, die ihre Energie selbst zählt; dazu nennt die Ausgabe, was der Rest des Rechners grob
  braucht. `strom 31,5` setzt den Preis je kWh, Vorgabe sind 35 Cent. Nach jeder Kaskade sagt der Berater ihren Preis
  in einem Satz; im Howto steht es in Abschnitt 7.
- **Vor jeder Kaskade sichert das Kit deine Daten** (`BL-641`, `BL-642`; Skizze H, Welle S91). In einem Projekt in PHP
  bleibt stehen, was du beim Ausprobieren einträgst, und seit Welle S90 ändern spätere Kaskaden auch die Tabellen
  darunter. Jetzt liegt vor der ersten Stufe jeder Kaskade eine Sicherung unter `notizen/datenbank/`. Fehlt danach
  etwas, holt sie `python3 team/werkbank/werkbank.py datenbank zurueck` zurück, ohne root, und sichert vorher, was bis
  dahin darin steht; der Berater tut es nur auf dein ja. In den anderen Sprachen sagt jetzt der Auftrag, wie die alten
  Daten aussehen und dass der neue Code sie noch liest.
- **Das Kit ruft in einem Projekt in PHP jede Seite selbst auf und findet, womit sie abstürzt** (`BL-627`, `BL-629`;
  Skizze H, Welle S90). In der Handabnahme fand der Mensch zwei Abstürze, die keine Prüfrolle gemeldet hatte: eine sehr
  große Zahl im Formular, und eine Seite, wenn die Datenbank nicht läuft. Frank behob beide in vier Minuten, aber nur
  für das gemeldete Beispiel; dieselbe Zahl mit Minus und eine zweite Seite ohne Datenbank stürzten weiter ab. Jetzt
  beginnt Harry mit der Absturzprobe, ohne Modell und in wenigen Sekunden: Das Kit öffnet jede Seite, folgt ihren
  Links, füllt jedes Formular richtig aus und schickt es dann je Feld mit extremen Werten ab, dazu jede Seite ohne
  Datenbank, alles in einer Kopie mit Datenbanken zum Wegwerfen. Je Ursache entsteht ein Fund mit einem Test, den das
  Kit selbst schreibt, und Frank behebt ihn. Nach einem Frank-Fix läuft die Probe noch einmal; was dann noch abstürzt,
  behebt Frank gleich mit, höchstens drei. Eine Seite, die ein Programm startet, eine Mail schickt oder einen Dienst
  fragt, ruft sie nie auf und nennt sie. `python3 team/werkbank/werkbank.py absturzprobe` zeigt die Liste, ohne etwas
  einzutragen. Einen gemeldeten Fehler stellt der Berater jetzt mit `python3 team/werkbank/werkbank.py seite
  /<seite>.php <feld>=<wert>` in Sekunden nach, in einer Kopie; bisher schrieb er dafür eigene Skripte, eines davon an
  der Datenbank des Menschen. Karten und Vorgaben zeigen beides gleich richtig: Ohne Datenbank sagt eine Seite, dass sie
  nicht erreichbar ist, und die Prüfung der Eingabe kennt die Grenze der Spalte.
- **Das Kit führt zur Datenbank zum Ausprobieren eines Projekts in PHP; den einen Schritt als root tippt der Mensch
  selbst** (`BL-602`, `BL-603`; Skizze H, Welle S86). Bisher tippte der Mensch dafür zwei Befehle aus dem Howto ab,
  darin ein selbst ausgedachtes Passwort an zwei Stellen. Der Owner beim Anlegen des ersten Projekts in PHP, zu genau
  diesem Schritt: „3. Sollte in Zukunft das kit den user automatisch führen“; und als die erste Fassung dafür selbst
  sudo rief: „Und root Rechte bekommt kein Programm und auch kein Agent. Das mache ich von Hand.“ Jetzt schreibt `python3 team/werkbank/werkbank.py datenbank` ohne root die
  Zugangsdaten nach `einstellungen.ini` und das SQL für root nach `einstellungen.sql` (beide nur für den Besitzer
  lesbar, nie in git) und zeigt die eine Zeile, die der Mensch selbst tippt; darin steht
  `su -c "mariadb < einstellungen.sql"`, mit `sudo`, wenn sein Benutzer in der Gruppe `sudo` ist. Dahinter prüft der
  Befehl mit PHP, ob die Datenbank steht, und löscht das SQL. Kein Code des Kits ruft `sudo` oder `su`.
  `install.sh --lokal` ruft den Befehl am Ende, wenn ein Mensch den Installer im Terminal fährt, das Update ebenso;
  ohne Terminal nennt er ihn. Handabnahme, Karte, Hilfe und Howto führen ebenso; das Howto zeigt bei Schritten als
  root auch die Form mit `su -c`. `install.ps1` nennt den Befehl nur; unter Windows richtet das Kit die Datenbank
  noch nicht ein.
- **Das Kit lernt PHP mit MariaDB: Seiten, die PHP auf dem Server baut, eine Brücke mit einer Datenbank zum
  Wegwerfen, die Teile einer Datei aus dem Tokenizer von PHP, Karten, eine eigene Mindestqualität und der Installer**
  (`BL-582`; Skizze H, Welle S84). Frage 2 des Installers kennt jetzt `php`: Das Produkt ist PHP 8.4 ohne Composer,
  die Seiten liegen in `src/`, Funktionen ohne Ausgabe in `src/logik/`, der Zugriff auf die Datenbank in
  `src/daten/`, die Datenbank ist MariaDB über PDO. Die Tests bleiben pytest und rufen den Code über die Brücke
  (`tests/phpbruecke.py`): `rufe` ruft eine Funktion, jede Warnung von PHP zählt als Fehler; `seite` lädt eine Seite
  über den eingebauten Server von PHP, auch mit Formular; `with datenbank() as db:` gibt jedem Test eine leere Datenbank
  auf einem eigenen Server von MariaDB, der nur für die Tests läuft, ohne root und ohne Netz. Die Datenbank des
  Menschen fasst kein Test an; ihre Zugangsdaten stehen in `einstellungen.ini`, die nie in git kommt. Plan, Bau,
  Testschreiber, Frank, Harry, Marv, Axel, die Aushärtung, das Diagramm und die Handabnahme (`php -S localhost:8000
  -t src`) kennen PHP; eine Seite schreibt eine Stufe als Ganzes. Die Werkbank prüft selbst zehn Regeln, etwa SQL nur
  mit `?`-Platzhaltern und keine Ausgabe ohne `htmlspecialchars`. Das Howto erklärt mit Beispielen, wie man PHP und
  MariaDB installiert und die eigene Datenbank zum Ausprobieren anlegt. Die Probe bekam drei Aufgaben mit MariaDB;
  das lokale Modell löste alle drei.
- **Was der letzte Lauf von Kaskade 6 in JavaScript zeigte, bevor das Projekt abgeschlossen wurde: was zu einer
  Vermutung entschieden ist, eine Nummer, die zwei Dinge trug, und ein Zustand, der selten kommt** (`BL-600` und
  `BL-601`; Skizze H, Welle S83). Mit S82 lief Kaskade 6 durch: der Plan in 17 Minuten ohne leere Antwort, jede Stufe
  im ersten Versuch. Danach nannte der Berater im Abschluss eine Vermutung aus Kaskade 5 eingelöst, die der Mensch
  verworfen hatte: Eine Vermutung kommt nicht ins Beutebuch, ihre vorgemerkte Nummer bekam der nächste Fund, und die
  Belege des Abschlusses zeigten die alte Antwort 5 ohne den Entscheid. Jetzt steht unter „Offen nach dem letzten
  Closeout“ je Notiz, was seither zu ihr entschieden ist (Frank-Fix, verworfen, geprüft) und ob ihre Nummer inzwischen
  einen anderen Fund trägt; ein Entwurf ist nur mit derselben Nummer und demselben Titel ein Fund des Beutebuchs. Die
  Handabnahme sagte „Spiele ein paar Züge, bis ein Spieler keinen legalen Zug hat“; ein Passen kommt aber nur in jeder
  dritten Partie vor, meist kurz vor Schluss. Jetzt verspricht ein Schritt einen seltenen Zustand nicht nach „ein paar
  Zügen“, sondern sagt ehrlich, wie lange es dauert; kommt er nicht, antwortet der Mensch C. Das Howto zeigt es mit
  einem Beispiel.
- **Was der zweite Anlauf von Kaskade 6 in JavaScript zeigte: eine Naht für Tests mitten im Spiel, was der Testschreiber
  liest, ein import, der das Modul nicht mehr laden ließ, die Wahrheit nach einem Strg+C, das Ende des Denkens, eine
  Grenze für das Denken** (`BL-593` bis `BL-599`; Skizze H, Welle S82). Die Funktion, die den Ablauf am DOM startet
  (`starte`), nimmt den Zustand, mit dem sie beginnt, als letztes Argument, mit dem Anfang als Vorgabe; `main.js` ruft
  sie ohne. Das sagen die Vorgabe des Planers, die Karten `geruest` und `tests` (mit einem Beispieltest), die Regeln des
  Testschreibers und das Briefing des Beraters; eine Vorlage, die `starte` ohne diese Naht schreibt, ist nicht in Form.
  Vorher begann `starte` immer beim Anfang, und für einen Test des Passens suchte das Modell die Klicks bis dorthin im
  Kopf, 12 000 bis 25 000 Token lang; drei Antworten blieben leer. In JavaScript liest der Testschreiber jetzt auch die
  Module, die die Datei der Stufe lädt, so wie die Stufen davor sie hinterlassen, und die vorhandenen Tests derselben
  Funktionen, deren Zustände das Programm schon geprüft hat; vorher sah er nur die Datei selbst, riet, was die anderen
  liefern, und baute eine Stellung im Kopf neu, die ein vorhandener Test längst trug. Nimmt eine Vorlage einen Namen in
  einen bestehenden `import { … }` auf, ersetzt er den alten mit den Namen beider; vorher stand er zweimal da, das Modul
  lud nicht, und jeder Test der Stufe war gegen die Vorlagen rot. Endet ein Lauf mit Strg+C, sagt `stand`, was in ihm
  vorher schiefging (Halte und leere Antworten mit ihrer Dauer); im Feld sagte der Berater sonst „kein Fehler“. Die
  Notiz zu einer unbrauchbaren Antwort trägt das Ende des Denkens, die letzten 1500 Zeichen. Der Testschreiber denkt
  höchstens 14 000 Token, rund vier Minuten; darüber bricht die Werkbank die Anfrage ab, und die Wiederholung sagt ihm,
  warum. Vorher wartete sie bis zu zehn Minuten auf eine Antwort, die dann leer blieb.
- **Was Kaskade 6 in JavaScript zeigte: ordnen vor dem Plan, die Pfade des Projekts, kein Kopfrechnen, der ganze
  Grund eines Halts** (`BL-589` bis `BL-592`; Skizze H, Welle S81). `werkbank.py ordnen` ordnet auch, wenn der
  Auftrag der nächsten Kaskade schon liegt und ihr Plan noch nicht, und passt dann die Pfade in diesem Auftrag an,
  im selben Commit; `stand` nennt es in diesem Zustand vor dem Plan. Vorher wartete es bis nach der Kaskade, wenn der
  Berater den Auftrag gleich nach der Handabnahme schrieb, und lief im Feld nie. Die Regeln für den Testschreiber in
  JavaScript tragen die Pfade des Projekts: Liegen die Dateien noch direkt in `src/`, zeigen die Beispiele
  `src/<name>.js`, dazu steht, wo jede Datei heute liegt; vorher schrieb der Testschreiber nach dem Beispiel einen
  Ordner, den es noch nicht gab. Eine neue Regel verbietet ihm, Stellungen im Kopf durchzurechnen: die kleinste
  Eingabe, und die Vorbedingung prüft der Test mit der Funktion des Programms; nach einer leeren Antwort sagt die
  Wiederholung, warum sie leer blieb. Im Feld blieben sieben Antworten leer, nachdem das Modell 14 000 bis 22 000
  Token lang Brettstellungen nachrechnete, auch mit Denkstufe low. `stand` nennt den Grund eines Halts ganz statt
  der ersten 80 Zeichen, in denen nur „Plan geschrieben: …“ stand.
- **Die Probe für PHP** (`BL-582`; Skizze H, Welle S80). `werkbank.py probe php` gibt dem lokalen Modell zehn
  typische Aufgaben in PHP 8.4, ohne Composer und ohne Pakete: Rechnen, Texte in UTF-8 ohne mbstring, eine
  Klasse, ein Enum, JSON, sicheres HTML, ein Formular, einen JSON-Dienst als Funktion, einen Test schreiben und
  einen Fehler beheben. Geprüft wird mit `php -l` und einem Prüfskript in PHP, ohne PHPUnit und ohne `assert`.
  Erst wenn das Modell sie trägt, lernt das Kit PHP. Der erste Lauf löste zehn von zehn, acht im ersten Versuch.
- **Ordner in `src/` und Spielstände wie im echten Ablauf** (`BL-587`, `BL-588`; Skizze H, Welle S79). In einem
  Projekt in JavaScript legt der Plan neue Dateien in Ordner nach Aufgabe: Module ohne DOM nach `src/logik/`,
  Module am DOM nach `src/oberflaeche/`, den Stil nach `src/stil/`; die Seite und `src/main.js` bleiben oben. Eine
  neue Datei an anderer Stelle lehnt der Schnitt mit dem richtigen Ort ab. `werkbank.py ordnen` sortiert ein
  bestehendes Projekt einmal um, passt die Pfade in `import`, Seite, Stil und Tests an, prüft die Tests erst in
  einer Kopie und committet eigens; sind sie rot, ändert es nichts. `stand` nennt es zwischen zwei Kaskaden, und
  der Berater fährt es selbst. Dazu prüfen Berater, Plan, Marv und der Testschreiber in JavaScript Spielstände so,
  wie das Programm sie erzeugt: Im ersten Projekt in JavaScript zeigte die Seite das Passen im echten Spiel nie,
  und die Tests merkten es nicht, weil sie nur Spielstände prüften, die das Spiel nie erzeugt.
- **Was die Kaskaden 3 und 4 in JavaScript zeigten: die Handabnahme vor der Seite, ein Strich als keine Funktion,
  javascript als Name** (`BL-583` bis `BL-585`; Skizze H, Welle S78). Gibt es in einem Projekt in JavaScript die
  Seite noch nicht (`src/index.html`), nennt `handabnahme` statt Server und Adresse die Module in Node, je Schritt
  ein Befehl wie `node -e 'import("./src/<modul>.js").then(m => console.log(m.<funktion>(<eingabe>)))'`; vorher sah der Mensch
  nach einer Kaskade nur mit Logik im Browser eine Liste der Dateien. Die Prüfung der Schritte nennt einen Server
  ohne Seite. Ein Strich oder „keine“ in der Zeile `funktion` des Schnitts heißt keine Funktion; vorher hielt der
  Schnitt an „funktion – ist kein Name“. `wissen` und `probe` nehmen auch javascript, node, py und sh.
- **Was die zweite Kaskade in JavaScript zeigte: NaN über die Brücke, der Reproducer als Ursache, die Meldung nach
  einem Halt, Text oder Bild in der Handabnahme** (`BL-576` bis `BL-581`; Skizze H, Welle S77). Die Brücke zu Node
  trägt NaN, Infinity und -Infinity in beide Richtungen und undefined als Argument (`UNDEFINIERT`); vorher lehnte
  Node einen Auftrag mit NaN ab, bevor der Code lief, und ein Test dazu kam nie bis zum Code. Was die Brücke nicht
  übertragen kann, ist `BrueckenFehler` und zählt für den Test. Nennt Axel den Reproducer eines Funds selbst als
  Ursache, nennt die Startprüfung des Frank-Fixes ihn und den Weg, `stand` nennt den Lauf erst, wenn sie besteht,
  und der Beweis eines Doppels nimmt die Brücke von heute; `doppel --setzen` nimmt den Fund auch aus dem
  Frank-Fix. Hält ein Lauf, den der Vermittler fährt, trägt der Hinweis an den Berater die Meldung aus dem
  Terminal. In der Handabnahme darf der Mensch statt A, B oder C einfügen, was er sieht, die Ausgabe aus dem
  Terminal oder ein Bildschirmfoto; der Berater vergleicht und schreibt A oder B. Ein Diagramm ohne Neues bleibt,
  wie es committet ist, mit seinem Grün.
- **Was das erste Projekt in JavaScript zeigte: der Frank-Fix in JavaScript und das Diagramm für jede Sprache**
  (`BL-574`, `BL-575`, `BL-538`; Skizze H, Welle S76). Ein Frank-Fix findet die Notiz einer Vermutung auch so, wie
  `fakten` sie nennt (ab dem Notizordner), und ein Zaun um den Block landet nicht mehr im Beutebuch. Was über die
  Brücke zu Node hochkommt, zählt als Fehler des Codes, nicht des Tests: eine Ausnahme des Codes, der Abbruch von
  Node (etwa der Speicher voll) und die Frist der Brücke; bricht Node ab, nennt die Brücke den Grund. Vorher kam in
  JavaScript kein Fund über einen Fehler, der wirft, abbricht oder hängt, zu Frank. Das Diagramm zeigt den Aufbau
  für jede Sprache des Kits, nicht nur für Python: Bash, JavaScript mit der Seite, ihren Modulen und ihrem Stil, Dart
  und Flutter mit dem Bildschirm, auch gemischt in einem Projekt.

- **Das local kit lernt das Frontend: eine Seite in HTML, CSS und JavaScript** (`BL-395`; Skizze H, Welle S75).
  Auf Frage 2 des Installers heißt `js`: Das Team baut eine Seite im Browser, JavaScript als ES-Module unter `src/`,
  dazu `index.html` und `style.css`, ohne Pakete und ohne npm. Die Tests bleiben pytest und rufen den Code über eine
  Brücke zu Node (`tests/jsbruecke.py`): eine Funktion mit `rufe`, Code am DOM mit `im_dom`, die ganze Seite samt
  Klicks mit `im_seite`. Plan, Bau, Harry, Marv, Frank, Axel und die Aushärtung kennen Module, Seite und Stil; neun
  Karten unter `wissen/js/` sagen dem Modell, wie das Projekt in JavaScript programmiert, und der Bau prüft eine
  Mindestqualität nach ihren Regeln (kein `var`, `===` statt `==`, kein HTML aus Text, kein leeres `catch` und mehr).
  Die Handabnahme nennt den kleinen Server, über den der Mensch die Seite öffnet; das Howto erklärt es mit
  Beispielen. Node.js 20 muss da sein.

- **Die Probe einer neuen Sprache** (`BL-394`; Skizze H, Welle S74). `werkbank.py probe js` lässt das lokale Modell
  zehn typische Aufgaben in HTML, CSS und JS lösen, je mit einem Test und bis zu drei Versuchen, und legt einen
  Bericht ab. Erst wenn die Probe trägt, lernt das Kit die Sprache. Die erste Probe löste zehn von zehn Aufgaben im
  ersten Versuch.

- **Ein Frank-Fix passt auf Freigabe einen alten Test an, der den Fehler festschreibt** (`BL-567`; Skizze H,
  Welle S70). Scheitert Frank an einem Test einer früheren Kaskade und nennt Axel ihn als Ursache, fragt der
  Berater den Menschen. Auf A läuft derselbe Frank-Fix noch einmal und ändert Code und Test in einem Zug;
  das Kit prüft je Versuch, dass im Test nur die Fälle geändert sind, die der Fix rot macht, dass jeder Fall
  und jede Prüfung bleiben und dass keine Attrappe Felder erfindet. Vorher brauchte das eine ganze Kaskade.
  Die Anleitung zeigt es mit Beispiel.

- **Der Berater sucht im Netz und liest die Doku eines Dienstes** (`BL-563`, `BL-564`; Skizze H, Welle S68).
  `werkbank.py suche <Wörter>` fragt DuckDuckGo, ohne Konto und Schlüssel, und zeigt die Treffer mit Titel,
  Adresse und einem Satz. `werkbank.py doku <Adresse> [<Wort>]` zeigt die Beispielantworten einer Seite der
  Doku, je mit Überschrift und Abruf, gekürzt für das kleine Fenster des Modells, und legt die ganze Seite als
  Text ab. So findet der Berater die echte Antwort eines Dienstes für den Auftrag selbst; findet er keine,
  fragt er den Menschen. Sperrt DuckDuckGo die Suche, sagt er es; die Anleitung zeigt es mit Beispiel.

- **Spontane Frank-Fixes ohne Kaskade** (`BL-552`; Skizze H, Welle S64). Einen Fehler, den der Mensch meldet
  oder den eine Vermutung von Harry oder Marv beim Ausprobieren zeigt, behebt Frank jetzt ohne eigene Kaskade:
  Der Berater schreibt ihn auf die Freigabe des Menschen in `plans/frankfix.md`, und `werkbank.py frankfix`
  legt den Fund mit einem Test an, der ohne Fix rot sein muss, und lässt Frank ihn beheben; scheitert er,
  übernimmt Axel. Zwischen zwei Kaskaden legt der Berater die Vermutungen vor, die noch keiner geprüft hat.
  Die Anleitung erklärt es mit Beispielen.

- **Der Berater zieht von selbst in tmux, und Cline startet ihn nur dort** (`BL-540`; Skizze H, Welle S59).
  `werkbank.py consultant` startet sich ohne tmux selbst in tmux, im selben Terminal und mit
  demselben Befehl (Sitzung `berater-<Ordner>`), und merkt sich sein Terminal. Geht er aus, tippt
  der Hook für Cline den Befehl nur dort wieder ein, nie in ein anderes Terminal des Projekts. Fehlt
  tmux, sagt er es. Ohne tmux verspricht seine Meldung beim Ende keinen Neustart mehr.

- **Das Diagramm des Programms nach jeder Kaskade** (`BL-536`; Skizze H, Welle S58). Die Werkbank schreibt
  `<Plan-Ordner>/diagramm.md` aus dem Code, ohne Modell: den Aufbau (die Module mit ihren Funktionen, wer wen
  aufruft, wo das Programm startet und wo es nach außen geht: Datenbank, REST-Dienst, Browser, Dateien,
  Programme, Terminal) und die Kaskaden (der Zweck, je Kaskade ihre Zusage und die Dateien, die sie geändert hat).
  Grün ist, was seit dem letzten Diagramm dazukam. Die Handabnahme schreibt es und der Berater legt es vor; in
  VSCodium zeigt es Strg+K V mit Markdown Preview Enhanced. `werkbank.py diagramm` schreibt es auf Zuruf. Den
  Aufbau gab es zuerst nur für Python; seit Welle S76 für jede Sprache des Kits.

- **Wissen für Python zu sqlite und REST** (`BL-534`, `BL-535`; Skizze H, Welle S57). Drei neue Karten, die das
  Modell beim Planen bekommt, wenn eine Stufe davon spricht: `sqlite.md` (Werte nur als Parameter, Transaktionen
  mit `with`, Fremdschlüssel eingeschaltet, Geld in Cent), `rest-server.md` (eine Schnittstelle mit `http.server`
  auf `127.0.0.1`, Antworten als JSON mit Status, Test mit einem Server auf Port 0) und `rest-client.md`
  (`urllib` mit Timeout, Adresse und Schlüssel aus der Umgebung, kein Netz im Test), alle nur mit der
  Standardbibliothek. Ein Test fährt ihre Beispiele und prüft, dass sie tun, was die Karten sagen.
  `werkbank.py wissen python` zeigt sie. Ein Projekt bekommt sie mit dem nächsten Update.

- **`install --lokal` in einem Rutsch: vier Fragen, alle Rollen lokal, ein Commit** (`BL-421`, `BL-529` bis
  `BL-533`; Skizze H, Welle S56). Interaktiv fragt der Installer mit `--lokal` nur noch Zweck, Sprache
  (`python` oder `bash`), Technik und Auslieferung, jede mit einem Vorschlag in Klammern; Ordner, Prüfbefehl
  (`python3 -m pytest -q tests`), Kostenkonto und Commit-Modus legt er selbst fest. Er trägt Zweck, Technik
  und Auslieferung in `AGENTS.md` ein, für Bash `stack = "bash"` in `werkbank.toml`, stellt alle sechs Rollen
  auf `lokal` und committet die Einrichtung selbst, solange vorher nichts geändert war, das er auch anfasst.
  Am Ende nennt er nur den Befehl für den Berater; die Schritte für Claude Code entfallen. Ohne `--lokal`,
  nicht-interaktiv und im Update bleibt alles wie bisher; das Cloud-Team ändert sich nicht. Die Anleitung erklärt die vier Fragen mit
  Beispielen, auch für die Auslieferung, und wie du ein Projekt löschst, um von vorn anzufangen; unter
  Windows ist das noch nicht ausprobiert.

- **Die Bahnen eines Projekts per Update umstellen: nur bash, nur pwsh oder beide** (`BL-525` bis `BL-528`;
  Skizze H, Welle S55). `install.sh <Projekt> --update --nur-bash` (oder `--nur-pwsh`) entfernt die andere
  Bahn, soweit sie unverändert aus dem Kit stammt; was du geändert hast, bleibt und wird genannt.
  `--beide-bahnen` holt sie zurück. Am Ende sagt der Installer, welche Bahnen liegen. Das local kit
  installiert unter Linux mit `--nur-bash`, und die Anleitung erklärt die neun Fragen des Installers mit
  Beispielen, für Linux (`--nur-bash`) und Windows (`-NurPwsh`).

- **Zeitstempel in Cline** (`BL-506`; Skizze H, Welle S49). Vor jeder Antwort des Beraters stehen
  Datum und Uhrzeit in einer eigenen Zeile; der Vermittler setzt sie davor und nimmt sie aus dem
  Verlauf wieder heraus, bevor das Modell ihn sieht. `WERKBANK_BERATER_ZEIT=aus` schaltet sie ab.

- **Die Handabnahme nach jeder Kaskade** (`BL-487`; Skizze H, Welle S43). Hat eine Kaskade den
  Produktivcode geändert, nennt `werkbank.py stand` nach der Buchung der Kosten Schritt 5: Der Mensch
  probiert aus, was gebaut ist, bevor die nächste Kaskade beginnt. `werkbank.py handabnahme` legt
  `<Plan-Ordner>/kaskade-<N>-handabnahme.md` an und zeigt dem Berater, was die Kaskaden seit der letzten
  Handabnahme zusagen und wie er es vorlegt: kurze Schritte, je Befehl und was zu sehen ist, dann die Frage
  mit A (passt), B (etwas stimmt nicht) oder C (später). Das Programm fährt der Berater dafür nicht selbst.
  Die Antwort steht wörtlich in der Datei; mit B beginnt der nächste Auftrag mit dem, was der Mensch fand,
  nach C umfasst die nächste Handabnahme auch diese Kaskade. Hat die nächste Kaskade schon begonnen, aber
  noch keine Stufe gebaut, wartet sie. Bisher folgte auf die Buchung gleich der nächste Auftrag.

- **Der Berater fährt auf Freigabe** (`BL-463`; Skizze H, Welle S37). Über jeder Zeile für den Menschen
  fragt `werkbank.py stand` jetzt, ob der Berater sie selbst fährt: A — die Kaskade durch, bis Doc und
  Kosten gebucht sind, mit Halt nur, wenn er den Menschen braucht; B — nur diesen Lauf; C — der Mensch
  fährt selbst; „ja“ heißt A. Auf A, B oder ja ruft der Berater `werkbank.py fahren`, und sein Vermittler
  fährt die Zeile im selben Terminal wie von Hand, mit „Exit N“ am Ende; Strg+C dort hält nur den Lauf an.
  Bis der Lauf endet, wartet die nächste Anfrage des Beraters; dann trägt sie Exit, Verlauf und den
  nächsten Schritt. Ohne Freigabe startet das Kit keinen Lauf. `stand` nennt dafür auch im Closeout eine
  Zeile, den Abschluss und die Buchung samt Commit des Ledgers. Bisher beendete der Mensch den Berater mit
  Strg+C, fuhr die Zeile selbst und meldete den Exit in Cline. Die Freigabe liest den Rahmen, in dem
  Cline 4.1.28 jede Nachricht schickt (`<user_input mode="act">…</user_input>`).

- **Die Sequenz als ein Befehl, Plan und Aushärtung in einer Zeile** (`BL-460`, `BL-461`; Skizze H, Welle
  S33). `aushaertung` schreibt neben `sequenz.md` ihr Skript; der Mensch fährt es mit einem Befehl, den
  `werkbank.py stand` nennt. Es setzt Zeiger und Stufe nur für eine neue Kaskade, nach einem Halt fährt
  derselbe Befehl weiter; sein Exit ist der der Kette, und `entladen` läuft danach immer, auch nach Strg+C.
  Plan und Aushärtung laufen in einer Zeile, danach committet der Berater alles in einem Gang. Bisher
  kopierte der Mensch die Sequenz als Block ins Terminal.

- **Die Werkbank einstellen** (`BL-455`; Skizze H, Welle S30). `werkbank.py einstellen` zeigt, was die
  Werkbank auf diesem Rechner nimmt: Hoster (LM Studio oder vLLM), Adresse, ob ein Schlüssel gesetzt ist,
  Modell und Turbo samt Fenster. Mit `name=wert` ändert es sie jederzeit, für jedes Projekt auf dem Rechner,
  in einer Datei unter `~/.werkbank`, nie im Repo; den Schlüssel fragt es ab. `--aus-cline` übernimmt Modell
  und Fenster aus Clines Einstellungen, nur auf diesen Befehl. OpenRouter bleibt, wie es ist.

- **Cline startet den Berater im Terminal** (`BL-451`; Skizze H, Welle S28). Läuft der Berater nicht und
  steht das Terminal des Projekts in tmux frei, tippt der Hook den Befehl dort ein, wie von Hand: Die Ausgabe
  steht dort, Strg+C beendet ihn dort, und die Nachricht geht weiter, sobald er lauscht. Sonst hält Cline an
  wie seit S26 („Aborted“). Der Owner: „Wie besprochen soll das Terminal Erlebnis das gleiche bleiben wie per
  Hand.“

- **Cline erinnert an den Berater** (`BL-446`; Skizze H, Welle S26). Läuft der Berater nicht, hält ein
  Hook in `.clinerules/hooks/` die Nachricht an und nennt den Befehl, der ihn startet; er startet selbst
  nichts, das Terminal bleibt, wie es ist. `install --lokal` und das Update legen ihn ab. Cline 4.1.28
  zeigt dabei nur „Aborted“ unter „Hook: TaskStart“; das Howto sagt, was das heißt.

- **„Proper guidance“: Was das Kit beweisen kann, beweist es selbst** (`BL-442`; Skizze H, Welle S24).
  Der Owner: „Das ist viel zu technisch und außerhalb meines scopes als Anwender des teamkit local.“ Ist
  Franks Test eines Funds ohne Änderung grün, sucht das Kit ohne Modell den Commit, der ihn grün gemacht
  hat; Axel legt ein solches Doppel selbst ab, der Fund geht nicht mehr an den Menschen. `stand` nennt
  eskalierte Funde mit dem Beweis und dem Befehl `werkbank.py doppel HM-<n> --setzen`, geht nach dem
  Abschluss zur nächsten Kaskade und meldet einen Auftrag, der nur schon behobenen Funden gilt; `plan`
  hält ihn vor dem Modell an. Der Berater fragt den Menschen nur noch nach „ja“ oder A, B, C.

- **Das Howto beginnt mit einer Übersicht, und der Berater antwortet gegliedert, ab einer Schwelle kurz und
  ausführlich** (`BL-440`, `BL-441`; Skizze H, Welle S23). Der Owner: „ich blicke so langsam nicht mehr
  ganz durch“. „Auf einen Blick“ im Howto zeigt, wer was macht, drei Regeln, den Kreislauf einer Kaskade
  mit dem Zustand des Beraters je Schritt und die Exit-Zahlen mit dem, was dann zu tun ist. Das Briefing
  des Beraters verlangt Überschriften, Listen und Tabellen; ist eine Antwort komplex (mehr als zehn Zeilen,
  mehr als eine Entscheidung oder mehr als drei Schritte), schreibt er sie zweimal: „Kurz und für Dummies“,
  dann „Ausführlich“, am Ende „Jetzt du:“.

- **Der Vermittler des Beraters setzt eine Denkstufe und meldet, was das Modell tut**
  (`BL-430`, `BL-431`; Skizze H, Welle S19). Im Feld lief der Berater nach einem
  Update fast drei Stunden: Cline schickt keine Denkstufe, und das Modell dachte
  je Schritt bis 19000 Token, einmal bis zur leeren Antwort; gleich danach schrieb
  es selbst in den Produktivcode. Jetzt setzt der Vermittler zu LM Studio
  `medium`, wo eine Anfrage keine trägt, nach einer leeren Antwort an der Grenze
  einmal `low` (`WERKBANK_BERATER_DENKSTUFE` wählt `low`, `medium`, `high` oder
  `aus`). Je Antwort steht eine Zeile im Terminal: Dauer, Token, davon Denken. Eine
  leere Antwort an der Grenze meldet er als WARNING mit dem Rat `/compact` oder
  `/newtask`; ein Schreiben mit `editor` in den Produktivcode, die Tests, `team/`,
  `TEAM.md` oder den Notizordner ebenso, und die nächste Anfrage trägt einmal einen
  Hinweis an das Modell. Gesperrt wird nichts.

- **Das Howto sagt, was „cut off“ in Cline heißt** (`BL-430`; der
  Vermittler meldet es seit Welle S19 selbst). Mit vollem Verlauf gibt Cline dem Modell wenig Platz für die
  Antwort; denkt es länger, kommt nach Minuten eine leere Antwort. Der Tipp in
  Abschnitt 7: `/compact` oder `/newtask`, nicht warten.

- **Das Howto hat Tipps zur Laufzeit**
  (`BL-427`; Skizze H). Der Owner: „Das Howto soll um diesen und weitere Tipps
  und Tricks zur Laufzeit erweitert werden.“ Neuer Abschnitt 7 in
  `doku/howto-lokal-mit-cline.md`: der Stand ohne Modell, eine neue Aufgabe
  statt einer langen, was nach „Context compacted“ zu tun ist, was hilft, wenn
  der Berater sich im Kreis dreht, der Wechsel des Beraters zu OpenRouter mitten
  in einer Aufgabe (qwen mit 1M; Clines Fenster 1000000, zurück 73728),
  seltenere Lebenszeichen, ein Lauf ohne Exit 0, ein Modell, das auf der Karte
  bleibt, und Strg+Alt+Entf unter GNOME. „Wenn etwas hakt“ ist jetzt Abschnitt
  8.

- **Die Werkbank meldet auf dem Bildschirm, was sie tut**
  (`BL-425`; Skizze H, Welle S16). Beim ersten Plan im nächsten Projekt zeigte
  der Bildschirm minutenlang nur `[sperre] erhalten`; was geschah, stand nur in
  `notizen/protokoll.jsonl`. Der Owner: „Ich möchte aber in Zukunft deutlich
  mehr Rückmeldungen haben und nicht nur "sperre erhalten".“ Jetzt steht jeder
  Eintrag des Protokolls als lesbare Zeile auf stderr, mit Uhrzeit und Stufe
  (INFO, WARNING, ERROR), Rolle, Schritt, Versuch, Sekunden, Token und Grund.
  Jede Anfrage ans Modell meldet Start, alle 30 s ein Lebenszeichen
  (`WERKBANK_PULS_S`, 0 schaltet ab) und Ende; eine unbrauchbare Antwort meldet
  sich als WARNING. Neu: `geteilt/werkbank/meldung.py`. Test:
  `geteilt/werkbank/tests/test_bl425_s16_meldungen.py`, am Stand davor rot (8
  von 16).

- **`install --lokal` legt eine kurze `AGENTS.md` statt der `CLAUDE.md` an**
  (`BL-420`; Skizze H, Welle S15a). Nach Kaskade 1 in `Feld J` bemerkte der
  Owner, dass das local kit eine `CLAUDE.md` anlegt. Sie trägt 850 Zeilen
  Regeln für Claude Code, und im local kit liest sie niemand: Die Rollen laufen
  über die Werkbank mit eigenen Vorgaben, und Cline (4.1.28) lädt nur
  `.clinerules/` und `AGENTS.md` des Projekts. Sein Entscheid: „Keine CLAUDE.md,
  Projekt in AGENTS.md“. Jetzt legen beide Installer mit `--lokal` (pwsh
  `-Lokal`) die neue Vorlage `bootstrap/AGENTS.md.vorlage` an: Zweck, Technik,
  Produktivcode, Tests, Prüfbefehl, Auslieferung, wo was liegt und die Regel
  „Eine Kaskade, eine Verantwortung“, gut 30 Zeilen. Die Schlussmeldung nennt
  sie, der Platzhalter für die Technik heißt „TODO: in AGENTS.md nachtragen“.
  Eine vorhandene `CLAUDE.md` eines Bestandsprojekts bleibt, wie sie ist, und
  ein Update legt keine an; `AGENTS.md` gehört dem Projekt und bleibt beim
  Update stehen. Ohne `--lokal` bleibt alles bei `CLAUDE.md`. Das Briefing des
  Beraters nennt `AGENTS.md` (ändern nur auf Wort des Menschen), `TEAM.md` sagt
  es im Abschnitt zur Werkbank, und `werkbank.py interview` schickt den Entscheid
  zur Technik nach `AGENTS.md`. Test:
  `geteilt/tests/test_bl420_s15a_agents_statt_claude.py`; am Stand davor rot
  (4 von 5; der fünfte sichert das Standard-Kit). Angepasst:
  `test_bl388_bl389_s7e_eine_verantwortung_je_kaskade.py` und die beiden Tests
  zu `interview` in der Werkbank.

- **Der Fokus nimmt eine Naht an, die das Skript mit seiner Endung nennt**
  (`BL-413`; Skizze H, Welle S14a). Im fünften Plan in Bash in `Feld J` kamen
  Schnitt und alle sechs Vorlagen in Form, der Fokus in keinem der drei
  Versuche: Das Modell schrieb jede Naht als `naht: status.sh.<funktion>: …`,
  das Kit verlangt `status.<funktion>`, und die Meldung sagte nur „nicht in der
  Form modul.funktion: text“. Der Lauf endete mit Exit 6, bevor ein Plan
  geschrieben war. Jetzt schreibt `planer.fokus_lesen` eine Naht, die eine Datei
  aus dem Schnitt mit ihrer Endung nennt, ohne Endung in den Plan, in Bash und
  in Python. Eine Endung, die zu keiner Datei des Schnitts passt, und jeder
  andere Formfehler bleiben Fehler, mit der Meldung von bisher. Test:
  `geteilt/werkbank/tests/test_kit_s14a_fokus.py`; am Stand davor rot (2 von 6;
  die anderen sichern, dass Fehler Fehler bleiben).

- **Kein Befehl aus einer Zeichenkette, auch nicht über `eval`** (`BL-411`;
  Skizze H, Welle S13b). Im vierten Plan in Bash in `Feld J` stand der ganze
  Aufruf `apt list --upgradable` in der Vorgabe einer Variable und lief über
  `eval "$APT_UPGRADABLE_CMD"`. Die Prüfung aus S10a sah nur eine ungequotete
  Variable als Befehl. Jetzt weist `plan` auch eine Vorlage ab, in der `eval` an
  der Stelle eines Befehls steht oder `bash -c` und `sh -c` eine Variable als
  Befehl bekommen (`bashteile.befehle_aus_ketten`; ein Kommentar, ein Heredoc
  und `bash -c` mit festem Text zählen nicht). Die Meldung nennt die Regel aus
  S10a: In der Variable steht nur das Programm. Die Karte „Umgebung und
  Attrappen“ nennt es. Gegen den abgebrochenen Plan gefahren, meldet die Prüfung
  genau Stufe 2. Test: `geteilt/werkbank/tests/test_kit_s13b_eval.py`; am Stand
  davor rot (4 von 4).

- **Der Startblock eines neuen Skripts ist ein Platzhalter, wenn eine spätere
  Stufe ihn ändert; einen Grund, den das Programm selbst erkennt, urteilt keine
  Runde** (`BL-410`; Skizze H, Welle S13a). Ein neues Skript bringt nach den
  Regeln des Kits immer einen Startblock mit. Im vierten Plan in Bash in
  `Feld J` prüfte der Test von Stufe 1 diesen Startblock als Prozess und
  verlangte genau eine Zeile; Stufe 4 verdrahtet ihn mit vier Zeilen, wie der
  Auftrag es will. Beide Runden urteilten „Vorlage“ und schrieben Stufe 4 neu
  statt den Test, und der Lauf endete mit Exit 6. Jetzt ist in Bash der Test
  einer Stufe, die ein Skript neu anlegt, rot, ohne dass er läuft, wenn er ein
  Skript als Prozess startet und eine spätere Stufe den Startblock dieses
  Skripts ändert (`planer.ablauf_fehler`, `planer._platzhalter`). Eine Stufe,
  die einen Startblock ändert, prüft den Ablauf weiter. Der Testschreiber
  erfährt es schon beim ersten Test der Stufe, unter `=== DER STARTBLOCK ===`
  (`planer.ablauf_hinweis`, auch für eine Stufe ohne Startblock aus S12a).
  Erklärt `ablauf_fehler` einen roten Test, eigenen oder früheren, fragt
  `selbst` keine Runde: Das Urteil ist Test, und die Runde zählt. Die Vorgaben
  an Testschreiber und Runde und die Karte „Tests mit pytest“ sagen es (die
  Karte 1.484 Token). Gegen den abgebrochenen Plan gefahren, meldet die
  Prüfung genau den Test von Stufe 1. Test:
  `geteilt/werkbank/tests/test_kit_s13a_platzhalter.py`; am Stand davor rot
  (6 von 7; der siebte sichert die Fälle, die erlaubt bleiben).

- **Den Ablauf als Prozess prüft nur der Test der Stufe, die den Startblock
  anlegt oder ändert** (`BL-408`; Skizze H, Welle S12a). Im dritten Plan in
  Bash in `Feld J` startete der Test einer Stufe, die nur eine Funktion
  hinzufügt, das ganze Skript und verlangte genau seine damalige Ausgabe;
  gegen Stufe 4, die den Ablauf verdrahtet, war er rot. Drei neue Fassungen
  blieben rot, denn der Testschreiber erfuhr nur „gegen die Vorlagen rot“, und
  der Lauf endete mit Exit 6. Jetzt ist in Bash der Test einer Stufe ohne
  Startblock rot, ohne dass er läuft, wenn eine Testfunktion ein Skript als
  Prozess startet (`planer.ablauf_fehler`, `bashteile.prozesse`: nur was eine
  Testfunktion erreicht; `source` und `bash -n` zählen nicht). Schreibt der
  Testschreiber einen Test neu, bekommt er bei Rot den Kern der Ausgabe
  (`planer._rot_kern`). Die Vorgaben an Testschreiber und Runden in Bash und die
  Karte „Tests mit pytest“ sagen es. Gegen den abgebrochenen Plan gefahren,
  meldet die Prüfung genau den Test von Stufe 2. Test:
  `geteilt/werkbank/tests/test_kit_s12a_ablauf.py`; am Stand davor rot (5 von 5).

- **Karten, die das Modell nicht abschreibt, und die Karte zum Titel der
  Stufe** (`BL-405`, `BL-406`; Skizze H, Welle S11c). Im zweiten Plan in Bash in
  `Feld J` hießen alle Umgebungsvariablen des Produkts `WERKZEUG_…` wie in den
  Karten und in der Vorgabe, und die Zeile für sudo trug ein Label
  (`sudo: sudo apt update && …`). Die Karte „Befehle zum Kopieren“ kam in keiner
  Stufe mit, auch nicht in Stufe 4 „sudo-Befehl zum Kopieren“: Karten mit vielen
  breiten Stichworten sammelten mehr Punkte. Jetzt setzen `plan` und der
  Testschreiber das Präfix des Projekts ein, aus dem Namen seines Ordners
  (`wissen.praefix`; aus `haus-assistent` wird `HAUS_ASSISTENT_`): in die Karten
  (`wissen.abschnitt`, mit einem Satz, der es nennt) und in die Vorgaben
  (`planer.vorgaben` mit `wurzel`); die Vorgabe der Vorlage in Bash verlangt es
  als Regel. `wissen.auswahl` nimmt mit `titel` zuerst die Karten, deren
  Stichworte im Titel der Stufe stehen (`wissen.im_titel`), und `plan` gibt den
  Titel mit; Stufe 4 aus `Feld J` bekäme „Befehle zum Kopieren“ als erste Karte.
  Die Karte „Befehle zum Kopieren“ verbietet jedes Label vor dem Befehl,
  „Umgebung und Attrappen“ nennt das Präfix, „Tests mit pytest“ nimmt die Namen
  aus dem Skript. Test: `geteilt/werkbank/tests/test_kit_s11c_karten.py`; am
  Stand davor rot (9 von 9).

- **Ein Abnahmetest in Bash ersetzt jede Quelle; die echte Maschine liest er
  nie** (`BL-404`; Skizze H, Welle S11b). Im zweiten Plan in Bash in `Feld J`
  setzten die Tests der Stufen 2 bis 4 `WERKZEUG_OS_RELEASE`, das Skript las
  `WERKZEUG_OS_RELEASE_FILE`. Der Testschreiber sah das Skript nach Stufe 1
  nicht — im `plan` ist noch nichts gebaut — und nahm den Namen aus einer
  Karte; fünf Tests lasen so die echte `/etc/os-release` und waren nur auf
  Debian 13 grün. Jetzt sieht der Testschreiber die Dateien, wie die Vorlagen
  der früheren Stufen sie hinterlassen (`planer.stand_vor`,
  `abnahmetest.anfrage_test` mit `stand`), beim ersten Test einer Stufe und
  beim neuen nach einer Runde. In Bash weist die Selbstprüfung
  (`selbstpruefung.gruen`) einen Test ab, der eine Umgebungsvariable setzt,
  die kein Skript liest, und nennt beide Seiten
  (`bashteile.fremde_variablen`). Vor dem Lauf zeigt in der Wegwerf-Kopie die
  Vorgabe jeder Datei-Quelle ins Leere (`bashteile.ins_leere`,
  `…/nicht-die-echte-maschine/…`): Ein Test, der eine Quelle nicht ersetzt,
  ist dort rot. Programme wie `apt` bleiben, ein Test ersetzt sie auch über
  `PATH`. Die Vorgaben an Testschreiber und Runden in Bash sagen es. Gegen den
  verworfenen Plan aus `Feld J` gefahren, ist die Selbstprüfung genau in den
  Stufen 2 bis 4 rot. Test: `geteilt/werkbank/tests/test_kit_s11b_quellen.py`;
  am Stand davor rot (12 von 14).

- **Die Selbstprüfung von `plan` fährt auch die Tests der früheren Stufen**
  (`BL-399`; Skizze H, Welle S10b). Bisher fuhr sie je Stufe nur deren
  eigenen Abnahmetest; im ersten Plan in Bash in `Feld J` waren so 7 von 24
  Tests erst gegen Stufe 4 rot, und `bau` wäre dort gescheitert. Jetzt fährt
  `selbst` nach dem eigenen Test die Tests der Stufen 1 bis n−1 gegen die
  Vorlagen bis n (`planer.pruefe_frueher`). Ist einer rot, entscheidet eine
  Runde mit eigener Vorgabe (`RUNDE_FRUEHER`, für Bash `RUNDE_FRUEHER_BASH`):
  „Vorlage“ ersetzt den Text dieser Stufe, „Test“ lässt den Testschreiber den
  früheren Test neu schreiben, grün gegen seine Stufe und gegen die Vorlagen
  bis zu dieser. Die Runde zählt bei der Stufe, die prüft; ohne Runde bleibt
  es rot, und der Grund nennt den Test der früheren Stufe. Test:
  `geteilt/werkbank/tests/test_kit_s10b_selbst_frueher.py`; am Stand davor
  rot.

- **Bash prüfbar: der Startblock im Wächter, Karten für den Testschreiber,
  keine Befehle in Zeichenketten** (`BL-400` bis `BL-402`; Skizze H, Welle
  S10a). Was der erste Plan in Bash in `Feld J` zeigte: Die Tests der
  Stufen 2 und 3 luden das Skript mit `source`, und ab Stufe 4 lief dabei der
  ganze Startblock mit; die Tests lasen die echte Maschine; der apt-Befehl
  stand samt `2>/dev/null` in einer Zeichenkette, und `apt` endete mit
  Exit 100. Jetzt steht der Startblock im Wächter
  `if [[ "${BASH_SOURCE[0]}" == "$0" ]]` (`bashteile.WAECHTER`): Ein Test lädt
  das Skript und ruft eine Funktion, ohne dass der Ablauf läuft. Die Vorgabe
  der Vorlage verlangt ihn und sagt, dass in einer Variable nur das Programm
  steht (`"$APT" list --upgradable 2>/dev/null`); `plan` weist eine Vorlage
  ab, in der eine Variable ungequotet als Befehl steht
  (`bashteile.befehle_in_variablen`). Der Testschreiber bekommt die Karte
  „Tests mit pytest“ immer und passende weitere (`wissen.auswahl` mit
  `pflicht`), in Bash wie in Python; seine Vorgabe für Bash sagt, wie ein
  Baustein (laden, Funktion rufen) und der Ablauf (als Prozess) geprüft
  werden, jede Quelle als Attrappe. Die Beispiele der Bash-Karten tragen den
  Wächter. Das Briefing des Beraters gibt Befehle, die das Modell laden, ohne
  `OPENROUTER_API_KEY` und jede Zeile mit der Exit-Zahl. Test:
  `geteilt/werkbank/tests/test_kit_s10a_bash_pruefbar.py`; am Stand davor rot.

- **Die Mindestqualität im Bau: `shellcheck` für Bash, `ruff` für Python**
  (`BL-397`; Skizze H, Welle S9c). Vor den Abnahmetests prüft `bau` jede
  geänderte Datei der Sprache mit dem Werkzeug aus der Tabelle der Sprachen
  (`wege.SPRACHEN`, neues Feld `guete`). Die Regeln legt die Werkbank fest,
  nicht die Fassung des Werkzeugs und nicht das Projekt: `shellcheck` ab der
  Stufe `info` (darin das Quoting), `ruff --isolated` mit `E4`, `E7`, `E9`,
  `F` und `B` ohne `B905`, für Python 3.11. Es zählt nur, was die Änderung
  neu hineinbringt: Ein Befund, den die Datei vor der Stufe an derselben
  Zeile schon hatte, gilt als alt, auch wenn er weitergerutscht ist. Ein
  neuer Befund ist ein gescheiterter Versuch, und das Modell bekommt ihn mit
  Zeile, Regel und Meldung. Fehlt das Werkzeug oder endet es mit einem
  eigenen Fehler, baut `bau` wie bisher, und das Log sagt es. Das Programm
  nennen `WERKBANK_SHELLCHECK` und `WERKBANK_RUFF`; die Tests der Werkbank
  setzen sie ins Leere oder auf eine Attrappe und hängen so nicht an der
  Maschine. Neues Modul: `geteilt/werkbank/guete.py`. Jedes Beispiel der
  Karten besteht die Mindestqualität seiner Sprache. Test:
  `geteilt/werkbank/tests/test_kit_s9c_guete.py`; am Stand davor rot.

- **Wissen je Sprache: die Karten für Python** (`BL-397`; Skizze H, Welle
  S9b). Zehn Karten unter `geteilt/werkbank/wissen/python/`: Gerüst eines
  Moduls, Fehler und Ausnahmen, Eingaben und Optionen, Dateien und Pfade,
  Programme und Umgebung, Daten und Typen, Text und Ausgaben, Tests mit
  pytest, Stil und Fallen, je mit Regel, geprüftem Beispiel und dem, was man
  nicht tut. Die Beispiele halten die Regeln, die `plan` dem Modell für
  Python gibt: auf oberster Ebene nur Docstring, imports, Namen und der
  Startblock `if __name__ == "__main__":`, typografische Zeichen in
  Zeichenketten nur als Escape, Zeilen höchstens 120 Zeichen (die Länge gilt
  jetzt für jede Karte). Damit gibt `plan` auch in einem Python-Projekt bis
  zu drei passende Karten mit. Test:
  `geteilt/werkbank/tests/test_kit_s9b_wissen_python.py`; am Stand davor rot.

- **Wissen je Sprache: die Mechanik und die Karten für Bash** (`BL-397`;
  Skizze H, Welle S9a). Die Werkbank bringt je Sprache kurze Karten mit, die
  festlegen, wie das Projekt in ihr programmiert — damit die Qualität nicht am
  Modell hängt. Für Bash sind es zehn: Gerüst eines Skripts, Quoting, Fehler
  und Exit-Codes, Eingaben und Optionen, Umgebung und Attrappen, Dateien und
  Text, Befehle zum Kopieren, Tests mit pytest, Stil und Fallen; jede mit
  Regel, geprüftem Beispiel und dem, was man nicht tut, unter 1.500 Token.
  Sie liegen unter `geteilt/werkbank/wissen/<sprache>/`, dazu ein Index mit
  Thema, Stichworten und Datei je Karte. `install --lokal` legt sie nach
  `team/werkbank/wissen/`, das Update hält sie aktuell, der Kit-Stand kennt
  sie. Der Berater schlägt mit `werkbank.py wissen [<sprache> [<thema>]]`
  nach, erst den Index, dann eine Karte; sein Briefing sagt es, auch für die
  Schnittstelle eines Auftrags. `plan` legt in die Anfrage nach der Vorlage
  bis zu drei Karten, deren Stichworte in der Stufe (doppelt gezählt) und im
  Auftrag stehen, zusammen höchstens 4.500 Token, mit den Ordnern des
  Projekts; passt die Anfrage damit nicht ins Fenster, fallen Karten weg,
  nicht der Plan. Die Annahmen des Plans nennen die Karten je Stufe. Tests:
  `geteilt/werkbank/tests/test_kit_s9a_wissen.py` (jede Karte: Index, Größe,
  Aufbau und jedes Beispiel durch `bash -n` oder den Übersetzer von Python)
  und `geteilt/tests/test_bl397_s9a_wissen_je_sprache.py`; am Stand davor
  rot. Blind geschrieben ist die pwsh-Hälfte in `Kopiere-Werkbank`.

- **Die Werkbank lernt Bash: Frank und Axel** (`BL-385`; Skizze H, Welle
  S8c2). Frank nimmt jetzt auch `src/*.sh` als Dateien eines Funds, liest
  die Namen am Ort, im Fix-Plan einer Akte und um zitierten Code auch aus
  einem Skript (`bashteile`) und zeigt den Code aus der Erwartung
  (`status.version`) aus `src/status.sh`. Sein Testschreiber hat für Bash eine
  eigene Vorgabe (`TESTSCHREIBER_BASH`): Der Reproducer-Test ruft die Skripte
  als Prozess auf. Axel nennt ein Bash-Projekt, zäunt Skripte als `bash` ein,
  nimmt für einen neuen oder bestehenden Test die Vorgabe für Bash und liest
  die Wörter des Codes auch aus `src/*.sh`. Die Namen von `subprocess` und
  `os`, die jeder Test nennt, der ein Skript ruft (`returncode`, `stdout`,
  `capture_output` …), meldet er nicht mehr als im Code fehlend — auch in
  Python nicht. `wege.sprache_aus_dateien` nennt die Sprache der Dateien
  eines Auftrags. Damit ist Welle S8 fertig: Die Werkbank baut, plant und
  prüft Bash. Test: `geteilt/werkbank/tests/test_kit_s8c2_frank_axel_bash.py`;
  am Stand davor rot.
- **Die Werkbank lernt Bash: Harry und Marv** (`BL-385`; Skizze H, Welle
  S8c1). Die Sweeps nahmen nur geänderte `src/*.py`; in einem Projekt wie
  `Feld J` hätten sie jeden Punkt still als „nicht geprüft“ gemeldet. Jetzt
  nehmen sie auch `src/*.sh`, deren Stamm im Punkt steht (auch mit `-`),
  sagen dem Modell „in einem Bash-Projekt“ und zäunen ein Skript als `bash`
  ein. Bleibt die Antwort leer, zerlegen sie ein Skript nach seinen
  Funktionen (`bashteile`); Doppel und Orte erkennen sie auch an `.sh`, der
  Reproducer-Test heißt bei `haus-assistent.sh` `test_hm<n>_haus_assistent.py`.
  `test_kit_s5b` prüft jetzt genauer: Aus `wege` nimmt der Sweep nur die
  Tabelle der Sprachen, keinen Wert aus `werkbank.toml`. Test:
  `geteilt/werkbank/tests/test_kit_s8c1_sweep_bash.py`; am Stand davor rot.
- **Die Werkbank lernt Bash: `aushaertung` und `funktion:` in `bau`**
  (`BL-385`; Skizze H, Welle S8b2). `bau` lehnt jetzt auch bei einem Skript
  in Bash einen Versuch ab, der außerhalb der Teile aus `funktion:` ändert —
  Funktionen, Zuweisungen oder `start`, der Startblock
  (`bashteile.ausserhalb`, wie `teile.ausserhalb` in Python). `aushaertung`
  nimmt die Stämme der Naht auch aus `.sh`, prüft `funktion:` gegen die Teile
  des Skripts und die Vorlagen im Zaun `bash` und nennt eine `.sh` ohne
  `funktion:` als Hinweis. Die Endungen kommen aus der Tabelle der Sprachen.
  Test: `geteilt/werkbank/tests/test_kit_s8b2_bash.py`; am Stand davor rot.
- **Die Werkbank lernt Bash: `plan`** (`BL-385`; Skizze H, Welle S8b1). In
  einem Projekt mit `stack = "bash"` schneidet `plan` den Auftrag in Stufen
  an `src/<name>.sh` (auch mit `-` im Namen), lässt die Vorlage im Zaun `bash`
  schreiben und prüft sie mit `bash -n`. Bei `aendern` trägt sie nur Teile
  eines Skripts: Funktionen, Zuweisungen oberster Ebene und den Startblock,
  alles nach der letzten Funktion, im Schnitt `start` — so lässt sich auch das
  `case` eines Einstiegs ändern, wie in `Feld J`. Das neue Modul
  `bashteile.py` zerlegt ein Skript in diese Teile und setzt eine Vorlage ein;
  die Selbstprüfung nimmt es für jede `.sh`. Der Wortlaut der Schnittstelle
  kommt aus den Zeichenketten und Heredocs von Bash, die Übersicht nennt je
  Skript seine Teile, der Fokus nimmt Skripte mit `-`. Der Testschreiber
  bekommt für Bash eine eigene Vorgabe: Der Test bleibt pytest und ruft die
  Skripte als Prozess auf, `apt` und `sudo` als Attrappen. Python bleibt, wie
  es war. Test: `geteilt/werkbank/tests/test_kit_s8b1_bashteile.py` und
  `test_kit_s8b1_plan_bash.py`, darin ein ganzer Lauf von `plan` an einem
  Projekt wie `Feld J`; am Stand davor rot.
- **Die Werkbank lernt Bash: der Stack und der Bau** (`BL-385`, `BL-390`;
  Skizze H, Welle S8a; Entscheid des Owners „Bash, erst Kit-Wellen“). In
  `werkbank.toml` gilt jetzt `stack = "bash"`: Das Produkt liegt unter `src/`
  in `.sh`, die Tests bleiben pytest und rufen die Skripte als Prozess auf.
  `wege.py` trägt dafür eine Tabelle der Sprachen — je Sprache Endung, Zaun,
  Syntaxprüfung und das Muster einer Funktion —, in die pwsh (`BL-387`) als
  weitere Zeile kommt. `bau` prüft eine geänderte `.sh` mit `bash -n`, bevor
  die Tests laufen; ein Syntaxfehler ist ein gescheiterter Versuch, und das
  Modell bekommt die Meldung von bash. Zu einer geänderten `src/<stamm>.sh`
  laufen `test_<stamm>.py` (auch mit `_` statt `-`) und jede Testdatei, die
  `<stamm>.sh` nennt. Der Bauauftrag nennt ein Bash-Projekt und zäunt `.sh`
  als `bash` ein. Planer, Aushärtung und Prüfrollen folgen mit S8b und S8c.
  Test: `geteilt/werkbank/tests/test_kit_s8a_bash.py` und
  `test_bl385_bl390_s8a_der_stack_der_vorlage.py`; am Stand davor rot.

- **Eine Verantwortung je Kaskade, und das Briefing des Beraters kommt mit dem
  Update ins Projekt** (`BL-388`, `BL-389`; Skizze H, Welle S7e). Im ersten
  Gespräch mit dem Berater in `Feld J` (2026-12-08) legte er für Kaskade 1
  eine Frage mit drei nummerierten Antworten vor; der Owner antwortete auf
  jede Nummer, und der Berater schrieb einen Auftrag mit allen drei
  Fähigkeiten. Der Owner, wörtlich: „Das lokale Teamkit muss lernen,
  Projektschritte möglichst granular zu gestalten. SRP Prinzip. An den
  Teamkitverwalter, das so festhalten und künftig einplanen!“ Jetzt trägt ein
  Auftrag eine Verantwortung: Nennt der Mensch mehrere, schlägt der Berater
  den Schnitt vor, und jede weitere wird eine Skizze in der Roadmap des
  Projekts. Dieselbe Regel steht in den Kaskaden-Planungsregeln der
  `CLAUDE.md` und im Briefing des Architekten. Aus dem Gegenlesen des
  Mitschnitts kamen ins Briefing: die Antworten einer Frage mit A, B und C,
  eine Rückfrage bei einer mehrdeutigen Antwort, Deutsch auch zwischen den
  Werkzeugaufrufen, aufeinander aufbauende Befehle mit `&&` (Cline führt die
  Befehle eines Aufrufs gleichzeitig aus), das Kit nur über `kit-melden`, den
  eigenen Mitschnitt nie. Der Vermittler führt Clines Bitte um eine
  Verdichtung im Mitschnitt als „Cline (Verdichtung)“ statt als „Mensch“.
  `install --update --lokal` gleicht `.clinerules/consultant.md` jetzt ab
  (`kit_basis.py briefing`): Gleicht es einer früheren Fassung des Kits, wird
  es auf die jetzige gehoben; ein angepasstes bleibt, und ein Vorschlag aus
  dem Dreiwege-Abgleich liegt im Temp-Bereich. Vorher erreichte ein neues
  Briefing ein Projekt nie. Test:
  `test_bl388_bl389_s7e_eine_verantwortung_je_kaskade.py`; am Stand davor rot.
- **Die Werkbank des local kit: die Zahlen in „Für Menschen“** (`BL-354`;
  Skizze H, Welle S7d; vor S7d am 2026-12-07 wie empfohlen entschieden,
  „Zahlen prüfen (Recommended)“). In der zweiten Probe an K44 bestand der
  Berater, aber das Modell in `abschluss --lokal` nannte in „Für Menschen“
  eine Zahl, die die Antworten nicht tragen (20,5 statt 27,5 Sekunden); die
  Prüfung kannte nur die Form. Jetzt muss jede Zahl in Ziffern in den
  Antworten 1 bis 5 stehen — gerundet auf ihre Nachkommastellen darf sie
  sein —, und eine Zahl über zwölf steht in Ziffern; die Vorgabe für das
  Modell sagt es. Passt eine nicht, bekommt das Modell den Fehler im nächsten
  Versuch; nach drei Versuchen endet `abschluss` mit Exit 6 und nennt den Weg
  ohne `--lokal`, auf dem Abschnitt 6 offen in die Fragen-Datei kommt.
  Dieselbe Prüfung gilt in `werkbank.py fakten`, wenn der Berater „Für
  Menschen“ als Antwort 6 schreibt. Test:
  `test_bl354_s7d_die_zahlen_in_fuer_menschen.py` und
  `geteilt/werkbank/tests/test_kit_s7d_zahlen.py`; am Stand davor rot.
- **Die Werkbank des local kit: die Nachbesserung aus der Probe an K44**
  (`BL-354`; Skizze H, Welle S7c). In der Probe schrieb der Berater in Cline
  mit dem lokalen Modell den Closeout von K44 neu: Der Ablauf bestand, keine
  Zahl war erfunden, aber zwei Lücken gegen die Belege lagen an der Stütze,
  und im ersten Versuch war Cline im falschen Ordner offen — der Berater
  suchte die Kaskade selbst und committete in einem anderen Repo. Jetzt weist
  der Vermittler jede Anfrage ab, deren Systemtext einen anderen Ordner nennt
  als das Projekt (Cline 4: „Working Directory“ im Block `<env>`): Cline zeigt
  die Meldung mit dem richtigen Ordner, das Terminal nennt sie einmal je
  Ordner, nichts geht an LM Studio oder OpenRouter. `werkbank.py fakten`
  nennt in Antwort 1 jeden Satz der Zeile Auftrag als Punkt (die Tabelle
  Entscheide sind dann die Entscheide dazu) und die Logs je Rolle, in Antwort
  3 den Angreifer eines Funds auf eigener Zeile — dort stand der Köder von
  K44 in der Klammer vor dem Schweregrad. Das Briefing sagt dasselbe, dazu:
  nur im Ordner des Projekts arbeiten, Strg+C im Terminal des Beraters, und
  auch `aushaertung` und `abschluss` startet nur der Mensch. Test:
  `test_bl354_s7c_die_nachbesserung_aus_der_probe.py` und
  `geteilt/werkbank/tests/test_kit_s7c_nachbesserung.py`; am Stand davor rot.
- **Die Werkbank des local kit: die Stützen des Beraters und sein Briefing**
  (`BL-354`; Skizze H, Welle S7b; vor S7b am 2026-12-07 wie empfohlen
  entschieden). Zwei Gedächtnisstützen ohne Modell aus `Feld H`, für den Kit
  angepasst: `werkbank.py fakten <plan> [<antwort> [<teil>]]` zeigt im
  Closeout die Belege der ersten offenen Antwort (Auftrag und Entscheide,
  Stufen mit Commit und Abnahmetest, Versuche und Sekunden, Kosten aus dem
  Ledger, Funde mit dem Diff ihres Fixes, die Logs der Rollen und der vollen
  Suite aus dem Loop) und die Stelle für den Editor; ohne Abschnitt 6 (`abschluss
  --lokal`) ist „Für Menschen“ nicht offen, und eine offene Zeile
  „Kit-Meldungen dieser Kaskade“ kommt zuerst. `werkbank.py stand` sagt nach
  `.ralph-plan`, wo die Kaskade steht und was als Nächstes kommt — in `Feld H`
  las die Stütze dafür seine Liste der Kaskaden. Das Briefing des Beraters für
  Cline (`bootstrap/consultant.md`) beschreibt den Ablauf des Kits und legt
  `install --lokal` (pwsh `-Lokal`) nach `.clinerules/consultant.md`, gefüllt,
  nur wenn es fehlt. Test: `test_bl354_s7b_die_stuetzen_des_beraters.py` und
  `geteilt/werkbank/tests/test_kit_s7b_stuetzen.py`; am Stand davor rot.
- **Die Werkbank des local kit: der Berater, ohne Käfig** (`BL-354`; Skizze
  H, Welle S7a; vor S7 am 2026-12-07 entschieden, „Ohne Käfig“ anders als
  empfohlen). `consultant` aus `Feld H` in der Fassung vor dem Käfig (K42):
  Unter einer Sitzung mit LM Studio lädt er das 72k, startet den Vermittler
  auf `127.0.0.1:1235` und nennt die Einstellungen für Cline (OpenAI
  Compatible, Base URL, Model ID, Context Window Size), mit einer Warnzeile je
  Abweichung in Clines Einstellungen; mit `--entfernt` oder
  `WERKBANK_OPENROUTER` reicht der Vermittler an OpenRouter weiter, nur an
  Anbieter ohne Speichern und Training. Der Käfig bleibt in `Feld H`; die
  Vorlage von `werkbank.toml` trägt keinen Mitschnitt. Der Mensch heißt im
  Mitschnitt „Mensch“. Übernommen sind 19 Testdateien; die zwei Hilfetests
  aus `Feld H` nicht (wie in S5b). Test: `test_bl354_s7a_der_berater.py`
  (durchs Programm, ohne Karte und ohne Netz) und
  `geteilt/werkbank/tests/test_kit_s7_berater.py`; am Stand davor rot.
- **Der Rückkanal als Pflicht** (`BL-354`, mit `BL-378`; Skizze H, Welle S6;
  die zwei Fragen vor S6 am 2026-12-07 wie empfohlen entschieden). Eine
  Änderung an einer Kit-Datei im Projekt fiel bisher erst beim nächsten
  Update auf. Jetzt prüft das Projekt laufend gegen `team/.kit-stand`, ohne
  das Kit daneben (`kit_stand.py abweichend`): Startprüfung und `team-status`
  nennen jede geänderte oder fehlende Kit-Datei mit dem Weg über `kit-melden`
  und halten nicht an. Der Closeout verlangt im Abschluss-Doc die Zeile
  „Kit-Meldungen dieser Kaskade:“ (gemeldet, abgelegt oder keine): Liegt das
  Doc der Kaskade neben dem Plan und fehlt ihm die Zeile, bucht der
  Kostenabschluss (`--rollen-abschluss`, `--ralph-abschluss`) nicht. Das
  Briefing des Architekten nennt die Zeile im Closeout. Die Werkbank führt sie
  in der Fragen-Datei vor Abschnitt 1, vorbelegt mit „keine“, wenn keine
  Kit-Datei abweicht, sonst offen. Ersetzt ein Update eine im Projekt
  geänderte `.py`-Datei, nennt es die Tests unter `TEAM_TEST_ORDNER`, die
  ihren Modulnamen nennen (`BL-378`, `kit_stand.py tests-zu`). Test:
  `test_bl354_s6_der_rueckkanal.py` und
  `geteilt/werkbank/tests/test_kit_s6_rueckkanal.py`; am Stand davor rot.
- **Die Werkbank des local kit, Verbgruppe (d): die Werkzeuge rund ums
  Modell** (`BL-354`; Skizze H, Welle S5d; die zwei Fragen vor S5d am
  2026-12-07 wie empfohlen entschieden). `notiz`, `textmass`, `ausschau`,
  `interview`, `stresstest`, `benchmark` und `durchsicht` aus `Feld H` (mit
  `messkern`, `kartenlast`, `last` und `hwinfo`) liegen jetzt in der Werkbank
  des Kits, dazu der Messstand unter `messstand/` samt Sieb und Stichprobe aus
  K5 — `install --lokal` legt beides mit. Die Daten der Maschine liegen unter
  `~/.werkbank/` (`WERKBANK_HEIM`), nie im Projekt: die Verlaeufe von
  Stresstest und Benchmark, die Arbeitsordner und die Datensaetze der
  Benchmarks, die `werkbank.py benchmark laden` einmal je Maschine laedt und
  gegen ihre Pruefsummen prueft (zwei Parquet-Dateien brauchen einmalig
  `pyarrow`). Die Pfade kommen aus der Konfiguration: `interview` legt die
  Fragen unter den Plan-Ordner und schreibt keine Tabelle `[wege]` mehr,
  `durchsicht` sieht Produktivcode, Tests und weiteren Code aus
  `TEAM_PRODUKTIVCODE`, `TEAM_TEST_ORDNER` und `TEAM_WEITERER_CODE`, und der
  innere Bau einer Aufgabe des Messstands erbt die Ordner des Projekts nicht.
  `werkbank.toml` traegt die Tabellen `[ausschau]`, `[stresstest]` (mit
  leerem `hwinfo`) und `[benchmark]`. Die Fenster-Messung bleibt in `Feld H`
  (Entscheid des Owners): `stresstest fenster` endet ohne eigenen Pruefstand
  mit Exit 3 und nennt `BL-383`. Der Berater (`consultant`) zieht mit S7.
  Test: `test_bl354_s5d_die_werkzeuge_der_werkbank.py` (der Installer und die
  Verben durchs Programm, ohne Karte) und
  `geteilt/werkbank/tests/test_kit_s5d_werkzeuge.py`; am Stand davor rot.
- **Die Werkbank des local kit, Verbgruppe (c): der Architekt** (`BL-354`;
  Skizze H, Welle S5c; die zwei Fragen vor S5c am 2026-12-07 wie empfohlen
  entschieden). `plan`, `aushaertung` und `abschluss` aus `Feld H` (mit
  `planer`, `selbstpruefung` und `textmass`) liegen jetzt in der Werkbank des
  Kits, und `install --lokal` traegt ihre Befehle mit ein. `aushaertung`
  schreibt die Scharfschalt-Sequenz des Kits nach `<planstamm>/sequenz.md`
  (Zeiger, `vollautomatik --pruefen`, Start, `&& architekt abschluss`, zum
  Schluss `entladen`) — die Bau-Kette aus `Feld H` faellt weg, den Bau faehrt
  seit S1 der Loop. `abschluss --lokal` fragt mit `WERKBANK_OPENROUTER`
  OpenRouter wie `plan` (der offene Punkt aus S4), legt das Abschluss-Doc
  neben den Plan und nennt `openrouter/…` im Protokoll. Die Pruefung auf
  `TEAM_PLAN_ORDNER_BESTAND` faellt (Entscheid vor S4). Ohne Schalter gilt
  `entfernt` wie `TEAM_WEG_ARCHITEKT`. Die Pfade kommen aus der Konfiguration
  — der Auftrag unter dem Plan-Ordner aus `TEAM_PLAN_ORDNER`, die Stufen im
  Produktivcode aus `TEAM_PRODUKTIVCODE`, die Abnahmetests im Test-Ordner;
  die Auftraege an das Modell nennen diese Ordner. Fuer den Architekten der
  Werkbank des Kits faellt die Pruefung fester Pfade weg. Test:
  `test_bl354_s5c_der_architekt_der_werkbank.py` (darin `abschluss` und
  `plan` durchs Werkzeug) und `geteilt/werkbank/tests/test_kit_s5c_architekt.py`
  (eine kuenstliche Kaskade statt der Daten aus der Geschichte von `Feld H`);
  am Stand davor rot.
- **Die Werkbank des local kit, Verbgruppe (b): die Pruefrollen** (`BL-354`;
  Skizze H, Welle S5b). Harry, Marv, Frank und Axel lokal liefen bis hier
  ueber ein fremdes Programm mit festen Pfaden (in `Feld H` `src/`, `tests/`,
  `plans/beutebuch.md`, `CHANGELOG.md`, „fix(uat):“), und das Kit lehnte jedes
  Projekt mit anderen Werten ab — „bis S5 die Pfade aus der Konfiguration
  nimmt“. Jetzt bringt die Werkbank des Kits die Verben selbst mit
  (`werkbank.py harry`, `marv`, `frank`, `axel`; `sweep`, `frank` und `axel`
  aus `Feld H`, samt 105 Testdateien), und sie nehmen ihre Pfade aus der
  Konfiguration (`TEAM_BEUTEBUCH`, `TEAM_ERMITTLUNGSAKTEN`, `TEAM_CHANGELOG`,
  `TEAM_FIX_PRAEFIX`, dazu die Ordner aus S5a; die Rollen bekommen jetzt auch
  `TEAM_WEITERER_CODE`). Fuer eine Rolle, deren Befehl die Werkbank des Kits
  ruft, faellt die Pruefung fester Pfade weg (`programmstufe.py`,
  Startpruefung); ein anderes Programm wird weiter geprueft, und Franks
  `### Fixes` gilt dann im CHANGELOG aus `TEAM_CHANGELOG`. Den Stand der
  Sweeps setzt die Werkbank nie selbst — das tut das Kit (Welle S2); Axel
  prueft keine Tabelle `[wege]` mehr und findet Abnahmetests auch unter
  `ralph-kaskade-*`. `install --lokal` traegt die vier Rollenbefehle mit ein,
  ein Update nennt die, die noch fehlen. Meldungen und Zaehler sagen „an den
  Menschen“. Test: `test_bl354_s5b_die_pruefrollen_der_werkbank.py` — darin
  laeuft Marv lokal ueber die Werkbank des Kits —, dazu
  `geteilt/werkbank/tests/test_kit_s5b_pruefrollen.py`; am Stand davor rot.
- **Die Werkbank des local kit, Verbgruppe (a): `install --lokal`**
  (`BL-354`; Skizze H, Welle S5a; Entscheide des Owners vor S5, 2026-12-07:
  „geteilt/werkbank/, nur --lokal (Recommended)“ und „werkbank.toml ohne
  [wege] (Recommended)“). Die Werkbank aus `Feld H` lief bisher als fremdes
  Programm neben dem Kit. Jetzt liegt ihr Bau samt Modellzugang im Kit, unter
  `geteilt/werkbank/` (`bau`, `lmrest`, `lmsteuerung`, `modellwahl`,
  `bauauftrag`, `bausteine`, `abnahmetest`, `openrouter`, `wege`,
  `protokoll`, `aenderung`, `teile`; die CLI `werkbank.py` mit `bau`,
  `openrouter` und `entladen`), samt ihrer Suite (840 Faelle, fuer sich in
  `geteilt/werkbank/tests`). `install --lokal` (pwsh `-Lokal`) legt sie nach
  `team/werkbank/`, `werkbank.toml` aus der neuen Vorlage, wenn sie fehlt, und
  `/notizen/` in die `.gitignore`; in einer frisch geschriebenen
  Konfiguration zeigt `TEAM_PROGRAMM_BAU` auf sie. Der Weg bleibt beim
  Menschen (`TEAM_WEG_RALPH`, Zuruf `--lokal`). Ein Update frischt eine
  vorhandene Werkbank auf und laesst `werkbank.toml` stehen; mit `--lokal`
  holt es sie nach und nennt die Zeile fuer die Konfiguration. Ohne den
  Schalter kommt nichts davon ins Projekt. Angepasst an das Kit: Die Ordner
  kommen aus der Konfiguration (`TEAM_PRODUKTIVCODE`, `TEAM_TEST_ORDNER`,
  `TEAM_PLAN_ORDNER`, `TEAM_WEITERER_CODE`; der Bau reicht sie jetzt an das
  Programm), `werkbank.toml` traegt keinen Weg mehr (eine alte Tabelle
  `[wege]` nennt `bau` als Hinweis), Meldungen sagen „an den Menschen“, und
  ein frisches Projekt ohne Tests gilt nicht als roter Bestand (pytest Exit 5,
  oder 4 ohne Test-Ordner). `team-test` faehrt nach den Team-Tests die Suite
  der Werkbank, in einem eigenen Lauf; der Kit-Stand kennt ihre Dateien;
  `kit-test` prueft eine Installation mit `--lokal` und ihre Suite (Schritt
  5d bzw. 6d). Test: `test_bl354_s5a_die_werkbank_im_kit.py` — darin baut
  `./ralph.sh` mit Weg `lokal` eine Stufe mit der Werkbank des Kits, gegen
  eine Attrappe von LM Studio —, dazu
  `geteilt/werkbank/tests/test_kit_s5a_ordner_und_weg.py`; am Stand davor rot.
- **Der Architekt im Loop: `architekt plan | aushaertung | abschluss`**
  (`BL-354`; Welle S4 von Skizze H, die drei Fragen vor S4 am 2026-12-07 wie
  empfohlen entschieden). Den Plan, die Aushaertung und das Abschluss-Doc
  schrieb bisher immer Claude in der Sitzung des Menschen; ein Programm, das
  plant (in `Feld H` die Verben `plan`, `aushaertung` und `abschluss` der
  Werkbank), lief neben dem Kit, ohne Log und ohne Buchung. Jetzt gibt es auf
  beiden Bahnen einen Einstieg `architekt` (`./architekt.sh`,
  `.\architekt.cmd`) mit drei Verben und dem Weg `TEAM_WEG_ARCHITEKT`:
  `entfernt` (Vorgabe) ist Claude in der Sitzung — der Einstieg lehnt dann ab
  (Exit 2) —, `lokal` und `openrouter` fahren das Programm aus
  `TEAM_PROGRAMM_PLAN` (`{auftrag}`), `TEAM_PROGRAMM_AUSHAERTUNG` oder
  `TEAM_PROGRAMM_ABSCHLUSS` (`{plan}`) ueber dieselbe Naht wie die Rollen
  (`programmstufe.py architekt`: Stub, Frist, Protokoll, Nebendatei
  `.ausgabe`, Abbruch), mit dem Zuruf aus S3. Kein Weg wechselt von selbst;
  ein Programm-Weg ohne Programm ist Exit 2. Die Programme committen nicht:
  Das Kit prueft am Arbeitsbaum, dass HEAD stillsteht und jedes Verb nur in
  seiner Zone schrieb — `plan` den Plan und seine Abnahmequellen,
  `aushaertung` die Startsequenz und fehlende Abnahmequellen, nie den Plan
  oder eine Quelle, die schon lag, `abschluss` das Abschluss-Doc und seine
  Fragen —, sonst Exit 47 ohne Rollback. Exit 7 des Programms ist 46: offen,
  an den Menschen (bis S5 meldet die Aushaertung der Werkbank so auch einen
  Plan-Ordner, der nicht in `TEAM_PLAN_ORDNER_BESTAND` steht — das Kit baut
  keinen Umweg, Entscheid des Owners). Bestellt `openrouter`, ohne dass das
  Protokoll OpenRouter belegt, gibt es einen Hinweis wie beim Bau: In
  `Feld H` kennt `abschluss` keinen Weg ueber OpenRouter. Jeder Lauf bucht
  sich sofort unter
  Kaskade N als Architektenzeile — `auth` `lokal` mit 0 USD, ueber OpenRouter
  `api` mit unbekanntem Betrag, Sekunden und Token im Quellenfeld, ohne den
  Zusatz „ohne Rohlog“ (der gilt nur fuer den Nachtrag von Hand, `BL-380`);
  misslingt die Buchung, bleibt der Ausgang, und die Meldung nennt den
  Nachtrag. Logs unter `.team-logs/architekt/`. Die Vorlagen von
  `team.config.sh` und `team.config.ps1` tragen den Weg und die drei Befehle
  (die Werkbank als Beispiel, einfache Zuweisung), die Installer kennen die
  neuen Einstiege, `TEAM.md` erklaert sie („Plant ein Programm?“). Test:
  `test_bl354_s4_der_architekt.py`, am Stand davor rot.
- **Das Planformat des local kit und die Befehle des Architekten in der
  Sequenz sind Regel** (Welle S4). Vorlage und Briefing des Architekten
  sagen jetzt: Im local kit traegt der Plan je Stufe genau einen
  `bauauftrag`-Zaun (`aendern:` oder `neu:`, `lesen:`, `abnahme:` unter dem
  Test-Ordner, `funktion:`) und genau einen `fokus`-Zaun — bisher verlangte
  das nur das Programm, und ein Plan ohne die Zaeune scheiterte erst bei der
  Aushaertung oder beim Bau. Plant ein Programm, nennt die
  Scharfschalt-Sequenz seine Befehle: im Kopf die Laeufe von `architekt
  plan` und `architekt aushaertung`, die mit Exit 0 vorausgingen, und nach
  dem Start `&& architekt abschluss`. Die Aushaertung steht nie in der
  Sequenz — ihr Lauf bucht sich, und ein ungecommitteter Ledger hielte
  `--pruefen` mit Exit 3 an. Sechs neue NORM-Zeilen im Regel-Inventar. Test:
  `test_bl354_s4_der_architekt.py`, am Stand davor rot.
- **Der Zuruf: ein Weg fuer einen Lauf — `--lokal`, `--openrouter`,
  `--entfernt`** (`BL-354` Ebene 3; Welle S3 von Skizze H, die zwei Fragen
  vor S3 am 2026-12-06 wie empfohlen entschieden). Den Weg einer Rolle stellte
  nur die Konfiguration — oder die Umgebung, solange `team.config.sh` die
  Vorgabeform traegt; ein Feld mit einfacher Zuweisung kam an ihr nicht
  vorbei, und `ralph.sh` nahm kein Argument (`BL-223`). Jetzt nehmen `ralph`,
  `harry`, `marv`, `frank`, `axel`, `halbautomatik`, `vollautomatik`,
  `fixphase` und `team-status` auf beiden Bahnen einen Zuruf; er ersetzt den
  Weg aus der Konfiguration fuer diesen Lauf, fuer jede Rolle, die er startet.
  Die Automatiken reichen ihn als Option an die Rollen und an den
  Abschlussbericht weiter, ein Neustart-Hinweis nennt ihn mit; auf der
  pwsh-Bahn geht er als Argument (`-Zuruf` an `redteam.ps1`), weil die
  Einstiege das Modul neu laden. Kein Weg wechselt von selbst: Zwei
  verschiedene Zurufe, ein unbekanntes Argument und ein Programm-Weg ohne
  Programm enden mit Exit 2, bevor etwas laeuft — die Halbautomatik prueft
  im Menue alle fuenf Programme vorab. Woher ein Weg kommt — Zuruf, Umgebung
  oder Konfiguration —, nennen die Startpruefung (Zeile „Wege beim Start“,
  im Normalfall still, `BL-14`), `vollautomatik --pruefen`, die Kopfzeilen der
  Rollen und Phasen und `team-status` (Abschnitt „Wege“). Test:
  `test_bl354_s3_der_zuruf.py`, am Stand davor rot.
- **Der Weg `openrouter`: „entfernt“ im local kit** (Welle S3, Entscheid des
  Owners 2026-12-06: ein eigener Wert, `entfernt` bleibt die Agenten-CLI).
  Dasselbe Programm wie `lokal`, aber ueber OpenRouter, fuer den Bau
  (`TEAM_WEG_RALPH`) und jede Pruefrolle. `programmstufe.py` bekommt den Weg
  (`--weg`) und setzt dem Programm `TEAM_PROGRAMM_OPENROUTER` in die Umgebung
  (Zuweisungen `NAME=WERT`, Vorgabe `WERKBANK_OPENROUTER=1`, der Schalter der
  Werkbank); ohne `OPENROUTER_API_KEY` laeuft es nicht (Exit 2). Bei `lokal`
  nimmt es dieselben Namen und den Schluessel heraus, und ein lokal bestellter
  Lauf, der doch ueber OpenRouter ging (ein Trailer `*-USD`, ein Modell
  `openrouter/…`), ist nicht quittiert (Exit 47, ohne Rollback). Das Log
  traegt `team_weg: "openrouter"` (Logs aus S1 und S2 hiessen fuer denselben
  Weg `entfernt` und gelten weiter); der Betrag des Baus zaehlt unter `api`
  und gegen den Deckel der Stufe. Den Betrag einer Pruefrolle nennt die
  Werkbank nicht: Das Log traegt dann `usd_unbekannt`, die Rollenzeile im
  Ledger `auth` `api` mit „Betrag von N unbekannt“ statt einer Null mit `abo`,
  und die Startpruefung warnt vorab. Sie warnt auch, wenn der Schalter bei
  einem lokalen Weg in der Umgebung steht. Nach Exit 47 nennt das Kit
  `--openrouter` als Ausweg, nicht mehr die CLI. Test:
  `test_bl354_s3_der_zuruf.py`; `test_bl352` und `test_bl354` sind auf den
  neuen Vertrag umgestellt (der Weg ueber OpenRouter heisst bestellt).
- **Ein lokaler Bau ohne Rohlog laesst sich nachtragen, und `ledger-pruefen
  --kaskade N` prueft diese Kaskade** (`BL-380`, Abnahmekaskade nach S2; mit
  S3 entschieden). `akteur-abschluss` nimmt `--auth lokal` mit 0 USD und ohne
  Transkript; die Notiz sagt „lokal, ohne Rohlog nachgetragen“
  (`team-status --akteur-abschluss ralph lokal 0 <domaene> --kaskade <N>`).
  Bisher buchte ein Nachtrag ohne Log 0 USD mit `auth` `abo`, und `Feld H`
  konnte seine neunzehn Altluecken nicht richtig schliessen; der Hinweis von
  `ledger-pruefen` zur fehlenden ralph-Zeile nennt den Nachtrag jetzt mit.
  Wer `ledger-pruefen --kaskade N` ausdruecklich angibt, bekommt die
  Vollstaendigkeit nur dieser Kaskade (P1) — bisher immer die ganze
  Altlast und Exit 4; ohne die Angabe (`--budget`) bleibt es beim ganzen
  Ledger. Test: `test_bl354_s3_der_zuruf.py`, am Stand davor rot.
- **Die Pruefrollen lokal: `TEAM_WEG_HARRY`, `_MARV`, `_FRANK`, `_AXEL`
  und `programmstufe.py rolle`** (`BL-354`, `BL-364`; Welle S2 von Skizze H,
  die drei Fragen vor S2 am 2026-12-06 wie empfohlen entschieden). In
  `Feld H` liefen Harry, Marv, Frank und Axel zuletzt lokal ueber die Verben
  einer Werkbank — von Hand, neben dem Kit, ohne Stand und ohne Buchung.
  Steht eine Rolle auf `lokal`, ruft ihr Einstieg das Programm aus
  `TEAM_PROGRAMM_<ROLLE>` statt der CLI (`{plan}` und `{von}` fuer die
  Sweeps, `{hm}` fuer Frank und Axel, je Fund), mit der Frist
  `TEAM_PROGRAMM_ROLLEN_FRIST` (Default 10800 s); Vollautomatik, Fix-Phase und
  Halbautomatik rufen die Einstiege wie bisher. Das Programm committet selbst.
  Vorab, ohne Aufruf (Exit 2): die Platzhalter, die festen Pfade des Programms
  (die Werkbank arbeitet unter `src/`, `tests/`, `plans/`, liest
  `plans/beutebuch.md` und `CHANGELOG.md` mit `### Fixes`, schreibt
  `fix(uat):` und ihre Notizen nach `notizen/`, das ignoriert sein muss) und
  ein sauberer Baum. Danach prueft das Kit am Diff — Harry, Marv und Axel nur
  in Test- und Plan-Ordner, keine Abnahmetests des Plans, ein sauberer Baum,
  bei Frank und Axel Exit 0 nur mit Commit —, sonst Exit 47 ohne Rollback.
  Die Ausgaenge des Programms bildet das Werkzeug ab: 4 wird die Pause 42, 3
  bei Frank 5 (`BL-210`), sonst 2; Exit 7 heisst bei Harry und Marv „gelaufen,
  ein Punkt an den Menschen", bei Frank und Axel 46 — das Kit setzt den Status
  `an Mensch eskaliert` selbst, wo das Programm ihn anders liess; Exit 6 bei
  Frank folgt dem Status, den das Programm gesetzt hat (an Axel: 1, an den
  Menschen: 46). Bei Frank folgt nach Exit 0 der Dreisatz wie bei der CLI
  (Steuerzeichen 45, Gegenprobe 46, CHANGELOG-Hinweis, sonst 43); einen
  Versuchszaehler gibt es lokal nicht. Den Stand der Sweeps fuehrt das Kit:
  `{von}` aus `.harry-state` bzw. `.marv-state`, ohne Stand der Commit, der
  den Plan anlegte; nach einem gelaufenen Sweep setzt das Werkzeug ihn. Der
  Fokus eines lokalen Sweeps ist der `fokus`-Zaun des Plans; die Startpruefung
  verlangt ihn statt `TEAM_REDTEAM_FOCUS`, lehnt unbekannte Wege, `lokal` ohne
  Befehl oder Platzhalter und abweichende Pfade ab und warnt vor
  `TEAM_REDTEAM_FOCUS_2`; `--pruefen` und die Phasenkoepfe nennen die lokalen
  Rollen. Die Token stehen bei der Werkbank in ihrem Protokoll, nicht im
  Commit: gezaehlt wird, was ein Lauf an `TEAM_PROGRAMM_PROTOKOLL` (Default
  `notizen/protokoll.jsonl`) anhaengt, sonst die Trailer. Ein Modell
  `openrouter/…` dort oder ein Trailer `*-USD` heisst entfernt gelaufen. Die
  Zeilen `Punkt <i>: …` eines Sweeps stehen im Log als `ABDECKUNG <i>: …`,
  und der Abschlussbericht markiert „an Max" mit ⚠. Endet ein lokaler Lauf in
  derselben Sekunde wie sein Vorgaenger, bekommt sein Log einen freien Namen
  daneben (`team_log_frei`) — vorher ueberschrieb er das Log des ersten. Die Fix-Phase kennt 46
  von Axel und 2 und 47 von allen Rollen. `kosten.py`: Die Zeile der Rollen
  traegt `auth` `lokal`, wenn alle Logs lokal waren, je Lauf Rolle, Weg,
  Sekunden und Token im Quellenfeld (`laeufe`); `turns` nennt Programm-Laeufe.
  `schreibzone.py` kennt `plans/frank/` als Team-Artefakt. `BL-364`: Die
  Regeldateien erreichen das Programm nicht, die Laenge bindet lokal nichts;
  der Waechter ueber die zwei Fassungen je Rolle kommt mit der Werkbank ins
  Kit (S5). Doku: beide `team.config.*`, `TEAM.md`, die Regel-Vorlage samt
  Regel-Inventar, das Briefing des Architekten. Tests:
  `test_bl354_die_pruefrollen_lokal.py` mit einer Attrappe je Rolle, beide
  Bahnen, die Vollautomatik ganz lokal bis zum Abschlussbericht.

- **Die Programm-Stufe im Bau: `TEAM_WEG_RALPH=lokal` und
  `team/tools/programmstufe.py`** (`BL-352`, `BL-354` Ebene 1, `BL-247`
  Punkt 4; Welle S1 von Skizze H, entschieden am 2026-12-03 und 2026-12-06).
  Ein lokales Modell baut ueber ein eigenes Programm, in `Feld H` die
  Werkbank; der Loop rief je Stufe immer die CLI, eine lokal gebaute Stufe
  quittierte der Mensch von Hand, und im Ledger fehlte die Bauzeile von
  neunzehn Kaskaden. Steht `TEAM_WEG_RALPH` auf `lokal`, ruft Ralph je Stufe
  das Programm aus `TEAM_PROGRAMM_BAU` (`{plan}`, `{stufe}`) statt der CLI,
  mit der Frist `TEAM_PROGRAMM_BAU_FRIST` (Default 10800 s). Vorab, ohne
  Aufruf (Exit 2): Platzhalter, mindestens eine Abnahmequelle unter
  `<planstamm>/stufe-<N>/` im HEAD, ein sauberer Baum. Quittiert ist die
  Stufe ohne Promise: Exit 0, ein neuer Commit, ein sauberer Baum, die
  Abnahmequellen unberuehrt und jedes Ziel byte-gleich seiner Quelle. Sonst
  haelt der Loop mit dem neuen Exit 47 an, ohne Rueckfall auf die CLI und ohne
  Rollback; die Vollautomatik stoppt mit eigener Zeile. Das Ergebnis steht im
  Format eines CLI-Logs (`team_weg`, `team_programm`, Token aus den Trailern
  `*-Modell`/`*-Token` als `modelUsage`; `*-USD` heisst entfernt gebaut, der
  Betrag geht durch den Deckel je Stufe). Den CHANGELOG-Eintrag schreibt der
  Loop (`docs(stufe<N>): CHANGELOG`). `kosten.py`: Die Bauzeile traegt `auth`
  `lokal`, wenn alle Logs lokal waren, sonst die Notiz „davon N Stufe(n)
  lokal"; je Stufe Weg, Sekunden und Token im Quellenfeld; ein Programm-Log
  ist kein Eichpunkt, sein Modell keine Frage der CLI, `turns` nennt es
  gesondert, ein entfernter Lauf zaehlt im Split unter `api`. Die
  Startpruefung lehnt einen unbekannten Weg, `gemischt` und `lokal` ohne
  Befehl vor jedem Start ab; `vollautomatik --pruefen` nennt den Weg des
  Baus. Bei `lokal` sehen Harry, Marv und Axel `*/stufe-*/*` im Plan-Ordner
  als fremdes Eigentum, und der Hinweis aus `BL-237` schweigt zu den Quellen
  (`TEAM_PLAN_ORDNER_BESTAND` bleibt unveraendert). Doku: beide
  `team.config.*`, `TEAM.md`, die Regel-Vorlage, das Briefing des
  Architekten. Tests: `test_bl352_die_programmstufe_im_bau.py`, beide Bahnen.

- **Franks Gegenprobe als Mechanik: `team/tools/gegenprobe.py` und
  `TEAM_EINZELTEST`** (`BL-351`, Entscheid des Owners: die Mechanik als
  eigener Schritt, der Befehl als neuer Wert, leer per Default). Franks
  Dreisatz verlangt, dass der Reproducer ohne den Fix rot ist — das stand nur
  im Prompt, und im Feld war ein solcher Test schon vor dem Fix gruen, die
  Behauptung des Funds falsch; erst der Closeout fand es. Nach jedem Fix, der
  den Dreisatz besteht, faehrt das Kit den Reproducer jetzt zweimal, je in
  einem eigenen Arbeitsbaum: mit dem Fix muss er gruen sein (sonst „nicht
  geprueft"), ohne ihn rot. Ist er ohne den Fix schon gruen, prueft er nichts,
  was der Fix geaendert hat: Der Fund geht an den Menschen (Exit 46, der
  Ausgang aus `BL-372`), Franks Commits bleiben. Leer laeuft keine
  Gegenprobe, und Frank sagt es bei jedem Fix, mit einem Vorschlag aus dem
  Smoke-Test. Beide Installer belegen den Wert vor, wenn der Smoke-Test pytest
  faehrt (`… -m pytest -q {datei}`); `{datei}` steht fuer den Pfad, ohne
  Platzhalter wird er angehaengt. Doku: beide `team.config.*`, `TEAM.md`.
  Tests: `test_bl351_die_gegenprobe_als_mechanik.py`, beide Bahnen.

- **Die Auswerteregel zieht mit: `TEAM_LAUFZEIT_AUSWERTUNG` und
  `TEAM_LAUFZEIT_PRAEFIX`** (`BL-375`, Entscheid des Owners: zwei Werte mit
  leerem Default). Im Feld aenderten drei Fixe einer Fix-Phase, was im Log
  steht, und keiner zog die Regel nach, die das Log auswertet — jeder Fix
  gruen, die Regel meldete danach falsche Gruende; der Satz dazu stand im
  Prompt. Der Satz aus `BL-325` sagt es jetzt eigens fuer Fixe und nennt den
  Pfad der Regel. Sind beide Werte gesetzt, meldet Franks Quittung jede
  Zeile mit dem Praefix, die sein Fix im Produktivcode hinzufuegt oder
  aendert, solange die Regel unberuehrt ist (`team/tools/auswerteregel.py`;
  ein Hinweis, kein Exit). Tests: `test_bl375_die_auswerteregel_zieht_mit.py`.

- **Die Konsolenprobe: der Smoke-Test einmal so, wie der Mensch ihn faehrt**
  (`BL-353`, Entscheid des Owners: der Satz und das Werkzeug). Im Feld war
  die Suite in jedem Rollenlauf gruen und im Terminal des Menschen rot: Die
  Rolle erbt unter Windows eine Konsole mit abgeschaltetem Strg+C, und eine
  Lebenspruefung schickte mit `os.kill(pid, 0)` ein Strg+C.
  `team/tools/konsolenprobe.py pruefen --befehl CMD` faehrt den Smoke-Test
  unter Windows in einer eigenen, verborgenen Konsole mit eingeschaltetem
  Strg+C, in pwsh getippt; auf anderen Plattformen tut es nichts. Die
  pwsh-Vollautomatik ruft es am Ende, rot setzt das Gate (nicht im
  Trockenlauf, nicht bei schon rotem Gate). Die bash-Bahn ruft es bewusst
  nicht: Unter Windows liefe der Befehl dort durch Git Bash, das Strg+C
  selbst abschaltet. Tests: `test_bl353_die_konsole_des_menschen.py`; die
  Windows-Faelle sind auf Windows belegt (2026-12-06, `windows-nachweis.md`).

- **Frank kann an den Menschen eskalieren, ohne den Lauf anzuhalten: Exit 46**
  (`BL-372`, Entscheid des Owners: der Status ist der Ausgang, kein neues
  Promise, kein Axel-Ausgang). Ein Fund, dessen Fix einen Entscheid oder einen
  Lauf braucht, den nur der Mensch liefern kann, endete im Feld in drei
  Rollbacks und einer Ermittlung ueber 9,61 USD — oder als vierter Ausgang
  (43) mit stehendem Lauf, waehrend weitere Funde warteten. Setzt Frank jetzt
  `an Mensch eskaliert`, endet `frank.*` mit 46: Die Statusaenderung wird
  committet, Uncommittetes dieses Laufs verworfen, seine Commits bleiben; kein
  Fehlversuch, kein Zaehler, keine Eskalation an Axel. Die Fix-Phase nimmt den
  naechsten Fund, der Abschlussbericht nennt jeden Fund, der auf den Menschen
  wartet, mit dem, was fehlt. Franks Prompt sagt, wie: committen, was traegt,
  dann `set … 'an Mensch eskaliert' --stand '<was fehlt>'`. Tests:
  `test_bl351_372_374_frank_und_der_mensch.py`, beide Bahnen.

- **`team/tools/changelog.py`: Stehen die CHANGELOG-Eintraege eines Laufs im
  `[Unreleased]`-Block?** (`BL-369`). Nach einem Versionsschnitt fand eine
  Rolle `### Fixes` nur unter der alten Version und trug dort ein — im Feld
  drei von fuenf Fixen und sechs von sieben Stufen, die in den naechsten
  Versionsnotizen fehlten. `changelog.py pruefen --seit REV` meldet jede
  hinzugefuegte Zeile unter der ersten Versionsueberschrift, mit `--fund` eine
  Fundnummer ausserhalb des Blocks, mit `--verlangt` einen Lauf ohne Eintrag.
  Frank fragt es nach der Dreisatz-Pruefung, Ralph nach jeder Quittung, die
  Vollautomatik im Abschlussbericht; ein Hinweis, kein Exit. Die Prompts
  beider Rollen: im Block, nie unter einer Versionsnummer (Entscheid: Ralph
  schreibt je Stufe einen Eintrag unter `### Added`). Architekt, `TEAM.md` und
  die CHANGELOG-Vorlage: Beim Schnitt bleiben die leeren Ueberschriften
  stehen. Tests: `test_bl369_changelog_im_unreleased_block.py`.

- **`beutebuch.py set <HM> <Status> --stand "<Halbsatz>"`** (`BL-374`). Franks
  Quittung ueberschrieb die Stand-Zeile mit „Status auf … gesetzt" — der
  bewusst offene Rest ging verloren. Mit `--stand` traegt die Zeile den
  Halbsatz: was gebaut ist, was offen bleibt; ein offener Rest wird ein neuer
  Fund `offen` (Entscheid). `list --stand` nennt den Halbsatz als dritte
  Spalte.

- **Der Eingang des Kits: `geteilt/kit-eingang.py`** (`BL-355`, Rueckfrage
  des Owners). Ein fremder Nutzer meldet als Pull Request, und der lag nicht
  in `plans/meldungen/`, solange ihn niemand merged — die Triage haette ihn
  nicht gesehen. Das Werkzeug zaehlt die offenen PRs und Issues des
  Kit-Repos und ordnet jeden PR ein: `Meldung` (genau eine neue Datei unter
  `plans/meldungen/`, sonst nichts) oder `anderes`. Mit `gh`, wenn es
  angemeldet ist, sonst ueber die oeffentliche API ohne Anmeldung (Entscheid
  des Owners: gelesen wird nur). Exit 0 nichts offen, 3 es liegt etwas an,
  2 nicht geprueft — ohne Netz nie „nichts offen". `plans/meldungen/README.md`
  beginnt den Weg einer Meldung mit „Eingang sichten". Dazu der fehlende
  Positivtest des Sendeteils: Die `gh`-Attrappe in `test_bl153` faehrt
  `senden` bis zum Pull Request, mit echtem Git und einem Bare-Repo als
  Fork. Tests: `test_bl355_357_rueckkanal_fuer_fremde.py`, kein Fall greift
  ins Netz.

- **`vollautomatik --pruefen`: die Startpruefung ohne Start** (Folgepunkt
  aus `BL-330`, Entscheid des Owners vom 2026-12-04, beide Bahnen).
  `./vollautomatik.sh --pruefen` und `.\vollautomatik.cmd --pruefen` fahren
  dieselbe Pruefung wie der Start — Wiederanlauf aus `BL-326`, Plan, Fokus,
  Baum, Buchung —, starten aber keine Rolle, schreiben kein Lauf-Log und
  vermerken einen Stub aus `BL-326` nicht als gesichtet: Sonst verbrauchte
  die Probe das eine Anhalten, und der echte Start liesse die halbe Arbeit
  durch. Den Phasen-Zeiger liest sie wie der Start, verwirft aber nichts.
  Exit wie `startpruefung.py`: 0 nichts zu melden, 3 Warnungen (auch ein
  Stub bei sauberem Baum), 2 ein Start hielte an, 1 nicht geprueft. Der
  Schritt „Konsistenz-Check" der Scharfschalt-Sequenz ist jetzt dieser
  Befehl; er steht hinter Budget und Fokus, weil er dieselbe Umgebung braucht
  wie der Start, und der Start haengt mit `&&` an ihm (bash in einer Klammer,
  pwsh mit `Remove-Item` danach). Architekten-Briefing, Regel 4 der Vorlage,
  `TEAM.md` und README nachgezogen. Tests:
  `test_bl330_pruefen_ohne_start.py`; gegen den alten Stand rot. Die
  pwsh-Haelfte ist auf Windows belegt (2026-12-04, `windows-nachweis.md`).

- **Die gemeinsame Startpruefung der Vollautomatik** (`BL-330`, `BL-333`,
  `BL-336`, `Feld G`, beide Bahnen). Neu ist `team/tools/startpruefung.py`:
  Vor dem ersten Rollenaufruf sammelt es alle Befunde und entscheidet dann
  einmal. Ein aktiver Plan, der nicht committet ist oder vom HEAD abweicht,
  und ein fehlender Red-Team-Fokus halten mit Exit 2 an — kein Lauf
  gestartet, nichts gekostet. Ein schmutziger Arbeitsbaum, ein wortgleicher
  Fokus zu einem anderen Plan und eine ungebuchte Aushaertung (die juengste
  Sitzung steht nicht unter Kaskade N) werden gewarnt und im Abschlussbericht
  wiederholt. Die letzte Zeile nennt die Fokuslage; der Fokus eines
  unterbrochenen Laufs steht im Phasen-Zeiger und gilt bei der Wiederaufnahme
  weiter.

- **`sitzung-messen --buchen DOMAENE --kaskade N`** (`BL-356`, `Feld B`).
  Misst und bucht in einem Aufruf: jeden Vorschlag, der sonst als
  `Buchen:`-Zeile dastuende, ueber denselben Weg wie `akteur-abschluss` —
  mit dessen Pruefungen und dessen Meldung samt Achse. Bei Exit 2
  (ungeeicht, Modell ohne Preis) bucht es nichts; ein schon gebuchtes Fenster
  endet mit 1. Betrag, Kennung und Fenster verlassen das Werkzeug nicht mehr.

- **Kit-Repo: der Windows-Nachweis wird vorgelegt** (Wunsch des Owners, keine
  Feldmeldung). Was eine Welle auf der Bau-Maschine ohne `pwsh` nur blind
  schreiben kann, stand je Welle in ihrer Uebergabe - in Dateien, die ihr
  letzter Bau-Commit loescht, womoeglich vor dem Lauf auf Windows. Jetzt
  steht es gesammelt in `plans/windows-nachweis.md`: die Befehle fuer die
  pwsh-Sitzung und je Eintrag ein Punkt zum Abhaken. Ein `SessionStart`-Hook
  in `.claude/settings.json` meldet in einer Claude-Code-Sitzung im Kit-Klon
  unter Windows die Zahl der offenen Punkte und gibt Claude auf, die Befehle
  vorzulegen; auf anderen Systemen und ohne offenen Punkt gibt er nichts aus.
  In eine Installation kommt davon nur der Test, und er ueberspringt dort:
  `test_windows_nachweis_wird_vorgelegt.py`.

- **`sitzungen-pruefen --kaskade N`: der Riegel vor dem Commit der
  Scharfschalt-Sequenz** (`BL-332`, `Feld G`). Die juengste interaktive
  Sitzung muss mit ihrer Kennung in einer Architekten-Zeile fuer Kaskade N
  stehen, ohne Ausnahme fuer eine "laufende" Sitzung; ein Zuwachs danach ist
  keine Luecke, eine Buchung unter einer anderen Kaskade wird benannt. Das
  Architekten-Briefing gibt ihn als dritten Befehl der Sequenz aus
  (`… --kaskade <N+1> && git add .budget-ledger && git commit …`).

- **Hilfe je Verb in `kosten.py`, `kit-melden --hilfe`** (`BL-329`,
  `Feld G` und `Feld H`, beide Bahnen). `kosten.py --hilfe` (oder `--help`,
  `-h`) nennt alle Verben, hinter einem Verb dessen Nutzungszeile — Exit 0,
  und sonst geschieht nichts. Vorher wurde `--help` bei `sitzung-messen` als
  Transkriptpfad gelesen (Traceback), und mit `--projekt .` davor mass es
  voll und druckte eine Buchungszeile. Eine unbekannte Option und ein
  Transkript, das es nicht gibt, enden jetzt mit Exit 1 und einem Satz.
  `kit-melden --hilfe` zeigt den Dateikopf. Die uebrigen Werkzeuge unter
  `team/tools/` folgen.

- **Die Windows-Vorflugpruefung misst den Python-Start** (`BL-361`, `Feld H`,
  pwsh). AMD Software fuehrte `python.exe` als Spiel und bremste jeden Start
  auf 0,35 bis 1,5 s; die Suite lief 55 statt 5 1/2 Minuten, und jedes
  Symptom, das das Kit meldete, zeigte auf die Tests. `pruefe-windows.ps1`
  misst jetzt fuenf Starts von `python -c pass` und warnt ab einer halben
  Sekunde im Mittel, mit beiden bekannten Ursachen (AMD Software, der
  Virenscan je Start aus `BL-232`), Pruefung und Abhilfe. Gemessen wird der
  Start - so trifft die Probe jede Ursache. Weil eine Messung nur den Moment
  sieht und AMD Software zeitweise bremst, nennt die Probe eine laufende
  `RadeonSoftware.exe` zusaetzlich beim Namen, auch bei schnellem Start, samt
  dem Befehl, der ihre Autostart-Aufgaben abschaltet (Windows-Nachweis,
  Entscheid des Owners vom 2026-12-05). Dazu je eine Zeile in den
  Fehlerbildern der Einrichtung und in `TEAM.md`.

- **Laufzeit-Belege: Was ein Programm erst im Lauf zeigt, belegt das Log, nicht
  der Bildschirm** (`BL-325`, Wunsch des Owners aus `Feld F`, beide Bahnen).
  Fuer Spiele, Apps im Emulator und Oberflaechen gibt es `TEAM_LAUFZEIT_BELEG`
  in `team.config.*` (ein Satz: wo das laufende Programm seine Belege
  schreibt; ein Update traegt ihn leer nach). Gesetzt, liefern Ralph und Frank
  zu jedem Laufzeitverhalten eine Logzeile samt Auswerteregel mit — geprueft an
  einer Testdatei im echten Logformat und mit Mutation —, das Red Team hat eine
  eigene Fundklasse fuer Behauptungen ohne Beleg, und der Architekt plant die
  Belege je Stufe, prueft tragende Annahmen vorher mit einer Probe, faehrt
  automatisierbare Proben selbst und belegt die Abnahme aus dem Log. Der
  Mensch beobachtet und beraet. Das Verfahren mit Feldbeispiel, Android-
  Variante und Vorlage fuer Handabnahmen: `doku/laufzeit-belege.md`.

- **Das Update traegt Neues aus der Kit-Fassung selbst nach** (`BL-311`,
  `Feld F`, beide Bahnen). Es merkt sich in `team/.kit-basis/`, wie die
  Kit-Seite von `.gitignore`, Konfiguration und CLAUDE.md beim letzten Mal
  war. Neue Zeilen und Werte traegt es ein, bewusst entfernte bleiben
  draussen; die CLAUDE.md geht durch einen Dreiwege-Abgleich und wird
  gesichert. Von Hand bleibt nur, was Kit und Projekt an derselben Stelle
  geaendert haben — dafuer liegt ein Vorschlag mit Konfliktmarken bereit.

- **Vierte Konfiguration im Selbsttest: ein Bestandsprojekt** (`BL-307`,
  `Feld F`, beide Bahnen). Eine Kopie der Installation bekommt 30 Kaskaden
  Vorgeschichte, Ledger und Logs, eine von Hand gepflegte CLAUDE.md und eine
  Konfiguration ohne neuere Werte; dann laeuft das Update mit Selbsttest — wie
  beim Anwender. Alle anderen Laeufe sehen nur frische Installationen.

- **Das Update sichert und nennt, was es an Aenderungen im Projekt ersetzt**
  (`BL-270`, `Feld B`, beide Bahnen). `team/.kit-stand` haelt je Kit-Datei
  die Pruefsumme, die das letzte Update schrieb; eine seither geaenderte
  Datei landet vor dem Ersetzen unter `backups/update-<zeit>/` und wird
  namentlich gemeldet — auch die gerenderten Briefings. Ein ungefuellter
  Platzhalter gilt nicht mehr als Commit-Entscheid (`BL-139`).

- **`team/tools/protokolle.py ablegen`** (`BL-242`, `Feld B`). Holt die
  Sitzungsprotokolle des Projekts samt Subagenten nach `.team-protokolle/`,
  mit Index; nie in einen versionierten Ordner, nie automatisch geladen.

- **`team/tools/prozesse.py`** (`BL-278`, `Feld B`). Waisen-Kandidaten mit
  drei Merkmalen und Begruendung; raeumt nichts ab.

- **Schreibzonen-Hinweis im Statusbericht** (`BL-237`, `Feld B`, beide
  Bahnen). Nennt Fremdes im Plan-Ordner und ausfuehrbare Dateien ausserhalb
  des Pruefumfangs.

- **Dritte Konfiguration im Selbsttest: verdrehte Sprachmarken** (`BL-194`,
  Kit, beide Bahnen). Faengt Kit-Zusicherungen, die stillschweigend Python
  voraussetzen, bevor ein Nicht-Python-Projekt sie findet.

- **Auftrag und Abnahme** (`BL-219`, `Feld E`). Der Plankopf traegt
  `Auftrag:` und `Vorbild:`, Abschnitt 1 des Abschluss-Docs nimmt daran ab —
  je Punkt erfuellt oder nicht, mit Beleg. Ohne Vorbild stellt der Architekt
  vor dem Start die eine Frage an den Menschen, statt selbst abzunehmen.
  Keine neue Rolle, kein neues Dokumentformat.

- **"Fuer Menschen" vorneweg** (`BL-243` klein, `Feld B`). Jedes
  Abschluss-Doc beginnt mit zehn Saetzen ohne Fachkuerzel.

- **Gegenlesen mit drei Proben** (`BL-288`, `Feld F`). Ein Fix ausserhalb des
  Loops wird mit Gegenprobe, Mutationsprobe und Probe an der Wirklichkeit
  gegengelesen; ein Fund nennt jede sichtbare Zusage als Zusicherung.

- **`TEAM_ZIELSTAND_PRUEFUNG`** (`BL-300`, `Feld E`, beide Bahnen). Prueft,
  ob Geraet, Emulator oder installierte Fassung den eben gebauten Stand
  tragen. Die bauenden Rollen rufen ihn nach jeder Aenderung an baubarem
  Code, die Vollautomatik meldet ihn am Ende des Laufs.

- **Das Ledger traegt die Messung, nicht nur ihren Dollarwert** (`BL-247`
  Schritt 1, `BL-252`, `BL-298`, `Feld B`/`Feld E`). Ein optionales achtes
  Feld haelt je Buchung eine Quelle: Token je Modell und Sorte, die benutzten
  Basispreise, bei Sitzungen Transkript-Kennung und Fenster. Die
  Buchungszeile von `sitzung-messen` traegt dafuer `--transkript` und `--bis`;
  `--rollen-abschluss` schreibt die Token der Logs mit. Eine Zeile ohne das
  Feld bleibt erkennbar dollargeboren, die Dollarspalte zaehlt `--budget` wie
  bisher. Laeuft eine gebuchte Sitzung weiter, nennt die naechste Messung das
  schon Gebuchte und druckt nur den Zuwachs; dasselbe Fenster zweimal zu
  buchen, lehnt die Buchung ab.

- **`kosten.py sitzungen-pruefen`** (`BL-279`, `BL-193`, `Feld B`/`Feld E`).
  Haelt jede Sitzung der Transkript-Ablage gegen das Ledger und nennt, was
  nicht gebucht ist oder nach seiner Buchung weiterlief (Exit 3). Dazu
  `sitzung-messen --von/--bis` fuer ein Zeitfenster.

- **`fixphase`: nur die Fix-Phase, mit Deckel, Bremse und Bericht**
  (`BL-204`, `BL-241`, beide aus `Feld B`, beide Bahnen). Funde ausserhalb
  einer Kaskade abzuarbeiten, war die einzige Team-Taetigkeit ohne eigenen
  Aufrufer: Die Vollautomatik kaufte davor zwei Sweeps, `frank` in einer
  Schleife fuhr ohne Axel. `./fixphase.sh` bzw. `.\fixphase.cmd` startet die
  Vollautomatik ab Phase 4 — derselbe Code, eine zweite Tuer.
  `TEAM_VOLLAUTOMATIK_AB_PHASE` nimmt jetzt 1 bis 4 an und bricht bei jedem
  anderen Wert ab, statt ihn still zu ignorieren.

- **Der Zwei-Schritt-Weg fuer lange Suiten: `team/tools/smoke_warten.py`**
  (`BL-273`, `BL-281`, beide `Feld B`). Die Frist des Agenten-Werkzeugs ist
  eine Obergrenze; darueber schiebt es den Befehl selbst in den Hintergrund —
  der vierte Ausgang, vor dem die Vordergrund-Regel warnt. `start` faehrt den
  Testlauf abgekoppelt, `warten` wartet IM VORDERGRUND und endet mit dem
  Exit-Code des Smoke-Tests oder mit 75 (*laeuft noch*). Bausteine, Briefings
  und Regeldatei nennen den Weg samt der Falle eine Ebene hoeher.

- **`TEAM_SMOKE_TEST_SCHNELL`: zweistufige Verifikation als Kit-Begriff**
  (`BL-232`, `Feld B`, beide Bahnen). Je Stufe der schnelle Befehl, am Ende
  der Bau- und der Fix-Phase verbindlich die volle Suite — rot setzt sie das
  Gate. Die Selbstpruefung nennt und misst ihre zweite Messung, wiederholt
  einen roten Lauf einmal (gruen heisst *flackernd*, nicht quittiert) und
  warnt ab 75 % der Frist.

- **Ein zweiter Sweep-Durchgang auf Ansage** (`BL-296`, `Feld E`, beide
  Bahnen). `TEAM_REDTEAM_FOCUS_2` bestellt je Angreifer einen zweiten
  Durchgang mit eigenem Fokus ueber denselben Bereich; die Sperre gegen
  Doppelzahlung wird dafuer bewusst und benannt uebersteuert.

- **Welches Modell die Rollen fahren — und welche CLI es auswählt** (`BL-264`,
  Prio 1, gemeldet aus `Feld F`). Das Kit setzt die Modelle als Alias
  (`sonnet`, `opus`) und nahm an, die CLI wähle damit das neueste Modell der
  Familie. Im Feld liefen **alle 126 Rollenläufe über fünf Kaskaden** auf
  `claude-sonnet-5`, obwohl das Abo `claude-sonnet-5-5` hatte: Die CLI im
  `PATH` (2.1.283) löste den Alias anders auf als die IDE-gebündelte daneben
  (2.1.285). Das Modell stand nur in den Rohlogs.

  `kosten.py modelle` nennt je Rolle das Hauptmodell der Logs und warnt, wenn
  die Preistabelle eine neuere Version derselben Familie kennt; mit `--cli`
  vergleicht es die Version der CLI des Loops mit der neuesten
  IDE-gebündelten (nur `--version`, kein Modellaufruf). `team-status` zeigt
  beides auf beiden Bahnen im Abschnitt „Modell & CLI" — und damit auch der
  Abschlussbericht der Vollautomatik. Konfiguration und Regeldatei-Vorlage
  sagen jetzt, dass ein Alias der CLI-Version folgt und eine volle ID in
  `TEAM_MODEL_*` das Modell festnagelt. Auf der Maschine, auf der das gebaut
  wurde, schlug die Warnung sofort an: CLI des Loops 2.1.285, IDE 2.1.288.

- **Die Ordner des Stakeholders: `raw/` und `Clippings/` nur lesen,
  `.obsidian/` gar nicht** (`BL-263`, beide Bahnen). In allen Projekten des
  Owners lagen von Hand angelegte Ordner, in die nur der Mensch ablegt:
  Rohmaterial in `raw/`, Web-Clippings in `Clippings/`, daneben die
  Arbeitsfläche seines Notizwerkzeugs in `.obsidian/`. Das Kit kannte keinen
  davon — und hätte `raw/` seit `BL-24` gelöscht: Genau an so einem Ordner ist
  `BL-24` entstanden, und dass er damals überlebte, lag nur daran, dass der
  Rollback an Verzeichnissen scheiterte.

  `TEAM_ROHMATERIAL_ORDNER` (Default `raw/ Clippings/`) steht in beiden
  `team.config.*` und als Bibliotheks-Default. Beide Installer legen `raw/`
  an; `Clippings/` und `.obsidian/` erzeugt das Kit nicht, sie tauchen auf,
  sobald sie benutzt werden. Das gitignore-Fragment nimmt alle drei aus der
  Versionierung. **Nie löschen:** Der Rücksetzweg fasst keinen Pfad der
  Rohmaterial-Zonen an — auch nicht, wenn eine Rolle Material mit `git add -f`
  committet hat. **Trotzdem sichtbar:** Ein Schnappschuss beim Rollenstart
  meldet jede Änderung als Übergriff, auch in einer Zone, die erst während des
  Laufs entsteht; im Guard fließt das ins Urteil, Ralph und Frank prüfen
  ausdrücklich. **`.obsidian/` komplett ignoriert:** Der Guard übergeht den
  Ordner auch dann, wenn die Zeile im `.gitignore` fehlt — sonst hätte er
  Obsidians Arbeitsfläche einer Rolle angelastet und zurückgerollt. Die
  Regeldatei hat dafür einen eigenen Abschnitt, und `TEAM.md` sagt dem
  Stakeholder, wann er ablegt: vor dem Lauf.

  **Für bestehende Projekte:** `--update` bringt Mechanik und Default mit.
  Drei Dinge meldet es, statt sie anzufassen: den neuen Schlüssel in
  `team.config.*`, die Zeilen im `.gitignore` und den neuen Abschnitt der
  Regeldatei.

- **`kit-melden ablegen` — der Weg für alle, die das Kit daneben liegen haben**
  (`BL-168`, gemeldet von `Feld E`). Bis hierher gab es ein Werkzeug für den
  Weg, den niemand geht (Pull Request über `gh`), und keins für den, den alle
  gehen: Das Kit liegt geklont daneben, `TEAM_KIT_PFAD` zeigt darauf, und
  `gh auth status` ist auf der Maschine nicht angemeldet.

  **Die Folge war messbar:** Im meldenden Projekt sind **acht** Funde von Hand
  ins lokale Kit getippt worden — am Werkzeug vorbei und damit auch an seiner
  Redaktionsprüfung, der einzigen Stelle, an der ein Projektname auffällt,
  **bevor** er in einem öffentlichen Repo steht.

  `ablegen` kopiert die Meldung nach `<kit>/plans/meldungen/` und committet sie
  dort — **ohne Push** und **ohne `BL-`Nummer**. Committet wird **pfadgenau**:
  Der Kit-Arbeitsbaum gehört dem Maintainer, ein `git add -A` nähme fremde
  Arbeit mit (`BL-12`). Die Redaktionsprüfung ist hier **Vorbedingung**, nicht
  Empfehlung.

  **Warum committen ja und pushen nein:** Owner zu sein löst die Frage der
  **Zuständigkeit**, nicht die der **Veröffentlichung**. Das Kit-Repo ist
  öffentlich, und die Meldung entsteht beim Lesen einer privaten Codebasis.

  Dazu zwei Teile, die denselben Weg begehbar machen: `pruefen` löst den
  **blanken** Dateinamen jetzt auch gegen den Meldungsordner auf (CWD gewinnt)
  — bis dahin nannte die Vorlage einen Befehl, den sie selbst nicht lauffähig
  machte. Und `TEAM_FELD_KUERZEL` steht in **beiden** `team.config.*`: Das
  Kürzel lebte bis hierher ausschließlich im Kit-README, also **außerhalb** der
  Installation, die es nennen müsste.

### Changed

- **Die kurze Fassung heißt jetzt „TL;DR“** (`BL-767`; Skizze H, Welle S121), im local kit und im Kit mit Claude Code:
  Braucht eine Erklärung mehr als zehn Zeilen, steht das Wichtigste zuerst, in höchstens fünf, darunter „Ausführlich“.
  Im local kit hieß sie bisher anders; im Kit mit Claude Code ist die Regel neu.
- **Der Berater trägt Antworten, Schritte und dein A mit einem Befehl ein** (`BL-774`; Skizze H, Welle S121) und nicht
  mehr mit dem Editor. Das Kit prüft den Text gleich, setzt fehlende Überschriften selbst wieder ein und committet deine
  Antwort. Bisher ging jedes vierte Mal etwas daneben, und für ein „A“ brauchte er einmal vierzehn Anläufe.
- **Meldest du einen Fehler, fragt dich der Berater zuerst, ob Frank ihn gleich behebt** (`BL-756`; Skizze H, Welle
  S118), auch wenn du dazuschreibst, wie es sein soll. Bisher schlug er dafür manchmal gleich eine ganze Kaskade vor.
- **Willst du einen Fehler vor der Handabnahme behoben haben, kommt der Fix jetzt vor ihr** (`BL-752`; Skizze H, Welle
  S117). Bisher solltest du das Programm erst mit dem Fehler ausprobieren.
- **Rechnet dein Programm etwas aus, zeigt dir der Berater ein Beispiel, bevor gebaut wird** (`BL-753`; Skizze H, Welle
  S117), Eingabe und Ergebnis. So siehst du gleich, ob es ist, was du meinst.
- **Auch unter Windows läuft der Selbsttest auf mehrere Prozesse verteilt** (`BL-738`; Skizze H, Welle S108), wenn
  `pytest-xdist` da ist (`python -m pip install pytest-xdist`). Die Suite einer frischen
  Installation braucht damit rund 6 statt 38 Minuten.
- Das Planen in einem neuen Projekt in Python verliert keine drei Minuten mehr (`BL-714`; Skizze H, Welle S105): Kein
  Test geht mehr zurück, nur weil es das Modul noch nicht gibt.
- **Das Planen einer Seite im Browser geht doppelt so schnell** (`BL-722`; Skizze H, Welle S105), in der Probe 11
  statt 23 Minuten: Die Seite entsteht vor dem Code, der sie braucht, und die Tests fragen sie wie ein Mensch.
- Kein Test in JavaScript erreicht mehr das Internet (`BL-722`; Skizze H, Welle S105). Dateien neben der Seite liest
  er.
- Ändert sich beim Planen nur eine Kleinigkeit an einer Stufe, wartet der Plan nicht mehr anderthalb Minuten auf neue
  Prüfpunkte für Harry und Marv (`BL-714`; Skizze H, Welle S105).
- **Ein „Weiter.“ zählt in derselben Kaskade wie dein A** (`BL-714`; Skizze H, Welle S105), außer nach Strg+C. Hast du
  A gesagt, bucht der Berater am Ende auch die Kosten selbst.
- In Bash zeigt dir ein Skript Zeilen für root so, wie sie auf deinem Rechner gehen: mit `sudo` oder mit `su - -c`
  (`BL-714`; Skizze H, Welle S105).
- In Flutter nimmt die Probe der App nach jeder Stufe dieselben Ordner wieder, statt jedes Mal leere anzulegen
  (`BL-713`; Skizze H, Welle S105). Das spart Platz und den kalten Start.
- **Die Anleitung fürs local kit beginnt ganz vorn und zählt wie der Berater** (`BL-711`; Skizze H, Welle S103): sechs
  Schritte für einen neuen Rechner, fünf Schritte je Kaskade, was nur eine Sprache angeht, steht hinten zum
  Nachschlagen.
- **Der Berater liest halb so viele Regeln und antwortet schneller** (`BL-710`; Skizze H, Welle S101). Sein Leittext
  hat 263 statt 473 Zeilen; was das Programm im richtigen Moment selbst sagt, steht nicht mehr doppelt da. Ein
  unverändertes Projekt bekommt ihn beim Update; hast du etwas ergänzt, bekommst du einen Vorschlag, der deine
  Ergänzung mitträgt.
- **Steht eine Vermutung an, heißen A, B und C überall dasselbe** (`BL-710`; Skizze H, Welle S101): Frank behebt es
  gleich, die nächste Kaskade behebt es, nicht weiter verfolgen.
- **Hält Harry oder Marv mitten im Lauf an, prüft der nächste Lauf nur noch, was offen ist** (`BL-712`; Skizze H,
  Welle S104); bisher begann er von vorn.
- **Das Terminal sagt, warum ein Test noch einmal geschrieben wird** (`BL-586`; Skizze H, Welle S102), und was eine
  Runde der Selbstprüfung entschied.
- **Die Regeldatei für das Team mit Claude Code ist um ein Drittel kürzer** (`BL-705`; Skizze H, Welle S100). Jede
  Rolle liest sie bei jedem Aufruf; `CLAUDE.md` hat jetzt 600 statt 853 Zeilen, ohne dass eine Regel fehlt. Dein
  Projekt behält seine Fassung und bekommt beim Update den Vorschlag.
- **Ohne Anmeldung bei Claude hält das Team jetzt an** (`BL-708`; Skizze H, Welle S100), mit Exit 42 und dem Satz, was
  zu tun ist. Bisher sprang nach einer abgelaufenen Anmeldung der bezahlte API-Schlüssel ein.
- **Der Installer sieht sich den Prüfbefehl an** (`BL-424`; Skizze H, Welle S100). Nennt `pytest` keinen Ordner oder
  einen, den es nicht gibt, schlägt er den richtigen Befehl vor.
- `team-status` nennt auch den Weg des Architekten (`BL-384`; Skizze H, Welle S100).
- **Ein Update ist schneller** (`BL-685`; Skizze H, Welle S99). Das Kit prüft sich dabei nur noch mit den Tests für die
  Sprache deines Projekts: In einem Projekt in Python dauert es 120 statt 259 Sekunden, in Flutter 210. Auch beim Team mit
  Claude Code laufen die Tests jetzt auf mehrere Prozesse verteilt, wenn `pytest-xdist` da ist.
- **Das Update nennt, was es im Kit nicht mehr gibt** (`BL-700`; Skizze H, Welle S99). Du kannst diese Dateien löschen; das
  Kit tut es nicht selbst.
- **Planen und Prüfen gehen rund doppelt so schnell** (`BL-694`, `BL-693`; Skizze H, Welle S96). Bisher stellte das Kit
  dem Modell eine Frage nach der anderen, und der Rechner wartete. Jetzt fragt es bis zu drei Dinge zugleich, lädt das
  Modell ohne den Teil für Bilder und fährt die Tests nebenher. Auf einer RTX 5080, dieselbe Kaskade: planen 7 statt
  18 Minuten, bauen und prüfen 10,2 statt 17,4. Auch der Berater schreibt doppelt so schnell; fügst du ein Bild
  ein, lädt er den Teil dafür dazu. Einstellen musst du nichts.
- **Eine Kaskade beginnt erst nach der Frage, ob sie von selbst laufen soll** (`BL-637`; Skizze H, Welle S91). Der
  Owner, während eine lief: „Es ist fleißig am werkeln , aber ich glaube ich wurde als Nutzer garnicht mehr gefragt ob
  ich die Kaskade automatisch durchlaufen lassen möchte.“ Der Berater hatte sein A auf eine andere Frage als Freigabe
  genommen, und das Kit ließ es gelten. Jetzt liest das Kit nach, welche Frage beantwortet wurde, und fährt sonst
  nicht.
- **MariaDB von Hand installieren, einrichten, abschalten und löschen** steht im Howto, Abschnitt 2, jede Zeile zum
  Kopieren (`BL-639`; Skizze H, Welle S91).
- **Die README ist vorn halb so lang** (Skizze H, Welle S85). Der Owner, wörtlich: „Du darfst auch die Teamkit
  Dokumentation und vor allem die README.md in der Front nochmals überarbeiten und einkürzen, soweit wie möglich so
  wenig wie nötig.“ Der Teil bis „Mit Claude Code“ hat jetzt rund 190 statt 400 Zeilen: zehn Abzeichen statt
  zwanzig, die Tabelle der Wellen S1 bis S84 ist weg (was jede Welle brachte, steht hier im CHANGELOG und in der
  Übergabe von Skizze H), „Wer was macht“ steckt in der Einleitung, die Stützen ohne Modell und die Befehle sind
  auf das Nötige gekürzt; die Einzelheiten stehen im Howto. Die Zahlen, Pfade und Feld-Kürzel, die
  `kit-readme-pruefen.py` nachrechnet, sind geblieben.
- **Das README ist neu geordnet: das local kit zuerst.** Auf Wunsch des Owners („Ich möchte dass du die
  README.md komplett überarbeitest und aktualisierst, mit Prio auf den lokale Teil.“): Vorn stehen die zwei
  Wege und die sechs Rollen, danach das local kit — was du brauchst, der Schnellstart, eine Kaskade Schritt für
  Schritt bis zum Ausprobieren, der Berater auf Freigabe, was die Stützen nachrechnen, die Befehle, die Wellen
  S1 bis S45 und was belegt ist. Der Weg mit Claude Code, die Begründungen, Aufbau, Rückkanal, Herkunft und
  Grenzen folgen gestrafft; Veraltetes ist nachgezogen (der Berater fährt die Läufe selbst, das Ausprobieren
  nach jeder Kaskade). Im Howto nennt die Übersicht der Kaskade jetzt auch Schritt 7, das Ausprobieren.

- **Der Fahrer sagt, was ein Exit heißt, und hält nach einem Halt an** (`BL-479`; Skizze H, Welle S40).
  Der Hinweis nach einem Lauf nennt die Bedeutung des Exits und ob er der normale Gang ist (nach Bau und Abschluss
  0 und 46, sonst nur 0). Nach einem Halt fährt `werkbank.py fahren` denselben Befehl erst nach einer neuen
  Antwort des Menschen, auch mit Freigabe A. Bisher nannte der Hinweis nur die Zahl.

- **Die Frage zum Selbst-Fahren als Liste** (`BL-478`; Skizze H, Welle S39). `werkbank.py stand` gibt sie
  in vier Zeilen vor: die Frage fett, je Antwort A, B und C eine Zeile. Der Berater stellt sie so, und eine
  Antwort mit Fettschrift zählt wie ein bloßes A. Bisher stand alles in einem Absatz.

- **Die README zeigt beide Wege** (Skizze H, 2026-12-14). Vorn steht jetzt, was der Weg mit Claude Code und
  das local kit je tun und kosten, der Schnellstart nennt `install --lokal` und das Howto, die Wellen S1 bis S35
  stehen als Tabelle statt als Chronik, und unter Betrieb kommen die Befehle und Exit-Zahlen des local kit dazu.
  Das Abzeichen „Lokale Modelle“ steht auf Grün: im Feld gelaufen. Der Owner: „Du darfst jetzt hier im Teamkit
  die README.md analysieren und updaten, die wirkt veraltet.“
- **Das Kit verlangt Python 3.11** (Skizze H, vor Welle S5; Entscheid des
  Owners 2026-12-07, woertlich „Ganzes Kit auf 3.11“). Die Werkbank, die mit
  S5 ins Kit zieht, braucht `tomllib`; gefragt war, ob nur `install --lokal`
  3.11 verlangt — der Owner waehlte einen Mindeststand fuer alles. Die
  Installer beider Bahnen (`finde_python`, `Finde-Python`, der Abgleich der
  konfigurierten Interpreter), `kit-einrichten` beider Bahnen und
  `kit-test.sh` nehmen kein Python unter 3.11 mehr und sagen es; README und
  `doku/einrichtung.md` nennen die Untergrenze. **Fuer Bestandsprojekte:**
  Ist der konfigurierte Interpreter aelter, nennt das naechste Update ihn
  jetzt beim Namen und mit seiner Version („ist Python 3.10 — zu alt“), statt
  zu melden, er antworte nicht — erst Python aktualisieren, dann den Namen
  nachtragen, den das Update nennt. Test: `test_bl354_s5_python_311.py`, am
  Stand davor rot.
- **`team-status` zaehlt das Beutebuch je Merkwort und nennt die
  Agenten-CLI nur, wenn ein Weg sie ruft** (`BL-381`, Abnahmekaskade nach S2;
  mit S3 entschieden). `beutebuch.py count` zaehlte je Status-Text — ein
  erledigter Fund heisst `erledigt (Frank-Fix, <hash>)`, und im Bericht von
  `Feld H` standen 158 Zeilen mit „1“. Jetzt zaehlt es den Teil vor der
  Klammer („erledigt 140, ueberholt 31“); die Klammer bleibt im Buch. Laufen
  Bau und Pruefrollen ueber ihr Programm, entfaellt die Zeile „Agenten-CLI
  des Loops: Version nicht lesbar“; an ihrer Stelle steht, dass kein Weg die
  CLI ruft. Test: `test_bl354_s3_der_zuruf.py`, am Stand davor rot.
- **Nach dem letzten Fix misst die Vollautomatik die volle Suite** (`BL-341`,
  Entscheid: eng geschnitten, die Bauphase nicht). Im Feld trug Franks
  letzter Docs-Commit ein Steuerzeichen, die Suite am HEAD war rot, und der
  Lauf meldete "beendet": Die volle Suite am Phasenende lief nur mit
  `TEAM_SMOKE_TEST_SCHNELL`. Jetzt laeuft sie am Ende der Fix-Phase auch ohne
  ihn, sobald die Fix-Phase committet hat; rot setzt das Gate (Exit 44). Ihr
  Start steht in `.team-logs/fixphase-start` und ueberlebt einen Abbruch, so
  misst auch ein wiederaufgenommener Lauf. Laeuft Franks Suite noch, wartet
  sie bis zur Frist und heisst sonst "NICHT gemessen", nicht rot.

- **Der Abschlussbericht nennt die Dauer der Suite** (`BL-360`, Teil 4): die
  eigene Messung am Phasenende, sonst den juengsten Lauf ueber den
  Zwei-Schritt-Weg, mit Frist — und warnt ab 75 % von
  `TEAM_SMOKE_TEST_TIMEOUT`. Die Warnung stand bisher nur in der
  Selbstpruefung, die ein Lauf mit Promise nie erreicht. Ohne Messung:
  "unbekannt", kein Schaetzwert.

- **Keine Rundenlimit-Warnung nach einem regulaeren Ende** (`BL-376`): Endete
  die Fix-Phase in der letzten erlaubten Runde mit "nichts mehr zu tun",
  warnte der Lauf trotzdem vor dem Limit.

- **Frank nennt die Planstelle, und einen schon gruenen Test fixt er nicht**
  (`BL-351`, Franks Teil). Stellt sein Fix einen Wert um, den der Plan
  festlegt (Abschnitt `## Verträge`), nennt der Commit-Text die Planstelle —
  im Briefing auf der Zeile, die `BL-335` freigegeben hat, und im Prompt. Ist
  der Reproducer ohne Fix schon gruen, traegt die Praemisse des Funds nicht:
  Frank fixt nicht und geht ueber den Ausgang aus `BL-372` an den Menschen.
  Offen bleibt die Gegenprobe als Mechanik, ein eigener Schritt.

- **Wohin ein Fund gehoert, den Frank nicht fixen kann oder nicht fixen
  darf — drei Faelle in der Regeldatei** (`BL-351` Regeltext, `BL-368`,
  `BL-372` Teil 1; Entscheide des Owners vom 2026-12-04). Punkt 3 des
  Beutezug-Dreisatzes: Behauptet ein Fund, was ein Fremdsystem tut, das im
  Loop niemand starten darf, und hat der Plan es gemessen, zitiert er die
  Planstelle und sagt, warum die Messung nicht traegt — im Feld halbierte
  Franks Fix sonst eine gemessene Grenze. Das Ausschlusskriterium kennt zwei
  Faelle mehr: Ein Fund, der einen Wert aus den Vertraegen des Plans
  umstellt, geht an den Architekten; einer, dessen Fix einen Entscheid oder
  einen Lauf braucht, den nur der Mensch liefern kann, bleibt `offen` und
  nennt in der Stand-Zeile, was fehlt. Jeder ausgehaertete Plan traegt dafuer
  einen Abschnitt `## Verträge` (Planungsregel 2, Briefing des Architekten).
  Der Reproducer einer Testluecke ist der rote Test der fehlenden
  Zusicherung, nie der schon erweiterte gruene (Regeldatei und beide
  Red-Team-Briefings, zeilenneutral). `beutebuch.py lint` fragt nach, wenn
  ein Fund auf `an Frank übergeben` in seiner Reproducer- oder Stand-Zeile
  von einem Entscheid, einer Probe, dem Stakeholder oder etwas Noetigem
  spricht — ein Hinweis, der nicht sperrt. Je Regel eine NORM-Zeile im
  Regel-Inventar. Tests: `test_bl351_368_372_wohin_ein_fund_gehoert.py`.

- **Frank probt einen zentralen Wert auch, wenn sein Fix ihn einfuehrt —
  und Rot ist der Beleg** (`BL-335`, Entscheid des Owners). Sein Absatz
  verlangte die Gegenprobe nur fuer einen Fix, der einen Wert aendert, und
  dazu eine gruene Suite; beides widersprach der Regel aus `BL-167`, die rote
  Stellen zaehlt. Im Feld fixte Frank zweimal in Folge mit einer neuen Grenze
  ohne Probe. Jetzt: einfuehren oder aendern, je fremdem Wert die roten Tests
  im Commit-Text; sind es nicht mehr als die `grep`-Treffer, schreibt er den
  Test, der den Wert haelt, oder nennt die Luecke. Sechs statt sieben Zeilen.
  Ralph zieht zeilenneutral mit („je Wert die roten Tests gezaehlt" statt
  „beide Male gruen"). Zwei NORM-Zeilen fuer Frank im Regel-Inventar —
  `8c79d5a` hatte den Absatz aus `BL-167` still gestrichen, das Archiv
  behauptete ihn trotzdem; dort ist es richtiggestellt. Tests in `test_bl49`
  und `test_bl165`.

- **Die Gegenprobe des Architekten hat einen Gegenstand, die Mutationsprobe
  eine Vorbedingung** (`BL-340` Teil A). Die Gegenprobe gilt dem
  Reproducer-Fall und den neuen Faellen; ein angepasster Bestandstest darf vor
  dem Fix begruendet gruen sein, denn der Reproducer darf in einer
  Bestandsdatei liegen (`BL-216`). Die Mutationsprobe laeuft erst auf einer
  Suite, die am HEAD gruen ist. Test in `test_bl219`. Teil B, die Abnahme als
  Phase, kommt im Strang von Skizze H.

- **Auch was die Sitzung vererbt, gehoert zur Umgebung** (`BL-353`, der
  Satz). Die Verifikationskette der Regeldatei kannte nur Umgebung, die ein
  Befehl setzt. Unter Windows erbt jeder Befehl aus dem Bash-Werkzeug einer
  Agentensitzung eine Konsole mit abgeschaltetem Strg+C; im Feld war die
  Suite in jedem Rollenlauf gruen und im Terminal des Menschen rot. Mit
  NORM-Zeile.

- **Ohne Red-Team-Fokus startet die Vollautomatik nicht mehr**, sobald die
  Sweeps anstehen (`BL-336`). Bisher sagte sie es erst im Abschlussbericht,
  und beide Sweeps liefen mit dem Grundauftrag an den Naehten des Plans
  vorbei. Bewusst ohne Fokus: `TEAM_REDTEAM_OHNE_FOKUS=1`. Wer nur die
  Fix-Phase faehrt, braucht keinen.

- **Der Architekt bucht seine Aushaertung selbst, bevor er die
  Scharfschalt-Sequenz ausgibt** (`BL-356`). Die Sequenz an den Menschen
  traegt keine Platzhalter mehr; ein `<USD>` oder `<zeit>` darin brach in
  pwsh den ganzen eingefuegten Block, und der Mensch kannte die Werte ohnehin
  nicht. Regel 4 der Regeldatei, das Briefing und `TEAM.md` sagen es; ein
  Waechter haelt die kopierfertigen Bloecke des Briefings frei von einem `<`
  ausserhalb von Anfuehrungszeichen.

- **Die Preistabelle trifft eine Modell-ID nur noch exakt** (`BL-339`).
  Bisher gewann der laengste Praefix, und jede neue Unterversion erbte still
  den Satz ihrer Vorgaengerin. Jetzt zaehlen nur die ID selbst und Endungen,
  die keine neue Version sind (Datum, Bedrock-Version, `[1m]`); eine neue
  Unterversion ist laut unbekannt. Beim Bau an der Preisseite gesehen und
  eingetragen: Claude Fable 5.2 und Mythos 5.2 (8,00 USD, Cache-Lesen zum
  0,025-Fachen) liefen bis dahin still als Fable/Mythos 5.

- **Bei Exit 2 druckt `sitzung-messen` keine Buchungszeile mehr**
  (`BL-334`, `BL-371`). Exit 2 heisst "nicht buchen" — ungeeichte
  Preistabelle oder Token eines Modells ohne Preis. Statt `Buchen:` steht
  dann "NICHT buchen" mit dem Grund; vorher widersprachen sich Ausgabe und
  Exit-Code. Briefing, `TEAM.md` und FAQ sagen: Ob gebucht wird, sagt die
  Schlusszeile.

- **Der Prompt nennt, wie lange die Suite zuletzt lief** (`BL-360` Teil 3,
  `Feld H`, beide Bahnen). Eine Rolle konnte bisher nicht vorher waehlen
  zwischen Vordergrund und Zwei-Schritt-Weg: Der Prompt nannte die Frist,
  nicht die Dauer — im Feld verlor Frank viermal zehn Minuten im Vordergrund.
  Neu ist `team/tools/smoke_warten.py dauer` (die Sekunden des juengsten
  abgeschlossenen Laufs, Start aus der Kennung, Ende aus der `.rc`).
  `SMOKE_ZEILE` und `SMOKE_SUFFIX` nennen die Zahl, ohne Messung
  "unbekannt"; lag sie ueber der Frist, steht der Zwei-Schritt-Weg vorn statt
  nach dem Vordergrund-Satz. `team_smoke_auffrischen` baut die Zeilen je
  Stufe neu. Die Warnung im Abschlussbericht (Teil 4) kommt mit `BL-341`.

- **Der Abschlussbericht sagt, was im Lauf war** (`BL-250`, `BL-254`,
  `BL-259`, `BL-240`, `BL-299`, beide Bahnen). Je Angreifer die Fokus-Lage
  (ein verfallener Fokus war nur eine Logzeile mitten im Lauf), die
  Abdeckungszeilen der Sweeps, die Maengel des Beutebuch-Lints, der nach jeder
  Rolle mit Schreibrecht laeuft, die Zahl der Funde auf `offen`, die die
  Fix-Phase nicht sieht — und Betrag und Turn-Aufzaehlung ueber dieselbe
  Menge (alle Rollen dieses Laufs), dazu eine Zeile fuer die ganze Kaskade.
  Ein Fokus, der wortgleich zu einem anderen Plan gehoert, wird laut
  (`BL-284` (3)).

- **Lauf-Deckel: Default 50 statt 15 USD** (`BL-304`, Entscheid des Owners).
  Seit die Rollen 20/40 USD duerfen (`BL-286`), lag der Lauf-Deckel UNTER dem
  Soft-Cap einer Rolle — ein teurer Einzelaufruf stiess zuerst an ihn. Jetzt
  begrenzt der Rollen-Cap den Aufruf und der Lauf-Deckel die Summe. Geaendert
  in Voll- und Halbautomatik beider Bahnen, den Installer-Meldungen,
  `TEAM.md`, der Regeldatei-Vorlage und dem Architekten-Briefing.

- **Laufzeit-Ausgaben nennen Kit-Nummern als `Kit-BL-<N>`** (`BL-235`,
  gemeldet aus `Feld B`). Ein Abbruchbericht mit `(BL-41)` fuehrte im
  Feldprojekt zum eigenen, voellig anderen `BL-41`. 155 Stellen in
  Bibliotheken, Entrypoints, Sweep-Skripten und Python-Werkzeugen; Kommentare
  bleiben, wie sie sind.

- **Die Fundvorlage traegt eine `Stand`-Zeile am Kopf** (`BL-277`, gemeldet
  aus `Feld B`). Ein Fundblock waechst nach unten und wird von oben gelesen —
  eine Kaskade wurde im Feld auf einem veralteten Kopf geplant.
  `beutebuch.py set` zieht die Zeile bei jedem Statuswechsel mit, `lint` weist
  auf eine Stand-Zeile hin, die aelter ist als der juengste datierte Nachtrag.

- **Der Sweep quittiert, was er geprueft hat** (`BL-299`, gemeldet aus
  `Feld E`). Bei nummerierten Fokus-Punkten verlangt der Prompt eine
  Abdeckungszeile je Punkt (`ABDECKUNG <Nr>: …`) in der Abschlussantwort.

- **`zitat_lint.py` kennt Fund- und Aktenzitate und zaehlt Rueckblicke nur
  noch** (`BL-234`, `BL-282`, beide `Feld B`). `HM-` und `AX-` werden gegen das
  Beutebuch geprueft (eine Akte ueber den Fund ihrer Kopfzeile); Treffer in
  Abschlussprotokollen und Archiven stehen als Zahl da und aendern den Exit
  nicht.

- **`ledger-pruefen` sieht eine ganz ausgefallene Kaskade** (`BL-280`,
  gemeldet aus `Feld B`). Neue Pruefung P4: Plandatei und Rohlogs im
  Zeitfenster, aber keine Ledger-Zeile, ist eine Warnung samt Befehl zum
  Nachholen.

- **Beutezug-Dreisatz Punkt 3 praezisiert** (`BL-289`). Im Loop-Sweep darf das
  Red Team nur den Smoke-Test starten; ein Befehlsergebnis, das es nicht
  ausgefuehrt hat, steht als ERWARTUNG im Fund, nie als Beobachtung. Die erste
  Fassung verlangte das Ausfuehren auch dort, wo es nicht erlaubt ist.

- **Das Architekten-Briefing: Kostenabschluss zuerst, Befehle in der Bahn des
  Menschen, Dateien statt Punkte** (`BL-291`, `BL-284`, `BL-294`, `BL-293`,
  gemeldet aus `Feld F` und `Feld E`). Die Scharfschalt-Sequenz beginnt jetzt
  mit dem Kostenabschluss DIESER Sitzung — vor dem Start: Läuft die
  Vollautomatik erst, schreibt jeder Rollen-Lauf sein Transkript in dieselbe
  Ablage, und im Feld fielen so die Planungskosten weg. Die Sequenz steht in
  der Bahn, in der der Mensch arbeitet (bash `./x.sh`, pwsh `.\x.cmd` samt
  `Remove-Item Env:VAR`, damit kein Fokus und kein Deckel in der Sitzung
  stehen bleibt), Python heißt `{{PYTHON}}`. Die Kopplungsgrenze zählt die
  **Bestandsdateien**, die eine Stufe ändern muss, nicht die Aufzählungspunkte
  (im Feld: drei Punkte, acht Dateien, 7,70 USD gegen 1,88 im Median). Und
  das Briefing nennt beide Notizen von `--architekt-abschluss` — ohne die
  vierte trägt die teuerste Ledger-Zeile drei Wörter Prosa. Offen bleibt aus
  `BL-284`, dass `vollautomatik` einen Fokus erkennt, der zu einem anderen
  Plan gehört.

- **Beutezug-Dreisatz Punkt 3: Auch ein behauptetes Befehlsergebnis wird
  belegt** (`BL-289`, gemeldet aus `Feld F`). Harry meldete einen roten Test,
  ohne ihn auszuführen; der Test war grün, Frank baute trotzdem eine
  Absicherung (1,42 USD, 44 Turns), der Architekt musste den Fund widerlegen.
  Punkt 3 verlangte den Beleg bisher nur für das Laufzeitverhalten einer
  Sprachkonstruktion. Jetzt auch für das Ergebnis eines Befehls: ausführen
  und die Ausgabe zitieren — in beiden Red-Team-Briefings und in der
  Regeldatei-Vorlage.
  `beutebuch.py lint` gibt dazu einen **Hinweis**, wenn ein offener Fund einen
  Testbefehl nennt, aber keine Ausgabe zitiert. Der Hinweis ändert den Exit
  nicht und sperrt Frank nicht.

- **Warnung, wenn der Hard-Cap nicht über dem Soft-Cap liegt** (`BL-297`,
  gemeldet aus `Feld E`, beide Bahnen). `team_budget_check` prüft den
  Hard-Cap nur, wenn er über dem Soft-Cap liegt; wer nur den Soft-Cap hob,
  nahm Frank und Axel still den harten Abbruch. Die Bibliothek warnt beim
  Laden, die Regeldatei-Vorlage nennt die Kopplung.

- **Budget-Defaults der Rollen 20/40 statt 5/10 USD** (`BL-286`, Entscheid
  des Owners). Soft-Cap `TEAM_ROLE_BUDGET_USD` 20, Hard-Cap
  `TEAM_ROLE_HARDCAP_USD` 40 — in beiden Bibliotheken, beiden
  Konfigurationsvorlagen und der Regeldatei-Vorlage. Zu tiefe Caps werfen
  bezahlte Arbeit weg (`HM-32`). **Die Folge ist benannt:** Der Soft-Cap
  liegt jetzt über dem Default des Lauf-Deckels (`TEAM_BUDGET_USD`, 15); ohne
  Budget-Empfehlung im Plan stoppt einen teuren Aufruf von Ralph, Harry oder
  Marv in der Regel der Lauf-Deckel. Bestehende Projekte behalten ihre Werte
  in `team.config.*`.

- **Die Plan-Gegenprobe aus `BL-220` hielt die Kaskadennummer gegen den Plan
  des ARBEITSVERZEICHNISSES statt gegen den des Projekts, dessen Ledger
  geschrieben wird** (`BL-226`, gemeldet aus dem Feld beim ersten `--update`
  nach der Auslieferung). Im Zielprojekt fielen daraufhin **25 Testfälle aus
  sieben Dateien** — keiner davon hat mit `BL-220` zu tun: Sie buchen in ein
  Wegwerf-Ledger unter `/tmp` und übergeben die Kaskadennummer ihres Szenarios
  (1, 3, 16), gegengehalten wurde der Plan des Projekts (13), in dem pytest
  zufällig lief.

  Der Plan gehört zu dem Projekt, dessen Ledger geschrieben wird. Gelesen wird
  er jetzt aus dem **Verzeichnis des Ledgers**; liegt das woanders, gibt es
  keinen Sollwert und damit keine Gegenprobe. Die Zusicherung aus `BL-220`
  bleibt vollständig: Im echten Closeout liegt `.budget-ledger` neben
  `.ralph-plan` — mit absolutem wie mit relativem `--pfad`, beides als eigener
  Fall abgesichert.

  **Die zweite Hälfte wiegt schwerer, und sie ist der eigentliche Ertrag.**
  `kit-test.sh` installiert in ein **frisches** Wegwerf-Repo: keine
  `.ralph-plan`, kein `.ralph-state`, kein gewachsenes Ledger — also genau die
  Zustände nicht, in denen ein Feldprojekt jeden Tag steht. Jeder Fix, der
  Projektzustand liest, war damit strukturell ungeprüft: in der Installation
  grün, im Feld rot. Schritt 4 fährt die Suite deshalb **ein zweites Mal**, mit
  gesetztem `.ralph-plan` und `.ralph-state`. Geprüft wird die Gattung — »die
  Suite in einem Projekt, das Zustand hat« —, nicht dieser eine Fall.

  Regressionstest `test_bl226_der_plan_gehoert_zum_ledger.py`, **8 Fälle**.
  Gegenprobe an der echten Feldlage gefahren: In einer Installation mit
  `.ralph-plan` auf Kaskade 13 fallen gegen die ausgelieferte Fassung exakt die
  25 gemeldeten Fälle, gegen die neue keiner.

- **Vier Zahlen in der Doku standen falsch, und drei grüne Wächter hatten
  recht** (`BL-225`). Gefunden auf die Frage *„ist die Doku aktuell?"* — also
  durch Nachmessen, nicht durch einen roten Lauf. Die Wächter decken das
  README, die Regeln und die Zitate; **daneben** lag Folgendes:
  `doku/einrichtung.md` nannte in der Übersichtstabelle ganz oben **136
  Dateien**, der Installer schreibt **189**. *„statt 29 Entrypoints"* stand in
  README und Anleitung; an drei frischen Installationen gemessen sind es
  **30** — `kit-melden` kam mit `BL-153` dazu, die Zahl nicht mit. Und der
  Deckungsgrad des pwsh-Selbsttests (*„6 von 11 Stufen und 15 von 127
  Prüfungen"*) stand zweimal da, während `kit-test.ps1` inzwischen **9** Stufen
  fährt — sein eigener Kommentarkopf sagt das sogar.

  **Der Wächter deckt jetzt eine Stelle mehr — genau eine.** Die Dateizahl wird
  auch in `doku/einrichtung.md` geprüft, und die Meldung nennt die **Datei**:
  Ohne den Namen sucht man im README und findet dort eine richtige Zahl. Ein
  falscher Wert ist rot, eine fehlende Zusicherung nicht (`BL-198`).
  **Absichtlich nicht mitgeprüft** werden dort die Testzahlen — der Belegstand
  nennt historische (*„160 der 487 Tests fielen"*), und ein Wächter, der an
  einer richtigen Stelle rot schlägt, wird abgeschaltet statt befolgt
  (`BL-14`). Ein eigener Fall hält fest, dass die Prüfliste nicht wächst, ohne
  dass jemand hinsieht.

  **Eine Angabe ist ersatzlos entfallen, und das ist Absicht:** Wie viele
  Einzelprüfungen `kit-test.ps1` fährt, steht nicht mehr da. Messen ließe sich
  das nur auf einer Maschine mit PowerShell 7. Was bleibt, ist nachprüfbar: 9
  eigene Stufen, davon 7 der 11 von `kit-test.sh`, und die vier fehlenden
  **beim Namen** — Bestandseinzug, Regel-Inventar, Einrichtungsroutine,
  Installer-Gleichstand. Lieber eine Angabe weniger als eine erfundene.

  Regressionstest `test_bl225_dateizahl_in_der_anleitung.py`, **8 Fälle**;
  mit geleerter Prüfliste fallen 3, die fünf grünen sind die Gegenrichtungen.

- **`kit-readme-pruefen.py` rechnet zwei Zahlen mehr nach** (`BL-224`) — die
  Zahl der **offenen** Backlog-Einträge und die Spanne der **Feld-Kürzel**.
  Beide standen am 2026-09-03 falsch da, beide sind aus dem Repo ableitbar,
  und beide hingen an niemandem: Das README nannte *vier* offene Einträge
  (offen waren fünf), und die Spanne der Feld-Kürzel endete an drei Stellen
  bei `Feld D`, obwohl `Feld E` seit dem 2026-08-24 zwei Kaskaden gefahren hat.

  **Der bewusst getragene Preis, gleich am eigenen Text eingetreten:** Eine
  Spanne in der Schreibweise „Feld A … Feld N", beide Kürzel in Backticks,
  gilt im lebenden Teil **immer** als Behauptung über den heutigen Vorrat —
  auch in einem Rückblick. Dieser Absatz
  hier hat den Wächter beim ersten Lauf selbst rot gemacht. Die Auflösung ist
  nicht, den Wächter aufzuweichen (dann müsste er raten, was gemeint ist),
  sondern den Rückblick auszuschreiben: *endete bei `Feld D`* statt der
  Spannenform.

  **Die Offen-Zahl kommt aus der Statusspalte, nicht aus der Zeilenzahl.** In
  `plans/backlog.md` stehen auch abgetragene Zeilen, die noch nicht ins Archiv
  verschoben sind — am Fundtag 13 von 18. Gelesen wird das **Merkwort** am
  Anfang der Zelle (`offen`, `teilweise`, `erledigt`); `teilweise` zählt als
  offen. **Warum nicht die Prosa:** Ein `"offen" in zelle` zählt jede Zelle
  mit, die das Wort irgendwo erwähnt, und drei Zellen begannen mit „Befund 1
  erledigt …, Befund 2 bleibt offen". Solche Zellen meldet der Prüfer jetzt
  **namentlich als unentscheidbar**, statt zu raten (`BL-160`) — und behauptet
  die Zahl dann auch nicht (`BL-198`). Die Konvention steht im **Backlog-Kopf**:
  Eine Formvorschrift, die nur im Prüfer steht, findet erst, wer rot geworden
  ist.

  **Kein neuer Schalter — und das ist die Doppelbahn-Zusicherung.** Wie die
  Archivzahl seit `BL-198` misst der Prüfer beide Werte selbst. Damit erben
  `kit-test.sh` **und** `kit-test.ps1` die Prüfung, ohne dass eine Bahn
  nachgezogen werden muss; ein Schalter wäre genau die Drift, die `BL-208`
  aufgedeckt hat.

  **Der erste scharfe Lauf hat die Regel selbst geschärft.** Der Wächter schlug
  im CHANGELOG an — in einer **abgeschlossenen Version**, wo der Satz den Stand
  von damals beschreibt. Eine geschnittene Version ist eingefroren wie das
  Backlog-Archiv; ein Wächter, der verlangt, Historie umzuschreiben, wird
  abgeschaltet statt befolgt (`BL-14`). Geprüft wird deshalb nur der **lebende**
  Teil des CHANGELOG (Kopf und `[Unreleased]`), das Archiv gar nicht. Drei echte
  Funde blieben, alle behoben.

  Regressionstest `test_bl224_offene_eintraege_und_feldkuerzel.py`, **17 Fälle**
  gegen ein Mini-Kit im tmp-Verzeichnis — ein Test am echten Backlog könnte die
  Regel nur bestätigen, indem er ihn verstümmelt. Gegenprobe gefahren: gegen den
  alten Stand fallen 11 von 16 der ursprünglichen Fälle; die fünf grünen sind
  die Gegenrichtungen, der siebzehnte hält den Entscheid von oben fest.

- **Der README-Kopf nennt drei Stränge, die beschlossen und nicht gebaut sind**
  (Entscheid des Owners, 2026-09-03). Die Abzeichen `Agenten-CLI`, `Sprachen`
  und `Binary` stehen jetzt auf *Claude Code, Codex* · *Deutsch, Englisch
  geplant* · *in Planung* — **alle drei in Orange**, also nach dem Farbcode
  dieses README *gewollt, aber nicht abgenommen*. `Binary` war bis hierher rot
  und mit „nicht geplant" begründet.

  **Der Grund, warum das mehr ist als drei geänderte Bilder:** Ein Abzeichen
  ohne Adresse ist eine Ankündigung. Jeder der drei Stränge hat deshalb im
  selben Zug eine **Roadmap-Skizze mit den Fragen bekommen, die vor dem Bauen
  zu entscheiden sind** (`plans/roadmap-skizzen.md`, Skizzen E, F und G) — beim
  Binary die Frage, ob es dem Grundsatz „jede Datei liegt lesbar daneben"
  widerspricht; bei Codex der Name von `TEAM_CLAUDE_BIN`, die Kostenmeldung
  einer fremden CLI und das Abnahmekriterium; bei der englischen Fassung die
  Kopplungen, die die Übersetzung teuer machen (das Regel-Inventar zitiert
  **wörtlich** und wird zeichengenau geprüft).

  Und die unbequeme Hälfte steht ausdrücklich dabei, im README wie in
  `anhang-a.md` A.11 und `doku/einrichtung.md`: **Für Codex gibt es im Kit bis
  heute keine Zeile Code** — kein Aufrufpfad, keine Ergebnis-Auswertung, kein
  Kostenfeld, kein Test. Das Abzeichen nennt den beschlossenen nächsten
  Schritt, nicht einen Zustand; genau dafür gibt es die Farbe Orange.

- **Die Grenze „Noch nie gelaufen: Axel" war falsch und ist ersetzt.** Sie
  behauptete, der Forensiker habe in keinem Feld eine Ledgerzeile und sei
  „getestet, aber nicht im Feld belegt". Tatsächlich hat die Rolle Fälle
  gelöst — in der Alpha-Phase des Kits und seither in Projekten mit
  installiertem Team. Was fehlt, ist nicht der Lauf, sondern der **Beleg in der
  Form, die dieses README sonst verlangt**: eine Zeile in der Herkunftstabelle,
  ein Datum, eine nachrechenbare Ledgerzeile.

  **Warum die Zeile trotzdem unter *Grenzen* bleibt, statt zu verschwinden:**
  Der Farbcode misst nicht, was der Autor weiß, sondern was ein Leser
  nachprüfen kann. Die Rolle steht deshalb neu auf 🟡 statt auf „nie gelaufen",
  mit dem Weg nach 🟢 daneben — ein Feld, das seinen Axel-Einsatz mit Kaskade,
  Datum und Ledgerzeile meldet. Eine falsche Grenze ist teurer als eine harte:
  Sie erzieht dazu, den ganzen Abschnitt für Koketterie zu halten.

- **Drei Zahlen und eine Tabelle im README waren verrottet** — gefunden beim
  Pflegen, nicht von einem Wächter. `Offen sind 4 Einträge` stand gegen fünf
  offene Zeilen im Backlog (und nennt sie jetzt einzeln, mit dem Unterschied
  zwischen *wartet auf eine Entscheidung* und *wartet auf Bauarbeit*); die
  Feldbreite unter *Grenzen* kannte `Feld D` und `Feld E` nicht, obwohl beide
  Kaskaden gefahren haben; der CHANGELOG-Kopf führte die Kürzel bis `Feld D`;
  und in der Herkunftstabelle **zerriss eine Leerzeile die Tabelle vor der
  `Feld E`-Zeile**, sodass die Zeile als eigene Einzeiler-Tabelle rendert und
  der Folgeabsatz an ihr klebt.

  **Die Lehre gehört zu `BL-198`:** Der README-Wächter prüft die Gattungen, die
  er kennt — Testfälle, Testdateien, installierte Dateien, Archivzahl,
  BL-Spanne. Die Zahl der **offenen** Einträge gehört nicht dazu, und die
  Feldkürzel auch nicht. Beides ist nachrechenbar (`grep -c '^| BL-'` gegen die
  Statusspalte), beides wäre eine Wächterzeile wert.

- **Der Rückkanal trennt jetzt zwei Rollen — und `senden` sagt es selbst**
  (`BL-187`, Entscheid des Owners 2026-08-26). Ein **fremder** Kit-Nutzer
  sendet einen Pull Request; der **Owner** legt die Meldung ins lokal liegende
  Repo und schreibt dort eine `BL-n`-Zeile. Ein PR gegen das eigene Repo hieße,
  die eigene Meldung zu reviewen und zu mergen — und ohne die Unterscheidung
  erzeugt jedes Feldprojekt des Owners Zweige, PRs und Issues am eigenen Repo:
  eine Vorgangs-Historie, die keine Vorgänge abbildet.

  `senden` prüft das GitHub-Konto gegen den Repo-Eigentümer, bricht ab und
  nennt den richtigen Weg — **vor** der Bestätigungsfrage. Vorher kannte das
  Werkzeug denselben Fall bereits und nutzte ihn nur, um den Fork zu
  überspringen: Es lief **sehenden Auges** in den falschen Weg. Zwei Fallen
  sind eigens geschlossen: Antwortet `gh` nicht, wird **niemand** zum
  Eigentümer erklärt, und eine **leere** Antwort gilt nicht als Treffer.

  Die Rollen stehen jetzt in Briefing, `bootstrap/TEAM.md`,
  `bootstrap/CLAUDE.md.vorlage`, `bootstrap/backlog.md` und
  `plans/meldungen/README.md` — jeweils mit dem Grund daneben.

- **Fünf Regeln, die es längst gab — nur nicht dort, wo sie gebraucht werden.**
  Gemeinsamer Nenner: Jede war im Code, in einem Test, im Archiv oder im
  Kommentarkopf sauber festgehalten, also ausschließlich an Orten, die der
  Mensch im Zielprojekt nicht liest.

  - **Die Sitzungs-Invariante hat zwei Hälften, `TEAM.md` nannte keine**
    (`BL-165`). *Jede interaktive Sitzung bucht genau einmal — zweimal zählt
    doppelt, keinmal ist unwiederbringlich verloren.* `BL-116` löste die eine
    Hälfte; die andere war **nirgends** dokumentiert: `sitzung-messen` liest
    das zuletzt geänderte Transkript, also die *laufende* Sitzung. Eine
    Sitzung, die nicht bucht, wird deshalb **nie** gemessen — die Kosten sind
    nicht „später fällig", sie sind weg. **Der Kit-eigene Rat erzeugte die
    Lücke, die er nicht benannte:** „nach einem gebuchten Closeout eine neue
    Sitzung für die nächste Kaskade" — wer dem folgt, plant K(N+1) in einer
    Sitzung, die selbst nichts bucht. Die Invariante steht jetzt im
    Kosten-Abschnitt, der Messumfang ist offengelegt, und das Briefing nennt
    den Fall samt Befehl.
  - **`team-status --watch` stand in keiner Bedienanleitung** (`BL-183`). Der
    Anlass, wörtlich: *„Ich sehe wieder kein Monitoring, das ist weil ich noch
    kein Update vom Kit herausgefahren habe, korrekt?"* — die Vermutung war
    falsch. **Es fehlte nichts, es war nur nicht auffindbar.** Jetzt in der
    Befehlstabelle, mit dem, was `--watch` **nicht** kann: neu zeichnen statt
    anhängen.
  - **`TEAM.md` verwies auf ein Werkzeug, das der Leser nicht hat**
    (`BL-164`). `team-auth-setup.sh` liegt nur im Kit; wer es nicht findet,
    greift zu genau dem `export`, vor dem der Absatz zwei Zeilen darüber warnt
    — der Verweis leitete ins **Gegenteil** seiner Absicht. Jetzt steht der
    **Handweg zuerst** (drei Zeilen, keine Voraussetzung), das Skript danach
    mit vollem Fundort. Merksatz: *Ein Dokument, das ein Werkzeug nennt, das
    der Leser nicht hat, muss den Weg ohne dieses Werkzeug zeigen.*
  - **Die Gegenprobe für zentrale Werte nannte keinen Zeitpunkt** (`BL-167`)
    — und prüfte deshalb zuverlässig nichts. In der **einführenden** Stufe ist
    sie wertlos, solange kein Verbraucher existiert, meldet aber grün. Die
    Regel nennt jetzt den Zeitpunkt und ein nachprüfbares Kriterium:
    **weniger oder gleich viele rote Stellen als Textsuch-Fundstellen heißt,
    dass nichts geprüft wurde.** Gemessen: erst 2 rote Stellen gegen 2
    grep-Treffer, nachgeholt 11 rote in 7 Dateien, darunter drei, die die
    Textsuche gar nicht nennt.
  - **`{{SMOKE_TEST}}` stand auch in Ralphs eisernen Grenzen** (`BL-170`) —
    **in Backticks**, also in der Auszeichnung, an der eine ausführende
    Instanz einen Befehl erkennt, und im selben Prompt sagte `SMOKE_ZEILE`
    daneben das Gegenteil. Neu ist `{{SMOKE_TEST_GRENZE}}`, das den **ganzen
    Satz** trägt: mit Smoke-Test in Backticks, ohne einen als Prosa. Gefüllt
    in allen drei Routinen (`install.ps1` und **beide** von `install.sh`).

- **Der Red-Team-Fokus verdrängte den Grundauftrag, statt ihn zu ergänzen**
  (`BL-172`, gemeldet von `Feld E`). `harry`/`marv` setzten den Auftrag über
  die Kette `${TEAM_REDTEAM_FOCUS:-${TEAM_REDTEAM_AUFTRAG_*:-…}}` — ein
  gesetzter Fokus **ersetzte** den Grundauftrag. Weil die Regel einen Fokus
  bei **jeder** Kaskade verlangt, griff der Grundauftrag **nie**:
  `TEAM_REDTEAM_AUFTRAG_*` war strukturell tot, obwohl der Kommentar in
  `team.config.*` das Ausfüllen ausdrücklich empfiehlt und mit einem Feldfall
  belegt.

  Die beiden tragen verschiedene Zeiträume — der Grundauftrag, was sich
  *nicht* pro Kaskade ändert, der Fokus, was *diese* Kaskade berührt. Beides
  zugleich zu brauchen ist der Normalfall.

  **Der Fix sitzt an einer der zwei Stellen, nicht an beiden:** Die
  Scope-Zeile (*wo* geprüft wird) **ersetzt weiterhin** — ein Fokus schneidet
  den Umfang bewusst zu. Der Auftrag (*worauf* geachtet wird) verkettet. Beide
  stehen jetzt nebeneinander in `redteam.sh`/`redteam.ps1`, mit der Begründung
  dazwischen. **Der Schaden war leise:** Der Sweep läuft, findet etwas, und
  niemand sieht, dass die dauerhafte Kenntnis der Angriffsfläche in diesem
  Lauf gar nicht im Prompt stand.

- **Ein übersteuertes `TEAM_BUDGET_USD` verwarf die Plan-Empfehlung still**
  (`BL-185`, gemeldet von `Feld B`). Gemeldet wurde nur, wenn eine Empfehlung
  den Deckel **anhebt**. Im Feld empfahl der Plan 34, gefahren wurde mit
  **26** — dem Wert der Vorkaskade, der in derselben interaktiven Shell
  weiterlebte. **Die falsche Zahl war nirgends zu sehen.** Folgenlos blieb es
  nur, weil der Lauf unter beiden Deckeln blieb; ein 8 USD zu tiefer Deckel
  bricht mitten in der Fixphase ab und rollt bezahlte Arbeit zurück
  (`BL-32`-Muster).

  Der Mensch behält den Vorrang — er erfährt jetzt nur, dass er ihn ausübt,
  samt dem Verdacht, der im Feld zutraf: *Die Empfehlung altert mit dem Plan,
  die Umgebungsvariable nicht.* Still bleibt es, wo nichts abweicht.

### Fixed

- **Auch am nächsten Tag weiß der Berater, welchen Entwurf du gewählt hast** (`BL-838`; Skizze H, Welle S136). Wolltest
  du ihn in einem neuen Gespräch noch fürs Handy sehen, suchte er bei den Handy-Apps und schlug einen Webserver vor.
  Jetzt sagt ihm der Stand, welcher es ist und dass das Kit ihn vor dem Bau noch anders zeichnen kann. Willst du ihn nur
  noch einmal ansehen, öffnet er ihn gleich.
- **Hält eine Kaskade gleich beim Start an, weiß der Berater, warum** (`BL-839`; Skizze H, Welle S136). Der Grund stand
  bisher nur im Terminal. Er suchte sieben Minuten danach und schrieb dir dann nichts; jetzt sagt er dir, was ihn
  anhielt und was hilft.
- **Ein Entwurf zeigt die ganze Seite und füllt das Bild** (`BL-835`; Skizze H, Welle S135). Bei wenig Text blieb manchmal
  ein Drittel leer, bei viel Text fehlte hin und wieder der letzte Abschnitt.
- **Nach einem Update sagt der Berater schnell und klar, wie es weitergeht** (`BL-834`; Skizze H, Welle S135). Musste er
  vorher einen alten Plan wegräumen, dachte er danach manchmal anderthalb Minuten im Kreis und gab dir dann einen Befehl,
  den er selbst hätte fahren sollen. Jetzt kommt seine Frage mit A, B und C nach ein paar Sekunden.
- **Der Berater bleibt dir keine Antwort schuldig** (`BL-837`; Skizze H, Welle S135). Selten dachte er lange nach und
  schrieb dann nichts. Jetzt merkt es das Kit und fragt ihn gleich noch einmal.
- **Ein Projekt mit Tests, aber ohne alte Pläne, bekommt die richtige Nummer** (`BL-836`; Skizze H, Welle S135). Bisher fing
  das Kit bei Kaskade 1 an, und erst nach dem Plan fiel auf, dass es deren Tests schon gab.
- **Willst du dunkel, zeichnet das Kit dunkel** (`BL-823`; Skizze H, Welle S135). In einem Feldprojekt kam eine ganze Runde
  hell. Jetzt sieht das Kit vor dem Zeichnen nach und lässt den Auftrag neu schreiben, wenn der Grund nicht passt.
- **Der Strom für Entwürfe zählt zur richtigen Kaskade** (`BL-824`; Skizze H, Welle S135). Bisher stand er bei der davor,
  denn gezeichnet wird, bevor der neue Auftrag da ist.
- **Ein Plan scheitert nicht mehr an der Reihenfolge seiner Stufen** (`BL-814`, `BL-815`; Skizze H, Welle S134). Nahm
  eine Stufe einen Knopf von der Seite, und erst eine spätere hörte auf, ihn zu suchen, startete die Seite dazwischen
  nicht. Der Plan hielt zweimal an und nannte vierundzwanzig rote Tests, aber nicht den Grund. Jetzt probiert das Kit
  aus, welche Stufe vorher kommen muss, und stellt sie um, ohne das Modell zu fragen. Hält doch einmal ein Plan an, steht
  der Grund vorn.
- **Das Aussehen, das du gewählt hast, kommt auch an** (`BL-816`; Skizze H, Welle S134): Nannte der Berater deinen Entwurf
  im Auftrag nur beim Namen, kannte der Plan keine einzige Farbe daraus. Jetzt holt das Kit sie sich selbst.
- **Ein Plan aus einem roten Lauf wird nicht gebaut** (`BL-817`; Skizze H, Welle S134), auch wenn der Berater ihn schon
  committet hat: Das Kit erkennt ihn und sagt, wie es weitergeht.
- **Alle deine Wünsche erreichen das Zeichenmodell** (`BL-818`; Skizze H, Welle S134). Schrieb der Berater sie als Liste
  untereinander, ging jeder verloren.
- **Kein Fix mehr für etwas, das niemand auslösen kann** (`BL-822`; Skizze H, Welle S134): Meldet die Prüfung nach dem Bau
  einen Fehler, fragt das Kit noch einmal nach, ob ihn jemand am Programm merken kann. Ausgerechnet beim Start einer Seite
  blieb das aus. Das kostete sechs Minuten und brachte Code, den keiner braucht.
- **Nach einem Update des Kits plant der Berater gleich neu** (`BL-826`; Skizze H, Welle S134). Bisher zerlegte er zuerst
  den Plan, der mit dem alten Kit gescheitert war, und du wartetest nach deinem „Hallo“ fast sieben Minuten.
- **Ein guter Plan landet nicht mehr im Papierkorb** (`BL-827`; Skizze H, Welle S134): War der Bau eines früheren Plans
  derselben Kaskade gescheitert, hielt das Kit auch den neuen für veraltet. Der Berater verwarf ihn und plante von vorn.
- **Die Schritte zum Ausprobieren versprechen keine Farbe mehr, die es auf der Seite nicht gibt** (`BL-828`; Skizze H,
  Welle S134). Im Leitfaden stand „Orange für die kleinen Icons“, und die waren mit dir längst abgewählt.
- **Fällt etwas weg, hält der Rest davon nicht mehr auf** (`BL-829`, `BL-830`; Skizze H, Welle S134): Einen `import`, den
  danach niemand mehr braucht, nimmt das Kit selbst mit, und einen alten Test, der dem Auftrag widerspricht, passt es auch
  dann an, wenn das Modell den Satz dazu zuerst falsch abschreibt.
- **Eine leere Datei hält den Bau nicht mehr auf** (`BL-831`; Skizze H, Welle S134). In Python ist die `__init__.py` oft
  leer; sollte eine Stufe dort etwas eintragen, lehnte das Kit jede Antwort des Modells ab.
- **Was ein Test so verlangt, meldet die Prüfung nicht mehr als Fehler** (`BL-832`; Skizze H, Welle S134): Der Plan
  beschrieb eine Ausgabe ungenau, und Harry hielt die richtige für falsch. Frank scheiterte fünfmal am alten Test, und
  zuletzt hätte dich der Berater gefragt, ob das Kit ihn ändern soll. Jetzt sieht die Gegenprobe, was die Tests verlangen.
- **Dein Leitfaden bricht nicht mitten im Satz ab, und seine Umlaute sind da** (`BL-833`; Skizze H, Welle S134). In einer
  Probe stand darin „Der Server laeuft“.
- **Der Berater denkt nicht mehr minutenlang im Kreis** (`BL-811`; Skizze H, Welle S133). Manchmal verrannte sich das
  Modell beim Denken und hörte erst auf, als sein Fenster voll war; nach fünf bis neun Minuten kam eine leere Antwort.
  Jetzt zählt das Kit mit, bricht nach gut zwei Minuten ab und fragt gleich noch einmal, mit weniger Denken. Du merkst
  nur, dass es einmal länger dauert.
- **Auf dem Handy bricht kein Wort mehr mitten durch** (`BL-808`; Skizze H, Welle S132): In einer Probe stand in einer
  schmalen Karte „Inspektio“ und darunter „n“, weil eine Wissenskarte des Kits dem Modell dazu riet. Sie rät jetzt, mit
  Strich zu trennen, und das Kit meldet so ein Wort, schon beim Planen.
- **Ein neues Aussehen für eine fertige Website bleibt nicht mehr im Plan hängen** (`BL-809`; Skizze H, Welle S132).
  Tests aus früheren Kaskaden verlangten wörtlich die alten Farben, und das Modell suchte vergeblich einen Stil, der
  beides ist. Beschreibt der Auftrag das Aussehen neu, entfallen diese Fälle. Was die Seite kann und was schon einmal
  ein Fehler war, prüft das Kit weiter.
- **Ein Fenster auf deiner Website geht nicht mehr zu, wenn jemand auf seinen Rand klickt** (`BL-806`; Skizze H, Welle
  S132). Die Karte zu Dialogen sagt dem Modell jetzt, wie ein Klick daneben ein Fenster schließt und einer darauf nicht.
  Außerdem bekommt eine Stufe ihre Karte auch bei alltäglichen Wörtern wie „Popup“, „Nachtmodus“ oder
  „Kontaktformular“: Von 71 solchen Titeln gingen bisher 33 leer aus, jetzt sind es 7.
- **Ein Bildschirmfoto in voller Größe bringt den Berater nicht mehr zum Absturz** (`BL-805`; Skizze H, Welle S131). Hat
  dein Bildschirm mehr Punkte als Full HD, passte das Bild nicht auf eine Karte mit 16 GB, und der Berater antwortete
  nicht mehr. Jetzt macht das Kit es vorher kleiner. Bei einem großen Foto, etwa vom Handy, bittet dich der Berater um
  ein Bildschirmfoto davon.
- **Jede lange Nachricht des Beraters hat eine kurze Fassung, auch wenn sie mit einer Frage endet** (`BL-804`; Skizze H,
  Welle S131). Bisher galt das nur für Erklärungen, und gerade vor einer Frage musstest du alles lesen. Vergisst er sie,
  holt das Kit sie gleich nach: Dann steht „TL;DR (vom Kit nachgereicht)“ unter der Nachricht, direkt über deinem
  Eingabefeld.
- **Liest der Berater nur den Anfang dessen, was als Nächstes kommt, schickt ihn das Kit zurück** (`BL-800`; Skizze H,
  Welle S129). Die Frage „Soll ich den Befehl selbst im Terminal fahren?“ und der Befehl stehen am Ende der Ausgabe von
  `stand`. Kürzte er sie, sah er beides nicht, bot dir den Lauf nicht an und riet beim Befehl. Jetzt bekommt er sofort
  den Hinweis, sie ganz zu lesen.
- **Zieht etwas auf eine eigene Seite um, hält der Plan daran nicht mehr an** (`BL-798`, `BL-796`; Skizze H, Welle
  S128). Das Kit legt erst die neuen Seiten an und nimmt dann von der alten weg, was dort nicht mehr steht. Vorher stand
  es dazwischen nirgends, und der Plan gab nach zehn Minuten auf. Ein alter Test, den das Kit anpasst, verlangt jetzt nur
  noch das Neue; bisher ließ er oft beides gelten. Macht eine Stufe mehrere alte Tests rot, passt das Modell sie zugleich
  an.
- **Zieht ein Text mit Umbrüchen um, etwa eine Anschrift, behält er sie** (`BL-799`; Skizze H, Welle S128). Der Auftrag
  nennt so einen Text in einer Zeile, und beim Planen ließ das Kit ihn darum auch auf der Seite in eine Zeile schreiben.
  Jetzt vergleicht es, was du auf der Seite liest. Das spart auch Zeit: Das Modell schreibt nicht mehr um, was schon
  stimmt.
- **Ändert eine Kaskade das Aussehen, hält ein alter Test, der das alte verlangt, sie nicht mehr auf** (`BL-792` bis
  `BL-794`; Skizze H, Welle S127). Der Plan sieht jetzt auch die Tests, die nur den Stil lesen. Steht so ein Test erst beim
  Bau im Weg und nennt ihn der Auftrag, passt das Kit ihn selbst an, auch wenn schon Stufen gebaut sind; sonst fragt der
  Berater einmal, was gelten soll. Verlangen die Tests schon das Neue, baut das Kit einfach weiter.
- **Schreibt das Modell bei einer Stufe schon mit, was erst die nächste bringen soll, hält der Bau nicht mehr an**
  (`BL-791`; Skizze H, Welle S126). Steht der Code der nächsten Stufe schon da, trägt das Kit nur noch ihren Test ein
  und macht weiter; steht er anders da als im Plan, setzt es den aus dem Plan ein und lässt alle Tests laufen.
- **Was ein altes Projekt an Strom kostet, steht jetzt für sich** (`BL-790`; Skizze H, Welle S125). `werkbank.py strom`
  zählte es zu den Gesprächen und sagte es nicht. Unter der Aufstellung steht jetzt auch, dass das Einrichten und die
  Updates des Kits nicht dabei sind.
- **Kommt ein Knopf erst beim Rollen, etwa „Nach oben“, scheitert der Plan nicht mehr daran** (`BL-786`, `BL-787`;
  Skizze H, Welle S124). In den Tests stand jede Seite immer ganz oben, und der Plan hielt nach einer Viertelstunde an,
  obwohl der Code stimmte. Jetzt rollt der Test wie du, und das Modell weiß, dass er die ganze Seite lädt.
- **Schwebt etwas über der Seite, scheint ihr Text nicht mehr durch** (`BL-785`; Skizze H, Welle S124). Hat ein Menü oder
  ein Knopf keinen eigenen Grund, ist beim Rollen beides nicht zu lesen; das Kit sieht es im Browser und behebt es.
- **Liegt am Ende der Seite ein Knopf auf der letzten Zeile, sieht es das Kit auch, wenn er erst beim Rollen kommt**
  (`BL-788`; Skizze H, Welle S124).
- **Nach einem Fix sagt dir der Berater, wie du ihn dir ansiehst** (`BL-784`; Skizze H, Welle S124): mit dem Befehl und der
  Adresse deiner letzten Handabnahme. Vorher nannte er nur, was behoben ist.
- **Ist eine Kaskade fertig, fragt der Berater nicht mehr, ob er sie abschließen soll** (`BL-783`; Skizze H, Welle S124).
- **Meldest du, dass am Programm etwas nicht stimmt, hat Frank den Test dazu oft schon** (`BL-780`; Skizze H, Welle
  S123). Sieht das Kit den Fehler selbst, etwa dass am PC das Menü fehlt, behebt Frank ihn ohne Kaskade mit genau diesem
  Test. Vorher sollte das Modell dafür einen eigenen schreiben, und wie eine Seite aussieht, weiß es nicht. Das gilt in
  JavaScript, PHP und Flutter.
- **Hat Frank in einer Kaskade alles behoben, sieht das Kit noch einmal hin** (`BL-779`; Skizze H, Welle S123). Ging bei
  einem Fix etwas anderes kaputt, etwa die Farbe einer Schrift, behebt er es in der nächsten Runde, bevor du probierst;
  je Kaskade höchstens drei Fehler. Auch das gilt in JavaScript, PHP und Flutter.
- **Am Aussehen einer Seite arbeitet der Plan nur noch dort, wo es sich beheben lässt** (`BL-781`; Skizze H, Welle S123).
  Ändert eine Kaskade nur die Seite und nicht ihren Stil, schreibt das Modell sie nicht mehr zweimal umsonst neu. Den
  Fehler behebt Frank nach dem Bau.
- **Der Blick in den Browser gibt nicht mehr auf, wenn sich am Netz deines Rechners etwas ändert** (`BL-782`; Skizze H,
  Welle S123), etwa eine Adresse im WLAN.
- **Ein Menü, das auf dem Handy einklappt, fehlt am PC nicht mehr** (`BL-777`; Skizze H, Welle S122). Schloss das Programm
  es, blieb es auch dort zu, wo es keinen Knopf zum Öffnen gibt. Das Wissen des Kits zeigt dem Modell jetzt eine Leiste,
  die in jeder Breite stimmt.
- **Dein A zählt, wie du es schreibst, und sobald es da ist** (`BL-773`; Skizze H, Welle S121). „Okay, verstehe. A“ lehnte
  das Kit ab. Und räumte Cline gleich nach deinem A das Gespräch auf, vergaß der Berater, dass er den Lauf selbst fahren
  soll, und bat dich, ihn zu beenden und Befehle abzutippen. Beides kommt nicht mehr vor, und „Versuch es noch einmal“
  zählt wie „Weiter“.
- **Holt der Berater ein altes Projekt, tippst du nichts** (`BL-768`; Skizze H, Welle S121). Auf dein A gab er dir den
  Befehl dafür zum Abtippen.
- **Texte aus einem alten Projekt erfindet das Modell nicht mehr** (`BL-771`; Skizze H, Welle S121). Stand im Auftrag nur
  „wörtlich aus dem alten Projekt“, dachte es sich welche aus, denn es sieht das alte nie. Jetzt hält der Plan sofort an,
  und der Berater trägt den Text nach.
- **Der Plan hält nicht mehr an Sätzen an, die in Ordnung sind** (`BL-769`, `BL-770`; Skizze H, Welle S121): an einem
  gewöhnlichen Link, den er für einen Dienst im Netz hielt, und an einem Text, von dem der Auftrag gerade sagt, dass es
  ihn hier nicht gibt. In einem Projekt kostete das drei Läufe von je fünf Minuten.
- **Tests für Seiten im Browser sehen die ganze Seite** (`BL-772`; Skizze H, Welle S121), auch den Kopf, die Skripte und
  das Design, und sie prüfen, ob die Seite dem dunklen Modus folgt. Bisher suchte das Modell minutenlang einen Fehler
  bei sich, den es nicht gab.
- **Der Berater findet auch, was noch nicht committet ist** (`BL-775`; Skizze H, Welle S121). Einen guten Plan verwarf er
  einmal, weil seine Suche ihn nicht sah. Und nennt der Auftrag für eine neue Datei den falschen Ordner, sagt das Kit dem
  Modell gleich den richtigen (`BL-776`).
- **Der Selbsttest einer neuen Einrichtung in Flutter ist wieder grün** (`BL-761`; Skizze H, Welle S119). Zehn Tests
  passten seit Welle S109 nicht mehr zum Kit; unter Windows, wo sie geändert wurden, fiel es nicht auf. Dein Programm
  war davon nie betroffen.
- **Das Kit sagt nur noch dann, dein Leitfaden sei offen, wenn es ihn öffnen kann** (`BL-762`; Skizze H, Welle S119).
  Ohne Bildschirm, etwa über ssh, nennt es dir jetzt den Befehl dafür.
- **Unter Windows gilt dein Projekt nach einer Handabnahme nicht mehr als geändert, obwohl nichts zu committen ist**
  (`BL-755`; Skizze H, Welle S118). Das Kit legte das Diagramm mit anderen Zeilenenden zurück, als Git sie dort
  schreibt, und ein Lauf hätte deshalb angehalten.
- **Nach dem Bau sucht der Berater keinen Fehler mehr, den es nicht gibt** (`BL-757`; Skizze H, Welle S118). Ein
  gebauter Lauf endet mit Exit 46, weil danach die Fragen zum Abschluss offen sind. Dass das normal ist, sagt ihm das
  Kit jetzt bei jeder Anfrage dazu; bisher suchte er minutenlang nach einem Grund.
- **Kann eine Suche des Beraters nichts finden, sagt ihm das Kit, woran es lag** (`BL-758`; Skizze H, Welle S118).
  Suchte er nach mehreren Wörtern und fehlte dafür ein Schalter, hielt er das leere Ergebnis für die Antwort.
- **Von LM Studio steht in deinem Leitfaden nur noch etwas, wenn dein Programm es braucht** (`BL-759`; Skizze H, Welle
  S118).
- **Zitiert der Abschluss eine Meldung deines Programms, steht sie da wie auf dem Bildschirm** (`BL-760`; Skizze H,
  Welle S118), mit „maximal 12“ und nicht mit „maximal zwölf“.
- **Ein Programm in PowerShell endet nicht mehr, weil du etwas eingibst, das nicht geht** (`BL-749`; Skizze H, Welle
  S117). Es zeigt den Satz dazu in Rot und fragt weiter. Vergisst das Modell das, findet es eine neue Regel.
- **Ein echter Fund geht nicht mehr verloren, weil eine Datei zu lang ist** (`BL-750`; Skizze H, Welle S117). Die
  Gegenprobe sieht jetzt die Funktionen einzeln und von jeder, die nicht passt, welche Fehler sie meldet.
- **Frank scheitert nicht mehr an einem Test, den niemand erfüllen kann** (`BL-751`; Skizze H, Welle S117): Ob eine
  Meldung rot dasteht, sagt dem Test jetzt die Brücke. Und ein Test, der sehr lange braucht, wird einmal neu
  geschrieben, denn jeder spätere Lauf wartet sonst auf ihn.
- **Nach Strg+C fährt derselbe Befehl weiter, auch unter Windows** (`BL-744`; Skizze H, Welle S116): Dort blieb bisher
  der Test der halb gebauten Stufe liegen, und der nächste Start hielt an. Und traf Strg+C genau den Moment nach dem
  Speichern einer Stufe, wollte das Kit sie auf jedem System noch einmal bauen und hielt auch an. Jetzt geht es mit der
  nächsten Stufe weiter.
- **Was du selbst als Fehler meldest, nennt das Kit keinen Fehlalarm mehr** (`BL-743`; Skizze H, Welle S116): Du sagst,
  das Datum ist falsch, ein alter Test aber hielt genau dieses Datum für richtig, und der Berater schlug vor, deine
  Meldung zu schließen. Jetzt fragt er, ob der Frank-Fix den Test anpassen darf, und behebt es.
- **Nennt dein Auftrag eine Umgebungsvariable, heißt sie im Programm genau so** (`BL-743`; Skizze H, Welle S116): Aus
  `NOTIZ_DATEN` machte der Plan bisher `S54_NOTIZ_DATEN`, mit dem Kürzel des Projekts davor.
- **Der Berater startet kein Programm mehr, das im Terminal etwas fragt** (`BL-743`; Skizze H, Welle S116): Er wollte
  einen Fehler nachstellen und hing fünf Minuten in einem Menü. Findet er nicht, was du siehst, gilt dein Wort.
- **Unter Windows geht keine Buchung verloren, wenn gerade jemand ins Kassenbuch schaut** (`BL-744`; Skizze H, Welle
  S116): Windows verweigert dann das Schreiben; das Kit wartet jetzt, bis die Datei frei ist.
- **Der Selbsttest wird auf einem vollen Rechner nicht mehr rot, obwohl nichts fehlt** (`BL-745`): Drei Tests gaben
  dem Rechner zu wenig Zeit.
- **Was Harry und Marv finden, geht nicht mehr verloren** (`BL-741`; Skizze H, Welle S115): Sie meldeten, dass ein
  Geburtstag am 29. Februar das Programm beendet und dass es schon bei `j` löscht, und die Gegenprobe verwarf beides.
  Jetzt zählt, ob du danach weiterarbeiten kannst, und sie liest auch die Sätze deines Auftrags, die keine Datei
  nennen. In jeder Sprache; gemessen kamen vorher 7 von 16 richtigen Meldungen durch, jetzt alle.
- **Programme in PowerShell rechnen mit dem heutigen Tag, nicht mit der Uhrzeit** (`BL-741`; Skizze H, Welle S115):
  Wer heute Geburtstag hat, war sonst schon vorbei. Und eine Frage zeigt `Name:` statt `Name::`.
- **Der Berater nennt dir den Editor, den du hast** (`BL-741`; Skizze H, Welle S115): `code` für VS Code, sonst
  `codium`. Probiert er selbst etwas in PowerShell aus, steht der richtige Aufruf jetzt dabei; das kostete ihn fünf
  Anläufe. Und deine Daten legt ein neues Programm in deinen Ordner, nicht zwischen den Code.
- **Unter Windows endet die Einrichtung ohne kaputtes Zeichen** (`BL-741`; Skizze H, Welle S115): Die letzten Zeilen
  der Tests nennen jetzt den Schalter, den es dort gibt.
- **Der große Selbsttest des Kits unter Windows läuft wieder durch** (`BL-739`): `kit-test.ps1` hielt in seinem letzten
  Schritt an, weil dort seit Welle S7f alle Rollen lokal arbeiten sollten, ohne dass ein Programm dafür da war.
- **Ein Kit, das du aus einem Ordner geklont hast, fragt nicht mehr bei einem fremden Repo nach** (`BL-740`):
  `kit-melden` und `kit-eingang.py` hielten die letzten zwei Namen des Ordners, etwa `repos/team-kit`, für ein Repo auf
  GitHub. Jetzt gilt dann das Original.
- **Unter Windows läuft der Selbsttest des local kit bis zum Ende** (`BL-735`; Skizze H, Welle S108): Bisher blieb
  er dort stehen, und dahinter waren Tests rot, die nur Linux kannten.
- **Unter Windows kommt heil an, was die Prüfer des local kit melden** (`BL-736`; Skizze H, Welle S108): Umlaute in
  einem Befund zu JavaScript, PHP oder Dart gingen verloren, ein Plan fragte das Modell zu demselben Fehler ein
  zweites Mal, und ein abgestürzter Lauf galt zehn Minuten lang als lebendig.
- **Unter Windows nennt dir das local kit `python` statt `python3`** (`BL-737`; Skizze H, Welle S108): Der zweite
  Name öffnet dort nur den Store.
- **Zu jeder Seite führt ein Weg** (`BL-733`; Skizze H, Welle S107): Ein fertiges Programm in PHP hatte eine Seite
  „Neues Rezept“, aber nirgends einen Verweis dorthin. Das Kit merkt es jetzt selbst, schon beim Planen, und setzt ihn
  auf die Startseite. Was der Plan als behoben nennt, ist es am Ende auch.
- **Harry sucht nicht mehr nach Fehlern, die es nur auf MySQL gäbe** (`BL-734`; Skizze H, Welle S107): Das Kit
  arbeitet mit MariaDB, und das steht jetzt in seiner Anweisung. In der Probe kostete der Irrtum fünf Minuten.
- **Im Browser lässt sich auch später ändern, was beim Klick auf einen Knopf geschieht** (`BL-725`; Skizze H, Welle
  S106): Stand es in der Startdatei `src/main.js`, brachte ab der zweiten Kaskade kein Plan es zustande.
- **Was ein Programm im Browser sich merkt, geht nicht mehr still verloren** (`BL-726`; Skizze H, Welle S106): Lässt
  sich das Gespeicherte einmal nicht lesen, sagt das Programm es und legt es beiseite, statt es mit einer leeren Liste
  zu überschreiben. Zwei Programme auf demselben Rechner kommen sich dabei nicht mehr in die Quere.
- **Ein Plan geht nicht mehr verloren, weil ein zweiter Fehler dazukommt** (`BL-727`; Skizze H, Welle S106): Bis dahin
  teilten sich zwei verschiedene Fehler dieselben zwei Versuche, und der Plan begann nach neun Minuten von vorn. Was
  das Modell schon fertig geschrieben hat, bleibt jetzt öfter stehen.
- **Ein leeres Formular im Browser speichert nichts mehr** (`BL-728`; Skizze H, Welle S106): Das Kit schickt jedes
  Formular auch leer ab, gleich und nach zwölf Versuchen. Ein leerer Eintrag oder ein Sieg, der bei jedem Klick noch
  einmal zählt, fällt so schon beim Planen auf. Harry und Marv melden keinen Fehler mehr, den nur auslöst, wer den
  Speicher des Browsers von Hand ändert.
- **Baut eine Kaskade deine Seite im Browser um, sind deine Einträge danach noch da** (`BL-729`; Skizze H, Welle
  S106): Das Kit trägt mit der alten Seite etwas ein und sieht nach, ob die neue es noch zeigt, schon beim Planen. Es
  prüft auch, ob die Seite etwas sagt, wenn sich das Gespeicherte einmal nicht lesen lässt.
- **Ein Plan in JavaScript braucht seltener einen zweiten Versuch** (`BL-730`; Skizze H, Welle S106): Dreimal
  stolperte das Modell in einem Plan über das Kit statt über deinen Wunsch, das kostete rund vier Minuten.
- **Ein Wunsch wie „zu jeder Sache eine Menge“ geht jetzt durch** (`BL-732`; Skizze H, Welle S106): Bekam eine
  Funktion, die es schon gab, dafür einen Wert mehr, gab der Plan nach elf Minuten auf. Jetzt achtet das Kit darauf,
  dass bis zur letzten Stufe alles weiterläuft, in Python, JavaScript und PHP.
- **Einrichtung und Update lassen kein Protokoll mehr im Temp-Ordner liegen** (`BL-731`; Skizze H, Welle S106), außer
  wenn ein Selbsttest rot ist.
- **Den 31. Februar nimmt kein neues Programm mehr an** (`BL-723`; Skizze H, Welle S105): Prüft ein Entwurf ein Datum
  nur auf „bis 31“ und „bis 12“, geht er schon beim Planen zurück, in jeder Sprache. Dasselbe gilt in Python für
  Dateien mit eigenen Trennzeichen, die ein Tab oder Zeilenumbruch in einem Namen unlesbar macht.
- Im Auftrag steht zu jeder Eingabe, was dein Programm sagt, wenn sie leer ist oder nicht stimmt (`BL-723`; Skizze H,
  Welle S105).
- **Ein Beispiel aus deinem Auftrag wirft keinen fertigen Plan mehr weg** (`BL-716`; Skizze H, Welle S105): Steht ein
  Text aus dem Auftrag nicht wörtlich im Code, fragt das Kit einmal nach, und dann prüft ihn der Test.
- In PHP teilen sich alle Seiten einen Stil, statt je Seite einen eigenen mit eigener Stufe zu bekommen (`BL-717`;
  Skizze H, Welle S105).
- Der Plan prüft jeden Entwurf nach denselben Regeln wie der Bau, und in PHP weist der Bau keine Seite mehr ab, nur
  weil sie eine ganze Zahl ohne Umwandlung ausgibt (`BL-714`; Skizze H, Welle S105).
- **Die Texte deines Programms haben Umlaute** (`BL-714`; Skizze H, Welle S105): Schreibt der Berater einen Auftrag
  mit „ae, oe, ue“, geht er zurück, bevor geplant wird.
- In Bash weist der Bau keine Variablen mehr ab, die erst eine spätere Stufe braucht, und Frank behebt auch Fehler im
  Startblock eines Skripts (`BL-714`; Skizze H, Welle S105).
- Der Berater duzt dich durchgehend und bleibt bei Deutsch, auch wenn ihm ein Aufruf misslingt (`BL-714`; Skizze H,
  Welle S105).
- FAQ, Einrichtung und beide Installer nennen den richtigen Weg zurück, wenn du eine Bahn abgewählt hast: `--update
  --beide-bahnen` (`BL-711`; Skizze H, Welle S103). `kit-melden.sh` und der Kurzbefehl finden das Kit auch unter
  `~/Projects/team-kit`.
- **In Projekten in Bash erreicht kein Test mehr das echte apt oder systemctl deines Rechners** (`BL-412`, `BL-415`;
  Skizze H, Welle S102): Er ist rot, bis er es ersetzt.
- `plan` nimmt in Bash keine Vorlage mehr an, die mit `set +e` den Abbruch bei Fehlern für das ganze Skript
  abschaltet, eine Variable der Shell überschreibt oder eine Funktion `start` nennt (`BL-414`, `BL-416`, `BL-417`;
  Skizze H, Welle S102).
- Zeilen zum Kopieren, die root brauchen, beginnen mit `su - -c`, wenn du kein sudo hast (`BL-409`; Skizze H, Welle
  S102).
- **Ein Fund von Harry oder Marv geht nicht mehr verloren, wenn ein Aufruf erst im zweiten Versuch gelingt**
  (`BL-708`; Skizze H, Welle S100).
- **Das Kit kennt die Preise von Opus 5.6 und Sonnet 5.6** (`BL-704`; Skizze H, Welle S100). Ohne sie brach das Buchen
  ab.
- **Der Smoke-Test läuft beim Kit genauso wie bei der Rolle** (`BL-706`; Skizze H, Welle S100): als Zeile der Shell,
  also auch mit `cd app && …`. Ist er rot, steht seine Ausgabe in `.ralph-logs/`. Auf einen Lauf in einem anderen
  Projekt wartet das Kit nicht mehr.
- **Auf einem vollen Rechner antwortet das Kit nicht mehr falsch auf „steht das schon da?“** (`BL-674`; Skizze H,
  Welle S100). Bei Frank konnte das einen richtigen Fix zurückrollen.
- `sitzungen-pruefen` übersieht keine Sitzung mehr, die am Tag vor der ersten Buchung endete, und sagt, welche
  Protokolle schon gelöscht sind (`BL-382`, `BL-398`; Skizze H, Welle S100). Zwischenspeicher gelten nicht mehr als
  dein Eigentum im Testordner (`BL-386`; Skizze H, Welle S100).
- **Harry, Marv und Axel können über das Warten auf den Smoke-Test keinen fremden Befehl mehr starten** (`BL-707`;
  Skizze H, Welle S100). Frei sind nur noch die zwei Befehle aus deiner Konfiguration.
- **Die Tests des Kits können die echte Claude-CLI nicht mehr rufen** (`BL-709`; Skizze H, Welle S100). Lag sie im
  Ordner einer Erweiterung, riefen einige von ihnen sie auf.
- **Eine Rolle kann nichts mehr im Hintergrund weiterlaufen lassen** (`BL-706`; Skizze H, Welle S100). Bisher stand
  das nur in ihren Regeln, jetzt schaltet Claude Code es ab.
- **Was du an einer Datei des Kits geändert hast, geht bei keinem Update mehr still verloren** (`BL-700`; Skizze H, Welle
  S99). Bei rund 90 Dateien, etwa den Brücken unter `tests/`, sagte das Update nichts. Jetzt liegt deine Fassung wie bei allen
  anderen unter `backups/`, und das Update nennt sie.
- **Der Installer versteht dich besser** (`BL-701`; Skizze H, Welle S99). Kennt er eine Sprache nicht, fragt er noch einmal,
  statt still Python zu nehmen. `team-init.sh` stellt dir die Fragen wieder, statt sie selbst zu beantworten. Dazu stimmen
  einige Sätze, die im local kit falsch waren.
- **Fehlen Flutter, Node oder PHP auf deinem Rechner, ist der Selbsttest nicht mehr rot** (`BL-702`; Skizze H, Welle S99).
- **Strg+C im Selbsttest beendet nur ihn** (`BL-701`; Skizze H, Welle S99). Eingerichtet ist da schon alles, und der
  Installer nennt dir noch die Zeilen für den Commit.
- **Unter Windows kommen Umlaute heil an, und die Halbautomatik zeigt, was die Rolle tut** (`BL-703`; Skizze H, Welle S99).
  Geschrieben ohne Windows zur Hand; der Beleg dort steht noch aus.
- **Eine Datei, die VSCodium nebenher anlegt, hält deine Kaskade nicht mehr an** (`BL-691`; Skizze H, Welle S98). Und
  fehlt nach einem Halt nur noch der letzte Schritt des Plans, nennt das Kit dem Berater die Zeile, und er fährt sie.
- **Macht eine Stufe woanders etwas kaputt, repariert das Modell es sofort** (`BL-697`; Skizze H, Welle S98). Bisher fiel
  es erst vor der nächsten Stufe auf, und der Lauf hielt an. Jetzt laufen nach jeder Stufe alle Tests, und dafür nicht
  mehr davor: unterm Strich spart das Zeit, auch bei jedem Fehler, den Frank behebt. Dazu kleinere Fehler im Bau: Bricht
  die Verbindung zum Modell ab, bleibt von mehreren Fehlern, die Frank beheben soll, keiner mehr liegen, und Axel hält
  nicht mehr den ganzen Lauf an.
- **`plan` sagt gleich, wenn in deinem Projekt schon vorher etwas kaputt ist, und scheitert seltener an der Form**
  (`BL-698`; Skizze H, Welle S98). Antwortet das Modell richtig, aber anders aufgeschrieben als erwartet, versteht das
  Kit es jetzt. Und steht in deinem Auftrag, dass eine Datei bleibt, wie sie ist, dann bleibt sie es.
- **Das virtuelle Handy stürzt nicht mehr ab, wenn deine App startet** (`BL-680`, `BL-681`; Skizze H, Welle S94).
  Flutter malt auf Android mit Impeller, und wenn das virtuelle Handy ohne Grafikkarte rechnet, nahm das erste Bild
  jeder App das ganze Handy mit; „Automatisch“ stellt es auf manchen Rechnern so ein. Das Kit schaltet Impeller jetzt für
  die Fassung zum Ausprobieren ab, in bestehenden Projekten beim Update oder beim nächsten `werkbank.py app`; die fertige
  App malt wie immer. Stürzt ein virtuelles Handy trotzdem einmal ab, steht da, dass es nicht an deiner App liegt, und
  wie es weitergeht; bisher hieß es „Die App ist beendet“. Fehler der App selbst sind im Terminal jetzt kurz: die
  Meldung und die Stelle in deinem Code, ohne das Innere von Flutter.
- **Der Datenbankserver der Tests bleibt nicht mehr liegen** (`BL-684`; Skizze H, Welle S94). In PHP starten die Tests
  einen eigenen MariaDB-Server zum Wegwerfen. Endete ein Lauf in den ersten Millisekunden danach, überhörte MariaDB das
  Signal zum Beenden: Der Server lief bis zum Neustart des Rechners weiter, oder das Kit wartete 30 Sekunden auf ihn.
  Jetzt endet er sofort. Deine eigene Datenbank war davon nie berührt.
- **Stürzt eine App beim Bedienen ab, ist nie der Test schuld** (`BL-661`; Skizze H, Welle S93). `plan` prüft jede Stufe
  gegen ihren Test, bevor etwas gebaut wird. Stand der Absturz weit oben in einer langen Ausgabe, sah das Modell ihn
  nicht, hielt den Test für falsch, und nach 53 Minuten war der ganze Plan verloren. Jetzt nennt das Kit den Absturz an
  erster Stelle, gibt die Karte dazu mit und sagt in der zweiten Runde, was die erste schon versucht hat. Aus derselben
  Lage kam `plan` danach in siebeneinhalb Minuten heraus.
- **`plan` sagt dem Modell, wer eine Funktion schon benutzt, die eine Stufe ändert** (`BL-662`; Skizze H, Welle S93).
  Bisher schrieb es sie im ersten Versuch einfach um, und die App ließ sich bis zur Stufe der anderen Datei nicht
  übersetzen. Das kostete in jedem Plan dieser Art drei bis vier Minuten.
- **Am letzten Schritt scheitert kein fertiger Plan mehr** (`BL-663`; Skizze H, Welle S93). Zum Schluss fragt `plan` nach
  dem Fokus für Harry und Marv. Kam dreimal keiner in Form, waren alle fertigen Stufen verloren. Jetzt schreibt ihn das
  Kit dann selbst, aus den Stufen und den Entscheiden des Auftrags, und der Plan sagt es. Nach einer leeren Antwort
  denkt der nächste Versuch kürzer. Das gilt für jede Sprache.
- **Ein Beweis, den kein Fix grün machen kann, hält Frank nicht mehr auf** (`BL-668`, `BL-669`; Skizze H, Welle
  S93). In der Generalprobe meldete Marv, schnelles Doppeltippen lege eine Liste zweimal an. Sein Test drückte den
  Knopf zweimal und fand ihn beim zweiten Mal nicht mehr, weil sich der Dialog geschlossen hatte, wie er soll. Frank
  scheiterte daran, Axel nannte den Test als Ursache und legte ihn unverändert noch einmal hin. Jetzt kann ein Test
  so schnell doppelt tippen wie ein Mensch (`a.druecke("Anlegen", mal=2)`), ein Druck auf einen Knopf, dessen Dialog
  schon zu ist, gilt nicht mehr als Beweis, und Axels neuer Test muss etwas annehmen, das der alte ablehnte. Das
  Letzte gilt in jeder Sprache.
- **Frank bekommt die Karte, die zu seinem Fund passt** (`BL-672`; Skizze H, Welle S93). Bisher schrieb er seine
  Fixes ohne das Wissen des Kits über die Sprache. In der Generalprobe brachte sein „Rückgängig“ eine Aufgabe ohne
  ihren Haken zurück, und die Meldung blieb für immer stehen. Mit der Karte setzt er die ganze Liste von vorher wieder
  ein, die Meldung geht von selbst weg, und er braucht weniger Zeit. Das gilt in jeder Sprache.
- **Ein Eingabefeld, das der Seite gehört, lässt sich allein prüfen** (`BL-677`; Skizze H, Welle S93). Gibt die Seite
  ihrem Eingabefeld den Controller mit, konnte ihn kein Test übergeben, und `plan` stand in der Probe zwanzig Minuten
  an einer Stufe. Jetzt nimmt der Test dafür einen Text.
- **Ein Test, der eine Seite beim Laden zeigt, darf auch der erste sein** (`BL-679`; Skizze H, Welle S93).
  `zeige(…, laedt=True)` brach mit einem Fehler der Brücke ab, wenn davor noch kein anderer Test lief.
- **Der Berater geht auf deinen ersten Satz ganz ein** (`BL-671`, `BL-670`; Skizze H, Welle S93). Vor der ersten
  Kaskade sagt er in höchstens fünf Punkten, was du danach mit dem Programm tun kannst, und fragt, ob das so stimmt.
  Was jeder von so einem Programm erwartet, ist dabei, in einer Todoliste etwa das Abhaken, und nennst du ein Handy
  oder den Emulator, sagt er dir gleich, dass das geht und mit welchem Befehl. Dazu eine Kleinigkeit beim Abschluss:
  Eine Antwort, die hinter „Antwort:“ in derselben Zeile steht, gilt jetzt auch. Beides in jeder Sprache.
- **Der Installer meldet den Treiber für MariaDB nur noch, wenn er wirklich fehlt** (`BL-673`; Skizze H, Welle S93). Auf
  einem Rechner, der gerade viel zu tun hatte, sagte er in einem Projekt in PHP manchmal „Der Treiber fuer MariaDB
  fehlt in PHP“, obwohl er da war. Wer der Zeile folgte, installierte als root etwas, das er schon hatte.
- **„To-Da-Einträge“ und „ToDOS“ kommen nicht mehr in deine App** (`BL-667`; Skizze H, Welle S93). So
  verschreibt sich das lokale Modell fast jedes Mal, auch in Texten, die du liest. Das Kit setzt das Wort jetzt in
  jeder Antwort richtig, in jeder Sprache.
- **Ein falscher Großbuchstabe im Test kostet keine Runde mehr** (`BL-665`; Skizze H, Welle S93). Der Auftrag nannte eine
  Liste „Meine ToDos“, der Test suchte „Meine ToDOS“, und in der nächsten Runde stand der Schreibfehler auch in der App.
  Das Kit setzt solche Texte jetzt selbst richtig, in jeder Sprache.
- **In der ersten Kaskade gibt es keinen Fund mehr zu Daten „von früher“** (`BL-658`; Skizze H, Welle S93). Vor ihr hat
  niemand das Programm benutzt. Marv meldete trotzdem verlorene alte Einträge, und Frank hätte für einen Fall gebaut,
  den es nie gibt. Harry, Marv und die Gegenprobe wissen jetzt, dass es die erste ist. Das gilt für jede Sprache.
- **In Flutter läuft die App nach jeder Stufe** (`BL-654`; Skizze H, Welle S92a). Gibt ein Eingabefeld mehr weiter als
  bisher, etwa ein Datum zum Text, ließ sich die Seite dazu bis zu ihrer eigenen Stufe nicht übersetzen, und `plan`
  hielt an. Jetzt zieht das Kit die eine Zeile selbst nach, bis die Seite dran ist.
- **Ein angepasster alter Test prüft immer noch etwas** (`BL-655`; Skizze H, Welle S92a). Das Modell durfte alte Tests
  so anpassen, dass sie jeden Fehler verschluckten. Das Kit probiert jetzt aus, ob jeder Fall noch rot werden kann, in
  jeder Sprache und auch bei einem Fix von Frank.
- **`plan` nennt die Dateien, die es nur in den Beispielen gibt** (`BL-652`; Skizze H, Welle S92a). Die Karten zeigen
  jedes Stück an einer kleinen App. Das Modell übernahm daraus manchmal auch den Import einer Datei, die das Projekt
  nicht hat, und die Stufe begann von vorn. Jetzt steht dabei, welche das sind. Das gilt für jede Sprache.
- **In Flutter wählt ein Test ein Datum im Kalender mit einem Aufruf** (`BL-653`; Skizze H, Welle S92a):
  `a.waehle_tag(date(2027, 1, 7))`, gleich welcher Monat gerade offen ist. Die Karten sagen dazu, dass der Kalender
  ein Datum nicht entfernen kann (das braucht einen eigenen Knopf) und wie eine Sortierung auch in langen Listen die
  bisherige Reihenfolge hält.
- **`plan` hält nicht mehr an, weil eine einzelne Testfunktion strittig bleibt** (`BL-644`; Skizze H, Welle S92).
  Rechnete der Testschreiber in einer Funktion dreimal dasselbe falsch aus, hieß es „Abnahmetest nicht geschrieben“,
  und der nächste Lauf begann mit dem ganzen Plan von vorn. Jetzt fällt nach drei Versuchen nur die strittige Funktion
  weg, die übrigen Tests der Stufe gelten, und die Meldung am Ende nennt sie. Ist kein Test zu retten, beginnt der
  Testschreiber einmal frisch, und der fertige Plan bleibt. Das gilt für jede Sprache.
- **Ein widerlegter Fund landet nicht mehr als „ungeprüft“ beim Menschen** (`BL-646`; Skizze H, Welle S92). Meldete
  Harry oder Marv einen Fehler, den es nicht gibt, war der Test dazu grün; scheiterte erst der letzte Versuch des
  Testschreibers an etwas anderem, ging das verloren, und der Berater sollte die Vermutung von Hand ausprobieren und
  den Menschen fragen. Jetzt steht der grüne Test in der Begründung.
- **`plan` findet die Texte einer Seite auch in geraden Anführungszeichen** (`BL-647`; Skizze H, Welle S92). Was der
  Auftrag in „…“ nennt, sucht `plan` Zeichen für Zeichen im Code; schrieb der Berater die Texte mit geraden Zeichen
  oder mit den Punkten aus dem Muster seines Briefings, suchte es keinen davon. Jetzt liest es alle üblichen
  Schreibweisen, und das Briefing macht es mit echten Beispielen vor.
- **Ein echter Fehler an der Startseite wird nicht mehr als „benutzt niemand“ verworfen** (`BL-648`; Skizze H, Welle
  S92). Die Gegenprobe sagte dem Modell zu einer Datei, die keine andere nennt, „Niemand im Programm“, und es schloss
  daraus, dass niemand den Fehler auslösen könne. Den Start, eine Seite oder einen Befehl ruft aber der Mensch auf;
  das steht jetzt da.
- **Die Gegenprobe liest auch, was die Dateien eines Funds selbst aufrufen** (`BL-649`; Skizze H, Welle S92).
  Behauptete ein Fund etwas über eine Funktion aus einer anderen Datei, konnte niemand es nachlesen, und der
  Testschreiber suchte minutenlang einen Fehler, den es nicht gab. Jetzt steht sie dabei.
- **Die Gegenprobe kennt den ganzen Auftrag** (`BL-650`; Skizze H, Welle S92). Sie verwarf einen echten Fehler (die
  App speichert nichts), weil sie nur einzelne Punkte des Auftrags bekam, manchmal die einer anderen Datei. Jetzt
  liest sie zuerst, was der Mensch im Ganzen bekommt, dann alles zu den betroffenen Dateien, gleich wie der Berater
  den Auftrag gliedert.
- **Die Schritte zum Ausprobieren decken alles ab, was gebaut ist** (`BL-651`; Skizze H, Welle S92). Der Berater
  schreibt sie aus dem Auftrag, bekam ihn aber nur bis zur zwanzigsten Zeile gezeigt. Jetzt sieht er ihn ganz; ist er
  sehr lang, sagt das Kit, wo der Rest steht.
- **Ein Fehlalarm kommt nicht mehr durch die Gegenprobe** (`BL-638`; Skizze H, Welle S91). Eine Prüfrolle las die
  Adresse eines Links als Text, der auf der Seite fehlt, und Frank baute ihn ein. Jetzt stehen die Adressen aus dem
  Auftrag in dem, was die Prüfrollen lesen, und die Gegenprobe liest den Satz des Auftrags ganz. Dazu kennt sie
  nachgeprüfte Sätze, wie sich die Sprache an ihren Grenzen verhält, damit sie echte Funde nicht verwirft.
- **Eine Zahl gilt in jeder üblichen Schreibweise** (`BL-640`; Skizze H, Welle S91). Eine Seite nahm eine Zahl nur mit
  dem Punkt der Tausender an, und gemeldet hatte es niemand, weil nichts abstürzte. Die Absturzprobe tippt jetzt auch
  `1234`, `1234,00` und `1.234,00`; nimmt eine Seite die eine an und eine andere nicht, oder speichert sie still eine
  andere Zahl, ist das ein Fund, sofern der Auftrag es nicht so will.
- **Die Zeilen, die der Mensch als root tippt, gehen auch ohne `sudo`** (`BL-639`; Skizze H, Welle S91). `su -c "apt
  install …"` bricht unter Debian ab, weil root dabei den Suchpfad des Menschen behält; jetzt steht überall `su - -c
  "apt install …"`. Ist MariaDB nur abgeschaltet, nennt das Kit die Zeile zum Anschalten statt der zum Installieren.
- **Drei kleine Lücken** (`BL-643`; Skizze H, Welle S91): `plan` erkennt ein Beispiel im Auftrag auch ohne „etwa“,
  wenn die Eingabe davorsteht. In JavaScript darf Frank den Start einer Seite ändern, auch wenn der Fund eine Funktion
  dahinter nennt. Und ein Testserver von MariaDB endet mit seinem Testlauf, auch wenn der abgeschossen wird.
- **Frank darf eine Seite in PHP ändern, auch wenn der Fund eine Funktion nennt** (`BL-635`; Skizze H, Welle S90a).
  Ein Fund nennt oft die Seite und die Funktion dahinter. Dann nahm `bau` nur Änderungen in dieser Funktion an, und
  der richtige Fix in der Seite fiel jedes Mal durch, auch nachdem Axel ihn genau beschrieben hatte. Eine Seite hat
  keine Teile mit Namen; für sie gilt die Grenze jetzt nicht mehr, für die Datei dahinter weiter.
- **Eine neue Spalte kommt auch in der Datenbank an, die der Mensch schon hat** (`BL-626`, `BL-628`, `BL-630` bis
  `BL-634`; Skizze H, Welle S90). `CREATE TABLE IF NOT EXISTS` ändert eine Tabelle nicht, die es schon gibt. Jeder
  Test beginnt mit leeren Tabellen, also wären alle grün gewesen, und beim Menschen hätte jede Seite mit „Unknown
  column“ geendet. Jetzt steht zu jeder Änderung an einer Tabelle ein `ALTER TABLE … IF NOT EXISTS` im Code, und das
  Kit prüft es ohne Modell: Es legt mit jeder früheren Fassung aus git eine Datenbank zum Wegwerfen an, mit einer
  Zeile je Tabelle, lässt den neuen Code zweimal darüber laufen und vergleicht Spalten, Typen, Schlüssel und die alten
  Werte. Fehlt etwas, oder ginge etwas verloren, nehmen `plan`, `bau` und Frank den Code nicht an und nennen das SQL.
  Prüft ein alter Test, dass es genau die bisherigen Spalten sind, hielt `plan` danach an und begann von vorn; jetzt
  nennt das Modell den Satz der Schnittstelle, der die Änderung verlangt, das Kit prüft ihn wörtlich und passt den
  Fall an (`BL-634`). Ohne so einen Satz gilt der alte Test weiter. Aus demselben Lauf: Was seit dem letzten Abschluss
  erledigt oder überholt ist, legt der Berater nicht noch einmal vor (`BL-628`). Ein Test, der den Absturz einer Seite
  zeigt, zählt als rot, nicht als Test, der an sich selbst scheitert (`BL-630`). Der Architekt bekommt die Dateien in
  PHP, die der Auftrag nennt, und ein zweiter Fund zum selben Fehler wird auch in PHP erkannt (`BL-631`). Laden viele
  Tests zugleich eine Seite, bekommt keiner mehr den Port eines anderen; bis dahin war ab und zu einer rot, ohne dass
  dem Code etwas fehlte (`BL-632`). Und im Fokus eines Plans darf auch eine Seite ohne Funktion eine Naht haben
  (`BL-633`).
- **Eine Seite in PHP versteckt keinen Fehler der Datenbank mehr, die Prüfrollen sind wieder schnell, und das Update
  dauert rund zwei statt vierzehn Minuten** (`BL-620` bis `BL-623`, `BL-625`; Skizze H, Welle S89). Im ersten Projekt
  in PHP zeigte die Startseite eine leere Liste, wenn die Datenbank nicht erreichbar war, als wären alle Einträge weg.
  Das Kit hatte es selbst verlangt: Ein Test aus der Kaskade davor lud die Seite ohne Datenbank, und `plan` ließ das
  Modell die Seite ändern statt den Test. Jetzt gibt das Kit so einem Test die leere Datenbank dazu, ohne Modell; was
  er prüft, bleibt. Einen Code, der einen unerwarteten Fehler still verschluckt, nimmt `plan` nicht an, und Bau und
  Frank bringen keinen neu hinein (`PHP11`). Meldet der Mensch so einen Fehler, darf Franks Test ihn auch ohne
  Datenbank zeigen. Zu jedem gemeldeten Fehler nennt der Berater jetzt den genauen Text, der danach dastehen soll;
  fehlt er, hält `frankfix` vor dem Lauf an, statt den Fehler nach drei vergeblichen Tests fallen zu lassen. Harry und
  Marv lesen wieder nur die Dateien ihrer Naht; wer sie benutzt und was der Auftrag sagt, sieht das Modell erst, wenn
  es einen Fund gegenprüft. Ein Fehlalarm endet dort in einer halben Minute, ohne Test und ohne Frank, und das
  Beutebuch nennt zu einem echten Fund, was der Mensch am Programm merkt. Im local kit laufen beide Suiten des
  Selbsttests auf mehrere Prozesse verteilt, wenn `pytest-xdist` da ist; ohne `--lokal` bleibt der Selbsttest, wie er
  war.
- **Zwei Testläufe mit Datenbank stören sich nicht mehr** (`BL-618`; Skizze H, Welle S88a). Die Tests in PHP starten
  einen eigenen Server von MariaDB, und jeder räumte beim Start die Zwischendateien des anderen aus `/tmp`. Lief
  daneben ein zweiter, war ab und zu ein Test rot, ohne dass dem Code etwas fehlte. Jetzt hat jeder Server seinen
  eigenen Ordner dafür. Die Vorlage der Verbindung nennt in ihrer Fehlermeldung nur noch den Namen der Datei mit den
  Zugangsdaten, nicht mehr den vollen Pfad des Rechners (`BL-619`).
- **Der Auftrag des Menschen gilt vor einem Fund** (`BL-613` bis `BL-617`; Skizze H, Welle S88). Im ersten Projekt in
  PHP widersprach ein Fund dem Auftrag, Franks Fix dafür brach zwei Abnahmetests, und das Kit riet dem Menschen,
  einen davon umzuschreiben. Jetzt erkennt es ohne Modell, ob ein rot gewordener Abnahmetest einen Text prüft, der
  wörtlich im Auftrag steht. So einen Test passt kein Frank-Fix an; der Berater empfiehlt, den Fund nicht weiter zu
  verfolgen, und `werkbank.py frankfix --verwerfen HM-<n>` trägt das ein. Axel sieht die gebrochenen Tests und den
  Auftrag dazu, Harry und Marv sehen, wer die geprüften Dateien benutzt, und der Berater sagt über das
  Programm, was es heute tut, nicht, was es mit einem zurückgenommenen Fix tat. `handabnahme` erkennt nummerierte
  Schritte ohne Codeblock, etwa Klicks auf einer Seite, und nennt bei jedem weiteren Aufruf ein Ergebnis.
- **`plan` hält nicht mehr an Texten im HTML einer Seite in PHP und nicht an Beispielen** (`BL-605` bis
  `BL-612`; Skizze H, Welle S87). Im ersten Projekt in PHP hielt `plan` dreimal nach je rund 12 Minuten am
  Wortlaut-Abgleich, obwohl der Entwurf stimmte: Er suchte die Texte, die der Auftrag in „…“ nennt, nur in
  Zeichenketten von PHP und nicht im HTML einer Seite, und er verlangte auch ein Beispiel mit „etwa“ davor Zeichen
  für Zeichen. Jetzt zählt das HTML einer Seite wie eine Zeichenkette, ein Text in „…“ direkt nach „etwa“ oder
  „z. B.“ ist ein Beispiel (ob der Code es trifft, prüft der Abnahmetest), und ein fehlender Text geht an die Stufe
  der Datei, die sein Punkt der Schnittstelle nennt, nicht an die mit der ähnlichsten Zeichenkette. Dabei gefunden:
  Ein Text in einer Funktion, die eine Stufe ersetzt, zählte als da, weil das Kit die Datei der Stufe Zeichen für
  Zeichen las. Nach einem Halt am Wortlaut sagt der Hinweis des Kits dem Berater, wie er einen Fehler des Kits
  erkennt: Steht der Text im Entwurf, fährt er den Plan nicht noch einmal, sondern legt es dem Menschen vor. Im Fokus
  des Plans darf eine Naht den Ordner unter `src` vorn tragen (`logik/datum.heute`), wie bisher den ganzen, oder den
  Ordner statt der Datei (`daten.schema_anlegen`), wenn genau eine Stufe die Funktion nennt. Und ein
  Test ohne `db=` erreicht die Datenbank zum Ausprobieren nicht mehr: Bisher hätte eine Seite, die die Datenbank liest,
  über `einstellungen.ini` die echte geöffnet; jetzt zeigt die Brücke ohne `db=` auf keine, und der Test scheitert
  mit dem Hinweis, `db=db` mitzugeben. Verschreibt das lokale Modell einen Namen, den die Schnittstelle nennt, um ein
  oder zwei Buchstaben, setzt das Kit ihn in Schnitt und Code selbst richtig (in PHP; nie im SQL oder in Texten,
  nie bei Funktionen von PHP oder aus dem Projekt); im Feld verschrieb es denselben Namen achtmal in Folge.
- **Ein frisches Projekt in PHP hält die Zugangsdaten seiner Datenbank aus git** (`BL-604`; Skizze H, Welle S86).
  Der Installer trug `/einstellungen.ini` nur ein, wenn `.gitignore` schon lag; in einem frischen Projekt fehlte die
  Zeile. Jetzt stehen `/einstellungen.ini` und `/einstellungen.sql` nach jeder Einrichtung und jedem Update darin.
- **Kein Fix mehr für eine Änderung, die es nicht gab** (`BL-573`; Skizze H, Welle S73). Harry und Marv sehen im
  Diff über jedem Abschnitt, zu welcher Funktion die geänderten Zeilen gehören; bisher stand dort, was git nennt: die
  Zeile vor dem Abschnitt. Sagt ein Fund, dass etwas bleibt, wie es ist, lässt das Kit seinen Test ohne Modell auch
  am Stand vor der Kaskade laufen. Scheitert er dort genauso wie jetzt, behebt Frank nichts, und der Fund wird eine
  Vermutung an den Menschen. Im Feld nannte Harry eine alte Fehlerbehandlung neu, und Franks Fix entfernte sie.

- **Ein A reicht für die ganze Kaskade, auch nach einem Halt; `plan` kennt Platzhalter in geschweiften Klammern**
  (`BL-571`, `BL-572`; Skizze H, Welle S72). Mit der Freigabe A richtet der Berater nach einem Halt, was er belegen
  kann, sagt es in einem Satz und fährt denselben Befehl ohne neue Frage wieder; erst nach dem dritten Halt desselben
  Befehls fragt er. Im Feld fragte er nach zwei Halten von `plan` zweimal neu, obwohl A galt. Ein Platzhalter wie
  `{name}` in einem Text des Auftrags steht jetzt wie `<name>` für einen Wert, auch im Code der Vorlagen; im Feld
  hielt `plan` zweimal an „Rang {i}. {name}: {punkte} Punkte“, obwohl der Code die Zeile richtig schrieb.

- **Harry und Marv melden nicht noch einmal, was schon offen ist; der Closeout findet die Tests je Punkt**
  (`BL-568`, `BL-569`; Skizze H, Welle S71). Der Auftrag eines Punkts nennt jetzt die offenen Funde mit
  Titel und der Stelle im Code; derselbe Fehler an einer weiteren Stelle bleibt ein eigener Fund. Im Feld
  waren von zwölf Funden sieben Doppel desselben Fehlers. Die Belege für Antwort 1 des Closeouts nennen je
  Stufe die Fälle des Abnahmetests mit Namen; im Feld hatte der Berater einen Punkt offen genannt, den ein
  Test belegte.

- **Kein Halt mehr an Texten, die bleiben, und keine erfundenen Felder in Tests** (`BL-564` bis `BL-566`;
  Skizze H, Welle S69). `plan` zählt einen Text in Anführungszeichen, der im Code in einer Funktion steht,
  die keine Stufe ändert, als vorhanden; im Feld lief `plan` deshalb dreimal. Jeder neue Test, ob für
  `plan`, einen Frank-Fix oder die Angreifer, wird neu geschrieben, wenn seine Attrappe Felder eines Dienstes
  nennt, die die echte Antwort im Auftrag nicht hat; Harry und Marv sehen diese Antwort jetzt auch. Im Feld
  hatte Harry eine Form erfunden, und Frank baute toten Code dafür.

- **Ein Dienst im Netz kommt mit seiner echten Antwort in den Auftrag** (`BL-560` bis `BL-562`; Skizze H,
  Welle S67). Fragt das Programm einen Dienst im Netz ab, steht im Auftrag jetzt je Abruf seine echte Antwort,
  aus der Doku des Dienstes oder einmal vom Menschen abgerufen; fehlt sie, hält `plan` an, bevor das Modell
  rechnet. Im Feld hatte der Auftrag die Antworten aus dem Gedächtnis beschrieben, falsch, und alle Tests
  waren grün, weil ihre Attrappen dieselbe Annahme trafen; erst die Handabnahme mit dem echten Schlüssel
  zeigte den Fehler. Eine Vermutung, die sich beim Ausprobieren nicht zeigt, vermerkt der Berater jetzt
  selbst (`werkbank.py frankfix --geprueft`), und `--verwerfen` geht auch über die Kommandozeile.

- **Was der erste Frank-Fix zeigte** (`BL-556`, `BL-557`; Skizze H, Welle S66). Der Commit zu jedem Fehler
  eines Frank-Fix sagt jetzt, wie er ausging: erledigt, an den Menschen eskaliert, kein Fund oder ein Doppel;
  vorher stand überall „erledigt“, und der Berater verzählte sich. Tests geben dem Programm nur Texte, wie von
  der Kommandozeile; ein Test mit einem Pfad hatte Frank dazu gebracht, den Code dafür zu verbiegen.

- **Der Frank-Fix im Diagramm, mit eigener Frage, und kein Fehler doppelt** (`BL-553` bis `BL-555`; Skizze H,
  Welle S65). Was Frank ohne Kaskade repariert hat, steht jetzt als Kasten mit runden Ecken im Diagramm, und
  nach dem Frank-Fix schreibt das Kit das Diagramm neu. Vor dem Lauf fragt der Berater nach dem Frank-Fix
  statt nach der Kaskade. Beim ersten Frank-Fix im Feld stand jeder Fehler doppelt in der Datei, und zwei
  wurden zweimal behoben; ein Block zu einer Vermutung gehört jetzt zu ihr, und derselbe Fehler läuft nur
  einmal.

- **Das Diagramm ist lesbar und ganz; ungeprüfte Vermutungen werden nicht mehr weggeraten** (`BL-549` bis
  `BL-551`; Skizze H, Welle S63). Nach Kaskade 3 im Feld waren die Kästen der Kaskaden schmal, ihr Text nach
  90 Zeichen gekürzt, und die Liste darunter endete mitten im Wort. Jetzt stehen die Kaskaden in einer
  Linie, jeder Text ganz. Drei Vermutungen von Harry und Marv waren echte Fehler, doch ihre Tests liefen
  nie: Sie konnten das Programm nicht laden, und das Kit ließ empfehlen, die Vermutungen nicht weiter zu
  verfolgen. Ein Test des Modells setzt den Pfad zum Programm jetzt selbst, wo das Projekt ihn nicht setzt,
  und eine Vermutung ohne gelaufenen Test probiert der Berater aus, bevor er etwas empfiehlt. Die Anleitung
  erklärt beides mit Beispielen.

- **Cline findet das Terminal des Beraters auch ohne Merkzettel** (`BL-548`; Skizze H, Welle S62). Nach
  dem Update auf S61 startete Cline den Berater nicht mehr: Er hatte sich noch kein Terminal gemerkt, und
  der Hook tippte nur dorthin. Kennt Cline sein Terminal nicht oder hängt es an keinem Bildschirm mehr,
  gilt jetzt das einzige Terminal mit tmux im Projekt als seins; bei zweien rät Cline nicht, und ein
  Terminal ohne tmux, wie das zum Ausprobieren, bekommt nie etwas. Die Anleitung sagt es mit einem Beispiel.

- **Was zwei Kaskaden im nächsten Feld zeigten** (`BL-541`, `BL-543` bis `BL-547`; Skizze H, Welle S61). `plan`
  darf den Startblock in einer Stufe anlegen, die eine Datei ändert; bisher verwarf es ihn, und das Modell
  ließ den Einstieg weg. Der Bau verlangt den Startblock auch beim Ändern, und ein neues `# noqa` zählt
  als Befund statt als Ausweg. Die Handabnahme warnt, wenn ein Programm beim Aufruf nichts tun kann. Die
  Zeiten ohne LM Studio bekommt der Berater nur noch bei einem Programm, das ein Modell anspricht; sonst
  führten sie ihn in die Irre. Der Testschreiber macht aus `from src import liga` `import liga`.

- **Ein Einstieg ohne Startblock und eine Naht wie ein Paket** (`BL-541`, `BL-542`; Skizze H, Welle S60).
  Legt eine Stufe ein Modul in Python mit `main` an, aber ohne `if __name__ == "__main__":`, scheitert der
  Versuch, und der nächste bekommt den Grund; bisher fiel das erst bei der Handabnahme auf, weil
  die Tests `main()` direkt rufen. Eine Stufe darf einen fehlenden Startblock nachtragen. `plan`
  nimmt eine Naht im Fokus auch, wenn das Modell sie wie ein Paket schreibt (`src.liga.main`).

- **Der Installer zeigt auch bei der Suite der Werkbank, dass er arbeitet** (`BL-524`; Skizze H, Welle S54).
  Nach den Regressionstests lief die Suite der Werkbank rund sechs Minuten ohne Ausgabe, und der Installer sah
  eingefroren aus. Jetzt zeigt sie ihren Fortschritt wie die Regressionstests, in beiden Installern und in den
  Selbsttests des Kits.

- **Der Berater stellt eine Frage auf einmal, und ein Versuch ohne LM Studio wird keine Kaskade** (`BL-521`
  bis `BL-523`; Skizze H, Welle S53). Der Berater stellt eine Frage je Nachricht, nur mit den Buchstaben, die
  es gibt; sind es mehrere Punkte, fragt er zuerst, ob alle wie empfohlen gelten sollen. Das Kit merkt sich,
  von wann bis wann LM Studio aus war, und sagt es dem Berater. Hast du dein Programm in dieser Zeit
  ausprobiert, fragt er dich, ob es auch ohne LM Studio gehen soll, statt die nächste Kaskade darauf zu bauen.
  Nach Strg+C sagt die Meldung im Terminal, dass LM Studio jetzt aus ist.

- **Der Berater behält, dass LM Studio vor seinem Start aus war, und ein angehaltener Lauf wartet auch nach
  einer Verdichtung auf deine Antwort** (`BL-518` bis `BL-520`; Skizze H, Welle S52). Wie LM Studio vor dem
  Start des Beraters war, sagt ihm jede Anfrage bis zum nächsten Lauf, nicht nur die erste. Kam nach einem
  Halt ein Update des Kits, fährt der Berater den Lauf neu wie jeden, mit der Frage zum Selbst-Fahren, statt
  dir Strg+C und die Zeile zu geben. Verdichtet Cline den Verlauf, hält das Kit deine alte Antwort nicht für
  eine neue: Nach einem Halt fährt derselbe Befehl erst nach deiner neuen Antwort.

- **Der Berater gibt LM Studio nach 30 Minuten ohne Anfrage frei, und ein Auftrag darf einen Text wegfallen
  lassen** (`BL-513` bis `BL-517`; Skizze H, Welle S51). Nach 30 Minuten ohne Anfrage und ohne Lauf endet der
  Berater selbst, wie mit Strg+C; die nächste Nachricht in Cline startet ihn wieder. Lädt LM Studio das Modell
  nach der Frist selbst nach, gilt die Frist des Kits (15 Minuten), nicht seine (60). Ein Zitat in der
  Schnittstelle, dessen Satz sagt, dass der Text wegfällt, verlangt `plan` nicht mehr im Code. `kit-melden
  pruefen` findet auch Teile des Projektnamens, und `ablegen` sagt, dass die Meldung damit angekommen ist;
  pushen tut sie nur der Maintainer, nie ein Berater.

- **Der Berater weiß, wie LM Studio vor seinem Start war, und steuert es nicht selbst** (`BL-507` bis
  `BL-512`; Skizze H, Welle S50). Startet ihn die Nachricht des Menschen neu, sagt ihm die erste Anfrage,
  ob LM Studio bis eben aus war oder ohne Modell, so wie der Mensch es beim Ausprobieren vorfand.
  Fährt er einen Befehl, der ein Modell lädt oder entlädt oder den Server startet oder stoppt, oder pytest
  selbst, sagt ihm die nächste Anfrage, was dafür gilt. Was der Mensch von seinem Lauf berichtet, ist für
  ihn die Tatsache. Die Antwort der Handabnahme ist alles, was der Mensch nach der Vorlage schreibt, und
  die Prüfung der Schritte erkennt ein Skript, das mit `./` nicht startet.

- **Der Hinweis nach einem Lauf bleibt stehen, und die Tests des T.E.A.M. sehen überall, was git kennt**
  (`BL-501` bis `BL-505`; Skizze H, Welle S48). Den Hinweis des Kits nach einem Lauf trug nur die erste
  Anfrage danach; jetzt trägt jede weitere eine kurze Erinnerung, bis der Mensch wieder schreibt. Die
  Bestandsprüfung von `bau`, Frank, die Durchsicht und die volle Suite der Vollautomatik fahren pytest wie
  `plan` in einer Kopie mit dem, was git kennt (neu: `werkbank.py suite`); eine Datei, die das Programm beim
  Ausprobieren anlegt, macht keinen Bestand mehr rot. „Bestand rot“ nennt vorn die roten Tests und woran.
  Die Schritte der Handabnahme rufen das Programm in je einer Zeile, und ein zweiter Aufruf prüft sie. Die
  Karte für Tests zeigt eine Attrappe mit einer Zeile je Aufruf und verlangt die Quellen von jedem Test.

- **`plan` prüft die alten Tests aller Stufen gleich nach dem Entwurf und sagt, woran ein Test rot ist**
  (`BL-496` bis `BL-500`; Skizze H, Welle S47). Bisher prüfte `plan` vorhandene Tests erst nach dem
  Abnahmetest jeder Stufe und hielt je Lauf an einer, nach bis zu einer halben Stunde. Jetzt fährt es sie
  gleich nach dem Plan gegen alle Stufen; eine Vorlage, die einen davon rot macht, bekommt eine Runde, und
  was rot bleibt, nennt ein Halt für alle Stufen auf einmal. Halte nennen, woran ein Test rot ist; ein Test,
  der kein Python ist, kommt mit Grund und Zeile zurück. Die Karte „Fallen“ für Bash nennt `&` im Ersatz von
  `${wert//muster/ersatz}`. Als geändert gilt ein alter Test nur, wenn die Schnittstelle des Auftrags genau
  diese Änderung verlangt.

- **Die Frage zum Selbst-Fahren sagt, worum es geht; ein Auftrag außer Form fällt vor dem Plan auf**
  (`BL-494`, `BL-495`; Skizze H, Welle S46). Über der Frage nennt `werkbank.py stand` den Satz für den
  Menschen: wo die Kaskade steht, was der Lauf tut und wie lange er etwa dauert. Vor dem Plan prüft `stand`
  den Auftrag mit den Regeln von `plan` und nennt keine Zeile, bis er in Form ist. Bisher kam die Frage
  allein, und ein Auftrag außer Form fiel erst im Lauf auf.

- **Nach einem Update fährt der Berater das Ausprobieren selbst, und Nummern bleiben** (`BL-491` bis `BL-493`;
  Skizze H, Welle S45). Den Befehl `werkbank.py handabnahme` fährt der Berater selbst, wie `stand`; nur
  das Programm des Projekts startet er nicht. `werkbank.py verwerfen <auftrag>` lässt `zurueckgenommen.md`
  im Ordner der Kaskade, das ihre Nummer hält, und der Satz von `stand` zu einer Lücke in den Nummern sagt:
  keine Kaskade umbenennen. Die erste Anfrage nach dem Start des Vermittlers trägt den Hinweis, zuerst
  `stand` zu fahren. Bisher bekam der Mensch den Befehl zum Abtippen, und eine Kaskade wurde umbenannt.

- **Ein hinfälliger Auftrag wird erkannt und zurückgenommen** (`BL-488` bis `BL-490`; Skizze H, Welle S44).
  Hält `plan`, weil Stufe 1 nichts Neues bringt, nennt `werkbank.py stand` die grünen Tests und sagt, dass
  zuerst zu prüfen ist, ob das Verhalten schon steht; ab dem zweiten Halt sagt es, dass ein schärferer
  Auftrag nichts ändert. Stützt sich ein Auftrag auf eine Vermutung ohne roten Test, nennt `stand` sie mit
  ihren Reproschritten, bevor `plan` läuft. `werkbank.py verwerfen <auftrag>` nimmt einen hinfälligen
  Auftrag samt Plan zurück, solange keine Stufe gebaut ist. Bisher schärfte der Berater den Auftrag, bis er
  selbst sah, dass es nichts zu bauen gab.

- **Der Abschluss einer Kaskade, die einen eskalierten Fund behebt, endet mit einer klaren Frage** (`BL-482` bis
  `BL-486`; Skizze H, Welle S42). Ist der Fund bewiesen behoben, nennen `stand` und `fakten` den Beweis und
  die Frage an den Menschen, ihn auf überholt zu setzen; auf sein Ja fährt der Berater `werkbank.py doppel
  HM-<n> --setzen`, und Franks Test kommt als Regressionstest in den Testordner, wenn die Suite mit ihm
  grün bleibt. Am Ende legt der Berater offene Punkte als Fragen mit A, B, C vor und fährt Befehle selbst.
  `beutebuch.py set` schreibt „überholt“, auch wenn „ueberholt“ getippt ist, und die belegte Sperre nennt
  dem Berater `werkbank.py fahren`. Bisher las der Berater einen behobenen Fund gegen die Entscheide und
  gab dem Menschen einen Befehl zum Abtippen.

- **`plan` passt Tests an, die ins Projekt schreiben, wenn der Auftrag sie nennt** (`BL-480`, `BL-481`;
  Skizze H, Welle S41). Legt ein grüner Test eine Datei im Projektordner an, die andere Tests rot macht, und
  nennt der Auftrag ihn (`Geänderte Datei: <Pfad>`), lässt `plan` ihn vom Testschreiber so umschreiben, dass er
  unter `tmp_path` schreibt; jeder Fall und jede Prüfung bleibt, und der ganze Lauf muss danach grün sein.
  `werkbank.py fahren` nimmt eine mitgegebene Zeile hin und fährt die von `stand`. Bisher hielt `plan` daran
  immer wieder an, weil es nur rote Tests anpasste.

- **`plan` nennt die Ursache, wenn Tests nur nach anderen Tests rot sind** (`BL-474` bis `BL-477`;
  Skizze H, Welle S38). Macht die Vorlage vorhandene Tests rot, fährt `plan` jede rote Testdatei allein; ist
  sie so grün, sagt der Halt, welche Datei der ganze Lauf im Projektordner anlegt und welche Tests sie anlegen.
  Entfällt beim Planen eine Stufe, steht es im Plan, im Protokoll und in `werkbank.py stand`; das Briefing
  lässt einen grünen Plan erst auf Wort des Menschen verwerfen. `stand` nennt die Entscheide des Auftrags und
  Axels Befund neben einem eskalierten Fund und sagt, wenn die Nummer einer Kaskade eine Lücke lässt.
  Bisher hielt `plan` mit den Opfern an, und der Berater suchte die Ursache selbst.

- **Nach einem Strg+C im Bau fährt derselbe Befehl der Sequenz weiter** (`BL-469`; Skizze H, Welle S36). Ein
  abgebrochener lokaler Aufruf ist auf sauberem Baum keine Kostenlücke mehr, auch nicht für den
  Konsistenz-Check der Sequenz; bisher hielt sie danach bei jedem Anlauf mit Exit 3 an. Dazu: `werkbank.py
  stand` nennt jede uncommittete Datei vor dem nächsten Lauf (`BL-470`) und lässt eskalierte Funde erst gegen
  die Entscheide im Auftrag lesen (`BL-471`); ein zweiter Aufruf von `abschluss` steht im Protokoll
  (`BL-472`); das Briefing sagt, wie der Berater die Tests einer geänderten Ausgabe findet (`BL-473`).
- **Nach dem Bau der Werkbank läuft die volle Suite** (`BL-464`; Skizze H, Welle S35). Die Werkbank prüft jede
  Stufe nur mit den Tests der Änderung; jetzt fährt die Vollautomatik am Ende der Bauphase alle Tests, rot
  setzt das Gate (Exit 44), und der Abschluss findet ihr Log. Dazu das Briefing des Beraters: kein Neustart von
  Hand, die Zeile für den Menschen frisch aus `stand`, „committet“ erst, wenn `git` es zeigt, und Exit 46 am
  Ende der Sequenz als normaler Gang (`BL-465` bis `BL-467`).
- **Eine schon gebuchte Kaskade bucht der Berater nicht noch einmal** (`BL-462`; Skizze H, Welle S34). Trägt
  der Ledger für die Kaskade schon eine Zeile der Rollen oder des Baus, nennt `werkbank.py stand` im Schritt 4
  nur noch den Commit. Bisher nannte es das Buchen, und die zweite Buchung endete mit Exit 1.
- **Eine Kaskade füllt wieder 3 bis 5 Stufen** (`BL-457`; Skizze H, Welle S32). Die Regel „Eine Kaskade, eine
  Verantwortung“ nennt jetzt auch die Größe: Ist eine Fähigkeit kleiner, nimmt der Auftrag die nächsten Schritte
  derselben Skizze dazu. Zuletzt bauten die Kaskaden je eine Stufe. Dazu: ein Fehler des Plans ist kein Fund im
  Beutebuch (`BL-458`), und das Buchen der Kosten committet den Ledger im selben Befehl (`BL-459`).
- **Eine Naht des Fokus mit dem Ordner davor bringt `plan` nicht mehr zu Fall** (`BL-456`; Skizze H, Welle
  S31). Schreibt das Modell `naht: src/<datei>.<funktion>: …`, fällt der Ordner einer Datei aus dem Schnitt weg,
  wie seit S14a die Endung. Bisher endete `plan` nach drei solchen Antworten mit Exit 6.
- **Ein alter Test, den eine Stufe mit Absicht ändert, fällt schon im Plan auf** (`BL-453`; Skizze H, Welle
  S29). `plan` fährt die vorhandenen Tests der Datei jeder Stufe gegen die Vorlage. Nennt der Auftrag die
  Testdatei, passt der Testschreiber ihre roten Fälle an, so dass sie vor und nach der Stufe gelten; bau legt
  die Fassung vor dem Modell hin und committet sie mit (`bestand:` im Bauauftrag). Sonst hält `plan` mit Exit 7
  an und nennt den Test. Bisher hielt ein solcher Test erst den Bau auf, dreimal.
- **`verwerfen` räumt auch einen committeten Plan, solange keine Stufe gebaut ist** (`BL-452`; Skizze H,
  Welle S29), in einem eigenen Commit. Bisher stand eine Kaskade still, deren Plan committet und veraltet war.
- **Der Berater gibt die Sequenz wörtlich und ganz weiter** (`BL-454`; Skizze H, Welle S29), und zusammen mit
  einer Frage A, B oder C gibt er keinen Befehl.
- **Eine Stufe, die nichts Neues bringt, fällt schon im Plan auf** (`BL-448`; Skizze H, Welle S27). Sind
  ihre Abnahmetests schon vor ihr grün, legt `plan` die letzte Stufe mit der davor zusammen, ohne einen
  Test zu verlieren; bringt schon Stufe 1 nichts Neues, hält `plan` an (Exit 7). Bisher lehnte erst `bau`
  die Stufe ab.
- **`stand` führt nach einer Ablehnung, beim Ledger und bei der Domäne** (`BL-447`, `BL-449`, `BL-450`;
  Skizze H, Welle S27). Nach einer abgelehnten letzten Stufe heißt der nächste Schritt Closeout statt eines
  neuen Laufs der Sequenz; steht `.budget-ledger` uncommittet, sagt `stand`: mit committen; Schritt 4 nennt
  die Domäne aus der Konfiguration statt `<domaene>`.
- **Ein Auftrag mit neuer Testdatei hält `plan` vor dem Modell an** (`BL-444`; Skizze H, Welle S25). Die
  Tests schreibt die Werkbank selbst, je Stufe einen Abnahmetest; nennt ein Auftrag eine neue Datei unter
  dem Testordner, endet `plan` sofort mit Exit 7 (über `architekt.sh` 46) statt nach einer roten
  Selbstprüfung. Der Schnitt nennt dem Modell den Grund, wenn es eine Stufe für eine Testdatei schneidet.
- **Einen roten Plan nennt `stand` beim Namen** (`BL-445`; Skizze H, Welle S25). Das Ende jedes Laufs von
  `plan` steht im Protokoll, `stand` erkennt einen Plan aus einem roten Lauf an seinem Entwurf und rät
  nicht mehr, ihn zu committen, und `werkbank.py verwerfen <plan>` räumt einen Plan weg, der nicht
  committet ist.
- **`--lokal` nimmt den Cache von Python aus Git** (`BL-443`; Skizze H, Welle S24). Die Tests des local
  kit laufen immer mit pytest, und `tests/__pycache__/` lag als unversionierte Dateien im Arbeitsbaum;
  VSCodium bot sie zum Commit an. Der Schritt der Werkbank im Installer trägt `__pycache__/` in die
  `.gitignore` ein, auch beim Update.

- **Im Abschluss nennt `fakten` Franks Test und Axels Akte, und eine belegte Sperre nennt den Berater**
  (`BL-438`, `BL-439`; Skizze H, Welle S22). Im Feld meldete `fakten` zu zwei Funden, ihr Test sei
  nicht da. Franks Test lag aber unter `plans/frank/` und war grün, denn ein anderer Fix hatte den
  Fehler behoben, und der Berater plante darauf eine Kaskade für zwei behobene Fehler. Jetzt lässt
  `fakten` Franks Fassung in einer Wegwerf-Kopie laufen und nennt ihr Urteil, die Commits seither und
  die Akte; ist der Test grün, heißt die Frage an den Menschen „überholt?“. Außerdem ließ der Berater
  den Abschluss fahren, während er selbst die Sperre von LM Studio hielt. Die Meldung nennt jetzt den
  Berater und den Weg, und sein Briefing nennt die 42 von `architekt.sh`.

- **Die Schlussmeldung des Updates rät nicht mehr, einen Cache von Python zu committen**
  (`BL-437`; Skizze H, Welle S21). Im Feld lag vor einem Update `tests/__pycache__/`
  im Baum, und die Meldung nannte jede Datei darin unter „Getrennt committen“. Jetzt
  stehen Pfade unter `__pycache__/` in keiner Liste und nie im Commit des Updates;
  eine Zeile nennt ihre Zahl.

- **Axel erkennt ein Doppel auch in einem Projekt in Bash** (`BL-436`; Skizze H,
  Welle S20). Im Feld fanden Harry und Marv denselben Fehler dreimal; Franks Fix zum
  ersten behob alle drei, und die Tests der beiden anderen waren danach ohne
  Änderung grün. Axel sollte sie als Doppel erkennen, bekam aber keinen Kandidaten,
  denn er suchte nur in Dateien `src/….py`. Beide Funde gingen an den Menschen.
  Jetzt kommen die Endungen aus der Tabelle der Sprachen, wie bei Frank seit Welle
  S8c2, und der Auftrag an Axel nennt die Sprache und zäunt das Skript in Bash ein.

- **`stand` sagt, wenn nach einem Halt ein Update kam, und ein Cache von Python hält
  die Sequenz nicht an** (`BL-432`, `BL-433`; Skizze H, Welle S19). Im Feld suchte
  der Berater nach einem Update fast zwei Stunden die Ursache eines Halts, die das
  Update schon behoben hatte: `stand` nannte den Halt, aber nicht das Update danach.
  Jetzt sagt es das und nennt den Neustart ab der Stufe in `.ralph-state` mit
  Schritt 2 der Sequenz, denn Schritt 1 setzt `.ralph-state` auf 1. Ein pytest des
  Beraters legte `tests/__pycache__/` an; die Startprüfung hätte den Baum als
  schmutzig gemeldet, `--pruefen` mit Exit 3, und Schritt 2 der Sequenz hätte vor
  dem Loop gehalten. `__pycache__/` zählt jetzt in beiden Bahnen als Laufzeit, und die Warnung
  beim Rollenstart nennt Laufzeit und Werkzeugordner nicht mehr.

- **In Bash bleibt der Startblock am Ende, und eine Stufe kann ihn verdrahten**
  (`BL-429`; Skizze H, Welle S18). Aus dem Feld: Im Bau hängte das Modell neue
  Funktionen hinter den Startblock, und `bau` ließ das durch; die Selbstprüfung
  des Plans hatte sie vor die Zuweisungen gesetzt. Die Stufe, die den Startblock
  verdrahten sollte (`funktion: start`), war dann nicht zu bauen: Das Modell
  schob Wächter und Zuweisungen ans Ende, wie es richtig ist, und `bau` lehnte
  dreimal ab, „geändert außerhalb von funktion: start“. Jetzt zählt ein Block im
  Wächter auch vor der letzten Funktion zum Startblock, eine Zuweisung darf
  unverändert mit ihm wandern, `bau` lehnt eine neue Funktion hinter dem Wächter
  ab und nennt den Grund, der Bauauftrag in Bash nennt die Regel, und die
  Selbstprüfung setzt Neues in einer Datei ohne Funktion hinter die Zuweisungen.
  Die drei Antworten des Modells aus dem Feld bestehen damit Zaun und Tests.
  Test: `geteilt/werkbank/tests/test_bl429_s18_startblock_bash.py`, am Stand
  davor rot (8 von 10).

- **Ein frisches Projekt mit Bash als Sprache kommt über die erste Stufe**
  (`BL-428`; Skizze H, Welle S17). Gemeldet aus dem Feld: `bau` lehnte die erste
  Stufe mit „Bestand rot (Code 5): no tests ran“ ab, bevor das Modell lief. Die
  Ausnahme für einen leeren Bestand galt nur für `stack = "python"`, obwohl die
  Tests eines Produkts in Bash pytest bleiben. Jetzt gilt sie für jeden Stack,
  dessen Tests pytest fährt; ein roter Bestand bleibt rot. Test:
  `geteilt/werkbank/tests/test_bl428_s17_leerer_bestand_bash.py`, am Stand davor
  rot (8 von 9).

- **Die Tests des Kits laufen auch in einer Installation mit `--lokal`**
  (`BL-423`; Skizze H, Welle S15b). Beim Einrichten des nächsten Projekts nach
  dem Howto brach der Selbsttest des Installers schon beim Sammeln ab:
  `test_bl15_reproducer_zeile_ankertauglich.py` suchte seine Zeile in der
  `CLAUDE.md` des Projekts, die `--lokal` seit Welle S15a nicht mehr anlegt.
  Jetzt überspringt er die Regeldatei in einem Projekt mit `AGENTS.md` sichtbar,
  mit `Kit-BL-423` im Grund. Durchgerutscht war es, weil die Tests aus S15a ohne
  Selbsttest installierten und `kit-test.sh` in der Installation mit `--lokal`
  nur die Suite der Werkbank fuhr; jetzt fährt Schritt 5d auch `team/tests`,
  sichtbar über den Mitschnitt (pwsh: Schritt 6d, blind). Der Wächter aus
  `BL-179` liest jetzt Fortsetzungszeilen mit; an einer solchen sah er beim
  ersten Wurf vorbei. Gemessen vor dem Fix: 2036 passed, 1010 skipped, 1 Fehler,
  eben dieser. Das Howto nennt als Prüfbefehl jetzt `python3 -m pytest -q
  tests`: Ohne Ordner sammelt pytest auch die Tests des Kits unter `team/` ein,
  5493 statt der eigenen (`BL-424`, teilweise). Tests:
  `geteilt/tests/test_bl423_s15b_kit_tests_im_local_kit.py`, am Stand davor rot
  (3 von 3), und ein neuer Fall in `test_bl179_selbsttest_laeuft_sichtbar.py`.

- **Der Selbsttest verträgt ein Ledger mit 0 USD** (`BL-403`; Skizze H, Welle
  S11a). `test_bl29::test_echtes_budget_ledger_bleibt_parsebar` verlangte eine
  Summe größer als 0, sobald das Ledger Zeilen trägt. Im local kit bucht jeder
  Lauf mit `auth` `lokal` 0.0000 USD; nach dem Update auf Welle S10 war der
  Selbsttest in `Feld J` deshalb rot (1 failed). Jetzt verlangt der Test eine
  Summe größer als 0 nur, wenn eine Zeile mehr als 0 USD trägt, sonst 0. Test:
  `test_ein_ledger_nur_mit_lokalen_laeufen_summiert_null` in derselben Datei;
  am Stand davor rot.
- **Der Selbsttest gilt auch in einem ganz lokalen Projekt** (`BL-391`; Skizze
  H, Welle S7f). Nach dem Update von `Feld J` war er rot: 22 failed, obwohl am
  Kit nichts kaputt war. 21 Tests kopieren die Konfiguration des Projekts und
  erwarten bei Ralph, Harry, Marv und Frank den Weg über die Agenten-CLI; in
  `Feld J` stehen alle sechs Wege auf `lokal`. Sie setzen jetzt die Wege der
  Vorgabe selbst (`conftest.wege_der_vorgabe`, `kopiere_konfig`), wie die
  Tests zu `BL-51` und `BL-52` die Bestandswerte. Der 22., `test_bl131`, las
  in einer Installation die `team.config.sh` des Projekts als Entrypoint und
  fand dort den Prüfbefehl mit `python3`; er lässt sie dort aus. `kit-test.sh`
  und `kit-test.ps1` fahren in Schritt 5 (pwsh: 6) alle Wege auf `lokal`, damit
  ein neuer Test dieser Art im Kit auffällt. Test:
  `test_bl391_s7f_der_selbsttest_ganz_lokal.py`; am Stand davor rot.
- **`werkbank.py stand` findet den Auftrag, bevor es einen Plan gibt**
  (`BL-392`; Skizze H, Welle S7f). Ohne `.ralph-plan` hieß der nächste Schritt
  immer „Schritt 1: der Auftrag“ — in `Feld J` auch, als der Auftrag von
  Kaskade 1 schon committet war, und der Berater fährt `stand` am Anfang jedes
  Gesprächs und nach jeder Verdichtung. Jetzt gilt ohne `.ralph-plan` der Plan
  zum Auftrag der höchsten Kaskade im Plan-Ordner: Schritt 2 (`architekt
  plan`), mit Plan Schritt 3 (`architekt aushaertung`). Test:
  `geteilt/werkbank/tests/test_kit_s7f_stand.py`; am Stand davor rot.

- **`bau` weist den Stack der eigenen Vorlage nicht mehr ab** (`BL-390`). Die
  Vorlage von `werkbank.toml` trägt `stack = "python"`, aber `wege.stack()`
  nahm ausdrücklich nur `dart` und `flutter`: `bau` endete in jedem Projekt
  mit der Vorlage mit Exit 3, bevor eine Stufe begann. Gekommen mit Welle
  S5a; gefunden beim Lesen für S8a. Ein ausdrückliches `python` gilt jetzt wie
  keins.

- **Die Startpruefung fand eine Planung aus einem anderen Ordner nicht und
  schlug vor, eine Sitzung unter der falschen Kaskade zu buchen** (`BL-379`;
  mit S4 entschieden, wie empfohlen). Sie suchte die Planungssitzung nur im
  Transkriptordner des Projekts. Plante der Architekt aus einem anderen Ordner
  und buchte dort, meldete sie die juengste Sitzung des Projekts — unter einer
  anderen Kaskade gebucht — und nannte deren ungebuchten Rest zum Buchen unter
  der neuen. Jetzt gilt die Planung als gebucht, wenn unter Kaskade N eine
  Architektenzeile mit einem Transkript steht, dessen Fenster nach dem Commit
  des Plans endet, gleich aus welchem Ordner (Startpruefung,
  `vollautomatik --pruefen`, `sitzungen-pruefen --kaskade N`). Eine Sitzung,
  die unter einer anderen Kaskade gebucht ist, schlaegt das Kit nie mehr zum
  Buchen vor; der Hinweis sagt stattdessen, wie man die Planung aus dem
  anderen Ordner bucht. Eine Architektenzeile, die nur Programmlaeufe traegt
  (S4), gilt dabei nicht als Zeile ohne Kennung, in der eine Sitzung stecken
  koennte — sie verdeckt eine ungebuchte Sitzung nicht. Test:
  `test_bl354_s4_der_architekt.py`, am Stand davor rot.
- **Ein Programmbefehl aus der Vorgabeform von `team.config.sh` hielt mit
  einem Grund an, der nicht zur Datei passte** (`BL-377`, Abnahmekaskade nach
  S2; mit S3 entschieden). In `NAME="${NAME:-…}"` beendet bash die Expansion an
  der ersten `}`: Aus `bau {plan} {stufe}` wurde `bau {plan {stufe}}`. Die
  Startpruefung pruefte beim Bau nur, ob der Befehl leer ist — der Lauf hielt
  erst in Phase 1. Jetzt prueft sie die Platzhalter des Baus wie die der
  Rollen und nennt eine offene Klammer mit ihrer Ursache und dem Weg (einfache
  Zuweisung); beide Vorlagen sagen es ueber den Befehlen. Test:
  `test_bl354_s3_der_zuruf.py`, am Stand davor rot.
- **Ein vertippter Weg einer Pruefrolle fiel am Einstieg still auf die
  Agenten-CLI zurueck** (gefunden beim Bau von S3). Die Startpruefung der
  Vollautomatik lehnte `TEAM_WEG_HARRY=lokla` ab; `./harry.sh` allein rief die
  CLI. Jetzt pruefen die Einstiege von Harry, Marv, Frank und Axel ihren Weg
  selbst und enden mit Exit 2. Test: `test_bl354_s3_der_zuruf.py`, am Stand
  davor rot.
- **Der Selbsttest des Updates war in `Feld H` rot: drei Kit-Tests hingen an
  ihrem Wirt** (Abnahmekaskade nach S2 von Skizze H, Update vom 2026-12-06,
  Linux). Sieben Faelle scheiterten, keiner am Code des Felds.
  `test_bl234_zitat_lint` gab dem Lint kein `--archiv`; der las darum das
  Archiv der Ablage, in der er liegt — im Projekt dessen eigenes, und dort
  stand `BL-6` als „erledigt" ohne Fettdruck und uebersteuerte den Status des
  Testbacklogs (drei Faelle). Jetzt steht das Archiv fest im Testprojekt.
  `test_bl202` las `plans/backlog-archiv.md` des Projekts als Archiv des Kits;
  er laeuft jetzt nur, wo der Installer liegt. Und `test_bl341_360_376` nannte
  seine volle Suite in jedem Fall `./voll.sh`: Der Parallellauf-Schutz
  (`BL-207`) sucht den Befehl in der Prozesstabelle der ganzen Maschine, und
  unter pytest-xdist (`-n auto` in der `pyproject.toml` des Felds) lief daneben
  die Suite eines anderen Falls mit 30 s Schlaf — drei Faelle endeten mit 0
  statt 44. Der Name ist jetzt je Aufruf eigen. In der Kit-Suite fiel nichts
  davon auf, sie laeuft nacheinander und im Kit. Beleg: im Feld 7 failed,
  1925 passed; nach dem Fix gruen, im Kit auch mit `-n 8`.

- **`kit-test.ps1` hielt in Schritt 3/9 an: woertliche Klammern in f-Strings
  galten als ungefuellte Platzhalter** (Windows-Nachweis 2026-12-05, pwsh).
  `auswerteregel.py`, `changelog.py` und `gegenprobe.py` tragen
  `f"{seit}^{{commit}}"` bzw. `{{datei}}` — Python, kein Platzhalter. Die
  Suche `\{\{[A-Z_]+\}\}` meint Grossbuchstaben, aber PowerShells `-match`
  ignoriert die Schreibweise; `grep -E` in `kit-test.sh` nicht, die
  bash-Bahn blieb gruen. Beide Platzhaltersuchen von `kit-test.ps1` (Schritt
  3/9 und die Briefings im Update-Pfad) vergleichen jetzt mit `-cmatch`. Ein
  Waechter am Text aller pwsh-Dateien in `test_bl122_native_exitcode.py`
  meldet jedes `-match` mit einer Klasse aus Grossbuchstaben ohne
  Kleinbuchstaben; am alten Stand nennt er genau die beiden Stellen.

- **Vier Tests der neuen pwsh- und Windows-Haelften scheiterten auf Windows an
  sich selbst** (Windows-Nachweis zu `BL-372`, `BL-337`, `BL-362` und
  `BL-341`, 2026-12-05, pwsh 7.7.0 und Git Bash). Der Lauf auf der
  Windows-Maschine fand fuenf rote Faelle, keinen davon im Kit.
  `FRANK_PWSH` ging mit einfachen Klammern durch `str.format` (`KeyError`
  vor jedem Lauf, beide `[pwsh]`-Faelle von `test_bl351_372_374`). Die
  CLI-Attrappe aus `test_bl337` war unter Windows ein `.cmd`, und `cmd.exe`
  schnitt Ralphs mehrzeiliges Briefing an der ersten Zeile ab, samt allen
  Schaltern dahinter — jetzt eine `.ps1`, wie es `BL-117` fuer den pwsh-Stub
  entschieden hat. `test_bl362_370` verglich einen Wert mit fuehrendem `/`,
  den Git Bash fuer ein natives Programm umschreibt. Und der Parallellauf-Fall
  aus `test_bl341_360_376` lief nur auf der bash-Bahn, deren `ps` unter Git
  Bash keine Kommandozeilen zeigt: Er ueberspringt dort jetzt mit dem Grund
  aus `test_bl207` und hat einen pwsh-Zwilling, der den bisher ungeprueften
  Schutz in `vollautomatik.ps1` faehrt. Jeder reparierte Fall ist am Stand vor
  seinem Eintrag rot, der pwsh-Zwilling mit abgeschaltetem Schutz.

- **Eine spaete Antwort ersetzte das Ergebnis der Rolle: Das Kit sah nur das
  letzte Ergebnis einer Sitzung** (`BL-337`, `Feld G` und `Feld H`, beide
  Bahnen). Headless haelt die CLI eine Sitzung nach dem Schlusswort bis zu
  zehn Minuten fuer einen Hintergrund-Task offen, stoppt ihn und weckt die
  Rolle mit seiner Meldung; `--output-format json` gab danach nur die zweite
  Antwort aus. Im Feld stand das Promise im ersten Ergebnis, der Bericht
  fuehrte die Stufe mit „1 Turns", und eine spaete Fehlerantwort haette die
  fertige Stufe ueber den API-Fallback ein zweites Mal bauen lassen. Jetzt
  (Entscheid des Owners, wie empfohlen): `--output-format stream-json
  --verbose`, der Rohstrom liegt als `.jsonl` neben dem Log und zieht beim
  Archivieren mit. `kosten.py normalisieren` macht daraus das eine Objekt —
  Kosten und `modelUsage` aus dem letzten Ergebnis (kumulativ, nie summiert),
  Turns, Dauer und `usage` summiert, Ablehnungen vereinigt, jedes Ergebnis in
  `team_ergebnisse`. Ein Promise in irgendeinem Ergebnis zaehlt; eine spaete
  Fehlerantwort nach einem Ergebnis mit Promise loest keinen Fallback aus.
  Das Turn-Profil des Berichts summiert und nennt die spaete Antwort, die
  Abdeckungszeilen kommen aus jedem Ergebnis. Die Praemisse aus `BL-41`
  („headless kommt keine Benachrichtigung") ist korrigiert: in den
  Laufzeit-Bausteinen beider Bibliotheken, zeilenneutral in den vier
  Briefings, in der Meldung des vierten Ausgangs, in der Regeldatei, im README
  und in der Doku. Tests: `test_bl337_mehrere_ergebnisse_einer_sitzung.py`,
  beide Bahnen; die Attrappe bildet CLI 2.1.296 nach.

- **Rollenaufrufe aus einer Claude-Code-Sitzung erbten deren
  `CLAUDE*`-Variablen** (`BL-362`, `Feld H`, beide Bahnen). Kennung,
  Nachrichtenkanal samt Token, Denkaufwand und Einstiegspunkt der
  interaktiven Sitzung gingen an jede headless Rolle. Jetzt nimmt der eine
  CLI-Aufruf ihr eine feste Liste von 17 Namen (Entscheid des Owners),
  nachgemessen an einer echten Sitzung (CLI 2.1.332) — nur fuer den Aufruf:
  bash in einer Subshell, pwsh gesichert und im `finally` zurueckgesetzt. Nicht
  pauschal `CLAUDE*`: `CLAUDE_CONFIG_DIR` und `CLAUDE_CODE_USE_BEDROCK`
  bleiben, der API-Schluessel des Fallbacks kommt unberuehrt an. `team-status`
  sagt in einer Zeile, wenn es in einer Claude-Code-Sitzung laeuft. Tests:
  `test_bl362_370_die_umgebung_des_cli_aufrufs.py`, beide Bahnen.

- **Die Auto-Memory des Architekten erreichte jeden headless Rollenlauf**
  (`BL-370`, `Feld I`, beide Bahnen). Die CLI laedt den Index ihrer
  Auto-Memory in jede Sitzung im Projektordner; ein Fund zitierte eine Notiz
  daraus als „Entscheid des Stakeholders", eine andere erlaubte, was der Plan
  den Rollen verbietet. Der CLI-Aufruf setzt jetzt
  `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`, und die Regeldatei sagt beim
  Beutezug-Dreisatz: **Notizen aus der Auto-Memory sind keine Quelle** — ein
  Fund nennt eine versionierte Stelle, eine Erlaubnis gilt nur, wenn sie im
  Prompt steht (mit NORM-Zeile). `--bare` ist kein Ersatz: Es schaltet auch
  die `CLAUDE.md` und die Abo-Anmeldung ab. Tests wie bei `BL-362`.

- **Die Windows-Vorflugprobe hielt git und Python fuer nicht lauffaehig**
  (Windows-Nachweis zu `BL-361`, 2026-12-04, pwsh). `pruefe-windows.ps1`
  las die Version mit `… 2>&1 | Select-Object -First 1` und fragte danach
  `$LASTEXITCODE` ab. Die Pipeline endete vorzeitig, und unter pwsh 7.7.0
  blieb der Wert leer: Die Probe meldete „git fehlt" und „Python fehlt",
  obwohl beide liefen, und die Messung des Python-Starts aus `BL-361` lief
  nie — beide gefahrenen Faelle von `test_bl361` waren rot. Jetzt sammelt die
  Kandidatenschleife die Ausgabe erst ganz ein und liest dann den Code, wie
  es der claude-Aufruf derselben Datei schon tat; ein Start ohne Code heisst
  „ohne Exit-Code" statt „Exit ". Tests in `test_bl122_native_exitcode.py`:
  ein Waechter am Text aller pwsh-Dateien, der auch ohne pwsh laeuft, und die
  Probe an einer Interpreter-Attrappe.

- **Die uebrigen Werkzeuge unter `team/tools/` kannten keine Hilfe** (`BL-329`,
  der Folgepunkt aus dem Entscheid des Owners). `beutebuch.py`,
  `kit_basis.py`, `kit_stand.py`, `protokolle.py`, `prozesse.py` und
  `schreibzone.py` antworteten auf `--hilfe`, `--help` und `-h` mit einem
  Fehler, `zitat_lint.py` bei `-h` und einem vertippten Verb mit einem
  Traceback, `kit_meldung.py` kannte `--hilfe` nicht, und `smoke_warten.py`
  kannte sie nur an erster Stelle — `start --hilfe` startete die Suite im
  Hintergrund. Jetzt drucken die drei
  Schalter an jeder Stelle den Dateikopf, Exit 0, und sonst nichts — hinter
  einem schreibenden Verb wird nichts geschrieben. Ein Bedienfehler endet mit
  einem Satz und dem Code, den der Kopf des Werkzeugs nennt (bei
  `beutebuch.py` und `smoke_warten.py` bleibt es 2: dort ist 1 belegt), nie
  mit einem Traceback. Der Test prueft die Gattung, jedes Werkzeug unter
  `team/tools/`: `test_bl329_hilfe_aller_werkzeuge.py`.

- **Die Meldungsvorlage nannte eine Feldspanne, die bei `Feld D` endete**
  (`BL-357`, Beifang der Triage zu `BL-356`). Vergeben sind Kuerzel bis
  `Feld I`; der Waechter aus `BL-224` liest das Werkzeug nicht. Modulkopf,
  Vorlage und Namensregel von `kit_meldung.py` und der Rueckkanal-Abschnitt
  in `TEAM.md` schreiben jetzt offen „unter Kuerzeln (`Feld A` …)" — dann
  veraltet nichts mit dem naechsten Feld. Test:
  `test_bl355_357_rueckkanal_fuer_fremde.py`.

- **Nach einer Handaufloesung rueckte die Basis der CLAUDE.md nie vor**
  (`BL-344`, `Feld B`, beide Bahnen — die Logik ist Python). Jedes weitere
  Update legte die alten Entscheidungen wieder als Konflikte vor, und weil
  bei einem Konflikt die ganze Datei stehen bleibt, trug es ab der ersten
  bewusst anderen Stelle keine Regel mehr selbst ein. Jetzt liegt neben
  jedem Vorschlag die gerenderte Kit-Fassung als
  `team/.kit-basis/CLAUDE.md.ausstehend`, mit der Pruefsumme der CLAUDE.md
  von damals. Das naechste Update macht sie zur Basis, wenn die Datei
  seither geaendert ist, keine Konfliktmarken traegt und der Abgleich mit
  `git merge-file --ours` sie unveraendert laesst (Entscheid des Owners,
  wie empfohlen); sonst bleibt alles wie bisher. Der Vorschlag nennt dazu
  den Weg von Hand, `kit_basis.py schreiben --claude …`, kopierfertig in
  der Schreibweise der Bahn. Tests: `test_bl344_367_basis_nach_dem_update.py`.

- **`backups/` im gitignore-Fragment griff in jeder Tiefe** (`BL-367`,
  `Feld I`). Ein Ordner `src/<projekt>/backups/` wurde still nie
  versioniert. Das Fragment traegt jetzt `/backups/`, und das Update
  erreicht auch Bestandsprojekte: `kit_basis.py gitignore` nimmt eine Zeile
  der alten Basis, die die Kit-Fassung nicht mehr traegt, aus dem Kit-Block
  des Projekts, wenn sie dort unveraendert steht, und meldet sie; eine
  gleichlautende eigene Zeile davor bleibt. Ein Waechter haelt die Gattung:
  Jede Ordnerzeile des Fragments, die in jeder Tiefe greift, braucht einen
  Grund. Tests: `test_bl344_367_basis_nach_dem_update.py`, `test_bl269`
  zieht den Schluessel mit.

- **Ralph baute auf einem Plan, der nicht im Git lag** (`BL-333`, `Feld G`,
  beide Bahnen). Acht Stufen auf einem ungetrackten Plan, ohne Warnung vor
  fremden Aenderungen im Baum, und ein `git stash` nahm fremde Arbeit mit.
  Ralph haelt jetzt vor dem ersten Aufruf mit Exit 2 an, wenn der Plan nicht
  committet ist, warnt einmal vor einem schmutzigen Baum und meldet einen
  Stash, den ein Aufruf hinterlaesst; Regel 4 seines Prompts verbietet
  `git stash`.

- **`team-status.cmd` buchte auf der pwsh-Bahn stumm** (`BL-349`,
  `Feld H`). `--architekt-abschluss`, `--akteur-abschluss` und
  `--rollen-abschluss` zeigten weder die Zeile mit der gebuchten Achse
  (`BL-143`) noch den Hinweis aus `BL-252`, und ein Werkzeug, das auf stdout
  schrieb und rot endete, endete dort mit Exit 0: `exit (Funktion)` nahm die
  Ausgabe von `kosten.py` als Rueckgabewert. Die Buchungswege geben die
  Ausgabe jetzt ueber `[Console]::Out` aus und liefern nur den Exit-Code;
  scheitert beim Rollen-Abschluss die zweite Haelfte, endet der Wrapper rot.

- **`team-status.cmd --hilfe` druckte drei Fehler vor dem Hilfetext**
  (`BL-350`, `Feld H`). Ein zitiertes Endezeichen beendete den
  Kommentarblock von `Status-Hilfe` mitten im Satz; die Datei parste
  trotzdem. Der Waechter aus `BL-229` prueft jetzt auch am Tokenstrom des
  Parsers, dass hinter dem Ende eines Blockkommentars auf derselben Zeile
  nichts mehr steht.

- **Schritt 2 beider Selbsttests las einen roten Installer-Selbsttest als
  "nicht gefahren"** (`BL-348`, Kit). Unterschieden werden jetzt die drei
  Zeilen des Installers: gruen; "gefahren, aber rot" mit den `FAILED`-Zeilen
  aus dem Log; uebersprungen (der `BL-127`-Fall). `kit-test.sh` haelt bei
  einem roten Schritt 2 nicht mehr an, sondern faehrt die uebrigen Schritte
  wie `kit-test.ps1` und endet am Schluss rot.

- **`test_bl326` hing unter Windows auf der bash-Bahn** (`BL-347`, Kit). Nach
  `taskkill /F /T` wartete der Testharnisch auf das Ende der Pipes, die ein
  MSYS-Enkel der Attrappe offenhielt (`taskkill /T` erreicht ihn nicht);
  `kit-test.ps1` endete mit fuenf roten Zeilen aus einem Harnischfehler. Er
  wartet jetzt auf das Ende des Prozesses und schliesst die Pipes selbst.
  Damit ist `kit-test.ps1` auf Windows wieder ein Signal.

- **`sitzung-messen` rechnete Sonnet 5.5 bis zu 34 % zu teuer, und die
  Selbsteichung hielt die Tabelle fuer geeicht** (`BL-339`, `Feld G`). Der
  Cache-Read-Satz von Sonnet 5.5 ist 0,05, nicht 0,1. Die Eichung war
  dreifach blind und ist gehaertet: Sie nimmt die Laufzeit der
  Cache-Erstellung aus `usage.cache_creation` des Logs statt aus einem
  Intervall, das einen falschen Faktor verschluckte; sie urteilt auch je
  Modell, am Betrag, den das Log je Modell traegt; und sie nennt die Laeufe,
  die sie wegen eines Modells ohne Preis nicht nachrechnen kann, statt sie
  still auszulassen.

- **`claude-haiku-5-5` fehlte in der Preistabelle** (`BL-371`, `Feld I`).
  Der Anteil eines Hilfslesers fehlte still im Ledger. Eingetragen mit den
  Saetzen der Preisseite, samt der Preisstufe: Ueber 100.000 Token Prompt —
  Cache-Lesen und -Schreiben eingeschlossen — kostet eine Anfrage das
  Fuenffache. `sitzung-messen` entscheidet die Stufe je Antwort.

- **`<synthetic>`-Saetze ohne Token machten `sitzung-messen` ungeeicht**
  (`BL-334`, `Feld G`). Die CLI schreibt sie fuer Meldungen, die sie ohne
  API-Aufruf selbst erzeugt; sie zaehlten als Antwort und als unbekanntes
  Modell (Exit 2), und nach einer Buchung als Phantom-Zuwachs. Saetze ohne
  Token zaehlen nicht mehr; ein Modell ohne Preis ist nur mit Token
  unbekannt.

- **`sitzungen-pruefen` hielt die juengste Sitzung aus jedem Terminal fuer
  "diese Sitzung"** (`BL-332`, `Feld G`). Im Feld lief so ein Commit-Riegel
  durch, obwohl die Planungssitzung nicht gebucht war. "Laeuft noch" gilt
  jetzt der Sitzung, deren Kennung die CLI in `CLAUDE_CODE_SESSION_ID`
  setzt; ohne die Variable die alte Regel nur bei `CLAUDECODE=1`.

- **Ein altes Steuerzeichen hielt jeden weiteren Lauf an** (`BL-365`,
  `Feld H`, beide Bahnen). `steuerzeichen.py pruefen --seit` las jede
  beruehrte Datei ganz: Ein CR, das schon vor dem Lauf im CHANGELOG stand,
  stoppte drei Frank-Laeufe nacheinander mit Exit 45, jeder sauber, und die
  Zeilennummer wanderte mit jedem neuen Eintrag. Jetzt gleicht das Werkzeug
  die Funde am Startstand und an HEAD ueber den Zeileninhalt ab: Was schon
  dastand, ist ein Hinweis, nur neue Bytes stoppen. Ohne `--seit` bleibt
  alles, wie es war.

- **Der Hinweis aus `BL-289` traf jeden regelkonformen Fund des Loop-Sweeps**
  (`BL-373`, `Feld I`). Wer seinen Reproducer-Befehl als Erwartung nennt - so
  verlangt es die Regeldatei, wenn der Finder nicht ausfuehren darf -, bekam
  "Ist er ausgefuehrt?". Steht "Erwartung", "erwartet", "soll rot" oder
  "nicht ausgefuehrt" in der Zeile des Befehls oder in der folgenden,
  entfaellt der Hinweis. Das Feld `Erwartung` der Fundvorlage zaehlt dabei
  nicht mit; der Feldfall aus `BL-289` bleibt gemeldet.

- **`schreibzone.py` hielt das Beutebuch-Archiv fuer eine fremde Datei**
  (`BL-366`, `Feld H`). Nach `beutebuch.py archiviere` riet der
  Statusbericht, das Archiv als Projektbestand einzutragen. Der Name steht
  jetzt bei den Team-Artefakten, und ein Test haelt ihn gegen den Namen in
  `beutebuch.py`.

- **`smoke_warten.py warten` meldete ein fremdes Gruen, und `start` stellte
  eine zweite Suite neben eine laufende** (`BL-359`, `BL-346`, `Feld H` und
  `Feld B`, beide Bahnen). Ohne Kennung nahm `warten` den Lauf mit dem
  groessten Namen: Ein fremdes `smoke-*.log` hielt es fuer immer bei 75, und
  im Feld committete Frank auf das Gruen aus Ralphs letzter Stufe, vor seiner
  Aenderung. Jetzt zaehlt nur das eigene Namensformat, und in einer Sitzung
  der Agenten-CLI nur deren Laeufe (`CLAUDE_CODE_SESSION_ID`, festgehalten in
  `smoke-<id>.lauf` neben dem Log); keiner da: Exit 2, "zuerst start".
  `start` lehnt ab, solange eine Suite des Projekts laeuft (Exit 2 mit
  Kennung und Startzeit). Der Nachsatz der Rollen nennt `warten <kennung>`
  und sagt, dass `start` die Kennung als erste Zeile druckt.

- **`smoke_warten.py` meldete unter Windows ROT, ohne dass ein Test lief**
  (`BL-345`, `Feld B`). `cmd.exe` las den Schraegstrich in
  `.venv/Scripts/python.exe` als Schalter. Das erste Wort wird unter Windows
  mit Rueckstrichen geschrieben, wenn es ungequotet ist und einen
  Schraegstrich traegt; alles andere bleibt, wie es war.

- **Die Umgebungsprobe sah `-n` in den addopts nicht** (`BL-363`, `Feld H`,
  beide Bahnen). Steht pytest-xdist nur in der Projektkonfiguration oder in
  `PYTEST_ADDOPTS` und fehlt im Interpreter, nennt `smoke_warten.py umgebung`
  jetzt die Umgebung statt eines roten Baums (`BL-320`). Gelesen wird genau
  die eine Datei, die pytest naehme, in pytests Reihenfolge; ein
  `-o addopts=` im Befehl hebt sie auf. Eine Datei, die das Python nicht
  lesen kann, wird als Hinweis gemeldet, nicht still uebergangen.

- **Ein abgebrochener Rollenaufruf hinterliess kein Kostenlog, und der
  Wiederanlauf uebernahm seine halbe Arbeit ungeprueft** (`BL-326`, `Feld F`,
  beide Bahnen). Wer eine Vollautomatik mitten in einer Stufe beendet, hatte
  danach kein Log des laufenden Aufrufs (pwsh schrieb es erst am Ende, bash
  legte es leer an) — im Feld fehlten 0,3661 USD, kein Pruefer zeigte es —,
  und dieselbe Startzeile liess die naechste Rolle die liegengebliebenen
  Aenderungen still mitcommitten. Der CLI-Aufruf steht jetzt je Bahn an einer
  Stelle und schreibt vorher einen Stub (`team_versuch: "abgebrochen"`,
  Rolle, Start, Sitzungskennung, die als `--session-id` an die CLI geht); erst
  sein Ende ersetzt ihn. `kosten.py` nennt einen stehengebliebenen Stub als
  Kosten unbekannt, nie 0, mit Kennung und `sitzung-messen` als Messweg. Vor
  der ersten Rolle haelt der Lauf bei Stub und schmutzigem Arbeitsbaum mit
  Exit 42 an und nennt Rolle, Sitzung und Pfade — einmal je Abbruch; bei
  sauberem Baum geht er mit einem Hinweis weiter.

- **Ein Backslash-Escape, das auf dem Weg in die Datei zum Steuerzeichen
  wurde, bestand jede Probe** (`BL-327`, `Feld F`, beide Bahnen). Aus `\b` in
  einem regulaeren Ausdruck wurde ueber Heredoc oder nicht rohen String das
  Byte 0x08 — die Zusicherung konnte nie mehr rot werden —, und ein BEL in
  Franks letztem Docs-Commit liess die Vollautomatik "beendet" auf einem roten
  HEAD melden (`BL-341`). Neu ist `team/tools/steuerzeichen.py pruefen`: Bytes
  unter 0x20 ausser Tab und LF und jedes CR ohne folgendes LF, gemeldet mit
  Datei:Zeile, Byte und wahrscheinlichem Escape; Binaerdateien bleiben aussen
  vor, eine Fixture mit Absicht bekommt `steuerzeichen-erlaubt` in
  `.gitattributes`. Frank und Ralph pruefen damit ihre Commits; ein Fund
  haelt den Lauf mit dem eigenen Ausgang 45 an — ohne Rollback und ohne
  Fehlversuch, die Arbeit bleibt quittiert. Beide Briefings verlangen,
  Backslash-Code mit dem Werkzeug zum Bearbeiten von Dateien zu schreiben und
  vor dem Commit zu pruefen. Ein Kit-Test haelt die eigenen versionierten
  Dateien sauber; er fand zwei 0x08 im Archiv (Eintrag `BL-234`), die jetzt
  wieder `\b` heissen. Nicht erkennbar bleibt ein `\t` oder `\n`, das zum
  erlaubten Zeichen wurde.

- **Im Rollenlauf war die Kit-Suite rot und ausserhalb gruen** (`BL-328`,
  `Feld G`, beide Bahnen). `team.config.*` exportiert Projektwerte wie
  `TEAM_DOMAENEN` und `TEAM_PLAN_ORDNER` fuer die Werkzeuge, die Bibliothek
  Laufzustand wie `TEAM_LOCK_HELD`; die Rolle erbt sie, und `./team-test.sh`
  reicht sie an pytest durch. Im Feld meldete Ralph 42 Faelle als
  vorbestehend rot, eine frische Installation mit gesourcter Konfiguration
  hat 39. Der Testharnisch loescht jetzt beim Laden jedes `TEAM_*` ausser
  `TEAM_PYTHON` und setzt danach seine eigenen Werte — das gilt fuer
  `team-test.*` beider Bahnen und fuer den direkten Aufruf von pytest. Die
  Exporte der Konfigurationen bleiben.

- **Das Architekten-Briefing widersprach sich, wenn der Interpreter `python3`
  heisst** (`BL-331`, `Feld G`, beide Bahnen). Gerendert stand dort „Python
  heisst `python3`, nicht `python3`." — die Installer setzen den Interpreter
  ohne Bedingung ein. Der Satz heisst jetzt „Python heisst hier `{{PYTHON}}`.".
  Vier weitere Stellen in Architekten-Briefing, `TEAM.md` und `beutebuch.md`
  nannten `python3` woertlich (unter Windows der Store-Alias) und tragen jetzt
  den Interpreter der Installation; das Briefing nennt Ralph mit der Endung der
  Bahn statt immer `ralph.sh`.

- **Der Abschlussbericht der Vollautomatik zitierte sich selbst** (`BL-338`,
  `Feld G`, beide Bahnen). Unter „letzte 3 Zeilen" standen Zeilen des
  Berichts und zuletzt seine eigene Ueberschrift, darueber „Pipeline: läuft
  gerade" — gemeint war der Lauf, der den Bericht schreibt. Haelt der
  Aufrufer die Sperre, heisst die Zeile jetzt „dieser Lauf (Sperre gehalten
  vom Aufrufer)", auch im Status-Menue der Halbautomatik; ist das juengste
  Lauf-Log das eigene, entfaellt der Abschnitt. Von Hand aufgerufen zeigt
  `team-status` beides wie bisher. Die Fixphase ist mit behoben.

- **`beutebuch.py` las den Planordner nicht** (`BL-342`, Kit, beide Bahnen).
  Buch und Archiv lagen fest unter `plans/`; mit einem anderen
  `TEAM_PLAN_ORDNER` fand das Werkzeug still keinen Fund, Frank meldete
  „nichts zu tun" und der Sweep „keine neuen Funde". Es liest den Ordner jetzt
  wie `kosten.py` (Rueckfall `plans`), und ein fehlendes Beutebuch meldet jedes
  Kommando auf stderr — Ausgabe und Exit bleiben die eines leeren Buchs, damit
  keine Rolle daran bricht.

- **Ein Kit-Test flackerte, weil die mtime eines Logs vor dem Plan-Commit
  liegen kann** (`BL-343`, Kit). `test_bl220` committete den Plan und schrieb
  das Log gleich danach; die grobe Kernel-Uhr kann dessen mtime in die
  Sekunde vor dem Commit stempeln, und `kosten.py` hielt es dann fuer aelter
  als die Kaskade. Fixtures setzen die mtime jetzt ausdruecklich hinter den
  Plan-Commit (`log_nach_dem_plan_commit` im Testharnisch), auch das
  Geschwister in `test_bl321`. Die strenge Pruefung in `kosten.py` bleibt.

- **Die Commit-Zeile nach Update und Einrichtung nahm mit `add -A` fremde
  Arbeit mit** (`BL-318`, `Feld F`, beide Bahnen). Im Feld landete so eine
  halbe Produktaenderung im Commit „chore: T.E.A.M. aktualisiert". Beide
  Installer halten den Arbeitsbaum jetzt fest, bevor sie schreiben
  (`kit_stand.py vorher`), und drucken am Ende Commit-Zeilen ueber genau die
  Pfade, die sie geaendert haben (`commit-vorschlag`, Pfadliste im
  Git-Verzeichnis). Was vorher schon geaendert dalag, bleibt draussen und wird
  genannt — auch, wenn es schon gestaged war.

- **Das Red Team gab bei abgelehnten Lesebefehlen auf und meldete die Stelle
  als geprueft** (`BL-319`, `Feld F`, beide Bahnen). Was das Kit jetzt selbst
  tut: Jede Shell-Freigabe gilt auch fuer das PowerShell-Werkzeug der CLI (im
  Feld lief der woertlich gestartete Smoke-Test dort in keinem Sweep), der
  Sweep nennt abgelehnte Lesebefehle, und der Abschlussbericht stellt sie neben
  die Abdeckungszeilen und hebt „nicht" und „teilweise geprueft" hervor. Was
  im Prompt steht: die freigegebenen Lese-Formen, kein `cd`/`Set-Location`,
  der Smoke-Test in genau der freigegebenen Form, und eine vierte
  Abdeckungsform „teilweise geprueft — ungelesen: …".

- **Eine abgelaufene Abo-Anmeldung schickte den Rest des Laufs ueber die API**
  (`BL-316`, `Feld B`, beide Bahnen). Jeder Abo-Fehler hiess „Timeout/Limit/
  429?" und bekam den API-Fallback. Eine abgelaufene Anmeldung geht aber nicht
  vorueber — im Feld liefen danach die naechsten Stufen ganz ueber die API
  (rund 12,5 USD). Sie haelt den Lauf jetzt an (Exit 42, mit oder ohne
  Schluessel) und sagt, dass neu angemeldet werden muss. Eine Ablehnung durch
  die Schutzregeln des Modells (`safeguards flagged … [cyber]`, Nachtrag) behaelt
  den Fallback, wird aber benannt; jeder andere Fehler nennt seinen Grund aus
  `result`. Der Abschlussbericht zaehlt die API-Fallbacks eines Laufs mit Grund
  und Betrag (`kosten.py fallbacks`), und `TEAM.md` nennt das Programm, auf das
  die Fehlermeldung selbst verweist.

- **Mit Red-Team-Fokus lief ein Fix unter `TEAM_WEITERER_CODE` ohne Suite**
  (`BL-324`, `Feld B`, beide Bahnen). Franks Auftrag knuepfte den Smoke-Test
  in der Fokus-Fassung an *„Betrifft der Fix <Produktivcode>"* — und die
  Vollautomatik setzt den Fokus fuer den ganzen Lauf, also im Normalfall jeder
  Fixphase. Im Feld haette die volle Suite einen Fehlalarm als Doppelfund
  gezeigt. Beide Fassungen nennen jetzt dieselben Orte.

- **Ein fehlendes pytest-xdist galt der Selbstpruefung als roter Baum**
  (`BL-320`, `Feld B`, beide Bahnen). Traegt der Smoke-Test `-n`/`--dist` und
  fehlt xdist im Interpreter, bricht pytest am Parser ab; die Selbstpruefung
  meldete „ROT, kein Flackern" und schickte den Menschen in den Produktivcode.
  Das Feld hatte die Pruefung dreimal lokal nachgetragen, jedes Update hat sie
  entfernt. Jetzt prueft `smoke_warten.py umgebung` im Interpreter des
  Befehls (`pytest -n 0 --version` endet auch ohne xdist mit 0 — gemessen),
  die Selbstpruefung nennt die Umgebung statt eines roten Baums, und die volle
  Suite am Phasenende nennt dieselbe Ursache.

- **Die Selbstpruefung gab an einem verwaisten Testlauf auf, statt auf ihn zu
  warten** (`BL-315`, `Feld B`, beide Bahnen). Ralph schob die Warteschleife
  selbst in den Hintergrund, die Sitzung endete, und die Selbstpruefung sah
  den noch laufenden Test und meldete UNBEKANNT — quittiert hat ein Mensch.
  Sie wartet jetzt bis zur Frist auf sein Ende und misst danach selbst
  (`TEAM_SELBSTPRUEFUNG_WARTEN`, Default `TEAM_SMOKE_TEST_TIMEOUT`). Sie
  erkennt dabei auch den schnellen Stufen-Befehl (`BL-232`), der bisher
  unsichtbar blieb. Der Baustein nennt `run_in_background` beim Namen.

- **Der Update-Selbsttest war in Bestandsprojekten mit eigenen Preisen rot,
  ohne dass etwas kaputt war** (`BL-323`, `Feld B`, beide Bahnen). Seit
  `BL-238` liest `kosten.py` `TEAM_PREISE` aus der Projektkonfiguration, wenn
  die Umgebung den Wert nicht kennt — und 15 Preis-Tests lasen so die Preise
  des Projekts statt der Kit-Tabelle. Der Testharnisch setzt den Wert jetzt
  leer, dann gilt die Kit-Tabelle. Dazu: `test_bl314` liest den Installer nur
  noch, wo es ihn gibt, und das gealterte Bestandsprojekt des Selbsttests
  (`BL-307`) fuehrt projektlokale Preise — im Feld waren es 16 rote Faelle,
  in dieser Konfiguration jetzt null.

- **`smoke_warten.py warten` direkt nach `start` fand den Lauf nicht**
  (`BL-322`, `Feld B`, beide Bahnen). Die Logdatei legte erst das
  abgekoppelte Kind an; unter Windows mit dem Interpreter eines venv kam
  `warten` regelmaessig zuerst und riet „zuerst `start`" — ein zweites `start`
  haette zwei Suiten nebeneinander gestellt (`BL-207`). `start` legt die
  Datei jetzt selbst an, bevor es das Kind startet.

- **Der Kostenabschluss erkannte die Plan-Benennung der Vorlage nicht**
  (`BL-321`, `Feld B`). `kaskade_aus_plan` suchte nur `ralph-kaskade-`; bei
  `team-kaskade-N-…` verlangte der Abschluss `--kaskade` von Hand, und die
  Gegenprobe aus `BL-220` (Stufen- statt Kaskadennummer) war still aus. Der
  Regex entsteht jetzt aus `PLAN_PRAEFIXE`.

- **`--addieren` ersetzte die Notiz der Ledger-Zeile** (`BL-317`, `Feld F`).
  Die Summenzeile trug nur die Notiz der letzten Buchung — im Feld hatten
  elf Zeilen die Beschreibung aller frueheren Sitzungen verloren, vier den
  Vorspann doppelt („Rollen: Rollen: …"). Die alte Notiz bleibt jetzt stehen,
  die neue wird angehaengt (nicht gekuerzt); ein Vorspann, den die Notiz schon
  mitbringt, wird nicht verdoppelt. `--ersetzen` ersetzt weiterhin.

- **Der Waechter behauptete die Zuordnung blanker Backlognummern** (`BL-314`,
  `Feld B`/`Feld F`, beide Bahnen). *„Diese blanken Nummern meinen den
  KIT-Backlog … Kit- davorsetzen"* traf bei drei von vier Feldfaellen nicht zu
  — einmal war die geruegte Zeile die, die die Regel vorbildlich anwendet. Der
  Waechter uebergeht jetzt Saetze, die daneben schon eine `Kit-`Nummer
  schreiben, und belegt den Rest mit dem Gegenstand aus beiden Backlogs, statt
  eine Anweisung zu geben. `HM-`Nummern schlaegt er im Beutebuch nach.

- **Ein Lauf mit rotem Gate meldete dem Desktop „Kaskade durch"** (`BL-313`,
  Kit, bash-Bahn). Die Benachrichtigung stand vor der Gate-Pruefung aus
  `BL-256` — derselbe Lauf endete zwei Bloecke weiter mit Exit 44. Sie wird
  jetzt erst abgesetzt, wenn der Ausgang feststeht, und nennt ihn: bei rotem
  Gate `GATE ROT` samt Zeitpunkt, sonst wie bisher `Kaskade durch`.

- **Die Testsuite meldete jede Stub-Kaskade an den Desktop** (`BL-312`,
  `Feld F`, bash-Bahn). Der Abschlussblock von `vollautomatik.sh` rief
  `notify-send` ungefiltert, und die Kaskadentests starten den Entrypoint mit
  der echten Umgebung des Wirts — gemessen 20 Benachrichtigungen je
  Suitenlauf, und `kit-test.sh` faehrt die Suite fuenfmal. Betroffen war
  jedes Feldprojekt auf einem Linux-Desktop, das `./team-test.sh` aufruft.
  `TEAM_BENACHRICHTIGUNG` riegelt sie ab (Default `1` — ein echter Lauf
  meldet weiter); der Testharnisch setzt `0`. Die pwsh-Bahn kennt keine
  Benachrichtigung.

- **Der Update-Selbsttest war in Bestandsprojekten rot, ohne dass etwas
  kaputt war** (`BL-307`, `Feld F`, beide Bahnen). `kosten.py` nahm den
  Kaskadenbeginn fuer die Fensterriegel aus dem Arbeitsverzeichnis statt aus
  dem Projekt des Ledgers, und 18 Tests suchten neue Regeln in CLAUDE.md und
  Konfiguration des Projekts — Dateien, die das Update bewusst nicht anfasst.
  Ob eine Regel dasteht, prueft jetzt die Vorlage im Kit.

- **Der pwsh-Installer meldete in einer einbahnigen Ablage "mitinstallierte"
  .sh-Entrypoints** (`BL-308`, `Feld F`). Jetzt wie `install.sh`: "keine .sh
  zu pruefen (Bash-Bahn abgewaehlt)".

- **Zwei Testlaeufe nebeneinander sahen gegenseitig ihren Smoke-Test**
  (`BL-310`, Kit). Die Fixtures tragen die Prozess-ID im Namen; ein
  paralleler Selbsttest oder ein zweites Update auf derselben Maschine
  macht keinen Fall mehr rot.

- **Das Update schrieb sein Selbsttest-Log unter festem Namen** (`BL-309`,
  Kit, beide Bahnen). Je Lauf eine eigene Datei, wie seit `BL-306` bei der
  Erstinstallation.

- **Zwei gleichzeitige Installationen teilten sich das Selbsttest-Log**
  (`BL-306`, Kit, beide Bahnen). Jetzt je Lauf eine eigene Datei; unter
  Windows brach die zweite Installation sonst ab, und ihr Selbsttest galt als
  nicht gefahren.

- **`sitzung-messen` zaehlte die Subagenten einer Sitzung nie mit**
  (`BL-305`, Kit). Ihr Verbrauch steht in eigenen Transkripten neben dem der
  Sitzung; am Kit-Repo selbst gemessen fehlten so 17 % einer Sitzung.

- **Der Rollback warf fremde Commits und fremde Arbeit weg** (`BL-236`,
  `BL-271`, `BL-206`, alle `Feld B`, beide Bahnen). Ein Fix-Lauf setzte HEAD
  auf seinen Startcommit zurueck und nahm einen Doku-Commit mit, den eine
  zweite Sitzung waehrenddessen gemacht hatte; eine beim Start schon
  geaenderte Datei ging auf den Start-COMMIT zurueck, und die uncommittete
  fremde Arbeit war weg. Jetzt haelt der Rollback an, sobald ein Commit seit
  dem Start nicht die Kennung des Laufs traegt (bei Frank die Fundnummer), und
  ein beim Start schmutziger Pfad geht auf seinen Stand VOR der Rolle zurueck
  (der Schnappschuss legt die Blobs dafuer ab).

- **Drei von vier Commit-Stellen stagten blanko** (`BL-274`, `Feld B`, beide
  Bahnen). Axel, Franks Eskalation und Ralphs Auffangpfad stagen jetzt
  namentlich, was der Lauf angefasst hat; die Auftraege von Ralph und Frank
  sagen es ebenso.

- **`--update` meldet Laufzeitdateien im Git-Index** (`BL-233`, `Feld B`,
  beide Bahnen). Fuer eine getrackte Datei greift die `.gitignore` nicht;
  das Update nennt sie und den Befehl zum Austragen.

- **Die Vollautomatik hing endlos an einem ueberlebenden GUI-Enkel**
  (`BL-248`, `Feld B`, pwsh-Bahn). `Rolle-Starten` wartete ueber eine
  Pipeline auf EOF, und ein `electron.exe` mit Fehlerdialog hielt die Leitung
  neun Stunden offen. Jetzt wird auf das Kind gewartet; haelt ein Nachfahre
  die Leitung, meldet der Lauf das und geht weiter.

- **Alle `.cmd`-Wrapper malten UTF-8 in eine cp850-Konsole** (`BL-276`,
  `Feld B`). Die Wrapper stellen die Codepage fuer den Lauf auf 65001 und
  danach auf den alten Wert zurueck.

- **`--rollen-abschluss` bucht ganz oder gar nicht** (`BL-239`, `BL-244`,
  gemeldet aus `Feld B`, beide Bahnen). Hielt der Altersriegel die eine
  Haelfte an, war die andere schon gebucht und archiviert, waehrend die
  Meldung „NICHTS gebucht" sagte; der korrigierende Zweitaufruf mit
  `--ersetzen` ersetzte dann 6,75 USD durch 0.0000. Der Wrapper prueft jetzt
  beide Haelften mit `--nur-pruefen`, bevor er bucht, jede Meldung nennt ihre
  Haelfte, und `--ersetzen` ohne Logs laesst die Zeile unveraendert.

- **Notizen muessen durch keine Shell mehr** (`BL-245`, `BL-249`, gemeldet
  aus `Feld B`, beide Bahnen). Ein Anfuehrungszeichen im Notiztext zerlegte den
  Aufruf in Schalter, und eine lange Notiz scheiterte an der 8191-Zeichen-
  Grenze von cmd.exe — wobei `--addieren` den ganzen, wachsenden Text braucht.
  `--notiz-datei <pfad>` (und `--bau-notiz-datei`) loest beides; ein
  unbekanntes Wort nennt jetzt diesen Weg.

- **`sitzung-messen` ueber den dokumentierten Direktaufruf war ungeeicht**
  (`BL-238`, gemeldet aus `Feld B`). `TEAM_PREISE` exportierte nur die
  Shell-Konfiguration; `kosten.py` liest den Wert jetzt aus `team.config.*`,
  wenn die Umgebung ihn nicht kennt.

- **`test_bl135` faerbte die Team-Suite wegen verworfener Ausgabe rot**
  (`BL-246`, gemeldet aus `Feld B`). `*> $null` und `2>&1 | Out-Null` zaehlen
  nicht mehr als Auffangen.

- **Relative Schreibregeln griffen nach einem `cd` nicht mehr — und der Sweep
  meldete trotzdem „keine neuen Funde"** (`BL-292`, gemeldet aus `Feld F`,
  beide Bahnen). Die CLI löst `Edit(plans/**)` gegen das aktuelle
  Verzeichnis der Shell auf; nach einem erlaubten `cd` lehnte sie jeden
  Schreibversuch ab, und vier Funde standen nur im `result`. Jede Schreibregel
  steht jetzt zusätzlich absolut da (`//c/<pfad>/plans/**`, unter Git Bash
  über `pwd -W`); ein Leerzeichen im Projektpfad bekommt eine Warnung. Das neue
  Verb `kosten.py verweigert` liest `permission_denials`: Ein abgelehnter
  Schreibversuch IM erlaubten Bereich macht den Sweep nicht sauber — Exit 1,
  der Zeiger bleibt stehen. Axel nennt im selben Fall die abgelehnten Pfade,
  und der Sweep-Prompt sagt, dass Funde dann vollständig in die
  Abschlussantwort gehören.

- **Axel meldete eine Ermittlung, die es nicht gab** (`BL-303`, Kit-intern,
  beim Bau von `BL-292` gefunden, beide Bahnen). Ohne Guard-Übergriff ließ das
  Urteil jede Runde zählen, auch eine ohne Akte: „Ermittlungsakte AX-1
  erstellt", Exit 0, der Fall blieb bei Axel, und die Vollautomatik hätte ihn
  erneut gerufen — bezahlt, mit dem stärksten Modell. Exit 0 verlangt jetzt
  Akte und Statuswechsel. Dazu starb `axel.sh` ohne Akten-Ordner wortlos an
  `pipefail`. Den Erfolgsweg fährt jetzt auch ein Test.

- **Eine Stufennummer ohne Plan-Block war ein bezahlter No-Op, und danach riet
  die Selbstprüfung zum falschen Befehl** (`BL-301`, gemeldet aus `Feld E`,
  beide Bahnen). Ralph prüft vor dem Aufruf, ob der Plan einen Block
  `## Stufe N` hat, und bricht sonst mit der Spanne des Plans ab — kein
  Aufruf, keine Kosten. Hat eine Sitzung nichts hinterlassen, endet Ralph mit
  Exit 1 statt im vierten Ausgang und zeigt den Anfang des `result`-Feldes;
  der Rat `echo N+1 > .ralph-state` hätte eine nie gebaute Stufe quittiert.

- **Der Smoke-Test, den Stufe 1 einträgt, fehlte den Stufen 2…N** (`BL-283`,
  gemeldet aus `Feld F`, beide Bahnen). Ralph lädt die Bibliothek einmal und
  fährt dann alle Stufen; in der ersten Kaskade eines Projekts bauten die
  übrigen Stufen deshalb ohne Sicherheitsnetz. Der Wert wird jetzt je Stufe
  nachgelesen, sobald einer eingetragen ist, und Ralphs Briefing sagt dann
  nicht mehr „noch KEIN Smoke-Test".

- **`sitzung-messen` hielt eine interaktive Ein-Prompt-Sitzung für einen
  Rollen-Lauf — und `--projekt` nahm den jüngsten Rollen-Lauf statt der
  Sitzung** (`BL-272` aus `Feld B`, `BL-291` aus `Feld F`). Das Merkmal ist
  jetzt die Herkunft: der Briefing-Kopf des Kits, sonst `entrypoint:
  sdk-cli`; die Zahl der Prompts entscheidet nicht mehr. Wo ein Transkript
  nichts verrät, wird gefragt statt verboten. `--projekt` überspringt jüngere
  Rollen-Läufe mit Meldung, `--alle` zählt sie nicht doppelt.

- **P2 der Ledger-Prüfung zählte jede Zeile der Kaskade als „gebucht"**
  (`BL-295`, gemeldet aus `Feld E`). Eine Architekten- oder Akteur-Zeile
  verdeckte so eine fehlende Rollen-Buchung. Gezählt werden jetzt nur Zeilen
  aus Rohlogs, wie in P1b.

- **Die Preistabelle kannte die 5.5er-Generation nicht, und der
  Cache-Read-Satz galt als modellübergreifend** (`BL-302`, Kit-intern, beim
  Bauen von `BL-264` gefunden). `claude-opus-5-5` lief als `claude-opus-5`:
  Input 5,00 statt 4,00 USD je Mio, Cache-Reads 0,50 statt 0,20. Claude Opus
  5.5 liest zum 0,05-Fachen, Fable 5.1 und Mythos 5.1 zum 0,025-Fachen. Weil
  Cache-Reads in langen interaktiven Sitzungen die größte Menge sind, maß
  `sitzung-messen` eine Architekten-Sitzung auf Opus 5.5 rund doppelt so
  teuer — und keine Eichung konnte es sehen, denn interaktive Sitzungen haben
  kein abgerechnetes Log. Bereits gebuchte Zeilen bucht das Kit nicht von
  sich aus um.

- **Der Bericht über ein rotes Gate stürzte auf der pwsh-Bahn genau dann ab,
  wenn er gebraucht wurde** (`BL-275`, gemeldet aus `Feld B`, dreimal
  eingetreten). `TEAM_GATE_DATEI` fehlte in der Exportliste von `lib.psm1` —
  dieselbe Bauform wie `BL-182`. Behoben, und der Wunsch der Meldung ist
  mitgebaut: Ein Wächter hält jede `$TEAM_*`-Variable, die eine Datei liest,
  die das Modul importiert, gegen die Exportliste.

- **Zwei Laufzeitartefakte fehlten in der Guard-Liste** (`BL-269`, gemeldet
  aus `Feld B`). Franks Rollback räumte die Gate-Datei weg — danach meldete
  sich der Lauf als fertig, während das Gate aus war —, und die erste
  `.ralph-uebersprungen` blockierte den zweiten planmäßigen Übersprung an
  Ralphs eigenem Sauberkeits-Riegel. `TEAM_GUARD_LAUFZEIT` kennt jetzt alle
  Laufzeitartefakte (die Gate-Datei unter ihrem konfigurierten Namen), der
  Riegel zählt sie nicht mehr als liegengelassene Arbeit, und ein Wächter
  hält Code, gitignore-Fragment und Guard-Muster beider Bahnen gegeneinander.

- **bash-Bahn: Der Grundauftrag des Red Teams aus `team.config.sh` kam nie
  an** (`BL-285`, gemeldet aus `Feld F`). `harry.sh` und `marv.sh` lasen
  `TEAM_REDTEAM_AUFTRAG_*` vor dem Laden der Konfiguration. Nachgewiesen am
  Lauf beider Bahnen mit einer Attrappe der CLI. **Beifang:** Die pwsh-Bahn
  las `TEAM_CLAUDE_BIN` nur aus der Konfiguration, nicht aus der Umgebung —
  beim Bauen des Tests startete deshalb dreimal die echte CLI (rund 0,31 USD
  Abo-Gegenwert). Behoben.

- **Eine Änderung nur in der Rohmaterial-Zone meldete „zurückgerollt wurde
  nur der Grenzübertritt" — zurückgerollt wurde nichts** (`BL-287`, gemeldet
  aus `Feld F`). Der Guard merkt sich jetzt, was er gefunden hat, und das
  Urteil sagt bei einer Änderung nur in der Zone, dass nichts zurückgerollt
  wurde und für den Stakeholder nichts zu tun ist; die Runde zählt.

- **Der Team-Test zu fremden Backlog-Nummern wurde nach jedem Archivieren des
  Beutebuchs rot** (`BL-290`, gemeldet aus `Feld F`). Er liest die Archive
  jetzt mit und zählt als eigen nur, was definiert ist (Backlog-Zeile,
  Fundblock, Akte) — nicht jede Erwähnung im Fließtext eines anderen Funds.

- **Die Vordergrund-Auflage erreichte Frank nur in einer Fassung, die
  ausgerechnet seine Bauform nicht verbot** (`BL-265`, gemeldet von `Feld E`
  an zwei aufeinanderfolgenden Tagen). Die vier Briefings verbieten **drei**
  Bauformen — Hintergrund-Task, Wakeup, **Monitor** —, die beiden
  Laufzeit-Bausteine `SMOKE_ZEILE` und `SMOKE_SUFFIX` verboten zwei. Frank
  liest die Auflage seit `BL-207` nur dort, und sein `result` nannte wörtlich
  *„I'll hold here until the smoke-test MONITOR notifies me of completion"*:
  **13,13 USD in zwei Leerläufen an einem Vormittag**, beide mit
  `subtype: success`. `BL-257` hatte die Meldung als „im Quellstand bereits
  abgetragen" geschlossen — richtig für die Platzierung der Regel, blind für
  ihre Liste.

  Der Monitor steht jetzt an allen sechs Stellen — zwei Laufzeit-Bausteine auf
  beiden Bahnen, vier Briefings —, dazu in der NORM der Regeldatei-Vorlage und
  ihrer Inventarzeile. Die Briefings nennen außerdem die **Einheit** von
  `TEAM_SMOKE_TEST_TIMEOUT` (Sekunden, im Werkzeug ×1000) — der Rest von
  `BL-258`, das die Millisekunden nur in die Laufzeit-Bausteine gebracht hatte.
  Der Wächter `test_bl265_vordergrund_regel_laeuft_nicht_auseinander.py` hält
  die **Gattung**: alle drei Bauformen an allen Stellen, am gerenderten Text,
  und die vier Briefing-Absätze byte-gleich gegeneinander. **Der blinde Fleck
  war eine Liste, keine Datei** — `test_bl201` prüfte den Laufzeit-Baustein
  auf zwei Bauformen, und die dritte fehlte nicht auf.

- **`--rollen-abschluss` prüfte nur auf zu ALTE Logs** (`BL-266`, gemeldet von
  `Feld E` und `Feld B`). Eine benannte Nummer wie `vor-15` hat keinen
  Kaskadenbeginn, also galt **jedes** Log als zugehörig: Im Feld buchte
  `vor-15` statt der gemeldeten 3,2621 USD **alle 14** unarchivierten Logs,
  **17,68 USD unter der falschen Nummer**, Rohlogs im selben Zug archiviert —
  und hineingeführt hatte die Korrekturanweisung eines anderen Riegels
  (`--budget` nennt `vor-N` als Ausweg). Dieselbe Lücke traf eine
  **numerische** Kaskade: Blieb ein Closeout aus, hätte
  `--rollen-abschluss 28` die Logs der Kaskade 29 mitgebucht und archiviert.

  Der Riegel aus `BL-221` hat jetzt seine Spiegelseite: Logs, die **jünger**
  sind als das Ende des Fensters, brechen den Aufruf ab — Exit 1, ohne zu
  buchen und ohne zu archivieren, Übersteuerung `--auch-neuere` (beide
  Wrapper reichen sie durch). Das Ende ist bei `vor-N` der Beginn der Kaskade
  N, bei einer Kaskade N der Beginn von N+1 — die Commit-Zeit einer Plandatei,
  dasselbe Kriterium wie beim Beginn. Die Erfolgsmeldung nennt außerdem die
  **Zeitspanne** der gebuchten Logs. Die untere Kante von `vor-N` ist bewusst
  nicht gebaut: Sie stünde nur im Ledger, und dort steht ein Datum ohne
  Uhrzeit. Regressionstest `test_bl266_vor_n_bucht_nur_sein_zeitfenster.py`,
  19 Fälle auf beiden Bahnen.

- **Eine abgelegte Meldung bekam ihre `BL-n` von Hand — und nichts verglich
  die beiden Mengen** (`BL-267`). Beim Zusammenführen zweier Maschinen am
  2026-10-03 lagen **29** Meldungen ohne Nummer da, eine davon seit dem
  2026-09-06; der Stand-Eintrag vom 2026-09-03 hatte genau diesen Wächter nach
  acht liegengebliebenen Meldungen schon einmal vorgeschlagen.
  `test_bl267_jede_meldung_bekommt_ihre_nummer.py` hält `plans/meldungen/*.md`
  gegen die Dateinamen in Backlog und Archiv, in beiden Richtungen. Statt einer
  datierten Schwelle — die der erste Entwurf behauptete und der eigene
  Kontrollfall widerlegte — steht eine **gefrorene Altlast** aus dreizehn
  Namen, die nur schrumpfen kann (Nachverlinkung: `BL-268`).

  Gebaut wurden `BL-265` bis `BL-267` auf der bash-Maschine, auf einem 78
  Commits alten Stand und unter Nummern, die oben schon vergeben waren.
  Zusammengeführt nach der Regel aus `41b2ee0` (die ungepushte Seite zieht
  um), die Bibliothekstexte aus dem gepushten Stand genommen, und auf der
  pwsh-Bahn hier zum ersten Mal ausgeführt.

- **`kit-test.sh` verstellte in Stufe 5 nur `team.config.sh`** (`BL-262`).
  Wo neben bash auch pwsh 7 liegt, verglich der Gleichstandstest aus `BL-117`
  dort `fix(qa)` gegen `fix(uat)`, wurde rot, und der Selbsttest brach ab,
  bevor die Stufen 6–11 liefen — seit dem 2026-08-26, ab dem 2026-09-17
  zusätzlich verdeckt durch die README-Drift, die schon nach Stufe 2 abbrach.
  Ohne pwsh übersprang sich der Fall; die Lücke war genau dort unsichtbar, wo
  sie nicht zuschlug. Stufe 5 wendet jetzt eine Werteliste auf **beide**
  Konfigurationen an und prüft beide nach, wie `kit-test.ps1` Schritt 6 es
  seit demselben Tag tut. Ein Gleichstandstest hält die Wertelisten beider
  Selbsttests gleich (Bauart `BL-208`).

- **Eine planmäßig abgebrochene Stufe war vom vierten Ausgang nicht zu
  unterscheiden** (`BL-255`, gemeldet von `Feld B`, beide Bahnen). Eine Stufe
  mit im Plan ausgeschriebener **Abbruchbedingung** trat ein: Ralph hat
  gemessen, die Konfiguration unangetastet gelassen, den Befund in den
  `[Unreleased]`-Block eingetragen, committet — und **regelkonform kein
  Promise** gegeben, weil die Stufe nicht abgeschlossen, sondern abgebrochen
  wurde. Für diese Lage gab es keine Vokabel: Es gibt Promise oder kein
  Promise, und *kein Promise* ist mit dem teuersten Bericht des Werkzeugs
  belegt.

  **Die Selbstprüfung aus `BL-110` machte es nicht besser, sondern
  zweideutig:** Prüfung 1 (*hat die Sitzung Arbeit hinterlassen*) trifft zu,
  Prüfung 2 (*gibt es eine berührte Testdatei*) in der Regel nicht — also fällt
  sie durch, und der Lauf landet im Exit 43 mit der Begründung *Produktivcode
  ohne Zusicherung*, die ebenfalls nicht zutrifft. Der Mensch bekam in **beiden
  Zweigen** eine falsche Diagnose.

  Es gibt jetzt eine zweite Quittungsform,
  `<promise>STUFE_N_UEBERSPRUNGEN</promise>`. Sie schaltet den Zustand weiter
  wie die erste und druckt einen eigenen, **ruhigen** Abschlusstext. Damit sie
  kein Schlupfloch wird, gilt sie nur, wenn **der Plan sie für genau diese
  Stufe ausschreibt**, und nur **mit Commit**; der Abschlussbericht zählt
  solche Stufen **getrennt**. Mit abgetragen ist der Nebenbefund: Die
  Abhilfe-Zeile kennt jetzt den Cap, statt eine Stufennummer vorzuschlagen, die
  einen stillen No-Op erzeugt.

  **Warum das mehr als Kosmetik ist:** Der vierte Ausgang ist die teuerste
  Meldung des Werkzeugs. Wird sie bei einem geordneten Abschluss gedruckt,
  stumpft sie ab und wird beim nächsten echten Fall weggeklickt.

- **Nichts hielt fest, dass das Gate AUS ist — ein Lauf meldete sich als
  fertig, während der Baum seit einer Stunde rot war** (`BL-256`, gemeldet von
  `Feld B`, beide Bahnen). Im Feld aktivierte ein **korrekter** Frank-Fix einen
  latenten Defekt in einem älteren Wächter. Frank trug den Beifang als eigenen
  Fund ein (Finder ≠ Fixer) und belegte regelkonform, dass **sein** Fix keinen
  **neuen** Fehlschlag erzeugt. Der Fund bekam Status `offen`; die Fixphase
  fragt nach `an Frank übergeben` und meldete folgerichtig *nichts zu tun*. Die
  zwei folgenden Frank-Läufe maßen denselben roten Baum gegen denselben roten
  Ausgangszustand und kamen jeweils korrekt zu dem Schluss, nichts
  verschlimmert zu haben.

  **Der Regelapparat funktioniert wie gebaut, und das Ergebnis ist trotzdem
  falsch.** Strukturell: Jede Rolle misst den Suitenstand einzeln und **keine
  gibt ihn weiter** — es gibt keinen Ort, an dem *das Gate ist seit HH:MM rot*
  stehen könnte, also kann keine Zusammenfassung ihn lesen.

  Den Ort gibt es jetzt (`.team-gate-rot`): Die Rollen **schreiben** einen schon
  vorher roten Baum mit Zeitpunkt, Rolle und Testnamen hinein — ein
  zusätzliches Schreiben, keine zusätzliche Messung —, der Abschlussbericht
  **liest** ihn und endet mit eigenem Code statt mit *fertig*, und eine Rolle,
  die grün meldet, **löscht** ihn wieder. **Die Regel aus `BL-205` bleibt
  unangetastet:** Ein Fix scheitert weiterhin nicht an fremdem Flackern.
  Ergänzt ist ihre Gegenrichtung — der Lauf darf weiterlaufen, aber er darf
  sich nicht als fertig melden.

- **Der rote Ausgang des Updates sagte nicht, wessen Datei gescheitert ist**
  (`BL-261`, aufgefallen beim `--update` in `Feld B`). Das Update lief durch,
  die Infrastruktur kam an — und am Ende stand `Regressionstests NICHT grün`
  plus drei Zeilen Log. Der rote Fall war `test_bl135…`; gemeint war ein
  **Messwerkzeug des Projekts**, das das Update nie angefasst hat.

  **Die Meldung konnte die Unterscheidung nicht treffen:** Sie nennt einen
  Testnamen, und Testnamen liegen immer unter `team/tests/` — also sieht jeder
  rote Fall wie ein Fehler des Kits aus. Der Schaden ist ein Fehlschluss an der
  teuersten Stelle: Wer glaubt, das Update sei gescheitert, fährt es erneut
  oder nimmt es zurück. Beides ist falsch, und das Zurücknehmen ist gefährlich
  — die Dateien liegen uncommittet, und genau davor warnt der nächste Absatz
  derselben Ausgabe (`BL-10`).

  Der Ausgang sagt jetzt, dass die Dateien **liegen**, dass er den
  **Suitenstand** bewertet und nicht das Update, und dass die Suite in einer
  Installation auch **den Code des Projekts** prüft. **Rot bleibt er**: Aus
  einer unklaren Meldung eine folgenlose zu machen wäre der teurere Fehler
  (`BL-14`) — ein eigener Testfall hält das fest.

- **`sitzung-messen --projekt` traf im Closeout mit hoher Wahrscheinlichkeit
  einen bereits gebuchten Rollen-Lauf und bot ihn als Architektenarbeit zum
  zweiten Mal an** (`BL-251`, gemeldet von `Feld B`). `--projekt` wählt das
  **zuletzt geänderte** Transkript der Projektablage — dorthin schreibt aber
  **jeder** headless gefahrene Rollen-Lauf, und die sind unmittelbar davor über
  `--rollen-abschluss` schon gebucht worden. Ausgezählt im Feld: **379
  Transkripte, davon 324 Rollen-Läufe gegen 55 interaktive** — 85 % der
  Kandidaten sind die falschen, und im Fenster der letzten Kaskade stand es 14
  zu 2.

  **Auffallen konnte es nirgends.** Es entstehen zwei für sich plausible Zeilen
  mit *verschiedener* Rolle; der Kollisionsschutz von `--akteur-abschluss`
  schlägt nur bei derselben Rolle plus Kaskade an, `--ledger-pruefen` schweigt
  mangels Rohlog, `--budget` zeigt eine plausible Summe.

  Die Unterscheidung ist maschinell trivial und an denselben 379 Transkripten
  gemessen: **Ein Rollen-Lauf hat genau einen echten Nutzer-Prompt, eine
  interaktive Sitzung mehrere.** Der Abzug ist der ganze Trick — die
  `type: user`-Sätze überspringen, deren `content` ein `tool_result` trägt;
  ohne ihn zählt dieselbe Messung 26 bis 194 statt 1 bis 7, und die Trennung
  verschwindet. Trifft `--projekt` ein Ein-Prompt-Transkript, **wird die
  Buchungszeile nicht mehr gedruckt**, sondern durch die Begründung ersetzt:
  Sie ist der teuerste Satz, den dieses Werkzeug ausgeben kann, weil sie
  kopiert und ausgeführt wird. Dazu nennt der Befehl jetzt, **unter wie vielen
  Kandidaten** gewählt wurde — auch bei genau einem, wo bis hierher gar nichts
  dastand.

- **Eine gebuchte Sitzung, die weiterläuft, verlor ihren Zuwachs lautlos**
  (`BL-252`, gemeldet von `Feld B`, **teilweise**). Der Kostenabschluss misst
  eine Sitzung an ihrem Transkript, und das kennt keinen Schnitt: Es wächst
  weiter, solange das Fenster offen ist. Vier gemessene Fälle: **76,3394 gegen
  9,4989 gebucht** (Differenz 66,84 — die komplette Aushärtung einer Kaskade),
  39,4740 gegen 12,8224, 20,7386 gegen 17,4638, dazu der Ursprungsfall aus
  `BL-165` mit 43,90 über zwei Sitzungen. Nichts zeigte darauf hin: Ledger in
  sich stimmig, `--ledger-pruefen` still, `--budget` plausibel.

  Die Regel im Architekten-Briefing (*nach einem gebuchten Closeout eine neue
  Sitzung*) ist richtig und reicht nicht — sie hat im Feld **an einem Tag
  zweimal** nicht gegriffen, bei jemandem, der sie zitieren konnte. **Ein
  Closeout hat einen Auslöser, das Weiterarbeiten hatte keinen.** Jetzt hat es
  einen: Die Architekten-Buchung druckt den Satz selbst (und nur sie — an einer
  Rollenzeile wäre er falsch, die Rolle hat kein Fenster), und
  `sitzung-messen` nennt eine lange Sitzung beim Namen, sobald sie 300
  Antworten oder 50 Mio. Cache-Read-Token reißt. Beide Zahlen lagen ohnehin
  vor. **Offen bleibt der eigentliche Fix** — die Transkript-Kennung als Feld
  in der Ledger-Zeile; das ist eine Formatänderung und gehört mit `BL-247` in
  **einen** Schritt.

- **Der Hilfetext von `kosten.py` nannte 3 von 10 Verben — und die sieben
  verschwiegenen waren genau die buchenden** (`BL-253`, gemeldet von `Feld B`).
  Genannt wurden `summe`, `ledger` und `ledger-pruefen`, also **Abfragen**;
  gefehlt hat jedes Verb, das ein Closeout braucht. Die einzige andere Quelle
  dafür sind die Rollen-Briefings — wer ohne geladenes Briefing arbeitet,
  findet den Kostenabschluss nicht und hält ihn für nicht vorhanden.

  **Das ist `BL-227` eine Datei weiter** (`kit-melden` kannte sein eigenes
  `ablegen` nicht) und damit ein Muster, kein Einzelfall: Ein Verb wird
  ergänzt, die Nutzungszeile nicht. Die Bauform war die Ursache — der Dispatch
  verzweigt über eine `if befehl ==`-Kette, die Nutzungszeile stand als
  Zeichenkette daneben. Beide speisen sich jetzt aus **einer** Konstante
  `VERBEN`, und ein Riegel macht ein nicht eingetragenes Verb **unerreichbar**:
  Der Fehler wird laut statt still. Die vier buchenden Verben stehen unter
  eigener Überschrift, weil nicht das Fehlen der Punkt war, sondern *welche*
  fehlten. Der Regressionstest liest die Verben aus dem Dispatch — ein Test,
  der die heutigen zehn Namen aufzählte, wäre beim elften wieder grün.

- **`beutebuch.py lint` erreichte 11 % des Bestands — und konnte den Fund, für
  den es gebaut ist, prinzipiell nicht finden** (`BL-254`, gemeldet von
  `Feld B`, **teilweise**). Im Feld schrieb Frank einen regelkonformen
  Beifang-Fund **mitten in den Block seines Vorgängers**, zwischen dessen
  vorletzten Absatz und seine `Reproducer-Test`-Zeile. Danach endete der fremde
  Fund **ohne** Pflichtzeile, der neue trug am Ende eine **fremde**, kein
  Zeichen ging verloren, und der Diff sah aus wie Routine. **Der
  Read-Only-Guard kann das nicht sehen** — er urteilt über Schreibzonen, und
  die Lage eines Anhangs ist eine Frage der *Struktur*, nicht des Pfades.

  Die Prüfung dagegen gab es seit `BL-29`. Sie verlangte nur eine
  **Fundnummer** — also prüft man den Fund, an den man gerade denkt; der
  zerschnittene ist der andere. `lint` prüft deshalb ohne Nummer **jeden**
  Block und nennt den geprüften Umfang. Dazu der Nebenbefund, über 141 Funde
  gemessen: `lint` kannte als einziges der lesenden Verben kein `--alle`, 126
  archivierte Funde meldeten `nicht im Beutebuch gefunden` — und `archiviere`
  verschiebt Blöcke **wörtlich**, also auch einen bereits zerschnittenen.

  Billiger als jede Prüfung ist der fehlende Satz: **Ein neuer Fundblock geht
  ans ENDE, nie zwischen zwei bestehende.** Er steht jetzt in der
  Beutebuch-Vorlage (also in der Datei selbst), im Regel-Inventar und —
  zeilenneutral umformuliert — in den Briefings von Harry und Marv. In
  `rolle-frank.md` steht er **nicht**: Die Briefings liegen exakt auf dem
  harten 45-Zeilen-Limit, und ein Zusatz, der eine andere Zusicherung bricht,
  ist keiner (dieselbe Abwägung wie bei `BL-201`/`BL-207`).

- **Die Vordergrund-Regel nannte Sekunden, das Werkzeug der Rolle rechnet in
  Millisekunden** (`BL-258`, gemeldet von `Feld E`, beide Bahnen). Der Bau-Loop
  brach mit **Exit 43** ab; Ralphs `result`-Feld nennt wörtlich das Warten auf
  einen Hintergrundlauf. **Bemerkenswert ist nicht der Fehler, sondern wo er
  auftrat:** Der `BL-201`-Absatz stand in diesem Briefing vorhanden und
  wörtlich — die Rolle hat die Regel *gelesen*, ihre erste Hälfte übernommen
  (*er darf lange brauchen*) und die zweite gebrochen (*niemals im
  Hintergrund*).

  Der Satz lautete *„er darf bis zu `${TEAM_SMOKE_TEST_TIMEOUT}` Sekunden
  brauchen, setze das Zeitlimit deines Werkzeugs auf diesen Wert"*. Der Wert
  ist in Sekunden gemeint und geht an `timeout(1)`; das Werkzeug der Rolle
  nimmt **Millisekunden**. Wer wörtlich folgt, setzt 0,6 Sekunden statt 600 —
  und der naheliegende Ausweg aus dem sofortigen Fehlschlag ist genau der, den
  derselbe Satz zwei Zeilen später verbietet. Beide Stellen nennen jetzt
  **beide** Einheiten und binden den erlaubten Weg an die Handlungsanweisung,
  statt das Verbot danebenzustellen. Bewusst als Text und nicht als Rechnung:
  Eine Arithmetik über einen nicht-numerischen Konfigurationswert wäre ein
  Abbruch an einer Stelle, die nur einen Prompt baut.

- **Der README-Wächter las eine korrekt maskierte Pipe als Spaltentrenner**
  (`BL-260`, beim Abtragen von `BL-253` gefunden). `BL-246` zitiert den
  PowerShell-Ausdruck `2>&1 \| Out-Null`; Markdown schreibt für eine Pipe in
  einer Tabellenzelle genau diese Maskierung vor. `backlog_offen()` zerlegte
  die Zeile trotzdem mit einem blanken `rsplit("|")` und meldete den Eintrag
  als **unentscheidbar** — und bei einer unentscheidbaren Zelle behauptet der
  Wächter bewusst **gar keine** Offen-Zahl mehr (`BL-224`). Ein einziger
  zitierter Befehl schaltete damit die Prüfung ab, die das README ehrlich
  hält; der einzige Ausweg wäre gewesen, den Befehl im Backlog falsch zu
  schreiben. Der Zerleger kennt die Maskierung jetzt. **Die gewollte Richtung
  aus `BL-160` bleibt:** Ein *rohes* `|` in der Statuszelle ist weiter
  unentscheidbar und wird namentlich gemeldet.

- **Zwei Gegenproben des pwsh-Selbsttests haben seit ihrem ersten Tag nichts
  verfälscht** (`BL-230`, gefunden in `Feld B`). `kit-test.ps1` verfälscht in
  Schritt 5 eine Zahl im README und verlangt, dass `kit-readme-pruefen.py` rot
  wird. Geschrieben war das als `$readme -replace 'muster' + [char]0x5c +
  'rest', 'ersatz'`. **PowerShell zieht die Ersetzung in die Verkettung:** Das
  Muster wird zu `"<muster> <ersatz>"`, und `-replace` läuft in seiner
  **einarmigen** Form — Treffer löschen statt ersetzen. Kein Treffer, keine
  Änderung, kein Fehler. Die Kopie war identisch mit dem Original, der Prüfer
  blieb zu Recht grün, und der Selbsttest las das als *„der Wächter wird nicht
  rot"*.

  **Das ist `BL-14` eine Ebene höher.** Dort ging es um einen Wächter, der nie
  rot wird; hier um einen **Gegenbeweis**, der nie falsifiziert — und der
  existiert genau dafür. Ein Wächter ohne wirksame Gegenprobe beschreibt nur,
  was ohnehin gilt.

  Betroffen ist **nur** die zweiarmige Form. Ohne Komma ist dieselbe
  Verkettung korrekt, weil sie dann der ganze Operand ist — die
  `-match`-Zeilen im selben Skript messen deshalb richtig, und die gemessene
  Fallzahl war nie geraten. Der Wächter dazu sucht die **Bauart** in jeder
  `.ps1`/`.psm1` und ist bewusst eng gefasst: Gegen die drei korrekten Formen
  (Muster in einer Variablen, geklammertes Muster, nachträgliche Verkettung
  des *Ergebnisses*) wird ausdrücklich geprüft, dass er stumm bleibt — eine
  Regel mit Fehlalarmen wird abgeschaltet statt befolgt.

- **Die Plausibilitätszahl des pwsh-Selbsttests war veraltet, und ihre Meldung
  schickte den Leser an die falsche Stelle** (`BL-231`, gefunden in `Feld B`).
  `kit-test.ps1` zählt seine Einzelprüfungen und hält sie gegen
  `$script:PruefungenSoll`; der Kommentar darüber sagt ausdrücklich *„Wer eine
  Prüfung ergänzt, zieht die Zahl nach"*. `BL-208` ergänzte eine und zog sie
  nicht nach — **seither endete jeder vollständige Lauf rot**, aus
  Buchhaltungsgründen, bei sonst einwandfreiem Ergebnis.

  Dazu die Meldung: Sie lautete in **beiden** Richtungen „ein Schritt wurde
  übersprungen", bei mehr Prüfungen also `Nur 65 von 64 … übersprungen`. Der
  Leser sucht dann einen fehlenden Schritt, während in Wahrheit die Soll-Zahl
  veraltet ist. Die Weiche unterscheidet jetzt beide Richtungen.

  **Der eigentliche Ertrag ist aber, wo die Prüfung stattfindet.** Die
  Abweichung fiel bisher erst am *Ende* eines Laufs von rund einer Stunde auf.
  Sie steht jetzt zusätzlich in der pytest-Suite: Sie zählt die
  `Pruefe`-Aufrufe im Quelltext und hält sie gegen die Zahl — das dauert
  Millisekunden. Ein Wächter, der nur am Ende eines teuren Laufs greift, wird
  beim Bauen nicht befragt.

- **Ein zitiertes Kommentar-Endezeichen hat `pwsh/lib.psm1` zerlegt — und damit
  die ganze pwsh-Bahn** (`BL-229`, gefunden in `Feld B`). Der Kopfkommentar von
  `Team-HilfeKopf` (neu mit `BL-223`) nannte im Fließtext die beiden Zeichen,
  zwischen denen ein Block-Kommentar steht. PowerShell kennt darin **keine
  Maskierung**: Das zitierte Endezeichen schließt den Kommentar an Ort und
  Stelle. Alles darunter wurde Code, die nächste Prosazeile begann mit
  `$PSCommandPath` — `Unexpected token 'auf'`, und `Import-Module` scheiterte.

  **Der Schaden war total und trotzdem unsichtbar.** Jede Rolle, jeder
  Entrypoint und jedes Werkzeug der pwsh-Bahn lädt dieses Modul als erste
  Handlung; keines davon lief noch. Gesehen hat es niemand, weil der Fix zu
  `BL-223` mit `bash bash/kit-test.sh` abgenommen wurde — die bash-Bahn ist von
  einem kaputten `lib.psm1` nicht betroffen, und auf einem Wirt ohne pwsh
  überspringen die pwsh-Fälle mit Begründung. **Rot wird nichts.** Erst die
  Suite auf einer pwsh-Maschine zeigte es: **98 rote Fälle, alle auf einer
  Bahn.**

  Der Fix ist eine Wendung; der Ertrag ist der **Wächter**. Jede ausgelieferte
  `.ps1`/`.psm1` muss vom PowerShell-**Parser** angenommen werden — gemessen
  mit `[System.Management.Automation.Language.Parser]::ParseFile`, also mit
  derselben Maschine, die die Datei später ausführt. Das ist die billigste
  denkbare Zusicherung (kein Lauf, kein Repo, kein Modellaufruf) und fängt
  **jeden** Syntaxbruch, nicht nur diesen.

  **Beim Bauen bestätigt, und es ist die eigentliche Lehre:** Eine Zeile aus
  lauter blanken Wörtern parst PowerShell klaglos als Kommandoaufruf. Erst die
  Variable dahinter machte den Bruch zu einem Syntaxfehler — dasselbe Zitat an
  einer anderen Stelle wäre still geblieben. Deshalb prüft der Wächter die
  **Datei**, nicht das Zeichenpaar.

- **Der Hilfetext von `kit-melden` kannte `ablegen` nicht — also genau den Weg,
  den der Owner gehen soll** (`BL-227`, gemeldet von `Feld B`). Der
  Kopfkommentar beider Bahnen zählte **fünf** Verben auf, `kit_meldung.py`
  kennt **sechs**. `ablegen` war vorhanden, funktionierte und hatte einen
  ausführlichen Docstring — nur die Hilfe, die ein Mensch zuerst liest, wusste
  nichts davon.

  **Es war der Rest einer bereits abgetragenen Aufgabe.** `BL-187` hatte
  festgestellt, dass der Rückkanal nur einen Weg kannte (den Pull Request) und
  dass der für den Owner der falsche ist: Er legt ihn gegen sein eigenes Repo
  an, reviewt und merged seine eigene Meldung. Nachgezogen wurden damals
  Rollen-Briefing, `bootstrap/TEAM.md` und `bootstrap/CLAUDE.md.vorlage`; der
  Hilfetext des Werkzeugs blieb stehen. Wer sich das Werkzeug über seine
  **eigene** Hilfe erschloss, fand deshalb weiter nur `senden`.

  Beide Bahnen nennen `ablegen` jetzt in der Verbliste **und** sagen, woran der
  Melder erkennt, dass es sein Weg ist (`TEAM_KIT_PFAD` gesetzt, Kit liegt
  daneben) — samt der drei Grenzen, die `ablegen` **strenger** machen als
  `senden`: kein Push, keine `BL-`Nummer, Redaktionsprüfung als Vorbedingung.

  **Der Wächter prüft die Gattung, nicht die eine fehlende Zeile** (`BL-198`/
  `BL-224`-Bauart): Die Verbliste jeder Bahn muss mit den Unterbefehlen von
  `kit_meldung.py` deckungsgleich sein — in **beide** Richtungen, also fällt
  auch ein Wrapper auf, der ein Verb nennt, das es nicht gibt.

- **Ein Netzfehler VOR dem ersten Token zählte bei der Fixer-Rolle als
  inhaltlicher Fehlversuch — und schob den Fund Richtung Axel** (`BL-228`,
  gemeldet von `Feld B`). Abo-Aufruf und API-Fallback endeten beide mit
  `Connection refused`, `num_turns: 0`, `total_cost_usd: 0.0000`: **Kein Modell
  hat den Fund je gesehen.** Die Rolle rollte trotzdem zurück und schrieb den
  Versuchszähler fort. Nach drei solchen Aussetzern stünde der Fund auf
  `an Axel übergeben` — die teuerste Rolle des Teams, angesetzt auf ein
  Problem, das nie ein Modell erreicht hat.

  **Die Unterscheidung war da, nur zu eng gezogen.** Der Zweig für das
  Session-Limit (Exit 42) nimmt den Zähler ausdrücklich aus, mit genau der
  richtigen Begründung: „kein inhaltlicher Fehlversuch, die Rolle kam nie zum
  Zug." Ein `ConnectionRefused` mit 0 Turns und 0.0000 USD ist dieselbe Klasse
  — er fiel nur in den generischen Exit 1.

  Statt eines dritten Textzweigs gibt es jetzt einen **Begriff**: `team_kein_zug`
  in beiden Bibliotheken entscheidet an den beiden **Zahlen**, nicht am
  Fehlertext der CLI. Der Text der CLI ist ihre Sache und ändert sich; die
  Zahlen sind der Vertrag. Und es ist maschinell prüfbar — `0 Turns und
  0.0000 USD` trifft alle Ausgänge dieser Klasse, statt sie einzeln am Wortlaut
  zu erkennen (die Bauform, die `BL-214` beim Abtragen eng ziehen musste).

  **Beweislast statt Vermutung:** Verlangt werden **beide** Zahlen, in **jedem**
  Log des Aufrufs (Abo-Versuch, API-Fallback, 429-Retries). Fehlt `num_turns`
  — etwa im Ersatzzettel eines abgeschnittenen Logs (`BL-46`) — sind die Kosten
  **unbekannt**, und dann bleibt es ein gewöhnlicher Fehlversuch. Lieber einen
  zu viel zählen als einen echten verschlucken (`BL-160`).

  **Der Exit bleibt 1.** Ein eigener Ausgang, den die Vollautomatik nicht kennt,
  nähme der Stagnations-Bremse ihren Griff — bei totem Netz drehte sich die
  Fix-Phase dann endlos. Was sich ändert, ist die **Zurechnung**: Rollback ja,
  Zähler nein, keine Eskalation an Axel.

- **Ein unbrauchbarer Fund am Kopf der Warteschlange beendet die Fix-Phase
  nicht mehr** (`BL-210`, gemeldet von `Feld B`; beide Bahnen). `frank.*` holt
  seinen Auftrag über `beutebuch first <status>` — immer den **ersten** Treffer
  der Datei. Fiel der Lint darauf durch, endete die Rolle mit `exit 3`;
  denselben Code benutzt sie für „nichts zu tun", und die Schleife konnte beide
  nicht trennen. Im Feld blieb dahinter ein formal einwandfreier zweiter Fund
  liegen, der sofort fixbar gewesen wäre — und beim nächsten Lauf wieder, denn
  `first` liefert erneut denselben defekten Kopf. Wäre er kritisch gewesen,
  hätte der Lauf ihn stillschweigend übersprungen und trotzdem „Fix-Phase
  beendet" gemeldet.

  Neu: **Exit 5** für den unbrauchbaren Auftrag. Die Vollautomatik behandelt
  ihn wie einen Fehlversuch (kein `break`), zählt ihn in die
  Stagnations-Bremse und **nennt den Fund**. Dazu wird der Abschlussbericht
  ehrlich — endet die Fix-Phase mit Funden, die weiter auf Frank warten, steht
  das als Warnung im Bericht. Und `beutebuch lint` prüft die
  `Reproducer-Test`-Zeile jetzt auf **Eindeutigkeit**: Im Feld hatte ein Sweep
  die fehlende Zeile eines *fremden* Fundes ans Ende seines eigenen Blocks
  getragen, und der Lint meldete daraufhin beide Funde falsch.

- **Der Abbruchbericht schlägt keinen Closeout einer ungeprüften Kaskade mehr
  vor** (`BL-212`, gemeldet von `Feld B`; beide Bahnen). Fällt der Pro-Lauf-
  Deckel zwischen Ralphs Feierabend und der Red-Team-Phase, ist das Beutebuch
  leer — **weil niemand gesucht hat**. Der Bericht las das als „keine offenen
  Funde" und schlug den Closeout vor. Das Feld ist dem Rat nicht gefolgt: Die
  nachgeholte Phase brachte einen echten Fund. Bei Befolgung wäre er nie
  gefunden und die Kaskade als `geprüft` protokolliert worden.

  Der Satz richtet sich jetzt am **Phasenstand** aus (dem Zeiger aus `BL-217`)
  statt am Beutebuch, und der Closeout-Befehl erscheint in diesem Zustand gar
  nicht mehr. Fehlt der Zeiger ganz, ist auch Phase 1 nicht durch — der
  Default ist „ungeprüft", nicht „fertig". Dazu setzt der Bericht die
  **Kaskadennummer** ein, statt `<N>` zu drucken: Er war der Absender genau
  der Zahl, die der Mensch danach abtippt (`BL-220`).

- **Frank kennt den vierten Ausgang** (`BL-214`, gemeldet von `Feld B`).
  `ralph.*` fängt ihn seit `BL-41` mit Exit 43 ab — das Log meldet sich selbst
  als Erfolg, das Promise fehlt, die Sitzung hat auf einen Hintergrund-Task
  gewartet, den es headless nicht gibt. Frank hatte für denselben Ausgang
  keinen Pfad: Der Versuch wurde als **inhaltlicher** Fehlversuch gewertet,
  zurückgerollt und gezählt — nach dreien steht der Fund auf `an Axel
  übergeben`, also die teuerste Rolle des Teams für ein Problem, das die Rolle
  inhaltlich nie hatte. Dritter Beleg derselben Bauform in einem Projekt,
  zusammen **5,86 USD** reiner Werkzeugverlust.

  **Die Prämisse des Eintrags ist dabei korrigiert:** Er nennt eine
  Asymmetrie zwischen `frank.ps1` und `ralph.ps1`; nachgemessen fehlte der
  Ausgang auch `frank.sh`. Es war keine Bahn-Asymmetrie, sondern eine
  **Rollen**-Asymmetrie auf beiden Bahnen. Die Abgrenzung bleibt scharf: Liegt
  das Promise vor und der Dreisatz ist trotzdem unvollständig, bleibt es ein
  echter Fehlversuch.

- **Ein Projekt darf die Preistabelle lokal überschreiben** (`BL-211`,
  gemeldet von `Feld B`; beide Bahnen). `BL-166` hat den
  `claude-sonnet-5`-Satz auf 2.00 gesenkt, weil die Eichung in einem Projekt
  in 9 von 9 Läufen fehlschlug. In einem **zweiten** Projekt weichen damit
  **78 von 79** abgerechneten Läufen um **33,3 %** ab, und die Eichung
  verweigert dort regelkonform jede Buchung. Die Abweichung ist ein konstanter
  Faktor, kein Rauschen: Beide Felder rechnen gegen verschiedene Verträge ab,
  und beide haben recht. Wer den Satz zurückdreht, dreht ihn dem ersten
  Projekt kaputt.

  Neu ist `TEAM_PREISE` in `team.config.*`
  (`"claude-sonnet-5=3.00 claude-opus-5=5.00"`). Es überschreibt einzelne
  Einträge; der längste Präfix gewinnt weiterhin, über beide Quellen hinweg.
  Ein unlesbarer Eintrag wird **namentlich gemeldet und übersprungen** — still
  ignorieren wäre die Fehlerrichtung von `BL-160`. Und meldet die Eichung
  einen Versatz, nennt sie jetzt die fertige `TEAM_PREISE`-Zeile zum
  Eintragen. **Der Kit-Satz bleibt bei 2.00**: Er ist für das Feld richtig, das
  `BL-166` ausgelöst hat — die zweite Wahrheit gehört ins zweite Projekt, nicht
  in die Tabelle. Die Abgrenzung steht mit unter Test: `TEAM_PREISE` ist für
  einen durchgängigen Versatz da, nicht für einen Ausreißer (`BL-213`/
  `BL-218`), sonst wäre der Schalter ein leiser Weg, einen Wächter stumm zu
  stellen.

- **Jeder Einstiegspunkt beantwortet `--hilfe`, und die Rollen weisen alles
  andere zurück** (`BL-223`, Kit-eigener Fund beim Abtragen von `BL-222`;
  beide Bahnen). Von vierzehn Einstiegspunkten hatten **drei** eine Hilfe. Der
  schwerere Teil lag darunter: `ralph.sh`, `harry.sh`, `marv.sh`, `frank.sh`
  und `axel.sh` fassen `$@` an **keiner** Stelle an — sie werfen Argumente
  nicht weg, sie sehen sie nie. `./ralph.sh --hilfe` zeigte also keine Hilfe,
  wies nichts zurück und **startete einen bezahlten Rollenlauf**.

  **Das ist `BL-222` eine Stufe teurer.** Dort war die Folge eine falsche
  Statusausgabe und ein nicht gebuchter Kostenposten; hier ist es ein
  Modellaufruf, den niemand bestellt hat — und es trifft genau den Moment, in
  dem jemand das Kit zum ersten Mal anfasst.

  Neu sind zwei Helfer in **beiden** Bibliotheken statt neun Abschriften
  daneben: `team_hilfe_kopf`/`Team-HilfeKopf` liest den **Dateikopf** (keine
  zweite Fassung daneben, `BL-154`), `team_argumente_pruefen`/
  `Team-BedienungPruefen` beantwortet `--hilfe`/`--help`/`-h` mit Exit 0 und
  jedes andere Argument mit Exit 2. Bei Harry und Marv sitzt der Riegel im
  gemeinsamen Rumpf `redteam.sh` — `$0` bleibt dort der Wrapper, die Hilfe
  druckt also den richtigen Kopf.

  **Zwei bewusste Ausnahmen:** `team-test` und `kit-test` reichen an pytest
  durch und fangen deshalb **nur** `--hilfe` ab. `--help`/`-h` gehören pytest,
  das dafür eine bessere Hilfe hat, und ein Riegel gegen unbekannte Argumente
  fänge hier genau das, wofür es die Durchreiche gibt. Beide tragen eine
  eigene, kleine Fassung statt der Bibliotheksversion: Sie binden die
  Bibliothek bewusst nicht ein, weil man sie gerade dann fahren will, wenn
  diese kaputt ist.

  Der Test läuft gegen eine **echte Installation**, nicht gegen den Quelltext
  — ein statischer Test hätte den Fund nicht gefunden, denn der Kopf stand ja
  da, gelesen hat ihn nur niemand. Geprüft wird die **Gattung**: Jeder
  ausgelieferte Entrypoint muss auf `--hilfe` antworten, damit ein neuer ohne
  Bedienung auffällt statt still zu bleiben.

- **Die Vollautomatik nimmt einen abgebrochenen Lauf bei der abgebrochenen
  Phase wieder auf** (`BL-217`, gemeldet von `Feld E`; beide Bahnen). Das
  Skript war phasen-**zustandslos**: Es gibt `.ralph-state`, `.harry-state`
  und `.marv-state`, aber keinen Zustand für den Orchestrator. Ein in Phase 4
  am Deckel abgebrochener Lauf begann beim Fortsetzen wieder bei Phase 1 — und
  der Abbruchbericht versprach wörtlich das Gegenteil („nimmt den Faden am
  Zeigerstand auf"; einen Zeiger gab es nur für Ralph).

  **Gemessen, nicht hergeleitet:** Der Fortsetzungslauf kaufte **zwei volle
  Red-Team-Sweeps über Franks eigene Fix-Commits** — 2,2653 USD, null Funde,
  **27 %** der gesamten Fixphasen-Kosten dieser Kaskade. Die Restarbeit, wegen
  der fortgesetzt wurde, war eine leere Frank-Runde und der Abschlussbericht,
  beides kostenlos. Verschärfend: Der Fortsetzungslauf setzt `LAUF_START` neu
  (für sich richtig, `BL-18`) — das ganze frische Budget kann in einen Sweep
  laufen, den niemand bestellt hat. Betroffen war **jeder** Abbruchpfad, der
  den Weiterweg anbietet: Deckel, Stagnation, Session-Pause 42.

  Neu ist `.vollautomatik-state`: Er trägt die **nächste** Phase plus die Lage,
  gegen die sie gilt (Plan-Zeiger und Ralphs Stufenstand). Geschrieben wird er
  erst, wenn eine Phase durch ist, gelöscht beim regulären Ende — er überlebt
  damit genau die Abbrüche. **Er fällt immer zur sicheren Seite aus:** Passt
  die Lage nicht mehr (neue Kaskade, umgelegter Plan, von Hand gefahrener
  Ralph), wird er verworfen und bei Phase 1 begonnen. Ein veralteter Zeiger
  darf niemals einen Bau überspringen. `--von-vorn` ist der benannte Weg
  zurück auf Anfang, und der Abbruchbericht nennt die Phase jetzt beim Namen.

  **Der geprüfte Einwand:** Beim Überspringen von Phase 2/3 bleiben Franks
  Fix-Commits ungesweept. Das ist kein Verlust, sondern Aufschub — die
  Sweep-Marke ist commit-basiert. Umgekehrt hatte der alte Zustand einen
  zweiten, stilleren Nachteil: Der ungeplante Sweep verschob die Marke auf
  `HEAD` und verbrauchte den Prüfdurchgang über die Fix-Commits zu einem
  Zeitpunkt, zu dem der Fokus-String noch der der Bauphase war.

- **`--rollen-abschluss` bucht eine erkannte Fehlzuordnung nicht mehr, sondern
  bricht ab** (`BL-221`, gemeldet von `Feld E`). `logs_vor_kaskadenbeginn()`
  erkannte den Fall zuverlässig und nannte die richtige Abhilfe im Klartext
  (`--kaskade vor-N`) — und das Werkzeug tat danach das Gegenteil: Es buchte
  die fremden Logs unter der genannten Nummer **und archivierte sie im selben
  Zug weg**. Der Zustand danach war schlechter als vorher: Die Kosten standen
  unter der falschen Kaskade, **und** die Belege waren fort, sodass ein
  zweiter Aufruf sie nicht mehr fand. Die Korrektur war Handarbeit am Ledger —
  Zeile teilen, Beträge neu rechnen, Notiz nachziehen —, also genau das, was
  das Ledger verhindern soll; wer sie unterließ, hatte eine Fehlzuordnung, die
  danach in **keiner** Prüfung mehr sichtbar war (`--ledger-pruefen` hält nur
  die noch **unarchivierten** Rohlogs gegen das Ledger).

  **Der Fall ist der Regelfall, nicht der Ausreißer:** Zwischen zwei Kaskaden
  liegen Out-of-Loop-Fixe, und ein Frank-Lauf, der nach der letzten Buchung
  und vor dem nächsten Kaskadenbeginn endet, fällt zwangsläufig in diese
  Lücke — im Feld endete er um 23:07, der Kaskadenbeginn war 23:18.

  Jetzt: **Exit 1 vor dem Buchen und vor dem Archivieren**, der Befund als
  `WARNUNG:` statt `Hinweis:` (von den typisch sieben gutartigen
  `[Hinweis]`-Zeilen eines Laufs war er nicht zu unterscheiden), und
  `--auch-aeltere` als benannte Übersteuerung für den Fall, dass die Zuordnung
  wirklich stimmt. **Die Lehre, eine Ebene höher:** Ein Werkzeug, das eine
  Fehlzuordnung sicher genug erkennt, um sie zu benennen, darf sie nicht
  ausführen.

- **`--rollen-abschluss` hält die übergebene Nummer gegen `.ralph-plan`**
  (`BL-220`, gemeldet von `Feld E`). Im Feld wurde für `<kaskade>` die
  **Stufennummer** eingesetzt (der `RALPH_CAP`, 59) statt der Kaskadennummer
  (11) — beide stehen im Plankopf direkt untereinander, beide sind zweistellig,
  und die Bedienung nannte den Parameter nur `<kaskade>`. Gebucht wurden zwei
  Zeilen mit korrekten Beträgen unter einer Kaskade, die es nicht gibt.

  **Nichts hat das gemeldet:** Ledger in sich stimmig, `--ledger-pruefen` ohne
  Befund, `--budget` plausibel. Aufgefallen ist es erst, als jemand
  `ledger --kaskade 11` rief und nichts zurückbekam. Der Beweis kam vom Prüfer
  selbst: Nach der Handkorrektur meldete er sofort **beide** echten Lücken —
  sie waren die ganze Zeit wahr, und unter `59` hat er zu Kaskade 11
  vollständig geschwiegen, weil es zu Kaskade 11 nichts gab.

  Der Riegel greift **nur bei einer rein numerischen Übergabe**: `vor-10` und
  andere benannte Kaskaden werden bewusst gesetzt und nie gegen den Plan
  gehalten. Fehlt der Plan-Zeiger, wird **nicht geraten**. Übersteuerung:
  `--trotzdem`. Beide Verben (`rollen-abschluss` **und** `ralph-abschluss`)
  tragen den Riegel — einer allein ließe die Hälfte der Fehlbuchung durch
  (`BL-4`). Ausdrücklich **nicht** gebaut: eine Beschränkung des Feldes auf
  Zahlen — sie hätte diesen Fall nicht gefangen und die benannten Kaskaden
  kaputtgemacht.

- **`team-status` weist unbekannte Optionen zurück, statt Erfolg zu melden**
  (`BL-222`, gemeldet von `Feld E`; beide Bahnen). Der Dispatcher endete mit
  einem blanken „sonst zeige den Status" und fing damit **jedes** unbekannte
  Argument — `./team-status.sh --hilfe` und `--voelliger-unsinn-xyz` lieferten
  beide die volle Statusausgabe und Exit `0`.

  **Der Schaden war nicht die fehlende Hilfe, sondern das falsche
  Erfolgssignal:** Alle schreibenden Verben dieses Skripts sind
  Kostenbuchungen mit langen, leicht zu verfehlenden Namen. Ein fehlendes `s`
  in `--rollen-abschluss`, ein deutsches `ß`, `--ledger-pruefe` — es buchte
  nichts, druckte eine plausible Statusausgabe und endete mit `0`. Wer das in
  einer Sequenz rief, sah Zeilen vorbeiziehen und hakte den Schritt ab.
  Dieselbe Ausgangslage wie `BL-165` (im Feld 43,90 USD an einem Tag), nur
  meldete das Werkzeug diesmal aktiv Erfolg. Das Skript konnte es an anderer
  Stelle längst besser — `status_rollen_abschluss` wies einen unbekannten
  Buchungsmodus namentlich zurück; die Zurückweisung fehlte nur auf der
  obersten Ebene, wo sie am meisten trüge.

  Neu: `--hilfe`/`--help`/`-h` gibt den **Dateikopf** aus (keine zweite Fassung
  daneben, dieselbe Bauart wie `install.sh --hilfe`), jede nicht erkannte
  Option endet mit **Exit 2** und einer Meldung auf stderr, und der
  **argumentlose** Aufruf bleibt unangetastet — davon hängen die
  Bedienanleitung und die Abschlussausgabe der Vollautomatik ab.

- **Die Eichung prüft ein INTERVALL statt eines Punktes — und unterscheidet
  Streuung von Versatz** (`BL-218` aus `Feld E` und `BL-213` aus `Feld B`,
  dieselbe Stelle, dieselbe Fehlerrichtung). `modelUsage` führt die
  Cache-Erstellung als **eine** Summe ohne 5m/1h-Aufteilung; weil die Sätze
  verschieden sind (Faktor 2,00 gegen 1,25), nahm `preise_nachrechnen()` die
  bessere der beiden **Reinformen**. Ein Lauf mit **gemischter**
  Zusammensetzung liegt zwischen beiden und traf keine — im Feld „2 von 140
  weichen ab" (1,2 % und 3,2 %), Exit 2, Buchungsverbot. Nach dem 1h-Anteil
  aufgelöst ging beides exakt auf (77 % und 74 %), und die eingebaute
  Modell-Diagnose nannte folgerichtig **keine** schiefe Zeile: Sie schwieg,
  während die Zeile darüber „Preistabelle stimmt nicht mehr" behauptete.

  **Der verworfene Betrag stammt gar nicht aus dem Log, sondern aus dem
  Transkript** — und das führt `cache_write_5m` und `cache_write_1h` getrennt.
  Der Wächter hatte schlechtere Daten als die Zahl, die er verwarf. Dazu wächst
  die Zahl monoton: `logs_einsammeln()` liest auch das Archiv, aus „2 von 140"
  wird „10 von 300", und irgendwann ist der Wächter dauerhaft rot (`BL-14`).

  Zwei Änderungen: (1) Die Kosten sind im 1h-Anteil **linear**, jede Mischung
  ist also eine Konvexkombination der Reinformen — ein Betrag **innerhalb** der
  Grenzen ist erklärbar und kein Befund, nur einer **außerhalb** beweist eine
  falsche Tabelle. (2) Neu ist `preis_versatz()`: Ein falscher Tabellensatz
  trifft **jeden** Lauf des Modells, nicht einen. Deckt die aus den
  Einmodell-Läufen zurückgerechnete Spanne den Tabellenwert, ist die Tabelle
  nicht die Ursache — dann werden die Läufe als **verdächtig** benannt und die
  Buchung **nicht** blockiert. Das ist der Fall aus `Feld B`: 103 von 104
  Läufen reproduzierten sich exakt, und der Rat „Tabelle nachziehen" hätte
  103 richtige Läufe falsch gemacht.

  **Was das kostet, gemessen und benannt:** Der Basispreis skaliert beide
  Grenzen, ein Betrag außerhalb bleibt außerhalb — aber eine Preisänderung
  unterhalb der halben Intervallbreite kann jetzt innerhalb landen. Im Fixture
  sinkt die Trefferzahl bei ±5 % und ±10 % von 5 auf 3 von 5 Läufen. Die
  Zusicherung, auf die es ankommt, hält bei allen fünf geprüften
  Verstellungen: Die verstellte Tabelle wird weiter als **Tabellenfehler**
  erkannt und blockiert die Buchung — das steht seit diesem Eintrag mit unter
  Test, statt nur der Zähler.

- **Der Beutezug-Dreisatz verlangt einen Beleg für behauptetes
  Laufzeitverhalten** (`BL-215`, gemeldet von `Feld E`). Er verlangte
  Reproschritte, Erwartung, Realität und die reservierte Reproducer-Zeile — er
  verlangte **nirgends**, dass eine behauptete **Sprachsemantik** vor dem
  Eintrag ausprobiert wird. Für alles andere ist das richtig (`Finder ≠
  Fixer`); bei einer Sprachkonstruktion ist Lesen genau die Methode, die
  versagt: Die Semantik steht in der Spezifikation, nicht im gelesenen Code.

  **Gemessen:** Ein sauber begründeter, nicht existenter Fund über eine
  verzögert initialisierende Konstruktion kostete den Fixer **zwei Versuche und
  3,72 USD** — die drei *echten* Funde derselben Kaskade zusammen **2,89 USD**.
  Ein Fehlalarm dieser Bauart ist für den Fixer nicht billiger als ein echter
  Fund, weil er die Ursache erst widerlegen muss. Der Fehlertyp ist nicht
  sprachgebunden: verzögerte Initialisierung, `finally` gegen `return`, ob
  Zusicherungen im Auslieferungsbau laufen, der Startzeitpunkt eines
  asynchronen Rumpfs, die Lebensdauer eines UI-Zustandsobjekts.

  Neu in `CLAUDE.md.vorlage` und beiden Red-Team-Briefings: Behauptetes
  Laufzeitverhalten wird mit einem **Wegwerf-Test** belegt, der nicht abgelegt
  wird — er ist die Probe, nicht das Ergebnis. Der Name „Dreisatz" bleibt und
  sagt jetzt selbst, dass er vier Zeilen führt.

- **Die reservierte Reproducer-Datei ist eine Vorauswahl, keine Anweisung**
  (`BL-216`, gemeldet von `Feld E`). Der Fundblock reserviert einen
  Dateinamen; daneben verlangt die Konsolidierungs-Auflage **eine** Datei je
  wiederkehrender Zusicherung. Frank gehorchte beiden auf die einzige Art, die
  ihm offenstand: Er zog die bestehende Sammeldatei nach **und** legte die
  reservierte Datei an. Ergebnis im Feld: zwei Dateien, identischer Testname,
  identische Logik — und genau ein sachlicher Unterschied, `greaterThanOrEqualTo(5)`
  gegen `(6)`. Die **schwächere** Bedingung stand in der Datei, deren
  Kopfkommentar den aktuellen Nachweis behauptete; wer aufräumt und das
  Duplikat löscht, verliert die stärkere Zusicherung, ohne dass ein Test rot
  wird.

  **Nicht die Mechanik war schuld:** `team_diff_beruehrt_fund` akzeptiert eine
  bestehende backtick-referenzierte Datei vollständig. Es fehlte die **Regel**.
  Franks Briefing erlaubt das Umbiegen der Reproducer-Zeile jetzt ausdrücklich
  (quittiert im Fundblock), und Fund-Format wie Beutebuch-Vorlage nennen den
  Pfad einer **bestehenden** Datei als zweiten zulässigen Fall. Familie von
  `BL-15`, `BL-28` und `BL-169`: Der Nachweis sieht aus, als sei er da.

- **Kaskaden-Plandateien heißen künftig `team-kaskade-N-<thema>.md` — und der
  Weg dorthin war ein anderer als gedacht** (`BL-202`, gemeldet von `Feld B`;
  die Prämissen-Korrektur ist `BL-209`, Kit-eigener Fund). Der alte Name nennt
  **eine** Rolle, während das Dokument alle bindet: Ralph liest die
  Stufenblöcke, Harry/Marv beziehen ihren Sweep-Fokus aus dem Plankopf, Frank
  arbeitet gegen dieselben Zusicherungen, und der Mensch entscheidet an genau
  dieser Datei, was überhaupt gebaut wird.

  **Der Eintrag nahm an, es hänge keine Mechanik am Präfix. Das stimmte
  nicht** — sie sitzt an **sechs** Stellen über beide Bahnen:
  `kaskade_beginn()` in `kosten.py` (Träger von `BL-45` und `BL-27`),
  `team_architekt_kaskade` und `team_bau_notiz` in `lib.sh` (`BL-34`), die
  Altlast-Kennzahl in `team-status.sh` und die drei pwsh-Gegenstücke.

  **Warum das schlimmer ist als ein Fehler:** In allen sechs Fällen ist „nichts
  gefunden" ein **gültiger** Wert — eine benannte Kaskade hat keine Nummer, ein
  frisches Projekt keine Plandatei. Eine Umbenennung hätte die Ableitungen also
  nicht kaputt gemacht, sondern **stumm gestellt**.

  Der Fix ist deshalb die **Toleranz**: Alle sechs Stellen erkennen beide
  Formen, `kosten.py` hält sie in `PLAN_PRAEFIXE` an einer Stelle (`BL-154`).
  Umbenannt ist erst danach, und nur in den **Vorlagen** — Bestandsprojekte
  behalten ihre Dateinamen, und die historischen Verweise im Kit-Archiv bleiben
  ausdrücklich stehen: Sie sind die Spur, und die Spur ist hier das Produkt.

  **Zweiter Fund in derselben Zeile, und er trifft schon heute:**
  `kaskade_beginn()` hatte auch den **Ordner** als Literal (`"plans"`), obwohl
  `TEAM_PLAN_ORDNER` im Interview abgefragt wird. **Jedes Projekt mit einem
  abweichenden Planordner hat `BL-45` und `BL-27` seither stumm.** Beide
  `team.config.*` exportieren den Wert jetzt, wie `TEAM_DOMAENEN` daneben.

  **Am Verhalten belegt, nicht nur am Quelltext:** vier Kombinationen aus
  Präfix und Ordner durch `kaskade_beginn` gefahren — gegen den alten Stand
  liefert genau **eine** einen Zeitstempel, die anderen drei `None`. Mit
  Gegenrichtung: Eine benannte Kaskade muss weiter `None` liefern.
  Regressionstest `test_bl202_plandatei_traegt_beide_praefixe.py`, 23 Fälle;
  gegen den alten Stand fallen 20.

- **`src/` + `tests/` als ausgelieferte Ordner-Defaults machten Reproducer-Tests
  in jedem paketgebundenen Stack unausführbar — und zwar stumm** (`BL-169`,
  gemeldet von `Feld E`). Die Vorgaben tragen, solange der Testläufer die
  Dateien am **Pfad** findet (pytest). Sie tragen nicht, sobald er sie am
  **Paket** findet: Dart/Flutter sammelt ausschließlich innerhalb des Pakets
  und unterhalb von `test/`; liegt das Paket unter `src/`, liegt `tests/`
  außerhalb davon. Dieselbe Bauart bei Cargo, Go und Gradle. **Die zweite
  Hälfte wiegt schwerer und ist vom Ordner unabhängig:** Der Läufer nimmt nur
  ein Namensmuster (`_test.dart`, `_test.go`) — die Kit-Konvention
  buchstabengetreu übertragen ergibt einen Namen, den er ignoriert.

  **Die Folge ist in beiden Hälften dieselbe und schlimmer als ein Fehler:**
  Franks regelkonform abgelegter Reproducer wird **nie ausgeführt**, der
  Smoke-Test bleibt **grün**, das Beutebuch zeigt einen Fund mit Reproducer —
  geprüft wird nichts. Getroffen wird ausschließlich der **Erstlauf**.

  **(1)** Beide Installer halten die Interview-Antwort `TECH_STACK` gegen den
  Testordner und melden den Widerspruch mit den üblichen Ordnern **und** dem
  Namensmuster. **Gemeldet, nicht repariert** — der Stack ist freie Prosa, und
  wer daraus Ordner umschreibt, rät; dieselbe Entscheidung wie in `BL-200`.
  **(2)** Für den unerkannten Stack steht die Kopplung jetzt im Kommentar am
  `TEAM_TEST_ORDNER` beider Konfigurationsvorlagen.

  **End-zu-end gefahren:** frische Installation mit dem Stack
  *„Flutter Dart sqlite"* — die Meldung erscheint mit `lib/`, `test/` und
  `<stichwort>_test.dart`. Und die Gegenrichtung: *„python3 tkinter sqlite"*
  und *„TypeScript React Vite"* erzeugen **null** Meldungen. Regressionstest
  `test_bl169_paketgebundener_stack.py`, 11 Fälle, alle elf fallen gegen den
  alten Stand. **Bewusst offen bleibt** die Gegenprobe am *Läufer* — sie
  braucht Dart, Cargo oder Go auf dem Wirt.

- **Von den drei Zahlen-Gattungen des READMEs prüfte `kit-test.ps1` nur zwei —
  die Dateizahl las es aus dem Installer-Log und druckte sie bloß** (`BL-208`,
  Kit-eigener Fund). `BL-198` Teil (3) hatte den README-Schritt auf die
  pwsh-Bahn gebracht und dort Testfälle und Testdateien geschlossen;
  `--dateien` kam in der Datei **nullmal** vor, in `kit-test.sh` dreimal.
  **Messbare Folge:** Die Dateizahl im README stand auf 169, während der
  Installer 175 schrieb — sechs Dateien lang veraltet, und der Selbsttest der
  anderen Bahn meldete in derselben Zeit grün. Die Gattung von `BL-145`,
  wieder aufgetaucht an der Stelle, die `BL-198` einen Tag zuvor geschlossen
  hatte.

  **(1)** `kit-test.ps1` hält die Zahl jetzt in einer Variablen und reicht sie
  an den Prüfer durch, mit Gegenprobe (verfälschte Dateizahl wird rot) — und
  mit dem Fall, den der Fix sonst selbst aufgestellt hätte: Ist die Zahl nicht
  lesbar, sagt der Schritt das **laut**, statt weniger zu prüfen und grün
  auszusehen.

  **(2)** Die Schlusszeile des Prüfers nennt jetzt den **Maßstab**, nicht nur
  die geprüften Gattungen: Gemessen wird an einer frischen **Installation**,
  nicht an der Kit-Ablage — und die beiden zählen verschieden. Die Differenz
  ist genau ein Fall: `test_kit_pruefer_ueberlebt_eine_cp1252_ausgabe` ist über
  `geteilt/kit-*.py` parametrisiert, und `geteilt/` gibt es in einer
  Installation nicht. Wer von Hand nachmisst, misst im Kit und liegt um eins
  daneben — genau so kam die falsche Zahl ins README. Mit Gegenrichtung: Bei
  einem Aufruf ohne Zahlen erscheint der Satz **nicht**.

  Regressionstest `test_bl208_dateizahl_auf_beiden_bahnen.py`, 7 Fälle; gegen
  den alten Stand fallen alle sieben. Der **end-zu-end**-Beleg der pwsh-Bahn
  braucht PowerShell 7 auf demselben Wirt und bleibt benannt offen.

- **Frank hatte keine Regel für eine schon vor ihm rote Suite — und stellte
  headless Rückfragen, die niemand liest** (`BL-205`, gemeldet von `Feld B`).
  Er hatte einen fertigen, nachweislich nicht-regressiven Diff; die Suite war
  rot, aber **unabhängig von ihm**. Seine Auflage *„Smoke-Test grün"* war
  **absolut** und kannte den Fall nicht — sie maß damit eine Eigenschaft der
  **Maschine** statt eine des Fixes und traf ausgerechnet den Lauf, in dem die
  Rolle richtig gearbeitet hat. Kostenpunkt: 2,7517 USD verworfen und im
  Folgeaufruf neu bezahlt.

  **(1)** `$SMOKE_SUFFIX` sagt jetzt, dass eine schon vorher rote Suite **kein
  Abbruchgrund** ist: Frank misst beide Stände und belegt, dass durch **seinen**
  Fix kein **neuer** Fehlschlag entsteht. Die Fähigkeit war da — er kennt
  seinen Ausgangs-Commit über `team_guard_begin` ohnehin, es fehlte nur die
  Auflage.

  **(2) Der dritte Ausgang.** Frank kannte zwei (Promise / kein Promise); für
  *„Hindernis, aber unterwegs einen echten neuen Fehler gefunden"* gab es
  keinen, und der Beifang endete im gitignorierten Log. Jetzt legt er dafür
  einen **neuen Fundblock mit Status `offen`** an und behebt ihn **nicht** —
  das bestätigt *Finder ist nicht Fixer*, statt es zu verletzen.

  **(3)** *„Es liest niemand mit"* steht jetzt in seinem Auftrag, samt dem, was
  stattdessen gilt: keine Rückfragen, belegbar entscheiden, das Entschiedene
  aufschreiben.

  **Wo es gelandet ist:** (1) in beiden Bibliotheken, (2) und (3) im
  **Auftragstext** beider Frank-Entrypoints — nicht im Briefing, das exakt auf
  dem harten 45-Zeilen-Limit liegt. Regressionstest
  `test_bl205_frank_kennt_die_schon_rote_suite.py`, 11 Fälle, darunter die
  Gegenrichtung, dass die ältere Vordergrund-Auflage in derselben Zeile
  **nicht** verdrängt wird. Gegen den alten Stand fallen 9 von 11.

- **Die Vorsorge gegen den vierten Ausgang fehlte im Briefing jeder Loop-Rolle
  — das Kit kannte ihn nur als Nachsorge** (`BL-201`, gemeldet von `Feld B`).
  `BL-41` erkennt den vierten Ausgang zuverlässig; die **vorbeugende** Auflage
  stand in der `CLAUDE.md`-Vorlage, also in einem Abschnitt, der der Rolle
  einleitend sagt, er betreffe größtenteils die Shell und nicht sie. Gemessen:
  Eine Suche nach `Vordergrund`, `Hintergrund`, `Wakeup`, `Monitor` oder `43`
  über die fünf Loop-Briefings lieferte **0 Treffer in allen fünf**.

  **(1)** Die Auflage steht jetzt in `rolle-ralph.md`, `rolle-axel.md`,
  `rolle-harry.md` und `rolle-marv.md` — mit **Grund** (headless, keine
  Benachrichtigung, das Log meldet trotzdem `subtype: success`), mit **Preis**
  (19,47 USD im Feld) und vor allem mit dem **Ausweg**: Dauert ein Lauf zu
  lange, wird das *Zeitlimit* auf `TEAM_SMOKE_TEST_TIMEOUT` gehoben, statt in
  den Hintergrund auszuweichen. Das ist die Naht zu `BL-207` — eine Auflage,
  die eine Rolle nicht einhalten **kann**, erzeugt genau das Verhalten, das sie
  verbieten soll.

  **Frank steht bewusst nicht dabei.** Er trägt die Auflage seit `BL-207`
  **wörtlich zur Laufzeit** in Schritt 1 seines Auftrags — genau weil er den
  Smoke-Test öfter fährt als Ralph —, und sein Briefing liegt **exakt** auf dem
  harten 45-Zeilen-Limit. Ein Briefing liegt in **jedem** Prompt seiner Rolle;
  ein Zusatz, der eine andere Zusicherung bricht, ist keiner. Ein eigener
  Testfall sichert die Ausnahme ab, sonst wäre sie ein Loch.

  **(2)** Die Nachsorge behauptet nicht mehr, als sie weiß. Die Meldung zum
  vierten Ausgang nennt jetzt das Log-Feld `result` — den einzigen Ort, an dem
  im Feld die Ursache wörtlich stand und den die Anleitung nirgends erwähnte.
  Und die Rot-Meldung der Selbstprüfung ist **relativiert**: *„Miss im
  VORDERGRUND nach, bevor du den Befund verwendest."* Ohne das liest sich ein
  Befund als sicher, der es nicht ist — im Feld meldete sie „Smoke-Test ist
  ROT" bei grünem Baum, und die anschließende Prüfreihenfolge bot zwei Zweige,
  die **beide** einen roten Baum voraussetzen; der zweite hätte eine fertige,
  bezahlte Stufe weggeworfen. Beides auf **beiden** Bahnen, mit
  Gleichstands-Fall.

  Regressionstest `test_bl201_vordergrund_auflage_in_allen_briefings.py`,
  23 Fälle; gegen den alten Stand fallen 21. Beim Bauen wäre fast eine andere
  Zusicherung gerissen — der erste Wurf hängte allen fünf Briefings einen
  13-zeiligen Absatz an und schob vier über das Zeilenlimit. Der Fall dagegen
  steht jetzt in der Datei.

- **Eine Sitzung ohne Closeout buchte ihre Kosten nicht — und ihr Ausfall war
  im Bericht baulich unsichtbar** (`BL-197`, gemeldet von `Feld E`). Das Ledger
  war in sich stimmig, `--ledger-pruefen` schwieg, `--budget` zeigte eine
  plausible Summe. Gemessen fehlten **43,90 USD** Abo-Gegenwert aus zwei
  regulären, produktiven Sitzungen **eines** Tages.

  **(1) Den stillen Fall laut gemacht.** `ledger_pruefen()` P1 stuft eine
  **nummerierte** Kaskade mit `ralph`-Zeile und ohne `architekt`-Zeile jetzt
  als **Warnung** statt als Hinweis ein. Das Argument ist wörtlich dasselbe,
  das `ralph-fehlt` schon trägt — dort *„gebaut wurde immer, wenn gesweept
  wurde"*, hier *„geplant wurde immer, wenn gebaut wurde"*. **Benannte**
  Kaskaden bleiben Hinweis (`post-20` ist eine Out-of-Loop-Fixserie ohne
  Aushärtung), dieselbe Unterscheidung und derselbe Grund wie in `BL-14`.

  **Warum die Schwere hier keine Beschriftungsfrage ist:** Der Kontostand zeigt
  auf **beiden** Bahnen ausschließlich `[WARNUNG]`-Zeilen. Ein Hinweis
  erschien dort nie — die Einstufung entscheidet zwischen *unsichtbar* und
  *sichtbar*, und genau das war der Fund.

  **Die Falle ist von Anfang an mitgebaut:** Ein unter einer älteren
  Kit-Fassung gewachsenes Ledger erzeugt **eine** gebündelte Warnung mit Zahl
  und namentlich genannten Kaskaden, nicht N dauerhaft unauflösbare. Eine
  Warnung, die immer erscheint, ist keine (`BL-14`).

  **(2) Den Auslöser dorthin gelegt, wo er entsteht.** Der Kostenabschluss der
  Sitzung hängt jetzt als **letzter, kopierfertiger Schritt** an der
  Scharfschalt-Sequenz — einer Pflicht-Ausgabe am Ende **jeder** Aushärtung.
  Damit hängt er an einem **Ereignis** statt an einer Erinnerung. Das ist der
  ganze Unterschied: Der Melder **hatte** die `BL-165`-Regel, zitierte sie
  wörtlich und hatte sie verstanden — sie griff trotzdem an einem Tag zweimal
  nicht, weil eine reine Aushärtungssitzung einfach *endet*. Zwei Befehle, weil
  der Betrag erst gemessen werden muss. Die `BL-165`-Regel wird ausdrücklich
  **nicht** ersetzt: Sie sagt das **Warum**, die Sequenz das **Wann**.

  Regressionstest `test_bl197_architekt_fehlt_ist_eine_warnung.py`, 13 Fälle,
  darunter die vier vom Eintrag wörtlich verlangten Gegenproben, jede einzeln
  zurückgedreht. Gegen den alten Stand fallen 4 von 10 Fällen in Teil (1) und
  3 von 3 in Teil (2); die übrigen sind die Gegenrichtungen und müssen
  beidseitig grün bleiben.

  **Vier bestehende Fälle mitgezogen** (`test_bl13` dreimal, `test_bl46`
  einmal): Ihre Fixtures trugen eine nummerierte Kaskade ohne Architekt-Zeile
  und behaupteten `rc == 0` nur nebenbei. Sie prüfen P2/P3 und bekommen die
  Zeile jetzt, damit sie das prüfen, was sie meinen.

- ⚠️ **Die Sperre galt nie bahnübergreifend — jetzt gilt sie, mit benannten
  Grenzen** (`BL-199`). Beide Bahnen liegen nach einer Installation im
  **selben** Arbeitsbaum (`BL-126`), und die Zusicherung heißt *„eine Pipeline
  zur Zeit"*, nicht *„eine je Bahn"*. Seit `BL-190` gibt es zwei
  Sperrartefakte, und die pwsh-Bahn kannte den Ordner der bash-Bahn an **drei**
  Stellen nicht: `lib.psm1`, `entry/team-status.ps1`, `install.ps1`. Ein
  bash-Lauf auf einer Windows-Maschine war für alle drei unsichtbar — der
  Kontostand meldete `idle`, und ein `--update` lief in genau den Schaden
  hinein, gegen den `BL-10` gebaut wurde.

  **Der naheliegende Fix hätte die Zusicherung abgeschafft statt sie
  herzustellen:** Die hinterlegte `pid` ist eine MSYS-PID aus einem eigenen
  Prozessraum — gemessen meldete Git-Bash `$$` = 15946, während
  `Get-Process -Id 15946` zeitgleich nichts fand. Ein `Get-Process` darauf
  hätte **jede** gehaltene bash-Sperre als verwaist eingestuft.

  **Gebaut ist deshalb, was sich nachmessen ließ.** Die bash-Bahn legt neben
  `pid` auch `winpid` ab (`/proc/<pid>/winpid`); PowerShell findet den Prozess
  darüber, Hin- und Rückweg am 2026-08-28 nachgemessen. Die Gegenrichtung fiel
  dabei mit ab: Ein Schreib-Öffnen von `.team-loop.lock` scheitert unter
  Windows mit *„Device or resource busy"*, solange die pwsh-Bahn sie hält —
  `flock` sieht das nicht, das Betriebssystem schon. Damit sehen sich beide
  Bahnen, **ohne** dass `FileShare::None` aufgegeben wird.

  `team_pipeline_laeuft` hat jetzt **drei** Zustände (0 läuft / 1 nicht /
  2 unklar) und existiert erstmals auch auf der pwsh-Bahn. Was Vorsicht heißt,
  entscheidet der Aufrufer: Der `BL-10`-Schutz **bricht ab** (ein zu Unrecht
  abgelehntes Update kostet einen Satz, ein zu Unrecht erlaubtes hat im Feld
  einen Lauf gestoppt), der Statusbericht sagt **„unbekannt"** — ein
  dauerhaftes „läuft gerade" wäre dort eine Falschaussage.

  **Und was NICHT gilt, steht in `doku/anhang-a.md`:** Unter Linux setzt .NET
  `FileShare::None` nicht durch und `flock` ist kooperativ; bahnübergreifend
  hält dort keine der beiden Proben. Die stillste Hälfte des Problems war die
  falsche Erwartung.

- ⚠️ **Der README-Wächter meldete „alle Zahlen sind gemessen", ohne eine
  einzige gemessen zu haben** (`BL-198`). Zwei Zahlen im README behaupten
  dasselbe über dasselbe Kit und wurden von niemandem geprüft: die Spanne
  `BL-1`…`BL-<N>` und die Zahl der Archiv-Einträge. Eingetreten, nicht
  vermutet: Am 2026-08-26 kam `BL-196` dazu, das README nannte weiter `BL-195`,
  und alle drei Doku-Wächter blieben grün.

  `kit-readme-pruefen.py` misst beide jetzt **selbst** aus dem Repo — der
  Backlog des Kits wird nicht mitinstalliert, ein Aufrufer müsste ihn sonst
  ableiten und könnte es anders. Geprüft wird die **Gattung**: Die Spanne
  erkennt man an ihrem Anfang (`BL-1`…), damit ein Feldbeleg wie
  `BL-158`…`BL-168` nicht mitgemeldet wird (`BL-180`). **Beim ersten Lauf hat
  der Wächter drei veraltete Stellen gefunden** (199 / 153 / 146 statt 207) —
  der Beleg für den Eintrag, gefunden von der Mechanik statt von Hand.

  **Die schärfere Hälfte war die Schlusszeile.** Sie stand unbedingt da, auch
  bei einem Aufruf ohne Argumente, bei dem keine einzige Zahlenprüfung lief —
  die Gattung von `BL-145`: zwei Aufrufwege, verschieden viel Zusicherung,
  dasselbe Grün. Jetzt nennt sie die gemessenen Gattungen beim Namen und sagt
  ausdrücklich *„KEINE Zahl geprüft"*, wenn keine lief. Dazu prüft
  **`kit-test.ps1`** das README als eigener Schritt (5/9), mit vier
  Gegenproben — bis dahin hing die Aktualität dieser Zahlen an einem Lauf, den
  auf einer pwsh-Maschine niemand fahren kann.

  **Und eine Lehre aus dem eigenen Bau**, im vollen Suite-Lauf zugestoßen: Der
  erste Wurf prüfte die zwei Zahlen **unbedingt** — also auch dann, wenn
  `--readme` gar nicht auf das README des Kits zeigt. Das tut es regelmäßig:
  Beide Selbsttests fahren ihre Gegenproben an einer **Kopie**, `BL-180` an
  einem Fixture aus zwei Zeilen. Dort ist eine fehlende Kit-Zahl der Normalfall,
  und der Wächter schlug an einer **richtigen** Datei rot an — genau die Bauart,
  die `BL-180` abgestellt hatte, ohne Absicht wiederhergestellt. Getrennt sind
  jetzt die zwei Hälften: Ein falscher **Wert** ist überall rot, das
  **Einfordern** einer fehlenden Zahl gilt nur für `KIT/README.md`. `pruefe_zahlen`
  gibt dafür zurück, wie viele Treffer es sah — sonst führte die Erfolgszeile
  eine Zahl als *gemessen* auf, die in der geprüften Datei nie stand.

- ⚠️ **Ein `--update` trug neue Konfigurationswerte nicht nach — und lieferte
  damit Fixes aus, die es im selben Zug wieder aufhob** (`BL-200`, gemeldet von
  `Feld B`). Der Grundsatz *„`--update` fasst `team.config.*` nicht an"* ist
  richtig; es fehlte der Schritt, der die **Schlüsselmenge** abgleicht. Gemessen
  im Feld: Nach dem Update fehlten in `team.config.ps1` **vier** Werte, die die
  Vorlage inzwischen setzt. `TEAM_MELDUNG_TOOL` (`BL-182`) ist dabei **hart** —
  `Team-Werkzeug ''` läuft in `& $null` und bricht ab, für jedes Verb des
  Rückkanals. Das Update hat den Fix also ausgeliefert und den Fehler mit
  wörtlich derselben Meldung wiederhergestellt, nur eine Zeile tiefer.

  Beide Installer haben jetzt einen `Konfig-Abgleich`: Er nennt die fehlenden
  Werte **namentlich** und stellt die Zeile aus der **Vorlage** daneben; steht
  darin noch ein Platzhalter, sagt er das. **Gemeldet, nicht repariert** — der
  Installer kennt die Werte dieses Projekts nicht, und `TEAM_KIT_PFAD` ist
  Maschinensache. Ein Wert, der ohne Inhalt hart abbricht, bekommt einen
  **roten** Befund statt eines gelben Hinweises; erkannt an der **Gattung**
  (`*_TOOL` — eine leere Werkzeugzeile läuft in einen Aufruf ohne Programm) und
  nicht an einer Namensliste.

  Dazu der Riegel für den **nächsten** Wert: Was die Bibliothek liest, ohne
  einen eigenen Rückfall zu setzen, steht in der Vorlagen-Konfiguration — und
  die Schlüsselmengen beider Bahnen sind deckungsgleich, bis auf zwei
  Ausnahmen, die **namentlich mit Grund** festgehalten sind (`TEAM_PYTHON` nur
  bash, `TEAM_MELDUNG_TOOL` nur pwsh — beides folgt daraus, dass PowerShell
  eine Zeichenkette als *ein* Argument übergibt). `BL-126` sicherte bisher nur,
  dass beide Dateien **geschrieben** werden, nicht, dass sie dasselbe
  **setzen**.

- **Die Abgleichsablage hat jetzt ein benanntes Ende** (`BL-196`, Teile 1
  und 2). Beide Installer rendern die Kit-Fassung abweichender Dateien in ein
  Wegwerf-Verzeichnis und ließen es stehen — richtig, damit der Vergleich noch
  läuft, aber **kein Satz sagte, dass es danach entbehrlich ist**. Gemessen:
  elf solcher Verzeichnisse in `%TEMP%` nach einem Arbeitstag. Kein
  Platzproblem, ein Ordnungsproblem — ein Verzeichnis, dessen Lebensdauer
  niemand benennt, wird entweder nie gelöscht oder im falschen Moment.

  Der Hinweis sagt jetzt, dass es eine **Kopie zum Nachlesen** im Temp-Bereich
  ist, und stellt den Löschbefehl kopierfertig daneben — in der Schreibweise
  **ihrer** Bahn, denn ein `rm -rf`, das Windows nicht kennt, wäre die Bauart
  `BL-44` ein zweites Mal. `kit-test.ps1` räumt seine eigenen Ablagen weg wie
  `kit-test.sh`, mit derselben Schranke gegen einen unerwarteten Pfad und mit
  der Gegenrichtung: Erkennt der Lauf **keine** Ablage, fällt der Schritt rot,
  statt still nichts zu tun und grün auszusehen. Teil 3 des Eintrags (der
  Installer entfernt beim nächsten Update die Ablage des vorigen) ist bewusst
  **nicht** gebaut — der Eintrag selbst nennt ihn nachrangig.

- ⚠️ **Der Commit-Block des Red-Team-Sweeps umging den Fremdfilter — fremde
  untracked Dateien im Testordner wurden unter der Sweep-Botschaft
  mitcommittet** (`BL-206`, gemeldet von `Feld B`). Beide Bahnen stagten am
  Ende des Sweeps `git add <beutebuch> <testordner>` **blanko**, und `git add`
  auf einen Ordner nimmt **jede** untracked Datei darin mit. Sie landete damit
  unter *„docs(beute): Marv-Sweep … — 1 neuer Fund"*: unter einer
  Urheberschaft, die nicht stimmt.

  **Das war eine Auslassung, kein Entwurf.** `team_guard_verify` und
  `team_rollback_rolle` rufen beide `team_fremd_ausfiltern`; der Commit-Block
  war die **dritte** Stelle mit derselben Zuständigkeit und die einzige ohne
  den Filter — wörtlich die Bauform von `BL-114`, wo der `git clean`
  eingeschränkt war und das `git reset --hard` daneben nicht. Zwei Stellen
  wurden nachgezogen, diese nicht.

  Neu ist `team_eigene_pfade` in **beiden** Bibliotheken: Sie löst die
  Pathspecs mit `--untracked-files=all` bis zur **Datei** auf (ein blanko
  gestagter untracked Ordner wäre wieder derselbe Fehler), schickt sie durch
  denselben Fremdfilter und **meldet auf stderr namentlich**, was sie
  ausgelassen hat. Ein stilles Auslassen wäre die Fehlerrichtung von `BL-160`.
  Der Sweep staged danach namentlich.

  **Der Regressionstest fährt beide Richtungen**, und die zweite ist die
  eigentliche Absicherung: Der Sweep **soll** Reproducer und Beutebuch-Zeilen
  committen — sonst wird der Fix grün, indem gar nichts mehr committet wird.
  Gegenprobe gefahren: gegen den alten Stand fallen die Fälle, gegen den neuen
  laufen sie.

  **Befund 2 der Meldung bleibt offen und liegt als Frage bei:** Ein Pfad, den
  es beim Rollenstart nicht gab, fällt im Rollback **immer** in den
  Lösch-Zweig — auch wenn er inzwischen committet ist. Solange das so ist,
  steht die Handregel in `bootstrap/TEAM.md`: *Während ein Lauf läuft, gehört
  Handarbeit nicht in diesen Arbeitsbaum.* Sie gehört in die **Vorlage** und
  nicht ins Feld, weil `--update` die Datei neu schreibt (`BL-58`) — eine nur
  lokal notierte Regel wäre beim nächsten Update still weg.

- ⚠️ **Die Auflage „Smoke-Test im Vordergrund" war nicht erfüllbar, sobald die
  Suite länger lief als die Vordergrundgrenze des Werkzeugs — und die
  `BL-41`-Selbstprüfung stellte dann einen ZWEITEN Testlauf daneben**
  (`BL-207`, gemeldet von `Feld B`). Gemessen, nicht vermutet: Suite dort
  149–220 s gegen eine 120-s-Wand; in **einem** Lauf dreimal in den vierten
  Ausgang (Ralph einmal, Frank zweimal), zusammen **4,9480 USD** = 32 % der
  Rollenkosten. Franks beide Versuche wurden per Rollback verworfen und als
  Fehlversuche gezählt, obwohl der Fix inhaltlich fertig war.

  **`BL-201` hatte dieselbe Bauform zweimal mit einer schärferen Auflage
  beantwortet.** Dies ist der Beleg, dass Schärfe nicht hilft: Es ist kein
  Disziplinproblem. **Eine Auflage, die die Rolle nicht einhalten *kann*,
  erzeugt genau das Verhalten, das sie verbieten soll.** Die Antwort ist
  deshalb eine **Zahl** — `TEAM_SMOKE_TEST_TIMEOUT` (Default **600 s**, in
  beiden `team.config.*`, mit Bibliotheks-Default, damit ein bestehendes
  Projekt sie beim Update nicht als Leerwert bekommt, `BL-200`). Sie steht im
  **Prompt**: in `SMOKE_ZEILE` (Ralph) **und in `SMOKE_SUFFIX`**, dem
  einzigen, was Frank über den Smoke-Test liest. Frank war härter betroffen —
  von 28 Läufen endeten 10 ohne Promise, bei neun stand das Warten auf einen
  Hintergrundlauf wörtlich im Log-Feld `result` (10,7249 USD an einem Tag), und
  bei ihm zählt der vierte Ausgang zusätzlich als Fehlversuch und eskaliert ab
  dem dritten an **Axel**.

  **Der zweite Schaden war der gefährlichere.** Ralphs Hintergrund-pytest lief
  noch, als die Selbstprüfung ihren eigenen startete; zwei gleichzeitige Läufe
  kollidieren. Sie meldete **ROT** für einen Baum, der allein gefahren grün war
  (`199 passed`, im Closeout nachgemessen) — und schickte den Menschen per
  `BL-61`-Text ausdrücklich zur Ursachensuche im Testaufbau. Wer ihr geglaubt
  und die Stufe neu gebaut hätte, hätte 2,36 USD bezahlte, fertige Arbeit
  weggeworfen. `team_smoke_parallel_lauf` erkennt jetzt einen laufenden
  Verifikationslauf an der Prozesstabelle (`Win32_Process` bzw. `ps -eo args=`)
  und meldet **UNBEKANNT statt ROT**, ohne den `BL-61`-Text — und **ohne** den
  zweiten Lauf überhaupt zu starten. Die gefundene Kommandozeile steht in der
  Meldung, damit ein Fehlalarm in einem Blick als solcher erkennbar ist. Ist
  die Prozesstabelle nicht auswertbar (MSYS-`ps` kennt kein `-o`), bleibt es
  beim bisherigen Verhalten: **lieber keine Erkennung als eine falsche.**

  **Beide Gegenrichtungen sind Test**, sonst würde der Fix grün, indem die
  Selbstprüfung gar nichts mehr prüft: Ein wirklich roter Baum bleibt rot
  (mitsamt `BL-61`), ein grüner wird weiterhin automatisch quittiert.

- ⚠️ **Fehlte `flock`, meldete die bash-Bahn einen Sperrkonflikt, den es nicht
  gab — jetzt gibt es einen Ersatz** (`BL-190`). `team_lock()` entschied an
  **einer** Bedingung über **zwei** Fehlerklassen: Ein fehlendes Programm
  lieferte denselben Nicht-Null-Status wie eine belegte Sperre. Unter **Git for
  Windows** gibt es `flock` nicht — es gehört nicht zum MSYS2-Kern, den Git
  mitliefert —, und dort brach damit **jede** Rolle der bash-Bahn sofort ab,
  mit der Meldung *„Eine andere T.E.A.M.-Pipeline läuft bereits"*. Wer ihr
  folgte, suchte einen zweiten Lauf, killte Prozesse oder löschte die
  Lock-Datei; nichts davon half, weil die Datei nie das Problem war. Dieselbe
  Fehlerklassen-Verwechslung wie `BL-173` (ein PATH-Problem als Auth-Fehler).

  **Zwei Verfahren, ein Versprechen.** `team_lock` fragt jetzt **vor** dem
  Sperrversuch, ob `flock` auflösbar ist. Ist es da, bleibt alles wie bisher.
  Fehlt es, sagt das Kit das **einmal** an — mit dem Werkzeug beim Namen — und
  nimmt einen **Sperrordner** (`.team-loop.lock.d`): `mkdir` ist auf jedem
  POSIX-Dateisystem und unter MSYS **atomar**, Prüfen und Anlegen sind ein
  Schritt. Damit bleibt die Zusicherung *„eine Pipeline zur Zeit"* **erhalten**,
  statt gegen eine Meldung getauscht zu werden — zwei Rollen gleichzeitig im
  selben Arbeitsbaum sind der Schaden, den `BL-12` teuer belegt hat.

  **Die Leiche ist mitgebaut**, und ohne sie wäre der Fix ein Rückschritt: Der
  Ordner trägt die **PID**. Ist der Prozess tot, gilt die Sperre als verwaist
  und wird übernommen — **still**, denn ein toter Prozess hält nichts. Ohne
  diesen Teil hätte man einen Fehlalarm gegen einen **dauerhaften** getauscht.
  Dazu `team_unlock()` (Gleichstand mit der pwsh-Bahn), das **nur** freigibt,
  was der eigene Prozess hält, und ein `EXIT`-Trap, der nur gesetzt wird, wenn
  `EXIT` noch frei ist — ein `trap … EXIT` aus einer Bibliothek überschriebe
  sonst still, was das aufrufende Skript dort hängen hat.

  **Beide Gegenproben des Eintrags sind gefahren.** Zwei Läufe in derselben
  Ablage: Der zweite wird abgewiesen, **auf einer Maschine ohne `flock`**. Ein
  Lauf ohne `flock` und ohne gehaltene Sperre erzeugt **genau eine** Meldung,
  die das Werkzeug nennt, und **keine** über eine fremde Pipeline. Mit dem alten
  `team_lock` reproduziert sich der Feldfall wörtlich. **Zwölf Gegenproben,
  jede greift** (20 Fälle im Test). `.team-loop.lock.d/` steht
  im `.gitignore`-Fragment — das Muster `.team-loop.lock` deckt den Ordner
  **nicht** ab.

  **Der Eintrag ist eine Gattung, keine Stelle** (`BL-154`), und das fiel erst
  beim Bauen auf: Die Frage *„läuft gerade eine Pipeline?"* steht an **drei**
  Orten, und alle drei fragten `flock` — in **entgegengesetzte** Richtungen
  falsch. `install.sh` las vor jedem `--update` ein fehlendes Programm als
  *„gehalten"* und brach ab, sobald die Lock-Datei überhaupt existierte (derselbe
  Defekt wie in `team_lock`, seit `BL-10` an zweiter Stelle). `team-status.sh`
  hatte `command -v` davor und hätte ab jetzt **„idle"** gemeldet, während der
  Ersatzweg sperrt — ein Schaden, den erst die Reparatur erzeugt hätte. Beide
  fragen jetzt **beide** Mechaniken (`team_pipeline_laeuft()`), und eine
  **verwaiste** Sperre gilt dort ausdrücklich nicht als laufende Pipeline.

  **Was der Ersatz ausdrücklich NICHT abdeckt:** Er greift, wenn `flock`
  **fehlt** — nicht, wenn es **da ist und nicht hält** (Netz- oder
  Windows-Laufwerk, WSL 1). Dafür steht die Zwei-Prozess-Probe in
  `kit-einrichten.sh` weiterhin als **Fehler** da. Die Diagnosetexte sind
  mitgezogen: Auf Windows ist der fehlende `flock` jetzt ein **grüner** Befund,
  der den Ersatzweg nennt; auf Linux ist aus dem Fehler eine **Warnung**
  geworden. `doku/einrichtung.md`, `doku/anhang-a.md` und das README sagen
  jetzt „bevorzugter Weg“ statt „Voraussetzung“.

  **Warum die Fälle an Einzelfunktionen hängen:** Ob `flock` da ist, ist eine
  Eigenschaft der **Maschine**. Ein Test, der nur `team_lock` fährt, prüft unter
  Linux ausschliesslich den einen Zweig und unter Windows ausschliesslich den
  anderen — auf beiden wäre er grün, und die jeweils andere Hälfte bliebe
  unbelegt. Das ist die Doppelbahn-Drift, die `BL-131` und `BL-145` teuer
  bezahlt haben.

- ⚠️ **`kit-test.ps1` fuhr 6 von 11 Schritten und 15 von 127 Einzelprüfungen —
  jetzt 8 Schritte und 58 Prüfungen** (`BL-145`). Der Fix zu `BL-136` galt als
  *„kit-test.ps1 alle Schritte grün"* nachgewiesen. Er war es auch — nur prüfte
  dieses Skript den Fall gar nicht, an dem er zerbrach: Der **bash**-Selbsttest
  war rot, während der Nachweis der **pwsh**-Bahn grün meldete, vier Commits
  lang unbemerkt (`BL-144`).

  Nachgezogen sind die drei Schritte, die der Eintrag nach **Wirkung** ordnet:
  Schritt 6 auf den Umfang der bash-Fassung (`.gitignore`/`.gitattributes`
  gegen die Vorlage, samt der Gegenprobe, dass ein **vollständiges** Fragment
  schweigt — dort saß `BL-136`), Schritt 7 neu für die **Bahn-Abwahl** (auf
  Windows ist die einbahnige Ablage der Normalfall, und `BL-129`s Zusicherung
  galt hier unbelegt), Schritt 5 neu für die Suite unter angepasster
  Konfiguration. Schritt 3 nimmt jetzt `__pycache__` aus, wie die bash-Fassung.

  **Was er weiterhin nicht prüft, sagt er selbst** — Regel-Inventar, Einzug in
  eine gewachsene Codebasis, Einrichtungsroutine.

  **Die Gegenprobe, die den Eintrag erst gültig macht, ist gefahren:** Der
  `BL-136`-Fix zurückgedreht — „Block vorhanden" gilt wieder als
  „vollständig" — lässt `kit-test.ps1` in Schritt 6 mit **fünf** roten
  Prüfungen und **Exit 1** enden. Genau das hat er am 2026-08-21 nicht getan.

  **Zwei Funde beim Bauen.** `PruefungenSoll` stand auf 15, gefahren wurden
  längst 19 — ein früherer Commit hatte vier Prüfungen ergänzt und die
  Sollzahl nicht nachgezogen; der Selbsttest wäre am Schluss rot geworden, und
  niemand hat es gemerkt, weil ihn niemand fährt. Und ein Testfall hängte
  seinen Übersprung am **Dateinamen**: In einer Installation liegt dort der
  Backlog des **Projekts**, und der Fall wurde rot statt übersprungen.

  **`BL-145` und `BL-195` gehören zusammen:** Der eine macht den
  pwsh-Selbsttest **aussagekräftig**, der andere **bezahlbar**. Ohne den
  Laufzeit-Fix wäre dieser Nachweis nicht zu führen gewesen.

- **Der Selbsttest fuhr dieselbe Suite neunmal — jetzt viermal** (`BL-195`).
  Beide Installer fahren am Ende ihres Laufs die volle Suite. Bei einer
  **Erstinstallation** ist das genau richtig: Der Anwender soll erfahren, ob
  das, was da eingezogen ist, auf seiner Maschine läuft. Im **Selbsttest des
  Kits** ist derselbe Lauf eine Wiederholung — dort ist der Installer kein
  Ereignis, sondern ein Werkzeug, das mehrfach betätigt wird.

  **Gemessen, nicht geschätzt:** 19:20 je Durchgang in der installierten
  Ablage. Neun Durchgänge ergaben rund 2 h 55 min reine Suite-Zeit, davon
  etwa zwei Stunden Wiederholung. Der Lauf dauert jetzt **1 h 01 min**.

  **Warum das mehr ist als Wartezeit:** Ein Nachweis, der einen halben
  Arbeitstag kostet, wird nicht gefahren — und ein Selbsttest, den niemand
  fährt, ist genau der Zustand, den `BL-145` behebt. `BL-136`/`BL-144` blieben
  vier Commits lang unbemerkt, weil der teure Nachweis unterblieb.

  Neu ist deshalb ein Schalter (`--ohne-selbsttest` / `-OhneSelbsttest`), den
  **nur der Selbsttest** setzt. Die Voreinstellung bleibt **fahren**, und der
  Übersprung ist **laut**: Er sagt an jeder Stelle, dass hier eine Probe
  **fehlt** und nicht eine bestanden wurde.

  **Zwei Grenzen sind ausdrücklich gezogen.** Der **erste** Installer-Aufruf
  jeder Bahn behält seinen Regressionslauf — dort hängt `BL-127`, und ein
  Laufzeit-Schalter darf eine Zusicherung nicht aushebeln, nur eine
  Wiederholung abstellen. Und `kit-test.ps1` weist am Ende aus, wie viele
  Durchgänge er wirklich gefahren hat; die Zahl steht neben `PruefungenSoll`
  und ist dieselbe Sorte Absturzschutz.

  **Ein Fund im selben Zug:** Die `BL-127`-Prüfung — *hat der Installer seine
  Regressionstests wirklich gefahren?* — gab es auf der **pwsh-Bahn gar
  nicht**. Sie ist jetzt da.

- **Der Feldfall zu `zitat_lint` ist nachgestellt und nachgemessen**
  (`BL-192`, gemeldet von `Feld E` gegen 2.13.0). Ein Beutebuch-Fundblock ist
  eine Markdown-Liste **ohne** Leerzeile und damit **ein** Absatz; absatzweise
  gelesen lag die auslösende Zukunftswendung — ein wörtliches Regelzitat — im
  selben Fenster wie eine Nummer 27 Zeilen weiter unten. Der Befund war
  **unabtragbar**, und der Schaden war nicht die eine Zeile, sondern die
  Gewöhnung: Ein Lint, der immer denselben unbehebbaren Befund meldet, erzieht
  dazu, seinen Exit-Code zu überlesen.

  **Behoben hatte das `BL-184` am selben Tag** — `SATZ_RE` trennt an neuen
  Markdown-Listenpunkten, also genau die Variante, die der Melder als die
  genauere vorschlägt. Nachgemessen statt behauptet: Der gemeldete Block läuft
  gegen die heutige Fassung auf **Exit 0**, gegen die von 2.13.0 auf **Exit 3**.
  Er steht jetzt als eigener Regressionsfall in der Suite.

- **Das Closeout-Briefing nennt jetzt die zweite Architekten-Sitzung**
  (`BL-193`, gemeldet von `Feld E`). „Meine eigene Sitzung" sind **zwei** —
  die Aushärtung der Kaskade und der Closeout —, und `sitzung-messen
  --projekt .` liest nur die letzte. Im Feld fehlten dadurch **10,65 USD**,
  **39 %** der Architektenkosten einer Kaskade, und **nichts meldet die
  Lücke**: Das Ledger ist stimmig, `--ledger-pruefen` schweigt mangels Rohlog,
  `--budget` zeigt eine plausible Summe.

  `BL-165` hatte die **Vorbeugung** gebracht (eine reine Planungssitzung bucht
  selbst). Die hilft aber nur, wer **vor** der Aushärtung steht; wer beim
  Closeout steht, braucht den **Rückweg**. Der steht jetzt dort — messen über
  den **Pfad**, buchen mit `--addieren` —, samt der Gegenrichtung: Wurde die
  Aushärtung schon gebucht, darf sie **nicht** ein zweites Mal drauf
  (`BL-116`). **Offen bleibt** der maschinelle Lückenfinder; er verlangt die
  Transkript-ID in der Ledger-Zeile und damit eine Formatänderung.

- ⚠️ **Drei rote Fälle in jeder Installation auf einem POSIX-Wirt — der Fix zu
  `BL-186` war nur auf der Maschine grün, auf der er entstand** (`BL-191`, aus
  `Feld E`). `projekt_ordnername()` bildete den Ordnernamen der Agenten-CLI mit
  `voll.replace(os.sep, "-")` — und `os.sep` ist der Trenner des **Wirts**,
  nicht der des übergebenen Pfades. Unter Windows ist das der Backslash, dort
  waren alle elf Fälle grün; auf jedem POSIX-Wirt blieb der Backslash eines
  Windows-Pfades stehen.

  Gefallen sind ausgerechnet die drei Fälle, die die Funktion als *„auf JEDEM
  Wirt prüfbar"* ausweisen — die Bauart, die `BL-186` überhaupt erst
  eingeführt hat. **Das ist die Gattung `BL-145` an ihrer eigenen
  Gegenmaßnahme.** Beide Trenner stehen jetzt wörtlich da: Die Funktion bildet
  einen **fremden** Namen nach und darf den eigenen Wirt gar nicht befragen.

  **Nicht betroffen war die Messung selbst** — ein Projektpfad auf einem
  Linux-Wirt trägt keinen Backslash. Der Schaden war die rote Suite, und zwar
  an der Stelle, an der ein Betreiber entscheidet, ob er dem Kit glaubt.

- ⚠️ **Zwei Prüfungen setzten Python voraus und machten damit jedes Projekt
  rot, das die Vorlage sauber auf seine Sprache gezogen hat** (`BL-171`, aus
  `Feld E` — Dart/Flutter, seit dem 2026-08-23 gemeldet und dort als Sockel
  von sieben roten Fällen bekannt). In der **Kit**-Ablage prüfen beide
  gegen Vorlagen, die dem Kit gehören; in einer **installierten** Ablage
  prüfen dieselben Zeilen gegen `CLAUDE.md` und `plans/beutebuch.md` des
  Projekts.

  `test_bl15` verlangte einen Pfad auf `.py` — die regelkonforme Zeile
  `` `test/hm<nr>_<stichwort>_test.dart` `` fiel durch. Für die Mechanik trägt
  die Endung nichts bei: `DATEI_RE` verlangt ohnehin eine, und
  `team_reproducer_liegt_vor` fragt das Dateisystem, nicht den Interpreter.
  Geprüft wird jetzt der **Ordner**, nicht die **Sprache**.

  `test_bl28` verlangte das Literal `strict=True` in der Regeldatei des
  Projekts. Getroffen hat es eine Anpassung, die die Regel **verschärft**:
  Dart kennt keine strikte Fehlschlag-Erwartung, sein Test-Paket bietet allein
  `skip:` — genau den in beide Richtungen stummen Marker, den `BL-22`
  verbietet; die Regel dort verzichtet deshalb auf den roten Reproducer und
  reserviert nur den Dateinamen. Die Prüfung trennt jetzt: Die **Kit-Fassung**
  liefert weiterhin die konkrete Schreibweise aus (sie ist ein Beispiel, das
  jemand abtippt), die **Regeldatei eines Projekts** muss den *Begriff*
  tragen. Was sie weiterhin fängt, ist der Fund von `BL-22`: die ersatzlos
  verschwundene Zeile.

  **Warum das die teure Richtung ist:** Wer eine Regel sauber übersetzt und
  dafür rot wird, übersetzt beim nächsten Mal nicht mehr — er schaltet den
  Test ab. **Warum der Selbsttest es nicht findet:** `kit-test.sh` fährt zwei
  Konfigurationen, aber beide bleiben Python; variiert werden Ordner, nicht
  Sprachen. Das ist als `BL-194` festgehalten.

  **Der geteilte Fix mit `BL-169` war nicht nötig:** Das Namensmuster des
  Reproducers gehört weiterhin in die Konfiguration (dort offen), die
  Selbsttests brauchen es aber nicht — sie brauchten nie die Endung, sondern
  den **Ordner**, und der steht seit jeher in `TEAM_TEST_ORDNER`.

- **Die `SyntaxWarning`, die in jedem Feld-Log dieser Suite stand, ist weg.**
  `test_bl130_harnisch_plattformannahmen.py` **zitiert** in seinem Docstring
  ein Regex (`\s`) — seit Python 3.12 ist das eine `SyntaxWarning` bei jedem
  Import. Der Docstring ist jetzt roh. Eine Warnung, die immer da ist, wird
  nicht mehr gelesen; die nächste echte geht darin unter.

- **Der Prompt-Gleichstand ist jetzt am LAUF bewiesen, nicht nur am Quelltext**
  (`BL-117`). [`test_bl112`](geteilt/tests/test_bl112_prompt_gleichstand.py)
  vergleicht die **Prosa** beider Bahnen, nachdem jede Variableneinsetzung ein
  Platzhalter geworden ist. Der Eintrag benannte die Lücke wörtlich: *„Setzen
  die beiden Bahnen in denselben Platzhalter VERSCHIEDENE WERTE ein … sind die
  Prompts verschieden und der Test bleibt grün."*

  Ein Stub tritt jetzt an die Stelle der CLI und schreibt sein `-p`-Argument in
  eine Datei; **jede Rolle läuft einmal je Bahn** im selben Wegwerf-Projekt,
  und die zwei Prompts werden zeichenweise verglichen. Eingehängt wird der
  Stub über `TEAM_CLAUDE_BIN` — der Weg, den `BL-173` am selben Tag geschaffen
  hat. **Die Ausnahmeliste aus `BL-112` wird mitbenutzt, nicht nachgebaut:**
  zwei Listen wären zwei Orte, an denen Drift verschwinden kann.

  **Ergebnis der ersten Messung:** alle vier Rollen zeichengleich — es lag
  keine Drift vor. Die Gegenprobe ist gefahren und fällt in beide Richtungen:
  ein abweichend vorbelegter Wert in **einer** Konfiguration (4 von 5 Fällen),
  ein Prosa-Wort nur in der pwsh-Fassung (2 Fälle), und ein Stub, der nichts
  mehr fängt (**alle 5** — ein Vergleich zweier leerer Zeichenketten wäre
  grün und damit die teuerste Bauform eines Tests).

- ⚠️ **Die einzige Abhilfe, die das Kit für die Ausführungsrichtlinie nannte,
  ist die eine, die gegen eine Gruppenrichtlinie nicht gewinnen kann**
  (`BL-189`, aus dem Feld). Die Rangfolge der Bereiche lautet `MachinePolicy >
  UserPolicy > Process > CurrentUser > LocalMachine` — **`CurrentUser` ist der
  zweitniedrigste.** Auf einer domänenverwalteten Maschine setzt
  `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` seinen Bereich zwar,
  ändert am effektiven Wert **nichts** und quittiert mit `PermissionDenied` /
  `ExecutionPolicyOverride`.

  **Der Schaden war eine Schleife:** Das Werkzeug sagt „tu X", X meldet rot,
  das Werkzeug sagt wieder „tu X". Ausgerechnet die Diagnose-Sorgfalt, die das
  Kit im `:keinpwsh`-Zweig jedes `.cmd`-Aufrufers betreibt („Das ist KEIN
  Fehler des Kits"), fehlte hier.

  `kit-einrichten.ps1` gibt jetzt `Get-ExecutionPolicy -List` mit aus und
  unterscheidet die beiden Lagen — bei einem harten Wert aus der
  Gruppenrichtlinie lautet die Abhilfe **„das entscheidet die IT"**, samt dem
  Bereich, aus dem er kommt. Ohne Gruppenrichtlinie bleibt die alte Auskunft
  unverändert: Dort **ist** sie ausführbar.

  Dasselbe in `doku/einrichtung.md`, und dort steht `Get-ExecutionPolicy
  -List` jetzt **vor** dem Setz-Befehl. Grund ist die harmlose Gegenrichtung:
  Steht die Richtlinie per GPO auf `Unrestricted`, läuft alles — aber der
  Setz-Befehl wirft trotzdem eine rote Wand. Wer der Doku folgte, bekam einen
  Fehler beim Befolgen einer Anweisung, die er gar nicht gebraucht hätte.

  **Ausdrücklich nicht aufgenommen:** ein Umgehungsweg. Auf einer verwalteten
  Maschine ist die Richtlinie eine **Vorgabe**, kein Hindernis; ein Kit, das
  sie umgeht, macht seinen Anwender zum Regelbrecher. Ein Testfall hält das
  fest — er erlaubt die Nennung, die den Weg ausschließt, und verbietet die
  Empfehlung.

- **Zwei Regressionen aus `BL-172`, vom Selbsttest gefunden.** `redteam.ps1`
  hatte beim Schreiben sein **BOM** verloren (`BL-113`) — die einzige der
  achtzehn pwsh-Dateien; nachgemessen war es im Commit davor noch da. Und
  `test_bl20::test_kaskadenfokus_schlaegt_beide` prüfte weiter die Rangfolge,
  die `BL-172` **gerade abgeschafft hatte**: Der Fix hat das Verhalten
  umgedreht und den Test stehen lassen. Er fiel deshalb mit einem `ValueError`
  statt mit einer Aussage — die Zeile, auf die er zielte, gab es nicht mehr.

  Der Fall ist umgedreht statt gestrichen: Er ist jetzt der **Riegel gegen den
  Rückbau** und nennt in seinem Text, warum die Zusicherung sich umgekehrt hat.
  Ein Test, den ein Fix inhaltlich überholt, gehört mitgeführt — sonst bewacht
  er eine Regel, die nicht mehr gilt.

  **Warum es durchrutschte:** Der Fix war mit den betroffenen Testdateien
  nachgewiesen, nicht mit der vollen Suite. Genau davor warnt `BL-145`: *„Ein
  Fix an gemeinsamem Code ist erst nachgewiesen, wenn `kit-test.sh` gelaufen
  ist."*

- ⚠️ **In einer reinen Abo-Installation war der Pausen-Exit `42` unerreichbar**
  (`BL-174`, gemeldet von `Feld E`). Der API-Fallback in `team_claude()` rief
  `team_resolve_auth_mode` und las deren Rückgabewert als Abbruch. Ohne
  hinterlegten Schlüssel verließ die Funktion damit **sofort** — und die
  gesamte 429-Sonderbehandlung steht im Quelltext **darunter**.

  **Ein Session-Limit kam so als Exit `1` heraus**: „echter Fehler, Mensch
  gefragt". Kein Warten bis zum Reset, kein Pausen-Signal, keine der drei
  dokumentierten Zusicherungen — und das ausgerechnet im **empfohlenen
  Normalfall**, seit „keine Rolle ist fest `api`" gilt. Unsichtbar bis zu dem
  Moment, in dem das Kontingent voll ist, also an der teuersten Stelle.

  Die Reihenfolge ist umgedreht, nicht der Fallback erzwungen: Schlägt der
  Abo-Aufruf fehl, fragt das Team **zuerst**, ob überhaupt ein API-Weg
  vorhanden ist. Steht keiner, wird der Fallback übersprungen — sichtbar, mit
  einer Zeile — und **regulär in die 429-Behandlung** gelaufen. Ein fehlender
  Schlüssel ist in einer Abo-Installation kein Fehler, sondern der erwartete
  Zustand. Der Umstand steht jetzt auch in der Regeldatei, samt dem, was dabei
  **nicht** entfällt.

- ⚠️ **Fehlte die Agenten-CLI, meldete das Kit einen Auth-Fehler statt des
  wahren Grundes — und es gab keinen Weg, ihren Ort zu nennen** (`BL-173`,
  gemeldet von `Feld E`). Der Ablauf beim allerersten Lauf: `command not found`
  (eine Zeile, scrollt vorbei) → 0-Byte-Log → Ersatzzettel für einen Aufruf,
  der nie stattfand → planmäßiger API-Fallback → und der bricht mit der
  Meldung ab, die stehen bleibt: *„weder `ANTHROPIC_API_KEY` gesetzt noch
  …/api-key lesbar."* **Diagnostiziert wurde ein Auth-Problem; vorlag ein
  PATH-Problem.** Wer der Meldung folgt, besorgt einen Schlüssel — und
  scheitert ein zweites Mal an derselben Stelle.

  **`TEAM_CLAUDE_BIN` in beiden `team.config.*`**, nach dem Muster von
  `TEAM_PYTHON` (`BL-131`): *Wie das Programm heißt, entscheidet die Maschine.*
  Beide Installer tragen ein, was sie auf **dieser** Maschine gefunden haben —
  den blanken Namen, wenn die CLI im `PATH` steht, sonst den vollen Pfad. Und
  die Suche kennt den **IDE-Ort**: Claude Code wird legitim als
  VS-Code-/VSCodium-Erweiterung ausgeliefert, mit der Binärdatei unter
  `resources/native-binary/`. Genau diese Lage lag im Feld vor — angemeldet,
  lauffähig, und in keinem `PATH` auflösbar.

  **Die Fehlerklasse ist getrennt:** Beide Bahnen prüfen **vor** dem ersten
  Aufruf, ob die CLI auflösbar ist, und melden den wahren Grund samt Fundort —
  kein Fallback, kein Ersatzzettel, kein Fehlversuchs-Zähler. Nichts davon
  passt auf „das Programm gibt es nicht"; das ist dieselbe Erwägung wie bei
  Exit `42`/`43`.

- ⚠️ **`kosten.py` rechnete `claude-sonnet-5` mit 3.00 statt 2.00 USD/Mio
  Input** (`BL-166`, gemeldet von `Feld E`). Weil `sonnet` der Default aller
  Loop-Rollen ist (`TEAM_MODEL_LOOP`), betraf der falsche Satz die **Mehrheit
  aller gemessenen Token** jeder Installation: Die Selbsteichung schlug in
  9 von 9 abgerechneten Läufen an, 25–33 % daneben, und das Werkzeug
  verweigerte mit Exit 2 regelkonform jede Buchung. **Kein stiller Fehler** —
  die Eichung tat genau, was sie soll; der Schaden war die Blockade.

  Der Satz ist gegen die Preistabelle des Anbieters nachgeschlagen, nicht aus
  dem Gedächtnis gesetzt; sie bestätigt zugleich, dass die **übrigen zehn
  Sätze stimmen**.

  **Wichtiger als der Wert: Die Eichung benennt den Fund jetzt.** Sie wusste
  bereits, dass etwas nicht stimmt, sagte aber nicht, *was* — und ließ den
  Betreiber vor einer Tabelle mit elf Sätzen stehen. Neben der Verweigerung
  steht jetzt: `claude-sonnet-5: Tabelle 2.00, abgerechnet entspricht 3.00
  USD/Mio Input (+50 %)`. Die Rechnung ist exakt (die Kosten sind im
  Basispreis linear); gelesen werden nur **Einmodell-Läufe**, weil bei zwei
  Modellen in einem Log die Aufteilung unterbestimmt wäre und jede Zuweisung
  geraten — eine geratene Zahl sieht hier aus wie eine Messung (`BL-141`).

  **Ein Fund unter dem Fund:** `test_bl152_…` prüft, ob die Eichung das
  **Log-Format** liest — und hing trotzdem an der **aktuellen** Preistabelle.
  Vier Fälle fielen beim Satzwechsel und zeigten auf den Log-Leser, wo der
  Preis stand. Die gemessenen Fixture-Zahlen bleiben unangetastet; für die
  Datei gilt jetzt der Satz, der **zur Messzeit galt**, ausdrücklich als
  solcher benannt. Damit ist auch belegt, dass beide Messungen recht hatten —
  der Satz wurde zwischenzeitlich real gesenkt.

- **`zitat_lint.py` übersah die natürlichste deutsche Vorbedingungs-Bauform**
  (`BL-184`, gemeldet von `Feld B`) — also genau den Fall, als dessen
  Gegenprobe es gedacht ist. *„**Vorbedingung für den ersten Bump:** `BL-6`
  muss vorher erledigt sein"* wurde nach dem Abtragen von `BL-6` **nicht**
  gemeldet, während es in derselben Sitzung fünfmal anschlug, wo nichts war.

  Beide Fehlerrichtungen hatten dieselbe Wurzel: Das Werkzeug beurteilte
  **Absätze nach Stichwörtern** statt **Sätze nach Bezug**. Der Schnitt liegt
  jetzt auf dem Satz (Abkürzungen wie `z. B.` zerschneiden ihn nicht), die
  Vorbedingungs-Bauform steht als eigenes, engeres Muster daneben — nicht als
  weiterer Eintrag in der Wortliste, denn die aufzublähen war schon einmal die
  falsche Antwort. Der Backlog prüft jetzt seine **eigenen Statusfelder** mit:
  absatzweise meldete er dort **29** Zeilen reines Rauschen, feldweise und
  satzweise sind es **0**. Und der grüne Lauf sagt, wann er etwas aussagt —
  *Abtragen zuerst, linten danach*.

- **Der README-Zahlenwächter konnte Kit-Zahlen nicht von Feldzahlen
  unterscheiden** (`BL-180`). Die Herkunftstabelle beschreibt fremde Projekte,
  deren Zahlen legitime andere Zahlen sind; der Wächter las „86 Tests" als
  Behauptung über das Kit. `kit-test.sh` Stufe 3 brach daran ab — nach rund
  45 Minuten. **Ein Selbsttest, der an einer richtigen Angabe stirbt, ist
  teurer als einer, der gar nicht prüft.**

  Gelöst nicht durch Ausblenden der Tabelle (das hielte bis zur nächsten
  fremden Zahl daneben), sondern durch Schärfen: Eine Zahl über ein fremdes
  Projekt nennt ihren **Träger** (`86 Tests in Feld E`, `86 Projekt-Tests`);
  jede unqualifizierte Zahl **ist** eine Aussage über das Kit und wird weiter
  geprüft. `des Kits` zählt nicht als fremder Träger. Der Befund nennt den
  Ausweg, und die Regel steht als Merksatz über der Tabelle selbst.


- ⚠️ **`kit-melden` war auf der pwsh-Bahn komplett funktionsunfähig — der
  Rückkanal Feld → Kit ist dort seit dem ersten Tag tot gewesen** (`BL-182`,
  gemeldet von `Feld B`). `kit-melden.ps1` rief `& $TEAM_PYTHON
  team/tools/kit_meldung.py` auf. Diese Variable gibt es **nur auf der
  bash-Bahn**; hier war sie leer, und `&` auf eine leere Zeichenkette bricht
  ab („must result in a command name"), Exit 1 — für **jedes** der fünf
  Verben, weil alle durch dieselbe Zeile laufen.

  **In einer nie gelaufenen Datei sammeln sich Fehler an, und der erste
  verdeckt die übrigen.** Beim Belegen des Fixes kamen zwei weitere heraus:

  1. **`TEAM_KIT_PFAD` kam nie an**, obwohl er in `team.config.ps1` stand. Die
     Konfiguration wird ins **Modul** dot-gesourct, und was nicht in
     `Export-ModuleMember -Variable` steht, sieht ein Entrypoint nicht.
     `kit-pfad` meldete „Kein Kit gefunden — weder TEAM_KIT_PFAD noch die
     üblichen Ablagen" **genau dann, wenn der Wert eingetragen war.** Das ist
     der Fund, den `BL-153` abstellen wollte, einmal um die Modulgrenze herum
     wiedergekehrt — und auf der bash-Bahn strukturell unsichtbar, weil
     `source` keine solche Grenze kennt.
  2. **`kit-melden.ps1` war der einzige der zehn Entrypoints ohne
     `-DisableNameChecking`.** Die `Import-Module`-Warnung über „unapproved
     verbs" landet auf **stdout**, mit ANSI-Farbe, **vor** der Nutzausgabe —
     und `neu` gibt auf stdout einen Pfad aus, den der Aufrufer weiterverwendet.

  Der Fix folgt der Bauform der Bahn statt sie neu zu erfinden:
  `TEAM_MELDUNG_TOOL` in `team.config.ps1` (mit `{{PYTHON}}`-Platzhalter, den
  beide Installer über dieselbe Ersetzungstabelle ohnehin füllen), zerlegt von
  `Team-Werkzeug` — wie `TEAM_KOSTEN_TOOL` und `TEAM_BEUTEBUCH_TOOL`.

  **Zwei Wächter prüfen die Gattung statt der Stelle** (`BL-154`): Jeder Wert,
  den `team.config.ps1` setzt, muss die Modulgrenze überleben (einmal am Text,
  einmal am **laufenden** Modul — heute 27 von 27, fehlalarmfrei), und jeder
  Entrypoint importiert `lib.psm1` ohne Namensprüfung (vorher stand es 9 zu 1).

  **Nachweis:** 10 Fälle in `test_bl182_rueckkanal_auf_der_pwsh_bahn.py`,
  darunter alle fünf Verben end-to-end gegen ein Fixture-Projekt unter echtem
  `pwsh`. **Gegenprobe:** jede der drei Hälften einzeln zurückgedreht → 6, 8
  und 8 der 10 Fälle fallen; wieder eingesetzt → 10 grün.

- **`BL-144` war DOPPELT vergeben — aktiver Backlog und Archiv trugen unter
  derselben Nummer zwei verschiedene Funde** (`BL-188`). Am 2026-08-21 vergaben
  zwei Maschinen dieselbe Nummer: die Ausführungsrichtlinie per
  Gruppenrichtlinie (aus `Feld B`) und der rote bash-Selbsttest seit `BL-136`.
  Beide waren gepusht, bevor es auffiel — die sonst geltende Regel „die
  ungepushte Seite zieht um" hatte damit keinen Ansatzpunkt mehr.

  **Aufgelöst nach der Zahl der Verweise:** acht zeigen auf den bash-Selbsttest,
  vier auf die Ausführungsrichtlinie. Die vier sind mitgezogen — einzeln
  geprüft, nicht pauschal ersetzt, denn die Verweise waren zwischen beiden
  Bedeutungen gemischt, und genau das war der Schaden. Die
  Ausführungsrichtlinie heißt jetzt **`BL-189`** und sagt in ihrem Status, wie
  sie vorher hieß; `Feld B` hat seine Quittung nachgezogen.

  **Der Prüfbefehl ist jetzt ein Test, kein Vorgehen.** Der Fund entstand aus
  einem `grep | sort | uniq -d`, den jemand von Hand fuhr, weil die Gegenprobe
  gegen das Archiv Teil seines *Vorgehens* war und nicht Teil seines Auftrags —
  eine Handprüfung gilt genau einmal.
  `test_bl188_jede_nummer_nur_einmal.py` prüft die Gattung: keine Nummer in
  beiden Dateien, keine zweimal in derselben, und der umgezogene Eintrag nennt
  seinen alten Namen. **Gegenprobe:** Kollision wörtlich wiederhergestellt →
  der Fall fällt und nennt `BL-144`.

- ⚠️ **Den Block „Bitte von Hand abgleichen" hatte nur `install.sh` — die
  pwsh-Bahn sagte einem Projekt nie, dass ihm Regeln aus einer neueren
  Kit-Fassung fehlen** (`BL-178`). Doku-Dateien tragen Projektanpassungen und
  werden vom Update zu Recht nicht überschrieben; der Mensch muss aber
  erfahren, dass sich die Kit-Fassung geändert hat — sonst laufen die
  **Regeln** im Projekt der Mechanik hinterher, und das war die Hälfte des
  `BL-4`-Fehlers. Gemessen war der Fund als `grep -c`: `install.sh` 1,
  `install.ps1` 0; die drei ähnlich klingenden Blöcke dort (Gitignore-,
  Gitattributes-, Python-Abgleich) sind andere Prüfungen.

  Es ist dieselbe Gattung wie `BL-145` („grün bedeutet auf den beiden Bahnen
  verschieden viel"), nur bei den **Regeln** statt bei den Tests. Der
  Feldbeleg lag schon vor: `Feld B` ist pwsh-only, ist mehrfach aktualisiert
  worden und hat diese Meldung nie bekommen — ein Teil der Antwort darauf,
  warum die kaputte `CLAUDE.md` dort so lange unbemerkt blieb (`BL-177`).

  **Portierung, kein Neuentwurf**, mit allen vier Auflagen: in den TEMP-Bereich
  rendern statt ins Projekt (eine uncommittete Datei außerhalb der Whitelist
  sieht für den Read-Only-Guard aus wie ein Regelbruch); Zeilenenden ausnehmen
  — `Get-Content` zerlegt an CRLF **und** LF und liefert die Zeilen ohne
  Wagenrücklauf, `--strip-trailing-cr` braucht es hier also nicht; einen auf
  **dieser** Bahn ausführbaren Befehl nennen (`Compare-Object`, kein `diff`,
  das Windows nicht kennt — Bauart `BL-44`); und sagen, dass eine Abweichung
  bei `CLAUDE.md` **normal** ist.

  **Ein bewusster Unterschied, benannt statt verschwiegen:** `Compare-Object`
  vergleicht als Menge — eine reine Umsortierung fällt nicht auf.
  `-SyncWindow 0` ließe dagegen eine einzige eingefügte Zeile alle folgenden
  als abgewichen gelten.

  **Nachweis, zweistufig:** 13 Fälle in
  `test_bl178_abgleich_auf_beiden_bahnen.py` (Gleichstand, die vier Auflagen
  einzeln, und das Verhalten der echten Vergleichsfunktion über den
  Syntaxbaum), dazu vier Prüfungen in `kit-test.ps1` Schritt 5 gegen eine
  echte Installation mit präparierter Projektregel — der Block muss die
  Abweichung **finden**, nicht nur laufen.

  **End-zu-End gefahren:** frische Installation, eigene Projektregel in
  `CLAUDE.md`, neue Regel in der Kit-Vorlage, dann `-Update`. Gemeldet wird
  `CLAUDE.md … (2 Zeilen)` und **nicht** `TEAM.md`; der genannte Befehl,
  wörtlich ausgeführt, liefert dieselben 2 Zeilen. Die installierte Datei trug
  dabei eine CRLF-Zeile, die **keinen** Fehlalarm erzeugte, und im Projekt
  blieb nichts liegen.

- ⚠️ **Die pwsh-Bahn sammelte die Ausgabe jeder Rolle ein, statt sie zu
  streamen — Konsole und Lauf-Log blieben während des Laufs stumm** (`BL-181`,
  gemeldet von `Feld B` mit vollständiger Messreihe). In `Rolle-Starten` stand
  `$ausgabe = & pwsh … 2>&1` mit einer `foreach`-Schleife danach. Die
  Zuweisung sammelt den **kompletten** Kindprozess ein, bevor die erste Zeile
  herauskommt; weil Konsole und `Add-Content` in derselben Schleife hingen,
  schwiegen beide Hälften gemeinsam. Auf der bash-Bahn erledigt das eine
  einzige Zeile ganz oben — `exec > >(tee -a "$LAUF_LOG") 2>&1` —, und jeder
  Kindprozess erbt den Strom.

  **Gemessen, nicht vermutet** (66-Minuten-Lauf, Takt 15 s gegen die Spuren
  auf der Platte):

  ```
  20:18:35  logbytes=53     state=10
  20:44:46  logbytes=53     state=16   ← SIEBEN Stufen gebaut, Log unverändert
  20:53:19  logbytes=1672   state=17   ← Bau-Rolle endet: 31 Zeilen auf einen Schlag
  21:19:19  logbytes=6086              ← Abschlussbericht
  ```

  Jeder Sprung liegt exakt auf einem Rollenende: **Die Puffergrenze ist der
  Kindprozess.** Die Bau-Rolle ist ein Aufruf für alle Stufen und belegte 40
  der 66 Laufminuten — 61 % des Laufs in einem stummen Block. Ein Lauf ohne
  Lebenszeichen ist von einem hängenden nicht zu unterscheiden, und die
  naheliegende Reaktion darauf ist die teuerste: Der Abbruch wirft bezahlte
  Stufen weg. Dieselbe Lehre wie `BL-176`/`BL-179`, hier an der Stelle, die am
  längsten schweigt.

  **Die zweite Hälfte des Schadens war `team-status`:** Es zeigt „die letzten
  3 Zeilen" des Lauf-Logs — während des Laufs gab es sie nicht. Das
  mitgelieferte Monitoring-Werkzeug war genau in dem Zeitraum blind, für den
  man es aufruft, und zeigte dabei keinen Fehler, sondern eine stundenalte
  Zeile, die aussah wie die aktuelle.

  **Nachweis:** 5 Fälle in `test_bl181_lauf_log_streamt.py`. Der Test prüft
  ausdrücklich **nicht**, dass am Ende Zeilen im Log stehen — das taten sie
  vorher auch, und genau daran ist der Fehler so lange vorbeigelaufen. Er
  prüft, dass sie **vor** dem frühestmöglichen Ende der Rolle dort stehen.
  **Gegenprobe, zweifach:** die alte Bauform wörtlich als Sonde (bleibt stumm)
  und die echte Funktion zurückgedreht → 3 der 5 Fälle fallen.

  **Was offen bleibt:** `team-status --watch` zeichnet den Block periodisch
  neu, statt anzuhängen — ein eigener Entwurf, der an `BL-183` hängt.

- ⚠️ **`kosten.py sitzung-messen --projekt` fand unter Windows NIE ein
  Transkript — leeres Ergebnis, kein Fehler, Exit 0** (`BL-186`, gemeldet von
  `Feld B`). `transkripte_aus_projekt()` bildete den Ordnernamen mit
  `voll.replace(os.sep, "-")`. Das ersetzt den Trenner `\`, lässt aber den
  **Doppelpunkt des Laufwerks** stehen: Gesucht wurde `C:-Users-…`, der Ordner
  heißt `C--Users-…`.

  Das trifft den **einzigen** Befehl, den das Architekten-Briefing für die
  Frage „woher kommt `<USD>`?" nennt. Wer der Meldung „kein Transkript
  gefunden" glaubt, schließt daraus, es gebe nichts zu buchen — und die
  Architektenkosten bleiben strukturell unerfasst.

  Beim Nachmessen kam eine zweite Abweichung heraus: Auf der Fundmaschine
  liegen `C--Users-…-team-kit` und `c--Users-…-duke-itam-2026`
  **nebeneinander** — derselbe Wirt, dasselbe Laufwerk, einmal groß und einmal
  klein. Der Laufwerksbuchstabe kommt aus dem Arbeitsverzeichnis des
  aufrufenden Prozesses. Gesucht wird deshalb in zwei Stufen: erst der exakte
  Name (auf POSIX unverändert), dann ein Vergleich über eine lockere Form.
  **Nachgemessen:** vorher 0 Transkripte, jetzt 9 bzw. 37.

  **Der zweite Teil ist plattformunabhängig und eine Entscheidung, keine
  Reparatur:** Die Funktion lieferte nur das zuletzt geänderte Transkript,
  während Docstring und Nutzungszeile im Plural sprachen. `sitzung-messen`
  misst weiterhin **eine** Sitzung — das ist sein Name. Was aufhört, ist die
  Stille: Liegen mehrere vor, nennt der Aufruf ihre Zahl und den neuen
  Schalter `--alle`. Briefing, `bootstrap/TEAM.md` und FAQ sagen es ebenfalls.

  **Nachweis:** 11 Fälle in `test_bl186_transkripte_unter_windows.py` — der
  Ordnername ist dafür in eine eigene Funktion gezogen, die sich auf **jedem**
  Wirt befragen lässt. Genau daran ist der Fund drei Monate vorbeigelaufen.
  **Gegenprobe:** beide Hälften einzeln zurückgedreht → je 3 Fälle fallen.

### Fixed (Doku)

- **Der ausstehende `bash bash/kit-test.sh` ist nachgeholt — und hat drei
  veraltete README-Zahlen gefunden, bevor er Stufe 3 erreichte.** Der Lauf stand
  seit dem 2026-08-24 aus; er ist jetzt vollständig durch: **11 von 11 Stufen,
  134 Prüfungen grün, Exit 0**, 4 min 02. Zwei Übersprünge, beide mit benanntem
  Grund und beide `pwsh`-abhängig (Wurzel-Code-Prüfung der pwsh-Bahn `BL-155`,
  Gleichstand der Installer, Stufe 11).

  **Nachgezogen, jede Zahl gegen eine frische Installation gemessen:** die Zahl
  der ausgelieferten Dateien (169 → **175**, zwei Stellen), die Zahl der
  Testfälle (1054 → **1053**, vier Stellen samt Badge), die BL-Spanne
  (`BL-207` → `BL-208`, drei Stellen in zwei Schreibweisen) und die Zahl der
  offenen Einträge (5 → **10**). Der Prüfer quittiert jetzt alle fünf Gattungen:
  *1053 Testfälle, 119 Testdateien, 175 installierte Dateien, 142
  Archiv-Einträge, höchste Nummer BL-208.*

  **Warum die Testfallzahl um eins fiel und das kein Rückschritt ist:** Sie
  hängt am Körper, in dem gezählt wird. In der Kit-Ablage sind es 1054, in einer
  Installation 1053; die Differenz ist genau ein Fall — die Parametrisierung von
  `test_kit_pruefer_ueberlebt_eine_cp1252_ausgabe` läuft über `geteilt/kit-*.py`
  (zwei Prüfer im Kit; in einer Installation gibt es `geteilt/` nicht, und der
  Rückfallwert liefert einen Parameter). Maßgeblich ist die **Installation** —
  dort gilt die Zusicherung. Das README trug die Kit-Zahl.

  Der Rest daraus steht als `BL-208` im Backlog: `kit-test.ps1` prüft von den
  drei Zahlen-Gattungen nur zwei — die Dateizahl liest es aus dem Installer-Log
  und **druckt sie bloß**, ohne sie gegen das README zu halten. Genau deshalb
  konnte die 169 sechs neue Dateien lang überleben, während der Selbsttest der
  anderen Bahn grün meldete.

- **Die `flock`-Gegenrichtung aus `BL-190` ist erstmals gefahren statt
  übersprungen.** `test_bl190_sperre_ohne_flock.py::test_team_lock_mit_flock_nimmt_weiter_flock`
  sichert zu, dass `flock` weiter genommen wird, **wo es da ist** — belegbar nur
  auf einem Wirt mit `flock`, und der Fund stammte von einem ohne. Auf einem
  Linux-Wirt jetzt grün.

- **Sechs Backlog-Zeilen verlinkten ihre Meldungsdatei ins Leere.** Die am
  2026-08-26 eingetragenen Zeilen schrieben `](plans/meldungen/…)` — aus
  `plans/backlog.md` heraus zeigt das auf `plans/plans/meldungen/…`. Die
  Anzeige bleibt der volle Pfad, das Ziel ist jetzt relativ, wie bei den zwei
  älteren Zeilen.

_Sonst nichts Offenes aus dieser Version. Die 7 offenen Backlog-Einträge sind_
_vier Meldungen aus `Feld E` (`BL-169`, `BL-171`, `BL-173`, `BL-174`) und_
_drei eigene Vorhaben am Kit (`BL-117`, `BL-145`, `BL-189`) — siehe_
_[plans/backlog.md](plans/backlog.md)._

## [2.13.1] — 2026-08-25

**Vier Funde, ausgelöst durch eine Frage statt durch eine rote Zeile:**
„Hängt der Installer beim Selbsttest?" Er hing nicht — er war stumm
(`BL-176`). Beim Nachsehen lag darunter der schwerere Fund (`BL-175`), beim
Abtragen fiel dessen Rest heraus (`BL-177`), und beim Aufräumen zeigte sich,
dass die Selbsttests selbst noch stumm liefen (`BL-179`).

### Fixed

- ⚠️ **`TEAM.md` fiel durch JEDES Update — die Bedienungsanleitung blieb auf
  dem Stand des Einzugstags** (`BL-175`). Beide Installer rendern sie nur bei
  der Erstinstallation. `Kopiere-Infrastruktur` kennt sie nicht, und in der
  Liste „Unangetastet geblieben (Projektdaten)" steht sie auch nicht — sie
  fiel zwischen beide Listen. Das fällt nicht auf: **Eine veraltete Anleitung
  sieht aus wie eine Anleitung.**

  Der Schaden ist zweigeteilt, und der zweite Teil ist der schwerere:

  1. Exit-Codes, Befehle, Fehlersuche — alles, was das Kit seit dem Einzug
     gelernt hat, kommt in einem aktualisierten Projekt nie an.
  2. In einer **einbahnigen** Ablage nennt die alte Fassung die **abgewählte**
     Bahn. Im Feld standen in einer `--nur-pwsh`-Installation **15 tote
     `.sh`-Pfade** in `TEAM.md`; der Text schickte jeden Leser an Dateien, die
     es dort nicht gibt.

  Punkt 2 ist genau der Befund, den `BL-139` abgestellt hat. `TEAM.md` blieb
  übrig, **weil die Reparatur am Rendern ansetzte** — ein Fix an einer Vorlage
  repariert die nächste Installation, nicht die bestehende.

  Beide Installer ziehen `TEAM.md` jetzt im Update-Pfad mit, direkt neben den
  Briefings. `CLAUDE.md` bleibt ausdrücklich draußen: Die trägt Projektarbeit.
  Im selben Zug ist `TEAM.md` aus dem `BL-12`-Abweichungswarner genommen — sie
  wird gerendert und weicht deshalb immer von der Kit-Fassung ab, genau wie die
  Briefings; ein Warner, der bei jedem Lauf dieselbe Datei meldet, erzieht
  dazu, ihn zu überlesen (`BL-14`).

  **Nachweis:** Update im Feldprojekt gefahren, `315 passed, 420 skipped`,
  Exit 0 — die drei roten Fälle (`BL-139` zweimal, `BL-140`) sind weg.

- **Der Selbsttest lief stumm — und ein stummer Lauf ist von einem hängenden
  nicht zu unterscheiden** (`BL-176`). Beide Installer leiteten den
  pytest-Lauf ihres Selbsttests vollständig in eine Logdatei um. Auf dem
  Bildschirm stand `Selbsttest`, danach minutenlang nichts. Gemessen: Der
  Prozess lief 3 min 41 und war zu keinem Zeitpunkt hängengeblieben. Die teure
  Antwort auf die Frage „hängt das?" ist der Abbruch — er wirft einen gesunden
  Lauf weg, der nur Geduld gebraucht hätte.

  `Pytest-Mitschnitt` (pwsh) und `pytest_mitschnitt` (bash) schreiben jetzt
  beides: roh ins Log, eingerückt auf den Bildschirm. Drei Teile, ohne die es
  nur halb wirkt:

  | | Warum es sonst nicht wirkt |
  |---|---|
  | `PYTHONUNBUFFERED=1` | Python puffert in eine Pipe blockweise — die Zeilen kämen erst am Schluss, der Hänger wäre nur kürzer |
  | Log bleibt **roh** | Die Einrückung entsteht erst nach `tee` für den Bildschirm. Sonst brechen die Auswertungen der Aufrufer, die aus dem Log lesen |
  | Exit-Code überlebt die Pipe | `$LASTEXITCODE` nach der Pipeline bzw. `set -o pipefail`. Sonst meldet `sed` grün, was pytest rot gemeldet hat |

  **Nicht umgestellt** sind die Transkript-Umleitungen in
  `kit-test.ps1`/`kit-test.sh`, die die Installer-Ausgabe einfangen — dort ist
  die Stille gewollt, sonst flutet ein Lauf mit 17 Installer-Aufrufen das
  Terminal.

- **Ein Projekt, das vor `BL-139`/`BL-140` einzog, behält seinen kaputten
  Regeltext — und kein Update sagt das je** (`BL-177`). Der Rest, den `BL-175`
  ausgewiesen hat: `TEAM.md` ließ sich nachziehen, `CLAUDE.md` **nicht**. Sie
  trägt Projektarbeit — gefüllte TODO-Stellen, eigene Regeln —, und ein
  Installer, der darin ersetzt, überschreibt fremde Arbeit (`BL-12`).

  Der Fehlermodus ist still. Ein totes `ralph.sh` scheitert sichtbar; ein
  `team.config.sh`, in das eine Rolle `TEAM_SMOKE_TEST` eintragen soll, während
  `team/lib.psm1` `team.config.ps1` liest, scheitert nie — der Wert wird
  eingetragen und nie gelesen.

  Beide Installer melden den Zustand jetzt beim Update: welche Pfade tot sind,
  welche Nummern blank, und die Zuordnung für **diese** Ablage. **Repariert
  wird ausdrücklich nicht**, und die Meldung sagt auch, warum nicht.

  Zwei Bauentscheidungen machen ihn erst brauchbar: Die Zwei-Bahnen-Region wird
  ausgeschnitten (sonst Fehlalarm in **jeder** einbahnigen Ablage — und ein
  Wächter mit Fehlalarm wird abgeschaltet statt befolgt, `BL-143`), und die
  Kit-Nummern kommen aus der **Vorlage** statt aus einer Liste im Installer
  (eine Liste wäre ab der nächsten Nummer falsch, `BL-154`).

  Daher findet er am Feldtext **7** blanke Nummern, wo der `BL-140`-Wächter
  dort 5 fand: Er misst gegen den Maßstab des Kits, nicht gegen den Backlog des
  Projekts.

- **Auch die Selbsttests liefen stumm — der längste Lauf des Kits am längsten**
  (`BL-179`). `BL-176` hat die Suite-Läufe der beiden **Installer** sichtbar
  gemacht und die Selbsttests übersehen, wo derselbe Fehler schwerer wiegt:

  | Stelle | war still |
  |---|---|
  | `kit-test.ps1`, ein direkter Suite-Lauf | ~14 min |
  | `kit-test.sh`, Stufe 8, zwei Läufe | Stufe 8 dauert ~55 min |

  Dieselbe Bauart wie `BL-176` an allen drei Stellen. In `kit-test.sh` als
  **ein** Helfer statt zweier Abschriften — zwei Fassungen desselben Aufrufs
  laufen irgendwann auseinander.

  Der Wächter prüft die **Gattung**, nicht die drei bekannten Stellen: Kein
  Selbsttest und kein Installer darf einen pytest-Lauf, der ein
  Testverzeichnis nennt, vollständig in eine Datei umleiten. Dass er dabei
  einen **Lauf** von einer `--version`-**Probe** unterscheidet, ist keine
  Feinarbeit, sondern die Bedingung: Der erste Entwurf hatte die
  Unterscheidung nicht und meldete drei Proben als Befund — ein Wächter, der
  an einer richtigen Stelle rot schlägt, wird abgeschaltet statt befolgt
  (`BL-143`).

  **Die Ausnahme steht ausdrücklich unter Test:** `kit-test.ps1` fängt die
  Installer-Ausgabe weiter als **Transkript** ein. Ein Lauf mit 17
  Installer-Aufrufen würde das Terminal sonst fluten und genau den Fortschritt
  erschlagen, den dieser Fix sichtbar macht. Ein Transkript wird **nach** dem
  Lauf gelesen, ein Fortschritt **während**.

### Changed

- Die Hilfe beider Installer nennt bei `--update`/`-Update` jetzt **beide**
  Seiten: was aktualisiert wird (Entrypoints, Bibliothek, `team/`-Werkzeuge,
  Briefings, Tests und `TEAM.md`) und was ausdrücklich unangetastet bleibt
  (`team.config.*`, `CLAUDE.md`, `CHANGELOG.md`, Ledger, State, `plans/`).
  Dass `TEAM.md` in keiner der beiden Aufzählungen stand, war die Lücke, durch
  die `BL-175` fiel.

**Was diese Version NICHT bringt:** `BL-178` — `install.ps1` fehlt der Block
„Bitte von Hand abgleichen", den `install.sh` seit langem fährt. Beim Bauen von
`BL-177` gefunden, ausgewiesen statt verschwiegen, und ein Teil der Antwort
darauf, warum der kaputte Regeltext im Feld so lange unbemerkt blieb.

## [2.13.0] — 2026-08-25

**Die Runde, in der die pwsh-Bahn ihren Selbsttest bestanden hat.** `BL-146`
war seit dem 2026-08-21 der Eintrag, der alles andere trug: Vier Testfälle und
drei Code-Stellen der pwsh-Bahn waren geschrieben und **nie ausgeführt**
worden, und bis zum Release wuchs die Liste auf die gesamte pwsh-Hälfte des
Rückkanals. Alles davon war eine Behauptung mit Testkörper.

Am 2026-08-25 ist `bash bash/kit-test.sh` auf einer echten Windows-Maschine
durchgelaufen: **11 von 11 Stufen, 141 Prüfungen grün, Exit 0.** Damit ist die
zweite Bahn keine Herleitung mehr.

**Der Ertrag war nicht der grüne Lauf, sondern die sechs davor.** Der Erstlauf
hat sechs Einträge erzeugt, und **fünf davon sind auf einem Linux-Wirt
prinzipiell unsichtbar**:

| | Was nur ein Windows-Lauf zeigt |
|---|---|
| `BL-158` | Die Kit-eigenen Prüfer starben unter cp1252 auf ihrer **Erfolgs**-Spur — `kit-test.sh` hätte das als inhaltlichen Befund gemeldet, den es nicht gibt |
| `BL-159` | `kit-einrichten.sh` fällte ein POSIX-Urteil über einen Windows-Wirt und riet zu einem Paket, das es dort nicht gibt |
| `BL-160` | `--verknuepfen` meldete „✓ Verknüpft" und legte eine **Kopie** an — die Reparatur erzeugte den Schaden, gegen den sie gebaut ist |
| `BL-161` | Ein MSYS-Pfad in `pwsh -Command` ließ die Syntaxprüfung **null** statt achtzehn Dateien sehen — wirkungslos, nicht bloß rot |
| `BL-162` | Der Gleichstands-Prüfer **starb an seinem eigenen Befund**: `diff` endet mit 1, wenn es etwas findet |
| `BL-163` | Dieselbe Marke, zwei Werte — der erste **gemessene** Fall der Gattung, die `BL-117` seit Tagen benennt |

**Kein einziger fallender Fall wurde grün gedreht.** In jedem Fall lag der
Fehler im Werkzeug oder in der Erwartung, nie im Testkörper — genau das, was
`BL-146` als Bedingung formuliert hatte: *„Fällt er, ist entweder der Fix
falsch oder der Test — und die Antwort steht im Fall selbst."*

Dazu die beiden fehlenden Hälften der pwsh-Bahn, die den Anlass für die Sitzung
gaben: `BL-155` (die Wurzel-Code-Prüfung aus `BL-52`) und `BL-156` (`-Hilfe`
für `install.ps1`). Feldbefunde sind mit ⚠️ markiert.

### Added

- **`install.sh` beantwortet `-h` / `--hilfe` / `--help` mit seiner
  Optionsliste.** Bisher gab es keinen Weg, die Schalter des Installers zu
  erfahren, ohne die Datei zu öffnen — und `kit-einrichten.sh`, das Skript
  davor, kann es seit jeher.

  **Der Hilfetext ist der Dateikopf, keine zweite Fassung daneben.** Das ist
  dieselbe Erwägung wie bei `BL-154`: Eine Abschrift läuft irgendwann
  auseinander, und dann sagt `--hilfe` etwas anderes als die Datei. Gelesen
  wird ab Zeile 3 — Zeile 1 ist die Shebang, Zeile 2 die Bahn-Kopfzeile,
  beides Maschinensache — bis zur ersten Zeile, die kein Kommentar mehr ist.
  Anders als das feste `sed -n '2,30p'` in `kit-einrichten.sh` hat die Fassung
  hier keine Zeilennummer im Bauch: Wächst der Kopf, wächst die Hilfe mit,
  statt mitten im Satz abzuschneiden.

  **Dabei ist herausgekommen, dass die Liste gar nicht vollständig war.**
  `--nur-bash`, `--nur-pwsh` und `--beide-bahnen` standen nur in der
  `Aufruf:`-Zeile und wurden nirgends erklärt — die drei Schalter also, mit
  denen man eine Bahn abwählt (`BL-119`) und mit `--update` zurückholt
  (`BL-147`). Sie sind jetzt erklärt, dazu `<zielpfad>` als Pflichtangabe. Und
  der Abbruch „Kein Zielpfad angegeben" nennt `--hilfe`: Das ist der Weg, auf
  dem die Liste ohne Vorwissen gefunden wird.

  **Die pwsh-Hälfte wurde als `BL-156` ausgewiesen statt blind mitgeschrieben**
  — die Lehre aus `BL-113`/`BL-117` — und ist am 2026-08-24 auf der
  Windows-Maschine nachgezogen worden (siehe den nächsten Eintrag).

- **`install.ps1` beantwortet `-Hilfe` / `-Help` / `-h` mit seiner Optionsliste,
  und sein Kopf erklärt endlich die drei Bahn-Schalter** (`BL-156`). Dieselbe
  Bauart wie auf der bash-Bahn: Der Hilfetext **ist** der `<# … #>`-Block am
  Dateianfang, gelesen zur Laufzeit aus `$PSCommandPath`. Die drei Aliasse
  bilden `-h`/`--hilfe`/`--help` nach — ein Wechsel der Bahn soll kein Wechsel
  der Gewohnheit sein. Der Abbruch „Kein Zielpfad angegeben" verweist auf
  `-Hilfe`, wie drüben auf `--hilfe`.

  **Der schwerere Teil war der Kopf, nicht der Schalter.** `-NurBash`,
  `-NurPwsh` und `-BeideBahnen` standen ausschließlich in `param()` — anders
  als in `install.sh` nicht einmal in der `Aufruf:`-Zeile. Wer unter Windows
  eine Bahn abwählen (`BL-119`) oder mit `-Update` zurückholen (`BL-147`)
  wollte, fand im Skript keinen Hinweis darauf, dass das überhaupt geht. Beide
  Köpfe erklären jetzt dieselben Schalter.

  **`Get-Help` wäre der pwsh-übliche Weg gewesen und ist es nicht geworden —
  gemessen, nicht vermutet.** Auf der Zielmaschine (pwsh 7.6.5) findet
  `Get-Help` den `<# … #>`-Block **nicht**, solange die Zeile
  `# Bahn: pwsh | Gegenstueck: install.sh` davorsteht: Die Ausgabe schrumpft
  auf die blanke Syntaxzeile. Ohne die Bahn-Zeile funktioniert es. Die
  Bahn-Zeile ist aber nicht verhandelbar — `test_bahn_kopfzeile.py` verlangt
  sie in den ersten drei Zeilen, und sie ist die einzige Stelle, an der eine
  Datei ihre Bahn selbst nennt. Also liest die Hilfe die eigene Datei, statt
  den Kopf für ein Werkzeug umzubauen. Genau diese Frage hatte `BL-156` auf
  die Maschine verwiesen, auf der sie beantwortbar ist.

  **Geprüft wird am LAUF, nicht am Quelltext**
  ([`test_bl156_installer_hilfe.py`](geteilt/tests/test_bl156_installer_hilfe.py),
  13 Fälle): Beide Installer werden wirklich gestartet — das geht ohne
  Zielprojekt und ohne Installation. Der tragende Fall vergleicht die Ausgabe
  **zeichenweise mit dem Dateikopf**; er fällt, sobald daneben eine zweite
  Fassung entsteht. Ein Fall hält zusätzlich die `Get-Help`-Messung fest, damit
  die Entscheidung nicht später still zurückgedreht wird.

- **Der Rückkanal Feld → Kit ist ein Werkzeug statt einer Konvention**
  (`BL-153`). Neu im Zielprojekt: `kit-melden.sh` / `.cmd` mit
  `team/tools/kit_meldung.py` dahinter — `neu` legt einen Meldungsentwurf nach
  Vorlage an, `pruefen` redigiert ihn, `senden` legt über `gh` einen Pull
  Request gegen das Kit-Repo an. Im Kit dazu die Empfangsseite:
  [`CONTRIBUTING.md`](CONTRIBUTING.md), eine PR-Vorlage und `plans/meldungen/`.

  **Der Anlass war nicht die fehlende Automatik, sondern ein fest verdrahteter
  Pfad.** Die drei Stellen, die bisher sagten, wohin ein Kit-Fund gehört,
  nannten alle `~/Source/team-kit` — die Ablage **einer** Maschine. Das
  installierte Projekt wusste nirgends, wo das Kit liegt: `TEAM_KIT_PFAD` gab es
  nur im Launcher auf der Kit-Seite. Wer woandershin geklont hatte, bekam eine
  Anweisung ins Leere; ein fremder Nutzer ohnehin, und der hat zusätzlich kein
  Schreibrecht. `TEAM_KIT_PFAD` steht deshalb jetzt in **beiden**
  Konfigurationen und wird von **beiden** Installern gefüllt — in `install.sh`
  in beiden Füll-Routinen, weil Erstinstallation und Update getrennte haben.

  **Drei Entscheidungen tragen den Entwurf:**

  - **Der Loop schreibt, der Mensch sendet.** `neu` und `pruefen` dürfen
    automatisch laufen; `senden` verlangt eine Bestätigung und verweigert ohne
    Terminal den Dienst. Ein Pull Request wirkt nach außen und lässt sich nicht
    zurückholen — und die Meldung schreibt eine Rolle, die gerade eine **fremde,
    private** Codebasis gelesen hat. Das ist *Finder ≠ Fixer*, angewandt auf den
    Rückkanal.
  - **Die Redaktionsprüfung ist ein Gate, kein Hinweis.** Sie sucht absolute
    Pfade, Konto-, Rechner- und **Projektnamen**, E-Mail, schlüsselartige
    Zeichenketten und offene TODO-Marken (Exit `4`). Der Projektname steht
    bewusst darin: Das Kit führt seine eigenen Feldbelege aus genau diesem Grund
    unter `Feld A`…`Feld D`. `--ja` bestätigt das **Senden**, nicht die Befunde
    — dafür gibt es `--trotzdem`.
  - **Ein PR legt eine neue Datei unter `plans/meldungen/` an** und rührt
    `plans/backlog.md` nicht an. Sonst kollidiert jede zweite Meldung an
    derselben Stelle, und der `BL-n`-Nummernraum wird zum Wettlauf zwischen
    Leuten, die voneinander nichts wissen. Die Nummer vergibt der Maintainer
    beim Triage.

  Ohne `gh` fällt `senden` auf einen vorbefüllten **Issue-Link** zurück; ein
  Browser und ein Konto genügen. Und die Meldung wird **immer** als Datei
  abgelegt, auch ohne erreichbares Kit — ein Eintrag, der nur im Feld liegt, hat
  eine Verfallszeit, sie endet beim nächsten `--update`. Genau so ging `BL-42`
  verloren und musste als `BL-58` ein zweites Mal gemeldet werden.

  **Zwei Funde kamen aus den eigenen Tests und sind im Werkzeug behoben, nicht
  im Test:** Die Prüfung meldete zunächst nur den *ersten* Grund je Zeile — der
  auffälligste Befund verdeckte damit die leiseren, und wer zweimal nachbessern
  muss, um alles zu sehen, sendet nach dem ersten Mal. Und ein ausdrücklich
  getipptes `--kit`, das nicht auf ein Kit zeigte, wich **still** auf ein
  anderes aus; das ist jetzt ein Bedienfehler, während ein veraltetes
  `TEAM_KIT_PFAD` aus der Konfiguration weiterhin mit Ansage übersprungen wird
  (eine Konfiguration darf veralten, ein Tastendruck nicht).

  **Belegstand:** `neu`, `pruefen`, `issue-link` und die Suchkaskade sind auf
  der bash-Bahn gefahren, 28 neue Testfälle. **Der Pull Request selbst ist
  nicht abgenommen** — `kit-test.sh` kann keinen echten anlegen, und bisher ist
  keiner angekommen.

- **Das README sagt jetzt im Kopf, was das hier ist und für wen** — und stellt
  den Antrieb nach vorn, statt ihn über sechs Dokumente zu verteilen. Zwei neue
  Abschnitte:

  - **„Was das ist — und für wen"** steht **vor** dem Schnellstart, weil ein
    Leser, der die Sache noch nicht kennt, nicht zuerst auf ein
    `git clone` stoßen sollte. Drei Blöcke: Regiepult statt Autopilot; die
    Zielgruppe (erfahrene Entwickler in der Rolle eines fachlich orientierten
    Stakeholders — PO, Chefentwickler, Tech Lead); und der Antrieb in einem
    Satz. **Die Zielgruppe ist dabei als Betriebsbedingung formuliert, nicht
    als Empfehlung:** *Finder ≠ Fixer* endet bei einem Menschen, der den Fund
    beurteilen können muss. Wer den Diff nicht liest, macht aus dem Beutebuch
    eine Ablage.
  - **„Der Antrieb: Nutzen je Token"** bündelt die vier Kostenhebel, die
    bisher einzeln in `CLAUDE.md.vorlage`, Anhang A und dem Architekten-
    Briefing standen: zwei Modellstufen, Caps mit zwei Schwellen, Messen statt
    Schätzen, und der Commit als Buchungseinheit. Dazu die Gegenrechnung zum
    Chatfenster (monoton wachsender Kontext gegen prozessfrischen Kontext je
    Stufe) und eine Grenze, damit kein Sparversprechen entsteht: Das Kit senkt
    nicht den Preis je Token, sondern die Zahl der für nichts verbrannten.

  **Die Wortwahl „Nutzen je Token" statt „Kosten" ist Absicht** und deckt sich
  mit der Modell- und CLI-Agnostik des Kits: Für ein lokales Modell offline
  kostet der Token kein Geld, sondern Zeit, Strom und Kontextfenster. Es ist
  dieselbe Optimierung mit anderen Einheiten — damit ist das Fernziel lokal
  kein Anhängsel, sondern die Konsequenz.

  **Zur Rolle von Git wurde vorher geprüft, statt sie zu behaupten.** Feine,
  atomare Commits sind im agentischen Programmieren **verbreitete
  Empfehlung** — als Praxis also *kein* Alleinstellungsmerkmal. Der belegbare
  Unterschied ist, wer sie durchsetzt und wozu sie dienen: Anderswo ist der
  Commit eine Empfehlung an den Menschen und der Rückweg ein editor-lokaler
  Snapshot (ohne Diff, nicht teilbar, nicht in der Historie). Hier ist er ein
  **Zustandsübergang der Maschine** und trägt drei Lasten gleichzeitig —
  Bedingung des Fortschritts (`.ralph-state` schaltet erst nach dem Commit,
  Fehlklasse `43`), Buchungseinheit des Geldes (Ledger, Cap, Rollback setzen
  dort an) und Prüfeinheit des Menschen (ein Diff je Stufe ist die Portion,
  in der Kontrolle ausübbar bleibt). So steht es im README, und der
  Alleinstellungsanspruch liegt ausdrücklich **nicht** auf Git allein.

### Fixed

- ⚠️ **Dieselbe Marke, zwei Werte — der Fall, den `BL-117` vorhergesagt hat**
  (`BL-163`). Der erste Gleichstands-Vergleich der beiden Installer auf einer
  echten Windows-Maschine fand genau **einen** inhaltlichen Unterschied:

  ```
  install.sh    TEAM_KIT_PFAD = C:/Users/…/team-kit
  install.ps1   TEAM_KIT_PFAD = C:\Users\…\team-kit
  ```

  Beide Installer schreiben **beide** Konfigurationen. In einer mit
  `install.ps1` erzeugten Ablage stand die Rückstrich-Form also auch in
  `team.config.sh`.

  **Nachgemessen ist keine der beiden Formen kaputt:** Beide werden in bash
  (auch nach dem Sourcen der Konfiguration), in Python und in PowerShell
  korrekt aufgelöst. Der Pfad zeigte nie ins Leere.

  **Die Wirkung lag woanders.** `kit-test.sh` Stufe 11 prüft „beide Installer
  erzeugen denselben Baum", und diese Prüfung war damit auf Windows **dauerhaft
  rot**. Eine Prüfung, die immer rot steht, wird nicht gelesen (`BL-14`) — und
  sie ist die einzige, die einen *echten* Auseinanderlauf der beiden Installer
  fände. Der harmlose Unterschied hätte den schädlichen verdeckt.

  `install.ps1` normalisiert den Wert jetzt auf Schrägstriche; die bash-Fassung
  bleibt unverändert, weil die MSYS-Schicht dort ohnehin schon diese Form
  liefert. Genommen wurde die Schrägstrich-Form, weil sie in allen drei
  Sprachen ohne Maskierung durch jeden Kontext geht — ein Rückstrich tut das in
  bash ausdrücklich nicht.

  **Der Zusammenhang mit `BL-117` ist der eigentliche Ertrag.** Jener Eintrag
  hält fest, dass der Prompt-Gleichstand am *Quelltext* bewiesen ist und nicht
  am *Lauf*, und benennt die Lücke wörtlich: „Setzen die beiden Bahnen in
  denselben Platzhalter **verschiedene Werte** ein … sind die Prompts
  verschieden und der Test bleibt grün." Das hier ist der erste **gemessene**
  Fall dieser Gattung. Er traf nicht einen Rollen-Prompt, sondern
  `team.config.*` — dieselbe Mechanik, anderer Adressat.

  Im selben Zug nimmt Stufe 11 `.pytest_cache` aus dem Vergleich, mit derselben
  Begründung, mit der `__pycache__` schon draußen war: `lastfailed` entsteht
  nur, *wenn* etwas fehlschlug, und `nodeids` hängt am Stand der Testdateien im
  Moment des Laufs. Beides beschreibt den Testlauf, nicht das Erzeugnis des
  Installers.

- ⚠️ **Der Gleichstands-Prüfer starb an seinem eigenen Befund** (`BL-162`).
  Stufe 11 von `kit-test.sh` misst, ob `install.sh` und `install.ps1` denselben
  Baum erzeugen:

  ```
  W_DIFF="$(diff -r --exclude=.git "$W_A" "$W_B" | head -20)"
  ```

  `diff` endet mit **1**, wenn es Unterschiede gibt — also genau in dem Fall,
  für den die Prüfung existiert. Unter `set -euo pipefail` reißt das die
  Zuweisung und damit den ganzen Lauf weg, **still und ohne Meldung**: Der
  Selbsttest endete nach sechs Stunden mit Exit 1 und ohne ein Wort darüber,
  was er gefunden hatte.

  Auf Linux ist es nie aufgefallen, weil die Bäume dort immer gleich waren und
  `diff` 0 lieferte. **Ein Prüfer, der nur überlebt, solange er nichts findet,
  ist keiner** — dieselbe Gattung wie `BL-111`, eine Ebene höher: dort starb
  eine Ableitung an ihrem leeren Normalfall, hier ein Test an seinem Fund.

  Der Wächter dazu prüft die **Bauart**, nicht die zwei bekannten Stellen: jede
  Zuweisung `VAR="$( … )"`, deren Befehl seinen Exit-Code als *Aussage* führt
  (`diff`, `cmp` — „gefunden" ist dort 1, nicht 0), muss ihn abfangen. Mit
  Gegenprobe an der wörtlichen Fassung von vorher.

- ⚠️ **Ein MSYS-Pfad wanderte roh in ein `pwsh -Command`** (`BL-161`). Dieselbe
  Stufe reicht `$KIT` in einen PowerShell-Aufruf hinein. Als **Argument**
  wandelt die MSYS-Schicht von Git-Bash einen Pfad selbst um — deshalb laufen
  die `-File`-Aufrufe unverändert. **Innerhalb** eines `-Command`-Strings ist er
  bloßer Text: PowerShell las den POSIX-Pfad `/c/Users/…` als einen relativen
  Windows-Pfad unterhalb von `C:` und meldete „Cannot find path".

  **Die Folge war nicht nur eine rote Zeile.** Die Syntaxprüfung sah damit
  **null** PowerShell-Dateien statt achtzehn — sie war auf dieser Bahn
  wirkungslos, und an der Stelle, an der sonst die Liste der kaputten Dateien
  steht, stand der Fehlertext. Nach dem Fix werden die 18 Dateien wirklich
  geparst. `pwsh_pfad` schaltet über `cygpath -w`, wo es das gibt, und reicht
  den Pfad sonst unverändert durch — auf POSIX ist er bereits richtig.

  Beide Funde stammen aus dem **dritten** `kit-test.sh`-Lauf auf der
  Windows-Maschine — dem ersten, der Stufe 11 überhaupt erreicht hat. Sie ist
  die Stufe, auf der laut ihrem eigenen Kommentar „die ganze pwsh-Bahn ruht",
  und sie war dort nie gefahren worden.

- ⚠️ **`kit-einrichten.sh` fällte ein POSIX-Urteil über einen Windows-Wirt —
  und schickte den Anwender an ein Paket, das es dort nicht gibt** (`BL-159`).
  Auf einer nativen Windows-Maschine unter Git for Windows meldete die
  Vorflug-Prüfung **drei Fehler** und „die Maschine ist noch nicht bereit":
  `flock` fehlt, `chmod +x` wirkt nicht, `flock` greift nicht.

  **Alle drei Befunde sind wahr** — Git for Windows liefert kein `flock`, und
  NTFS trägt unter Git-Bash kein Exec-Bit. Falsch war der **Schweregrad**. Die
  Zwei-Bahnen-Tabelle im README sagt „Bash-Bahn (Linux · WSL)" gegen
  „pwsh-Bahn (Windows ohne WSL)": Nativ unter Windows ist die bash-Bahn die
  zweite Wahl. Das Kit erklärte damit eine Maschine für unbereit, auf der
  seine **native** Bahn tadellos läuft — und empfahl `sudo apt install
  util-linux`. Eine Abhilfe, die auf dieser Maschine nicht ausführbar ist, ist
  keine; dieselbe Erwägung wie bei `BL-189`.

  **Die Befunde verschwinden nicht, sie werden Warnungen** — und sie erklären
  jetzt mehr als vorher, nicht weniger: Jede nennt ihre Folge und die Bahn, auf
  der es die Folge nicht gibt (die `.cmd`-Einstiege der pwsh-Bahn statt
  `./ralph.sh`; dieselbe Bahn sperrt über Betriebssystem-Dateisperren statt
  über `flock`). Und die
  Umgebungszeile sagt nicht mehr „Unbekanntes System" zu Git for Windows — das
  war es nie: Das Kit fährt mit genau dieser bash seinen eigenen Selbsttest.

  **Ein zweiter, kleinerer Fund derselben Sorte im selben Zug:** Fehlte `flock`
  als Werkzeug, meldete das Skript den Befund **zweimal** — in 2/5 („Werkzeug
  fehlt") und in 3/5 („Sperre greift nicht"). Zwei Meldungen für *eine* Ursache
  lesen sich wie zwei Probleme. Die Sperrprobe schweigt jetzt, wenn es nichts
  zu proben gibt; `kit-test.sh` prüft dafür die **Gattung** („probiert *oder*
  Fehlen benannt") statt einer festen Zeile — Schweigen geht weiterhin nicht
  durch.

- ⚠️ **`--verknuepfen` meldete „✓ Verknüpft" und legte eine Kopie an**
  (`BL-160`). Unter MSYS/Git-Bash erzeugt `ln -s` ohne Symlink-Recht keine
  Verknüpfung, sondern kopiert — und meldet Erfolg. `kit-einrichten.sh` gab das
  ungeprüft weiter, **mit Pfeil**: `✓ Verknüpft: …/team-init.sh → …`.

  **Das wiegt schwerer, als es klingt.** `~/.claude/scripts/team-init.sh` ist
  laut `kit-test.sh` „das einzige Stück des Kits, von dem eine Kopie außerhalb
  des Repos liegen kann"; das Kit hat eine eigene Erkennung dafür gebaut, weil
  so eine Kopie veraltet und dann stillsteht. Ausgerechnet die **Reparatur**
  erzeugte sie — und der Satz daneben, „Eine Verknüpfung kann nicht veralten —
  die Kopie konnte es", war damit eine Falschaussage.

  Beide Verknüpfungs-Pfade gehen jetzt durch `verknuepfung_bestaetigen`: erst
  `[ -L … ]`, dann die Meldung. Schlägt es fehl, nennt die Warnung die Folge und
  **drei** Abhilfen — Entwicklermodus plus `MSYS=winsymlinks:nativestrict`, der
  Aufruf über den vollen Pfad, oder die pwsh-Bahn. Die mittlere ist die, die
  auf einer verwalteten Maschine als einzige bleibt. Dieselbe Erwägung wie
  `BL-189`, und dieselbe wie ein Abschnitt weiter oben. Der Erklärblock steht
  **einmal**, nicht zweimal hintereinander (`BL-14`).

  **Gemessen, nicht vermutet:** Auf der Fundmaschine legt `ln -s` eine reguläre
  Datei an; `MSYS=winsymlinks:nativestrict ln -s` und `cmd /c mklink` scheitern
  beide mit „Operation not permitted" (kein Entwicklermodus, keine
  Administratorrechte). Der Symlink-Fall des Launchers in `kit-test.sh` Stufe 10
  prüfte dort deshalb gar keinen Symlink — und war trotzdem **grün**, weil die
  Kopie am fremden Ort ebenfalls mit 2 endet. Ein grüner Haken aus dem falschen
  Grund; aufgedeckt erst durch die Folgezusicherung „und es ist der Installer,
  der sich meldet". Stufe 10 probiert die Symlink-Fähigkeit jetzt, überspringt
  den Fall **sichtbar**, wenn sie fehlt, und prüft an seiner Stelle die
  wichtigere Zusicherung: dass `--verknuepfen` keine Verknüpfung *behauptet*.

- ⚠️ **Die beiden Kit-eigenen Prüfer starben unter Windows auf ihrer
  *Erfolgs*-Spur — mit einer Meldung, die etwas völlig anderes behauptet**
  (`BL-158`). `geteilt/kit-readme-pruefen.py` und `geteilt/kit-regelinventar.py`
  geben ihr Ergebnis mit einem Häkchen aus. Für `stdout`/`stderr` gilt Pythons
  Default, und der ist unter Windows die ANSI-Codepage der Maschine, sobald die
  Ausgabe in eine Pipe geht statt in eine Konsole — auf einem deutschen System
  cp1252. Beide sterben dort mit `UnicodeEncodeError` und Exit 1, **und zwar
  genau dann, wenn alles in Ordnung ist**.

  `kit-test.sh` fährt sie in Schritt 3 und Schritt 9 unter `if ! …` und meldet
  daraufhin „Das README steht gegen die frische Installation" bzw. ein rotes
  Regel-Inventar. Das ist der teuerste Fehlermodus, den dieses Repo kennt: Er
  **sieht aus wie ein inhaltlicher Befund, ist keiner**, und er schickt den
  Leser an eine Stelle, an der nichts kaputt ist.

  **Der Fix ist eine Zeile, die es im Kit längst gibt.** `team/tools/*.py`
  tragen die UTF-8-Umstellung seit `BL-133`. Dessen Wächter prüft ausdrücklich
  die **Gattung** statt einer Namensliste — nur eben die Gattung
  `team/tools/*.py`. Die zweite Gattung `geteilt/kit-*.py` (die Prüfer, die der
  Installer bewusst *nicht* mitkopiert) lag daneben und war von nichts gedeckt.
  Zwei Gattungen, ein Fehler, ein Wächter, der nur eine kannte. Er deckt jetzt
  beide — wieder als Gattung: Jedes `geteilt/kit-*.py` wird unter gestelltem
  `PYTHONIOENCODING=cp1252` als **Prozess** gestartet, erwartet werden Exit 0
  *und* ein UTF-8-Häkchen in den Rohbytes. Ein Programm, das seine
  Erfolgsmeldung nicht loswird, ist nicht erfolgreich.

  **Gegenprobe, die den Fix erst gültig macht:** die Umstellung in
  `kit-readme-pruefen.py` zurückgedreht → der Fall fällt, mit genau dem
  `UnicodeEncodeError` im Fehlertext; wieder eingesetzt → grün.

  Nicht über `PYTHONIOENCODING` beim Aufrufer gelöst: Das müssten
  `kit-test.sh`, `kit-test.ps1` und der Mensch auf der Kommandozeile jeder für
  sich setzen — dieselbe Erwägung wie im Kopf von `beutebuch.py`. *Eine
  Zusicherung, die an fünf Stellen wiederholt werden muss, ist eine, die eine
  Stelle vergisst.*

- **`kit-test.sh` starb auf einer Maschine ohne globale Git-Identität mit
  Exit 128 — vor der ersten Prüfung** (`BL-157`). Der Selbsttest legt sechs
  Wegwerf-Repos an; drei gaben ihnen eine lokale Identität, drei nicht
  (`A_REPO`/`B_REPO` in Schritt 8, `E_ZIEL` in Schritt 10). Alle drei
  committen, und ohne Identität bricht git dort ab.

  **Die Absicht stand ausdrücklich da** — „Lokale Identität, damit der Lauf
  auch ohne globale Git-Config committen kann", als Kommentar in Schritt 1 —,
  nur hat sie niemand durchgesetzt. Deshalb ist der Fix nicht das Nachtragen
  der drei Zeilenpaare, sondern `wegwerf_repo <pfad>`: anlegen und Identität
  setzen in einem Zug, alle sechs Stellen gehen hindurch. Dazu ein Wächter,
  der die **Gattung** prüft — jede Zeile, die ein Repo anlegt — statt einer
  Liste der bekannten Stellen. Seine erste Fassung hatte selbst einen
  Fehlalarm (`-m init`, also eine Commit-**Nachricht**); `BL-143` in klein, im
  selben Zug behoben.

  **Warum es so lange grün blieb:** Frühere Läufe fanden auf Maschinen **mit**
  globaler Identität statt. Die Zusicherung hing damit an einer Einstellung
  außerhalb des Repos — von der vier der sechs Repos ausdrücklich unabhängig
  waren. Der Fehlermodus ist der teuerste, den dieses Kit kennt: Er sieht aus
  wie ein kaputtes Kit, ist keines, und trifft bevorzugt den Erstlauf auf
  einer frisch aufgesetzten Maschine.


- ⚠️ **Die Ausnahmeliste des `BL-52`-Hinweises war eine Abschrift der
  Entrypoints** (`BL-154`). `install.sh` meldet beim Update ungeprüften Code in
  der Projektwurzel und nahm die eigenen Entrypoints per handgepflegter
  `case`-Liste davon aus — 24 Namen. Ab dem nächsten neuen Entrypoint ist so
  eine Liste falsch, und zwar auf die unangenehme Art: **Das Kit meldet dann
  seine eigene Datei als „ungeprüften Projektcode".** Eine Warnung, die in jedem
  grünen Projekt erscheint, erzieht zum Wegsehen (`BL-14`) — und daneben steht
  der Hinweis auf *echten* Wurzel-Code, den man dann mit übersieht.

  Nicht theoretisch: Beim Einbau von `BL-153` wurde der Selbsttest an zwei
  Stellen rot, und die zweite war irreführend. Im Bestandsprojekt meldete
  Schritt 7 `main.py` **nicht mehr** — die drei neuen `kit-melden`-Dateien
  standen alphabetisch davor, und die Prüfung sah auf den exakten Zeilenanfang.
  Ein neuer Entrypoint hat also einen **bestehenden** Fund unsichtbar gemacht.

  Beide Abschriften sind durch eine **Messung an der Quelle** ersetzt: Eine
  Datei in der Projektwurzel ist ein Entrypoint des Kits, wenn es sie in
  `bash/entry/` oder `pwsh/entry/` gibt — und `kit-test.sh` zählt „die Bash-Bahn
  ist vollständig" gegen `ls "$KIT"/bash/entry/*.sh` statt gegen die
  abgeschriebene `10`. Dieselbe Lehre wie im Kopf von
  `geteilt/kit-readme-pruefen.py`: *Ein Wächter, der eine Abschrift prüft,
  veraltet mit ihr.*

  Im selben Zug liest `test_bl133_interpreter_und_ausgabe.py` seine
  Werkzeugliste jetzt aus dem Ordner statt aus drei fest genannten Namen —
  sonst wäre die UTF-8-Zusicherung stillschweigend an `kit_meldung.py`
  vorbeigelaufen, ausgerechnet am ersten Werkzeug, das Prosa mit Umlauten
  ausgibt.

  **Damals offen und bewusst nicht mitgenommen:** Die pwsh-Bahn hatte den
  `BL-52`-Hinweis gar nicht — `install.ps1` kannte keine Wurzel-Code-Prüfung.
  Das war keine ungeprüfte Hälfte, sondern eine **fehlende**. Ausgewiesen als
  `BL-155`, nachgezogen am 2026-08-24 auf der Windows-Maschine; siehe den
  nächsten Eintrag.

- ⚠️ **`install.ps1` kannte die Wurzel-Code-Prüfung aus `BL-52` gar nicht**
  (`BL-155`). Ein einbahnig-pwsh installiertes Bestandsprojekt — also genau
  die Lage, für die die pwsh-Bahn gebaut ist — erfuhr beim Update nie, dass
  sein Einstiegspunkt in der Wurzel außerhalb des Prüfumfangs liegt. Der
  Hinweis steht jetzt an derselben Stelle wie drüben: direkt hinter dem
  `BL-51`-Block im Update-Pfad, mit demselben Wortlaut, damit ein Befund nicht
  zwei Fehlermeldungen hat.

  **Die Entrypoints werden gemessen, nicht abgeschrieben** — dieselbe Regel wie
  in `BL-154`, nicht eine zweite Liste. Eine eigene Aufzählung hier wäre die
  Abschrift gewesen, nur umgezogen.

  **Eine Stelle ist besser als das Vorbild.** Die bash-Fassung nennt in der
  Abhilfe fest `team.config.sh`. In einer einbahnig-pwsh installierten Ablage
  gibt es diese Datei nicht — die Abhilfe verwiese dort auf etwas, das der
  Leser nicht findet. Die pwsh-Fassung nennt die Quelle, aus der sie die Werte
  wirklich gelesen hat, und zeigt die Schreibweise, die dort gilt.

  **Beim Bau ist ein Unterschied zwischen den Bahnen aufgefallen, den die
  Portierung sonst geerbt hätte:** In `install.sh` fallen `.ralph-state`,
  `.budget-ledger`, `.gitignore` und `.gitattributes` durch das Glob —
  `"$ZIEL"/*` fasst keine Punktdatei an. Unter Windows trägt eine Punktdatei
  **kein** Hidden-Attribut, `Get-ChildItem` liefert sie also ganz normal mit.
  Ohne ausdrücklichen Ausschluss hätte das Update den eigenen Zustand des
  Teams als „ungeprüften Projektcode" gemeldet — die Warnung in jedem grünen
  Projekt, also genau der Fehlermodus, den `BL-154` gerade abgeschafft hatte.
  Der Ausschluss steht deshalb **mit Begründung** im Code und nicht als
  stiller Einzeiler.

  **Nachgewiesen wird auf zwei Ebenen.** Am Quelltext für beide Bahnen
  ([`test_bl155_wurzel_code_auf_beiden_bahnen.py`](geteilt/tests/test_bl155_wurzel_code_auf_beiden_bahnen.py),
  7 Fälle, laufen auch ohne PowerShell) — darunter die Gegenprobe, dass in
  `install.ps1` **keine** Entrypoint-Aufzählung danebenstehen geblieben ist.
  Und am Lauf in `kit-test.sh` Stufe 7, wo das Bestandsprojekt mit `main.py`
  in der Wurzel bereits steht: Dort fährt jetzt auch `install.ps1 -Update` und
  muss denselben Befund melden — ohne einen Entrypoint des Kits und ohne eine
  Punktdatei zu nennen. Fehlt `pwsh`, wird das ausdrücklich als **ungeprüft**
  ausgegeben statt still übersprungen.

- ⚠️ **Der `BL-140`-Lint verbot in einem Feldprojekt genau die Schreibweise,
  die seine eigene Regel als richtig erklärt** (`BL-148`). Die Regel kennt
  **drei** Sorten — blank = mein Backlog, `Kit-BL-<N>` = der des Kits, ein
  drittes Projekt wird **benannt**. Durchgesetzt wurde davon nur eine: Der
  Test verbot **jede** blanke Nummer, mit einer im Testkörper hartkodierten
  Ausnahmeliste. Im Kit-Repo ist das richtig. In einer **Installation** liest
  derselbe Test die projekteigene `CLAUDE.md`, und dort sind blanke Nummern
  der Normalfall — und die Ausnahmeliste lässt sich nicht aufrüsten, weil
  `--update` `team/tests/` überschreibt.

  **Die dritte Sorte ist jetzt maschinell lesbar**, statt durch eine Liste
  angenähert zu werden:

  - **(b)** Die Zeile **nennt ein Projekt** in Backticks (`` `Feld A` ``,
    `` `website-maxron-de` ``) → kein Fund. Gilt **überall**, auch in
    Vorlagen: Ein benanntes drittes Projekt ist für jeden Leser eindeutig,
    egal wo der Text landet.
  - **(a)** Die Nummer steht im **eigenen Backlog oder Beutebuch** des
    Projekts → kein Fund. Gilt **nur in Projekttexten**, nie in Vorlagen.
  - **(c)** Alles andere bleibt ein Fund.

  **Der entscheidende Schnitt ist nicht „Kit gegen Installation", sondern
  Vorlage gegen Projekttext.** Eine Vorlage (`bootstrap/*`,
  `*/prompts/rolle-*.md`) wird in ein fremdes Projekt geliefert; dort heißt
  blank „der Backlog *dieses* Projekts", und der existiert zur Lintzeit nicht.
  Würde (a) dort greifen, löste der Lint die Nummer gegen den Backlog des
  **Kits** auf und erlaubte genau den Verweis, den `BL-140` verboten hat. Ein
  eigener Fall hält das fest.

  **Der Beleg, dass die Regel trägt:** Die hartkodierte Ausnahme für
  `rolle-architekt.md`/`BL-120` ist **ersatzlos entfallen** — Sorte (b)
  erkennt sie jetzt selbst, weil die Zeile `` `Feld A` `` nennt. Übrig bleiben
  zwei Ausnahmen, und die tragen eine **vierte** Sorte, die keine Regel
  erkennen kann: das Formatbeispiel im Glossar („Trägt eine Nummer
  (`HM-7`)").

  **Am echten Feldprojekt nachgemessen** (`Feld A`, 25 blanke Verweise in
  seiner `CLAUDE.md`): Die neue Regel räumt **14 davon ohne jede Änderung**
  ab. Von den verbleibenden elf brauchen **zwei** nur Backticks um einen
  Projektnamen, der schon dasteht; die anderen neun sind echte Funde — acht
  meinen den Kit-Backlog, einer zeigt ins Leere.

  **Die Backtick-Pflicht ist eine Entscheidung, kein Versehen**, und sie steht
  als eigener Fall im Test: `website-maxron-de` und `rollen-agnostisch` haben
  dieselbe Gestalt. Eine Regel, die beide nimmt, wäre eine Freikarte für jede
  zweite Zeile; eine, die beide ablehnt, verlöre die dritte Sorte ganz.
  Backticks sind im Kit ohnehin Hausstil, der Fix kostet eine Sekunde, und ein
  Projektname in Backticks ist greppbar.

  **Im Kit-Repo ändert sich nichts** — dort gibt es keine Projekttexte, also
  greift (a) nie. Die Gegenproben laufen deshalb gegen **gebaute** Ablagen:
  Ein Test, der nur die eigene Ablage kennt, hätte `BL-148` nicht gefunden und
  würde ihn auch nicht fangen.

- ⚠️ **Die Eichprüfung der Preistabelle konnte nie bestehen — sie las
  `modelUsage` mit den Schlüsseln des Transkripts** (`BL-152`).
  `preise_nachrechnen()` reichte einen `modelUsage`-Eintrag an
  `_usage_addieren()` weiter. Die beiden Strukturen sehen sich ähnlich und
  kommen aus verschiedenen Quellen: Das Transkript trägt **snake_case**
  (`input_tokens`), das headless-Log **camelCase** (`inputTokens`). Jeder
  Kübel blieb auf 0, `gerechnet` wurde `0.0000`, und die Abweichung war
  **immer exakt 100 %** — unabhängig davon, ob die Tabelle stimmte.
  `sitzung-messen` meldete daraufhin „Preistabelle stimmt nicht mehr" und
  erklärte die eigene, korrekt gemessene Zahl für `UNGEEICHT`. **Die Warnung
  zeigte genau dorthin, wo der Fehler nicht war**, und riet von einer Buchung
  ab, die in Ordnung gewesen wäre.

  **Nachgemessen an 920 abgerechneten Läufen aus vier Feldprojekten** — statt
  an den elf, die der Backlog-Eintrag hatte: Mit den richtigen Schlüsseln
  reproduzieren **alle 920** den abgerechneten Betrag exakt. Die Preistabelle
  war die ganze Zeit korrekt.

  **Die 5m/1h-Frage ist damit auch beantwortet, und anders als vermutet.**
  `modelUsage` trägt die Cache-Erstellung als eine Summe ohne Aufteilung nach
  Laufzeit; die Sätze unterscheiden sich (2,00 gegen 1,25). Dieselben 920
  Läufe zerfallen sauber in zwei Gruppen: **808 Abo-Läufe rechnen 1h ab, 112
  API-Fallback-Läufe überwiegend 5m** (110 von 112). Eine **feste** Annahme
  ist damit für eine der beiden Gruppen immer falsch — „immer 1h", der
  ursprüngliche Vorschlag, hätte 110 von 920 Läufen als „Preistabelle
  veraltet" gemeldet. Ein leiserer Fehlalarm, aber derselbe Fehler, und ein
  Wächter mit Fehlalarmen wird abgeschaltet (`BL-14`). Gezählt wird deshalb
  die **kleinere** der beiden Abweichungen. Die Laufart am Dateinamen
  festzumachen wäre die naheliegende Alternative und ist nachweislich
  schlechter: 2 der 112 Fallback-Läufe rechnen mit 1h ab.

  **Der Wächter bleibt scharf, ebenfalls gemessen:** Eine um 5 % verstellte
  Preistabelle wird bei 920 von 920 Läufen erkannt, eine um 20 % verstellte
  bei 907. Die Annahme betrifft nur **einen** Kübel; der Basispreis, um den es
  bei einer Preisänderung geht, steckt in allen.

  **Warum es niemandem auffiel — und das ist der eigentliche Fund:** Es *gab*
  einen Test. `test_bl141_sitzung_messen.py` prüfte die Eichung in vier
  Fällen, alle vier grün. Sie bauten ihre `modelUsage`-Fixture aber in der
  Sprache des **Lesers** (`input_tokens`) statt in der des **echten Logs**.
  Ein Test, der sein Testmaterial im Dialekt des Codes schreibt, prüft den
  Code gegen sich selbst — er hat die Fehlbuchung **festgeschrieben**, statt
  sie zu fangen. Dieselbe Bauart wie in `BL-143`. Die vier Fixtures sind
  nachgezogen, mit der Lehre an der Zeile, an der sie hängt.

  **Unter Test:** `test_bl152_eichung_liest_das_log_format.py`, neun Fälle mit
  einem Fixture aus **echten abgerechneten Läufen** — nur die Zahlenfelder,
  kein Text, keine Pfade; beide Lauf-Arten, drei Basispreise, ein Lauf unter
  einem Zehntelcent. Genau darin liegt ihr Wert: Ein Fixture, das aus der
  Preistabelle abgeleitet wäre, könnte die Tabelle nicht prüfen. Dazu die
  Gegenprobe über fünf verstellte Preistabellen und ein Fall, der festhält,
  dass `_usage_addieren` das Log-Format **nicht** lesen darf — zwei Leser für
  zwei Formate war der Punkt.

- ⚠️ **Der Platzhalter war nicht leer — und alle Weichen prüfen nur auf leer.
  Damit startete die allererste Kaskade JEDES Projekts mit einem kaputten
  Prompt** (`BL-149`). `team.config.*` kam mit der Vorbelegung
  `TEAM_SMOKE_TEST="TODO: noch keiner — Stufe 1 der ersten Kaskade"` aus dem
  Installer. Die Bibliothek unterscheidet „konfiguriert" von „nicht
  konfiguriert" aber allein über leer/nicht-leer — für sie war der Satz ein
  **konfigurierter Befehl**. Drei Folgen, alle in Kaskade 1:

  1. `SMOKE_ZEILE` schrieb jeder bauenden Rolle in den Prompt: „Smoke-Test
     ausführen: `TODO: noch keiner — Stufe 1 der ersten Kaskade` — muss grün
     sein", samt dem Nachsatz, ihn ja im Vordergrund auszuführen.
  2. `team_allowed_tools` hängte `Bash(TODO: noch keiner — …)` in die
     Werkzeug-Allowlist des Red Teams.
  3. `team_quittung_selbstpruefung` führte den Wert **wörtlich** aus — Exit
     127 — und meldete „✗ … ist ROT". Der vierte Ausgang (`BL-41`) konnte in
     Stufe 1 damit **nie** automatisch quittieren, obwohl genau diese Stufe
     die Aufgabe hat, den Smoke-Test überhaupt erst zu bauen.

  Der Kommentar unmittelbar über der Zeile sagte selbst: „Ist er **leer**,
  lassen die Rollen den Smoke-Test-Schritt aus" — die Vorbelegung widersprach
  ihrer eigenen Dokumentation.

  **Zwei Hälften gebaut.** Der **Fall**: `{{SMOKE_TEST}}` bleibt der
  Prosa-Platzhalter und trägt den TODO-Satz weiter in `CLAUDE.md`, `TEAM.md`
  und die Skizzen-Vorlage — dort ist er richtig, er sagt einem Menschen, was
  fehlt. Neu daneben steht `{{SMOKE_TEST_KONFIG}}`, der **nur** in
  `team.config.*` vorkommt und leer bleibt, wenn nichts konfiguriert ist
  (dieselbe Bauart wie `{{WEITERER_CODE}}`). Die **Klasse**: Die Bibliothek
  behandelt einen mit `TODO` beginnenden Wert wie leer — ein Mensch trägt in
  eine leere Zeile gern selbst ein „TODO" ein, und Platzhalter dieser Sorte
  werden erfahrungsgemäß an anderer Stelle wieder eingeführt. Normalisiert
  wird **einmal**, beim Laden, statt an drei Verbrauchsstellen einzeln.

  **Warum das so lange unsichtbar war** — und das ist der eigentliche Fund:
  Der Fehler hat ein Zeitfenster von genau einer Kaskade pro Projekt. Dazu
  kam eine zweite Blindstelle, schwarz auf weiß in
  `test_bl41_smoke_zeile_vordergrund.py`: Dessen Schlusskommentar erklärte den
  else-Zweig („Kein Smoke-Test konfiguriert") für **nicht prüfbar**, weil eine
  Installation `TEAM_SMOKE_TEST` immer selbst setze. Das stimmte — **weil**
  der Installer die nicht-leere Vorbelegung schrieb. Der Zweig, in dem der
  Fund saß, war der einzige, den niemand fuhr; der Kommentar hat ihn
  beschrieben, ohne ihn zu erkennen, und als Testlücke abgehakt. Er ist jetzt
  berichtigt und verweist auf den Test, der den Zweig fährt.

  **Unter Test:** `test_bl149_platzhalter_ist_kein_befehl.py` fährt beide
  Verbrauchsstellen auf **beiden Bahnen** in einer Ablage **ohne**
  `team.config` — dann entscheidet allein die Umgebung, und der Test gilt in
  beiden Ablagen gleich. Dazu drei Gegenproben (ein echter Befehl kommt
  weiterhin im Prompt und in der Allowlist an; `./todo.sh` wird **nicht**
  geschluckt, weil die Weiche am Präfix und großgeschrieben greift) und vier
  statische Prüfungen über die Vorbelegung selbst — inklusive der, dass
  **beide** Füll-Routinen von `install.sh` den neuen Platzhalter kennen
  (`BL-119` hat gezeigt, was eine halb fertige Konfiguration kostet).
  Gegenprobe gefahren: Jede Hälfte des Fixes einzeln zurückgedreht macht
  eigene Fälle rot.

  ⚠️ **Die pwsh-Hälfte ist geschrieben, aber nicht gefahren** — kein
  PowerShell 7 auf der Entwicklungsmaschine. Siehe `BL-146`.

- ⚠️ **Der Plankopf ist Markdown — die Leser lasen ihn wie Konfiguration**
  (`BL-150`). Beide Bahnen ankerten auf `^\s*RALPH_CAP=` und nahmen den Rest
  der Zeile. Der Architekt legte den Plankopf aber fett an
  (`**RALPH_CAP=5**`): Die führenden Sterne verhinderten den Treffer, und
  selbst bei Treffer wäre der Wert `5**` gewesen. **Ralph stieg mit Exit 1
  aus, `team-status` zeigte `Cap ?`, und `BUDGET_EMPFEHLUNG_USD` ging nie in
  die Deckel-Anhebung der Vollautomatik ein** — ein fehlender Wert, den
  niemand vermisst, weil sein Fehlen wie ein bewusst niedriger Deckel
  aussieht.

  **Der Fehler war eingebaut, nicht zufällig.** Das Architekten-Briefing
  verlangte „die Zeilen `RALPH_CAP=…` und `BUDGET_EMPFEHLUNG_USD=…` im
  Plankopf" — ohne ein Wort über Blank-Pflicht, während der übrige Plankopf
  (`**Plan:**`, `**Stufen:**`, `**Typ:**`) durchgehend fett ist. Wer sich exakt
  ans Briefing hielt und dem Stil des eigenen Dokuments folgte, blockierte den
  Bau.

  **Beide Hälften gebaut, weil keine für sich trägt:** Die Leser dulden jetzt
  Auszeichnung (führende `**`/`` ` ``/`_`/Aufzählungs- und Zitatzeichen,
  nachlaufende ebenso) — und das Briefing spricht die Blank-Pflicht aus und
  zeigt den Plankopf als Block. Eine geduldete Auszeichnung ohne Briefing-Satz
  lädt zum Weiterschreiben ein; ein Briefing-Satz ohne duldenden Leser trifft
  den nächsten Architekten, der ihn überliest.

  Nebenbei ist die zweite Kopie derselben Ableitung verschwunden:
  `team_ralph_cap` und `team_budget_empfehlung` teilen sich auf beiden Bahnen
  jetzt ein `team_plankopf_wert`. Zwei Kopien einer Pipeline waren einen
  Eintrag zuvor schon der eigentliche Befund (`BL-151`).

  **Unter Test:** `test_bl150_plankopf_auszeichnung.py` fährt **fünf
  Notationen** × zwei Funktionen auf **beiden Bahnen** unter voller Strenge,
  dazu zwei Gegenproben gegen eine zu weiche Duldung (ein Plan ohne die Zeile
  bleibt leer und still; ein Prosa-Verweis wird **nicht** gelesen), einen
  End-zu-End-Lauf durch `ralph.sh` gegen einen fett gesetzten Plankopf und
  eine Prüfung, dass das Briefing die Regel wirklich trägt. `kit-test.ps1`
  baut seinen Trockenlauf-Plankopf jetzt **fett** statt blank — er prüfte
  bisher genau den Fall nie, der im Feld eintrat. Gegenprobe gefahren: am
  zurückgedrehten Leser werden neun Fälle rot, die blanke Notation bleibt
  grün.

  ⚠️ **Die pwsh-Hälfte ist geschrieben, aber nicht gefahren** — auf der
  Entwicklungsmaschine ist kein PowerShell 7. Sie gehört damit auf den Stapel
  aus `BL-146` und ist eine Behauptung mit Testkörper, keine Zusicherung.

- ⚠️ **`ralph.sh` starb still, bevor die eigene Fehlermeldung lief** (`BL-151`).
  Unter `set -euo pipefail` reißt eine Kommandosubstitution mit leerem `grep`
  oder fehlgeschlagenem `head` den Aufrufer sofort weg — das `if [ -z … ]`
  darunter wurde **nie erreicht**. Betroffen waren die `RALPH_CAP`-Zeile und
  die Stufennummer aus `.ralph-state`; beide Klartextmeldungen waren toter
  Text.

  Im Feld (`Feld D`, 2026-08-23, allererster Vollautomatik-Start) sah der
  Mensch genau einen Satz: `Ralph endete mit Fehler (1) — Vollautomatik
  stoppt`. Das Lauf-Log trug denselben einen Satz, obwohl `vollautomatik.sh`
  stderr korrekt mitschreibt. **Die Fehlerlage war in 30 Sekunden behoben —
  sie zu finden kostete Log, Skriptlektüre und eine eigene Messung.**

  **Der Befund ist nicht das fehlende `|| true`, sondern die Doppelpflege.**
  Neun Zeilen über der kaputten Stelle stand die Schutzform bereits, samt
  Kommentar; `team_ralph_cap` in `lib.sh` liest denselben Wert und hatte die
  Härtung mit `BL-111` ausdrücklich bekommen. `ralph.sh` hatte die Funktion
  nur nicht aufgerufen, sondern die `grep`-Kette danebengestellt — und die
  Kopie bekam die Härtung nicht mit. Die pwsh-Bahn hatte den Fehler **nie**:
  `ralph.ps1` ruft `team_ralph_cap` auf und erreicht seine Meldung. Ab jetzt
  beide.

  **Unter Test:** `test_bl151_ralph_diagnose.py` fährt beide Fehlerlagen als
  echten Prozess (kein CLI-Stub nötig — sie schlagen zu, *bevor* der erste
  Agentenaufruf fällig wäre) und hält zusätzlich die **Klasse** fest: In
  `ralph.sh` darf keine zweite Ableitung von `RALPH_CAP` stehen. Ohne diese
  dritte Prüfung käme die nächste Kopie ungehärtet zurück und die beiden
  anderen blieben grün. Gegenprobe gefahren: am zurückgedrehten Code werden
  alle drei rot.

- ⚠️ **Ein `--update` legte die zweite Bahn dazu — auch in ein Projekt, das nie
  eine wollte** (`BL-147`). Gedacht war das als Rückweg aus einer Abwahl
  (`BL-119`: „ein Update macht das Projekt wieder vollständig"). Nur fährt
  niemand ein `--update`, um eine Bahn zurückzuholen — man fährt es, um eine
  neue Kit-Version zu bekommen. Der Ausnahmefall war die Vorbelegung.

  Im Feld (`Feld A`, 2026-08-22) legte ein Routine-Update **21 pwsh-Dateien**
  in ein reines Bash-Projekt: 19 Entrypoints, `team/lib.psm1`,
  `team/redteam.ps1`. Untracked, unbestellt — und weil sie im Baum lagen, fuhr
  die Testsuite ab da eine Bahn mit, die dort niemand fährt
  (`conftest.bahnen_in_der_ablage` entscheidet an der **Anwesenheit** der
  Dateien).

  **Jetzt sagt die Ablage, welche Bahn ein Projekt fährt.** Der Update-Pfad
  beider Installer erkennt eine einbahnige Ablage und hält sie einbahnig; er
  meldet es (`Einbahnige Ablage erkannt: nur die bash-Bahn`). Der Rückweg
  bleibt, er wird nur **ausdrücklich**: `--update --beide-bahnen`
  (`-BeideBahnen`). Damit kommt die Entscheidung in beide Richtungen vom
  Anwender, nie vom Installer — derselbe Schnitt wie bei der Abwahl selbst.

  **Erkannt wird an den Dateien, die das Kit ausliefert, nicht an Endungen.**
  Ein projekteigenes `deploy.ps1` ist keine pwsh-Bahn, ein `build.sh` macht aus
  einem Windows-Projekt kein zweibahniges; eine Endungs-Heuristik hätte im Feld
  an genau dieser Stelle vorbeigelesen. Aus derselben Liste ist jetzt auch die
  Reste-Meldung gebaut — die zählte vorher nach Endung und hätte irgendwann
  `git rm` auf die eigene Datei eines Anwenders vorgeschlagen (Lehre `BL-12`,
  nur andersherum).

  **Unter Test:** `kit-test.sh` Stufe 8 prüft in **beiden** Richtungen erst den
  Bestand (ein `--update` lässt die einbahnige Ablage einbahnig, in der Wurzel
  *und* in `team/`), dann den Rückweg über `--beide-bahnen` mit den bisherigen
  Zusicherungen (Konfiguration aus den **Projektwerten**, keine Platzhalter).
  Dazu fünf Fälle am Quelltext beider Installer
  (`test_bl147_update_erkennt_die_bahn.py`), weil die pwsh-Fassung auf einer
  Maschine ohne PowerShell nicht **gefahren** werden kann — genau die
  `BL-117`-Lage. ⚠️ **Die pwsh-Seite dieses Fixes ist damit geschrieben und
  nicht ausgeführt** (`BL-146`).

## [2.12.0] — 2026-08-22

**Die Windows-Runde.** Erste Kaskade eines Projekts auf der pwsh-Bahn, auf
einer echten Windows-Maschine, einbahnig installiert — und der erste
vollständige Kostenabschluss überhaupt. Beides zusammen hat `BL-120`…`BL-146`
erzeugt: die Kostenkette, die Zeilenenden, den Interpreternamen, die
Regeltexte einer einbahnigen Ablage. Feldbefunde sind mit ⚠️ markiert.

### Changed

- **Die Feldprojekte werden nicht mehr genannt — sie werden beschrieben.**
  Bis hierher standen in Doku, Backlog, CHANGELOG, Code-Kommentaren, Test-
  Docstrings und im **ausgelieferten** Architekten-Briefing die echten Namen
  von vier Projekten, dazu ein absoluter Pfad der Autorenmaschine und die
  Dateinamen aus einer fremden Codebasis. Für den Beleg trägt der Name nichts
  bei: Was zählt, ist die **Lage** — Plattform, Bahn, Greenfield oder Bestand,
  und was dort gelaufen ist.

  Sie heißen jetzt `Feld A`, `Feld B` und `Feld C`, das vierte ist „das
  Ursprungsprojekt". Die Zuordnung steht **einmal**, als Profiltabelle im
  README unter *Herkunft*; ein künftiges Projekt bekommt den nächsten
  Buchstaben. Das Kürzel trägt die Identität, die Tabelle die Beweiskraft —
  deshalb muss ein Kürzel nicht umbenannt werden, wenn ein Feld später mehr
  belegt als heute.

  **Nicht mechanisch war eine Stelle:** Die `BL-140`-Regel kennt als dritte
  Sorte „ein DRITTES Projekt wird **benannt**, nicht präfigiert", und ihr
  einziger konkreter Fall im Briefing nannte ein Feldprojekt beim Namen. Die
  Regel bleibt gültig — sie benennt jetzt das Kürzel. Die Ausnahmeliste des
  Lints trägt den Grund nach.

- **„Strippenzieher" heißt jetzt „Stakeholder".** Der Begriff stand an 85
  Stellen, darunter in `CLAUDE.md.vorlage` und `TEAM.md` — beides Texte, die
  in **jedes** Zielprojekt ausgeliefert werden. „Stakeholder" ist neutraler
  und trägt dieselbe Bedeutung: der eine Mensch, der Richtung, Prioritäten und
  Freigaben bestimmt.

  **Bewusst ohne Update-Funktion.** Bereits eingerichtete Projekte behalten
  ihren Wortlaut; `--update` fasst `CLAUDE.md` und `TEAM.md` grundsätzlich
  nicht an, und eine Sonderbehandlung dafür wäre ein Eingriff in Projektdaten
  wegen einer Wortwahl.

  **Zwei Stellen hat der Wechsel mitgenommen**, und beide hätte ein reines
  Such-und-Ersetze stehen lassen: „des **Strippenzieher**" war schon vorher
  ein falscher Genitiv (jetzt „des **Stakeholders**"), und „Der Strippenzieher
  zieht die Fäden" war ein Wortspiel auf den alten Begriff — ohne ihn bleibt
  eine schiefe Metapher stehen, die zudem genau den Beiklang trägt, der weg
  sollte. Dort steht jetzt „setzt den Rahmen". Das Regel-Inventar (Stufe 9)
  ist mitgezogen und grün.

### Added

- **Das README trägt seinen Belegstand jetzt im Kopf.** Über dem Banner steht
  eine Reihe Statusabzeichen, und ihr Farbcode ist nicht Marketing, sondern
  die Skala, die das Kit ohnehin führt: 🟢 im Feld belegt, 🟡 hergeleitet,
  🟠 gebaut oder gewollt aber nicht abgenommen, 🔴 nicht vorhanden, ⚪ nicht
  belegt. Damit steht die Aussage, für die man sonst bis *Grenzen* scrollen
  musste, in der ersten Bildschirmhöhe — inklusive der unbequemen: `Binary`
  ist rot, `Agenten-CLI` orange, `macOS` grau. Jedes Abzeichen verlinkt auf
  die Stelle, die es begründet.

- **`geteilt/kit-readme-pruefen.py` — die Zahlen und Pfade des README stehen
  unter Test.** Neu in `kit-test.sh`, Stufe 5, mit Gegenprobe in beide
  Richtungen (verfälschte Zahl und toter Pfad werden einzeln rot).

  **Der Anlass ist ein Rückfall.** Für die Testzahlen gab es bereits einen
  Wächter — er kannte **zwei feste Formulierungen**. Eine dritte Stelle in
  freier Prosa nannte weiterhin `369 Regressionstests`, während es 590 waren:
  ausgerechnet die Zahl, vor der der Kommentar über dem alten Wächter warnt.
  Für die Pfade galt dasselbe eine Etage tiefer: Der vorhandene Wächter verbot
  **namentlich** den alten Autorenmaschinen-Pfad und konnte deshalb nicht
  sehen, dass daneben ein neuer falscher stand.

  Geprüft wird jetzt die **Gattung** statt der Abschrift: jede Zahl, die eine
  Testzahl behauptet — auch die im Abzeichen —, und jeder Pfad, den das README
  nennt, positiv gegen das Dateisystem. Die Messwerte kommen weiterhin von
  außen, aus einer **frischen Installation**; eine im Repo nachgerechnete Zahl
  wäre wieder eine Abschrift. Die Ausnahmeliste der Pfadprüfung ist eng und
  begründet: Das README nennt zwei Ablagen nebeneinander — die des Kits und
  die eines Zielprojekts —, und ein Wächter, der die zweite anmahnt, wird
  abgeschaltet statt befolgt (Bauart `BL-14`).

### Fixed

- **`README` — das Flaggschiff stand sechs Tage und 69 Einträge hinter dem
  Repo.** Es nannte Version 2.10.0, einen „wieder leeren" Backlog, 63
  abgetragene Einträge und den Stand `BL-1`…`BL-61`; wirklich waren es drei
  offene Einträge, 93 abgetragene und `BL-1`…`BL-146`.

  **Der Teil, der weh tut, ist die Untertreibung.** Das zweite Feldprojekt kam
  im README **null mal** vor, obwohl es auf einer echten Windows-Maschine eine
  vollständige Kaskade gefahren hat. Zwei Kernaussagen waren dadurch zu
  pessimistisch: die pwsh-Bahn sei „gebaut, aber noch nicht auf Windows
  abgenommen", und das Kit sei „im Feld gelaufen, aber an einem Projekttyp".
  Beide sind auf den heutigen Beleg gehoben, samt der Lücke, die **wirklich**
  offen ist: `kit-test.ps1` fährt 6 von 11 Stufen und 15 von 127 Prüfungen
  (`BL-145`). Ein Kit, dessen Hausregel „was verifiziert ist, heißt
  verifiziert" lautet, verliert an so einer Stelle in beide Richtungen.

- **`doku/einrichtung.md` — der Belegstand endete mit „Der nächste
  Windows-Lauf ist der Beleg", und der Lauf war am selben Tag passiert.** Der
  vierte Kontakt fehlte: die erste vollständige Kaskade auf der pwsh-Bahn,
  einbahnig installiert, mit echten Ledgerzeilen. Er ist nachgetragen — mit
  der Trennung, die ihn erst brauchbar macht: was er belegt (die CLI läuft
  dort headless mit dem Abo, die Rollen quittieren, der Closeout schreibt) und
  was nicht (es war ein Greenfield, und der Selbsttest der Bahn deckt sie
  nicht).

- **`README` — `bash scripts/team-auth-setup.sh` zeigte ins Leere.** Das
  Skript liegt unter `bash/scripts/`; ein `scripts/` in der Wurzel gibt es
  nicht, was das README vier Absätze später selbst schreibt („In der Wurzel
  liegt kein einziges Skript"). Steht jetzt unter Test.

- **`kit-test.sh` Stufe 10 schrieb ein Urteil fest statt einer Zusicherung.**
  Die Prüfung verlangte wörtlich `Windows nativ (PowerShell): gebaut und
  gefahren` in `doku/einrichtung.md` — und wurde rot, als der Belegstand
  nachgezogen wurde, weil der Weg auf einer echten Windows-Maschine gelaufen
  ist. Ihr eigener Kommentar sagt etwas anderes: Der native Weg müsse **im
  Belegstand geführt** sein. Sie prüfte also eine Abschrift statt der
  Eigenschaft und hätte bei **jedem** Zugewinn an Beleg nachgezogen werden
  müssen. Ein Wächter, der ein Urteil einfriert, ist die stille Behauptung,
  das Urteil dürfe sich nicht ändern — zeichengleich mit dem Test, der
  `auth == "api"` festschrieb (`BL-143`). Geprüft wird jetzt, **dass** der
  Eintrag existiert, nicht **wie** er ausfällt.

  Gefunden beim ersten `kit-test.sh`-Lauf dieser Runde — nicht beim Lesen.

- **`README` — die Doku-Karte verschwieg die beiden größten Plandateien.**
  `plans/windows-nativ.md` (701 Zeilen, der Bauplan der zweiten Bahn) und
  `plans/roadmap-skizzen.md` fehlten in der Übersicht; die FAQ war mit „eine
  Frage" beschrieben, obwohl sie vier ausgebaute trägt.

- **`CHANGELOG` — 1950 Zeilen lagen unter `[Unreleased]`, und eine Version,
  auf die zwei Dokumente zeigten, gab es nicht.** `doku/anhang-a.md` schreibt
  „prüfte bis 2.11.0 niemand", der Launcher-Kommentar nennt den Umzug auf
  `bash/` — beides Verweise auf eine Fassung, die nie geschnitten wurde. Der
  Block ist an seiner natürlichen Naht getrennt: **2.11.0** (2026-08-20) ist
  die Bahn-Runde, die die Ablage auf `bash/`/`pwsh/`/`geteilt/` umgestellt
  hat, **2.12.0** die Windows-Runde.

- **`BL-120` — die FAQ trug eine Frage und war ein Versprechen.**

  Die Seite war als Gerüst gebaut und beantwortete genau eine Frage. Der Eintrag
  benannte drei Kandidaten — keine erfundenen, sondern genau die Stellen, an
  denen im Doku-Audit eine Symptomzeile auf eine Erklärung zeigte, die es so
  nicht gibt. Alle drei sind jetzt geschrieben.

  **`42` / `43` — was mache ich jetzt?** Beides sind eigene Ausgänge neben `0`
  und `1`, und die Antwort trennt sie scharf: `42` heißt **warten** (der Zustand
  steht, es gibt nichts zu reparieren; drei Env-Stellschrauben, falls es zu früh
  kommt), `43` heißt **nachsehen**. Die vier Entscheidungszeilen sind wörtlich
  die Prüfungen, die `ralph.sh` beim Aussteigen ausgibt — inklusive der dritten,
  die im Feld übersehen wurde: „Baum rot" heißt nicht „Stufe kaputt", es kommt
  darauf an, **wo** er rot ist. Der Feldbetrag steht daneben: 19,47 USD in vier
  Neubauten bereits bezahlter Arbeit.

  **Wie hole ich eine abgewählte Bahn zurück?** Ein `--update` **ohne**
  Schalter — und die Antwort nennt den Teil, der beim ersten Bau vergessen
  wurde: die Konfiguration, erzeugt aus den Werten der **vorhandenen** Bahn
  statt aus den Auslieferungswerten (sonst bekäme die zurückgeholte Bahn eine
  andere Guard-Grenze als die laufende). Die eigentliche Falle steht als eigener
  Abschnitt: Ein `--update` **mit** Schalter wählt nicht ab, es hört nur auf zu
  aktualisieren — die Dateien bleiben liegen, veralten still, und die Testsuite
  entscheidet an ihrer Anwesenheit, welche Bahn sie fährt.

  **Warum kostet mein Lauf mehr als geschätzt?** Die Antwort beginnt nicht mit
  einer Erklärung, sondern mit der Frage, **welche Zahl** der Leser überhaupt
  liest: vier Zeilen des Kontostands mit ihrem jeweiligen Bezugsrahmen, weil die
  häufigste Verwechslung die kaskadenscharfe Architektenzeile gegen die
  lebenslange Summe ist (`Kit-BL-18`, im Feld 13 % zu viel). Dann der
  `Churn-Proxy` als das, was er ist, mit dem Messweg daneben. Dann die Erklärung,
  warum die Zahl höher ist als das Ergebnis vermuten lässt — mit einer
  **gemessenen** Verhältniszahl statt einer Faustregel:

  > 58 806 159 `cache_read`-Token gegen 210 804 erzeugte — rund **280 : 1**, aus
  > dem Transkript der Sitzung, in der `Kit-BL-141` gebaut wurde.

  Daraus drei Betriebsfolgen, und zuletzt der Fall, in dem eine Kaskade
  **wirklich** doppelt zählt (fehlende Archivierung) samt der Prüfung, die eine
  **andere** Quelle befragt.

  **Das Gerüst darüber hinaus bleibt bewusst leer.** Der Eintrag sagt
  ausdrücklich „bewusst *keine* Kaskade: Jede Frage soll erst geschrieben
  werden, wenn sie wirklich gestellt wurde" — eine FAQ, die Fragen erfindet,
  wird lang und trotzdem nicht gelesen.

  Bauform der ersten Frage durchgehalten: Symptomtabelle mit den echten
  Wortlauten, Einordnung vorweg, Schritt 0 (*ist es überhaupt dieser Fall?*),
  Antwort mit **Entscheidungsspalte** statt Aufzählung, und ein eigener
  Belegstand, der Gemessenes von Übernommenem trennt.

- **`BL-141` — die Architekten-Kostenzeile war ein Zeilen-Churn-Proxy und lag im
  Feld 35 % zu niedrig.**
  ⚠️ **Feldbefund** aus `Feld B`, Kaskade 1: Die Zeile meldete
  **7,6861 USD**; die Messung aus dem Sitzungstranskript ergab **11,7582 USD**.

  `architekt_schaetzung()` rechnet `git_churn(…) × Eichfaktor` — das misst die
  **Größe des Diffs**, nicht die Arbeit. Eine Sitzung mit viel Lesen, Prüfen und
  Gegenproben und wenig geschriebenem Text wird systematisch unterschätzt. Das
  Architekten-Briefing verlangt die Transkript-Messung ausdrücklich, aber **kein
  Werkzeug des Kits konnte sie** — also schrieb sich jeder Architekt das Skript
  neu, oder er nahm die Churn-Zahl und buchte sie als gemessen.

  **Neu: `kosten.py sitzung-messen --projekt .`** — im Kit, nicht als Skript
  daneben.

  **Die drei Fallen, alle drei unter Test:**

  1. **Deduplikation über die Nachrichten-ID.** Eine Antwort erzeugt mehrere
     Transkriptzeilen mit derselben `usage`-Angabe. Mit Gegenrichtung: Ein Fix,
     der *alles* verwirft, wäre sonst grün — und die gebuchte Zahl null statt
     zu hoch.
  2. **Cache-Write nach Laufzeit getrennt** (1h = 2,0× Input, 5m = 1,25×).
     Ältere Transkripte ohne Aufschlüsselung werden konservativ als 5m
     gebucht — also eher zu niedrig. Eine zu niedrige Zahl fällt beim Abgleich
     auf; eine zu hohe wird geglaubt.
  3. **Basispreis am Modell**, längster Präfix, damit datierte Varianten und
     Plattform-Präfixe (`anthropic.claude-…`) mitlaufen. Ein unbekanntes Modell
     wird **namentlich genannt und aus der Summe gelassen**, statt geraten.

  **Die Preise sind nicht aus dem Gedächtnis geschrieben**, sondern gegen die
  Referenz des Anbieters geholt — und sie bestätigen die Feldmessung exakt:

  | | Vielfaches vom Input |
  |---|---|
  | Output | 5,0× |
  | Cache-Write 1h | 2,0× |
  | Cache-Write 5m | 1,25× |
  | Cache-Read | 0,1× |

  Nur der Basispreis hängt am Modell. Das hält die Tabelle klein und den Fehler
  unwahrscheinlich.

  **Der eigentliche Inhalt ist die Selbstprüfung.** Eine Preistabelle im
  Quelltext ist eine Behauptung. `preise_nachrechnen()` rechnet die
  **abgerechneten** headless-Läufe des Projekts mit **demselben Code** nach und
  vergleicht gegen deren `total_cost_usd`:

  ```
  ! Preistabelle stimmt nicht mehr: 1 von 1 nachgerechneten Laeufen weicht ab.
      b.json: abgerechnet 45.0000, gerechnet 30.0000 (33.3 % daneben)
    Die Zahl unten ist damit UNGEEICHT.
  ```

  Exit `2`. Das Werkzeug verschluckt die Zahl nicht — aber es lässt sie auch
  nicht als Messung durchgehen. **Gegengeprüft in beide Richtungen:** eine
  stimmige Tabelle wird ausdrücklich quittiert (eine Meldung, die immer
  erscheint, ist keine — Bauart `BL-14`), eine um 50 % falsche schlägt an; ein
  Log ohne `modelUsage` und ein Log mit unbekanntem Modell sind **kein**
  Befund, sonst meldete jedes ältere Projekt eine veraltete Tabelle.

  **Am echten Feld belegt, nicht nur an Fixtures.** Gegen das Transkript der
  Bau-Sitzung gefahren: 483 rohe Sätze, **242 nach Dedup** — mehr als die
  Hälfte Duplikate. Der Löwenanteil liegt auf `cache_read`, genau wie das
  Briefing vorhersagt.

  **Beschriftung nachgezogen:** Die Churn-Zeile heißt `Churn-Proxy` statt
  `geschätzt` (beide Bahnen); drei Tests, die die alte Beschriftung
  festschrieben, sind mitgezogen. `TEAM.md` und das Architekten-Briefing nennen
  jetzt den gemessenen Weg samt der Regel, eine ungeeichte Zahl **nicht** zu
  buchen — damit ist der dokumentierte Weg auch der richtige.

- **`BL-139` — in einer einbahnigen Ablage nannten die Regeltexte die andere
  Bahn und schickten jede Rolle an Dateien, die es dort nicht gibt.**
  ⚠️ **Feldbefund** aus `Feld B`, mit `--nur-pwsh` installiert.
  `CLAUDE.md` nannte **14** verschiedene `.sh`-Pfade, **keiner** existierte;
  `TEAM.md` kam auf 23 Nennungen. Gemessen, nicht vermutet:

  ```bash
  for f in $(grep -oE '[A-Za-z0-9_./-]+\.sh' CLAUDE.md | sort -u); do
      test -e "$f" || echo FEHLT $f
  done          # -> 14 von 14 fehlend
  ```

  **Die teuerste Stelle ist nicht die auffälligste.** Ein `./ralph.sh`, das es
  nicht gibt, scheitert sichtbar. `team.config.sh` nicht: Der Regeltext
  schickte jede Rolle dorthin, um `TEAM_SMOKE_TEST` nachzutragen — während
  `team/lib.psm1` `team.config.ps1` liest und das in seiner eigenen Warnung
  auch so sagt. **Zwei einander widersprechende Anweisungen im selben
  Systemprompt.** Wer der Regel folgt, legt eine Datei an, die nie gelesen
  wird: kein Abbruch, keine Meldung, der Wert wirkt einfach nicht. Bei
  `TEAM_SMOKE_TEST` läuft das Team dann ohne Sicherheitsnetz weiter und meldet
  in jedem Prompt „kein Smoke-Test konfiguriert", obwohl gerade einer
  eingetragen wurde.

  **Gebaut als Platzhalter, nicht als bahn-neutrale Prosa.** Die Vorlagen
  tragen an den bahnabhängigen Stellen `{{RUF}}`, `{{ENDUNG}}`, `{{KONFIG}}`,
  `{{LIB}}`, `{{REDTEAM}}`; beide Installer füllen sie beim Rendern. Der Grund
  für diesen Zuschnitt: Bahn-neutrale Prosa kostet die **kopierbaren Befehle**
  (aus `./ralph.sh` würde „der Entrypoint ralph"), und eine Nachbearbeitung der
  fertigen Datei sieht der Vorlage nicht an, welche Stellen bahnabhängig
  **sind** — eine neu dazugeschriebene Zeile nähme still die alte Bahn. Mit
  Platzhaltern sagt die Vorlage es selbst, und der Test fängt die neue Zeile.

  **Vorbelegt ist die bash-Bahn**, damit die zweibahnige Ablage — der Default —
  Byte für Byte den Text von vorher bekommt. Nur eine Abwahl ändert etwas.

  **Zwei Regionen bleiben ausdrücklich literal:** die Zwei-Bahnen-Tabelle in
  `TEAM.md` und der Ablage-Block in `CLAUDE.md`. Dort ist es ihre Aufgabe,
  beide Bahnen zu nennen. Erkannt werden sie an ihren **Überschriften**, nicht
  an Zeilennummern — und ein eigener Test schlägt an, wenn eine Region
  umbenannt wird. Sonst schützte die Ausnahme nach dem nächsten Umbau lautlos
  die falsche Stelle.

  **Unter Test, drei Fälle, gefahren in allen drei Ablagen** (`--nur-pwsh`,
  `--nur-bash`, zweibahnig): jeder genannte Pfad liegt auch da; die
  Konfiguration eigens (der **stille** Fall); und die Gegenrichtung über die
  Regionen. **Gegenprobe:** Eine einzige zurückgedrehte Stelle lässt beide
  Zusicherungen fallen.

  **Was der Lauf zusätzlich gefunden hat — die Spiegelseite, die das Feld nie
  sehen konnte.** In `TEAM.md` stand „Unangetastet bleiben deine Projektdaten:
  `team.config.sh`, `team.config.ps1`, …". In einer `--nur-bash`-Ablage ist der
  zweite Name tot; in einer `--nur-pwsh`-Ablage hätte der Platzhalter denselben
  Namen **zweimal** gerendert. Das Feld meldete nur die pwsh-Richtung — die
  bash-Richtung fiel erst auf, weil der Test **beide** fährt. Jetzt steht dort
  `team.config.*`, je Bahn eine.

  **Nebenfund an der eigenen Zusicherung:** Der erste Pfad-Regex hatte den
  Punkt weder in der Zeichenklasse noch in der Vorausschau und zerlegte
  `team.config.sh` in ein `config.sh`, das es nirgends gibt — zehn gemeldete
  tote Pfade, die alle derselbe lebende waren. Ein Wächter mit Fehlalarmen wird
  stillgelegt (Bauart `BL-14`).

- **`BL-140` — die Regeltexte zitierten den Kit-Backlog blank und verletzten
  damit genau die Regel, die sie selbst aufstellen.**

  `CLAUDE.md` schreibt vor: „Verweist eine Zeile auf den Backlog eines
  **anderen** Projekts, wird sie als `Kit-BL-<N>` geschrieben, nie als blankes
  `BL-<N>`." In derselben Datei standen dann bare Verweise auf Kit-Einträge.
  Ein frisches Projekt fängt seinen eigenen Backlog bei `BL-1` an, während der
  Regeltext im selben Repo unter `BL-1` eine Kit-Feldlehre meint — die Frage
  „darf mein erster Eintrag `BL-1` heißen?" ließ sich aus den Regeltexten
  **nicht** beantworten, weil beide Lesarten dort belegt waren.

  **Der Fix ist nicht mechanisch — und das ist der eigentliche Fund.** Der
  Backlog-Eintrag nannte ihn „mechanisch und einmalig". Beim Abtragen kamen
  zwei Fälle heraus, die ein blindes Such-und-Ersetze **kaputt gemacht** hätte:

  1. `HM-7` und `AX-3` im Glossar von `TEAM.md` sind **Formatbeispiele** für die
     Nummerierung im Beutebuch des **Zielprojekts** („Trägt eine Nummer
     (`HM-7`)"). Ein `Kit-`-Präfix wäre dort schlicht falsch.
  2. `BL-120` im Architekten-Briefing meint **weder** das Kit **noch** das
     Zielprojekt: `Kit-BL-116` nennt als Quelle das `Feld A`
     und dessen dortiges `BL-120`. Das Kit-`BL-120` ist das FAQ-Gerüst — aus
     einem **richtigen** Verweis wäre ein falscher geworden.

  **Daraus folgt eine Regel mit drei Sorten, nicht zwei:**

  | Schreibweise | meint |
  |---|---|
  | `BL-<N>` blank | meinen Backlog — den dieses Projekts |
  | `Kit-BL-<N>` | den Backlog des Kits |
  | `BL-<N>` im Projekt `<name>` | den eines **dritten** Projekts: benannt, nicht präfigiert |

  Die Regel in `CLAUDE.md.vorlage` sagte nur zwei; sie ist als Tabelle
  nachgezogen — samt der Warnung, dass die dritte Sorte genau der Fall ist, an
  dem mechanisches Umbenennen scheitert. Umgestellt sind **14** Verweise, drei
  bleiben bewusst blank.

  **Unter Test, drei Fälle:** der Lint über alle **ausgelieferten** Regeltexte
  (Vorlagen im Kit, gerenderte Dateien in einer Installation); eine
  Ausnahmeliste, in der jeder Eintrag einen **Grund** trägt und die selbst
  geprüft wird — ein verwaister Eintrag, dessen Stelle es nicht mehr gibt, wäre
  eine stille Erlaubnis für die nächste blanke Nummer an derselben Stelle; und
  die Gegenrichtung, dass die Regel überhaupt im Regeltext **steht**. Ein Lint,
  der eine ungeschriebene Regel durchsetzt, überrascht nur beim nächsten
  Textumbau.

  **Was der Lint an sich selbst gefunden hat:** Die neue Notationstabelle stand
  zuerst mit `BL-7` als Beispielzahl da und fiel durch die eigene Prüfung — zu
  Recht: Eine Notationstabelle mit echter Nummer ist von einem Verweis auf
  genau diesen Eintrag nicht zu unterscheiden. Sie führte vor, was sie
  verbietet, und nennt jetzt `<N>`.

  Mitgezogen: die Inventarzeile in `doku/regel-inventar.md` — `A.10` verlangt
  das **benannte Nachziehen**, nicht das Unterlassen der Änderung.

- **`BL-129` — „Tests bleiben grün in einbahniger Ablage" galt nur in der
  geprüften Richtung.**

  **Nachgemessen statt übernommen.** Der Eintrag nannte **109 rote Tests** in
  einer mit `--nur-pwsh` installierten Ablage. Heute sind es:

  ```
  198 passed, 371 skipped     (0 failed)
  ```

  Die Roten sind zwischen dem Aufnehmen des Eintrags und heute verschwunden,
  **ohne dass jemand `BL-129` bearbeitet hätte**: `BL-130` (Sammeltest gegen
  Plattformannahmen) und `BL-133` (`basis_umgebung()`, plus der Übersprung von
  Modulen mit bash-Abhängigkeit beim **Einsammeln**) haben den Mechanismus
  nebenbei mitgebracht.

  **Der eigentliche Abtrag ist die Zusicherung.** In `kit-test.sh` stand
  wörtlich:

  > BEWUSST NICHT geprüft: dass die Tests in einer nur-pwsh-Ablage grün
  > bleiben. Sie sind es nicht (109 rot).

  Ein Satz, der nach dem Verschwinden seiner Ursache still zur **Falschaussage**
  wurde — und den Nachweis weiter ausließ. Stufe 8 fährt die Suite jetzt in
  **beiden** Richtungen, und zwar **vor** dem `--update`, das die abgewählte
  Bahn zurückholt. Der erste Entwurf stand dahinter und hätte eine
  **vollständige** Installation gemessen: ein Nachweis, der genau das nicht
  prüft, was er behauptet.

  **Fünf Zusicherungen statt einer Farbe:** grün; Einbahnigkeit in der
  Zusammenfassung; die abgewählte Bahn als Übersprung **ausgewiesen**; der Grund
  nennt die **Abwahl** statt eines Defekts; und der Rückweg steht daneben. Ein
  stiller Übersprung von 371 Fällen liest sich am Ende wie ein bestandener
  Nachweis — schlimmer als das rote Bild, das er ersetzt.

  **Nebenfund, mitbehoben.** Der Übersprungsgrund lautete `team/lib.sh fehlt in
  dieser Ablage` — ein Satz, der nach kaputter Installation klingt, während er
  in Wahrheit eine bewusste Abwahl des Anwenders beschreibt (`BL-119`). Wer den
  Unterschied nicht liest, sucht nach einem Defekt, den es nicht gibt. Er
  unterscheidet die beiden Lagen jetzt an der **anderen** Bahn: Liegt sie da,
  war es eine Abwahl; liegt keine von beiden, ist die Ablage wirklich
  unvollständig — und dann darf der Satz auch so klingen.

  Der in `BL-129` geplante `ueberspringe_ohne_bahn()`-Helfer kam mit `BL-143`
  bereits ins Repo: `BL-142` hatte sofort einen neuen Fall erzeugt. Der Bedarf
  ist **strukturell**, nicht historisch — `ueberspringe_ohne_beide_bahnen()`
  trifft nur Tests, die beide Bahnen **vergleichen**, nicht die, die **eine**
  fahren.

- **`BL-143` — der Alias `--architekt-abschluss` buchte fest `auth=api`: gegen
  die eigene Regel, und mit sichtbarer Geldwirkung.**
  ⚠️ **Feldbefund** aus `Feld B`, Closeout der ersten Kaskade. Das
  Werkzeug meldete

  ```
  Architekt-Zeile Kaskade 1 (produkt) angelegt: 16.3990 USD
  ```

  und schrieb dabei `auth = api`. Im Kontostand landeten die 16,3990 USD damit
  in der Zeile **`real via API abgerechnet`** — echtes Geld, das nie geflossen
  ist. Der Architekt lief im Abo.

  **Warum das ein Regelbruch ist.** `CLAUDE.md` und das Architekten-Briefing
  sagen seit der Abo-Umstellung ausdrücklich: „Auch Axel und Der Architekt
  laufen Abo-first — **keine** Rolle ist mehr fest `api`", und der
  Architektenwert sei „als **Abo-Gegenwert** zu buchen und **nie**
  stillschweigend als abgerechneter Betrag auszugeben". Der Alias tat genau
  Letzteres — an der einen Stelle, die `TEAM.md` und das Briefing als den
  **normalen** Weg nennen.

  **Warum es niemandem auffiel: die Meldung schwieg zur Achse.** Der Satz oben
  ist wahr und verschweigt genau das Feld, in dem der Fehler saß. Gemerkt wurde
  es erst beim **Lesen der geschriebenen Ledger-Zeile** — also nicht durch das
  Werkzeug, sondern trotz seiner Meldung. Die Roles- und Ralph-Zeilen nennen
  ihre Achse längst (`abo 4.5571 / api 0.0000`); ausgerechnet diese nicht.

  **Der Fund, ohne den der Fix wirkungslos geblieben wäre.** Beide Wrapper —
  `status_architekt_abschluss` (bash) und `Status-ArchitektAbschluss` (pwsh) —
  lasen ausschließlich die ersten **drei** Argumente; jedes weitere fiel
  kommentarlos weg. Das ist zeichengleich der Fehler, den `BL-26` für
  `--akteur-abschluss` abgetragen hat, hier nur nie nachgezogen. Verschärfend:
  Das Briefing behauptet wörtlich, der Wrapper reiche die Schalter durch. Ein
  `--auth`, das der Alias erbt, aber der Wrapper wegwirft, wäre ein Fix, der
  sich nur im Unit-Test beweist.

  **Gebaut:** Vorbelegung `abo` statt Festlegung `api` (`--auth` bleibt
  überschreibbar — der häufige Fall ist die Vorgabe, der seltene der Schalter);
  die Erfolgsmeldung nennt die Achse, für **beide** Verben; die Durchreiche in
  beiden Wrappern nach dem `BL-26`-Muster; `TEAM.md` und Architekten-Briefing
  nachgezogen.

  **Unter Test, sieben Fälle am Verhalten** gegen ein echtes Fixture-Ledger,
  plus ein Lint über die Vorlagen: Kein Regeltext darf wieder `auth=api`
  versprechen — und `TEAM.md` darf zur Vorbelegung auch nicht einfach
  **schweigen**, denn eine stille Vorbelegung wäre nur die freundlichere
  Fassung desselben Problems. **Gegenprobe dreifach gefahren:** Vorbelegung
  zurückgedreht, Achse aus der Meldung entfernt, Durchreiche wieder ausgebaut —
  jedes Mal wird genau der zuständige Fall rot.

  **Zwei Nebenfunde, beide behoben.** `test_stufe43_architekt_abschluss.py`
  sicherte `auth == "api"` zu und schrieb die Fehlbuchung damit **fest** — ein
  grüner Test war Teil des Grundes, warum es niemandem auffiel. Und der
  `BL-130`-Wächter suchte **zeilenweise**, wodurch seine Vorausschau
  `text=True(?!\s*,\s*encoding=)` bei einem völlig korrekten, über zwei Zeilen
  gesetzten Aufruf **Fehlalarm** schlug. Ein Wächter, der an einer richtigen
  Stelle rot wird, wird nicht befolgt, sondern abgeschaltet — er liest jetzt
  den ganzen Text und leitet die Zeilennummer daraus ab, in beide Richtungen
  gegengeprüft.

  Neu im Harnisch: `entrypoint_pfad()`. `kit_pfad()` kann Entrypoints nicht
  auflösen und soll es nicht — sie folgen einer anderen Ablageregel (Wurzel in
  der Installation, `bash/entry/` bzw. `pwsh/entry/` im Kit) als die
  Team-Infrastruktur.

- **`BL-142` — `--rollen-abschluss` mit BEIDEN Notizen brach immer ab: also
  genau bei dem Aufruf, den die Doku vorgibt.**
  ⚠️ **Feldbefund** aus `Feld B`, Closeout der ersten Kaskade, erster
  echter Kostenabschluss eines Projekts:

  ```
  Method invocation failed because [System.Char] does not contain
  a method named 'StartsWith'.
  Unbekannter Modus 'K'
  ```

  Das `K` ist das **erste Zeichen der zweiten Notiz**.

  **Die Ursache ist eine Sprachregel, kein Tippfehler.** In
  `Status-RollenAbschluss` stand zweimal — und in `Status-AkteurAbschluss` ein
  drittes Mal:

  ```powershell
  $rest = if ($rest.Count -gt 1) { @($rest[1..($rest.Count - 1)]) } else { @() }
  ```

  Der `@(…)`-Ausdruck erzeugt ein Array, aber die Rückgabe aus einem
  if-**Block** läuft durch die Ausgabepipeline, und die entpackt ein
  **einelementiges** Array zu seinem Element. Bei genau zwei Notizen wurde
  `$rest` damit zum String. Sichtbar ist das beim Lesen nicht: Ein String *hat*
  eine `Count`-Property mit Wert 1, die Bedingung trägt also weiter — erst
  `$rest[0]` liefert dann einen `[Char]`.

  **Warum es niemand vorher traf.** Die Fälle laufen auseinander, und nur einer
  ist kaputt:

  | Aufruf | `$rest` wird | |
  |---|---|---|
  | zwei Notizen, kein Schalter | `String` | **kaputt** |
  | eine Notiz | `$null` | läuft durch |
  | zwei Notizen + `--addieren` | `Object[]` | funktioniert |

  Die vorhandenen Testfälle benutzten entweder eine Notiz oder hängten einen
  Schalter an. Genau der dokumentierte Aufruf war der ungetestete.

  **Der Fix ist eine Funktion, keine drei reparierten Zeilen.**
  `Rest-Ohne-Erstes` gibt mit dem **unären Komma** zurück (`return ,@($neu)`) —
  ohne das hätte sie denselben Fehler wie die Zeilen, die sie ersetzt, denn
  auch eine Funktionsrückgabe läuft durch die Pipeline. Die übrigen fünf
  `$x = if (…) { @(…) }` im Kit sind gegengeprüft: Alle liefern in beiden
  Zweigen ein dreielementiges Literal und werden nur in `foreach` benutzt —
  Ausnahmen mit Beleg, keine offenen Reste.

  **Unter Test, vier Ebenen:** Quelltext-Riegel gegen die Rückkehr des Idioms
  (läuft auf jedem Wirt); Verhalten der echten Funktion, über den
  **Syntaxbaum** aus der echten Datei geholt statt nachgebaut; **Gegenbeweis**,
  dass das alte Idiom wirklich einen String liefert; und der Aufruf aus der
  Doku end-to-end gegen ein Fixture-Projekt — zwei Notizen, kein
  Modus-Schalter.

  **Was die Gegenprobe zusätzlich gefunden hat:** Der erste Quelltext-Riegel
  verlangte den Zeilenanfang und hätte damit genau **eine** der drei Stellen
  gesehen — zwei standen als zweite Anweisung hinter einem Semikolon.
  Aufgefallen beim Zurückdrehen einer einzelnen Stelle, nicht beim Lesen. Der
  Riegel kennt jetzt beide Formen und ist gegen alle drei einzeln geprüft.

  Neu im Harnisch: `verlange_pwsh()` — das Gegenstück zu `verlange_bash()`. Es
  fehlte, weil die pwsh-Bahn ihre Fälle bisher über die parametrisierte Fixture
  fuhr; ein Test, der **nur** pwsh braucht, hatte keinen Übersprung mit Grund.

- **`BL-144` — der Selbsttest der bash-Bahn war seit `BL-136` rot, und die
  Meldung zeigte auf die falsche Stelle.**

  `BL-136` hat `gitattributes_abgleich()` in `bash/install.sh` gebaut, wörtlich
  in der Bauart von `gitignore_abgleich()`: gleiche Struktur, gleiche Quittung.

  ```
    ✓ .gitignore enthält den Block vollständig
    ✓ .gitattributes enthält den Block vollständig
  ```

  Damit hatte diese Zeile ab sofort **zwei Absender**. Stufe 6 von
  `kit-test.sh` zählt sie seit `BL-109` ungefiltert und erwartet `1`:

  ```
    ✗ und ausdruecklich als vollstaendig quittiert — erwartet '1', ist '2'
  ```

  Der Lauf brach bei 6/11 ab, unter der Beschriftung einer Prüfung über das
  `.gitignore` — an dem nichts falsch war.

  **Dahinter lag der teurere Teil.** `.gitattributes` hatte in
  `bash/kit-test.sh` **überhaupt keine Abdeckung**. Der Melde-Zweig — die
  Hälfte, für die `BL-136` geschrieben wurde, weil `--update` Projektdateien
  grundsätzlich nicht anfasst — wurde in der bash-Bahn nie gefahren. Ein
  Projekt, das den Block vom Installationstag trägt und seither nur `--update`
  gesehen hat, ist genau der Fall aus `BL-109`, und er war auf dieser Bahn
  ungeprüft.

  **Warum es niemandem auffiel.** Die Ursache steht im Commit von `BL-136`
  selbst: Als Nachweis ist dort „kit-test.ps1 alle 6 Schritte gruen (EXIT 0)"
  ausgewiesen. `kit-test.ps1` hat diese Prüfung nicht — sie ist einer von 11
  Schritten, die nur `kit-test.sh` fährt. Dieselbe Bauart wie `BL-129` bis
  `BL-131`, nur spiegelverkehrt: Dort blieb die pwsh-Bahn ungeprüft, weil auf
  dem Bauwirt kein `pwsh` liegt; hier blieb die **bash**-Bahn ungeprüft, weil
  auf dem Fundwirt keine bash-Verifikation gefahren wurde. Eine
  Zwei-Bahnen-Zusicherung, die abwechselnd auf je einer Bahn belegt wird, ist
  auf keiner belegt.

  **Der Fix, zwei Teile — und der zweite ist der eigentliche.**

  1. Die vier Prüfungen nennen jetzt ihre Datei (`.gitignore liegt … hinter
     der Vorlage` statt `hinter der Vorlage`), statt eine Meldung zu zählen,
     die inzwischen mehreren gehört. Eine Zählung über einen Meldungstext ohne
     Absender ist ein stiller Kopplungspunkt: Der nächste Abgleich derselben
     Bauart — `.editorconfig`, `.mailmap`, was auch immer — hätte den Lauf
     erneut an einer fremden Stelle abgebrochen.
  2. Die sechs `.gitignore`-Zusicherungen sind für `.gitattributes`
     gespiegelt, samt der beiden Zeilen, an denen der Melde-Zweig hängt: der
     genannten Zeilenzahl und `git add --renormalize .`. Ohne den zweiten
     Schritt wirkt der Nachtrag erst beim nächsten Klon — also genau der
     Abstand zwischen Ursache und Wirkung, den `BL-136` schließen wollte. Ein
     Nachweis, der ihn nicht mitprüft, lässt die teure Hälfte offen.
     Präpariert wird dafür, wie beim `.gitignore`, eine um zwei Zeilen
     zurückgebliebene Datei — `*.psm1` und `*.bat`, je eine aus dem LF- und
     eine aus dem CRLF-Teil, damit beide Regelblöcke getroffen sind.

  **Gegenprobe in beide Richtungen gefahren, nicht behauptet:** mit intaktem
  Melde-Zweig treffen alle sechs Zusicherungen ihre Sollwerte; mit
  ausgebautem Melde-Zweig fällt der Treffer auf `0` und die Prüfung wird rot.
  Damit ist belegt, dass sie etwas absichert und nicht nur beschreibt, was
  ohnehin gilt (Bauart `BL-14`).

  Nachweis: `kit-test.sh` 11/11, Exit 0 — Stufe 6 jetzt 30 statt 22
  Zusicherungen.

- **`BL-138` — ein grüner Lauf, der als roter endete: am Aufräumen.**
  ⚠️ **Feldbefund**, gemeldet vom Anwender beim ersten eigenen Testlauf in
  `Feld B`. Das Fortschrittsband war makellos — 542 Zeichen, 228
  Punkte, 314 `s`, kein `F`, kein `E`. Unmittelbar hinter `[100%]` begann
  eine Wand aus Traceback:

  ```
  PermissionError: [WinError 5] Access is denied:
      …\pytest-of-…\garbage-8ed10858-…\repo\.git\objects\48\54f1a4…
  ```

  und endete in einem `KeyboardInterrupt` — der Anwender hat abgebrochen und
  damit einen bestandenen Lauf als gescheitert gesehen.

  **Die Kette, nachgemessen statt vermutet.** Die Kit-Tests legen echte
  Git-Repos in `tmp_path` an; sie müssen es, denn ein Guard-Test gegen einen
  erfundenen Git-Zustand prüft nichts. Git schreibt lose Objekte
  **schreibgeschützt** — gezählt in einem liegengebliebenen Ordner: **989 von
  5622 Dateien, ausnahmslos unter `.git/objects`**. pytest hebt die letzten
  drei Laufordner auf und räumt am Sitzungsende die älteren weg. Und dort
  trennen sich die Plattformen:

  | | `unlink()` auf einer schreibgeschützten Datei |
  |---|---|
  | POSIX | **geht** — geprüft wird das Schreibrecht am *Verzeichnis* |
  | Windows | `ERROR_ACCESS_DENIED (5)` — `FILE_ATTRIBUTE_READONLY` blockiert |

  pytest fängt den Fehler ab und versucht es erneut, `chmod` plus Retry,
  **einzeln pro Datei**. Bei 989 Objekten auf NTFS dauert das minutenlang,
  und zwar schweigend.

  **Warum das ein Kit-Fehler ist und kein pytest-Fehler.** pytest räumt auf,
  was ihm übergeben wird. Übergeben hat es das Kit — mit einem Schreibschutz,
  den das Kit selbst verursacht hat, indem es Git in den Wegwerfbereich
  laufen ließ. Wer einen Bereich als wegwerfbar deklariert, schuldet ihm auch,
  dass er wegwerfbar bleibt. Derselbe Zuschnitt wie `BL-130`: eine Annahme
  des **Prüfstands** über die Plattform, nicht über den Prüfling.

  **Warum der Schaden mit der Zeit wächst.** Der Fehler tritt nicht bei dem
  Lauf auf, der ihn verursacht, sondern drei Läufe später — zu einem
  Zeitpunkt, an dem niemand mehr an den Lauf denkt, der ihn hinterlassen hat.
  Dieselbe Verzögerungsbauart wie `BL-136`, dort über den Klon.

  Neu in [`geteilt/tests/conftest.py`](geteilt/tests/conftest.py):
  `schreibschutz_loesen()` und ein `pytest_sessionfinish` mit `tryfirst=True`
  — `_pytest.tmpdir` räumt im selben Hook auf, der Schreibschutz muss also
  vorher weg sein. Angefasst wird nur der Bereich *dieser* Sitzung, und nur,
  wenn er überhaupt entstanden ist (`_basetemp` statt `getbasetemp()`, denn
  Letzteres legt den Ordner an).

  Unter Test:
  [`test_bl138_wegwerfbereich_bleibt_wegwerfbar.py`](geteilt/tests/test_bl138_wegwerfbereich_bleibt_wegwerfbar.py) —
  mit Gegenbeweis, dass die Löschung *ohne* das Lösen unter Windows wirklich
  scheitert, sonst bliebe offen, ob die Zusicherung etwas absichert oder nur
  beschreibt, was ohnehin gilt.

- **`BL-137` — `BL-129` hat eine Schreibstelle geheilt. Es waren fünf.**
  ⚠️ **Feldbefund**, aufgefallen beim ersten Lauf von
  [`bash/kit-test.sh`](bash/kit-test.sh) unter Git for Windows: Mitten in den
  Regressionstests stand, zwischen den Punkten, eine Zeile von Git —
  `warning: in the working copy of 'team.config.sh', CRLF will be replaced by
  LF the next time Git touches it`, und zwar für genau acht Dateien einer
  frischen Installation. Gemessen im Wegwerf-Repo:

  ```
  team.config.sh                 181 Wagenrückläufe
  team.config.ps1                157
  team/prompts/rolle-*.md (6×)    33 je Datei
  ralph.sh, team/lib.sh            0
  ```

  Die Trennlinie ist scharf und nennt den Täter: betroffen ist
  **ausschließlich**, was durch `fuelle()` gelaufen ist — die Routine, die
  die Platzhalter ersetzt. Wer nur kopiert wurde, ist heil geblieben.

  **Die Ursache.** `Path.write_text()` öffnet im Textmodus mit
  `newline=None`, und der übersetzt beim Schreiben jedes `\n` in `os.linesep`
  — unter Windows in `\r\n`. Nicht die geänderte Zeile allein: `fuelle()`
  liest die Datei ganz und schreibt sie ganz zurück, also bekommt jede Zeile
  ihr Byte, auch die, an der nie ein Platzhalter stand.

  Es ist zeichengleich der Fehler aus `BL-129` — dort `os.fdopen(fd, "w")` in
  `kosten.py`. Dieselbe Schicht, dieselbe Vorgabe, dasselbe Byte; damals nur
  an der Fundstelle behoben und nicht nach den Geschwistern gesucht. Die
  Bauart von `BL-131` und `BL-133`: ein Fund, der als Einzelstelle behandelt
  wird, obwohl er ein Muster ist.

  **Warum es trotzdem nicht sofort knallte.** Git-Bash entfernt unter MSYS
  die Wagenrückläufe beim `source`; die Werte kommen richtig an. Genau
  deshalb meldete der Selbsttest 519 Fälle grün, während Git danebenstand und
  die Verletzung ansagte. Ein Fehler, den die nächste Schicht repariert, ist
  keiner, der weg ist — er ist einer, der auf eine Schicht wartet, die es
  nicht tut. Die wartende Schicht heißt Commit: Vor `BL-136` trug kein
  Zielprojekt eine `.gitattributes`, eine unter Windows installierte
  `team.config.sh` ging also **mit** CRLF ins Repo, und der nächste Klon auf
  einer POSIX-Maschine bekam sie zurück, wie sie eingecheckt war.

  **Die dritte Stelle: `beutebuch.py`.** `archiviere` schreibt aktives Buch
  und Archiv neu, `set` das aktive Buch — alle drei lesen mit `read_text`
  (universal newlines) und schrieben mit `write_text` (Übersetzung). Ein
  einziges `beutebuch.py set HM-1 erledigt` rüstete damit das *ganze*
  Beutebuch um. Anders als bei den Konfigurationen fängt hier nichts auf: Das
  Beutebuch liegt unter dem Plan-Ordner, dessen Name konfigurierbar ist — das
  Fragment aus `BL-136` kann es nicht mit einer festen Regel treffen
  (nachgemessen im Feldprojekt: `attr/` leer).

  **Die pwsh-Bahn hatte den Fehler nie.** [`pwsh/install.ps1`](pwsh/install.ps1)
  schreibt über `[System.IO.File]::WriteAllText`, und das übersetzt keine
  Zeilenenden. Getroffen hat es die Bahn, von der alle annahmen, sie laufe
  ohnehin nur unter Linux — dieselbe Annahme wie in `BL-131` und `BL-133`,
  nur andersherum.

  Behoben mit `p.open("w", …, newline="")` an allen fünf Stellen — nicht mit
  `write_text(…, newline=…)`, denn den Parameter gibt es erst ab Python 3.10,
  und das Kit verlangt 3.8.

  **Der Abgleich musste mitziehen.** `--update` rendert die Kit-Fassung von
  `TEAM.md`/`CLAUDE.md` frisch und vergleicht sie gegen die installierte.
  Nach diesem Fix ist die frische LF und eine vorher installierte CRLF —
  `diff` hätte **jede** Zeile als abgewichen gemeldet und den Anwender vor
  eine Inhaltsänderung gestellt, die keine ist. Ein stiller Fehler, gegen
  einen lauten Fehlalarm getauscht, ist kein Fortschritt (Bauart `BL-14`).
  `--strip-trailing-cr` steht deshalb auch in dem Befehl, den die Meldung zum
  Nachsehen nennt: Wer dort ein anderes Bild sieht als der Installer, sucht
  an der falschen Stelle.

  Unter Test:
  [`test_bl137_zeilenenden_beim_schreiben.py`](geteilt/tests/test_bl137_zeilenenden_beim_schreiben.py)
  — Verhalten *und* Quelltext nebeneinander, mit derselben Begründung wie bei
  `BL-129`: Unter Linux ist `os.linesep` schon `\n`, ein reiner
  Verhaltenstest wäre auf der Maschine, auf der das Kit meistens gebaut wird,
  auch ohne den Fix grün. Die Quelltext-Zusicherungen prüfen über den
  Syntaxbaum statt über Textsuche — der erste Entwurf schlug an der Stelle
  an, die den Fehler *erklärt*, und hätte gefordert, die Begründung zu
  löschen.

- **`BL-136` — die Regel gegen `bad interpreter` schützte das Kit, nicht die
  Projekte.** ⚠️ **Feldbefund**, aufgefallen beim Committen von
  `Feld B`: Git meldete für jede Datei
  `LF will be replaced by CRLF the next time Git touches it`.

  Das Kit-Repo trägt seit Langem eine `.gitattributes` mit
  `* text=auto eol=lf`, und ihr Kopf nennt den Grund ausdrücklich: Unter Git
  for Windows ist `core.autocrlf=true` der Auslieferungswert, ein Klon landet
  dann mit CRLF im Arbeitsbaum, an der Shebang-Zeile hängt ein
  Wagenrücklauf, und bash sucht einen Interpreter, dessen Name auf genau
  dieses unsichtbare Zeichen endet:

  ```
  bash: ./ralph.sh: /usr/bin/env: bad interpreter: No such file or directory
  ```

  Nur: Diese Datei liegt im **Kit**. Kein Installer hat je eine in ein
  Zielprojekt gelegt — es gab dafür nicht einmal eine Vorlage. Die Regel
  schützte damit genau den Ort nicht, an dem das Kit im Feld läuft.

  **Warum es so lange unbemerkt blieb.** Der Fall entsteht *nicht* bei der
  Installation — der Installer schreibt mit LF, und unmittelbar danach läuft
  alles. Er entsteht beim nächsten **Klon oder Checkout**: später, meist auf
  einer anderen Maschine, mit einer Meldung, die nach einer kaputten
  Installation aussieht statt nach einer Zeileneinstellung. Und auf einem
  POSIX-Wirt steht `core.autocrlf` per Default auf `false` — wer das Kit
  unter Linux entwickelt, sieht den Fall nie. Dieselbe Blindstelle wie bei
  `BL-126` und `BL-129`…`BL-131`.

  Neu: [`bootstrap/gitattributes.fragment`](bootstrap/gitattributes.fragment),
  in beiden Installern behandelt wie das `gitignore.fragment` — bei der
  **Erstinstallation** ergänzt, beim **Update** gemeldet, weil die Datei dem
  Projekt gehört (Bauart `BL-109`). Die Meldung nennt auch den zweiten
  Schritt, `git add --renormalize .`: Ohne ihn wirkt der Nachtrag erst beim
  nächsten Klon, und der Abstand zwischen Ursache und Wirkung entstünde noch
  einmal.

  **Das Fragment hält sich zurück.** `* text=auto eol=lf` ist im Kit-Repo
  richtig und als Vorlage falsch: Es gälte für den Code des Projekts mit, und
  ob der LF oder CRLF trägt, ist nicht die Entscheidung des Teams. Geregelt
  werden die Dateiarten, die das Kit *mitbringt* — dieselbe Zurückhaltung,
  die `gitignore.fragment` seit jeher übt.

  Unter Test:
  [`test_bl136_zeilenenden_im_zielprojekt.py`](geteilt/tests/test_bl136_zeilenenden_im_zielprojekt.py) —
  am Quelltext, weil der Fall auf dem Wirt, auf dem die Suite meistens läuft,
  gar nicht herstellbar ist. Mitgeprüft wird die Reihenfolge: In
  `.gitattributes` gewinnt die spätere Zeile, und stünde die Sammelregel
  hinter der `.cmd`-Ausnahme, wäre diese stillschweigend aufgehoben.

- **`BL-135` — die pwsh-Bahn rechnete in der OEM-Codepage der Konsole.**
  ⚠️ **Feldbefund**, gefunden von [`pwsh/kit-test.ps1`](pwsh/kit-test.ps1)
  Schritt 6 — und zwar erst, **nachdem** `BL-134` den Schritt davor repariert
  hatte. Bis dahin stieg der Selbsttest in Schritt 5 aus und hat Schritt 6 nie
  erreicht.

  `[Console]::OutputEncoding` ist unter Windows die OEM-Codepage der Konsole
  (auf der Fundmaschine **850** — noch einmal eine andere als die cp1252 aus
  `BL-133`). PowerShell benutzt sie für **zweierlei**:

  **Beim Schreiben** — die harmlose Hälfte. Die Rollen melden mit
  `[Console]::Out.WriteLine` (Aufrufkonvention Punkt 5). cp850 kennt keinen
  Geviertstrich; .NET ersetzt ihn beim Kodieren still durch einen Bindestrich.
  Aus `[ralph] DRY-RUN — kein Claude-Aufruf.` wurde im umgelenkten Log
  `[ralph] DRY-RUN - kein Claude-Aufruf.` Kein Fehler, keine Meldung, ein
  anderes Zeichen.

  **Beim Lesen** — und hier hängt eine **Entscheidung** daran. PowerShell
  dekodiert die Ausgabe *nativer* Prozesse mit derselben Kodierung. Die
  Werkzeuge unter [`geteilt/tools/`](geteilt/tools/) schreiben seit `BL-133`
  ausdrücklich UTF-8; als cp850 gelesen wird aus dem `ü` in `überholt`
  (U+00FC) das Zeichenpaar `├╝` (U+251C U+255D). Der Filter in
  [`vollautomatik.ps1`](pwsh/entry/vollautomatik.ps1)

  ```powershell
  Where-Object { $_ -and $_ -notmatch 'erledigt|überholt' }
  ```

  trifft dann nicht mehr: Ein **überholter Fund bleibt in der Liste der
  offenen Arbeit stehen**, und die Fixphase arbeitet an etwas, das erledigt
  ist. `erledigt` ist reines ASCII und funktionierte die ganze Zeit — nur der
  Umlaut fiel durch.

  **Nicht die Schuld von `BL-133`.** Naheliegender Verdacht, und er ist falsch:
  Vorher schrieben die Werkzeuge cp1252, als cp850 gelesen wurde aus dem
  Umlaut `³`. Auch kein Treffer. Der Pfad war vorher kaputt und danach — nur
  mit einem anderen falschen Zeichen. Was `BL-133` geändert hat: Die
  Werkzeugseite spricht jetzt **eindeutig** UTF-8, und damit ist die Leseseite
  überhaupt erst reparierbar. Zwei Enden einer Leitung; eines allein
  festzuziehen genügt nie.

  Behoben in [`pwsh/lib.psm1`](pwsh/lib.psm1) — dort und nicht in den
  Entrypoints, weil die Bibliothek die eine Stelle ist, die **jede** Rolle
  durchläuft. `[Console]::OutputEncoding` und `$OutputEncoding` (die
  Gegenrichtung: was an native Prozesse *übergeben* wird) auf UTF-8, beide
  **ohne BOM** — das ist eine Kodierung für einen Strom, nicht für eine Datei.

  Unter Test:
  [`test_bl135_kodierung_an_der_prozessgrenze.py`](geteilt/tests/test_bl135_kodierung_an_der_prozessgrenze.py) —
  am **Verhalten**, mit gestellter Codepage 850. Ein Test, der auf eine
  cp850-Konsole *wartet*, liefe genau einmal: auf der Maschine, auf der der
  Fund schon gemacht ist.

  **Die Empfängerseite gehört dazu — eine Leitung hat zwei Enden.** Nach dem
  Fix auf der Schreibseite fiel im Selbsttest eine Prüfung, die vorher grün
  war: `kit-test.ps1` fängt einen kompletten Vollautomatik-Lauf auf und
  vergleicht ihn mit Mustern aus Umlauten und Geviertstrichen. Die Rollen
  schrieben nun korrekt UTF-8 — der auffangende Prozess dekodierte weiter
  cp850, und aus `über RALPH_CAP` wurde `├╝ber RALPH_CAP`. Die Prüfung fiel,
  obwohl der Lauf richtig war.

  Das **Produkt war davon nicht betroffen**:
  [`vollautomatik.ps1`](pwsh/entry/vollautomatik.ps1) importiert `lib.psm1`,
  bevor es in `Rolle-Starten` auffängt, und erbt die Einstellung damit. Vier
  eigenständige pwsh-Skripte taten es nicht — `install.ps1`,
  `kit-einrichten.ps1`, `pruefe-windows.ps1`, `team-auth-setup.ps1` — und
  `kit-test.ps1` als fünftes. Alle fünf setzen die Kodierung jetzt selbst.
  Gefunden hat sie nicht das Auge, sondern der Wächter, der zu diesem Zweck
  dazukam: *wer Prozessausgabe auffängt und `lib.psm1` nicht importiert, muss
  UTF-8 selbst einstellen.*

- **`BL-134` — der Selbsttest praeparierte sich seinen eigenen roten Test.**
  Gefunden beim ersten Lauf von [`pwsh/kit-test.ps1`](pwsh/kit-test.ps1) auf
  der Zielmaschine. Schritt 5 stellt einen gelebten Projektstand her, um zu
  belegen, dass `-Update` Projektdaten nicht anfasst — und schreibt dafür den
  Smoke-Test in **beide** Konfigurationen zurück. Die Zeile für `team.config.sh`
  ist korrekt BOM-los; die zwei Zeilen tiefer für `team.config.ps1` war
  mitkopiert und damit ebenfalls BOM-los. Für PowerShell-Quelltext ist das
  genau die Verletzung, gegen die `BL-113` steht.

  Die Folge war kein Zeichenfehler, sondern ein **Abbruch mit falschem
  Fingerzeig**: Der anschließende `install.ps1 -Update` fährt seinerseits die
  Regressionstests, die meldeten `test_powershell_quelltext_traegt_bom` als
  Fehlschlag (`1 failed, 512 passed`), und `kit-test.ps1` brach mit
  *„install.ps1 -Update schlug fehl"* ab. Der Installer hatte nichts falsch
  gemacht — die Vorbereitung hatte die Datei kaputtgemacht. Das ist die
  teuerste Bauart Fehlschlag: volle Laufzeit (2 × 13 min) für einen Befund,
  der auf die falsche Stelle zeigt.

  Unter Test:
  [`test_bl113_bom_regel.py`](geteilt/tests/test_bl113_bom_regel.py) —
  `test_wer_powershell_quelltext_SCHREIBT_setzt_das_bom`. Die Regel bindet
  nicht mehr nur die **ausgelieferten** Dateien, sondern jede Stelle im Kit,
  die zur Laufzeit eine `.ps1` schreibt. Geprüft wird am Quelltext: Die Wirkung
  ist nur unter Windows PowerShell 5.1 sichtbar, die Verwechslung aber überall.
  Datenschreiber (Ledger, Kostenlogs, Beutebuch) sind ausgenommen und müssen es
  sein — dort ist BOM-los richtig.

- **`BL-133` — der Windows-Lauf war rot, und keiner der 68 Fehlschläge kam aus
  dem Kit.** ⚠️ **Feldbefund, dritter Windows-Lauf** (`Feld B`,
  `68 failed, 436 passed`). **65** dieser Fehlschläge trugen wörtlich dieselbe
  Zeile: *„Python was not found …"*. Das ist `BL-131`, und der war abgetragen —
  nur nicht überall. `BL-131` hat **drei** Orte gezählt; der Name stand an
  **vier weiteren**:

  * **Die Entrypoints.** [`bash/entry/team-status.sh`](bash/entry/team-status.sh)
    fünfmal, [`bash/entry/vollautomatik.sh`](bash/entry/vollautomatik.sh)
    dreimal — beide sourcen `team/lib.sh` und *hätten* `$TEAM_PYTHON` gehabt.
    Die Wirkung war ungleich: Im Statusskript wurden aus Beträgen **leere**
    Zeichenketten (`real via API abgerechnet:  USD`) — nicht null, nicht
    Fehler, leer. In `vollautomatik.sh` saß der Aufruf in `budget_ok`; der
    Store-Alias endet mit **49**, also ≠ 0, und das las die Bedingung als
    *„Deckel nicht überschritten"*. Der Lauf lief weiter, und zwar genau dann,
    wenn er hätte anhalten sollen.
  * **Der Harnisch.** `lib.sh` nimmt den Namen aus `team.config.sh`; der
    Harnisch ist aber kein installiertes Projekt. Er sourct die Bibliothek
    direkt, und dann greift deren POSIX-Default. Für die zwei Werkzeugzeilen
    löste `werkzeug_wert()` das längst auf — für die **dreizehn Aufrufe in der
    Bibliothek** hatte es niemand nachgezogen. `basis_umgebung()` trägt
    `TEAM_PYTHON` jetzt mit, wie im Feld die Konfiguration.
  * **Neun einzelne Testdateien**, die ihre Umgebung weiter selbst bauten —
    mit einem Suchpfad aus festen POSIX-Verzeichnissen. Unter Windows liegt
    dort nichts: kein `git`, kein `python`, keine Agenten-CLI. Die fünfte
    Annahme, die der Sammeltest aus `BL-130` noch nicht kannte.
  * **Die Konfiguration eines gelebten Projekts** — der bittere Teil. `--update`
    fasst `team.config.*` bewusst nicht an (Projektdaten). Ein Projekt, das
    **vor** `BL-122`/`BL-131` eingerichtet wurde, trägt darin `python3`; die
    Vorlagen hatten damals gar keinen Platzhalter, es gab nichts zu füllen.
    Diese Projekte bekommen die Heilung also **nie**, auf **keiner** Bahn: Im
    Feldprojekt war `team.config.ps1` genauso betroffen wie `team.config.sh` —
    und die pwsh-Bahn ist dort die einzige, die benutzt wird.

  Beide Installer prüfen den konfigurierten Interpreter jetzt im Update-Pfad,
  in der Bauart von `BL-109` (`.gitignore`-Abgleich): geprüft wird der
  **Start**, nicht die Existenz (`command -v` *findet* den Alias — Lehre
  `BL-122`); **gemeldet**, nicht repariert, mit der nachzutragenden Zeile
  daneben. Ebenso gemeldet wird seit jetzt, dass `--nur-pwsh`/`--nur-bash` beim
  **Update** die Dateien der abgewählten Bahn nur nicht mehr aktualisiert, sie
  aber liegen lässt — und die Testsuite entscheidet an genau dieser Anwesenheit,
  welche Bahn sie fährt. Gelöscht wird nichts (Lehre `BL-12`).

- **`BL-133` (zweiter Fund) — die Python-Werkzeuge schrieben ihre Ausgabe in der
  Locale des Wirts.** Drei Fehlschläge desselben Laufs trugen nicht *„Python was
  not found"*, sondern ein Ersatzzeichen mitten im Wort:
  `assert 'an Frank übergeben' in '… an Frank �bergeben …'`.

  Gelesen und geschrieben wird in [`geteilt/tools/`](geteilt/tools/) überall mit
  ausdrücklichem `encoding="utf-8"` (`BL-113`, `BL-129`) — für `stdout`/`stderr`
  galt weiter Pythons Default, und der ist unter Windows die ANSI-Codepage der
  Maschine. Der Statuswert verließ das Werkzeug als cp1252-Bytes, der Aufrufer
  liest UTF-8, aus dem Umlaut wurde `U+FFFD`.

  Die Wirkung war kein Zeichenfehler, sondern ein **falsches Urteil**:
  `frank.sh` verglich den zurückgegebenen Status mit *„an Frank übergeben"*,
  fand keine Übereinstimmung und meldete *„Kein Fund … nichts zu tun."* — vor
  einem Beutebuch, in dem genau der stand. Die Fixphase lief an jedem
  übergebenen Fund vorbei: dieselbe Wirkung wie `BL-1`, aus einer völlig
  anderen Richtung. Alle drei Werkzeuge stellen ihre Ausgabeströme jetzt beim
  Start auf UTF-8 — nicht per `PYTHONIOENCODING`, denn das müsste jeder
  Aufrufer setzen, und eine Zusicherung, die an fünf Stellen wiederholt werden
  muss, ist eine, die eine Stelle vergisst.

  Unter Test:
  [`test_bl133_interpreter_und_ausgabe.py`](geteilt/tests/test_bl133_interpreter_und_ausgabe.py) —
  hier **am Verhalten** und nicht am Quelltext, weil beide Fälle auch auf einem
  Linux-Wirt fallen, sobald jemand sie zurückdreht. Die Locale wird dafür
  gestellt (`PYTHONIOENCODING=cp1252`) statt vorausgesetzt.

- **`BL-131` — die Bash-Bahn verdrahtete `python3`, auch unter Windows.**
  ⚠️ **Feldbefund, zweiter Windows-Lauf.** An drei Stellen stand der Name des
  Interpreters fest im Text, jedes Mal mit derselben Begründung: *„dieser
  Installer läuft unter Linux"*. Unter **Git for Windows** läuft er das nicht.

  * [`bash/lib.sh`](bash/lib.sh) — **dreizehn** Aufrufe (`python3 -c '…'`).
  * [`bash/entry/team.config.sh`](bash/entry/team.config.sh) — `TEAM_KOSTEN_TOOL`
    und `TEAM_BEUTEBUCH_TOOL` mit eingebautem `python3`, **ohne Platzhalter**.
  * [`bash/install.sh`](bash/install.sh) — der Installer selbst und der Wert,
    den er in **beide** Konfigurationen schreibt.

  Unter Windows ist `python3` nicht abwesend, sondern **belegt**:
  `%LOCALAPPDATA%\Microsoft\WindowsApps\python3.exe` ist der
  App-Execution-Alias aus dem Microsoft Store. `command -v` findet ihn, der
  Aufruf startet den Store und meldet *„Python was not found"*, Exit 49. Tot
  waren damit `team_promise_in`, `team_result_meldet_erfolg`,
  `team_429_reset_epoch` und die Budget-Summen — also genau die Funktionen, an
  denen Geld und Abbruchentscheidungen hängen.

  **Warum es so lange unbemerkt blieb.** Der Fund ist zeichengleich mit
  `BL-122`/`BL-125`, und `Finde-Python` löst ihn auf der pwsh-Bahn seit Langem;
  die pwsh-Bahn hat die dreizehn Blöcke sogar ganz durch native Ausdrücke
  ersetzt. Die Bash-Bahn hat es nie nachgezogen, weil sie als *„die
  Linux-Bahn"* galt und niemand sie unter Windows gefahren hat. Das ist die
  Doppelbahn-Drift, gegen die der gemeinsame Harnisch gebaut wurde — an einer
  Stelle, die kein Test berührte.

  Bitter dabei: Ein Windows-Projekt bekam eine **korrekte** `team.config.ps1`
  und eine **kaputte** `team.config.sh` daneben. Beide Installer schreiben
  beide Konfigurationen (`BL-126`) — die eine war seit jeher halb blind, weil
  es dort gar keinen Platzhalter zu füllen gab.

  Behoben: `TEAM_PYTHON` als Bibliotheks-Default nach Vertrag Punkt 6, beide
  Werkzeugzeilen davon abgeleitet, `{{PYTHON}}` jetzt auch in der
  `.sh`-Vorlage, und `finde_python()` in `install.sh` als Gegenstück zu
  `Finde-Python` — **plattformabhängige Reihenfolge** (`python` vor `python3`
  unter Windows) und **Start *und* Version** als Probe, weil `command -v`
  allein den Store-Alias findet.

  Unter Test:
  [`test_bl131_python_name_ist_maschinensache.py`](geteilt/tests/test_bl131_python_name_ist_maschinensache.py) —
  sieben Zusicherungen, davon fünf am Quelltext, weil `python3` unter Linux
  richtig ist und ein Verhaltenstest den Rückfall dort nicht meldete.

- **`BL-132` — `text=True` ohne Kodierung machte `stdout` zu `None`.**
  ⚠️ **Feldbefund, zweiter Windows-Lauf — und die Erklärung für ein Rätsel aus
  `BL-130`.** 77 `subprocess`-Aufrufe der Testsuite standen auf `text=True`
  ohne `encoding=`. Die Ausgabe des Kindprozesses wird dann in der **Locale des
  Wirts** dekodiert; auf einem deutschen Windows ist das cp1252, und das erste
  UTF-8-Byte wirft `UnicodeDecodeError`.

  Der Fehler fällt aber **im Reader-Thread von `subprocess`** an. Der Aufrufer
  sieht keine Ausnahme — er bekommt `stdout is None`. Der Test scheitert
  Zeilen später mit `'NoneType' object has no attribute 'splitlines'` bzw.
  `argument of type 'NoneType' is not iterable`, und pytest meldet die wahre
  Ursache nur als **Warnung**, die in einem roten Lauf niemand liest. Genau
  daran ist die erste Analyse hängengeblieben: Der `NoneType` war aus dem
  Testcode heraus nicht erklärbar, weil `capture_output=True` ihn nicht
  erzeugen *kann* — die Ursache lag eine Ebene tiefer.

  Wo die Dekodierung nicht warf, log sie: `Rolle siehe CLAUDE.md â€” lies sie
  zuerst.` Dasselbe Muster, nur ohne Ausnahme.

  Behoben: `encoding="utf-8", errors="replace"` an allen 77 Stellen. Der
  Sammeltest in `BL-130` hält es fest — `text=True` ohne `encoding=` fällt ab
  jetzt auf **jedem** Wirt auf.

  Ebenfalls hier berichtigt: Das Entrypoint-Muster des `BL-130`-Wächters
  verlangte, dass die Argumentliste direkt nach dem Skriptnamen endet, und
  ließ `["./team-status.sh", "--budget"]` durch. Fünf Tests blieben deshalb
  rot, während der Wächter grün meldete — ein Wächter, der die Hälfte der
  Fälle nicht sieht, ist schlimmer als keiner.

- **`BL-130` — die Testsuite maß unter Windows sich selbst, nicht das Kit.**
  ⚠️ **Feldbefund, dieselbe Windows-Maschine wie `BL-113` und
  `BL-122`…`BL-128`.** Der erste Lauf der Regressionssuite unter nativem
  Windows meldete **160 Fehlschläge**. Keiner davon kam aus dem Kit. Der
  Harnisch in `geteilt/tests/conftest.py` war für einen POSIX-Wirt
  geschrieben, und das stand nirgends — es war einfach so.

  Vier Annahmen trugen dort nicht:

  1. **`bash` im PATH ist eine Bash.** Unter Windows ist es fast immer
     `C:\Windows\System32\bash.exe`, der WSL-Launcher. Ohne installierte
     Distro schreibt der eine **UTF-16-Diagnose nach stdout** und endet
     mit 1. Ein Test, der damit einen Konfigwert liest, bekommt eine
     Zeichenkette voller NUL-Bytes — und die Meldung, die der Mensch sieht,
     lautet `ValueError: mkdir: embedded null character in path`. Zwölf
     Tests scheiterten so; keine dieser Meldungen nennt die Ursache.
  2. **Ein Skript ist ausführbar, weil das x-Bit gesetzt ist.**
     `subprocess.run(["./ralph.sh"])` verlässt sich auf den Shebang; Windows
     liest keinen. 24 Tests endeten mit
     `OSError: [WinError 193] %1 is not a valid Win32 application`.
  3. **Der PATH wird mit `:` zusammengesetzt.** Unter Windows trennt `;`.
     Der `claude`-Stub, den ein Test gerade gelegt hatte, wurde nie gefunden.
  4. **Ein Kindprozess braucht nur `HOME` und `PATH`.** Unter Windows braucht
     er `SystemRoot` (sonst antwortet jeder Prozessstart mit einem
     COM+-Registry-Fehler) und `PATHEXT` (sonst findet PowerShell kein
     einziges `.exe` — `git` ist dann *not recognized*, und **jeder** Test,
     der ein Wegwerf-Repo baut, fällt). Das traf auch die **pwsh**-Bahn, die
     mit der Plattformfrage sonst nichts zu tun hat.

  Dazu, aus derselben Wurzel: 30 Stellen schrieben `python3` fest — den Namen,
  den es unter Windows nicht gibt (`Finde-Python` in `install.ps1` löst genau
  deshalb `python` vor `python3` auf, **BL-125**). Was `where python3` dort
  findet, ist der App-Execution-Alias aus dem Microsoft Store.

  **Warum das ein eigener Fund ist und keine Fußnote.** Ein roter Lauf, dessen
  Fehler nicht vom Prüfgegenstand kommen, ist schlimmer als ein ausgelassener:
  Er kostet dieselbe Zeit und liefert eine Zahl, der niemand mehr glaubt.
  `BL-129` lag in dieser Liste und war von den 159 anderen nicht zu
  unterscheiden. Betroffen ist auch der **Selbsttest der Erstinstallation**
  (`BL-127`) — der lief auf Windows in genau diese 160 Fehlschläge.

  Behoben in `conftest.py` als eine Plattformschicht, die die vier Annahmen an
  **einer** Stelle auflöst statt in 21 Testdateien: `BASH` (sucht Git for
  Windows, **schließt den WSL-Stub in System32 aus**), `entrypoint_aufruf()`,
  `pfad_voran()`, `basis_umgebung()` und `werkzeug_wert()`. Findet sich keine
  echte Bash, wird die Bash-Bahn **mit Begründung übersprungen** statt rot —
  ein WSL-Stub, der UTF-16-Müll liefert, beweist nichts über das Kit. Die
  Übersprungenen stehen in der Doppelbahn-Quote am Ende jedes Laufs.

  Unter Test:
  [`test_bl130_harnisch_plattformannahmen.py`](geteilt/tests/test_bl130_harnisch_plattformannahmen.py).
  Die Bash-Auflösung wird mit **gestellter Plattform** gefahren — der Zweig ist
  sonst nur unter Windows erreichbar und wäre genau die Bauart „Zweig, der nie
  gefahren wurde", gegen die `BL-126`…`BL-128` stehen. Ein Sammeltest hält die
  vier Annahmen über alle Testdateien fest; er fällt auf **jedem** Wirt,
  sobald eine Datei wieder `["bash", …]` oder `"python3 team/tools/…"`
  schreibt.

- **`BL-129` — das Ledger bekam unter Windows in jeder Zeile ein CR-Byte.**
  ⚠️ **Der Befund, der unter den 160 aus `BL-130` lag.**
  `_ledger_zeile_ersetzen()` in `kosten.py` schrieb die Datei mit
  `os.fdopen(fd, "w")`, also im Textmodus mit `newline=None`. Der übersetzt
  jedes `\n` in `os.linesep` — unter Windows in `\r\n`. Betroffen war nicht
  die neue Zeile allein: Die Funktion schreibt die Datei **vollständig neu**,
  also bekamen Kopfzeile und alle Bestandszeilen bei **jedem**
  `akteur-abschluss` ein CR dazu.

  **Genau dieses Byte ist der Schaden, gegen den `HM-36`, `HM-37` und `HM-38`
  die Feldwerte sanitisieren**: Ein rohes CR wird beim nächsten Einlesen unter
  universal newlines als Zeilenumbruch gelesen und zerlegt die Zeile. Drei
  Funde, drei Tests, eine Sanitisierungsfunktion — und die Plattform setzte
  das Byte hinterher wieder ein. Die Absicherung konnte den Fall nicht fangen:
  Sie greift auf die **Feldwerte**, eine Schicht über dem Schreibvorgang. Eine
  Absicherung, die eine Schicht zu früh sitzt, sieht aus wie eine und ist
  keine — dieselbe Bauart wie `BL-15`/`BL-17`.

  Zweite Hälfte, Bauart `BL-125`: Dieselben Aufrufe nannten **keine
  Kodierung**, galten also in der Locale des Wirts. Auf einem deutschen
  Windows ist das cp1252. Eine Notiz mit Umlaut wandert dann als cp1252 in die
  Datei; sobald sie den Rechner wechselt, ist sie Mojibake, und
  `kosten.py ledger` bricht auf einem UTF-8-Wirt mit `UnicodeDecodeError` ab.

  Behoben: `newline=""` und `encoding="utf-8"` am Schreibvorgang, `encoding`
  an **allen** Lesestellen (die Kostenlogs mit `utf-8-sig`, weil Windows
  PowerShell 5.1 sie mit BOM schreibt — `BL-113`/Stufe 3). Ein vor dem Fix
  entstandenes CRLF-Ledger **heilt beim nächsten Schreibzugriff**, statt den
  Schaden weiterzutragen.

  Unter Test:
  [`test_bl129_ledger_zeilenende_und_kodierung.py`](geteilt/tests/test_bl129_ledger_zeilenende_und_kodierung.py).
  Neben den Verhaltenstests steht eine **Quelltext-Zusicherung**: Unter Linux
  ist `os.linesep` bereits `\n` und die Locale praktisch immer UTF-8 — ein
  rein verhaltensbasierter Test wäre auf der Maschine, auf der er meistens
  läuft, auch **ohne** den Fix grün und meldete den Rückfall genau dort nicht,
  wo er gebaut wird. Dieselbe Überlegung wie bei `BL-126`.

- **`BL-126` — ein mit `--nur-pwsh` installiertes Projekt ließ sich nicht
  aktualisieren.** ⚠️ **Feldbefund, dieselbe Windows-Maschine wie
  `BL-122`…`BL-125`.** Der Update-Pfad **beider** Installer erkannte eine
  Installation nur an `team.config.sh`. Genau die gibt es in einem einbahnig
  pwsh installierten Projekt nicht — der Installer erklärte es für *keine*
  T.E.A.M.-Installation und stieg mit Exit 2 aus, **bevor** er die fehlende
  Bahn nachziehen konnte.

  Damit war der Rückweg, den `BL-119` ausdrücklich verspricht („ein Update
  ohne Schalter macht das Projekt wieder vollständig"), in dieser Richtung
  versperrt: Die Abwahl war die Einbahnstraße, die sie nicht sein darf. Auf
  der pwsh-Bahn wiegt das schwerer als auf der anderen — ein Windows-Projekt
  ohne bash ist der **Normalfall**, für den sie gebaut ist.

  **Warum es durchrutschte, steht im Selbsttest selbst.** `kit-test.sh`
  Stufe 8 bewies den Rückweg — für `--nur-bash`. Also für die Richtung, in
  der die Datei, an der alles hängt, zufällig vorhanden ist. Die andere
  Richtung ist nie gefahren worden.

  Behoben auf beiden Bahnen: Als Merkmal zählt jede der beiden
  Konfigurationen, und fehlt die `.sh`, werden die Projektwerte aus der
  `.ps1` gelesen (`$TEAM_X = Team-Wert 'TEAM_X' 'wert'` — gelesen, nicht
  gesourct). Aus **welcher** Quelle sie stammen, steht jetzt in der Ausgabe:
  Ein stiller Rückfall auf die Auslieferungswerte gäbe der zurückgeholten
  Bahn eine andere Guard-Grenze als der, die schon läuft.

  Unter Test: `kit-test.sh` Stufe 8 fährt jetzt **beide** Richtungen als
  echte Installation, und
  [`test_bl126_update_beide_konfigurationen.py`](geteilt/tests/test_bl126_update_beide_konfigurationen.py)
  hält die Zusicherung am Quelltext beider Bahnen fest — der Lauf kann die
  pwsh-Fassung auf einer Maschine ohne PowerShell nicht prüfen, und genau
  dort ist der Fehler aufgetreten.


- **`BL-127` — jede frische Installation hat ihre Regressionstests
  übersprungen.** `team_pytest()` war **innerhalb** des `--update`-Blocks
  definiert. Bash definiert eine Funktion erst, wenn die Definition
  *ausgeführt* wird; auf dem Erstinstallations-Pfad wurde der Block nie
  betreten. Der Selbsttest rief eine Funktion auf, die es nicht gab
  (`team_pytest: command not found`), fing den Fehlschlag im `if` ab und
  meldete in Gelb „pytest nicht gefunden — Regressionstests übersprungen".

  Das ist genau die Prüfung, für die `BL-124` einen Tag zuvor gebaut wurde —
  tot auf dem Weg, auf dem sie am meisten zählt. Die Einrückung tarnte es:
  Die Funktion stand in Spalte 0 und sah nach oberster Ebene aus. Die
  pwsh-Bahn war **nicht** betroffen (dort steht `Finde-Pytest` oben), also
  stille Drift zwischen zwei Fassungen derselben Lehre.

  Gefunden nicht durch Lesen, sondern durch einen **Trockenlauf** mit einem
  Schalter, den sonst niemand benutzt. Behoben durch Herausziehen der
  Definition; `kit-test.sh` Stufe 2 sieht jetzt nach, ob der Installer seine
  Tests **wirklich gefahren** hat (er hatte 442 Fälle grün, sobald die
  Funktion erreichbar war). Statisch festgehalten in
  [`test_bl127_selbsttest_der_erstinstallation.py`](geteilt/tests/test_bl127_selbsttest_der_erstinstallation.py).


- **`BL-128` — eine gelungene Installation meldete sich selbst als kaputt.**
  Der Selbsttest lief mit einem ungeprüften Glob: `for f in "$ZIEL"/*.sh`
  reicht bei null Treffern das **Muster** durch, `bash -n "$ZIEL/*.sh"`
  scheitert an einer Datei namens `*.sh`, und heraus kam
  `✗ Syntaxfehler: *.sh` samt Exit 1. Getroffen hat es jede mit `--nur-pwsh`
  installierte Ablage — dort *gibt* es keine `.sh`, und das ist kein Defekt,
  sondern die Abwahl aus `BL-119`.

  Behoben an **beiden** Selbsttests (Erstinstallation und Update — ein Fix an
  nur einer Stelle wäre genau die halbe Arbeit, aus der solche Funde
  entstehen). Die leere Ablage wird jetzt benannt statt stillschweigend
  übersprungen: „keine .sh zu prüfen (Bash-Bahn abgewählt)". Unter Test in
  derselben Datei wie `BL-127`, dazu eine Zusicherung in `kit-test.sh`
  Stufe 8.


- **`BL-125` — `kosten.py` war unter Windows nicht ladbar, und das nahm alles
  mit.** ⚠️ **Feldbefund, dieselbe Windows-Maschine wie `BL-122`…`BL-124`.**
  `team-test.cmd` brach mit **21 Sammelfehlern** ab, alle mit demselben Satz
  am Ende: `ModuleNotFoundError: No module named 'fcntl'`.

  **Die sichtbare Hälfte war die harmlosere.** `fcntl` ist ein POSIX-Modul,
  und es stand als **ungeschützter Import auf Modulebene**. Damit fiel nicht
  die Sperre aus, für die es da war, sondern die **ganze Datei** — und mit ihr
  jeder Kostenpfad der pwsh-Bahn: `--akteur-abschluss`, `--rollen-abschluss`,
  `--ralph-abschluss`. Ein Lauf auf der nativen Windows-Bahn hätte seine
  Kosten nie in den Ledger geschrieben. Aufgefallen ist es an den Tests, weil
  21 Testdateien `kosten.py` importieren; getroffen hat es den Betrieb.

  **Warum es so lange unsichtbar blieb:** Die pwsh-Bahn ist auf der
  Entwicklungsmaschine nie gefahren (dort ist kein `pwsh`), und die
  Testsuite lief dort unter Linux, wo `fcntl` selbstverständlich da ist. Ein
  plattformgebundener Import fällt eben nicht dort auf, wo er geschrieben
  wird.

  Behoben, ohne die Zusicherung aufzugeben, für die die Sperre gebaut wurde
  (**HM-48**: zwei überlappende Abschluss-Aufrufe dürfen sich keine Zeile
  herausreißen). `fcntl` und `msvcrt` werden **weich** geladen; welcher
  Mechanismus greift, entscheidet `_lock_belegen()` zur Laufzeit — `flock`
  auf POSIX, eine Bytebereichssperre auf Byte 0 derselben Lock-Datei unter
  Windows. Beide sperren handle-bezogen, also auch zwischen zwei Threads
  desselben Prozesses. Weil die Windows-Sperre kein blockierendes Warten mit
  offenem Ende kennt, wartet der Windows-Zweig **30 Sekunden** gepollt und
  meldet danach mit Wortlaut, dass **nichts** geschrieben wurde. Fehlt beides,
  wird ebenfalls nichts geschrieben: Ein stiller Schreibvorgang ohne Sperre
  wäre `HM-48` zurück.

  Unter Test: [`test_bl125_kosten_ohne_fcntl.py`](geteilt/tests/test_bl125_kosten_ohne_fcntl.py),
  fünf Fälle. Der Windows-Fall wird **nachgestellt**, nicht abgewartet: ein
  Import-Blocker versteckt `fcntl` (und `msvcrt`) genau so, wie Windows es
  zeigt, und ein `msvcrt`-Doppel fährt die HM-48-Race auf dem Windows-Zweig —
  beide Zeilen müssen überleben, und die Spur der Sperre muss sich
  abwechseln. Der fünfte Fall prüft die **Klasse statt des Falls**: Kein
  Werkzeug unter `team/tools/` darf ein plattformgebundenes Modul
  ungeschützt auf Modulebene importieren. Gegenprobe gefahren: `kosten.py`
  aus `HEAD` zurückgespielt, **alle fünf** Fälle fallen.

  **Weiterhin blind geschrieben** wie `BL-122`…`BL-124`: Auf dieser Maschine
  ist kein Windows. Der Windows-Zweig ist gegen ein Doppel bewiesen, nicht
  gegen `msvcrt` selbst — der Rest, den `BL-117` ohnehin schon ausweist.


- **`BL-124` — pytest war installiert, und das Kit meldete „nicht gefunden".**
  ⚠️ **Feldbefund, dieselbe Windows-Maschine wie `BL-122` und `BL-123`.**
  Gesucht wurde ein **Name im PATH**, statt die Fähigkeit zu proben.
  `pip install pytest` legt die ausführbare Datei in ein Scripts- bzw.
  bin-Verzeichnis, das oft nicht im PATH steht — bei `--user` warnt pip beim
  Installieren sogar ausdrücklich davor. Das Modul ist dann da und
  importierbar; der Befehl ist es nicht.

  **Das Kit hat den Zustand selbst erzeugt.** `team-test.sh` empfahl wörtlich
  `pip install --user pytest` — also genau die Installationsart, deren
  Zielverzeichnis typischerweise fehlt — und meldete danach „pytest nicht
  gefunden", zusammen mit derselben Empfehlung noch einmal. Wer ihr folgt,
  landet in einer Schleife, aus der die Meldung nicht herausführt.

  Die zweite, leisere Hälfte: Ein `pytest` im PATH kann zu einer **anderen**
  Python-Installation gehören als das Python, unter dem `team/tools/` läuft.
  Dann laufen die Tests unter einem anderen Interpreter als der Code, den sie
  prüfen — grün, und trotzdem ohne Aussage. Der Modulaufruf über denselben
  Interpreter schließt beides zugleich aus.

  Behoben auf **beiden Bahnen** und an allen fünf Stellen, die pytest suchen:
  `team-test.sh`/`.ps1`, die Selbstverifikation in `install.sh`/`.ps1` (sie
  meldete „Regressionstests übersprungen", obwohl pytest da war), die
  Vorflug-Prüfung in `kit-einrichten.sh`/`.ps1` und `kit-test.ps1`. Überall
  gilt jetzt: erst `<python> -m pytest`, dann als **zweiter** Versuch ein
  `pytest` im PATH, dessen Interpreter man nicht kennt. Die Meldung im
  Fehlerfall sagt, dass **beide** Wege probiert wurden.

  Ein `set -e`-Fallstrick in der eigenen Ergänzung mitentschärft: Eine
  `&&`-Kette, deren erstes Glied im **Erfolgsfall** falsch ist, hätte
  `kit-einrichten.sh` beendet. Jetzt ein `if`.

  Unter Test: [`test_bl124_pytest_als_modul.py`](geteilt/tests/test_bl124_pytest_als_modul.py),
  zwei Fälle — der Modulweg muss versucht werden, **und** kein Hinweis darf
  `--user` empfehlen, ohne die PATH-Falle zu nennen. Gegenprobe gefahren:
  `team-test.sh` aus `HEAD` zurückgespielt, **beide** Fälle fallen namentlich.


- **`BL-123` — die neun `.cmd`-Aufrufer riefen `pwsh` blank auf.**
  ⚠️ **Feldbefund, dieselbe Windows-Maschine wie `BL-122`.** Fehlt PowerShell 7
  im PATH **genau dieser** cmd-Sitzung, war
  `'pwsh' is not recognized as an internal or external command` die einzige
  Auskunft, die der Anwender bekam — eine Meldung über `cmd`, nicht über das
  Kit. Sie nennt weder Ursache noch Ausweg und sieht aus wie eine kaputte
  Installation.

  Das Kit kannte diese Falle bereits und hatte sie an anderer Stelle gelöst:
  `Team-ClaudeBefehl` löst `claude` über `Get-Command` auf und meldet den
  Fehlschlag mit eigenem Wortlaut, weil eine gescheiterte Auflösung sonst wie
  ein Auth-Fehler aussieht. Für den Interpreter, der die **ganze Bahn** trägt,
  galt dieselbe Lehre nicht — obwohl er die empfindlichere Stelle ist: Wer
  `claude` nicht findet, hat ein Kit, das läuft und sich beschwert. Wer `pwsh`
  nicht findet, hat gar nichts.

  Alle neun `.cmd` lösen `pwsh` jetzt über den PATH und die üblichen
  Installationsorte auf (`%ProgramFiles%`, `%ProgramW6432%`, `WindowsApps`).
  Scheitert das, nennen sie die Ursache, dass Windows PowerShell **5.1 nicht
  genügt**, den `winget`-Befehl und die Notwendigkeit einer **neuen** Sitzung —
  und enden mit Exit 127 statt mit einer Fremdmeldung.

  **Der generierte Launcher unter `~\.claude\scripts\` hatte dieselbe
  Zeile** und ist mitbehandelt. Dazu ein Folgefund: Eine **veraltete** Fassung
  davon wäre als „zeigt woandershin" abgelehnt worden und still kaputt
  geblieben. Sie wird jetzt nachgezogen — mit Sicherung daneben und nur, wenn
  sie erkennbar auf dieselbe Kit-Datei zeigt. Dieselbe Lehre wie `A.12.1`: Ein
  veralteter Aufrufer meldet sich nicht, er behauptet eines Tages, das Kit sei
  nicht da.

  Unter Test: [`test_bl123_pwsh_aufloesung.py`](geteilt/tests/test_bl123_pwsh_aufloesung.py),
  zwei Fälle — kein blanker Aufruf, **und** jede Auflösung nennt einen Ausweg
  (eine Auflösung ohne Meldung wäre nur eine leisere Fassung desselben
  Fehlers). Gegenprobe gefahren: alte Fassung von `marv.cmd` zurückgespielt,
  Test fällt namentlich.


- **`BL-121` — das Aufnahme-Interview fragte nach dem Produktivcode-Ordner,
  prüfte aber nie, ob es ihn gibt, und legte ihn nie an.**
  ⚠️ **Im Feld bestätigt**, auf einer Windows-Maschine: „die Ordner werden
  automatisch erstellt, außer `src/`" — und nachgeschoben, in der
  allgemeineren und schlimmeren Form: **auch ein eingegebener Name wird nicht
  angelegt.** An `src/` war nichts besonderes; der Installer legte schlicht
  keinen Produktivcode-Ordner an, egal wie er hieß.

  Der Name wurde nur **eingesetzt** — in die Guard-Grenze, in den Prüfumfang,
  in die Briefings der drei Read-Only-Rollen, in `team.config.sh`. Test- und
  Plan-Ordner entstehen sehr wohl; der Produktivcode-Ordner war der einzige,
  der ausfiel. Zwei stille Folgen: Im neuen Projekt zeigten Guard und
  Prüfumfang nach der Installation auf einen Pfad, den es nicht gibt. Im
  Bestandsprojekt wurde ein Tippfehler wortlos übernommen, und der erste
  Bericht meldete „sauber" über einen leeren Suchraum — dieselbe Fehlerklasse
  wie `BL-52`, nur eine Frage früher.

  `src/` bleibt Standardvorschlag und die Frage bleibt eine Frage. Neu ist,
  was **danach** passiert: Ist der Ordner da, wird er genommen. Ist er es
  nicht, wird er **angelegt und das angesagt** — im Bestand aber erst,
  nachdem die vorhandenen Wurzelordner zum Abschreiben gezeigt wurden, denn
  dort ist Nichtexistenz eher ein Tippfehler als ein neues Projekt (dieselbe
  Erwägung wie bei `kandidaten_ausserhalb()` für `BL-52`). Nicht-interaktiv
  wird ohne Rückfrage angelegt, aber nicht wortlos.

  **Die `.gitkeep`-Frage ist entschieden statt offengelassen:** Ein neu
  angelegter leerer Ordner bekommt eine Platzhalterdatei. Ohne sie wäre er
  nach dem Commit weg, den der nächste Schritt ausdrücklich verlangt
  („Committen — VOR dem ersten Guard-Lauf"), und der Fehler wäre beim
  nächsten Klon zurück. Dieselbe Lösung wie bei `ermittlungsakten/`.

  Beide Bahnen. Gegenprobe in `kit-test.sh` Stufe 2, drei Zusicherungen:
  `src/` existiert nach der Installation, ein **eigener** Name
  (`TEAM_INIT_PRODUKTIVCODE=quelle/`) wird ebenso angelegt **und angesagt**,
  und der Ordner überlebt einen echten `git commit`. Die Commit-Probe läuft in
  einem eigenen Wegwerf-Repo, damit sie den Git-Stand nicht verändert, gegen
  den die späteren Stufen prüfen.


- **`BL-122` — auf der pwsh-Bahn war ein Exit-Code != 0 eine Ausnahme statt
  eines Werts. Die gesamte Fehlerbehandlung war damit unerreichbar.**
  ⚠️ **Feldbefund von einer echten Windows-Maschine.** `kit-einrichten.ps1`
  brach in der Übergabe an `install.ps1` ab; die Meldung nannte `python3.exe`
  und sah aus wie ein fehlendes Python. Es war keines.

  Unter Windows liegen in `%LOCALAPPDATA%\Microsoft\WindowsApps`
  App-Execution-Aliase namens `python.exe` **und** `python3.exe`.
  `Get-Command` gibt sie klaglos zurück; gestartet öffnen sie den Microsoft
  Store und enden mit Exit-Code 9009. Genau dafür war die Kandidatenschleife
  gebaut — sie prüft die Antwort, nicht den Namen. Nur kam sie nicht dazu:
  Seit **PowerShell 7.4** steht `$PSNativeCommandUseErrorActionPreference`
  standardmäßig auf `$true`, ein nativer Befehl mit Exit-Code != 0 löst damit
  einen Fehler nach `$ErrorActionPreference` aus — und `install.ps1` steht auf
  `'Stop'`. Der Platzhalter warf einen **terminierenden** Fehler beim ersten
  Kandidaten. `2>$null` half nicht: Die Meldung kommt von PowerShell, nicht
  vom Programm.

  **Die Fehlerklasse ist breiter als die Fundstelle.** Die ganze Bahn ist für
  den klassischen Vertrag geschrieben — aufrufen, `$LASTEXITCODE` lesen,
  entscheiden. Unter 7.4 war jede dieser Entscheidungen tot, sobald der
  Aufrufer auf `'Stop'` stand: `Team-ClaudeSchreiben` liest den Exit-Code der
  Agenten-CLI, und daran hängen **429-Mechanik, Abo-nach-Key-Fallback und
  Ergebnisprüfung** — jeder normale CLI-Fehler hätte den Lauf gerissen statt
  ihn zu behandeln. Dazu die freundliche Meldung „ist kein Git-Repository"
  samt Exit 2, und die Selbstverifikation, die ihre Befunde über
  `$LASTEXITCODE` meldet.

  **Warum kein Test das gefunden hat:** nicht wegen der Plattform — die
  Präferenz gilt überall — sondern weil unter Linux jeder dieser Aufrufe
  **gelingt**. Geprüft worden ist immer nur der glückliche Pfad. Der
  Store-Platzhalter macht unter Windows aus dem glücklichen Pfad einen
  Fehlerpfad und legt frei, was die ganze Zeit unerreichbar war. Dieselbe
  Familie wie `BL-113`: unter pwsh 7 auf Linux vollständig grün, auf dem Ziel
  an der ersten Datei gescheitert.

  Behoben in vier Schritten: Der Pin
  `$PSNativeCommandUseErrorActionPreference = $false` steht jetzt in **allen
  17 ausführbaren pwsh-Dateien** und zusätzlich in `lib.psm1` — eine
  Modulfunktion erbt die Präferenz des Aufrufers nicht zuverlässig. Die
  Python-Suche fragt **plattformgerecht** (unter Windows `python` zuerst, denn
  python.org und winget legen kein `python3.exe` an), fängt den Kandidaten in
  `try/catch` ab und prüft die **Version** statt eines Lebenszeichens — ein
  Python 2 beantwortet `print(1)` klaglos. Der stille Rückfall auf `python3`
  ist weg: Er trug sich unter Windows in `team.config.ps1` ein und ließ Kosten
  und Beutebuch auf einen Namen zeigen, den es dort nachweislich nicht gibt.
  Und `pruefe-windows.ps1` meldet einen Platzhalter nicht mehr als grün — als
  Vorflug-Probe der Zielmaschine wäre sie sonst genau die Annahme, die sie
  ersetzen soll.

  Unter Test: [`test_bl122_native_exitcode.py`](geteilt/tests/test_bl122_native_exitcode.py).
  Gegenprobe gefahren — Pin aus `ralph.ps1` entfernt, Test fällt namentlich;
  wieder eingesetzt, grün. **Der Beweis auf der Zielmaschine steht aus:** Auf
  der Entwicklungsmaschine ist kein `pwsh`, keine dieser Dateien konnte hier
  geparst werden.

## [2.11.0] — 2026-08-20

**Die Bahn-Runde.** Das Repo bekommt seine heutige Ablage: `bash/`, `pwsh/`
und `geteilt/`, jede Datei mit einer Bahn-Kennung in Zeile 1, dazu die Abwahl
einer Bahn samt Rückweg (`BL-107`…`BL-119`). Seit dieser Fassung liegt der
Installer unter `bash/install.sh`.

### Changed

- **Der Launcher außerhalb des Repos kann nicht mehr still verrotten.**
  `~/.claude/scripts/team-init.sh` ist das einzige Stück des Kits, von dem
  eine Fassung außerhalb des Repos liegen kann. Ein Symlink kann nicht
  veralten, eine **Kopie** schon — und sie meldet sich nicht, sondern
  behauptet eines Tages, das Kit sei nicht da. Genau so ist der Umzug auf
  `bash/` aufgefallen: nicht durch eine Warnung, sondern durch einen Launcher,
  der nicht mehr lief.

  Drei Maßnahmen: Der Launcher ist **ablage-tolerant** — er kennt alle Orte,
  an denen ein Installer je lag, und sucht zwei Elternebenen ab; eine Kopie
  beliebigen Alters läuft damit weiter, sie muss nur wissen *wo* das Kit
  liegt, nicht *wie* es innen aufgebaut ist. `install.sh` **meldet** eine
  veraltete Kopie bei jedem Lauf (schreibt aber nichts ins Home-Verzeichnis —
  ein Projekt-Installer, der dort aufräumt, ist eine Überraschung).
  `kit-einrichten.sh --verknuepfen` **repariert** sie jetzt, statt sie nur zu
  melden, mit Sicherung daneben und nur bei erkennbaren Kit-Kopien.

  Geprüft in `kit-test.sh` Stufe 10 an einer Kopie an **fremdem** Ort — der
  Symlink-Fall läuft über den aufgelösten Pfad und würde den Fehler nie
  zeigen — samt der Gegenprobe, dass der aktuelle Launcher die Meldung *nicht*
  auslöst. `A.12.1`.

- **Die Ablage trennt die beiden Bahnen — `bash/`, `pwsh/`, `geteilt/`.**
  ⚠️ **Der Installer heißt jetzt [`bash/install.sh`](bash/install.sh) bzw.
  [`pwsh/install.ps1`](pwsh/install.ps1).** In der Wurzel liegt kein Skript
  mehr; `ls bash/` ist die vollständige Bash-Bahn. Vorher war die Zugehörigkeit
  einer Datei nur an ihrer **Endung** abzulesen: `entry/` listete 29 Dateien
  alphabetisch verschränkt (`axel.cmd`, `axel.ps1`, `axel.sh`, `frank.cmd`, …).

  Drei Dinge sind dabei mehr als Optik geworden: `.gitattributes` hängt am
  **Pfad** statt an der Endung (`pwsh/**/*.cmd text eol=crlf`) — und
  `kit-test.sh` prüft nicht nur, dass die Regel dasteht, sondern per
  `git check-attr`, dass git sie auf einer echten Datei anwendet. Das
  **Gegenstück** einer Datei liegt in der *gespiegelten* Bahn
  (`bash/entry/ralph.sh` ↔ `pwsh/entry/ralph.ps1`) und ist damit über den Pfad
  prüfbar. Und die Übersetzung zwischen Kit-Ablage und Projekt-Ablage steht an
  **einer** Stelle: `kit_pfad()` in
  [`conftest.py`](geteilt/tests/conftest.py).

  **Das Zielprojekt-Layout ändert sich nicht** — Entrypoints flach in der
  Wurzel, alles Aufgerufene unter `team/`. `team-init.sh`/`.ps1` suchen den
  Installer eine Ebene tiefer; der Kurzbefehl unter `~/.claude/scripts/`
  bleibt bedienbar, muss aber **neu verknüpft** werden
  (`bash bash/kit-einrichten.sh --verknuepfen`) — eine alte Kopie zeigt auf
  `<kit>/install.sh` und findet nichts mehr.

  Der Preis stand vorher fest und ist gemessen worden: Die Tests sprachen die
  Kit-Ablage an 105 Stellen direkt an; ohne `kit_pfad()` fielen 281 Fälle um
  und 24 Dateien ließen sich nicht einmal einsammeln. Maßstab war deshalb
  nicht „grün", sondern **Befundgleichheit** — 21 Fehlschläge in der
  Kit-Ablage, Datei für Datei identisch mit dem Stand davor (die Tests setzen
  die installierte Ablage voraus). In der Installation: 431 grün, unverändert.
  `BL-118`.

- **Ein Begriffspaar für die zwei Bahnen: `Bash-Bahn` und `pwsh-Bahn`.** Der
  Schnitt heißt **nicht** „Windows gegen Linux" — wer unter Windows in einer
  WSL-Distro arbeitet, fährt die *Bash*-Bahn, und WSL ist im Feld der
  Normalfall. Die Benennung nach Betriebssystem beschrieb damit ausgerechnet
  den häufigsten Fall falsch. Vorher standen vier Paare nebeneinander
  („Linux/WSL" gegen „Windows nativ" im README, „Bash-Zweig" gegen
  „PowerShell-Zweig" im Bauplan, `feat(windows)` in den Commits, „Bahn" in
  `conftest.py`). Angeglichen wurde an `conftest.py`, wo das Wort bereits
  scharf definiert war. **Weg** bleibt der Installationsweg (Linux · WSL ·
  Windows nativ); Commit-Scopes sind `(bash)`, `(pwsh)`, `(beide)`. Beide
  Befehlstabellen tragen die Korrektur in der Kopfzeile. `A.13`.

### Added

- **`doku/faq.md` — ganze Fragen mit ganzer Antwort.** Die Doku beantwortete
  bisher zwei Sorten Frage: *„wie geht der Weg?"* (`einrichtung.md`) und
  *„was heißt diese Meldung?"* (die Fehlerbilder-Tabelle, eine Zeile je
  Symptom). Eine dritte fiel durch: die Frage, deren Antwort **mehr als eine
  Zeile** braucht, aber kein Bauentscheid ist und darum auch nicht nach
  Anhang A gehört.

  Erste Frage: **„Claude-CLI nicht gefunden — wie installiere ich sie?"** für
  Linux, WSL und Windows nativ. Sie steht hier und nicht in der Tabelle, weil
  die Antwort vier Dinge trennen muss, die im Feld ständig verwechselt
  werden: die **Installationswege** (nativ, Paketverwaltung, npm — mit der
  Entscheidungshilfe, wann welcher), der **PATH**, die **geerbte Umgebung**
  (Terminal, IDE, `cron` — dieselbe Maschine, drei verschiedene PATHs) und
  die **Auth**, die danach immer noch aussteht. Der teuerste Fehlschluss der
  pwsh-Bahn hängt genau an dieser Trennung: Ein nicht auflösbares `claude`
  sieht aus wie ein Auth-Fehler und ist keiner.

  Der Abschnitt trägt einen eigenen **Belegstand**, weil er fremde Befehle
  zitiert: Die Kit-Seite ist verifiziert, der npm-Weg unter Linux ist im
  Betrieb, die native Installation und der apt-Weg sind aus der Herstellerdoku
  **übernommen, nicht durchlaufen**. Fremde Befehle altern schneller als
  dieses Repo — im Zweifel gilt die Herstellerdoku.

  Verlinkt aus `README.md` (Doku-Tabelle und Ablage-Baum) und aus
  `einrichtung.md` an den drei Stellen, an denen die Frage aufschlägt.
  Mitgenommen: ein toter Anker in `einrichtung.md`
  (`#die-einbindung--auf-beiden-plattformen-gleich`), der bei der Umbenennung
  des Abschnitts auf *„auf allen Wegen dieselbe"* zurückgeblieben war.

- **Die Bahn-Kennung — jede Skriptdatei sagt in Zeile 1, wo sie hingehört.**
  48 Dateien tragen `# Bahn: bash | Gegenstueck: ralph.ps1` (in `.cmd`:
  `rem …`). Reines ASCII und `|` statt Geviertstrich, weil dieselbe Zeile in
  einer `.cmd` steht — die liest der Kommandozeileninterpreter in der
  OEM-Codepage (`BL-113`). Ein Suchmuster findet sie damit in jeder Datei:
  `grep -rlE '^(#|rem) Bahn: pwsh' .`

  Damit ist dreierlei greppbar, das vorher nur Absicht war: welche Dateien zu
  welcher Bahn gehören, dass `ralph.sh` ↔ `ralph.ps1` ↔ `ralph.cmd` ein Paar
  sind (die Kopplung, auf der die Doppelbahn-Testbahn ruht — vorher eine
  Absichtserklärung im Bauplan), und welcher Code **geteilt** ist:
  `geteilt/tools/*.py` trägt `Bahn: beide`, denn die pwsh-Bahn ist eine zweite
  *Orchestrierung*, kein zweiter Zustandscode. `keines` braucht einen Grund in
  Klammern — übernommen von `@pytest.mark.nur_bash`, weil eine fehlende und
  eine vergessene Portierung sonst gleich aussehen.

  Durchgesetzt von
  [`geteilt/tests/test_bahn_kopfzeile.py`](geteilt/tests/test_bahn_kopfzeile.py)
  (8 Fälle): Vollständigkeit, Bahn passt zur Endung, Gegenstück existiert und
  liegt auf der anderen Bahn, Paare sind wechselseitig, `keines` trägt einen
  Grund, Kennung ist ASCII. Im Kit **rekursiv** — damit auch jede neue Datei
  erfasst wird; im installierten Projekt nur die Namensliste des Kits, weil
  dort fremder Code liegt. `A.13`.

- **Bahn-Abwahl im Zielprojekt: `--nur-bash` / `--nur-pwsh`** (PowerShell:
  `-NurBash` / `-NurPwsh`). Statt 29 Entrypoints landen nur die zehn der
  gewählten Bahn im Projekt. **Default bleibt beides**, und das ist keine
  Bequemlichkeit: `team.config.sh` und `team.config.ps1` sind zwei Generate
  *einer* Quelle. Wer nur eine Bahn installiert, hat unter dem anderen System
  keine Konfiguration — und schreibt sie irgendwann von Hand. Die Abwahl kommt
  deshalb vom **Anwender**, nie vom Installer. Bewusst kein Ordner-Umzug im
  Zielprojekt: Damit entfällt der `BL-3`-Konflikt vollständig.

  **Der Rückweg ist der eigentliche Inhalt.** Ein `--update` ohne Schalter
  macht das Projekt wieder vollständig. Beim ersten Bau ist genau das
  gescheitert, an der Stelle, die man übersieht: Die Entrypoints kamen zurück,
  die **Konfiguration** nicht — ein Update fasst `team.config.*` grundsätzlich
  nicht an. Richtig, solange sie da ist; fehlt sie, ist „nicht anfassen" kein
  Schutz mehr, sondern eine halbe Bahn. Beide Update-Pfade erzeugen eine
  fehlende Bahn-Konfiguration jetzt neu, aus den Werten der *vorhandenen*.
  Dabei kam ein zweiter Fund heraus: Der Update-Pfad in `install.sh` hat eine
  **eigene** Füll-Routine, die nur 13 der 17 Platzhalter kannte — fürs
  Nachrendern reichte das, fürs Erzeugen nicht.

  In einem einbahnigen Projekt bleiben die Tests **grün**; die fehlende Bahn
  erscheint als sichtbarer Vermerk in der Doppelbahn-Zusammenfassung
  („einbahnige Ablage"), nicht als Fehlschlag und nicht als stiller
  Übersprung. Nachweis: `kit-test.sh` **Stufe 8/11** mit zwölf Zusicherungen
  über Abwahl *und* Rückweg. `BL-119`.

- **BL-112 — ein Test, der meldet, wenn die beiden Zweige verschiedene Agenten
  steuern.** Die Rollen-Briefings sind single-source (`team_briefing` liest
  `team/prompts/rolle-*.md`), der **zusammengesetzte** Prompt war es nicht: Er
  entsteht erst im Einstiegsskript und stand seit der Portierung zweimal im
  Repo — einmal `.sh`, einmal `.ps1`. Wer eine Feldlehre nachschärft und nur
  eine Fassung anfasst, bekommt zwei Zweige, die verschiedene Agenten steuern;
  kein Test schlug an, weil beide Zweige grün laufen.

  [`team/tests/test_bl112_prompt_gleichstand.py`](geteilt/tests/test_bl112_prompt_gleichstand.py)
  zieht den Prompt-Quelltext aus beiden Zweigen, rechnet die Syntax heraus
  (jede Variableneinsetzung wird **ein** Platzhalter) und vergleicht die
  verbleibende Prosa zeichenweise — vier Prompt-Blöcke und fünf
  Prosa-Variablen, darunter `SMOKE_ZEILE` aus der **Bibliothek**, die der
  Befund nicht im Blick hatte. Stand beim Bau: noch keine Drift, alle neun
  Vergleiche zeichengleich.

  Die Ausnahmeliste (genau ein Eintrag: `team.config.sh` ↔ `team.config.ps1`)
  trägt Begründungspflicht und wird selbst bewacht — eine Ausnahme, die keinen
  Vergleich mehr rettet, fällt auf. Ohne das wäre die Liste die Sammelstelle,
  hinter der echte Drift verschwindet. **Nicht** geprüft wird Drift in den
  eingesetzten Werten; das zeigt nur ein Lauf mit beiden Shells auf einer
  Maschine und steht als `BL-117` offen, statt hier behauptet zu werden.

### Fixed

- **Doku-Audit: sechs Stellen nannten Pfade oder Zahlen, die es nicht gibt.**
  Am schwersten wog `doku/einrichtung.md`, Abschnitt *Die Einbindung* — die
  meistbenutzten Befehle des ganzen Dokuments zeigten weiter auf
  `~/Source/team-kit/install.sh`. `bootstrap/TEAM.md` landet in **jedem**
  Zielprojekt und nannte `<kit-pfad>/install.sh` für das Update. Dazu drei
  weitere Aufrufe und die Testzahlen im README (62/369 statt 65/476).

  `bootstrap/TEAM.md` erklärt jetzt außerdem, was eine **fehlende Spalte** in
  der Befehlstabelle bedeutet: Wer mit `--nur-bash` installiert hat, findet
  dort keine `.cmd`-Befehle — kein Defekt, sondern die eigene Abwahl, samt
  dem Befehl, der sie zurücknimmt. `bootstrap/CLAUDE.md.vorlage` führt die
  pwsh-Bahn jetzt in der Dateikarte, `doku/einrichtung.md` den Abwahl-Schalter
  und die neue Reparatur beim Verknüpfen.

  Beide Zahlenpaare werden jetzt **nachgerechnet**: `kit-test.sh` misst
  Dateizahl und Testzahlen an einer frischen Installation und vergleicht sie
  mit dem README. Gegenprobe gefahren.

- **„75 Dateien" stimmte seit Jahren nicht — es sind 117.** Die Zahl stand in
  README (zweimal) und `doku/einrichtung.md`. Eine Zahl, die niemand
  nachrechnet, veraltet lautlos und liest sich trotzdem wie eine Zusicherung.
  `kit-test.sh` Stufe 2 vergleicht sie jetzt mit dem, was der Installer
  tatsächlich schreibt, und fällt bei Abweichung.


- **BL-114 — der Rollback eines Rollenlaufs riss fremde uncommittete Arbeit
  mit, und die Bibliothek verbot sich das zwei Zeilen weiter selbst.**
  `frank.sh`/`frank.ps1` rollten auf **zwei** Pfaden (Session-Limit und
  Fehlversuch) mit unbeschränktem `git reset --hard` + `git clean -fd` zurück;
  `axel` und `redteam` hatten ihren `git clean` zwar eingeschränkt, ihr
  `git reset --hard` daneben aber nicht. Der Kopf des Read-Only-Guards
  beschreibt wörtlich die Gegenregel — *„niemals blanko `git reset --hard`/
  `clean -fd`. (Lektion 2026-07-10: ein blindes reset+clean löschte einmal die
  gesamte uncommittete Team-Infrastruktur. Nie wieder.)"* Die Lehre war am
  **Guard** angewandt und am **Aufrufer** nicht.

  Die chirurgische Schleife des Guards ist jetzt als
  `team_pfade_zuruecksetzen` herausgelöst, darauf sitzt `team_rollback_rolle`,
  und alle sechs Stellen rufen sie auf. HEAD wandert mit `--soft` zurück
  (gestagte fremde Arbeit bleibt unberührt), die Pfade **dieser** Rolle holt
  die Schleife einzeln. Frank bekommt dafür erstmals einen Startschnappschuss
  (`team_guard_begin`) — als schreibende Rolle hatte er keinen und konnte
  fremde Arbeit gar nicht von der eigenen unterscheiden. Reichweite von
  `HM-29` und die Ausnahme für Laufzeitartefakte (`BL-4`/`BL-24`) bleiben.

  **Beim Bauen aufgefallen, und es betraf auch den Guard:** `git status
  --porcelain` meldet einen untracked **Ordner** als EINEN Eintrag (`plans/`).
  Committet eine Rolle eine fremde Datei daraus versehentlich mit, taucht sie
  danach als `plans/closeout.md` auf und passt auf keinen Eintrag der
  Fremdliste mehr — ein reiner Zeichenvergleich hätte sie gelöscht. Der neue
  gemeinsame Filter `team_fremd_ausfiltern` zählt einen Pfad auch dann als
  fremd, wenn er **unter** einem fremden Ordnereintrag liegt.

  Gegenprobe in
  [`team/tests/test_bl114_rollback_verschont_fremde_arbeit.py`](geteilt/tests/test_bl114_rollback_verschont_fremde_arbeit.py)
  (21 Fälle): Schonung **und** Wirksamkeit je Bahn, dazu ein echter
  `frank.sh`-Lauf mit gestubbter CLI. Mit dem alten Rollback verschwindet dort
  `CHANGELOG.md` — genau die Datei aus dem Feldbericht —, mit dem Fix
  überlebt sie. Der ursprüngliche Verlustfall (nach einem **erfolgreichen**
  Lauf) ist damit **nicht** erklärt; sein Mechanismus war nie bewiesen.

- **BL-116 — ein Transkript, zwei Closeouts: der zweite bucht die Summe
  beider Kaskaden.** Der Abo-Messweg misst das Sitzungstranskript. Wer zwei
  Kaskaden in **derselben** Sitzung abschließt, misst beim zweiten Closeout
  wieder das **ganze** Transkript — der bereits gebuchte Teil steckt darin und
  wandert ein zweites Mal ins Ledger. Aus dem Feld zurückgespielt
  (`Feld A`, dortiges `BL-120`).

  **Der Befund ist die Unsichtbarkeit, nicht der Rechenfehler.** Keine
  bestehende Absicherung schlägt an: Die vierte Eigenschaft aus `BL-33` („ein
  Transkript je Aufruf") verbietet, **mehrere** Transkripte zu summieren, und
  sagt nichts über **eines** mit zwei Buchungspunkten; die Deduplikation über
  die Nachrichten-ID greift nicht, weil jede Antwort der ersten Hälfte genau
  einmal vorkommt — nur eben bereits bezahlt; und der A1-Kollisionsschutz
  schlägt bei **derselben Rolle + Kaskade** an, während hier zwei
  Kaskadennummern entstehen, also zwei für sich plausible Zeilen.

  Zuständigkeitslage und Entscheid wie bei `BL-33`: Das Messwerkzeug gehört
  dem Kit nicht, also wird die **Eigenschaft** benannt statt der Datei. A.9
  führt jetzt **fünf** Eigenschaften — neu „(5) Den bereits gebuchten
  Abschnitt ausnehmen", mit einem eigenen Absatz dazu, **warum** sie nicht
  schon in (1)–(4) steckte. Dazu die vermeidende Hälfte im Briefing des
  Architekten, an der Stelle, an der gebucht wird: **„Ein Closeout je
  Sitzung"**, samt Ausweg für den Ausnahmefall (Rohwert minus bereits gebucht,
  Rechnung in den Notiztext). Geprüft nach Träger getrennt: A.9 über das
  Regel-Inventar, das Briefing über
  [`team/tests/test_bl116_ein_closeout_je_sitzung.py`](geteilt/tests/test_bl116_ein_closeout_je_sitzung.py).

- **BL-111 — drei Ableitungen aus der Plan-Datei rissen den Aufrufer unter
  `set -o pipefail` weg, und der Kommentar darüber sagte das Gegenteil zu.**
  `team_architekt_kaskade` beendete seine Pipeline mit `| head -1` und
  begründete das wörtlich damit, ein Projekt ohne erkennbare Kaskade dürfe den
  Aufrufer *„unter set -e nicht wegreissen"*. Das stimmt für `set -e` und ist
  unter `set -o pipefail` wirkungslos: Dort bestimmt der erste fehlschlagende
  Teil den Status, also der leere `grep`. Gemessen: `set -e` → `rc=0`,
  `set -euo pipefail` → **Abbruch**. Alle bauenden und prüfenden Rollen laufen
  mit voller Strenge.

  **Der Umfang war größer als der Befund.** Nachgemessen an allen fünf
  Ableitungen sind **drei** betroffen — neben `team_architekt_kaskade` auch
  `team_ralph_cap` und `team_budget_empfehlung`, gleiche Bauart
  (`grep … | head -1 | cut`). Bei beiden ist der Fall, den sie nicht
  überlebten, der **dokumentierte Normalfall**: eine Plandatei ohne diese
  Zeile. Der Kommentar von `team_budget_empfehlung` sagte sogar „kein
  Abbruch" zu. Alle drei halten ihren Rückgabewert jetzt mit `{ … ; } || true`
  auf 0. Der PowerShell-Zweig war nie betroffen (keine Pipeline).

  Gegenprobe zweifach: `test_bl18_architekt_zeile_beschriftung.py` fährt jetzt
  `strikt=True` statt `strikt="abbruch"`, und
  [`team/tests/test_bl111_ableitungen_unter_pipefail.py`](geteilt/tests/test_bl111_ableitungen_unter_pipefail.py)
  prüft je Funktion **beide** Pfade — leer unter voller Strenge **und** der
  vorhandene Wert, sonst wäre `funktion() { :; }` ein grüner Weg. Mit der
  alten `lib.sh` fallen genau die Leer-Fälle.

- **BL-115 — die Vorlage lehrte eine Statuszeile, die das eigene Werkzeug nicht
  findet, und das Werkzeug meldete den Fehlgriff nicht, sondern stürzte ab.**
  Die Regeldatei schrieb *„Status auf `offen → an Frank übergeben` setzen"*.
  Der Pfeil meint den **Übergang**, liest sich aber als **Feldwert**; von Hand
  abgeschrieben entsteht `- **Status**: offen → an Frank übergeben`. `list`
  zeigt den Fund weiter an, `first 'an Frank übergeben'` findet ihn **nicht**,
  `frank.sh` meldet „nichts zu tun" — und der bezahlte Lauf ist verbraucht,
  ohne dass irgendetwas auf den Widerspruch hinweist. Im Feld an `HM-106` genau
  so passiert.

  Drei Hälften desselben Fehlers, alle drei gefixt: Die Vorlage nennt jetzt den
  **Zielwert** und den Pfeil ausdrücklich als Übergang (die Status-Kette selbst
  bleibt und ist eigens abgesichert). `first`, `dateien`, `reproducer`, `lint`
  und `set` geben bei fehlendem Pflichtargument eine **Nutzungszeile und
  Exit 2** statt eines `IndexError`-Tracebacks — ausgerechnet auf dem Weg, den
  man geht, wenn man gerade prüft, ob ein Fund auffindbar ist. Und
  `beutebuch.py lint` meldet neu eine Statuszeile, die auf **keinen** Wert der
  Kette passt (Exit 3), mit dem richtigen Wert in der Meldung.

  **Der Fund beim Bauen:** Die naheliegende Prüfung wäre stumm grün gewesen.
  `passt()` vergleicht per Präfix, und `offen → an Frank übergeben` **beginnt**
  mit `offen` — der Wächter hätte seinen eigenen Anlassfall durchgelassen.
  Deshalb `status_bekannt()`: exakter Kettenwert oder Wert plus Klammerzusatz
  (`erledigt (Frank-Fix, abc1234)`), sonst nichts. Dieser String steht als
  Gegenprobe im Test —
  [`team/tests/test_bl115_statuszeile_und_nutzungshinweis.py`](geteilt/tests/test_bl115_statuszeile_und_nutzungshinweis.py),
  14 Fälle.

- **BL-113 — der native Windows-Zweig startete auf der Zielmaschine nicht, und
  zwar wegen einer fehlenden Kodierungsangabe.** Beim ersten Kontakt mit einer
  echten Windows-11-Enterprise-VM brach `kit-einrichten.ps1` mit **zehn
  Syntaxfehlern** ab, von denen **keiner echt war**. Windows PowerShell 5.1
  liest eine Datei ohne Byte-Order-Mark nicht als UTF-8, sondern in der
  ANSI-Codepage; der Geviertstrich `—` wird dabei zu `â€"`, und dessen letztes
  Zeichen ist U+201D — für PowerShell eine **gültige Stringgrenze**. Jeder
  Gedankenstrich schließt damit seine Zeichenkette mitten im Satz. Im Zweig
  stehen 443 davon.

  Neu ist deshalb eine Kodierungsregel an **einer** Stelle je Installer
  (`Team-Kodierung` in [install.ps1](pwsh/install.ps1), das `fuelle`-Here-Doc in
  [install.sh](bash/install.sh)): **`.ps1`/`.psm1` mit BOM, alles andere ohne.**
  Die zweite Hälfte ist gleich teuer bezahlt — ein BOM vor einer Shebang-Zeile
  macht aus ihr Zeichensalat, und `json.load` bricht darüber ab, worauf
  `kosten.py` die Datei still als `0.0000` zählt. `.cmd` wurde auf reines
  ASCII gezogen (der Kommandozeileninterpreter liest sie in der **OEM**-
  Codepage, nicht in 1252). Als Nebenertrag erreicht 5.1 jetzt die
  Versionsprüfung und **sagt**, dass `pwsh` gebraucht wird, statt zu zerfallen.

  **Warum keine der bestehenden Prüfungen das finden konnte:** Sie fahren
  alle unter pwsh 7, und pwsh 7 liest UTF-8 ohne BOM überall korrekt. Zum
  Zeitpunkt des Fehlschlags waren `kit-test.sh` (10/10), `kit-test.ps1`
  (15/15), die Doppelbahn (364 bestanden) und der Syntaxcheck über alle
  `.ps1` grün. Die Lehre steckt in der Bauart der neuen Prüfung: Was die
  Zielmaschine anders **liest** statt anders **tut**, prüft man an den Bytes.
  [`team/tests/test_bl113_bom_regel.py`](geteilt/tests/test_bl113_bom_regel.py)
  sieht sich Dateianfänge an, braucht kein PowerShell und greift deshalb auch
  dort, wo der Zweig gar nicht laufen kann; `kit-test.sh` Schritt 10 prüft
  dieselben drei Regeln im Kit, und [.gitattributes](.gitattributes) trägt die
  Begründung neben der CRLF-Regel — weil dort danach gesucht wird.

### Added

- **[`doku/einrichtung.md`](doku/einrichtung.md) beschreibt jetzt DREI Wege**
  statt zwei: Linux, Windows mit WSL und **Windows nativ** (PowerShell, ohne
  WSL). Der neue Abschnitt sagt zuerst, **wann** er der richtige ist — nämlich
  wenn WSL2 ausfällt (VM ohne *nested virtualization*, verwalteter Rechner,
  gesperrte Firmware) — und stellt die vier echten Unterschiede
  gegenüber: kooperatives `flock` gegen die vom Betriebssystem **durchgesetzte**
  `FileShare::None`-Sperre, `/mnt/c` gegen Netzlaufwerk und OneDrive,
  fehlendes Exec-Bit gegen die Ausführungsrichtlinie, `kit-test.sh` gegen
  `kit-test.ps1`. Dazu acht Detailabschnitte, darunter drei Fallen, die alle
  dasselbe Muster haben — sie sehen nach etwas anderem aus, als sie sind:
  ein `claude`, das nicht aufgelöst wird, **sieht aus wie ein Auth-Fehler**;
  ein Store-Platzhalter **trägt den Namen** `python.exe` und ist keiner; ein
  nach OneDrive umgeleitetes Benutzerprofil **fällt im Pfad nicht auf**.
- **Acht neue Fehlerbilder für den nativen Weg** — von der
  Ausführungsrichtlinie über die BOM-Falle bis zur `Set-Location`-Falle
  (PowerShell-Position und Prozess-Arbeitsverzeichnis sind zwei verschiedene
  Dinge). Und im **Belegstand** steht der neue Zweig mit dem Status, den er
  wirklich hat: *gebaut und gefahren, aber nicht auf Windows* — samt
  ausdrücklicher Liste dessen, was unter Linux gar nicht prüfbar ist.
- **Befehlstabellen mit Plattformspalte** in [README.md](README.md) und
  [bootstrap/TEAM.md](bootstrap/TEAM.md). Die Python-Werkzeuge stehen dort
  bewusst als *(gleich)*: Sie werden **nicht** portiert — Ledger, Beutebuch und
  Kostenrechnung liegen auf beiden Wegen in denselben Dateien. Der
  PowerShell-Zweig ist eine zweite **Orchestrierung**, kein zweiter
  Zustandscode.

### Fixed

- **Die Begründung für `bash` ≥ 4 stand falsch in
  [`kit-einrichten.sh`](bash/kit-einrichten.sh) und in der Doku.** Dort hieß es, das
  Kit nutze *durchgehend* indirekte Expansion (`${!var}`). Nachgemessen kommt
  sie in der **Laufzeit** — `team/lib.sh`, `entry/*.sh`, `team/redteam.sh` —
  genau **null** Mal vor; alle sechs Fundstellen liegen im **Installer**. Die
  Anforderung bleibt bestehen, nur mit dem richtigen Grund: Ohne Installer
  kommt niemand zu einer Laufzeit. Keine Kleinigkeit — die alte Formulierung
  hätte jeden, der die Laufzeit portiert oder prüft, an der falschen Stelle
  suchen lassen. (Gefunden beim Vermessen für den Windows-Zweig, Stufe 1.)

### Added (Fortsetzung)

- **Die Rollen laufen unter Windows — der Zweig ist bedienbar.** Zehn
  Einstiege plus die gemeinsame Sweep-Logik, je mit `.cmd`-Shim:
  [`ralph.ps1`](pwsh/entry/ralph.ps1), [`frank.ps1`](pwsh/entry/frank.ps1),
  [`axel.ps1`](pwsh/entry/axel.ps1), [`harry.ps1`](pwsh/entry/harry.ps1),
  [`marv.ps1`](pwsh/entry/marv.ps1), [`vollautomatik.ps1`](pwsh/entry/vollautomatik.ps1),
  [`halbautomatik.ps1`](pwsh/entry/halbautomatik.ps1),
  [`team-status.ps1`](pwsh/entry/team-status.ps1),
  [`team-test.ps1`](pwsh/entry/team-test.ps1),
  [`team/redteam.ps1`](pwsh/redteam.ps1). Die `.cmd`-Dateien sind Einzeiler auf
  die `.ps1` — kein Symlink, denn der braucht unter Windows
  Administratorrechte, und ein Einrichtungsschritt, der an Rechten scheitert,
  hat sein Versprechen gebrochen.
  **Belegt durch einen Trockenlauf der ganzen Kette** (`TEAM_DRY_RUN=1`, keine
  CLI-Kosten): Ralph baut Stufe 1, erhält das Promise, schaltet weiter,
  erreicht `RALPH_CAP`; Harry und Marv sweepen; Frank findet nichts; der
  Abschlussbericht erkennt Kaskade K1, liest Sperr-Status und
  Kostenaufteilung und zitiert die letzten Zeilen des Lauf-Logs.
- **Die BL-3-Invariante wird jetzt auf beiden Bahnen geprüft.** Sie ist die
  Zusicherung, auf der **alle** relativen Werkzeugpfade ruhen — ohne sie hängt
  jede Kostenzahl davon ab, aus welchem Verzeichnis gestartet wurde, und
  `kosten.py` meldet still `0.0000`. Beide Zweige sichern dasselbe zu, nur
  anders geschrieben (`cd "$(dirname "$0")"` bzw. `Set-Location $PSScriptRoot`).
  Die Zuordnung steht in `Schale.wechsel_ins_skriptverzeichnis`, **nicht** im
  Test: Sonst führte jede der 24 statischen Quelltextprüfungen ihre eigene
  Übersetzungstabelle, und die erste vergessene wäre eine stille Lücke im
  Windows-Zweig.

### Fixed (Windows-Zweig)

- **`team/redteam.ps1` wurde von KEINEM der beiden Installer kopiert.** Beide
  kannten unter `team/` nur `.sh` und `.psm1`; die Rollen starteten mit *„term
  './team/redteam.ps1' is not recognized"*. Bemerkenswert daran: Die
  Gleichstandsprüfung aus Schritt 10/10 sieht so etwas **nicht** — beide
  Installer waren gleich falsch, die Bäume also identisch. Gefunden hat es der
  Trockenlauf, und genau dafür steht er im Plan.
- **Eine PowerShell-Falle im Formatoperator, fünfmal.** In
  `[Console]::Out.WriteLine('{0} {1}' -f $a, $b)` ist das Komma der
  **Argumenttrenner der Methode**, nicht der Array-Operator: Der Ausdruck wird
  zu `WriteLine(('{0} {1}' -f $a), $b)`, und `-f` bekommt ein Argument für zwei
  Platzhalter. Das fällt erst zur Laufzeit auf, mitten im Statusbericht, und
  sieht aus wie ein Datenfehler statt wie ein Syntaxproblem.

### Added (Fortsetzung)

- **Der Kern des Windows-Zweigs — [`team/lib.psm1`](pwsh/lib.psm1), und die 28
  schlafenden Tests wachen auf.** Alle 42 Funktionen aus
  [`team/lib.sh`](bash/lib.sh) sind portiert: Werkzeug-Hüllen, Sperre, Auth,
  `team_claude` samt Abo→API-Fallback und 429-Logik, die sieben `team_guard_*`,
  Promise, Quittung, Bewertung. Die Funktionsnamen bleiben **zeichengleich**
  (`team_guard_verify`, nicht `Verify-TeamGuard`) — PowerShell warnt darüber bei
  jedem Import, und die Warnung wird abgestellt statt der Name geändert: Die
  Namensgleichheit ist es, was **eine** Testsuite für beide Bahnen möglich
  macht. Ergebnis: `pytest team/tests` meldet ohne `pwsh` 332 passed, mit
  `pwsh` **363 passed** — die Differenz von 31 sind exakt die bis dahin
  übersprungenen Varianten, bei **unveränderten** 21 erwarteten Fehlschlägen.
  Damit laufen auch die fünf Guard-Tests aus `BL-24` auf beiden Bahnen und
  weisen dort einen echten chirurgischen Rollback nach.
- **Die 13 eingebetteten `python3 -c`-Blöcke entfallen ersatzlos.**
  `ConvertFrom-Json`, `[regex]` und `[DateTimeOffset]` ersetzen sie; in
  `lib.psm1` kommt `python3 -c` nur noch in zwei Kommentaren vor. Und
  `team_lock` nimmt eine vom Betriebssystem **durchgesetzte** Sperre
  (`FileShare::None`) statt des kooperativen `flock` — über zwei echte Prozesse
  geprüft: Elternprozess sperrt, Kindprozess wird abgewiesen, nach `team_unlock`
  bekommt das Kind die Sperre.

### Fixed

- **Die Kodierung der Kostenlogs hing an einer PowerShell-Voreinstellung — und
  ihr Bruch wäre still gewesen.** Der naheliegende Weg `& claude … > $Out`
  schreibt mit der Standardkodierung der Sitzung: unter pwsh 7 heute UTF8NoBOM,
  unter Windows PowerShell 5.1 UTF-16LE, und ein `$PSDefaultParameterValues` im
  Benutzerprofil kann es jederzeit umstellen. Python bricht an einem BOM ab —
  aber [`team/tools/kosten.py`](geteilt/tools/kosten.py) **fängt das ab und zählt
  die Datei still als `0.0000`**. Das ist exakt die Fehlerklasse aus `BL-46`
  (Log von 0 Byte nach 47 Minuten Laufzeit) und `BL-55` (Pro-Stufe-Cap
  umgehbar): Eine bezahlte Stufe erscheint als die **billigste** der Kaskade,
  der Deckel bekommt auf sie keinen Griff, und auffallen würde es erst, wenn
  jemand die Kostentabelle als Vergleichsband liest. `Team-ClaudeSchreiben`
  legt die Kodierung jetzt ausdrücklich fest;
  [`test_stufe3_kostenlog_kodierung.py`](geteilt/tests/test_stufe3_kostenlog_kodierung.py)
  pinnt sie auf beiden Bahnen, inklusive Umlaut-Rundlauf — reines ASCII sähe in
  UTF-8 und Latin-1 gleich aus und bewiese nichts.
- **`install.sh` kannte den PowerShell-Kern nicht.** Sie kopiert `team/lib.sh`
  und `team/redteam.sh` namentlich; `team/lib.psm1` wäre durch das Raster
  gefallen, und ein Projekt liefe nach `--update` auf einer Hälfte veraltet
  weiter. Gefunden von der Gleichstandsprüfung in `kit-test.sh` (10/10) —
  genau dafür ist sie da.

### Changed

- **`kit-test.sh` braucht mit `pwsh` auf dem PATH rund 11 Minuten statt gut
  vier.** Die eingebetteten pytest-Läufe fahren jetzt beide Bahnen. Das ist der
  Preis der Doppelbahn und kein Fehler — aber er gehört genannt, damit niemand
  einen Hänger vermutet.

### Added (Fortsetzung)

- **Der Bootstrap des Windows-Zweigs — und der Nachweis, dass beide Installer
  dasselbe tun.** Neu sind [`install.ps1`](pwsh/install.ps1),
  [`kit-einrichten.ps1`](pwsh/kit-einrichten.ps1),
  [`scripts/team-auth-setup.ps1`](pwsh/scripts/team-auth-setup.ps1),
  [`scripts/team-init.ps1`](pwsh/scripts/team-init.ps1) und die Konfigurationsvorlage
  [`entry/team.config.ps1`](pwsh/entry/team.config.ps1). Ohne sie ließe sich das Kit
  auf einer Windows-Maschine ohne WSL gar nicht erst einrichten — deshalb steht
  der Bootstrap **vor** dem Kern und nicht danach.
  **Die Zusicherung ist nicht „beide funktionieren", sondern „beide tun
  dasselbe":** `install.sh` und `install.ps1` erzeugen aus denselben neun
  Antworten **byte-identische Bäume** (155 Dateien, `diff -r` ohne Ausgabe).
  Festgenagelt in [`kit-test.sh`](bash/kit-test.sh) als Schritt 10/10 — ein
  Vergleich statt einer Liste von Einzelprüfungen, denn eine Liste prüft nur,
  woran jemand gedacht hat. Fehlt `pwsh`, sagt der Schritt **laut**, dass die
  halbe Zusicherung des Windows-Zweigs hier ungeprüft blieb; ein
  übersprungener Nachweis, den niemand sieht, liest sich am Ende wie ein
  bestandener.
- **`team.config.sh` und `team.config.ps1` sind zwei Generate einer Quelle.**
  Beide Installer schreiben **beide** Konfigurationen — auch `install.sh` unter
  Linux, wo die PowerShell-Fassung niemand braucht. Der Grund ist die
  Driftfreiheit: Schriebe nur `install.ps1` die `.ps1`-Fassung, hätte ein auf
  Linux eingerichtetes Projekt unter Windows keine Konfiguration, und jemand
  schriebe sie von Hand. Genau dort fängt Drift an. Belegt ist außerdem, dass
  die Zweige einander **updaten** können: `install.ps1 -Update` gegen eine mit
  `install.sh` erzeugte Installation ersetzte 78 Infrastruktur-Dateien und ließ
  Ledger, Kaskadenstand und den von Hand eingetragenen Smoke-Test unberührt.
- **Drei Stellen, an denen der Windows-Zweig strenger ist als der Bash-Zweig.**
  Die Platzhalter-Ersetzung braucht kein eingebettetes `python3`-Here-Doc mehr,
  sondern .NET-Bordmittel. Die Sperrprüfung vor einem Update ist eine vom
  Betriebssystem **durchgesetzte** Sperre (`FileShare::None`) statt des
  kooperativen `flock`, und `kit-einrichten.ps1` probt sie mit **zwei
  Prozessen** statt mit einem. Und der API-Key wird nicht mit `chmod 600`
  geschützt — das läuft unter Windows ohne Fehler durch und bewirkt **nichts**,
  der Schlüssel läge danach lesbar da, mit einem grünen Haken daneben —,
  sondern über eine ACL, die anschließend **nachgeprüft** wird.
  Umgekehrt ausdrücklich benannt: Der Selbsttest von `install.ps1` kann die
  `.sh`-Entrypoints nicht syntaktisch prüfen, weil unter Windows keine `bash`
  vorliegt. Er sagt das, statt Vollzug zu melden.
- **Die Doppelbahn: eine Testsuite, zwei Shells.** Das Kit bekommt einen
  nativen Windows-Zweig in PowerShell, während Bash die Linux-Implementierung
  bleibt ([`plans/windows-nativ.md`](plans/windows-nativ.md)). Der nahe
  liegende Weg wäre eine zweite Testsuite gewesen — und das wäre der eine
  Fehler, der das Vorhaben zum Scheitern bringt: Zwei Suiten driften genauso
  wie zwei Implementierungen, nur unbemerkt. Neu ist deshalb
  [`team/tests/conftest.py`](geteilt/tests/conftest.py) mit der `Schale`: Ein
  Test formuliert nur noch **Schritte**, und wie ein Schritt in der jeweiligen
  Shell ausgesprochen wird, weiß allein der Harnisch. Damit wird eine künftige
  Feldlehre auf der anderen Bahn **automatisch rot**, bis sie nachgezogen ist
  — Drift ist nicht verboten, sondern sichtbar. Sechs Tests (`BL-18`, `BL-24`,
  `BL-28`, `BL-32`, `BL-41`, `HM-32`) tragen keine Shell-Syntax mehr im
  Testkörper. Die Schritte einer Folge bleiben dabei in **einem** Prozess,
  weil `team_guard_begin` seinen Schnappschuss in einer Shell-Variablen
  ablegt: Ein `verify` im zweiten Prozess sähe einen leeren Schnappschuss und
  spräche jede Rolle frei — grün und wertlos. Der Kopf der Datei legt zugleich
  die **Aufrufkonvention** für den PowerShell-Zweig fest (sieben Punkte),
  damit Stufe 3 nicht gegen einen unausgesprochenen Vertrag baut.
- **Die Doppelbahn-Quote steht in jedem Testlauf.** Gleichwertigkeit lässt
  sich nicht zusichern, ohne sie zu messen, und eine Schwelle („ab fünf
  Ausnahmen gilt der Zweig als abgehängt") wäre willkürlich und sofort
  verhandelbar. Der Bericht nennt stattdessen, wie viele Tests auf beiden
  Bahnen liefen, wie viele die pwsh-Bahn übersprangen und wie viele bewusst
  mit `@pytest.mark.nur_bash` geführt werden. Jede Markierung braucht eine
  Begründung und gehört zusätzlich in den Backlog.
- **[`pruefe-windows.ps1`](pwsh/pruefe-windows.ps1)** — die Vorflug-Probe für den
  nativen Zweig, **eigenständig** und ohne jede Kit-Abhängigkeit, damit sie
  einzeln auf die Zielmaschine kopiert werden kann. Sie beantwortet, was der
  Bauplan bisher nur annimmt: ob PowerShell die Agenten-CLI findet und startet
  (unter Windows ein `.cmd`-Shim — schlägt das fehl, **sieht das aus wie ein
  Auth-Fehler und ist keiner**), ob `[System.IO.FileStream]` mit
  `FileShare::None` über Prozessgrenzen sperrt (der Ersatz für `flock`,
  geprüft mit einer Zwei-Prozess-Gegenprobe statt mit einer Erwartung), und
  wie die Auth-Lage aussieht. Der Standardlauf **kostet nichts**; die
  abschließende Antwort auf die Abo-Frage braucht `-MitEchtemAufruf` und sagt
  das vorher. Erfolgskriterium ist der Exit-Code, nicht die Schlusszeile.
- **Klonen und Einbinden ist jetzt eine Routine — für Linux und für Windows
  mit WSL.** Bis hierher begann jede Anleitung in dem Zustand, in dem die
  Autorenmaschine ohnehin war. Neu ist [`kit-einrichten.sh`](bash/kit-einrichten.sh):
  die Vorflug-Prüfung zwischen `git clone` und `install.sh`. Fünf Abschnitte —
  Umgebung (Linux/WSL1/WSL2), Bordmittel (`bash` ≥ 4, `git`, `python3` ≥ 3.8,
  `flock` als Fehler; `pytest` und die Agenten-CLI als Hinweis), Lage des
  Klons, Auth, Kurzbefehl — und am Ende die Übergabe an `install.sh`, wenn ein
  Zielpfad genannt wurde. Es ruft **keine** Agenten-CLI auf und kostet nichts.
  Der Bauentscheid dahinter: **proben statt voraussetzen.** Das Skript schließt
  nicht aus dem Pfad auf die Rechte, sondern legt eine temporäre Datei an,
  ruft `chmod +x` auf und prüft, ob das Bit hält — danach `flock -n` auf
  dieselbe Datei. Dieselbe Haltung wie A.5: Die Heuristik erklärt den
  Regelfall, die Probe entscheidet den Einzelfall.
- **[`doku/einrichtung.md`](doku/einrichtung.md)** — die Routine ausgeschrieben:
  kurzer Weg je Plattform, Bordmittel je Distribution, WSL-Besonderheiten,
  IDE-Beispiele (**VS Codium** unter Linux, **VS Code + WSL-Erweiterung** unter
  Windows — der Grund ist die Lizenz der Remote-Erweiterungen, nicht der
  Geschmack), Auth, Einbindung, Gegenprobe, elf Fehlerbilder mit Ursache und
  Abhilfe, und ein Abschnitt **Belegstand**. Vorangestellt ist die Tabelle
  *Was Pflicht ist und was Beispiel*: Pflicht sind `bash`/`git`/`python3`/
  `flock`; IDE, Agenten-CLI und Modell sind Beispiele mit benanntem
  Tauschpunkt. Eigener Unterabschnitt für den Fall **„nur WSL 1 möglich"**
  (VM ohne nested virtualization, gesperrte Firmware): erst der Schalter am
  Hypervisor je Produkt, dann — weil die eingebaute Sperrprobe einprozessig ist
  und auf einer Syscall-Übersetzung nur die schwächere Aussage trifft — eine
  **Zwei-Prozess-Gegenprobe für `flock`**, und die Regeln, die dort strenger
  gelten (`/mnt/c` doppelt verboten, obwohl WSL 1 dort *schneller* ist).
- **[`scripts/`](bash/scripts/) — die Maschinen-Skripte liegen jetzt im Repo.**
  README, `install.sh` und `TEAM.md` verwiesen auf
  `~/.claude/scripts/team-auth-setup.sh`, eine Datei, die es nur auf der
  Autorenmaschine gab: **Wer das öffentliche Repo klonte, bekam eine Anleitung,
  deren erster Schritt ins Leere zeigte.** Neu ausgeliefert werden
  `scripts/team-auth-setup.sh` und `scripts/team-init.sh`;
  `kit-einrichten.sh --verknuepfen` legt dafür unter `~/.claude/scripts/` einen
  **Symlink** an, nie eine Kopie (eine zweite Kopie läuft dem Kit unbemerkt
  hinterher), und rührt eine dort vorhandene echte Datei nicht an, sondern
  meldet sie.
- **[`.gitattributes`](.gitattributes)** mit `* text=auto eol=lf`. Git for
  Windows klont per Default mit `core.autocrlf=true`; der Shebang wird dann zu
  `#!/usr/bin/env bash\r` und bash meldet `bad interpreter` — ein Fehlerbild,
  das nach einer kaputten Installation aussieht und keines ist. Damit ist der
  Fall nicht mehr dokumentiert, sondern erledigt. Die CRLF-Prüfung in
  `kit-einrichten.sh` bleibt trotzdem: für Klone, die älter sind als die Datei.
- **`kit-test.sh`: neuer Schritt 9/9 — Einrichtungsroutine.** Die Routine steht
  **vor** `install.sh`; wer sie kaputt ausliefert, blockiert den Einstieg,
  bevor die Schritte 1–8 überhaupt greifen. Geprüft werden Syntax aller neuen
  Skripte, ein Durchlauf mit `--nur-pruefen` (Exit 0, nichts angefasst, keine
  Probendatei zurückgelassen), die Ablehnung eines Zielpfads ohne Git samt
  genanntem Ausweg, der Launcher **über einen Symlink**, der LF-Riegel in
  `.gitattributes` und dass die README nicht mehr auf den Pfad der
  Autorenmaschine zeigt. Beim ersten Lauf fiel der Schritt selbst durch: Das
  „Verzeichnis ohne Git" lag im Wegwerf-Repo und war damit sehr wohl in einem
  Arbeitsbaum — der Test hätte eine Ablehnung als ausbleibend geprüft, die
  nicht ausbleiben darf.
- **[`doku/anhang-a.md`](doku/anhang-a.md), A.12** — die Warum-Schicht dazu:
  die Lücke, die der fremde Klon aufdeckte, die drei WSL-Fallen mit ihrem
  gemeinsamen Muster („sieht aus wie ein kaputtes Kit und ist keines"), der
  Entscheid für Proben statt Annahmen und der Belegstand.

### Removed

- **`doku/release-vorlage.md` entfernt.** Das Kit veröffentlicht keine
  GitHub-Releases; ausgeliefert wird der **Quellstand**, und der Weg dorthin
  ist `git clone` (siehe [doku/einrichtung.md](doku/einrichtung.md)). Eine
  Vorlage für eine Seite, die niemand füllt, ist genau die Sorte Dokument, die
  später als geltender Prozess gelesen wird. `CHANGELOG.md` bleibt der Ort, an
  dem eine Änderung samt Begründung nachschlagbar ist — daran ändert sich
  nichts. Mitgezogen: Die README nennt `kit-test.sh` jetzt „DAS Gate vor jedem
  **Push**" statt „vor jedem Release", ebenso die Skizze in
  [plans/roadmap-skizzen.md](plans/roadmap-skizzen.md).

### Changed

- **README: Gliederung mit Inhaltsverzeichnis.** Die Seite ist auf 400 Zeilen
  gewachsen und hatte keinen Einstieg — neu ist ein Abschnitt **Inhalt** direkt
  unter dem Kopf: ein Verweiskasten auf
  [doku/einrichtung.md](doku/einrichtung.md) für alle, die das Kit zum ersten
  Mal auf eine Maschine holen, eine Tabelle der zehn Abschnitte dieser Seite,
  und eine Tabelle **Die Dokumentation** — welche Datei in `doku/` für wen
  gedacht ist, samt der Feststellung, dass `doku/` im Kit bleibt und `TEAM.md`
  die Anleitung im Zielprojekt ist.
- **README**: Der Einstieg beginnt jetzt beim `git clone` und führt über
  `kit-einrichten.sh`; die Auth-Voraussetzung zeigt auf `scripts/`, der Baum
  unter *Aufbau des Kits* führt `scripts/`, `kit-einrichten.sh` und
  `doku/einrichtung.md`. `install.sh` nennt im Auth-Hinweis den Pfad im Kit
  statt den auf der Autorenmaschine.

> **Belegstand dieses Eintrags:** Der Linux-Weg ist auf der
> Entwicklungsmaschine durchlaufen. Der WSL-Weg ist **hergeleitet, nicht
> durchlaufen** — die Regeln folgen aus den bekannten Eigenschaften von DrvFs
> und Git for Windows; die Proben melden den Fall an der Maschine. Ein
> vollständiger Durchlauf unter Windows steht aus.

## [2.10.0] — 2026-08-16

**Der Loop hält nicht mehr an, wo er neunmal dasselbe gehört hat.** Der vierte
`BL-41`-Ausgang — Log meldet Erfolg, Quittung fehlt — ist im Feld in neun
Kaskaden aufgetreten und jedes Mal gleich ausgegangen; er prüft sich jetzt
selbst, streng und in beide Richtungen. Dazu zwei Feldfunde am Rand des
Betriebs: ein Kit-Test, der am Füllstand des Beutebuchs hing, und ein
`.gitignore`, das der Installer für vollständig hielt, weil es den Block
*überhaupt* trug. Damit ist der Backlog des Kits wieder leer. Dazu eine
Festlegung, die bisher nur im Kopf des Autors stand: **Modellagnostik mit
benanntem Anspruch** — das Kit kennt keine Modellnamen, sondern zwei Stufen und
sechs vorausgesetzte Fähigkeiten; das Fernziel sind bezahlbare lokale Modelle,
eingewechselt von unten nach oben.

### Added

- **Der vierte Ausgang prüft sich selbst** (`BL-110`, schließt `BL-108` mit).
  Fehlt die Quittung, während das Log sich selbst für erfolgreich erklärt
  (`BL-41`), fährt `team_quittung_selbstpruefung` die Prüfliste jetzt selbst,
  statt den Lauf anzuhalten und einen Menschen dieselben drei Schritte gehen zu
  lassen. Im Feld ist der Fall in **neun** Kaskaden aufgetreten und **jedes
  Mal** gleich ausgegangen: Arbeit fertig, nur die Quittung fehlt.
  Drei Bedingungen im UND, im Zweifel „nicht bestanden": Arbeit vorhanden,
  **mindestens eine Datei unter `TEAM_TEST_ORDNER` berührt** (die Blindstelle,
  die Commit und grüner Baum nicht sehen — `BL-108`), Smoke-Test grün. Ein
  gesprengter Soft-Cap schließt die Automatik aus; abschaltbar über
  `TEAM_QUITTUNG_AUTO=0`. Uncommittete Arbeit wird dabei gesichert, sonst liefe
  die nächste Stufe auf schmutzigem Baum.

### Changed

- **Die Modellhaltung des Kits steht jetzt in den Dokus — als Agnostik mit
  benanntem Anspruch.** Bisher stand nirgends, warum die Rollen zwei Stufen
  ansprechen (`TEAM_MODEL_LOOP`, `TEAM_MODEL_STRONG`) statt Modellnamen, und
  „Opus" tauchte in der Anleitung wie eine Voraussetzung auf. Neu und
  gleichlautend in [README.md](README.md) (Abschnitt **Modelle**),
  [bootstrap/TEAM.md](bootstrap/TEAM.md) (*Welches Modell arbeitet wo*),
  [entry/team.config.sh](bash/entry/team.config.sh) (kommentierter Block an der
  Stelle, wo man es verstellt) und [doku/anhang-a.md](doku/anhang-a.md) (**A.11**,
  die Warum-Schicht): Das Kit bindet sich an **kein** Modell und keinen
  Anbieter; `sonnet`/`opus` sind Defaults, keine Voraussetzung. Vorausgesetzt
  werden **sechs Fähigkeiten** — große Regeldatei tragen, Werkzeuge zuverlässig
  aufrufen, das `<promise>`-Protokoll bis zum Ende durchhalten, unerzwungene
  Auflagen einhalten, ohne Rückfragen headless arbeiten, eine Stufe samt Tests
  zu Ende bringen —, und das Niveau, auf dem sie heute nachweislich reichen,
  ist Sonnet/Opus. **Langfristig lokal:** Sobald bezahlbare Open-Weights-Modelle
  diese Fähigkeiten halten, werden sie **von unten nach oben** Standard — erst
  die schwache Stufe (Masse der Aufrufe, billiger Irrtum), dann die starke.
  A.11 benennt dazu drei Dinge ehrlich: Das Kit ist modellagnostisch, aber
  **nicht CLI-agnostisch** (`team_claude()` ist die einzige Aufrufstelle, an ihr
  hängen Ergebnis-JSON, Auth-Fallback und 429-Behandlung); der Guard wird durch
  einen Modellwechsel **wichtiger**, nicht unwichtiger; und die Kostenmechanik
  misst USD — im lokalen Betrieb wäre sie strukturell null und damit eine
  Kennzahl, die zum Wegsehen erzieht (`BL-9`/`BL-14`-Falle). Ein Lauf mit einem
  lokalen Modell ist **nicht** belegt: Ziel, nicht Zustand.

### Fixed

- **`install.sh --update` zog ein gewachsenes `.gitignore` nie nach**
  (`BL-109`). Der Update-Pfad sah die Datei gar nicht an, und die
  Erstinstallation prüfte nur, ob der Block **überhaupt** dasteht — nicht, ob
  er vollständig ist. Ein Projekt, das früh installiert und seither brav
  `--update` gefahren ist, blieb damit dauerhaft auf dem Fragmentstand seines
  Installationstages, während der Installer Erfolg meldete. Im Feld
  (Feld A) fehlten so `.team-focus-harry` und `.team-focus-marv`: beide
  standen nach **jedem** Sweep als untracked im Baum, sahen im Closeout wie
  unfertige Arbeit aus, und ein unachtsames `git add -A` hätte einen
  Fokus-String verewigt, der für genau einen Lauf galt. Beide Pfade vergleichen
  jetzt **Zeile für Zeile** gegen `bootstrap/gitignore.fragment` und melden die
  fehlenden namentlich, samt kopierbarem Nachtrag-Befehl. **Ergänzt wird
  nichts** — eine fehlende Zeile kann eine bewusst entfernte sein, und
  `--update` fasst Projektdateien grundsätzlich nicht an. Der stille Fall ist
  der teure; die Meldung ist die risikofreie Hälfte.

- **`test_bl47_sweep_ergebnis.py` hing an einem leeren Beutebuch** (`BL-62`).
  Die Gegenproben hängten Funde mit **fest verdrahteten** Nummern an, während
  `_fixture()` das echte Beutebuch des Zielprojekts hereinkopiert und
  `redteam.sh` neue Funde über `next-id` vorher/nachher zählt. Ein `HM-1`, den
  es dort längst gibt, erhöht die nächste freie Nummer nicht — der Sweep meldet
  korrekt „keine neuen Funde", und der Test fällt um, obwohl die Mechanik
  stimmt. Die Nummer kommt jetzt aus dem kopierten Beutebuch. Im Feld
  (Feld A, Beutebuch bis `HM-100`) sind daran zwei Gegenproben unmittelbar
  nach einem Kit-Update rot geworden.

## [2.9.0] — 2026-08-14

**Der Backlog ist abgearbeitet.** 26 offene Rückmeldungen aus dem Feld —
`BL-20`…`BL-61` — von drei Buchungsverlusten am Kostenwerkzeug über einen
Guard-Rollback, der Vollzug meldete, den er nicht leisten konnte, bis zu zwölf
Betriebslehren, die nirgends standen. Vier Funde wurden **beim Bauen** entdeckt
und mit behoben; zwei davon hätte der jeweilige Fix selbst verursacht.

### Fixed

- **Drei Buchungsverluste am selben Werkzeug.** `akteur-abschluss` ersetzte
  still, wo `rollen-abschluss` seit `BL-5` abbricht (`BL-25`, im Feld 5,5515
  USD spurlos verloren); die Wrapper verschluckten Schalter, sodass `--kaskade`
  nie ankam und auf die Kaskade aus `.ralph-plan` gebucht wurde (`BL-26`, eine
  abgeschlossene Zeile über 8,4678 USD ersetzt); **ein** Notiztext beschriftete
  **zwei** Ledger-Zeilen (`BL-34`, zweimal im Feld die Arbeit des Red Teams
  über Ralphs Baustufen).
- **Der Wächter sah die vergessene Buchung nicht** (`BL-27`): `ledger-pruefen`
  wischte jede Kaskade ohne Rollenzeile als „geplant" weg — 33,89 USD lagen
  ungebucht in den Logordnern, gemeldet wurden null Warnungen. Das tragende
  Merkmal ist das **Alter** der Logs, nicht ihre Anwesenheit: Während eines
  laufenden Baus sind offene Logs der Normalzustand. Dieselbe Mechanik meldet
  beim Buchen Logs, die aus der Zeit **zwischen** zwei Kaskaden stammen
  (`BL-45`).
- **Der chirurgische Rollback konnte keine Verzeichnisse entfernen** (`BL-24`)
  und druckte den Vollzug elf Zeilen vor dem Aufräumen. Jetzt `rm -rf` mit
  Plausibilitätsprüfung, Erfolgskontrolle und Meldung **danach**.
- **Ein quittierter Fund ohne wirksamen Regressionstest** (`BL-22`/`BL-28`):
  Der Substanz-Anker bestand, sobald irgendeine im Fundblock genannte Datei im
  Diff lag — meist die Produktivdatei. Geprüft wird jetzt die reservierte
  Reproducer-Datei; `xfail` verlangt `strict=True`, und Franks Dreisatz beginnt
  mit der Gegenprobe „ohne den Fix muss der Test rot sein".
- **Der Fundblock wird geprüft, bevor er Geld kostet** (`BL-29`):
  `beutebuch.py lint` vor dem ersten Frank-Aufruf, Exit 3 statt Fehlversuch —
  ein unbrauchbarer Auftrag ist kein Versagen des Ausführenden.
- **Der Deckel vernichtete die Quittung statt der Arbeit** (`BL-30`): Ein
  nachweislich erfolgreicher read-only-Sweep behält seinen Zustandszeiger.
- **Der Cap verdeckte die `BL-41`-Erkennung** (`BL-60`): Eine Stufe, die beides
  tat, meldete sich als generischer Fehler. Die Reihenfolge der **Meldung** ist
  gedreht, der Effekt des Caps unverändert. Dazu der dritte Ausgang in der
  Prüfanleitung (`BL-61`): Rot **nur** in den neu angelegten Testdateien der
  Stufe heißt defekter Testaufbau, nicht kaputter Produktivcode — ein Neubau
  hätte im Feld 330 Zeilen korrekte Arbeit weggeworfen.
- **Der Budget-Stopp stoppte im teuersten Moment** (`BL-23`): Kulanzband von
  15 % für eine angefangene Fixrunde, **einmal**; jeder Abbruch druckt jetzt
  die offenen Funde und den Fortsetzungsbefehl.

### Changed

- **Die Red-Team-Aufträge behaupten keinen Stack mehr** (`BL-20`). Der
  ausgelieferte Default beschrieb eine statische Website — in jedem anderen
  Projekt eine **sachlich falsche** Behauptung, die das Modell übernimmt.
  Projektseitig übersteuerbar über `TEAM_REDTEAM_AUFTRAG_HARRY`/`_MARV`.
  Marvs Auftrag fragt zusätzlich, **was der gewöhnliche Pfad kostet** (`BL-21`,
  mit Schwelle: asymptotisch, kein Feintuning).
- **Der Red-Team-Fokus hat ein Verfallsdatum** (`BL-31`): an den Stand
  gebunden, nicht an die Prozessumgebung. Dazu seine **Bauform** — „welche
  bestehenden Verträge berührt das Neue?" (`BL-43`) — und die Auflage, dass
  Prüfpunkte in den **String** gehören, nicht in die Übergabenachricht
  (`BL-44`). Zwei neue Fragen in jedem Sweep-Prompt: Kontrollfluss statt
  Rumpfvergleich und die Durchzählung mitbenutzter Bedingungen (`BL-39`).
- **`A2 / 1,25` gilt nur für schreiblastige Sitzungen** (`BL-32`); reine
  Dateirotation zählt nicht mehr als Churn. Die A1-Regel nennt die vier
  Eigenschaften eines tauglichen Abo-Messwegs, statt ein Werkzeug zu nennen,
  das dem Kit nicht gehört (`BL-33`).
- **Zwölf Feld-Betriebslehren** in `doku/anhang-a.md` (`BL-35`…`BL-38`), die
  planwirksamen zusätzlich im Architekten-Briefing.

### Added

- **`./team-status.sh --altlast [N]`** (`BL-40`) — Produktivdateien ohne Diff
  seit N Kaskaden. Nur eine Kennzahl: Die Diff-Bindung ist der Grund, warum die
  Sweeps bezahlbar sind.
- **`kosten.py turns`** (`BL-37`) — das Turn-Profil stand in jedem Log und
  wurde nie ausgewertet. `vollautomatik.sh` druckt es im Abschlussbericht.
- **`team/tools/zitat_lint.py`** (`BL-50`, Stufe 2) — meldet Plandateien, die
  einen erledigten Backlog-Eintrag noch als offene Frage zitieren. Bewusst
  schmal: Der erste Anlauf fiel prompt in die eigene Falle und meldete drei
  Rückblicke im Roadmap-Dokument des Kits.
- **`plans/backlog-archiv.md`** (`BL-53`) — 58 abgetragene Einträge, wörtlich.
  Der aktive Backlog schrumpft von 154 KB auf 6 KB.

### Beim Bauen gefunden

- **`kit-test.sh` gab bei rotem Testlauf Exit 0 zurück** (`BL-59`) — `RC=$?` im
  `then`-Zweig eines `if ! cmd`. Rot für den Menschen, grün für jede Automatik.
- **Der scharfgestellte Guard-Rollback hätte die Kostenlogs des laufenden
  Aufrufs gelöscht** — `.team-logs/` ist ein untracked Verzeichnis außerhalb
  jeder Whitelist. `TEAM_GUARD_LAUFZEIT` nimmt die Artefakte der Shell aus der
  Bewertung.
- **Die `BL-27`-Prüfung hätte bei jedem `--budget` mitten im Lauf rot
  gemeldet** — `test_bl13` fing es beim Bauen ab und erzwang das richtige
  Merkmal.
- **`BL-42` und `BL-58` waren derselbe Fund**, zweimal aus demselben
  Feldprojekt gemeldet: Der erste Bericht blieb liegen, `--update` überschrieb
  den Feldfix, das Feld musste ihn erneut melden.

## [2.8.1] — 2026-08-14

**Ein Kit-Test, der nur dort scheitern kann, wo niemand hinsieht, ist keine
Zusicherung.** Aus dem Feldprojekt kam zurück, dass `test_zentrale_defaults`
den Soft-Cap per `source team/lib.sh` las — und `lib.sh` sourct in ihren ersten
Zeilen die `team.config.sh` des Projekts. Der Test maß damit den *Projektwert*
und behauptete, den *Bibliotheks-Default* zu prüfen. Im Kit-Repo (das gar keine
`team.config.sh` hat) und in jeder frischen Installation ist er deshalb immer
grün; rot wird er ausschließlich in einem Feldprojekt, das seine Caps
regelkonform angehoben hat.

### Fixed

- **`test_zentrale_defaults` misst wieder das Kit (`BL-58`).** Neu ist
  `_lib_default()`: Es liest die Zeile `NAME="${NAME:-wert}"` **statisch** aus
  `team/lib.sh`, statt die Bibliothek zu sourcen. Zurückgespielt aus
  `Feld A`, wo der Fix seit dem 2026-08-09 lief und ein
  `install.sh --update` auf 2.6.0 ihn überschrieben hatte — der `BL-12`-Fall,
  vor dem der Installer selbst warnt.
- **`kit-test.sh` meldete Fehlschläge rot und beendete sich mit Exit 0
  (`BL-59`).** `RC=$?` stand im `then`-Zweig eines `if ! cmd` — dort hat das
  `!` den Status bereits umgedreht, `$?` ist immer 0. Das Gate schrieb
  „FEHLGESCHLAGEN (Exit 0)" und gab genau diese 0 zurück: für jeden Aufrufer
  ein grüner Lauf. Gefunden bei der Gegenprobe zur neuen Stufe 5.
- **`gelb()` war in `kit-test.sh` nie definiert**, wurde aber im Fehlerzweig
  der Abgleich-Pfad-Erkennung aufgerufen — bei `set -e` hätte dort statt der
  Erklärung ein „command not found" mit Exit 127 gestanden.

### Added

- **`kit-test.sh` fährt die Regressionssuite zweimal — Stufe 5 ist neu:**
  einmal im Auslieferungszustand, einmal gegen eine Installation mit
  **angepasster** `team.config.sh` (Caps 10/20, Präfixe `fix(qa)`/`feature`,
  zwei Domänen). Verstellt wird nur, wozu die Config an Ort und Stelle einlädt;
  Pfade und Ordner bleiben unangetastet — die sind die Ablage, gegen die Tests
  gelten dürfen, nicht der Regler, an dem ein Projekt dreht. Schlägt der zweite
  Lauf fehl, nennt die Meldung die Klasse (Messstelle statt Zusicherung) und
  `_lib_default()` als Vorbild. Ein `grep`-Riegel davor stellt sicher, dass die
  `sed`-Anpassung überhaupt gegriffen hat — ein Schritt, der nichts verstellt,
  wäre derselbe Fehler eine Etage höher.
- **`test_projektwert_haelt_das_hard_groesser_soft_verhaeltnis`** — ebenfalls
  aus dem Feld zurückgespielt und dort vom Update mitgerissen. Er prüft
  ausdrücklich die **aufgelösten** Werte: `team_budget_check` wertet den
  Hard-Cap nur bei `hard > soft` aus, bei `hard == soft` verlieren Frank und
  Axel ihren harten Abbruch still. Genau diese Falle war bei der Cap-Anhebung
  im Feld beinahe zugeschnappt. Damit 281 Testfälle.

## [2.8.0] — 2026-08-13

**Das Interview redet jetzt mit dem Anwender, nicht mit dem Autor.** Ein Einzug
in `Feld C` legte offen, dass die Fragen zwar korrekt waren, aber
nur für den verständlich, der die Mechanik dahinter schon kennt: Der Anwender
trug `tests/` in den *Prüfumfang* ein — den Ordner, den er zwei Fragen später
als *Schreibzone* vergab —, und ließ zugleich `main.py` und `bin/` weg, also
genau den Code, für den die Frage gebaut wurde.

### Changed

- **Jede Interview-Frage hat einen Vorspann in Anwendersprache.** Was die
  Antwort bewirkt, ein konkretes Beispiel und was ein falscher Wert kostet.
  Begriffe, die nur intern etwas heißen — „Produktivcode-Ordner", „Guard",
  „Domänen", „Smoke-Test" — stehen nicht mehr in der Frage, sondern werden
  erklärt: „Ordner mit dem Programmcode", „ein Wächter setzt das durch",
  „Kostenkonten", „Prüfbefehl".
- **Die Fragen kommen in neuer Reihenfolge:** erst Test- und Plan-Ordner, dann
  der Prüfumfang. Vorher wurde nach Code *außerhalb* gefragt, bevor feststand,
  welche Ordner die Rollen beschreiben dürfen — die Frage war zum Zeitpunkt
  ihres Erscheinens gar nicht beantwortbar.
- **Der Installer listet Kandidaten für den Prüfumfang auf.** Was in der Wurzel
  neben dem Produktivcode-Ordner liegt und nach Code aussieht (`main.py`,
  `bin/`, `deploy/`), steht jetzt zum Abschreiben in der Frage. Beiwerk —
  `docs/`, `data/`, Konfigurationsdateien, die Team-Entrypoints — ist gefiltert.
- **Die `BL-51`-Warnung sagt die Folge in einem Satz:** „Der Wächter, der sie
  von deinem Code fernhält, greift in diesem Ordner NICHT" — und nennt den
  sicheren Ausweg beim Namen (`team-plans/`).

### Fixed

- **Ein Schreibordner im Prüfumfang wird wieder herausgenommen.** Stand
  `tests/` in beiden Antworten, sagte der Rollen-Auftrag in **einem Absatz**
  „Du änderst NIEMALS Produktivcode (… und tests/)" und „Schreiben NUR unter
  tests/". Harrys Reproducer-Auftrag war damit widersprüchlich; welche Hälfte
  gewinnt, entschied das Modell pro Lauf neu. Der Installer entfernt die
  Kollision und begründet sie. Der Bestandsschutz für vorhandene Testdateien
  liegt ohnehin woanders (`BL-51`).
- **Die Schlussbefehle laufen auch bei Pfaden mit Leerzeichen.** `git -C
  /home/…/Projekt (copy) add -A` war nicht kopierbar — der Zielpfad steht jetzt
  in Anführungszeichen, im Einzug wie im `--update`.
- **Die Regeldatei nannte einen Platzhalter, den niemand füllt.** In
  `## Kostenkontrolle` stand `{{z. B. Sonnet via Claude Code — …}}` — kein
  echter Platzhalter (die Prüfung sucht `{{GROSSBUCHSTABEN}}`), also stand er
  **wörtlich so in jeder installierten `CLAUDE.md`**. Daneben vier weitere
  Substitutions-Leichen (`Soft-Cap `5``, `` `5`/`10` ``, ein nacktes
  `` (`sonnet`) ``) und ein Verweis auf `team-lib.sh`, die es seit dem
  `team/`-Namensraum nicht mehr gibt. Alle fünf Stellen nennen jetzt die
  **wirklichen** Variablennamen und ihre Defaults.
- **Stale Pfadnamen quer durch Kommentare und Docstrings.** `team-lib.sh` →
  `team/lib.sh`, `scripts/kosten.py` → `team/tools/kosten.py`,
  `scripts/beutebuch.py` → `team/tools/beutebuch.py`, `prompts/rolle-*.md` →
  `team/prompts/rolle-*.md`. Wer (Mensch oder Rolle) einem dieser Verweise
  folgte, landete im Leeren.
- **`team.config.sh` empfahl im Kommentar genau das, was `BL-9` verbietet.**
  Der Domänen-Block erklärte die zweite Domäne als „Arbeit an der
  Team-Infrastruktur" und gab `"app team"` als Beispiel — eine Zeile, die in
  einem Feldprojekt strukturell `0.0000` bleibt. Jetzt steht dort, warum EIN
  Konto der Normalfall ist und was mehrere kosten.
- **Doppelte Zeile und kaputte Auszeichnung in `TEAM.md`.**
  „Guard-Experimente nur in einem Wegwerf-Repo" stand zweimal hintereinander;
  im API-Key-Absatz war Fettschrift ineinander verschachtelt.

### Removed

- **`doku/anhang-a.md` war eine Wiki-Seite aus einem fremden Repo.** Sie trug
  Wiki-Frontmatter, **neun tote Links** (`../konzepte/…`, `../vorlagen/…`,
  `../index.md`), eine zweite Platzhalter-Konvention, die niemand füllt
  (`{{Plan-Ordner}}`, `{{loop-skript}}`, `{{ledger-datei}}`) — und vor allem
  eine Anleitung, **die Skripte zu generieren**, die das Kit längst ausliefert.
  Neu geschrieben als kit-native Warum-Schicht: −28 % Zeichen, ein einziger
  verbleibender Link, und ein Kopf, der sagt, wofür die Datei **nicht**
  zuständig ist. Die Abschnittsnummern `A.0`–`A.10` bleiben stabil, weil
  Regeldatei, Regel-Inventar und Backlog darauf verweisen.
- **`bootstrap/ermittlungsakten/` gelöscht.** Der Installer legt den Ordner
  direkt an; die Vorlage wurde nie kopiert.

## [2.7.1] — 2026-08-12

**Der Weg zurück ins eigene Projekt.** Zwei Lücken, die beide erst auffielen,
als die Frage lautete: „Was hat mein zukünftiges Ich in sechs Monaten
eigentlich zur Verfügung?" — Antwort: im Projekt liegt nur `TEAM.md`, der
README bleibt im Kit-Repo zurück.

### Added

- **`TEAM.md` erklärt jetzt, wie man auf eine neue Kit-Version hebt.** Bisher
  stand dazu **kein Wort** in der einzigen Anleitung, die im Zielprojekt liegt.
  Neu: der Befehl, was `--update` anfasst und was nicht, die `--force`-Warnung,
  und vor allem **der Schritt, den nur der Mensch machen kann** — die Regeln aus
  der neuen `CLAUDE.md` nachziehen, weil der Updater sie zum Schutz der
  Projektdaten nicht überschreibt. Mit dem kopierbaren `diff`-Befehl aus dem
  Fix unten.

### Fixed

- **Der Abgleich-Hinweis beim `--update` war nicht ausführbar.** Er nannte
  `diff <(…) <zieldatei>` — das `<(…)` stand für „die mit deinen Werten
  gerenderte Kit-Vorlage", nur sagte er nirgends, wie man die rendert. Der
  Befehl ließ sich nicht kopieren, und der Hinweis verlangte damit genau die
  Arbeit, die er abnehmen wollte. Bauart `BL-44`: angekündigt, aber nicht am
  wirksamen Ort ausführbar. Der Installer legt die gerenderte Fassung jetzt in
  einem Temp-Verzeichnis ab, **behält sie bei einer Abweichung** und druckt den
  fertigen Befehl samt Zeilenzahl der Unterschiede. **Bewusst nicht im Projekt
  abgelegt:** Eine uncommittete Datei außerhalb der Whitelist sieht für den
  Read-Only-Guard aus wie ein Regelbruch.

  Sechs neue Prüfungen in `kit-test.sh` Stufe 5 sichern das ab — dass kein
  Platzhalter mehr auftaucht, dass die genannte Datei existiert, gefüllte Werte
  trägt, der Befehl wirklich läuft, und dass sie **außerhalb** des Projekts
  liegt. Gegenprobe gefahren: Rückbau auf den alten Hinweis → rot.

## [2.7.0] — 2026-08-12

**Die Regeldatei wird geschnitten, und ein Gurt bewacht den Schnitt (`BL-56`).**

Jede Rolle startet über `claude -p`; Claude Code lädt dabei automatisch die
installierte `CLAUDE.md`. Bei ~25 Rollenaufrufen je Kaskade waren das rund
**990k Token allein für Regeln** — und die Rolle bekam ~11k Token Projektregeln
gegen ~500 Token eigenen Auftrag. Der Dreischnitt bringt die Vorlage auf
**26.985 B (−31,6 %)** nach dem Grundsatz **„das WANN gilt für alle, das WIE nur
für einen"**. Zuschnitt am Ende: **Rollen-Regeln → Regeldatei, Bedienung →
`TEAM.md`, Bau → Anhang A.**

Damit dabei nichts still verschwindet, entstand zuerst das **Regel-Inventar**:
73 klassifizierte Aussagen, 61 davon geltendes Recht mit wörtlichem Zitat und
Trägerdatei, geprüft als Stufe 7 in `kit-test.sh`.

Dazu ein **Einstieg für Entwickler, die das Kit nicht kennen** — bisher benutzte
`TEAM.md` ein Dutzend Fachbegriffe, ohne sie irgendwo zu erklären.

### Added

- **Einstieg für Neulinge in `TEAM.md` — „Worum es überhaupt geht" plus
  Glossar.** Bisher traf ein Entwickler, der das Kit nicht kennt, in den **ersten
  32 Zeilen** auf vier undefinierte Begriffe (*Guard*, *Sweep* in Zeile 17;
  *Kaskade*, *Cap*, *Closeout* in Zeile 32) — und ein Glossar gab es nirgends,
  obwohl *Kaskade* 14×, *Guard* 9×, *Beutebuch* und *Ledger* je 7× vorkommen. Neu
  sind ein Abschnitt, der das Modell in drei Punkten erklärt (geplant wird vor dem
  Bauen · Finder ≠ Fixer · jeder Lauf wird gezählt), und ein Glossar mit 15
  Begriffen à einem Satz. Beides steht **nach** der Commit-Warnung: Ein Test
  besteht darauf, dass die teuerste Warnung des Kits im Kopfbereich bleibt — er
  hat den ersten Entwurf zu Recht abgelehnt. `TEAM.md` wird vom Menschen gelesen,
  nicht bei jedem Rollenaufruf geladen; der Zuwachs kostet kein Token-Budget.

- **Regel-Inventar — der Sicherheitsgurt vor dem Umbau der Regeldatei
  (`BL-56`, Vorbedingung aus A.10).** [`doku/regel-inventar.md`](doku/regel-inventar.md)
  klassifiziert **72 Aussagen** der ausgelieferten Regeldatei über alle 10
  Abschnitte als `NORM` (60), `HERLEITUNG` (11) oder `HISTORIE` (1) — mit
  wörtlichem Zitat. [`kit-regelinventar.py`](geteilt/kit-regelinventar.py) prüft als
  **Stufe 7 in `kit-test.sh`**, dass jedes `NORM`-Zitat wörtlich in
  `bootstrap/CLAUDE.md.vorlage` steht, dass kein Abschnitt unerfasst ist und
  dass das Inventar keine Abschnitte nennt, die es nicht mehr gibt.

  **Der Gurt verbietet keine Änderung — er macht sie sichtbar.** Wer eine Regel
  umformuliert oder streicht, bekommt rot und muss die Inventarzeile **benannt**
  nachziehen, statt sie stillschweigend verschwinden zu lassen. Gegenprobe über
  die volle Kette gefahren: entfernte Regel → `kit-test.sh` Exit 1 mit
  Namensnennung der verschwundenen Regel; ebenso neuer Abschnitt ohne
  Inventarzeile und Inventar-Leiche.

  Zwei Bauentscheide, die auch für Nachbauten gelten (in A.10 nachgetragen):
  Verglichen wird **normalisiert** (Blockquote-Marker, Betonungszeichen,
  Zeilenumbrüche raus) — sonst scheitert ein wörtlich richtiges Zitat an einem
  `**nie**` mitten im Satz. Und der Prüfer bewacht die **Vorlage**, nicht die
  Installation: Ein Feldprojekt darf seine `CLAUDE.md` umformulieren (so hält es
  `test_bl55` ausdrücklich fest), die Vorlage darf es nicht unbemerkt.

### Changed

- **Repo-Pflege nach dem Umbau — die zitierenden Stellen nachgezogen.** Genau
  die Gegenrichtung, die die eigene Pflichtzeile verlangt („welche Stellen
  zitieren, was sich geändert hat?"). `README.md`: Aufbau um
  `kit-regelinventar.py` und `doku/regel-inventar.md` ergänzt, `kit-test.sh` als
  **7**-stufig beschrieben, und die Regel „Regeln ändern heißt: Inventarzeile
  nachziehen" unter „Grenzen" aufgenommen. `doku/anhang-a.md` A.9: Der Satz „der
  operative Vertrag steht im Vorlagenblock" stimmte nach dem Schnitt nur noch
  halb — er ist jetzt **zweigeteilt** beschrieben (WANN im Vorlagenblock, WIE im
  Architekten-Briefing). `doku/regel-inventar.md`: `anhang-a` fehlte in der
  Träger-Liste, obwohl der Prüfer ihn längst kennt; dazu der Zuschnitt in einem
  Satz (Regeldatei = was Rollen befolgen, `TEAM.md` = was der Stakeholder
  tut, `anhang-a` = warum es so gebaut ist). `BL-56` trug noch die Zahlen seiner
  Frühfassung (72/60 statt 73/61; 5,7 KB und „14 KB", real 8,2 KB und knapp
  17 KB) und einen fehlenden Satztrenner — beides berichtigt.

  **Nicht geändert, weil geprüft und korrekt:** die „75 Dateien" im README. Eine
  Zählung der echten Installation ergibt 128 Dateien, davon sind 53
  `__pycache__`/`.pytest_cache`/Logs — **git-getrackt sind exakt 75**.

- **Dreischnitt, dritter Block: `## Loop-Mechanik & Auth` von 6,3 auf 2,8 KB
  (`BL-56`).** Der Befund dahinter: **Das meiste hieran macht die Shell, nicht
  die Rolle.** Auth-Auflösung, Retry-Deckel, Cap-Durchsetzung und
  Key-Verdrängung laufen in `team/lib.sh`, **bevor** eine Rolle startet — sie
  las seitenweise Verhalten mit, das sie nicht beeinflussen kann. Geblieben ist,
  wonach eine Rolle handelt: `.ralph-state`, „429 weicht den Guard nicht auf",
  Exit 42 unverändert durchreichen, Guard auf **jedem** Pfad, Smoke-Test im
  Vordergrund. Zwei Regeln wechselten den Träger zum **Menschen**: die
  `.bashrc`-Key-Falle (bindet den Stakeholder an seiner Maschine, keine Rolle
  kann sie befolgen) steht jetzt in `TEAM.md` samt ~13,8-USD-Feldbeleg; „Die
  Arbeit ist meistens fertig" stand dort längst wortgleich.

- **Dreischnitt, zweiter Block: `## Kaskaden-Planungsregeln` von 8,2 auf 5,3 KB
  (`BL-56`).** Das ausführliche Verfahren (Plankopf, Scharfschalt-Sequenz
  Schritt für Schritt) steht im Briefing des Architekten; in der Regeldatei
  bleibt je Regel der normative Kern plus alles, was **andere** Rollen
  begrenzt. **Testgepinnt und deshalb unangetastet:** die Gegenprobe-Regel samt
  Feld-Beleg (`test_bl49` verlangt „zwei fremde Werte"/„sieben"), die
  Pflichtzeile „nebenbei eingelöst — wer zitiert sie?" und die Schreibweise
  `Kit-BL-<N>` (`test_bl50`).

  **Ein Test hat einen echten Fehler abgefangen.** Die kopierfertige Gliederung
  des Abschluss-Docs war mit weggefallen — `test_bl50` verlangt sie
  ausdrücklich, weil die Pflichtzeile **im** Block stehen muss und nicht
  daneben: Die Gliederung ist das, was ein kalt startendes Architekt-Ich
  kopiert, und beim Kopieren fiele die Frage sonst weg. Genau die Bauart aus
  `BL-44`. Der Block wurde **wörtlich aus dem Altstand** zurückgeholt, nicht neu
  getippt.

- **Dreischnitt, erster Block: `## Kostenkontrolle` von 8,6 auf 3,2 KB
  (`BL-56`).** Das **WANN** gilt für alle und bleibt in der Regeldatei
  (Zwei-Schwellen-Modell, was ein überschrittener Cap für die eigene Arbeit
  bedeutet, Token-Sparregeln, und die Pflicht, den Kostenabschluss **nach** dem
  Lauf im Architekten-Closeout zu machen, **nie** in einer Loop-Stufe). Das
  **WIE** — Verben, Ledger-Zeilen, Domänen, Abo-Messung, Prüfung gegen eine
  zweite Quelle — steht jetzt im Briefing des Architekten; keine andere Rolle
  ruft diese Befehle je auf. Drei Herleitungen wanderten nach Anhang A.9
  (`~16 USD`-Auslöser, warum `--ledger-pruefen` kein hartes Gate ist, warum
  **eine** Domäne der Normalfall ist).

  Der Umbau war **kein Umzug, sondern ein Dedup**: `rolle-architekt.md` trug
  die Substanz bereits (Closeout mit Pflichtfrage, `--addieren`/`--ersetzen`,
  `--ledger-pruefen`, Abo-Messung). Ergänzt wurden nur die drei Regeln, die
  wirklich fehlten. Der Regel-Inventar-Gurt meldete **genau drei** NORMen mit
  gewechseltem Träger und sonst nichts — der Beleg, dass Text gekürzt wurde und
  keine Geltung. Vorlage: **39.472 → 33.358 B (−15,5 %)**.

- **Die Regeldatei-Vorlage trägt keine Aktenlage mehr (Vorstufe zu `BL-56`).**
  Die mehrsprachigen Fassungen des T.E.A.M.-Akronyms stehen jetzt in
  `bootstrap/TEAM.md` — sie richten sich an den Menschen, nicht an die Rollen,
  und die Bedienanleitung ist ihr Ort. Wörtlich verschoben, per Diff gegen den
  alten Stand geprüft. Dazu vier Entscheid-Provenienzen entfernt („Entscheid
  2026-07-13", „die frühere Regel ist aufgehoben"), deren Aktenlage
  `doku/anhang-a.md` A.3 **bereits wörtlich trägt** — das war Doppelung, keine
  Streichung. Die Regeln selbst sind unverändert; kein Beleg, kein
  `✅ erprobt`-Marker und keine Geltung angetastet. **753 B, 1,9 %.**

  Der Anlass ist die Messung in `BL-56`: Jede Rolle startet über `claude -p`,
  Claude Code lädt dabei automatisch die installierte `CLAUDE.md` — ~11k Token
  je Aufruf, ~990k Token je Kaskade allein für Regeln. Mehr als diese 753 B war
  ohne Geltungs-Entscheid nicht zu holen: Die Dateigröße ist **testgeschützte
  Absicht** (`test_bl49`, `test_bl17` verlangen den Feld-Beleg ausdrücklich *in*
  der Regeldatei, `test_bl50` beide Träger). Der eigentliche Hebel — 14 KB, die
  nur den Architekten binden und trotzdem in jeden Loop-Rollen-Aufruf geladen
  werden — steht als benannter Entscheid in `BL-56`.

## [2.6.0] — 2026-08-12

**Das Kit zieht in gewachsene Codebasen ein (`BL-51`, `BL-52`).**

Beide Befunde stammen aus der Analyse einer fremden Bestandscodebasis
(`Feld C`, 2026-08-11, nur gelesen). Der rote Faden: **Zwei
tragende Defaults sind Annahmen über ein leeres Repo — und sie scheitern
lautlos.** Ein belegter Plan-Ordner macht die Read-Only-Rollen zu
Schreibberechtigten, ohne dass der Guard je anschlägt; ein Prüfumfang aus
genau einem Ordner lässt den Einstiegspunkt ungeprüft, und der Sweep meldet
trotzdem „sauber".

### Added

- **`TEAM_WEITERER_CODE` — der Prüfumfang endet nicht mehr am
  Produktivcode-Ordner (`BL-52`).** Leerliste aus Dateien **und** Ordnern
  (`"main.py bin/"`), die mitgeprüft werden, ohne unter `TEAM_PRODUKTIVCODE` zu
  liegen. Sie erscheint in der Scope-Zeile des Sweeps
  ([`team/redteam.sh`](bash/redteam.sh)), in der **eisernen Regel** von Red Team
  und Axel — mitgeprüft heißt **genauso tabu**, nicht „freigegeben" — und in
  Franks Fix-Auftrag ([`entry/frank.sh`](bash/entry/frank.sh)), damit er den Fund
  dort reparieren darf, wo er liegt. Das Aufnahme-Interview fragt danach
  (neunter Wert); im neuen Projekt bleibt der Wert leer und **kein Wortlaut
  ändert sich** — dafür gibt es eine eigene Gegenprobe.
  **Nicht** umgesetzt wurde die Backlog-Skizze, `TEAM_PRODUKTIVCODE` selbst zur
  Liste zu machen: Der Wert trägt die Invariante „endet auf genau einen
  Schrägstrich" ([`entry/team.config.sh`](bash/entry/team.config.sh)), an der
  `**`-Muster, Guard-Meldungen und ein Test-Regex hängen — und eine Liste, die
  auch einzelne Dateien enthalten darf, kann sie nicht halten.
- **Der Installer erkennt eine belegte Schreibzone (`BL-51`).** Nach dem
  Interview prüft er Plan- **und** Test-Ordner auf Inhalt, nennt die gefundenen
  Dateien und die Folge in einem Satz („Harry, Marv und Axel dürfen in diesem
  Ordner schreiben und löschen — der Guard schlägt dort NICHT an"), und bietet
  interaktiv einen anderen Ordner an. **Gewarnt, nicht verboten:** Ein bewusst
  geteilter Ordner kann legitim sein.
- **`TEAM_TEST_ORDNER_BESTAND` / `TEAM_PLAN_ORDNER_BESTAND`.** Wer den Ordner
  behält, bekommt den Bestand in `team.config.sh` vermerkt — und aus dieser
  Quelle nennen die Rollen-Prompts ihn als **fremdes Eigentum**: neue Dateien
  anlegen ja, Bestehendes ändern oder löschen nein, „auch nicht, was in dieser
  Aufzählung fehlt". Der letzte Halbsatz ist tragend: Die Liste ist bei zwölf
  Einträgen gekürzt und veraltet, sobald jemand eine Datei hinzulegt.
  **Das ist eine Prompt-Auflage, keine Mechanik** — der Guard kann sie nicht
  erzwingen, weil die Pfade auf seiner Whitelist stehen. Die Config sagt das an
  Ort und Stelle und nennt die harte Variante: ein eigener, leerer Plan-Ordner.
- **`kit-test.sh` fährt einen sechsten Schritt: den Einzug in eine gewachsene
  Codebasis.** Zweites Wegwerf-Repo mit belegtem `plans/`, gewachsener
  `tests/`-Suite und `main.py` in der Wurzel — die Lage aus `Feld C`. Zwölf
  Zusicherungen, darunter beide **Gegenproben** im leeren Repo: Dort schweigen
  Installer und Update. Eine Warnung, die immer erscheint, erzieht zum
  Wegsehen (`BL-14`).

### Changed

- **`install.sh --update` schaut auf das, was es nicht anfassen darf.** Es
  fasst `team.config.sh` weiterhin nicht an, meldet aber (a) den vermerkten
  Bestand in der Schreibzone und (b) — nur wenn `TEAM_WEITERER_CODE` fehlt und
  in der Wurzel wirklich Code liegt — die ungeprüften Dateien samt der Zeile,
  die man einträgt. Gemeldet wird **ausschließlich**, was in der Config steht
  oder wirklich existiert: Nach dem Einzug ist der Plan-Ordner die
  Arbeitsfläche des Teams, dort ist „fremd" nicht mehr unterscheidbar.
- **Doku-Träger nachgezogen:** [`bootstrap/CLAUDE.md.vorlage`](bootstrap/CLAUDE.md.vorlage)
  (Red-Team-Kapitel: Prüfumfang **und** Schreibzone sind im Bestand keine
  Selbstverständlichkeit), [`bootstrap/TEAM.md`](bootstrap/TEAM.md) (eigener
  Abschnitt „Zog das Team in eine gewachsene Codebasis ein?") und die
  [README](README.md).

### Tests

- **Zwei neue Testdateien, 280 statt 267 Testfälle.**
  `test_bl52_pruefumfang.py` und `test_bl51_bestandsordner.py` prüfen am
  **echten Prompt**: `harry.sh` läuft mit gestubbter CLI, die den Prompt
  wegschreibt. Ein Test gegen den Skript-Quelltext hätte die Kopplung
  „Wert gesetzt ⇒ steht im Auftrag" nicht gezeigt.
- **Die Fixtures setzen die Bestandswerte selbst zurück.** Die Config benutzt
  `${VAR:-default}` — eine **leere** Umgebungsvariable fällt auf den
  Projektwert zurück. Ohne das wäre die Gegenprobe „ohne Bestand kein Block"
  in genau den Projekten rot geworden, für die das Feature gebaut ist.
- **Gegenprobe gefahren:** ohne den Fix 11 der 13 neuen Fälle rot; die zwei
  Gegenproben (leerer Wert ⇒ unveränderter Wortlaut) bleiben erwartungsgemäß
  in beiden Richtungen grün.

## [2.5.0] — 2026-08-11

**Sechs Feldbefunde aus `Feld A` (K29–K33), abgearbeitet.**

Der rote Faden: **Ein Vorgang, der Geld gekostet hat, muss eine Spur
hinterlassen, die man von „nichts passiert" unterscheiden kann.** Fünf der
sechs Einträge sind Varianten davon — ein Erfolgslog ohne Auftrag, ein
Kostenlog ohne Inhalt, ein Sweep ohne Fund, eine Warnung ohne zutreffende
Ursache, ein abgetragener Backlog-Punkt ohne Nachzug in den Zitaten.

### Added

- **Vierte Fehlerklasse wird erkannt und benannt: „Stufe fertig, Quittung
  fehlt" (`BL-41`, zweite Hälfte).** Neben Erfolg, echtem Fehler und
  Session-Limit gibt es einen vierten Ausgang: Die Rolle startet einen
  Hintergrund-Task/Monitor/Wakeup und wartet auf eine Benachrichtigung, die es
  headless nicht gibt. Das Log trägt dann `subtype: success`, `is_error:
  false` — **es sieht aus wie ein Erfolg** —, nur das Promise fehlt. Vier
  Vorfälle im Feld, **19,47 USD**, jedes Mal für Arbeit, die fertig und grün
  war. Die bisherige Meldung („KEIN Promise — Log prüfen") schickte den
  Menschen in ein Log, das Erfolg meldet, und von dort in den **Plan** statt in
  den Fehlermodus; dreimal folgte darauf ein Neubau, der die bezahlte Arbeit
  wegwarf.
  **Neu:** `team_result_meldet_erfolg` + `team_quittung_fehlt_melden` in
  [`team/lib.sh`](bash/lib.sh); [`ralph.sh`](bash/entry/ralph.sh) endet in diesem
  Fall mit dem eigenen **Exit 43** und druckt den Prüfweg (committet? Suite
  grün? dann von Hand quittieren), [`vollautomatik.sh`](bash/entry/vollautomatik.sh)
  und [`halbautomatik.sh`](bash/entry/halbautomatik.sh) reichen ihn als eigenen
  Ausgang durch — nicht als „Fehler". **Geprüft wird die Struktur, nicht der
  Wortlaut:** Die drei Feldvorfälle formulierten es dreimal anders („background
  pytest run and monitor", „fallback check / wakeup", „set up a monitor to catch
  its completion"), und die vierte Variante schreibt jemand morgen. Die
  Vordergrund-Auflage in `SMOKE_ZEILE` (2.4.x) bleibt als **Prävention** — sie
  hat in K33 nicht gehalten, obwohl sie wortgleich installiert war: Ein Satz aus
  dem ersten Turn konkurriert nach 65 Turns mit dem gesamten seither gewachsenen
  Kontext. Prävention per Prompt skaliert **gegenläufig zur Stufenlänge**.
- **Verworfene Versuche bekommen einen Ersatzzettel (`BL-46`).** Scheitert ein
  Aufruf so, dass das Log unlesbar bleibt (im Feld: **0 Byte nach 47 Minuten**),
  schreibt `team_claude` an seine Stelle einen Zettel mit dem, was belegbar ist:
  `total_cost_usd: null`, `team_versuch: "verworfen"`, gemessene Dauer.
  **Nicht geschätzt — sichtbar gemacht.**

### Fixed

- **`kosten.py summe` zählte ein unlesbares Log still als 0.0000 (`BL-46`).**
  Das ist der Pfad, den Live-Kontostand, `--budget` und die Pro-Lauf-/
  Pro-Stufe-Deckel benutzen: Der Abo-Gegenwert von 47 Minuten fiel aus **jedem**
  Kostenabschluss, der Deckel bekam auf diese Hälfte keinen Griff, und die Stufe
  erschien als die **billigste** der Kaskade, obwohl sie als teuerste angesetzt
  war. **Neu:** Die Zahl auf stdout bleibt unverändert (Aufrufer parsen sie), der
  Hinweis geht nach stderr — „N verworfener Versuch(e), zusammen 47 min, Kosten
  UNBEKANNT".
- **`ledger-pruefen` schlug wegen desselben Logs dauerhaft falschen Alarm
  (`BL-46`).** P2 meldete die Kaskade als verdächtig, nannte zwei Ursachen, von
  denen keine zutraf, und empfahl als Abhilfe `--ersetzen` — eine Handlung, die
  nach `BL-5` den Altwert vernichtet. Der Wächter empfahl also, Geld zu
  verlieren, und es gab **keinen dokumentierten Weg**, den Rest loszuwerden.
  **Neu:** Unarchivierte Logs **ohne Kostenbeleg** (Ersatzzettel oder kaputt)
  sind ein Hinweis statt einer Warnung und nennen den Weg heraus; der
  `BL-5`-Fall (echtes unarchiviertes Log) bleibt unverändert eine Warnung.
  `--rollen-abschluss` archiviert Ersatzzettel **mit** (sie können nicht doppelt
  zählen) und sagt beim Buchen, dass der Betrag nachweislich unvollständig ist;
  eine wirklich unlesbare Datei bleibt liegen — mit genanntem Ausweg.
- **Ein Sweep ohne Fund war von einem abgebrochenen Sweep nicht zu
  unterscheiden (`BL-47`).** Im Feld: Marv, 9 Minuten, **3,1418 USD**, eine
  einzige committete Datei (ein Sondenskript), null Beutebuch-Zeilen — und
  trotzdem Commit-Botschaft „neue Funde/Reproducer" plus Protokollzeile „Funde
  committet. Übergabe an Frank." Inhaltlich war das Nichtfinden richtig; der
  Fund ist die **Ununterscheidbarkeit**: Eine read-only-Rolle hat weder
  Statuswechsel noch Produktivdiff, an dem sie sonst auffiele. **Neu:**
  [`redteam.sh`](bash/redteam.sh) zählt die **wirklichen** neuen Funde
  (`next-id` vorher gegen nachher — die Zahl lag längst vor) und schreibt sie in
  Commit-Botschaft **und** Protokoll: „1 neuer Fund" / „keine neuen Funde",
  „Geprüft, KEINE neuen Funde … Keine Übergabe an Frank." Dazu im Sweep-Auftrag
  die fehlende Pflicht: Ein Wegwerf-Skript wird **gelöscht** oder als
  `HM-<Nr>`-Reproducer **benannt** — was in `tests/` bleibt, braucht einen Namen
  und einen Fund.
- **Die Abo-Key-Startwarnung zeigte nach einem API-Fallback auf die falsche
  Ursache (`BL-48`).** Sie empfahl, den Key „aus `.bashrc`" zu nehmen — dort lag
  keiner. Gesetzt hatte ihn der API-Fallback der **vorigen Stufe** im selben
  Prozessbaum. Weil die Warnung nur **einmal pro Prozessbaum** feuert,
  verbrauchte der Fehlalarm zusätzlich genau das Fenster, das dem echten Fall
  zusteht (dort real ~13,8 USD Leerlauf über API). **Neu:**
  `team_resolve_auth_mode` markiert einen **selbst geladenen** Key
  (`TEAM_KEY_AUS_FALLBACK`); die Meldung sagt dann, was wirklich passiert ist,
  und **verbraucht das Warnfenster nicht**.

### Changed

- **Zentrale Werte werden gegengeprobt, nicht gegrept (`BL-49`).** Neue Regel in
  den bauenden Briefings (Ralph, Frank) und in der Aushärtungs-Checkliste: Wer
  eine Konstante/einen Default/einen Schwellwert ändert, fährt sie probeweise
  gegen **zwei fremde Werte** (höher/niedriger), lässt die Suite laufen und
  setzt den Wert **nachweislich zurück**. Grund: Eine *arithmetische* Kopplung
  ist per Textsuche unauffindbar — im Feld fand `grep` nach Name und altem Wert
  **fünf** Stellen, das Verstellen **sieben**; die zwei zusätzlichen wären beim
  nächsten Tweak an unerklärlicher Stelle rot geworden.
- **Der Closeout pflegt jetzt auch die Gegenrichtung (`BL-50`, Stufe 1).**
  Erledigte Backlog-Einträge abzutragen funktionierte; **nichts** pflegte die
  Stellen, die den Backlog **zitieren** — Skizzen und Kandidatenlisten
  begründen ihre offenen Fragen mit Backlog-Nummern und veralten still. Der
  Fehler schlägt beim **Vorlegen der Kandidaten** zu, also nachdem eine Option
  formuliert wurde, die es nicht mehr gibt (im Feld: drei Kaskaden lang eine
  Prämisse, die der zitierte Eintrag selbst widerlegte). **Neu:** Pflichtzeile in
  Abschnitt 4 der Abschluss-Gliederung *(„Welche offenen Punkte hat dieser Lauf
  **nebenbei** eingelöst, und wer zitiert sie?")* — in der Gliederung selbst, nicht
  nur in der Prosa daneben —, dazu die Schreibweise `Kit-BL-<N>` für fremde
  Backlog-Nummern. **Offen bleibt Stufe 2**, der maschinelle Lint: Roh gemessen
  lag seine Trefferquote bei ~40 % (sechs von zehn Markierungen waren legitime
  Rückblicke); roh ausgeliefert wäre er die Falle aus `BL-14` — eine Warnung, die
  bei jedem Aufruf erscheint und zum Wegsehen erzieht.
- **Sechs neue Testdateien, 267 statt 232 Testfälle.** Jeder Eintrag mit
  Gegenprobe: Mit zurückgerollten Quellen fallen **25** der neuen Zusicherungen,
  keine bestehende. `BL-41`, `BL-47` und der Abschlusspfad von `BL-46` werden
  über die **wirkliche Bedienoberfläche** geprüft (`ralph.sh`/`harry.sh` gegen
  ein Wegwerf-Repo mit gestubbter CLI), nicht nur auf Bibliotheksebene.

## [2.4.4] — 2026-08-02

**Zwei Kennzahlen, die im Closeout das Falsche behaupteten.**

Beide aus dem Feld (`Feld A`, Architekt-Closeout K3),
beide gefunden beim Nachrechnen des Endstands — nicht von einem Werkzeug.
Kein Rechenfehler: Das Ledger war jedes Mal korrekt, falsch war, was die
Anzeige über die Zahlen **sagte**.

### Fixed

- **`--budget` behauptete „nicht im Gesamt enthalten" — auch dann, wenn die
  Architekten-Zeile sehr wohl enthalten war (`BL-18`).**
  [`entry/team-status.sh`](bash/entry/team-status.sh) druckte den Zusatz
  **unbedingt**, obwohl `team_architekt_stand` zwei Modi hat: Im Modus
  `geschätzt` stammt der Wert aus der A2-Churn-Schätzung und steht in **keiner**
  Ledger-Zeile — der Zusatz stimmt. Im Modus `echt` stammt er aus einer
  **Ledger-Zeile** der laufenden Kaskade, und die summiert
  `team_kontostand_gesamt` mit — der Zusatz ist dann falsch. Der Modus schaltet
  ausgerechnet **beim Kaskaden-Abschluss** um, also genau in dem Moment, in dem
  die Zahl abgelesen und weitergegeben wird. Im Feld: Anzeige „Architekt (echt,
  nicht im Gesamt enthalten): 9.7000" bei „Gesamt: 71.5706" — der beim Wort
  genommene Kontostand wäre **81,27 statt 71,57 USD** gewesen, 13 % zu viel.
  **Neu:** Der Zusatz hängt am Modus (`echt` ⇒ „im Gesamt enthalten"), und die
  Beschriftung nennt den Bezugsrahmen: `Architekt K3 (echt, im Gesamt
  enthalten)`. Denn der Wert gilt für **eine** Kaskade, während jede andere
  Zeile des Blocks lebenslang kumuliert — ohne Rahmen las man 9,70 als
  Lebenssumme des Architekten (real: 37,30). Die Nummer liefert die neue
  `team_architekt_kaskade`; `team_architekt_stand` behält seinen
  Zwei-Felder-Vertrag, an dem `team-status.sh` und drei Testdateien hängen.
- **Dieselbe Einladung zum Doppeladdieren stand im zweiten Block (`BL-18`,
  Nachzug).** Die Momentaufnahme (`./team-status.sh` ohne Argument) zeigte die
  reine A2-Schätzung — „Architekt (geschätzt, A2)" — direkt über
  „Gesamt-Kontostand (inkl. Ledger)". Nach dem Buchen stand dort also eine
  **Schätzung** neben einer Summe, welche die **echte** Zeile bereits enthält,
  und die Beschriftung war modusblind. **Neu:** Beide Ansichten bauen ihre
  Beschriftung aus **einer** Quelle (`status_architekt_zeile`); zwei Anzeigen
  derselben Kennzahl können nicht mehr auseinanderlaufen. Ein eigener Testfall
  hält genau das fest.
- **`--rollen-abschluss` schrieb eine Notiz wortgleich in zwei Zeilen mit
  verschiedener Bedeutung (`BL-19`).** Seit `BL-4` ruft die eine
  Bedienhandlung zwei Verben mit demselben `--notiz` auf: `rollen-abschluss`
  bucht `.team-logs`, `ralph-abschluss` bucht `.ralph-logs`. Ein Text kann aber
  höchstens eine der beiden Zeilen beschreiben — im Feld trug Ralphs Zeile über
  **vier Baustufen** die Notiz „Harry/Marv-Sweeps + Frank HM-6". Das Ledger ist
  die maschinelle Wahrheit für ein kalt startendes Architekt-Ich, und dieses
  Feld ist die **einzige** Prosa-Spur je Zeile. Ein Rückfall obendrein: Genau
  diese Beschwerde stand schon in Feld-`BL-5`, der `BL-4`-Fix hat sie
  strukturell wieder eingebaut.
  **Neu:** [`kosten.py`](geteilt/tools/kosten.py) setzt den Vorspann selbst, aus
  der Zielrolle — `Rollen: …` / `Bau: …`, für projekteigene Rollen deren Name.
  Kein zweiter Bedienparameter: Die Bedienung bleibt einhändig, und ein
  optionales `--notiz-ralph` wäre dieselbe Falle wie das „optional" in `BL-15`
  gewesen — was man setzen *kann*, setzt im Closeout niemand.

### Changed

- Die `Gesamt`-Zeile in `--budget` heißt zur Abgrenzung von der
  kaskadenscharfen Architekt-Zeile jetzt „(Basis + laufend), lebenslang".
- Leseregeln zu beiden Kennzahlen in [`bootstrap/TEAM.md`](bootstrap/TEAM.md)
  und im Architekten-Briefing; Bau-Details als Lehren in
  [`doku/anhang-a.md`](doku/anhang-a.md) A.9. Dabei fiel dort eine seit `BL-5`
  veraltete Aussage auf („ein zweiter Aufruf **ersetzt** die Zeile" — er bricht
  seither ab) und wurde mitkorrigiert.
- Zwei neue Regressionstests (`test_bl18_…`, `test_bl19_…`), beide mit
  gefahrener Gegenprobe. Die Installation fährt jetzt **228** Tests.

## [2.4.3] — 2026-08-02

**Der Guard urteilte ohne Ausgangszustand — und die einzige Verifikation, die
zwischen Doku und Testaufruf schaut, gab es nicht.**

Zwei Entscheide des Stakeholders, beide gebaut. `BL-16` war der letzte
offene Feld-K2-Befund; `BL-17` kam aus demselben Feld nach.

### Fixed

- **Der Read-Only-Guard schrieb jede schmutzige Datei der laufenden Rolle zu
  (`BL-16`, Ebene 1).** [`team_guard_verify`](bash/lib.sh) bildete die
  Verletzerliste aus `git diff --name-only` **plus** `git status --porcelain`
  und hatte **keinen Ausgangszustand**: Sie wusste nicht, was beim Rollenstart
  bereits schmutzig war. Jeder fremde Schreiber — eine parallele Sitzung, eine
  Handänderung, ein abgebrochenes Werkzeug — wurde der Rolle angelastet **und**
  hart zurückgesetzt. Der eigene Kommentar der Funktion („schützt parallele/
  legitime uncommittete Arbeit") galt nur gegenüber dem blanko `reset --hard`,
  das sie ablöste; das chirurgische `git checkout -- <pfad>` zerstört fremde
  Arbeit genauso, nur gezielter.
  **Neu:** `team_guard_begin` hält `TEAM_GUARD_VORHER`, einen Schnappschuss mit
  **Blob-Hashes**. Der Hash ist der Punkt: Ein reiner Pfadabgleich wäre ein
  Freibrief für jede Rolle, die eine ohnehin schmutzige Datei zusätzlich
  verändert. Unverändert ⇒ fremd, kein Rollback, keine Zuschreibung.
  Verändert ⇒ ihre Sache. Bei nicht sauberem Baum warnt `team_guard_begin`
  laut und nennt die Pfade — **warnen statt abbrechen**, weil uncommittete
  Arbeit der Normalfall ist und ein harter Abbruch legitime Läufe erschlüge.
- **Eine Guard-Verletzung kassiert den Übergriff, nicht die Arbeit (`BL-16`,
  Ebene 2).** Bisher übersetzten [`entry/axel.sh`](bash/entry/axel.sh) und
  [`team/redteam.sh`](bash/redteam.sh) jeden Übergriff sofort in `RC=1`. Damit
  zählte im Feld eine **fertige, korrekte** Ermittlung als „Aufruf
  fehlgeschlagen" → Stagnationszähler → Lauf gestoppt.
  **Neu:** `team_guard_urteil <rolle> <übergriff> <ergebnis>`. Liegt das
  Ergebnis der Rolle vor — bei Axel Akte **und** Statuswechsel, bei Harry/Marv
  die Sweep-Quittung —, zählt die Runde. Der Grenzübertritt ist zu diesem
  Zeitpunkt bereits chirurgisch zurückgerollt und laut gemeldet; ein
  zusätzlicher Fehlschlag bestraft nur noch das Falsche. Fehlt das Ergebnis,
  bleibt es beim Fehlschlag.
- **Die Guard-Meldung trennt die beiden Fälle jetzt sprachlich.** „**DIESE
  ROLLE** hat die folgenden Pfade geändert" vs. „**NICHT angelastet** (beim
  Rollenstart bereits geändert, seither unverändert)". Im Feld wurde der
  Übergriff zunächst der falschen Rolle zugeschrieben, weil die Pfadliste im
  Log neben ihrem Namen stand — belegt war das nirgends.

### Added

- **Die Verifikationskette darf sich den Erfolg nicht selbst einrichten
  (`BL-17`).** Regel in [`bootstrap/CLAUDE.md.vorlage`](bootstrap/CLAUDE.md.vorlage)
  und [`bootstrap/TEAM.md`](bootstrap/TEAM.md): Jeder Befehl, den die Doku
  einem Menschen nennt, muss in der Verifikation **buchstabengetreu**
  vorkommen — gleiche Argumente, gleiche Umgebung, kein zusätzliches
  `PYTHONPATH`, kein stilles `cd`. Dazu ein **fester Sweep-Schwerpunkt** „Doku
  gegen Verifikation diffen" in den Briefings von Harry und Marv.
  **Warum beides:** Im Feld war der dokumentierte Startbefehl kaputt, während
  der Smoke-Test grün meldete. Fünf Red-Team-Funde derselben Kaskade hatten
  exakt diese Bauart, und **keiner** der Sweeps hat diesen gefunden — die
  Lücke klafft zwischen Doku und Testaufruf, nicht im Code, und ist beim
  Codelesen unsichtbar. Gefunden hat sie der Mensch beim ersten eigenen Start.
  Ein maschineller Diff wurde **verworfen** (stackagnostisch schwer, hohe
  Falschmelderate zu erwarten) — er kommt, wenn ein zweiter Fall dieser Bauart
  auftritt.
- **`test_bl16_guard_zuschreibung.py`** (13 Fälle, gegen ein Wegwerf-Repo und
  mit `set -euo pipefail` wie im Ernstfall) und
  **`test_bl17_doku_gegen_verifikation.py`**. Beide Gegenrichtungen von
  `BL-16` eigens abgesichert: Eine vorab schmutzige Datei, die die Rolle
  **doch** anfasst, bleibt eine Verletzung, und bei sauberem Start urteilt der
  Guard unverändert scharf. Gegenprobe gefahren — mit ausgeschalteter
  Zuschreibung fallen genau zwei Zusicherungen. **214 Testfälle** in 35
  Dateien.
- **Zuschreibungs-Lektion in [`doku/anhang-a.md`](doku/anhang-a.md) A.4**, neben
  der Rollback- und der Staging-Lektion. Die drei zusammen sind die Geschichte
  dieses Guards.

### Bemerkt

- **`BL-17` fand seinen eigenen Fund.** Der Regressionstest schlug beim ersten
  Lauf an: Die Regelphrase stand in der Vorlage über einen Zeilenumbruch
  zerrissen und war damit als zusammenhängende Aussage nicht auffindbar. Genau
  die Sorte Formfehler, die eine Regel unwirksam macht, ohne dass jemand sie
  bemerkt — dasselbe Muster wie die fehlenden Backticks in `BL-15`.

## [2.4.2] — 2026-08-02

**Die ausgelieferte Beutebuch-Vorlage lehrte genau die Falle, die `BL-11` im
Regex behoben hatte.**

`BL-11` (Release 2.3.x) hat `DATEI_RE` beigebracht, per Pytest-Node-ID
referenzierte Dateien zu lesen. Das war die **halbe** Reparatur: Der Extraktor
*konnte* den Pfad seither lesen — die Vorlage erzeugte nur nie einen. Sie nannte
ihn **ohne Backticks** und als **„optional"**, an fünf Stellen in vier Dateien,
in **jeder** frischen Installation. Aus dem Feld zurückgespielt (dort `BL-7`,
`Feld A`), wo derselbe Defekt an einem einzigen Fund
12,00 USD verbrannt hat: 9 Frank-Versuche, 3 Axel-Akten, keine Zeile Code
überlebt — bei grünem Smoke-Test und gültigem Promise, also ohne jedes
Fehlersignal.

### Fixed

- **Die `Reproducer-Test`-Zeile ist Pflichtfeld, der Pfad steht in Backticks
  (`BL-15`).** Zwei voneinander unabhängige Defekte, von denen **keiner allein
  wirkt**: (1) „optional" ⇒ Harry und Marv lassen das Feld leer, Franks neue,
  regelkonform nach der Fund-Nummer benannte Testdatei ist im Fund-Block nie
  referenziert, und `team_diff_beruehrt_fund` rollt jeden regelkonformen Fix
  zurück. (2) Ohne Backticks ⇒ selbst ein *ausgefülltes* Feld bleibt unsichtbar,
  weil `DATEI_RE` ausschließlich Backtick-Pfade liest. Die Prompt-Pflicht allein
  hätte also **nichts** bewirkt.
  **Neu:** Die Zeile wird **immer** gesetzt — auch wenn die Datei noch nicht
  existiert. Sie ist keine Quittung über getane Arbeit, sondern eine
  **Reservierung** des Dateinamens für Frank. Geändert in
  [`bootstrap/beutebuch.md`](bootstrap/beutebuch.md) (Vorlage + Begründungs­block),
  [`bootstrap/CLAUDE.md.vorlage`](bootstrap/CLAUDE.md.vorlage) (Beutezug-Dreisatz
  Schritt 2 + Fund-Format), [`team/prompts/rolle-harry.md`](geteilt/prompts/rolle-harry.md),
  [`team/prompts/rolle-marv.md`](geteilt/prompts/rolle-marv.md).
- **Der Guard bleibt unangetastet scharf.** Gewählt wurde die Prompt-Pflicht,
  nicht die Guard-Lockerung (Stakeholder-Entscheid im Feld, 2026-08-02).
  Begründung aus dem Feld: Beim Folgefund setzte Frank die Zeile **von sich
  aus** — dem Muster des vorigen Fundblocks folgend — und kam in **einem**
  Versuch durch. Das Muster trägt, sobald es sichtbar ist; es braucht nur eine
  verbindliche Regel statt Nachahmung.
- **Sechste Stelle, im Feld nicht sichtbar:** `CLAUDE.md.vorlage` schrieb den
  Pfad als `{{TEST_ORDNER}}/…`. Der Platzhalter trägt seinen Schrägstrich
  bereits, das expandierte also zu `tests//…`. Im Feld stand dort die schon
  substituierte Fassung, weshalb der Fund von dort nur fünf Stellen nennen
  konnte.

### Added

- **`test_bl15_reproducer_zeile_ankertauglich.py`** — der Regressionstest, den
  der Feldbefund ausdrücklich empfohlen hat und der diesen Fund verhindert
  hätte: Er nimmt die **wirklich ausgelieferte** Zeile aus allen vier Quellen,
  füllt sie so aus, wie die Vorlage es ansagt, und lässt `DATEI_RE` darauf los.
  Er läuft in beiden Ablagen — im Kit gegen `bootstrap/`, im installierten
  Projekt gegen die substituierten Zieldateien — und prüft zusätzlich, dass die
  Zeile überhaupt noch existiert und nicht wieder als „optional" markiert ist.
  Gegenprobe gefahren: Mit der alten Zeile schlagen genau zwei Zusicherungen
  fehl. **197 Testfälle** in 33 Dateien.

### Bemerkt

- **`install.sh` kompiliert die Tests, die es ausliefert.** Der Installer fährt
  zum Abschluss `pytest` gegen die frische Installation und legt dabei
  `.pyc`-Dateien an. `kit-test.sh` Stufe 3 durchsucht danach **alles** im
  Zielbaum nach übrig gebliebenen Installer-Platzhaltern — auch den Bytecode.
  Eine Testdatei, die einen Platzhalter als String-Literal führt, meldet sich
  damit selbst als Fund. Zusammensetzen hilft nicht: CPython faltet konstante
  Konkatenation beim Kompilieren. Der neue Test ersetzt Platzhalter deshalb
  über ein Muster, nicht über ein Literal.
- **`BL-17` neu im Backlog**, aus dem Feld nachgetragen (dort `BL-10`): *Die
  Verifikationskette darf sich den Erfolg nicht selbst einrichten.* Der
  dokumentierte Startbefehl war kaputt, während der Smoke-Test grün meldete —
  weil Smoke-Test und `pytest.ini` still ein `PYTHONPATH` dazusetzten, das es
  beim Anwender nie gibt. **Fünf** Red-Team-Funde derselben Kaskade hatten
  exakt diese Bauart, und **keiner** der Sweeps hat diesen gefunden: Harry und
  Marv lesen den Code, die Lücke klafft aber zwischen **Doku und Testaufruf**.
  Braucht einen Entscheid, in welcher Form die Regel greift.

## [2.4.1] — 2026-08-01

**Zwei Fehler in `ledger-pruefen`, gefunden beim ersten Einsatz auf einem
fremden, gewachsenen Ledger.**

Beim Rückspielen der Kit-Fixes in das Ursprungsprojekt —
den Ahnherrn des Kits, der das flache Vor-Kit-Layout trägt und deshalb **kein**
`install.sh --update` annimmt — lief `ledger-pruefen` erstmals gegen 67
gewachsene Ledger-Zeilen aus 22 Kaskaden. Es meldete drei Warnungen. **Keine
davon war echt**, und keine war je auflösbar. Ein Werkzeug, das bei jedem Lauf
rot ist, erzieht genau zu dem Wegsehen, gegen das seine zwei Schweregrade
gebaut wurden (Skizze D, Frage 2).

### Fixed

- **Eine Rohquelle kann mehrere Ledger-Rollen speisen (`BL-13`).** `P3` bildete
  Archivordner 1:1 auf **eine** Rolle ab (`roles ↔ .team-logs`). Das ist
  falsch, sobald ein Projekt eine weitere Rolle **separat** bucht — und genau
  dafür existiert `akteur-abschluss --rolle <X>`. Real schreiben
  [`team/redteam.sh`](bash/redteam.sh), [`entry/frank.sh`](bash/entry/frank.sh),
  [`entry/axel.sh`](bash/entry/axel.sh) und
  [`entry/vollautomatik.sh`](bash/entry/vollautomatik.sh) **alle** nach
  `.team-logs`, während der Ahnherr Franks Out-of-Loop-Arbeit als eigene
  `frank`-Zeile bucht. `P3` meldete dieses Geld als „archiviert, aber nie
  gebucht" — strukturell unauflösbar, denn nachbuchen kann man nichts, was
  bereits gebucht **ist**.
  **Neu:** Die Rollenmenge je Ordner wird aus dem Ledger **abgeleitet** statt
  festverdrahtet. `.ralph-logs` gehört Ralph allein, `.team-logs` jeder
  weiteren Rolle mit Rohlog. `architekt` bleibt ausdrücklich außen vor
  (`LEDGER_OHNE_ROHLOG`): Diese Zeile ist eine gemessene Schätzung aus dem
  Transkript, ihr entspricht keine Log-Datei — im Ahnherrn trägt sie 275 USD
  und hätte jede echte Untergebuchung maskiert. Der Befund **nennt die
  gezählten Rollen**, damit ein Mensch die Zahl nachrechnen kann; genau dieses
  Nachrechnen hat `BL-1`, `BL-4` und `BL-5` überhaupt erst gefunden.
- **Benannte Kaskaden sind Out-of-Loop-Buchungen (`BL-14`).** Die `P1`-Regel
  „`roles` ohne `ralph` ⇒ Warnung" stimmt für **nummerierte** Kaskaden: Wo
  gesweept wurde, wurde auch gebaut. Für benannte (`post-20`,
  `roles-post-k13`) gilt sie nicht — das sind Fixserien **nach** dem Lauf, in
  denen Ralph gar nicht gebaut hat. Die fehlende `ralph`-Zeile ist dort
  korrekt, die Warnung dauerhaft unauflösbar, und sie erschien bei **jedem**
  `--budget`. **Neu:** Warnung nur bei `kaskade.isdigit()`, sonst ein Hinweis,
  der den Grund nennt.

### Added

- **6 neue Testfälle** in `test_bl13_ledger_pruefen.py`, darunter beide
  Gegenrichtungen: Eine echte Untergebuchung muss trotz der erweiterten
  Rollenmenge weiterhin anschlagen (mit der echten `BL-4`-Zahl 2,1621 USD),
  und bei einer **nummerierten** Kaskade bleibt die fehlende `ralph`-Zeile
  eine Warnung. Dazu ein Schutzwächter, dass die `architekt`-Zeile keine
  Rohlogs deckt. **182 Testfälle** in 32 Dateien.

### Bemerkt

- **Der Rückkanal lief bisher nur in eine Richtung.** Feld → Kit war geregelt
  (Skizze C), Kit → **Ahnherr** nicht. `BL-11` lag deshalb zwei Kaskaden im
  Feld, bevor es ins Kit kam — und im Ursprungsprojekt lag derselbe Fehler bis
  heute. Dort sind die drei fehlenden Fixes jetzt einzeln nachgezogen
  (`BL-57`/`BL-58`/`BL-59` im dortigen Backlog); eine Migration auf das
  Kit-Layout wäre 531 Pfadverweise in 61 Dateien und wurde bewusst **nicht**
  gemacht (Stakeholder-Entscheid 2026-08-01).

## [2.4.0] — 2026-08-01

**Das Ledger prüft jetzt seine eigene Vollständigkeit** (Roadmap-Skizze D).

### Added
- **`./team-status.sh --ledger-pruefen` / `kosten.py ledger-pruefen`.** Drei
  Prüfungen: (1) trägt jede gelaufene Kaskade eine Zeile je Quelle —
  `ralph`/`roles`/`architekt`? (2) liegen unarchivierte Logs herum, obwohl die
  Kaskade schon gebucht ist? (3) **ergeben die archivierten Rohlogs mehr, als
  im Ledger steht?**
  Nur die dritte Frage zieht ihre Kennzahl aus einer **anderen** Quelle als das
  Geprüfte — und genau das fehlte bisher: `BL-1`, `BL-4` und `BL-5` sind alle
  drei **nicht** durch ein Werkzeug aufgefallen, sondern dadurch, dass ein
  Mensch den gedruckten Bericht neben das Ledger hielt. Dreimal dasselbe
  Muster: Ein Bericht, der seine Kennzahl aus derselben Quelle zieht wie der
  Fehler, bestätigt ihn, statt ihn zu zeigen.
  Exit `4` bei Warnbefunden (`1` bleibt dem Bedienfehler vorbehalten), zwei
  Schweregrade (`warnung` = sehr wahrscheinlich verlorenes Geld, `hinweis` =
  kann legitim sein). Bewusst **kein** hartes Gate im Closeout: Eine Kaskade
  mit legitim fehlender Zeile könnte sonst nicht abschließen, und ein Gate,
  das man regelmäßig umgeht, ist wirkungslos. Stattdessen laufen die Warnungen
  bei jedem `--budget` ungefragt mit.
- **16 neue Testfälle** (`test_bl13_ledger_pruefen.py`), darunter `BL-4` und
  `BL-5` mit ihren **echten Feldzahlen** (2,1621 USD nie gebucht bzw. 1,0969
  USD überschrieben) — beide schlagen an. Gegenprobe für alle drei Prüfungen
  einzeln gefahren. **176 Testfälle** in 32 Dateien.

### Entschieden
- **Der Rohlog-Vergleich läuft je Quelle, nicht je Kaskade.** Die Skizze wollte
  Zeile gegen *ihre* Rohlogs halten; das ist mit der heutigen Ablage nicht
  ehrlich beantwortbar, weil Log-Dateinamen keine Kaskadennummer tragen
  (`stufe-<n>-<ts>.json`, `harry-<ts>.json`) und das Archiv **ein** flacher
  Ordner je Quelle ist. Zuordnen ließe sich nur über mtime-Fenster — in der
  Kostenmechanik wird nicht geraten. Ein Archiv je Kaskade
  (`archiv/kaskade-<n>/`) wäre sauberer gewesen, hätte aber `lauf_kosten()` in
  `vollautomatik.sh` gebrochen, das `.ralph-logs/archiv` **nicht-rekursiv**
  globbt und den Pro-Lauf-Deckel auch gegen bereits weggeräumtes Geld misst
  (`BL-55`). Archivordner ↔ Ledger-Rolle entsprechen einander dagegen
  eindeutig — der Vergleich braucht damit **keine** Zuordnung und hätte `BL-4`
  wie `BL-5` trotzdem gefunden.

### Changed
- Closeout-Regel in `CLAUDE.md.vorlage`, `TEAM.md` und dem Architekten-Briefing
  nachgezogen: Der Abschluss wird **geprüft, nicht geglaubt**; ein stehender
  Warnbefund gehört samt Begründung ins Abschluss-Doc.

## [2.3.2] — 2026-08-01

**Der erste echte `--update`-Einsatz hat zwei Löcher aufgedeckt — beide im
Update selbst.**

### Fixed
- **`--update` löschte projekteigene Tests und nahm lokale Fixes still zurück
  (`BL-12`).** Ein pauschales `rm team/tests/test_*.py` sollte umbenannte
  Kit-Tests einer Altversion entfernen. Im Feld löschte es einen **vom Projekt
  geschriebenen** Infrastruktur-Test, und im selben Lauf wurde
  `team/tools/beutebuch.py` mit der älteren Kit-Fassung überschrieben — samt
  einem lokalen Fix, der real 12,00 USD gekostet hatte. Die Annahme
  „`team/tests/` gehört exklusiv dem Kit" ist falsch, sobald ein Projekt eine
  Lücke im Team selbst schließt.
  **Neu:** `--update` löscht **nichts** mehr. Tests, die das Kit nicht kennt,
  bleiben liegen und werden gemeldet; jede ersetzte Infrastruktur-Datei, die
  vorher von der Kit-Fassung abwich, wird mit `git diff`-Befehl ausgewiesen —
  mit dem ausdrücklichen Hinweis, einen darin steckenden eigenen Fix erst ins
  Kit zurückzuspielen und dann erneut zu updaten.

### Added
- **`BL-11` aus dem Feld zurückgeholt:** `DATEI_RE` in `beutebuch.py` erkennt
  jetzt Pytest-Node-IDs (`datei.py::test_x[param]`) und extrahiert den reinen
  Dateipfad. Vorher galt eine so referenzierte Datei still als „nicht
  referenziert", der Substanz-Anker verwarf jeden Fix, der nur sie berührte,
  und Frank lief in einen endlosen Rollback-Zyklus (real 12,00 USD an `HM-4`).
  Fix und Reproducer stammen aus dem Feldprojekt und lagen dort **zwei
  Kaskaden lang** — genau das Loch, das der Rückkanal schließen soll.
- Drei weitere Zusicherungen in `kit-test.sh` Stufe 5 (projekteigener Test
  überlebt, wird gemeldet, abweichende Infrastruktur wird gemeldet).
- **160 Testfälle** in 31 Dateien.

## [2.3.1] — 2026-08-01

**Sofortnachtrag zu 2.3.0, im Feld erzwungen.**

### Fixed
- **`install.sh --update` lief in einen aktiven Lauf hinein (`BL-10`).** Beim
  ersten Einsatz von `--update` auf ein Feldprojekt lief dort noch
  `vollautomatik.sh`. Das Update legte uncommittete Dateien in `team/` ab; der
  unmittelbar folgende Axel-Lauf (read-only, Whitelist nur `plans/`) wertete
  sie als **Guard-Verletzung**, rollte sie zurück und buchte seine Runde als
  Fehlschlag — obwohl er seine Ermittlungsakte geliefert hatte. Dritte
  Stagnation in Folge, **Lauf gestoppt**, Update spurlos weg.
  Der Guard hat dabei genau das getan, wofür er gebaut ist, und die
  Projektdaten blieben unversehrt. Gefehlt hat die Sperre im Installer:
  `--update` prüft jetzt per `flock -n`, ob `.team-loop.lock` **gehalten** wird
  (nicht bloß existiert), bricht dann mit Exit 2 ab, warnt zusätzlich vor einem
  schmutzigen Arbeitsbaum und macht das anschließende Committen zur
  ausdrücklichen Pflicht — sonst räumt der nächste Read-Only-Lauf das Update
  weg.

## [2.3.0] — 2026-08-01

**Die Kostenerfassung stimmt wieder, und das Kit prüft sich selbst.** Erntelauf
der ersten Feldkaskade: drei Fehler kamen aus dem Feld zurück (`BL-4`, `BL-5`,
`BL-9`), drei fielen beim Aufräumen auf (`BL-6`, `BL-7`, `BL-8`).

### Fixed
- **Ralphs Baukosten landeten in keiner Ledger-Zeile (`BL-4`).**
  `--rollen-abschluss` ledgerte per Definition nur `.team-logs`
  (Harry/Marv/Frank/Axel). Für `.ralph-logs` gab es zwar den Bash-Helfer
  `team_logs_archivieren()`, aber im **gesamten Kit keinen Aufrufer**. Der
  Gesamtstand stimmte nur, solange `.ralph-logs/` liegen blieb — und der Ordner
  steht per `gitignore.fragment` in `.gitignore`. Ein frischer Clone verlor
  damit die **gesamte Bau-Kostenhistorie**, also genau das, wogegen das Ledger
  gebaut wurde (im Feld: 2,1621 von 9,4204 USD).
  **Neu:** `kosten.py ralph-abschluss` — derselbe Mechanismus mit `.ralph-logs`
  als Quelle und `rolle=ralph` als Zielzeile. `./team-status.sh
  --rollen-abschluss` ruft **beide** Verben auf: **eine** Bedienhandlung,
  **zwei** getrennte Ledger-Zeilen. Bewusst keine Sammelzeile — die Trennung
  Bau ↔ Sweep/Fix ist die Kennzahl, an der im Feld überhaupt auffiel, dass
  Ralph fehlte. Bricht ein Verb ab, wird das andere trotzdem versucht.
  Der Fehler war zur Hälfte ein Dokumentationsfehler: Die Closeout-Pflicht in
  `CLAUDE.md.vorlage`, `TEAM.md` und dem Architekten-Briefing nannte Ralph
  nirgends. Alle drei Stellen sind nachgezogen.
- **`--rollen-abschluss` löschte bei einem zweiten Aufruf still Geld aus dem
  Ledger (`BL-5`).** Der gebuchte Wert entsteht aus den **noch nicht
  archivierten** Logs, und ein Abschluss archiviert die gezählten Logs
  anschließend. Aufeinanderfolgende Aufrufe sehen deshalb **disjunkte** Mengen —
  wer nach dem Closeout noch eine Rolle laufen ließ (im Feld: Frank mit drei
  Fixes) und erneut abschloss, bekam einen *kleineren* Wert, der den größeren
  **ersetzte**. Real eingetreten: 1,0969 USD verschwanden hinter 2,4114 USD,
  Sollwert wäre die Summe 3,5083 gewesen; die Korrektur ging nur von Hand.
  Für disjunkte Mengen ist **Addieren** die richtige Verknüpfung — das
  Ersetzen stammte aus `akteur_abschluss()`, wo der Aufrufer einen absoluten,
  extern gemessenen Wert übergibt und Ersetzen deshalb korrekt ist.
  **Neu:** Steht für die Kaskade bereits eine `roles`-Zeile, **bricht der
  Aufruf ab** und nennt Alt-, Neu- und Summenwert; `--addieren` (Nachlauf) und
  `--ersetzen` (Korrektur einer falschen Altzeile) sind die beiden
  ausdrücklichen Wege. Automatisch addiert wird bewusst **nicht**: Ohne
  `--archivieren` zählen zwei Aufrufe dieselben Logs, dann wäre Addieren eine
  Doppelbuchung — die Entscheidung gehört dem Menschen, nicht der Heuristik.
  Bei Abbruch wird **nicht archiviert**, die Logs bleiben also greifbar.
  Der Normalfall (ein Closeout je Kaskade) läuft unverändert ohne jedes Flag.
- `_ledger_zeile_setzen()` bekam dafür einen optionalen `merge_fn`-Haken, der
  **innerhalb** des Ledger-Locks und **vor** jedem Schreibzugriff läuft.
  `akteur_abschluss()` ist unberührt.
- **Zwei Fehler im obigen Fix selbst**, gefunden bei einem manuellen
  Durchlauf gegen eine echte Installation — **nicht** von den 149 Tests:
  (1) `merge_fn` schrieb die Rolle hart als `roles`; ein `--addieren` auf die
  `ralph`-Zeile hätte sie in eine zweite `roles`-Zeile verwandelt und die
  Baukosten erneut unsichtbar gemacht — der `BL-4`-Fehler eine Ebene tiefer,
  erzeugt vom `BL-5`-Fix. (2) Beim Nachlauf **einer** Rolle ist die andere
  Quelle regulär leer; `--addieren` buchte dort `+0,0000` und überschrieb dabei
  Datum und Notiz der bestehenden Zeile mit dem Text des fremden Nachlaufs.
  Beides behoben und mit je einem Regressionstest belegt.
  **Lehre:** Die Tests prüften je Rolle nur einen Modus — die Kreuzkombination
  (andere Rolle × anderer Modus) blieb blind. Ein einziger Durchlauf durch die
  echte Bedienoberfläche fand, was 149 grüne Tests nicht fanden.
- **`README.md`, Abschnitt „Grenzen", war überholt (`BL-7`).** Frank ist
  inzwischen scharf gelaufen (drei Fixes im Feld), Axel weiterhin nicht — und
  die Fixphase einer `vollautomatik.sh` hat noch nie in **einem** Durchlauf
  durchgetragen. Präzisiert statt gestrichen. Zahlen (Dateien, Tests,
  Zeilenumfänge) auf den Ist-Stand gebracht.

- **`--force` war die einzige dokumentierte Update-Option — und
  datenvernichtend (`BL-8`).** Ohne Flag ändert `install.sh` an einem
  bestehenden Projekt gar nichts, mit `--force` überschreibt er auch die
  Projektdaten. Empirisch nachgestellt: `.budget-ledger` geleert,
  `.ralph-state` von `5` auf `1` zurück, Beutebuch-Fund weg, `TEAM_SMOKE_TEST`
  aus `team.config.sh` verschwunden. Ein Feldprojekt konnte die Fixes dieses
  Releases damit gar nicht bekommen, ohne seine Geschichte zu verlieren.
- **Feldprojekte führten eine „T.E.A.M."-Domäne, die strukturell null ist
  (`BL-9`).** Der Kontostand zeigte einen Domänenblock mit einer hart auf die
  Domäne `team` verdrahteten Zeile. In einem Feldprojekt wird am Team nicht
  entwickelt — Funde gehen ins Kit zurück und werden dort verbucht —, die
  Zeile war also immer `0.0000`. Eine Kennzahl, die nie etwas zeigt, erzieht
  dazu, den ganzen Block zu überlesen. Die Verdrahtung war zudem für **jede**
  Konfiguration ohne `team` falsch (z. B. `backend frontend`).
  **Neu:** Installer-Default ist **eine** Domäne (`produkt`); der Block
  erscheint nur bei mehreren und listet dann **jede** konfigurierte Domäne.

### Added
- **`install.sh --update`** — der sichere Weg auf eine neue Kit-Version. Fasst
  nur die Infrastruktur an (Entrypoints außer `team.config.sh`, `team/lib.sh`,
  `team/redteam.sh`, `team/tools/`, `team/prompts/`, `team/tests/`) und lässt
  Ledger, Kaskadenstand, Beutebuch, CHANGELOG, `plans/`, `CLAUDE.md` und
  `team.config.sh` unberührt. Liest die Projektwerte aus der **installierten**
  `team.config.sh` (sonst bekämen die Briefings die falschen Pfade und damit
  eine falsche Guard-Grenze), rettet den Commit-Entscheid aus dem bisherigen
  Architekten-Briefing, entfernt Testdateien entfallener Versionen und meldet
  am Ende, welche Doku-Dateien von der Kit-Fassung abweichen — die **Regeln**
  zieht der Mensch nach, sonst läuft die Doku der Mechanik hinterher (das war
  die Hälfte von `BL-4`).
- `kit-test.sh` prüft den Update-Pfad als **Stufe 5**: Es macht das
  Wegwerf-Projekt künstlich „lebendig" (Ledger, Kaskadenstand, Beutebuch-Fund,
  eigener Smoke-Test, Alttest einer Vorversion) und weist nach, dass `--update`
  davon nichts anfasst.
- `team/tests/test_bl4_ralph_abschluss.py` — vier Prüfungen, darunter die
  entscheidende über die Bedienoberfläche: **ein** `--rollen-abschluss` muss
  **beide** Zeilen erzeugen und beide Log-Ordner rotieren. Gegenprobe gefahren:
  Mit dem alten Ein-Verb-Aufruf ist genau dieser Test rot.
- `team/tests/test_bl5_rollen_abschluss_bestand.py` — sieben Prüfungen, darunter
  das **Feldszenario mit den echten Zahlen** (1,0969 → Frank-Nachlauf 2,4114 →
  3,5083) inklusive Archivierung. Gegenprobe gefahren: Mit dem alten Verhalten
  sind genau die beiden Kernprüfungen rot.
- **153 Testfälle** in 30 Dateien (im installierten Projekt).
- **`kit-test.sh` — das Kit prüft sich jetzt selbst (`BL-6`).** Bisher gab es
  dafür keinen Befehl: `pytest team/tests` schlägt im Kit-Repo mit **17 von 138**
  Tests fehl, weil die Tests die **installierte** Ablage voraussetzen
  (Entrypoints in der Wurzel statt unter `entry/`). Kein einziger dieser
  Fehlschläge war ein echter Fund — aber sie machten den einzigen vorhandenen
  Testlauf unbrauchbar, und damit war jeder im Kit committete Fix bis zur
  nächsten Feldinstallation ungeprüft. **Genau so ging `BL-1` durch drei
  Releases.**
  `./kit-test.sh` installiert das Kit nicht-interaktiv in ein frisches
  `mktemp`-Git-Repo, sucht ungefüllte `{{PLATZHALTER}}`, committet wie in
  `TEAM.md` vorgeschrieben und fährt dort `./team-test.sh` — die Tests laufen
  also dort, wo sie gelten. Der Installer wird dabei mitgeprüft. Exit-Code wird
  durchgereicht (Gegenprobe gefahren: erzwungener Fehlschlag ergibt Exit 5),
  `--behalten` lässt das Wegwerf-Repo zur Fehlersuche stehen. Ruft keine
  Agenten-CLI auf und kostet daher nichts.

## [2.2.1] — 2026-08-01

**Die Fixphase war in jeder Installation tot.** Erster Fund aus einem
Feldprojekt zurück ins Kit (`Feld A`, Kaskade 1).

### Fixed
- **`team/tools/beutebuch.py` löste die Projektwurzel eine Ebene zu hoch auf.**
  Die Datei liegt in `team/tools/`, also zwei Ebenen unter der Wurzel;
  `parent.parent` ergab `team/` und damit den Pfad `team/plans/beutebuch.md` —
  eine Datei, die es nie gibt. Weil `_lies_zeilen()` für eine fehlende Datei
  eine leere Liste liefert **statt zu scheitern**, meldete das Werkzeug ruhig
  „keine Funde": `first` gab Exit 1 zurück, `frank.sh` schloss daraus „nichts
  zu tun", und `vollautomatik.sh` beendete die Fixphase in Runde 1 — mit drei
  offenen Funden im Buch. Der gedruckte Abschlussbericht bestätigte den Fehler
  („keine Funde"), weil er dieselbe kaputte Quelle liest.
  **Betroffen war jede mit 2.0.0–2.2.0 installierte Instanz**: Red Team schreibt
  Funde, Frank sieht sie nie, niemand bemerkt es — der Lauf endet grün.

### Added
- `team/tests/test_bl1_beutebuch_repo_root.py` — drei Prüfungen: Default-Pfade
  zeigen auf die Wurzel, ein aus fremdem Arbeitsverzeichnis gestarteter
  `list`-Aufruf gegen ein Miniatur-Projekt findet den Fund, und im
  installierten Projekt trifft der Default eine existierende Datei
  (übersprungen im Kit-Repo, das kein `plans/` hat).
- `team/tests/test_bl3_werkzeug_default_pfade.py` — schließt die **Ursache**,
  dass der Fehler durch 132 grüne Tests rutschte: Sämtliche Werkzeug-Tests
  arbeiteten mit `--pfad` auf Fixtures, der Default-Pfad war ungeprüft.
  Prüft jetzt zusätzlich, dass **jeder Entrypoint ins Skriptverzeichnis
  wechselt** — die bislang nirgends festgehaltene Invariante, auf der die
  arbeitsverzeichnis-relativen Pfade von `kosten.py` ruhen.
- **138 Testfälle** gesamt (im installierten Projekt).

### Audit
- `kosten.py` hat den Fehler **nicht**: es leitet keine Pfade aus `__file__` ab,
  sondern hält sie arbeitsverzeichnis-relativ (`.budget-ledger`). Korrekt —
  aber nur, solange die `cd`-Invariante gilt, die jetzt getestet wird. Wer die
  Pfade dort „vereinheitlicht", muss beide Tests bewusst mitziehen.

## [2.2.0] — 2026-08-01

**Erster scharfer Lauf — das Kit ist verifiziert, nicht nur geprüft.**

### Added
- **`TEAM.md`** — der menschliche Einstiegspunkt, bisher die letzte Lücke.
  Beim Abnahmegespräch fiel auf: Die teuerste Warnung des Kits („vor dem ersten
  Guard-Lauf committen") stand **nur in der Terminal-Ausgabe des Installers** —
  und die scrollt weg. Exakt der Fehler, den Planungsregel 5 für den
  Abschlussbericht behebt. `TEAM.md` liegt jetzt im Projekt und im Git:
  Guard-Warnung ganz oben, Rollenübersicht, Kaskaden-Ablauf, Befehlstabelle,
  **Exit-Code-Tabelle** (42 ist kein Absturz), Ablageübersicht und eine
  Fehlersuch-Tabelle.
- Fünf Regressionstests dafür (`test_team_md_bedienanleitung.py`): TEAM.md
  existiert, Guard-Warnung steht im Kopfbereich, Exit-Codes erklärt, Closeout
  als Pflicht benannt, keine offenen Platzhalter. **132 Testfälle** gesamt.
- Installer-Abschlussmeldung verweist zuerst auf `TEAM.md`, mit dem Hinweis,
  dass die Terminal-Ausgabe wegscrollt und die Datei bleibt.

### Verified — scharfer Erstlauf in einem Wegwerf-Projekt
Erstmals mit **echten CLI-Aufrufen** statt Fixtures:
- **Ralph**: Auth-Auflösung (abo) → realer Aufruf → Code gebaut → Smoke-Test
  grün → genau ein `feat(stufe1)`-Commit → Promise erkannt → State auf 2 →
  `RALPH_CAP` respektiert → sauberer Exit 0. **0,2728 USD.**
- **Harry** (Red Team, read-only): realer Sweep über die Historie, Exit 0,
  State auf HEAD gesetzt, **Produktivcode nachweislich unangetastet**.
  **0,4751 USD.**
- **Read-Only-Guard Linie 2 belegt**: Das Log enthält **zwei
  `permission_denials`** — die `--allowedTools`-Allowlist hat zwei
  Bash-Aufrufe von Harry real verweigert. Kein `is_error`.
- **Kostenerfassung**: Ledger und `--budget` weisen 0,7479 USD als
  Abo-Gegenwert aus, korrekt getrennt von real abgerechneten API-Kosten.

Damit ist die Kette Konfiguration → Briefing → `team_claude` → Auth →
Promise-Auswertung → Budget-Check → State-Fortschritt → Guard → Kostenlog
**durchgängig unter echten Bedingungen belegt**.

## [2.1.0] — 2026-08-01

Erstlauf-Anleitung in die Artefakte geschrieben. Sie existierte bisher nur als
mündliche Empfehlung — ein kalt startender Architekt in einem frischen Projekt
hätte sie nicht gekannt. Dieselbe Lehre wie bei Planungsregel 5: Was nicht im
Git steht, existiert für die nächste Instanz nicht.

### Added
- **`rolle-architekt.md`, Abschnitt „Die erste Kaskade eines Projekts"** — vier
  Sonderregeln: Smoke-Test hat Vorrang vor jedem Feature; erste Kaskade auf
  drei bis fünf Stufen begrenzen; `BUDGET_EMPFEHLUNG_USD` konservativ, aber
  nicht knauserig (ein zu tiefer Deckel vervielfacht die Kosten, `HM-32`);
  nach dem Erstlauf den Bauweg ehrlich bewerten.
- **`bootstrap/roadmap-skizzen.md`** ist nicht mehr leer, sondern bringt
  „Skizze 1: Verifikationsfähigkeit herstellen" mit. Sie zeigt über den
  gefüllten `{{SMOKE_TEST}}`-Platzhalter selbst an, ob sie noch gebraucht wird,
  und darf gestrichen werden, sobald der Befehl steht.
- Installer-Abschlussmeldung nennt `TEAM_BUDGET_USD=15` für den Erstlauf und
  verweist ohne Smoke-Test ausdrücklich auf Skizze 1.

## [2.0.0] — 2026-08-01

**Sprach- und stackagnostisch.** Version 1.0.0 setzte an mehreren Stellen still
den Stack des Ursprungsprojekts voraus. Diese Fassung trennt Team-Infrastruktur
und Projekt sauber — verifiziert in Go-, Rust- und PHP-Projektstrukturen.

### Changed — Breaking
- **Neues Layout.** Entrypoints bleiben in der Repo-Wurzel (`./vollautomatik.sh`
  usw. — die Feld-Ablagekonvention), alles Aufgerufene liegt jetzt unter
  `team/`: `team/lib.sh`, `team/redteam.sh`, `team/tools/`, `team/prompts/`,
  `team/tests/`. **Das Kit legt nichts mehr in `scripts/` oder im Test-Ordner
  des Projekts ab** — diese Ordner gehören dem Projekt.
- **Domänen sind projektdefiniert.** `kosten.py` erzwang die Werte `website`
  und `team` an drei Stellen; in einem fremden Projekt war damit keine
  sinnvolle Kostentrennung möglich. Jetzt konfigurierbar über `TEAM_DOMAENEN`
  in `team.config.sh` (Default `produkt team`). **Der Lesepfad validiert nicht
  mehr**: historische Ledger-Zeilen mit heute unbekannten Domänen bleiben
  filterbar; validiert wird nur beim Schreiben.
- **Interview auf sieben Fragen**: Domänen und Commit-Regel des Architekten
  kommen dazu. Letztere stand in der `CLAUDE.md` bisher als offenes
  Entweder-oder.

### Fixed
- **Die Rollen-Briefings waren nicht parametrisiert.** Sie wurden in 1.0.0
  wörtlich übernommen und nannten deshalb `site/**` als Guard-Grenze und
  `python3 scripts/smoke_test.py` als Smoke-Test — in einem fremden Projekt
  bekamen Harry, Marv und Axel damit die **falsche Grenze** genannt und Ralph
  einen Befehl, den es nicht gibt. Die Briefings sind Prompts und werden jetzt
  wie alles andere beim Installieren gefüllt.
- `install.sh` prüfte im Selbsttest noch `scripts/*.py` und meldete deshalb
  immer „Python-Werkzeuge fehlerhaft" (Exit 1 trotz erfolgreicher Installation).
- `.gitignore`-Fragment brachte `__pycache__/` und `.pytest_cache/` global mit;
  jetzt auf `team/**` eingegrenzt.

### Added
- **`team/prompts/rolle-architekt.md`** — das sechste Briefing fehlte, weil der
  Architekt interaktiv läuft und `team_briefing` nie braucht. Für den Trigger
  „Du bist unser Architekt" gab es damit nichts Kompaktes: jetzt Auftrag,
  Grenze, Planungs-Dreisatz, Closeout-Pflicht und Commit-Regel auf einer Seite.
- **`team-test.sh`** — führt die Team-Regressionstests getrennt vom Testlauf
  des Projekts aus. Dein Testbefehl bleibt `TEAM_SMOKE_TEST`.
- Abschlussmeldung des Installers nennt jetzt den **Kostenabschluss nach dem
  Lauf** — ohne ihn bleiben die Architekt-Kosten strukturell unerfasst.

### Tests
- 25 Testdateien, **127 Testfälle**, grün in allen drei geprüften Stacks.
- Angepasst für den generischen Einsatz: Fixtures auf das `team/`-Layout,
  Domänen-Literale durch den konfigurierten Wert ersetzt, Guard-Grenze im
  Briefing-Test aus `team.config.sh` gelesen statt fest erwartet, Lesepfad-Test
  auf den neuen Vertrag umgestellt.

## [1.0.0] — 2026-08-01

Erste Fassung. Der Code stammt aus dem Ursprungsprojekt (22 Kaskaden scharf
gelaufen, 2026-07-10 bis 2026-08-01) und wurde übernommen, nicht neu geschrieben.

### Added
- `install.sh` — idempotenter Installer, fünf Fragen, Selbsttest am Ende
- `kern/team.config.sh` — alle Projektwerte an einer Stelle, von `team-lib.sh`
  gesourct; Ordnerpfade werden zentral auf genau einen Schrägstrich normalisiert
- `bootstrap/` — CLAUDE.md-Vorlage (aus der LLM-Wiki-Vorlage erzeugt, ohne
  Aufnahme-Interview, Platzhalter gefüllt), CHANGELOG mit leerem `[Unreleased]`,
  Beutebuch **mit Vorlage-Block**, Roadmap, Backlog, Ledger, `.gitignore`-Fragment
- 25 Regressionstests der Team-Infrastruktur (127 Testfälle)

### Changed — gegenüber dem Feldprojekt
- **Parametrisierung**: 32 harte Projektbezüge in `ralph.sh`, `frank.sh`,
  `axel.sh`, `redteam.sh` lesen jetzt aus `team.config.sh` statt `site/` und
  `python3 scripts/smoke_test.py` fest zu verdrahten. `team-lib.sh`, `kosten.py`,
  `beutebuch.py`, `vollautomatik.sh`, `halbautomatik.sh` und `team-status.sh`
  waren bereits projektfrei und blieben **wörtlich unverändert**.
- Neue Helfer in `team-lib.sh`: `team_allowed_tools <rolle>` baut die
  Werkzeug-Allowlist aus der Konfiguration; `SMOKE_ZEILE`/`SMOKE_SUFFIX` machen
  einen fehlenden Smoke-Test im Prompt sichtbar, statt ihn still zu übergehen.
- `tests/test_bl29_ledger_domaene_rolle.py` — die Prüfung „Ledgersumme > 0"
  überspringt ein leeres Ledger. In einem frischen Projekt ist es leer; sobald
  die erste Kaskade geledgert ist, greift die volle Prüfung wieder.
- `tests/test_bl55_kostenmessung.py` — prüft die BL-55-Regel jetzt inhaltlich
  (Closeout + Verbot + Stufenbezug) statt einen wörtlichen Satz der
  Feldprojekt-CLAUDE.md, und normalisiert Markdown-Hervorhebungen.

### Fixed — Defekte, die nur in einem frischen Projekt auftreten
- **`ralph.sh` brach ohne jede Meldung ab, wenn `.ralph-plan` fehlte.**
  `head` auf eine fehlende Datei liefert RC≠0 und riss unter `set -e -o pipefail`
  den Loop weg, **bevor** die erklärende Fehlermeldung erreicht wurde — der
  Anwender sah einen blanken Exit 1. Im Feldprojekt existierte die Zeiger-Datei
  seit Kaskade 1, deshalb ist das nie aufgefallen; beim allerersten Start eines
  neuen Projekts ist die fehlende Datei der Normalfall.
- **`team_plan_datei()` hatte denselben Defekt**, obwohl die Funktionsdoku
  ausdrücklich „kein Abbruch hier" zusagte. Betraf `team_ralph_cap` und
  `team_budget_empfehlung` und damit `halbautomatik.sh` und `team-status.sh`.
