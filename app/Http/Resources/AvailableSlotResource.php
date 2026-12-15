<?php

namespace App\Http\Resources;

use Carbon\CarbonImmutable;
use Illuminate\Http\Request;
use Illuminate\Http\Resources\Json\JsonResource;

/**
 * @property CarbonImmutable $resource
 */
class AvailableSlotResource extends JsonResource
{
    /**
     * @return array<string, string>
     */
    public function toArray(Request $request): array
    {
        $slotMinutes = (int) config('booking.slot_minutes', 60);

        return [
            'starts_at' => $this->resource->toIso8601String(),
            'ends_at' => $this->resource->addMinutes($slotMinutes)->toIso8601String(),
        ];
    }
}
