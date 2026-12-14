<?php

namespace App\Actions;

use App\DTOs\PricingContext;
use App\DTOs\RescheduleData;
use App\Enums\BookingStatus;
use App\Exceptions\BookingNotModifiableException;
use App\Exceptions\SlotUnavailableException;
use App\Models\Booking;
use Carbon\CarbonImmutable;
use Illuminate\Support\Facades\DB;

final class RescheduleBookingAction
{
    public function __construct(
        private readonly CheckSlotAvailabilityAction $checkAvailability,
        private readonly CalculateBookingPriceAction $calculatePrice,
    ) {}

    public function execute(Booking $booking, RescheduleData $data, CarbonImmutable $now): Booking
    {
        if ($booking->status !== BookingStatus::Confirmed || $booking->starts_at->lessThanOrEqualTo($now)) {
            throw new BookingNotModifiableException('Only upcoming confirmed bookings can be rescheduled.');
        }

        if (! $this->checkAvailability->execute(
            $booking->room,
            $data->startsAt,
            $data->endsAt,
            ignoreBookingId: $booking->id,
        )) {
            throw new SlotUnavailableException('The new slot is not available.');
        }

        $price = $this->calculatePrice->execute(
            new PricingContext($booking->room, $data->startsAt, $data->endsAt, $booking->user),
        );

        return DB::transaction(function () use ($booking, $data, $price): Booking {
            $booking->update([
                'starts_at' => $data->startsAt,
                'ends_at' => $data->endsAt,
                'total_price_cents' => $price,
            ]);

            return $booking->refresh();
        });
    }
}
