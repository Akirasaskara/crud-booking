<?php

namespace App\Actions;

use App\Contracts\CancellationPolicyInterface;
use App\Enums\BookingStatus;
use App\Exceptions\CancellationNotAllowedException;
use App\Models\Booking;
use Carbon\CarbonImmutable;
use Illuminate\Support\Facades\DB;

final class CancelBookingAction
{
    public function __construct(
        private readonly CancellationPolicyInterface $policy,
    ) {}

    public function execute(Booking $booking, CarbonImmutable $now): Booking
    {
        if (! $this->policy->allows($booking, $now)) {
            throw new CancellationNotAllowedException('This booking can no longer be cancelled.');
        }

        return DB::transaction(function () use ($booking): Booking {
            $booking->update(['status' => BookingStatus::Cancelled]);

            return $booking->refresh();
        });
    }
}
