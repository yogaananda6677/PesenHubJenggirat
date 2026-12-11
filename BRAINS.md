# BRAINS.md — PML (Pemrograman Mobile Lanjut) Coding & Reasoning Reference

**Project:** PesenHub Jenggirat (`/home/yoga/Data/Project/PesenHubJenggirat`)  
**Course:** Pemrograman Mobile Lanjut (PML) — D3 Manajemen Informatika, Politeknik Negeri Malang (PSDKU Kediri)  
**Lecturer:** Benni Agung Nugroho, S.Kom., M.Cs.  
**Source Modules:** `PML/PML - Pertemuan 02` through `PML - Pertemuan 15`

This file is the canonical coding style, architecture, and reasoning reference distilled from all 13 PML lecture PDFs. Any code written or refactored in this project should follow these conventions and patterns.

---

## 1. Core Coding Style & Conventions (Pak Benni Standard)

### 1.1 ViewBinding & Activity Boilerplate
- Enable `viewBinding = true` in `buildFeatures` (`build.gradle.kts` Module).
- Use concise binding field naming:
  ```kotlin
  lateinit var b: ActivityMainBinding
  // OR lifecycle-safe variant (Pertemuan 15):
  var _b: ActivityMainBinding? = null
  val b get() = _b!!
  ```
- Standard `onCreate` setup with `enableEdgeToEdge()` and `ViewCompat.setOnApplyWindowInsetsListener`:
  ```kotlin
  override fun onCreate(savedInstanceState: Bundle?) {
      super.onCreate(savedInstanceState)
      enableEdgeToEdge()
      b = ActivityMainBinding.inflate(layoutInflater)
      setContentView(b.root)
      ViewCompat.setOnApplyWindowInsetsListener(b.root) { v, insets ->
          val systemBars = insets.getInsets(WindowInsetsCompat.Type.systemBars())
          v.setPadding(systemBars.left, systemBars.top, systemBars.right, systemBars.bottom)
          insets
      }
  }
  ```

### 1.2 Click Handling
- Activities/Fragments implement `View.OnClickListener` and dispatch with `when (v?.id)`:
  ```kotlin
  class MainActivity : AppCompatActivity(), View.OnClickListener {
      // ...
      b.btnInsert.setOnClickListener(this)
      // or: listOf(b.btnPhoto, b.swEdge, b.fabFlashLight).forEach { it.setOnClickListener(this) }

      override fun onClick(v: View?) {
          when (v?.id) {
              R.id.btnInsert -> { ... }
              R.id.btnUpdate -> { ... }
          }
      }
  }
  ```

### 1.3 XML & Kotlin Naming Prefixes
| Prefix | Widget / Concept | Example |
|---|---|---|
| `ed` | `EditText` | `edId`, `edName`, `edPertanyaan`, `edPlainText` |
| `tx` / `tv` | `TextView` | `txId`, `txName`, `txResponse`, `tvHeader` |
| `btn` / `bt` | `Button` / `MaterialButton` | `btnInsert`, `btnCari`, `btnCapture`, `btYt` |
| `ls` / `lv` | `ListView` | `lsData`, `lvMahasiswa`, `lsV` |
| `sp` | `Spinner` | `spKategori` |
| `fab` | `FloatingActionButton` | `fabPolyline`, `fabPolygon`, `fabFlashLight` |
| `sw` | `Switch` | `swEdge` |
| `iv` / `imv` | `ImageView` | `ivGrayOverlay`, `ivAnalysisResult`, `imv` |
| `scView` | `ScrollView` | `scView` |
| `progress` | `ProgressBar` | `progressFirebase`, `progressSqlite` |
| `F_` | Firestore / Map field key constant | `val F_ID = "id"`, `val F_NAME = "name"` |
| `COLLECTION` | Firestore collection name | `val COLLECTION = "students"` |
| `RC_` | Request code constant | `val RC_OK = 100`, `val RC_INTENT = 100` |

### 1.4 Gradle & Secrets Pattern
- Use `libs.versions.toml` for AndroidX/Kotlin/AGP versions.
- For API keys (Pertemuan 15), **never hardcode secrets in Kotlin**—load from `local.properties` into `BuildConfig`:
  ```kotlin
  // build.gradle.kts (Module)
  val localProperties = Properties().apply {
      val localPropertiesFile = rootProject.file("local.properties")
      if (localPropertiesFile.exists()) load(localPropertiesFile.inputStream())
  }
  val geminiApiKey = localProperties.getProperty("GEMINI_AI_KEY") ?: ""
  // inside defaultConfig:
  buildConfigField("String", "GEMINI_AI_KEY", "\"$geminiApiKey\"")
  // inside buildFeatures:
  buildConfig = true
  ```

