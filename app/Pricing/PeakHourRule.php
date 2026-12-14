<?php

namespace App\Pricing;

use App\DTOs\PricingContext;

final class PeakHourRule implements PricingRuleInterface
{
    public function __construct(
        private readonly int $startHour = 18,
        private readonly int $endHour = 22,
        private readonly int $multiplierPercent = 150,
    ) {}

    public function apply(PricingContext $context, int $priceCents): int
    {
        $hour = (int) $context->startsAt->format('G');

        if ($hour < $this->startHour || $hour >= $this->endHour) {
            return $priceCents;
        }

        return intdiv($priceCents * $this->multiplierPercent, 100);
    }
}
