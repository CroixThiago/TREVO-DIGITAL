"""
Trevo Digital — Exportador OpenAPI 3.1 & Documentação das APIs REST em SVG e PDF
Extrai os endpoints diretamente de api.app.app.openapi() (zero Markdown).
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

from api.app import app  # noqa: E402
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
    clover_symbol,
    esc,
    find_browser,
    render_pdf,
    svg_defs,
    wrap_svg,
)

SVG_MODEL_DIR = SVG_DIR / "modelagem"
PDF_MODEL_DIR = PDF_DIR / "modelagem"
OPENAPI_PATH = ROOT / "data" / "schema" / "openapi.json"


def build_board_14_apis(spec: dict) -> str:
    parts = [
        board_header(
            "14 / 14",
            "Documentação Visual das APIs REST — FastAPI + OpenAPI 3.1 + RBAC",
            "Contratos HTTP/JSON unificados para Mobile Kivy, Web Desktop e Integrações",
            "OPENAPI 3.1  •  BEARER TOKEN  •  18 ENDPOINTS",
        )
    ]

    groups = [
        ("Autenticação & Acesso", "#003461", 40, 106, 488, 316),
        ("Catálogo & SEO", "#00AFAD", 552, 106, 504, 316),
        ("Avaliações, TrevoBot & Auditoria", "#F26522", 1080, 106, 480, 316),
        ("Carrinho & Checkout 6 Etapas", "#0083CA", 40, 444, 1520, 434),
    ]

    method_colors = {
        "GET": ("#EBF5FC", "#0083CA"),
        "POST": ("#E6F4EA", "#1E8E3E"),
        "PUT": ("#FFF8E1", "#B45309"),
        "DELETE": ("#FDECEA", "#D32F2F"),
    }

    endpoints_by_tag: dict[str, list[tuple[str, str, str]]] = {}
    for path, methods in spec["paths"].items():
        for m, meta in methods.items():
            tag = (meta.get("tags") or ["Geral"])[0]
            endpoints_by_tag.setdefault(tag, []).append((m.upper(), path, meta.get("summary", "")))

    for gtitle, gcol, gx, gy, gw, gh in groups:
        parts.append(card_panel(gx, gy, gw, gh, gtitle, f"{len(endpoints_by_tag.get(gtitle, []))} ROTAS"))
        rows = endpoints_by_tag.get(gtitle, [])
        if gtitle == "Carrinho & Checkout 6 Etapas":
            # 2-column layout inside wide panel
            for idx, (meth, path, summ) in enumerate(rows):
                col = idx // 5
                row_i = idx % 5
                rx = gx + 22 + col * 744
                ry = gy + 64 + row_i * 68
                mbg, mfg = method_colors.get(meth, ("#E2E8F0", "#003461"))
                parts.append(f'<rect x="{rx}" y="{ry}" width="724" height="56" rx="6" fill="#F8FAFC" stroke="#CBD5E1"/>')
                parts.append(f'<rect x="{rx+12}" y="{ry+14}" width="62" height="24" rx="4" fill="{mbg}" stroke="{mfg}"/>')
                parts.append(f'<text x="{rx+43}" y="{ry+30}" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{mfg}" text-anchor="middle">{meth}</text>')
                parts.append(f'<text x="{rx+86}" y="{ry+24}" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="#003461">{esc(path)}</text>')
                parts.append(f'<text x="{rx+86}" y="{ry+43}" font-family="{FONT_SANS}" font-size="10.5" fill="#475569">{esc(summ)}</text>')
        else:
            for idx, (meth, path, summ) in enumerate(rows[:5]):
                ry = gy + 62 + idx * 48
                mbg, mfg = method_colors.get(meth, ("#E2E8F0", "#003461"))
                parts.append(f'<rect x="{gx+18}" y="{ry}" width="{gw-36}" height="40" rx="5" fill="#F8FAFC" stroke="#E2E8F0"/>')
                parts.append(f'<rect x="{gx+26}" y="{ry+9}" width="52" height="22" rx="4" fill="{mbg}" stroke="{mfg}"/>')
                parts.append(f'<text x="{gx+52}" y="{ry+23.5}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{mfg}" text-anchor="middle">{meth}</text>')
                parts.append(f'<text x="{gx+88}" y="{ry+20}" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="#003461">{esc(path)}</text>')
                parts.append(f'<text x="{gx+88}" y="{ry+34}" font-family="{FONT_SANS}" font-size="9.5" fill="#64748B">{esc(summ[:54])}</text>')

    # Bottom Pipeline / Security Strip (x=40, y=898, w=1520, h=180)
    parts.append(card_panel(40, 898, 1520, 180, "Fluxo Padrão de Requisição, Segurança & Documentação Interativa", "SWAGGER + REDOC + JSON"))
    strips = [
        ("1. Autenticação Bearer", "POST /api/v1/auth/login retorna token SHA-256 vinculado à tabela sessao_dispositivo (T12). Enviar em Authorization: Bearer <token>.", "#003461"),
        ("2. Guarda RBAC & Auditoria", "Rotas protegidas executam AccessControlGuard antes de acessar o LocalJsonRepository/SQLite e registram em auditoria_acesso (T71).", "#0083CA"),
        ("3. Contrato OpenAPI 3.1", "Esquema gerado automaticamente em data/schema/openapi.json, /docs (Swagger UI) e /redoc para consumo de clientes.", "#00AFAD"),
    ]
    for idx, (st, sd, sc) in enumerate(strips):
        sx = 64 + idx * 498
        parts.append(f'<rect x="{sx}" y="958" width="476" height="100" rx="8" fill="#F8FAFC" stroke="#CBD5E1"/>')
        parts.append(f'<rect x="{sx}" y="958" width="6" height="100" rx="3" fill="{sc}"/>')
        parts.append(f'<text x="{sx+18}" y="982" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#003461">{esc(st)}</text>')
        words = sd.split()
        lines, cur = [], ""
        for w_tok in words:
            if len(cur) + len(w_tok) + 1 <= 62:
                cur = (cur + " " + w_tok).strip()
            else:
                lines.append(cur)
                cur = w_tok
        if cur:
            lines.append(cur)
        for li, ltxt in enumerate(lines[:3]):
            parts.append(f'<text x="{sx+18}" y="{1004 + li*16}" font-family="{FONT_SANS}" font-size="10.5" fill="#475569">{esc(ltxt)}</text>')

    parts.append(board_footer("Prancha 14 — Documentação Visual das APIs REST (OpenAPI 3.1)"))
    return wrap_svg("\n".join(parts))


def build_api_manual_html(spec: dict, board_14_svg: str) -> str:
    logo_svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="110" height="110" viewBox="0 0 110 110">{svg_defs()}{clover_symbol(5, 5, 1.0)}</svg>"""
    all_rows = []
    for path, methods in spec["paths"].items():
        for m, meta in methods.items():
            tag = (meta.get("tags") or ["Geral"])[0]
            auth_req = "Bearer JWT/Token" if ("security" in meta or "/cart" in path or "/checkout" in path or "/auth/me" in path or "/trevobot" in path or "/admin" in path or (m.lower() == "post" and "/reviews" in path)) else "Público / Opcional"
            if path == "/api/v1/checkout/installments":
                auth_req = "Público"
            all_rows.append((m.upper(), path, tag, auth_req, meta.get("summary", "")))

    chunks = [all_rows[i : i + 10] for i in range(0, len(all_rows), 10)]
    total_pages = 2 + len(chunks) + 1
    pages = [f"""
<section class="page cover">
  <div class="cover-top">
    <div style="font-size:12px; font-weight:700; letter-spacing:1.2px; color:#CBD5E1;">TREVO DIGITAL • DOCUMENTAÇÃO OFICIAL DE APIs</div>
    <div class="pill">FastAPI • OpenAPI 3.1 • Zero Markdown</div>
  </div>
  <div class="cover-hero">
    <div>{logo_svg}</div>
    <div>
      <h1 class="cover-brand">APIs REST v1.0</h1>
      <div class="cover-sub">Contratos HTTP/JSON, Autenticação RBAC &amp; Integração 4FN</div>
      <p class="cover-desc">
        Documentação técnica gerada diretamente a partir do contrato OpenAPI 3.1 da aplicação FastAPI,
        cobrindo Autenticação, Catálogo Multi-Tema &amp; SEO, Carrinho, Voucher <code>TREVO35</code>,
        Checkout em 6 etapas (Cartão, PIX, Bitcoin), TrevoBot e Avaliações Verificadas (Diferencial 2).
      </p>
    </div>
  </div>
  <div class="cover-grid">
    <div class="cover-box" style="border-top-color:#0083CA;"><h4>{len(all_rows)} Endpoints REST</h4><p>Organizados em 4 grupos funcionais sob o prefixo <code>/api/v1</code>.</p></div>
    <div class="cover-box" style="border-top-color:#00AFAD;"><h4>Contrato OpenAPI 3.1</h4><p>Exportado em <code>data/schema/openapi.json</code> + Swagger <code>/docs</code> e ReDoc.</p></div>
    <div class="cover-box" style="border-top-color:#FCAF17;"><h4>Segurança RBAC</h4><p>Autenticação Bearer + AccessControlGuard + trilha em <code>auditoria_acesso</code>.</p></div>
  </div>
  <div class="cover-footer">
    <span>Trevo Digital — Especificação de APIs Back-end</span>
    <span>Página 1 de {total_pages}</span>
  </div>
</section>
""", f'<section class="page board-page">{board_14_svg}</section>']

    for idx, ch in enumerate(chunks, start=1):
        trs = "".join(
            f"<tr><td><code>{esc(m)}</code></td><td><code>{esc(p)}</code></td><td>{esc(t)}</td><td>{esc(a)}</td><td>{esc(s)}</td></tr>"
            for m, p, t, a, s in ch
        )
        pnum = 2 + idx
        pages.append(f"""
<section class="page doc-page">
  <div class="doc-header">
    <h2>Catálogo Detalhado de Endpoints REST (Parte {idx} de {len(chunks)})</h2>
    <span>CONTRATO /api/v1/openapi.json</span>
  </div>
  <div class="doc-card">
    <table>
      <thead><tr><th style="width:8%;">Método</th><th style="width:28%;">Rota</th><th style="width:20%;">Domínio / Tag</th><th style="width:16%;">Autorização</th><th style="width:28%;">Descrição</th></tr></thead>
      <tbody>{trs}</tbody>
    </table>
  </div>
  <div class="doc-footer">
    <span>Trevo Digital — Documentação de APIs REST</span>
    <span>Página {pnum} de {total_pages}</span>
  </div>
</section>
""")

    pages.append(f"""
<section class="page doc-page">
  <div class="doc-header">
    <h2>Exemplos de Payloads Request / Response &amp; Códigos HTTP</h2>
    <span>PRONTO PARA KIVY &amp; WEB DESKTOP</span>
  </div>
  <div class="cols-2">
    <div class="doc-card">
      <h3>1. Login &amp; Token Bearer (POST /api/v1/auth/login)</h3>
      <pre>// Request
{{ "email": "jairo.msd@hotmail.com", "password": "trevo123", "canal": "MOBILE_KIVY" }}

// Response 200 OK
{{
  "access_token": "9e8d7c6b...",
  "token_type": "bearer",
  "usuario": {{ "id_usuario": "usr-jairo-001", "nome_completo": "Jairo Bittencourt Lauzem" }}
}}</pre>
      <h3 style="margin-top:8px;">2. Erro Controlado Bitcoin (POST /api/v1/checkout/pay)</h3>
      <pre>// Request com simulate_btc_error=true
{{ "codigo_meio": "BITCOIN", "simulate_btc_error": true }}

// Response 200 OK (Fluxo Alternativo registrado em T60)
{{
  "pedido": {{ "status_pedido": "ERRO_PAGTO", "valor_total_final": 269.38 }},
  "erros": ["Saldo insuficiente...", "Endereço inválido...", "Conexão blockchain..."]
}}</pre>
    </div>
    <div class="doc-card">
      <h3>3. Avaliação Verificada 4FN (POST /api/v1/products/{{id}}/reviews)</h3>
      <pre>// Request (Authorization: Bearer ...)
{{
  "id_pedido": "TD-8940",
  "nota_estrelas": 4,
  "comentario": "Qualidade excepcional e transparência total via QR Code!",
  "tag_ids": [1, 2, 4],
  "photo_urls": ["/static/img/review-1.jpg"]
}}</pre>
      <h3 style="margin-top:8px;">Códigos de Status HTTP Padronizados</h3>
      <ul>
        <li><code>200 OK</code> — Consulta, checkout ou fluxo alternativo processado.</li>
        <li><code>400 Bad Request</code> — Violação de regra de domínio (CEP, voucher, nota fora de 1..5).</li>
        <li><code>401 Unauthorized</code> — Sessão ausente, expirada ou credencial inválida.</li>
        <li><code>403 Forbidden</code> — Bloqueio RBAC pelo <code>AccessControlGuard</code> (auditado em T71).</li>
        <li><code>404 Not Found</code> — Produto ou provedor inexistente.</li>
      </ul>
    </div>
  </div>
  <div class="doc-footer">
    <span>Trevo Digital — Documentação de APIs REST</span>
    <span>Página {total_pages} de {total_pages}</span>
  </div>
</section>
""")

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8"/>
  <title>Trevo Digital — Documentação das APIs REST</title>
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
    .cover-sub {{ font-size: 23px; font-weight: 700; color: #00AFAD; margin: 0 0 12px 0; }}
    .cover-desc {{ font-size: 14px; line-height: 1.6; color: #CBD5E1; max-width: 180mm; }}
    .cover-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 7mm; }}
    .cover-box {{ background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.14); border-top: 3px solid #0083CA; border-radius: 8px; padding: 6mm; }}
    .cover-box h4 {{ margin: 0 0 4px 0; font-size: 13.5px; color: #FFFFFF; }}
    .cover-box p {{ margin: 0; font-size: 11px; line-height: 1.45; color: #CBD5E1; }}
    .cover-footer {{ display: flex; justify-content: space-between; font-size: 11px; color: #94A3B8; border-top: 1px solid rgba(255,255,255,0.16); padding-top: 5mm; }}
    .doc-page {{ padding: 12mm 15mm; background: #F4F6F8; }}
    .doc-header {{ display: flex; justify-content: space-between; align-items: center; border-bottom: 2px solid #003461; padding-bottom: 3.5mm; margin-bottom: 5mm; }}
    .doc-header h2 {{ margin: 0; font-size: 18px; color: #003461; }}
    .doc-header span {{ font-size: 10.5px; font-weight: 700; color: #0083CA; }}
    .cols-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 6mm; }}
    .doc-card {{ background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 8px; padding: 5mm; box-shadow: 0 2px 6px rgba(0,52,97,0.06); }}
    .doc-card h3 {{ margin: 0 0 8px 0; font-size: 13px; color: #003461; border-bottom: 1px solid #E2E8F0; padding-bottom: 4px; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 10.5px; }}
    th {{ background: #003461; color: #FFFFFF; text-align: left; padding: 5px 7px; }}
    td {{ padding: 5px 7px; border-bottom: 1px solid #E2E8F0; vertical-align: top; }}
    tr:nth-child(even) td {{ background: #F8FAFC; }}
    code {{ font-family: {FONT_MONO}; font-size: 9.5px; background: #EBF5FC; color: #003461; padding: 1px 4px; border-radius: 3px; }}
    ul {{ margin: 4px 0 0 16px; padding: 0; font-size: 11px; line-height: 1.5; }}
    li {{ margin-bottom: 4px; }}
    pre {{ background: #0F172A; color: #E2E8F0; padding: 8px 10px; border-radius: 6px; font-family: {FONT_MONO}; font-size: 9px; line-height: 1.4; margin: 4px 0 0 0; }}
    .doc-footer {{ position: absolute; bottom: 8mm; left: 15mm; right: 15mm; display: flex; justify-content: space-between; font-size: 10px; color: #64748B; border-top: 1px solid #CBD5E1; padding-top: 3mm; }}
  </style>
</head>
<body>
{"".join(pages)}
</body>
</html>
"""


def main() -> int:
    SVG_MODEL_DIR.mkdir(parents=True, exist_ok=True)
    PDF_MODEL_DIR.mkdir(parents=True, exist_ok=True)
    OPENAPI_PATH.parent.mkdir(parents=True, exist_ok=True)

    spec = app.openapi()
    OPENAPI_PATH.write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[OPENAPI] Generated {OPENAPI_PATH.relative_to(ROOT)} ({len(spec['paths'])} paths)")

    board_14_svg = build_board_14_apis(spec)
    svg_path = SVG_MODEL_DIR / "14-arquitetura-e-contrato-apis.svg"
    svg_path.write_text(board_14_svg, encoding="utf-8")
    print(f"[SVG] Generated {svg_path.relative_to(ROOT)}")

    browser = find_browser()
    with tempfile.TemporaryDirectory() as tmp_dir_str:
        tmp_dir = Path(tmp_dir_str)
        b_html = tmp_dir / "board14.html"
        b_html.write_text(build_board_pdf_html(board_14_svg, "Prancha 14 — Documentação das APIs"), encoding="utf-8")
        b_pdf = PDF_MODEL_DIR / "14-arquitetura-e-contrato-apis.pdf"
        render_pdf(browser, b_html, b_pdf)
        print(f"[PDF] Generated {b_pdf.relative_to(ROOT)}")

        man_html = tmp_dir / "api_manual.html"
        man_html.write_text(build_api_manual_html(spec, board_14_svg), encoding="utf-8")
        man_pdf = PDF_DIR / "Trevo-Digital-Documentacao-APIs-REST.pdf"
        render_pdf(browser, man_html, man_pdf)
        print(f"[PDF] Generated {man_pdf.relative_to(ROOT)}")

    print("[DONE] OpenAPI JSON + API SVG and PDF documentation generated.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
