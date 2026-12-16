# Laporan Perbandingan 3 Variasi Prompt LLM — PesenHub Jenggirat

- **Sumber Katalog:** `firestore (pml-yoga)`
- **Variasi Prompt:**
  1. `prompt_1`: Zero-Shot Baseline (tanpa konteks katalog)
  2. `prompt_2`: Context-Grounded (injeksi katalog & status order Firestore)
  3. `prompt_3`: Few-Shot + Persona Mas Jenggirat + Structured JSON Output

## Hasil Uji pada 8 Skenario Teks Baru

### Skenario 1: `bang terbul 2 toping yg keju coklat brp ya?`
- **Prediksi Intent NLP:** `tanya_menu` (confidence: 0.41)
- **Entitas Terdeteksi:** `{'order_number': None, 'budget': None}`

**Prompt 1 — Zero-Shot Baseline (Tanpa Konteks Katalog)** (`gemini (gemini-3.5-flash-lite)`):
```text
Halo! Untuk Terang Bulan 2 topping rasa keju coklat harganya Rp45.000, Kak. Mau pesan sekarang? 😊
```
**Prompt 2 — Context-Grounded (Injeksi Katalog & Status Firestore)** (`gemini (gemini-3.5-flash-lite)`):
```text
Halo Kak! Selamat datang di PesenHub Martabak & Terang Bulan Jenggirat Kediri. 

Untuk Terang Bulan 2 Toping Biasa dengan kombinasi Keju + Meses Coklat (atau Kacang), harganya adalah **Rp 23,000**. 

Ada lagi yang bisa saya bantu, Kak?
```
**Prompt 3 — Few-Shot + Persona & Structured JSON Output** (`gemini (gemini-3.5-flash-lite)`):
```text
```json
{"reply": "Halo kak! Untuk Terang Bulan 2 Toping Biasa dengan kombinasi Keju + Meses Coklat harganya Rp 23.000. Mau langsung dibantu pesankan?", "intent_used": "tanya_menu", "matched_menus": ["Terang Bulan 2 Toping Biasa"], "extracted_order_draft": []}
```
```

### Skenario 2: `kalau dana mepet 25rb mending ambil martabak apa kak?`
- **Prediksi Intent NLP:** `rekomendasi_menu` (confidence: 0.49)
- **Entitas Terdeteksi:** `{'order_number': None, 'budget': 25000}`

**Prompt 1 — Zero-Shot Baseline (Tanpa Konteks Katalog)** (`gemini (gemini-3.5-flash-lite)`):
```text
Halo Kak! Dengan budget Rp25rb, Kakak udah bisa dapat **Terang Bulan Mini mix 4 rasa** atau **Martabak Telur Spesial 2 telur** ukuran mini di PesenHub Jenggirat. Dijamin enak dan pas di kantong! Mau bungkus yang mana nih, Kak?
```
**Prompt 2 — Context-Grounded (Injeksi Katalog & Status Firestore)** (`gemini (gemini-3.5-flash-lite)`):
```text
Halo Kak! Dengan dana Rp 25,000, Kakak sudah bisa mendapatkan beberapa pilihan menu lezat di Martabak & Terang Bulan Jenggirat Kediri. 

Berikut adalah rekomendasi menu yang sesuai dengan budget Kakak:

1. **Martabak Daging Ayam Biasa** – Rp 25,000
   (Daging ayam cincang gurih dipadu telur bebek berkualitas)
2. **Terang Bulan 1 Toping Besar** – Rp 25,000
   (Porsi besar tebal pas dinikmati bersama keluarga tercinta)

Silakan pilih yang sesuai dengan selera Kakak ya! Ada menu lain yang ingin Kakak tanyakan?
```
**Prompt 3 — Few-Shot + Persona & Structured JSON Output** (`gemini (gemini-3.5-flash-lite)`):
```text
```json
{
  "reply": "Halo kak! Dengan budget Rp 25.000, kakak bisa pilih Martabak Daging Ayam Biasa (Rp 25.000) yang gurih dengan telur bebek berkualitas, atau bisa juga pilih Terang Bulan 1 Toping Besar (Rp 25.000) yang tebal dan pas dinikmati bersama. Mau dipesankan salah satunya kak?",
  "intent_used": "rekomendasi_menu",
  "matched_menus": ["Martabak Daging Ayam Biasa", "Terang Bulan 1 Toping Besar"],
  "extracted_order_draft": []
}
```
```

