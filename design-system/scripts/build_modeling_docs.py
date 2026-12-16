"""
Trevo Digital — Gerador de Modelagem Completa em SVG e PDF (Zero Markdown)
Gera:
- DDL SQL (71 tabelas 4FN) e Dicionário de Dados JSON
- Prancha 07: Diagrama de Casos de Uso (UML)
- Prancha 08: Diagrama de Classes (UML)
- Prancha 09: Diagramas de Sequência (UML - 3 fluxos)
- Prancha 10: Diagrama & Matriz de Acesso (RBAC + Segurança)
- Prancha 11: MER Conceitual & Normalização Passo a Passo (1FN -> 4FN)
- Prancha 12: DER Físico 4FN Parte 1 (Domínios 1 a 5 — 37 tabelas)
- Prancha 13: DER Físico 4FN Parte 2 (Domínios 6 a 10 — 34 tabelas)
- Master SVG consolidado de Modelagem
- PDFs individuais das 7 pranchas + Manual Completo de Modelagem (~19 páginas)
"""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from build_assets import (  # noqa: E402
    FONT_BRAND,
    FONT_MONO,
    FONT_SANS,
    H,
    PDF_DIR,
    ROOT,
    SVG_DIR,
    W,
    board_footer,
    board_header,
    card_panel,
    clover_symbol,
    esc,
    extract_inner_svg,
    find_browser,
    render_pdf,
    svg_defs,
    wrap_lines,
    wrap_svg,
    build_board_pdf_html,
)
from schema_4fn_data import DOMAINS, TABLES_4FN, generate_sql_ddl  # noqa: E402

SVG_MODEL_DIR = SVG_DIR / "modelagem"
PDF_MODEL_DIR = PDF_DIR / "modelagem"
SCHEMA_DIR = ROOT / "data" / "schema"


def actor_figure(x: float, y: float, label: str, sub: str = "", color: str = "#003461") -> str:
    return f"""
  <g transform="translate({x},{y})">
    <circle cx="0" cy="-22" r="9" fill="#FFFFFF" stroke="{color}" stroke-width="2"/>
    <line x1="0" y1="-13" x2="0" y2="8" stroke="{color}" stroke-width="2"/>
    <line x1="-13" y1="-4" x2="13" y2="-4" stroke="{color}" stroke-width="2"/>
    <line x1="0" y1="8" x2="-10" y2="23" stroke="{color}" stroke-width="2"/>
    <line x1="0" y1="8" x2="10" y2="23" stroke="{color}" stroke-width="2"/>
    <text x="0" y="38" font-family="{FONT_SANS}" font-size="11" font-weight="700" fill="{color}" text-anchor="middle">{esc(label)}</text>
    {f'<text x="0" y="51" font-family="{FONT_SANS}" font-size="9.5" fill="#64748B" text-anchor="middle">{esc(sub)}</text>' if sub else ''}
  </g>
"""


def usecase_oval(cx: float, cy: float, rx: float, ry: float, code: str, title: str, fill: str = "#FFFFFF", stroke: str = "#0083CA") -> str:
    return f"""
  <g>
    <ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{stroke}" stroke-width="1.6" filter="url(#shadow-xs)"/>
    <text x="{cx}" y="{cy-3}" font-family="{FONT_MONO}" font-size="9" font-weight="700" fill="#0083CA" text-anchor="middle">{esc(code)}</text>
    <text x="{cx}" y="{cy+11}" font-family="{FONT_SANS}" font-size="10.5" font-weight="600" fill="#003461" text-anchor="middle">{esc(title)}</text>
  </g>
"""


# ==============================================================================
# PRANCHA 07: DIAGRAMA DE CASOS DE USO (UML)
# ==============================================================================
def build_board_07_use_cases() -> str:
    parts = [
        board_header(
            "07 / 13",
            "Diagrama UML de Casos de Uso — Plataforma Trevo Digital",
            "6 Atores, 24 Casos de Uso em 5 pacotes funcionais (Mobile Kivy + Web Desktop SEO)",
            "UML 2.5  •  USE CASE DIAGRAM",
        )
    ]

    # System Boundary
    parts.append('<rect x="200" y="102" width="1195" height="978" rx="14" fill="#FFFFFF" stroke="#003461" stroke-width="2" filter="url(#shadow-sm)"/>')
    parts.append('<rect x="200" y="102" width="1195" height="36" rx="12" fill="#003461"/>')
    parts.append(f'<text x="798" y="125" font-family="{FONT_SANS}" font-size="14" font-weight="700" fill="#FFFFFF" text-anchor="middle">SISTEMA TREVO DIGITAL E-COMMERCE (MOBILE KIVY + WEB DESKTOP FASTAPI/JINJA2)</text>')

    # Actors Left
    parts.append(actor_figure(95, 220, "Visitante", "(Não autenticado)", "#555555"))
    parts.append(actor_figure(95, 480, "Cliente", "(Comprador)", "#003461"))
    parts.append(actor_figure(95, 760, "Vendedor", "(Nível Ouro / Padrão)", "#F26522"))
    # Inheritance Visitante <- Cliente
    parts.append('<line x1="95" y1="442" x2="95" y2="282" stroke="#003461" stroke-width="1.5"/>')
    parts.append('<polygon points="95,274 88,286 102,286" fill="#FFFFFF" stroke="#003461" stroke-width="1.5"/>')

    # Actors Right
    parts.append(actor_figure(1495, 250, "OAuth / Biometria", "(Google/Apple/MS)", "#0083CA"))
    parts.append(actor_figure(1495, 530, "TrevoBot IA", "(Assistente Virtual)", "#00AFAD"))
    parts.append(actor_figure(1495, 830, "Gateways & Logística", "(PIX/BTC/Cartão/CEP)", "#D97706"))

    # 5 Subsystem Packages inside System Boundary
    pkgs = [
        (224, 152, 558, 220, "PACOTE 1 • AUTENTICAÇÃO & PERFIL", "#003461"),
        (812, 152, 558, 220, "PACOTE 2 • DESCOBERTA, CATÁLOGO & SEO WEB", "#0083CA"),
        (224, 392, 558, 232, "PACOTE 3 • PRODUTO (DIF. 1) & CARRINHO", "#00AFAD"),
        (812, 392, 558, 340, "PACOTE 4 • CHECKOUT 6 ETAPAS & TREVOBOT", "#F26522"),
        (224, 644, 1146, 414, "PACOTE 5 • PAGAMENTOS, PÓS-COMPRA, VENDEDOR & AVALIAÇÃO DESKTOP (DIF. 2)", "#003461"),
    ]
    for px, py, pw, ph, ptitle, pcol in pkgs:
        parts.append(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="10" fill="#F8FAFC" stroke="{pcol}" stroke-width="1.4" stroke-dasharray="6 3"/>')
        parts.append(f'<text x="{px+14}" y="{py+20}" font-family="{FONT_SANS}" font-size="11" font-weight="800" fill="{pcol}">{esc(ptitle)}</text>')

    # Package 1 Use Cases
    parts.append(usecase_oval(354, 212, 108, 24, "UC01", "Autenticar via E-mail/Senha"))
    parts.append(usecase_oval(634, 212, 108, 24, "UC02", "Login Social (Google/Apple/MS)"))
    parts.append(usecase_oval(354, 282, 108, 24, "UC03", "Autenticar por Biometria"))
    parts.append(usecase_oval(634, 282, 108, 24, "UC04", "Recuperar Senha / Criar Conta"))
    parts.append(usecase_oval(494, 338, 122, 22, "UC05", "Gerenciar Endereços e Cartões"))

    # Package 2 Use Cases
    parts.append(usecase_oval(948, 212, 112, 24, "UC06", "Buscar Produtos / Vendedores"))
    parts.append(usecase_oval(1230, 212, 112, 24, "UC07", "Navegar Categorias Temáticas"))
    parts.append(usecase_oval(948, 282, 112, 24, "UC08", "Carregar Mais (Mobile)"))
    parts.append(usecase_oval(1230, 282, 112, 24, "UC09", "Paginar Catálogo SEO (Web)"))
    parts.append(usecase_oval(1089, 338, 134, 22, "UC10", "Visualizar Vitrine Multi-Moeda"))

    # Package 3 Use Cases
    parts.append(usecase_oval(354, 454, 110, 24, "UC11", "Visualizar Detalhe do Produto"))
    parts.append(usecase_oval(634, 454, 110, 24, "UC12", "Calcular Parcelas & Frete CEP"))
    parts.append(usecase_oval(354, 524, 110, 24, "UC13", "Inspecionar Rastreio Blockchain"))
    parts.append(usecase_oval(634, 524, 110, 24, "UC14", "Adicionar / Gerir Carrinho"))
    parts.append(usecase_oval(494, 586, 126, 22, "UC15", "Favoritar / Compartilhar Item"))

    # Package 4 Use Cases
    parts.append(usecase_oval(948, 456, 112, 24, "UC16", "Conversar com TrevoBot IA"))
    parts.append(usecase_oval(1230, 456, 112, 24, "UC17", "Aplicar Voucher (TREVO35)"))
    parts.append(usecase_oval(948, 536, 112, 24, "UC18", "Selecionar Seguro (5%/3%/0%)"))
    parts.append(usecase_oval(1230, 536, 112, 24, "UC19", "Escolher Endereço & Data"))
    parts.append(usecase_oval(1089, 616, 138, 24, "UC20", "Revisar Resumo da Compra"))
    parts.append(usecase_oval(1089, 686, 138, 24, "UC21", "Selecionar Meio de Pagamento"))

    # Package 5 Use Cases
    parts.append(usecase_oval(364, 720, 114, 24, "UC22", "Pagar via Cartão (1x–11x)"))
    parts.append(usecase_oval(648, 720, 114, 24, "UC23", "Pagar via PIX Copia e Cola"))
    parts.append(usecase_oval(932, 720, 114, 24, "UC24", "Pagar via Bitcoin / Boleto"))
    parts.append(usecase_oval(364, 810, 122, 24, "UC25", "Confirmar Pedido (Sucesso)"))
    parts.append(usecase_oval(648, 810, 124, 24, "UC26", "Tratar Erro Bitcoin & Retry"))
    parts.append(usecase_oval(932, 810, 128, 24, "UC27", "Avaliar Produto (Modal Web)"))
    parts.append(usecase_oval(490, 916, 132, 24, "UC28", "Gerir Catálogo & Selo Ouro"))
    parts.append(usecase_oval(880, 916, 132, 24, "UC29", "Receber Notificações & Auditar"))

    # Include / Extend dashed relations
    # UC01 <<extend>> UC03
    parts.append('<line x1="354" y1="258" x2="354" y2="238" stroke="#64748B" stroke-width="1.2" stroke-dasharray="4 3" marker-end="url(#arrow-navy)"/>')
    parts.append(f'<text x="398" y="252" font-family="{FONT_SANS}" font-size="9" fill="#64748B">«extend»</text>')
    # UC11 <<include>> UC12
    parts.append('<line x1="464" y1="454" x2="522" y2="454" stroke="#0083CA" stroke-width="1.2" stroke-dasharray="4 3" marker-end="url(#arrow-blue)"/>')
    parts.append(f'<text x="493" y="446" font-family="{FONT_SANS}" font-size="9" fill="#0083CA" text-anchor="middle">«include»</text>')
    # UC16 <<extend>> UC17
    parts.append('<line x1="1118" y1="456" x2="1062" y2="456" stroke="#F26522" stroke-width="1.2" stroke-dasharray="4 3" marker-end="url(#arrow-blue)"/>')
    parts.append(f'<text x="1090" y="448" font-family="{FONT_SANS}" font-size="9" fill="#F26522" text-anchor="middle">«extend»</text>')
    # UC24 <<extend>> UC26
    parts.append('<line x1="772" y1="810" x2="860" y2="742" stroke="#D32F2F" stroke-width="1.2" stroke-dasharray="4 3" marker-end="url(#arrow-red)"/>')
    parts.append(f'<text x="822" y="790" font-family="{FONT_SANS}" font-size="9" fill="#D32F2F">«extend» (falha)</text>')
    # UC25 <<extend>> UC27 (curved cleanly above UC26)
    parts.append('<path d="M824,796 Q648,748 468,796" fill="none" stroke="#003461" stroke-width="1.2" stroke-dasharray="4 3" marker-end="url(#arrow-navy)"/>')
    parts.append(f'<text x="648" y="766" font-family="{FONT_SANS}" font-size="9" fill="#003461" text-anchor="middle">pós-compra</text>')

    # Actor lines (clean direct links)
    actor_links = [
        # Visitante -> UC06, UC07, UC11
        (114, 210, 836, 212, "#94A3B8"),
        (114, 224, 244, 454, "#94A3B8"),
        # Cliente -> UC01, UC14, UC18, UC20, UC22, UC27
        (114, 460, 246, 212, "#003461"),
        (114, 480, 524, 524, "#003461"),
        (114, 490, 836, 536, "#003461"),
        (114, 505, 250, 720, "#003461"),
        (114, 515, 804, 810, "#003461"),
        # Vendedor -> UC28
        (114, 760, 358, 916, "#F26522"),
        # OAuth -> UC02
        (1476, 240, 742, 212, "#0083CA"),
        # TrevoBot -> UC16
        (1476, 520, 1060, 456, "#00AFAD"),
        # Gateways -> UC12, UC22, UC23, UC24
        (1476, 810, 744, 454, "#D97706"),
        (1476, 825, 1046, 720, "#D97706"),
        (1476, 835, 762, 720, "#D97706"),
    ]
    for x1, y1, x2, y2, lcol in actor_links:
        parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{lcol}" stroke-width="1.2" opacity="0.72"/>')

    # Legend strip bottom
    parts.append('<rect x="224" y="976" width="1146" height="62" rx="8" fill="#FFFFFF" stroke="#CBD5E1"/>')
    parts.append(f'<text x="242" y="1000" font-family="{FONT_SANS}" font-size="11.5" font-weight="700" fill="#003461">Legenda UML 2.5:</text>')
    parts.append(f'<text x="366" y="1000" font-family="{FONT_SANS}" font-size="11" fill="#475569">─── Associação Ator ↔ Caso de Uso    - - ▷ «include» (Obrigatório)    - - ▷ «extend» (Condicional/Opcional)    ──▷ Generalização (Cliente herda Visitante)</text>')
    parts.append(f'<text x="242" y="1022" font-family="{FONT_SANS}" font-size="10.5" fill="#64748B">Diferenciais do Desafio: UC11–UC13 (Tela de Produto + Rastreio Blockchain) e UC27 (Modal de Avaliação Desktop com tags sustentáveis e upload de foto).</text>')

    parts.append(board_footer("Prancha 07 — Diagrama UML de Casos de Uso"))
    return wrap_svg("\n".join(parts))


# ==============================================================================
# PRANCHA 08: DIAGRAMA DE CLASSES (UML)
# ==============================================================================
def uml_class_box(x: float, y: float, w: float, header_bg: str, stereotype: str, name: str, attrs: list[str], methods: list[str]) -> tuple[str, float]:
    row_h = 15
    h_head = 38 if stereotype else 26
    h_attrs = max(18, len(attrs) * row_h + 10)
    h_meths = max(18, len(methods) * row_h + 10)
    total_h = h_head + h_attrs + h_meths
    out = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{total_h}" rx="6" fill="#FFFFFF" stroke="{header_bg}" stroke-width="1.5" filter="url(#shadow-xs)"/>',
        f'<path d="M{x},{y+6} Q{x},{y} {x+6},{y} H{x+w-6} Q{x+w},{y} {x+w},{y+6} V{y+h_head} H{x} Z" fill="{header_bg}"/>',
    ]
    if stereotype:
        out.append(f'<text x="{x+w/2}" y="{y+14}" font-family="{FONT_MONO}" font-size="9" fill="#E2E8F0" text-anchor="middle">«{esc(stereotype)}»</text>')
        out.append(f'<text x="{x+w/2}" y="{y+30}" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#FFFFFF" text-anchor="middle">{esc(name)}</text>')
    else:
        out.append(f'<text x="{x+w/2}" y="{y+18}" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#FFFFFF" text-anchor="middle">{esc(name)}</text>')
    # Attributes
    ay = y + h_head + 15
    for idx, a in enumerate(attrs):
        out.append(f'<text x="{x+10}" y="{ay + idx*row_h}" font-family="{FONT_MONO}" font-size="9.5" fill="#334155">{esc(a)}</text>')
    sep_y = y + h_head + h_attrs
    out.append(f'<line x1="{x}" y1="{sep_y}" x2="{x+w}" y2="{sep_y}" stroke="#CBD5E1" stroke-width="1"/>')
    # Methods
    my = sep_y + 15
    for idx, m in enumerate(methods):
        out.append(f'<text x="{x+10}" y="{my + idx*row_h}" font-family="{FONT_MONO}" font-size="9.5" fill="#003461">{esc(m)}</text>')
    return "\n  ".join(out), total_h


