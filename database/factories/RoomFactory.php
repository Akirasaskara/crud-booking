<?php

namespace Database\Factories;

use App\Models\Room;
use Illuminate\Database\Eloquent\Factories\Factory;

/**
 * @extends Factory<Room>
 */
class RoomFactory extends Factory
{
    public function definition(): array
    {
        return [
            'name' => 'Room '.$this->faker->unique()->bothify('###'),
            'capacity' => $this->faker->numberBetween(2, 20),
            'hourly_rate_cents' => $this->faker->numberBetween(50, 300) * 100,
            'opens_at' => '08:00:00',
            'closes_at' => '22:00:00',
            'is_active' => true,
        ];
    }
}