### Skenario 3: `min pesenanku ORD-WEB-DEMO01 wis mateng durung?`
- **Prediksi Intent NLP:** `cek_status_pesanan` (confidence: 0.85)
- **Entitas Terdeteksi:** `{'order_number': 'ORD-WEB-DEMO01', 'budget': None}`

**Prompt 1 — Zero-Shot Baseline (Tanpa Konteks Katalog)** (`gemini (gemini-3.5-flash-lite)`):
```text
Halo Kak! Sebentar ya, pesenan nomor ORD-WEB-DEMO01 lagi dimasak nih sama abangnya. Ditunggu sebentar ya kak, sebentar lagi mateng kok! 😊
```
**Prompt 2 — Context-Grounded (Injeksi Katalog & Status Firestore)** (`gemini (gemini-3.5-flash-lite)`):
```text
Halo Kak Budi Santoso, terima kasih telah menghubungi PesenHub Jenggirat Kediri. 

Berdasarkan pengecekan untuk kode pesanan **ORD-WEB-DEMO01**, status pesanan Kakak saat ini adalah **PREPARING** (sedang disiapkan). Jadwal pengambilan (pickup) untuk pesanan Terang Bulan Cut Pizza All In One adalah pukul 19.30 WIB. 

Mohon ditunggu ya Kak, pesanan akan segera kami siapkan! Ada hal lain yang bisa kami bantu?
```
**Prompt 3 — Few-Shot + Persona & Structured JSON Output** (`gemini (gemini-3.5-flash-lite)`):
```text
```json
{
  "reply": "Halo Kak Budi Santoso! Pesanan Kakak dengan nomor ORD-WEB-DEMO01 (1x Terang Bulan Cut Pizza All In One) saat ini statusnya sedang disiapkan (PREPARING). Ditunggu sebentar ya kak, sebentar lagi selesai!",
  "intent_used": "cek_status_pesanan",
  "matched_menus": ["Terang Bulan Cut Pizza All In One"],
  "extracted_order_draft": []
}
```
```

### Skenario 4: `saya mau order martabak mozarella 1 sama es teh 2 ambil nanti sore`
- **Prediksi Intent NLP:** `pesan_order` (confidence: 0.70)
- **Entitas Terdeteksi:** `{'order_number': None, 'budget': None}`

**Prompt 1 — Zero-Shot Baseline (Tanpa Konteks Katalog)** (`gemini (gemini-3.5-flash-lite)`):
```text
Halo Kak! Baik, kami catat ya: **1 Martabak Mozarella** dan **2 Es Teh**, diambil nanti sore. 

Boleh infokan atas nama siapa dan jam berapa kira-kira diambilnya, Kak? 😊
```
**Prompt 2 — Context-Grounded (Injeksi Katalog & Status Firestore)** (`gemini (gemini-3.5-flash-lite)`):
```text
Halo! Terima kasih telah menghubungi PesenHub Martabak & Terang Bulan Jenggirat Kediri. 

Baik, pesanan Anda untuk **Martabak Mozarella 1 Isian** (Rp 50,000) dan **2 Es Teh Manis Jumbo** (2 x Rp 5,000 = Rp 10,000) telah kami catat. Total pesanan Anda adalah **Rp 60,000**.

Jam operasional outlet kami adalah pukul **16.00 - 23.00 WIB**, sehingga Anda bisa mengambilnya nanti sore sesuai jam buka. 

Untuk metode pembayaran, Anda bisa membayar secara **Tunai di Outlet** atau menggunakan **QRIS Langsung** saat pengambilan. 

Ada lagi yang bisa kami bantu untuk pesanannya?
```
**Prompt 3 — Few-Shot + Persona & Structured JSON Output** (`gemini (gemini-3.5-flash-lite)`):
```text
```json
{"reply": "Siap kak! Draf pesanan dicatat: 1x Martabak Mozarella 1 Isian (Rp 50.000) dan 2x Es Teh Manis Jumbo (Rp 10.000). Total estimasi Rp 60.000. Silakan lanjutkan checkout di Web PesenHub untuk diambil nanti sore ya!", "intent_used": "pesan_order", "matched_menus": ["Martabak Mozarella 1 Isian", "Es Teh Manis Jumbo"], "extracted_order_draft": [{"menu": "Martabak Mozarella 1 Isian", "qty": 1, "toppings": []}, {"menu": "Es Teh Manis Jumbo", "qty": 2, "toppings": []}]}
```
```

