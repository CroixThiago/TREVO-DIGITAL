"""
Trevo Digital — Gerador de Documentação de Personas, Níveis de Acesso e Painel Admin
Produz Prancha 15 (Personas & Níveis L0-L5), Prancha 16 (Painel Admin & 17 Permissões)
em SVG vetorial e PDF, além do Dossiê Completo em PDF (zero Markdown).
"""

from __future__ import annotations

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
    clover_symbol,
    esc,
    find_browser,
    render_pdf,
    svg_defs,
    wrap_lines,
    wrap_svg,
)

SVG_MODEL_DIR = SVG_DIR / "modelagem"
PDF_MODEL_DIR = PDF_DIR / "modelagem"


def build_board_15_personas() -> str:
    parts = [
        board_header(
            "15 / 16",
            "Personas Oficiais, Jornadas & Hierarquia de Níveis de Acesso (L0–L5)",
            "Quem opera o ecossistema Trevo Digital: perfis humanos, atores de sistema e escopo RBAC",
            "6 PERSONAS  •  NÍVEIS L0 A L5 + SERVIÇO IA",
        )
    ]

    personas = [
        (40, 106, "L0 • VISITANTE", "Lucas Mendes (24 anos)", "Explorador Orgânico SEO", "#64748B", [
            ("Contexto:", "Chega via Google Rich Snippets no Desktop ou link compartilhado."),
            ("Objetivos:", "Comparar preços sustentáveis, frete e ver avaliações públicas."),
            ("Dores:", "Abandona sites que exigem login só para simular CEP ou ler specs."),
            ("Acesso:", "Leitura pública (vitrine, produto, JSON-LD). Bloqueado no checkout."),
        ], "Perfil: VISITANTE  •  Canal: Web SEO / Mobile"),
        (556, 106, "L1 • CLIENTE", "Jairo Bittencourt (36 anos)", "Comprador Recorrente Eco", "#003461", [
            ("Contexto:", "jairo.msd@hotmail.com • Mora no Centro/SP • Usa app Kivy e Web."),
            ("Objetivos:", "Comprar orgânicos com rastreio blockchain, usar TREVO35 e pagar 5x/BTC."),
            ("Dores:", "Falta de clareza em taxas de seguro, parcelas e erros de pagamento."),
            ("Acesso:", "Carrinho, TrevoBot, Checkout 6 etapas, Cartões mascarados, Avaliações."),
        ], "Perfil: CLIENTE  •  Canal: Kivy (.kv) + Web"),
        (1072, 106, "L2 / L3 • VENDEDOR OURO", "Clara / PalmierVert (41 anos)", "Produtora Certificada IBD", "#FCAF17", [
            ("Contexto:", "contato@palmiervert.eco • Exporta para BR, PT e US com selo Ouro."),
            ("Objetivos:", "Gerir estoque, preços multi-moeda, lotes Provenance (CO₂) e reputação."),
            ("Dores:", "Perder confiança por falta de transparência ou avaliação injusta."),
            ("Acesso:", "Atualiza apenas seus produtos (id_vendedor). Selo Ouro requer nota >= 4.5."),
        ], "Perfil: VENDEDOR_OURO  •  Escopo: Própria Loja"),
        (40, 488, "L4 • AUDITORIA / TRUST", "Marina Costa (31 anos)", "Analista Compliance & LGPD", "#00AFAD", [
            ("Contexto:", "marina.audit@trevodigital.com.br • Monitora segurança e antifraude."),
            ("Objetivos:", "Auditar tentativas 403, sessões e falhas críticas Bitcoin (T60/T71)."),
            ("Dores:", "Risco de alteração acidental de dados comerciais durante auditoria."),
            ("Acesso:", "Somente leitura no Painel /admin, auditoria_acesso e erro_pagamento_log."),
        ], "Perfil: SUPORTE_AUDITORIA  •  Read-Only"),
        (556, 488, "L5 • ADMINISTRADOR GLOBAL", "Rafael Oliveira (34 anos)", "Head de Operação & Plataforma", "#F26522", [
            ("Contexto:", "admin@trevodigital.com.br • Responsável pelos 15+ países da Trevo."),
            ("Objetivos:", "Gerir papéis RBAC, cupons (TREVO35), selo Ouro e moderar avaliações."),
            ("Dores:", "Falta de console unificado para responder a erros de pagamento e fraudes."),
            ("Acesso:", "Total (17/17 permissões) em /admin e /api/v1/admin/* com auditoria."),
        ], "Perfil: ADMIN (L5)  •  Controle Global"),
        (1072, 488, "SERVIÇO • ASSISTENTE IA", "TrevoBot IA (Sistema)", "Agente Conversacional Contextual", "#0083CA", [
            ("Contexto:", "Acionado via FAB flutuante no catálogo ou Etapa 1 do Checkout."),
            ("Objetivos:", "Tirar dúvidas de embalagem/entrega e sugerir cupom TREVO35 (35%)."),
            ("Dores:", "Não deve sobrepor botões de ação nem acessar dados sensíveis."),
            ("Acesso:", "Leitura de intenções (T66) e carrinho atual; zero acesso a cartões/senhas."),
        ], "Perfil: TREVOBOT  •  Isolamento Estrito"),
    ]

    for px, py, lvl, name, role, col, bullets, foot in personas:
        parts.append(card_panel(px, py, 488, 364, name, lvl, "#EBF5FC" if col != "#F26522" else "#FFF1EB", "#003461" if col != "#F26522" else "#F26522"))
        parts.append(f'<rect x="{px+22}" y="{py+56}" width="444" height="28" rx="5" fill="{col}"/>')
        fg_role = "#003461" if col in ("#FCAF17", "#00AFAD") else "#FFFFFF"
        parts.append(f'<text x="{px+34}" y="{py+74}" font-family="{FONT_SANS}" font-size="11.5" font-weight="700" fill="{fg_role}">{esc(role)}</text>')
        cur_y = py + 106
        for k, v in bullets:
            parts.append(f'<text x="{px+22}" y="{cur_y}" font-family="{FONT_SANS}" font-size="11" font-weight="700" fill="#003461">{esc(k)}</text>')
            wrapped = wrap_lines(v, 52)
            for li, ln in enumerate(wrapped[:2]):
                parts.append(f'<text x="{px+94}" y="{cur_y + li*16}" font-family="{FONT_SANS}" font-size="10.8" fill="#475569">{esc(ln)}</text>')
            cur_y += 22 + (len(wrapped[:2]) - 1) * 16 + 10
        parts.append(f'<rect x="{px+22}" y="{py+316}" width="444" height="30" rx="5" fill="#F8FAFC" stroke="#E2E8F0"/>')
        parts.append(f'<text x="{px+244}" y="{py+335}" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="#003461" text-anchor="middle">{esc(foot)}</text>')

    # Bottom Access Level Hierarchy Ladder (x=40, y=872, w=1520, h=204)
    parts.append(card_panel(40, 872, 1520, 204, "Escada Hierárquica de Níveis de Acesso & Segregação de Funções", "ZERO ESCALAÇÃO INDEVIDA"))
    levels = [
        ("L0", "Visitante", "Vitrine & SEO", "#64748B"),
        ("L1", "Cliente", "Checkout & Avaliação", "#003461"),
        ("L2", "Vendedor", "Próprio Catálogo", "#0083CA"),
        ("L3", "Vend. Ouro", "Selo Ouro + Destaques", "#FCAF17"),
        ("L4", "Auditoria", "Logs & Erros (Read)", "#00AFAD"),
        ("L5", "Admin Global", "Governança Total", "#F26522"),
    ]
    for idx, (lv, ltitle, lsub, lcol) in enumerate(levels):
        lx = 64 + idx * 248
        parts.append(f'<rect x="{lx}" y="936" width="224" height="114" rx="8" fill="#F8FAFC" stroke="{lcol}" stroke-width="1.8"/>')
        parts.append(f'<rect x="{lx}" y="936" width="224" height="32" rx="7" fill="{lcol}"/>')
        fg = "#003461" if lcol in ("#FCAF17", "#00AFAD") else "#FFFFFF"
        parts.append(f'<text x="{lx+112}" y="957" font-family="{FONT_SANS}" font-size="12" font-weight="800" fill="{fg}" text-anchor="middle">{lv} • {esc(ltitle)}</text>')
        parts.append(f'<text x="{lx+112}" y="996" font-family="{FONT_SANS}" font-size="11.5" font-weight="700" fill="#003461" text-anchor="middle">{esc(lsub)}</text>')
        parts.append(f'<text x="{lx+112}" y="1018" font-family="{FONT_SANS}" font-size="10" fill="#64748B" text-anchor="middle">{"Bloqueado em /admin" if idx < 4 else ("Leitura /admin" if idx == 4 else "17/17 Permissões")}</text>')
        if idx < 5:
            parts.append(f'<line x1="{lx+224}" y1="993" x2="{lx+246}" y2="993" stroke="#003461" stroke-width="1.8" marker-end="url(#arrow-navy)"/>')

    parts.append(board_footer("Prancha 15 — Personas Oficiais & Níveis de Acesso (L0–L5)"))
    return wrap_svg("\n".join(parts))


