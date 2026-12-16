"""
Trevo Digital — Testes de Integração das APIs REST & Back-end (FastAPI TestClient)
"""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from api.app import create_api_app
from api.dependencies import get_repo
from data.repository import LocalJsonRepository


class TestTrevoApiBackend(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.store_path = Path(self.tmp_dir.name) / "store.json"
        self.test_repo = LocalJsonRepository(store_path=self.store_path)
        self.app = create_api_app()
        self.app.dependency_overrides[get_repo] = lambda: self.test_repo
        self.client = TestClient(self.app)

    def tearDown(self) -> None:
        self.app.dependency_overrides.clear()
        self.tmp_dir.cleanup()

    def _login_headers(self, email: str = "jairo.msd@hotmail.com", password: str = "trevo123") -> dict[str, str]:
        resp = self.client.post("/api/v1/auth/login", json={"email": email, "password": password, "canal": "WEB_DESKTOP"})
        self.assertEqual(resp.status_code, 200)
        token = resp.json()["access_token"]
        return {"Authorization": f"Bearer {token}"}

    def test_health_and_openapi(self) -> None:
        h = self.client.get("/api/v1/health")
        self.assertEqual(h.status_code, 200)
        self.assertEqual(h.json()["tables_4fn"], 71)
        self.assertEqual(h.json()["integrity_errors"], [])

        spec = self.client.get("/api/v1/openapi.json")
        self.assertEqual(spec.status_code, 200)
        self.assertIn("/api/v1/checkout/pay", spec.json()["paths"])

    def test_auth_biometric_oauth_and_rbac_guard(self) -> None:
        # Unauthenticated cart access -> 401
        unauth = self.client.get("/api/v1/cart")
        self.assertEqual(unauth.status_code, 401)

        # Client cannot read admin audit -> 403
        cli_headers = self._login_headers()
        forbidden = self.client.get("/api/v1/admin/audit", headers=cli_headers)
        self.assertEqual(forbidden.status_code, 403)

        # Admin can read audit -> 200
        adm_headers = self._login_headers("admin@trevodigital.com.br", "admin#trevo")
        audit = self.client.get("/api/v1/admin/audit", headers=adm_headers)
        self.assertEqual(audit.status_code, 200)
        self.assertGreaterEqual(len(audit.json()["items"]), 1)

        # Biometric & OAuth social login
        bio = self.client.post("/api/v1/auth/biometric", json={"email": "jairo.msd@hotmail.com"})
        self.assertEqual(bio.status_code, 200)
        oauth = self.client.post("/api/v1/auth/oauth/google", json={"email": "jairo.msd@hotmail.com"})
        self.assertEqual(oauth.status_code, 200)

    def test_catalog_pagination_and_full_checkout_api_flow(self) -> None:
        cats = self.client.get("/api/v1/categories")
        self.assertEqual(cats.status_code, 200)
        self.assertEqual(len(cats.json()["items"]), 4)

        page1 = self.client.get("/api/v1/products?page=1&per_page=8")
        self.assertEqual(page1.status_code, 200)
        self.assertEqual(page1.json()["total"], 12)

        prod = self.client.get("/api/v1/products/kit-de-hortifruti-organico")
        self.assertEqual(prod.status_code, 200)
        self.assertEqual(prod.json()["product"]["vendedor_nivel"], "NÍVEL OURO")

        headers = self._login_headers()

        # TrevoBot
        bot = self.client.post(
            "/api/v1/trevobot/message",
            json={"mensagem": "Tem desconto para pagamento no cartão?"},
            headers=headers,
        )
        self.assertEqual(bot.status_code, 200)
        self.assertEqual(bot.json()["voucher_sugerido"], "TREVO35")

        # Voucher + Insurance + Shipping
        v = self.client.post("/api/v1/cart/voucher", json={"codigo_voucher": "TREVO35"}, headers=headers)
        self.assertEqual(v.status_code, 200)
        self.assertAlmostEqual(v.json()["totais"]["valor_total_final"], 269.38, places=2)

        ship = self.client.post("/api/v1/shipping/estimate", json={"cep": "01001-000", "base_value": 90.0})
        self.assertEqual(ship.status_code, 200)

        # Bitcoin Error -> Retry MasterCard 5x
        btc_err = self.client.post(
            "/api/v1/checkout/pay",
            json={"codigo_meio": "BITCOIN", "simulate_btc_error": True},
            headers=headers,
        )
        self.assertEqual(btc_err.status_code, 200)
        self.assertEqual(btc_err.json()["pedido"]["status_pedido"], "ERRO_PAGTO")

        ok_pay = self.client.post(
            "/api/v1/checkout/pay",
            json={"codigo_meio": "CARTAO_CREDITO", "id_cartao": "card-master-002", "numero_parcelas": 5},
            headers=headers,
        )
        self.assertEqual(ok_pay.status_code, 200)
        order_id = ok_pay.json()["pedido"]["id_pedido"]
        self.assertEqual(ok_pay.json()["pedido"]["status_pedido"], "PAGO")

        # Review Diferencial 2 via API
        rev = self.client.post(
            "/api/v1/products/prod-kit-hortifruti/reviews",
            json={
                "id_pedido": order_id,
                "nota_estrelas": 5,
                "comentario": "Entrega sustentável impecável!",
                "tag_ids": [1, 2],
            },
            headers=headers,
        )
        self.assertEqual(rev.status_code, 200)
        self.assertEqual(self.test_repo.validate_integrity(), [])


if __name__ == "__main__":
    unittest.main()