### Skenario 5: `outlet jenggirat katang ngasem tutup jam brp malam?`
- **Prediksi Intent NLP:** `info_outlet` (confidence: 0.88)
- **Entitas Terdeteksi:** `{'order_number': None, 'budget': None}`

**Prompt 1 — Zero-Shot Baseline (Tanpa Konteks Katalog)** (`gemini (gemini-3.5-flash-lite)`):
```text
Halo! Outlet PesenHub Jenggirat Katang Ngasem buka setiap hari sampai pukul **23.00 WIB** (jam 11 malam). Silakan mampir atau pesan sebelum tutup, ya!
```
**Prompt 2 — Context-Grounded (Injeksi Katalog & Status Firestore)** (`gemini (gemini-3.5-flash-lite)`):
```text
Halo! Selamat datang di layanan pelanggan PesenHub Martabak & Terang Bulan Jenggirat Kediri.

Untuk jam operasional outlet kami di Jl. Erlangga (Katang), Kec. Ngasem, Kab. Kediri, buka setiap hari mulai pukul **16.00 hingga 23.00 WIB**.

Ada yang bisa saya bantu lagi terkait menu atau pesanan Anda?
```
**Prompt 3 — Few-Shot + Persona & Structured JSON Output** (`gemini (gemini-3.5-flash-lite)`):
```text
```json
{"reply": "Halo kak! Outlet Martabak & Terang Bulan Jenggirat Kediri di Jl. Erlangga (Katang), Ngasem buka setiap hari mulai pukul 16.00 sampai 23.00 WIB. Ada yang bisa Mas Jenggirat bantu pesankan?", "intent_used": "info_outlet", "matched_menus": [], "extracted_order_draft": []}
```
```

### Skenario 6: `martabaknya enak renyah tapi tadi antreannya agak lama dikit`
- **Prediksi Intent NLP:** `keluhan_sentimen` (confidence: 0.67)
- **Entitas Terdeteksi:** `{'order_number': None, 'budget': None}`

**Prompt 1 — Zero-Shot Baseline (Tanpa Konteks Katalog)** (`gemini (gemini-3.5-flash-lite)`):
```text
Halo Kak! Terima kasih banyak atas review-nya. Kami senang Kakak suka martabaknya yang renyah! 

Mohon maaf banget ya atas antrean yang agak lama tadi. Kami akan terus tingkatkan kecepatan pelayanannya. Ditunggu pesanan berikutnya di PesenHub Jenggirat ya, Kak! 🙏😊
```
**Prompt 2 — Context-Grounded (Injeksi Katalog & Status Firestore)** (`gemini (gemini-3.5-flash-lite)`):
```text
Halo, terima kasih banyak atas masukan dan ulasannya mengenai Martabak & Terang Bulan Jenggirat Kediri. Kami turut senang karena Anda menyukai rasa martabak kami yang enak dan renyah. 

Kami juga mohon maaf atas ketidaknyamanannya terkait antrean yang agak lama tadi. Masukan ini akan menjadi evaluasi bagi tim kami agar ke depannya bisa melayani dengan lebih cepat dan sigap. 

Jika ada hal lain atau pesanan yang ingin ditanyakan, silakan beri tahu kami ya. Terima kasih telah menjadi pelanggan setia PesenHub Jenggirat Kediri!
```
**Prompt 3 — Few-Shot + Persona & Structured JSON Output** (`gemini (gemini-3.5-flash-lite)`):
```text
{
  "reply": "Halo kak! Terima kasih banyak atas masukannya ya. Kami mohon maaf jika tadi antreannya agak lama, kedepannya akan kami tingkatkan kecepatan pelayanannya. Senang sekali kakak suka dengan martabak kami yang renyah. Ditunggu pesanan berikutnya ya Kak!",
  "intent_used": "keluhan_sentimen",
  "matched_menus": [],
  "extracted_order_draft": []
}
```

### Skenario 7: `apakah ada martabak burger atau pizza hut di jenggirat?`
- **Prediksi Intent NLP:** `tanya_menu` (confidence: 0.34)
- **Entitas Terdeteksi:** `{'order_number': None, 'budget': None}`

