from fastapi import APIRouter

from app.db.session import check_db

router = APIRouter()


@router.get("/health")
def health() -> dict:
    return {"status": "ok", "db": "ok" if check_db() else "unavailable"}
