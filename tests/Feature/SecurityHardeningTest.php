<?php

namespace Tests\Feature;

use App\Models\User;
use Carbon\CarbonImmutable;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Laravel\Sanctum\Sanctum;
use Tests\TestCase;

class SecurityHardeningTest extends TestCase
{
    use RefreshDatabase;

    public function test_api_responses_include_security_headers(): void
    {
        Sanctum::actingAs(User::factory()->create());

        $this->getJson('/api/me')
            ->assertOk()
            ->assertHeader('X-Content-Type-Options', 'nosniff')
            ->assertHeader('X-Frame-Options', 'DENY')
            ->assertHeader('Referrer-Policy', 'no-referrer');
    }

    public function test_register_sanitizes_html_from_name(): void
    {
        $this->postJson('/api/register', [
            'name' => '  <script>alert(1)</script>Akira  ',
            'email' => '  akira@example.com  ',
            'password' => 'password123',
            'password_confirmation' => 'password123',
        ])->assertCreated()
            ->assertJsonPath('user.name', 'alert(1)Akira')
            ->assertJsonPath('user.email', 'akira@example.com');
    }

    public function test_booking_and_room_requests_sanitize_html_tags(): void
    {
        $this->travelTo(CarbonImmutable::parse('2026-12-23 10:00:00'));

        Sanctum::actingAs(User::factory()->admin()->create());

        $roomId = $this->postJson('/api/rooms', [
            'name' => ' <b>Boardroom</b> ',
            'capacity' => 10,
            'hourly_rate_cents' => 30000,
            'opens_at' => '08:00:00',
            'closes_at' => '22:00:00',
        ])->assertCreated()
            ->assertJsonPath('data.name', 'Boardroom')
            ->json('data.id');

        $this->patchJson("/api/rooms/{$roomId}", [
            'name' => '<i>Executive Room</i>',
        ])->assertOk()
            ->assertJsonPath('data.name', 'Executive Room');

        $this->postJson('/api/bookings', [
            'room_id' => $roomId,
            'starts_at' => '2026-12-24T10:00:00Z',
            'ends_at' => '2026-12-24T11:00:00Z',
            'notes' => '  <img src=x onerror=alert(1)>Weekly sync  ',
        ])->assertCreated()
            ->assertJsonPath('data.notes', 'Weekly sync');
    }

    public function test_authenticated_api_endpoints_are_rate_limited(): void
    {
        Sanctum::actingAs(User::factory()->create());

        for ($attempt = 0; $attempt < 60; $attempt++) {
            $this->getJson('/api/me')->assertOk();
        }

        $this->getJson('/api/me')->assertTooManyRequests();
    }

    public function test_logout_all_revokes_all_user_tokens(): void
    {
        $user = User::factory()->create();
        $firstToken = $user->createToken('device-1')->plainTextToken;
        $secondToken = $user->createToken('device-2')->plainTextToken;

        $this->withToken($firstToken)
            ->postJson('/api/logout-all')
            ->assertOk()
            ->assertJson(['message' => 'Logged out from all devices.']);

        $this->assertDatabaseCount('personal_access_tokens', 0);

        app('auth')->forgetGuards();

        $this->withToken($secondToken)
            ->getJson('/api/me')
            ->assertUnauthorized();
    }

    public function test_expired_sanctum_token_is_rejected(): void
    {
        $user = User::factory()->create();
        $token = $user->createToken('expiring-device')->plainTextToken;

        $this->travelTo(CarbonImmutable::now()->addMinutes((int) config('sanctum.expiration') + 1));

        $this->withToken($token)
            ->getJson('/api/me')
            ->assertUnauthorized();
    }
}
