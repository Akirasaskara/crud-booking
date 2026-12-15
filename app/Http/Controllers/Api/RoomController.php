<?php

namespace App\Http\Controllers\Api;

use App\Actions\GetAvailableSlotsAction;
use App\Http\Controllers\Controller;
use App\Http\Requests\AvailableSlotsRequest;
use App\Http\Resources\AvailableSlotResource;
use App\Http\Resources\RoomResource;
use App\Models\Room;
use Carbon\CarbonImmutable;
use Illuminate\Http\Resources\Json\AnonymousResourceCollection;

class RoomController extends Controller
{
    public function index(): AnonymousResourceCollection
    {
        $rooms = Room::query()
            ->where('is_active', true)
            ->orderBy('id')
            ->get();

        return RoomResource::collection($rooms);
    }

    public function show(Room $room): RoomResource
    {
        return new RoomResource($room);
    }

    public function availableSlots(
        AvailableSlotsRequest $request,
        Room $room,
        GetAvailableSlotsAction $action,
    ): AnonymousResourceCollection {
        $day = CarbonImmutable::createFromFormat('Y-m-d', (string) $request->validated('date'))
            ->startOfDay();

        return AvailableSlotResource::collection($action->execute($room, $day));
    }
}
