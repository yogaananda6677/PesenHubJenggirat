# Laporan Evaluasi Model NLP — Chatbot PesenHub Jenggirat

## 1. Karakteristik Dataset
- **Sumber:** Dikumpulkan sendiri berbasis skenario chat pelanggan Martabak & Terang Bulan Jenggirat Kediri (`data/dataset_intent.csv`).
- **Total Sampel:** 210 kalimat (168 train / 42 test, split 80:20 stratified).
- **Jumlah Kelas Intent:** 6 kelas (`cek_status_pesanan, info_outlet, keluhan_sentimen, pesan_order, rekomendasi_menu, tanya_menu`).

## 2. Hasil Evaluasi Hold-Out Test (20%)
- **Accuracy:** 0.8810 (88.10%)
- **Precision (Macro / Weighted):** 0.9028 / 0.9028
- **Recall (Macro / Weighted):** 0.8810 / 0.8810
- **F1-Score (Macro / Weighted):** 0.8827 / 0.8827

### Classification Report
```text
precision    recall  f1-score   support

cek_status_pesanan       0.88      1.00      0.93         7
       info_outlet       1.00      0.86      0.92         7
  keluhan_sentimen       1.00      0.86      0.92         7
       pesan_order       0.88      1.00      0.93         7
  rekomendasi_menu       1.00      0.71      0.83         7
        tanya_menu       0.67      0.86      0.75         7

          accuracy                           0.88        42
         macro avg       0.90      0.88      0.88        42
      weighted avg       0.90      0.88      0.88        42
```

## 3. Pengujian terhadap Teks Baru (Di Luar Dataset Latih)
- **Akurasi Teks Baru:** 6/6 (100.00%)

| No | Input Teks Baru | Hasil Preprocessing | Ekspektasi | Prediksi | Confidence | Status |
|---|---|---|---|---|---|---|
| 1 | bang terbul 2 toping yg keju coklat brp ya? | `terang bulan 2 topping keju coklat berapa` | `tanya_menu` | `tanya_menu` | 0.36 | Sesuai |
| 2 | kalau dana mepet 25rb mending ambil martabak apa kak? | `kalau dana mepet 25rb mending ambil martabak apa` | `rekomendasi_menu` | `rekomendasi_menu` | 0.45 | Sesuai |
| 3 | min pesenanku ORD-WEB-DEMO01 wis mateng durung? | `pesanan ord-web-demo01 sudah mateng belum` | `cek_status_pesanan` | `cek_status_pesanan` | 0.81 | Sesuai |
| 4 | saya mau order martabak mozarella 1 sama es teh 2 ambil nanti sore | `mau order martabak mozzarella 1 es teh 2 ambil nanti sore` | `pesan_order` | `pesan_order` | 0.63 | Sesuai |
| 5 | outlet jenggirat katang ngasem tutup jam brp malam? | `outlet jenggirat katang ngasem tutup jam berapa malam` | `info_outlet` | `info_outlet` | 0.84 | Sesuai |
| 6 | martabaknya enak renyah tapi tadi antreannya agak lama dikit | `martabaknya enak renyah tapi tadi antreannya agak lama dikit` | `keluhan_sentimen` | `keluhan_sentimen` | 0.56 | Sesuai |