---

## 2. Module-by-Module Patterns & Reasoning (Pertemuan 02–15)

### Pertemuan 02 — Firebase Firestore
- **When to use:** Cloud NoSQL collections shared across Android & Web with real-time sync (`orders`, `menus`, `files`).
- **Pattern:**
  - `db = FirebaseFirestore.getInstance()`
  - Realtime listener in `onStart()`:
    ```kotlin
    db.collection(COLLECTION).addSnapshotListener { querySnapshot, e ->
        if (e != null) Log.d("fireStore", e.localizedMessage)
        showData()
    }
    ```
  - Write with `HashMap<String, Any>()`: `db.collection(COLLECTION).document(id).set(hm)` or `.update(hm)`.
  - Delete via query: `db.collection(COLLECTION).whereEqualTo(F_ID, docId).get().addOnSuccessListener { ... doc.id ... delete() }`.
  - Bind to `ListView` using `ArrayList<HashMap<String, Any>>` + `SimpleAdapter`.

### Pertemuan 03 — Firebase Realtime Database
- **When to use:** Lightweight JSON tree with built-in disk persistence (`setPersistenceEnabled(true)`).
- **Pattern:**
  - `FirebaseDatabase.getInstance().setPersistenceEnabled(true)` (in `onCreate` before `getReference`).
  - `db = FirebaseDatabase.getInstance().getReference("TabelMahasiswa")`
  - `db.addValueEventListener(object : ValueEventListener { onDataChange / onCancelled })`
  - Model class with nullable `var` defaults (`class Mahasiswa { var namaMhs: String? = null }`) + `iterator.next().getValue<Mahasiswa>()!!`.
  - Write: `db.child(key).setValue(model)` / `db.child(key).removeValue()`.

### Pertemuan 04 — Firebase Authentication
- **When to use:** Email/password login, registration, profile display name, email verification.
- **Pattern:**
  - `auth = Firebase.auth`
  - Sign in: `auth.signInWithEmailAndPassword(email, pass).addOnCompleteListener { if (it.isSuccessful) { if (currentUser!!.isEmailVerified) ... } }`
  - Sign up: `auth.createUserWithEmailAndPassword(email, pass)` -> `currentUser!!.updateProfile(userProfileChangeRequest { displayName = ... })` -> `currentUser!!.sendEmailVerification()`.
  - Sign out: `auth.signOut(); finish()`.

### Pertemuan 05 — Firebase Cloud Messaging (FCM)
- **When to use:** Push notifications to topic subscribers or specific device tokens.
- **Manifest:** `<service android:name=".MyFirebaseMessagingService" android:exported="false">` with `com.google.firebase.MESSAGING_EVENT` intent-filter, plus `default_notification_channel_id` metadata.
- **Permissions:** Request `Manifest.permission.POST_NOTIFICATIONS` at runtime on `Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU` via `ActivityResultContracts.RequestPermission()`.
- **MainActivity (`onResume`):** Create `NotificationChannel` (`Build.VERSION_CODES.O`), call `Firebase.messaging.subscribeToTopic(TOPIC)`, and retrieve token via `Firebase.messaging.token.addOnCompleteListener`.
- **Service (`FirebaseMessagingService`):** Override `onNewToken` and `onMessageReceived(message: RemoteMessage)` -> extract `message.notification` & `message.data` -> build `PendingIntent` with `FLAG_ONE_SHOT or PendingIntent.FLAG_IMMUTABLE` -> `NotificationCompat.Builder` + `NotificationManager.notify`.

### Pertemuan 06 — Firebase In-App Messaging
- **When to use:** Promotional pop-up banners/modals triggered by app launch or Analytics events.
- **Dependencies:** `firebase-inappmessaging-display` + `firebase-analytics`.
- **Testing:** Read Firebase Installation ID from Logcat and register it as a test device in Firebase Console.

