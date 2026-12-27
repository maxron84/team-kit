<?php
// Die Anweisungen oberster Ebene einer Datei in PHP, für phpteile.py (vom T.E.A.M.-Kit, Kit-BL-582). Liest den Code
// von stdin und schreibt JSON auf stdout: je Anweisung oberster Ebene art, name, von und bis (Zeilen ab 1), je Zeile
// ihre Art (l leer, k nur Kommentar, c Code) und jede Zeichenkette mit ihren Stücken und ihrem Muster (ein Wert in
// {…} oder $… als <>). Der Tokenizer ist der von PHP selbst; ob der Code gültig ist, prüft php -l, nicht dieses Skript.
declare(strict_types=1);

$code = stream_get_contents(STDIN);
$code = str_replace("\r\n", "\n", (string) $code);
$tokens = PhpToken::tokenize($code);
$n = count($tokens);
$zeilen = array_fill(1, max(1, substr_count($code, "\n") + 1), 'l');

function markiere(array &$zeilen, PhpToken $t, string $art): void
{
    $zeile = $t->line;
    foreach (explode("\n", $t->text) as $stueck) {
        if (trim($stueck) !== '' && isset($zeilen[$zeile]) && ($zeilen[$zeile] !== 'c')) {
            $zeilen[$zeile] = $art;
        }
        $zeile++;
    }
}

function ende_zeile(PhpToken $t): int
{
    return $t->line + substr_count(rtrim($t->text, "\n"), "\n");
}

function anfang_zeile(PhpToken $t): int
{
    $vorne = strlen($t->text) - strlen(ltrim($t->text, "\n"));
    return $t->line + ($t->text === str_repeat("\n", strlen($t->text)) ? 0 : $vorne);
}

const LEER = [T_WHITESPACE, T_COMMENT, T_DOC_COMMENT];
const KOPF = [T_OPEN_TAG, T_DECLARE, T_NAMESPACE];
const LADEN = [T_REQUIRE, T_REQUIRE_ONCE, T_INCLUDE, T_INCLUDE_ONCE, T_USE];
const MODIFIKATOR = [T_ABSTRACT, T_FINAL, T_READONLY];
const KLASSE = [T_CLASS, T_INTERFACE, T_TRAIT, T_ENUM];
const STEUERUNG = [T_IF, T_FOREACH, T_FOR, T_WHILE, T_SWITCH, T_TRY, T_DO];
const WEITER = [T_ELSE, T_ELSEIF, T_CATCH, T_FINALLY, T_WHILE];

// Art je Zeile: Code geht vor Kommentar, Kommentar vor leer
foreach ($tokens as $t) {
    if ($t->id === T_WHITESPACE) {
        continue;
    }
    if ($t->id === T_COMMENT || $t->id === T_DOC_COMMENT) {
        markiere($zeilen, $t, 'k');
        continue;
    }
    if ($t->id === T_INLINE_HTML && trim($t->text) === '') {
        continue;
    }
    $zeile = $t->line;
    foreach (explode("\n", $t->text) as $i => $stueck) {
        if (($i === 0 || trim($stueck) !== '') && isset($zeilen[$zeile])) {
            $zeilen[$zeile] = 'c';
        }
        $zeile++;
    }
}

// Die nächste Stelle ab $i, die kein Leerraum und kein Kommentar ist
function naechste(array $tokens, int $i): int
{
    $n = count($tokens);
    while ($i < $n && in_array($tokens[$i]->id, LEER, true)) {
        $i++;
    }
    return $i;
}

