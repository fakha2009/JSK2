"""Главная точка входа FastAPI-приложения JYSK с PostgreSQL."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from loguru import logger
import uvicorn

from core.config import settings
from core.database import init_db
from api.v1 import api_router


def create_app() -> FastAPI:
    """Создать и настроить приложение FastAPI."""
    app = FastAPI(
        title="JYSK Management System API",
        description="Система управления товарами, складом и доставкой для JYSK",
        version=settings.VERSION,
    )

    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS or ["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Статика и фронтенд
    app.mount("/static", StaticFiles(directory="static"), name="static")

    @app.get("/", include_in_schema=False)
    async def index() -> FileResponse:
        """Отдать основной фронтенд-интерфейс (старый рабочий дашборд)."""
        return FileResponse("templates/index.html")

    @app.get("/sw.js", include_in_schema=False)
    async def service_worker() -> FileResponse:
        """Service Worker для PWA фронтенда."""
        return FileResponse("static/sw.js")

    # Подключаем все API v1 (products, warehouse, delivery, prices и т.п.)
    app.include_router(api_router)

    # Healthcheck для docker-compose
    @app.get("/api/health", include_in_schema=False)
    async def health() -> dict:
        return {"status": "ok", "message": "JYSK API работает"}

    # Инициализация БД при старте
    @app.on_event("startup")
    async def on_startup() -> None:
        logger.info("Запуск JYSK API, инициализация БД...")
        await init_db()

    return app


app = create_app()


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
    )