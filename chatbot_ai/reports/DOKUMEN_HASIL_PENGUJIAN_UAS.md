# Dokumen Hasil Pengujian & Laporan Project UAS Kecerdasan Buatan

**Mata Kuliah:** Kecerdasan Buatan (Desember 2026)  
**Program Studi / Kelas:** D3 Manajemen Informatika / MI 3 C, D — PSDKU Politeknik Negeri Malang Kota Kediri  
**Dosen Pengampu:** Abidatul Izzah, M.Kom  
**Topik Pilihan:** NLP dan LLM (Chatbot AI Terintegrasi PesenHub Jenggirat)  
**Platform Implementasi:** Aplikasi Web (Python Flask) terhubung dengan `pesenhub_web` (Laravel) & Android PesenHub melalui Cloud Firestore (`pml-yoga`)  
**Anggota Kelompok (2 Mahasiswa):**
1. Yoga Ananda Sabila Rizqi *(NIM: isi sebelum dikumpulkan)*
2. *(Nama Anggota 2 & NIM: isi sebelum dikumpulkan)*

---

## 1. Sumber dan Karakteristik Dataset
- **Dataset Utama (`chatbot_ai/data/dataset_intent.csv`):** Dikumpulkan sendiri berdasarkan skenario percakapan pelanggan Martabak & Terang Bulan Jenggirat Kediri dan diselaraskan dengan katalog menu resmi `pesenhub_web`.
- **Jumlah Sampel:** 210 kalimat berlabel pada 6 kelas intent (masing-masing 35 kalimat seimbang):
  - `tanya_menu`, `rekomendasi_menu`, `cek_status_pesanan`, `pesan_order`, `info_outlet`, `keluhan_sentimen`.
- **Karakteristik Teks:** Bahasa Indonesia kasual bercampur singkatan dan istilah lokal Kediri/kuliner (contoh: `terbul`, `moza`, `brp`, `gak`, `wis`, `durung`, `pesenan`).
- **Data Konteks Real-Time:** Koleksi Cloud Firestore `menus` dan `orders` (project `pml-yoga`), serta cadangan katalog lokal (`chatbot_ai/data/catalog_fallback.json`).

## 2. Pipeline Preprocessing Teks (`chatbot_ai/nlp_pipeline.py`)
Setiap input teks pelanggan melalui tahapan:
1. **Cleaning & Case Folding (`clean_text`):** Mengubah huruf menjadi kecil, menghapus URL dan tanda baca berlebih, sambil mempertahankan tanda `-` agar kode pesanan (`ORD-WEB-...`) tetap utuh.
2. **Normalisasi Slang (`normalize_slang`):** Menggunakan kamus `SLANG_MAP` (contoh: `terbul` → `terang bulan`, `moza` → `mozzarella`, `brp` → `berapa`, `wis` → `sudah`, `durung` → `belum`).
3. **Tokenisasi & Stopword Removal (`preprocess_text`):** Memecah teks menjadi token dan membuang kata hubung umum sambil mempertahankan kata kunci tanya, negasi, dan jumlah item.
4. **Ekstraksi Entitas (`extract_entities`):** Menangkap nomor pesanan (`ORD-...`) dan nominal budget (mis. `25rb` → `25000`).

## 3. Hasil Evaluasi Model NLP (Hold-Out Test 80:20)
Model **TF-IDF (unigram + bigram) + Logistic Regression** dievaluasi menggunakan skrip `train_and_evaluate.py` (168 data latih / 42 data uji):

- **Accuracy:** `0.8810` (88.10%)
- **Precision (Macro):** `0.9028`
- **Recall (Macro):** `0.8810`
- **F1-Score (Macro):** `0.8827`

Detail per kelas dan matriks konfusi tersedia di `chatbot_ai/reports/nlp_evaluation.md`.

