import os

import httpx
from pydantic import BaseModel, HttpUrl
from strands import tool

SEARXNG_URL = os.environ.get("SEARXNG_URL", "http://127.0.0.1:8080").rstrip("/")


class SearchResult(BaseModel):
    title: str
    url: HttpUrl
    content: str = ""


class SearchResponse(BaseModel):
    results: list[SearchResult]


@tool
def tool_web_search(query: str) -> list[dict]:
    """Busca información en la web mediante SearXNG y devuelve hasta cinco fuentes.         
    Args:
        query: Consulta de búsqueda, por ejemplo un equipo y una fecha.
    """
    if not query.strip():
        raise ValueError("La consulta no puede estar vacía.")
    try:
        response = httpx.get(
            f"{SEARXNG_URL}/search",
            params={"q": query, "format": "json", "language": "es", "categories": "news"},
            timeout=20.0,
        )
        response.raise_for_status()
    except httpx.HTTPError as error:
        raise RuntimeError("No se pudo consultar SearXNG. Comprueba el servicio y su API JSON.") from error
    try:
        results = SearchResponse.model_validate(response.json()).results
    except ValueError as error:
        raise RuntimeError("SearXNG devolvió una respuesta JSON inválida.") from error
    return [result.model_dump(mode="json") for result in results[:5]]
