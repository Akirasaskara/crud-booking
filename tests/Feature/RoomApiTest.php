<?php

namespace Tests\Feature;

use App\Enums\BookingStatus;
use App\Models\Booking;
use App\Models\Room;
use App\Models\User;
use Carbon\CarbonImmutable;
use Database\Seeders\RoomPaginationSeeder;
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

    public function test_non_admin_cannot_create_update_or_delete_rooms(): void
    {
        $room = Room::factory()->create();
        Sanctum::actingAs(User::factory()->create());

        $this->postJson('/api/rooms', [
            'name' => 'Forbidden Room',
            'capacity' => 6,
            'hourly_rate_cents' => 20000,
            'opens_at' => '08:00:00',
            'closes_at' => '20:00:00',
        ])->assertForbidden();

        $this->patchJson("/api/rooms/{$room->id}", ['name' => 'Updated'])->assertForbidden();
        $this->deleteJson("/api/rooms/{$room->id}")->assertForbidden();
    }

    public function test_admin_can_create_update_and_delete_room_without_bookings(): void
    {
        Sanctum::actingAs(User::factory()->admin()->create());

        $createResponse = $this->postJson('/api/rooms', [
            'name' => 'Podcast Studio',
            'capacity' => 4,
            'hourly_rate_cents' => 25000,
            'opens_at' => '09:00:00',
            'closes_at' => '21:00:00',
            'is_active' => true,
        ])->assertCreated()
            ->assertJsonPath('data.name', 'Podcast Studio')
            ->assertJsonPath('data.hourly_rate_cents', 25000);

        $roomId = $createResponse->json('data.id');

        $this->patchJson("/api/rooms/{$roomId}", [
            'name' => 'Podcast Studio Pro',
            'capacity' => 6,
        ])->assertOk()
            ->assertJsonPath('data.name', 'Podcast Studio Pro')
            ->assertJsonPath('data.capacity', 6);

        $this->deleteJson("/api/rooms/{$roomId}")
            ->assertOk()
            ->assertJson(['message' => 'Room deleted.']);

        $this->assertDatabaseMissing('rooms', ['id' => $roomId]);
    }

    public function test_admin_cannot_delete_room_with_existing_bookings(): void
    {
        Sanctum::actingAs(User::factory()->admin()->create());

        $room = Room::factory()->create();
        Booking::factory()->create(['room_id' => $room->id]);

        $this->deleteJson("/api/rooms/{$room->id}")
            ->assertUnprocessable()
            ->assertJson(['message' => 'Room cannot be deleted because it has existing bookings.']);

        $this->assertDatabaseHas('rooms', ['id' => $room->id]);
    }

    public function test_rooms_index_supports_filtering_and_pagination(): void
    {
        Room::factory()->create(['capacity' => 4, 'is_active' => true]);
        $large = Room::factory()->create(['capacity' => 12, 'is_active' => true]);
        $inactive = Room::factory()->create(['capacity' => 16, 'is_active' => false]);

        Sanctum::actingAs(User::factory()->create());

        $this->getJson('/api/rooms?min_capacity=10&include_inactive=1&per_page=1')
            ->assertOk()
            ->assertJsonCount(1, 'data')
            ->assertJsonPath('data.0.id', $large->id)
            ->assertJsonPath('meta.total', 1);

        Sanctum::actingAs(User::factory()->admin()->create());

        $this->getJson('/api/rooms?min_capacity=10&include_inactive=1&per_page=10')
            ->assertOk()
            ->assertJsonCount(2, 'data')
            ->assertJsonPath('data.0.id', $large->id)
            ->assertJsonPath('data.1.id', $inactive->id);
    }

    public function test_room_pagination_seeder_is_idempotent_and_supports_pagination_and_filters(): void
    {
        $this->seed(RoomPaginationSeeder::class);
        $this->seed(RoomPaginationSeeder::class);

        $this->assertDatabaseCount('rooms', 30);

        Sanctum::actingAs(User::factory()->create());

        // 25 active rooms total (5 inactive: 6, 12, 18, 24, 30)
        $this->getJson('/api/rooms?per_page=10')
            ->assertOk()
            ->assertJsonCount(10, 'data')
            ->assertJsonPath('meta.total', 25)
            ->assertJsonPath('meta.last_page', 3);

        Sanctum::actingAs(User::factory()->admin()->create());

        $this->getJson('/api/rooms?include_inactive=1&per_page=15')
            ->assertOk()
            ->assertJsonCount(15, 'data')
            ->assertJsonPath('meta.total', 30)
            ->assertJsonPath('meta.last_page', 2);
    }
}