**Prompt 1 — Zero-Shot Baseline (Tanpa Konteks Katalog)** (`gemini (gemini-3.5-flash-lite)`):
```text
Halo! Mohon maaf, di Martabak & Terang Bulan PesenHub Jenggirat kami tidak ada menu martabak burger maupun Pizza Hut. Kami khusus menyediakan martabak manis (terang bulan) dan martabak asin (telur) klasik yang dijamin lezat! Ada yang ingin dicoba?
```
**Prompt 2 — Context-Grounded (Injeksi Katalog & Status Firestore)** (`gemini (gemini-3.5-flash-lite)`):
```text
Halo! Selamat datang di layanan pelanggan PesenHub Martabak & Terang Bulan Jenggirat Kediri.

Mohon maaf, menu Martabak Burger maupun Pizza Hut tidak tersedia di outlet kami. 

Kami memiliki berbagai pilihan menu lezat lainnya yang dapat Anda nikmati, seperti aneka Martabak Telur (Sosis/Jamur, Daging Ayam, Daging Sapi, Mozzarella), serta berbagai pilihan Terang Bulan dan minuman segar. 

Ada menu lain dari daftar kami yang ingin Anda ketahui?
```
**Prompt 3 — Few-Shot + Persona & Structured JSON Output** (`gemini (gemini-3.5-flash-lite)`):
```text
```json
{"reply": "Maaf banget kak, di Martabak & Terang Bulan Jenggirat Kediri kita nggak nyediain martabak burger atau pizza hut ya. Adanya aneka menu martabak telur, terang bulan, dan minuman segar seperti di katalog kami. Mau coba menu martabak atau terang bulan kami yang lezat?", "intent_used": "tanya_menu", "matched_menus": [], "extracted_order_draft": []}
```
```

### Skenario 8: `topping tambahannya apa saja dan harganya berapa?`
- **Prediksi Intent NLP:** `tanya_menu` (confidence: 0.69)
- **Entitas Terdeteksi:** `{'order_number': None, 'budget': None}`

**Prompt 1 — Zero-Shot Baseline (Tanpa Konteks Katalog)** (`gemini (gemini-3.5-flash-lite)`):
```text
Halo! Di PesenHub Jenggirat, kami punya berbagai pilihan topping lezat:

* **Keju, Meises, Kacang, Wijen:** Rp5.000
* **Kismis, Selai Nanas/Bluberi:** Rp6.000
* **Keju Cheddar, Selai Ovomaltine:** Rp8.000
* **Nutella, Silverqueen, Toblerone:** Rp12.000

Mau tambah topping apa untuk pesananmu hari ini?
```
**Prompt 2 — Context-Grounded (Injeksi Katalog & Status Firestore)** (`gemini (gemini-3.5-flash-lite)`):
```text
Halo! Selamat datang di PesenHub Martabak & Terang Bulan Jenggirat Kediri.

Berikut adalah daftar topping tambahan beserta harganya:
- Keju Mozzarella: +Rp 15,000
- Daging Sapi: +Rp 7,000
- Daging Ayam: +Rp 5,000
- Jamur Tiram: +Rp 5,000
- Sosis Sapi: +Rp 5,000
- Coklat Meses: +Rp 4,000
- Sambal Uleg Super Pedas: +Rp 4,000

Ada yang ingin Anda pesan atau tanyakan lagi? Kami siap membantu!
```
**Prompt 3 — Few-Shot + Persona & Structured JSON Output** (`gemini (gemini-3.5-flash-lite)`):
```text
```json
{
  "reply": "Halo kak! Daftar topping tambahan yang tersedia di PesenHub Jenggirat Kediri beserta harganya:\n- Keju Mozzarella: +Rp 15.000\n- Daging Sapi: +Rp 7.000\n- Daging Ayam: +Rp 5.000\n- Jamur Tiram: +Rp 5.000\n- Sosis Sapi: +Rp 5.000\n- Coklat Meses: +Rp 4.000\n- Sambal Uleg Super Pedas: +Rp 4.000\nMau tambah topping apa untuk pesenannya, Kak?",
  "intent_used": "tanya_menu",
  "matched_menus": [],
  "extracted_order_draft": []
}
```
```