$anweisungen = [];
$fehler = null;
$i = 0;
while ($i < $n) {
    $t = $tokens[$i];
    if (in_array($t->id, LEER, true) || $t->text === ';' || $t->id === T_CLOSE_TAG) {
        $i++;
        continue;
    }
    if ($t->id === T_INLINE_HTML) {
        if (trim($t->text) !== '') {
            $anweisungen[] = ['art' => 'html', 'name' => null, 'von' => anfang_zeile($t), 'bis' => ende_zeile($t)];
        }
        $i++;
        continue;
    }
    if ($t->id === T_OPEN_TAG || $t->id === T_OPEN_TAG_WITH_ECHO) {
        $art = $t->id === T_OPEN_TAG ? 'kopf' : 'anweisung';
        if ($art === 'kopf') {
            $anweisungen[] = ['art' => 'kopf', 'name' => null, 'von' => $t->line, 'bis' => $t->line];
            $i++;
            continue;
        }
    }
    // Eine Anweisung oberster Ebene: ihre Art aus den ersten Token (Attribute #[…] und Modifikatoren überspringen)
    $anfang = $i;
    $k = $i;
    while ($k < $n && $tokens[$k]->id === T_ATTRIBUTE) {
        $tiefe = 1;
        $k++;
        while ($k < $n && $tiefe > 0) {
            if ($tokens[$k]->text === '[' || $tokens[$k]->id === T_ATTRIBUTE) {
                $tiefe++;
            } elseif ($tokens[$k]->text === ']') {
                $tiefe--;
            }
            $k++;
        }
        $k = naechste($tokens, $k);
    }
    $art = 'anweisung';
    $name = null;
    $block = false;
    $kopf = $tokens[$k] ?? null;
    if ($kopf !== null && $kopf->id === T_FUNCTION) {
        $m = naechste($tokens, $k + 1);
        if (($tokens[$m]->text ?? '') === '&') {
            $m = naechste($tokens, $m + 1);
        }
        if (isset($tokens[$m]) && $tokens[$m]->id === T_STRING) {
            $art = 'funktion';
            $name = $tokens[$m]->text;
            $block = true;
        }
    } else {
        $m = $k;
        while (isset($tokens[$m]) && in_array($tokens[$m]->id, MODIFIKATOR, true)) {
            $m = naechste($tokens, $m + 1);
        }
        if (isset($tokens[$m]) && in_array($tokens[$m]->id, KLASSE, true)) {
            $s = naechste($tokens, $m + 1);
            if (isset($tokens[$s]) && $tokens[$s]->id === T_STRING) {
                $art = 'klasse';
                $name = $tokens[$s]->text;
                $block = true;
            }
        } elseif ($kopf !== null && $kopf->id === T_CONST) {
            $s = naechste($tokens, $k + 1);
            if (isset($tokens[$s]) && $tokens[$s]->id === T_STRING) {
                $art = 'konstante';
                $name = $tokens[$s]->text;
            }
        } elseif ($kopf !== null && in_array($kopf->id, KOPF, true)) {
            $art = 'kopf';
        } elseif ($kopf !== null && in_array($kopf->id, LADEN, true)) {
            $art = 'import';
        } elseif ($kopf !== null && in_array($kopf->id, STEUERUNG, true)) {
            $block = null;  // ein Block der Steuerung: endet mit seiner } oder, in der anderen Schreibweise, mit ;
        }
    }
    // Das Ende der Anweisung: bei function und class die }, die den Rumpf schließt; sonst ; auf oberster Ebene oder das
    // Ende des PHP-Teils (das schließende Tag)
    $tiefe = 0;
    $rumpf = false;
    $mehrere = false;
    $text_offen = false;
    $j = $k;
    $ende = null;
    while ($j < $n) {
        $u = $tokens[$j];
        if ($u->text === '"' || $u->id === T_START_HEREDOC || $u->id === T_END_HEREDOC) {
            $text_offen = $u->id === T_START_HEREDOC ? true : ($u->id === T_END_HEREDOC ? false : !$text_offen);
            $j++;
            continue;
        }
        if ($text_offen) {
            if ($u->id === T_CURLY_OPEN || $u->id === T_DOLLAR_OPEN_CURLY_BRACES) {
                $tiefe++;
            } elseif ($u->text === '}' && $tiefe > 0) {
                $tiefe--;
            }
            $j++;
            continue;
        }
        if ($u->id === T_CURLY_OPEN || $u->id === T_DOLLAR_OPEN_CURLY_BRACES || in_array($u->text, ['(', '[', '{'], true)) {
            if ($u->text === '{' && $tiefe === 0 && $block !== false) {
                $rumpf = true;
            }
            $tiefe++;
        } elseif (in_array($u->text, [')', ']', '}'], true)) {
            $tiefe--;
            if ($tiefe < 0) {
                $fehler = 'Zeile ' . $u->line . ': eine ' . $u->text . ' schließt nichts';
                break 2;
            }
            if ($u->text === '}' && $tiefe === 0 && $rumpf) {
                if ($block === true) {
                    $ende = $j;
                    break;
                }
                // Steuerung: else, elseif, catch, finally (und while nach do) setzen den Block fort
                $w = naechste($tokens, $j + 1);
                if (!isset($tokens[$w]) || !in_array($tokens[$w]->id, WEITER, true)) {
                    $ende = $j;
                    break;
                }
                $rumpf = false;
            }
        } elseif ($tiefe === 0 && $u->text === ',' && $art === 'konstante') {
            $mehrere = true;
        } elseif ($tiefe === 0 && ($u->text === ';' || $u->id === T_CLOSE_TAG) && $block !== true) {
            $ende = $u->id === T_CLOSE_TAG ? $j - 1 : $j;
            break;
        } elseif ($u->id === T_INLINE_HTML && $block !== true) {
            $ende = $j - 1;
            break;
        }
        $j++;
    }
    if ($ende === null) {
        if ($tiefe > 0 || $block === true) {
            $fehler = 'Zeile ' . $tokens[$anfang]->line . ': die Anweisung oberster Ebene endet nicht (eine Klammer '
                . 'bleibt offen)';
            break;
        }
        $ende = $n - 1;
    }
    while ($ende > $anfang && in_array($tokens[$ende]->id, LEER, true)) {
        $ende--;
    }
    if ($mehrere) {
        $art = 'anweisung';
        $name = null;
    }
    $von = $tokens[$anfang]->line;
    $anweisungen[] = ['art' => $art, 'name' => $name, 'von' => $von, 'bis' => ende_zeile($tokens[$ende])];
    $i = $ende + 1;
}

