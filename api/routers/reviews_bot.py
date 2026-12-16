"""
Router de Avaliações (Diferencial 2), TrevoBot IA, Saúde & Auditoria RBAC (/api/v1).
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status

from api.dependencies import enforce_permission, get_bot_service, get_current_user, get_repo
from api.schemas import BotMessageRequest, ReviewRequest
from core.models import DomainValidationError
from core.services import TrevoBotService
from data.repository import LocalJsonRepository

router = APIRouter(prefix="/api/v1", tags=["Avaliações, TrevoBot & Auditoria"])


@router.get("/reviews/tags", summary="Lista chips de destaque do Modal de Avaliação Desktop")
def list_review_tags(repo: LocalJsonRepository = Depends(get_repo)) -> dict:
    return {"items": repo.list_review_tags()}


@router.get("/products/{id_produto}/reviews", summary="Lista avaliações verificadas do produto")
def list_reviews(id_produto: str, repo: LocalJsonRepository = Depends(get_repo)) -> dict:
    return {"items": repo.list_product_reviews(id_produto)}


@router.post("/products/{id_produto}/reviews", summary="Envia avaliação verificada (Diferencial 2 - 4FN)")
def create_review(
    id_produto: str,
    payload: ReviewRequest,
    user: dict = Depends(get_current_user),
    repo: LocalJsonRepository = Depends(get_repo),
) -> dict:
    enforce_permission(repo, user, "avaliacao", "CREATE")
    try:
        created = repo.submit_review(
            id_usuario=user["id_usuario"],
            id_produto=id_produto,
            id_pedido=payload.id_pedido,
            nota_estrelas=payload.nota_estrelas,
            comentario=payload.comentario,
            tag_ids=payload.tag_ids,
            photo_urls=payload.photo_urls,
        )
        return {"avaliacao": created}
    except DomainValidationError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@router.post("/trevobot/message", summary="Envia mensagem ao assistente virtual TrevoBot")
def trevobot_chat(
    payload: BotMessageRequest,
    user: dict = Depends(get_current_user),
    repo: LocalJsonRepository = Depends(get_repo),
    bot: TrevoBotService = Depends(get_bot_service),
) -> dict:
    enforce_permission(repo, user, "trevobot", "EXECUTE")
    cart = repo.get_cart_state(user["id_usuario"])
    return bot.reply(user["id_usuario"], cart["carrinho"]["id_carrinho"], payload.mensagem)


@router.get("/admin/audit", summary="Trilha de auditoria RBAC (Exclusivo ADMIN)")
def admin_audit(
    user: dict = Depends(get_current_user),
    repo: LocalJsonRepository = Depends(get_repo),
) -> dict:
    enforce_permission(repo, user, "auditoria", "READ")
    store = repo._read_store()
    return {"items": store["auditoria_acesso"][-50:]}


@router.get("/health", summary="Status da API e integridade referencial das 71 tabelas 4FN")
def health(repo: LocalJsonRepository = Depends(get_repo)) -> dict:
    errors = repo.validate_integrity()
    return {
        "status": "ok" if not errors else "degraded",
        "tables_4fn": 71,
        "integrity_errors": errors,
    }
