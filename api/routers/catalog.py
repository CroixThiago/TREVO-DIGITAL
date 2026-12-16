"""
Router de Catálogo, Categorias Temáticas, Paginação Desktop & SEO JSON-LD (/api/v1).
"""

from __future__ import annotations

import json

from fastapi import APIRouter, Depends, HTTPException, Query, status

from api.dependencies import enforce_permission, get_optional_user, get_repo
from core.services import SeoProjectionService
from data.repository import LocalJsonRepository

router = APIRouter(prefix="/api/v1", tags=["Catálogo & SEO"])


@router.get("/categories", summary="Lista categorias com temas cromáticos WCAG")
def list_categories(
    lang: str = Query(default="pt-BR"),
    repo: LocalJsonRepository = Depends(get_repo),
    user: dict | None = Depends(get_optional_user),
) -> dict:
    enforce_permission(repo, user, "vitrine", "READ")
    cats = [c.to_dict() for c in repo.list_categories(lang=lang)]
    return {"items": cats}


@router.get("/products", summary="Lista produtos paginados (Mobile Load More / Desktop SEO)")
def list_products(
    category: str | None = Query(default=None),
    q: str | None = Query(default=None),
    section: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    per_page: int = Query(default=8, ge=1, le=48),
    lang: str = Query(default="pt-BR"),
    currency: str = Query(default="BRL"),
    repo: LocalJsonRepository = Depends(get_repo),
    user: dict | None = Depends(get_optional_user),
) -> dict:
    enforce_permission(repo, user, "vitrine", "READ")
    res = repo.list_products(
        category_slug=category,
        query=q,
        section=section,
        page=page,
        per_page=per_page,
        lang=lang,
        currency=currency,
    )
    return {
        **res,
        "items": [it.to_dict() for it in res["items"]],
    }


@router.get("/products/{identifier}", summary="Detalhe completo do produto + Blockchain + Avaliações")
def get_product(
    identifier: str,
    lang: str = Query(default="pt-BR"),
    currency: str = Query(default="BRL"),
    repo: LocalJsonRepository = Depends(get_repo),
    user: dict | None = Depends(get_optional_user),
) -> dict:
    enforce_permission(repo, user, "produto", "READ")
    prod = repo.get_product(identifier, lang=lang, currency=currency)
    if not prod:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Produto não encontrado.")
    reviews = repo.list_product_reviews(prod.id_produto)
    return {"product": prod.to_dict(), "reviews": reviews}


@router.get("/products/{identifier}/seo-jsonld", summary="Schema.org Product JSON-LD para SEO")
def get_product_json_ld(
    identifier: str,
    repo: LocalJsonRepository = Depends(get_repo),
) -> dict:
    prod = repo.get_product(identifier)
    if not prod:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Produto não encontrado.")
    return json.loads(SeoProjectionService.product_json_ld(prod))