def build_board_08_classes() -> str:
    parts = [
        board_header(
            "08 / 13",
            "Diagrama UML de Classes — Arquitetura Python (Core, JSON Repo, Kivy & FastAPI)",
            "Classes de Domínio, Serviços de Negócio, Persistência JSON Local e Camadas de Apresentação",
            "UML 2.5  •  CLASS DIAGRAM",
        )
    ]

    # Package containers
    parts.append('<rect x="34" y="102" width="1020" height="632" rx="10" fill="#FFFFFF" stroke="#003461" stroke-width="1.5"/>')
    parts.append(f'<text x="50" y="124" font-family="{FONT_SANS}" font-size="12" font-weight="800" fill="#003461">PACOTE: core.models (Entidades de Domínio Compartilhadas)</text>')

    parts.append('<rect x="1074" y="102" width="492" height="632" rx="10" fill="#F8FAFC" stroke="#0083CA" stroke-width="1.5"/>')
    parts.append(f'<text x="1090" y="124" font-family="{FONT_SANS}" font-size="12" font-weight="800" fill="#0083CA">PACOTE: core.services &amp; data.repository</text>')

    parts.append('<rect x="34" y="750" width="756" height="330" rx="10" fill="#F8FAFC" stroke="#003461" stroke-width="1.5"/>')
    parts.append(f'<text x="50" y="772" font-family="{FONT_SANS}" font-size="12" font-weight="800" fill="#003461">PACOTE: mobile_kivy (App Kivy Puro .kv)</text>')

    parts.append('<rect x="810" y="750" width="756" height="330" rx="10" fill="#F8FAFC" stroke="#00AFAD" stroke-width="1.5"/>')
    parts.append(f'<text x="826" y="772" font-family="{FONT_SANS}" font-size="12" font-weight="800" fill="#003461">PACOTE: web_desktop (FastAPI + Jinja2 SSR SEO)</text>')

    # Domain Classes inside core.models
    c_user, _ = uml_class_box(54, 140, 230, "#003461", "dataclass", "Usuario", [
        "+ id: UUID",
        "+ nome: str",
        "+ email: str",
        "+ perfis: list[str]",
        "+ biometria_ativa: bool",
    ], [
        "+ autenticar(senha: str): bool",
        "+ tem_permissao(rec, acao): bool",
    ])
    parts.append(c_user)

    c_vend, _ = uml_class_box(54, 344, 230, "#F26522", "dataclass", "Vendedor", [
        "+ id: UUID",
        "+ nome_fantasia: str",
        "+ nivel: str  # OURO",
        "+ nota_media: Decimal",
        "+ selos: list[str]",
    ], [
        "+ eh_nivel_ouro(): bool",
    ])
    parts.append(c_vend)

    c_prod, _ = uml_class_box(320, 140, 240, "#003461", "dataclass", "Produto", [
        "+ id: UUID",
        "+ slug_seo: str",
        "+ titulo: str",
        "+ preco_atual: Decimal",
        "+ preco_original: Decimal?",
        "+ nota: Decimal",
        "+ tags_logistica: list[str]",
        "+ tema_categoria: str",
    ], [
        "+ parcelas_sem_juros(n): Decimal",
        "+ to_schema_org(): dict",
    ])
    parts.append(c_prod)

    c_prov, _ = uml_class_box(320, 384, 240, "#1E8E3E", "dataclass", "RastreioBlockchain", [
        "+ rede: str  # Ethereum",
        "+ co2_kg: Decimal",
        "+ distancia_km: Decimal",
        "+ certificacoes: list[str]",
        "+ qr_hash: str",
    ], [
        "+ gerar_url_verificacao(): str",
    ])
    parts.append(c_prov)

    c_aval, _ = uml_class_box(320, 548, 240, "#D97706", "dataclass", "AvaliacaoProduto", [
        "+ id: UUID",
        "+ nota_estrelas: int  # 1..5",
        "+ tags: list[str]",
        "+ comentario: str",
        "+ fotos: list[str]",
    ], [
        "+ validar_tamanho(): bool",
    ])
    parts.append(c_aval)

    c_cart, _ = uml_class_box(596, 140, 224, "#00AFAD", "dataclass", "Carrinho", [
        "+ id: UUID",
        "+ itens: list[ItemCarrinho]",
        "+ voucher: Voucher?",
        "+ seguro: TipoSeguro",
    ], [
        "+ calcular_subtotal(): Decimal",
        "+ aplicar_voucher(cod): bool",
    ])
    parts.append(c_cart)

    c_order, _ = uml_class_box(596, 336, 224, "#003461", "dataclass", "Pedido", [
        "+ id: UUID",
        "+ endereco: Endereco",
        "+ data_prevista: date",
        "+ valor_total_final: Decimal",
        "+ status: StatusPedido",
    ], [
        "+ confirmar_pagamento(): void",
        "+ registrar_erro(motivo): void",
    ])
    parts.append(c_order)

    c_pay, _ = uml_class_box(846, 140, 190, "#0083CA", "abstract", "Pagamento", [
        "+ id_transacao: UUID",
        "+ valor: Decimal",
        "+ status: str",
    ], [
        "+ processar()* : bool",
    ])
    parts.append(c_pay)

    c_pix, _ = uml_class_box(846, 290, 190, "#00AFAD", "subclass", "PagamentoPIX", [
        "+ codigo_bcb: str",
    ], [
        "+ processar(): bool",
    ])
    parts.append(c_pix)

    c_btc, _ = uml_class_box(846, 404, 190, "#D97706", "subclass", "PagamentoBitcoin", [
        "+ endereco_btc: str",
        "+ valor_btc: Decimal",
    ], [
        "+ processar(): bool",
    ])
    parts.append(c_btc)

    c_card, _ = uml_class_box(846, 532, 190, "#003461", "subclass", "PagamentoCartao", [
        "+ ultimos_4: str",
        "+ parcelas: int  # 1..11",
    ], [
        "+ processar(): bool",
    ])
    parts.append(c_card)

    # Services & Repository inside right container
    c_repo_if, _ = uml_class_box(1096, 140, 448, "#003461", "interface", "IRepository", [
        "- source_uri: str",
    ], [
        "+ listar_produtos(cat, page, per_page): Page",
        "+ salvar_pedido(pedido: Pedido): void",
        "+ salvar_avaliacao(aval: AvaliacaoProduto): void",
    ])
    parts.append(c_repo_if)

    c_json_repo, _ = uml_class_box(1096, 292, 448, "#D97706", "implementation", "LocalJsonRepository", [
        "- store_path: Path  # data/store.json",
        "- seed_path: Path   # data/seed.json",
        "- _lock: threading.Lock",
    ], [
        "+ ensure_seed(): void",
        "- _write_atomic(payload: dict): void",
    ])
    parts.append(c_json_repo)

    c_pricing, _ = uml_class_box(1096, 456, 216, "#F26522", "service", "PricingService", [
        "+ VOUCHER_TREVO35 = 0.35",
    ], [
        "+ calc_seguro(total, tipo)",
        "+ calc_parcelas(total, n)",
        "+ converter_btc(brl): Decimal",
    ])
    parts.append(c_pricing)

    c_bot, _ = uml_class_box(1328, 456, 216, "#00AFAD", "service", "TrevoBotService", [
        "- intencoes: list[dict]",
    ], [
        "+ responder(msg: str): dict",
        "+ sugerir_voucher(): str",
    ])
    parts.append(c_bot)

    c_rbac, _ = uml_class_box(1096, 594, 448, "#003461", "security", "AccessControlGuard", [
        "- matriz_rbac: dict[str, set[str]]",
    ], [
        "+ verificar(usuario: Usuario, recurso: str, acao: str): bool",
        "+ auditar_evento(usuario, recurso, permitido: bool): void",
    ])
    parts.append(c_rbac)

    # Mobile Kivy Classes
    c_kapp, _ = uml_class_box(54, 788, 224, "#003461", "kivy.app.App", "TrevoMobileApp", [
        "+ theme: ThemeManager",
        "+ repo: LocalJsonRepository",
        "+ screen_mgr: ScreenManager",
    ], [
        "+ build(): Widget",
        "+ trocar_tema(cat_slug): void",
    ])
    parts.append(c_kapp)

    c_ktheme, _ = uml_class_box(300, 788, 224, "#F26522", "theme", "ThemeManager", [
        "+ tokens: dict  # json",
        "+ header_rgba: tuple",
    ], [
        "+ hex_to_rgba(hex_str): tuple",
        "+ aplicar_tema(slug): void",
    ])
    parts.append(c_ktheme)

    c_kwidget, _ = uml_class_box(546, 788, 224, "#0083CA", "kivy.uix", "TDWidgets (.kv)", [
        "+ TDTopBar / TDSearchBar",
        "+ TDProductCard / TDStepper",
        "+ TDTrevoBot / TDModals",
    ], [
        "+ on_comprar(): void",
        "+ on_copiar_voucher(): void",
    ])
    parts.append(c_kwidget)

    # Web Desktop Classes
    c_wapp, _ = uml_class_box(830, 788, 232, "#00AFAD", "FastAPI", "TrevoWebApp", [
        "+ templates: Jinja2Templates",
        "+ repo: LocalJsonRepository",
        "+ guard: AccessControlGuard",
    ], [
        "+ home_ssr(page, cat): HTML",
        "+ produto_ssr(slug): HTML",
    ])
    parts.append(c_wapp)

    c_wseo, _ = uml_class_box(1082, 788, 226, "#003461", "seo", "SeoPaginatorHelper", [
        "+ per_page: int = 12",
    ], [
        "+ paginar(items, page): dict",
        "+ gerar_json_ld(produto): str",
    ])
    parts.append(c_wseo)

    c_wmodal, _ = uml_class_box(1328, 788, 220, "#D97706", "controller", "AvaliacaoController", [
        "+ tags_padrao: list[str]",
    ], [
        "+ post_avaliacao(id, form)",
        "+ validar_estrelas(1..5)",
    ])
    parts.append(c_wmodal)

    # UML Relationships (lines & markers)
    # Vendedor 1 -- 1..* Produto
    parts.append('<line x1="284" y1="395" x2="320" y2="270" stroke="#003461" stroke-width="1.4"/>')
    parts.append(f'<text x="288" y="384" font-family="{FONT_MONO}" font-size="9" fill="#003461">1</text>')
    parts.append(f'<text x="298" y="274" font-family="{FONT_MONO}" font-size="9" fill="#003461">*</text>')
    # Produto 1 *-- 1 RastreioBlockchain
    parts.append('<line x1="440" y1="358" x2="440" y2="384" stroke="#003461" stroke-width="1.5"/>')
    # Produto 1 -- * AvaliacaoProduto
    parts.append('<line x1="440" y1="510" x2="440" y2="548" stroke="#003461" stroke-width="1.5"/>')
    # Pedido 1 -- 1..* Pagamento
    parts.append('<line x1="820" y1="400" x2="846" y2="205" stroke="#003461" stroke-width="1.4"/>')
    # Inheritance Subclasses -> Pagamento
    parts.append('<line x1="834" y1="330" x2="834" y2="580" stroke="#0083CA" stroke-width="1.4"/>')
    parts.append('<line x1="834" y1="330" x2="846" y2="330" stroke="#0083CA" stroke-width="1.4"/>')
    parts.append('<line x1="834" y1="445" x2="846" y2="445" stroke="#0083CA" stroke-width="1.4"/>')
    parts.append('<line x1="834" y1="580" x2="846" y2="580" stroke="#0083CA" stroke-width="1.4"/>')
    parts.append('<line x1="834" y1="330" x2="846" y2="235" stroke="#0083CA" stroke-width="1.4"/>')
    # LocalJsonRepository --|> IRepository
    parts.append('<line x1="1320" y1="292" x2="1320" y2="264" stroke="#003461" stroke-width="1.5" stroke-dasharray="4 3"/>')
    parts.append('<polygon points="1320,256 1314,267 1326,267" fill="#FFFFFF" stroke="#003461" stroke-width="1.5"/>')

    # Bottom notes inside Mobile & Web containers
    parts.append(f'<text x="54" y="1028" font-family="{FONT_SANS}" font-size="11" fill="#475569">• Widgets .kv customizados (sem KivyMD) garantem fidelidade exata à paleta oficial e ao espaçamento 4/8pt.</text>')
    parts.append(f'<text x="54" y="1050" font-family="{FONT_SANS}" font-size="11" fill="#475569">• TrevoMobileApp injeta LocalJsonRepository apontando para App.user_data_dir (100% offline).</text>')
    parts.append(f'<text x="830" y="1028" font-family="{FONT_SANS}" font-size="11" fill="#475569">• TrevoWebApp renderiza HTML5 semântico via Jinja2 + tokens.css com Paginação SEO e Rich Snippets.</text>')
    parts.append(f'<text x="830" y="1050" font-family="{FONT_SANS}" font-size="11" fill="#475569">• Ambos os front-ends compartilham o mesmo núcleo core/ e o mesmo formato data/store.json.</text>')

    parts.append(board_footer("Prancha 08 — Diagrama UML de Classes"))
    return wrap_svg("\n".join(parts))


