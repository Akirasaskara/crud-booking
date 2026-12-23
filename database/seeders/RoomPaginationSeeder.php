<?php

namespace Database\Seeders;

use App\Models\Room;
use Illuminate\Database\Seeder;

class RoomPaginationSeeder extends Seeder
{
    public function run(): void
    {
        $capacities = [2, 4, 6, 8, 10, 12, 16, 20, 24, 30];

        for ($i = 1; $i <= 30; $i++) {
            $capacity = $capacities[($i - 1) % count($capacities)];

            Room::query()->updateOrCreate(
                ['name' => sprintf('Demo Room %02d', $i)],
                [
                    'capacity' => $capacity,
                    'hourly_rate_cents' => $capacity * 3000,
                    'opens_at' => '08:00:00',
                    'closes_at' => '22:00:00',
                    'is_active' => $i % 6 !== 0,
                ],
            );
        }
    }
}
