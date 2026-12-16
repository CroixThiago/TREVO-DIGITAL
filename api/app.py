"""
Trevo Digital — Fábrica da Aplicação FastAPI (APIs REST + OpenAPI 3.1)
"""

from __future__ import annotations

from fastapi import FastAPI

from api.routers import admin, auth, cart_checkout, catalog, reviews_bot


def create_api_app(app: FastAPI | None = None) -> FastAPI:
    instance = app or FastAPI(
        title="Trevo Digital E-commerce API",
        version="1.0.0",
        description=(
            "API REST unificada da plataforma Trevo Digital (Mobile Kivy + Web Desktop SEO), "
            "construída a partir do modelo normalizado em 4FN (71 tabelas em JSON local / SQLite)."
        ),
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/api/v1/openapi.json",
    )
    instance.include_router(auth.router)
    instance.include_router(catalog.router)
    instance.include_router(cart_checkout.router)
    instance.include_router(reviews_bot.router)
    instance.include_router(admin.router)
    return instance


app = create_api_app()