# ==============================================================================
# PRANCHA 09: DIAGRAMAS DE SEQUÊNCIA (3 FLUXOS CRÍTICOS)
# ==============================================================================
def build_board_09_sequences() -> str:
    parts = [
        board_header(
            "09 / 13",
            "Diagramas UML de Sequência — Auth/Catálogo, Checkout+TrevoBot & Pagamento/Avaliação",
            "Interação temporal entre Usuário, Front (Kivy / FastAPI), Guard RBAC, Core e JSON Local",
            "UML 2.5  •  SEQUENCE DIAGRAMS (3 FLUXOS)",
        )
    ]

    def seq_panel(x: float, y: float, w: float, h: float, title: str, badge: str, actors: list[str], msgs: list[tuple[int, int, str, bool, str]]) -> str:
        out = [card_panel(x, y, w, h, title, badge)]
        col_w = (w - 40) / len(actors)
        ax_list = [x + 20 + col_w * (i + 0.5) for i in range(len(actors))]
        # Lifelines
        for i, act in enumerate(actors):
            ax = ax_list[i]
            bw = min(98, col_w - 8)
            out.append(f'<rect x="{ax - bw/2}" y="{y+56}" width="{bw}" height="28" rx="5" fill="#003461"/>')
            out.append(f'<text x="{ax}" y="{y+74}" font-family="{FONT_SANS}" font-size="9.5" font-weight="700" fill="#FFFFFF" text-anchor="middle">{esc(act)}</text>')
            out.append(f'<line x1="{ax}" y1="{y+84}" x2="{ax}" y2="{y+h-20}" stroke="#94A3B8" stroke-width="1.2" stroke-dasharray="4 3"/>')
        # Messages
        step_y = (h - 114) / max(1, len(msgs))
        for idx, (src, dst, label, is_ret, col) in enumerate(msgs):
            my = y + 108 + idx * step_y
            x1, x2 = ax_list[src], ax_list[dst]
            dash = ' stroke-dasharray="4 3"' if is_ret else ""
            marker = "url(#arrow-red)" if col == "#D32F2F" else ("url(#arrow-blue)" if col == "#0083CA" else "url(#arrow-navy)")
            if src == dst:
                out.append(f'<path d="M{x1},{my} H{x1+28} V{my+14} H{x1+4}" fill="none" stroke="{col}" stroke-width="1.3" marker-end="{marker}"/>')
                out.append(f'<text x="{x1+34}" y="{my+10}" font-family="{FONT_SANS}" font-size="9.5" font-weight="600" fill="{col}">{esc(label)}</text>')
            else:
                out.append(f'<line x1="{x1}" y1="{my}" x2="{x2}" y2="{my}" stroke="{col}" stroke-width="1.4"{dash} marker-end="{marker}"/>')
                tx = (x1 + x2) / 2
                out.append(f'<rect x="{tx - len(label)*2.7 - 4}" y="{my-13}" width="{len(label)*5.4 + 8}" height="12" rx="2" fill="#FFFFFF" opacity="0.9"/>')
                out.append(f'<text x="{tx}" y="{my-4}" font-family="{FONT_SANS}" font-size="9.2" font-weight="600" fill="{col}" text-anchor="middle">{esc(label)}</text>')
        return "\n  ".join(out)

    # Seq 1 (Left top)
    parts.append(seq_panel(
        40, 106, 748, 474,
        "1. Sequência: Autenticação, Tema Dinâmico & Paginação SEO", "FLUXO 01",
        ["Usuário", "Kivy / Web SSR", "AccessGuard", "LocalJsonRepo"],
        [
            (0, 1, "1: Login(email, senha) ou OAuth/Bio", False, "#003461"),
            (1, 3, "2: buscar_usuario(email)", False, "#0083CA"),
            (3, 1, "3: Usuario + hash Argon2id", True, "#0083CA"),
            (1, 2, "4: emitir_sessao(canal)", False, "#003461"),
            (2, 3, "5: auditar_acesso(permitido=True)", False, "#003461"),
            (0, 1, "6: Seleciona 'Moda' / Pagina ?page=2", False, "#003461"),
            (1, 1, "7: aplicar_tema('#F26522')", False, "#F26522"),
            (1, 3, "8: listar_produtos(cat, page=2)", False, "#0083CA"),
            (3, 1, "9: Página + JSON-LD Product", True, "#1E8E3E"),
        ],
    ))

    # Seq 2 (Right top)
    parts.append(seq_panel(
        812, 106, 748, 474,
        "2. Sequência: Produto, TrevoBot (TREVO35) & Checkout Etapas 1–4", "FLUXO 02",
        ["Cliente", "UI Checkout", "TrevoBotService", "PricingService", "JsonRepo"],
        [
            (0, 1, "1: Calcular Frete(CEP) + Comprar", False, "#003461"),
            (1, 3, "2: calcular_parcelas(90.00)", False, "#0083CA"),
            (0, 1, "3: Abre Chat TrevoBot na Etapa 1", False, "#003461"),
            (1, 2, "4: perguntar('Tem desconto cartão?')", False, "#0083CA"),
            (2, 1, "5: Resposta + Voucher 'TREVO35' (35%)", True, "#1E8E3E"),
            (0, 1, "6: Copia e aplica Voucher + Seguro Completo", False, "#003461"),
            (1, 3, "7: recalcular(394.70, TREVO35, 5%)", False, "#0083CA"),
            (3, 1, "8: Total Final = R$ 269,39", True, "#003461"),
            (1, 4, "9: salvar_carrinho(endereço, data, meio)", False, "#0083CA"),
        ],
    ))

    # Seq 3 (Bottom full width)
    parts.append(seq_panel(
        40, 598, 1520, 480,
        "3. Sequência: Pagamento (Cartão / PIX / Bitcoin), Recuperação de Erro & Avaliação Desktop (Diferencial 2)", "FLUXO 03",
        ["Cliente", "Checkout / Web", "PaymentService", "Gateway / Chain", "JsonRepo", "AvaliacaoCtrl"],
        [
            (0, 1, "1: Clica 'EFETUAR PAGAMENTO' (Cartão 5x ou Bitcoin)", False, "#003461"),
            (1, 2, "2: criar_transacao(pedido_id, valor=269.39)", False, "#0083CA"),
            (2, 3, "3: processar_cobranca(meio, token_ou_btc)", False, "#003461"),
            (3, 2, "4a [ALT Sucesso]: Aprovada (tx_id)", True, "#1E8E3E"),
            (2, 4, "5a: salvar_pedido(status=PAGO) + notificar", False, "#1E8E3E"),
            (1, 0, "6a: Exibe Modal 'Compra Concluída com Sucesso!'", True, "#1E8E3E"),
            (3, 2, "4b [ALT Falha BTC]: Erro(saldo/endereço/rede)", True, "#D32F2F"),
            (2, 4, "5b: registrar_erro_pagamento_log()", False, "#D32F2F"),
            (1, 0, "6b: Exibe Modal Erro '#D32F2F' + CORRIGIR E TENTAR NOVAMENTE", True, "#D32F2F"),
            (0, 5, "7 [Dif. 2 Desktop]: Envia Avaliação (4★ + tags + foto + texto)", False, "#003461"),
            (5, 4, "8: salvar_avaliacao_4fn(avaliacao, tags[], fotos[])", False, "#0083CA"),
        ],
    ))

    parts.append(board_footer("Prancha 09 — Diagramas UML de Sequência"))
    return wrap_svg("\n".join(parts))


