# HTML sicher ausgeben
Ziel: src/liste.php
Befehl: php -l src/liste.php && php tests/liste_test.php

## Auftrag

Lege `src/liste.php` an, PHP 8.4 ohne Composer und ohne Pakete, mit `declare(strict_types=1);` oben, ohne Namensraum. Die Erweiterung mbstring fehlt auf der Maschine: keine Funktionen `mb_…`. Die Datei trägt `liste_html(array $eintraege): string`:

- Für eine Liste mit Einträgen liefert sie genau diesen Text, je Eintrag eine Zeile `<li>`:

  ```text
  <ul class="liste">
    <li>Äpfel</li>
    <li>Birnen</li>
  </ul>
  ```

  Jede Zeile endet mit `\n`, auch die letzte. Ein Eintrag steht maskiert darin, mit `htmlspecialchars(…, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8')`: Aus `<b>` wird `&lt;b&gt;`, aus `"` wird `&quot;`, aus `'` wird `&#039;`.
- Für eine leere Liste liefert sie `<p class="leer">Keine Einträge.</p>` und `\n`.
- Jeder Eintrag ist ein Text; ein anderer Wert wirft eine `InvalidArgumentException`.

## Prüfung tests/liste_test.php

```php
<?php
declare(strict_types=1);

ini_set('display_errors', 'stderr');
error_reporting(E_ALL);
require __DIR__ . '/../src/liste.php';

$fehler = 0;

function pruefe(bool $ok, string $was): void
{
    global $fehler;
    if (!$ok) {
        fwrite(STDERR, "FEHLER: $was\n");
        $fehler++;
    }
}

function wirft(callable $f, string $klasse, string $was, string $text = ''): void
{
    try {
        $f();
    } catch (Throwable $e) {
        pruefe($e instanceof $klasse, "$was: " . get_class($e) . " statt $klasse");
        pruefe($text === '' || str_contains($e->getMessage(), $text), "$was: Meldung „" . $e->getMessage() . "“");
        return;
    }
    pruefe(false, "$was: keine Ausnahme, erwartet $klasse");
}

pruefe(liste_html(['Äpfel', 'Birnen']) === "<ul class=\"liste\">\n  <li>Äpfel</li>\n  <li>Birnen</li>\n</ul>\n",
    'zwei Einträge: ' . json_encode(liste_html(['Äpfel', 'Birnen'])));
pruefe(liste_html([]) === "<p class=\"leer\">Keine Einträge.</p>\n", 'leer');
$boese = liste_html(['<script>alert("x")</script>', "O'Neil & Co"]);
pruefe(str_contains($boese, '<li>&lt;script&gt;alert(&quot;x&quot;)&lt;/script&gt;</li>'), 'Skript maskiert: ' . $boese);
pruefe(str_contains($boese, '<li>O&#039;Neil &amp; Co</li>'), 'Apostroph und & maskiert: ' . $boese);
pruefe(!str_contains($boese, '<script>'), 'kein Skript im HTML');
wirft(fn() => liste_html([1]), InvalidArgumentException::class, 'eine Zahl');
wirft(fn() => liste_html(['a', null]), InvalidArgumentException::class, 'null');

exit($fehler === 0 ? 0 : 1);
```
