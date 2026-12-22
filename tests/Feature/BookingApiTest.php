<?php

namespace Tests\Feature;

use App\Enums\BookingStatus;
use App\Models\Booking;
use App\Models\Room;
use App\Models\User;
use Carbon\CarbonImmutable;
use Database\Seeders\DatabaseSeeder;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Laravel\Sanctum\Sanctum;
use Tests\TestCase;

class BookingApiTest extends TestCase
{
    use RefreshDatabase;

    public function test_member_can_create_peak_hour_booking_with_calculated_price(): void
    {
        $this->travelTo(CarbonImmutable::parse('2026-12-15 10:00:00'));

        $member = User::factory()->member()->create();
        $room = Room::factory()->create([
            'hourly_rate_cents' => 10000,
            'opens_at' => '08:00:00',
            'closes_at' => '22:00:00',
        ]);

        Sanctum::actingAs($member);

        $this->postJson('/api/bookings', [
            'room_id' => $room->id,
            'starts_at' => '2026-12-16T18:00:00Z',
            'ends_at' => '2026-12-16T19:00:00Z',
            'notes' => 'Evening planning',
        ])->assertCreated()
            ->assertJsonPath('data.room_id', $room->id)
            ->assertJsonPath('data.user_id', $member->id)
            ->assertJsonPath('data.status', BookingStatus::Confirmed->value)
            ->assertJsonPath('data.total_price_cents', 13500)
            ->assertJsonPath('data.notes', 'Evening planning');
    }

    public function test_overlapping_booking_is_rejected_with_422(): void
    {
        $this->travelTo(CarbonImmutable::parse('2026-12-15 10:00:00'));

        $room = Room::factory()->create();
        Booking::factory()->create([
            'room_id' => $room->id,
            'starts_at' => CarbonImmutable::parse('2026-12-16 10:00:00'),
            'ends_at' => CarbonImmutable::parse('2026-12-16 11:00:00'),
            'status' => BookingStatus::Confirmed,
        ]);

        Sanctum::actingAs(User::factory()->create());

        $this->postJson('/api/bookings', [
            'room_id' => $room->id,
            'starts_at' => '2026-12-16T10:30:00Z',
            'ends_at' => '2026-12-16T11:30:00Z',
        ])->assertUnprocessable();
    }

    public function test_outside_operating_hours_and_inactive_room_are_rejected_with_422(): void
    {
        $this->travelTo(CarbonImmutable::parse('2026-12-15 10:00:00'));

        $room = Room::factory()->create([
            'opens_at' => '08:00:00',
            'closes_at' => '22:00:00',
            'is_active' => true,
        ]);
        $inactiveRoom = Room::factory()->create(['is_active' => false]);

        Sanctum::actingAs(User::factory()->create());

        $this->postJson('/api/bookings', [
            'room_id' => $room->id,
            'starts_at' => '2026-12-16T06:00:00Z',
            'ends_at' => '2026-12-16T07:00:00Z',
        ])->assertUnprocessable();

        $this->postJson('/api/bookings', [
            'room_id' => $inactiveRoom->id,
            'starts_at' => '2026-12-16T10:00:00Z',
            'ends_at' => '2026-12-16T11:00:00Z',
        ])->assertUnprocessable();
    }

    public function test_adjacent_slot_is_allowed(): void
    {
        $this->travelTo(CarbonImmutable::parse('2026-12-15 10:00:00'));

        $room = Room::factory()->create();
        Booking::factory()->create([
            'room_id' => $room->id,
            'starts_at' => CarbonImmutable::parse('2026-12-16 10:00:00'),
            'ends_at' => CarbonImmutable::parse('2026-12-16 11:00:00'),
            'status' => BookingStatus::Confirmed,
        ]);

        Sanctum::actingAs(User::factory()->create());

        $this->postJson('/api/bookings', [
            'room_id' => $room->id,
            'starts_at' => '2026-12-16T11:00:00Z',
            'ends_at' => '2026-12-16T12:00:00Z',
        ])->assertCreated()
            ->assertJsonPath('data.status', BookingStatus::Confirmed->value);
    }

    public function test_cancelled_slot_is_reusable(): void
    {
        $this->travelTo(CarbonImmutable::parse('2026-12-15 10:00:00'));

        $room = Room::factory()->create();
        Booking::factory()->cancelled()->create([
            'room_id' => $room->id,
            'starts_at' => CarbonImmutable::parse('2026-12-16 10:00:00'),
            'ends_at' => CarbonImmutable::parse('2026-12-16 11:00:00'),
        ]);

        Sanctum::actingAs(User::factory()->create());

        $this->postJson('/api/bookings', [
            'room_id' => $room->id,
            'starts_at' => '2026-12-16T10:00:00Z',
            'ends_at' => '2026-12-16T11:00:00Z',
        ])->assertCreated();
    }

