# UAS Implementation Plan — PesenHub Jenggirat

**Course:** Pemrograman Mobile Lanjut (PML) — Ganjil 2026/2027  
**Requirement Doc:** `PML/Soal UAS - Mobile Lanjut - Ganjil 2026-2027.pdf`  
**Coding Standard:** `BRAINS.md` + `PML/PML - Pertemuan 02..15`  
**Architecture Split (Merged App: Pelanggan No-Login + Portal Login Kasir):**
- **Default Entry (`CustomerHomeActivity` — No Login Required):**
  - **Katalog Menu** fetched from **Laravel + MySQL** (`/api/menus` via Kotlin Coroutines).
  - **Menu Best Seller & Rekomendasi AI** powered by **Gemini AI** (Pertemuan 15).
  - **Order via WebView** pointing to **Laravel Web Customer Order** (`pesenhub_web`, Pertemuan 10).
  - **Peta Lokasi & Rute Outlet** (**OSMdroid Lanjut**, Pertemuan 09: `OSRMRoadManager` routing, `Polyline`, `Polygon`, `CompassOverlay`).
  - **Tombol "Portal Kasir (Login)"** -> opens `LoginActivity` (Firebase Auth) or directly enters `MainActivity` if already authenticated.
- **Kasir Portal (`MainActivity` — Protected by Firebase Auth):**
  - POS Kasir, KDS Antrean (Firestore realtime + FCM + Sound), Riwayat SQLite, Kelola Menu (Laravel MySQL CRUD), Sync & Backup (Coroutines + Mutex), CameraX + Supabase Upload, and AES-encrypted sensitive transaction fields.
  - Logout returns to `CustomerHomeActivity`.
- **Backend Databases:**
  - **Laravel + MySQL (`pesenhub_web/`)**: **Master Data** (`menus`, `channel_prices`, web customer portal, backup archive API).
  - **Firebase (Firestore + Auth + FCM + In-App Messaging)**: **Transactions** (`orders` realtime POS/KDS) & **Authentication** (kasir/admin login & register).
  - **SQLite (`DBOpenHelper`)**: Local offline archive (`riwayat_transaksi`) for `COMPLETED` orders.
  - **Supabase Storage**: Menu image hosting, URL stored in Laravel MySQL `menus.image_url`.

---

## 1. Feature Mapping Matrix (15 UAS Checklist Items = 110% Max)

