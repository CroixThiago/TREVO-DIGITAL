"""
Trevo Digital — MobileController (Camada de Estado Kivy Independente de UI)
Conecta o App Kivy ao LocalJsonRepository e core/services (100% offline).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from core.services import AccessControlGuard, PricingService, ShippingService, TrevoBotService
from data.repository import LocalJsonRepository
from mobile_kivy.theme import ThemeManager


class MobileController:
    def __init__(self, repo: LocalJsonRepository | None = None, theme: ThemeManager | None = None) -> None:
        self.repo = repo or LocalJsonRepository()
        self.theme = theme or ThemeManager()
        self.current_user: dict[str, Any] | None = None
        self.selected_product_slug: str = "kit-de-hortifruti-organico"
        self.checkout_step: int = 1
        self.loaded_page: int = 1

    def can_access_admin(self) -> bool:
        if not self.current_user:
            return False
        return AccessControlGuard(self.repo).check(
            self.current_user["id_usuario"], "painel_admin", "ACCESS", "MOBILE_KIVY"
        )

    def get_admin_snapshot(self) -> dict[str, Any]:
        if not self.current_user:
            return {"allowed": False}
        AccessControlGuard(self.repo).require(
            self.current_user["id_usuario"], "painel_admin", "ACCESS", "MOBILE_KIVY"
        )
        return {
            "allowed": True,
            "kpis": self.repo.get_admin_dashboard_metrics(),
            "audit": self.repo.list_audit_events(10),
        }

    def login(self, email: str, password: str) -> bool:
        res = self.repo.authenticate_local(email, password, canal="MOBILE_KIVY")
        if not res:
            return False
        self.current_user = res["usuario"]
        return True

    def login_biometric(self, email: str = "jairo.msd@hotmail.com") -> bool:
        res = self.repo.authenticate_biometric(email, canal="MOBILE_KIVY")
        if not res:
            return False
        self.current_user = res["usuario"]
        return True

    def load_home_products(self, category_slug: str | None = None, query: str | None = None, per_page: int = 8) -> dict[str, Any]:
        if category_slug:
            self.theme.set_category_theme(category_slug)
        else:
            self.theme.set_category_theme("default")
        return self.repo.list_products(category_slug=category_slug, query=query, page=1, per_page=per_page * self.loaded_page)

    def load_more_products(self) -> None:
        self.loaded_page += 1

    def get_selected_product(self) -> dict[str, Any]:
        prod = self.repo.get_product(self.selected_product_slug)
        if not prod:
            return {}
        reviews = self.repo.list_product_reviews(prod.id_produto)
        return {"product": prod.to_dict(), "reviews": reviews}

    def ask_trevobot(self, text: str) -> dict[str, Any]:
        uid = self.current_user["id_usuario"] if self.current_user else "usr-jairo-001"
        cart = self.repo.get_cart_state(uid)
        return TrevoBotService(self.repo).reply(uid, cart["carrinho"]["id_carrinho"], text)

    def apply_voucher(self, code: str) -> dict[str, Any]:
        uid = self.current_user["id_usuario"] if self.current_user else "usr-jairo-001"
        return self.repo.apply_cart_voucher(uid, code)

    def get_checkout_summary(self) -> dict[str, Any]:
        uid = self.current_user["id_usuario"] if self.current_user else "usr-jairo-001"
        state = self.repo.get_cart_state(uid)
        prods_total = sum(it["quantidade"] * it["preco_unitario_snap"] for it in state["itens"])
        ship = ShippingService.estimate_by_cep("01001-000", base_value=prods_total or 90.0)
        desc = 35.0 if state["codigo_voucher"] == "TREVO35" else 0.0
        totals = PricingService.calculate_checkout_totals(
            valor_produtos=prods_total,
            valor_frete_impostos=ship["valor_frete_impostos"] if prods_total > 0 else 0.0,
            percentual_desconto=desc,
            codigo_voucher=state["codigo_voucher"],
            seguro_row=state["seguro"],
        )
        return {
            "state": state,
            "totals": totals.to_dict(),
            "addresses": [a.to_dict() for a in self.repo.get_user_addresses(uid)],
            "cards": [c.to_dict() for c in self.repo.get_user_cards(uid)],
            "installments": [o.to_dict() for o in PricingService.calculate_installments(totals.valor_total_final, self.repo.list_installment_table())],
        }
