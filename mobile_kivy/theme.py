"""
Trevo Digital — ThemeManager (Carrega design-tokens.json v2.0 AAA para Kivy RGBA)
Garante fidelidade WCAG 2.2 AAA (>= 7.0:1), Modo Claro / Modo Escuro e tematização por categoria.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
TOKENS_JSON_PATH = ROOT / "design-system" / "tokens" / "design-tokens.json"


def hex_to_rgba(hex_str: str, alpha: float = 1.0) -> tuple[float, float, float, float]:
    h = hex_str.strip().lstrip("#")
    if len(h) != 6:
        return (0.0, 0.204, 0.380, alpha)
    r = int(h[0:2], 16) / 255.0
    g = int(h[2:4], 16) / 255.0
    b = int(h[4:6], 16) / 255.0
    return (round(r, 4), round(g, 4), round(b, 4), alpha)


class ThemeManager:
    """Lê tokens WCAG 2.2 AAA do Design System e expõe cores RGBA em modos Claro e Escuro."""

    def __init__(
        self,
        tokens_path: Path = TOKENS_JSON_PATH,
        color_mode: str = "light",
    ) -> None:
        self.raw: dict[str, Any] = json.loads(tokens_path.read_text(encoding="utf-8"))
        brand = self.raw["color"]["brand"]

        self.navy = hex_to_rgba(brand["navy"]["value"])
        self.blue = hex_to_rgba(brand["blueAAA"]["value"])
        self.teal = hex_to_rgba(brand["tealAAA"]["value"])
        self.orange = hex_to_rgba(brand["orangeAAA"]["value"])
        self.amber = hex_to_rgba(brand["amber"]["value"])
        self.white = hex_to_rgba("#FFFFFF")

        self.color_mode = "dark" if color_mode == "dark" else "light"
        self.active_theme_slug = "default"
        self._apply_mode(self.color_mode)
        self.set_category_theme(self.active_theme_slug)

    def _apply_mode(self, mode: str) -> None:
        modes = self.raw["color"]["modes"]
        chosen = modes["dark"] if mode == "dark" else modes["light"]
        self.color_mode = "dark" if mode == "dark" else "light"

        self.canvas = hex_to_rgba(chosen["canvas"])
        self.surface = hex_to_rgba(chosen["surface"])
        self.surface_subtle = hex_to_rgba(chosen["surfaceSubtle"])
        self.border = hex_to_rgba(chosen["border"])
        self.border_light = hex_to_rgba(chosen["borderSubtle"])
        self.text_primary = hex_to_rgba(chosen["textPrimary"])
        self.text_secondary = hex_to_rgba(chosen["textSecondary"])
        self.text_muted = hex_to_rgba(chosen["textMuted"])
        self.link = hex_to_rgba(chosen["link"])
        self.action_bg = hex_to_rgba(chosen["actionBg"])
        self.action_fg = hex_to_rgba(chosen["actionFg"])
        self.focus_ring = hex_to_rgba(chosen["focusRing"])
        self.success = hex_to_rgba(chosen["successFg"])
        self.success_bg = hex_to_rgba(chosen["successBg"])
        self.error = hex_to_rgba(chosen["errorFg"])
        self.error_dark = hex_to_rgba(chosen["errorFg"])
        self.error_bg = hex_to_rgba(chosen["errorBg"])

    def set_color_mode(self, mode: str) -> str:
        """Define explicitamente 'light' ou 'dark' e recalcula todas as cores AAA."""
        self._apply_mode(mode)
        self.set_category_theme(self.active_theme_slug)
        return self.color_mode

    def toggle_color_mode(self) -> str:
        """Alterna entre Modo Claro e Modo Escuro AAA."""
        next_mode = "dark" if self.color_mode == "light" else "light"
        return self.set_color_mode(next_mode)

    def set_category_theme(
        self, slug: str
    ) -> tuple[tuple[float, float, float, float], tuple[float, float, float, float]]:
        categories = self.raw["color"]["modes"][self.color_mode]["categories"]
        mapping = {
            "default": categories["recomendados"],
            "recomendados": categories["recomendados"],
            "moda": categories["moda"],
            "moda-e-acessorios": categories["moda"],
            "casa": categories["casa"],
            "casa-e-decoracao": categories["casa"],
            "saude": categories["saude"],
            "familia-e-saude": categories["saude"],
        }
        chosen = mapping.get(slug, categories["recomendados"])
        self.active_theme_slug = slug
        self.header_bg = hex_to_rgba(chosen["bg"])
        self.header_fg = hex_to_rgba(chosen["fg"])
        return self.header_bg, self.header_fg
