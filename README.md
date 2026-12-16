# PesenHub Jenggirat — Ekosistem POS, Web Ordering, & Chatbot AI (UAS Kecerdasan Buatan)

Repository ini berisi ekosistem aplikasi **Martabak & Terang Bulan Jenggirat Kediri** yang terhubung secara real-time melalui **Cloud Firestore (`pml-yoga`)**:

1. **[`app/`](app/)** — Aplikasi **Android Native Kotlin** untuk Kasir/POS, Antrean Dapur (KDS), Riwayat Offline (SQLite), Peta OSMdroid, QR Code Scanner/Generator, dan menu shortcut menuju Asisten AI.
2. **[`pesenhub_web/`](pesenhub_web/)** — Aplikasi **Web Pelanggan (Laravel)** untuk pemesanan mandiri (*self-order*), pelacakan status & barcode pengambilan, serta tombol navigasi **`🤖 Tanya AI`** dan **`🤖 Tanya Status ke Chatbot AI`** yang terhubung langsung ke Web Flask Chatbot AI.
3. **[`web/`](web/)** — Versi Web Customer statis (HTML/JS + Firestore) dengan tautan menuju Chatbot AI Flask.
4. **[`chatbot_ai/`](chatbot_ai/)** — **Modul UAS Kecerdasan Buatan (Topik: NLP dan LLM pada Aplikasi Web Flask)** berisi:
   - Dataset percakapan pelanggan & katalog: [`chatbot_ai/data/dataset_intent.csv`](chatbot_ai/data/dataset_intent.csv)
   - Pipeline preprocessing & klasifikasi intent NLP: [`chatbot_ai/nlp_pipeline.py`](chatbot_ai/nlp_pipeline.py)
   - Integrasi Gemini LLM dengan 3 variasi prompt yang dibandingkan: [`chatbot_ai/llm_prompts.py`](chatbot_ai/llm_prompts.py)
   - Klien Firestore REST API: [`chatbot_ai/firestore_client.py`](chatbot_ai/firestore_client.py)
   - Aplikasi Web Flask: [`chatbot_ai/app.py`](chatbot_ai/app.py)
   - Laporan evaluasi metrik NLP & perbandingan 3 prompt: [`chatbot_ai/reports/nlp_evaluation.md`](chatbot_ai/reports/nlp_evaluation.md), [`chatbot_ai/reports/llm_prompt_comparison.md`](chatbot_ai/reports/llm_prompt_comparison.md), dan [`chatbot_ai/reports/DOKUMEN_HASIL_PENGUJIAN_UAS.md`](chatbot_ai/reports/DOKUMEN_HASIL_PENGUJIAN_UAS.md).

## Menjalankan Web Flask + PesenHub Web Secara Bersamaan (Lokal)

1. **Jalankan Chatbot AI Flask (Port 5000):**
   ```powershell
   cd chatbot_ai
   pip install -r requirements.txt
   $env:GEMINI_API_KEY="MASUKKAN_API_KEY_GEMINI_ANDA"
   python app.py
   ```
   Akses di `http://127.0.0.1:5000`.

2. **Jalankan Web Pelanggan Laravel (Port 8000):**
   ```powershell
   cd pesenhub_web
   php artisan serve
   ```
   Akses di `http://127.0.0.1:8000` (klik tombol **Tanya AI** di header atau **Tanya Status ke Chatbot AI** pada halaman status pesanan untuk langsung diarahkan ke Web Flask).
   Jika Web Flask sudah di-deploy ke domain publik, ubah `CHATBOT_WEB_URL` di `.env` Laravel (`pesenhub_web/.env`).
