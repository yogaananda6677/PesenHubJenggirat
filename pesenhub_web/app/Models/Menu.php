<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\HasMany;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Str;

class Menu extends Model
{
    public const CHANNELS = [
        'OFFLINE'      => 'Kasir / Dine-In (Offline)',
        'CUSTOMER_WEB' => 'Website Pelanggan (Web)',
        'GOFOOD'       => 'GoFood',
        'GRABFOOD'     => 'GrabFood',
        'SHOPEEFOOD'   => 'ShopeeFood',
    ];

    protected $keyType = 'string';
    public $incrementing = false;

    protected $fillable = [
        'id',
        'category_id',
        'sku',
        'name',
        'description',
        'product_type',
        'image_url',
        'price_amount',
        'hpp_amount',
        'is_available',
        'version',
        'sort_order',
    ];

    protected $casts = [
        'is_available' => 'boolean',
        'price_amount' => 'integer',
        'hpp_amount'   => 'integer',
        'version'      => 'integer',
        'sort_order'   => 'integer',
    ];

    protected static function booted(): void
    {
        static::creating(function (Menu $menu) {
            if (empty($menu->id)) {
                $menu->id = (string) Str::uuid();
            }
        });
    }

    public function channelPrices(): HasMany
    {
        return $this->hasMany(MenuChannelPrice::class, 'menu_id', 'id');
    }

    public function getBasePriceAttribute(): int
    {
        return (int) ($this->attributes['price_amount'] ?? 0);
    }

    public function getCategoryAttribute(): string
    {
        if (!empty($this->category_id)) {
            $catName = DB::table('menu_categories')->where('id', $this->category_id)->value('name');
            if ($catName) {
                return (string) $catName;
            }
        }

        return ($this->product_type ?? '') === 'TERANG_BULAN'
            ? 'Terang Bulan'
            : 'Martabak Telur';
    }

    /**
     * Dapatkan harga untuk saluran penjualan tertentu dengan fallback ke price_amount.
     */
    public function priceForChannel(string $channel): int
    {
        $channelPrice = $this->channelPrices->firstWhere('channel', strtoupper($channel));
        if ($channelPrice && $channelPrice->amount > 0) {
            return (int) $channelPrice->amount;
        }

        return (int) ($this->attributes['price_amount'] ?? 0);
    }

    /**
     * Simpan atau perbarui harga untuk semua saluran penjualan.
     */
    public function syncChannelPrices(array $channelAmounts): void
    {
        $now = now();
        $dbChannels = ['OFFLINE', 'GOFOOD', 'GRABFOOD', 'SHOPEEFOOD'];
        foreach ($dbChannels as $channelKey) {
            if (isset($channelAmounts[$channelKey])) {
                $amount = max(0, (int) $channelAmounts[$channelKey]);
                DB::table('menu_channel_prices')->updateOrInsert(
                    ['menu_id' => $this->id, 'channel' => $channelKey],
                    ['amount' => $amount, 'updated_at' => $now, 'created_at' => $now]
                );
            }
        }
    }
}