| No | UAS Feature | Weight | Status | Current / Planned Implementation |
|---|---|---|---|---|
| 1 | **Aplikasi Web (DB terintegrasi mobile)** | 5.0% | **Partial → Refactor** | `pesenhub_web/` (Laravel + MySQL). Add `/api/menus` CRUD endpoints; Android reads/writes Master Menu from Laravel MySQL instead of Firestore. |
| 2 | **Aplikasi IoT (terintegrasi mobile)** | 5.0% | **Skipped (Tidak Ada)** | Marked *Tidak Ada* per scope decision (target score: 105% / 110%). |
| 3 | **Firebase Authentication** | 3.0% | **Done** | `LoginActivity.kt`, `RegisterActivity.kt` (`FirebaseAuth`). |
| 4 | **Firebase Realtime / Firestore** | 5.0% | **Done (Scope Cleanup)** | Keep Firestore strictly for `orders` transactions (`KasirFragment`, `AntrianFragment`, `OrderDetailActivity`, `QRScanActivity`, `DashboardFragment`). |
| 5 | **Firebase Cloud Messaging (FCM)** | 5.0% | **Done** | `PesenHubFCMService.kt` + topic subscription + `POST_NOTIFICATIONS`. |
| 6 | **Firebase In-App Messaging** | 2.0% | **Excluded (Tidak Ada)** | Popup ad campaigns excluded per scope decision. |
| 7 | **Supabase Storage** | 5.0% | **Done → Link to MySQL** | `SupabaseStorageHelper.kt` & `UploadMenuActivity.kt`. Update to attach uploaded `image_url` to Laravel MySQL `menus`. |
| 8 | **OpenStreetMaps (Lanjut)** | 7.0% | **Partial → Upgrade** | `MapsActivity.kt` has basic Marker + GPS. Upgrade per **Pertemuan 09**: add `OSRMRoadManager` routing, `Polyline`, `Polygon` (delivery/outlet zone), `CompassOverlay`, `MyLocationNewOverlay`, and `Geocoder` search. |
| 9 | **WebView** | 5.0% | **Missing → Build** | New `WebViewActivity.kt` per **Pertemuan 10**: embeds `pesenhub_web` Laravel portal with `WebSettings`, `WebViewClient`, and `KEYCODE_BACK` history navigation. |
| 10 | **Encryption / Decryption AES** | 10.0% | **Missing → Build** | New `AesCryptoHelper.kt` per **Pertemuan 11** (`AES/CBC/PKCS5PADDING`, `SecretKeySpec`, `IvParameterSpec`, `Base64`). Encrypt sensitive transaction fields (`customer_phone`, `notes`) in Firestore/SQLite and `hpp_amount` in Master Menu, with transparent decrypt in UI. |
| 11 | **Threads – Coroutine (CRUD DB)** | 10.0% | **Done + Expand** | `SyncBackupActivity.kt` already uses `lifecycleScope`, `Dispatchers.IO`, `async/await`, `Mutex`. Expand Coroutines (`Dispatchers.IO` + `withContext(Dispatchers.Main)`) to Laravel MySQL Master Menu CRUD (`insert`, `update`, `delete`, `select`). |
| 12 | **CameraX** | 7.0% | **Excluded (Tidak Ada)** | Excluded per scope decision. |
| 13 | **AI Model / TensorFlow Lite** | 5.0% | **Excluded (Tidak Ada)** | Excluded per scope decision. |
| 14 | **LLM / Gemini AI** | 6.0% | **Missing → Build** | New `GeminiAssistantActivity.kt` + `ChatViewModel.kt` + `Chat.kt` per **Pertemuan 15**: `GenerativeModel` (`gemini-3.5-flash-lite`), `GEMINI_AI_KEY` in `local.properties` -> `BuildConfig`, `StateFlow`, `Markwon` markdown rendering for PesenHub Kasir/Menu AI Assistant. |
| 15 | **Laporan Teknis & Presentasi (a–j)** | 30.0% | **Pending (Final Phase)** | Update 10-point technical report + slides to reflect final UAS architecture (Laravel MySQL Master + Firebase Transactions + all 14 features). |

---

## 2. Phased Implementation Roadmap

### Phase 1: Laravel + MySQL Master Data Backend (`pesenhub_web/`)
1. Inspect `2026_10_09_134608_create_menus_and_channel_prices_tables.php` and `App\Models\Menu` (create/verify model & controller).
2. Add REST API endpoints in `pesenhub_web/routes/api.php`:
   - `GET /api/menus` (list all active/all menus + channel prices)
   - `POST /api/menus` (insert menu)
   - `PUT /api/menus/{sku}` (update menu)
   - `DELETE /api/menus/{sku}` (delete menu)
   - `PATCH /api/menus/{sku}/availability` (toggle `available`)
3. Add `MenuApiHelper.kt` in Android using Coroutines (`Dispatchers.IO` + `withContext(Dispatchers.Main)`) for `select`, `insert`, `update`, `delete` against `pesenhub_web`.
4. Refactor `KasirFragment.kt`, `KelolaMenuActivity.kt`, `FormMenuActivity.kt`, and `UploadMenuActivity.kt` to use `MenuApiHelper` (Laravel MySQL) instead of `dbFirestore.collection("menus")`.
5. Keep `orders` in Cloud Firestore (`KasirFragment`, `AntrianFragment`, `OrderDetailActivity`, `QRScanActivity`, `DashboardFragment`).

### Phase 2: Dual-Portal Entry (`CustomerHomeActivity`), WebView & AES Encryption (Pertemuan 10 & 11)
1. **Customer Portal (`CustomerHomeActivity.kt` as new `LAUNCHER`):**
   - No login required: displays Katalog Menu from Laravel MySQL (`MenuApiHelper` + Coroutines), Best Seller & AI Recommendations banner/button, Order Online button (WebView), Peta Outlet (OSM Lanjut), Scan Menu AI (CameraX+TFLite), and **"Portal Kasir (Login)"** button -> `LoginActivity` (or `MainActivity` if already logged in & verified).
   - Update `MainActivity` logout to return to `CustomerHomeActivity`.
