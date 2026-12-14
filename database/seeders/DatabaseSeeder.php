<?php

namespace Database\Seeders;

use App\Models\Room;
use App\Models\User;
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
        Room::factory()->create([
            'name' => 'Focus Room',
            'capacity' => 4,
            'hourly_rate_cents' => 15000,
        ]);

        Room::factory()->create([
            'name' => 'Team Room',
            'capacity' => 10,
            'hourly_rate_cents' => 30000,
        ]);

        Room::factory()->create([
            'name' => 'Boardroom',
            'capacity' => 16,
            'hourly_rate_cents' => 50000,
        ]);

        User::factory()->create([
            'name' => 'Test User',
            'email' => 'test@example.com',
        ]);
    }
}
