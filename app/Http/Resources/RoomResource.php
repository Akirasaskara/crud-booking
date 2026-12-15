<?php

namespace App\Http\Resources;

use App\Models\Room;
use Illuminate\Http\Request;
use Illuminate\Http\Resources\Json\JsonResource;

/**
 * @mixin Room
 */
class RoomResource extends JsonResource
{
    /**
     * @return array<string, mixed>
     */
    public function toArray(Request $request): array
    {
        return [
            'id' => $this->id,
            'name' => $this->name,
            'capacity' => $this->capacity,
            'hourly_rate_cents' => $this->hourly_rate_cents,
            'opens_at' => $this->opens_at,
            'closes_at' => $this->closes_at,
            'is_active' => $this->is_active,
        ];
    }
}
