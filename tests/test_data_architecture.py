"""
Trevo Digital — Testes da Arquitetura Orientada ao Dado (71 Tabelas 4FN + Local JSON)
"""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from core.models import AccessDeniedError, DomainValidationError
from core.services import (
    AccessControlGuard,
    PricingService,
    SeoProjectionService,
    ShippingService,
    TrevoBotService,
)
from data.repository import LocalJsonRepository


class TestDataArchitecture4FN(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.store_path = Path(self.tmp_dir.name) / "store.json"
        self.repo = LocalJsonRepository(store_path=self.store_path)

    def tearDown(self) -> None:
        self.tmp_dir.cleanup()

    def test_seed_contains_all_71_4fn_tables_and_passes_integrity(self) -> None:
        store = json.loads(self.store_path.read_text(encoding="utf-8"))
        self.assertEqual(len(store), 71)
        errors = self.repo.validate_integrity()
        self.assertEqual(errors, [], f"Erros de integridade 4FN encontrados: {errors}")

    def test_authentication_and_rbac_audit_trail(self) -> None:
        # Senha incorreta falha
        bad = self.repo.authenticate_local("jairo.msd@hotmail.com", "errada", "MOBILE_KIVY")
        self.assertIsNone(bad)

        # Login válido e biometria
        auth = self.repo.authenticate_local("jairo.msd@hotmail.com", "trevo123", "MOBILE_KIVY")
        self.assertIsNotNone(auth)
        user_id = auth["usuario"]["id_usuario"]

        bio = self.repo.authenticate_biometric("jairo.msd@hotmail.com", "MOBILE_KIVY")
        self.assertIsNotNone(bio)

        guard = AccessControlGuard(self.repo)
        # Visitante bloqueado no checkout
        with self.assertRaises(AccessDeniedError):
            guard.require(None, "checkout", "EXECUTE", "WEB_DESKTOP")

        # Cliente autorizado no checkout
        guard.require(user_id, "checkout", "EXECUTE", "MOBILE_KIVY")

        # Auditoria gravada com integridade 4FN preservada
        self.assertEqual(self.repo.validate_integrity(), [])

    def test_catalog_theming_pagination_and_seo_json_ld(self) -> None:
        cats = self.repo.list_categories()
        moda = next(c for c in cats if c.slug_seo == "moda-e-acessorios")
        self.assertEqual(moda.cor_header_hex, "#942F00")

        p1 = self.repo.list_products(page=1, per_page=8)
        p2 = self.repo.list_products(page=2, per_page=8)
        self.assertEqual(p1["total"], 12)
        self.assertEqual(len(p1["items"]), 8)
        self.assertEqual(len(p2["items"]), 4)
        self.assertTrue(p1["has_next"])
        self.assertTrue(p2["has_prev"])

        kit = self.repo.get_product("kit-de-hortifruti-organico")
        self.assertIsNotNone(kit)
        self.assertEqual(kit.vendedor_nome, "PalmierVert")
        self.assertEqual(kit.vendedor_nivel, "NÍVEL OURO")
        ld = json.loads(SeoProjectionService.product_json_ld(kit))
        self.assertEqual(ld["@type"], "Product")
        self.assertEqual(ld["offers"]["price"], "90.00")

    def test_e2e_checkout_pricing_btc_error_retry_and_4fn_review(self) -> None:
        user = self.repo.get_user_by_email("jairo.msd@hotmail.com")
        uid = user["id_usuario"]

        # 1. TrevoBot sugere TREVO35
        bot = TrevoBotService(self.repo)
        cart_state = self.repo.get_cart_state(uid)
        reply = bot.reply(uid, cart_state["carrinho"]["id_carrinho"], "Tem desconto para cartão?")
        self.assertEqual(reply["voucher_sugerido"], "TREVO35")

        # 2. Aplica voucher + seguro completo + frete CEP
        v_row = self.repo.apply_cart_voucher(uid, "TREVO35")
        cart_state = self.repo.set_cart_insurance(uid, "COMPLETO")
        ship = ShippingService.estimate_by_cep("01001-000", base_value=90.00)

        totals = PricingService.calculate_checkout_totals(
            valor_produtos=90.00,
            valor_frete_impostos=ship["valor_frete_impostos"],
            percentual_desconto=v_row["percentual_desconto"],
            codigo_voucher="TREVO35",
            seguro_row=cart_state["seguro"],
        )
        self.assertEqual(totals.valor_original, 394.70)
        self.assertEqual(totals.valor_desconto, 138.15)
        self.assertAlmostEqual(totals.valor_total_final, 269.38, places=2)

        # 3. Cartões PCI mascarados
        cards = self.repo.get_user_cards(uid)
        self.assertEqual(len(cards), 5)
        self.assertTrue(all(c.numero_mascarado.startswith("•••• ") for c in cards))

        # 4. Parcelamento 1x-5x sem juros e 6x-11x com juros
        insts = PricingService.calculate_installments(269.39, self.repo.list_installment_table())
        self.assertFalse(insts[4].com_juros)  # 5x
        self.assertAlmostEqual(insts[4].valor_parcela, 53.88, places=2)
        self.assertTrue(insts[5].com_juros)   # 6x

        addrs = self.repo.get_user_addresses(uid)
        # 5. Simula erro Bitcoin (Fluxo Alternativo)
        btc_fail = self.repo.save_order_and_payment(
            id_usuario=uid,
            id_endereco=addrs[0].id_endereco,
            id_janela=1,
            data_entrega_prevista=ship["data_prevista"],
            id_seguro=cart_state["seguro"]["id_seguro"],
            codigo_voucher="TREVO35",
            itens=cart_state["itens"],
            valores=totals.to_dict(),
            codigo_meio="BITCOIN",
            payment_payload={
                "endereco_carteira": "bc1q...x8z3c",
                "valor_btc": PricingService.convert_brl_to_btc(269.39),
                "cotacao_conversao": 3285.24,
            },
            simulate_btc_error=True,
        )
        self.assertEqual(btc_fail["pedido"]["status_pedido"], "ERRO_PAGTO")
        self.assertEqual(len(btc_fail["erros"]), 3)

        # 6. Retry com MasterCard 5x sem juros -> PAGO
        ok_order = self.repo.save_order_and_payment(
            id_usuario=uid,
            id_endereco=addrs[0].id_endereco,
            id_janela=1,
            data_entrega_prevista=ship["data_prevista"],
            id_seguro=cart_state["seguro"]["id_seguro"],
            codigo_voucher="TREVO35",
            itens=cart_state["itens"],
            valores=totals.to_dict(),
            codigo_meio="CARTAO_CREDITO",
            payment_payload={
                "id_cartao": cards[1].id_cartao,
                "numero_parcelas": 5,
                "valor_parcela": insts[4].valor_parcela,
            },
        )
        self.assertEqual(ok_order["pedido"]["status_pedido"], "PAGO")

        # 7. Avaliação Diferencial 2 (Tags + Foto em 4FN)
        aval = self.repo.submit_review(
            id_usuario=uid,
            id_produto="prod-kit-hortifruti",
            id_pedido=ok_order["pedido"]["id_pedido"],
            nota_estrelas=4,
            comentario="Qualidade excepcional e transparência total via QR Code!",
            tag_ids=[1, 2, 4],
            photo_urls=["/static/img/review-1.jpg"],
        )
        self.assertEqual(aval["nota_estrelas"], 4)
        reviews = self.repo.list_product_reviews("prod-kit-hortifruti")
        self.assertTrue(any("Embalagem Sustentável" in r["tags"] and len(r["fotos"]) == 1 for r in reviews))

        # Avaliação sem pedido válido deve falhar
        with self.assertRaises(DomainValidationError):
            self.repo.submit_review(uid, "prod-kit-hortifruti", "TD-INEXISTENTE", 5, "Teste")

        # 8. Integridade referencial 4FN permanece 100% íntegra após todas as mutações!
        self.assertEqual(self.repo.validate_integrity(), [])


if __name__ == "__main__":
    unittest.main()
