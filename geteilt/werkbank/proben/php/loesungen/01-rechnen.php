<?php
declare(strict_types=1);

// Prüft, dass die Liste nicht leer ist und nur int oder float trägt.
function zahlen_pruefen(array $zahlen): void
{
    if ($zahlen === []) {
        throw new InvalidArgumentException('Die Liste ist leer.');
    }
    foreach ($zahlen as $zahl) {
        if (!is_int($zahl) && !is_float($zahl)) {
            throw new InvalidArgumentException('Jeder Eintrag ist eine Zahl (int oder float).');
        }
    }
}

// Der Mittelwert der Einträge.
function mittelwert(array $zahlen): float
{
    zahlen_pruefen($zahlen);
    return array_sum($zahlen) / count($zahlen);
}

// Der kleinste und der größte Wert, jeder in seiner Art.
function spanne(array $zahlen): array
{
    zahlen_pruefen($zahlen);
    return ['min' => min($zahlen), 'max' => max($zahlen)];
}
