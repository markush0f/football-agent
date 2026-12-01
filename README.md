# Football Agent

Agente de fútbol con Python 3.12+, Strands y búsqueda SearXNG. Dependencias gestionadas con `uv`; SearXNG funciona en Podman rootless.

## Estructura

```text
src/
├── __init__.py
├── main.py          # Entrada por consola
├── agent.py         # Agente Strands
├── conversations.py # Historial y guardado de turnos en PostgreSQL
├── api/             # API HTTP
├── tools/search.py  # Búsqueda y lectura de fuentes
└── football.md      # Prompt del agente
tests/               # Pruebas sin llamadas externas
examples/search.py   # Ejemplo HTTP conservado
searxng/settings.yml # Configuración de SearXNG
compose.yaml
pyproject.toml
uv.lock
.env.example
```

El chat guarda las conversaciones en PostgreSQL.

## Instalación

Requisitos: Python 3.12+, `uv`, Podman y `podman-compose`.

```bash
uv sync --locked
cp -n .env.example .env
```

Si `SEARXNG_SECRET` está vacío en `.env`, genera un valor con `openssl rand -hex 32` y pégalo ahí. No subas secretos al repositorio. Selecciona `.venv/bin/python` como intérprete en VS Code.

## Ejecutar

```bash
podman-compose -f compose.yaml up -d searxng
uv run --env-file .env python -m src.main "Busca noticias de fútbol"
```

El agente llama a Qwen local en llama.cpp y usa `web_search` cuando necesita datos actuales. Arranca el servidor antes:

```bash
./scripts/start-model.sh
```

El script requiere `llama` con `CUDA0` y carga Qwen3.6-35B-A3B desde `~/.lmstudio/models/lmstudio-community/Qwen3.6-35B-A3B-GGUF/Qwen3.6-35B-A3B-Q4_K_M.gguf`, sin descargarlo. Ejecuta los expertos del modelo en CPU para reducir el uso de VRAM.

El servidor se queda en primer plano. Páralo con `Ctrl+C`. Desde otra terminal, comprueba que esté listo con `curl -fsS http://127.0.0.1:9931/health`.

Chat del servidor: http://127.0.0.1:9931. `./chat` usa Qwen3.6 por defecto; si tu `.env` todavía fija Qwen2.5 con `LLAMA_MODEL`, borra esa línea.

`uv --env-file .env` carga la URL de llama.cpp y `SEARXNG_URL`; Python no carga `.env` automáticamente.

### Chat en terminal

Con el modelo arrancado, ejecuta desde la raíz del proyecto:

```bash
./chat
```

Escribe tus mensajes donde pone `Tú:`. Cada turno completo se guarda en PostgreSQL, también si pasas una pregunta como argumento. Para salir, escribe `/salir` o pulsa `Ctrl+C`.

`./chat` abre una conversación nueva y muestra su ID al guardar el primer turno. Para recuperar el contexto de la conversación 42:

```bash
./chat --resume 42
```

Solo se guardan tus mensajes y las respuestas finales, no las llamadas a herramientas ni sus resultados. El chat requiere PostgreSQL activo.

## Frontend de demostración

Chat en Astro, React, TypeScript y Tailwind. Usa Bun 1.4.4 para instalar dependencias y Node.js 22.23.4 o posterior para ejecutar Astro.

```bash
cd frontend
bun install --frozen-lockfile
bun run dev
```

Abre http://localhost:4321. Usa mensajes simulados y renderiza Markdown con `react-markdown` y `remark-gfm`. No necesita backend, modelo ni base de datos. El historial de la demo se pierde al recargar la página.

Para validar el frontend, ejecuta `bun run check` y `bun run build` desde `frontend/`.

## API HTTP

```bash
uv run --locked --env-file .env uvicorn src.api.api:app --host 127.0.0.1 --port 8000
```

En otra terminal, ejecuta `curl -i http://127.0.0.1:8000/status`. Devuelve HTTP 200 y `{"status":"ok"}`. Solo comprueba que la API responde; no comprueba llama.cpp ni SearXNG.

Con SearXNG arrancado, prueba la búsqueda sin llamar a llama.cpp:

```bash
curl -X POST 'http://127.0.0.1:8000/search?query=noticias%20de%20f%C3%BAtbol'
```

## Crawl4AI

Prueba local del SDK de Python, sin API, SearXNG ni llama.cpp:

```bash
uv run --locked python -m playwright install chromium  # Solo la primera vez
uv run --locked python examples/crawl4ai_smoke.py
```

La prueba renderiza HTML local en Chromium y comprueba que el SDK genera el Markdown esperado.

## SearXNG

Interfaz: http://127.0.0.1:8080. `web_search` y `POST /search` devuelven hasta cinco fuentes con título, URL y extracto. Sin lista fija de medios, intentan leer la primera fuente con una IP pública. Descargan el HTML por HTTP o HTTPS, en el puerto estándar y sin seguir redirecciones. Crawl4AI añade hasta 4000 caracteres de `markdown`. Si la página no se puede leer, conservan el extracto. La búsqueda no ejecuta JavaScript ni requiere Chromium.

Prueba de búsqueda sin invocar el modelo:

```bash
uv run --env-file .env python -c 'from src.tools.search import web_search; print(web_search("fútbol FIFA"))'
```

```bash
podman-compose -f compose.yaml ps
podman-compose -f compose.yaml logs -f searxng
podman-compose -f compose.yaml down
```

`down` conserva la caché; `down -v` la elimina. El contenedor y volumen anteriores de Docker quedan conservados y separados de Podman.

Servicio solo local, sin autenticación. No lo expongas públicamente. Las consultas se envían a motores externos. La imagen `latest` debe fijarse antes de producción. No se configura arranque automático tras reiniciar el equipo.

## PostgreSQL

Define `POSTGRES_PASSWORD` en `.env` con un valor generado mediante `openssl rand -hex 32`. No lo subas al repositorio.

```bash
podman-compose up -d postgres
```

En una base nueva, aplica el esquema una sola vez (omite este paso si ya creaste las tablas):

```bash
psql -h 127.0.0.1 -p 5433 -U football_agent -d football_agent -W -v ON_ERROR_STOP=1 -f sql/001_conversations.sql
```

La base solo escucha en localhost desde el host. Usa el puerto `5433` para no chocar con un PostgreSQL local en `5432`. El volumen `postgres-data` conserva los datos al recrear el contenedor. No uses `podman-compose down -v` si quieres conservarlos: elimina los volúmenes del proyecto.

## Pruebas

```bash
uv run python -m unittest discover -s tests -v
uv run python -m compileall -q src tests examples
```

Las pruebas verifican el agente, el modelo local, el prompt, los argumentos y la herramienta de búsqueda con HTTP simulado. No llaman a llama.cpp.