# ==============================================================================
# PRANCHA 10: DIAGRAMA E MATRIZ DE ACESSO (RBAC & SEGURANÇA)
# ==============================================================================
def build_board_10_access() -> str:
    parts = [
        board_header(
            "10 / 13",
            "Diagrama de Acesso, Matriz RBAC & Segurança (LGPD / PCI-DSS)",
            "Fluxo de guarda de autorização, perfis, permissões granulares e proteção de dados",
            "RBAC  •  ACCESS CONTROL & SECURITY",
        )
    ]

    # Top: Access Guard Flow Diagram (x=40, y=106, w=1520, h=298)
    parts.append(card_panel(40, 106, 1520, 298, "1. Fluxo de Autenticação, Guarda RBAC e Trilha de Auditoria", "ZERO TRUST LOCAL"))

    flow_boxes = [
        (64, 174, 210, 96, "1. Canal de Entrada", "Mobile Kivy (Sessão Local)\nou Web FastAPI (Cookie HttpOnly)", "#003461"),
        (316, 174, 224, 96, "2. Identidade / Auth", "E-mail + Argon2id, Biometria,\nou OAuth (Google/Apple/MS)", "#0083CA"),
        (582, 174, 232, 96, "3. Sessão & Token", "tabela: sessao_dispositivo\nValida expiração e revogação", "#00AFAD"),
        (856, 174, 240, 96, "4. AccessControlGuard", "Cruza usuario_perfil ×\nperfil_permissao (recurso+ação)", "#F26522"),
        (1138, 174, 196, 96, "5a. Permitido (200)", "Executa caso de uso +\ngrava auditoria_acesso", "#1E8E3E"),
        (1366, 174, 170, 96, "5b. Negado (403)", "Bloqueia rota/tela +\ngrava alerta de auditoria", "#D32F2F"),
    ]
    for bx, by, bw, bh, btitle, bsub, bcol in flow_boxes:
        parts.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="8" fill="#FFFFFF" stroke="{bcol}" stroke-width="1.8" filter="url(#shadow-xs)"/>')
        parts.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="28" rx="7" fill="{bcol}"/>')
        parts.append(f'<text x="{bx+bw/2}" y="{by+19}" font-family="{FONT_SANS}" font-size="11.5" font-weight="700" fill="#FFFFFF" text-anchor="middle">{esc(btitle)}</text>')
        for li, ln in enumerate(bsub.split("\n")):
            parts.append(f'<text x="{bx+bw/2}" y="{by+52 + li*18}" font-family="{FONT_SANS}" font-size="10.5" fill="#334155" text-anchor="middle">{esc(ln)}</text>')

    for x_from, x_to in [(274, 314), (540, 580), (814, 854), (1096, 1136)]:
        parts.append(f'<line x1="{x_from}" y1="222" x2="{x_to}" y2="222" stroke="#003461" stroke-width="1.8" marker-end="url(#arrow-navy)"/>')
    parts.append('<path d="M1096,246 H1116 V306 H1451 V272" fill="none" stroke="#D32F2F" stroke-width="1.5" stroke-dasharray="4 3" marker-end="url(#arrow-red)"/>')

    # Security Rules Strip
    sec_rules = [
        ("PCI-DSS Cartões:", "Nunca armazenar CVV ou PAN completo; apenas token_gateway + ultimos_4_digitos (•••• 1111)."),
        ("LGPD & Privacidade:", "Mascaramento de endereço/CPF em logs; exportação/anonimização via id_usuario."),
        ("Compra Verificada:", "Avaliação (Dif. 2) exige FK id_pedido com status PAGO/ENTREGUE pertencente ao usuário."),
    ]
    for i, (sk, sv) in enumerate(sec_rules):
        sx = 64 + i * 498
        parts.append(f'<rect x="{sx}" y="326" width="478" height="58" rx="6" fill="#F8FAFC" stroke="#CBD5E1"/>')
        parts.append(f'<text x="{sx+14}" y="348" font-family="{FONT_SANS}" font-size="11" font-weight="700" fill="#003461">{esc(sk)}</text>')
        for li, ln in enumerate(wrap_lines(sv, 64)[:2]):
            parts.append(f'<text x="{sx+14}" y="{366 + li*14}" font-family="{FONT_SANS}" font-size="10.2" fill="#475569">{esc(ln)}</text>')

    # Bottom Left: RBAC Matrix (x=40, y=424, w=1020, h=652)
    parts.append(card_panel(40, 424, 1020, 652, "2. Matriz de Controle de Acesso (RBAC: Perfis × Recursos × Ações)", "6 PERFIS × 12 RECURSOS"))
    headers = ["Recurso / Rota / Tela", "Visitante", "Cliente", "Vendedor", "Vend. Ouro", "TrevoBot", "Admin"]
    col_xs = [64, 344, 464, 584, 704, 824, 944]
    parts.append('<rect x="60" y="486" width="980" height="32" rx="4" fill="#003461"/>')
    for hx, htxt in zip(col_xs, headers):
        parts.append(f'<text x="{hx}" y="506" font-family="{FONT_SANS}" font-size="11" font-weight="700" fill="#FFFFFF">{esc(htxt)}</text>')

    rbac_rows = [
        ("Vitrine / Busca / Paginação SEO", "R", "R", "R", "R", "R", "CRUD"),
        ("Detalhe Produto & Blockchain", "R", "R", "RU*", "RU*", "R", "CRUD"),
        ("Carrinho & Cálculo de Frete CEP", "CR*", "CRUD", "R", "R", "R", "CRUD"),
        ("Chat TrevoBot & Voucher TREVO35", "—", "RX", "—", "—", "CRUDX", "CRUD"),
        ("Checkout (Seguro, Endereço, Data)", "—", "CRU", "—", "—", "R", "CRUD"),
        ("Meios de Pagamento (PIX/BTC/Cartão)", "—", "CX", "—", "—", "—", "R"),
        ("Cartões Salvos (Tokenizados)", "—", "CRD*", "—", "—", "—", "R (Mask)"),
        ("Pedidos Próprios / Vendas", "—", "CR*", "R*", "R*", "—", "CRUD"),
        ("Modal Avaliação Desktop (Dif. 2)", "R", "C*", "R", "R", "—", "RD"),
        ("Catálogo / Estoque / Preços", "—", "—", "CRU*", "CRU*", "—", "CRUD"),
        ("Selo Nível Ouro & Destaques", "R", "R", "R", "R+Selo", "—", "CRUD"),
        ("Auditoria de Acesso & RBAC", "—", "—", "—", "—", "—", "R+Audit"),
    ]
    for idx, row in enumerate(rbac_rows):
        ry = 538 + idx * 42
        if idx % 2 == 0:
            parts.append(f'<rect x="60" y="{ry-18}" width="980" height="38" rx="4" fill="#F8FAFC"/>')
        parts.append(f'<text x="{col_xs[0]}" y="{ry+4}" font-family="{FONT_SANS}" font-size="11" font-weight="700" fill="#003461">{esc(row[0])}</text>')
        for c_idx in range(1, 7):
            val = row[c_idx]
            pill_bg = "#E2E8F0" if val == "—" else ("#E6F4EA" if "C" in val or "X" in val else "#EBF5FC")
            pill_fg = "#64748B" if val == "—" else ("#1E8E3E" if "C" in val or "X" in val else "#003461")
            cx = col_xs[c_idx]
            parts.append(f'<rect x="{cx-4}" y="{ry-11}" width="84" height="22" rx="11" fill="{pill_bg}"/>')
            parts.append(f'<text x="{cx+38}" y="{ry+4}" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="{pill_fg}" text-anchor="middle">{esc(val)}</text>')

    parts.append(f'<text x="64" y="1054" font-family="{FONT_SANS}" font-size="10.5" fill="#475569">Legenda: C=Create • R=Read • U=Update • D=Delete • X=Execute • * = Restrito ao proprietário (id_usuario / id_vendedor).</text>')

    # Bottom Right: Isolation & Channel Rules (x=1084, y=424, w=476, h=652)
    parts.append(card_panel(1084, 424, 476, 652, "3. Políticas por Perfil & Canal", "GOVERNANÇA"))
    policies = [
        ("Visitante (Sem Sessão)", "#64748B", "Navega na vitrine, usa filtros e vê avaliações públicas. Ao clicar em COMPRAR, é redirecionado para LoginScreen / /login preservando a intenção."),
        ("Cliente Autenticado", "#003461", "Acesso completo ao Carrinho, TrevoBot, Checkout em 6 etapas, PIX/BTC/Cartão e criação de avaliação apenas para pedidos entregues/pagos."),
        ("Vendedor / Nível Ouro", "#F26522", "Gerencia somente seus produtos, estoque e especificações blockchain. Selo NÍVEL OURO é atribuído automaticamente por regra (nota >= 4.5)."),
        ("TrevoBot Service", "#00AFAD", "Identidade de sistema com leitura apenas do contexto do carrinho atual e catálogo de intenções; não acessa dados de cartão ou senhas."),
        ("Admin / Operação", "#D32F2F", "Único perfil com leitura na tabela auditoria_acesso e gestão de tabela_parcelamento, vouchers e perfis RBAC."),
    ]
    for idx, (ptitle, pcol, pdesc) in enumerate(policies):
        py = 490 + idx * 114
        parts.append(f'<rect x="1106" y="{py}" width="432" height="98" rx="8" fill="#F8FAFC" stroke="#CBD5E1"/>')
        parts.append(f'<rect x="1106" y="{py}" width="6" height="98" rx="3" fill="{pcol}"/>')
        parts.append(f'<text x="1124" y="{py+24}" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#003461">{esc(ptitle)}</text>')
        for li, ln in enumerate(wrap_lines(pdesc, 56)[:3]):
            parts.append(f'<text x="1124" y="{py+44 + li*16}" font-family="{FONT_SANS}" font-size="10.5" fill="#475569">{esc(ln)}</text>')

    parts.append(board_footer("Prancha 10 — Diagrama de Acesso, Matriz RBAC & Segurança"))
    return wrap_svg("\n".join(parts))


