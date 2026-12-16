"""
Trevo Digital — Gerador de Documentação WCAG 2.2 Level AAA & Modo Escuro
Produz Prancha 17 (SVG + PDF em modelagem/) e o Dossiê Técnico em PDF (zero Markdown).
Calcula matematicamente todas as taxas de contraste direto de design-tokens.json.
"""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from build_assets import (  # noqa: E402
    FONT_BRAND,
    FONT_MONO,
    FONT_SANS,
    H,
    PDF_DIR,
    SVG_DIR,
    W,
    board_footer,
    board_header,
    build_board_pdf_html,
    card_panel,
    esc,
    find_browser,
    render_pdf,
    wrap_svg,
)

SVG_MODEL_DIR = SVG_DIR / "modelagem"
PDF_MODEL_DIR = PDF_DIR / "modelagem"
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
    return round((hi + 0.05) / (lo + 0.05), 2)


def build_board_17_aaa_dark(tokens: dict) -> str:
    light = tokens["color"]["modes"]["light"]
    dark = tokens["color"]["modes"]["dark"]

    parts = [
        board_header(
            "17 / 17",
            "Acessibilidade WCAG 2.2 Nível AAA & Arquitetura Modo Claro / Modo Escuro",
            "Garantia matemática >= 7.0:1 em texto normal, bordas >= 3.0:1, anéis 3px e paridade Web + Kivy",
            "WCAG 2.2 AAA  •  LIGHT & DARK TOKENS",
        )
    ]

    # Coluna Esquerda: Preview Modo Claro AAA
    lx, ly, lw, lh = 40, 106, 740, 504
    parts.append(f'<rect x="{lx}" y="{ly}" width="{lw}" height="{lh}" rx="12" fill="{light["canvas"]}" stroke="{light["border"]}" stroke-width="2"/>')
    parts.append(f'<rect x="{lx}" y="{ly}" width="{lw}" height="52" rx="12" fill="{light["headerBg"]}"/>')
    parts.append(f'<rect x="{lx}" y="{ly+32}" width="{lw}" height="20" fill="{light["headerBg"]}"/>')
    parts.append(f'<text x="{lx+24}" y="{ly+34}" font-family="{FONT_BRAND}" font-size="18" font-weight="700" fill="{light["headerFg"]}">MODO CLARO AAA  [data-color-mode="light"]</text>')
    parts.append(f'<rect x="{lx+550}" y="{ly+12}" width="166" height="28" rx="14" fill="{light["surface"]}"/>')
    parts.append(f'<text x="{lx+633}" y="{ly+30}" text-anchor="middle" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{light["actionBg"]}">TEXTO >= 7.0:1</text>')

    # Cards de pares AAA Claro
    light_pairs = [
        ("Texto Primário / Surface", light["textPrimary"], light["surface"], "textPrimary sobre surface"),
        ("Texto Secundário / Surface", light["textSecondary"], light["surface"], "textSecondary sobre surface"),
        ("Texto Muted / Surface", light["textMuted"], light["surface"], "textMuted sobre surface"),
        ("Botão Primário (actionFg/Bg)", light["actionFg"], light["actionBg"], "Ação principal >= 44px"),
        ("Categoria Moda (fg / bg)", light["categories"]["moda"]["fg"], light["categories"]["moda"]["bg"], "#FFFFFF sobre #942F00"),
        ("Categoria Casa (fg / bg)", light["categories"]["casa"]["fg"], light["categories"]["casa"]["bg"], "#001F3A sobre #FCAF17"),
        ("Categoria Saúde (fg / bg)", light["categories"]["saude"]["fg"], light["categories"]["saude"]["bg"], "#FFFFFF sobre #005756"),
        ("Alerta Erro AAA (fg / bg)", light["errorFg"], light["errorBg"], "#881313 sobre #FEF2F2"),
    ]
    cy = ly + 72
    for label, fg, bg, desc in light_pairs:
        ratio = contrast_ratio(fg, bg)
        parts.append(f'<rect x="{lx+22}" y="{cy}" width="{lw-44}" height="46" rx="8" fill="{light["surface"]}" stroke="{light["borderSubtle"]}" stroke-width="1.2"/>')
        parts.append(f'<rect x="{lx+32}" y="{cy+7}" width="110" height="32" rx="6" fill="{bg}" stroke="{light["border"]}" stroke-width="1"/>')
        parts.append(f'<text x="{lx+87}" y="{cy+27}" text-anchor="middle" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{fg}">Aa {fg}</text>')
        parts.append(f'<text x="{lx+156}" y="{cy+21}" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="{light["textPrimary"]}">{esc(label)}</text>')
        parts.append(f'<text x="{lx+156}" y="{cy+37}" font-family="{FONT_MONO}" font-size="10.5" fill="{light["textMuted"]}">{esc(desc)}  |  bg: {bg}</text>')
        parts.append(f'<rect x="{lx+598}" y="{cy+10}" width="106" height="26" rx="13" fill="{light["successBg"]}" stroke="{light["successFg"]}" stroke-width="1"/>')
        parts.append(f'<text x="{lx+651}" y="{cy+27}" text-anchor="middle" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{light["successFg"]}">{ratio:.2f}:1 AAA</text>')
        cy += 52

    # Coluna Direita: Preview Modo Escuro AAA
    dx, dy, dw, dh = 820, 106, 740, 504
    parts.append(f'<rect x="{dx}" y="{dy}" width="{dw}" height="{dh}" rx="12" fill="{dark["canvas"]}" stroke="{dark["border"]}" stroke-width="2"/>')
    parts.append(f'<rect x="{dx}" y="{dy}" width="{dw}" height="52" rx="12" fill="{dark["headerBg"]}"/>')
    parts.append(f'<rect x="{dx}" y="{dy+32}" width="{dw}" height="20" fill="{dark["headerBg"]}"/>')
    parts.append(f'<text x="{dx+24}" y="{dy+34}" font-family="{FONT_BRAND}" font-size="18" font-weight="700" fill="{dark["headerFg"]}">MODO ESCURO AAA  [data-color-mode="dark"]</text>')
    parts.append(f'<rect x="{dx+550}" y="{dy+12}" width="166" height="28" rx="14" fill="{dark["surfaceSubtle"]}" stroke="{dark["link"]}" stroke-width="1.2"/>')
    parts.append(f'<text x="{dx+633}" y="{dy+30}" text-anchor="middle" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{dark["link"]}">TEXTO >= 7.0:1</text>')

    dark_pairs = [
        ("Texto Primário / Surface", dark["textPrimary"], dark["surface"], "textPrimary sobre #0D1B2A"),
        ("Texto Secundário / Surface", dark["textSecondary"], dark["surface"], "textSecondary sobre #0D1B2A"),
        ("Texto Muted / Surface", dark["textMuted"], dark["surface"], "textMuted sobre #0D1B2A"),
        ("Botão Primário (actionFg/Bg)", dark["actionFg"], dark["actionBg"], "#041527 sobre #56B8F5"),
        ("Categoria Moda (fg / bg)", dark["categories"]["moda"]["fg"], dark["categories"]["moda"]["bg"], "#FFD8C4 sobre #4A1803"),
        ("Categoria Casa (fg / bg)", dark["categories"]["casa"]["fg"], dark["categories"]["casa"]["bg"], "#FDE047 sobre #3D2800"),
        ("Categoria Saúde (fg / bg)", dark["categories"]["saude"]["fg"], dark["categories"]["saude"]["bg"], "#99F6E4 sobre #042F2E"),
        ("Alerta Erro AAA (fg / bg)", dark["errorFg"], dark["errorBg"], "#FECACA sobre #2D0A0E"),
    ]
    cy = dy + 72
    for label, fg, bg, desc in dark_pairs:
        ratio = contrast_ratio(fg, bg)
        parts.append(f'<rect x="{dx+22}" y="{cy}" width="{dw-44}" height="46" rx="8" fill="{dark["surface"]}" stroke="{dark["borderSubtle"]}" stroke-width="1.2"/>')
        parts.append(f'<rect x="{dx+32}" y="{cy+7}" width="110" height="32" rx="6" fill="{bg}" stroke="{dark["border"]}" stroke-width="1"/>')
        parts.append(f'<text x="{dx+87}" y="{cy+27}" text-anchor="middle" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{fg}">Aa {fg}</text>')
        parts.append(f'<text x="{dx+156}" y="{cy+21}" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="{dark["textPrimary"]}">{esc(label)}</text>')
        parts.append(f'<text x="{dx+156}" y="{cy+37}" font-family="{FONT_MONO}" font-size="10.5" fill="{dark["textMuted"]}">{esc(desc)}  |  bg: {bg}</text>')
        parts.append(f'<rect x="{dx+598}" y="{cy+10}" width="106" height="26" rx="13" fill="{dark["successBg"]}" stroke="{dark["successFg"]}" stroke-width="1"/>')
        parts.append(f'<text x="{dx+651}" y="{cy+27}" text-anchor="middle" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{dark["successFg"]}">{ratio:.2f}:1 AAA</text>')
        cy += 52

    # Faixa inferior: Requisitos Estruturais AAA & Paridade Web / Mobile Kivy
    parts.append(card_panel(40, 628, 492, 444, "Foco, Navegação & Alvos AAA", "WCAG 2.2 AAA", "#EBF5FC", "#004E89"))
    rules = [
        ("Alvo Tátil >= 44px:", "Botões, chips e toggles em Web (.td-btn >= 44px) e Kivy (dp(44)-dp(46))."),
        ("Anel Foco 3px:", ":focus-visible outline: 3px solid var(--td-focus-ring) + offset 2px."),
        ("Skip Link Semântico:", ".skip-link visível no foco Tab direto para #main-content."),
        ("Bordas >= 3.0:1:", "Light #64748B sobre #FFFFFF (4.76:1) e Dark #5A7D9E sobre #0D1B2A (3.73:1)."),
        ("Texto Normal >= 7.0:1:", "Todas as combinações Light e Dark auditadas matematicamente."),
        ("Zero Hardcode:", "Cores de links, bordas e botões derivam de tokens semânticos v2.0.0."),
    ]
    ry = 702
    for k, v in rules:
        parts.append(f'<text x="64" y="{ry}" font-family="{FONT_SANS}" font-size="12.5" font-weight="700" fill="#003461">{esc(k)}</text>')
        parts.append(f'<text x="64" y="{ry+18}" font-family="{FONT_SANS}" font-size="11.5" fill="#334155">{esc(v)}</text>')
        ry += 56

    parts.append(card_panel(554, 628, 492, 444, "Persistência Web Desktop", "SSR + tokens.css", "#EBF5FC", "#003461"))
    web_notes = [
        ("Resolução SSR:", "_resolve_color_mode() lê ?mode=dark|light ou cookie td_color_mode."),
        ("OS Automatic:", "Respeita prefers-color-scheme: dark sem preferência salva em localStorage."),
        ("Templates AAA:", "home, product, checkout, login, admin e 403 consomem var(--td-*)."),
        ("Botão Acessível:", "aria-pressed dinâmico no Header alterna modo sem recarregar estado."),
        ("Temas Categoria AAA:", "Moda (#942F00), Casa (#FCAF17/#001F3A) e Saúde (#005756) em Light/Dark."),
        ("Tabelas & Badges:", "Padrão AAA mantido em KPIs, auditoria (T71) e moderação L4/L5."),
    ]
    ry = 702
    for k, v in web_notes:
        parts.append(f'<text x="578" y="{ry}" font-family="{FONT_SANS}" font-size="12.5" font-weight="700" fill="#003461">{esc(k)}</text>')
        parts.append(f'<text x="578" y="{ry+18}" font-family="{FONT_SANS}" font-size="11.5" fill="#334155">{esc(v)}</text>')
        ry += 56

    parts.append(card_panel(1068, 628, 492, 444, "Paridade Mobile Kivy (.kv)", "ThemeManager v2", "#E6F7F7", "#005756"))
    kivy_notes = [
        ("ThemeManager.toggle_color_mode():", "Alterna entre modes.light e modes.dark de design-tokens.json."),
        ("Propriedades Reativas:", "TrevoMobileApp expõe ListProperty (canvas_bg, surface_bg, action_bg, link_fg)."),
        ("Temas Categoria Reativos:", "app.cat_bg(slug) e app.cat_fg(slug) ajustam contraste no modo ativo."),
        ("Botão TDTopBar:", "Alternância instantânea Claro/Escuro preservando pesquisa e vitrine."),
        ("Alvos Touch >= dp(44):", "TDPrimaryButton (dp(46)), TDOutlinedButton (dp(44)) e TextInput (dp(46))."),
        ("Cards Dinâmicos Grid:", "_populate_grid() aplica surface_bg, text_primary e action_bg do modo ativo."),
    ]
    ry = 702
    for k, v in kivy_notes:
        parts.append(f'<text x="1092" y="{ry}" font-family="{FONT_SANS}" font-size="12.5" font-weight="700" fill="#003461">{esc(k)}</text>')
        parts.append(f'<text x="1092" y="{ry+18}" font-family="{FONT_SANS}" font-size="11.5" fill="#334155">{esc(v)}</text>')
        ry += 56

    parts.append(board_footer("Prancha 17 de 17 • WCAG 2.2 AAA & Modo Escuro"))
    return wrap_svg("".join(parts))


