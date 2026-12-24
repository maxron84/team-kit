<?php
declare(strict_types=1);

// Die Farbe eines Steins.
enum Farbe: string
{
    case Schwarz = 'S';
    case Weiss = 'W';

    public function gegner(): self
    {
        return $this === self::Schwarz ? self::Weiss : self::Schwarz;
    }

    public function anzeige(): string
    {
        return match ($this) {
            self::Schwarz => 'Schwarz',
            self::Weiss => 'Weiß',
        };
    }

    public static function ausZeichen(string $zeichen): self
    {
        return self::tryFrom($zeichen) ?? throw new InvalidArgumentException("Unbekannte Farbe: {$zeichen}");
    }
}
