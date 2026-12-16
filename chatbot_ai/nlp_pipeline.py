"""
Pipeline NLP untuk Chatbot PesenHub Jenggirat:
1. Cleaning & Case Folding
2. Normalisasi Slang / Singkatan Lokal (Kediri / Martabak)
3. Tokenisasi & Stopword Removal
4. Ekstraksi Entitas (Nomor Order & Preferensi Harga/Menu)
5. Klasifikasi Intent (TF-IDF + Logistic Regression)
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, asdict
from typing import Dict, List, Optional, Tuple

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DATASET_PATH = os.path.join(BASE_DIR, "data", "dataset_intent.csv")
DEFAULT_MODEL_PATH = os.path.join(BASE_DIR, "models", "intent_model.joblib")

# Kamus normalisasi bahasa santai / singkatan pelanggan martabak & terang bulan
SLANG_MAP: Dict[str, str] = {
    "terbul": "terang bulan",
    "tb": "terang bulan",
    "martabak telor": "martabak telur",
    "telor": "telur",
    "moza": "mozzarella",
    "mozarela": "mozzarella",
    "mozarella": "mozzarella",
    "toping": "topping",
    "brp": "berapa",
    "berapaan": "berapa",
    "gak": "tidak",
    "ga": "tidak",
    "gk": "tidak",
    "nggak": "tidak",
    "enggak": "tidak",
    "durung": "belum",
    "blm": "belum",
    "wis": "sudah",
    "udh": "sudah",
    "sdh": "sudah",
    "dadi": "jadi",
    "pesen": "pesan",
    "pesenan": "pesanan",
    "pesenanku": "pesanan saya",
    "orderan": "pesanan",
    "orderanku": "pesanan saya",
    "rekomen": "rekomendasi",
    "rekomended": "rekomendasi",
    "saranin": "saran",
    "cekin": "cek",
    "yg": "yang",
    "dgn": "dengan",
    "sama": "dan",
    "sm": "dengan",
    "utk": "untuk",
    "buat": "untuk",
    "bgt": "banget",
    "poll": "sekali",
    "pol": "sekali",
    "rb": "ribu",
    "k": "ribu",
    "min": "admin",
    "kak": "kakak",
    "dkt": "dekat",
    "deket": "dekat",
    "jln": "jalan",
    "jl": "jalan",
    "jam brp": "jam berapa",
    "gmn": "gimana",
    "gimana": "bagaimana",
    "knp": "kenapa",
    "mantab": "mantap",
    "wa": "whatsapp",
}

# Stopwords Bahasa Indonesia (dipertahankan kata tanya/aksi penting seperti 'berapa', 'harga', 'mau', 'pesan', 'tidak', 'belum', 'apa', 'mana')
STOPWORDS: set[str] = {
    "yang", "di", "ke", "dari", "dan", "atau", "untuk", "pada", "dengan",
    "ini", "itu", "ya", "yah", "dong", "sih", "nih", "kok", "lah", "kah",
    "kakak", "admin", "bang", "mas", "mbak", "saya", "aku", "ku", "nya",
    "adalah", "tolong", "mohon", "pun", "juga", "saja", "aja", "tuh", "deh", "lho", "kan",
}

ORDER_REGEX = re.compile(r"\bORD(?:-[A-Z0-9]+)+\b", re.IGNORECASE)


@dataclass
class PreprocessingResult:
    raw_text: str
    cleaned_text: str
    normalized_text: str
    tokens: List[str]
    filtered_tokens: List[str]
    final_text: str

    def to_dict(self) -> Dict:
        return asdict(self)


def clean_text(text: str) -> str:
    """Case folding dan pembersihan karakter sambil menjaga pola kode order ORD-..."""
    text = text.strip().lower()
    # Lindungi pola kode order dengan mengganti sementara tidak perlu karena huruf/angka/strip tetap aman
    text = re.sub(r"http\S+|www\.\S+", " ", text)
    text = re.sub(r"[^a-z0-9\s\-]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def normalize_slang(text: str) -> str:
    """Normalisasi frasa & kata slang ke bentuk baku."""
    # Ganti frasa multi-kata dulu (contoh: 'martabak telor', 'jam brp')
    normalized = text
    for slang, formal in sorted(SLANG_MAP.items(), key=lambda x: -len(x[0])):
        if " " in slang:
            normalized = re.sub(rf"\b{re.escape(slang)}\b", formal, normalized)

    tokens = normalized.split()
    out_tokens: List[str] = []
    for tok in tokens:
        if tok in SLANG_MAP:
            out_tokens.extend(SLANG_MAP[tok].split())
        else:
            out_tokens.append(tok)
    return " ".join(out_tokens)


def preprocess_text(text: str) -> PreprocessingResult:
    """Menjalankan seluruh tahapan preprocessing NLP dan mengembalikan jejak tiap tahap."""
    cleaned = clean_text(text)
    normalized = normalize_slang(cleaned)
    tokens = normalized.split()
    filtered_tokens = [t for t in tokens if t not in STOPWORDS]
    # Fallback jika semua kata terfilter stopword
    if not filtered_tokens:
        filtered_tokens = tokens
    final_text = " ".join(filtered_tokens)
    return PreprocessingResult(
        raw_text=text,
        cleaned_text=cleaned,
        normalized_text=normalized,
        tokens=tokens,
        filtered_tokens=filtered_tokens,
        final_text=final_text,
    )


def preprocess_for_vectorizer(text: str) -> str:
    """Wrapper string untuk TfidfVectorizer."""
    return preprocess_text(text).final_text


def extract_entities(text: str) -> Dict[str, Optional[object]]:
    """Ekstraksi entitas sederhana: nomor pesanan ORD-... dan angka budget."""
    order_matches = ORDER_REGEX.findall(text)
    order_number = order_matches[0].upper() if order_matches else None

    budget = None
    m_rb = re.search(r"\b(\d{2,3})\s*(?:rb|ribu|k)\b", text.lower())
    if m_rb:
        budget = int(m_rb.group(1)) * 1000
    else:
        m_rp = re.search(r"\b(\d{4,6})\b", text.lower())
        if m_rp:
            val = int(m_rp.group(1))
            if 5000 <= val <= 500000:
                budget = val

    return {
        "order_number": order_number,
        "budget": budget,
    }


def build_intent_pipeline() -> Pipeline:
    """Membuat pipeline TF-IDF (unigram + bigram) + Logistic Regression."""
    return Pipeline(
        steps=[
            (
                "tfidf",
                TfidfVectorizer(
                    preprocessor=preprocess_for_vectorizer,
                    ngram_range=(1, 2),
                    sublinear_tf=True,
                ),
            ),
            (
                "clf",
                LogisticRegression(
                    max_iter=1000,
                    C=2.0,
                    class_weight="balanced",
                    random_state=42,
                ),
            ),
        ]
    )


class IntentPredictor:
    """Pembungkus model intent untuk inferensi di Flask maupun pengujian."""

    def __init__(self, model_path: str = DEFAULT_MODEL_PATH, dataset_path: str = DEFAULT_DATASET_PATH):
        self.model_path = model_path
        self.dataset_path = dataset_path
        self.pipeline: Pipeline = self._load_or_train()

    def _load_or_train(self) -> Pipeline:
        if os.path.exists(self.model_path):
            return joblib.load(self.model_path)

        df = pd.read_csv(self.dataset_path)
        pipeline = build_intent_pipeline()
        pipeline.fit(df["text"].astype(str), df["intent"].astype(str))
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        joblib.dump(pipeline, self.model_path)
        return pipeline

    def predict(self, text: str) -> Tuple[str, float, Dict[str, float]]:
        probs = self.pipeline.predict_proba([text])[0]
        classes = list(self.pipeline.classes_)
        prob_map = {cls: round(float(p), 4) for cls, p in zip(classes, probs)}
        best_idx = int(probs.argmax())
        return classes[best_idx], round(float(probs[best_idx]), 4), prob_map
