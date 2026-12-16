"""
Integrasi LLM & 3 Variasi Prompt untuk Chatbot PesenHub Jenggirat.
Mendukung:
1. Google Gemini API (via SDK `google-genai`, env `GEMINI_API_KEY`)
2. OpenAI-compatible API (mis. Groq / Ollama / OpenAI, env `OPENAI_API_KEY` + `OPENAI_BASE_URL`)
3. Fallback terstruktur otomatis bila API key belum diisi (untuk demo/uji offline)
"""

from __future__ import annotations

import json
import os
from typing import Any, Dict, List, Optional

import requests


def _load_local_env() -> None:
    """Memuat variabel dari file .env lokal (jika ada) tanpa menimpa env yang sudah diset."""
    env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    if not os.path.exists(env_path):
        return
    with open(env_path, "r", encoding="utf-8") as f:
        for raw_line in f:
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            key = key.strip()
            val = val.strip().strip('"').strip("'")
            if key and key not in os.environ and val:
                os.environ[key] = val


_load_local_env()

PROMPT_DESCRIPTIONS = {
    "prompt_1": "Prompt 1 — Zero-Shot Baseline (Tanpa Konteks Katalog)",
    "prompt_2": "Prompt 2 — Context-Grounded (Injeksi Katalog & Status Firestore)",
    "prompt_3": "Prompt 3 — Few-Shot + Persona & Structured JSON Output",
}


def format_catalog_context(
    catalog: Dict[str, Any],
    order_data: Optional[Dict[str, Any]],
    predicted_intent: str,
    entities: Dict[str, Any],
) -> str:
    """Menyusun teks konteks katalog & status order dari Firestore/lokal."""
    outlet = catalog["outlet"]
    lines = [
        f"OUTLET: {outlet['fullName']}",
        f"ALAMAT: {outlet['address']} (Lat: {outlet['latitude']}, Lng: {outlet['longitude']})",
        f"JAM BUKA: {outlet['hours']} | TELEPON: {outlet['phone']}",
        f"PEMBAYARAN: {', '.join(outlet['paymentMethods'])}",
        "",
        "DAFTAR MENU AKTIF (Harga Web Pelanggan):",
    ]
    for m in catalog["menus"]:
        lines.append(
            f"- [{m['category']}] {m['name']} | Rp {m['price']:,} | {m['description']}"
        )

    lines.append("")
    lines.append("DAFTAR TOPPING TAMBAHAN:")
    for t in catalog["toppings"]:
        lines.append(f"- {t['name']}: +Rp {t['price']:,}")

    lines.append("")
    lines.append(f"HASIL PREDIKSI INTENT NLP: {predicted_intent}")
    if entities.get("budget"):
        lines.append(f"BUDGET TERDETEKSI: Rp {entities['budget']:,}")

    if entities.get("order_number"):
        if order_data:
            lines.append(
                f"DATA PESANAN ({entities['order_number']}): "
                f"Nama={order_data.get('customerName', '-')}, "
                f"Status={order_data.get('status', '-')}, "
                f"Bayar={order_data.get('paymentMethod', '-')} ({order_data.get('paymentStatus', '-')}), "
                f"Total=Rp {int(order_data.get('total', 0)):,}, "
                f"Pickup={order_data.get('pickupTime', '-')}, "
                f"Item={order_data.get('detailItem', '-')}"
            )
        else:
            lines.append(
                f"DATA PESANAN ({entities['order_number']}): Tidak ditemukan di Firestore maupun data demo."
            )

    return "\n".join(lines)


