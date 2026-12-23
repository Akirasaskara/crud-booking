<?php

namespace Database\Seeders;

use App\Enums\BookingStatus;
use App\Models\Booking;
use App\Models\Room;
use App\Models\User;
use Carbon\CarbonImmutable;
use Illuminate\Database\Seeder;

class BookingSeeder extends Seeder
{
    public function run(): void
    {
        $focusRoom = Room::query()->where('name', 'Focus Room')->firstOrFail();
        $teamRoom = Room::query()->where('name', 'Team Room')->firstOrFail();
        $boardroom = Room::query()->where('name', 'Boardroom')->firstOrFail();

        $testUser = User::query()->where('email', 'test@example.com')->firstOrFail();
        $memberUser = User::query()->where('email', 'member@example.com')->firstOrFail();

        $today = CarbonImmutable::today();

        $bookings = [
            [
                'room_id' => $focusRoom->id,
                'user_id' => $testUser->id,
                'starts_at' => $today->addDays(3)->setTime(10, 0),
                'ends_at' => $today->addDays(3)->setTime(11, 0),
                'status' => BookingStatus::Confirmed,
                'total_price_cents' => 15000,
                'notes' => 'Upcoming confirmed booking (cancel/reschedule eligible)',
            ],
            [
                'room_id' => $teamRoom->id,
                'user_id' => $testUser->id,
                'starts_at' => $today->addDay()->setTime(9, 0),
                'ends_at' => $today->addDay()->setTime(10, 0),
                'status' => BookingStatus::Confirmed,
                'total_price_cents' => 30000,
                'notes' => 'Near-term confirmed booking (late-cancel test)',
            ],
            [
                'room_id' => $boardroom->id,
                'user_id' => $memberUser->id,
                'starts_at' => $today->addDays(4)->setTime(18, 0),
                'ends_at' => $today->addDays(4)->setTime(19, 0),
                'status' => BookingStatus::Confirmed,
                'total_price_cents' => 67500,
                'notes' => 'Peak-hour member booking (150% peak + 10% member discount)',
            ],
            [
                'room_id' => $focusRoom->id,
                'user_id' => $testUser->id,
                'starts_at' => $today->addDays(3)->setTime(13, 0),
                'ends_at' => $today->addDays(3)->setTime(14, 0),
                'status' => BookingStatus::Cancelled,
                'total_price_cents' => 15000,
                'notes' => 'Cancelled booking (slot reusable)',
            ],
            [
                'room_id' => $teamRoom->id,
                'user_id' => $testUser->id,
                'starts_at' => $today->subDay()->setTime(10, 0),
                'ends_at' => $today->subDay()->setTime(11, 0),
                'status' => BookingStatus::Confirmed,
                'total_price_cents' => 30000,
                'notes' => 'Finished confirmed booking (ready for admin complete)',
            ],
            [
                'room_id' => $boardroom->id,
                'user_id' => $memberUser->id,
                'starts_at' => $today->subDays(2)->setTime(14, 0),
                'ends_at' => $today->subDays(2)->setTime(15, 0),
                'status' => BookingStatus::Completed,
                'total_price_cents' => 45000,
                'notes' => 'Completed historical booking',
            ],
        ];

        foreach ($bookings as $booking) {
            Booking::query()->updateOrCreate(
                [
                    'room_id' => $booking['room_id'],
                    'user_id' => $booking['user_id'],
                    'starts_at' => $booking['starts_at'],
                ],
                [
                    'ends_at' => $booking['ends_at'],
                    'status' => $booking['status'],
                    'total_price_cents' => $booking['total_price_cents'],
                    'notes' => $booking['notes'],
                ],
            );
        }
    }
}
