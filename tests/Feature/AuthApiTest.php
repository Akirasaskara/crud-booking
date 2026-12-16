<?php

namespace Tests\Feature;

use App\Models\User;
use Database\Seeders\AuthUserSeeder;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;

class AuthApiTest extends TestCase
{
    use RefreshDatabase;

    public function test_user_can_login_and_receive_bearer_token(): void
    {
        $user = User::factory()->member()->create([
            'email' => 'member@example.com',
            'password' => 'password',
        ]);

        $response = $this->postJson('/api/login', [
            'email' => 'member@example.com',
            'password' => 'password',
        ]);

        $response->assertOk()
            ->assertJsonStructure([
                'token',
                'user' => ['id', 'name', 'email', 'is_member', 'is_admin'],
            ])
            ->assertJsonPath('user.id', $user->id)
            ->assertJsonPath('user.is_member', true)
            ->assertJsonPath('user.is_admin', false)
            ->assertJsonMissingPath('user.password');

        $this->assertDatabaseCount('personal_access_tokens', 1);
    }

    public function test_login_with_invalid_credentials_returns_422(): void
    {
        User::factory()->create([
            'email' => 'member@example.com',
            'password' => 'password',
        ]);

        $this->postJson('/api/login', [
            'email' => 'member@example.com',
            'password' => 'wrong-password',
        ])->assertUnprocessable()
            ->assertJsonValidationErrors(['email']);
    }

    public function test_me_requires_authentication_and_returns_authenticated_user(): void
    {
        $this->getJson('/api/me')->assertUnauthorized();

        $user = User::factory()->create();
        $token = $user->createToken('test')->plainTextToken;

        $this->withToken($token)
            ->getJson('/api/me')
            ->assertOk()
            ->assertJsonPath('user.id', $user->id)
            ->assertJsonPath('user.email', $user->email);
    }

    public function test_logout_revokes_current_access_token(): void
    {
        $user = User::factory()->create();
        $token = $user->createToken('test')->plainTextToken;

        $this->withToken($token)
            ->postJson('/api/logout')
            ->assertOk()
            ->assertJson(['message' => 'Logged out.']);

        $this->assertDatabaseCount('personal_access_tokens', 0);

        app('auth')->forgetGuards();

        $this->withToken($token)
            ->getJson('/api/me')
            ->assertUnauthorized();
    }

    public function test_auth_user_seeder_is_idempotent_and_accounts_can_login(): void
    {
        $this->seed(AuthUserSeeder::class);
        $this->seed(AuthUserSeeder::class);

        $this->assertDatabaseCount('users', 3);

        $this->postJson('/api/login', [
            'email' => 'test@example.com',
            'password' => 'password',
        ])->assertOk()
            ->assertJsonPath('user.is_member', false)
            ->assertJsonPath('user.is_admin', false);

        $this->postJson('/api/login', [
            'email' => 'member@example.com',
            'password' => 'password',
        ])->assertOk()
            ->assertJsonPath('user.is_member', true)
            ->assertJsonPath('user.is_admin', false);

        $this->postJson('/api/login', [
            'email' => 'admin@example.com',
            'password' => 'password',
        ])->assertOk()
            ->assertJsonPath('user.is_member', false)
            ->assertJsonPath('user.is_admin', true);
    }

    public function test_user_can_register_and_duplicate_email_is_rejected(): void
    {
        $this->postJson('/api/register', [
            'name' => 'New User',
            'email' => 'new@example.com',
            'password' => 'password123',
            'password_confirmation' => 'password123',
            'is_admin' => true,
            'is_member' => true,
        ])->assertCreated()
            ->assertJsonStructure([
                'token',
                'user' => ['id', 'name', 'email', 'is_member', 'is_admin'],
            ])
            ->assertJsonPath('user.email', 'new@example.com')
            ->assertJsonPath('user.is_member', false)
            ->assertJsonPath('user.is_admin', false);

        $this->postJson('/api/register', [
            'name' => 'Duplicate',
            'email' => 'new@example.com',
            'password' => 'password123',
            'password_confirmation' => 'password123',
        ])->assertUnprocessable()
            ->assertJsonValidationErrors(['email']);
    }

    public function test_login_is_rate_limited_after_five_attempts(): void
    {
        User::factory()->create([
            'email' => 'throttled@example.com',
            'password' => 'password',
        ]);

        for ($attempt = 0; $attempt < 5; $attempt++) {
            $this->postJson('/api/login', [
                'email' => 'throttled@example.com',
                'password' => 'wrong-password',
            ])->assertUnprocessable();
        }

        $this->postJson('/api/login', [
            'email' => 'throttled@example.com',
            'password' => 'wrong-password',
        ])->assertTooManyRequests();
    }
}