// Die Zeichenketten: je Literal seine Stücke (ohne die Werte darin) und sein Muster (jeder Wert als <>)
function wert_einfach(string $roh): string
{
    return strtr(substr($roh, 1, -1), ['\\\\' => '\\', "\\'" => "'"]);
}

function wert_doppelt(string $roh): string
{
    return stripcslashes(str_replace('\\$', '$', $roh));
}

$ketten = [];
$offen = null;
foreach ($tokens as $t) {
    if ($offen === null && $t->id === T_CONSTANT_ENCAPSED_STRING) {
        $wert = $t->text[0] === "'" ? wert_einfach($t->text) : wert_doppelt(substr($t->text, 1, -1));
        $ketten[] = ['stuecke' => [$wert], 'muster' => $wert];
        continue;
    }
    if ($offen === null && ($t->text === '"' || $t->id === T_START_HEREDOC)) {
        $offen = ['stuecke' => [], 'muster' => '', 'tiefe' => 0, 'roh' => $t->id === T_START_HEREDOC
            && str_contains($t->text, "'")];
        continue;
    }
    if ($offen !== null) {
        if ($offen['tiefe'] === 0 && ($t->text === '"' || $t->id === T_END_HEREDOC)) {
            $ketten[] = ['stuecke' => $offen['stuecke'], 'muster' => $offen['muster']];
            $offen = null;
            continue;
        }
        if ($t->id === T_ENCAPSED_AND_WHITESPACE && $offen['tiefe'] === 0) {
            $wert = $offen['roh'] ? $t->text : wert_doppelt($t->text);
            $offen['stuecke'][] = $wert;
            $offen['muster'] .= $wert;
            continue;
        }
        if ($t->id === T_CURLY_OPEN || $t->id === T_DOLLAR_OPEN_CURLY_BRACES) {
            if ($offen['tiefe'] === 0) {
                $offen['muster'] .= '<>';
            }
            $offen['tiefe']++;
            continue;
        }
        if ($t->text === '}' && $offen['tiefe'] > 0) {
            $offen['tiefe']--;
            continue;
        }
        if ($offen['tiefe'] === 0 && $t->id === T_VARIABLE) {
            $offen['muster'] .= '<>';
            continue;
        }
        // $a->b und $a[0] im Text gehören zum Wert davor
    }
}

// Welle S87 (Kit-BL-605): Das HTML einer Seite außerhalb von PHP ist ihr Text, wie eine Zeichenkette. Alles HTML der
// Datei ist eine Kette: ihre Stücke sind die Strecken HTML, ihr Muster das HTML mit <> für jeden Block in PHP
// dazwischen, etwa einen, der mit <?= beginnt. Im Feld (Kaskade 2) hielt plan dreimal am Wortlaut, weil die Texte
// im HTML von src/index.php standen und der Abgleich nur Zeichenketten in PHP sah. (Kein Fragezeichen mit spitzer
// Klammer zu in einem Kommentar hier: Es beendet PHP auch dort.)
$seite = null;
foreach ($tokens as $t) {
    if ($t->id === T_INLINE_HTML) {
        if ($seite === null) {
            $seite = ['stuecke' => [], 'muster' => '', 'php' => false];
        } elseif ($seite['php']) {
            $seite['muster'] .= '<>';
        }
        $seite['stuecke'][] = $t->text;
        $seite['muster'] .= $t->text;
        $seite['php'] = false;
    } elseif ($seite !== null && ($t->id === T_OPEN_TAG || $t->id === T_OPEN_TAG_WITH_ECHO)) {
        $seite['php'] = true;
    }
}
if ($seite !== null) {
    $ketten[] = ['stuecke' => $seite['stuecke'], 'muster' => $seite['muster']];
}

// Die Maske: der Code mit Leerzeichen statt Kommentaren, Zeichenketten und HTML (Zeilenenden bleiben), für phpguete
$maske = '';
$in_text = false;
foreach ($tokens as $t) {
    $leeren = in_array($t->id, [T_COMMENT, T_DOC_COMMENT, T_CONSTANT_ENCAPSED_STRING, T_ENCAPSED_AND_WHITESPACE,
        T_INLINE_HTML, T_START_HEREDOC, T_END_HEREDOC], true) || $t->text === '"';
    $maske .= $leeren ? preg_replace('/[^\n]/u', ' ', $t->text) : $t->text;
}

