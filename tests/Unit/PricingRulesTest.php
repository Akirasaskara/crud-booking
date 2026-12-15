<?php

namespace Tests\Unit;

use App\Actions\CalculateBookingPriceAction;
use App\DTOs\PricingContext;
use App\Models\Room;
use App\Models\User;
use App\Pricing\MemberDiscountRule;
use App\Pricing\PeakHourRule;
use Carbon\CarbonImmutable;
use PHPUnit\Framework\TestCase;

class PricingRulesTest extends TestCase
{
    public function test_peak_hour_rule_applies_only_within_inclusive_start_and_exclusive_end(): void
    {
        $rule = new PeakHourRule(startHour: 18, endHour: 22, multiplierPercent: 150);

        $offPeakBefore = $this->makeContext('2026-12-16 17:00:00', '2026-12-16 18:00:00');
        $peakStart = $this->makeContext('2026-12-16 18:00:00', '2026-12-16 19:00:00');
        $peakEndExclusive = $this->makeContext('2026-12-16 22:00:00', '2026-12-16 23:00:00');

        $this->assertSame(10000, $rule->apply($offPeakBefore, 10000));
        $this->assertSame(15000, $rule->apply($peakStart, 10000));
        $this->assertSame(10000, $rule->apply($peakEndExclusive, 10000));
    }

    public function test_member_discount_rule_discounts_only_members(): void
    {
        $rule = new MemberDiscountRule(discountPercent: 10);

        $nonMember = $this->makeContext('2026-12-16 10:00:00', '2026-12-16 11:00:00', isMember: false);
        $member = $this->makeContext('2026-12-16 10:00:00', '2026-12-16 11:00:00', isMember: true);

        $this->assertSame(10000, $rule->apply($nonMember, 10000));
        $this->assertSame(9000, $rule->apply($member, 10000));
    }

    public function test_calculate_booking_price_action_calculates_base_duration_and_rule_composition_order(): void
    {
        $action = new CalculateBookingPriceAction([
            new PeakHourRule(18, 22, 150),
            new MemberDiscountRule(10),
        ]);

        // 1h off-peak non-member
        $this->assertSame(10000, $action->execute($this->makeContext('2026-12-16 10:00:00', '2026-12-16 11:00:00')));

        // 90m off-peak non-member
        $this->assertSame(15000, $action->execute($this->makeContext('2026-12-16 10:00:00', '2026-12-16 11:30:00')));

        // 1h peak + member: intdiv(intdiv(10000 * 150, 100) * 90, 100) = 13500
        $this->assertSame(13500, $action->execute($this->makeContext('2026-12-16 18:00:00', '2026-12-16 19:00:00', isMember: true)));

        // Order sensitivity with integer truncation: rate=101 -> peak first = intdiv(101*150,100)=151 -> member = intdiv(151*90,100)=135
        // vs member first = intdiv(101*90,100)=90 -> peak = intdiv(90*150,100)=135... use rate=105 -> 157*90/100=141 vs 94*150/100=141... use rate=103:
        // peak first: intdiv(103*150,100)=154 -> intdiv(154*90,100)=138
        // member first: intdiv(103*90,100)=92 -> intdiv(92*150,100)=138... rate=102:
        // peak first: intdiv(102*150,100)=153 -> intdiv(153*90,100)=137
        // member first: intdiv(102*90,100)=91 -> intdiv(91*150,100)=136
        $peakFirst = new CalculateBookingPriceAction([new PeakHourRule(18, 22, 150), new MemberDiscountRule(10)]);
        $memberFirst = new CalculateBookingPriceAction([new MemberDiscountRule(10), new PeakHourRule(18, 22, 150)]);
        $context = $this->makeContext('2026-12-16 18:00:00', '2026-12-16 19:00:00', isMember: true, hourlyRateCents: 102);

        $this->assertSame(137, $peakFirst->execute($context));
        $this->assertSame(136, $memberFirst->execute($context));
    }

    private function makeContext(
        string $startsAt,
        string $endsAt,
        bool $isMember = false,
        int $hourlyRateCents = 10000,
    ): PricingContext {
        $room = new Room(['hourly_rate_cents' => $hourlyRateCents]);
        $user = new User(['is_member' => $isMember]);

        return new PricingContext(
            room: $room,
            startsAt: CarbonImmutable::parse($startsAt),
            endsAt: CarbonImmutable::parse($endsAt),
            user: $user,
        );
    }
}
