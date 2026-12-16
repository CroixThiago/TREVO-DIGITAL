"""
Router de Autenticação, Biometria, OAuth Social e Sessão (/api/v1/auth).
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status

from api.dependencies import get_current_user, get_repo
from api.schemas import BiometricLoginRequest, LoginRequest, OAuthLoginRequest
from data.repository import LocalJsonRepository

router = APIRouter(prefix="/api/v1/auth", tags=["Autenticação & Acesso"])


@router.post("/login", summary="Login com e-mail e senha")
def login(payload: LoginRequest, repo: LocalJsonRepository = Depends(get_repo)) -> dict:
    res = repo.authenticate_local(payload.email, payload.password, canal=payload.canal)
    if not res:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Credenciais inválidas.")
    return {
        "access_token": res["sessao"]["raw_token"],
        "token_type": "bearer",
        "expira_em": res["sessao"]["expira_em"],
        "usuario": res["usuario"],
    }


@router.post("/biometric", summary="Autenticação biométrica (Facial / Digital)")
def biometric_login(payload: BiometricLoginRequest, repo: LocalJsonRepository = Depends(get_repo)) -> dict:
    res = repo.authenticate_biometric(payload.email, canal=payload.canal)
    if not res:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Biometria não habilitada ou usuário não encontrado.",
        )
    return {
        "access_token": res["sessao"]["raw_token"],
        "token_type": "bearer",
        "expira_em": res["sessao"]["expira_em"],
        "usuario": res["usuario"],
    }


@router.post("/oauth/{provider}", summary="Login Social (Google, Apple, Microsoft)")
def oauth_login(
    provider: str,
    payload: OAuthLoginRequest,
    repo: LocalJsonRepository = Depends(get_repo),
) -> dict:
    store = repo._read_store()
    prov = next((p for p in store["provedor_oauth"] if p["slug"] == provider.lower()), None)
    if not prov:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Provedor OAuth não suportado.")
    user = repo.get_user_by_email(payload.email)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Usuário OAuth não encontrado.")
    sess = repo._create_session_in_store(store, user["id_usuario"], payload.canal)
    repo._write_atomic(store)
    return {
        "access_token": sess["raw_token"],
        "token_type": "bearer",
        "provider": prov["nome_exibicao"],
        "usuario": user,
    }


@router.get("/me", summary="Perfil e permissões do usuário autenticado")
def me(
    user: dict = Depends(get_current_user),
    repo: LocalJsonRepository = Depends(get_repo),
) -> dict:
    perms = sorted([f"{r}:{a}" for r, a in repo.get_user_permissions(user["id_usuario"])])
    return {"usuario": user, "permissoes": perms}
