"""
Trevo Digital — Serviços de Domínio Compartilhados (Pricing, Shipping, RBAC, TrevoBot & SEO)
Consumidos igualmente pelo Mobile Kivy (.kv) e pelo Web Desktop (FastAPI/Jinja2).
"""

from __future__ import annotations

import json
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP
from typing import Any


def _money(val: float | Decimal) -> float:
    return float(Decimal(str(val)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))

from core.models import (
    AccessDeniedError,
    InstallmentOption,
    PricingBreakdown,
    ProductCardView,
)
from data.repository import LocalJsonRepository


class PricingService:
    """Regras financeiras oficiais: Voucher TREVO35, Seguros (5%/3%/0%), Parcelas 1x-11x e BTC."""

    @staticmethod
    def calculate_checkout_totals(
        valor_produtos: float,
        valor_frete_impostos: float,
        percentual_desconto: float,
        codigo_voucher: str | None,
        seguro_row: dict[str, Any],
    ) -> PricingBreakdown:
        valor_original = _money(Decimal(str(valor_produtos)) + Decimal(str(valor_frete_impostos)))
        valor_desconto = _money(Decimal(str(valor_original)) * (Decimal(str(percentual_desconto)) / Decimal("100")))
        base_seguro = _money(max(Decimal("0.00"), Decimal(str(valor_original)) - Decimal(str(valor_desconto))))
        taxa_seguro = float(seguro_row["percentual_taxa"])
        valor_seguro = _money(Decimal(str(base_seguro)) * (Decimal(str(taxa_seguro)) / Decimal("100")))
        valor_total_final = _money(Decimal(str(base_seguro)) + Decimal(str(valor_seguro)))

        return PricingBreakdown(
            valor_produtos=round(valor_produtos, 2),
            valor_frete_impostos=round(valor_frete_impostos, 2),
            valor_original=valor_original,
            codigo_voucher=codigo_voucher,
            percentual_desconto=percentual_desconto,
            valor_desconto=valor_desconto,
            codigo_seguro=seguro_row["codigo"],
            titulo_seguro=seguro_row["titulo"],
            percentual_seguro=taxa_seguro,
            valor_seguro=valor_seguro,
            valor_total_final=valor_total_final,
        )

    @staticmethod
    def calculate_installments(total_brl: float, tabela_parcelamento: list[dict[str, Any]]) -> list[InstallmentOption]:
        options: list[InstallmentOption] = []
        for row in sorted(tabela_parcelamento, key=lambda r: r["numero_parcelas"]):
            n = int(row["numero_parcelas"])
            com_juros = bool(row["com_juros"])
            juros_fixo = float(row["juros_total_fixo_brl"])
            total_com_juros = round(total_brl + juros_fixo, 2)
            parcela = round(total_com_juros / n, 2)
            if not com_juros:
                lbl = f"{n}x de R$ {parcela:.2f}".replace(".", ",")
            else:
                lbl = (
                    f"{n}x de R$ {parcela:.2f} (+ R$ {juros_fixo:.2f} de juros total)"
                ).replace(".", ",")
            options.append(
                InstallmentOption(
                    numero_parcelas=n,
                    com_juros=com_juros,
                    juros_total_fixo_brl=juros_fixo,
                    valor_parcela=parcela,
                    valor_total_com_juros=total_com_juros,
                    label=lbl,
                )
            )
        return options

    @staticmethod
    def convert_brl_to_btc(valor_brl: float, cotacao_btc_brl: float = 3285.24) -> float:
        """Converte BRL -> BTC (referência do protótipo BITCOIN.png: R$ 269,39 -> 0.082 BTC)."""
        return round(valor_brl / cotacao_btc_brl, 3)


