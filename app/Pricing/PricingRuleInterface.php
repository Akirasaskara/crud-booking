<?php

namespace App\Pricing;

use App\DTOs\PricingContext;

interface PricingRuleInterface
{
    public function apply(PricingContext $context, int $priceCents): int;
}
