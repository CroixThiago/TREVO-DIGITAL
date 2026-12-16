"""
Trevo Digital — Testes E2E do Front-end Web Desktop (FastAPI + Jinja2 SSR + SEO)
"""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from api.dependencies import get_repo
from data.repository import LocalJsonRepository
from web_desktop.app import create_web_app


class TestWebDesktopSSR(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.store_path = Path(self.tmp_dir.name) / "store.json"
        self.test_repo = LocalJsonRepository(store_path=self.store_path)
        self.app = create_web_app()
        self.app.dependency_overrides[get_repo] = lambda: self.test_repo
        self.client = TestClient(self.app)

    def tearDown(self) -> None:
        self.app.dependency_overrides.clear()
        self.tmp_dir.cleanup()

    def test_home_theming_pagination_and_tokens_css(self) -> None:
        css = self.client.get("/static/tokens.css")
        self.assertEqual(css.status_code, 200)
        self.assertIn("--td-color-navy: #003461", css.text)

        home = self.client.get("/")
        self.assertEqual(home.status_code, 200)
        self.assertIn('data-theme="default"', home.text)
        self.assertIn("Smart Planter Ivy", home.text)
        self.assertIn("?page=2", home.text)

        moda = self.client.get("/?cat=moda-e-acessorios")
        self.assertEqual(moda.status_code, 200)
        self.assertIn('data-theme="moda"', moda.text)
        self.assertIn("Streetwear Sustentável", moda.text)

        page2 = self.client.get("/?page=2")
        self.assertEqual(page2.status_code, 200)
        self.assertIn("Mochila Urbana PET Reciclado", page2.text)

    def test_product_detail_seo_and_desktop_review_modal(self) -> None:
        prod = self.client.get("/produto/kit-de-hortifruti-organico")
        self.assertEqual(prod.status_code, 200)
        self.assertIn("application/ld+json", prod.text)
        self.assertIn("NÍVEL OURO", prod.text)
        self.assertIn("ratingModal", prod.text)

        rev = self.client.post(
            "/produto/kit-de-hortifruti-organico/avaliar",
            data={"nota_estrelas": "5", "comentario": "Excelente entrega sustentável!", "tag_ids": ["1", "4"]},
            follow_redirects=True,
        )
        self.assertEqual(rev.status_code, 200)
        self.assertIn("Excelente entrega sustentável!", rev.text)

    def test_web_checkout_voucher_bot_btc_error_and_success(self) -> None:
        r_bot = self.client.post("/checkout/bot", data={"mensagem": "Tem desconto para cartão?"})
        self.assertEqual(r_bot.status_code, 200)
        self.assertIn("TREVO35", r_bot.text)

        r_vouch = self.client.post("/checkout/voucher", data={"codigo_voucher": "TREVO35"})
        self.assertEqual(r_vouch.status_code, 200)
        self.assertIn("269,38", r_vouch.text)

        r_btc = self.client.post(
            "/checkout/pay",
            data={"codigo_seguro": "COMPLETO", "id_endereco": "end-jairo-001", "codigo_meio": "BITCOIN", "simulate_btc_error": "1"},
        )
        self.assertEqual(r_btc.status_code, 200)
        self.assertIn("Pagamento com Bitcoin Não Concluído", r_btc.text)

        r_ok = self.client.post(
            "/checkout/pay",
            data={"codigo_seguro": "COMPLETO", "id_endereco": "end-jairo-001", "codigo_meio": "CARTAO_CREDITO", "numero_parcelas": "5"},
        )
        self.assertEqual(r_ok.status_code, 200)
        self.assertIn("Compra Concluída com Sucesso!", r_ok.text)


if __name__ == "__main__":
    unittest.main()
