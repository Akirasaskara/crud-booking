<?php

namespace Tests\Unit;

use App\Actions\GetAvailableSlotsAction;
use App\Enums\BookingStatus;
use App\Models\Booking;
use App\Models\Room;
use Carbon\CarbonImmutable;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;

class AvailableSlotsTest extends TestCase
{
    use RefreshDatabase;

    public function test_slot_generation_respects_operating_window_and_excludes_trailing_remainder(): void
    {
        $this->travelTo(CarbonImmutable::parse('2026-12-15 10:00:00'));

        $room = Room::factory()->create([
            'opens_at' => '08:00:00',
            'closes_at' => '10:30:00',
        ]);

        $slots = app(GetAvailableSlotsAction::class)
            ->execute($room, CarbonImmutable::parse('2026-12-16')->startOfDay());

        $formatted = array_map(fn (CarbonImmutable $slot): string => $slot->format('H:i'), $slots);

        $this->assertSame(['08:00', '09:00'], $formatted);
    }

    public function test_slot_generation_excludes_confirmed_bookings_and_past_slots_but_includes_cancelled(): void
    {
        $this->travelTo(CarbonImmutable::parse('2026-12-15 09:30:00'));

        $room = Room::factory()->create([
            'opens_at' => '08:00:00',
            'closes_at' => '13:00:00',
        ]);

        Booking::factory()->create([
            'room_id' => $room->id,
            'starts_at' => CarbonImmutable::parse('2026-12-15 10:00:00'),
            'ends_at' => CarbonImmutable::parse('2026-12-15 11:00:00'),
            'status' => BookingStatus::Confirmed,
        ]);

        Booking::factory()->cancelled()->create([
            'room_id' => $room->id,
            'starts_at' => CarbonImmutable::parse('2026-12-15 11:00:00'),
            'ends_at' => CarbonImmutable::parse('2026-12-15 12:00:00'),
        ]);

        $slots = app(GetAvailableSlotsAction::class)
            ->execute($room, CarbonImmutable::parse('2026-12-15')->startOfDay());

        $formatted = array_map(fn (CarbonImmutable $slot): string => $slot->format('H:i'), $slots);

        $this->assertSame(['11:00', '12:00'], $formatted);
    }

    public function test_inactive_room_returns_no_available_slots(): void
    {
        $this->travelTo(CarbonImmutable::parse('2026-12-15 10:00:00'));

        $room = Room::factory()->create(['is_active' => false]);

        $slots = app(GetAvailableSlotsAction::class)
            ->execute($room, CarbonImmutable::parse('2026-12-16')->startOfDay());

        $this->assertSame([], $slots);
    }
}
