<?php

namespace App\Actions;

use App\DTOs\BookingData;
use App\DTOs\PricingContext;
use App\Enums\BookingStatus;
use App\Exceptions\SlotUnavailableException;
use App\Models\Booking;
use App\Models\Room;
use App\Models\User;
use Illuminate\Support\Facades\DB;

final class CreateBookingAction
{
    public function __construct(
        private readonly CheckSlotAvailabilityAction $checkAvailability,
        private readonly CalculateBookingPriceAction $calculatePrice,
    ) {}

    public function execute(BookingData $data, User $user): Booking
    {
        return DB::transaction(function () use ($data, $user): Booking {
            // shortcut: SQLite ignores lockForUpdate(); on Postgres add EXCLUDE USING gist for schema-level safety.
            $room = Room::query()->lockForUpdate()->findOrFail($data->roomId);

            if (! $this->checkAvailability->execute($room, $data->startsAt, $data->endsAt)) {
                throw new SlotUnavailableException('The room is not available for the requested slot.');
            }

            $price = $this->calculatePrice->execute(
                new PricingContext($room, $data->startsAt, $data->endsAt, $user),
            );

            return $room->bookings()->create([
                'user_id' => $user->id,
                'starts_at' => $data->startsAt,
                'ends_at' => $data->endsAt,
                'status' => BookingStatus::Confirmed,
                'total_price_cents' => $price,
                'notes' => $data->notes,
            ]);
        });
    }
}
