<?php

namespace App\Providers;

use App\Actions\CalculateBookingPriceAction;
use App\Contracts\CancellationPolicyInterface;
use App\Policies\Cancellation\StandardCancellationPolicy;
use App\Pricing\MemberDiscountRule;
use App\Pricing\PeakHourRule;
use Illuminate\Contracts\Foundation\Application;
use Illuminate\Support\ServiceProvider;

class BookingServiceProvider extends ServiceProvider
{
    public function register(): void
    {
        $this->app->singleton(CancellationPolicyInterface::class, fn (): StandardCancellationPolicy => new StandardCancellationPolicy(
            noticeHours: (int) config('booking.cancellation_notice_hours', 24),
        ));

        $this->app->singleton(PeakHourRule::class, fn (): PeakHourRule => new PeakHourRule(
            startHour: (int) config('booking.peak_start_hour', 18),
            endHour: (int) config('booking.peak_end_hour', 22),
            multiplierPercent: (int) config('booking.peak_multiplier_percent', 150),
        ));

        $this->app->singleton(MemberDiscountRule::class, fn (): MemberDiscountRule => new MemberDiscountRule(
            discountPercent: (int) config('booking.member_discount_percent', 10),
        ));

        $this->app->bind(CalculateBookingPriceAction::class, fn (Application $app): CalculateBookingPriceAction => new CalculateBookingPriceAction([
            $app->make(PeakHourRule::class),
            $app->make(MemberDiscountRule::class),
        ]));
    }
}
