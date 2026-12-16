import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ["DISABLE_FIRESTORE_NETWORK"] = "1"

import app as flask_app_module
from nlp_pipeline import IntentPredictor, extract_entities, preprocess_text


class ChatbotPipelineTest(unittest.TestCase):
    def test_preprocessing_slang_and_cleaning(self):
        res = preprocess_text("Bang terbul 2 toping moza brp ya?!!")
        self.assertIn("terang bulan", res.normalized_text)
        self.assertIn("mozzarella", res.normalized_text)
        self.assertIn("berapa", res.normalized_text)
        self.assertNotIn("!", res.cleaned_text)

    def test_entity_extraction_order_and_budget(self):
        ent1 = extract_entities("cek pesanan ORD-WEB-DEMO01 dong")
        self.assertEqual(ent1["order_number"], "ORD-WEB-DEMO01")
        ent2 = extract_entities("budget 25rb dapat apa?")
        self.assertEqual(ent2["budget"], 25000)

    def test_intent_predictor(self):
        predictor = IntentPredictor()
        intent, conf, _ = predictor.predict("min pesenanku ORD-WEB-DEMO01 wis mateng durung?")
        self.assertEqual(intent, "cek_status_pesanan")
        self.assertGreater(conf, 0.3)

    def test_flask_endpoints(self):
        client = flask_app_module.app.test_client()

        home = client.get("/?q=cek+status+ORD-WEB-DEMO01")
        self.assertEqual(home.status_code, 200)
        self.assertIn(b"Kembali ke PesenHub Web", home.data)
        self.assertIn(b"ORD-WEB-DEMO01", home.data)

        health = client.get("/health")
        self.assertEqual(health.status_code, 200)
        self.assertEqual(health.headers.get("Access-Control-Allow-Origin"), "*")
        health_data = json.loads(health.data)
        self.assertEqual(health_data["status"], "ok")

        metrics = client.get("/api/metrics")
        self.assertEqual(metrics.status_code, 200)

        chat = client.post(
            "/api/chat",
            json={"message": "cek status ORD-WEB-DEMO01", "prompt_variant": "prompt_3"},
        )
        self.assertEqual(chat.status_code, 200)
        chat_data = json.loads(chat.data)
        self.assertEqual(chat_data["nlp_prediction"]["intent"], "cek_status_pesanan")
        self.assertEqual(chat_data["order_data"]["status"], "PREPARING")
        self.assertIsNotNone(chat_data["llm"]["parsed_json"])

        compare = client.post(
            "/api/compare",
            json={"message": "terbul 2 toping biasa brp?"},
        )
        self.assertEqual(compare.status_code, 200)
        cmp_data = json.loads(compare.data)
        self.assertIn("prompt_1", cmp_data["comparisons"])
        self.assertIn("prompt_2", cmp_data["comparisons"])
        self.assertIn("prompt_3", cmp_data["comparisons"])


if __name__ == "__main__":
    unittest.main()
