<?php

namespace App\Policies\Cancellation;

use App\Contracts\CancellationPolicyInterface;
use App\Enums\BookingStatus;
use App\Models\Booking;
use Carbon\CarbonImmutable;

final class StandardCancellationPolicy implements CancellationPolicyInterface
{
    public function __construct(
        private readonly int $noticeHours = 24,
    ) {}

    public function allows(Booking $booking, CarbonImmutable $now): bool
    {
        return $booking->status === BookingStatus::Confirmed
            && $booking->starts_at->greaterThan($now->addHours($this->noticeHours));
    }
}