def build_board_16_admin() -> str:
    parts = [
        board_header(
            "16 / 16",
            "Arquitetura do Painel Administrativo (/admin), Rotas & Governança L5",
            "Console Web Desktop + Tela Mobile Kivy + 10 Endpoints REST protegidos por AccessControlGuard",
            "L5 ADMIN  •  L4 AUDITORIA  •  17 PERMISSÕES",
        )
    ]

    # Left: Admin Console Wireframe (x=40, y=106, w=920, h=970)
    parts.append(card_panel(40, 106, 920, 970, "1. Protótipo Estrutural do Painel Administrativo (/admin)", "WEB + MOBILE ADMIN"))

    # Mock Header
    parts.append('<rect x="64" y="168" width="872" height="54" rx="6" fill="#003461"/>')
    parts.append(clover_symbol(78, 178, 0.32))
    parts.append(f'<text x="118" y="201" font-family="{FONT_BRAND}" font-size="18" fill="#FFFFFF">TrevoDigital</text>')
    parts.append(f'<text x="242" y="200" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#00AFAD">PAINEL ADMINISTRATIVO &amp; GOVERNANÇA RBAC</text>')
    parts.append('<rect x="760" y="180" width="160" height="28" rx="14" fill="#F26522"/>')
    parts.append(f'<text x="840" y="198" font-family="{FONT_SANS}" font-size="10.5" font-weight="700" fill="#FFFFFF" text-anchor="middle">L5: Rafael (ADMIN)</text>')

    # 4 KPI Cards
    kpis = [
        ("USUÁRIOS & LOJAS", "5 (2 lojas)", "#003461"),
        ("PEDIDOS & RECEITA", "R$ 269,38", "#1E8E3E"),
        ("ERROS BITCOIN", "3 logs (T60)", "#D32F2F"),
        ("AUDITORIA (T71)", "18 eventos", "#00AFAD"),
    ]
    for idx, (kt, kv, kc) in enumerate(kpis):
        kx = 64 + idx * 222
        parts.append(f'<rect x="{kx}" y="238" width="206" height="74" rx="6" fill="#FFFFFF" stroke="#CBD5E1"/>')
        parts.append(f'<rect x="{kx}" y="238" width="206" height="5" rx="2.5" fill="{kc}"/>')
        parts.append(f'<text x="{kx+12}" y="264" font-family="{FONT_SANS}" font-size="9.5" font-weight="700" fill="#64748B">{esc(kt)}</text>')
        parts.append(f'<text x="{kx+12}" y="292" font-family="{FONT_SANS}" font-size="18" font-weight="700" fill="{kc}">{esc(kv)}</text>')

    # Module 1: Users & Roles
    parts.append('<rect x="64" y="330" width="428" height="270" rx="8" fill="#F8FAFC" stroke="#CBD5E1"/>')
    parts.append(f'<text x="80" y="354" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#003461">Gestão de Usuários &amp; Atribuição RBAC</text>')
    urows = [
        ("Jairo Bittencourt", "CLIENTE (L1)", "#003461"),
        ("PalmierVert", "VENDEDOR_OURO (L3)", "#FCAF17"),
        ("Marina Costa", "SUPORTE_AUDITORIA (L4)", "#00AFAD"),
        ("Rafael Oliveira", "ADMIN (L5)", "#F26522"),
    ]
    for idx, (un, ur, uc) in enumerate(urows):
        uy = 374 + idx * 52
        parts.append(f'<rect x="80" y="{uy}" width="396" height="42" rx="5" fill="#FFFFFF" stroke="#E2E8F0"/>')
        parts.append(f'<text x="92" y="{uy+18}" font-family="{FONT_SANS}" font-size="11" font-weight="700" fill="#003461">{esc(un)}</text>')
        parts.append(f'<text x="92" y="{uy+33}" font-family="{FONT_MONO}" font-size="9.5" fill="#64748B">{esc(ur)}</text>')
        parts.append(f'<rect x="380" y="{uy+9}" width="84" height="24" rx="4" fill="#0083CA"/>')
        parts.append(f'<text x="422" y="{uy+25}" font-family="{FONT_SANS}" font-size="9.5" font-weight="700" fill="#FFFFFF" text-anchor="middle">ALTERAR</text>')

    # Module 2: Vouchers & Sellers Gold
    parts.append('<rect x="508" y="330" width="428" height="270" rx="8" fill="#F8FAFC" stroke="#CBD5E1"/>')
    parts.append(f'<text x="524" y="354" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#003461">Vouchers Promocionais &amp; Selo Nível Ouro</text>')
    parts.append('<rect x="524" y="372" width="268" height="32" rx="4" fill="#FFFFFF" stroke="#CBD5E1"/>')
    parts.append(f'<text x="534" y="392" font-family="{FONT_MONO}" font-size="10.5" fill="#475569">TREVO40  •  40% OFF</text>')
    parts.append('<rect x="802" y="372" width="118" height="32" rx="4" fill="#0083CA"/>')
    parts.append(f'<text x="861" y="392" font-family="{FONT_SANS}" font-size="10" font-weight="700" fill="#FFFFFF" text-anchor="middle">SALVAR CUPOM</text>')
    parts.append('<rect x="524" y="420" width="120" height="26" rx="13" fill="#EBF5FC" stroke="#0083CA"/>')
    parts.append(f'<text x="584" y="437" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="#003461" text-anchor="middle">TREVO35 (35%)</text>')
    parts.append('<rect x="524" y="468" width="396" height="52" rx="6" fill="#FFFFFF" stroke="#E2E8F0"/>')
    parts.append(f'<text x="538" y="490" font-family="{FONT_SANS}" font-size="11.5" font-weight="700" fill="#003461">PalmierVert</text>')
    parts.append('<rect x="650" y="476" width="102" height="22" rx="4" fill="#FCAF17"/>')
    parts.append(f'<text x="701" y="491" font-family="{FONT_SANS}" font-size="9.5" font-weight="800" fill="#003461" text-anchor="middle">★ NÍVEL OURO</text>')
    parts.append('<rect x="780" y="476" width="126" height="24" rx="4" fill="#FFFFFF" stroke="#0083CA"/>')
    parts.append(f'<text x="843" y="492" font-family="{FONT_SANS}" font-size="9.5" font-weight="700" fill="#0083CA" text-anchor="middle">MODERAR NÍVEL</text>')

    # Module 3: Audit Trail & Bitcoin Errors
    parts.append('<rect x="64" y="618" width="872" height="218" rx="8" fill="#F8FAFC" stroke="#CBD5E1"/>')
    parts.append(f'<text x="80" y="642" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#003461">Trilha Imutável de Auditoria (T71) &amp; Erros Críticos de Pagamento (T60)</text>')
    aud_rows = [
        ("jairo.msd@hotmail.com", "painel_admin:ACCESS", "WEB_DESKTOP", "NEGADO (403)", "#D32F2F", "#FDECEA"),
        ("marina.audit@trevo...", "auditoria:READ", "WEB_DESKTOP", "PERMITIDO (200)", "#1E8E3E", "#E6F4EA"),
        ("admin@trevodigital...", "vouchers:MANAGE", "WEB_DESKTOP", "PERMITIDO (200)", "#1E8E3E", "#E6F4EA"),
        ("TX Bitcoin Falha (T60)", "SALDO_INSUFICIENTE / REDE_BLOCKCHAIN", "CHECKOUT", "ALERTA LOGADO", "#5D1010", "#FDECEA"),
    ]
    for idx, (au, ap, ac, ast, fg, bg) in enumerate(aud_rows):
        ay = 660 + idx * 40
        parts.append(f'<rect x="80" y="{ay}" width="840" height="32" rx="4" fill="#FFFFFF" stroke="#E2E8F0"/>')
        parts.append(f'<text x="92" y="{ay+20}" font-family="{FONT_MONO}" font-size="10" fill="#003461">{esc(au)}</text>')
        parts.append(f'<text x="310" y="{ay+20}" font-family="{FONT_MONO}" font-size="10" fill="#475569">{esc(ap)}</text>')
        parts.append(f'<text x="610" y="{ay+20}" font-family="{FONT_MONO}" font-size="9.5" fill="#64748B">{esc(ac)}</text>')
        parts.append(f'<rect x="740" y="{ay+5}" width="168" height="22" rx="11" fill="{bg}"/>')
        parts.append(f'<text x="824" y="{ay+19.5}" font-family="{FONT_SANS}" font-size="9.5" font-weight="700" fill="{fg}" text-anchor="middle">{esc(ast)}</text>')

    # Access Guard Callout
    parts.append('<rect x="64" y="854" width="872" height="196" rx="8" fill="#FDECEA" stroke="#D32F2F" stroke-width="1.5"/>')
    parts.append(f'<text x="84" y="882" font-family="{FONT_SANS}" font-size="13" font-weight="700" fill="#5D1010">Comportamento de Bloqueio RBAC (HTTP 403 + Registro Automático em T71)</text>')
    blk_lines = [
        "• Se Visitante (L0), Cliente (L1) ou Vendedor (L2/L3) acessar /admin ou /api/v1/admin/*, o AccessControlGuard bloqueia com 403.",
        "• Se Auditoria (L4 — Marina) tentar alterar papéis, criar voucher ou moderar vendedor, recebe 403 mantendo leitura em logs e KPIs.",
        "• No App Mobile Kivy, AdminScreen só abre se ctrl.can_access_admin() retornar True; caso contrário permanece bloqueada.",
    ]
    for idx, bl in enumerate(blk_lines):
        parts.append(f'<text x="84" y="{912 + idx*24}" font-family="{FONT_SANS}" font-size="11" fill="#5D1010">{esc(bl)}</text>')

    # Right: Admin Endpoints + Full 17 Permissions Matrix (x=984, y=106, w=576, h=970)
    parts.append(card_panel(984, 106, 576, 970, "2. APIs Admin (/api/v1/admin/*) & 17 Permissões", "RBAC GRANULAR"))
    apis = [
        ("GET", "/api/v1/admin/dashboard", "L4 / L5", "KPIs globais da plataforma"),
        ("GET", "/api/v1/admin/users", "L5 ADMIN", "Lista usuários e papéis RBAC"),
        ("POST", "/api/v1/admin/users/{id}/roles", "L5 ADMIN", "Atribui / revoga perfis"),
        ("GET/POST", "/api/v1/admin/vouchers", "L5 ADMIN", "Cria/atualiza cupons (TREVO35)"),
        ("GET/POST", "/api/v1/admin/sellers/{id}/level", "L5 ADMIN", "Gerencia Selo Nível Ouro"),
        ("GET", "/api/v1/admin/payment-errors", "L4 / L5", "Erros Bitcoin / Gateways (T60)"),
        ("GET/DEL", "/api/v1/admin/reviews", "L5 ADMIN", "Modera avaliações impróprias"),
        ("GET", "/api/v1/admin/audit", "L4 / L5", "Trilha auditoria_acesso (T71)"),
    ]
    for idx, (m, ep, lvl, desc) in enumerate(apis):
        ay = 168 + idx * 54
        parts.append(f'<rect x="1006" y="{ay}" width="532" height="44" rx="5" fill="#F8FAFC" stroke="#CBD5E1"/>')
        parts.append(f'<rect x="1014" y="{ay+10}" width="66" height="22" rx="4" fill="#003461"/>')
        parts.append(f'<text x="1047" y="{ay+24.5}" font-family="{FONT_MONO}" font-size="9" font-weight="700" fill="#FFFFFF" text-anchor="middle">{esc(m)}</text>')
        parts.append(f'<text x="1090" y="{ay+20}" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="#003461">{esc(ep)}</text>')
        parts.append(f'<text x="1090" y="{ay+35}" font-family="{FONT_SANS}" font-size="9.5" fill="#64748B">{esc(desc)}</text>')
        parts.append(f'<rect x="1454" y="{ay+11}" width="74" height="20" rx="10" fill="#FFF1EB"/>')
        parts.append(f'<text x="1491" y="{ay+24.5}" font-family="{FONT_MONO}" font-size="8.8" font-weight="700" fill="#F26522" text-anchor="middle">{esc(lvl)}</text>')

    parts.append(f'<text x="1006" y="630" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#003461">As 17 Permissões Granulares (Tabela T09 permissao)</text>')
    perms_summary = [
        "01 vitrine:READ (L0–L5)        02 produto:READ (L0–L5)",
        "03 produto:UPDATE (L2, L3, L5) 04 carrinho:WRITE (L1, L5)",
        "05 trevobot:EXECUTE (L1, Bot)  06 checkout:EXECUTE (L1, L5)",
        "07 pagamento:EXECUTE (L1, L5)  08 cartao_salvo:MANAGE (L1, L5)",
        "09 avaliacao:CREATE (L1, L5)   10 auditoria:READ (L4, L5)",
        "11 painel_admin:ACCESS (L4,L5) 12 usuarios:MANAGE (L5)",
        "13 vouchers:MANAGE (L5)        14 vendedores:MODERATE (L5)",
        "15 pagamentos_erro:READ (L4,5) 16 avaliacoes:MODERATE (L5)",
        "17 parcelamento:MANAGE (L5)    Total: 7 Perfis RBAC em 4FN",
    ]
    parts.append('<rect x="1006" y="644" width="532" height="398" rx="8" fill="#0F172A"/>')
    for idx, ps in enumerate(perms_summary):
        parts.append(f'<text x="1024" y="{674 + idx*38}" font-family="{FONT_MONO}" font-size="10.5" fill="#E2E8F0">{esc(ps)}</text>')

    parts.append(board_footer("Prancha 16 — Arquitetura do Painel Administrador (/admin) & 17 Permissões RBAC"))
    return wrap_svg("\n".join(parts))


