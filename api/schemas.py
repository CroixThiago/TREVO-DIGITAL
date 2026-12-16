"""
Trevo Digital — Contratos Pydantic v2 da API REST
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    email: str = Field(..., examples=["jairo.msd@hotmail.com"])
    password: str = Field(..., examples=["trevo123"])
    canal: str = Field(default="WEB_DESKTOP", examples=["MOBILE_KIVY", "WEB_DESKTOP"])


class BiometricLoginRequest(BaseModel):
    email: str = Field(..., examples=["jairo.msd@hotmail.com"])
    canal: str = Field(default="MOBILE_KIVY")


class OAuthLoginRequest(BaseModel):
    email: str = Field(default="jairo.msd@hotmail.com")
    canal: str = Field(default="MOBILE_KIVY")


class CartItemRequest(BaseModel):
    id_produto: str = Field(..., examples=["prod-kit-hortifruti"])
    quantidade: int = Field(default=1, ge=1)


class VoucherRequest(BaseModel):
    codigo_voucher: str = Field(..., examples=["TREVO35"])


class InsuranceRequest(BaseModel):
    codigo_seguro: str = Field(..., examples=["COMPLETO", "BASICO", "SEM_SEGURO"])


class ShippingEstimateRequest(BaseModel):
    cep: str = Field(..., examples=["01001-000"])
    base_value: float = Field(default=90.0, ge=0)


class CheckoutPayRequest(BaseModel):
    id_endereco: str = Field(default="end-jairo-001")
    id_janela: int = Field(default=1, ge=1, le=2)
    data_entrega_prevista: str = Field(default="2025-03-27")
    codigo_meio: str = Field(..., examples=["CARTAO_CREDITO", "PIX", "BITCOIN", "BOLETO", "TRANSFERENCIA"])
    id_cartao: str | None = Field(default="card-master-002")
    numero_parcelas: int = Field(default=5, ge=1, le=11)
    cep_entrega: str = Field(default="01001-000")
    simulate_btc_error: bool = Field(default=False)


class ReviewRequest(BaseModel):
    id_pedido: str = Field(..., examples=["TD-8940"])
    nota_estrelas: int = Field(..., ge=1, le=5)
    comentario: str = Field(..., min_length=3, max_length=500)
    tag_ids: list[int] = Field(default_factory=list, examples=[[1, 2, 4]])
    photo_urls: list[str] = Field(default_factory=list)


class BotMessageRequest(BaseModel):
    mensagem: str = Field(..., min_length=1, max_length=400, examples=["Tem desconto para pagamento no cartão?"])


class AdminUserRolesRequest(BaseModel):
    perfis: list[str] = Field(..., min_length=1, examples=[["CLIENTE", "VENDEDOR_OURO"]])


class AdminVoucherRequest(BaseModel):
    codigo_voucher: str = Field(..., min_length=3, max_length=24, examples=["TREVO40"])
    percentual_desconto: float = Field(..., gt=0, le=90, examples=[40.0])
    ativo: bool = Field(default=True)


class AdminSellerLevelRequest(BaseModel):
    nivel_codigo: str = Field(..., examples=["OURO", "PRATA", "BRONZE"])