2. **AES Encryption (`AesCryptoHelper.kt`):**
   - Implement `AES/CBC/PKCS5PADDING` following `BRAINS.md` (16/24/32-byte key from `local.properties` -> `BuildConfig`, random 16-byte IV prepended or paired with Base64 payload, `dummyStr` / clean Base64 framing).
   - Encrypt sensitive transaction fields (`customerPhone`, `notes`) before writing to Firestore `orders` and SQLite `riwayat_transaksi`, and decrypt when displaying in `OrderDetailActivity`, `AntrianFragment`, and `RiwayatFragment` (with backward-compatible fallback for existing plaintext test orders).
3. **WebView (`WebViewActivity.kt`):**
   - Accessible from `CustomerHomeActivity` ("Order Online") and `MainActivity`.
   - Load `pesenhub_web` URL with `WebSettings` (`javaScriptEnabled = true`, `domStorageEnabled = true`, `WebViewClient()`), progress indicator, and `onKeyDown` back navigation.

### Phase 3: OpenStreetMaps Lanjut (Pertemuan 09)
1. Add `com.github.MKergall:osmbonuspack:6.9.0` to `app/build.gradle.kts`.
2. Upgrade `MapsActivity.kt`:
   - Add `CompassOverlay` and `MyLocationNewOverlay`.
   - Add `Geocoder` destination search (`edTujuan` + `btnCari`).
   - Add `OSRMRoadManager` routing inside `lifecycleScope.launch(Dispatchers.IO)` + `withContext(Dispatchers.Main)` to draw route `Polyline` and show distance + duration.
   - Add `Polygon` overlay representing the Jenggirat outlet delivery coverage zone, plus `fabPolyline` / `fabPolygon` / `fabDelete` toggles.

### Phase 4: CameraX + TensorFlow Lite (Pertemuan 13 & 14)
1. Add dependencies to `app/build.gradle.kts`:
   - `androidx.camera:camera-core`, `camera-camera2`, `camera-lifecycle`, `camera-view`
   - `org.tensorflow:tensorflow-lite` + `androidResources { noCompress += "tflite" }`
   - `com.guolindev.permissionx:permissionx` + `androidx.concurrent:concurrent-futures-ktx` + `com.google.guava:guava`
2. Create `CameraMenuActivity.kt` (or upgrade `UploadMenuActivity.kt` + `CameraX` capture) + `ImageUtils.kt` + `TFLiteClassifier.kt`:
   - Live `PreviewView`, torch toggle, front/back camera switch, `ImageCapture` to `MediaStore` / Supabase upload.
   - Real-time `ImageAnalysis` with `STRATEGY_KEEP_ONLY_LATEST` and `AtomicBoolean` backpressure guard running `TFLiteClassifier` on `app/src/main/assets/model.tflite` & `labels.txt` (with graceful fallback if a custom Martabak Teachable Machine model is swapped in later).

### Phase 5: Gemini AI Assistant (Pertemuan 15)
1. Add `com.google.ai.client.generativeai:generativeai:0.9.0`, `androidx.lifecycle:lifecycle-viewmodel-ktx`, and `io.noties.markwon:core:4.6.2` to `app/build.gradle.kts`, plus `GEMINI_AI_KEY` in `local.properties` -> `buildConfigField`.
2. Create `Chat.kt`, `ChatViewModel.kt` (`MutableStateFlow` / `StateFlow` + `viewModelScope`), and `GeminiAssistantActivity.kt` (`Markwon` rendering + `scView.fullScroll(View.FOCUS_DOWN)`).
3. Wire an entry point from `MainActivity` / `DashboardFragment` (e.g., "Asisten AI Kasir" for menu recommendations, promo copy, and outlet Q&A).

### Phase 6: Verification, Technical Report & Slides
1. Run `./gradlew assembleDebug` and Laravel `php artisan test` / API verification.
2. Update 10-point Technical Documentation & Presentation Slides with the final UAS architecture and demo script.
