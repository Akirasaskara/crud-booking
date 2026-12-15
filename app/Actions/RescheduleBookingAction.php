<?php

namespace App\Actions;

use App\DTOs\PricingContext;
use App\DTOs\RescheduleData;
use App\Enums\BookingStatus;
use App\Exceptions\BookingNotModifiableException;
use App\Exceptions\SlotUnavailableException;
use App\Models\Booking;
use App\Models\Room;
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
        return DB::transaction(function () use ($booking, $data, $now): Booking {
            // shortcut: SQLite ignores lockForUpdate(); on Postgres add EXCLUDE USING gist for schema-level safety.
            $room = Room::query()->lockForUpdate()->findOrFail($booking->room_id);
            $booking->refresh();

            if ($booking->status !== BookingStatus::Confirmed || $booking->starts_at->lessThanOrEqualTo($now)) {
                throw new BookingNotModifiableException('Only upcoming confirmed bookings can be rescheduled.');
            }

            if (! $this->checkAvailability->execute(
                $room,
                $data->startsAt,
                $data->endsAt,
                ignoreBookingId: $booking->id,
            )) {
                throw new SlotUnavailableException('The new slot is not available.');
            }

            $price = $this->calculatePrice->execute(
                new PricingContext($room, $data->startsAt, $data->endsAt, $booking->user),
            );

            $booking->update([
                'starts_at' => $data->startsAt,
                'ends_at' => $data->endsAt,
                'total_price_cents' => $price,
            ]);

            return $booking->refresh();
        });
    }
}
