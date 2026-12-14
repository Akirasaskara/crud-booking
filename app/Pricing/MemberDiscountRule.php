<?php

namespace App\Pricing;

use App\DTOs\PricingContext;

final class MemberDiscountRule implements PricingRuleInterface
{
    public function __construct(
        private readonly int $discountPercent = 10,
    ) {}

    public function apply(PricingContext $context, int $priceCents): int
    {
        if (! $context->user->is_member) {
            return $priceCents;
        }

        return intdiv($priceCents * (100 - $this->discountPercent), 100);
    }
}
