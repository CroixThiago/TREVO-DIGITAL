"""
Trevo Digital — Modelos de Domínio & Contratos Tipados (Alinhados à 4FN)
Entidades puras em Python (dataclasses) sem acoplamento a Kivy ou FastAPI.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


class DomainValidationError(ValueError):
    """Erro disparado quando uma invariante de dado ou integridade 4FN é violada."""


class AccessDeniedError(PermissionError):
    """Erro disparado pelo AccessControlGuard quando uma permissão RBAC é negada."""


@dataclass(slots=True)
class BaseEntity:
    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


# =============================================================================
# DOMÍNIO 1: IDENTIDADE, ACESSO & RBAC
# =============================================================================
@dataclass(slots=True)
class Pais(BaseEntity):
    codigo_iso2: str
    nome_oficial: str
    ddi: str
    ativo: bool = True


@dataclass(slots=True)
class Idioma(BaseEntity):
    codigo_bcp47: str
    nome_nativo: str
    direcao_texto: str = "LTR"


@dataclass(slots=True)
class Moeda(BaseEntity):
    codigo_iso4217: str
    simbolo: str
    casas_decimais: int
    taxa_cambio_usd: float


@dataclass(slots=True)
class Usuario(BaseEntity):
    id_usuario: str
    nome_completo: str
    email_principal: str
    avatar_url: str | None
    codigo_idioma_pref: str
    codigo_moeda_pref: str
    criado_em: str


@dataclass(slots=True)
class CredencialLocal(BaseEntity):
    id_usuario: str
    senha_hash: str
    biometria_habilitada: bool
    tentativas_falhas: int
    atualizada_em: str


@dataclass(slots=True)
class SessaoDispositivo(BaseEntity):
    id_sessao: str
    id_usuario: str
    canal: str  # MOBILE_KIVY | WEB_DESKTOP
    token_hash: str
    expira_em: str
    revogada: bool = False


# =============================================================================
# DOMÍNIO 2 & 3: LOCALIZAÇÃO & VENDEDORES
# =============================================================================
@dataclass(slots=True)
class EnderecoView(BaseEntity):
    """Projeção desnormalizada apenas para leitura (UI Checkout/Header), derivada das tabelas 4FN T13..T18."""
    id_endereco: str
    nome_destinatario: str
    apelido: str
    logradouro: str
    numero: str
    complemento: str | None
    bairro: str
    cidade: str
    uf: str
    cep_codigo: str
    principal: bool = False


@dataclass(slots=True)
class VendedorView(BaseEntity):
    """Projeção de leitura derivada de T19..T23."""
    id_vendedor: str
    nome_fantasia: str
    nivel_codigo: str
    titulo_selo: str
    nota_media: float
    total_votos: int
    selos: list[str] = field(default_factory=list)


# =============================================================================
# DOMÍNIO 4 & 5: CATÁLOGO, TEMAS, BLOCKCHAIN & SEO
# =============================================================================
@dataclass(slots=True)
class CategoriaView(BaseEntity):
    """Projeção de leitura derivada de T24..T26."""
    id_categoria: int
    slug_seo: str
    nome: str
    slug_tema: str
    cor_header_hex: str
    cor_texto_hex: str
    ordem_exibicao: int


@dataclass(slots=True)
class ProductCardView(BaseEntity):
    """Projeção otimizada de leitura para Kivy (2-col) e Web Desktop (4-col + SEO)."""
    id_produto: str
    sku: str
    slug_seo: str
    titulo_h1: str
    resumo_card: str
    descricao_completa: str
    vendedor_nome: str
    vendedor_nivel: str
    nota_media: float
    total_votos: int
    preco_original: float | None
    preco_atual: float
    percentual_off: int | None
    simbolo_moeda: str
    codigo_moeda: str
    parcelas_sem_juros: int
    valor_parcela_sem_juros: float
    imagem_url: str
    alt_seo: str
    tags_logistica: list[str]
    secao_destaque: str
    categoria_principal_slug: str
    tema_slug: str
    especificacoes: list[dict[str, str]] = field(default_factory=list)
    rastreio_blockchain: dict[str, Any] | None = None
    certificacoes: list[str] = field(default_factory=list)


# =============================================================================
# DOMÍNIO 6, 7 & 8: CARRINHO, CHECKOUT, PAGAMENTOS & AVALIAÇÕES
# =============================================================================
@dataclass(slots=True)
class PricingBreakdown(BaseEntity):
    valor_produtos: float
    valor_frete_impostos: float
    valor_original: float
    codigo_voucher: str | None
    percentual_desconto: float
    valor_desconto: float
    codigo_seguro: str
    titulo_seguro: str
    percentual_seguro: float
    valor_seguro: float
    valor_total_final: float


@dataclass(slots=True)
class InstallmentOption(BaseEntity):
    numero_parcelas: int
    com_juros: bool
    juros_total_fixo_brl: float
    valor_parcela: float
    valor_total_com_juros: float
    label: str


@dataclass(slots=True)
class CartaoSalvoView(BaseEntity):
    """Projeção segura (PCI-DSS): nunca expõe PAN completo nem CVV."""
    id_cartao: str
    codigo_bandeira: str
    bandeira_nome: str
    tipo_cartao: str
    nome_no_cartao: str
    numero_mascarado: str
    ultimos_4_digitos: str
    validade_mm_aa: str


@dataclass(slots=True)
class CheckoutResult(BaseEntity):
    id_pedido: str
    id_transacao: str
    status_pedido: str
    status_transacao: str
    codigo_meio: str
    valor_total_final: float
    detalhes_pagamento: dict[str, Any]
    erros: list[str] = field(default_factory=list)
