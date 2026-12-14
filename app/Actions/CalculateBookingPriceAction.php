<?php

namespace App\Actions;

use App\DTOs\PricingContext;
use App\Pricing\PricingRuleInterface;

final class CalculateBookingPriceAction
{
    /**
     * @param  iterable<PricingRuleInterface>  $rules
     */
    public function __construct(
        private readonly iterable $rules,
    ) {}

    public function execute(PricingContext $context): int
    {
        $price = $this->basePrice($context);

        foreach ($this->rules as $rule) {
            $price = $rule->apply($context, $price);
        }

        return $price;
    }

    private function basePrice(PricingContext $context): int
    {
        $minutes = (int) $context->startsAt->diffInMinutes($context->endsAt);

        return intdiv($minutes * $context->room->hourly_rate_cents, 60);
    }
}
