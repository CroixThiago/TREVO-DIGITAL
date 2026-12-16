"""
Trevo Digital Design System — Vector SVG & PDF Generator
Gera todas as 5 pranchas vetoriais SVG, a prancha Master consolidada em SVG,
as versões individuais em PDF e o Manual Completo em PDF (multi-página).
"""

from __future__ import annotations

import html
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SVG_DIR = ROOT / "design-system" / "svg"
PDF_DIR = ROOT / "design-system" / "pdf"
PDF_BOARDS_DIR = PDF_DIR / "pranchas"

CHROME_PATHS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
]

W = 1600
H = 1131  # Exact A4 Landscape ratio (297 / 210 = 1.4143)

FONT_SANS = "'Segoe UI', Roboto, Arial, sans-serif"
FONT_BRAND = "Georgia, 'Times New Roman', serif"
FONT_MONO = "Consolas, 'Courier New', monospace"


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def wrap_lines(text: str, max_chars: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        if not cur:
            cur = w
        elif len(cur) + 1 + len(w) <= max_chars:
            cur = f"{cur} {w}"
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def find_browser() -> str:
    for p in CHROME_PATHS:
        if os.path.exists(p):
            return p
    raise FileNotFoundError("Chrome ou Edge não encontrado para geração de PDF.")


def svg_defs() -> str:
    return """
  <defs>
    <filter id="shadow-xs" x="-10%" y="-10%" width="120%" height="125%">
      <feDropShadow dx="0" dy="1" stdDeviation="1.5" flood-color="#003461" flood-opacity="0.09"/>
    </filter>
    <filter id="shadow-sm" x="-10%" y="-10%" width="120%" height="125%">
      <feDropShadow dx="0" dy="2" stdDeviation="4" flood-color="#003461" flood-opacity="0.12"/>
    </filter>
    <filter id="shadow-md" x="-12%" y="-12%" width="124%" height="128%">
      <feDropShadow dx="0" dy="4" stdDeviation="7" flood-color="#003461" flood-opacity="0.16"/>
    </filter>
    <filter id="shadow-lg" x="-15%" y="-15%" width="130%" height="135%">
      <feDropShadow dx="0" dy="8" stdDeviation="14" flood-color="#003461" flood-opacity="0.24"/>
    </filter>
    <linearGradient id="clover-top" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#9BE300"/>
      <stop offset="55%" stop-color="#6AC41A"/>
      <stop offset="100%" stop-color="#399E1A"/>
    </linearGradient>
    <linearGradient id="clover-left" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFF000"/>
      <stop offset="60%" stop-color="#D4E100"/>
      <stop offset="100%" stop-color="#9AC800"/>
    </linearGradient>
    <linearGradient id="clover-right" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#80D400"/>
      <stop offset="60%" stop-color="#4AB818"/>
      <stop offset="100%" stop-color="#2B8A14"/>
    </linearGradient>
    <linearGradient id="bot-body" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#F8FAFC"/>
      <stop offset="100%" stop-color="#CBD5E1"/>
    </linearGradient>
    <marker id="arrow-navy" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#003461"/>
    </marker>
    <marker id="arrow-blue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#0083CA"/>
    </marker>
    <marker id="arrow-red" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#D32F2F"/>
    </marker>
  </defs>
"""


def clover_symbol(x: float, y: float, scale: float = 1.0, mono_color: str | None = None) -> str:
    """Vectorized Trevo Digital 3-leaf clover logo centered around (0..100, 0..100)."""
    f1 = mono_color if mono_color else "url(#clover-top)"
    f2 = mono_color if mono_color else "url(#clover-left)"
    f3 = mono_color if mono_color else "url(#clover-right)"
    accent = mono_color if mono_color else "#DCE8B6"
    return f"""
  <g transform="translate({x}, {y}) scale({scale})">
    <!-- Top Leaf -->
    <path d="M52,46 C44,35 34,23 36,12 C38,2 50,-2 60,4 C70,10 71,24 62,38 C58,44 54,47 52,46 Z" fill="{f1}"/>
    <path d="M52,46 C50,34 52,18 60,4 C68,12 68,26 59,39 Z" fill="{mono_color if mono_color else '#45A817'}" opacity="{0.65 if not mono_color else 0.35}"/>
    <!-- Bottom Left Leaf -->
    <path d="M47,50 C34,47 18,49 10,60 C2,71 5,86 18,90 C30,94 40,86 35,72 C32,63 39,55 47,50 Z" fill="{f2}"/>
    <path d="M47,50 C37,54 31,61 33,70 C28,63 29,55 47,50 Z" fill="{accent}" opacity="{0.7 if not mono_color else 0.25}"/>
    <!-- Bottom Right Leaf -->
    <path d="M54,51 C66,46 83,51 90,64 C96,77 88,92 73,93 C58,94 48,82 52,66 C54,58 56,54 54,51 Z" fill="{f3}"/>
    <path d="M56,57 C66,57 76,65 73,75 C70,83 59,82 56,73 C62,76 68,72 67,65 C66,61 60,59 56,57 Z" fill="{accent}" opacity="{0.85 if not mono_color else 0.3}"/>
  </g>
"""


def trevo_bot_icon(x: float, y: float, scale: float = 1.0) -> str:
    return f"""
  <g transform="translate({x}, {y}) scale({scale})">
    <ellipse cx="42" cy="88" rx="18" ry="4" fill="#003461" opacity="0.16"/>
    <!-- Body -->
    <path d="M27,54 C27,48 57,48 57,54 L54,76 C54,80 30,80 30,76 Z" fill="url(#bot-body)" stroke="#94A3B8" stroke-width="1.2"/>
    <circle cx="42" cy="64" r="6" fill="#00AFAD" opacity="0.85"/>
    <!-- Waving Arm -->
    <path d="M56,55 L68,42" stroke="#003461" stroke-width="5" stroke-linecap="round"/>
    <circle cx="69" cy="40" r="5" fill="#003461"/>
    <!-- Left Arm -->
    <path d="M28,55 L20,66" stroke="#94A3B8" stroke-width="4.5" stroke-linecap="round"/>
    <!-- Legs -->
    <rect x="33" y="77" width="6" height="9" rx="3" fill="#FCAF17"/>
    <rect x="45" y="77" width="6" height="9" rx="3" fill="#FCAF17"/>
    <!-- Head -->
    <rect x="18" y="14" width="48" height="36" rx="16" fill="url(#bot-body)" stroke="#94A3B8" stroke-width="1.4"/>
    <!-- Ear Accents -->
    <rect x="14" y="25" width="5" height="14" rx="2.5" fill="#FCAF17"/>
    <rect x="65" y="25" width="5" height="14" rx="2.5" fill="#FCAF17"/>
    <!-- Visor -->
    <rect x="24" y="20" width="36" height="24" rx="9" fill="#0F172A"/>
    <!-- Glowing Eyes -->
    <rect x="30" y="26" width="8" height="11" rx="4" fill="#00E5C3"/>
    <rect x="46" y="26" width="8" height="11" rx="4" fill="#00E5C3"/>
  </g>
"""


def star_row(x: float, y: float, filled: int = 5, size: float = 12, color: str = "#003461", empty: str = "#CBD5E1") -> str:
    stars = []
    for i in range(5):
        c = color if i < filled else empty
        sx = x + i * (size + 3)
        # Star path normalized to 12x12
        s = size / 12.0
        stars.append(
            f'<polygon transform="translate({sx},{y}) scale({s})" '
            f'points="6,0 7.7,3.9 12,4.4 8.8,7.3 9.7,11.5 6,9.4 2.3,11.5 3.2,7.3 0,4.4 4.3,3.9" fill="{c}"/>'
        )
    return "".join(stars)


def board_header(num: str, title: str, subtitle: str, tag: str) -> str:
    return f"""
  <!-- Board Background -->
  <rect x="0" y="0" width="{W}" height="{H}" fill="#F4F6F8"/>
  <!-- Top Institutional Bar -->
  <rect x="0" y="0" width="{W}" height="86" fill="#003461"/>
  <rect x="0" y="83" width="{W}" height="3" fill="#0083CA"/>
  {clover_symbol(34, 17, 0.52)}
  <text x="96" y="49" font-family="{FONT_BRAND}" font-size="24" fill="#FFFFFF" letter-spacing="0.3">TrevoDigital</text>
  <line x1="256" y1="20" x2="256" y2="66" stroke="#1E5282" stroke-width="1.5"/>
  <text x="278" y="25" font-family="{FONT_SANS}" font-size="10.5" font-weight="700" fill="#00AFAD" letter-spacing="1.4">DESIGN SYSTEM v1.0 • PRANCHA {esc(num)}</text>
  <text x="278" y="48" font-family="{FONT_SANS}" font-size="18.5" font-weight="700" fill="#FFFFFF">{esc(title)}</text>
  <text x="278" y="68" font-family="{FONT_SANS}" font-size="11.5" fill="#CBD5E1">{esc(subtitle)}</text>
  <rect x="1156" y="27" width="408" height="32" rx="16" fill="#0A457A" stroke="#0083CA" stroke-width="1"/>
  <text x="1360" y="47" font-family="{FONT_SANS}" font-size="11.5" font-weight="700" fill="#FFFFFF" text-anchor="middle" letter-spacing="0.6">{esc(tag)}</text>
"""


def card_panel(x: float, y: float, w: float, h: float, title: str = "", badge: str = "", badge_bg: str = "#EBF5FC", badge_fg: str = "#003461") -> str:
    out = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#FFFFFF" stroke="#E2E8F0" stroke-width="1" filter="url(#shadow-sm)"/>'
    ]
    if title:
        out.append(f'<text x="{x+22}" y="{y+32}" font-family="{FONT_SANS}" font-size="15" font-weight="700" fill="#003461">{esc(title)}</text>')
        out.append(f'<line x1="{x+22}" y1="{y+46}" x2="{x+w-22}" y2="{y+46}" stroke="#E2E8F0" stroke-width="1"/>')
    if badge:
        bw = max(90, len(badge) * 7.2 + 22)
        out.append(f'<rect x="{x+w-22-bw}" y="{y+15}" width="{bw}" height="22" rx="11" fill="{badge_bg}"/>')
        out.append(f'<text x="{x+w-22-bw/2}" y="{y+30}" font-family="{FONT_SANS}" font-size="10.5" font-weight="700" fill="{badge_fg}" text-anchor="middle">{esc(badge)}</text>')
    return "\n  ".join(out)


def board_footer(page_info: str) -> str:
    return f"""
  <line x1="40" y1="1096" x2="{W-40}" y2="1096" stroke="#CBD5E1" stroke-width="1"/>
  <text x="40" y="1115" font-family="{FONT_SANS}" font-size="11" fill="#64748B">Trevo Digital Design System v1.0.0 — Estrutura escalável para SEO, Fluidez e Reuso (15+ países)</text>
  <text x="{W-40}" y="1115" font-family="{FONT_SANS}" font-size="11" font-weight="700" fill="#003461" text-anchor="end">{esc(page_info)}</text>
"""


