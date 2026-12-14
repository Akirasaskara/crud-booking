<?php

namespace App\Actions;

use App\Enums\BookingStatus;
use App\Exceptions\BookingNotModifiableException;
use App\Models\Booking;
use Carbon\CarbonImmutable;

final class CompleteBookingAction
{
    public function execute(Booking $booking, CarbonImmutable $now): Booking
    {
        if ($booking->status !== BookingStatus::Confirmed || $booking->ends_at->greaterThan($now)) {
            throw new BookingNotModifiableException('Only finished confirmed bookings can be completed.');
        }

        $booking->update(['status' => BookingStatus::Completed]);

        return $booking->refresh();
    }
}
