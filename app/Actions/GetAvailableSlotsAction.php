<?php

namespace App\Actions;

use App\Models\Room;
use Carbon\CarbonImmutable;

final class GetAvailableSlotsAction
{
    public function __construct(
        private readonly CheckSlotAvailabilityAction $checkAvailability,
    ) {}

    /**
     * @return list<CarbonImmutable>
     */
    public function execute(Room $room, CarbonImmutable $day): array
    {
        $slotMinutes = (int) config('booking.slot_minutes', 60);
        $cursor = $day->setTimeFromTimeString($room->opens_at);
        $close = $day->setTimeFromTimeString($room->closes_at);
        $slots = [];

        while (true) {
            $end = $cursor->addMinutes($slotMinutes);

            if ($end->greaterThan($close)) {
                break;
            }

            if ($this->checkAvailability->execute($room, $cursor, $end)) {
                $slots[] = $cursor;
            }

            $cursor = $end;
        }

        return $slots;
    }
}