    public function test_reschedule_ignores_own_booking_slot_and_rejects_other_overlap(): void
    {
        $this->travelTo(CarbonImmutable::parse('2026-12-15 10:00:00'));

        $user = User::factory()->create(['is_member' => false]);
        $room = Room::factory()->create(['hourly_rate_cents' => 10000]);

        $booking = Booking::factory()->create([
            'room_id' => $room->id,
            'user_id' => $user->id,
            'starts_at' => CarbonImmutable::parse('2026-12-16 10:00:00'),
            'ends_at' => CarbonImmutable::parse('2026-12-16 11:00:00'),
            'total_price_cents' => 10000,
        ]);

        Booking::factory()->create([
            'room_id' => $room->id,
            'starts_at' => CarbonImmutable::parse('2026-12-16 14:00:00'),
            'ends_at' => CarbonImmutable::parse('2026-12-16 15:00:00'),
        ]);

        Sanctum::actingAs($user);

        // Overlaps own 10:00-11:00 window and moves into peak hours (18:00-19:00? Wait: test self-overlap 10:30-11:30 first)
        $this->patchJson("/api/bookings/{$booking->id}", [
            'starts_at' => '2026-12-16T10:30:00Z',
            'ends_at' => '2026-12-16T12:00:00Z',
        ])->assertOk()
            ->assertJsonPath('data.total_price_cents', 15000);

        // Overlapping someone else's 14:00-15:00 booking still fails with 422
        $this->patchJson("/api/bookings/{$booking->id}", [
            'starts_at' => '2026-12-16T14:30:00Z',
            'ends_at' => '2026-12-16T15:30:00Z',
        ])->assertUnprocessable();
    }

    public function test_cancellation_respects_notice_window(): void
    {
        $this->travelTo(CarbonImmutable::parse('2026-12-15 10:00:00'));

        $user = User::factory()->create();
        $room = Room::factory()->create();

        $earlyBooking = Booking::factory()->create([
            'room_id' => $room->id,
            'user_id' => $user->id,
            'starts_at' => CarbonImmutable::parse('2026-12-17 11:00:00'),
            'ends_at' => CarbonImmutable::parse('2026-12-17 12:00:00'),
        ]);

        $lateBooking = Booking::factory()->create([
            'room_id' => $room->id,
            'user_id' => $user->id,
            'starts_at' => CarbonImmutable::parse('2026-12-16 09:00:00'),
            'ends_at' => CarbonImmutable::parse('2026-12-16 10:00:00'),
        ]);

        Sanctum::actingAs($user);

        $this->postJson("/api/bookings/{$earlyBooking->id}/cancel")
            ->assertOk()
            ->assertJsonPath('data.status', BookingStatus::Cancelled->value);

        $this->postJson("/api/bookings/{$lateBooking->id}/cancel")
            ->assertUnprocessable();
    }

    public function test_user_cannot_view_reschedule_or_cancel_another_users_booking(): void
    {
        $this->travelTo(CarbonImmutable::parse('2026-12-15 10:00:00'));

        $owner = User::factory()->create();
        $other = User::factory()->create();
        $booking = Booking::factory()->create([
            'user_id' => $owner->id,
            'starts_at' => CarbonImmutable::parse('2026-12-18 10:00:00'),
            'ends_at' => CarbonImmutable::parse('2026-12-18 11:00:00'),
        ]);

        Sanctum::actingAs($other);

        $this->getJson("/api/bookings/{$booking->id}")->assertForbidden();

        $this->patchJson("/api/bookings/{$booking->id}", [
            'starts_at' => '2026-12-18T12:00:00Z',
            'ends_at' => '2026-12-18T13:00:00Z',
        ])->assertForbidden();

        $this->postJson("/api/bookings/{$booking->id}/cancel")->assertForbidden();
    }

    public function test_only_admin_can_complete_finished_confirmed_bookings(): void
    {
        $this->travelTo(CarbonImmutable::parse('2026-12-15 10:00:00'));

        $user = User::factory()->create();
        $admin = User::factory()->admin()->create();
        $room = Room::factory()->create();

        $finished = Booking::factory()->create([
            'room_id' => $room->id,
            'user_id' => $user->id,
            'starts_at' => CarbonImmutable::parse('2026-12-15 08:00:00'),
            'ends_at' => CarbonImmutable::parse('2026-12-15 09:00:00'),
            'status' => BookingStatus::Confirmed,
        ]);

        $upcoming = Booking::factory()->create([
            'room_id' => $room->id,
            'user_id' => $user->id,
            'starts_at' => CarbonImmutable::parse('2026-12-16 10:00:00'),
            'ends_at' => CarbonImmutable::parse('2026-12-16 11:00:00'),
            'status' => BookingStatus::Confirmed,
        ]);

        $cancelled = Booking::factory()->cancelled()->create([
            'room_id' => $room->id,
            'user_id' => $user->id,
            'starts_at' => CarbonImmutable::parse('2026-12-15 08:00:00'),
            'ends_at' => CarbonImmutable::parse('2026-12-15 09:00:00'),
        ]);

        Sanctum::actingAs($user);
        $this->patchJson("/api/bookings/{$finished->id}/complete")->assertForbidden();

        Sanctum::actingAs($admin);
        $this->patchJson("/api/bookings/{$finished->id}/complete")
            ->assertOk()
            ->assertJsonPath('data.status', BookingStatus::Completed->value);

        $this->patchJson("/api/bookings/{$upcoming->id}/complete")->assertUnprocessable();
        $this->patchJson("/api/bookings/{$cancelled->id}/complete")->assertUnprocessable();
    }

