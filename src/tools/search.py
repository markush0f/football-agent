import os
import socket
from ipaddress import IPv6Address, ip_address, ip_network

import httpx
from crawl4ai.markdown_generation_strategy import DefaultMarkdownGenerator
from pydantic import BaseModel, HttpUrl

SEARXNG_URL = os.environ.get("SEARXNG_URL", "http://127.0.0.1:8080").rstrip("/")

PUBLIC_IPV6 = ip_network("2000::/3")


class SearchResult(BaseModel):
    title: str
    url: HttpUrl
    content: str = ""


class SearchResponse(BaseModel):
    results: list[SearchResult]


def search(query: str) -> list[dict]:
    """Pide a SearXNG hasta cinco enlaces con extractos, sin abrir las páginas."""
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


def web_search(query: str) -> list[dict]:
    """Busca noticias de fútbol y añade Markdown a la primera fuente pública que intenta leer.

    Args:
        query: Consulta de búsqueda, por ejemplo un equipo y una fecha.
    """
    results = search(query)
    # Abrimos como máximo una página para no retrasar la respuesta.
    for result in results:
        url = httpx.URL(result["url"])
        address = _public_ip(url)
        if address is None:
            continue
        markdown = article_markdown(url, address)
        if markdown:
            result["markdown"] = markdown
        break
    return results


def _public_ip(url: httpx.URL) -> str | None:
    """Devuelve la primera IP pública válida para descargar una página.

    Solo acepta HTTP(S) en el puerto estándar y sin credenciales. Si el
    dominio no se resuelve o solo tiene IP locales, privadas o de uso
    especial, devuelve None y no se abre el enlace.

    La descarga conecta a la IP devuelta para que un cambio en el DNS no
    pueda redirigirla a una dirección interna después de la validación.
    """
    if url.scheme not in {"http", "https"} or not url.host or url.port is not None or url.userinfo:
        return None
    try:
        addresses = socket.getaddrinfo(url.raw_host.decode("ascii"), None, type=socket.SOCK_STREAM)
    except (OSError, UnicodeError):
        return None
    for _, _, _, _, sockaddr in addresses:
        address = ip_address(sockaddr[0])
        if not address.is_global or address.is_multicast or address.is_reserved:
            continue
        # Excluimos mecanismos de transición IPv6 que pueden encapsular IPv4.
        if isinstance(address, IPv6Address) and (address not in PUBLIC_IPV6 or address.sixtofour or address.teredo):
            continue
        return str(address)
    return None


def article_markdown(url: httpx.URL, address: str) -> str:
    """Descarga HTML sin navegador y devuelve texto Markdown, o vacío si falla la lectura."""
    # Conectamos a la IP validada sin resolver el nombre otra vez ni seguir redirecciones.
    # Conservamos el dominio original para HTTP y para verificar el certificado TLS.
    try:
        with httpx.Client(timeout=5.0, follow_redirects=False, trust_env=False) as client, client.stream(
            "GET", url.copy_with(host=address),
            headers={"Host": url.netloc.decode("ascii"), "Accept-Encoding": "identity"},
            extensions={"sni_hostname": url.raw_host.decode("ascii").rstrip(".")},
        ) as response:
            response.raise_for_status()
            if response.headers.get("Content-Type", "").split(";")[0].strip().lower() != "text/html":
                return ""
            if response.headers.get("Content-Encoding", "identity").lower() != "identity":
                return ""
            # Leemos por partes para no cargar páginas de más de 1 MiB.
            body = bytearray()
            for chunk in response.iter_raw(chunk_size=65536):
                body.extend(chunk)
                if len(body) > 1024 * 1024:
                    return ""
            try:
                html = body.decode(response.encoding or "utf-8", errors="replace")
            except LookupError:
                return ""
    except httpx.HTTPError:
        return ""
    # Recortamos el texto para no llenar el contexto del agente con una sola fuente.
    generator = DefaultMarkdownGenerator(options={"ignore_links": True, "ignore_images": True})
    return generator.generate_markdown(html, base_url=str(url)).raw_markdown.strip()[:4000]
