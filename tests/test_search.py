import unittest
from unittest.mock import patch

import httpx

from src.agent import agent
from src.tools.search import SEARXNG_URL, search


class SearchTests(unittest.TestCase):
    def response(self, payload, status=200):
        return httpx.Response(status, json=payload, request=httpx.Request("GET", f"{SEARXNG_URL}/search"))

    def test_tool_registered(self):
        self.assertIn("web_search", agent.tool_names)

    def test_search_limits_and_normalizes_results(self):
        payload = {"results": [
            {"title": f"Fuente {i}", "url": f"https://example.com/{i}", "engine": "test"}
            for i in range(7)
        ]}
        with patch("src.tools.search.httpx.get", return_value=self.response(payload)) as get:
            results = search("fútbol")
        self.assertEqual(len(results), 5)
        self.assertEqual(results[0], {"title": "Fuente 0", "url": "https://example.com/0", "content": ""})
        get.assert_called_once_with(
            f"{SEARXNG_URL}/search",
            params={"q": "fútbol", "format": "json", "language": "es", "categories": "news"},
            timeout=20.0,
        )

    def test_empty_results(self):
        with patch("src.tools.search.httpx.get", return_value=self.response({"results": []})):
            self.assertEqual(search("fútbol"), [])

    def test_rejects_blank_query(self):
        with patch("src.tools.search.httpx.get") as get:
            with self.assertRaises(ValueError):
                search("  ")
            get.assert_not_called()

    def test_http_failure_and_timeout(self):
        for error in (httpx.ConnectError("offline"), httpx.ReadTimeout("timeout")):
            with self.subTest(error=error), patch("src.tools.search.httpx.get", side_effect=error):
                with self.assertRaisesRegex(RuntimeError, "No se pudo consultar"):
                    search("fútbol")
        with patch("src.tools.search.httpx.get", return_value=self.response({}, 403)):
            with self.assertRaisesRegex(RuntimeError, "API JSON"):
                search("fútbol")

    def test_rejects_invalid_payloads(self):
        for payload in ({}, {"results": "invalid"}, {"results": [{"title": "test", "url": "javascript:alert(1)"}]}):
            with self.subTest(payload=payload), patch(
                "src.tools.search.httpx.get", return_value=self.response(payload)
            ):
                with self.assertRaisesRegex(RuntimeError, "JSON inválida"):
                    search("fútbol")
        response = httpx.Response(200, text="<html/>", request=httpx.Request("GET", SEARXNG_URL))
        with patch("src.tools.search.httpx.get", return_value=response):
            with self.assertRaisesRegex(RuntimeError, "JSON inválida"):
                search("fútbol")
