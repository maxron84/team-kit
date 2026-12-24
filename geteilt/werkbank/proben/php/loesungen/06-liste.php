<?php
declare(strict_types=1);

// Die Einträge als HTML-Liste, jeder maskiert; ohne Einträge ein Hinweis.
function liste_html(array $eintraege): string
{
    if ($eintraege === []) {
        return "<p class=\"leer\">Keine Einträge.</p>\n";
    }
    $html = "<ul class=\"liste\">\n";
    foreach ($eintraege as $eintrag) {
        if (!is_string($eintrag)) {
            throw new InvalidArgumentException('Jeder Eintrag ist ein Text.');
        }
        $html .= '  <li>' . htmlspecialchars($eintrag, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8') . "</li>\n";
    }
    return $html . "</ul>\n";
}