# ==============================================================================
# PRANCHA 11: MER CONCEITUAL & PROCESSO DE NORMALIZAÇÃO (0FN -> 4FN)
# ==============================================================================
def build_board_11_mer_4fn() -> str:
    parts = [
        board_header(
            "11 / 13",
            "MER Conceitual & Processo Formal de Normalização até a 4ª Forma Normal (4FN)",
            "Eliminação de grupos repetitivos, dependências parciais/transitivas e dependências multivaloradas (MVD)",
            "MER CONCEITUAL  •  1FN → 2FN → 3FN → BCNF → 4FN",
        )
    ]

    # Top: Conceptual MER Diagram (x=40, y=106, w=1520, h=474)
    parts.append(card_panel(40, 106, 1520, 474, "1. MER — Modelo Entidade-Relacionamento Conceitual (Notação Peter Chen Estendida)", "12 ENTIDADES NUCLEARES"))

    def mer_entity(cx: float, cy: float, w: float, h: float, title: str, sub: str, col: str = "#003461") -> str:
        return (
            f'<rect x="{cx-w/2}" y="{cy-h/2}" width="{w}" height="{h}" rx="4" fill="#FFFFFF" stroke="{col}" stroke-width="2" filter="url(#shadow-xs)"/>'
            f'<text x="{cx}" y="{cy-3}" font-family="{FONT_SANS}" font-size="11.5" font-weight="700" fill="{col}" text-anchor="middle">{esc(title)}</text>'
            f'<text x="{cx}" y="{cy+12}" font-family="{FONT_SANS}" font-size="9.5" fill="#64748B" text-anchor="middle">{esc(sub)}</text>'
        )

    def mer_diamond(cx: float, cy: float, label: str, col: str = "#0083CA") -> str:
        return (
            f'<polygon points="{cx},{cy-24} {cx+54},{cy} {cx},{cy+24} {cx-54},{cy}" fill="#EBF5FC" stroke="{col}" stroke-width="1.5"/>'
            f'<text x="{cx}" y="{cy+4}" font-family="{FONT_SANS}" font-size="9.5" font-weight="700" fill="#003461" text-anchor="middle">{esc(label)}</text>'
        )

    # Lines first (behind shapes)
    mer_lines = [
        (160, 210, 440, 210, "1", "N"),
        (160, 210, 160, 355, "1", "N"),
        (440, 210, 440, 355, "1", "N"),
        (440, 355, 760, 355, "N", "M"),
        (760, 355, 760, 210, "1", "N"),
        (760, 210, 1090, 210, "1", "N"),
        (1090, 210, 1410, 210, "1", "1"),
        (1090, 210, 1090, 355, "1", "N"),
        (760, 355, 1090, 355, "1", "N"),
        (1090, 355, 1410, 355, "N", "1"),
        (760, 355, 760, 505, "1", "N"),
        (160, 355, 440, 505, "1", "N"),
    ]
    for x1, y1, x2, y2, c1, c2 in mer_lines:
        parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#94A3B8" stroke-width="1.6"/>')
        mx1 = x1 + (x2 - x1) * 0.22
        my1 = y1 + (y2 - y1) * 0.22 - 4
        mx2 = x1 + (x2 - x1) * 0.78
        my2 = y1 + (y2 - y1) * 0.78 - 4
        parts.append(f'<text x="{mx1}" y="{my1}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="#003461">{c1}</text>')
        parts.append(f'<text x="{mx2}" y="{my2}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="#003461">{c2}</text>')

    # Entities
    parts.append(mer_entity(160, 210, 154, 46, "USUARIO", "T01..T12 (RBAC/OAuth)", "#003461"))
    parts.append(mer_entity(440, 210, 154, 46, "ENDEREÇO", "T13..T18 (CEP/Cidade)", "#0083CA"))
    parts.append(mer_entity(760, 210, 160, 46, "CARRINHO", "T42..T44 (Voucher/Seg.)", "#00AFAD"))
    parts.append(mer_entity(1090, 210, 160, 46, "PEDIDO", "T45..T49 (Entrega/Itens)", "#003461"))
    parts.append(mer_entity(1410, 210, 174, 46, "TRANSAÇÃO PAGTO", "T50..T60 (PIX/BTC/Card)", "#0083CA"))

    parts.append(mer_entity(160, 355, 154, 46, "VENDEDOR", "T19..T23 (Nível Ouro)", "#F26522"))
    parts.append(mer_entity(440, 355, 164, 46, "CATEGORIA / TEMA", "T24..T26 (#F26522...)", "#F26522"))
    parts.append(mer_entity(760, 355, 166, 46, "PRODUTO", "T27..T33 (Multi-moeda)", "#003461"))
    parts.append(mer_entity(1090, 355, 166, 46, "AVALIAÇÃO (Dif. 2)", "T61..T65 (Tags & Fotos)", "#D97706"))
    parts.append(mer_entity(1410, 355, 174, 46, "TREVOBOT / AUDIT", "T66..T71 (Chat & Logs)", "#555555"))

    parts.append(mer_entity(440, 505, 176, 46, "SELO / CERTIFICAÇÃO", "T35..T36 (IBD/FairTrade)", "#1E8E3E"))
    parts.append(mer_entity(760, 505, 196, 46, "RASTREIO BLOCKCHAIN", "T34, T37 (CO₂ & Hash QR)", "#1E8E3E"))

    # Relationship Diamonds
    parts.append(mer_diamond(300, 210, "Possui"))
    parts.append(mer_diamond(925, 210, "Gera"))
    parts.append(mer_diamond(1250, 210, "Liquida"))
    parts.append(mer_diamond(600, 355, "Classifica"))
    parts.append(mer_diamond(925, 355, "Recebe"))
    parts.append(mer_diamond(760, 432, "Rastreia"))

    # Bottom: Step-by-Step Normalization (1FN -> 4FN) & JSON Mapping
    parts.append(card_panel(40, 598, 1020, 478, "2. Demonstração da Normalização (0FN → 1FN → 2FN → 3FN → BCNF → 4FN)", "ELIMINAÇÃO DE MVDs"))
    nf_steps = [
        ("0FN / 1FN (Atomicidade)", "#64748B", "Eliminação de listas e grupos repetitivos: colunas como 'tags_frete', 'fotos[]', 'itens[]' e 'parcelas' viram tabelas filhas atômicas (1 valor por célula)."),
        ("2FN (Dependência Total)", "#0083CA", "Em chaves compostas como (id_pedido, id_produto), remove atributos que dependem só de id_produto (título, descrição) → movidos para produto_traducao."),
        ("3FN & BCNF (Zero Transitividade)", "#00AFAD", "Atributos como cep → logradouro/cidade/UF, vendedor → nivel → nota_minima e moeda → simbolo são isolados em tabelas próprias de domínio."),
        ("4FN (Eliminação de Dependências Multivaloradas — MVD)", "#F26522", "Regra crucial: se A ↠ B e A ↠ C são fatos independentes, nunca juntá-los numa única tabela! Ex.: produto ↠ categorias | tags_logistica | certificacoes; avaliacao ↠ tags | fotos; vendedor ↠ idiomas | paises_atuacao; voucher ↠ meios_pagamento | categorias."),
    ]
    for idx, (ntitle, ncol, ndesc) in enumerate(nf_steps):
        ny = 660 + idx * 98
        parts.append(f'<rect x="64" y="{ny}" width="972" height="84" rx="8" fill="#F8FAFC" stroke="#CBD5E1"/>')
        parts.append(f'<rect x="64" y="{ny}" width="8" height="84" rx="4" fill="{ncol}"/>')
        parts.append(f'<text x="86" y="{ny+24}" font-family="{FONT_SANS}" font-size="12.5" font-weight="700" fill="#003461">{esc(ntitle)}</text>')
        for li, ln in enumerate(wrap_lines(ndesc, 128)[:3]):
            parts.append(f'<text x="86" y="{ny+44 + li*16}" font-family="{FONT_SANS}" font-size="11" fill="#475569">{esc(ln)}</text>')

    # Bottom Right: Summary of the 71 tables across 10 domains + JSON Local alignment
    parts.append(card_panel(1084, 598, 476, 478, "3. Distribuição das 71 Tabelas 4FN", "10 DOMÍNIOS"))
    dom_counts = [(d_id, d_name, d_col, sum(1 for x in TABLES_4FN if x["domain"] == d_id)) for d_id, d_name, d_col in DOMAINS]
    for idx, (did, dname, dcol, cnt) in enumerate(dom_counts):
        dy = 660 + idx * 34
        parts.append(f'<rect x="1106" y="{dy}" width="432" height="27" rx="5" fill="#F8FAFC" stroke="#E2E8F0"/>')
        parts.append(f'<circle cx="1122" cy="{dy+13.5}" r="5.5" fill="{dcol}"/>')
        parts.append(f'<text x="1136" y="{dy+17.5}" font-family="{FONT_SANS}" font-size="11" font-weight="700" fill="#003461">D{did:02d} • {esc(dname)}</text>')
        parts.append(f'<rect x="1456" y="{dy+4}" width="72" height="19" rx="9" fill="#EBF5FC"/>')
        parts.append(f'<text x="1492" y="{dy+17}" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="#003461" text-anchor="middle">{cnt} tabelas</text>')

    parts.append('<rect x="1106" y="1008" width="432" height="48" rx="6" fill="#003461"/>')
    parts.append(f'<text x="1322" y="1029" font-family="{FONT_SANS}" font-size="11.5" font-weight="700" fill="#FFFFFF" text-anchor="middle">TOTAL: 71 TABELAS NORMALIZADAS NA 4ª FORMA NORMAL</text>')
    parts.append(f'<text x="1322" y="1046" font-family="{FONT_SANS}" font-size="10" fill="#00AFAD" text-anchor="middle">Persistidas via LocalJsonRepository (store.json) sem SGBD externo</text>')

    parts.append(board_footer("Prancha 11 — MER Conceitual & Normalização até 4FN"))
    return wrap_svg("\n".join(parts))


