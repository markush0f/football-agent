from fastapi import FastAPI
from src.services.web import web_search
app = FastAPI()


@app.get("/status")
def status() -> dict[str, str]:
    return {"status": "ok"}