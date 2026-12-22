<?php

namespace App\Http\Controllers\Api;

use App\Actions\CancelBookingAction;
use App\Actions\CompleteBookingAction;
use App\Actions\CreateBookingAction;
use App\Actions\RescheduleBookingAction;
use App\DTOs\BookingData;
use App\DTOs\RescheduleData;
use App\Enums\BookingStatus;
use App\Http\Controllers\Controller;
use App\Http\Requests\RescheduleBookingRequest;
use App\Http\Requests\StoreBookingRequest;
use App\Http\Resources\BookingResource;
use App\Models\Booking;
use Carbon\CarbonImmutable;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;
use Illuminate\Http\Resources\Json\AnonymousResourceCollection;
use Illuminate\Support\Facades\Gate;
use Illuminate\Validation\Rule;

class BookingController extends Controller
{
    public function index(Request $request): AnonymousResourceCollection
    {
        $validated = $request->validate([
            'status' => ['nullable', Rule::enum(BookingStatus::class)],
            'per_page' => ['nullable', 'integer', 'min:1', 'max:100'],
        ]);

        $bookings = $request->user()
            ->bookings()
            ->with('room')
            ->when(
                isset($validated['status']),
                fn ($query) => $query->where('status', $validated['status']),
            )
            ->latest('starts_at')
            ->paginate((int) ($validated['per_page'] ?? 15))
            ->withQueryString();

        return BookingResource::collection($bookings);
    }

    public function upcoming(Request $request): AnonymousResourceCollection
    {
        $bookings = $request->user()
            ->bookings()
            ->with('room')
            ->where('status', BookingStatus::Confirmed)
            ->where('starts_at', '>', CarbonImmutable::now())
            ->orderBy('starts_at')
            ->get();

        return BookingResource::collection($bookings);
    }

    public function show(Booking $booking): BookingResource
    {
        Gate::authorize('view', $booking);

        return new BookingResource($booking->load('room'));
    }

    public function store(StoreBookingRequest $request, CreateBookingAction $action): JsonResponse
    {
        $booking = $action->execute(BookingData::fromRequest($request), $request->user());

        return (new BookingResource($booking->load('room')))
            ->response()
            ->setStatusCode(201);
    }

    public function update(
        RescheduleBookingRequest $request,
        Booking $booking,
        RescheduleBookingAction $action,
    ): BookingResource {
        Gate::authorize('update', $booking);

        $booking = $action->execute($booking, RescheduleData::fromRequest($request), CarbonImmutable::now());

        return new BookingResource($booking->load('room'));
    }

    public function cancel(Booking $booking, CancelBookingAction $action): BookingResource
    {
        Gate::authorize('cancel', $booking);

        $booking = $action->execute($booking, CarbonImmutable::now());

        return new BookingResource($booking->load('room'));
    }

    public function complete(Booking $booking, CompleteBookingAction $action): BookingResource
    {
        Gate::authorize('complete', $booking);

        $booking = $action->execute($booking, CarbonImmutable::now());

        return new BookingResource($booking->load('room'));
    }
}
