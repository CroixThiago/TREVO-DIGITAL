"""
Trevo Digital — Testes Matemáticos WCAG 2.2 Level AAA & Modo Escuro (Tokens, Web SSR, Kivy, Docs)
"""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from api.dependencies import get_repo
from data.repository import LocalJsonRepository
from web_desktop.app import create_web_app

ROOT = Path(__file__).resolve().parents[1]
TOKENS_PATH = ROOT / "design-system" / "tokens" / "design-tokens.json"


def _rel_luminance(hex_color: str) -> float:
    h = hex_color.strip().lstrip("#")
    rgb = []
    for i in (0, 2, 4):
        c = int(h[i : i + 2], 16) / 255.0
        rgb.append(c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]


def contrast_ratio(fg: str, bg: str) -> float:
    l1 = _rel_luminance(fg)
    l2 = _rel_luminance(bg)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


class TestAAADarkMode(unittest.TestCase):
    def setUp(self) -> None:
        self.tokens = json.loads(TOKENS_PATH.read_text(encoding="utf-8"))
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.repo = LocalJsonRepository(store_path=Path(self.tmp_dir.name) / "store.json")
        self.app = create_web_app()
        self.app.dependency_overrides[get_repo] = lambda: self.repo
        self.client = TestClient(self.app)

    def tearDown(self) -> None:
        self.tmp_dir.cleanup()

    def test_all_light_and_dark_token_pairs_meet_wcag_aaa(self) -> None:
        for mode_name in ("light", "dark"):
            mode = self.tokens["color"]["modes"][mode_name]
            text_pairs = [
                ("textPrimary/surface", mode["textPrimary"], mode["surface"]),
                ("textSecondary/surface", mode["textSecondary"], mode["surface"]),
                ("textMuted/surface", mode["textMuted"], mode["surface"]),
                ("textPrimary/surfaceSubtle", mode["textPrimary"], mode["surfaceSubtle"]),
                ("textSecondary/surfaceSubtle", mode["textSecondary"], mode["surfaceSubtle"]),
                ("textPrimary/canvas", mode["textPrimary"], mode["canvas"]),
                ("link/surface", mode["link"], mode["surface"]),
                ("actionFg/actionBg", mode["actionFg"], mode["actionBg"]),
                ("headerFg/headerBg", mode["headerFg"], mode["headerBg"]),
                ("successFg/successBg", mode["successFg"], mode["successBg"]),
                ("errorFg/errorBg", mode["errorFg"], mode["errorBg"]),
            ]
            for cat_slug, cat_colors in mode["categories"].items():
                text_pairs.append((f"cat.{cat_slug}", cat_colors["fg"], cat_colors["bg"]))

            for label, fg, bg in text_pairs:
                ratio = contrast_ratio(fg, bg)
                self.assertGreaterEqual(
                    ratio,
                    7.0,
                    f"[{mode_name}] {label} ({fg} on {bg}) contrast={ratio:.2f}:1 < 7.0:1 (WCAG AAA)",
                )

            border_ratio = contrast_ratio(mode["border"], mode["surface"])
            self.assertGreaterEqual(
                border_ratio,
                3.0,
                f"[{mode_name}] border/surface contrast={border_ratio:.2f}:1 < 3.0:1",
            )

    def test_web_ssr_dark_and_light_modes_and_accessibility_hooks(self) -> None:
        r_light = self.client.get("/?mode=light")
        self.assertEqual(r_light.status_code, 200)
        self.assertIn('data-color-mode="light"', r_light.text)
        self.assertIn("skip-link", r_light.text)
        self.assertIn("colorModeToggle", r_light.text)

        r_dark = self.client.get("/?mode=dark")
        self.assertEqual(r_dark.status_code, 200)
        self.assertIn('data-color-mode="dark"', r_dark.text)

        r_403_dark = self.client.get("/admin?mode=dark")
        self.assertEqual(r_403_dark.status_code, 403)
        self.assertIn("data-color-mode='dark'", r_403_dark.text)

        login_res = self.client.post(
            "/login",
            data={"email": "admin@trevodigital.com.br", "password": "admin#trevo"},
            follow_redirects=False,
        )
        self.assertEqual(login_res.status_code, 303)
        r_admin_dark = self.client.get("/admin?mode=dark")
        self.assertEqual(r_admin_dark.status_code, 200)
        self.assertIn('data-color-mode="dark"', r_admin_dark.text)

    def test_aaa_css_tokens_and_svg_pdf_docs_exist_with_zero_extra_markdown(self) -> None:
        tokens_css = (ROOT / "design-system" / "tokens" / "tokens.css").read_text(encoding="utf-8")
        app_css = (ROOT / "web_desktop" / "static" / "app.css").read_text(encoding="utf-8")
        self.assertIn('[data-color-mode="dark"]', tokens_css)
        self.assertIn(":focus-visible", app_css)
        self.assertIn("min-height: 44px", app_css)

        self.assertTrue((ROOT / "design-system" / "svg" / "modelagem" / "17-acessibilidade-aaa-e-modo-escuro.svg").exists())
        self.assertTrue((ROOT / "design-system" / "pdf" / "modelagem" / "17-acessibilidade-aaa-e-modo-escuro.pdf").exists())
        self.assertTrue((ROOT / "design-system" / "pdf" / "Trevo-Digital-Acessibilidade-AAA-e-Modo-Escuro.pdf").exists())

        md_files = [p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*.md")]
        self.assertEqual(md_files, ["README.md"])

    def test_user_assets_banners_and_floating_trevobot_chatbot(self) -> None:
        img_dir = ROOT / "web_desktop" / "static" / "img"
        for name in ("logo-trevo.png", "trevobot.png", "selo-nivel-ouro.png", "banner-hero.png", "banner-promo.png", "banner-mid.png"):
            self.assertTrue((img_dir / name).exists(), f"Missing extracted image asset: {name}")

        home = self.client.get("/")
        self.assertEqual(home.status_code, 200)
        self.assertIn("/static/img/logo-trevo.png", home.text)
        self.assertIn("/static/img/trevobot.png", home.text)
        self.assertIn("trevoBotDrawer", home.text)
        self.assertIn("Últimas Buscas", home.text)

        prod = self.client.get("/produto/kit-de-hortifruti-organico")
        self.assertEqual(prod.status_code, 200)
        self.assertIn("/static/img/selo-nivel-ouro.png", prod.text)

        login = self.client.get("/login")
        self.assertEqual(login.status_code, 200)
        self.assertIn("Conta Google", login.text)
        self.assertIn("Conta Apple", login.text)
        self.assertIn("Conta Microsoft", login.text)

        bot_resp = self.client.post("/trevobot/ask", json={"mensagem": "Tem desconto para cartão?"})
        self.assertEqual(bot_resp.status_code, 200)
        self.assertEqual(bot_resp.json()["voucher_sugerido"], "TREVO35")

        kv_text = (ROOT / "mobile_kivy" / "kv" / "trevo.kv").read_text(encoding="utf-8")
        self.assertIn("<TDTrevoBotFab@Button>", kv_text)
        self.assertIn("open_trevobot", kv_text)
        self.assertIn("banner_hero_img", kv_text)
        self.assertIn("gold_badge_img", kv_text)


if __name__ == "__main__":
    unittest.main()
