# E2E Test Report — PesenHub Jenggirat (UAS PML)

**Date:** 2026-12-14  
**Device / Emulator:** `Pixel_3a` (`emulator-5554`, Android API 37)  
**Branch:** `feat/modul-12-threads-mysql-backup`  
**APK:** `app/build/outputs/apk/debug/app-debug.apk`

---

## 1. Build & Backend Verification

| Check | Command | Observed Result | Status |
|---|---|---|---|
| Android Debug Build | `./gradlew assembleDebug --no-daemon` | `BUILD SUCCESSFUL in 1m 11s` (39/39 tasks) | **PASS** |
| Laravel PHP Syntax | `php -l` on 6 controllers & 3 route files | `No syntax errors detected` across all 9 files | **PASS** |
| Laravel API Routes | `php artisan route:list --path=api` | 10 routes registered (`/api/menus/*`, `/api/backup/*`, `/api/pesanan/*`) | **PASS** |
| Live Server Check | `curl https://pml-web-jenggirat.buildwithyoga.my.id/api/menus` | Returned `HTTP 502` (origin tunnel/server offline at test time) | **WARN (External)** |

---

## 2. Live Emulator E2E Flow (`Pixel_3a`)

| Step | Screen / Flow | Observed Result | Status |
|---|---|---|---|
| 1 | **Cold Launch (`CustomerHomeActivity`)** | Launched without login (`mResumedActivity: .CustomerHomeActivity`); rendered header (`PesenHub Jenggirat`), `btnPortalKasir`, `btnOrderWebView`, `btnAiBestSeller`, category chips (`Semua`, `Martabak Telur`, `Terang Bulan`, `Minuman`), and fallback catalog items in `rvKatalogPelanggan` while remote API returned 502. | **PASS** |
| 2 | **Order Online (`WebViewActivity`)** | Tapping `btnOrderWebView` transitioned cleanly to `.WebViewActivity` and returned to `CustomerHomeActivity` on Back. | **PASS** |
| 3 | **Best Seller & AI (`GeminiAssistantActivity`)** | Tapping `btnAiBestSeller` opened `.GeminiAssistantActivity`; `txResponse` rendered, and tapping `btnQuickBestSeller` appended the prompt and AI response block. *(Note: live Gemini response requires `GEMINI_AI_KEY` in `local.properties`.)* | **PASS** |
| 4 | **Peta & Rute Outlet (`MapsActivity`)** | Swiping `scrollActions` revealed `btnLokasiOutlet`; tapping it opened `.MapsActivity` and triggered the Android runtime location permission prompt (`cekIzinLokasiDanMuat()`). | **PASS** |
| 5 | **Portal Kasir (`LoginActivity`)** | Verified `LoginActivity` renders `edUsername`, `edPassword`, `cbIngatUsername`, `btnLogin`, and `txDaftarBaru`. *(Kasir POS/KDS/QR/Riwayat flows require an active Firebase Auth cashier login.)* | **PASS** |
| 6 | **Crash Check (`logcat -d -s AndroidRuntime:E`)** | `NO CRASHES` observed across all transitions. | **PASS** |

---

## 3. Architecture & Naturalness Assessment ("Tidak Terlalu Dipaksa")
- **Dual-Portal Fit:** Customers land directly in `CustomerHomeActivity` (no login barrier) to browse the menu, ask the AI Best Seller assistant, view the outlet map/delivery zone, or order via WebView; cashiers tap **Portal Kasir** to sign in via Firebase Auth.
- **Excluded Forced Features:** IoT, Firebase In-App Messaging (popup ads), CameraX, and TFLite were cleanly excluded.
- **Threads / Coroutines:** Used naturally in `MenuApiHelper` (MySQL master menu CRUD), `OrderTransactionHelper` (Firestore + SQLite parallel `async/await` + `Mutex`), and `SyncBackupActivity` (MySQL disaster-recovery backup).

---

## 4. Remaining Environment Setup for Live Demo
1. Start the Laravel server / Cloudflare tunnel so `https://pml-web-jenggirat.buildwithyoga.my.id/api/menus` returns `HTTP 200`.
2. Add `GEMINI_AI_KEY=<your_api_key>` to `local.properties` and rebuild before demonstrating live Gemini AI answers.
3. Update `Rancangan_Sistem_PesenHub_UAS.docx` (Bab 6–10) and `Daftar_Fitur_Aplikasi_Mobile_PesenHub_UAS.docx` (#6 In-App Messaging → *Tidak Ada*, #11 Threads → cite `OrderTransactionHelper`).
