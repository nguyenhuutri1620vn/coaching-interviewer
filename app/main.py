import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api import auth, sessions
from app.core.config import get_settings

logging.basicConfig(level=logging.INFO)

app = FastAPI(title=get_settings().app_name)
app.include_router(auth.router)
app.include_router(sessions.router)


@app.exception_handler(NotImplementedError)
async def not_implemented(_: Request, exc: NotImplementedError) -> JSONResponse:
    """Phần còn TODO trả 501 kèm tên bước, thay vì lỗi 500 khó hiểu."""
    return JSONResponse(status_code=501, content={"detail": f"Chưa làm: {exc}"})


@app.get("/health", tags=["meta"])
async def health() -> dict[str, str]:
    return {"status": "ok"}