def build_prompt(
    variant: str,
    user_message: str,
    catalog: Dict[str, Any],
    order_data: Optional[Dict[str, Any]],
    predicted_intent: str,
    entities: Dict[str, Any],
) -> str:
    """Membangun salah satu dari 3 variasi prompt UAS."""
    if variant == "prompt_1":
        # Variasi 1: Zero-Shot Baseline tanpa konteks katalog
        return (
            "Kamu adalah asisten chatbot toko martabak dan terang bulan bernama PesenHub Jenggirat. "
            "Jawab pertanyaan pelanggan berikut secara singkat dalam Bahasa Indonesia.\n\n"
            f"Pertanyaan pelanggan: {user_message}"
        )

    context_block = format_catalog_context(catalog, order_data, predicted_intent, entities)

    if variant == "prompt_2":
        # Variasi 2: Context-Grounded (RAG sederhana dari Firestore)
        return (
            "Kamu adalah asisten layanan pelanggan resmi PesenHub Jenggirat Kediri.\n"
            "ATURAN WAJIB:\n"
            "1. Gunakan HANYA data menu, harga, topping, jam buka, dan status pesanan pada KONTEKS di bawah.\n"
            "2. Jangan mengarang harga atau menu yang tidak ada di katalog.\n"
            "3. Jika pelanggan menanyakan pesanan tetapi tidak menyebut kode ORD-..., minta mereka menyebutkan kode pesanan atau mengecek menu 'Cek Pesanan'.\n\n"
            f"=== KONTEKS DATA PESENHUB ===\n{context_block}\n\n"
            f"=== PERTANYAAN PELANGGAN ===\n{user_message}\n\n"
            "Berikan jawaban yang akurat, informatif, dan sopan:"
        )

    # Variasi 3: Few-Shot + Persona Kasir Jenggirat + Structured Output JSON
    return (
        "Kamu adalah 'Mas Jenggirat', asisten AI cerdas untuk PesenHub Jenggirat Kediri "
        "(outlet Martabak Telur & Terang Bulan).\n"
        "Tugasmu memahami bahasa santai/slang pelanggan (contoh: 'terbul' = Terang Bulan, 'moza' = Mozzarella) "
        "dan menjawab HANYA berdasarkan KONTEKS KATALOG & ORDER di bawah.\n\n"
        "ATURAN KETAT:\n"
        "- Dilarang keras mengarang menu, harga, atau status pesanan di luar konteks.\n"
        "- Jika pelanggan berniat memesan (`pesan_order`), ekstrak item ke `extracted_order_draft`.\n"
        "- Keluarkan HANYA JSON valid dengan struktur:\n"
        '{"reply": "jawaban ramah untuk pelanggan", "intent_used": "...", '
        '"matched_menus": ["nama menu"], "extracted_order_draft": [{"menu": "...", "qty": 1, "toppings": []}]}\n\n'
        "CONTOH FEW-SHOT:\n"
        'User: "bang terbul 2 toping biasa brp?"\n'
        'Output: {"reply": "Halo kak! Untuk Terang Bulan 2 Toping Biasa harganya Rp 23.000 (kombinasi 2 topping seperti Keju + Meses Coklat/Kacang). Mau sekalian dipesankan untuk pickup?", '
        '"intent_used": "tanya_menu", "matched_menus": ["Terang Bulan 2 Toping Biasa"], "extracted_order_draft": []}\n\n'
        'User: "pesen martabak mozarella 1 sama es teh 2 dong"\n'
        'Output: {"reply": "Siap kak! Draf pesanan dicatat: 1x Martabak Mozarella 1 Isian (Rp 50.000) dan 2x Es Teh Manis Jumbo (Rp 10.000). Total estimasi Rp 60.000. Silakan lanjutkan checkout di Web PesenHub dengan metode Tunai atau QRIS ya!", '
        '"intent_used": "pesan_order", "matched_menus": ["Martabak Mozarella 1 Isian", "Es Teh Manis Jumbo"], '
        '"extracted_order_draft": [{"menu": "Martabak Mozarella 1 Isian", "qty": 1, "toppings": []}, {"menu": "Es Teh Manis Jumbo", "qty": 2, "toppings": []}]}\n\n'
        f"=== KONTEKS DATA PESENHUB ===\n{context_block}\n\n"
        f"=== INPUT PELANGGAN ===\n{user_message}\n\n"
        "Output JSON:"
    )


def _call_gemini(prompt_text: str, api_key: str, model: str) -> str:
    from google import genai

    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(model=model, contents=prompt_text)
    return (response.text or "").strip()


