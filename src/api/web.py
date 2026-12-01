from fastapi import APIRouter

from src.services.web import web_search

router = APIRouter()

@router.post("/search")
def search(paylaod: str):
    return web_search(paylaod)