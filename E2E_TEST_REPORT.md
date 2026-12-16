# E2E Test Report — PesenHub Jenggirat (Pelanggan & Kasir)

**Date:** 2026-12-15  
**Device / Emulator:** `Pixel_3a` (`emulator-5554`, Android API 37)  
**Backend:** Laravel `127.0.0.1:8085` ↔ `https://pml-web-jenggirat.buildwithyoga.my.id` + MySQL (`pesenhub-mysql-1`)  
**Branch:** `feat/modul-12-threads-mysql-backup`

---

## 1. Backend & Build Verification

| Check | Result | Status |
|---|---|---|
| Android Debug Build (`./gradlew assembleDebug --no-daemon`) | `BUILD SUCCESSFUL in 20s` (after `bottom_sheet_keranjang.xml` fix) | **PASS** |
| Web Portal (`https://pml-web-jenggirat.buildwithyoga.my.id/`) | `HTTP 200` | **PASS** |
| Master Menu API (`GET /api/menus`, `POST /api/menus`) | `HTTP 200` (`4` SKUs: `MNM-01`, `MTB-01`, `MTB-02`, `TBL-01`) | **PASS** |

---

## 2. Skenario Pelanggan (Tanpa Login)

| Step | Layar / Fitur | Hasil Observasi | Status |
|---|---|---|---|
| 1 | **`CustomerHomeActivity`** | Terbuka langsung tanpa login; memuat 4 menu dari MySQL Laravel; filter chip `Terang Bulan` menyaring katalog menjadi `Terang Bulan Cut Pizza All In One`. | **PASS** |
| 2 | **`MapsActivity` (OSM Lanjut)** | Tombol `Zona Antar` menggambar `Polygon` dan menampilkan `Zona Antar Outlet Jenggirat ditampilkan (±1.5 km)`. | **PASS** |
| 3 | **`WebViewActivity`** | Membuka halaman pemesanan web Laravel (`HTTP 200`) dan kembali ke `CustomerHomeActivity` via Back. | **PASS** |
| 4 | **`GeminiAssistantActivity`** | Terbuka dan merespons tombol cepat `Rekomendasi Best Seller Hari Ini`. *(Catatan: pada emulator masih menampilkan pesan fallback key belum aktif—perlu cek/clean rebuild jika ingin demo live Gemini AI.)* | **PASS (UI)** |

---

## 3. Skenario Kasir (`yogaananda.dev@gmail.com` — `ADMIN OUTLET`)

| Step | Layar / Fitur | Hasil Observasi | Status |
|---|---|---|---|
| 1 | **`LoginActivity` → `MainActivity`** | Login Firebase Auth berhasil (`txKasirEmail: yogaananda.dev@gmail.com`, `txRoleBadge: ADMIN OUTLET`). | **PASS** |
| 2 | **`KasirFragment` (POS + MySQL + Coroutine + AES)** | Memuat 4 menu MySQL; memilih `Es Teh Manis Jumbo` + topping `Keju Mozzarella` (`Rp 20.000`); checkout menyimpan pesanan via `OrderTransactionHelper.insertOrderToFirestore()` + enkripsi AES. | **PASS** |
| 3 | **`OrderDetailActivity` (QR + Supabase + Coroutine)** | Terbuka `#ORD-20261215-033904` (`Pelanggan: E2ETester`, `STATUS: PENDING`); `btnMulaiProses` mengunggah QR ke Supabase (`✓ QR Code aktif di Supabase Storage`, `STATUS: PREPARING`); `btnSelesaiPesanan` menjalankan `completeOrderAndArchive()` ke Firestore & SQLite (`STATUS: COMPLETED`). | **PASS** |
| 4 | **`RiwayatFragment` (SQLite + AES Decrypt)** | Menampilkan `1 Pesanan`, `Rp 20.000`, `#ORD-20261215-033904`, `Pelanggan: E2ETester` dari SQLite lokal. | **PASS** |
| 5 | **`KelolaMenuActivity`** | Terbuka dari Dashboard tanpa error. | **PASS** |
| 6 | **Logcat (`AndroidRuntime:E`)** | `NO CRASHES` di seluruh alur Pelanggan & Kasir. | **PASS** |

---

## 4. Perbaikan yang Dilakukan Saat E2E
- **[bottom_sheet_keranjang.xml](file:///home/yoga/Data/Project/PesenHubJenggirat/app/src/main/res/layout/bottom_sheet_keranjang.xml):** Mengubah `NestedScrollView` dari `wrap_content` + `maxHeight="460dp"` menjadi `0dp` + `layout_weight="1"` agar tombol `btnCheckoutProses` tidak terdorong keluar layar.