def _call_openai_compatible(prompt_text: str, api_key: str, base_url: str, model: str) -> str:
    url = base_url.rstrip("/") + "/chat/completions"
    resp = requests.post(
        url,
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json={
            "model": model,
            "messages": [{"role": "user", "content": prompt_text}],
            "temperature": 0.3,
        },
        timeout=20,
    )
    resp.raise_for_status()
    data = resp.json()
    return data["choices"][0]["message"]["content"].strip()


def _build_offline_fallback(
    variant: str,
    user_message: str,
    catalog: Dict[str, Any],
    order_data: Optional[Dict[str, Any]],
    predicted_intent: str,
    entities: Dict[str, Any],
) -> str:
    """Respon simulasi saat GEMINI_API_KEY/OPENAI_API_KEY belum diset agar demo & pengujian tetap berjalan."""
    menus = catalog["menus"]
    outlet = catalog["outlet"]
    budget = entities.get("budget")

    if variant == "prompt_1":
        return (
            "[Mode Fallback Lokal - Prompt 1 Zero-Shot] "
            "Halo! Saya asisten PesenHub Jenggirat. Kami menjual aneka martabak telur, "
            "terang bulan, dan minuman segar. Karena Prompt 1 tidak dibekali data katalog Firestore, "
            "jawaban bersifat umum dan tidak dapat memastikan harga atau status pesanan secara real-time."
        )

    # Susun jawaban grounded untuk Prompt 2 & Prompt 3
    if predicted_intent == "cek_status_pesanan":
        if order_data:
            base_reply = (
                f"Pesanan {order_data.get('orderNumber')} atas nama {order_data.get('customerName')} "
                f"saat ini berstatus {order_data.get('status')} "
                f"(Pembayaran: {order_data.get('paymentMethod')} - {order_data.get('paymentStatus')}, "
                f"Total: Rp {int(order_data.get('total', 0)):,}, "
                f"Estimasi pickup: {order_data.get('pickupTime')})."
            )
        elif entities.get("order_number"):
            base_reply = (
                f"Nomor pesanan {entities['order_number']} tidak ditemukan di database Firestore. "
                "Mohon pastikan penulisan kode ORD-... sudah benar ya kak."
            )
        else:
            base_reply = (
                "Untuk mengecek status pesanan, silakan sertakan kode pesanan Anda "
                "(contoh: ORD-WEB-DEMO01) atau buka menu 'Cek Pesanan' di Web PesenHub."
            )
    elif predicted_intent == "info_outlet":
        base_reply = (
            f"{outlet['fullName']} berlokasi di {outlet['address']}. "
            f"Buka setiap hari pukul {outlet['hours']}. Kontak outlet: {outlet['phone']}."
        )
    elif predicted_intent == "rekomendasi_menu":
        if budget:
            affordable = [m for m in menus if m["price"] <= budget]
            if affordable:
                picked = sorted(affordable, key=lambda x: -x["price"])[:3]
                daftar = ", ".join(f"{m['name']} (Rp {m['price']:,})" for m in picked)
                base_reply = f"Dengan budget sekitar Rp {budget:,}, rekomendasi terbaik kami: {daftar}."
            else:
                cheapest = min(menus, key=lambda x: x["price"])
                base_reply = f"Menu paling terjangkau kami mulai dari {cheapest['name']} seharga Rp {cheapest['price']:,}."
        else:
            base_reply = (
                "Menu favorit di Jenggirat: Martabak Daging Sapi Spesial (Rp 40.000), "
                "Martabak Mozarella 1 Isian (Rp 50.000), dan Terang Bulan Cut Pizza All In One (Rp 45.000) "
                "untuk dinikmati bersama."
            )
    elif predicted_intent == "keluhan_sentimen":
        base_reply = (
            "Terima kasih atas masukan Anda untuk Martabak & Terang Bulan Jenggirat Kediri. "
            "Jika ada kendala pada pesanan, mohon sertakan nomor order agar kasir kami bisa segera menindaklanjuti."
        )
    else:
        # tanya_menu atau pesan_order
        lower = user_message.lower()
        matched = [
            m for m in menus
            if any(word in m["name"].lower() for word in lower.split() if len(word) >= 4)
        ]
        if not matched and "terbul" in lower:
            matched = [m for m in menus if m["category"] == "Terang Bulan"]
        if not matched:
            matched = menus[:4]
        ringkas = "; ".join(f"{m['name']} (Rp {m['price']:,})" for m in matched[:4])
        if predicted_intent == "pesan_order":
            base_reply = (
                f"Siap kak! Berikut menu terkait di katalog Jenggirat: {ringkas}. "
                f"Pembayaran tersedia via {', '.join(outlet['paymentMethods'])}. "
                "Silakan konfirmasi nama & jam pickup melalui form checkout PesenHub Web."
            )
        else:
            base_reply = f"Berikut daftar menu terkait di PesenHub Jenggirat: {ringkas}."

    if variant == "prompt_2":
        return f"[Mode Fallback Lokal - Prompt 2 Grounded] {base_reply}"

    # Prompt 3 structured JSON
    payload = {
        "reply": base_reply,
        "intent_used": predicted_intent,
        "matched_menus": [m["name"] for m in menus[:2]] if predicted_intent != "info_outlet" else [],
        "extracted_order_draft": [],
        "mode": "fallback_local_without_api_key",
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)