### Pertemuan 07 — Supabase Storage + Firestore
- **When to use:** Binary media hosting (images, PDFs, docs, video) where public URLs are stored in Firestore.
- **Dependencies:** `io.github.jan-tennert.supabase:bom`, `storage-kt`, `io.ktor:ktor-client-android`, `com.squareup.picasso:picasso`.
- **Pattern:**
  - Initialize client: `createSupabaseClient(supabaseUrl, supabaseKey) { install(Storage) }`
  - Pick file via `Intent.ACTION_GET_CONTENT` with MIME type (`image/*`, `application/pdf`, etc.).
  - Upload inside `lifecycleScope.launch`:
    ```kotlin
    val bytes = contentResolver.openInputStream(uri).use { it!!.readBytes() }
    val bucket = supabase.storage.from("pub_storage")
    bucket.uploadAsFlow(path = fileName, data = bytes, options = { upsert = false }).collect {
        when (it) {
            is UploadStatus.Progress -> { /* update UI */ }
            is UploadStatus.Success -> {
                val url = bucket.publicUrl(fileName)
                // save metadata + url to Firestore
            }
        }
    }
    ```
  - Render list with `CustomAdapter : BaseAdapter()` using `ViewHolder` and `Picasso.get().load(uri).into(holder.imv)`.

### Pertemuan 09 — OpenStreetMap (OSMdroid) Lanjut
- **When to use:** Maps, GPS tracking, geocoding, driving/walking routes, polylines, polygons.
- **Dependencies:** `AirLocation`, `osmdroid-android:6.1.10`, `osmbonuspack:6.9.0`, `kotlinx-coroutines-core`.
- **Critical Init:** `Configuration.getInstance().load(applicationContext, PreferenceManager.getDefaultSharedPreferences(applicationContext))` in `onCreate`; forward `map.onResume()` / `map.onPause()`, and `airLocation.onRequestPermissionsResult` / `airLocation.onActivityResult`.
- **Overlays:** `CompassOverlay`, `MyLocationNewOverlay(GpsMyLocationProvider(...), map)`, `Marker`, `Polyline`, `Polygon`.
- **Routing (`OSRMRoadManager`) & Geocoding:** Run `roadManager.getRoad(waypoints)` inside `lifecycleScope.launch(Dispatchers.IO)` and update map overlays inside `withContext(Dispatchers.Main)`.

### Pertemuan 10 — WebView & Fragment Switching
- **When to use:** Embedding web pages inside an Android `Fragment` with `BottomNavigationView`.
- **Pattern:**
  - Store shared URL in `GlobalVariables : Application() { companion object { var url = "" } }`.
  - Configure `WebSettings` (`javaScriptEnabled = true`, `domStorageEnabled = true`, `useWideViewPort = true`, `WebViewClient()`).
  - Handle hardware Back button via `onKeyDown(KeyEvent.KEYCODE_BACK)` checking `webV.canGoBack()`.
  - Swap fragment into `FrameLayout` and toggle `View.VISIBLE` / `View.GONE`.

### Pertemuan 11 — AES Encryption (AES/CBC/PKCS5Padding)
- **When to use:** Symmetric encryption/decryption of sensitive local strings.
- **Pattern:**
  - Validate key length strictly: `panjangKey = setOf(16, 24, 32)` bytes -> `SecretKeySpec(secret.toByteArray(), "AES")`.
  - Generate random 16-byte IV with `SecureRandom().nextBytes(iv)` -> `IvParameterSpec(iv)`.
  - `Cipher.getInstance("AES/CBC/PKCS5PADDING")`: prepend `dummyStr = "0000000000000000:;"` before encrypting and strip via `StringTokenizer(..., ":;")` on decrypt; encode/decode ciphertext with `android.util.Base64`.

### Pertemuan 12 — Threads & Coroutines
- **When to use:** Any network, disk, or SQLite/Firebase batch operation that must not block the Main/UI thread (avoiding ANR).
- **Pattern:**
  - `lifecycleScope.launch` -> `launch(Dispatchers.IO)` -> `async { ... }` / `.await()` -> `withContext(Dispatchers.Main)` for UI updates.
  - Bridge callback-based Firebase APIs to `suspend fun` using `suspendCoroutine { cont -> ... cont.resume(true) / cont.resumeWithException(e) }`.
  - Guard shared counters across coroutines with `Mutex` (`mutex.withLock { ... }`).
  - `SqliteDbHelper : SQLiteOpenHelper` with `writableDatabase`, `ContentValues`, and `db.insert(...) != -1L`.