    public function test_upcoming_list_is_scoped_to_authenticated_users_future_confirmed_bookings(): void
    {
        $this->travelTo(CarbonImmutable::parse('2026-12-15 10:00:00'));

        $user = User::factory()->create();
        $other = User::factory()->create();
        $room = Room::factory()->create();

        $second = Booking::factory()->create([
            'room_id' => $room->id,
            'user_id' => $user->id,
            'starts_at' => CarbonImmutable::parse('2026-12-18 10:00:00'),
            'ends_at' => CarbonImmutable::parse('2026-12-18 11:00:00'),
            'status' => BookingStatus::Confirmed,
        ]);

        $first = Booking::factory()->create([
            'room_id' => $room->id,
            'user_id' => $user->id,
            'starts_at' => CarbonImmutable::parse('2026-12-16 10:00:00'),
            'ends_at' => CarbonImmutable::parse('2026-12-16 11:00:00'),
            'status' => BookingStatus::Confirmed,
        ]);

        // Past confirmed
        Booking::factory()->create([
            'room_id' => $room->id,
            'user_id' => $user->id,
            'starts_at' => CarbonImmutable::parse('2026-12-14 10:00:00'),
            'ends_at' => CarbonImmutable::parse('2026-12-14 11:00:00'),
            'status' => BookingStatus::Confirmed,
        ]);

        // Future cancelled
        Booking::factory()->cancelled()->create([
            'room_id' => $room->id,
            'user_id' => $user->id,
            'starts_at' => CarbonImmutable::parse('2026-12-17 10:00:00'),
            'ends_at' => CarbonImmutable::parse('2026-12-17 11:00:00'),
        ]);

        // Future completed
        Booking::factory()->completed()->create([
            'room_id' => $room->id,
            'user_id' => $user->id,
            'starts_at' => CarbonImmutable::parse('2026-12-19 10:00:00'),
            'ends_at' => CarbonImmutable::parse('2026-12-19 11:00:00'),
        ]);

        // Another user's future confirmed booking
        Booking::factory()->create([
            'room_id' => $room->id,
            'user_id' => $other->id,
            'starts_at' => CarbonImmutable::parse('2026-12-16 12:00:00'),
            'ends_at' => CarbonImmutable::parse('2026-12-16 13:00:00'),
            'status' => BookingStatus::Confirmed,
        ]);

        Sanctum::actingAs($user);

        $this->getJson('/api/bookings/upcoming')
            ->assertOk()
            ->assertJsonCount(2, 'data')
            ->assertJsonPath('data.0.id', $first->id)
            ->assertJsonPath('data.1.id', $second->id);
    }

    public function test_database_seeder_is_idempotent_and_seeds_demo_bookings(): void
    {
        $this->seed(DatabaseSeeder::class);
        $this->seed(DatabaseSeeder::class);

        $this->assertDatabaseCount('rooms', 3);
        $this->assertDatabaseCount('users', 3);
        $this->assertDatabaseCount('bookings', 6);
    }

    public function test_bookings_index_supports_status_filter_and_pagination(): void
    {
        $user = User::factory()->create();
        $room = Room::factory()->create();

        Booking::factory()->count(2)->create([
            'room_id' => $room->id,
            'user_id' => $user->id,
            'status' => BookingStatus::Confirmed,
        ]);

        $cancelled = Booking::factory()->cancelled()->create([
            'room_id' => $room->id,
            'user_id' => $user->id,
        ]);

        Sanctum::actingAs($user);

        $this->getJson('/api/bookings?status=cancelled&per_page=10')
            ->assertOk()
            ->assertJsonCount(1, 'data')
            ->assertJsonPath('data.0.id', $cancelled->id)
            ->assertJsonPath('meta.total', 1);

        $this->getJson('/api/bookings?per_page=2')
            ->assertOk()
            ->assertJsonCount(2, 'data')
            ->assertJsonPath('meta.total', 3)
            ->assertJsonPath('meta.last_page', 2);

        $this->getJson('/api/bookings?status=invalid')
            ->assertUnprocessable()
            ->assertJsonValidationErrors(['status']);
    }
}
