<?php

namespace App\Http\Requests;

use App\Models\Room;
use Illuminate\Foundation\Http\FormRequest;
use Illuminate\Validation\Validator;

class UpdateRoomRequest extends FormRequest
{
    public function authorize(): bool
    {
        return true;
    }

    protected function prepareForValidation(): void
    {
        if (is_string($this->input('name'))) {
            $this->merge(['name' => trim(strip_tags($this->input('name')))]);
        }
    }

    /**
     * @return array<string, array<int, string>>
     */
    public function rules(): array
    {
        return [
            'name' => ['sometimes', 'required', 'string', 'max:255'],
            'capacity' => ['sometimes', 'required', 'integer', 'min:1', 'max:1000'],
            'hourly_rate_cents' => ['sometimes', 'required', 'integer', 'min:0'],
            'opens_at' => ['sometimes', 'required', 'date_format:H:i:s'],
            'closes_at' => ['sometimes', 'required', 'date_format:H:i:s'],
            'is_active' => ['sometimes', 'boolean'],
        ];
    }

    /**
     * @return array<int, callable(Validator): void>
     */
    public function after(): array
    {
        return [
            function (Validator $validator): void {
                /** @var Room|null $room */
                $room = $this->route('room');

                if (! $room instanceof Room) {
                    return;
                }

                $opensAt = (string) ($this->input('opens_at') ?? $room->opens_at);
                $closesAt = (string) ($this->input('closes_at') ?? $room->closes_at);

                if ($closesAt <= $opensAt) {
                    $validator->errors()->add('closes_at', 'The closes at field must be after opens at.');
                }
            },
        ];
    }
}