### Pertemuan 13 — CameraX + OpenCV
- **When to use:** Live camera preview, photo capture to `MediaStore`, torch/camera switching, and real-time image processing (e.g., Sobel edge detection).
- **Dependencies:** `camera-camera2`, `camera-lifecycle`, `camera-view`, `org.opencv:opencv:4.10.0`, `com.guolindev.permissionx:permissionx:1.8.1`.
- **Manifest/Gradle:** `packaging { jniLibs { useLegacyPackaging = true } }`.
- **Pattern:**
  - Init OpenCV: `OpenCVLoader.initLocal()` in `onCreate`.
  - Request `CAMERA` with `PermissionX.init(this).permissions(...).request { ... }`.
  - Bind `Preview`, `ImageCapture`, `ImageAnalysis` (`STRATEGY_KEEP_ONLY_LATEST`) via `ProcessCameraProvider.getInstance(this)` -> `unbindAll()` -> `bindToLifecycle(...)`.
  - Release every `Mat` (`mat.release()`) in OpenCV functions and call `imageProxy.close()` + `cameraExecutor.shutdown()` in `onDestroy()`.

### Pertemuan 14 — CameraX + TensorFlow Lite (Teachable Machine)
- **When to use:** Offline, low-latency on-device image classification using `.tflite` + `labels.txt` in `app/src/main/assets/`.
- **Gradle:** `androidResources { noCompress += "tflite" }` so TFLite models can be memory-mapped.
- **Pattern:**
  - `TFLiteClassifier`: memory-map `model.tflite` via `FileChannel.map(READ_ONLY, ...)`, configure `Interpreter.Options().setNumThreads(4)`, auto-detect `DataType.UINT8` vs `FLOAT32` (`(pixel - 127.5f) / 127.5f`), and close in `onDestroy()`.
  - Backpressure guard: `val isAnalyzingFrame = AtomicBoolean(false)` using `compareAndSet(false, true)` and resetting in `finally { imageProxy.close(); isAnalyzingFrame.set(false) }`.
  - Pre-process `ImageProxy`: `toBitmap()` -> `rotateBitmap(..., isMirrored = isFrontCamera)` -> `cropToSquare(...)`.
  - Wrap `ImageCapture.takePicture` in `suspendCancellableCoroutine`.

### Pertemuan 15 — Gemini AI Chatbot
- **When to use:** Conversational AI features in Android using Google Generative AI SDK.
- **Dependencies:** `com.google.ai.client.generativeai:generativeai:0.9.0`, `lifecycle-viewmodel-ktx`, `kotlinx-coroutines-android`, `io.noties.markwon:core:4.6.2`.
- **Pattern:**
  - `ChatViewModel : ViewModel()` holds `GenerativeModel(modelName = "gemini-3.5-flash-lite", apiKey = BuildConfig.GEMINI_AI_KEY, systemInstruction = content { text("...") })` and `chatSession = genModel.startChat()`.
  - Expose `private val _message = MutableStateFlow<List<Chat>>(emptyList())` and `val message: StateFlow<List<Chat>> = _message`.
  - Launch API calls in `viewModelScope.launch { ... }` with `try/catch`.
  - Collect in `MainActivity` via `lifecycleScope.launch { viewModel.message.collect { ... } }`, render Markdown with `Markwon.create(this).setMarkdown(b.txResponse, ...)` and auto-scroll `b.scView.post { b.scView.fullScroll(View.FOCUS_DOWN) }`.

---

## 3. Reasoning & Decision Guide for PesenHub Jenggirat

1. **Dual-Database Reasoning (Firestore + SQLite):**
   - Use **Cloud Firestore** (`addSnapshotListener`) for live, multi-device state (`orders`, `menus`) shared with `web/`.
   - Use **SQLite (`DBOpenHelper`)** for final, immutable `COMPLETED` order history so the outlet retains offline access and fast local revenue summaries.
2. **Thread & Lifecycle Safety:**
   - Never run network/OSRM/Supabase/TFLite/SQLite batch work on the main thread. Use `lifecycleScope.launch(Dispatchers.IO)` and switch back with `withContext(Dispatchers.Main)`.
   - Always close `ImageProxy`, `Mat`, `TFLiteClassifier`, and `ExecutorService` in `finally` / `onDestroy()`.
3. **UI Consistency:**
   - Keep `ViewBinding` + `View.OnClickListener` + `ed`/`tx`/`btn`/`ls`/`sp` ID conventions consistent with existing Activities and Fragments in `app/src/main/java/com/pesenhub/jenggirat/`.
4. **Secrets & Config:**
   - Store keys like `GEMINI_AI_KEY` in `local.properties` (gitignored) and expose via `buildConfigField`, never in source files.
