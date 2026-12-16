"""
Menghasilkan file Laporan_UAS_PesenHub_Jenggirat_AI.docx berdasarkan template
resmi (Template_Laporan_UAS.docx) dengan mempertahankan style, logo Polinema,
dan struktur dokumen asli.
"""

from __future__ import annotations

import copy
import os
import re
import xml.etree.ElementTree as ET
import zipfile
from typing import Dict, List, Tuple

TEMPLATE_PATH = r"c:\Users\advan\Downloads\Template_Laporan_UAS.docx"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_PATH = os.path.join(BASE_DIR, "Laporan_UAS_PesenHub_Jenggirat_AI.docx")

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def _register_namespaces(xml_str: str) -> None:
    """Mendaftarkan seluruh prefix XML dalam dokumen agar tidak berubah saat serialisasi."""
    for prefix, uri in re.findall(r'xmlns:([A-Za-z0-9_]+)="([^"]+)"', xml_str):
        ET.register_namespace(prefix, uri)


def _set_paragraph_text(p_elem: ET.Element, text: str, bold_prefix: str | None = None) -> None:
    """Mengganti teks paragraf sambil mempertahankan pPr dan rPr run pertama."""
    p_pr = p_elem.find(f"{{{W_NS}}}pPr")
    first_r = p_elem.find(f"{{{W_NS}}}r")
    template_r_pr = None
    if first_r is not None:
        r_pr = first_r.find(f"{{{W_NS}}}rPr")
        if r_pr is not None:
            template_r_pr = copy.deepcopy(r_pr)

    # Hapus semua child selain pPr
    for child in list(p_elem):
        if child is not p_pr:
            p_elem.remove(child)

    def _append_run(chunk: str, force_bold: bool = False) -> None:
        r = ET.Element(f"{{{W_NS}}}r")
        if template_r_pr is not None or force_bold:
            r_pr = copy.deepcopy(template_r_pr) if template_r_pr is not None else ET.Element(f"{{{W_NS}}}rPr")
            if force_bold:
                if r_pr.find(f"{{{W_NS}}}b") is None:
                    ET.SubElement(r_pr, f"{{{W_NS}}}b")
                if r_pr.find(f"{{{W_NS}}}bCs") is None:
                    ET.SubElement(r_pr, f"{{{W_NS}}}bCs")
            r.append(r_pr)
        t = ET.SubElement(r, f"{{{W_NS}}}t")
        if chunk.startswith(" ") or chunk.endswith(" "):
            t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
        t.text = chunk
        p_elem.append(r)

    if bold_prefix and text.startswith(bold_prefix):
        _append_run(bold_prefix, force_bold=True)
        _append_run(text[len(bold_prefix) :], force_bold=False)
    else:
        _append_run(text, force_bold=False)


def _set_cell_text(tc_elem: ET.Element, text: str) -> None:
    """Mengganti teks sel tabel dengan tetap mempertahankan pPr/rPr sel asli."""
    p = tc_elem.find(f"{{{W_NS}}}p")
    if p is not None:
        _set_paragraph_text(p, text)


