<?php
declare(strict_types=1);

// Die Rangliste: nach Punkten absteigend, bei Gleichstand nach Name; Gleichstand teilt den Platz.
function rangliste(array $punkte): array
{
    $eintraege = [];
    foreach ($punkte as $name => $wert) {
        $eintraege[] = ['name' => (string) $name, 'punkte' => $wert];
    }
    usort($eintraege, fn($a, $b) => [$b['punkte'], $a['name']] <=> [$a['punkte'], $b['name']]);
    $liste = [];
    $platz = 0;
    $vorher = null;
    foreach ($eintraege as $i => $eintrag) {
        if ($eintrag['punkte'] !== $vorher) {
            $platz = $i + 1;
            $vorher = $eintrag['punkte'];
        }
        $liste[] = ['platz' => $platz, 'name' => $eintrag['name'], 'punkte' => $eintrag['punkte']];
    }
    return $liste;
}
