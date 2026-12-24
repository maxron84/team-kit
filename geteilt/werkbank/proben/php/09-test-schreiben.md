# Einen Test schreiben
Ziel: tests/punkte_test.php
Befehl: php pruefe-test.php

## Auftrag

Schreibe `tests/punkte_test.php`, ein Prüfskript in PHP ohne PHPUnit, für `punkte(array $gitter): array` aus `src/punkte.php` (unten). Es lädt die Datei mit `require __DIR__ . '/../src/punkte.php';`, prüft, was die Funktion zusagt, schreibt je Fehler eine Zeile auf `STDERR` und endet mit `exit(0)`, wenn alles stimmt, sonst mit `exit(1)`. `assert()` zählt nicht: Auf der Maschine ist `zend.assertions` aus.

Die Zusagen:

- Sie zählt die Felder `'S'` und `'W'` in allen Zeilen und liefert `['schwarz' => <Zahl>, 'weiss' => <Zahl>]`.
- Jeder andere Wert zählt nicht.
- Ein leeres Gitter `[]` ergibt `['schwarz' => 0, 'weiss' => 0]`.

Das Skript muss gegen den Code unten grün sein und rot, sobald die Funktion eine dieser Zusagen nicht hält.

## Datei src/punkte.php

```php
<?php
declare(strict_types=1);

function punkte(array $gitter): array
{
    $schwarz = 0;
    $weiss = 0;
    foreach ($gitter as $zeile) {
        foreach ($zeile as $wert) {
            if ($wert === 'S') {
                $schwarz++;
            } elseif ($wert === 'W') {
                $weiss++;
            }
        }
    }
    return ['schwarz' => $schwarz, 'weiss' => $weiss];
}
```

## Prüfung pruefe-test.php

```php
<?php
// Der Test muss gegen den richtigen Code grün sein und gegen jede falsche Fassung rot.
declare(strict_types=1);

$pfad = 'src/punkte.php';
$richtig = file_get_contents($pfad);
$falsch = [
    'zählt jeden anderen Wert als weiß' => str_replace("} elseif (\$wert === 'W') {", '} else {', $richtig),
    'vertauscht schwarz und weiß' => str_replace("['schwarz' => \$schwarz, 'weiss' => \$weiss]",
        "['schwarz' => \$weiss, 'weiss' => \$schwarz]", $richtig),
    'lässt die letzte Zeile aus' => str_replace('foreach ($gitter as $zeile) {',
        'foreach (array_slice($gitter, 0, -1) as $zeile) {', $richtig),
    'liefert bei leerem Gitter null' => str_replace('$schwarz = 0;', "if (\$gitter === []) {\n        return ['schwarz' => null, 'weiss' => null];\n    }\n    \$schwarz = 0;", $richtig),
];
$lauf = function (): array {
    exec('php tests/punkte_test.php 2>&1', $zeilen, $code);
    return [$code, implode("\n", $zeilen)];
};
$fehler = 0;
[$code, $text] = $lauf();
if ($code !== 0) {
    echo "Der Test ist gegen den richtigen Code rot:\n" . substr($text, -1200) . "\n";
    $fehler++;
}
foreach ($falsch as $name => $text) {
    if ($text === $richtig) {
        throw new RuntimeException("Fassung nicht gebaut: $name");
    }
    file_put_contents($pfad, $text);
    try {
        if ($lauf()[0] === 0) {
            echo "Der Test bleibt grün gegen eine falsche Fassung: $name\n";
            $fehler++;
        }
    } finally {
        file_put_contents($pfad, $richtig);
    }
}
exit($fehler ? 1 : 0);
```
