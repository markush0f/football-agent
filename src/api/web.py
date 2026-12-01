from fastapi import APIRouter, HTTPException, Query

from src.tools.search import web_search

router = APIRouter()


@router.post("/search")
def search(query: str = Query(min_length=1, max_length=300, pattern=r"\S")) -> list[dict]:
    # La API comparte la búsqueda con el agente, pero no llama al modelo.
    try:
        return web_search(query)
    except RuntimeError as error:
        raise HTTPException(status_code=502, detail=str(error)) from error