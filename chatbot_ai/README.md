# Chatbot AI PesenHub Jenggirat (UAS Kecerdasan Buatan 2026/2027)

Modul kecerdasan buatan berbasis **NLP & LLM** yang diimplementasikan pada **Aplikasi Web Flask** dan terhubung dengan data katalog serta status pesanan **PesenHub Jenggirat** (Cloud Firestore + fallback katalog lokal).

## 1. Sumber dan Karakteristik Dataset
- **File dataset:** `data/dataset_intent.csv`
- **Sumber:** Dikumpulkan sendiri berdasarkan skenario percakapan pelanggan Martabak & Terang Bulan Jenggirat Kediri dan data katalog resmi dari `pesenhub_web`.
- **Jumlah data:** 210 kalimat berlabel pada 6 kelas intent (35 kalimat per kelas):
  1. `tanya_menu` (pertanyaan daftar menu, varian, topping, harga)
  2. `rekomendasi_menu` (permintaan saran menu sesuai selera atau budget)
  3. `cek_status_pesanan` (pelacakan status antrean dapur via kode `ORD-...`)
  4. `pesan_order` (niat memesan menu, jumlah, topping, dan metode bayar)
  5. `info_outlet` (alamat Jl. Erlangga Katang Kediri, jam buka 16.00–23.00 WIB, kontak)
  6. `keluhan_sentimen` (ulasan positif, keluhan rasa/waktu tunggu, masukan pelanggan)
- **Karakteristik teks:** Bahasa Indonesia percakapan sehari-hari bercampur slang dan istilah lokal (misalnya `terbul`, `moza`, `brp`, `gak`, `wis`, `durung`, `pesenan`).

## 2. Pipeline Preprocessing Teks (`nlp_pipeline.py`)
1. **Cleaning & Case Folding:** Lowercasing, penghapusan URL dan tanda baca berlebih sambil mempertahankan tanda `-` untuk kode order `ORD-...`.
2. **Normalisasi Slang:** Kamus `SLANG_MAP` mengubah kata singkat/daerah ke bentuk baku (`terbul` → `terang bulan`, `moza` → `mozzarella`, `brp` → `berapa`, `durung` → `belum`, `wis` → `sudah`).
3. **Tokenisasi & Stopword Removal:** Membuang kata hubung tidak penting sambil mempertahankan kata kunci tanya, negasi, dan jumlah item.
4. **Ekstraksi Entitas:** Regex mendeteksi nomor order (`ORD-WEB-...`) dan nominal budget pelanggan (`25rb` → `25000`).

## 3. Model NLP & Integrasi LLM (3 Variasi Prompt)
- **Model NLP:** TF-IDF (unigram + bigram) + **Logistic Regression** untuk klasifikasi intent.
- **Integrasi LLM (`llm_prompts.py`):** Mendukung **Google Gemini API** (`GEMINI_API_KEY`) atau endpoint OpenAI-compatible, dengan 3 variasi prompt yang dibandingkan:
  1. **Prompt 1 — Zero-Shot Baseline:** Instruksi dasar tanpa konteks katalog Firestore.
  2. **Prompt 2 — Context-Grounded:** Menyuntikkan katalog menu, harga `CUSTOMER_WEB`, topping, jam buka, dan status order dari Firestore serta aturan anti-halusinasi.
  3. **Prompt 3 — Few-Shot + Persona & Structured JSON:** Menambahkan contoh *few-shot* slang lokal, persona "Mas Jenggirat", dan keluaran JSON terstruktur (`reply`, `intent_used`, `matched_menus`, `extracted_order_draft`).

## 4. Cara Menjalankan
```bash
cd chatbot_ai
pip install -r requirements.txt

# 1. Latih model NLP dan hasilkan laporan Accuracy, Precision, Recall, F1-Score
python train_and_evaluate.py

# 2. Jalankan perbandingan 3 variasi prompt pada teks baru
python evaluate_prompts.py

# 3. (Opsional) Set GEMINI_API_KEY untuk respons Live LLM
# PowerShell: $env:GEMINI_API_KEY="AIza..."

# 4. Jalankan Web Flask
python app.py
```
Buka `http://127.0.0.1:5000` di browser.

## 5. Inovasi, Perbedaan, Keterbatasan, dan Rencana Pengembangan
- **Permasalahan yang diselesaikan:** Pelanggan martabak/terang bulan kerap kesulitan memilih kombinasi topping/budget, menanyakan status antrean dapur, atau mengetik pesanan dalam bahasa santai yang tidak terstruktur.
- **Perbedaan dengan solusi sejenis:** Chatbot ini memadukan **klasifikasi intent NLP terukur** dengan **LLM yang terhubung langsung ke Firestore `menus` dan `orders` milik PesenHub Jenggirat** (Android Kasir/KDS & Web Pelanggan), bukan sekadar FAQ statis.
- **Keterbatasan:** Kinerja LLM live bergantung pada koneksi internet/kuota API; kata slang baru di luar kamus normalisasi perlu ditambahkan secara berkala.
- **Rencana pengembangan:** Auto-submit draf pesanan dari Prompt 3 langsung ke koleksi `orders` Firestore, dukungan pesan suara (Speech-to-Text), serta integrasi webhook WhatsApp Gateway.
