"""
Trevo Digital — Testes do App Mobile Kivy (ThemeManager + MobileController + .kv)
"""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from data.repository import LocalJsonRepository
from mobile_kivy.controller import MobileController
from mobile_kivy.theme import ThemeManager, hex_to_rgba

ROOT = Path(__file__).resolve().parents[1]


class TestMobileKivyLayer(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.store_path = Path(self.tmp_dir.name) / "store.json"
        self.repo = LocalJsonRepository(store_path=self.store_path)
        self.theme = ThemeManager()
        self.ctrl = MobileController(repo=self.repo, theme=self.theme)

    def tearDown(self) -> None:
        self.tmp_dir.cleanup()

    def test_theme_manager_loads_official_tokens_and_wcag_themes(self) -> None:
        self.assertEqual(self.theme.navy, hex_to_rgba("#003461"))
        self.assertEqual(self.theme.blue, hex_to_rgba("#004E89"))

        bg, fg = self.theme.set_category_theme("moda-e-acessorios")
        self.assertEqual(bg, hex_to_rgba("#942F00"))
        self.assertEqual(fg, hex_to_rgba("#FFFFFF"))

        bg_casa, fg_casa = self.theme.set_category_theme("casa-e-decoracao")
        self.assertEqual(bg_casa, hex_to_rgba("#FCAF17"))
        self.assertEqual(fg_casa, hex_to_rgba("#001F3A"))  # Correção WCAG AAA!

    def test_dark_mode_toggle_updates_colors(self) -> None:
        self.assertEqual(self.theme.color_mode, "light")
        self.assertEqual(self.theme.canvas, hex_to_rgba("#EEF2F6"))

        new_mode = self.theme.toggle_color_mode()
        self.assertEqual(new_mode, "dark")
        self.assertEqual(self.theme.canvas, hex_to_rgba("#060E18"))
        self.assertEqual(self.theme.surface, hex_to_rgba("#0D1B2A"))
        self.assertEqual(self.theme.action_bg, hex_to_rgba("#56B8F5"))
        self.assertEqual(self.theme.action_fg, hex_to_rgba("#041527"))

        bg_moda, fg_moda = self.theme.set_category_theme("moda-e-acessorios")
        self.assertEqual(bg_moda, hex_to_rgba("#4A1803"))
        self.assertEqual(fg_moda, hex_to_rgba("#FFD8C4"))

        self.assertEqual(self.theme.toggle_color_mode(), "light")
        self.assertEqual(self.theme.canvas, hex_to_rgba("#EEF2F6"))

    def test_kv_file_exists_and_has_safe_zone_padding(self) -> None:
        kv_path = ROOT / "mobile_kivy" / "kv" / "trevo.kv"
        self.assertTrue(kv_path.exists())
        kv_text = kv_path.read_text(encoding="utf-8")
        self.assertIn("dp(88)", kv_text)
        self.assertIn("toggle_color_mode", kv_text)
        self.assertIn("<HomeScreen>", kv_text)
        self.assertIn("<CheckoutScreen>", kv_text)

    def test_mobile_controller_offline_e2e_flow(self) -> None:
        self.assertTrue(self.ctrl.login_biometric("jairo.msd@hotmail.com"))
        home = self.ctrl.load_home_products(category_slug="moda-e-acessorios")
        self.assertGreaterEqual(home["total"], 1)
        self.assertEqual(self.theme.header_bg, hex_to_rgba("#942F00"))

        bot = self.ctrl.ask_trevobot("Tem desconto para cartão?")
        self.assertEqual(bot["voucher_sugerido"], "TREVO35")

        self.ctrl.apply_voucher("TREVO35")
        summary = self.ctrl.get_checkout_summary()
        self.assertAlmostEqual(summary["totals"]["valor_total_final"], 269.38, places=2)
        self.assertEqual(len(summary["cards"]), 5)


if __name__ == "__main__":
    unittest.main()
