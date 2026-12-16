"""
Klien Cloud Firestore (REST API) untuk membaca katalog menu ('menus')
dan status pesanan ('orders') PesenHub Jenggirat, dengan fallback otomatis
ke data/catalog_fallback.json jika offline atau belum terhubung ke jaringan.
"""

from __future__ import annotations

import json
import os
from typing import Any, Dict, List, Optional, Tuple

import requests

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FALLBACK_PATH = os.path.join(BASE_DIR, "data", "catalog_fallback.json")


def _parse_firestore_value(val: Dict[str, Any]) -> Any:
    if "stringValue" in val:
        return val["stringValue"]
    if "integerValue" in val:
        return int(val["integerValue"])
    if "doubleValue" in val:
        return float(val["doubleValue"])
    if "booleanValue" in val:
        return bool(val["booleanValue"])
    if "timestampValue" in val:
        return val["timestampValue"]
    if "mapValue" in val:
        fields = val["mapValue"].get("fields", {})
        return {k: _parse_firestore_value(v) for k, v in fields.items()}
    if "arrayValue" in val:
        return [_parse_firestore_value(v) for v in val["arrayValue"].get("values", [])]
    return None


def _parse_document(doc: Dict[str, Any]) -> Dict[str, Any]:
    doc_id = doc.get("name", "").rsplit("/", 1)[-1]
    parsed = {k: _parse_firestore_value(v) for k, v in doc.get("fields", {}).items()}
    parsed["id"] = doc_id
    return parsed


class PesenHubDataClient:
    """Mengambil data menus, toppings, outlet, dan order status untuk konteks chatbot."""

    def __init__(self, timeout_sec: float = 4.0):
        self.project_id = os.getenv("FIREBASE_PROJECT_ID", "pml-yoga")
        self.api_key = os.getenv("FIREBASE_API_KEY", "")
        self.timeout_sec = timeout_sec
        self.base_url = (
            f"https://firestore.googleapis.com/v1/projects/{self.project_id}"
            "/databases/(default)/documents"
        )
        with open(FALLBACK_PATH, "r", encoding="utf-8") as f:
            self._fallback = json.load(f)

    def _build_url(self, path: str) -> str:
        url = f"{self.base_url}/{path.lstrip('/')}"
        if self.api_key:
            sep = "&" if "?" in url else "?"
            url = f"{url}{sep}key={self.api_key}"
        return url

    def get_catalog(self) -> Tuple[Dict[str, Any], str]:
        """Mengembalikan (data_katalog, sumber_data)."""
        menus: List[Dict[str, Any]] = []
        source = "local_fallback"

        if os.getenv("DISABLE_FIRESTORE_NETWORK", "0") != "1":
            try:
                resp = requests.get(
                    self._build_url("menus?pageSize=100"),
                    timeout=self.timeout_sec,
                )
                if resp.status_code == 200:
                    docs = resp.json().get("documents", [])
                    for doc in docs:
                        item = _parse_document(doc)
                        if item.get("available") is False:
                            continue
                        channel_prices = item.get("channelPrices") or {}
                        price = int(
                            channel_prices.get("CUSTOMER_WEB")
                            or item.get("price")
                            or item.get("base_price")
                            or 0
                        )
                        menus.append(
                            {
                                "sku": item.get("sku") or item.get("id", ""),
                                "name": item.get("name", ""),
                                "category": item.get("category", "Martabak Telur"),
                                "description": item.get("description", ""),
                                "price": price,
                                "available": item.get("available", True),
                            }
                        )
                    if menus:
                        source = f"firestore ({self.project_id})"
            except requests.RequestException:
                menus = []

        if not menus:
            menus = self._fallback["menus"]

        return {
            "outlet": self._fallback["outlet"],
            "menus": menus,
            "toppings": self._fallback["toppings"],
        }, source

    def get_order(self, order_number: str) -> Tuple[Optional[Dict[str, Any]], str]:
        """Mencari detail & status pesanan berdasarkan orderNumber (mis. ORD-WEB-DEMO01)."""
        code = order_number.strip().upper()

        if os.getenv("DISABLE_FIRESTORE_NETWORK", "0") != "1":
            try:
                resp = requests.get(
                    self._build_url(f"orders/{code}"),
                    timeout=self.timeout_sec,
                )
                if resp.status_code == 200:
                    doc = _parse_document(resp.json())
                    return doc, f"firestore ({self.project_id})"
            except requests.RequestException:
                pass

        demo_orders = self._fallback.get("demo_orders", {})
        if code in demo_orders:
            return demo_orders[code], "local_demo_order"

        return None, "not_found"
