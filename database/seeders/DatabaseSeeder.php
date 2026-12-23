<?php

namespace Database\Seeders;

use App\Models\Room;
use Illuminate\Database\Console\Seeds\WithoutModelEvents;
use Illuminate\Database\Seeder;

class DatabaseSeeder extends Seeder
{
    use WithoutModelEvents;

    /**
     * Seed the application's database.
     */
    public function run(): void
    {
        $rooms = [
            ['name' => 'Focus Room', 'capacity' => 4, 'hourly_rate_cents' => 15000],
            ['name' => 'Team Room', 'capacity' => 10, 'hourly_rate_cents' => 30000],
            ['name' => 'Boardroom', 'capacity' => 16, 'hourly_rate_cents' => 50000],
        ];

        foreach ($rooms as $room) {
            Room::query()->updateOrCreate(
                ['name' => $room['name']],
                [
                    'capacity' => $room['capacity'],
                    'hourly_rate_cents' => $room['hourly_rate_cents'],
                    'opens_at' => '08:00:00',
                    'closes_at' => '22:00:00',
                    'is_active' => true,
                ],
            );
        }

        $this->call([
            AuthUserSeeder::class,
            BookingSeeder::class,
        ]);
    }
}
