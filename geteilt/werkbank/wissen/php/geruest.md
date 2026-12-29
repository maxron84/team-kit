# Gerüst: Ordner, Dateien und Start

## Regel

- PHP 8.4 ohne Composer, ohne Pakete, ohne Framework: Was PHP mitbringt (PDO, mbstring), reicht.
- Die Ordner: Die Seiten liegen direkt in `src/` (`index.php`, `neu.php`); `src/` ist die Wurzel des Servers.
  `src/logik/` hat Funktionen ohne Ausgabe und ohne Datenbank (rechnen, prüfen, Text formatieren), `src/daten/` den
  Zugriff auf die Datenbank (`verbindung.php`, `schema.php`, je Sache eine Datei wie `buchungen.php`),
  `src/stil/style.css` den Stil. Die Tests liegen unter `tests/`.
- Jede Datei beginnt mit `<?php` und in der nächsten Zeile `declare(strict_types=1);`.
- Eine Datei unter `logik/` oder `daten/` trägt nur Deklarationen: oben `require_once`, dann `const`, `function`,
  `class`; kein `echo`, kein HTML, kein Code, der beim Laden läuft, kein `?>` am Ende. Funktionen ohne `namespace`:
  Die Brücke der Tests ruft sie mit ihrem Namen. Eine Seite ist ein Ganzes, PHP oben, HTML darunter (Karte `seite`).
- Geladen wird mit `require_once` und dem Pfad ab der Datei selbst, `__DIR__`: aus einer Seite
  `require_once __DIR__ . '/logik/geld.php';`, im selben Ordner `require_once __DIR__ . '/schema.php';`, aus
  `daten/` in die Logik `require_once __DIR__ . '/../logik/geld.php';`. Jede Datei lädt selbst, was sie braucht.
- Die Datenbank öffnet `verbindung()` (Beispiel). Ihre Angaben stehen in `einstellungen.ini` im Ordner des Projekts,
  neben `src/` und nicht in git, jeder Wert in `"…"` (ein `=` oder `;` im DSN bricht die Datei sonst):
  `dsn = "mysql:host=localhost;dbname=haushalt;charset=utf8mb4"`, `benutzer = "haushalt"`, `passwort = "…"`.
  Die Tests geben ihre Datenbank über `DB_DSN`, `DB_BENUTZER` und `DB_PASSWORT`; die gehen vor.
- Datenbank, Benutzer und `einstellungen.ini` richtet `python3 team/werkbank/werkbank.py datenbank` ein: Es schreibt
  `einstellungen.ini` und zeigt dem Menschen die eine Zeile, die er selbst als root tippt (der Installer ruft es bei
  der Einrichtung). Du legst die Datenbank nie selbst an, rufst nie `sudo` oder `su` und schreibst
  `einstellungen.ini` nie.
- Ausprobieren: `php -S localhost:8000 -t src` im Ordner des Projekts, dann `http://localhost:8000/` im Browser;
  Strg+C beendet den Server. Meldungen von PHP stehen in seinem Terminal.

## Beispiel

`src/daten/verbindung.php`: die Verbindung zur Datenbank
```php
<?php
declare(strict_types=1);

require_once __DIR__ . '/schema.php';

// Die Verbindung zur Datenbank mit allen Tabellen: aus DB_DSN, DB_BENUTZER und DB_PASSWORT, sonst aus
// einstellungen.ini im Ordner des Projekts; fehlt beides, PDOException wie ohne laufende Datenbank.
function verbindung(): PDO
{
    $dsn = getenv('DB_DSN') ?: '';
    $benutzer = getenv('DB_BENUTZER') ?: '';
    $passwort = getenv('DB_PASSWORT') ?: '';
    $datei = dirname(__DIR__, 2) . '/einstellungen.ini';
    if ($dsn === '' && is_file($datei)) {
        $einstellungen = parse_ini_file($datei) ?: [];
        $dsn = $einstellungen['dsn'] ?? '';
        $benutzer = $einstellungen['benutzer'] ?? '';
        $passwort = $einstellungen['passwort'] ?? '';
    }
    if ($dsn === '') {
        throw new PDOException(
            'Keine Datenbank: DB_DSN ist leer, und einstellungen.ini fehlt oder nennt keinen dsn'
        );
    }
    $db = new PDO($dsn, $benutzer, $passwort, [
        PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
        PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
    ]);
    schema_anlegen($db);
    return $db;
}
```

## Nicht so

- `require_once 'schema.php';` ohne `__DIR__`: Der Pfad gilt ab dem Arbeitsordner von PHP; aus einer Seite oder
  einem Test findet PHP die Datei nicht.
- `require` oder `include` ohne `_once`: Laden zwei Dateien dieselbe dritte, scheitert PHP an der doppelten Funktion.
- `echo` oder `?>` mit einer Leerzeile dahinter in einer Datei unter `logik/` oder `daten/`: Die Ausgabe geht vor
  jeder Seite hinaus, und `header()` scheitert danach („headers already sent“).
- `einstellungen.ini` in `src/`: Der Server liefert jede Datei unter `src/` aus, auch das Passwort.
- `new PDO('mysql:…', 'root', 'geheim')` im Code: Das Passwort landet in git, und die Tests treffen die echte
  Datenbank.
- `composer require …`, `vendor/`, `namespace App;`: Das Projekt hat keine Pakete, und `rufe` findet eine Funktion
  in einem namespace nicht.
