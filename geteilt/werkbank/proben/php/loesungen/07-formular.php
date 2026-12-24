<?php
declare(strict_types=1);

// Die Fehler einer Anmeldung als [Feld => Meldung]; ohne Fehler [].
function pruefe_anmeldung(array $daten): array
{
    $fehler = [];
    $name = $daten['name'] ?? null;
    if (!is_string($name) || trim($name) === '') {
        $fehler['name'] = 'Bitte einen Namen angeben.';
    } elseif (preg_match_all('/./u', trim($name)) > 40) {
        $fehler['name'] = 'Der Name ist zu lang (höchstens 40 Zeichen).';
    }
    $email = $daten['email'] ?? null;
    if (!is_string($email) || filter_var($email, FILTER_VALIDATE_EMAIL) === false) {
        $fehler['email'] = 'Bitte eine gültige E-Mail-Adresse angeben.';
    }
    $alter = $daten['alter'] ?? '';
    if ($alter !== '' && (!is_string($alter) || !ctype_digit($alter) || (int) $alter > 130)) {
        $fehler['alter'] = 'Das Alter ist eine Zahl von 0 bis 130.';
    }
    return $fehler;
}
