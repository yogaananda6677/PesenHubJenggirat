"""
Skrip Training & Evaluasi Model NLP Klasifikasi Intent PesenHub Jenggirat.
Menghasilkan:
- Model tersimpan: models/intent_model.joblib
- Laporan JSON: reports/nlp_evaluation.json
- Laporan Markdown (siap lampiran UAS): reports/nlp_evaluation.md
"""

from __future__ import annotations

import json
import os
from typing import Dict, List

import joblib
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split

from nlp_pipeline import (
    BASE_DIR,
    DEFAULT_DATASET_PATH,
    DEFAULT_MODEL_PATH,
    build_intent_pipeline,
    extract_entities,
    preprocess_text,
)

REPORTS_DIR = os.path.join(BASE_DIR, "reports")

# Kalimat baru di luar dataset latih untuk kriteria: "Melakukan pengujian terhadap teks baru"
UNSEEN_TEST_TEXTS: List[Dict[str, str]] = [
    {
        "text": "bang terbul 2 toping yg keju coklat brp ya?",
        "expected_intent": "tanya_menu",
    },
    {
        "text": "kalau dana mepet 25rb mending ambil martabak apa kak?",
        "expected_intent": "rekomendasi_menu",
    },
    {
        "text": "min pesenanku ORD-WEB-DEMO01 wis mateng durung?",
        "expected_intent": "cek_status_pesanan",
    },
    {
        "text": "saya mau order martabak mozarella 1 sama es teh 2 ambil nanti sore",
        "expected_intent": "pesan_order",
    },
    {
        "text": "outlet jenggirat katang ngasem tutup jam brp malam?",
        "expected_intent": "info_outlet",
    },
    {
        "text": "martabaknya enak renyah tapi tadi antreannya agak lama dikit",
        "expected_intent": "keluhan_sentimen",
    },
]