def build_personas_admin_pdf_html(svg15: str, svg16: str) -> str:
    logo_svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="110" height="110" viewBox="0 0 110 110">{svg_defs()}{clover_symbol(5, 5, 1.0)}</svg>"""
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8"/>
  <title>Trevo Digital — Personas, Níveis de Acesso e Painel Administrador</title>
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
    .doc-card {{ background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 8px; padding: 5mm; box-shadow: 0 2px 6px rgba(0,52,97,0.06); }}
    table {{ width: 100%; border-collapse: collapse; font-size: 10.2px; }}
    th {{ background: #003461; color: #FFFFFF; text-align: left; padding: 5px 7px; }}
    td {{ padding: 5px 7px; border-bottom: 1px solid #E2E8F0; vertical-align: top; }}
    tr:nth-child(even) td {{ background: #F8FAFC; }}
    code {{ font-family: {FONT_MONO}; font-size: 9.2px; background: #EBF5FC; color: #003461; padding: 1px 4px; border-radius: 3px; }}
    .doc-footer {{ position: absolute; bottom: 8mm; left: 15mm; right: 15mm; display: flex; justify-content: space-between; font-size: 10px; color: #64748B; border-top: 1px solid #CBD5E1; padding-top: 3mm; }}
  </style>
</head>
<body>
<section class="page cover">
  <div class="cover-top">
    <div style="font-size:12px; font-weight:700; letter-spacing:1.2px; color:#CBD5E1;">TREVO DIGITAL • PERSONAS, ACESSO &amp; GOVERNANÇA ADMIN</div>
    <div class="pill">L0 a L5 • RBAC 17 Permissões • Zero Markdown</div>
  </div>
  <div class="cover-hero">
    <div>{logo_svg}</div>
    <div>
      <h1 class="cover-brand">Personas &amp; Admin</h1>
      <div class="cover-sub">Níveis de Acesso, Segregação de Funções e Painel Administrativo</div>
      <p class="cover-desc">
        Documentação definitiva das <strong>6 Personas</strong> do ecossistema Trevo Digital (Visitante, Cliente, Vendedor Padrão/Ouro,
        Auditoria L4, Administrador Global L5 e TrevoBot IA), hierarquia de níveis de acesso no modelo 4FN e especificação
        completa do <strong>Painel Administrativo (/admin + /api/v1/admin/* + Kivy AdminScreen)</strong>.
      </p>
    </div>
  </div>
  <div class="cover-grid">
    <div class="cover-box" style="border-top-color:#0083CA;"><h4>6 Personas Mapeadas</h4><p>Dores, objetivos, credenciais de teste e escopo exato em cada canal.</p></div>
    <div class="cover-box" style="border-top-color:#00AFAD;"><h4>7 Perfis × 17 Permissões</h4><p>Segregação estrita entre operação comercial (L5) e auditoria read-only (L4).</p></div>
    <div class="cover-box" style="border-top-color:#F26522;"><h4>Console Admin Completo</h4><p>KPIs, RBAC, vouchers, Nível Ouro, erros Bitcoin e trilha T71 em tempo real.</p></div>
  </div>
  <div class="cover-footer">
    <span>Trevo Digital — Governança &amp; Segurança RBAC</span>
    <span>Página 1 de 4</span>
  </div>
</section>
<section class="page board-page">{svg15}</section>
<section class="page board-page">{svg16}</section>
<section class="page doc-page">
  <div class="doc-header">
    <h2>Guia de Credenciais, Escopo de Dados &amp; Matriz Completa L0–L5</h2>
    <span>IMPLEMENTAÇÃO VALIDADA NO SEED 4FN E TESTES RBAC</span>
  </div>
  <div class="doc-card">
    <table>
      <thead>
        <tr>
          <th>Nível</th><th>Perfil RBAC</th><th>Persona / Conta Demo</th><th>Credencial Local</th><th>Escopo Permitido</th><th>Bloqueios Garantidos (403)</th>
        </tr>
      </thead>
      <tbody>
        <tr><td><strong>L0</strong></td><td><code>VISITANTE</code></td><td>Lucas Mendes (Anônimo)</td><td>Sem login</td><td><code>vitrine:READ</code>, <code>produto:READ</code></td><td>Checkout, TrevoBot, Avaliação, <code>/admin</code></td></tr>
        <tr><td><strong>L1</strong></td><td><code>CLIENTE</code></td><td>Jairo (<code>jairo.msd@hotmail.com</code>)</td><td><code>trevo123</code> (Bio OK)</td><td>Carrinho, TrevoBot, Checkout, Pagamento, Cartões próprios, Avaliação</td><td>Editar catálogo, <code>/admin</code>, auditoria</td></tr>
        <tr><td><strong>L2</strong></td><td><code>VENDEDOR</code></td><td>KOROVA (<code>hello@korova.eco</code>)</td><td>OAuth / Seller</td><td>Catálogo próprio (<code>produto:UPDATE</code>), leitura de vitrine</td><td>Produtos de terceiros, <code>/admin</code>, selo Ouro manual</td></tr>
        <tr><td><strong>L3</strong></td><td><code>VENDEDOR_OURO</code></td><td>Clara / PalmierVert (<code>contato@palmiervert.eco</code>)</td><td><code>palmier123</code></td><td>Catálogo próprio + destaque Selo Ouro + specs Provenance</td><td><code>/admin</code>, usuários, vouchers globais</td></tr>
        <tr><td><strong>L4</strong></td><td><code>SUPORTE_AUDITORIA</code></td><td>Marina Costa (<code>marina.audit@trevodigital.com.br</code>)</td><td><code>audit123</code></td><td><code>painel_admin:ACCESS</code>, <code>auditoria:READ</code>, <code>pagamentos_erro:READ</code></td><td>Qualquer escrita: usuários, vouchers, vendedores, moderação</td></tr>
        <tr><td><strong>L5</strong></td><td><code>ADMIN</code></td><td>Rafael Oliveira (<code>admin@trevodigital.com.br</code>)</td><td><code>admin#trevo</code> (Bio OK)</td><td>Todas as <strong>17 permissões</strong>: KPIs, RBAC, Vouchers, Vendedores, Moderação, Auditoria</td><td>Nenhuma (toda ação registrada com trilha em T71)</td></tr>
      </tbody>
    </table>
  </div>
  <div class="doc-footer">
    <span>Trevo Digital — Personas, Níveis de Acesso e Painel Administrador</span>
    <span>Página 4 de 4</span>
  </div>
</section>
</body>
</html>
"""


