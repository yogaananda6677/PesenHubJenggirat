<?php

namespace App\Http\Controllers;

use App\Models\Menu;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;

class MenuApiController extends Controller
{
    /**
     * GET /api/menus
     * Ambil seluruh data master menu beserta harga per channel dari MySQL.
     */
    public function index(Request $request): JsonResponse
    {
        $query = Menu::with('channelPrices')
            ->orderBy('sort_order')
            ->orderBy('name');

        if ($request->boolean('only_available')) {
            $query->where('is_available', true);
        }

        $menus = $query->get()->map(fn (Menu $menu) => $this->formatMenu($menu));

        return response()->json([
            'success' => true,
            'count'   => $menus->count(),
            'data'    => $menus,
        ]);
    }

    /**
     * POST /api/menus
     * Tambah atau perbarui master menu di MySQL.
     */
    public function store(Request $request): JsonResponse
    {
        $validated = $request->validate([
            'sku'            => 'required|string|max:100',
            'name'           => 'required|string|max:255',
            'category'       => 'nullable|string|max:100',
            'description'    => 'nullable|string',
            'image_url'      => 'nullable|string',
            'hpp_amount'     => 'nullable|integer|min:0',
            'base_price'     => 'nullable|integer|min:0',
            'is_available'   => 'nullable|boolean',
            'channel_prices' => 'nullable|array',
        ]);

        $channelPrices = $validated['channel_prices'] ?? [];
        $basePrice = $validated['base_price']
            ?? ($channelPrices['OFFLINE'] ?? 0);

        $menu = Menu::updateOrCreate(
            ['sku' => strtoupper(trim($validated['sku']))],
            [
                'name'         => trim($validated['name']),
                'category'     => $validated['category'] ?? 'Martabak Telur',
                'description'  => $validated['description'] ?? '',
                'image_url'    => $validated['image_url'] ?? 'default_food_icon',
                'hpp_amount'   => (int) ($validated['hpp_amount'] ?? 0),
                'base_price'   => (int) $basePrice,
                'is_available' => $validated['is_available'] ?? true,
            ]
        );

        if (!empty($channelPrices)) {
            $menu->syncChannelPrices($channelPrices);
        }

        $menu->load('channelPrices');

        return response()->json([
            'success' => true,
            'message' => 'Menu berhasil disimpan ke MySQL.',
            'data'    => $this->formatMenu($menu),
        ], 201);
    }

    /**
     * PUT /api/menus/{sku}
     * Perbarui data master menu berdasarkan SKU.
     */
    public function update(Request $request, string $sku): JsonResponse
    {
        $menu = Menu::where('sku', strtoupper(trim($sku)))->first();
        if (!$menu) {
            return response()->json([
                'success' => false,
                'message' => "Menu dengan SKU {$sku} tidak ditemukan.",
            ], 404);
        }

        $validated = $request->validate([
            'name'           => 'sometimes|required|string|max:255',
            'category'       => 'nullable|string|max:100',
            'description'    => 'nullable|string',
            'image_url'      => 'nullable|string',
            'hpp_amount'     => 'nullable|integer|min:0',
            'base_price'     => 'nullable|integer|min:0',
            'is_available'   => 'nullable|boolean',
            'channel_prices' => 'nullable|array',
        ]);

        $channelPrices = $validated['channel_prices'] ?? [];
        if (!isset($validated['base_price']) && isset($channelPrices['OFFLINE'])) {
            $validated['base_price'] = (int) $channelPrices['OFFLINE'];
        }

        $menu->fill(collect($validated)->except('channel_prices')->toArray());
        $menu->save();

        if (!empty($channelPrices)) {
            $menu->syncChannelPrices($channelPrices);
        }

        $menu->load('channelPrices');

        return response()->json([
            'success' => true,
            'message' => 'Menu berhasil diperbarui.',
            'data'    => $this->formatMenu($menu),
        ]);
    }

    /**
     * PATCH /api/menus/{sku}/availability
     * Toggle atau ubah status ketersediaan menu.
     */
    public function toggleAvailability(Request $request, string $sku): JsonResponse
    {
        $menu = Menu::where('sku', strtoupper(trim($sku)))->first();
        if (!$menu) {
            return response()->json([
                'success' => false,
                'message' => "Menu dengan SKU {$sku} tidak ditemukan.",
            ], 404);
        }

        $menu->is_available = $request->has('is_available')
            ? $request->boolean('is_available')
            : !$menu->is_available;
        $menu->save();

        return response()->json([
            'success'      => true,
            'sku'          => $menu->sku,
            'is_available' => $menu->is_available,
        ]);
    }

    /**
     * DELETE /api/menus/{sku}
     * Hapus menu dari MySQL berdasarkan SKU.
     */
    public function destroy(string $sku): JsonResponse
    {
        $menu = Menu::where('sku', strtoupper(trim($sku)))->first();
        if (!$menu) {
            return response()->json([
                'success' => false,
                'message' => "Menu dengan SKU {$sku} tidak ditemukan.",
            ], 404);
        }

        $menu->delete();

        return response()->json([
            'success' => true,
            'message' => "Menu {$sku} berhasil dihapus dari MySQL.",
        ]);
    }

    private function formatMenu(Menu $menu): array
    {
        $channels = [];
        foreach (Menu::CHANNELS as $channelKey => $label) {
            $channels[$channelKey] = $menu->priceForChannel($channelKey);
        }

        return [
            'id'             => $menu->id,
            'sku'            => $menu->sku,
            'name'           => $menu->name,
            'category'       => $menu->category,
            'description'    => $menu->description ?? '',
            'image_url'      => $menu->image_url ?? 'default_food_icon',
            'hpp_amount'     => (int) $menu->hpp_amount,
            'base_price'     => (int) $menu->base_price,
            'is_available'   => (bool) $menu->is_available,
            'channel_prices' => $channels,
        ];
    }
}
