<?php

namespace App\Policies;

use App\Models\Room;
use App\Models\User;

class RoomPolicy
{
    public function create(User $user): bool
    {
        return (bool) $user->is_admin;
    }

    public function update(User $user, Room $room): bool
    {
        return (bool) $user->is_admin;
    }

    public function delete(User $user, Room $room): bool
    {
        return (bool) $user->is_admin;
    }
}
