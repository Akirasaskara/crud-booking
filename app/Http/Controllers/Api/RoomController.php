<?php

namespace App\Http\Controllers\Api;

use App\Actions\GetAvailableSlotsAction;
use App\Http\Controllers\Controller;
use App\Http\Requests\AvailableSlotsRequest;
use App\Http\Requests\StoreRoomRequest;
use App\Http\Requests\UpdateRoomRequest;
use App\Http\Resources\AvailableSlotResource;
use App\Http\Resources\RoomResource;
use App\Models\Room;
use Carbon\CarbonImmutable;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;
use Illuminate\Http\Resources\Json\AnonymousResourceCollection;
use Illuminate\Support\Facades\Gate;

class RoomController extends Controller
{
    public function index(Request $request): AnonymousResourceCollection
    {
        $validated = $request->validate([
            'min_capacity' => ['nullable', 'integer', 'min:1'],
            'include_inactive' => ['nullable', 'boolean'],
            'per_page' => ['nullable', 'integer', 'min:1', 'max:100'],
        ]);

        $includeInactive = $request->user()?->is_admin && $request->boolean('include_inactive');

        $rooms = Room::query()
            ->when(! $includeInactive, fn ($query) => $query->where('is_active', true))
            ->when(
                isset($validated['min_capacity']),
                fn ($query) => $query->where('capacity', '>=', (int) $validated['min_capacity']),
            )
            ->orderBy('id')
            ->paginate((int) ($validated['per_page'] ?? 15))
            ->withQueryString();

        return RoomResource::collection($rooms);
    }

    public function show(Room $room): RoomResource
    {
        return new RoomResource($room);
    }

    public function store(StoreRoomRequest $request): JsonResponse
    {
        Gate::authorize('create', Room::class);

        $room = Room::query()->create($request->validated());

        return (new RoomResource($room))
            ->response()
            ->setStatusCode(201);
    }

    public function update(UpdateRoomRequest $request, Room $room): RoomResource
    {
        Gate::authorize('update', $room);

        $room->update($request->validated());

        return new RoomResource($room->refresh());
    }

    public function destroy(Room $room): JsonResponse
    {
        Gate::authorize('delete', $room);

        if ($room->bookings()->exists()) {
            return response()->json([
                'message' => 'Room cannot be deleted because it has existing bookings.',
            ], 422);
        }

        $room->delete();

        return response()->json([
            'message' => 'Room deleted.',
        ]);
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