def main() -> int:
    SVG_MODEL_DIR.mkdir(parents=True, exist_ok=True)
    PDF_MODEL_DIR.mkdir(parents=True, exist_ok=True)

    svg15 = build_board_15_personas()
    svg16 = build_board_16_admin()

    p15 = SVG_MODEL_DIR / "15-personas-jornadas-e-niveis-acesso.svg"
    p16 = SVG_MODEL_DIR / "16-arquitetura-painel-administrador-rbac.svg"
    p15.write_text(svg15, encoding="utf-8")
    p16.write_text(svg16, encoding="utf-8")
    print(f"[SVG] Generated {p15.relative_to(ROOT)}")
    print(f"[SVG] Generated {p16.relative_to(ROOT)}")

    browser = find_browser()
    with tempfile.TemporaryDirectory() as tmp_dir_str:
        tmp_dir = Path(tmp_dir_str)
        for slug, title, s in [
            ("15-personas-jornadas-e-niveis-acesso", "Prancha 15 — Personas e Níveis de Acesso", svg15),
            ("16-arquitetura-painel-administrador-rbac", "Prancha 16 — Painel Administrador RBAC", svg16),
        ]:
            h_path = tmp_dir / f"{slug}.html"
            h_path.write_text(build_board_pdf_html(s, title), encoding="utf-8")
            out_pdf = PDF_MODEL_DIR / f"{slug}.pdf"
            render_pdf(browser, h_path, out_pdf)
            print(f"[PDF] Generated {out_pdf.relative_to(ROOT)}")

        man_html = tmp_dir / "personas_admin.html"
        man_html.write_text(build_personas_admin_pdf_html(svg15, svg16), encoding="utf-8")
        man_pdf = PDF_DIR / "Trevo-Digital-Personas-Niveis-Acesso-e-Admin.pdf"
        render_pdf(browser, man_html, man_pdf)
        print(f"[PDF] Generated {man_pdf.relative_to(ROOT)}")

    print("[DONE] Personas, Access Levels & Admin SVG/PDF documentation generated.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