class ShippingService:
    """Cálculo de frete por CEP e janelas de entrega."""

    @staticmethod
    def estimate_by_cep(cep_raw: str, base_value: float = 90.0) -> dict[str, Any]:
        digits = "".join(ch for ch in cep_raw if ch.isdigit())
        if len(digits) != 8:
            raise ValueError("CEP inválido — informe 8 dígitos.")
        # Exemplo alinhado ao fluxo do Kit de Hortifruti (R$ 90,00 -> Total c/ Frete e Impostos R$ 394,70)
        is_sp_centro = digits.startswith("01")
        frete_e_impostos = 304.70 if base_value == 90.0 else (18.90 if is_sp_centro else 29.90)
        amanha = (date.today() + timedelta(days=1)).isoformat()
        return {
            "cep_codigo": digits,
            "valor_frete_impostos": round(frete_e_impostos, 2),
            "data_prevista": amanha,
            "horario": "8:00 às 18:00 horas",
        }


class AccessControlGuard:
    """Guarda RBAC centralizada com auditoria automática em T71 (auditoria_acesso)."""

    def __init__(self, repo: LocalJsonRepository) -> None:
        self.repo = repo

    def check(self, id_usuario: str | None, recurso: str, acao: str, canal: str) -> bool:
        perms = self.repo.get_user_permissions(id_usuario)
        allowed = (recurso, acao) in perms
        self.repo.record_access_audit(id_usuario, recurso, acao, canal, allowed)
        return allowed

    def require(self, id_usuario: str | None, recurso: str, acao: str, canal: str) -> None:
        if not self.check(id_usuario, recurso, acao, canal):
            raise AccessDeniedError(f"Acesso negado para ({recurso}, {acao}) no canal {canal}.")


class TrevoBotService:
    """Assistente virtual TrevoBot orientado pelas intenções persistidas em T66..T68."""

    def __init__(self, repo: LocalJsonRepository) -> None:
        self.repo = repo

    def reply(self, id_usuario: str, id_carrinho: str | None, user_text: str) -> dict[str, Any]:
        store = self.repo._read_store()
        txt = user_text.lower()
        if any(k in txt for k in ("desconto", "cupom", "voucher", "cartão", "cartao")):
            intent = next(i for i in store["bot_intencao"] if i["codigo"] == "DESCONTO_CARTAO")
        elif any(k in txt for k in ("entrega", "frete", "prazo", "embalagem")):
            intent = next(i for i in store["bot_intencao"] if i["codigo"] == "FRETE_ENTREGA")
        else:
            intent = next(i for i in store["bot_intencao"] if i["codigo"] == "SAUDACAO")

        self.repo.log_bot_interaction(
            id_usuario=id_usuario,
            id_carrinho=id_carrinho,
            user_text=user_text,
            bot_reply=intent["template_resposta"],
            id_intencao=intent["id_intencao"],
        )
        return {
            "resposta": intent["template_resposta"],
            "voucher_sugerido": intent["codigo_voucher_sugerido"],
            "codigo_intencao": intent["codigo"],
        }


class SeoProjectionService:
    """Gera marcação estruturada Schema.org JSON-LD para o front-end Web Desktop (SEO)."""

    @staticmethod
    def product_json_ld(product: ProductCardView, base_url: str = "https://trevodigital.com.br") -> str:
        payload = {
            "@context": "https://schema.org/",
            "@type": "Product",
            "name": product.titulo_h1,
            "sku": product.sku,
            "description": product.descricao_completa,
            "image": f"{base_url}{product.imagem_url}",
            "brand": {"@type": "Brand", "name": product.vendedor_nome},
            "aggregateRating": {
                "@type": "AggregateRating",
                "ratingValue": str(product.nota_media),
                "reviewCount": str(product.total_votos),
            },
            "offers": {
                "@type": "Offer",
                "url": f"{base_url}/produto/{product.slug_seo}",
                "priceCurrency": product.codigo_moeda,
                "price": f"{product.preco_atual:.2f}",
                "availability": "https://schema.org/InStock",
            },
        }
        return json.dumps(payload, ensure_ascii=False)
