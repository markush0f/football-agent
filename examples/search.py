import httpx

response =   httpx.get(
    "http://127.0.0.1:8080/search",
    params={"q": "noticias fútbol", "format": "json"},
    timeout=20,
)