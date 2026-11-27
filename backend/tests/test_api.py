import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from app.main import app


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_health(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    @patch("app.main.appeler_rag")
    def test_chat(self, rag):
        sources = [{"numero": 1, "section": "Mairie", "titre": "Accueil", "url": "https://example.org"}]
        rag.return_value = {"reponse": "Réponse sourcée [1]", "sources": sources,
                            "trouve": True, "duree_s": 1.2}
        response = self.client.post("/chat", json={"question": "  Horaires ? \t"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"answer": "Réponse sourcée [1]", "sources": sources,
                                          "trouve": True, "duree_s": 1.2})
        rag.assert_called_once_with("Horaires ?")

    @patch("app.main.appeler_rag")
    def test_chat_not_found_is_success(self, rag):
        rag.return_value = {"reponse": "Information introuvable", "sources": [],
                            "trouve": False, "duree_s": 0.1}
        response = self.client.post("/chat", json={"question": "Question hors corpus"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"answer": "Information introuvable", "sources": [],
                                          "trouve": False, "duree_s": 0.1})

    @patch("app.main.appeler_rag", side_effect=RuntimeError("Ollama inaccessible"))
    def test_chat_failure(self, rag):
        with self.assertLogs("app.main", level="ERROR"):
            response = self.client.post("/chat", json={"question": "Horaires ?"})
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json(), {
            "detail": "Le service de réponse RAG est indisponible. Veuillez réessayer plus tard."
        })

    @patch("app.main.appeler_rag")
    def test_chat_rejects_invalid_questions(self, rag):
        for payload in ({}, {"question": None}, {"question": 42}, {"question": ""},
                        {"question": " \t\n"}):
            with self.subTest(payload=payload):
                response = self.client.post("/chat", json=payload)
                self.assertEqual(response.status_code, 422)
        rag.assert_not_called()

    def test_cors(self):
        response = self.client.options("/chat", headers={
            "Origin": "http://localhost:4200",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers["access-control-allow-origin"], "http://localhost:4200")
        self.assertIn("POST", response.headers["access-control-allow-methods"])
        self.assertIn("content-type", response.headers["access-control-allow-headers"])