def wrap_svg(body: str, width: int = W, height: int = H) -> str:
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
{svg_defs()}
{body}
</svg>
"""


# ==============================================================================
# PRANCHA 01: FUNDAMENTOS — IDENTIDADE VISUAL & PALETA DE CORES
# ==============================================================================
def build_board_01() -> str:
    parts = [
        board_header(
            "01 / 06",
            "Fundamentos: Identidade Visual, Paleta de Cores & Acessibilidade",
            "Base cromática oficial (assets/colors.png) + matriz WCAG AA",
            "TOKENS: --td-color-*  •  TEMA MULTI-CATEGORIA",
        )
    ]

    # Left Column: Brand Identity (x=40, w=490)
    parts.append(card_panel(40, 106, 490, 415, "1. Identidade da Marca (TrevoDigital)", "CLEAR SPACE 0.5x"))
    # Clear space box
    parts.append('<rect x="66" y="168" width="438" height="196" rx="8" fill="#003461"/>')
    parts.append('<rect x="86" y="184" width="398" height="164" fill="none" stroke="#00AFAD" stroke-width="1" stroke-dasharray="4 4" opacity="0.7"/>')
    parts.append('<text x="285" y="179" font-family="' + FONT_MONO + '" font-size="10" fill="#00AFAD" text-anchor="middle">Área de Proteção Mínima = 0.5× altura do símbolo</text>')
    parts.append(clover_symbol(230, 194, 1.05))
    parts.append(f'<text x="285" y="330" font-family="{FONT_BRAND}" font-size="34" fill="#FFFFFF" text-anchor="middle">TrevoDigital</text>')

    parts.append(f'<text x="66" y="392" font-family="{FONT_SANS}" font-size="12.5" font-weight="700" fill="#003461">Diretrizes de Uso do Logotipo</text>')
    rules = [
        "• Símbolo orgânico em 3 folhas verdes/amarelas (Eco + Tecnologia).",
        "• Wordmark em CamelCase sem espaço: TrevoDigital (Georgia Serif).",
        "• Largura mínima digital: 28px (símbolo) / 110px (lockup completo).",
        "• Proibido alterar proporções, rotacionar ou aplicar sombras pesadas.",
    ]
    for idx, line in enumerate(rules):
        parts.append(f'<text x="66" y="{415 + idx*21}" font-family="{FONT_SANS}" font-size="11.5" fill="#475569">{esc(line)}</text>')

    # Variations card (x=40, y=540, w=490, h=300)
    parts.append(card_panel(40, 540, 490, 300, "2. Variações & Aplicações Temáticas", "4 VARIANTES"))
    vars_data = [
        (64, 606, "#003461", "#FFFFFF", False, "Institucional Escura (Padrão)"),
        (292, 606, "#FFFFFF", "#003461", False, "Fundo Claro (Web / Docs)"),
        (64, 722, "#F26522", "#FFFFFF", False, "Tema Moda e Acessórios"),
        (292, 722, "#003461", "#FFFFFF", True, "Monocromática (Branco)"),
    ]
    for vx, vy, bg, fg, is_mono, label in vars_data:
        stroke = "#CBD5E1" if bg == "#FFFFFF" else bg
        parts.append(f'<rect x="{vx}" y="{vy}" width="212" height="78" rx="8" fill="{bg}" stroke="{stroke}" stroke-width="1"/>')
        parts.append(clover_symbol(vx + 14, vy + 16, 0.44, "#FFFFFF" if is_mono else None))
        parts.append(f'<text x="{vx+68}" y="{vy+46}" font-family="{FONT_BRAND}" font-size="20" fill="{fg}">TrevoDigital</text>')
        parts.append(f'<text x="{vx}" y="{vy+95}" font-family="{FONT_SANS}" font-size="11" font-weight="600" fill="#475569">{esc(label)}</text>')

    # Mascot Card (x=40, y=858, w=490, h=218)
    parts.append(card_panel(40, 858, 490, 218, "3. Assistente Virtual (TrevoBot) & Zona Segura", "FAB FLUTUANTE"))
    parts.append(trevo_bot_icon(54, 922, 1.15))
    bot_notes = [
        ("Papel:", "Auxiliar no pagamento e sugerir cupons (TREVO35)."),
        ("Correção UX:", "Aplicar padding-bottom: 88px nas telas com scroll"),
        ("", "p/ não cobrir botões como 'ESCOLHER OUTRO ENDEREÇO'."),
        ("Posição:", "right: 16px, bottom: 72px (recolhível ao rolar)."),
    ]
    for idx, (k, v) in enumerate(bot_notes):
        yy = 936 + idx * 24
        if k:
            parts.append(f'<text x="166" y="{yy}" font-family="{FONT_SANS}" font-size="11.5" font-weight="700" fill="#003461">{esc(k)}</text>')
            parts.append(f'<text x="246" y="{yy}" font-family="{FONT_SANS}" font-size="11" fill="#475569">{esc(v)}</text>')
        else:
            parts.append(f'<text x="166" y="{yy}" font-family="{FONT_SANS}" font-size="11" fill="#475569">{esc(v)}</text>')

    # Right Column: Color System (x=554, w=1006)
    parts.append(card_panel(554, 106, 1006, 415, "4. Paleta Oficial da Marca (assets/colors.png)", "5 CORES PRINCIPAIS"))
    brand_colors = [
        ("#003461", "#FFFFFF", "Navy Primary", "--td-color-navy", "RGB(0, 52, 97)", "12.56:1 AAA", "Header, Splash, Login, Bot, Step Ativo"),
        ("#0083CA", "#FFFFFF", "Action Blue", "--td-color-blue", "RGB(0, 131, 202)", "4.24:1 AA*", "CTAs Primários, Links, Parcelamento"),
        ("#00AFAD", "#003461", "Eco Teal", "--td-color-teal", "RGB(0, 175, 173)", "4.60:1 AA*", "Família & Saúde, PIX, Selo Eco"),
        ("#F26522", "#FFFFFF", "Moda Orange", "--td-color-orange", "RGB(242, 101, 34)", "3.26:1 AA*", "Moda & Acessórios, Promoções"),
        ("#FCAF17", "#003461", "Amber Gold", "--td-color-amber", "RGB(252, 175, 23)", "6.41:1 AA*", "Casa & Decoração, Bitcoin, Ouro"),
    ]
    for i, (hx, fg, name, token, rgb, ratio, role) in enumerate(brand_colors):
        cx = 576 + i * 194
        parts.append(f'<rect x="{cx}" y="170" width="182" height="190" rx="8" fill="{hx}" filter="url(#shadow-xs)"/>')
        parts.append(f'<text x="{cx+14}" y="200" font-family="{FONT_SANS}" font-size="13.5" font-weight="700" fill="{fg}">{esc(name)}</text>')
        parts.append(f'<text x="{cx+14}" y="220" font-family="{FONT_MONO}" font-size="15" font-weight="700" fill="{fg}">{esc(hx)}</text>')
        parts.append(f'<text x="{cx+14}" y="240" font-family="{FONT_SANS}" font-size="10.5" fill="{fg}" opacity="0.9">{esc(rgb)}</text>')
        parts.append(f'<rect x="{cx+14}" y="314" width="104" height="22" rx="11" fill="{fg}" opacity="0.18"/>')
        parts.append(f'<text x="{cx+66}" y="329" font-family="{FONT_SANS}" font-size="10.5" font-weight="700" fill="{fg}" text-anchor="middle">{esc(ratio)}</text>')
        parts.append(f'<text x="{cx}" y="382" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="#003461">{esc(token)}</text>')
        for li, rline in enumerate(wrap_lines(role, 26)[:2]):
            parts.append(f'<text x="{cx}" y="{401 + li*16}" font-family="{FONT_SANS}" font-size="11" fill="#475569">{esc(rline)}</text>')
    parts.append(f'<text x="576" y="498" font-family="{FONT_SANS}" font-size="11" fill="#64748B">* Nota de Auditoria WCAG: Em #00AFAD e #FCAF17, utilizar texto #003461 (como na paleta oficial) para garantir contraste AA.</text>')

    # Neutrals Card (x=554, y=540, w=1006, h=235)
    parts.append(card_panel(554, 540, 1006, 235, "5. Escala Neutra & Superfícies", "9 TOKENS NEUTROS"))
    neutrals = [
        ("#FFFFFF", "#003461", "White", "Cards / Inputs"),
        ("#F4F6F8", "#003461", "Subtle", "Web BG"),
        ("#E6E7E8", "#003461", "Canvas", "App BG"),
        ("#D1D5DB", "#003461", "Border Light", "Divisores"),
        ("#C4C7CC", "#003461", "Muted", "Bolha User"),
        ("#757575", "#FFFFFF", "Text Muted", "Placeholders"),
        ("#555555", "#FFFFFF", "Text Sec.", "Descrições"),
        ("#2D3136", "#FFFFFF", "Text Pri.", "Leitura"),
        ("#111827", "#FFFFFF", "Black", "Títulos Web"),
    ]
    for i, (hx, fg, name, use) in enumerate(neutrals):
        nx = 576 + i * 107
        parts.append(f'<rect x="{nx}" y="606" width="96" height="82" rx="6" fill="{hx}" stroke="#CBD5E1" stroke-width="1"/>')
        parts.append(f'<text x="{nx+48}" y="652" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{fg}" text-anchor="middle">{esc(hx)}</text>')
        parts.append(f'<text x="{nx}" y="708" font-family="{FONT_SANS}" font-size="11" font-weight="700" fill="#003461">{esc(name)}</text>')
        parts.append(f'<text x="{nx}" y="724" font-family="{FONT_SANS}" font-size="10" fill="#64748B">{esc(use)}</text>')

    # Semantic + Audit Card (x=554, y=794, w=492, h=282)
    parts.append(card_panel(554, 794, 492, 282, "6. Cores Semânticas (Feedback)", "4 ESTADOS"))
    sems = [
        ("#1E8E3E", "#E6F4EA", "Sucesso", "Compra concluída, estoque OK, voucher válido"),
        ("#D32F2F", "#FDECEA", "Erro Crítico", "Erro Bitcoin (#5D1010 texto), campos inválidos"),
        ("#FCAF17", "#FFF8E1", "Alerta / Ouro", "Nível Ouro, prazo de boleto, avisos"),
        ("#0083CA", "#EBF5FC", "Informação", "Frete Grátis, Compra Internacional, dicas"),
    ]
    for i, (col, bg, title_s, desc_s) in enumerate(sems):
        sy = 858 + i * 52
        parts.append(f'<rect x="576" y="{sy}" width="448" height="40" rx="6" fill="{bg}" stroke="{col}" stroke-width="1"/>')
        parts.append(f'<circle cx="598" cy="{sy+20}" r="8" fill="{col}"/>')
        parts.append(f'<text x="616" y="{sy+24}" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#0F172A">{esc(title_s)}</text>')
        parts.append(f'<text x="710" y="{sy+24}" font-family="{FONT_SANS}" font-size="11" fill="#475569">{esc(desc_s)}</text>')

    # Contrast Audit Card (x=1068, y=794, w=492, h=282)
    parts.append(card_panel(1068, 794, 492, 282, "7. Auditoria WCAG: Antes vs. Depois", "CORREÇÃO APLICADA"))
    parts.append(f'<text x="1090" y="864" font-family="{FONT_SANS}" font-size="11.5" font-weight="700" fill="#D32F2F">ANTES (Protótipo Inicial — Baixo Contraste)</text>')
    parts.append('<rect x="1090" y="876" width="212" height="44" rx="6" fill="#FCAF17"/>')
    parts.append('<text x="1196" y="903" font-family="' + FONT_SANS + '" font-size="12" font-weight="700" fill="#FFFFFF" text-anchor="middle">CASA E DECORAÇÃO (1.96:1)</text>')
    parts.append('<rect x="1318" y="876" width="218" height="44" rx="6" fill="#00AFAD"/>')
    parts.append('<text x="1427" y="903" font-family="' + FONT_SANS + '" font-size="12" font-weight="700" fill="#FFFFFF" text-anchor="middle">FAMÍLIA E SAÚDE (2.76:1)</text>')

    parts.append(f'<text x="1090" y="958" font-family="{FONT_SANS}" font-size="11.5" font-weight="700" fill="#1E8E3E">DEPOIS (Design System — WCAG AA Aprovado)</text>')
    parts.append('<rect x="1090" y="970" width="212" height="44" rx="6" fill="#FCAF17"/>')
    parts.append('<text x="1196" y="997" font-family="' + FONT_SANS + '" font-size="12" font-weight="700" fill="#003461" text-anchor="middle">CASA E DECORAÇÃO (6.41:1)</text>')
    parts.append('<rect x="1318" y="970" width="218" height="44" rx="6" fill="#00AFAD"/>')
    parts.append('<text x="1427" y="997" font-family="' + FONT_SANS + '" font-size="12" font-weight="700" fill="#003461" text-anchor="middle">FAMÍLIA E SAÚDE (4.60:1)</text>')
    parts.append(f'<text x="1090" y="1044" font-family="{FONT_SANS}" font-size="11" fill="#475569">Texto #003461 sobre #FCAF17 e #00AFAD garante legibilidade</text>')
    parts.append(f'<text x="1090" y="1060" font-family="{FONT_SANS}" font-size="11" fill="#475569">em dispositivos móveis externos e conformidade WCAG AA.</text>')

    parts.append(board_footer("Prancha 01 — Fundamentos: Marca & Cores"))
    return wrap_svg("\n".join(parts))


# ==============================================================================
# PRANCHA 02: TIPOGRAFIA, ESPAÇAMENTO, ELEVAÇÃO & GRIDS
# ==============================================================================
def build_board_02() -> str:
    parts = [
        board_header(
            "02 / 06",
            "Fundamentos: Tipografia, Espaçamento, Bordas, Elevação & Grids",
            "Sistema de proporções 4pt/8pt e responsividade Mobile → Desktop",
            "MOBILE 4-COL  •  DESKTOP 12-COL (1280px)",
        )
    ]

    # Typography Panel (x=40, y=106, w=840, h=490)
    parts.append(card_panel(40, 106, 840, 490, "1. Sistema Tipográfico & Escala Hierárquica (SEO)", "3 FAMÍLIAS"))
    # Font Families badges
    fams = [
        (64, "Brand Wordmark", "Georgia / Merriweather Serif", "Exclusiva para TrevoDigital", FONT_BRAND),
        (334, "Interface & SEO", "Roboto / Inter Sans-Serif", "Títulos, Cards, Botões, UI", FONT_SANS),
        (604, "Dados Técnicos", "JetBrains / Roboto Mono", "PIX, Bitcoin, CEP, Vouchers", FONT_MONO),
    ]
    for fx, ftitle, fname, fdesc, ffamily in fams:
        parts.append(f'<rect x="{fx}" y="168" width="252" height="74" rx="8" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1"/>')
        parts.append(f'<text x="{fx+14}" y="188" font-family="{FONT_SANS}" font-size="10.5" font-weight="700" fill="#0083CA">{esc(ftitle.upper())}</text>')
        parts.append(f'<text x="{fx+14}" y="210" font-family="{ffamily}" font-size="14" font-weight="700" fill="#003461">{esc(fname)}</text>')
        parts.append(f'<text x="{fx+14}" y="229" font-family="{FONT_SANS}" font-size="11" fill="#64748B">{esc(fdesc)}</text>')

    # Type Scale Rows
    parts.append(f'<text x="64" y="274" font-family="{FONT_SANS}" font-size="11" font-weight="700" fill="#64748B">TOKEN</text>')
    parts.append(f'<text x="180" y="274" font-family="{FONT_SANS}" font-size="11" font-weight="700" fill="#64748B">MOB / DESK</text>')
    parts.append(f'<text x="295" y="274" font-family="{FONT_SANS}" font-size="11" font-weight="700" fill="#64748B">PESO / LH</text>')
    parts.append(f'<text x="410" y="274" font-family="{FONT_SANS}" font-size="11" font-weight="700" fill="#64748B">EXEMPLO RENDERIZADO</text>')
    parts.append('<line x1="64" y1="282" x2="856" y2="282" stroke="#E2E8F0" stroke-width="1"/>')

    type_rows = [
        ("Display", "28 / 36px", "700 / 1.20", "E-commerce Sustentável", 22, "700", "#003461", FONT_SANS),
        ("H1", "22 / 28px", "700 / 1.25", "Kit de Hortifruti Orgânico", 18, "700", "#003461", FONT_SANS),
        ("H2", "18 / 22px", "700 / 1.30", "Principais Buscas na Trevo", 15.5, "700", "#003461", FONT_SANS),
        ("H3", "15 / 17px", "700 / 1.35", "Smart Planter Ivy — 20% OFF", 14, "700", "#2D3136", FONT_SANS),
        ("Body", "14 / 15px", "400 / 1.50", "Certificado pelo IBD com rastreamento blockchain.", 13, "400", "#475569", FONT_SANS),
        ("Small", "12 / 13px", "400 / 1.40", "em 5x R$ 18,00 sem juros • Frete Grátis", 11.5, "400", "#0083CA", FONT_SANS),
        ("Button", "14 / 14px", "700 / 1.00", "EFETUAR PAGAMENTO", 12.5, "700", "#0083CA", FONT_SANS),
        ("Mono", "13 / 13px", "600 / 1.40", "TREVO35  •  bc1q...x8z3c  •  CEP 01001-000", 12, "700", "#0F172A", FONT_MONO),
    ]
    for idx, (tok, sz, wt, sample, fsize, fweight, col, ff) in enumerate(type_rows):
        ry = 310 + idx * 35
        if idx % 2 == 1:
            parts.append(f'<rect x="64" y="{ry-20}" width="792" height="32" rx="4" fill="#F8FAFC"/>')
        parts.append(f'<text x="68" y="{ry}" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="#003461">{esc(tok)}</text>')
        parts.append(f'<text x="180" y="{ry}" font-family="{FONT_SANS}" font-size="11.5" fill="#475569">{esc(sz)}</text>')
        parts.append(f'<text x="295" y="{ry}" font-family="{FONT_SANS}" font-size="11.5" fill="#64748B">{esc(wt)}</text>')
        parts.append(f'<text x="410" y="{ry}" font-family="{ff}" font-size="{fsize}" font-weight="{fweight}" fill="{col}">{esc(sample)}</text>')

    # Right Panel: Spacing, Radius & Elevation (x=904, y=106, w=656, h=490)
    parts.append(card_panel(904, 106, 656, 490, "2. Espaçamento (4pt/8pt), Raios & Elevação", "TOKENS DE LAYOUT"))
    parts.append(f'<text x="928" y="176" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#003461">Escala de Espaçamento (--td-space-*)</text>')
    spacings = [(1, 4), (2, 8), (3, 12), (4, 16), (5, 20), (6, 24), (8, 32), (12, 48), (16, 64)]
    for i, (tk, px) in enumerate(spacings):
        sy = 194 + i * 21
        parts.append(f'<text x="928" y="{sy+11}" font-family="{FONT_MONO}" font-size="10.5" fill="#475569">space-{tk}</text>')
        parts.append(f'<rect x="1002" y="{sy}" width="{px*2.6}" height="13" rx="2" fill="#0083CA"/>')
        parts.append(f'<text x="{1010 + px*2.6}" y="{sy+11}" font-family="{FONT_SANS}" font-size="10.5" font-weight="700" fill="#003461">{px}px</text>')

    # Radii
    parts.append(f'<text x="1250" y="176" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#003461">Raios de Borda (--td-radius-*)</text>')
    radii = [("none 0px", 0), ("xs 4px", 4), ("sm 6px", 6), ("md 8px", 8), ("lg 12px", 12), ("pill", 20)]
    for i, (rname, rval) in enumerate(radii):
        rx_pos = 1250 + (i % 3) * 98
        ry_pos = 194 + (i // 3) * 86
        parts.append(f'<rect x="{rx_pos}" y="{ry_pos}" width="84" height="54" rx="{rval}" fill="#EBF5FC" stroke="#0083CA" stroke-width="1.5"/>')
        parts.append(f'<text x="{rx_pos+42}" y="{ry_pos+31}" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="#003461" text-anchor="middle">{esc(rname)}</text>')

    # Elevation
    parts.append(f'<text x="928" y="420" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#003461">Níveis de Elevação (--td-shadow-*)</text>')
    elevs = [
        ("shadow-xs", "Itens de Lista", "shadow-xs"),
        ("shadow-sm", "Product Cards", "shadow-sm"),
        ("shadow-md", "Top Bar / FAB", "shadow-md"),
        ("shadow-lg", "Modais / Dialogs", "shadow-lg"),
    ]
    for i, (ename, euse, efilt) in enumerate(elevs):
        ex = 928 + i * 154
        parts.append(f'<rect x="{ex}" y="440" width="138" height="122" rx="8" fill="#FFFFFF" stroke="#E2E8F0" filter="url(#{efilt})"/>')
        parts.append(f'<text x="{ex+69}" y="495" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="#003461" text-anchor="middle">{esc(ename)}</text>')
        parts.append(f'<text x="{ex+69}" y="518" font-family="{FONT_SANS}" font-size="10.5" fill="#64748B" text-anchor="middle">{esc(euse)}</text>')

    # Bottom Full Panel: Responsive Grids (x=40, y=616, w=1520, h=460)
    parts.append(card_panel(40, 616, 1520, 460, "3. Arquitetura de Grid Responsivo (Mobile vs. Tablet vs. Desktop Web)", "DIFERENÇA CHAVE: PAGINAÇÃO DESKTOP"))

    # Mobile Grid Frame (x=66, y=682, w=320, h=366)
    parts.append(f'<rect x="66" y="682" width="320" height="366" rx="10" fill="#F8FAFC" stroke="#CBD5E1"/>')
    parts.append(f'<text x="82" y="708" font-family="{FONT_SANS}" font-size="13" font-weight="700" fill="#003461">Mobile (360–767px)</text>')
    parts.append(f'<text x="82" y="726" font-family="{FONT_SANS}" font-size="11" fill="#64748B">4 Cols • Margem 16px • Gutter 12px • Grid 2×N</text>')
    # 4 col overlay
    for c in range(4):
        parts.append(f'<rect x="{86 + c*71}" y="742" width="60" height="226" fill="#F26522" opacity="0.12"/>')
    # 2 product card blocks
    for r in range(2):
        for c in range(2):
            parts.append(f'<rect x="{86 + c*142}" y="{752 + r*92}" width="131" height="82" rx="6" fill="#FFFFFF" stroke="#0083CA" stroke-width="1.2"/>')
            parts.append(f'<text x="{151 + c*142}" y="{797 + r*92}" font-family="{FONT_SANS}" font-size="10.5" font-weight="700" fill="#003461" text-anchor="middle">Card 2-Col</text>')
    parts.append('<rect x="86" y="942" width="273" height="26" rx="4" fill="#EBF5FC" stroke="#0083CA"/>')
    parts.append(f'<text x="222" y="959" font-family="{FONT_SANS}" font-size="10.5" font-weight="700" fill="#003461" text-anchor="middle">VER MAIS PRODUTOS (Load More)</text>')
    parts.append(f'<text x="82" y="1028" font-family="{FONT_SANS}" font-size="10.5" fill="#475569">Foco: Toque rápido e menor carga inicial.</text>')

    # Tablet Grid Frame (x=414, y=682, w=410, h=366)
    parts.append(f'<rect x="414" y="682" width="410" height="366" rx="10" fill="#F8FAFC" stroke="#CBD5E1"/>')
    parts.append(f'<text x="430" y="708" font-family="{FONT_SANS}" font-size="13" font-weight="700" fill="#003461">Tablet (768–1023px)</text>')
    parts.append(f'<text x="430" y="726" font-family="{FONT_SANS}" font-size="11" fill="#64748B">8 Cols • Margem 24px • Gutter 16px • Grid 3×N</text>')
    for c in range(8):
        parts.append(f'<rect x="{434 + c*47}" y="742" width="38" height="226" fill="#00AFAD" opacity="0.14"/>')
    for r in range(2):
        for c in range(3):
            parts.append(f'<rect x="{434 + c*125}" y="{752 + r*92}" width="116" height="82" rx="6" fill="#FFFFFF" stroke="#00AFAD" stroke-width="1.2"/>')
            parts.append(f'<text x="{492 + c*125}" y="{797 + r*92}" font-family="{FONT_SANS}" font-size="10.5" font-weight="700" fill="#003461" text-anchor="middle">Card 3-Col</text>')
    parts.append(f'<text x="430" y="1028" font-family="{FONT_SANS}" font-size="10.5" fill="#475569">Transição fluida com filtros recolhíveis em drawer.</text>')

    # Desktop Grid Frame (x=852, y=682, w=684, h=366)
    parts.append(f'<rect x="852" y="682" width="684" height="366" rx="10" fill="#F8FAFC" stroke="#003461" stroke-width="1.4"/>')
    parts.append(f'<text x="872" y="708" font-family="{FONT_SANS}" font-size="13" font-weight="700" fill="#003461">Desktop Web (≥ 1024px • Max Container 1280px)</text>')
    parts.append(f'<text x="872" y="726" font-family="{FONT_SANS}" font-size="11" fill="#64748B">12 Cols • Margem 32px • Gutter 24px • Grid 4×N + Paginação SEO (?page=N)</text>')
    for c in range(12):
        parts.append(f'<rect x="{874 + c*54}" y="742" width="44" height="218" fill="#0083CA" opacity="0.11"/>')
    for r in range(2):
        for c in range(4):
            parts.append(f'<rect x="{874 + c*162}" y="{752 + r*86}" width="150" height="76" rx="6" fill="#FFFFFF" stroke="#003461" stroke-width="1.2"/>')
            parts.append(f'<text x="{949 + c*162}" y="{794 + r*86}" font-family="{FONT_SANS}" font-size="10.5" font-weight="700" fill="#003461" text-anchor="middle">Card 4-Col</text>')
    # Desktop Pagination Bar
    parts.append('<rect x="1030" y="936" width="328" height="32" rx="6" fill="#FFFFFF" stroke="#CBD5E1"/>')
    pg_items = ["‹ Ant", "1", "2", "3", "...", "12", "Próx ›"]
    px_cursor = 1044
    for ptxt in pg_items:
        pw = 48 if len(ptxt) > 3 else 28
        is_act = ptxt == "1"
        pbg = "#003461" if is_act else "transparent"
        pfg = "#FFFFFF" if is_act else "#003461"
        parts.append(f'<rect x="{px_cursor}" y="941" width="{pw}" height="22" rx="4" fill="{pbg}"/>')
        parts.append(f'<text x="{px_cursor + pw/2}" y="956" font-family="{FONT_SANS}" font-size="10.5" font-weight="700" fill="{pfg}" text-anchor="middle">{esc(ptxt)}</text>')
        px_cursor += pw + 8
    parts.append(f'<text x="872" y="1028" font-family="{FONT_SANS}" font-size="10.5" fill="#003461" font-weight="600">Diferencial SEO: Paginação clássica indexável + URLs canônicas por página e categoria.</text>')

    parts.append(board_footer("Prancha 02 — Tipografia, Espaçamento & Grids"))
    return wrap_svg("\n".join(parts))


# ==============================================================================
# PRANCHA 03: COMPONENTES — ÁTOMOS & MOLÉCULAS
# ==============================================================================
def build_board_03() -> str:
    parts = [
        board_header(
            "03 / 06",
            "Componentes: Átomos & Moléculas Reutilizáveis",
            "Biblioteca padronizada após auditoria de UI/UX e semântica de interação",
            "ATOMIC DESIGN  •  ESTADOS + VARIAÇÕES",
        )
    ]

    # Column 1: Buttons, Inputs & Controls (x=40, y=106, w=488, h=970)
    parts.append(card_panel(40, 106, 488, 970, "1. Átomos: Botões, Inputs & Seleção", "ESTADOS INTERATIVOS"))
    parts.append(f'<text x="64" y="176" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#003461">Botões Primários & Secundários</text>')

    btns = [
        (64, 190, 206, 38, "#0083CA", "#0083CA", "#FFFFFF", "COMPRAR (Primary)"),
        (288, 190, 214, 38, "#005E94", "#005E94", "#FFFFFF", "HOVER / PRESSED"),
        (64, 240, 206, 38, "#FFFFFF", "#0083CA", "#0083CA", "ADICIONAR AO CARRINHO"),
        (288, 240, 214, 38, "#E2E8F0", "#CBD5E1", "#64748B", "DESABILITADO"),
        (64, 290, 206, 38, "#FFFFFF", "#D32F2F", "#D32F2F", "TENTAR NOVAMENTE"),
        (288, 290, 214, 38, "transparent", "transparent", "#003461", "VER MAIS PRODUTOS →"),
    ]
    for bx, by, bw, bh, bbg, bstr, bfg, btxt in btns:
        parts.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="6" fill="{bbg}" stroke="{bstr}" stroke-width="1.5"/>')
        parts.append(f'<text x="{bx + bw/2}" y="{by + 23}" font-family="{FONT_SANS}" font-size="11" font-weight="700" fill="{bfg}" text-anchor="middle">{esc(btxt)}</text>')

    # Social Auth
    parts.append(f'<text x="64" y="360" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#003461">Autenticação Social (Login Dark #003461)</text>')
    parts.append('<rect x="64" y="372" width="438" height="74" rx="8" fill="#003461"/>')
    for idx, (slabel, sglyph) in enumerate([("Conta Google", "G"), ("Conta Apple", "A"), ("Conta Microsoft", "M")]):
        sx = 136 + idx * 148
        parts.append(f'<circle cx="{sx}" cy="398" r="14" fill="#FFFFFF" opacity="0.16"/>')
        parts.append(f'<text x="{sx}" y="403" font-family="{FONT_SANS}" font-size="13" font-weight="700" fill="#FFFFFF" text-anchor="middle">{sglyph}</text>')
        parts.append(f'<text x="{sx}" y="432" font-family="{FONT_SANS}" font-size="10.5" font-weight="600" fill="#FFFFFF" text-anchor="middle">{slabel}</text>')

    # Inputs
    parts.append(f'<text x="64" y="480" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#003461">Campos de Entrada (Inputs & Inline Actions)</text>')
    # Email input
    parts.append('<rect x="64" y="494" width="438" height="40" rx="4" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.2"/>')
    parts.append('<rect x="76" y="506" width="18" height="14" rx="2" fill="none" stroke="#555555" stroke-width="1.5"/>')
    parts.append('<polyline points="76,507 85,514 94,507" fill="none" stroke="#555555" stroke-width="1.5"/>')
    parts.append(f'<text x="104" y="518" font-family="{FONT_SANS}" font-size="12" fill="#757575">Digite seu e-mail (Default)</text>')
    # Password input focused
    parts.append('<rect x="64" y="546" width="438" height="40" rx="4" fill="#FFFFFF" stroke="#0083CA" stroke-width="2"/>')
    parts.append('<rect x="78" y="560" width="14" height="12" rx="2" fill="#555555"/>')
    parts.append('<path d="M81,560 V556 A4,4 0 0,1 89,556 V560" fill="none" stroke="#555555" stroke-width="1.5"/>')
    parts.append(f'<text x="104" y="570" font-family="{FONT_SANS}" font-size="12" fill="#2D3136">••••••••  (Foco Ativo #0083CA)</text>')
    parts.append('<ellipse cx="482" cy="566" rx="9" ry="5.5" fill="none" stroke="#555555" stroke-width="1.5"/>')
    parts.append('<circle cx="482" cy="566" r="2.2" fill="#555555"/>')

    # Voucher / CEP inline
    parts.append('<rect x="64" y="598" width="268" height="38" rx="4" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.2"/>')
    parts.append(f'<text x="76" y="621" font-family="{FONT_MONO}" font-size="12" font-weight="700" fill="#003461">TREVO35</text>')
    parts.append('<rect x="344" y="598" width="158" height="38" rx="4" fill="#FFFFFF" stroke="#0083CA" stroke-width="1.5"/>')
    parts.append(f'<text x="423" y="621" font-family="{FONT_SANS}" font-size="11" font-weight="700" fill="#0083CA" text-anchor="middle">ADICIONAR VOUCHER</text>')

    # Input error state
    parts.append('<rect x="64" y="648" width="438" height="38" rx="4" fill="#FDECEA" stroke="#D32F2F" stroke-width="1.5"/>')
    parts.append(f'<text x="76" y="671" font-family="{FONT_SANS}" font-size="11.5" fill="#5D1010">CEP inválido — informe 8 dígitos (Estado de Erro)</text>')

    # Selection Controls (Audit Fix)
    parts.append(f'<text x="64" y="722" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#003461">Controles de Seleção (Auditoria UX Aplicada)</text>')
    parts.append('<rect x="64" y="736" width="438" height="122" rx="8" fill="#F8FAFC" stroke="#E2E8F0"/>')
    # Radio selected
    parts.append('<circle cx="90" cy="764" r="9" fill="#FFFFFF" stroke="#0083CA" stroke-width="2"/>')
    parts.append('<circle cx="90" cy="764" r="4.5" fill="#0083CA"/>')
    parts.append(f'<text x="110" y="768" font-family="{FONT_SANS}" font-size="11.5" font-weight="700" fill="#003461">Radio Selecionado — Escolha única (Seguro / Endereço / Parcela)</text>')
    # Radio unselected
    parts.append('<circle cx="90" cy="796" r="9" fill="#FFFFFF" stroke="#94A3B8" stroke-width="1.8"/>')
    parts.append(f'<text x="110" y="800" font-family="{FONT_SANS}" font-size="11.5" fill="#475569">Radio Disponível — Substitui checkboxes em seleção exclusiva</text>')
    # Checkbox checked
    parts.append('<rect x="81" y="820" width="18" height="18" rx="3" fill="#0083CA"/>')
    parts.append('<polyline points="85,829 89,833 95,825" fill="none" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round"/>')
    parts.append(f'<text x="110" y="833" font-family="{FONT_SANS}" font-size="11.5" fill="#475569">Checkbox — Seleção múltipla (Filtros Desktop / Aceite)</text>')

    # Badges & Payment Icons
    parts.append(f'<text x="64" y="890" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#003461">Selos, Tags & Bandeiras de Pagamento</text>')
    # Nivel Ouro badge
    parts.append('<rect x="64" y="906" width="124" height="30" rx="6" fill="#FCAF17" stroke="#B45309" stroke-width="1.2"/>')
    parts.append(f'<text x="126" y="925" font-family="{FONT_SANS}" font-size="11" font-weight="800" fill="#003461" text-anchor="middle">★ NÍVEL OURO</text>')
    parts.append('<rect x="200" y="906" width="108" height="30" rx="6" fill="#EBF5FC"/>')
    parts.append(f'<text x="254" y="925" font-family="{FONT_SANS}" font-size="11" font-weight="700" fill="#0083CA" text-anchor="middle">Frete Grátis</text>')
    parts.append('<rect x="320" y="906" width="156" height="30" rx="6" fill="#E6F4EA"/>')
    parts.append(f'<text x="398" y="925" font-family="{FONT_SANS}" font-size="11" font-weight="700" fill="#1E8E3E" text-anchor="middle">Compra Internacional</text>')

    pay_badges = [("PIX", "#00AFAD", "#003461"), ("BTC", "#FCAF17", "#003461"), ("VISA", "#1A1F71", "#FFFFFF"), ("MASTER", "#EB001B", "#FFFFFF"), ("ELO", "#111827", "#FFFFFF"), ("AMEX", "#006FCF", "#FFFFFF")]
    for i, (plbl, pbg, pfg) in enumerate(pay_badges):
        px = 64 + i * 74
        parts.append(f'<rect x="{px}" y="952" width="66" height="32" rx="5" fill="{pbg}"/>')
        parts.append(f'<text x="{px+33}" y="972" font-family="{FONT_SANS}" font-size="11" font-weight="800" fill="{pfg}" text-anchor="middle">{plbl}</text>')
    parts.append(f'<text x="64" y="1012" font-family="{FONT_SANS}" font-size="11" fill="#64748B">Suporte nativo a Boleto, Transferência Bancária, Hipercard e Novo Cartão.</text>')
    parts.append(f'<text x="64" y="1032" font-family="{FONT_SANS}" font-size="11" fill="#64748B">Valoração Padrão:  </text>')
    parts.append(f'<text x="164" y="1032" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#003461">4,8</text>')
    parts.append(star_row(188, 1021, 5, 13))
    parts.append(f'<text x="270" y="1032" font-family="{FONT_SANS}" font-size="11" fill="#475569">(95 votos)</text>')

    # Column 2: Search, Category Tiles, Stepper & Chatbot (x=550, y=106, w=500, h=970)
    parts.append(card_panel(550, 106, 500, 970, "2. Moléculas: Busca, Categorias, Stepper & Chat", "REUSO GLOBAL"))

    # Search Bar
    parts.append(f'<text x="574" y="176" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#003461">Barra de Busca Global</text>')
    parts.append('<rect x="574" y="188" width="452" height="44" rx="8" fill="#003461"/>')
    parts.append('<rect x="584" y="195" width="432" height="30" rx="4" fill="#FFFFFF"/>')
    parts.append('<circle cx="600" cy="210" r="5.5" fill="none" stroke="#555555" stroke-width="1.6"/>')
    parts.append('<line x1="604" y1="214" x2="609" y2="219" stroke="#555555" stroke-width="1.6" stroke-linecap="round"/>')
    parts.append(f'<text x="618" y="214" font-family="{FONT_SANS}" font-size="11" fill="#757575">Busque seu Produto, Categoria ou Vendedor na Trevo Digital</text>')

    # Category Tiles
    parts.append(f'<text x="574" y="262" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#003461">Chips de Categoria Temática (Com Contraste Corrigido)</text>')
    cats = [
        (574, "#003461", "#FFFFFF", "RECOMENDADOS"),
        (689, "#F26522", "#FFFFFF", "MODA E ACESSÓRIOS"),
        (804, "#FCAF17", "#003461", "CASA E DECORAÇÃO"),
        (919, "#00AFAD", "#003461", "FAMÍLIA E SAÚDE"),
    ]
    for cx, cbg, cfg, ctxt in cats:
        parts.append(f'<rect x="{cx}" y="274" width="107" height="48" rx="6" fill="{cbg}" filter="url(#shadow-xs)"/>')
        words = ctxt.split(" E ")
        if len(words) == 2:
            parts.append(f'<text x="{cx+53.5}" y="295" font-family="{FONT_SANS}" font-size="9.5" font-weight="700" fill="{cfg}" text-anchor="middle">{words[0]} E</text>')
            parts.append(f'<text x="{cx+53.5}" y="309" font-family="{FONT_SANS}" font-size="9.5" font-weight="700" fill="{cfg}" text-anchor="middle">{words[1]}</text>')
        else:
            parts.append(f'<text x="{cx+53.5}" y="302" font-family="{FONT_SANS}" font-size="9.5" font-weight="700" fill="{cfg}" text-anchor="middle">{ctxt}</text>')

    # Stepper 6 Etapas
    parts.append(f'<text x="574" y="358" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#003461">Stepper de Checkout (6 Etapas com Labels Claros)</text>')
    parts.append('<rect x="574" y="370" width="452" height="96" rx="8" fill="#E6E7E8"/>')
    parts.append('<line x1="612" y1="406" x2="988" y2="406" stroke="#CBD5E1" stroke-width="2.5"/>')
    parts.append('<line x1="612" y1="406" x2="688" y2="406" stroke="#0083CA" stroke-width="2.5"/>')
    step_labels = ["Voucher", "Seguro", "Endereço", "Data", "Pagto", "Resumo"]
    for s_idx, s_lbl in enumerate(step_labels):
        sx = 612 + s_idx * 75
        if s_idx == 0:
            # Done
            parts.append(f'<circle cx="{sx}" cy="406" r="15" fill="#0083CA" filter="url(#shadow-xs)"/>')
            parts.append(f'<polyline points="{sx-5},406 {sx-1},410 {sx+6},402" fill="none" stroke="#FFFFFF" stroke-width="2.2" stroke-linecap="round"/>')
        elif s_idx == 1:
            # Active
            parts.append(f'<circle cx="{sx}" cy="406" r="15" fill="#003461" filter="url(#shadow-xs)"/>')
            parts.append(f'<text x="{sx}" y="410" font-family="{FONT_SANS}" font-size="11" font-weight="700" fill="#FFFFFF" text-anchor="middle">2</text>')
        else:
            # Pending
            parts.append(f'<circle cx="{sx}" cy="406" r="15" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.5" filter="url(#shadow-xs)"/>')
            parts.append(f'<text x="{sx}" y="410" font-family="{FONT_SANS}" font-size="11" font-weight="600" fill="#64748B" text-anchor="middle">{s_idx+1}</text>')
        parts.append(f'<text x="{sx}" y="440" font-family="{FONT_SANS}" font-size="10" font-weight="{"700" if s_idx<=1 else "500"}" fill="{"#003461" if s_idx<=1 else "#64748B"}" text-anchor="middle">{s_lbl}</text>')

    # Chatbot Module
    parts.append(f'<text x="574" y="498" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#003461">Molécula Conversacional (TrevoBot)</text>')
    parts.append('<rect x="574" y="510" width="452" height="254" rx="8" fill="#FFFFFF" stroke="#CBD5E1" filter="url(#shadow-xs)"/>')
    # Bot msg 1
    parts.append('<rect x="594" y="528" width="290" height="44" rx="6" fill="#003461"/>')
    parts.append(f'<text x="608" y="547" font-family="{FONT_SANS}" font-size="11" fill="#FFFFFF">Olá! Precisa de ajuda com o pagamento</text>')
    parts.append(f'<text x="608" y="562" font-family="{FONT_SANS}" font-size="11" fill="#FFFFFF">ou dúvidas sobre o produto?</text>')
    # User msg
    parts.append('<rect x="716" y="584" width="290" height="36" rx="6" fill="#D1D5DB"/>')
    parts.append(f'<text x="730" y="606" font-family="{FONT_SANS}" font-size="11" font-weight="600" fill="#003461">Tem desconto para pagamento no cartão?</text>')
    # Bot msg 2
    parts.append('<rect x="594" y="632" width="290" height="44" rx="6" fill="#003461"/>')
    parts.append(f'<text x="608" y="651" font-family="{FONT_SANS}" font-size="11" fill="#FFFFFF">Sim! Use o voucher “TREVO35” para 35%</text>')
    parts.append(f'<text x="608" y="666" font-family="{FONT_SANS}" font-size="11" fill="#FFFFFF">de desconto. Adicione no campo acima.</text>')
    # Quick Copy Action
    parts.append('<rect x="594" y="692" width="214" height="34" rx="5" fill="#FFFFFF" stroke="#0083CA" stroke-width="1.5"/>')
    parts.append(f'<text x="701" y="713" font-family="{FONT_SANS}" font-size="11" font-weight="700" fill="#0083CA" text-anchor="middle">COPIAR NÚMERO DE VOUCHER</text>')
    parts.append(trevo_bot_icon(936, 676, 0.85))

    # Voucher Summary Mini Card
    parts.append(f'<text x="574" y="798" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#003461">Card Resumo de Item no Checkout</text>')
    parts.append('<rect x="574" y="810" width="452" height="100" rx="8" fill="#FFFFFF" stroke="#CBD5E1" filter="url(#shadow-xs)"/>')
    parts.append('<rect x="590" y="826" width="66" height="66" rx="6" fill="#E6F4EA" stroke="#8CD600"/>')
    parts.append('<circle cx="614" cy="852" r="10" fill="#F26522"/>')
    parts.append('<circle cx="632" cy="848" r="9" fill="#FCAF17"/>')
    parts.append('<rect x="610" y="852" width="26" height="28" rx="3" fill="#5BBF21"/>')
    parts.append(f'<text x="672" y="844" font-family="{FONT_SANS}" font-size="12.5" font-weight="700" fill="#2D3136">Kit de Hortifruti Orgânico (Valor + Frete)</text>')
    parts.append(f'<text x="672" y="864" font-family="{FONT_SANS}" font-size="11.5" fill="#555555">Escolha de Seguro: Seguro Completo</text>')
    parts.append(f'<text x="672" y="884" font-family="{FONT_SANS}" font-size="12.5" font-weight="700" fill="#003461">Valor Total: R$ 269,39</text>')

    parts.append(f'<text x="574" y="944" font-family="{FONT_SANS}" font-size="11.5" font-weight="700" fill="#1E8E3E">Padrão de Moeda Unificado (Auditoria):</text>')
    parts.append(f'<text x="574" y="964" font-family="{FONT_SANS}" font-size="11" fill="#475569">Corrigido "RS 394,70" → "R$ 394,70" e "Número Mascado" → "Número Mascarado".</text>')
    parts.append(f'<text x="574" y="984" font-family="{FONT_SANS}" font-size="11" fill="#475569">Uso de tabular-nums para alinhamento vertical em resumos financeiros.</text>')

    # Column 3: Product Card Anatomy (x=1072, y=106, w=488, h=970)
    parts.append(card_panel(1072, 106, 488, 970, "3. Molécula Core: Product Card", "WIREFRAME → ALTA FIDELIDADE"))
    parts.append(f'<text x="1096" y="176" font-family="{FONT_SANS}" font-size="11.5" fill="#475569">Atende os 5 itens obrigatórios do README + melhorias de conversão.</text>')

    # High-fidelity Product Card 1
    cx, cy = 1130, 198
    parts.append(f'<rect x="{cx}" y="{cy}" width="254" height="430" rx="8" fill="#FFFFFF" stroke="#CBD5E1" filter="url(#shadow-md)"/>')
    # Image area
    parts.append(f'<rect x="{cx+10}" y="{cy+10}" width="234" height="176" rx="6" fill="#E6F4EA"/>')
    # Vector planter illustration
    parts.append(f'<ellipse cx="{cx+127}" cy="{cy+156}" rx="48" ry="10" fill="#CBD5E1"/>')
    parts.append(f'<rect x="{cx+92}" y="{cy+98}" width="70" height="56" rx="14" fill="#FFFFFF" stroke="#94A3B8"/>')
    parts.append(f'<rect x="{cx+92}" y="{cy+118}" width="70" height="5" fill="#4EB814"/>')
    parts.append(f'<circle cx="{cx+112}" cy="{cy+82}" r="18" fill="#5BBF21"/>')
    parts.append(f'<circle cx="{cx+138}" cy="{cy+78}" r="20" fill="#399E1A"/>')
    parts.append(f'<circle cx="{cx+126}" cy="{cy+64}" r="16" fill="#8CD600"/>')
    # Discount Pill & More Options button
    parts.append(f'<rect x="{cx+18}" y="{cy+18}" width="66" height="22" rx="11" fill="#F26522"/>')
    parts.append(f'<text x="{cx+51}" y="{cy+33}" font-family="{FONT_SANS}" font-size="10" font-weight="700" fill="#FFFFFF" text-anchor="middle">20% OFF</text>')
    parts.append(f'<circle cx="{cx+224}" cy="{cy+29}" r="13" fill="#FFFFFF" opacity="0.92"/>')
    parts.append(f'<text x="{cx+224}" y="{cy+33}" font-family="{FONT_SANS}" font-size="13" font-weight="700" fill="#003461" text-anchor="middle">•••</text>')

    # Card Body
    parts.append(f'<text x="{cx+12}" y="{cy+212}" font-family="{FONT_SANS}" font-size="14.5" font-weight="700" fill="#2D3136">Smart Planter Ivy</text>')
    parts.append(f'<text x="{cx+12}" y="{cy+232}" font-family="{FONT_SANS}" font-size="11" fill="#555555">Jardim automático com sensores</text>')
    parts.append(f'<text x="{cx+12}" y="{cy+247}" font-family="{FONT_SANS}" font-size="11" fill="#555555">inteligentes e app integrado.</text>')
    parts.append(f'<text x="{cx+12}" y="{cy+274}" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#003461">4,8</text>')
    parts.append(star_row(cx + 36, cy + 263, 5, 12))
    parts.append(f'<text x="{cx+114}" y="{cy+274}" font-family="{FONT_SANS}" font-size="11" fill="#64748B">(95 votos)</text>')
    parts.append(f'<text x="{cx+12}" y="{cy+304}" font-family="{FONT_SANS}" font-size="11.5" fill="#757575" text-decoration="line-through">R$ 299,90</text>')
    parts.append(f'<text x="{cx+76}" y="{cy+306}" font-family="{FONT_SANS}" font-size="18" font-weight="700" fill="#111827">R$ 239,00</text>')
    parts.append(f'<text x="{cx+12}" y="{cy+326}" font-family="{FONT_SANS}" font-size="11" font-weight="600" fill="#0083CA">em 10x R$ 23,90 sem juros</text>')
    parts.append(f'<text x="{cx+12}" y="{cy+344}" font-family="{FONT_SANS}" font-size="10.5" font-weight="700" fill="#1E8E3E">Frete Grátis Norte e Sudeste</text>')
    parts.append(f'<rect x="{cx+12}" y="{cy+362}" width="230" height="34" rx="5" fill="#0083CA"/>')
    parts.append(f'<text x="{cx+127}" y="{cy+383}" font-family="{FONT_SANS}" font-size="11" font-weight="700" fill="#FFFFFF" text-anchor="middle">VER PRODUTO</text>')

    # Callout pins on right of card
    callouts = [
        (cy + 29, "Botão Mais Opções (•••)"),
        (cy + 100, "1. Imagem 1:1 (alt SEO)"),
        (cy + 208, "2. Título H3 + Descrição"),
        (cy + 270, "3. Valoração + Votos"),
        (cy + 303, "4. Preço + Parcelas"),
        (cy + 379, "5. CTA / Ação Rápida"),
    ]
    for cy_pin, clabel in callouts:
        parts.append(f'<line x1="{cx+254}" y1="{cy_pin}" x2="{cx+278}" y2="{cy_pin}" stroke="#0083CA" stroke-width="1.2" stroke-dasharray="2 2"/>')
        parts.append(f'<circle cx="{cx+278}" cy="{cy_pin}" r="3" fill="#0083CA"/>')
        parts.append(f'<text x="{cx+286}" y="{cy_pin+4}" font-family="{FONT_SANS}" font-size="10.5" font-weight="600" fill="#003461">{esc(clabel)}</text>')

    # Compact Mobile Horizontal Wireframe vs Final Comparison
    parts.append(f'<text x="1096" y="672" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#003461">Evolução do Card (Wireframe → Produção)</text>')
    parts.append('<rect x="1096" y="688" width="440" height="172" rx="8" fill="#F8FAFC" stroke="#CBD5E1"/>')
    parts.append(f'<text x="1114" y="714" font-family="{FONT_SANS}" font-size="11" font-weight="700" fill="#64748B">ANTES (mobile.png): Lista 1-col horizontal</text>')
    parts.append('<rect x="1114" y="726" width="404" height="54" rx="4" fill="#FFFFFF" stroke="#CBD5E1"/>')
    parts.append('<rect x="1122" y="734" width="38" height="38" rx="3" fill="#E2E8F0"/>')
    parts.append('<rect x="1170" y="736" width="110" height="10" rx="2" fill="#475569"/>')
    parts.append(star_row(1170, 756, 4, 10, "#6366F1"))
    parts.append(f'<text x="1496" y="766" font-family="{FONT_SANS}" font-size="11" font-weight="700" fill="#1E293B" text-anchor="end">R$ 12</text>')
    parts.append(f'<text x="1496" y="744" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#475569" text-anchor="end">•••</text>')
    parts.append(f'<text x="1114" y="806" font-family="{FONT_SANS}" font-size="11" font-weight="700" fill="#003461">DEPOIS: Grid 2-col (Mobile) / 4-col (Desktop)</text>')
    parts.append(f'<text x="1114" y="826" font-family="{FONT_SANS}" font-size="11" fill="#475569">• Dobra a densidade visual na dobra inicial (+100% produtos visíveis).</text>')
    parts.append(f'<text x="1114" y="844" font-family="{FONT_SANS}" font-size="11" fill="#475569">• Suporta desconto, parcelamento e frete sem poluição visual.</text>')

    parts.append(f'<rect x="1096" y="882" width="440" height="166" rx="8" fill="#EBF5FC" stroke="#0083CA"/>')
    parts.append(f'<text x="1116" y="910" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#003461">Reuso Cross-Platform (Tokenizado)</text>')
    parts.append(f'<text x="1116" y="934" font-family="{FONT_SANS}" font-size="11" fill="#334155">O mesmo componente ProductCard consome tokens CSS/JSON</text>')
    parts.append(f'<text x="1116" y="952" font-family="{FONT_SANS}" font-size="11" fill="#334155">para adaptar moeda (R$, US$, €), idioma (15+ países) e</text>')
    parts.append(f'<text x="1116" y="970" font-family="{FONT_SANS}" font-size="11" fill="#334155">schema.org/Product automaticamente para SEO orgânico.</text>')
    parts.append(f'<text x="1116" y="1012" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="#0083CA">&lt;ProductCard currency="BRL" theme="default" /&gt;</text>')

    parts.append(board_footer("Prancha 03 — Componentes: Átomos & Moléculas"))
    return wrap_svg("\n".join(parts))


# ==============================================================================
# PRANCHA 04: ORGANISMOS, TEMAS & MODAIS (INCL. MODAL DE AVALIAÇÃO DESKTOP)
# ==============================================================================
def build_board_04() -> str:
    parts = [
        board_header(
            "04 / 06",
            "Organismos, Tematização Dinâmica & Modais (Diferenciais 1 e 2)",
            "Headers Mobile/Desktop, Buy Box de Produto, Modais de Checkout & Avaliação Desktop",
            "DIFERENCIAL 1 (PRODUTO)  •  DIFERENCIAL 2 (MODAL DESKTOP)",
        )
    ]

    # Top Section: Headers & Desktop Mega-Header (x=40, y=106, w=1520, h=302)
    parts.append(card_panel(40, 106, 1520, 302, "1. Organismo: Top App Bar (Mobile Padrão, Tema Moda #F26522 & Mega-Header Desktop)", "MULTI-TEMA"))

    # Mobile Header Default (#003461)
    parts.append(f'<text x="64" y="176" font-family="{FONT_SANS}" font-size="11" font-weight="700" fill="#003461">Mobile Padrão (#003461)</text>')
    parts.append('<rect x="64" y="186" width="356" height="88" rx="6" fill="#003461" filter="url(#shadow-xs)"/>')
    parts.append('<line x1="80" y1="204" x2="100" y2="204" stroke="#FFFFFF" stroke-width="2.2"/>')
    parts.append('<line x1="80" y1="211" x2="100" y2="211" stroke="#FFFFFF" stroke-width="2.2"/>')
    parts.append('<line x1="80" y1="218" x2="100" y2="218" stroke="#FFFFFF" stroke-width="2.2"/>')
    parts.append(clover_symbol(156, 195, 0.28))
    parts.append(f'<text x="190" y="217" font-family="{FONT_BRAND}" font-size="16" fill="#FFFFFF">TrevoDigital</text>')
    parts.append('<circle cx="374" cy="211" r="8" fill="#FFFFFF" opacity="0.22"/>')
    parts.append('<circle cx="398" cy="211" r="9" fill="#00AFAD"/>')
    parts.append('<rect x="78" y="236" width="298" height="26" rx="4" fill="#FFFFFF"/>')
    parts.append(f'<text x="90" y="253" font-family="{FONT_SANS}" font-size="10" fill="#757575">Busque seu Produto, Categoria ou Vendedor</text>')
    parts.append('<rect x="386" y="238" width="22" height="18" rx="3" fill="none" stroke="#FFFFFF" stroke-width="1.5"/>')

    # Mobile Header Moda (#F26522)
    parts.append(f'<text x="64" y="300" font-family="{FONT_SANS}" font-size="11" font-weight="700" fill="#F26522">Mobile Tema Moda e Acessórios (#F26522)</text>')
    parts.append('<rect x="64" y="310" width="356" height="76" rx="6" fill="#F26522" filter="url(#shadow-xs)"/>')
    parts.append('<line x1="80" y1="326" x2="100" y2="326" stroke="#FFFFFF" stroke-width="2.2"/>')
    parts.append('<line x1="80" y1="333" x2="100" y2="333" stroke="#FFFFFF" stroke-width="2.2"/>')
    parts.append('<line x1="80" y1="340" x2="100" y2="340" stroke="#FFFFFF" stroke-width="2.2"/>')
    parts.append(clover_symbol(156, 317, 0.28))
    parts.append(f'<text x="190" y="339" font-family="{FONT_BRAND}" font-size="16" fill="#FFFFFF">TrevoDigital</text>')
    parts.append('<rect x="78" y="354" width="298" height="22" rx="4" fill="#FFFFFF"/>')
    parts.append(f'<text x="90" y="369" font-family="{FONT_SANS}" font-size="9.5" fill="#757575">Moda Sustentável — Busque peças ou marcas...</text>')

    # Desktop Mega-Header (x=448, y=186, w=1086, h=148)
    parts.append(f'<text x="448" y="176" font-family="{FONT_SANS}" font-size="11" font-weight="700" fill="#003461">Desktop Web Mega-Header (1280px Container + Sub-barra SEO & CEP)</text>')
    parts.append('<rect x="448" y="186" width="1086" height="106" rx="8" fill="#003461" filter="url(#shadow-sm)"/>')
    parts.append(clover_symbol(468, 200, 0.40))
    parts.append(f'<text x="516" y="227" font-family="{FONT_BRAND}" font-size="21" fill="#FFFFFF">TrevoDigital</text>')
    # Search box
    parts.append('<rect x="668" y="201" width="520" height="36" rx="6" fill="#FFFFFF"/>')
    parts.append(f'<text x="686" y="223" font-family="{FONT_SANS}" font-size="12" fill="#757575">Busque produtos sustentáveis, categorias ou vendedores certificados...</text>')
    parts.append('<rect x="1136" y="204" width="48" height="30" rx="4" fill="#0083CA"/>')
    parts.append(f'<text x="1160" y="223" font-family="{FONT_SANS}" font-size="11" font-weight="700" fill="#FFFFFF" text-anchor="middle">IR</text>')
    # Right icons
    parts.append(f'<text x="1220" y="223" font-family="{FONT_SANS}" font-size="11.5" font-weight="600" fill="#FFFFFF">Olá, Jairo</text>')
    parts.append('<circle cx="1320" cy="219" r="14" fill="#0A457A"/>')
    parts.append('<rect x="1364" y="204" width="144" height="30" rx="15" fill="#0083CA"/>')
    parts.append(f'<text x="1436" y="223" font-family="{FONT_SANS}" font-size="11" font-weight="700" fill="#FFFFFF" text-anchor="middle">CARRINHO (1)</text>')
    # Sub-bar
    parts.append('<rect x="448" y="252" width="1086" height="40" rx="0" fill="#002647"/>')
    parts.append('<path d="M475,263 C471.5,263 469,265.5 469,269 C469,273.5 475,279 475,279 C475,279 481,273.5 481,269 C481,265.5 478.5,263 475,263 Z" fill="#00AFAD"/>')
    parts.append('<circle cx="475" cy="269" r="2.2" fill="#002647"/>')
    parts.append(f'<text x="488" y="276" font-family="{FONT_SANS}" font-size="11" fill="#CBD5E1">Rua João Paulo Marconi 698, Centro — SP</text>')
    nav_links = ["Recomendados", "Moda e Acessórios", "Casa e Decoração", "Família e Saúde", "Vendedores Ouro", "Avaliações"]
    nx = 810
    for nlink in nav_links:
        parts.append(f'<text x="{nx}" y="276" font-family="{FONT_SANS}" font-size="11.5" font-weight="600" fill="#FFFFFF">{esc(nlink)}</text>')
        nx += len(nlink) * 6.4 + 26

    # Desktop Pagination sample right under Mega Header
    parts.append(f'<text x="448" y="324" font-family="{FONT_SANS}" font-size="11" font-weight="700" fill="#003461">Organismo de Paginação Web Desktop (Substitui botão "VER MAIS" do Mobile):</text>')
    parts.append('<rect x="448" y="336" width="520" height="44" rx="6" fill="#F8FAFC" stroke="#CBD5E1"/>')
    dpg = ["‹ Anterior", "1", "2", "3", "4", "...", "12", "Próxima ›"]
    px_c = 468
    for ptxt in dpg:
        pw = 68 if len(ptxt) > 3 else 32
        is_a = ptxt == "2"
        parts.append(f'<rect x="{px_c}" y="344" width="{pw}" height="28" rx="5" fill="{"#003461" if is_a else "#FFFFFF"}" stroke="{"#003461" if is_a else "#CBD5E1"}"/>')
        parts.append(f'<text x="{px_c + pw/2}" y="362" font-family="{FONT_SANS}" font-size="11" font-weight="700" fill="{"#FFFFFF" if is_a else "#003461"}" text-anchor="middle">{esc(ptxt)}</text>')
        px_c += pw + 8

    # Bottom Left: Product Detail Buy Box (x=40, y=428, w=480, h=648)
    parts.append(card_panel(40, 428, 480, 648, "2. Diferencial 1: Buy Box (Produto)", "TELA DE PRODUTO"))
    parts.append(f'<text x="64" y="502" font-family="{FONT_SANS}" font-size="13" font-weight="700" fill="#003461">PalmierVert</text>')
    parts.append('<rect x="372" y="484" width="124" height="24" rx="5" fill="#FCAF17" stroke="#B45309"/>')
    parts.append(f'<text x="434" y="500" font-family="{FONT_SANS}" font-size="10.5" font-weight="800" fill="#003461" text-anchor="middle">★ NÍVEL OURO</text>')
    parts.append(f'<text x="64" y="522" font-family="{FONT_SANS}" font-size="11.5" font-weight="700" fill="#003461">4,8</text>')
    parts.append(star_row(88, 511, 5, 11))
    parts.append(f'<text x="164" y="522" font-family="{FONT_SANS}" font-size="11" fill="#64748B">(95 votos)</text>')
    parts.append(f'<text x="64" y="550" font-family="{FONT_SANS}" font-size="18" font-weight="700" fill="#2D3136">Kit de Hortifruti Orgânico</text>')
    parts.append(f'<text x="64" y="570" font-family="{FONT_SANS}" font-size="11.5" font-weight="600" fill="#0083CA">Compra Internacional</text>')

    # Mini Gallery Preview
    parts.append('<rect x="64" y="584" width="432" height="122" rx="8" fill="#E6F4EA" stroke="#CBD5E1"/>')
    parts.append('<circle cx="150" cy="645" r="26" fill="#F26522" opacity="0.9"/>')
    parts.append('<circle cx="195" cy="635" r="22" fill="#FCAF17" opacity="0.9"/>')
    parts.append('<rect x="155" y="622" width="46" height="58" rx="6" fill="#5BBF21"/>')
    parts.append(f'<text x="242" y="640" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#003461">Galeria 1:1 + Dots</text>')
    parts.append(f'<text x="242" y="658" font-family="{FONT_SANS}" font-size="11" fill="#475569">Certificado IBD • Rastreio Blockchain</text>')
    parts.append('<circle cx="268" cy="692" r="4.5" fill="#003461"/><circle cx="282" cy="692" r="4.5" fill="#CBD5E1"/><circle cx="296" cy="692" r="4.5" fill="#CBD5E1"/>')

    # Price + Parcela
    parts.append(f'<text x="64" y="738" font-family="{FONT_SANS}" font-size="24" font-weight="700" fill="#2D3136">R$ 90,00</text>')
    parts.append(f'<text x="64" y="758" font-family="{FONT_SANS}" font-size="11.5" font-weight="600" fill="#0083CA">em 5x R$ 18,00 sem juros</text>')
    parts.append('<rect x="336" y="718" width="160" height="32" rx="5" fill="#0083CA"/>')
    parts.append(f'<text x="416" y="738" font-family="{FONT_SANS}" font-size="10.5" font-weight="700" fill="#FFFFFF" text-anchor="middle">CALCULAR PARCELA</text>')

    # Frete Box
    parts.append('<rect x="64" y="774" width="432" height="72" rx="6" fill="#F8FAFC" stroke="#CBD5E1"/>')
    parts.append(f'<text x="78" y="794" font-family="{FONT_SANS}" font-size="11.5" font-weight="700" fill="#003461">Frete</text>')
    parts.append('<rect x="78" y="804" width="268" height="30" rx="4" fill="#FFFFFF" stroke="#CBD5E1"/>')
    parts.append(f'<text x="88" y="823" font-family="{FONT_SANS}" font-size="10.5" fill="#757575">Informe seu CEP para Cálculo de Frete</text>')
    parts.append('<rect x="356" y="804" width="126" height="30" rx="4" fill="#FFFFFF" stroke="#0083CA" stroke-width="1.5"/>')
    parts.append(f'<text x="419" y="823" font-family="{FONT_SANS}" font-size="10" font-weight="700" fill="#0083CA" text-anchor="middle">CALCULAR FRETE</text>')

    # Action CTAs
    parts.append('<rect x="64" y="864" width="432" height="40" rx="6" fill="#0083CA"/>')
    parts.append(f'<text x="280" y="889" font-family="{FONT_SANS}" font-size="13" font-weight="700" fill="#FFFFFF" text-anchor="middle">COMPRAR</text>')
    parts.append('<rect x="64" y="914" width="432" height="40" rx="6" fill="#FFFFFF" stroke="#0083CA" stroke-width="1.8"/>')
    parts.append(f'<text x="280" y="939" font-family="{FONT_SANS}" font-size="12.5" font-weight="700" fill="#0083CA" text-anchor="middle">ADICIONAR AO CARRINHO</text>')

    parts.append(f'<text x="64" y="982" font-family="{FONT_SANS}" font-size="11.5" font-weight="700" fill="#003461">Características Técnicas & Prova Social</text>')
    parts.append(f'<text x="64" y="1002" font-family="{FONT_SANS}" font-size="11" fill="#475569">• 5 frutas + 5 legumes orgânicos (5kg) em embalagem PLA biodegradável.</text>')
    parts.append(f'<text x="64" y="1020" font-family="{FONT_SANS}" font-size="11" fill="#475569">• Blockchain Ethereum (API Provenance): CO₂, distância e certificação.</text>')
    parts.append(f'<text x="64" y="1038" font-family="{FONT_SANS}" font-size="11" fill="#475569">• Desktop: layout 2 colunas (Galeria/Specs à esquerda + Buy Box sticky).</text>')

    # Bottom Center: Modals (Success & Error) (x=544, y=428, w=486, h=648)
    parts.append(card_panel(544, 428, 486, 648, "3. Modais de Feedback de Checkout", "SUCESSO & ERRO"))

    # Modal 1: Success
    parts.append(f'<text x="568" y="500" font-family="{FONT_SANS}" font-size="11.5" font-weight="700" fill="#0083CA">Modal de Confirmação de Compra</text>')
    parts.append('<rect x="568" y="512" width="438" height="206" rx="8" fill="#FFFFFF" stroke="#0083CA" stroke-width="2" filter="url(#shadow-md)"/>')
    parts.append(f'<text x="787" y="544" font-family="{FONT_SANS}" font-size="16" font-weight="700" fill="#0083CA" text-anchor="middle">Compra Concluída com Sucesso!</text>')
    parts.append('<rect x="588" y="564" width="60" height="60" rx="6" fill="#E6F4EA" stroke="#8CD600"/>')
    parts.append('<circle cx="610" cy="586" r="10" fill="#F26522"/><rect x="606" y="588" width="24" height="24" rx="3" fill="#5BBF21"/>')
    parts.append(f'<text x="664" y="582" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#2D3136">Kit de Hortifruti Orgânico (Valor + Frete)</text>')
    parts.append(f'<text x="664" y="604" font-family="{FONT_SANS}" font-size="11.5" fill="#555555">Escolha de Seguro: Seguro Completo</text>')
    parts.append(f'<text x="664" y="624" font-family="{FONT_SANS}" font-size="12.5" font-weight="700" fill="#003461">Valor Total: R$ 269,39</text>')
    parts.append('<rect x="588" y="654" width="190" height="36" rx="5" fill="#0083CA"/>')
    parts.append(f'<text x="683" y="676" font-family="{FONT_SANS}" font-size="11" font-weight="700" fill="#FFFFFF" text-anchor="middle">ACOMPANHAR PEDIDO</text>')
    parts.append('<rect x="794" y="654" width="190" height="36" rx="5" fill="#FFFFFF" stroke="#0083CA" stroke-width="1.5"/>')
    parts.append(f'<text x="889" y="676" font-family="{FONT_SANS}" font-size="11" font-weight="700" fill="#0083CA" text-anchor="middle">AVALIAR PRODUTO</text>')

    # Modal 2: Error Bitcoin
    parts.append(f'<text x="568" y="754" font-family="{FONT_SANS}" font-size="11.5" font-weight="700" fill="#D32F2F">Modal de Erro Crítico (Fluxo Alternativo Bitcoin)</text>')
    parts.append('<rect x="568" y="766" width="438" height="284" rx="8" fill="#FFFFFF" stroke="#D32F2F" stroke-width="2" filter="url(#shadow-md)"/>')
    parts.append('<circle cx="598" cy="798" r="10" fill="none" stroke="#5D1010" stroke-width="1.5"/>')
    parts.append(f'<text x="598" y="802" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#5D1010" text-anchor="middle">!</text>')
    parts.append(f'<text x="618" y="803" font-family="{FONT_SANS}" font-size="14" font-weight="700" fill="#5D1010">Pagamento com Bitcoin Não Concluído</text>')
    parts.append(f'<text x="984" y="804" font-family="{FONT_SANS}" font-size="16" font-weight="700" fill="#D32F2F" text-anchor="middle">✕</text>')
    parts.append(f'<text x="618" y="836" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#5D1010">A transação com Bitcoin não foi concluída.</text>')
    parts.append(f'<text x="618" y="862" font-family="{FONT_SANS}" font-size="11.5" fill="#5D1010">Verifique os seguintes pontos:</text>')
    err_pts = [
        "• Saldo insuficiente na sua carteira.",
        "• Endereço de Bitcoin inválido ou incorreto.",
        "• Problemas de conexão com a rede blockchain.",
    ]
    for i, ep in enumerate(err_pts):
        parts.append(f'<text x="626" y="{888 + i*24}" font-family="{FONT_SANS}" font-size="11.5" font-weight="600" fill="#5D1010">{esc(ep)}</text>')
    parts.append('<rect x="600" y="982" width="374" height="42" rx="6" fill="#FFFFFF" stroke="#0083CA" stroke-width="1.8"/>')
    parts.append(f'<text x="787" y="1008" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#0083CA" text-anchor="middle">CORRIGIR E TENTAR NOVAMENTE</text>')

    # Bottom Right: Diferencial 2 — Desktop Rating Modal (x=1054, y=428, w=506, h=648)
    parts.append(card_panel(1054, 428, 506, 648, "4. Diferencial 2: Modal de Avaliação Desktop", "PROTÓTIPO WEB"))
    # Backdrop container
    parts.append('<rect x="1076" y="492" width="462" height="562" rx="8" fill="#003461" opacity="0.12"/>')
    # Modal Dialog
    mx, my, mw, mh = 1094, 512, 426, 520
    parts.append(f'<rect x="{mx}" y="{my}" width="{mw}" height="{mh}" rx="10" fill="#FFFFFF" stroke="#CBD5E1" filter="url(#shadow-lg)"/>')
    # Modal Header
    parts.append(f'<path d="M{mx},{my+10} Q{mx},{my} {mx+10},{my} H{mx+mw-10} Q{mx+mw},{my} {mx+mw},{my+10} V{my+52} H{mx} Z" fill="#003461"/>')
    parts.append(f'<text x="{mx+20}" y="{my+32}" font-family="{FONT_SANS}" font-size="14" font-weight="700" fill="#FFFFFF">Avaliar Produto Adquirido</text>')
    parts.append(f'<text x="{mx+mw-24}" y="{my+33}" font-family="{FONT_SANS}" font-size="16" font-weight="700" fill="#CBD5E1" text-anchor="middle">✕</text>')

    # Product context strip
    parts.append(f'<rect x="{mx+20}" y="{my+68}" width="{mw-40}" height="58" rx="6" fill="#F8FAFC" stroke="#E2E8F0"/>')
    parts.append(f'<rect x="{mx+30}" y="{my+77}" width="40" height="40" rx="4" fill="#E6F4EA" stroke="#8CD600"/>')
    parts.append(f'<text x="{mx+82}" y="{my+94}" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#003461">Kit de Hortifruti Orgânico</text>')
    parts.append(f'<text x="{mx+82}" y="{my+112}" font-family="{FONT_SANS}" font-size="10.5" fill="#64748B">Vendedor: PalmierVert (Nível Ouro) • Pedido #TD-8941</text>')

    # Star Selector
    parts.append(f'<text x="{mx+20}" y="{my+154}" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#003461">Qual sua nota geral para este produto?</text>')
    parts.append(star_row(mx + 20, my + 166, 4, 26, "#FCAF17", "#E2E8F0"))
    parts.append(f'<text x="{mx+184}" y="{my+186}" font-family="{FONT_SANS}" font-size="12.5" font-weight="700" fill="#003461">4 de 5 — Muito Bom</text>')

    # Quick Tags
    parts.append(f'<text x="{mx+20}" y="{my+224}" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#003461">O que mais se destacou?</text>')
    qtags = [
        (mx+20, my+236, 148, True, "Embalagem Sustentável"),
        (mx+176, my+236, 118, True, "Entrega no Prazo"),
        (mx+302, my+236, 104, False, "Custo-Benefício"),
        (mx+20, my+270, 168, True, "Rastreamento Blockchain"),
        (mx+196, my+270, 128, False, "Frescor Orgânico"),
    ]
    for qx, qy, qw, qsel, qtxt in qtags:
        qbg = "#EBF5FC" if qsel else "#FFFFFF"
        qstr = "#0083CA" if qsel else "#CBD5E1"
        qfg = "#003461" if qsel else "#475569"
        parts.append(f'<rect x="{qx}" y="{qy}" width="{qw}" height="26" rx="13" fill="{qbg}" stroke="{qstr}" stroke-width="1.2"/>')
        parts.append(f'<text x="{qx + qw/2}" y="{qy+17}" font-family="{FONT_SANS}" font-size="10.5" font-weight="{"700" if qsel else "500"}" fill="{qfg}" text-anchor="middle">{esc(qtxt)}</text>')

    # Comment Box
    parts.append(f'<text x="{mx+20}" y="{my+324}" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#003461">Seu comentário (visível para outros compradores)</text>')
    parts.append(f'<rect x="{mx+20}" y="{my+334}" width="{mw-40}" height="74" rx="6" fill="#FFFFFF" stroke="#0083CA" stroke-width="1.5"/>')
    parts.append(f'<text x="{mx+32}" y="{my+356}" font-family="{FONT_SANS}" font-size="11" fill="#2D3136">"Qualidade excepcional e transparência total no rastreio</text>')
    parts.append(f'<text x="{mx+32}" y="{my+374}" font-family="{FONT_SANS}" font-size="11" fill="#2D3136">via QR Code! Embalagem retornável prática. Recomendo."</text>')
    parts.append(f'<text x="{mx+mw-30}" y="{my+399}" font-family="{FONT_SANS}" font-size="10" fill="#64748B" text-anchor="end">108 / 500</text>')

    # Upload Photo Pill
    parts.append(f'<rect x="{mx+20}" y="{my+420}" width="{mw-40}" height="32" rx="6" fill="#F8FAFC" stroke="#94A3B8" stroke-dasharray="4 3"/>')
    parts.append(f'<rect x="{mx+64}" y="{my+430}" width="16" height="12" rx="2" fill="none" stroke="#0083CA" stroke-width="1.5"/>')
    parts.append(f'<circle cx="{mx+72}" cy="{my+436}" r="2.6" fill="#0083CA"/>')
    parts.append(f'<text x="{mx+mw/2+10}" y="{my+440}" font-family="{FONT_SANS}" font-size="11" font-weight="600" fill="#0083CA" text-anchor="middle">Adicionar fotos do produto recebido (opcional)</text>')

    # Footer CTAs
    parts.append(f'<rect x="{mx+20}" y="{my+466}" width="130" height="38" rx="6" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.5"/>')
    parts.append(f'<text x="{mx+85}" y="{my+489}" font-family="{FONT_SANS}" font-size="11.5" font-weight="700" fill="#475569" text-anchor="middle">CANCELAR</text>')
    parts.append(f'<rect x="{mx+164}" y="{my+466}" width="242" height="38" rx="6" fill="#0083CA"/>')
    parts.append(f'<text x="{mx+285}" y="{my+489}" font-family="{FONT_SANS}" font-size="11.5" font-weight="700" fill="#FFFFFF" text-anchor="middle">ENVIAR AVALIAÇÃO</text>')

    parts.append(board_footer("Prancha 04 — Organismos, Tematização & Modais"))
    return wrap_svg("\n".join(parts))


# ==============================================================================
# PRANCHA 05: ARQUITETURA DE INFORMAÇÃO, FLUXO E2E & AUDITORIA UX
# ==============================================================================
def build_board_05() -> str:
    parts = [
        board_header(
            "05 / 06",
            "Arquitetura de Fluxo E2E (18 Telas), Versão Desktop & Auditoria UX",
            "Mapeamento completo da jornada do usuário e decisões escaláveis de produto",
            "FLUXO COMPLETO  •  MOBILE + DESKTOP",
        )
    ]

    # Top Flowchart Panel (x=40, y=106, w=1520, h=672)
    parts.append(card_panel(40, 106, 1520, 672, "1. Fluxo End-to-End do E-commerce Trevo Digital (Telas em assets/ + Expansão Desktop)", "18 TELAS + WEB"))

    def flow_node(x: float, y: float, w: float, h: float, code: str, title: str, sub: str, bg: str = "#FFFFFF", border: str = "#0083CA", badge_c: str = "#003461") -> str:
        return (
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{bg}" stroke="{border}" stroke-width="1.6" filter="url(#shadow-xs)"/>'
            f'<rect x="{x+10}" y="{y+10}" width="42" height="18" rx="9" fill="{badge_c}"/>'
            f'<text x="{x+31}" y="{y+22.5}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="#FFFFFF" text-anchor="middle">{esc(code)}</text>'
            f'<text x="{x+60}" y="{y+23}" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#003461">{esc(title)}</text>'
            f'<text x="{x+12}" y="{y+46}" font-family="{FONT_SANS}" font-size="10.5" fill="#475569">{esc(sub)}</text>'
        )

    # Column Headers
    stages = [
        (64, "FASE 1 • ENTRADA"),
        (332, "FASE 2 • DESCOBERTA"),
        (600, "FASE 3 • PRODUTO"),
        (868, "FASE 4 • CHECKOUT (6 ETAPAS)"),
        (1276, "FASE 5 • PÓS-COMPRA"),
    ]
    for sx, stitle in stages:
        parts.append(f'<text x="{sx}" y="176" font-family="{FONT_SANS}" font-size="11" font-weight="800" fill="#0083CA" letter-spacing="0.8">{esc(stitle)}</text>')

    # Phase 1 Nodes
    parts.append(flow_node(64, 194, 224, 62, "T01", "Splash Screen", "Fundo #003461 + Símbolo Trevo", "#F8FAFC", "#003461"))
    parts.append(flow_node(64, 290, 224, 72, "T02", "Login / Social Auth", "E-mail, Google, Apple, MS + Bio"))
    parts.append(flow_node(64, 396, 224, 64, "T03", "Digitar Senha", "Teclado virtual + Toggle visibilidade"))
    parts.append('<line x1="176" y1="256" x2="176" y2="288" stroke="#003461" stroke-width="1.8" marker-end="url(#arrow-navy)"/>')
    parts.append('<line x1="176" y1="362" x2="176" y2="394" stroke="#003461" stroke-width="1.8" marker-end="url(#arrow-navy)"/>')

    # Phase 2 Nodes
    parts.append(flow_node(332, 194, 224, 74, "T04", "Home Mobile", "Grid 2-col • Principais e Últimas"))
    parts.append(flow_node(332, 302, 224, 74, "T05", "Tema Moda (#F26522)", "Header laranja dinâmico por categoria", "#FFF7F3", "#F26522", "#F26522"))
    parts.append(flow_node(332, 410, 224, 74, "WEB", "Home Desktop 12-Col", "Grid 4-col + Paginação SEO (?page=N)", "#EBF5FC", "#003461", "#0083CA"))
    parts.append('<line x1="288" y1="326" x2="330" y2="231" stroke="#003461" stroke-width="1.8" marker-end="url(#arrow-navy)"/>')
    parts.append('<line x1="444" y1="268" x2="444" y2="300" stroke="#F26522" stroke-width="1.6" marker-end="url(#arrow-blue)"/>')
    parts.append('<line x1="444" y1="376" x2="444" y2="408" stroke="#0083CA" stroke-width="1.6" stroke-dasharray="4 3" marker-end="url(#arrow-blue)"/>')

    # Phase 3 Nodes
    parts.append(flow_node(600, 194, 224, 108, "T06", "Tela de Produto", "Diferencial 1: Galeria, Nível Ouro,", "#FFFFFF", "#0083CA"))
    parts.append(f'<text x="612" y="256" font-family="{FONT_SANS}" font-size="10.5" fill="#475569">Parcelas, CEP, Specs Blockchain,</text>')
    parts.append(f'<text x="612" y="272" font-family="{FONT_SANS}" font-size="10.5" fill="#475569">Feedback e CTAs Comprar/Carrinho.</text>')
    parts.append(flow_node(600, 338, 224, 80, "BOT", "TrevoBot (Etapa 1 Alt)", "Chat contextual libera cupom", "#F8FAFC", "#00AFAD", "#00AFAD"))
    parts.append(f'<text x="612" y="401" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="#003461">Voucher: TREVO35 (35% OFF)</text>')
    parts.append('<line x1="556" y1="231" x2="598" y2="231" stroke="#003461" stroke-width="1.8" marker-end="url(#arrow-navy)"/>')
    parts.append('<line x1="712" y1="302" x2="712" y2="336" stroke="#00AFAD" stroke-width="1.8" marker-end="url(#arrow-blue)"/>')

    # Phase 4 Checkout Nodes (2 columns inside x=868..1244)
    parts.append(flow_node(868, 194, 176, 62, "E01", "Seguro", "Completo 5% / Básico 3%"))
    parts.append(flow_node(868, 276, 176, 62, "E02", "Endereço", "Seleção + Alterar local"))
    parts.append(flow_node(868, 358, 176, 62, "E03", "Data Entrega", "Data prevista + Horário"))
    parts.append(flow_node(868, 440, 176, 66, "E04", "Meio de Pagto", "PIX, BTC, Boleto, Cartões"))

    # Payment Branches
    parts.append(flow_node(1068, 194, 176, 62, "E5A", "PIX Copia/Cola", "Código BCB instantâneo", "#FFFFFF", "#00AFAD", "#00AFAD"))
    parts.append(flow_node(1068, 276, 176, 62, "E5B", "Bitcoin (BTC)", "R$ 269,39 → 0.082 BTC", "#FFFFFF", "#FCAF17", "#FCAF17"))
    parts.append(flow_node(1068, 358, 176, 62, "E5C", "Cartão Crédito", "1x-5x s/juros • 6x-11x", "#FFFFFF", "#0083CA", "#003461"))
    parts.append(flow_node(1068, 440, 176, 66, "E06", "Resumo Final", "Revisão + Efetuar Pagto", "#EBF5FC", "#003461", "#003461"))

    parts.append('<line x1="824" y1="225" x2="866" y2="225" stroke="#003461" stroke-width="1.8" marker-end="url(#arrow-navy)"/>')
    parts.append('<line x1="956" y1="256" x2="956" y2="274" stroke="#003461" stroke-width="1.6" marker-end="url(#arrow-navy)"/>')
    parts.append('<line x1="956" y1="338" x2="956" y2="356" stroke="#003461" stroke-width="1.6" marker-end="url(#arrow-navy)"/>')
    parts.append('<line x1="956" y1="420" x2="956" y2="438" stroke="#003461" stroke-width="1.6" marker-end="url(#arrow-navy)"/>')

    # Arrows E04 -> E5A/E5B/E5C -> E06
    parts.append('<path d="M1044,472 L1056,472 L1056,225 L1066,225" fill="none" stroke="#0083CA" stroke-width="1.4" marker-end="url(#arrow-blue)"/>')
    parts.append('<path d="M1056,307 L1066,307" fill="none" stroke="#0083CA" stroke-width="1.4" marker-end="url(#arrow-blue)"/>')
    parts.append('<path d="M1056,389 L1066,389" fill="none" stroke="#0083CA" stroke-width="1.4" marker-end="url(#arrow-blue)"/>')
    parts.append('<line x1="1156" y1="420" x2="1156" y2="438" stroke="#003461" stroke-width="1.6" marker-end="url(#arrow-navy)"/>')

    # Phase 5 Post-Purchase
    parts.append(flow_node(1276, 194, 260, 86, "OK", "Compra Concluída!", "Modal de Sucesso (#0083CA) com", "#E6F4EA", "#1E8E3E", "#1E8E3E"))
    parts.append(f'<text x="1288" y="256" font-family="{FONT_SANS}" font-size="10.5" fill="#1E8E3E">resumo do Kit, Seguro e R$ 269,39.</text>')
    parts.append(flow_node(1276, 314, 260, 86, "D2", "Modal Avaliação Web", "Diferencial 2: 5 estrelas, tags", "#EBF5FC", "#003461", "#003461"))
    parts.append(f'<text x="1288" y="376" font-family="{FONT_SANS}" font-size="10.5" fill="#003461">sustentáveis, foto e comentário.</text>')
    parts.append(flow_node(1276, 440, 260, 96, "ERR", "Erro Bitcoin (Alt)", "Modal #D32F2F: saldo, endereço", "#FDECEA", "#D32F2F", "#D32F2F"))
    parts.append(f'<text x="1288" y="502" font-family="{FONT_SANS}" font-size="10.5" fill="#5D1010">ou rede blockchain + CTA</text>')
    parts.append(f'<text x="1288" y="518" font-family="{FONT_SANS}" font-size="10.5" font-weight="700" fill="#0083CA">CORRIGIR E TENTAR NOVAMENTE.</text>')

    parts.append('<path d="M1244,468 L1260,468 L1260,237 L1274,237" fill="none" stroke="#1E8E3E" stroke-width="1.8" marker-end="url(#arrow-blue)"/>')
    parts.append('<line x1="1406" y1="280" x2="1406" y2="312" stroke="#003461" stroke-width="1.6" marker-end="url(#arrow-navy)"/>')
    parts.append('<line x1="1244" y1="484" x2="1274" y2="484" stroke="#D32F2F" stroke-width="1.8" stroke-dasharray="4 3" marker-end="url(#arrow-red)"/>')
    # Loop back from Error to E04
    parts.append('<path d="M1406,536 L1406,564 L956,564 L956,508" fill="none" stroke="#D32F2F" stroke-width="1.5" stroke-dasharray="4 3" marker-end="url(#arrow-red)"/>')
    parts.append(f'<text x="1180" y="556" font-family="{FONT_SANS}" font-size="10.5" font-weight="700" fill="#D32F2F" text-anchor="middle">Fluxo de Recuperação → Volta para Escolha de Pagamento (E04 / E5B)</text>')

    # SEO & Reuse Strip inside Flowchart Panel
    parts.append('<rect x="64" y="596" width="1472" height="154" rx="8" fill="#F8FAFC" stroke="#CBD5E1"/>')
    parts.append(f'<text x="86" y="624" font-family="{FONT_SANS}" font-size="13" font-weight="700" fill="#003461">Resumo Técnico de Escalabilidade (SEO • Fluidez • Reuso)</text>')
    pillars = [
        ("SEO Estrutural", "URLs limpas (/categoria/produto), tags H1-H3 únicas, JSON-LD Product/Offer e Paginação Web indexável.", "#0083CA"),
        ("Fluidez de Jornada", "Checkout modular em 6 etapas com recálculo em tempo real (Voucher TREVO35 + Seguro + Parcelas).", "#00AFAD"),
        ("Reuso por Tokens", "100% dos componentes adaptam tema por categoria (#003461 / #F26522 / #FCAF17) via data-theme.", "#F26522"),
        ("Escala Global (15+ Países)", "Suporte a múltiplas moedas (BRL, USD, BTC), idiomas e métodos locais (PIX, Cartões, Cripto).", "#003461"),
    ]
    for i, (ptitle, pdesc, pcol) in enumerate(pillars):
        px = 86 + i * 360
        parts.append(f'<rect x="{px}" y="644" width="340" height="86" rx="6" fill="#FFFFFF" stroke="#E2E8F0"/>')
        parts.append(f'<rect x="{px}" y="644" width="6" height="86" rx="3" fill="{pcol}"/>')
        parts.append(f'<text x="{px+18}" y="666" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#003461">{esc(ptitle)}</text>')
        for li, pline in enumerate(wrap_lines(pdesc, 48)[:3]):
            parts.append(f'<text x="{px+18}" y="{685 + li*15}" font-family="{FONT_SANS}" font-size="10.5" fill="#475569">{esc(pline)}</text>')

    # Bottom Audit Panel (x=40, y=798, w=1520, h=278)
    parts.append(card_panel(40, 798, 1520, 278, "2. Síntese da Auditoria UI/UX (Revisão do Wireframe & Protótipos)", "QUALIDADE & GOVERNANÇA"))
    audits = [
        ("1. Contraste WCAG AA", "Corrigido texto branco sobre #FCAF17 e #00AFAD para #003461, garantindo leitura em ambientes externos.", "#1E8E3E"),
        ("2. Zona Segura do TrevoBot", "Adicionado padding-bottom: 88px para o mascote FAB não cobrir botões (ESCOLHER OUTRO ENDEREÇO / EDITAR DADOS).", "#0083CA"),
        ("3. Semântica Radio vs Checkbox", "Radio buttons adotados para escolhas exclusivas (Seguro, Endereço, Data, Parcelas); Checkboxes apenas p/ filtros.", "#00AFAD"),
        ("4. Glossário & Microcopy", "Corrigidos 'Número Mascado'→'Mascarado', 'RS'→'R$', e rótulo 'Parcelas sem Juros' no bloco 1x–5x.", "#F26522"),
    ]
    for i, (atitle, adesc, acol) in enumerate(audits):
        ax = 64 + i * 372
        parts.append(f'<rect x="{ax}" y="866" width="352" height="184" rx="8" fill="#F8FAFC" stroke="#CBD5E1"/>')
        parts.append(f'<rect x="{ax+16}" y="882" width="32" height="6" rx="3" fill="{acol}"/>')
        parts.append(f'<text x="{ax+16}" y="914" font-family="{FONT_SANS}" font-size="13" font-weight="700" fill="#003461">{esc(atitle)}</text>')
        # wrap adesc cleanly
        words = adesc.split()
        lines = []
        cur = ""
        for w_tok in words:
            if len(cur) + len(w_tok) + 1 <= 44:
                cur = (cur + " " + w_tok).strip()
            else:
                lines.append(cur)
                cur = w_tok
        if cur:
            lines.append(cur)
        for li, ltxt in enumerate(lines[:4]):
            parts.append(f'<text x="{ax+16}" y="{942 + li*20}" font-family="{FONT_SANS}" font-size="11.5" fill="#475569">{esc(ltxt)}</text>')

    parts.append(board_footer("Prancha 05 — Arquitetura de Fluxo E2E & Auditoria UX"))
    return wrap_svg("\n".join(parts))


# ==============================================================================
# PRANCHA 06: ARQUITETURA TÉCNICA — KIVY MOBILE + FASTAPI/JINJA2 + JSON LOCAL
# ==============================================================================
def build_board_06() -> str:
    parts = [
        board_header(
            "06 / 06",
            "Arquitetura Técnica: Kivy Mobile + FastAPI/Jinja2 Web + JSON Local",
            "Stack 100% Python, persistência local sem SGBD externo, SEO nativo e zero Markdown",
            "KIVY (.KV)  •  FASTAPI + JINJA2  •  LOCAL JSON",
        )
    ]

    # Left Top Panel: Layered Architecture Diagram (x=40, y=106, w=980, h=554)
    parts.append(card_panel(40, 106, 980, 554, "1. Arquitetura em Camadas & Fonte Única de Verdade (Single Source of Truth)", "100% PYTHON"))

    # Layer 1: Design Tokens
    parts.append('<rect x="64" y="168" width="932" height="72" rx="8" fill="#EBF5FC" stroke="#0083CA" stroke-width="1.5"/>')
    parts.append(f'<text x="84" y="192" font-family="{FONT_SANS}" font-size="11.5" font-weight="800" fill="#003461">CAMADA 1 • DESIGN SYSTEM TOKENS (design-system/tokens/)</text>')
    parts.append('<rect x="84" y="202" width="430" height="28" rx="5" fill="#FFFFFF" stroke="#0083CA"/>')
    parts.append(f'<text x="299" y="220" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="#003461" text-anchor="middle">design-tokens.json  →  Kivy ThemeManager</text>')
    parts.append('<rect x="546" y="202" width="430" height="28" rx="5" fill="#FFFFFF" stroke="#00AFAD"/>')
    parts.append(f'<text x="761" y="220" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="#003461" text-anchor="middle">tokens.css  →  Web Desktop (FastAPI + Jinja2)</text>')

    # Arrows down to Clients
    parts.append('<line x1="299" y1="240" x2="299" y2="274" stroke="#0083CA" stroke-width="2" marker-end="url(#arrow-blue)"/>')
    parts.append('<line x1="761" y1="240" x2="761" y2="274" stroke="#0083CA" stroke-width="2" marker-end="url(#arrow-blue)"/>')

    # Layer 2A: Mobile Kivy
    parts.append('<rect x="64" y="276" width="452" height="148" rx="8" fill="#FFFFFF" stroke="#003461" stroke-width="1.8" filter="url(#shadow-xs)"/>')
    parts.append('<rect x="64" y="276" width="452" height="32" rx="8" fill="#003461"/>')
    parts.append(f'<text x="82" y="297" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#FFFFFF">APP MOBILE • KIVY PURO (.KV) — mobile_kivy/</text>')
    kivy_lines = [
        "• UI declarativa em .kv customizada (sem KivyMD) com ThemeManager.",
        "• ScreenManager gerenciando as 16+ telas (Splash → Checkout → Modais).",
        "• Widgets reutilizáveis: TDTopBar, TDProductCard, TDStepper, TrevoBot.",
        "• Empacotamento Android nativo via Buildozer / Python-for-Android.",
    ]
    for idx, kl in enumerate(kivy_lines):
        parts.append(f'<text x="80" y="{330 + idx*22}" font-family="{FONT_SANS}" font-size="11" fill="#334155">{esc(kl)}</text>')

    # Layer 2B: Web Desktop FastAPI + Jinja2
    parts.append('<rect x="544" y="276" width="452" height="148" rx="8" fill="#FFFFFF" stroke="#00AFAD" stroke-width="1.8" filter="url(#shadow-xs)"/>')
    parts.append('<rect x="544" y="276" width="452" height="32" rx="8" fill="#00AFAD"/>')
    parts.append(f'<text x="562" y="297" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#003461">FRONT WEB DESKTOP • FASTAPI + JINJA2 — web_desktop/</text>')
    web_lines = [
        "• Server-Side Rendering (HTML5 semântico + CSS tokens.css) para SEO real.",
        "• Schema.org JSON-LD (Product, AggregateRating, Offer) em cada item.",
        "• Grid 12 cols (4 produtos/linha) + Paginação Numérica (?page=N).",
        "• Diferencial 1 (Buy Box 2-col sticky) + Diferencial 2 (Modal Avaliação).",
    ]
    for idx, wl in enumerate(web_lines):
        parts.append(f'<text x="560" y="{330 + idx*22}" font-family="{FONT_SANS}" font-size="11" fill="#334155">{esc(wl)}</text>')

    # Arrows down to Core
    parts.append('<line x1="299" y1="424" x2="299" y2="454" stroke="#003461" stroke-width="2" marker-end="url(#arrow-navy)"/>')
    parts.append('<line x1="761" y1="424" x2="761" y2="454" stroke="#003461" stroke-width="2" marker-end="url(#arrow-navy)"/>')

    # Layer 3: Shared Core Python
    parts.append('<rect x="64" y="456" width="932" height="86" rx="8" fill="#F8FAFC" stroke="#F26522" stroke-width="1.8"/>')
    parts.append(f'<text x="84" y="480" font-family="{FONT_SANS}" font-size="12" font-weight="800" fill="#F26522">CAMADA 3 • CORE COMPARTILHADO EM PYTHON PURO (core/)</text>')
    core_mods = [
        ("models.py", "Product, Cart, Order, Review"),
        ("pricing.py", "TREVO35 (35%), Seguro, Parcelas"),
        ("shipping.py", "Frete CEP & Datas"),
        ("payments.py", "PIX BCB, BTC, Cartão 1x–11x"),
    ]
    for idx, (mname, mdesc) in enumerate(core_mods):
        mx = 84 + idx * 226
        parts.append(f'<rect x="{mx}" y="492" width="214" height="38" rx="5" fill="#FFFFFF" stroke="#CBD5E1"/>')
        parts.append(f'<text x="{mx+10}" y="508" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="#003461">{esc(mname)}</text>')
        parts.append(f'<text x="{mx+10}" y="523" font-family="{FONT_SANS}" font-size="10" fill="#64748B">{esc(mdesc)}</text>')

    # Arrow down to Local JSON
    parts.append('<line x1="530" y1="542" x2="530" y2="568" stroke="#003461" stroke-width="2" marker-end="url(#arrow-navy)"/>')

    # Layer 4: Local JSON Storage
    parts.append('<rect x="64" y="570" width="932" height="72" rx="8" fill="#FFF8E1" stroke="#FCAF17" stroke-width="1.8"/>')
    parts.append(f'<text x="84" y="594" font-family="{FONT_SANS}" font-size="12" font-weight="800" fill="#003461">CAMADA 4 • PERSISTÊNCIA LOCAL EM JSON (data/store.json + data/seed.json) — ZERO SGBD EXTERNO</text>')
    parts.append(f'<text x="84" y="615" font-family="{FONT_SANS}" font-size="11" fill="#475569">LocalJsonRepository com escrita atômica (arquivo temp + os.replace), lock de concorrência e seed automático na 1ª execução.</text>')
    parts.append(f'<text x="84" y="631" font-family="{FONT_SANS}" font-size="11" fill="#475569">Funciona 100% offline no Android (App.user_data_dir) e no Desktop Web local sem instalar PostgreSQL, MySQL ou Docker.</text>')

    # Right Top Panel: Folder Tree & JSON Store Schema (x=1044, y=106, w=516, h=554)
    parts.append(card_panel(1044, 106, 516, 554, "2. Estrutura do Projeto & Store JSON", "ZERO MARKDOWN"))
    tree_lines = [
        ("trevo-digital/", "#003461", True),
        ("├── core/                    # Regras & Modelos Python", "#0083CA", False),
        ("│   ├── models.py            # Entidades tipadas", "#475569", False),
        ("│   ├── pricing.py           # Voucher TREVO35 & Juros", "#475569", False),
        ("│   ├── shipping.py          # Cálculo de Frete & CEP", "#475569", False),
        ("│   └── trevobot.py          # Assistente contextual", "#475569", False),
        ("├── data/                    # Persistência JSON Local", "#D97706", True),
        ("│   ├── repository.py        # LocalJsonRepository", "#475569", False),
        ("│   ├── seed.json            # Catálogo & Usuários demo", "#475569", False),
        ("│   └── store.json           # Estado vivo (carrinho/pedidos)", "#475569", False),
        ("├── mobile_kivy/             # App Mobile Kivy (.kv)", "#003461", True),
        ("│   ├── main.py              # Entrypoint Kivy App", "#475569", False),
        ("│   ├── theme.py             # Lê design-tokens.json", "#475569", False),
        ("│   ├── kv/                  # Telas e Widgets .kv", "#475569", False),
        ("│   └── screens/             # Lógica das 16+ telas", "#475569", False),
        ("├── web_desktop/             # Front Desktop (SEO)", "#00AFAD", True),
        ("│   ├── app.py               # Rotas FastAPI + SSR", "#475569", False),
        ("│   ├── templates/           # Jinja2 + Macros (Card/Modal)", "#475569", False),
        ("│   └── static/              # tokens.css + app.css + imgs", "#475569", False),
        ("└── design-system/           # Tokens, SVGs & PDFs", "#F26522", True),
    ]
    parts.append('<rect x="1066" y="166" width="472" height="332" rx="8" fill="#F8FAFC" stroke="#CBD5E1"/>')
    for idx, (tline, tcol, tbold) in enumerate(tree_lines):
        parts.append(f'<text x="1080" y="{188 + idx*15.8}" font-family="{FONT_MONO}" font-size="10.2" font-weight="{"700" if tbold else "400"}" fill="{tcol}">{esc(tline)}</text>')

    parts.append(f'<text x="1066" y="520" font-family="{FONT_SANS}" font-size="11.5" font-weight="700" fill="#003461">Contrato de Dados (data/store.json)</text>')
    parts.append('<rect x="1066" y="530" width="472" height="112" rx="6" fill="#0F172A"/>')
    json_lines = [
        '{ "products": [...8 itens...], "users": [...],',
        '  "cart": { "items": [...], "voucher": "TREVO35",',
        '            "insurance": "completo" },',
        '  "orders": [{ "id": "TD-8941", "method": "mastercard",',
        '               "total": 269.39, "status": "completed" }],',
        '  "reviews": [{ "productId": "kit-hortifruti", "stars": 5 }] }'
    ]
    for idx, jl in enumerate(json_lines):
        parts.append(f'<text x="1080" y="{550 + idx*16}" font-family="{FONT_MONO}" font-size="10" fill="#E2E8F0">{esc(jl)}</text>')

    # Bottom 3 Technical Panels (x=40..1560, y=680, h=396)
    panels = [
        (40, "3. Mapeamento Tokens → Kivy (.kv)", "MOBILE PURO", "#003461", [
            ("Sem KivyMD:", "Widgets nativos Kivy estilizados via canvas.before"),
            ("", "para fidelidade exata ao Design System."),
            ("ThemeLoader:", "Converte hex (#003461) → RGBA e aplica dp()/sp()."),
            ("Temas Dinâmicos:", "Propriedade theme_color troca Header para #F26522"),
            ("", "ao entrar em 'Moda e Acessórios'."),
            ("Offline-First:", "Aponta LocalJsonRepository para App.user_data_dir."),
        ], "TDButton@Button: background_color: app.tokens.blue"),
        (556, "4. Mapeamento Tokens → Web Desktop", "FASTAPI + JINJA2", "#00AFAD", [
            ("SEO Nativo:", "Páginas renderizadas no servidor (HTML5 + Schema.org)."),
            ("Reuso CSS:", "Importa design-system/tokens/tokens.css direto."),
            ("Diferencial Grid:", "4 colunas no Desktop + Paginação ?page=1..N."),
            ("Diferencial 1:", "Tela de Produto 2 colunas com Buy Box sticky."),
            ("Diferencial 2:", "Modal de Avaliação Desktop com estrelas e tags."),
            ("Zero Node Build:", "Sem webpack/npm — roda direto com uvicorn."),
        ], "<link rel='stylesheet' href='/static/tokens.css'>"),
        (1072, "5. Estratégia JSON Local (Zero Banco)", "SIMPLES & SEGURO", "#FCAF17", [
            ("Sem Servidor:", "Não exige Postgres, MySQL, MongoDB nem Docker."),
            ("Seed Automático:", "Se store.json não existir, copia data/seed.json."),
            ("Escrita Atômica:", "Grava em store.tmp e executa os.replace() com Lock."),
            ("Portabilidade:", "Mesmo formato JSON lido pelo Kivy e pelo FastAPI."),
            ("Evolução Futura:", "Interface Repository permite plugar SQLite/API"),
            ("", "sem alterar nenhuma tela Kivy ou rota Web."),
        ], "repo.save_order(order)  # atomic JSON write"),
    ]
    for px, ptitle, pbadge, pcol, plines, pcode in panels:
        parts.append(card_panel(px, 680, 488, 396, ptitle, pbadge))
        parts.append(f'<rect x="{px+22}" y="740" width="444" height="5" rx="2.5" fill="{pcol}"/>')
        for idx, (k, v) in enumerate(plines):
            yy = 770 + idx * 32
            if k:
                parts.append(f'<text x="{px+24}" y="{yy}" font-family="{FONT_SANS}" font-size="11.5" font-weight="700" fill="#003461">{esc(k)}</text>')
                parts.append(f'<text x="{px+132}" y="{yy}" font-family="{FONT_SANS}" font-size="11" fill="#475569">{esc(v)}</text>')
            else:
                parts.append(f'<text x="{px+132}" y="{yy}" font-family="{FONT_SANS}" font-size="11" fill="#475569">{esc(v)}</text>')
        parts.append(f'<rect x="{px+22}" y="998" width="444" height="46" rx="6" fill="#0F172A"/>')
        parts.append(f'<text x="{px+36}" y="1026" font-family="{FONT_MONO}" font-size="10.5" fill="#00AFAD">{esc(pcode)}</text>')

    parts.append(board_footer("Prancha 06 — Arquitetura Técnica: Kivy Mobile + FastAPI/Jinja2 + JSON Local"))
    return wrap_svg("\n".join(parts))


# ==============================================================================
# MASTER CONSOLIDATED SVG (ALL 6 ARTBOARDS STACKED FOR FIGMA IMPORT)
# ==============================================================================
def build_master_svg(boards_inner: list[str]) -> str:
    gap = 60
    header_h = 120
    total_h = header_h + len(boards_inner) * H + (len(boards_inner) - 1) * gap + 60
    chunks = [
        f'<rect x="0" y="0" width="{W + 80}" height="{total_h}" fill="#E2E8F0"/>',
        f'<rect x="40" y="24" width="{W}" height="74" rx="10" fill="#003461"/>',
        clover_symbol(62, 36, 0.45),
        f'<text x="122" y="67" font-family="{FONT_BRAND}" font-size="26" fill="#FFFFFF">TrevoDigital</text>',
        f'<text x="310" y="66" font-family="{FONT_SANS}" font-size="18" font-weight="700" fill="#00AFAD">DESIGN SYSTEM &amp; ARQUITETURA v1.0.0 — PRANCHA MASTER VETORIAL (6 ARTBOARDS)</text>',
    ]
    for idx, inner in enumerate(boards_inner):
        yy = header_h + idx * (H + gap)
        chunks.append(f'<g transform="translate(40, {yy})">{inner}</g>')
    return wrap_svg("\n".join(chunks), width=W + 80, height=total_h)


def extract_inner_svg(svg_doc: str) -> str:
    start = svg_doc.find("</defs>")
    end = svg_doc.rfind("</svg>")
    return svg_doc[start + len("</defs>") : end]


# ==============================================================================
# HTML & CHROME HEADLESS PDF GENERATION
# ==============================================================================
def render_pdf(browser_exe: str, html_path: Path, pdf_path: Path) -> None:
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        browser_exe,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--print-to-pdf-no-header",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path}",
        html_path.resolve().as_uri(),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    if res.returncode != 0 or not pdf_path.exists():
        raise RuntimeError(f"Falha ao gerar PDF {pdf_path}: {res.stderr}\n{res.stdout}")


def build_board_pdf_html(svg_content: str, title: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8"/>
  <title>{esc(title)}</title>
  <style>
    @page {{
      size: A4 landscape;
      margin: 0;
    }}
    html, body {{
      margin: 0;
      padding: 0;
      width: 297mm;
      height: 210mm;
      overflow: hidden;
      background: #F4F6F8;
      -webkit-print-color-adjust: exact;
      print-color-adjust: exact;
    }}
    svg {{
      display: block;
      width: 297mm;
      height: 210mm;
    }}
  </style>
</head>
<body>
{svg_content}
</body>
</html>
"""


