<?php

namespace Database\Seeders;

use App\Models\User;
use Illuminate\Database\Seeder;

class AuthUserSeeder extends Seeder
{
    public function run(): void
    {
        $accounts = [
            [
                'name' => 'Test User',
                'email' => 'test@example.com',
                'password' => 'password',
                'is_member' => false,
                'is_admin' => false,
            ],
            [
                'name' => 'Member User',
                'email' => 'member@example.com',
                'password' => 'password',
                'is_member' => true,
                'is_admin' => false,
            ],
            [
                'name' => 'Admin User',
                'email' => 'admin@example.com',
                'password' => 'password',
                'is_member' => false,
                'is_admin' => true,
            ],
        ];

        foreach ($accounts as $account) {
            User::query()->updateOrCreate(
                ['email' => $account['email']],
                [
                    'name' => $account['name'],
                    'password' => $account['password'],
                    'email_verified_at' => now(),
                    'is_member' => $account['is_member'],
                    'is_admin' => $account['is_admin'],
                ],
            );
        }
    }
}
