from fastapi import FastAPI

from src.api.web import router

app = FastAPI()
app.include_router(router)


@app.get("/status")
def status() -> dict[str, str]:
    return {"status": "ok"}