def main() -> None:
    if not os.path.exists(TEMPLATE_PATH):
        raise FileNotFoundError(f"Template tidak ditemukan: {TEMPLATE_PATH}")

    with zipfile.ZipFile(TEMPLATE_PATH, "r") as zin:
        xml_bytes = zin.read("word/document.xml")
        xml_str = xml_bytes.decode("utf-8")
        _register_namespaces(xml_str)
        root = ET.fromstring(xml_bytes)

        body = root.find(f"{{{W_NS}}}body")
        if body is None:
            raise RuntimeError("Elemen w:body tidak ditemukan di template.")

        # Pemetaan teks pengganti berdasarkan indeks elemen body di Template_Laporan_UAS.docx
        replacements: Dict[int, Tuple[str, str | None]] = {
            2: (
                "PESENHUB JENGGIRAT AI: CHATBOT PEMESANAN & PELACAKAN PESANAN BERBASIS NLP DAN LLM",
                None,
            ),
            3: (
                "MENGGUNAKAN PYTHON FLASK, TF-IDF + LOGISTIC REGRESSION, GEMINI LLM, DAN CLOUD FIRESTORE",
                None,
            ),
            12: ("Kelompok [Isi Nomor Kelompok]", None),
            13: ("1. Yoga Ananda Sabila Rizqi ([Isi NIM Anggota 1])", None),
            14: ("2. [Isi Nama Anggota 2] ([Isi NIM Anggota 2])", None),
            21: (
                "PesenHub Jenggirat AI merupakan aplikasi web berbasis Python Flask yang terintegrasi dengan ekosistem PesenHub Jenggirat (Laravel Web Pelanggan dan Android Kasir/POS melalui Cloud Firestore) untuk membantu pelanggan menanyakan daftar menu, meminta rekomendasi sesuai budget, membuat draf pesanan, dan melacak status pesanan secara real-time. Aplikasi menggunakan pendekatan hybrid NLP (TF-IDF dan Logistic Regression untuk klasifikasi intent serta ekstraksi entitas berbasis regex) yang dipadukan dengan Google Gemini LLM (model gemini-3.5-flash-lite) melalui 3 variasi prompt yang dibandingkan. Aplikasi menyediakan antarmuka Web Chatbot interaktif dengan inspeksi tahapan preprocessing secara langsung, tab perbandingan 3 variasi prompt berdampingan, tab metrik evaluasi model, serta integrasi tautan dua arah dari aplikasi PesenHub Web dan Android. Hasil ditampilkan berupa prediksi intent beserta skor confidence, rincian preprocessing teks, data katalog/order dari Firestore, dan respons bahasa alami maupun JSON terstruktur.",
                None,
            ),
            22: (
                "Repository proyek: https://github.com/yogaananda6677/PesenHubJenggirat (modul AI pada folder chatbot_ai/)",
                "Repository proyek: ",
            ),
            24: (
                "Permasalahan yang diselesaikan: Pelanggan outlet Martabak dan Terang Bulan Jenggirat Kediri kerap kebingungan memilih kombinasi menu dan topping sesuai anggaran, sering menanyakan progres masakan secara berulang, serta mengetik pertanyaan atau pesanan dalam bahasa Indonesia santai bercampur singkatan/istilah lokal (seperti \"terbul\", \"moza\", \"brp\", \"wis\", dan \"durung\") yang sulit dipahami sistem pencarian kata kunci biasa.",
                "Permasalahan yang diselesaikan: ",
            ),
            25: (
                "Perbedaan dengan solusi sejenis: Tidak seperti chatbot FAQ statis atau pembungkus LLM biasa yang rentan mengarang harga (halusinasi), sistem ini mengombinasikan klasifikasi intent NLP terukur dengan injeksi konteks real-time langsung dari Cloud Firestore (koleksi menus dan orders milik project pml-yoga) serta terhubung dua arah dari web pelanggan PesenHub (pesenhub_web) dan aplikasi Android kasir.",
                "Perbedaan dengan solusi sejenis: ",
            ),
            26: (
                "Keterbatasan: Respons LLM live bergantung pada koneksi internet dan ketersediaan kuota API Gemini (dengan fallback lokal otomatis saat offline); kosakata slang daerah baru yang belum masuk ke kamus normalisasi (SLANG_MAP) berpotensi menurunkan akurasi klasifikasi intent; serta ekstraksi draf pesanan terstruktur pada Prompt 3 masih berfungsi sebagai pratinjau sebelum checkout manual di PesenHub Web.",
                "Keterbatasan: ",
            ),
            27: (
                "Rencana pengembangan: Menambahkan fitur auto-checkout langsung dari output JSON Prompt 3 ke koleksi orders Firestore, memperluas korpus percakapan beserta kamus slang daerah, menambahkan dukungan input suara (Speech-to-Text), serta integrasi webhook WhatsApp Gateway agar pesanan WhatsApp otomatis masuk ke antrean dapur (KDS) Android.",
                "Rencana pengembangan: ",
            ),
            29: (
                "Dataset yang digunakan bernama dataset_intent.csv, dengan 6 kelas intent yaitu tanya_menu, rekomendasi_menu, cek_status_pesanan, pesan_order, info_outlet, dan keluhan_sentimen. Dataset terdiri dari 6 class dengan total 210 kalimat percakapan pelanggan (35 kalimat per kelas): 168 data training (80%) dan 42 data testing (20% stratified split), serta dilengkapi 12 data menu, 7 data topping, dan data order real-time dari Cloud Firestore (dengan cadangan lokal catalog_fallback.json). Dataset bersumber dari pengumpulan mandiri berbasis skenario percakapan pelanggan Martabak & Terang Bulan Jenggirat Kediri yang diselaraskan dengan katalog MenuCatalogSeeder pada repository PesenHub. Tautan dataset: https://github.com/yogaananda6677/PesenHubJenggirat/blob/main/chatbot_ai/data/dataset_intent.csv",
                None,
            ),
            30: (
                "Pengembangan model NLP dilakukan menggunakan Python 3.10 dan pustaka scikit-learn 1.5.1 melalui tahapan preprocessing teks (cleaning, case folding, normalisasi slang lokal melalui kamus SLANG_MAP, tokenisasi, dan stopword removal), ekstraksi fitur TF-IDF (unigram dan bigram, sublinear_tf=True), serta pelatihan algoritma Logistic Regression (C=2.0, class_weight=\"balanced\", max_iter=1000). Model NLP diekspor ke format .joblib (models/intent_model.joblib) dan dipadukan dengan integrasi Google Gemini API (model gemini-3.5-flash-lite melalui SDK google-genai) yang membandingkan 3 variasi prompt (Zero-Shot Baseline, Context-Grounded Firestore, dan Few-Shot + Persona + Structured JSON Output), lalu diintegrasikan ke aplikasi web menggunakan framework Python Flask.",
                None,
            ),
            31: (
                "Evaluasi kuantitatif model NLP pada hold-out test (20%) dan uji 6 teks baru dirangkum pada tabel di bawah ini. Selain itu, evaluasi kualitatif terstruktur skala 1–5 terhadap 8 skenario teks baru menggunakan gemini-3.5-flash-lite menunjukkan rata-rata skor: Prompt 1 (Zero-Shot) = 2,66/5,00; Prompt 2 (Context-Grounded Firestore) = 4,50/5,00; dan Prompt 3 (Few-Shot + Persona + JSON) = 5,00/5,00.",
                None,
            ),
            34: (
                "Chatbot Pelanggan & Inspeksi Pipeline NLP Real-Time (Tab 1): menerima input teks pelanggan, menampilkan hasil cleaning, normalisasi slang, tokenisasi/stopword, prediksi intent beserta confidence score, ekstraksi entitas (nomor order ORD-... dan budget), sumber data katalog Firestore, serta balasan LLM.",
                "Chatbot Pelanggan & Inspeksi Pipeline NLP Real-Time (Tab 1): ",
            ),
            35: (
                "Uji & Bandingkan 3 Variasi Prompt LLM (Tab 2): membandingkan secara berdampingan keluaran Prompt 1 (Zero-Shot), Prompt 2 (Context-Grounded Firestore), dan Prompt 3 (Few-Shot + Structured JSON Output) untuk satu kalimat uji baru yang sama.",
                "Uji & Bandingkan 3 Variasi Prompt LLM (Tab 2): ",
            ),
            36: (
                "Dashboard Metrik Evaluasi & Uji Teks Baru (Tab 3): menampilkan ringkasan Accuracy, Precision, Recall, F1-Score model NLP serta tabel hasil pengujian terhadap 6 kalimat baru di luar data latih.",
                "Dashboard Metrik Evaluasi & Uji Teks Baru (Tab 3): ",
            ),
            37: (
                "Integrasi Dua Arah dengan Ekosistem PesenHub: tombol \"Tanya AI\" di header dan \"Tanya Status ke Chatbot AI\" pada halaman lacak pesanan pesenhub_web (Laravel) serta menu Android Kasir langsung membuka Web Flask beserta parameter ?q=... otomatis.",
                "Integrasi Dua Arah dengan Ekosistem PesenHub: ",
            ),
            38: (
                "[Tempel tangkapan layar Tab 1 Chatbot Pelanggan & Inspeksi Pipeline NLP pada http://127.0.0.1:5000]",
                None,
            ),
            39: (
                "Gambar 1. Tampilan aplikasi Web Flask PesenHub Jenggirat AI (Tab Chatbot Pelanggan & Inspeksi NLP).",
                None,
            ),
            40: (
                "[Tempel tangkapan layar integrasi tombol \"Tanya AI\" dari PesenHub Web (http://127.0.0.1:8000) menuju Web Flask atau Tab 3 Evaluasi Model NLP]",
                None,
            ),
            41: (
                "Gambar 2. Dokumentasi integrasi PesenHub Web dengan Chatbot AI Flask serta ringkasan metrik evaluasi.",
                None,
            ),
            43: (
                "Pengujian dilakukan menggunakan 42 data hold-out testing (20% dataset), 6 kalimat baru untuk uji model NLP, 8 skenario teks baru terhadap 3 variasi prompt LLM secara live (gemini-3.5-flash-lite dengan konteks Cloud Firestore pml-yoga), serta 4 skenario automated unit test (tests/test_chatbot.py) yang seluruhnya lulus (4/4 OK). Pengujian mencakup kondisi kalimat bahasa santai/slang lokal, rekomendasi sesuai budget, pelacakan nomor pesanan aktif, dan pengecekan menu di luar katalog.",
                None,
            ),
            44: (
                "Pengujian 1 — Menggunakan input teks baru bahasa slang (\"bang terbul 2 toping yg keju coklat brp ya?\") pada Tab Perbandingan 3 Prompt (Prompt 1 halusinasi harga Rp45.000, sedangkan Prompt 2 & 3 tepat menjawab Rp23.000 sesuai katalog Firestore).",
                None,
            ),
            45: (
                "[Tempel tangkapan layar hasil pengujian 1: perbandingan 3 prompt untuk pertanyaan harga terbul 2 toping]",
                None,
            ),
            46: (
                "Gambar 3. Dokumentasi pengujian 1 perbandingan 3 variasi prompt pada PesenHub Jenggirat AI.",
                None,
            ),
            47: (
                "Pengujian 2 — Menggunakan input pelacakan pesanan aktif (\"min pesenanku ORD-WEB-DEMO01 wis mateng durung?\") baik langsung di Web Flask maupun melalui tombol \"Tanya Status ke Chatbot AI\" di halaman status PesenHub Web.",
                None,
            ),
            48: (
                "[Tempel tangkapan layar hasil pengujian 2: pelacakan pesanan ORD-WEB-DEMO01 dan inspeksi entitas/intent]",
                None,
            ),
            49: (
                "Gambar 4. Dokumentasi pengujian 2 pelacakan status pesanan real-time pada PesenHub Jenggirat AI.",
                None,
            ),
            50: (
                "Pengujian 3 — Menggunakan input pembuatan draf pesanan (\"saya mau order martabak mozarella 1 sama es teh 2 ambil nanti sore\") pada Prompt 3 untuk memverifikasi ekstraksi JSON terstruktur (extracted_order_draft) dan kalkulasi total Rp 60.000.",
                None,
            ),
            51: (
                "[Tempel tangkapan layar hasil pengujian 3: output JSON terstruktur draf pesanan pada Prompt 3]",
                None,
            ),
            52: (
                "Gambar 5. Dokumentasi pengujian 3 ekstraksi draf pesanan terstruktur pada PesenHub Jenggirat AI.",
                None,
            ),
            53: (
                "Rincian lengkap log hasil pengujian kuantitatif (reports/nlp_evaluation.md), hasil perbandingan live 8 skenario 3 prompt beserta skor rubrik 1–5 (reports/llm_prompt_comparison.md), dan skrip unit test (tests/test_chatbot.py) tersimpan di repository GitHub folder chatbot_ai/.",
                None,
            ),
            55: (
                "PesenHub Jenggirat AI berhasil memenuhi seluruh kriteria proyek NLP dan LLM dengan capaian Accuracy klasifikasi intent sebesar 88,10% (Precision 90,28%, Recall 88,10%, F1-Score 88,27%), akurasi uji teks baru 6/6 (100%), serta peningkatan skor evaluasi keluaran LLM dari rata-rata 2,66/5,00 (Prompt 1 Zero-Shot) menjadi 5,00/5,00 (Prompt 3 Few-Shot + Grounded Firestore + JSON). Aplikasi dapat digunakan melalui antarmuka Web Flask (http://127.0.0.1:5000) maupun diakses langsung dari tombol \"Tanya AI\" pada PesenHub Web Laravel dan aplikasi Android Kasir. Sistem ini berpotensi mempercepat layanan informasi menu, rekomendasi budget, dan cek antrean pelanggan Jenggirat Kediri, tetapi hasilnya tetap perlu memperhatikan keterbatasan koneksi API LLM, pembaruan kamus slang lokal secara berkala, serta fakta bahwa draf pesanan JSON masih memerlukan konfirmasi checkout akhir di halaman PesenHub Web.",
                None,
            ),
        }

        for idx, (new_text, bold_prefix) in replacements.items():
            el = body[idx]
            if el.tag != f"{{{W_NS}}}p":
                raise RuntimeError(f"Elemen indeks {idx} bukan paragraf: {el.tag}")
            _set_paragraph_text(el, new_text, bold_prefix=bold_prefix)

        # Update Tabel Evaluasi (indeks 32)
        tbl = body[32]
        if tbl.tag != f"{{{W_NS}}}tbl":
            raise RuntimeError(f"Elemen indeks 32 bukan tabel: {tbl.tag}")

        table_rows_data: List[List[str]] = [
            ["Metrik Evaluasi NLP", "Hold-Out Test (20% / 42 Data)", "Uji Teks Baru (6 Kalimat)"],
            ["Accuracy", "88,10%", "100,00% (6/6)"],
            ["Precision (Macro)", "90,28%", "100,00%"],
            ["Recall (Macro)", "88,10%", "100,00%"],
            ["F1-Score (Macro)", "88,27%", "100,00%"],
        ]
        trs = tbl.findall(f"{{{W_NS}}}tr")
        for r_idx, row_vals in enumerate(table_rows_data):
            tcs = trs[r_idx].findall(f"{{{W_NS}}}tc")
            for c_idx, val in enumerate(row_vals):
                _set_cell_text(tcs[c_idx], val)

        updated_xml = ET.tostring(root, encoding="utf-8", xml_declaration=True)

        with zipfile.ZipFile(OUTPUT_PATH, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                if item.filename == "word/document.xml":
                    zout.writestr(item, updated_xml)
                else:
                    zout.writestr(item, zin.read(item.filename))

    print(f"Laporan DOCX berhasil dibuat: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
