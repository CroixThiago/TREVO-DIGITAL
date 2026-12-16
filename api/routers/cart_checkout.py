"""
Router de Carrinho, Voucher TREVO35, Seguro, Frete CEP & Checkout 6 Etapas (/api/v1).
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status

from api.dependencies import enforce_permission, get_current_user, get_repo
from api.schemas import (
    CartItemRequest,
    CheckoutPayRequest,
    InsuranceRequest,
    ShippingEstimateRequest,
    VoucherRequest,
)
from core.models import DomainValidationError
from core.services import PricingService, ShippingService
from data.repository import LocalJsonRepository

router = APIRouter(prefix="/api/v1", tags=["Carrinho & Checkout 6 Etapas"])


def _build_cart_summary(repo: LocalJsonRepository, user_id: str, cep: str = "01001000") -> dict:
    state = repo.get_cart_state(user_id)
    produtos_total = sum(it["quantidade"] * it["preco_unitario_snap"] for it in state["itens"])
    ship = ShippingService.estimate_by_cep(cep, base_value=produtos_total if produtos_total > 0 else 90.0)
    desc_pct = 0.0
    if state["codigo_voucher"]:
        store = repo._read_store()
        v = next((vc for vc in store["voucher"] if vc["codigo_voucher"] == state["codigo_voucher"]), None)
        if v:
            desc_pct = float(v["percentual_desconto"])

    totals = PricingService.calculate_checkout_totals(
        valor_produtos=produtos_total,
        valor_frete_impostos=ship["valor_frete_impostos"] if produtos_total > 0 else 0.0,
        percentual_desconto=desc_pct,
        codigo_voucher=state["codigo_voucher"],
        seguro_row=state["seguro"],
    )
    return {
        "carrinho": state["carrinho"],
        "itens": state["itens"],
        "seguro": state["seguro"],
        "codigo_voucher": state["codigo_voucher"],
        "totais": totals.to_dict(),
    }


@router.get("/cart", summary="Estado atual do carrinho e cálculo de totais")
def get_cart(
    user: dict = Depends(get_current_user),
    repo: LocalJsonRepository = Depends(get_repo),
) -> dict:
    enforce_permission(repo, user, "carrinho", "WRITE")
    return _build_cart_summary(repo, user["id_usuario"])


@router.post("/cart/items", summary="Adiciona item ao carrinho")
def add_cart_item(
    payload: CartItemRequest,
    user: dict = Depends(get_current_user),
    repo: LocalJsonRepository = Depends(get_repo),
) -> dict:
    enforce_permission(repo, user, "carrinho", "WRITE")
    try:
        repo.add_to_cart(user["id_usuario"], payload.id_produto, payload.quantidade)
    except DomainValidationError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return _build_cart_summary(repo, user["id_usuario"])


@router.post("/cart/voucher", summary="Aplica cupom promocional (ex.: TREVO35)")
def apply_voucher(
    payload: VoucherRequest,
    user: dict = Depends(get_current_user),
    repo: LocalJsonRepository = Depends(get_repo),
) -> dict:
    enforce_permission(repo, user, "carrinho", "WRITE")
    try:
        repo.apply_cart_voucher(user["id_usuario"], payload.codigo_voucher)
    except DomainValidationError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return _build_cart_summary(repo, user["id_usuario"])


@router.post("/cart/insurance", summary="Seleciona opção de seguro (COMPLETO, BASICO, SEM_SEGURO)")
def select_insurance(
    payload: InsuranceRequest,
    user: dict = Depends(get_current_user),
    repo: LocalJsonRepository = Depends(get_repo),
) -> dict:
    enforce_permission(repo, user, "checkout", "EXECUTE")
    try:
        repo.set_cart_insurance(user["id_usuario"], payload.codigo_seguro)
    except DomainValidationError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return _build_cart_summary(repo, user["id_usuario"])


@router.post("/shipping/estimate", summary="Simula frete e prazo de entrega por CEP")
def estimate_shipping(payload: ShippingEstimateRequest) -> dict:
    try:
        return ShippingService.estimate_by_cep(payload.cep, base_value=payload.base_value)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@router.get("/checkout/addresses", summary="Lista endereços do usuário (Etapa 2)")
def list_addresses(
    user: dict = Depends(get_current_user),
    repo: LocalJsonRepository = Depends(get_repo),
) -> dict:
    enforce_permission(repo, user, "checkout", "EXECUTE")
    return {"items": [a.to_dict() for a in repo.get_user_addresses(user["id_usuario"])]}


@router.get("/checkout/cards", summary="Lista cartões salvos mascarados PCI-DSS (Etapa 4)")
def list_cards(
    user: dict = Depends(get_current_user),
    repo: LocalJsonRepository = Depends(get_repo),
) -> dict:
    enforce_permission(repo, user, "cartao_salvo", "MANAGE")
    return {"items": [c.to_dict() for c in repo.get_user_cards(user["id_usuario"])]}


@router.get("/checkout/installments", summary="Simula parcelamento 1x-5x sem juros e 6x-11x com juros")
def list_installments(
    total: float = 269.39,
    repo: LocalJsonRepository = Depends(get_repo),
) -> dict:
    opts = PricingService.calculate_installments(total, repo.list_installment_table())
    return {"items": [o.to_dict() for o in opts]}


@router.post("/checkout/pay", summary="Finaliza pedido e processa pagamento (Cartão, PIX, Bitcoin, Boleto)")
def checkout_pay(
    payload: CheckoutPayRequest,
    user: dict = Depends(get_current_user),
    repo: LocalJsonRepository = Depends(get_repo),
) -> dict:
    enforce_permission(repo, user, "pagamento", "EXECUTE")
    summary = _build_cart_summary(repo, user["id_usuario"], cep=payload.cep_entrega)
    if not summary["itens"]:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Carrinho vazio.")

    tot = summary["totais"]
    valor_final = tot["valor_total_final"]
    pay_data: dict = {}

    if payload.codigo_meio in ("CARTAO_CREDITO", "CARTAO_DEBITO"):
        insts = PricingService.calculate_installments(valor_final, repo.list_installment_table())
        chosen = next((i for i in insts if i.numero_parcelas == payload.numero_parcelas), insts[0])
        pay_data = {
            "id_cartao": payload.id_cartao or "card-master-002",
            "numero_parcelas": chosen.numero_parcelas,
            "valor_parcela": chosen.valor_parcela,
        }
    elif payload.codigo_meio == "PIX":
        pay_data = {
            "codigo_copia_cola": "00020126580014BR.GOV.BCB.PIX*12345678901*Jairo.BittencourtLauzem@trevo.com.br5204123456"
        }
    elif payload.codigo_meio == "BITCOIN":
        pay_data = {
            "endereco_carteira": "bc1qtrevodigital9x8z3c",
            "valor_btc": PricingService.convert_brl_to_btc(valor_final),
            "cotacao_conversao": 3285.24,
        }

    res = repo.save_order_and_payment(
        id_usuario=user["id_usuario"],
        id_endereco=payload.id_endereco,
        id_janela=payload.id_janela,
        data_entrega_prevista=payload.data_entrega_prevista,
        id_seguro=summary["seguro"]["id_seguro"],
        codigo_voucher=summary["codigo_voucher"],
        itens=summary["itens"],
        valores=tot,
        codigo_meio=payload.codigo_meio,
        payment_payload=pay_data,
        simulate_btc_error=payload.simulate_btc_error,
    )
    return {
        "pedido": res["pedido"],
        "transacao": res["transacao"],
        "pagamento_detalhes": pay_data,
        "erros": res["erros"],
    }