def build_complete_manual_html(svgs: list[str]) -> str:
    logo_svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="120" height="120" viewBox="0 0 110 110">{svg_defs()}{clover_symbol(5, 5, 1.0)}</svg>"""
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8"/>
  <title>Trevo Digital — Design System & Documentação Completa</title>
  <style>
    @page {{
      size: A4 landscape;
      margin: 0;
    }}
    * {{
      box-sizing: border-box;
      -webkit-print-color-adjust: exact;
      print-color-adjust: exact;
    }}
    html, body {{
      margin: 0;
      padding: 0;
      font-family: {FONT_SANS};
      color: #2D3136;
      background: #FFFFFF;
    }}
    .page {{
      width: 297mm;
      height: 210mm;
      position: relative;
      overflow: hidden;
      page-break-after: always;
    }}
    .page:last-child {{
      page-break-after: auto;
    }}
    .board-page svg {{
      display: block;
      width: 297mm;
      height: 210mm;
    }}
    /* Cover Page */
    .cover {{
      background: #003461;
      color: #FFFFFF;
      padding: 22mm 24mm;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
    }}
    .cover-top {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      border-bottom: 1px solid rgba(255,255,255,0.16);
      padding-bottom: 8mm;
    }}
    .pill {{
      background: rgba(0, 175, 173, 0.2);
      border: 1px solid #00AFAD;
      color: #00AFAD;
      padding: 5px 14px;
      border-radius: 999px;
      font-size: 11px;
      font-weight: 700;
      letter-spacing: 1px;
      text-transform: uppercase;
    }}
    .cover-hero {{
      display: flex;
      align-items: center;
      gap: 18mm;
    }}
    .cover-brand {{
      font-family: {FONT_BRAND};
      font-size: 52px;
      margin: 0 0 6px 0;
      letter-spacing: 0.5px;
    }}
    .cover-sub {{
      font-size: 26px;
      font-weight: 700;
      color: #00AFAD;
      margin: 0 0 12px 0;
    }}
    .cover-desc {{
      font-size: 14px;
      line-height: 1.6;
      color: #CBD5E1;
      max-width: 175mm;
    }}
    .cover-grid {{
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 6mm;
    }}
    .cover-box {{
      background: rgba(255,255,255,0.06);
      border: 1px solid rgba(255,255,255,0.14);
      border-top: 3px solid #0083CA;
      border-radius: 8px;
      padding: 5mm;
    }}
    .cover-box h4 {{
      margin: 0 0 4px 0;
      font-size: 13px;
      color: #FFFFFF;
    }}
    .cover-box p {{
      margin: 0;
      font-size: 11px;
      line-height: 1.45;
      color: #CBD5E1;
    }}
    .cover-footer {{
      display: flex;
      justify-content: space-between;
      font-size: 11px;
      color: #94A3B8;
      border-top: 1px solid rgba(255,255,255,0.16);
      padding-top: 5mm;
    }}
    /* Editorial Content Pages */
    .doc-page {{
      padding: 13mm 16mm;
      background: #F4F6F8;
    }}
    .doc-header {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      border-bottom: 2px solid #003461;
      padding-bottom: 4mm;
      margin-bottom: 6mm;
    }}
    .doc-header h2 {{
      margin: 0;
      font-size: 19px;
      color: #003461;
    }}
    .doc-header span {{
      font-size: 11px;
      font-weight: 700;
      color: #0083CA;
      letter-spacing: 0.8px;
    }}
    .cols-2 {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 7mm;
    }}
    .cols-3 {{
      display: grid;
      grid-template-columns: 1fr 1fr 1fr;
      gap: 6mm;
    }}
    .doc-card {{
      background: #FFFFFF;
      border: 1px solid #E2E8F0;
      border-radius: 8px;
      padding: 5mm 6mm;
      box-shadow: 0 2px 6px rgba(0,52,97,0.06);
    }}
    .doc-card h3 {{
      margin: 0 0 8px 0;
      font-size: 13.5px;
      color: #003461;
      border-bottom: 1px solid #E2E8F0;
      padding-bottom: 4px;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 10.5px;
    }}
    th {{
      background: #003461;
      color: #FFFFFF;
      text-align: left;
      padding: 5px 7px;
      font-weight: 700;
    }}
    td {{
      padding: 5px 7px;
      border-bottom: 1px solid #E2E8F0;
      vertical-align: top;
    }}
    tr:nth-child(even) td {{
      background: #F8FAFC;
    }}
    code {{
      font-family: {FONT_MONO};
      font-size: 10px;
      background: #EBF5FC;
      color: #003461;
      padding: 1px 4px;
      border-radius: 3px;
    }}
    ul {{
      margin: 4px 0 0 16px;
      padding: 0;
      font-size: 11px;
      line-height: 1.5;
    }}
    li {{
      margin-bottom: 4px;
    }}
    .doc-footer {{
      position: absolute;
      bottom: 8mm;
      left: 16mm;
      right: 16mm;
      display: flex;
      justify-content: space-between;
      font-size: 10px;
      color: #64748B;
      border-top: 1px solid #CBD5E1;
      padding-top: 3mm;
    }}
    pre {{
      background: #0F172A;
      color: #E2E8F0;
      padding: 8px 10px;
      border-radius: 6px;
      font-family: {FONT_MONO};
      font-size: 9.5px;
      line-height: 1.45;
      margin: 4px 0 0 0;
      overflow: hidden;
    }}
  </style>
</head>
<body>

<!-- PAGE 1: COVER -->
<section class="page cover">
  <div class="cover-top">
    <div style="font-size:12px; font-weight:700; letter-spacing:1.2px; color:#CBD5E1;">TREVO DIGITAL • DOCUMENTAÇÃO OFICIAL</div>
    <div class="pill">Design System v1.0.0 • Mobile &amp; Desktop</div>
  </div>
  <div class="cover-hero">
    <div>{logo_svg}</div>
    <div>
      <h1 class="cover-brand">TrevoDigital</h1>
      <div class="cover-sub">Design System &amp; Arquitetura de Produto</div>
      <p class="cover-desc">
        Manual completo de fundamentos visuais, tokens de design, auditoria de usabilidade (UI/UX),
        biblioteca de componentes atômicos, fluxos de checkout em 6 etapas e diretrizes técnicas
        orientadas a <strong>SEO</strong>, <strong>Fluidez</strong> e <strong>Reuso</strong> para operação global em mais de 15 países.
      </p>
    </div>
  </div>
  <div class="cover-grid">
    <div class="cover-box" style="border-top-color:#0083CA;">
      <h4>01. Auditoria &amp; Pesquisa</h4>
      <p>Evolução documentada do wireframe inicial (mobile.png) até as 18 telas prototipadas + correções WCAG AA.</p>
    </div>
    <div class="cover-box" style="border-top-color:#00AFAD;">
      <h4>02. Fundamentos &amp; Tokens</h4>
      <p>Paleta oficial de 5 cores, escala neutra/semântica, tipografia serif + sans, espaçamento 4/8pt e grids 4/8/12 cols.</p>
    </div>
    <div class="cover-box" style="border-top-color:#F26522;">
      <h4>03. Biblioteca &amp; Fluxo E2E</h4>
      <p>Átomos, moléculas, organismos, temas dinâmicos, Diferenciais 1 e 2 e Arquitetura Kivy + FastAPI + JSON Local.</p>
    </div>
    <div class="cover-box" style="border-top-color:#FCAF17;">
      <h4>04. Entrega Multi-Formato</h4>
      <p>Tokens JSON/CSS, 6 pranchas vetoriais SVG, Master SVG e este manual completo em PDF (zero arquivos Markdown).</p>
    </div>
  </div>
  <div class="cover-footer">
    <span>Escopo: Mobile Kivy (.kv) + Web Desktop (FastAPI/Jinja2) + Persistência JSON Local</span>
    <span>Página 1 de 11</span>
  </div>
</section>

<!-- PAGE 2: PROCESSO DE INVESTIGAÇÃO & AUDITORIA UX -->
<section class="page doc-page">
  <div class="doc-header">
    <h2>1. Estratégia, Processo de Investigação &amp; Auditoria UI/UX</h2>
    <span>REQUISITOS DO DESAFIO • SEO, FLUIDEZ &amp; REUSO</span>
  </div>
  <div class="cols-2">
    <div class="doc-card">
      <h3>Pilares Arquiteturais para 15+ Países</h3>
      <table>
        <thead><tr><th>Pilar</th><th>Diretriz Aplicada</th><th>Resultado Esperado</th></tr></thead>
        <tbody>
          <tr><td><strong>SEO Semântico</strong></td><td><code>H1</code> único, <code>H2</code> por seção, <code>H3</code> nos cards, JSON-LD <code>Product/Offer</code> e <strong>Paginação indexável (?page=N)</strong> no Desktop.</td><td>Rich Snippets com estrelas e preços no Google; zero páginas órfãs.</td></tr>
          <tr><td><strong>Fluidez</strong></td><td>Checkout em 6 etapas com Stepper claro, assistente <em>TrevoBot</em> com cupom <code>TREVO35</code>, cálculo de frete/parcelas pré-compra.</td><td>Redução de abandono e clareza em pagamentos híbridos (PIX/BTC/Cartão).</td></tr>
          <tr><td><strong>Reuso</strong></td><td>Atomic Design + CSS Tokens (<code>--td-*</code>) com tematização dinâmica por categoria (<code>data-theme="moda"</code> em <code>#F26522</code>).</td><td>Lançamento rápido de novos clientes e campanhas sem reescrever UI.</td></tr>
          <tr><td><strong>Acessibilidade</strong></td><td>Contraste mínimo WCAG AA (4.5:1), toque mínimo 44×44px, foco visível 2px <code>#0083CA</code>.</td><td>Legibilidade mobile em ambientes externos e inclusão digital.</td></tr>
        </tbody>
      </table>
    </div>
    <div class="doc-card">
      <h3>Auditoria: Wireframe (mobile.png) &amp; Protótipos (assets/)</h3>
      <table>
        <thead><tr><th>Achado nos Protótipos</th><th>Correção Padronizada no Design System</th></tr></thead>
        <tbody>
          <tr><td><strong>Contraste Categorias:</strong> Texto branco em <code>#FCAF17</code> (1.96:1) e <code>#00AFAD</code> (2.76:1).</td><td>Aplicado <strong>#003461 (Navy)</strong> sobre tons claros, atingindo <strong>6.41:1</strong> e <strong>4.60:1</strong> (WCAG AA).</td></tr>
          <tr><td><strong>Sobreposição TrevoBot:</strong> Mascote cobre botões <code>ESCOLHER OUTRO ENDEREÇO</code> e <code>EDITAR DADOS</code>.</td><td><code>padding-bottom: 88px</code> obrigatório nos containers roláveis + FAB recolhível em <code>bottom: 72px</code>.</td></tr>
          <tr><td><strong>Semântica de Seleção:</strong> Uso de Checkbox quadrado para escolhas únicas (Seguro, Endereço, Parcela).</td><td>Substituído por <strong>Radio Button</strong> circular; Checkbox reservado a filtros e seleções múltiplas.</td></tr>
          <tr><td><strong>Consistência Microcopy:</strong> "Número Mascado", "RS 394,70", "Parcelas com Juros" sobre 1x–5x.</td><td>Padronizado: "Número Mascarado", "R$ 394,70", "Parcelas sem Juros" (1x–5x) e "com Juros" (6x–11x).</td></tr>
          <tr><td><strong>Desktop vs Mobile:</strong> Ausência de wireframe Desktop e paginação diferenciada.</td><td>Grid Desktop 12 cols (4 produtos/linha), Mega-Header com CEP e <strong>Paginação Numérica</strong> + Modal Avaliação.</td></tr>
        </tbody>
      </table>
    </div>
  </div>
  <div class="doc-card" style="margin-top:5mm;">
    <h3>Índice do Sistema Documentado nas Pranchas Vetoriais (Páginas 4 a 11)</h3>
    <div class="cols-3" style="margin-top:4px;">
      <ul>
        <li><strong>Prancha 01 (Pág. 4):</strong> Logotipo TrevoDigital, Clear Space, Variações, TrevoBot, Paleta de Cores &amp; Matriz WCAG.</li>
        <li><strong>Prancha 02 (Pág. 5):</strong> Tipografia (Georgia + Roboto + Mono), Escala, Espaçamento 4/8pt, Raios, Elevação &amp; Grids.</li>
      </ul>
      <ul>
        <li><strong>Prancha 03 (Pág. 6):</strong> Átomos (Botões, Inputs, Radios, Selos) &amp; Moléculas (Search, Stepper, Chat, Product Card).</li>
        <li><strong>Prancha 04 (Pág. 7):</strong> Organismos (Headers, Buy Box Produto), Modais Sucesso/Erro e <strong>Modal Avaliação Desktop</strong>.</li>
      </ul>
      <ul>
        <li><strong>Prancha 05 (Pág. 8):</strong> Fluxo End-to-End completo das 18 telas + ramificações PIX/BTC/Cartão + Síntese UX.</li>
        <li><strong>Prancha 06 &amp; Pág. 10–11:</strong> Arquitetura Kivy Mobile + FastAPI/Jinja2 Web + JSON Local + Inventário de Telas.</li>
      </ul>
    </div>
  </div>
  <div class="doc-footer">
    <span>Trevo Digital Design System v1.0.0 — Auditoria &amp; Governança</span>
    <span>Página 2 de 11</span>
  </div>
</section>

<!-- PAGE 3: ESPECIFICAÇÃO TÉCNICA DE TOKENS -->
<section class="page doc-page">
  <div class="doc-header">
    <h2>2. Especificação de Tokens: Cores, Tipografia, Temas &amp; CSS Variables</h2>
    <span>DESIGN TOKENS (JSON &amp; CSS CUSTOM PROPERTIES)</span>
  </div>
  <div class="cols-2">
    <div class="doc-card">
      <h3>Tabela Oficial de Design Tokens</h3>
      <table>
        <thead><tr><th>Token CSS</th><th>Valor</th><th>Uso / Contexto</th></tr></thead>
        <tbody>
          <tr><td><code>--td-color-navy</code></td><td><code>#003461</code></td><td>Header padrão, Splash, Login BG, Títulos, Step Ativo, Bolha Bot</td></tr>
          <tr><td><code>--td-color-blue</code></td><td><code>#0083CA</code></td><td>Botão primário (COMPRAR, AVANÇAR), Links, Bordas Outlined</td></tr>
          <tr><td><code>--td-color-teal</code></td><td><code>#00AFAD</code></td><td>Categoria Família e Saúde, ícone PIX, destaques Eco</td></tr>
          <tr><td><code>--td-color-orange</code></td><td><code>#F26522</code></td><td>Categoria Moda e Acessórios, Header contextual Moda, % OFF</td></tr>
          <tr><td><code>--td-color-amber</code></td><td><code>#FCAF17</code></td><td>Categoria Casa e Decoração, Bitcoin, Selo Nível Ouro</td></tr>
          <tr><td><code>--td-color-canvas</code></td><td><code>#E6E7E8</code></td><td>Fundo padrão de vitrine, tela de produto e checkout</td></tr>
          <tr><td><code>--td-color-error</code></td><td><code>#D32F2F</code></td><td>Borda e ícone de erro crítico (ex.: erro pagamento Bitcoin)</td></tr>
          <tr><td><code>--td-font-brand</code></td><td><code>Georgia, serif</code></td><td>Exclusiva para o wordmark TrevoDigital</td></tr>
          <tr><td><code>--td-font-sans</code></td><td><code>Roboto, Inter</code></td><td>Interface completa Mobile e Desktop</td></tr>
          <tr><td><code>--td-space-4</code></td><td><code>16px</code></td><td>Margem lateral padrão Mobile e padding interno de cards</td></tr>
          <tr><td><code>--td-radius-md</code></td><td><code>8px</code></td><td>Cards de produto, banners e painéis de checkout</td></tr>
        </tbody>
      </table>
    </div>
    <div class="doc-card">
      <h3>Tematização Multi-Categoria &amp; SEO Markup</h3>
      <p style="font-size:11px; margin:0 0 6px 0; color:#475569;">
        Um único componente <code>TopAppBar</code> alterna sua identidade cromática via atributo <code>data-theme</code> sem duplicação de CSS:
      </p>
      <pre>:root {{
  --td-theme-header-bg: #003461;
  --td-theme-header-fg: #FFFFFF;
}}
[data-theme="moda"]  {{ --td-theme-header-bg: #F26522; --td-theme-header-fg: #FFFFFF; }}
[data-theme="casa"]  {{ --td-theme-header-bg: #FCAF17; --td-theme-header-fg: #003461; }}
[data-theme="saude"] {{ --td-theme-header-bg: #00AFAD; --td-theme-header-fg: #003461; }}</pre>
      <h3 style="margin-top:10px;">Checklist Obrigatório de SEO Técnico</h3>
      <ul>
        <li><strong>Headings:</strong> Apenas 1 <code>&lt;h1&gt;</code> por página (título do produto ou coleção); seções usam <code>&lt;h2&gt;</code>; cards usam <code>&lt;h3&gt;</code>.</li>
        <li><strong>Structured Data:</strong> Injetar <code>@type: "Product"</code> com <code>AggregateRating</code> (ex.: 4.8 / 95 votos) e <code>Offer</code> (preço + estoque).</li>
        <li><strong>Performance (Fluidez):</strong> Imagens 1:1 com <code>width/height</code> explícitos (CLS = 0), WebP/AVIF e <code>loading="lazy"</code> abaixo da dobra.</li>
        <li><strong>Paginação Desktop:</strong> Links reais <code>&lt;a href="?page=2"&gt;</code> com <code>rel="next/prev"</code> e URL canônica limpa.</li>
      </ul>
    </div>
  </div>
  <div class="doc-footer">
    <span>Trevo Digital Design System v1.0.0 — Especificação Técnica</span>
    <span>Página 3 de 11</span>
  </div>
</section>

<!-- PAGES 4 to 9: THE 6 VECTOR ARTBOARDS -->
{"".join(f'<section class="page board-page">{s}</section>' for s in svgs)}

<!-- PAGE 10: ARQUITETURA TÉCNICA DETALHADA (KIVY + FASTAPI/JINJA2 + JSON) -->
<section class="page doc-page">
  <div class="doc-header">
    <h2>3. Especificação da Arquitetura Técnica (Kivy Mobile + FastAPI/Jinja2 + JSON Local)</h2>
    <span>STACK 100% PYTHON • ZERO BANCO EXTERNO • ZERO MARKDOWN</span>
  </div>
  <div class="cols-2">
    <div class="doc-card">
      <h3>Camadas, Responsabilidades e Reuso</h3>
      <table>
        <thead><tr><th>Módulo</th><th>Tecnologia</th><th>Responsabilidade Principal</th></tr></thead>
        <tbody>
          <tr><td><code>core/</code></td><td>Python 3.12 (Dataclasses)</td><td>Modelos (Product, Order, Cart, Review), cálculo de voucher <code>TREVO35</code> (35%), seguro (5%/3%/0%), parcelas e frete CEP.</td></tr>
          <tr><td><code>data/</code></td><td>JSON Local (<code>store.json</code>)</td><td><code>LocalJsonRepository</code> com seed automático (<code>seed.json</code>) e escrita atômica (<code>os.replace</code>) sem servidor de banco.</td></tr>
          <tr><td><code>mobile_kivy/</code></td><td>Kivy puro (<code>.kv</code>)</td><td>App Mobile offline-first com <code>ThemeManager</code> lendo <code>design-tokens.json</code>, <code>ScreenManager</code> e widgets reutilizáveis.</td></tr>
          <tr><td><code>web_desktop/</code></td><td>FastAPI + Jinja2 + CSS</td><td>Front-end Desktop SSR consumindo <code>tokens.css</code>, SEO completo (JSON-LD + Paginação <code>?page=N</code>) e Modal de Avaliação.</td></tr>
        </tbody>
      </table>
      <h3 style="margin-top:10px;">Por que Kivy Puro (.kv) + FastAPI/Jinja2 + JSON?</h3>
      <ul>
        <li><strong>Fidelidade Visual Total:</strong> Kivy puro estilizado via <code>canvas.before</code> reproduz exatamente as bordas, sombras, cores e tipografia do Design System sem conflitos com estilos Material genéricos.</li>
        <li><strong>SEO Real no Desktop:</strong> Templates Jinja2 entregam HTML semântico indexável (<code>&lt;h1&gt;</code>, <code>&lt;h2&gt;</code>, <code>&lt;h3&gt;</code>, <code>rel="next/prev"</code> e Schema.org) consumindo o mesmo <code>core/</code> Python.</li>
        <li><strong>Zero Infraestrutura de Banco:</strong> Persistência local em JSON funciona offline no Android e instantaneamente no Desktop sem instalar SGBD.</li>
      </ul>
    </div>
    <div class="doc-card">
      <h3>Rotas Web Desktop (FastAPI) &amp; Telas Kivy (ScreenManager)</h3>
      <table>
        <thead><tr><th>Fluxo</th><th>Tela Kivy (.kv)</th><th>Rota FastAPI (SSR)</th></tr></thead>
        <tbody>
          <tr><td>Entrada / Auth</td><td><code>SplashScreen</code> / <code>LoginScreen</code></td><td><code>GET /login</code> • <code>POST /auth</code></td></tr>
          <tr><td>Vitrine / Tema</td><td><code>HomeScreen</code> (2-col + Load More)</td><td><code>GET /?page=1&amp;theme=moda</code> (4-col)</td></tr>
          <tr><td>Produto (Dif. 1)</td><td><code>ProductDetailScreen</code></td><td><code>GET /produto/{{slug}}</code> (2-col Sticky)</td></tr>
          <tr><td>Checkout 1–4</td><td><code>VoucherBot</code>, <code>Seguro</code>, <code>Endereco</code>, <code>Data</code>, <code>Pagto</code></td><td><code>GET/POST /checkout/etapa/{{1..4}}</code></td></tr>
          <tr><td>Checkout 5–6</td><td><code>PixScreen</code>, <code>BtcScreen</code>, <code>CardScreen</code>, <code>Summary</code></td><td><code>GET/POST /checkout/pagamento</code></td></tr>
          <tr><td>Pós-Compra (Dif. 2)</td><td><code>SuccessModal</code> / <code>ErrorModal</code></td><td><code>POST /pedido/confirmar</code> • <strong>Modal Avaliação</strong></td></tr>
        </tbody>
      </table>
      <h3 style="margin-top:10px;">Contrato de Persistência Atômica (LocalJsonRepository)</h3>
      <pre>class LocalJsonRepository:
    def _write_atomic(self, payload: dict) -&gt; None:
        tmp = self.store_path.with_suffix(".tmp")
        tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, self.store_path)  # Operação atômica POSIX / Windows</pre>
    </div>
  </div>
  <div class="doc-footer">
    <span>Trevo Digital Design System v1.0.0 — Arquitetura Técnica</span>
    <span>Página 10 de 11</span>
  </div>
</section>

<!-- PAGE 11: INVENTÁRIO COMPLETO DE TELAS & ENTREGÁVEIS -->
<section class="page doc-page">
  <div class="doc-header">
    <h2>4. Inventário Completo de Telas (18 Protótipos + Web Desktop) &amp; Entregáveis</h2>
    <span>RASTREABILIDADE COMPLETA DO PROJETO</span>
  </div>
  <div class="cols-2">
    <div class="doc-card">
      <h3>Mapeamento de Telas Prototipadas</h3>
      <table>
        <thead><tr><th>Arquivo / Tela</th><th>Etapa</th><th>Componentes Principais</th></tr></thead>
        <tbody>
          <tr><td><code>Splash Screen.png</code></td><td>Entrada</td><td>Fundo #003461 + Símbolo Trevo</td></tr>
          <tr><td><code>login.png / Digitar Senha.png</code></td><td>Auth</td><td>Wordmark, Inputs Email/Senha, Social Auth, Biometria</td></tr>
          <tr><td><code>Tela Inicial.png</code></td><td>Home</td><td>Header Navy, Busca, Banners, 4 Categorias, Grids 2-col</td></tr>
          <tr><td><code>Grupo Moda e Acessórios.png</code></td><td>Catálogo</td><td>Header dinâmico #F26522 (<code>data-theme="moda"</code>)</td></tr>
          <tr><td><code>Tela de Produto.png</code></td><td>Diferencial 1</td><td>PalmierVert Ouro, Galeria, Parcelas, CEP, Specs, Feedback</td></tr>
          <tr><td><code>cONVERSA COM O ROBO.png</code></td><td>Checkout 1</td><td>Stepper 1/6, Voucher, TrevoBot Chat (<code>TREVO35</code>)</td></tr>
          <tr><td><code>Escolha de Seguro.png</code></td><td>Checkout 1</td><td>Stepper 1/6, 3 opções de Seguro (5%, 3%, 0%)</td></tr>
          <tr><td><code>Escolha de Endereço.png</code></td><td>Checkout 2</td><td>Stepper 2/6, Voucher aplicado, Endereço + Troca</td></tr>
          <tr><td><code>Escolha de Data.png</code></td><td>Checkout 3</td><td>Stepper 3/6, Data prevista + Agendamento</td></tr>
        </tbody>
      </table>
    </div>
    <div class="doc-card">
      <h3>Mapeamento (Continuação) &amp; Arquivos Gerados</h3>
      <table>
        <thead><tr><th>Arquivo / Tela</th><th>Etapa</th><th>Componentes Principais</th></tr></thead>
        <tbody>
          <tr><td><code>Escolha Forma de Pagamento.png</code></td><td>Checkout 4</td><td>PIX, Bitcoin, Boleto, Transferência, 5 Bandeiras + Novo</td></tr>
          <tr><td><code>PIX.png / BITCOIN.png</code></td><td>Checkout 5</td><td>PIX Copia e Cola BCB / Conversor BTC em tempo real</td></tr>
          <tr><td><code>CARTÃO DE CRÉTIDO.png</code></td><td>Checkout 5</td><td>Dados do cartão + Parcelamento 1x–5x s/juros e 6x–11x</td></tr>
          <tr><td><code>Resumo da Compra.png / Fluxo Alt.</code></td><td>Checkout 6</td><td>Resumo financeiro, Forma selecionada, Produto, Entrega</td></tr>
          <tr><td><code>Confirmação da Compra.png</code></td><td>Pós-Compra</td><td>Modal de Sucesso (#0083CA)</td></tr>
          <tr><td><code>Fluxo Alternativo (Erro).png</code></td><td>Erro</td><td>Modal Erro Bitcoin (#D32F2F) + Retry</td></tr>
          <tr><td><strong>Desktop Home + Avaliação</strong></td><td>Web / Dif. 2</td><td>Grid 12 cols, Paginação SEO + Modal de Avaliação 5★</td></tr>
        </tbody>
      </table>
      <h3 style="margin-top:8px;">Arquivos Oficiais no Repositório (Zero Markdown)</h3>
      <ul>
        <li><code>design-system/tokens/design-tokens.json</code> e <code>tokens.css</code> — Tokens prontos para Kivy e Web.</li>
        <li><code>design-system/svg/01..06.svg</code> + <code>trevo-digital-design-system-completo.svg</code> — Vetores editáveis.</li>
        <li><code>design-system/pdf/Trevo-Digital-Design-System-Documentacao-Completa.pdf</code> + <code>Trevo-Digital-Arquitetura-Tecnica-Kivy-Web-JSON.pdf</code> + <code>pranchas/*.pdf</code>.</li>
        <li><code>design-system/scripts/build_assets.py</code> — Gerador automatizado de SVG e PDF.</li>
      </ul>
    </div>
  </div>
  <div class="doc-footer">
    <span>Trevo Digital Design System v1.0.0 — Fim da Documentação</span>
    <span>Página 11 de 11</span>
  </div>
</section>

</body>
</html>
"""