### Hasil Pengujian terhadap Teks Baru (6 Kalimat di Luar Dataset Latih)
| No | Input Teks Baru | Hasil Preprocessing | Ekspektasi | Prediksi | Confidence | Status |
|---|---|---|---|---|---|---|
| 1 | bang terbul 2 toping yg keju coklat brp ya? | `terang bulan 2 topping keju coklat berapa` | `tanya_menu` | `tanya_menu` | 0.56 | Sesuai |
| 2 | kalau dana mepet 25rb mending ambil martabak apa kak? | `kalau dana mepet 25rb mending ambil martabak apa` | `rekomendasi_menu` | `rekomendasi_menu` | 0.67 | Sesuai |
| 3 | min pesenanku ORD-WEB-DEMO01 wis mateng durung? | `pesanan ord-web-demo01 sudah mateng belum` | `cek_status_pesanan` | `cek_status_pesanan` | 0.78 | Sesuai |
| 4 | saya mau order martabak mozarella 1 sama es teh 2 ambil nanti sore | `mau pesan martabak mozzarella 1 es teh 2 ambil nanti sore` | `pesan_order` | `pesan_order` | 0.63 | Sesuai |
| 5 | outlet jenggirat katang ngasem tutup jam brp malam? | `outlet jenggirat katang ngasem tutup jam berapa malam` | `info_outlet` | `info_outlet` | 0.75 | Sesuai |
| 6 | martabaknya enak renyah tapi tadi antreannya agak lama dikit | `martabaknya enak renyah tapi tadi antreannya agak lama dikit` | `keluhan_sentimen` | `keluhan_sentimen` | 0.53 | Sesuai |

## 4. Perbandingan 3 Variasi Prompt LLM (`gemini-3.5-flash-lite`)
Uji dilakukan secara live terhadap 8 skenario teks baru dengan sumber katalog Cloud Firestore `pml-yoga`:
1. **Prompt 1 (Zero-Shot Baseline):** Instruksi dasar tanpa konteks katalog. Rata-rata skor: **2.66 / 5.00** (mengalami halusinasi harga Rp 45.000 untuk terbul 2 topping, mengarang menu fiktif, dan mengarang daftar topping seperti Nutella/Silverqueen).
2. **Prompt 2 (Context-Grounded):** Menyuntikkan katalog menu, topping, jam buka, dan status order dari Firestore. Rata-rata skor: **4.50 / 5.00** (akurasi menu & harga 5.00/5.00, bebas halusinasi).
3. **Prompt 3 (Few-Shot + Persona Mas Jenggirat + Structured JSON):** Menambahkan contoh percakapan slang lokal dan output JSON terstruktur (`reply`, `intent_used`, `matched_menus`, `extracted_order_draft`). Rata-rata skor: **5.00 / 5.00**.

Output lengkap ke-8 skenario dapat dilihat di `chatbot_ai/reports/llm_prompt_comparison.md`.

## 5. Penjelasan Inovasi, Perbedaan, Keterbatasan, dan Rencana Pengembangan (Poin 8)
- **Permasalahan Nyata yang Diselesaikan:** Pelanggan Martabak & Terang Bulan Jenggirat sering bingung memilih kombinasi varian/topping sesuai budget, menanyakan progres masakan secara berulang, atau mengirim pesanan dalam kalimat santai bercampur istilah lokal.
- **Inovasi & Perbedaan dengan Aplikasi Sejenis:** Tidak seperti chatbot FAQ statis, sistem ini menggabungkan **klasifikasi intent NLP terukur** dengan **LLM yang terhubung langsung ke Cloud Firestore (`menus` & `orders`) milik ekosistem PesenHub Jenggirat** (Android Kasir/KDS dan Web Pelanggan Laravel), serta terhubung dua arah dari halaman katalog dan halaman lacak pesanan `pesenhub_web`.
- **Keterbatasan:** Respons LLM live bergantung pada koneksi internet dan kuota API Gemini; kosakata slang daerah baru di luar kamus normalisasi perlu diperbarui berkala; ekstraksi draf pesanan pada Prompt 3 masih bersifat pratinjau sebelum checkout.
- **Rencana Pengembangan:** *Auto-checkout* langsung dari draf JSON Prompt 3 ke koleksi `orders` Firestore, dukungan input suara (*Speech-to-Text*), serta integrasi webhook WhatsApp Gateway.

## 6. Lampiran Screenshot Pengujian UI Aplikasi Web Flask
*(Tambahkan 3–4 screenshot sebelum diekspor ke PDF:)*
1. *Screenshot Halaman Chatbot Pelanggan + Inspeksi Pipeline NLP* (`http://127.0.0.1:5000`)
2. *Screenshot Tab Perbandingan 3 Variasi Prompt pada Teks Baru*
3. *Screenshot Tab Evaluasi Model NLP*
4. *Screenshot Integrasi Tombol "🤖 Tanya AI" dari Web PesenHub (`pesenhub_web`) menuju Web Flask*