# ==============================================================================
# PRANCHAS 12 & 13: DER FÍSICO 4FN (PARTE 1: 37 TABELAS | PARTE 2: 34 TABELAS)
# ==============================================================================
def der_table_box(x: float, y: float, w: float, tbl: dict, dom_color: str, max_cols: int = 5) -> tuple[str, float]:
    cols_to_show = tbl["cols"][:max_cols]
    extra = len(tbl["cols"]) - len(cols_to_show)
    row_h = 13
    hdr_h = 22
    body_h = len(cols_to_show) * row_h + (13 if extra > 0 else 0) + 8
    total_h = hdr_h + body_h
    out = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{total_h}" rx="5" fill="#FFFFFF" stroke="{dom_color}" stroke-width="1.3" filter="url(#shadow-xs)"/>',
        f'<path d="M{x},{y+5} Q{x},{y} {x+5},{y} H{x+w-5} Q{x+w},{y} {x+w},{y+5} V{y+hdr_h} H{x} Z" fill="{dom_color}"/>',
        f'<text x="{x+7}" y="{y+15}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="#FFFFFF">{esc(tbl["code"])} {esc(tbl["name"])}</text>',
    ]
    cy = y + hdr_h + 13
    for cname, ctype, ccons, _ in cols_to_show:
        tag = "PK" if "PK" in ccons else ("FK" if "FK" in ccons else "  ")
        tcol = "#D97706" if tag == "PK" else ("#0083CA" if tag == "FK" else "#64748B")
        out.append(f'<text x="{x+6}" y="{cy}" font-family="{FONT_MONO}" font-size="8.2" font-weight="700" fill="{tcol}">{tag}</text>')
        short_name = cname if len(cname) <= 20 else cname[:19] + "…"
        raw_t = ctype.split("(")[0]
        short_type = "TSTAMP" if raw_t == "TIMESTAMP" else raw_t[:8]
        out.append(f'<text x="{x+24}" y="{cy}" font-family="{FONT_MONO}" font-size="8.3" fill="#1E293B">{esc(short_name)}</text>')
        out.append(f'<text x="{x+w-6}" y="{cy}" font-family="{FONT_MONO}" font-size="7.8" fill="#64748B" text-anchor="end">{esc(short_type)}</text>')
        cy += row_h
    if extra > 0:
        out.append(f'<text x="{x+24}" y="{cy}" font-family="{FONT_SANS}" font-size="8" fill="#64748B">+{extra} atributo(s) no Dicionário</text>')
    return "\n  ".join(out), total_h


def build_der_board(part_num: str, domain_ids: list[int], title: str, subtitle: str) -> str:
    parts = [
        board_header(
            part_num,
            title,
            subtitle,
            "DER FÍSICO 4FN  •  PK / FK / CARDINALIDADES",
        )
    ]

    dom_map = {d[0]: (d[1], d[2]) for d in DOMAINS}
    sel_tables = [tbl for tbl in TABLES_4FN if tbl["domain"] in domain_ids]

    # Lay out in 6 clean columns across x=34..1566 (col width ~244, gap 14)
    n_cols = 6
    col_w = 242
    gap_x = 14
    start_x = 34
    col_ys = [110.0] * n_cols

    # Group by domain sequentially into the shortest column to pack tightly with zero overlap
    positions: dict[str, tuple[float, float, float, float]] = {}
    for tbl in sel_tables:
        _, dcol = dom_map[tbl["domain"]]
        # Pick column with smallest current y
        c_idx = min(range(n_cols), key=lambda i: col_ys[i])
        tx = start_x + c_idx * (col_w + gap_x)
        ty = col_ys[c_idx]
        box_svg, bh = der_table_box(tx, ty, col_w, tbl, dcol, max_cols=5)
        parts.append(box_svg)
        positions[tbl["name"]] = (tx, ty, col_w, bh)
        col_ys[c_idx] = ty + bh + 12

    # Draw subtle orthogonal/straight FK connectors between visible tables on the same board
    for tbl in sel_tables:
        if tbl["name"] not in positions:
            continue
        x2, y2, w2, h2 = positions[tbl["name"]]
        for _, ref_tbl, _ in tbl["fks"]:
            if ref_tbl in positions and ref_tbl != tbl["name"]:
                x1, y1, w1, h1 = positions[ref_tbl]
                sx = x1 + w1 / 2
                sy = y1 + h1 / 2
                ex = x2 + w2 / 2
                ey = y2 + h2 / 2
                parts.insert(1, f'<line x1="{sx}" y1="{sy}" x2="{ex}" y2="{ey}" stroke="#CBD5E1" stroke-width="1" stroke-dasharray="3 2" opacity="0.7"/>')

    # Domain Legend Strip at bottom
    leg_x = 34
    for did in domain_ids:
        dname, dcol = dom_map[did]
        cnt = sum(1 for x in sel_tables if x["domain"] == did)
        bw = 296
        parts.append(f'<rect x="{leg_x}" y="1054" width="{bw}" height="28" rx="6" fill="#FFFFFF" stroke="{dcol}" stroke-width="1.4"/>')
        parts.append(f'<circle cx="{leg_x+14}" cy="1068" r="5" fill="{dcol}"/>')
        parts.append(f'<text x="{leg_x+26}" y="1072" font-family="{FONT_SANS}" font-size="10" font-weight="700" fill="#003461">D{did:02d} {esc(dname)} ({cnt})</text>')
        leg_x += bw + 12

    parts.append(board_footer(f"Prancha {part_num[:2]} — DER Físico Normalizado (4FN) • {len(sel_tables)} Tabelas"))
    return wrap_svg("\n".join(parts))