def build_architecture_manual_html(board_06_svg: str) -> str:
    logo_svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="110" height="110" viewBox="0 0 110 110">{svg_defs()}{clover_symbol(5, 5, 1.0)}</svg>"""
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8"/>
  <title>Trevo Digital — Arquitetura Técnica (Kivy + FastAPI/Jinja2 + JSON Local)</title>
  <style>
    @page {{ size: A4 landscape; margin: 0; }}
    * {{ box-sizing: border-box; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
    html, body {{ margin: 0; padding: 0; font-family: {FONT_SANS}; color: #2D3136; background: #FFFFFF; }}
    .page {{ width: 297mm; height: 210mm; position: relative; overflow: hidden; page-break-after: always; }}
    .page:last-child {{ page-break-after: auto; }}
    .board-page svg {{ display: block; width: 297mm; height: 210mm; }}
    .cover {{ background: #003461; color: #FFFFFF; padding: 22mm 24mm; display: flex; flex-direction: column; justify-content: space-between; }}
    .cover-top {{ display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid rgba(255,255,255,0.16); padding-bottom: 8mm; }}
    .pill {{ background: rgba(0, 175, 173, 0.2); border: 1px solid #00AFAD; color: #00AFAD; padding: 5px 14px; border-radius: 999px; font-size: 11px; font-weight: 700; letter-spacing: 1px; text-transform: uppercase; }}
    .cover-hero {{ display: flex; align-items: center; gap: 18mm; }}
    .cover-brand {{ font-family: {FONT_BRAND}; font-size: 46px; margin: 0 0 6px 0; }}
    .cover-sub {{ font-size: 24px; font-weight: 700; color: #00AFAD; margin: 0 0 12px 0; }}
    .cover-desc {{ font-size: 14px; line-height: 1.6; color: #CBD5E1; max-width: 175mm; }}
    .cover-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 7mm; }}
    .cover-box {{ background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.14); border-top: 3px solid #0083CA; border-radius: 8px; padding: 6mm; }}
    .cover-box h4 {{ margin: 0 0 5px 0; font-size: 14px; color: #FFFFFF; }}
    .cover-box p {{ margin: 0; font-size: 11.5px; line-height: 1.45; color: #CBD5E1; }}
    .cover-footer {{ display: flex; justify-content: space-between; font-size: 11px; color: #94A3B8; border-top: 1px solid rgba(255,255,255,0.16); padding-top: 5mm; }}
    .doc-page {{ padding: 13mm 16mm; background: #F4F6F8; }}
    .doc-header {{ display: flex; justify-content: space-between; align-items: center; border-bottom: 2px solid #003461; padding-bottom: 4mm; margin-bottom: 6mm; }}
    .doc-header h2 {{ margin: 0; font-size: 19px; color: #003461; }}
    .doc-header span {{ font-size: 11px; font-weight: 700; color: #0083CA; letter-spacing: 0.8px; }}
    .cols-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 7mm; }}
    .doc-card {{ background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 8px; padding: 5mm 6mm; box-shadow: 0 2px 6px rgba(0,52,97,0.06); }}
    .doc-card h3 {{ margin: 0 0 8px 0; font-size: 13.5px; color: #003461; border-bottom: 1px solid #E2E8F0; padding-bottom: 4px; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 10.5px; }}
    th {{ background: #003461; color: #FFFFFF; text-align: left; padding: 5px 7px; font-weight: 700; }}
    td {{ padding: 5px 7px; border-bottom: 1px solid #E2E8F0; vertical-align: top; }}
    tr:nth-child(even) td {{ background: #F8FAFC; }}
    code {{ font-family: {FONT_MONO}; font-size: 10px; background: #EBF5FC; color: #003461; padding: 1px 4px; border-radius: 3px; }}
    ul {{ margin: 4px 0 0 16px; padding: 0; font-size: 11px; line-height: 1.5; }}
    li {{ margin-bottom: 4px; }}
    pre {{ background: #0F172A; color: #E2E8F0; padding: 8px 10px; border-radius: 6px; font-family: {FONT_MONO}; font-size: 9.5px; line-height: 1.45; margin: 4px 0 0 0; overflow: hidden; }}
    .doc-footer {{ position: absolute; bottom: 8mm; left: 16mm; right: 16mm; display: flex; justify-content: space-between; font-size: 10px; color: #64748B; border-top: 1px solid #CBD5E1; padding-top: 3mm; }}
  </style>
</head>
<body>
<section class="page cover">
  <div class="cover-top">
    <div style="font-size:12px; font-weight:700; letter-spacing:1.2px; color:#CBD5E1;">TREVO DIGITAL • ARQUITETURA DE SOFTWARE</div>
    <div class="pill">100% Python • Zero Banco Externo • Zero Markdown</div>
  </div>
  <div class="cover-hero">
    <div>{logo_svg}</div>
    <div>
      <h1 class="cover-brand">Arquitetura Unificada</h1>
      <div class="cover-sub">Kivy Mobile (.kv) + FastAPI/Jinja2 Web + JSON Local</div>
      <p class="cover-desc">
        Especificação técnica completa para execução offline-first no Mobile (Android/iOS/Desktop via Kivy puro)
        e renderização Web Desktop orientada a SEO (FastAPI + Jinja2 + tokens.css), compartilhando um único núcleo
        de regras de negócio (<code>core/</code>) e persistência local em arquivo JSON (<code>data/store.json</code>).
      </p>
    </div>
  </div>
  <div class="cover-grid">
    <div class="cover-box" style="border-top-color:#0083CA;">
      <h4>Mobile: Kivy Puro (.kv)</h4>
      <p>Widgets customizados lendo <code>design-tokens.json</code> com <code>ThemeManager</code> e suporte completo a temas por categoria.</p>
    </div>
    <div class="cover-box" style="border-top-color:#00AFAD;">
      <h4>Web Desktop: FastAPI + Jinja2</h4>
      <p>SSR com SEO real, Grid 12 colunas (4 produtos/linha), Paginação numérica <code>?page=N</code> e Modal de Avaliação Desktop.</p>
    </div>
    <div class="cover-box" style="border-top-color:#FCAF17;">
      <h4>Persistência: JSON Local</h4>
      <p>Zero servidor de banco de dados. Escrita atômica com <code>seed.json</code> inicial e portabilidade total entre Mobile e Web.</p>
    </div>
  </div>
  <div class="cover-footer">
    <span>Trevo Digital Design System &amp; Arquitetura v1.0.0</span>
    <span>Página 1 de 3</span>
  </div>
</section>

<section class="page doc-page">
  <div class="doc-header">
    <h2>Especificação de Módulos, Contratos JSON, Rotas &amp; Telas Kivy</h2>
    <span>REUSO DE REGRAS (core/) • ZERO SGBD EXTERNO</span>
  </div>
  <div class="cols-2">
    <div class="doc-card">
      <h3>Módulos Compartilhados (core/ &amp; data/)</h3>
      <table>
        <thead><tr><th>Arquivo</th><th>Responsabilidade</th></tr></thead>
        <tbody>
          <tr><td><code>core/models.py</code></td><td>Entidades: Product, User, Address, Card, Cart, Order, Review.</td></tr>
          <tr><td><code>core/pricing.py</code></td><td>Desconto <code>TREVO35</code> (35%), Seguro (5%/3%/0%), Parcelas 1x–5x s/ juros e 6x–11x c/ juros, taxa BTC.</td></tr>
          <tr><td><code>core/shipping.py</code></td><td>Cálculo de frete por faixa de CEP e previsão de entrega.</td></tr>
          <tr><td><code>core/trevobot.py</code></td><td>Respostas do assistente virtual e liberação do voucher <code>TREVO35</code>.</td></tr>
          <tr><td><code>data/repository.py</code></td><td><code>LocalJsonRepository</code>: leitura, cache, seed automático e gravação atômica em <code>store.json</code>.</td></tr>
        </tbody>
      </table>
      <h3 style="margin-top:10px;">Boas Práticas Mobile Kivy (.kv)</h3>
      <ul>
        <li><code>ThemeManager</code> converte hex do <code>design-tokens.json</code> em tuplas RGBA no boot.</li>
        <li>Uso de <code>dp()</code> e <code>sp()</code> em todas as dimensões para adaptação multi-DPI.</li>
        <li>Padding inferior de <code>dp(88)</code> nas telas com rolagem para preservar a zona segura do <code>TrevoBot</code>.</li>
      </ul>
    </div>
    <div class="doc-card">
      <h3>Mapeamento Unificado: Telas Kivy ↔ Rotas FastAPI</h3>
      <table>
        <thead><tr><th>Fluxo</th><th>Tela Kivy (mobile_kivy/)</th><th>Rota FastAPI (web_desktop/)</th></tr></thead>
        <tbody>
          <tr><td>Login</td><td><code>LoginScreen</code></td><td><code>GET /login</code> • <code>POST /auth/login</code></td></tr>
          <tr><td>Catálogo</td><td><code>HomeScreen</code> (2-col)</td><td><code>GET /?page=1&amp;cat=moda</code> (4-col + Paginação)</td></tr>
          <tr><td>Produto (Dif. 1)</td><td><code>ProductDetailScreen</code></td><td><code>GET /produto/{{id}}</code> (2-col Sticky + JSON-LD)</td></tr>
          <tr><td>Checkout 1–4</td><td><code>CheckoutVoucherBot</code>..<code>PaymentMethod</code></td><td><code>GET/POST /checkout/step/{{1..4}}</code></td></tr>
          <tr><td>Checkout 5–6</td><td><code>Pix</code> / <code>Bitcoin</code> / <code>Card</code> / <code>Summary</code></td><td><code>GET/POST /checkout/pay</code> • <code>/checkout/summary</code></td></tr>
          <tr><td>Avaliação (Dif. 2)</td><td><code>ReviewDialog</code></td><td><code>POST /produto/{{id}}/avaliar</code> (Modal Desktop)</td></tr>
        </tbody>
      </table>
      <h3 style="margin-top:10px;">Execução Local Simplificada (Sem Banco/Node)</h3>
      <pre># Mobile Kivy (Desktop preview ou Android via Buildozer)
python -m mobile_kivy.main

# Web Desktop SEO (FastAPI + Jinja2 + tokens.css)
uvicorn web_desktop.app:app --reload --port 8000</pre>
    </div>
  </div>
  <div class="doc-footer">
    <span>Trevo Digital — Especificação Técnica Kivy + FastAPI + JSON</span>
    <span>Página 2 de 3</span>
  </div>
</section>

<section class="page board-page">{board_06_svg}</section>
</body>
</html>
"""


