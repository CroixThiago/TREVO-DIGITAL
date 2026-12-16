"""
Trevo Digital — Construtor do Seed Relacional 4FN (data/seed.json)
Popula todas as 71 tabelas normalizadas na 4ª Forma Normal com dados reais
extraídos dos protótipos (assets/*.png) + itens adicionais para paginação Desktop.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED_PATH = ROOT / "data" / "seed.json"


def _hash_password(raw: str) -> str:
    salt = "trevo_digital_salt_v1"
    return "sha256$" + hashlib.sha256(f"{salt}:{raw}".encode("utf-8")).hexdigest()


def build_seed_data() -> dict:
    # =========================================================================
    # DOMÍNIO 1: IDENTIDADE, ACESSO & RBAC (T01..T12)
    # =========================================================================
    pais = [
        {"codigo_iso2": "BR", "nome_oficial": "Brasil", "ddi": "+55", "ativo": True},
        {"codigo_iso2": "US", "nome_oficial": "Estados Unidos", "ddi": "+1", "ativo": True},
        {"codigo_iso2": "PT", "nome_oficial": "Portugal", "ddi": "+351", "ativo": True},
        {"codigo_iso2": "ES", "nome_oficial": "Espanha", "ddi": "+34", "ativo": True},
    ]
    idioma = [
        {"codigo_bcp47": "pt-BR", "nome_nativo": "Português (Brasil)", "direcao_texto": "LTR"},
        {"codigo_bcp47": "en-US", "nome_nativo": "English (US)", "direcao_texto": "LTR"},
        {"codigo_bcp47": "es-ES", "nome_nativo": "Español", "direcao_texto": "LTR"},
    ]
    moeda = [
        {"codigo_iso4217": "BRL", "simbolo": "R$", "casas_decimais": 2, "taxa_cambio_usd": 0.19},
        {"codigo_iso4217": "USD", "simbolo": "US$", "casas_decimais": 2, "taxa_cambio_usd": 1.0},
        {"codigo_iso4217": "BTC", "simbolo": "₿", "casas_decimais": 8, "taxa_cambio_usd": 62500.0},
    ]
    usuario = [
        {
            "id_usuario": "usr-jairo-001",
            "nome_completo": "Jairo Bittencourt Lauzem",
            "email_principal": "jairo.msd@hotmail.com",
            "avatar_url": "/static/img/avatar-jairo.png",
            "codigo_idioma_pref": "pt-BR",
            "codigo_moeda_pref": "BRL",
            "criado_em": "2025-01-10T10:00:00Z",
        },
        {
            "id_usuario": "usr-palmier-002",
            "nome_completo": "PalmierVert Sustentável Ltda",
            "email_principal": "contato@palmiervert.eco",
            "avatar_url": None,
            "codigo_idioma_pref": "pt-BR",
            "codigo_moeda_pref": "BRL",
            "criado_em": "2024-06-15T09:00:00Z",
        },
        {
            "id_usuario": "usr-korova-003",
            "nome_completo": "KOROVA Moda Oceânica",
            "email_principal": "hello@korova.eco",
            "avatar_url": None,
            "codigo_idioma_pref": "pt-BR",
            "codigo_moeda_pref": "BRL",
            "criado_em": "2024-08-20T14:30:00Z",
        },
        {
            "id_usuario": "usr-marina-004",
            "nome_completo": "Marina Costa (Trust & Auditoria)",
            "email_principal": "marina.audit@trevodigital.com.br",
            "avatar_url": None,
            "codigo_idioma_pref": "pt-BR",
            "codigo_moeda_pref": "BRL",
            "criado_em": "2024-03-10T08:00:00Z",
        },
        {
            "id_usuario": "usr-admin-999",
            "nome_completo": "Rafael Oliveira (Admin Global)",
            "email_principal": "admin@trevodigital.com.br",
            "avatar_url": None,
            "codigo_idioma_pref": "pt-BR",
            "codigo_moeda_pref": "BRL",
            "criado_em": "2024-01-01T00:00:00Z",
        },
    ]
    credencial_local = [
        {
            "id_usuario": "usr-jairo-001",
            "senha_hash": _hash_password("trevo123"),
            "biometria_habilitada": True,
            "tentativas_falhas": 0,
            "atualizada_em": "2025-02-01T12:00:00Z",
        },
        {
            "id_usuario": "usr-palmier-002",
            "senha_hash": _hash_password("palmier123"),
            "biometria_habilitada": False,
            "tentativas_falhas": 0,
            "atualizada_em": "2025-01-15T10:00:00Z",
        },
        {
            "id_usuario": "usr-marina-004",
            "senha_hash": _hash_password("audit123"),
            "biometria_habilitada": False,
            "tentativas_falhas": 0,
            "atualizada_em": "2025-01-10T09:00:00Z",
        },
        {
            "id_usuario": "usr-admin-999",
            "senha_hash": _hash_password("admin#trevo"),
            "biometria_habilitada": True,
            "tentativas_falhas": 0,
            "atualizada_em": "2025-01-01T00:00:00Z",
        },
    ]
    provedor_oauth = [
        {"id_provedor": 1, "slug": "google", "nome_exibicao": "Conta Google"},
        {"id_provedor": 2, "slug": "apple", "nome_exibicao": "Conta Apple"},
        {"id_provedor": 3, "slug": "microsoft", "nome_exibicao": "Conta Microsoft"},
    ]
    usuario_oauth = [
        {
            "id_usuario": "usr-jairo-001",
            "id_provedor": 1,
            "subject_externo": "google-sub-jairo-9871",
            "vinculado_em": "2025-01-12T11:20:00Z",
        }
    ]
    perfil_acesso = [
        {"id_perfil": 1, "codigo": "VISITANTE", "descricao": "L0 — Usuário anônimo explorando vitrine e SEO"},
        {"id_perfil": 2, "codigo": "CLIENTE", "descricao": "L1 — Comprador autenticado (checkout, TrevoBot, avaliação)"},
        {"id_perfil": 3, "codigo": "VENDEDOR", "descricao": "L2 — Lojista padrão gerindo próprio catálogo"},
        {"id_perfil": 4, "codigo": "VENDEDOR_OURO", "descricao": "L3 — Lojista certificado Nível Ouro"},
        {"id_perfil": 5, "codigo": "TREVOBOT", "descricao": "Serviço — Assistente virtual contextual"},
        {"id_perfil": 6, "codigo": "ADMIN", "descricao": "L5 — Administrador Global da Plataforma"},
        {"id_perfil": 7, "codigo": "SUPORTE_AUDITORIA", "descricao": "L4 — Trust, Compliance e Auditoria (somente leitura)"},
    ]
    permissao = [
        {"id_permissao": 1, "recurso": "vitrine", "acao": "READ"},
        {"id_permissao": 2, "recurso": "produto", "acao": "READ"},
        {"id_permissao": 3, "recurso": "produto", "acao": "UPDATE"},
        {"id_permissao": 4, "recurso": "carrinho", "acao": "WRITE"},
        {"id_permissao": 5, "recurso": "trevobot", "acao": "EXECUTE"},
        {"id_permissao": 6, "recurso": "checkout", "acao": "EXECUTE"},
        {"id_permissao": 7, "recurso": "pagamento", "acao": "EXECUTE"},
        {"id_permissao": 8, "recurso": "cartao_salvo", "acao": "MANAGE"},
        {"id_permissao": 9, "recurso": "avaliacao", "acao": "CREATE"},
        {"id_permissao": 10, "recurso": "auditoria", "acao": "READ"},
        {"id_permissao": 11, "recurso": "painel_admin", "acao": "ACCESS"},
        {"id_permissao": 12, "recurso": "usuarios", "acao": "MANAGE"},
        {"id_permissao": 13, "recurso": "vouchers", "acao": "MANAGE"},
        {"id_permissao": 14, "recurso": "vendedores", "acao": "MODERATE"},
        {"id_permissao": 15, "recurso": "pagamentos_erro", "acao": "READ"},
        {"id_permissao": 16, "recurso": "avaliacoes", "acao": "MODERATE"},
        {"id_permissao": 17, "recurso": "parcelamento", "acao": "MANAGE"},
    ]
    perfil_permissao = [
        # VISITANTE (L0)
        {"id_perfil": 1, "id_permissao": 1},
        {"id_perfil": 1, "id_permissao": 2},
        # CLIENTE (L1)
        {"id_perfil": 2, "id_permissao": 1},
        {"id_perfil": 2, "id_permissao": 2},
        {"id_perfil": 2, "id_permissao": 4},
        {"id_perfil": 2, "id_permissao": 5},
        {"id_perfil": 2, "id_permissao": 6},
        {"id_perfil": 2, "id_permissao": 7},
        {"id_perfil": 2, "id_permissao": 8},
        {"id_perfil": 2, "id_permissao": 9},
        # VENDEDOR (L2) & OURO (L3)
        {"id_perfil": 3, "id_permissao": 1},
        {"id_perfil": 3, "id_permissao": 2},
        {"id_perfil": 3, "id_permissao": 3},
        {"id_perfil": 4, "id_permissao": 1},
        {"id_perfil": 4, "id_permissao": 2},
        {"id_perfil": 4, "id_permissao": 3},
        # TREVOBOT
        {"id_perfil": 5, "id_permissao": 1},
        {"id_perfil": 5, "id_permissao": 2},
        {"id_perfil": 5, "id_permissao": 5},
        # SUPORTE_AUDITORIA (L4 - Leitura de auditoria, erros e painel)
        {"id_perfil": 7, "id_permissao": 1},
        {"id_perfil": 7, "id_permissao": 2},
        {"id_perfil": 7, "id_permissao": 10},
        {"id_perfil": 7, "id_permissao": 11},
        {"id_perfil": 7, "id_permissao": 15},
        # ADMIN (L5 - Controle total)
        *[{"id_perfil": 6, "id_permissao": p["id_permissao"]} for p in permissao],
    ]
    usuario_perfil = [
        {"id_usuario": "usr-jairo-001", "id_perfil": 2, "concedido_em": "2025-01-10T10:00:00Z"},
        {"id_usuario": "usr-palmier-002", "id_perfil": 4, "concedido_em": "2024-06-15T09:00:00Z"},
        {"id_usuario": "usr-korova-003", "id_perfil": 3, "concedido_em": "2024-08-20T14:30:00Z"},
        {"id_usuario": "usr-marina-004", "id_perfil": 7, "concedido_em": "2024-03-10T08:00:00Z"},
        {"id_usuario": "usr-admin-999", "id_perfil": 6, "concedido_em": "2024-01-01T00:00:00Z"},
    ]
    sessao_dispositivo = []

    # =========================================================================
    # DOMÍNIO 2: LOCALIZAÇÃO & ENDEREÇOS (T13..T18)
    # =========================================================================
    uf_estado = [
        {"id_uf": 1, "codigo_pais": "BR", "sigla": "SP", "nome": "São Paulo"},
        {"id_uf": 2, "codigo_pais": "BR", "sigla": "RJ", "nome": "Rio de Janeiro"},
    ]
    cidade = [
        {"id_cidade": 1, "id_uf": 1, "nome": "São Paulo", "regiao_frete": "Sudeste"},
        {"id_cidade": 2, "id_uf": 2, "nome": "Rio de Janeiro", "regiao_frete": "Sudeste"},
    ]
    bairro = [
        {"id_bairro": 1, "id_cidade": 1, "nome": "Centro"},
        {"id_bairro": 2, "id_cidade": 1, "nome": "Pinheiros"},
    ]
    cep_faixa = [
        {"cep_codigo": "01001000", "id_bairro": 1, "logradouro_padrao": "Rua João Paulo Marconi"},
        {"cep_codigo": "05422001", "id_bairro": 2, "logradouro_padrao": "Rua dos Pinheiros"},
    ]
    endereco = [
        {"id_endereco": "end-jairo-001", "cep_codigo": "01001000", "numero": "698", "complemento": None},
        {"id_endereco": "end-jairo-002", "cep_codigo": "05422001", "numero": "412", "complemento": "Conj. 34"},
    ]
    usuario_endereco = [
        {
            "id_usuario": "usr-jairo-001",
            "id_endereco": "end-jairo-001",
            "nome_destinatario": "Jairo Bittencourt Lauzem",
            "apelido": "Principal",
            "principal": True,
        },
        {
            "id_usuario": "usr-jairo-001",
            "id_endereco": "end-jairo-002",
            "nome_destinatario": "Jairo Bittencourt Lauzem",
            "apelido": "Escritório",
            "principal": False,
        },
    ]

    # =========================================================================
    # DOMÍNIO 3: VENDEDORES & REPUTAÇÃO (T19..T23)
    # =========================================================================
    nivel_reputacao = [
        {"id_nivel": 1, "codigo": "BRONZE", "titulo_selo": "NÍVEL BRONZE", "nota_minima": 3.5},
        {"id_nivel": 2, "codigo": "PRATA", "titulo_selo": "NÍVEL PRATA", "nota_minima": 4.0},
        {"id_nivel": 3, "codigo": "OURO", "titulo_selo": "NÍVEL OURO", "nota_minima": 4.5},
    ]
    vendedor = [
        {
            "id_vendedor": "vend-palmier-001",
            "id_usuario": "usr-palmier-002",
            "nome_fantasia": "PalmierVert",
            "id_nivel": 3,
            "codigo_pais_sede": "BR",
            "nota_media": 4.8,
            "total_votos": 95,
        },
        {
            "id_vendedor": "vend-korova-002",
            "id_usuario": "usr-korova-003",
            "nome_fantasia": "KOROVA",
            "id_nivel": 3,
            "codigo_pais_sede": "BR",
            "nota_media": 4.7,
            "total_votos": 894,
        },
    ]
    vendedor_selo = [
        {"id_vendedor": "vend-palmier-001", "codigo_selo": "IBD_ORGANICO", "concedido_em": "2024-07-01"},
        {"id_vendedor": "vend-palmier-001", "codigo_selo": "CARBON_NEUTRAL", "concedido_em": "2024-09-12"},
        {"id_vendedor": "vend-korova-002", "codigo_selo": "OCEAN_PLASTIC_FREE", "concedido_em": "2024-10-01"},
    ]
    vendedor_idioma = [
        {"id_vendedor": "vend-palmier-001", "codigo_idioma": "pt-BR"},
        {"id_vendedor": "vend-palmier-001", "codigo_idioma": "en-US"},
        {"id_vendedor": "vend-korova-002", "codigo_idioma": "pt-BR"},
    ]
    vendedor_pais_atuacao = [
        {"id_vendedor": "vend-palmier-001", "codigo_pais": "BR"},
        {"id_vendedor": "vend-palmier-001", "codigo_pais": "PT"},
        {"id_vendedor": "vend-palmier-001", "codigo_pais": "US"},
        {"id_vendedor": "vend-korova-002", "codigo_pais": "BR"},
    ]

    # =========================================================================
    # DOMÍNIO 4 & 5: CATÁLOGO, TEMAS, SEO & BLOCKCHAIN (T24..T37)
    # =========================================================================
    categoria_tema = [
        {"id_tema": 1, "slug_tema": "default", "cor_header_hex": "#003461", "cor_texto_hex": "#FFFFFF"},
        {"id_tema": 2, "slug_tema": "moda", "cor_header_hex": "#942F00", "cor_texto_hex": "#FFFFFF"},
        {"id_tema": 3, "slug_tema": "casa", "cor_header_hex": "#FCAF17", "cor_texto_hex": "#001F3A"},
        {"id_tema": 4, "slug_tema": "saude", "cor_header_hex": "#005756", "cor_texto_hex": "#FFFFFF"},
    ]
    categoria = [
        {"id_categoria": 1, "slug_seo": "recomendados", "id_tema": 1, "id_categoria_pai": None, "ordem_exibicao": 1},
        {"id_categoria": 2, "slug_seo": "moda-e-acessorios", "id_tema": 2, "id_categoria_pai": None, "ordem_exibicao": 2},
        {"id_categoria": 3, "slug_seo": "casa-e-decoracao", "id_tema": 3, "id_categoria_pai": None, "ordem_exibicao": 3},
        {"id_categoria": 4, "slug_seo": "familia-e-saude", "id_tema": 4, "id_categoria_pai": None, "ordem_exibicao": 4},
    ]
    categoria_traducao = [
        {"id_categoria": 1, "codigo_idioma": "pt-BR", "nome": "RECOMENDADOS", "meta_title_seo": "Recomendados Sustentáveis | Trevo Digital"},
        {"id_categoria": 2, "codigo_idioma": "pt-BR", "nome": "MODA E ACESSÓRIOS", "meta_title_seo": "Moda Sustentável e Acessórios | Trevo Digital"},
        {"id_categoria": 3, "codigo_idioma": "pt-BR", "nome": "CASA E DECORAÇÃO", "meta_title_seo": "Casa Ecológica e Decoração | Trevo Digital"},
        {"id_categoria": 4, "codigo_idioma": "pt-BR", "nome": "FAMÍLIA E SAÚDE", "meta_title_seo": "Família, Orgânicos e Saúde | Trevo Digital"},
    ]

    # 12 real products (8 from Tela Inicial + 4 extra so Desktop pagination works with page 1 & page 2)
    raw_products = [
        {
            "id": "prod-smart-planter", "sku": "TD-SP-001", "slug": "smart-planter-ivy",
            "vend": "vend-palmier-001", "cat": 3, "secao": "PRINCIPAIS_BUSCAS",
            "titulo": "Smart Planter Ivy",
            "resumo": "Jardim automático com sensores inteligentes e app integrado. 20% OFF hoje!",
            "desc": "Vaso inteligente autossustentável com monitoramento de umidade, luminosidade e nutrientes via app Trevo.",
            "orig": 299.90, "atual": 239.00, "off": 20, "nota": 4.8, "votos": 95,
            "img": "/static/img/smart-planter.png",
            "tags": [("FRETE_GRATIS", "Frete Grátis para região Norte e Sudeste")],
            "specs": [("Sensores", "Umidade, Luz e Temperatura"), ("Conectividade", "App Trevo IoT + Wi-Fi")],
            "co2": 1.250, "dist": 180.0, "certs": [2],
        },
        {
            "id": "prod-streetwear", "sku": "TD-KR-002", "slug": "streetwear-sustentavel-korova",
            "vend": "vend-korova-002", "cat": 2, "secao": "PRINCIPAIS_BUSCAS",
            "titulo": "Streetwear Sustentável",
            "resumo": "Moda autêntica KOROVA feita com plástico reciclado do oceano.",
            "desc": "Camiseta técnica respirável produzida 100% com fios reciclados retirados de áreas costeiras.",
            "orig": None, "atual": 199.00, "off": None, "nota": 4.7, "votos": 894,
            "img": "/static/img/streetwear.png",
            "tags": [("FRETE_GRATIS", "Frete Grátis")],
            "specs": [("Material", "100% Poliéster Oceânico Reciclado"), ("Selo", "Vegano & Fair Trade")],
            "co2": 0.920, "dist": 310.0, "certs": [3],
        },
        {
            "id": "prod-luminaria", "sku": "TD-LS-003", "slug": "luminaria-solar-modular",
            "vend": "vend-palmier-001", "cat": 3, "secao": "PRINCIPAIS_BUSCAS",
            "titulo": "Luminária Solar",
            "resumo": "Luminária solar modular com 3 modos de luz. Compre 2, leve 1 de graça!",
            "desc": "Luminária LED 10W com placa fotovoltaica integrada e bateria de longa duração para ambientes externos e internos.",
            "orig": None, "atual": 239.00, "off": None, "nota": 4.6, "votos": 25,
            "img": "/static/img/luminaria-solar.png",
            "tags": [("FRETE_GRATIS", "Frete Grátis")],
            "specs": [("Potência", "10W LED Solar"), ("Autonomia", "Até 14 horas contínuas")],
            "co2": 1.400, "dist": 240.0, "certs": [2],
        },
        {
            "id": "prod-kit-hortifruti", "sku": "TD-HF-004", "slug": "kit-de-hortifruti-organico",
            "vend": "vend-palmier-001", "cat": 4, "secao": "PRINCIPAIS_BUSCAS",
            "titulo": "Kit de Hortifruti Orgânico",
            "resumo": "Kit orgânico com rastreamento de carbono",
            "desc": "Kit mensal com 10 variedades de frutas, legumes e verduras orgânicas, certificadas pelo IBD. Inclui QR code para rastrear emissões de carbono desde a plantação até a entrega, via blockchain.",
            "orig": None, "atual": 90.00, "off": None, "nota": 4.8, "votos": 95,
            "img": "/static/img/kit-hortifruti.png",
            "tags": [("COMPRA_INTERNACIONAL", "Compra Internacional")],
            "specs": [
                ("Produtos Incluídos", "5 frutas (banana, manga) + 5 legumes (cenoura, alface)"),
                ("Volume", "5kg por kit (personalizável via app)"),
                ("Rastreamento", "Blockchain Ethereum (API Provenance): CO₂, distância e certificação"),
                ("Embalagem", "Retornável e biodegradável (PLA) com selo de reciclagem"),
                ("Tecnologia", "Integração com app Trevo para ajustar preferências"),
            ],
            "co2": 0.480, "dist": 95.0, "certs": [1, 2],
        },
        {
            "id": "prod-fones-solar", "sku": "TD-FN-005", "slug": "fones-de-ouvido-carregamento-solar",
            "vend": "vend-palmier-001", "cat": 1, "secao": "ULTIMAS_BUSCAS",
            "titulo": "Fones de Ouvido com Carregamento Solar",
            "resumo": "Fones com carregador solar integrado. 35% OFF hoje!",
            "desc": "Fones Bluetooth 5.3 com estojo de recarga solar de alta eficiência e acabamento reciclável.",
            "orig": 590.00, "atual": 385.00, "off": 35, "nota": 4.4, "votos": 126,
            "img": "/static/img/fones-solar.png",
            "tags": [("COMPRA_INTERNACIONAL", "Compra Internacional")],
            "specs": [("Energia", "Painel solar monocristalino no estojo"), ("Bateria", "36h totais")],
            "co2": 1.150, "dist": 1200.0, "certs": [3],
        },
        {
            "id": "prod-garrafa-vegana", "sku": "TD-GV-006", "slug": "garrafas-veganas-biodegradaveis",
            "vend": "vend-palmier-001", "cat": 4, "secao": "ULTIMAS_BUSCAS",
            "titulo": "Garrafas Veganas e Biodegradáveis",
            "resumo": "Garrafas veganas feitas de cana-de-açúcar.",
            "desc": "Garrafa térmica sustentável produzida com biopolímero de cana-de-açúcar e visor digital de temperatura.",
            "orig": None, "atual": 40.00, "off": None, "nota": 4.7, "votos": 289,
            "img": "/static/img/garrafa-vegana.png",
            "tags": [("FRETE_GRATIS", "Frete Grátis para todo o Brasil")],
            "specs": [("Material", "Biopolímero de cana-de-açúcar (BPA Free)"), ("Capacidade", "650ml")],
            "co2": 0.310, "dist": 140.0, "certs": [1],
        },
        {
            "id": "prod-moletom-termico", "sku": "TD-MT-007", "slug": "roupas-termicas-garrafas-recicladas",
            "vend": "vend-korova-002", "cat": 2, "secao": "ULTIMAS_BUSCAS",
            "titulo": "Roupas Térmicas Feitas de Garrafas Recicladas",
            "resumo": "Aqueça-se com estilo e ajudando o planeta. 20% OFF",
            "desc": "Moletom térmico de alta isolação produzido a partir de 28 garrafas PET recicladas.",
            "orig": 250.00, "atual": 200.00, "off": 20, "nota": 4.2, "votos": 789,
            "img": "/static/img/roupa-termica.png",
            "tags": [("FRETE_GRATIS", "Frete Grátis")],
            "specs": [("Origem da Fibra", "28 garrafas PET pós-consumo"), ("Forro", "Térmico respirável")],
            "co2": 1.080, "dist": 280.0, "certs": [3],
        },
        {
            "id": "prod-bone-solar", "sku": "TD-BS-008", "slug": "bone-carregador-celular-solar",
            "vend": "vend-korova-002", "cat": 2, "secao": "ULTIMAS_BUSCAS",
            "titulo": "Boné com aba de Carregador de Celular",
            "resumo": "Boné tecnológico com certificação Fair Trade",
            "desc": "Boné ergonômico com célula solar flexível na aba e saída USB-C discreta para recarga emergencial.",
            "orig": None, "atual": 30.00, "off": None, "nota": 4.9, "votos": 612,
            "img": "/static/img/bone-solar.png",
            "tags": [("FRETE_GRATIS", "Frete Grátis para todo o Brasil")],
            "specs": [("Saída", "USB-C 5V/1.5A"), ("Certificação", "Fair Trade + Algodão Orgânico")],
            "co2": 0.520, "dist": 210.0, "certs": [3],
        },
        {
            "id": "prod-mochila-pet", "sku": "TD-MP-009", "slug": "mochila-urbana-pet-reciclado",
            "vend": "vend-korova-002", "cat": 2, "secao": "PRINCIPAIS_BUSCAS",
            "titulo": "Mochila Urbana PET Reciclado",
            "resumo": "Impermeável com compartimento para notebook 16\".",
            "desc": "Mochila antifurto feita com lonas reutilizadas e tecido PET reciclado.",
            "orig": 340.00, "atual": 269.00, "off": 21, "nota": 4.8, "votos": 144,
            "img": "/static/img/streetwear.png",
            "tags": [("FRETE_GRATIS", "Frete Grátis")],
            "specs": [("Capacidade", "24 Litros"), ("Proteção", "Notebook até 16\" acolchoado")],
            "co2": 1.120, "dist": 290.0, "certs": [3],
        },
        {
            "id": "prod-composteira", "sku": "TD-CD-010", "slug": "composteira-domestica-smart",
            "vend": "vend-palmier-001", "cat": 3, "secao": "PRINCIPAIS_BUSCAS",
            "titulo": "Composteira Doméstica Smart",
            "resumo": "Transforme resíduos orgânicos em adubo sem odor.",
            "desc": "Composteira elétrica compacta de bancada com filtro de carvão ativado reciclável.",
            "orig": 890.00, "atual": 699.00, "off": 21, "nota": 4.9, "votos": 64,
            "img": "/static/img/smart-planter.png",
            "tags": [("FRETE_GRATIS", "Frete Grátis")],
            "specs": [("Capacidade", "3.5 Litros"), ("Ciclo", "4 horas sem odor")],
            "co2": 2.100, "dist": 160.0, "certs": [1],
        },
        {
            "id": "prod-filtro-ceramico", "sku": "TD-FC-011", "slug": "filtro-agua-ceramico-sustentavel",
            "vend": "vend-palmier-001", "cat": 4, "secao": "ULTIMAS_BUSCAS",
            "titulo": "Filtro de Água Cerâmico Eco",
            "resumo": "Filtragem natural por gravidade com prata coloidal.",
            "desc": "Purificador de barro artesanal vitrificado com vela tripla ação.",
            "orig": None, "atual": 185.00, "off": None, "nota": 4.9, "votos": 310,
            "img": "/static/img/garrafa-vegana.png",
            "tags": [("FRETE_GRATIS", "Frete Grátis")],
            "specs": [("Capacidade", "8 Litros"), ("Material", "Cerâmica natural certificada")],
            "co2": 0.650, "dist": 110.0, "certs": [1],
        },
        {
            "id": "prod-tenis-algodao", "sku": "TD-TA-012", "slug": "tenis-vegano-algodao-organico",
            "vend": "vend-korova-002", "cat": 2, "secao": "ULTIMAS_BUSCAS",
            "titulo": "Tênis Vegano Algodão Orgânico",
            "resumo": "Solado em borracha natural da Amazônia.",
            "desc": "Calçado leve 100% livre de origem animal com palmilha de cortiça natural.",
            "orig": 320.00, "atual": 249.00, "off": 22, "nota": 4.7, "votos": 203,
            "img": "/static/img/roupa-termica.png",
            "tags": [("FRETE_GRATIS", "Frete Grátis")],
            "specs": [("Cabedal", "Algodão orgânico certificado"), ("Solado", "Borracha nativa")],
            "co2": 0.890, "dist": 420.0, "certs": [2, 3],
        },
    ]

    produto = []
    produto_traducao = []
    produto_categoria = []
    produto_midia = []
    produto_tag_logistica = []
    produto_especificacao = []
    produto_preco_moeda = []
    produto_certificacao = []
    rastreio_provenance = []

    rede_blockchain = [
        {"id_rede": 1, "nome": "Ethereum", "api_origem": "API Provenance"},
        {"id_rede": 2, "nome": "Bitcoin", "api_origem": "Mempool Mainnet"},
    ]
    certificacao_eco = [
        {"id_certificacao": 1, "sigla": "IBD", "nome_completo": "IBD Certificações Orgânicas"},
        {"id_certificacao": 2, "sigla": "USDA_ORGANIC", "nome_completo": "USDA Organic Certified"},
        {"id_certificacao": 3, "sigla": "FAIR_TRADE", "nome_completo": "Fair Trade Certified"},
    ]

    for p in raw_products:
        produto.append({
            "id_produto": p["id"],
            "sku": p["sku"],
            "slug_seo": p["slug"],
            "id_vendedor": p["vend"],
            "nota_media": p["nota"],
            "total_votos": p["votos"],
            "secao_destaque": p["secao"],
            "estoque_disponivel": 42,
            "ativo": True,
        })
        produto_traducao.append({
            "id_produto": p["id"],
            "codigo_idioma": "pt-BR",
            "titulo_h1": p["titulo"],
            "resumo_card": p["resumo"],
            "descricao_completa": p["desc"],
            "meta_description_seo": f"{p['titulo']} — {p['resumo']} Compre na Trevo Digital.",
        })
        produto_categoria.append({"id_produto": p["id"], "id_categoria": p["cat"], "principal": True})
        if p["cat"] != 1:
            produto_categoria.append({"id_produto": p["id"], "id_categoria": 1, "principal": False})
        produto_midia.append({
            "id_midia": f"mid-{p['id']}-1",
            "id_produto": p["id"],
            "url_recurso": p["img"],
            "alt_seo": f"{p['titulo']} — produto sustentável Trevo Digital",
            "ordem": 1,
        })
        for tag_code, tag_reg in p["tags"]:
            produto_tag_logistica.append({
                "id_produto": p["id"],
                "codigo_tag": tag_code,
                "regiao_aplicavel": tag_reg,
            })
        for skey, sval in p["specs"]:
            produto_especificacao.append({
                "id_produto": p["id"],
                "codigo_idioma": "pt-BR",
                "chave": skey,
                "valor": sval,
            })
        produto_preco_moeda.append({
            "id_produto": p["id"],
            "codigo_moeda": "BRL",
            "preco_original": p["orig"],
            "preco_atual": p["atual"],
            "percentual_off": p["off"],
        })
        for cid in p["certs"]:
            produto_certificacao.append({
                "id_produto": p["id"],
                "id_certificacao": cid,
                "codigo_registro": f"CERT-{p['sku']}-{cid}",
            })
        rastreio_provenance.append({
            "id_rastreio": f"prov-{p['id']}",
            "id_produto": p["id"],
            "id_rede": 1,
            "emissao_co2_kg": p["co2"],
            "distancia_km": p["dist"],
            "qr_hash_tx": "0x" + hashlib.sha256(p["id"].encode()).hexdigest()[:32],
        })

    # =========================================================================
    # DOMÍNIO 6, 7 & 8: CARRINHO, VOUCHERS, SEGUROS, CHECKOUT & PAGAMENTOS
    # =========================================================================
    meio_pagamento = [
        {"codigo_meio": "PIX", "nome_exibicao": "Pagamento via PIX", "taxa_fixa_usd": 0.0},
        {"codigo_meio": "BITCOIN", "nome_exibicao": "Pagamento via Bitcoin", "taxa_fixa_usd": 0.05},
        {"codigo_meio": "BOLETO", "nome_exibicao": "Pagamento via Boleto", "taxa_fixa_usd": 0.0},
        {"codigo_meio": "TRANSFERENCIA", "nome_exibicao": "Pagamento via Transferência Bancária", "taxa_fixa_usd": 0.0},
        {"codigo_meio": "CARTAO_CREDITO", "nome_exibicao": "Cartão de Crédito", "taxa_fixa_usd": 0.0},
        {"codigo_meio": "CARTAO_DEBITO", "nome_exibicao": "Cartão de Débito", "taxa_fixa_usd": 0.0},
    ]
    voucher = [
        {
            "codigo_voucher": "TREVO35",
            "percentual_desconto": 35.0,
            "ativo": True,
            "valido_ate": "2027-12-31T23:59:59Z",
        }
    ]
    voucher_regra_pagamento = [
        {"codigo_voucher": "TREVO35", "codigo_meio": "CARTAO_CREDITO"},
        {"codigo_voucher": "TREVO35", "codigo_meio": "PIX"},
        {"codigo_voucher": "TREVO35", "codigo_meio": "BITCOIN"},
    ]
    voucher_categoria = [
        {"codigo_voucher": "TREVO35", "id_categoria": 1},
        {"codigo_voucher": "TREVO35", "id_categoria": 2},
        {"codigo_voucher": "TREVO35", "id_categoria": 3},
        {"codigo_voucher": "TREVO35", "id_categoria": 4},
    ]
    tipo_seguro = [
        {
            "id_seguro": 1,
            "codigo": "COMPLETO",
            "titulo": "Seguro Completo",
            "descricao": "Seguro que cobre avarias, perdas ou atrasos na entrega. Garantia de reposição integral do kit em até 48h.",
            "percentual_taxa": 5.0,
        },
        {
            "id_seguro": 2,
            "codigo": "BASICO",
            "titulo": "Seguro Básico",
            "descricao": "Seguro limitado a 50% do valor do kit em casos de atrasos ou danos menores. Não cobre reposição total.",
            "percentual_taxa": 3.0,
        },
        {
            "id_seguro": 3,
            "codigo": "SEM_SEGURO",
            "titulo": "Sem Seguro",
            "descricao": "Entrega sem cobertura de seguro. O cliente assume riscos de atrasos ou danos durante o transporte.",
            "percentual_taxa": 0.0,
        },
    ]
    carrinho = [
        {
            "id_carrinho": "cart-jairo-001",
            "id_usuario": "usr-jairo-001",
            "id_seguro": 1,
            "codigo_moeda": "BRL",
            "atualizado_em": "2025-03-26T15:00:00Z",
        }
    ]
    carrinho_item = [
        {
            "id_carrinho": "cart-jairo-001",
            "id_produto": "prod-kit-hortifruti",
            "quantidade": 1,
            "preco_unitario_snap": 90.00,
        }
    ]
    carrinho_voucher_aplicado = []

    janela_entrega = [
        {"id_janela": 1, "descricao": "8:00 às 18:00 horas", "hora_inicio": "08:00:00", "hora_fim": "18:00:00"},
        {"id_janela": 2, "descricao": "18:00 às 21:00 horas", "hora_inicio": "18:00:00", "hora_fim": "21:00:00"},
    ]
    modalidade_frete = [
        {"id_modalidade": 1, "codigo": "EXPRESSO_ECO", "nome": "Entrega Sustentável Amanhã", "prazo_dias_uteis": 1},
        {"id_modalidade": 2, "codigo": "PADRAO", "nome": "Entrega Padrão Neutra em Carbono", "prazo_dias_uteis": 4},
    ]
    cotacao_frete = []
    pedido = []
    pedido_item = []

    bandeira_cartao = [
        {"codigo_bandeira": "VISA", "nome": "Visa", "max_parcelas_sem_juros": 5},
        {"codigo_bandeira": "MASTERCARD", "nome": "MasterCard", "max_parcelas_sem_juros": 5},
        {"codigo_bandeira": "ELO", "nome": "Elo", "max_parcelas_sem_juros": 5},
        {"codigo_bandeira": "AMEX", "nome": "American Express", "max_parcelas_sem_juros": 5},
        {"codigo_bandeira": "HIPERCARD", "nome": "Hipercard", "max_parcelas_sem_juros": 5},
    ]
    cartao_salvo = [
        {
            "id_cartao": "card-visa-001",
            "id_usuario": "usr-jairo-001",
            "codigo_bandeira": "VISA",
            "tipo_cartao": "DEBITO",
            "nome_no_cartao": "Meu Cartão Visa",
            "ultimos_4_digitos": "1111",
            "validade_mm_aa": "12/28",
            "token_gateway": "tok_visa_4111_demo",
        },
        {
            "id_cartao": "card-master-002",
            "id_usuario": "usr-jairo-001",
            "codigo_bandeira": "MASTERCARD",
            "tipo_cartao": "CREDITO",
            "nome_no_cartao": "Meu Cartão MasterCard",
            "ultimos_4_digitos": "0005",
            "validade_mm_aa": "08/30",
            "token_gateway": "tok_mc_5500_demo",
        },
        {
            "id_cartao": "card-elo-003",
            "id_usuario": "usr-jairo-001",
            "codigo_bandeira": "ELO",
            "tipo_cartao": "DEBITO",
            "nome_no_cartao": "Novo Cartão",
            "ultimos_4_digitos": "3456",
            "validade_mm_aa": "05/29",
            "token_gateway": "tok_elo_6363_demo",
        },
        {
            "id_cartao": "card-amex-004",
            "id_usuario": "usr-jairo-001",
            "codigo_bandeira": "AMEX",
            "tipo_cartao": "CREDITO",
            "nome_no_cartao": "Cartão Internacional",
            "ultimos_4_digitos": "2345",
            "validade_mm_aa": "02/31",
            "token_gateway": "tok_amex_3714_demo",
        },
        {
            "id_cartao": "card-hiper-005",
            "id_usuario": "usr-jairo-001",
            "codigo_bandeira": "HIPERCARD",
            "tipo_cartao": "CREDITO",
            "nome_no_cartao": "Hiper",
            "ultimos_4_digitos": "5555",
            "validade_mm_aa": "10/27",
            "token_gateway": "tok_hiper_6062_demo",
        },
    ]
    tabela_parcelamento = [
        {"numero_parcelas": 1, "com_juros": False, "juros_total_fixo_brl": 0.0},
        {"numero_parcelas": 2, "com_juros": False, "juros_total_fixo_brl": 0.0},
        {"numero_parcelas": 3, "com_juros": False, "juros_total_fixo_brl": 0.0},
        {"numero_parcelas": 4, "com_juros": False, "juros_total_fixo_brl": 0.0},
        {"numero_parcelas": 5, "com_juros": False, "juros_total_fixo_brl": 0.0},
        {"numero_parcelas": 6, "com_juros": True, "juros_total_fixo_brl": 13.47},
        {"numero_parcelas": 7, "com_juros": True, "juros_total_fixo_brl": 20.00},
        {"numero_parcelas": 8, "com_juros": True, "juros_total_fixo_brl": 27.00},
        {"numero_parcelas": 9, "com_juros": True, "juros_total_fixo_brl": 34.00},
        {"numero_parcelas": 10, "com_juros": True, "juros_total_fixo_brl": 41.00},
        {"numero_parcelas": 11, "com_juros": True, "juros_total_fixo_brl": 58.00},
    ]
    transacao_pagamento = []
    pagamento_cartao = []
    pagamento_pix = []
    pagamento_bitcoin = []
    pagamento_boleto = []
    pagamento_transferencia = []
    erro_pagamento_log = []

    # =========================================================================
    # DOMÍNIO 9: AVALIAÇÕES & PROVA SOCIAL (T61..T65)
    # =========================================================================
    tag_avaliacao = [
        {"id_tag": 1, "slug": "embalagem-sustentavel", "rotulo": "Embalagem Sustentável"},
        {"id_tag": 2, "slug": "entrega-no-prazo", "rotulo": "Entrega no Prazo"},
        {"id_tag": 3, "slug": "custo-beneficio", "rotulo": "Custo-Benefício"},
        {"id_tag": 4, "slug": "rastreamento-blockchain", "rotulo": "Rastreamento Blockchain"},
        {"id_tag": 5, "slug": "frescor-organico", "rotulo": "Frescor Orgânico"},
    ]

    # Seed historical verified order so seeded reviews pass 4FN FK (id_pedido -> pedido)
    pedido.append({
        "id_pedido": "TD-8940",
        "id_usuario": "usr-jairo-001",
        "id_endereco_entrega": "end-jairo-001",
        "id_janela_entrega": 1,
        "data_entrega_prevista": "2025-03-20",
        "id_seguro": 1,
        "codigo_voucher": "TREVO35",
        "codigo_moeda": "BRL",
        "valor_original": 394.70,
        "valor_desconto": 138.15,
        "valor_seguro": 19.74,
        "valor_total_final": 269.39,
        "nota_embalagem": "Seu kit será entregue em embalagem retornável e biodegradável.",
        "status_pedido": "ENTREGUE",
        "criado_em": "2025-03-18T14:00:00Z",
    })
    pedido_item.append({
        "id_pedido": "TD-8940",
        "id_produto": "prod-kit-hortifruti",
        "quantidade": 1,
        "preco_unitario": 90.00,
    })

    avaliacao_produto = [
        {
            "id_avaliacao": "aval-001",
            "id_produto": "prod-kit-hortifruti",
            "id_usuario": "usr-jairo-001",
            "id_pedido": "TD-8940",
            "nota_estrelas": 5,
            "comentario": "Qualidade excepcional e transparência total! Recomendo. — Ana, 28 anos.",
            "criada_em": "2025-03-21T10:00:00Z",
        },
        {
            "id_avaliacao": "aval-002",
            "id_produto": "prod-kit-hortifruti",
            "id_usuario": "usr-jairo-001",
            "id_pedido": "TD-8940",
            "nota_estrelas": 5,
            "comentario": "O rastreamento é uma inovação que outras marcas deveriam copiar. — Roberto, 40 anos.",
            "criada_em": "2025-03-22T11:30:00Z",
        },
    ]
    avaliacao_tag_selecionada = [
        {"id_avaliacao": "aval-001", "id_tag": 1},
        {"id_avaliacao": "aval-001", "id_tag": 5},
        {"id_avaliacao": "aval-002", "id_tag": 4},
    ]
    avaliacao_foto = []
    avaliacao_voto_util = []

    # =========================================================================
    # DOMÍNIO 10: TREVOBOT, NOTIFICAÇÕES & AUDITORIA (T66..T71)
    # =========================================================================
    bot_intencao = [
        {
            "id_intencao": 1,
            "codigo": "DESCONTO_CARTAO",
            "template_resposta": "Sim! Use o voucher “TREVO35” para 35% de desconto. Adicione no campo acima.",
            "codigo_voucher_sugerido": "TREVO35",
        },
        {
            "id_intencao": 2,
            "codigo": "SAUDACAO",
            "template_resposta": "Olá! Precisa de ajuda com o pagamento ou dúvidas sobre o produto?",
            "codigo_voucher_sugerido": None,
        },
        {
            "id_intencao": 3,
            "codigo": "FRETE_ENTREGA",
            "template_resposta": "Seu kit será entregue em embalagem retornável e biodegradável, com rastreamento de carbono via blockchain.",
            "codigo_voucher_sugerido": None,
        },
    ]
    bot_sessao = []
    bot_mensagem = []
    notificacao_tipo = [
        {"codigo_tipo": "PEDIDO_APROVADO", "titulo_padrao": "Compra Concluída com Sucesso!"},
        {"codigo_tipo": "ERRO_BTC", "titulo_padrao": "Pagamento com Bitcoin Não Concluído"},
        {"codigo_tipo": "PROMO_VOUCHER", "titulo_padrao": "Cupom TREVO35 Disponível"},
    ]
    notificacao_usuario = [
        {
            "id_notificacao": "notif-001",
            "id_usuario": "usr-jairo-001",
            "codigo_tipo": "PROMO_VOUCHER",
            "mensagem": "Use TREVO35 e garanta 35% de desconto no checkout!",
            "lida": False,
            "criada_em": "2025-03-26T09:00:00Z",
        }
    ]
    auditoria_acesso = []

    return {
        # D01
        "pais": pais,
        "idioma": idioma,
        "moeda": moeda,
        "usuario": usuario,
        "credencial_local": credencial_local,
        "provedor_oauth": provedor_oauth,
        "usuario_oauth": usuario_oauth,
        "perfil_acesso": perfil_acesso,
        "permissao": permissao,
        "perfil_permissao": perfil_permissao,
        "usuario_perfil": usuario_perfil,
        "sessao_dispositivo": sessao_dispositivo,
        # D02
        "uf_estado": uf_estado,
        "cidade": cidade,
        "bairro": bairro,
        "cep_faixa": cep_faixa,
        "endereco": endereco,
        "usuario_endereco": usuario_endereco,
        # D03
        "nivel_reputacao": nivel_reputacao,
        "vendedor": vendedor,
        "vendedor_selo": vendedor_selo,
        "vendedor_idioma": vendedor_idioma,
        "vendedor_pais_atuacao": vendedor_pais_atuacao,
        # D04
        "categoria_tema": categoria_tema,
        "categoria": categoria,
        "categoria_traducao": categoria_traducao,
        "produto": produto,
        "produto_traducao": produto_traducao,
        "produto_categoria": produto_categoria,
        "produto_midia": produto_midia,
        "produto_tag_logistica": produto_tag_logistica,
        "produto_especificacao": produto_especificacao,
        "produto_preco_moeda": produto_preco_moeda,
        # D05
        "rede_blockchain": rede_blockchain,
        "certificacao_eco": certificacao_eco,
        "produto_certificacao": produto_certificacao,
        "rastreio_provenance": rastreio_provenance,
        # D06
        "voucher": voucher,
        "voucher_regra_pagamento": voucher_regra_pagamento,
        "voucher_categoria": voucher_categoria,
        "tipo_seguro": tipo_seguro,
        "carrinho": carrinho,
        "carrinho_item": carrinho_item,
        "carrinho_voucher_aplicado": carrinho_voucher_aplicado,
        # D07
        "janela_entrega": janela_entrega,
        "modalidade_frete": modalidade_frete,
        "cotacao_frete": cotacao_frete,
        "pedido": pedido,
        "pedido_item": pedido_item,
        # D08
        "meio_pagamento": meio_pagamento,
        "bandeira_cartao": bandeira_cartao,
        "cartao_salvo": cartao_salvo,
        "tabela_parcelamento": tabela_parcelamento,
        "transacao_pagamento": transacao_pagamento,
        "pagamento_cartao": pagamento_cartao,
        "pagamento_pix": pagamento_pix,
        "pagamento_bitcoin": pagamento_bitcoin,
        "pagamento_boleto": pagamento_boleto,
        "pagamento_transferencia": pagamento_transferencia,
        "erro_pagamento_log": erro_pagamento_log,
        # D09
        "tag_avaliacao": tag_avaliacao,
        "avaliacao_produto": avaliacao_produto,
        "avaliacao_tag_selecionada": avaliacao_tag_selecionada,
        "avaliacao_foto": avaliacao_foto,
        "avaliacao_voto_util": avaliacao_voto_util,
        # D10
        "bot_intencao": bot_intencao,
        "bot_sessao": bot_sessao,
        "bot_mensagem": bot_mensagem,
        "notificacao_tipo": notificacao_tipo,
        "notificacao_usuario": notificacao_usuario,
        "auditoria_acesso": auditoria_acesso,
    }


def write_seed_file(path: Path = SEED_PATH) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = build_seed_data()
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


if __name__ == "__main__":
    out = write_seed_file()
    print(f"[SEED] Generated {out} with {len(json.loads(out.read_text(encoding='utf-8')))} 4NF tables.")