# ==============================================================================
# MASTER SVG FOR MODELING (7 BOARDS)
# ==============================================================================
def build_modeling_master_svg(boards_inner: list[str]) -> str:
    gap = 60
    header_h = 120
    total_h = header_h + len(boards_inner) * H + (len(boards_inner) - 1) * gap + 60
    chunks = [
        f'<rect x="0" y="0" width="{W + 80}" height="{total_h}" fill="#E2E8F0"/>',
        f'<rect x="40" y="24" width="{W}" height="74" rx="10" fill="#003461"/>',
        clover_symbol(62, 36, 0.45),
        f'<text x="122" y="67" font-family="{FONT_BRAND}" font-size="26" fill="#FFFFFF">TrevoDigital</text>',
        f'<text x="310" y="66" font-family="{FONT_SANS}" font-size="18" font-weight="700" fill="#00AFAD">MODELAGEM COMPLETA: UML + ACESSO + MER + DER 4FN (71 TABELAS • 7 ARTBOARDS)</text>',
    ]
    for idx, inner in enumerate(boards_inner):
        yy = header_h + idx * (H + gap)
        chunks.append(f'<g transform="translate(40, {yy})">{inner}</g>')
    return wrap_svg("\n".join(chunks), width=W + 80, height=total_h)


# ==============================================================================
# COMPREHENSIVE MODELING & 4FN DATA DICTIONARY PDF
# ==============================================================================
def build_modeling_manual_html(svgs: list[str]) -> str:
    logo_svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="110" height="110" viewBox="0 0 110 110">{svg_defs()}{clover_symbol(5, 5, 1.0)}</svg>"""
    dom_map = {d[0]: (d[1], d[2]) for d in DOMAINS}

    # Paginate 71 tables into clean chunks of 9 tables per A4 landscape page
    chunk_size = 9
    table_chunks = [TABLES_4FN[i : i + chunk_size] for i in range(0, len(TABLES_4FN), chunk_size)]
    total_pages = 10 + len(table_chunks) + 1  # Cover + UC/Class/Seq/Access/Norm (4 text pages) + 5+2=7? Wait: let's count exact pages dynamically!

    pages: list[str] = []

    # 1. Cover
    pages.append(f"""
<section class="page cover">
  <div class="cover-top">
    <div style="font-size:12px; font-weight:700; letter-spacing:1.2px; color:#CBD5E1;">TREVO DIGITAL • DOCUMENTAÇÃO DE MODELAGEM &amp; DADOS</div>
    <div class="pill">UML 2.5 • RBAC • MER • DER 4FN (71 Tabelas)</div>
  </div>
  <div class="cover-hero">
    <div>{logo_svg}</div>
    <div>
      <h1 class="cover-brand">Engenharia &amp; Dados</h1>
      <div class="cover-sub">UML Completo, Controle de Acesso, MER &amp; DER na 4ª Forma Normal</div>
      <p class="cover-desc">
        Dossiê técnico completo de modelagem para o ecossistema <strong>Trevo Digital</strong> (Mobile Kivy + Web FastAPI/Jinja2 + JSON Local),
        contendo Diagramas de Casos de Uso, Classes, Sequência, Matriz de Acesso RBAC, MER Conceitual, processo de normalização
        até a <strong>4ª Forma Normal (4FN)</strong> e Dicionário de Dados integral das <strong>71 tabelas</strong>.
      </p>
    </div>
  </div>
  <div class="cover-grid">
    <div class="cover-box" style="border-top-color:#0083CA;">
      <h4>UML 2.5 Completo</h4>
      <p>Casos de Uso (6 atores, 29 UCs), Diagrama de Classes (Kivy/FastAPI/Core) e 3 Diagramas de Sequência E2E.</p>
    </div>
    <div class="cover-box" style="border-top-color:#00AFAD;">
      <h4>Acesso &amp; Segurança</h4>
      <p>Fluxo Zero-Trust, Matriz RBAC (6 perfis × 12 recursos), PCI-DSS para cartões e auditoria imutável.</p>
    </div>
    <div class="cover-box" style="border-top-color:#F26522;">
      <h4>MER &amp; DER em 4FN</h4>
      <p>71 tabelas reais normalizadas até a 4ª Forma Normal eliminando dependências multivaloradas (MVDs).</p>
    </div>
    <div class="cover-box" style="border-top-color:#FCAF17;">
      <h4>Persistência JSON Local</h4>
      <p>Mapeamento direto do modelo 4FN para <code>data/store.json</code> sem necessidade de servidor de banco.</p>
    </div>
  </div>
  <div class="cover-footer">
    <span>Trevo Digital — Documentação Técnica sem Markdown (PDF + SVG + SQL + JSON)</span>
    <span>Página 1 de {{TOTAL}}</span>
  </div>
</section>
""")

    # 2. Pranchas 07..10 (UML & Acesso) + Página de Especificação
    pages.append(f'<section class="page board-page">{svgs[0]}</section>')  # Prancha 07 Use Cases
    pages.append(f'<section class="page board-page">{svgs[1]}</section>')  # Prancha 08 Classes
    pages.append(f'<section class="page board-page">{svgs[2]}</section>')  # Prancha 09 Sequência
    pages.append(f'<section class="page board-page">{svgs[3]}</section>')  # Prancha 10 Acesso RBAC
    pages.append(f'<section class="page board-page">{svgs[4]}</section>')  # Prancha 11 MER + 4FN
    pages.append(f'<section class="page board-page">{svgs[5]}</section>')  # Prancha 12 DER 4FN P1
    pages.append(f'<section class="page board-page">{svgs[6]}</section>')  # Prancha 13 DER 4FN P2

    # 3. Dicionário de Dados 4FN (all 71 tables!)
    for c_idx, chunk in enumerate(table_chunks):
        rows_html = []
        for tbl in chunk:
            dname, dcol = dom_map[tbl["domain"]]
            col_summary = ", ".join(f"<code>{esc(c[0])}</code> ({esc(c[1])})" for c in tbl["cols"])
            fk_summary = ", ".join(f"<code>{esc(f[0])}</code>→<code>{esc(f[1])}</code>" for f in tbl["fks"]) if tbl["fks"] else "—"
            rows_html.append(
                f"<tr>"
                f"<td><strong style='color:{dcol};'>{esc(tbl['code'])}</strong><br/><code>{esc(tbl['name'])}</code></td>"
                f"<td>D{tbl['domain']:02d} {esc(dname)}</td>"
                f"<td><code>{esc(tbl['pk'])}</code></td>"
                f"<td>{fk_summary}</td>"
                f"<td style='font-size:9px;'>{col_summary}</td>"
                f"<td style='font-size:9px;'>{esc(tbl['nf4_note'])}</td>"
                f"</tr>"
            )
        pages.append(f"""
<section class="page doc-page">
  <div class="doc-header">
    <h2>Dicionário de Dados — Modelo Relacional na 4ª Forma Normal (Parte {c_idx+1} de {len(table_chunks)})</h2>
    <span>71 TABELAS NORMALIZADAS • 10 DOMÍNIOS</span>
  </div>
  <div class="doc-card" style="padding:3.5mm 4.5mm;">
    <table>
      <thead>
        <tr>
          <th style="width:14%;">Tabela</th>
          <th style="width:13%;">Domínio</th>
          <th style="width:11%;">PK</th>
          <th style="width:15%;">FKs</th>
          <th style="width:27%;">Atributos &amp; Tipos</th>
          <th style="width:20%;">Justificativa 3FN / 4FN</th>
        </tr>
      </thead>
      <tbody>
        {"".join(rows_html)}
      </tbody>
    </table>
  </div>
  <div class="doc-footer">
    <span>Trevo Digital — Dicionário de Dados 4FN (DDL completo em data/schema/schema_4fn.sql)</span>
    <span>Página {{PNUM}} de {{TOTAL}}</span>
  </div>
</section>
""")

    # Final Page: Mapeamento 4FN -> Local JSON Store (Zero Banco)
    pages.append(f"""
