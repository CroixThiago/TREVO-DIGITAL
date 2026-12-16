"""
Trevo Digital — Testes de Personas, Níveis de Acesso (L0–L5) e Painel Administrativo
Cobre segregação de funções entre Visitante, Cliente, Vendedor Ouro, Auditoria L4 e Admin L5.
"""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from api.dependencies import get_repo
from data.repository import LocalJsonRepository
from mobile_kivy.controller import MobileController
from web_desktop.app import create_web_app


class TestPersonasAndAdminRBAC(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.store_path = Path(self.tmp_dir.name) / "store.json"
        self.repo = LocalJsonRepository(store_path=self.store_path)
        self.app = create_web_app()
        self.app.dependency_overrides[get_repo] = lambda: self.repo
        self.client = TestClient(self.app)

    def tearDown(self) -> None:
        self.app.dependency_overrides.clear()
        self.tmp_dir.cleanup()

    def _bearer(self, email: str, password: str) -> dict[str, str]:
        r = self.client.post("/api/v1/auth/login", json={"email": email, "password": password})
        self.assertEqual(r.status_code, 200)
        return {"Authorization": f"Bearer {r.json()['access_token']}"}

    def test_l4_auditor_read_only_vs_l5_admin_full_control(self) -> None:
        # L1 Cliente (Jairo) bloqueado em todas as rotas Admin -> 403
        jairo_hdr = self._bearer("jairo.msd@hotmail.com", "trevo123")
        self.assertEqual(self.client.get("/api/v1/admin/dashboard", headers=jairo_hdr).status_code, 403)
        self.assertEqual(self.client.get("/api/v1/admin/users", headers=jairo_hdr).status_code, 403)

        # L4 Auditoria (Marina) acessa dashboard, audit e payment-errors -> 200, mas bloqueada em mutações -> 403
        marina_hdr = self._bearer("marina.audit@trevodigital.com.br", "audit123")
        self.assertEqual(self.client.get("/api/v1/admin/dashboard", headers=marina_hdr).status_code, 200)
        self.assertEqual(self.client.get("/api/v1/admin/payment-errors", headers=marina_hdr).status_code, 200)
        self.assertEqual(self.client.get("/api/v1/admin/audit", headers=marina_hdr).status_code, 200)
        self.assertEqual(self.client.get("/api/v1/admin/users", headers=marina_hdr).status_code, 403)
        self.assertEqual(
            self.client.post(
                "/api/v1/admin/vouchers",
                json={"codigo_voucher": "HACK50", "percentual_desconto": 50.0, "ativo": True},
                headers=marina_hdr,
            ).status_code,
            403,
        )

        # L5 Admin (Rafael) controla usuários, vouchers, vendedores e moderação -> 200
        admin_hdr = self._bearer("admin@trevodigital.com.br", "admin#trevo")
        dash = self.client.get("/api/v1/admin/dashboard", headers=admin_hdr)
        self.assertEqual(dash.status_code, 200)
        self.assertEqual(dash.json()["kpis"]["total_usuarios"], 5)

        v_resp = self.client.post(
            "/api/v1/admin/vouchers",
            json={"codigo_voucher": "TREVO40", "percentual_desconto": 40.0, "ativo": True},
            headers=admin_hdr,
        )
        self.assertEqual(v_resp.status_code, 200)
        self.assertEqual(v_resp.json()["voucher"]["codigo_voucher"], "TREVO40")

        s_resp = self.client.post(
            "/api/v1/admin/sellers/vend-korova-002/level",
            json={"nivel_codigo": "PRATA"},
            headers=admin_hdr,
        )
        self.assertEqual(s_resp.status_code, 200)
        self.assertEqual(s_resp.json()["vendedor"]["nivel_codigo"], "PRATA")

        r_role = self.client.post(
            "/api/v1/admin/users/usr-korova-003/roles",
            json={"perfis": ["VENDEDOR_OURO"]},
            headers=admin_hdr,
        )
        self.assertEqual(r_role.status_code, 200)
        self.assertEqual(self.repo.validate_integrity(), [])

    def test_web_admin_console_ssr_access_control(self) -> None:
        # Cookie padrão (Jairo L1) -> 403 em /admin
        denied = self.client.get("/admin")
        self.assertEqual(denied.status_code, 403)
        self.assertIn("Acesso Restrito ao Nível Administrador", denied.text)

        # Login como Admin L5 -> 200 em /admin e cria voucher via formulário
        self.client.post("/login", data={"email": "admin@trevodigital.com.br", "password": "admin#trevo"}, follow_redirects=False)
        ok = self.client.get("/admin")
        self.assertEqual(ok.status_code, 200)
        self.assertIn("Painel Administrativo", ok.text)
        self.assertIn("Rafael Oliveira", ok.text)

        post_v = self.client.post("/admin/vouchers", data={"codigo_voucher": "ECO50", "percentual_desconto": "50"})
        self.assertEqual(post_v.status_code, 200)
        self.assertIn("ECO50", post_v.text)

    def test_mobile_kivy_admin_access_guard(self) -> None:
        ctrl = MobileController(repo=self.repo)
        self.assertTrue(ctrl.login("jairo.msd@hotmail.com", "trevo123"))
        self.assertFalse(ctrl.can_access_admin())

        self.assertTrue(ctrl.login("admin@trevodigital.com.br", "admin#trevo"))
        self.assertTrue(ctrl.can_access_admin())
        snap = ctrl.get_admin_snapshot()
        self.assertTrue(snap["allowed"])
        self.assertEqual(snap["kpis"]["total_usuarios"], 5)


if __name__ == "__main__":
    unittest.main()