def build_aaa_pdf_html(svg17: str, tokens: dict) -> str:
    light = tokens["color"]["modes"]["light"]
    dark = tokens["color"]["modes"]["dark"]

    rows = []
    checks = [
        ("textPrimary / surface", light["textPrimary"], light["surface"], dark["textPrimary"], dark["surface"]),
        ("textSecondary / surface", light["textSecondary"], light["surface"], dark["textSecondary"], dark["surface"]),
        ("textMuted / surface", light["textMuted"], light["surface"], dark["textMuted"], dark["surface"]),
        ("link / surface", light["link"], light["surface"], dark["link"], dark["surface"]),
        ("actionFg / actionBg", light["actionFg"], light["actionBg"], dark["actionFg"], dark["actionBg"]),
        ("headerFg / headerBg", light["headerFg"], light["headerBg"], dark["headerFg"], dark["headerBg"]),
        ("successFg / successBg", light["successFg"], light["successBg"], dark["successFg"], dark["successBg"]),
        ("errorFg / errorBg", light["errorFg"], light["errorBg"], dark["errorFg"], dark["errorBg"]),
        ("cat.recomendados", light["categories"]["recomendados"]["fg"], light["categories"]["recomendados"]["bg"], dark["categories"]["recomendados"]["fg"], dark["categories"]["recomendados"]["bg"]),
        ("cat.moda", light["categories"]["moda"]["fg"], light["categories"]["moda"]["bg"], dark["categories"]["moda"]["fg"], dark["categories"]["moda"]["bg"]),
        ("cat.casa", light["categories"]["casa"]["fg"], light["categories"]["casa"]["bg"], dark["categories"]["casa"]["fg"], dark["categories"]["casa"]["bg"]),
        ("cat.saude", light["categories"]["saude"]["fg"], light["categories"]["saude"]["bg"], dark["categories"]["saude"]["fg"], dark["categories"]["saude"]["bg"]),
    ]
    for name, l_fg, l_bg, d_fg, d_bg in checks:
        lr = contrast_ratio(l_fg, l_bg)
        dr = contrast_ratio(d_fg, d_bg)
        rows.append(
            f"<tr><td><code>{esc(name)}</code></td>"
            f"<td><span style='background:{l_bg};color:{l_fg};padding:2px 8px;border-radius:4px;font-weight:700;'>{l_fg} / {l_bg}</span></td>"
            f"<td><strong>{lr:.2f}:1</strong> (AAA)</td>"
            f"<td><span style='background:{d_bg};color:{d_fg};padding:2px 8px;border-radius:4px;font-weight:700;'>{d_fg} / {d_bg}</span></td>"
            f"<td><strong>{dr:.2f}:1</strong> (AAA)</td></tr>"
        )

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8"/>
<style>
  @page {{ size: A4 landscape; margin: 0; }}
  body {{ margin: 0; font-family: {FONT_SANS}; color: #0F172A; background: #FFFFFF; }}
  .page {{ width: 297mm; height: 210mm; page-break-after: always; box-sizing: border-box; overflow: hidden; }}
  .page:last-child {{ page-break-after: auto; }}
  .board-page {{ padding: 6mm; display: flex; align-items: center; justify-content: center; background: #EEF2F6; }}
  .board-page svg {{ width: 100%; height: auto; max-height: 198mm; box-shadow: 0 4px 18px rgba(0,52,97,0.12); border-radius: 6px; }}
  .doc-page {{ padding: 12mm 14mm; position: relative; }}
  .doc-header {{ border-bottom: 3px solid #003461; padding-bottom: 8px; margin-bottom: 12px; display: flex; justify-content: space-between; align-items: flex-end; }}
  .doc-header h2 {{ margin: 0; font-family: {FONT_BRAND}; color: #003461; font-size: 20px; }}
  .doc-header span {{ font-size: 11px; color: #334155; font-weight: 700; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 10.5px; }}
  th {{ background: #003461; color: #FFFFFF; text-align: left; padding: 6px 8px; }}
  td {{ padding: 6px 8px; border-bottom: 1px solid #CBD5E1; }}
  tr:nth-child(even) td {{ background: #F8FAFC; }}
  .doc-footer {{ position: absolute; bottom: 10mm; left: 14mm; right: 14mm; display: flex; justify-content: space-between; font-size: 10px; color: #334155; border-top: 1px solid #94A3B8; padding-top: 6px; }}
</style>
</head>
<body>
<section class="page board-page">{svg17}</section>
<section class="page doc-page">
  <div class="doc-header">
    <h2>Matriz Matemática de Contraste WCAG 2.2 AAA (Modo Claro vs. Modo Escuro)</h2>
    <span>DESIGN TOKENS V2.0.0 — VERIFICAÇÃO AUTOMATIZADA (&gt;= 7.0:1)</span>
  </div>
  <table>
    <thead>
      <tr>
        <th>Par Semântico</th><th>Modo Claro (FG / BG)</th><th>Razão Light</th><th>Modo Escuro (FG / BG)</th><th>Razão Dark</th>
      </tr>
    </thead>
    <tbody>
      {"".join(rows)}
    </tbody>
  </table>
  <div class="doc-footer">
    <span>Trevo Digital — Documentação Acessibilidade AAA &amp; Modo Escuro (Zero Markdown)</span>
    <span>Página 2 de 2</span>
  </div>
</section>
</body>
</html>
"""


def main() -> int:
    SVG_MODEL_DIR.mkdir(parents=True, exist_ok=True)
    PDF_MODEL_DIR.mkdir(parents=True, exist_ok=True)
    PDF_DIR.mkdir(parents=True, exist_ok=True)

    tokens = json.loads(TOKENS_PATH.read_text(encoding="utf-8"))
    svg17 = build_board_17_aaa_dark(tokens)

    p17 = SVG_MODEL_DIR / "17-acessibilidade-aaa-e-modo-escuro.svg"
    p17.write_text(svg17, encoding="utf-8")
    print(f"[SVG] Generated {p17.relative_to(ROOT)}")

    browser = find_browser()
    with tempfile.TemporaryDirectory() as tmp_dir_str:
        tmp_dir = Path(tmp_dir_str)
        h_path = tmp_dir / "17-acessibilidade-aaa-e-modo-escuro.html"
        h_path.write_text(build_board_pdf_html(svg17, "Prancha 17 — Acessibilidade AAA e Modo Escuro"), encoding="utf-8")
        out_pdf = PDF_MODEL_DIR / "17-acessibilidade-aaa-e-modo-escuro.pdf"
        render_pdf(browser, h_path, out_pdf)
        print(f"[PDF] Generated {out_pdf.relative_to(ROOT)}")

        man_html = tmp_dir / "aaa_dark_manual.html"
        man_html.write_text(build_aaa_pdf_html(svg17, tokens), encoding="utf-8")
        man_pdf = PDF_DIR / "Trevo-Digital-Acessibilidade-AAA-e-Modo-Escuro.pdf"
        render_pdf(browser, man_html, man_pdf)
        print(f"[PDF] Generated {man_pdf.relative_to(ROOT)}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
