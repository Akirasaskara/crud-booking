<?php

namespace App\DTOs;

use Carbon\CarbonImmutable;
use Illuminate\Http\Request;

final readonly class BookingData
{
    public function __construct(
        public int $roomId,
        public CarbonImmutable $startsAt,
        public CarbonImmutable $endsAt,
        public ?string $notes = null,
    ) {}

    public static function fromRequest(Request $request): self
    {
        $data = $request->validated();

        return new self(
            roomId: (int) $data['room_id'],
            startsAt: CarbonImmutable::parse($data['starts_at']),
            endsAt: CarbonImmutable::parse($data['ends_at']),
            notes: $data['notes'] ?? null,
        );
    }
}
