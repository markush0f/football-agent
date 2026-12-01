import socket
import unittest
from unittest.mock import patch

import httpx
from fastapi.testclient import TestClient

from src.api.api import app
from src.tools.search import SEARXNG_URL


class WebTests(unittest.TestCase):
    def setUp(self):
        self.api = TestClient(app)

    def search_response(self, *urls):
        return httpx.Response(
            200,
            json={"results": [{"title": "Noticia", "url": url, "content": "Extracto"} for url in urls]},
            request=httpx.Request("GET", f"{SEARXNG_URL}/search"),
        )

    def resolve(self, host, port, *, type):
        address = "192.168.1.1" if host == "interno.example" else "93.184.216.34"
        return [(socket.AF_INET, type, 0, "", (address, 0))]

    def test_api_reads_public_source_without_an_allowlist(self):
        urls = ("https://interno.example/", "https://medio.example/noticia", "https://otro.example/")

        def article(request):
            self.assertEqual(str(request.url), "https://93.184.216.34/noticia")
            self.assertEqual(request.headers["Host"], "medio.example")
            self.assertEqual(request.extensions["sni_hostname"], "medio.example")
            return httpx.Response(
                200, headers={"Content-Type": "text/html; charset=utf-8"},
                stream=httpx.ByteStream(b"<h1>Noticia de futbol</h1>"),
            )

        client = httpx.Client(transport=httpx.MockTransport(article))
        with patch("src.tools.search.httpx.get", return_value=self.search_response(*urls)), patch(
            "src.tools.search.socket.getaddrinfo", side_effect=self.resolve
        ) as resolve, patch("src.tools.search.httpx.Client", return_value=client) as fetch:
            response = self.api.post("/search", params={"query": "fútbol"})

        self.assertEqual(response.status_code, 200)
        results = response.json()
        self.assertEqual(results[1]["markdown"], "# Noticia de futbol")
        self.assertNotIn("markdown", results[0])
        self.assertNotIn("markdown", results[2])
        self.assertEqual([call.args[0] for call in resolve.call_args_list], ["interno.example", "medio.example"])
        fetch.assert_called_once()
        self.assertFalse(fetch.call_args.kwargs["trust_env"])

    def test_private_and_nonstandard_destinations_are_not_fetched(self):
        urls = ("http://127.0.0.1/", "http://[::1]/", "http://169.254.169.254/", "https://publico.example:444/")

        def resolve_literal(host, port, *, type):
            return [(socket.AF_UNSPEC, type, 0, "", (host, 0))]

        with patch("src.tools.search.httpx.get", return_value=self.search_response(*urls)), patch(
            "src.tools.search.socket.getaddrinfo", side_effect=resolve_literal
        ), patch("src.tools.search.httpx.Client") as fetch:
            response = self.api.post("/search", params={"query": "fútbol"})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(all("markdown" not in result for result in response.json()))
        fetch.assert_not_called()

    def test_redirect_keeps_snippet(self):
        def article(request):
            self.assertEqual(request.url.path, "/news/")
            return httpx.Response(302, headers={"Location": "http://127.0.0.1/"})

        client = httpx.Client(transport=httpx.MockTransport(article))
        with patch("src.tools.search.httpx.get", return_value=self.search_response("https://medio.example/news/")), patch(
            "src.tools.search.socket.getaddrinfo", side_effect=self.resolve
        ), patch("src.tools.search.httpx.Client", return_value=client) as fetch:
            response = self.api.post("/search", params={"query": "fútbol"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()[0]["content"], "Extracto")
        self.assertNotIn("markdown", response.json()[0])
        self.assertFalse(fetch.call_args.kwargs["follow_redirects"])