// Welle S89 (Kit-BL-621): jedes catch mit seiner Zeile, seinen Arten, ob sein Block den Fehler weitergibt oder jemandem
// sagt (laut: throw, exit, echo, HTML, ein Text, ein Aufruf aus LAUT, die gefangene Ausnahme selbst oder ein Merker wie
// $db_fehler = true;, den der Code liest, oder null, wenn er danach auf null prüft) und ob der Block try die Datenbank
// braucht
const LAUT = ['http_response_code', 'error_log', 'trigger_error', 'header', 'getmessage'];
const DATENBANK = ['verbindung', 'pdo', 'prepare', 'query', 'exec', 'execute', 'fetch', 'fetchall', 'fetchcolumn',
    'begintransaction'];

// Das Ende des Blocks, der mit der Klammer an $i beginnt
function ende_block(array $tokens, int $i): int
{
    $tiefe = 0;
    for ($n = count($tokens); $i < $n; $i++) {
        $tiefe += in_array($tokens[$i]->text, ['{', '${'], true) ? 1 : ($tokens[$i]->text === '}' ? -1 : 0);
        if ($tiefe === 0) {
            return $i;
        }
    }
    return $n - 1;
}

// Die Merker: Variablen, die irgendwo true werden und die der Code auch liest; $auf_null prüft er mit === null
$wahr = [];
$gelesen = [];
$auf_null = [];
foreach ($tokens as $i => $t) {
    if ($t->id === T_VARIABLE) {
        $k = naechste($tokens, $i + 1);
        $rechts = strtolower($tokens[naechste($tokens, $k + 1)]->text ?? '');
        if (($tokens[$k]->text ?? '') !== '=') {
            $gelesen[$t->text] = true;
        } elseif ($rechts === 'true') {
            $wahr[$t->text] = true;
        }
        if (in_array($tokens[$k]->text ?? '', ['===', '!=='], true) && $rechts === 'null') {
            $auf_null[$t->text] = true;
        }
    }
}
$merker = array_intersect_key($wahr, $gelesen);

$faenge = [];
foreach ($tokens as $i => $t) {
    if ($t->id !== T_TRY) {
        continue;
    }
    $auf = naechste($tokens, $i + 1);
    $zu = ende_block($tokens, $auf);
    $db = false;
    for ($k = $auf; $k <= $zu; $k++) {
        $db = $db || ($tokens[$k]->id === T_STRING && in_array(strtolower($tokens[$k]->text), DATENBANK, true));
    }
    $k = naechste($tokens, $zu + 1);
    while (isset($tokens[$k]) && $tokens[$k]->id === T_CATCH) {
        $zeile = $tokens[$k]->line;
        $arten = [];
        $sagt = $merker;
        for (; isset($tokens[$k]) && $tokens[$k]->text !== '{'; $k++) {
            if ($tokens[$k]->id === T_VARIABLE) {
                $sagt[$tokens[$k]->text] = true;
            }
            if (in_array($tokens[$k]->id, [T_STRING, T_NAME_QUALIFIED, T_NAME_FULLY_QUALIFIED], true)) {
                $teile = explode('\\', $tokens[$k]->text);
                $arten[] = end($teile);
            }
        }
        $zu = ende_block($tokens, $k);
        $laut = false;
        $ziel = '';
        for (; $k <= $zu; $k++) {
            $s = $tokens[$k];
            if ($s->id === T_VARIABLE && ($tokens[naechste($tokens, $k + 1)]->text ?? '') === '=') {
                $ziel = $s->text;
            }
            $laut = $laut || in_array($s->id, [T_THROW, T_EXIT, T_ECHO, T_PRINT, T_OPEN_TAG_WITH_ECHO], true)
                || ($s->id === T_VARIABLE && isset($sagt[$s->text]))
                || (strtolower($s->text) === 'null' && isset($auf_null[$ziel]))
                || ($s->id === T_STRING && in_array(strtolower($s->text), LAUT, true))
                || (in_array($s->id, [T_CONSTANT_ENCAPSED_STRING, T_ENCAPSED_AND_WHITESPACE, T_INLINE_HTML], true)
                    && preg_match('/\pL{3}/u', $s->text) === 1);
        }
        $faenge[] = ['zeile' => $zeile, 'arten' => $arten, 'laut' => $laut, 'datenbank' => $db];
        $k = naechste($tokens, $zu + 1);
    }
}

echo json_encode(['fehler' => $fehler, 'anweisungen' => $anweisungen, 'zeilen' => implode('', $zeilen),
    'ketten' => $ketten, 'maske' => $maske, 'faenge' => $faenge],
    JSON_UNESCAPED_UNICODE | JSON_INVALID_UTF8_SUBSTITUTE), "\n";
