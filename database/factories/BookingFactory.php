<?php

namespace Database\Factories;

use App\Enums\BookingStatus;
use App\Models\Booking;
use App\Models\Room;
use App\Models\User;
use Carbon\CarbonImmutable;
use Illuminate\Database\Eloquent\Factories\Factory;

/**
 * @extends Factory<Booking>
 */
class BookingFactory extends Factory
{
    public function definition(): array
    {
        $startsAt = CarbonImmutable::now()
            ->addDays($this->faker->numberBetween(2, 10))
            ->setTime($this->faker->numberBetween(9, 19), 0);

        return [
            'room_id' => Room::factory(),
            'user_id' => User::factory(),
            'starts_at' => $startsAt,
            'ends_at' => $startsAt->addHour(),
            'status' => BookingStatus::Confirmed,
            'total_price_cents' => 15000,
            'notes' => null,
        ];
    }

    public function cancelled(): static
    {
        return $this->state(fn (): array => ['status' => BookingStatus::Cancelled]);
    }

    public function completed(): static
    {
        return $this->state(fn (): array => ['status' => BookingStatus::Completed]);
    }
}