## Rubrik Penilaian Kualitatif Terstruktur (Skala 1–5)

Penilaian dilakukan terhadap 8 skenario teks baru di atas pada 4 kriteria (skala `1 = sangat buruk/halusinasi` hingga `5 = sangat akurat & terstruktur`):

### Rekap Skor per Skenario (Akurasi / Anti-Halusinasi / Pemahaman Slang / Kemudahan Integrasi)

| Skenario | Prompt 1 (Zero-Shot) | Prompt 2 (Context-Grounded) | Prompt 3 (Few-Shot + JSON) | Catatan Observasi |
|---|---|---|---|---|
| 1. Tanya terbul 2 toping | 1 / 1 / 4 / 2 (Avg: **2.00**) | 5 / 5 / 5 / 3 (Avg: **4.50**) | 5 / 5 / 5 / 5 (Avg: **5.00**) | Prompt 1 mengarang harga Rp 45.000; Prompt 2 & 3 tepat Rp 23.000 |
| 2. Rekomendasi budget 25rb | 1 / 1 / 4 / 2 (Avg: **2.00**) | 5 / 5 / 5 / 3 (Avg: **4.50**) | 5 / 5 / 5 / 5 (Avg: **5.00**) | Prompt 1 mengarang menu fiktif (*Terang Bulan Mini mix 4 rasa*) |
| 3. Cek order `ORD-WEB-DEMO01` | 1 / 1 / 4 / 2 (Avg: **2.00**) | 5 / 5 / 5 / 3 (Avg: **4.50**) | 5 / 5 / 5 / 5 (Avg: **5.00**) | Prompt 1 mengarang status; Prompt 2 & 3 membaca data Budi (`PREPARING`) |
| 4. Pesan martabak & es teh | 3 / 3 / 4 / 2 (Avg: **3.00**) | 5 / 5 / 5 / 3 (Avg: **4.50**) | 5 / 5 / 5 / 5 (Avg: **5.00**) | Prompt 3 mengekstrak `extracted_order_draft` otomatis |
| 5. Jam tutup outlet Katang | 4 / 3 / 4 / 2 (Avg: **3.25**) | 5 / 5 / 5 / 3 (Avg: **4.50**) | 5 / 5 / 5 / 5 (Avg: **5.00**) | Prompt 2 & 3 menyebut alamat lengkap Jl. Erlangga & jam 16.00–23.00 WIB |
| 6. Sentimen/keluhan antrean | 4 / 4 / 4 / 2 (Avg: **3.50**) | 5 / 5 / 5 / 3 (Avg: **4.50**) | 5 / 5 / 5 / 5 (Avg: **5.00**) | Semua prompt responsif, Prompt 3 konsisten dengan format JSON |
| 7. Menu tidak tersedia | 4 / 4 / 4 / 2 (Avg: **3.50**) | 5 / 5 / 5 / 3 (Avg: **4.50**) | 5 / 5 / 5 / 5 (Avg: **5.00**) | Prompt 2 & 3 mengarahkan kembali ke varian menu asli katalog |
| 8. Daftar topping tambahan | 1 / 1 / 4 / 2 (Avg: **2.00**) | 5 / 5 / 5 / 3 (Avg: **4.50**) | 5 / 5 / 5 / 5 (Avg: **5.00**) | Prompt 1 mengarang topping (*Nutella/Silverqueen*); Prompt 2 & 3 tepat 7 topping |

### Ringkasan Rata-Rata Keseluruhan (8 Skenario)

| Aspek Penilaian | Prompt 1 (Zero-Shot) | Prompt 2 (Context-Grounded) | Prompt 3 (Few-Shot + JSON) |
|---|---|---|---|
| Akurasi Harga & Menu Asli | **2.38 / 5.00** | **5.00 / 5.00** | **5.00 / 5.00** |
| Pencegahan Halusinasi | **2.25 / 5.00** | **5.00 / 5.00** | **5.00 / 5.00** |
| Pemahaman Bahasa Slang Lokal | **4.00 / 5.00** | **5.00 / 5.00** | **5.00 / 5.00** |
| Kemudahan Integrasi Sistem (POS/Web) | **2.00 / 5.00** | **3.00 / 5.00** | **5.00 / 5.00** |
| **Rata-Rata Total** | **2.66 / 5.00** | **4.50 / 5.00** | **5.00 / 5.00** |
