import os
from pathlib import Path

from strands import Agent, tool
from strands.models.openai import OpenAIModel

from src.tools.search import web_search

LLAMA_BASE_URL = os.environ.get("LLAMA_BASE_URL", "http://127.0.0.1:9931/v1")
LLAMA_MODEL = os.environ.get("LLAMA_MODEL", "bartowski/Qwen2.5-3B-Instruct-GGUF:Q4_K_M")

# El modelo recibe football.md como instrucciones, no como una fuente de noticias.
prompt_path = Path(__file__).with_name("football.md")
agent = Agent(
    model=OpenAIModel(
        client_args={"api_key": "llama", "base_url": LLAMA_BASE_URL},
        model_id=LLAMA_MODEL,
    ),
    system_prompt=prompt_path.read_text(encoding="utf-8"),
    tools=[tool(web_search)],
)


