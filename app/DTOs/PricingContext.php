<?php

namespace App\DTOs;

use App\Models\Room;
use App\Models\User;
use Carbon\CarbonImmutable;

final readonly class PricingContext
{
    public function __construct(
        public Room $room,
        public CarbonImmutable $startsAt,
        public CarbonImmutable $endsAt,
        public User $user,
    ) {}
}
