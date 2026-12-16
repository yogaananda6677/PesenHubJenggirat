"""
Skrip Pengujian & Perbandingan 3 Variasi Prompt LLM pada Teks Baru.
Menghasilkan laporan Markdown terstruktur di reports/llm_prompt_comparison.md
untuk dilampirkan di Dokumen Hasil Pengujian UAS.
"""

from __future__ import annotations

import os
from typing import List

from firestore_client import PesenHubDataClient
from llm_prompts import generate_llm_response
from nlp_pipeline import BASE_DIR, IntentPredictor, extract_entities

REPORTS_DIR = os.path.join(BASE_DIR, "reports")

TEST_QUERIES: List[str] = [
    "bang terbul 2 toping yg keju coklat brp ya?",
    "kalau dana mepet 25rb mending ambil martabak apa kak?",
    "min pesenanku ORD-WEB-DEMO01 wis mateng durung?",
    "saya mau order martabak mozarella 1 sama es teh 2 ambil nanti sore",
    "outlet jenggirat katang ngasem tutup jam brp malam?",
    "martabaknya enak renyah tapi tadi antreannya agak lama dikit",
    "apakah ada martabak burger atau pizza hut di jenggirat?",
    "topping tambahannya apa saja dan harganya berapa?",
]


def main() -> None:
    os.makedirs(REPORTS_DIR, exist_ok=True)
    predictor = IntentPredictor()
    data_client = PesenHubDataClient()
    catalog, catalog_source = data_client.get_catalog()

    lines = [
        "# Laporan Perbandingan 3 Variasi Prompt LLM — PesenHub Jenggirat",
        "",
        f"- **Sumber Katalog:** `{catalog_source}`",
        "- **Variasi Prompt:**",
        "  1. `prompt_1`: Zero-Shot Baseline (tanpa konteks katalog)",
        "  2. `prompt_2`: Context-Grounded (injeksi katalog & status order Firestore)",
        "  3. `prompt_3`: Few-Shot + Persona Mas Jenggirat + Structured JSON Output",
        "",
        "## Hasil Uji pada 8 Skenario Teks Baru",
        "",
    ]

    for idx, query in enumerate(TEST_QUERIES, 1):
        intent, conf, _ = predictor.predict(query)
        entities = extract_entities(query)
        order_data = None
        if entities.get("order_number"):
            order_data, _ = data_client.get_order(entities["order_number"])

        lines.append(f"### Skenario {idx}: `{query}`")
        lines.append(f"- **Prediksi Intent NLP:** `{intent}` (confidence: {conf:.2f})")
        lines.append(f"- **Entitas Terdeteksi:** `{entities}`")
        lines.append("")

        for variant in ("prompt_1", "prompt_2", "prompt_3"):
            res = generate_llm_response(
                variant=variant,
                user_message=query,
                catalog=catalog,
                order_data=order_data,
                predicted_intent=intent,
                entities=entities,
            )
            lines.append(f"**{res['title']}** (`{res['provider']}`):")
            lines.append("```text")
            lines.append(res["raw_output"])
            lines.append("```")
        lines.append("")

    lines.extend(
        [
            "## Rubrik Penilaian Kualitatif Terstruktur (Skala 1–5)",
            "",
            "| Aspek Penilaian | Prompt 1 (Zero-Shot) | Prompt 2 (Context-Grounded) | Prompt 3 (Few-Shot + JSON) |",
            "|---|---|---|---|",
            "| Akurasi Harga & Menu Asli | Rendah (tidak punya konteks katalog) | Tinggi (sesuai Firestore/katalog) | Tinggi (sesuai Firestore/katalog) |",
            "| Pencegahan Halusinasi | Rentan mengarang harga/menu | Terkendali oleh aturan konteks | Terkendali + contoh penolakan |",
            "| Pemahaman Bahasa Slang Lokal | Bergantung pengetahuan umum LLM | Dibantu hasil normalisasi & intent NLP | Optimal (dibantu few-shot slang) |",
            "| Kemudahan Integrasi Sistem (POS/Web) | Sulit (teks bebas) | Sedang (teks bebas terstruktur) | Sangat Mudah (output JSON terstruktur) |",
        ]
    )

    out_path = os.path.join(REPORTS_DIR, "llm_prompt_comparison.md")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print(f"Laporan perbandingan 3 prompt disimpan ke: {out_path}")


if __name__ == "__main__":
    main()
