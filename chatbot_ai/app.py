"""
Aplikasi Web Flask — Chatbot AI PesenHub Jenggirat (UAS Kecerdasan Buatan).
Endpoint:
- GET  /             : Antarmuka Web (Chat Pelanggan, Uji 3 Variasi Prompt, & Metrik Evaluasi)
- POST /api/chat     : Proses input teks -> Preprocessing -> Prediksi Intent NLP -> Konteks Firestore -> Jawaban LLM
- POST /api/compare  : Bandingkan hasil Prompt 1, Prompt 2, dan Prompt 3 sekaligus untuk 1 input teks
- GET  /api/metrics  : Mengambil hasil evaluasi model NLP (Accuracy, Precision, Recall, F1-Score)
- GET  /api/catalog  : Mengambil katalog menu aktif (Firestore / fallback)
"""

from __future__ import annotations

import json
import os
from typing import Any, Dict

from flask import Flask, jsonify, render_template, request

from firestore_client import PesenHubDataClient
from llm_prompts import PROMPT_DESCRIPTIONS, generate_llm_response
from nlp_pipeline import BASE_DIR, IntentPredictor, extract_entities, preprocess_text

app = Flask(__name__, template_folder=os.path.join(BASE_DIR, "templates"))
predictor = IntentPredictor()
data_client = PesenHubDataClient()

EVAL_JSON_PATH = os.path.join(BASE_DIR, "reports", "nlp_evaluation.json")


@app.after_request
def add_cors_headers(response):
    """Mengizinkan akses lintas-origin dari pesenhub_web (Laravel) atau klien lain."""
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    return response


def _load_evaluation_summary() -> Dict[str, Any]:
    if os.path.exists(EVAL_JSON_PATH):
        with open(EVAL_JSON_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


@app.route("/health", methods=["GET"])
def health():
    _, catalog_source = data_client.get_catalog()
    return jsonify(
        {
            "status": "ok",
            "service": "pesenhub-jenggirat-chatbot-ai",
            "catalog_source": catalog_source,
        }
    )


@app.route("/", methods=["GET"])
def index():
    catalog, catalog_source = data_client.get_catalog()
    eval_summary = _load_evaluation_summary()
    pesenhub_web_url = os.getenv("PESENHUB_WEB_URL", "http://127.0.0.1:8000")
    initial_query = request.args.get("q", "").strip()
    return render_template(
        "index.html",
        catalog=catalog,
        catalog_source=catalog_source,
        prompt_descriptions=PROMPT_DESCRIPTIONS,
        eval_summary=eval_summary,
        pesenhub_web_url=pesenhub_web_url,
        initial_query=initial_query,
    )


@app.route("/api/metrics", methods=["GET"])
def api_metrics():
    return jsonify(_load_evaluation_summary())


@app.route("/api/catalog", methods=["GET"])
def api_catalog():
    catalog, source = data_client.get_catalog()
    return jsonify({"source": source, "catalog": catalog})


@app.route("/api/chat", methods=["POST"])
def api_chat():
    body = request.get_json(silent=True) or {}
    message = str(body.get("message", "")).strip()
    variant = str(body.get("prompt_variant", "prompt_3")).strip()
    gemini_key = body.get("gemini_api_key")

    if not message:
        return jsonify({"error": "Pesan teks tidak boleh kosong."}), 400
    if variant not in PROMPT_DESCRIPTIONS:
        variant = "prompt_3"

    prep = preprocess_text(message)
    intent, confidence, prob_map = predictor.predict(message)
    entities = extract_entities(message)

    catalog, catalog_source = data_client.get_catalog()
    order_data = None
    order_source = None
    if entities.get("order_number"):
        order_data, order_source = data_client.get_order(entities["order_number"])

    llm_res = generate_llm_response(
        variant=variant,
        user_message=message,
        catalog=catalog,
        order_data=order_data,
        predicted_intent=intent,
        entities=entities,
        gemini_api_key=gemini_key,
    )

    return jsonify(
        {
            "input": message,
            "preprocessing": prep.to_dict(),
            "nlp_prediction": {
                "intent": intent,
                "confidence": confidence,
                "probabilities": prob_map,
            },
            "entities": entities,
            "data_sources": {
                "catalog": catalog_source,
                "order": order_source,
            },
            "order_data": order_data,
            "llm": llm_res,
        }
    )


@app.route("/api/compare", methods=["POST"])
def api_compare():
    body = request.get_json(silent=True) or {}
    message = str(body.get("message", "")).strip()
    gemini_key = body.get("gemini_api_key")

    if not message:
        return jsonify({"error": "Pesan teks tidak boleh kosong."}), 400

    prep = preprocess_text(message)
    intent, confidence, prob_map = predictor.predict(message)
    entities = extract_entities(message)

    catalog, catalog_source = data_client.get_catalog()
    order_data = None
    order_source = None
    if entities.get("order_number"):
        order_data, order_source = data_client.get_order(entities["order_number"])

    comparisons = {}
    for variant in ("prompt_1", "prompt_2", "prompt_3"):
        comparisons[variant] = generate_llm_response(
            variant=variant,
            user_message=message,
            catalog=catalog,
            order_data=order_data,
            predicted_intent=intent,
            entities=entities,
            gemini_api_key=gemini_key,
        )

    return jsonify(
        {
            "input": message,
            "preprocessing": prep.to_dict(),
            "nlp_prediction": {
                "intent": intent,
                "confidence": confidence,
                "probabilities": prob_map,
            },
            "entities": entities,
            "data_sources": {
                "catalog": catalog_source,
                "order": order_source,
            },
            "comparisons": comparisons,
        }
    )


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    debug_mode = os.getenv("FLASK_DEBUG", "0") == "1"
    app.run(host="0.0.0.0", port=port, debug=debug_mode)
