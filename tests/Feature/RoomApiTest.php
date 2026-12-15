<?php

namespace Tests\Feature;

use App\Enums\BookingStatus;
use App\Models\Booking;
use App\Models\Room;
use App\Models\User;
use Carbon\CarbonImmutable;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Laravel\Sanctum\Sanctum;
use Tests\TestCase;

class RoomApiTest extends TestCase
{
    use RefreshDatabase;

    public function test_rooms_index_requires_auth_and_returns_only_active_rooms(): void
    {
        $this->getJson('/api/rooms')->assertUnauthorized();

        $active = Room::factory()->create(['name' => 'Active Room', 'is_active' => true]);
        Room::factory()->create(['name' => 'Inactive Room', 'is_active' => false]);

        Sanctum::actingAs(User::factory()->create());

        $this->getJson('/api/rooms')
            ->assertOk()
            ->assertJsonCount(1, 'data')
            ->assertJsonPath('data.0.id', $active->id)
            ->assertJsonPath('data.0.name', 'Active Room');
    }

    public function test_room_detail_returns_room_resource(): void
    {
        $room = Room::factory()->create([
            'name' => 'Boardroom',
            'capacity' => 16,
            'hourly_rate_cents' => 50000,
        ]);

        Sanctum::actingAs(User::factory()->create());

        $this->getJson("/api/rooms/{$room->id}")
            ->assertOk()
            ->assertJsonPath('data.id', $room->id)
            ->assertJsonPath('data.name', 'Boardroom')
            ->assertJsonPath('data.capacity', 16)
            ->assertJsonPath('data.hourly_rate_cents', 50000);
    }

    public function test_available_slots_excludes_confirmed_and_includes_cancelled_bookings(): void
    {
        $this->travelTo(CarbonImmutable::parse('2026-12-15 10:00:00'));

        $room = Room::factory()->create([
            'opens_at' => '09:00:00',
            'closes_at' => '12:00:00',
        ]);

        Booking::factory()->create([
            'room_id' => $room->id,
            'starts_at' => CarbonImmutable::parse('2026-12-16 10:00:00'),
            'ends_at' => CarbonImmutable::parse('2026-12-16 11:00:00'),
            'status' => BookingStatus::Confirmed,
        ]);

        Booking::factory()->cancelled()->create([
            'room_id' => $room->id,
            'starts_at' => CarbonImmutable::parse('2026-12-16 11:00:00'),
            'ends_at' => CarbonImmutable::parse('2026-12-16 12:00:00'),
        ]);

        Sanctum::actingAs(User::factory()->create());

        $response = $this->getJson("/api/rooms/{$room->id}/available-slots?date=2026-12-16")
            ->assertOk()
            ->assertJsonCount(2, 'data');

        $starts = collect($response->json('data'))
            ->map(fn (array $slot): string => CarbonImmutable::parse($slot['starts_at'])->format('H:i'))
            ->all();

        $this->assertSame(['09:00', '11:00'], $starts);
    }

    public function test_available_slots_validates_date_format_and_past_dates(): void
    {
        $this->travelTo(CarbonImmutable::parse('2026-12-15 10:00:00'));

        $room = Room::factory()->create();
        Sanctum::actingAs(User::factory()->create());

        $this->getJson("/api/rooms/{$room->id}/available-slots?date=invalid")
            ->assertUnprocessable()
            ->assertJsonValidationErrors(['date']);

        $this->getJson("/api/rooms/{$room->id}/available-slots?date=2026-12-14")
            ->assertUnprocessable()
            ->assertJsonValidationErrors(['date']);
    }
}
