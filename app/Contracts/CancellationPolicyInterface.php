<?php

namespace App\Contracts;

use App\Models\Booking;
use Carbon\CarbonImmutable;

interface CancellationPolicyInterface
{
    public function allows(Booking $booking, CarbonImmutable $now): bool;
}
