<?php
declare(strict_types=1);

// Ein Titel als Teil einer Adresse: Umlaute umschrieben, klein, alles andere als ein Bindestrich.
function slug(string $text): string
{
    $text = strtr($text, ['ä' => 'ae', 'ö' => 'oe', 'ü' => 'ue', 'Ä' => 'ae', 'Ö' => 'oe', 'Ü' => 'ue', 'ß' => 'ss']);
    $text = strtolower($text);
    $text = preg_replace('/[^a-z0-9]+/', '-', $text);
    return trim($text, '-');
}

// Ein Text mit höchstens $laenge Zeichen; ein längerer endet mit „…“.
function kuerze(string $text, int $laenge): string
{
    if ($laenge < 1) {
        throw new InvalidArgumentException('Die Länge ist mindestens 1.');
    }
    $zeichen = preg_split('//u', $text, -1, PREG_SPLIT_NO_EMPTY);
    if (count($zeichen) <= $laenge) {
        return $text;
    }
    return implode('', array_slice($zeichen, 0, $laenge - 1)) . '…';
}