def main() -> None:
    os.makedirs(os.path.dirname(DEFAULT_MODEL_PATH), exist_ok=True)
    os.makedirs(REPORTS_DIR, exist_ok=True)

    df = pd.read_csv(DEFAULT_DATASET_PATH)
    X = df["text"].astype(str)
    y = df["intent"].astype(str)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    pipeline = build_intent_pipeline()
    pipeline.fit(X_train, y_train)

    y_pred = pipeline.predict(X_test)
    labels = sorted(y.unique().tolist())

    acc = float(accuracy_score(y_test, y_pred))
    prec_macro = float(precision_score(y_test, y_pred, average="macro", zero_division=0))
    rec_macro = float(recall_score(y_test, y_pred, average="macro", zero_division=0))
    f1_macro = float(f1_score(y_test, y_pred, average="macro", zero_division=0))
    prec_weighted = float(precision_score(y_test, y_pred, average="weighted", zero_division=0))
    rec_weighted = float(recall_score(y_test, y_pred, average="weighted", zero_division=0))
    f1_weighted = float(f1_score(y_test, y_pred, average="weighted", zero_division=0))

    cls_report_dict = classification_report(y_test, y_pred, output_dict=True, zero_division=0)
    cls_report_text = classification_report(y_test, y_pred, zero_division=0)
    cm = confusion_matrix(y_test, y_pred, labels=labels).tolist()

    # Evaluasi pada teks baru (unseen)
    unseen_results = []
    unseen_correct = 0
    for item in UNSEEN_TEST_TEXTS:
        text = item["text"]
        prep = preprocess_text(text)
        entities = extract_entities(text)
        probs = pipeline.predict_proba([text])[0]
        classes = list(pipeline.classes_)
        best_idx = int(probs.argmax())
        pred_intent = classes[best_idx]
        conf = round(float(probs[best_idx]), 4)
        is_correct = pred_intent == item["expected_intent"]
        if is_correct:
            unseen_correct += 1
        unseen_results.append(
            {
                "raw_text": text,
                "preprocessed_text": prep.final_text,
                "expected_intent": item["expected_intent"],
                "predicted_intent": pred_intent,
                "confidence": conf,
                "entities": entities,
                "match": is_correct,
            }
        )

    # Latih ulang pada 100% dataset setelah evaluasi hold-out selesai agar model produksi paling kaya kosakata
    final_pipeline = build_intent_pipeline()
    final_pipeline.fit(X, y)
    joblib.dump(final_pipeline, DEFAULT_MODEL_PATH)

    summary = {
        "dataset": {
            "path": "data/dataset_intent.csv",
            "total_samples": int(len(df)),
            "train_samples": int(len(X_train)),
            "test_samples": int(len(X_test)),
            "class_distribution": y.value_counts().to_dict(),
        },
        "metrics_holdout_20_percent": {
            "accuracy": round(acc, 4),
            "precision_macro": round(prec_macro, 4),
            "recall_macro": round(rec_macro, 4),
            "f1_macro": round(f1_macro, 4),
            "precision_weighted": round(prec_weighted, 4),
            "recall_weighted": round(rec_weighted, 4),
            "f1_weighted": round(f1_weighted, 4),
            "per_class": cls_report_dict,
            "labels": labels,
            "confusion_matrix": cm,
        },
        "unseen_new_text_tests": {
            "total": len(unseen_results),
            "correct": unseen_correct,
            "accuracy": round(unseen_correct / len(unseen_results), 4),
            "cases": unseen_results,
        },
    }

    json_path = os.path.join(REPORTS_DIR, "nlp_evaluation.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)

    # Buat laporan Markdown siap pakai untuk Dokumen Hasil Pengujian UAS
    md_lines = [
        "# Laporan Evaluasi Model NLP — Chatbot PesenHub Jenggirat",
        "",
        "## 1. Karakteristik Dataset",
        f"- **Sumber:** Dikumpulkan sendiri berbasis skenario chat pelanggan Martabak & Terang Bulan Jenggirat Kediri (`data/dataset_intent.csv`).",
        f"- **Total Sampel:** {len(df)} kalimat ({len(X_train)} train / {len(X_test)} test, split 80:20 stratified).",
        f"- **Jumlah Kelas Intent:** {len(labels)} kelas (`{', '.join(labels)}`).",
        "",
        "## 2. Hasil Evaluasi Hold-Out Test (20%)",
        f"- **Accuracy:** {acc:.4f} ({acc*100:.2f}%)",
        f"- **Precision (Macro / Weighted):** {prec_macro:.4f} / {prec_weighted:.4f}",
        f"- **Recall (Macro / Weighted):** {rec_macro:.4f} / {rec_weighted:.4f}",
        f"- **F1-Score (Macro / Weighted):** {f1_macro:.4f} / {f1_weighted:.4f}",
        "",
        "### Classification Report",
        "```text",
        cls_report_text.strip(),
        "```",
        "",
        "## 3. Pengujian terhadap Teks Baru (Di Luar Dataset Latih)",
        f"- **Akurasi Teks Baru:** {unseen_correct}/{len(unseen_results)} ({unseen_correct/len(unseen_results)*100:.2f}%)",
        "",
        "| No | Input Teks Baru | Hasil Preprocessing | Ekspektasi | Prediksi | Confidence | Status |",
        "|---|---|---|---|---|---|---|",
    ]
    for idx, r in enumerate(unseen_results, 1):
        status = "Sesuai" if r["match"] else "Meleset"
        md_lines.append(
            f"| {idx} | {r['raw_text']} | `{r['preprocessed_text']}` | `{r['expected_intent']}` | `{r['predicted_intent']}` | {r['confidence']:.2f} | {status} |"
        )

    md_path = os.path.join(REPORTS_DIR, "nlp_evaluation.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(md_lines) + "\n")

    print("=== EVALUASI MODEL NLP PESENHUB JENGGIRAT ===")
    print(f"Total dataset : {len(df)} (Train: {len(X_train)}, Test: {len(X_test)})")
    print(f"Accuracy      : {acc:.4f}")
    print(f"Precision     : {prec_macro:.4f} (macro)")
    print(f"Recall        : {rec_macro:.4f} (macro)")
    print(f"F1-Score      : {f1_macro:.4f} (macro)")
    print(f"Unseen Tests  : {unseen_correct}/{len(unseen_results)} benar")
    print(f"Saved model   : {DEFAULT_MODEL_PATH}")
    print(f"Saved reports : {json_path} & {md_path}")


if __name__ == "__main__":
    main()
