"""
Router Administrativo & Governança (/api/v1/admin/*).
Protegido estritamente por AccessControlGuard (L5 ADMIN e leitura L4 SUPORTE_AUDITORIA).
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status

from api.dependencies import enforce_permission, get_current_user, get_repo
from api.schemas import (
    AdminSellerLevelRequest,
    AdminUserRolesRequest,
    AdminVoucherRequest,
)
from core.models import DomainValidationError
from data.repository import LocalJsonRepository

router = APIRouter(prefix="/api/v1/admin", tags=["Administração & Governança"])


@router.get("/dashboard", summary="KPIs globais da plataforma (L4/L5)")
def admin_dashboard(
    user: dict = Depends(get_current_user),
    repo: LocalJsonRepository = Depends(get_repo),
) -> dict:
    enforce_permission(repo, user, "painel_admin", "ACCESS")
    return {"kpis": repo.get_admin_dashboard_metrics()}


@router.get("/users", summary="Lista usuários e papéis RBAC atribuídos (L5 ADMIN)")
def admin_list_users(
    user: dict = Depends(get_current_user),
    repo: LocalJsonRepository = Depends(get_repo),
) -> dict:
    enforce_permission(repo, user, "usuarios", "MANAGE")
    return {"items": repo.list_users_with_roles()}


@router.post("/users/{id_usuario}/roles", summary="Atribui/atualiza papéis RBAC de um usuário (L5 ADMIN)")
def admin_set_user_roles(
    id_usuario: str,
    payload: AdminUserRolesRequest,
    user: dict = Depends(get_current_user),
    repo: LocalJsonRepository = Depends(get_repo),
) -> dict:
    enforce_permission(repo, user, "usuarios", "MANAGE")
    try:
        updated = repo.set_user_roles(id_usuario, payload.perfis)
        return {"usuario": updated}
    except DomainValidationError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@router.get("/vouchers", summary="Lista todos os vouchers promocionais (L5 ADMIN)")
def admin_list_vouchers(
    user: dict = Depends(get_current_user),
    repo: LocalJsonRepository = Depends(get_repo),
) -> dict:
    enforce_permission(repo, user, "vouchers", "MANAGE")
    return {"items": repo.list_all_vouchers()}


@router.post("/vouchers", summary="Cria ou atualiza voucher promocional (L5 ADMIN)")
def admin_upsert_voucher(
    payload: AdminVoucherRequest,
    user: dict = Depends(get_current_user),
    repo: LocalJsonRepository = Depends(get_repo),
) -> dict:
    enforce_permission(repo, user, "vouchers", "MANAGE")
    try:
        row = repo.upsert_voucher(payload.codigo_voucher, payload.percentual_desconto, payload.ativo)
        return {"voucher": row}
    except DomainValidationError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@router.get("/sellers", summary="Lista vendedores e níveis de reputação (L5 ADMIN)")
def admin_list_sellers(
    user: dict = Depends(get_current_user),
    repo: LocalJsonRepository = Depends(get_repo),
) -> dict:
    enforce_permission(repo, user, "vendedores", "MODERATE")
    return {"items": repo.list_sellers_with_levels()}


@router.post("/sellers/{id_vendedor}/level", summary="Promove ou rebaixa nível do vendedor (OURO/PRATA/BRONZE)")
def admin_update_seller_level(
    id_vendedor: str,
    payload: AdminSellerLevelRequest,
    user: dict = Depends(get_current_user),
    repo: LocalJsonRepository = Depends(get_repo),
) -> dict:
    enforce_permission(repo, user, "vendedores", "MODERATE")
    try:
        vend = repo.update_seller_level(id_vendedor, payload.nivel_codigo)
        return {"vendedor": vend}
    except DomainValidationError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@router.get("/payment-errors", summary="Logs críticos de erro de pagamento Bitcoin/Gateways (L4/L5)")
def admin_payment_errors(
    user: dict = Depends(get_current_user),
    repo: LocalJsonRepository = Depends(get_repo),
) -> dict:
    enforce_permission(repo, user, "pagamentos_erro", "READ")
    return {"items": repo.list_payment_errors()}


@router.get("/reviews", summary="Lista avaliações para moderação (L5 ADMIN)")
def admin_list_reviews(
    user: dict = Depends(get_current_user),
    repo: LocalJsonRepository = Depends(get_repo),
) -> dict:
    enforce_permission(repo, user, "avaliacoes", "MODERATE")
    return {"items": repo.list_all_reviews()}


@router.delete("/reviews/{id_avaliacao}", summary="Remove avaliação imprópria (L5 ADMIN)")
def admin_delete_review(
    id_avaliacao: str,
    user: dict = Depends(get_current_user),
    repo: LocalJsonRepository = Depends(get_repo),
) -> dict:
    enforce_permission(repo, user, "avaliacoes", "MODERATE")
    try:
        repo.delete_review(id_avaliacao)
        return {"deleted": id_avaliacao}
    except DomainValidationError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
