<?php

namespace App\Http\Requests;

use Illuminate\Foundation\Http\FormRequest;

class StoreRoomRequest extends FormRequest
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
            'name' => ['required', 'string', 'max:255'],
            'capacity' => ['required', 'integer', 'min:1', 'max:1000'],
            'hourly_rate_cents' => ['required', 'integer', 'min:0'],
            'opens_at' => ['required', 'date_format:H:i:s'],
            'closes_at' => ['required', 'date_format:H:i:s', 'after:opens_at'],
            'is_active' => ['sometimes', 'boolean'],
        ];
    }
}
