<?php
declare(strict_types=1);

// Ein Konto in Cent mit dem Verlauf seiner Buchungen.
final class Konto
{
    private array $verlauf = [];

    public function __construct(private string $inhaber, private int $stand = 0)
    {
        if (trim($inhaber) === '') {
            throw new InvalidArgumentException('Ein Konto braucht einen Inhaber.');
        }
        if ($stand < 0) {
            throw new InvalidArgumentException('Der Stand ist nicht negativ.');
        }
    }

    public function einzahlen(int $cent): void
    {
        if ($cent <= 0) {
            throw new InvalidArgumentException('Eine Einzahlung ist größer als 0.');
        }
        $this->stand += $cent;
        $this->verlauf[] = '+' . $cent;
    }

    public function abheben(int $cent): void
    {
        if ($cent <= 0) {
            throw new InvalidArgumentException('Eine Abhebung ist größer als 0.');
        }
        if ($cent > $this->stand) {
            throw new DomainException("Nicht genug Guthaben: {$this->stand} Cent, verlangt {$cent} Cent");
        }
        $this->stand -= $cent;
        $this->verlauf[] = '-' . $cent;
    }

    public function stand(): int
    {
        return $this->stand;
    }

    public function inhaber(): string
    {
        return $this->inhaber;
    }

    public function verlauf(): array
    {
        return $this->verlauf;
    }
}