def main() -> int:
    SVG_DIR.mkdir(parents=True, exist_ok=True)
    PDF_DIR.mkdir(parents=True, exist_ok=True)
    PDF_BOARDS_DIR.mkdir(parents=True, exist_ok=True)

    boards = [
        ("01-fundamentos-cores-e-marca", "Prancha 01 — Fundamentos: Cores e Marca", build_board_01()),
        ("02-tipografia-grid-e-espacamento", "Prancha 02 — Tipografia, Grid e Espaçamento", build_board_02()),
        ("03-componentes-atomos-e-moleculas", "Prancha 03 — Componentes: Átomos e Moléculas", build_board_03()),
        ("04-componentes-organismos-e-modais", "Prancha 04 — Organismos, Temas e Modais", build_board_04()),
        ("05-arquitetura-fluxo-e-telas", "Prancha 05 — Arquitetura de Fluxo e Telas", build_board_05()),
        ("06-arquitetura-software-kivy-web-json", "Prancha 06 — Arquitetura Kivy + FastAPI + JSON Local", build_board_06()),
    ]

    inner_svgs = []
    for slug, _, svg_text in boards:
        out_svg = SVG_DIR / f"{slug}.svg"
        out_svg.write_text(svg_text, encoding="utf-8")
        print(f"[SVG] Generated {out_svg.relative_to(ROOT)}")
        inner_svgs.append(extract_inner_svg(svg_text))

    master_svg = build_master_svg(inner_svgs)
    master_path = SVG_DIR / "trevo-digital-design-system-completo.svg"
    master_path.write_text(master_svg, encoding="utf-8")
    print(f"[SVG] Generated {master_path.relative_to(ROOT)}")

    browser = find_browser()
    print(f"[PDF] Using headless browser: {browser}")

    with tempfile.TemporaryDirectory() as tmp_dir_str:
        tmp_dir = Path(tmp_dir_str)
        for slug, title, svg_text in boards:
            tmp_html = tmp_dir / f"{slug}.html"
            tmp_html.write_text(build_board_pdf_html(svg_text, title), encoding="utf-8")
            out_pdf = PDF_BOARDS_DIR / f"{slug}.pdf"
            render_pdf(browser, tmp_html, out_pdf)
            print(f"[PDF] Generated {out_pdf.relative_to(ROOT)}")

        manual_html = tmp_dir / "manual-completo.html"
        manual_html.write_text(build_complete_manual_html([s for _, _, s in boards]), encoding="utf-8")
        manual_pdf = PDF_DIR / "Trevo-Digital-Design-System-Documentacao-Completa.pdf"
        render_pdf(browser, manual_html, manual_pdf)
        print(f"[PDF] Generated {manual_pdf.relative_to(ROOT)}")

        arch_html = tmp_dir / "arquitetura-tecnica.html"
        arch_html.write_text(build_architecture_manual_html(boards[-1][2]), encoding="utf-8")
        arch_pdf = PDF_DIR / "Trevo-Digital-Arquitetura-Tecnica-Kivy-Web-JSON.pdf"
        render_pdf(browser, arch_html, arch_pdf)
        print(f"[PDF] Generated {arch_pdf.relative_to(ROOT)}")

    old_tmp = ROOT / "design-system" / ".tmp_html"
    if old_tmp.exists():
        shutil.rmtree(old_tmp, ignore_errors=True)
    print("[DONE] All SVG and PDF assets generated successfully.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