def generate_llm_response(
    variant: str,
    user_message: str,
    catalog: Dict[str, Any],
    order_data: Optional[Dict[str, Any]],
    predicted_intent: str,
    entities: Dict[str, Any],
    gemini_api_key: Optional[str] = None,
) -> Dict[str, Any]:
    """Menjalankan 1 variasi prompt ke LLM (atau fallback lokal bila API key kosong)."""
    prompt_text = build_prompt(
        variant=variant,
        user_message=user_message,
        catalog=catalog,
        order_data=order_data,
        predicted_intent=predicted_intent,
        entities=entities,
    )

    g_key = (gemini_api_key or os.getenv("GEMINI_API_KEY") or "").strip()
    o_key = (os.getenv("OPENAI_API_KEY") or "").strip()
    provider = "local_fallback"
    error_note: Optional[str] = None

    if g_key:
        model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
        try:
            raw_output = _call_gemini(prompt_text, g_key, model)
            provider = f"gemini ({model})"
        except Exception as exc:
            error_note = str(exc)
            raw_output = _build_offline_fallback(
                variant, user_message, catalog, order_data, predicted_intent, entities
            )
    elif o_key:
        base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
        model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        try:
            raw_output = _call_openai_compatible(prompt_text, o_key, base_url, model)
            provider = f"openai_compatible ({model})"
        except Exception as exc:
            error_note = str(exc)
            raw_output = _build_offline_fallback(
                variant, user_message, catalog, order_data, predicted_intent, entities
            )
    else:
        raw_output = _build_offline_fallback(
            variant, user_message, catalog, order_data, predicted_intent, entities
        )

    # Jika Prompt 3 mengembalikan JSON, coba ekstrak field 'reply' agar mudah ditampilkan
    display_text = raw_output
    parsed_json = None
    if variant == "prompt_3":
        cleaned_json = raw_output.strip()
        if cleaned_json.startswith("```"):
            cleaned_json = cleaned_json.strip("`")
            if cleaned_json.startswith("json"):
                cleaned_json = cleaned_json[4:].strip()
        try:
            parsed_json = json.loads(cleaned_json)
            if isinstance(parsed_json, dict) and "reply" in parsed_json:
                display_text = str(parsed_json["reply"])
        except json.JSONDecodeError:
            parsed_json = None

    return {
        "variant": variant,
        "title": PROMPT_DESCRIPTIONS.get(variant, variant),
        "provider": provider,
        "prompt_preview": prompt_text,
        "raw_output": raw_output,
        "display_text": display_text,
        "parsed_json": parsed_json,
        "error": error_note,
    }
