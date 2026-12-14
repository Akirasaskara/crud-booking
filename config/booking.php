<?php

return [
    'max_advance_days' => (int) env('BOOKING_MAX_ADVANCE_DAYS', 30),
    'cancellation_notice_hours' => (int) env('BOOKING_CANCELLATION_NOTICE_HOURS', 24),
    'slot_minutes' => (int) env('BOOKING_SLOT_MINUTES', 60),
    'peak_start_hour' => (int) env('BOOKING_PEAK_START_HOUR', 18),
    'peak_end_hour' => (int) env('BOOKING_PEAK_END_HOUR', 22),
    'peak_multiplier_percent' => (int) env('BOOKING_PEAK_MULTIPLIER_PERCENT', 150),
    'member_discount_percent' => (int) env('BOOKING_MEMBER_DISCOUNT_PERCENT', 10),
];
