<?php
declare(strict_types=1);

require __DIR__ . '/../src/punkte.php';

$fehler = 0;

function pruefe(bool $ok, string $was): void
{
    global $fehler;
    if (!$ok) {
        fwrite(STDERR, "FEHLER: $was\n");
        $fehler++;
    }
}

pruefe(punkte([['S', 'W', '.'], ['S', 'S', 'x']]) === ['schwarz' => 3, 'weiss' => 1], 'zwei Zeilen');
pruefe(punkte([['.', 'x', '', 's', 'w']]) === ['schwarz' => 0, 'weiss' => 0], 'andere Werte zählen nicht');
pruefe(punkte([]) === ['schwarz' => 0, 'weiss' => 0], 'leeres Gitter');
pruefe(punkte([['W'], ['W', 'S']]) === ['schwarz' => 1, 'weiss' => 2], 'letzte Zeile zählt');

exit($fehler === 0 ? 0 : 1);