<section class="page doc-page">
  <div class="doc-header">
    <h2>Mapeamento Físico: Modelo 4FN (71 Tabelas) → Persistência Local JSON (store.json)</h2>
    <span>ZERO SGBD EXTERNO • COMPATÍVEL KIVY &amp; FASTAPI</span>
  </div>
  <div class="cols-2">
    <div class="doc-card">
      <h3>Estratégia de Materialização em JSON Local</h3>
      <p style="font-size:11px; line-height:1.5; margin:0 0 8px 0;">
        O modelo lógico/físico em <strong>4ª Forma Normal</strong> garante integridade referencial e ausência de anomalias de atualização.
        Para cumprir o requisito de <strong>zero banco externo</strong> (sem PostgreSQL/MySQL/Docker), o <code>LocalJsonRepository</code>
        materializa as 71 coleções normalizadas em <code>data/store.json</code> indexadas por chave primária:
      </p>
      <table>
        <thead><tr><th>Chave em store.json</th><th>Tabelas 4FN Representadas</th><th>Regra de Integridade</th></tr></thead>
        <tbody>
          <tr><td><code>"usuarios"</code> / <code>"acesso"</code></td><td><code>T01..T12</code> (Usuário, OAuth, RBAC, Sessão)</td><td>Validação de unicidade de e-mail e papéis RBAC antes de gravar.</td></tr>
          <tr><td><code>"enderecos"</code> / <code>"vendedores"</code></td><td><code>T13..T23</code> (CEP, Cidade, Nível Ouro, Selos)</td><td>Chave estrangeira verificada em memória via índices dict.</td></tr>
          <tr><td><code>"catalogo"</code> / <code>"blockchain"</code></td><td><code>T24..T37</code> (Produtos, i18n, Preços, Provenance)</td><td>Separação 4FN preservada em dicionários associativos.</td></tr>
          <tr><td><code>"carrinhos"</code> / <code>"pedidos"</code></td><td><code>T38..T49</code> (Voucher, Seguro, Frete, Itens)</td><td>Escrita atômica (<code>store.tmp</code> → <code>os.replace</code>).</td></tr>
          <tr><td><code>"pagamentos"</code> / <code>"avaliacoes"</code> / <code>"bot"</code></td><td><code>T50..T71</code> (PIX, BTC, Cartões, Tags, Auditoria)</td><td>CVV nunca persistido; logs imutáveis append-only.</td></tr>
        </tbody>
      </table>
    </div>
    <div class="doc-card">
      <h3>Artefatos Oficiais Gerados (Zero Markdown)</h3>
      <ul>
        <li><strong>Pranchas UML &amp; Acesso (SVG + PDF):</strong> <code>07-diagrama-casos-de-uso</code>, <code>08-diagrama-de-classes</code>, <code>09-diagramas-de-sequencia</code>, <code>10-diagrama-e-matriz-de-acesso</code>.</li>
        <li><strong>Pranchas MER &amp; DER 4FN (SVG + PDF):</strong> <code>11-mer-e-normalizacao-4fn</code>, <code>12-der-fisico-4fn-parte1-identidade-catalogo</code>, <code>13-der-fisico-4fn-parte2-checkout-pagamentos-bot</code>.</li>
        <li><strong>Master SVG Consolidado:</strong> <code>design-system/svg/modelagem/trevo-digital-modelagem-completa-master.svg</code>.</li>
        <li><strong>DDL SQL 4FN (71 Tabelas):</strong> <code>data/schema/schema_4fn.sql</code>.</li>
        <li><strong>Dicionário JSON Estruturado:</strong> <code>data/schema/data_dictionary_4fn.json</code>.</li>
      </ul>
      <pre>-- Exemplo real do DDL gerado (4FN — eliminação de MVD em Avaliações):
CREATE TABLE avaliacao_tag_selecionada (
  id_avaliacao UUID NOT NULL,
  id_tag SMALLINT NOT NULL,
  PRIMARY KEY (id_avaliacao, id_tag),
  FOREIGN KEY (id_avaliacao) REFERENCES avaliacao_produto(id_avaliacao),
  FOREIGN KEY (id_tag) REFERENCES tag_avaliacao(id_tag)
);</pre>
    </div>
  </div>
  <div class="doc-footer">
    <span>Trevo Digital — Documentação Completa de Modelagem (UML, RBAC, MER &amp; DER 4FN)</span>
    <span>Página {{PNUM}} de {{TOTAL}}</span>
  </div>
</section>
""")

    total_str = str(len(pages))
    rendered_pages = []
    for idx, pg in enumerate(pages, start=1):
        rendered_pages.append(pg.replace("{TOTAL}", total_str).replace("{PNUM}", str(idx)))

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8"/>
  <title>Trevo Digital — Modelagem UML, Acesso, MER &amp; DER 4FN</title>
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
    .cover-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 6mm; }}
    .cover-box {{ background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.14); border-top: 3px solid #0083CA; border-radius: 8px; padding: 5mm; }}
    .cover-box h4 {{ margin: 0 0 4px 0; font-size: 13px; color: #FFFFFF; }}
    .cover-box p {{ margin: 0; font-size: 11px; line-height: 1.45; color: #CBD5E1; }}
    .cover-footer {{ display: flex; justify-content: space-between; font-size: 11px; color: #94A3B8; border-top: 1px solid rgba(255,255,255,0.16); padding-top: 5mm; }}
    .doc-page {{ padding: 11mm 14mm; background: #F4F6F8; }}
    .doc-header {{ display: flex; justify-content: space-between; align-items: center; border-bottom: 2px solid #003461; padding-bottom: 3mm; margin-bottom: 4.5mm; }}
    .doc-header h2 {{ margin: 0; font-size: 17px; color: #003461; }}
    .doc-header span {{ font-size: 10.5px; font-weight: 700; color: #0083CA; letter-spacing: 0.7px; }}
    .cols-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 6mm; }}
    .doc-card {{ background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 8px; padding: 4.5mm 5.5mm; box-shadow: 0 2px 6px rgba(0,52,97,0.06); }}
    .doc-card h3 {{ margin: 0 0 7px 0; font-size: 13px; color: #003461; border-bottom: 1px solid #E2E8F0; padding-bottom: 3px; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 9.8px; }}
    th {{ background: #003461; color: #FFFFFF; text-align: left; padding: 4.5px 6px; font-weight: 700; }}
    td {{ padding: 4px 6px; border-bottom: 1px solid #E2E8F0; vertical-align: top; line-height: 1.3; }}
    tr:nth-child(even) td {{ background: #F8FAFC; }}
    code {{ font-family: {FONT_MONO}; font-size: 8.8px; background: #EBF5FC; color: #003461; padding: 0.5px 3px; border-radius: 3px; }}
    ul {{ margin: 4px 0 0 16px; padding: 0; font-size: 10.5px; line-height: 1.48; }}
    li {{ margin-bottom: 4px; }}
    pre {{ background: #0F172A; color: #E2E8F0; padding: 8px 10px; border-radius: 6px; font-family: {FONT_MONO}; font-size: 9px; line-height: 1.4; margin: 6px 0 0 0; }}
    .doc-footer {{ position: absolute; bottom: 7mm; left: 14mm; right: 14mm; display: flex; justify-content: space-between; font-size: 9.5px; color: #64748B; border-top: 1px solid #CBD5E1; padding-top: 2.5mm; }}
  </style>
</head>
<body>
{"".join(rendered_pages)}
</body>
</html>
"""


def main() -> int:
    SVG_MODEL_DIR.mkdir(parents=True, exist_ok=True)
    PDF_MODEL_DIR.mkdir(parents=True, exist_ok=True)
    SCHEMA_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Export SQL DDL and JSON Data Dictionary (71 tables 4FN)
    sql_path = SCHEMA_DIR / "schema_4fn.sql"
    sql_path.write_text(generate_sql_ddl(), encoding="utf-8")
    print(f"[SQL] Generated {sql_path.relative_to(ROOT)} ({len(TABLES_4FN)} tables)")

    dict_payload = {
        "schema": "Trevo Digital Relacional 4FN",
        "totalTables": len(TABLES_4FN),
        "domains": [{"id": d[0], "name": d[1], "color": d[2]} for d in DOMAINS],
        "tables": TABLES_4FN,
    }
    dict_path = SCHEMA_DIR / "data_dictionary_4fn.json"
    dict_path.write_text(json.dumps(dict_payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[JSON] Generated {dict_path.relative_to(ROOT)}")

    # 2. Build all 7 modeling SVGs
    boards = [
        ("07-diagrama-casos-de-uso", "Prancha 07 — Diagrama UML de Casos de Uso", build_board_07_use_cases()),
        ("08-diagrama-de-classes", "Prancha 08 — Diagrama UML de Classes", build_board_08_classes()),
        ("09-diagramas-de-sequencia", "Prancha 09 — Diagramas UML de Sequência", build_board_09_sequences()),
        ("10-diagrama-e-matriz-de-acesso", "Prancha 10 — Diagrama e Matriz de Acesso RBAC", build_board_10_access()),
        ("11-mer-e-normalizacao-4fn", "Prancha 11 — MER Conceitual e Normalização 4FN", build_board_11_mer_4fn()),
        (
            "12-der-fisico-4fn-parte1-identidade-catalogo",
            "Prancha 12 — DER Físico 4FN Parte 1",
            build_der_board(
                "12 / 13",
                [1, 2, 3, 4, 5],
                "DER Físico Normalizado (4FN) — Parte 1: Domínios 1 a 5 (37 Tabelas)",
                "Identidade/RBAC, Localização, Vendedores, Catálogo/Temas/SEO e Blockchain/Eco",
            ),
        ),
        (
            "13-der-fisico-4fn-parte2-checkout-pagamentos-bot",
            "Prancha 13 — DER Físico 4FN Parte 2",
            build_der_board(
                "13 / 13",
                [6, 7, 8, 9, 10],
                "DER Físico Normalizado (4FN) — Parte 2: Domínios 6 a 10 (34 Tabelas)",
                "Carrinho/Vouchers/Seguros, Checkout/Entrega, Pagamentos, Avaliações e TrevoBot/Auditoria",
            ),
        ),
    ]

    inner_svgs = []
    for slug, _, svg_text in boards:
        out_svg = SVG_MODEL_DIR / f"{slug}.svg"
        out_svg.write_text(svg_text, encoding="utf-8")
        print(f"[SVG] Generated {out_svg.relative_to(ROOT)}")
        inner_svgs.append(extract_inner_svg(svg_text))

    master_svg = build_modeling_master_svg(inner_svgs)
    master_path = SVG_MODEL_DIR / "trevo-digital-modelagem-completa-master.svg"
    master_path.write_text(master_svg, encoding="utf-8")
    print(f"[SVG] Generated {master_path.relative_to(ROOT)}")

    # 3. Export PDFs via Chrome Headless
    browser = find_browser()
    print(f"[PDF] Using headless browser: {browser}")

    with tempfile.TemporaryDirectory() as tmp_dir_str:
        tmp_dir = Path(tmp_dir_str)
        for slug, title, svg_text in boards:
            tmp_html = tmp_dir / f"{slug}.html"
            tmp_html.write_text(build_board_pdf_html(svg_text, title), encoding="utf-8")
            out_pdf = PDF_MODEL_DIR / f"{slug}.pdf"
            render_pdf(browser, tmp_html, out_pdf)
            print(f"[PDF] Generated {out_pdf.relative_to(ROOT)}")

        manual_html = tmp_dir / "modelagem-completa.html"
        manual_html.write_text(build_modeling_manual_html([s for _, _, s in boards]), encoding="utf-8")
        manual_pdf = PDF_DIR / "Trevo-Digital-Modelagem-UML-Acesso-MER-DER-4FN.pdf"
        render_pdf(browser, manual_html, manual_pdf)
        print(f"[PDF] Generated {manual_pdf.relative_to(ROOT)}")

    print("[DONE] All UML, Access, MER, DER 4FN SVGs and PDFs generated successfully.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
