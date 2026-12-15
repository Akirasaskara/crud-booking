<?php

namespace App\Actions;

use App\Enums\BookingStatus;
use App\Models\Booking;
use App\Models\Room;
use Carbon\CarbonImmutable;

final class CheckSlotAvailabilityAction
{
    public function execute(
        Room $room,
        CarbonImmutable $startsAt,
        CarbonImmutable $endsAt,
        ?int $ignoreBookingId = null,
    ): bool {
        if (! $room->is_active) {
            return false;
        }

        if (! $this->withinOperatingHours($room, $startsAt, $endsAt)) {
            return false;
        }

        if (! $this->withinBookingWindow($startsAt)) {
            return false;
        }

        return ! $this->overlapsExisting($room, $startsAt, $endsAt, $ignoreBookingId);
    }

    private function withinOperatingHours(
        Room $room,
        CarbonImmutable $startsAt,
        CarbonImmutable $endsAt,
    ): bool {
        return $startsAt->isSameDay($endsAt)
            && $startsAt->format('H:i:s') >= $room->opens_at
            && $endsAt->format('H:i:s') <= $room->closes_at;
    }

    private function withinBookingWindow(CarbonImmutable $startsAt): bool
    {
        $latest = CarbonImmutable::now()->addDays(
            (int) config('booking.max_advance_days', 30),
        );

        return $startsAt->isFuture() && $startsAt->lessThanOrEqualTo($latest);
    }

    private function overlapsExisting(
        Room $room,
        CarbonImmutable $startsAt,
        CarbonImmutable $endsAt,
        ?int $ignoreBookingId,
    ): bool {
        return Booking::query()
            ->where('room_id', $room->id)
            ->where('status', '!=', BookingStatus::Cancelled->value)
            ->when($ignoreBookingId !== null, fn ($query) => $query->whereKeyNot($ignoreBookingId))
            ->where('starts_at', '<', $endsAt)
            ->where('ends_at', '>', $startsAt)
            ->exists();
    }
}
