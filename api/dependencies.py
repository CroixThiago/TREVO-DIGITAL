"""
Trevo Digital — Dependências de Injeção (Repositório, Sessão e RBAC Guard)
"""

from __future__ import annotations

import hashlib
from functools import lru_cache
from typing import Any

from fastapi import Depends, Header, HTTPException, status

from core.models import AccessDeniedError
from core.services import AccessControlGuard, TrevoBotService
from data.db_sqlite import get_repository
from data.repository import LocalJsonRepository


@lru_cache(maxsize=1)
def get_repo_singleton() -> LocalJsonRepository:
    return get_repository()


def get_repo() -> LocalJsonRepository:
    return get_repo_singleton()


def get_optional_user(
    authorization: str | None = Header(default=None),
    repo: LocalJsonRepository = Depends(get_repo),
) -> dict[str, Any] | None:
    if not authorization or not authorization.lower().startswith("bearer "):
        return None
    raw_token = authorization.split(" ", 1)[1].strip()
    token_hash = hashlib.sha256(raw_token.encode("utf-8")).hexdigest()
    store = repo._read_store()
    sess = next(
        (s for s in store["sessao_dispositivo"] if s["token_hash"] == token_hash and not s["revogada"]),
        None,
    )
    if not sess:
        return None
    return repo.get_user_by_id(sess["id_usuario"])


def get_current_user(
    user: dict[str, Any] | None = Depends(get_optional_user),
) -> dict[str, Any]:
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Autenticação obrigatória. Realize login em /api/v1/auth/login.",
        )
    return user


def enforce_permission(
    repo: LocalJsonRepository,
    user: dict[str, Any] | None,
    recurso: str,
    acao: str,
    canal: str = "WEB_DESKTOP",
) -> None:
    guard = AccessControlGuard(repo)
    uid = user["id_usuario"] if user else None
    try:
        guard.require(uid, recurso, acao, canal)
    except AccessDeniedError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc


def get_bot_service(repo: LocalJsonRepository = Depends(get_repo)) -> TrevoBotService:
    return TrevoBotService(repo)
