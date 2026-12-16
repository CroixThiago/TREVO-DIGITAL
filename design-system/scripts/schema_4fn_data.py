"""
Trevo Digital — Catálogo Completo do Modelo Normalizado na 4ª Forma Normal (4FN)
71 tabelas reais distribuídas em 10 domínios funcionais, cobrindo:
- Operação global (15+ países, multi-idioma, multi-moeda)
- Identidade, RBAC, OAuth e Sessões
- Localização e Endereços normalizados
- Vendedores e Reputação (Nível Ouro)
- Catálogo, Categorias Temáticas, Mídia, Tags e SEO
- Rastreabilidade Blockchain (Provenance) e Certificações Eco
- Carrinho, Vouchers (TREVO35) e Seguros
- Checkout, Frete CEP e Agendamento de Entrega
- Pagamentos (PIX, Bitcoin, Boleto, Transferência, Cartões e Parcelamento)
- Avaliações (Diferencial 2), TrevoBot, Notificações e Auditoria de Acesso
"""

from __future__ import annotations

DOMAINS = [
    (1, "Identidade, Acesso & RBAC", "#003461"),
    (2, "Localização & Endereços", "#0083CA"),
    (3, "Vendedores & Reputação", "#FCAF17"),
    (4, "Catálogo, Temas & SEO", "#F26522"),
    (5, "Blockchain & Sustentabilidade", "#1E8E3E"),
    (6, "Carrinho, Vouchers & Seguros", "#00AFAD"),
    (7, "Checkout, Frete & Entrega", "#003461"),
    (8, "Pagamentos & Parcelamento", "#0083CA"),
    (9, "Avaliações & Prova Social", "#FCAF17"),
    (10, "TrevoBot, Notificações & Auditoria", "#555555"),
]


def t(
    code: str,
    domain: int,
    name: str,
    pk: str,
    fks: list[tuple[str, str, str]],
    cols: list[tuple[str, str, str, str]],
    nf4_note: str,
) -> dict:
    return {
        "code": code,
        "domain": domain,
        "name": name,
        "pk": pk,
        "fks": fks,
        "cols": cols,
        "nf4_note": nf4_note,
    }


TABLES_4FN: list[dict] = [
    # =========================================================================
    # DOMÍNIO 1: IDENTIDADE, ACESSO & RBAC (12 tabelas)
    # =========================================================================
    t("T01", 1, "pais", "codigo_iso2", [], [
        ("codigo_iso2", "CHAR(2)", "PK", "Código ISO 3166-1 alpha-2 (BR, US, PT...)"),
        ("nome_oficial", "VARCHAR(80)", "NOT NULL", "Nome do país"),
        ("ddi", "VARCHAR(6)", "NOT NULL", "Prefixo telefônico (+55)"),
        ("ativo", "BOOLEAN", "NOT NULL", "Habilitado na operação global (15+ países)"),
    ], "3FN/4FN: Domínio geográfico independente sem repetição em usuário ou endereço."),
    t("T02", 1, "idioma", "codigo_bcp47", [], [
        ("codigo_bcp47", "VARCHAR(10)", "PK", "Código BCP-47 (pt-BR, en-US, es-ES)"),
        ("nome_nativo", "VARCHAR(50)", "NOT NULL", "Nome exibido no seletor"),
        ("direcao_texto", "CHAR(3)", "NOT NULL", "LTR ou RTL"),
    ], "3FN/4FN: Tabela de domínio i18n isolada para traduções sem MVD."),
    t("T03", 1, "moeda", "codigo_iso4217", [], [
        ("codigo_iso4217", "CHAR(3)", "PK", "Código ISO 4217 ou cripto (BRL, USD, BTC)"),
        ("simbolo", "VARCHAR(6)", "NOT NULL", "Símbolo oficial (R$, US$, ₿)"),
        ("casas_decimais", "SMALLINT", "NOT NULL", "Precisão decimal (2 para BRL, 8 para BTC)"),
        ("taxa_cambio_usd", "DECIMAL(18,8)", "NOT NULL", "Fator de conversão base USD"),
    ], "3FN/4FN: Evita dependência transitiva símbolo/precisão em produto e pedido."),
    t("T04", 1, "usuario", "id_usuario", [("codigo_idioma_pref", "idioma", "codigo_bcp47"), ("codigo_moeda_pref", "moeda", "codigo_iso4217")], [
        ("id_usuario", "UUID", "PK", "Identificador único do usuário"),
        ("nome_completo", "VARCHAR(120)", "NOT NULL", "Ex.: Jairo Bittencourt Lauzem"),
        ("email_principal", "VARCHAR(160)", "UNIQUE NOT NULL", "E-mail canônico de login"),
        ("avatar_url", "VARCHAR(255)", "NULL", "Foto do perfil na Top App Bar"),
        ("codigo_idioma_pref", "VARCHAR(10)", "FK NOT NULL", "Idioma preferencial"),
        ("codigo_moeda_pref", "CHAR(3)", "FK NOT NULL", "Moeda preferencial"),
        ("criado_em", "TIMESTAMP", "NOT NULL", "Data de cadastro"),
    ], "3FN/4FN: Separa dados cadastrais de credenciais, provedores OAuth e perfis."),
    t("T05", 1, "credencial_local", "id_usuario", [("id_usuario", "usuario", "id_usuario")], [
        ("id_usuario", "UUID", "PK, FK", "Relação 1:1 opcional com usuário"),
        ("senha_hash", "VARCHAR(255)", "NOT NULL", "Hash Argon2id/PBKDF2"),
        ("biometria_habilitada", "BOOLEAN", "NOT NULL", "Habilita reconhecimento facial/digital"),
        ("tentativas_falhas", "SMALLINT", "NOT NULL", "Contador para bloqueio preventivo"),
        ("atualizada_em", "TIMESTAMP", "NOT NULL", "Última troca de senha"),
    ], "BCNF/4FN: Isola segredos de autenticação da entidade usuario (segurança e 1:0..1)."),
    t("T06", 1, "provedor_oauth", "id_provedor", [], [
        ("id_provedor", "SMALLINT", "PK", "ID do provedor"),
        ("slug", "VARCHAR(20)", "UNIQUE NOT NULL", "google, apple, microsoft"),
        ("nome_exibicao", "VARCHAR(40)", "NOT NULL", "Conta Google, Conta Apple, Conta Microsoft"),
    ], "3FN: Domínio fechado dos provedores exibidos na tela de Login."),
    t("T07", 1, "usuario_oauth", "id_usuario, id_provedor", [("id_usuario", "usuario", "id_usuario"), ("id_provedor", "provedor_oauth", "id_provedor")], [
        ("id_usuario", "UUID", "PK, FK", "Usuário vinculado"),
        ("id_provedor", "SMALLINT", "PK, FK", "Provedor OAuth"),
        ("subject_externo", "VARCHAR(128)", "NOT NULL", "ID único retornado pelo provedor"),
        ("vinculado_em", "TIMESTAMP", "NOT NULL", "Data do vínculo"),
    ], "4FN: Elimina MVD usuario ↠ provedor_oauth sem misturar com credenciais locais."),
    t("T08", 1, "perfil_acesso", "id_perfil", [], [
        ("id_perfil", "SMALLINT", "PK", "ID do papel RBAC"),
        ("codigo", "VARCHAR(30)", "UNIQUE NOT NULL", "VISITANTE, CLIENTE, VENDEDOR, OURO, ADMIN"),
        ("descricao", "VARCHAR(140)", "NOT NULL", "Escopo funcional do perfil"),
    ], "3FN/4FN: Tabela mestre de papéis RBAC."),
    t("T09", 1, "permissao", "id_permissao", [], [
        ("id_permissao", "SMALLINT", "PK", "ID da permissão atômica"),
        ("recurso", "VARCHAR(60)", "NOT NULL", "Ex.: produto, pedido, avaliacao, voucher"),
        ("acao", "VARCHAR(20)", "NOT NULL", "CREATE, READ, UPDATE, DELETE, EXECUTE"),
    ], "3FN/4FN: Granularidade atômica recurso + ação (1FN)."),
    t("T10", 1, "perfil_permissao", "id_perfil, id_permissao", [("id_perfil", "perfil_acesso", "id_perfil"), ("id_permissao", "permissao", "id_permissao")], [
        ("id_perfil", "SMALLINT", "PK, FK", "Papel RBAC"),
        ("id_permissao", "SMALLINT", "PK, FK", "Permissão atribuída"),
    ], "4FN: Decomposição pura N:M entre papéis e permissões."),
    t("T11", 1, "usuario_perfil", "id_usuario, id_perfil", [("id_usuario", "usuario", "id_usuario"), ("id_perfil", "perfil_acesso", "id_perfil")], [
        ("id_usuario", "UUID", "PK, FK", "Usuário"),
        ("id_perfil", "SMALLINT", "PK, FK", "Perfil atribuído"),
        ("concedido_em", "TIMESTAMP", "NOT NULL", "Timestamp de concessão"),
    ], "4FN: Elimina MVD usuario ↠ perfil_acesso independente de provedores OAuth."),
    t("T12", 1, "sessao_dispositivo", "id_sessao", [("id_usuario", "usuario", "id_usuario")], [
        ("id_sessao", "UUID", "PK", "ID único da sessão ativa"),
        ("id_usuario", "UUID", "FK NOT NULL", "Usuário autenticado"),
        ("canal", "VARCHAR(20)", "NOT NULL", "MOBILE_KIVY ou WEB_DESKTOP"),
        ("token_hash", "VARCHAR(128)", "NOT NULL", "Hash do token local de sessão"),
        ("expira_em", "TIMESTAMP", "NOT NULL", "Validade da sessão"),
        ("revogada", "BOOLEAN", "NOT NULL", "Controle de logout/revogação"),
    ], "3FN/4FN: Rastreia múltiplos dispositivos simultâneos por usuário."),

    # =========================================================================
    # DOMÍNIO 2: LOCALIZAÇÃO & ENDEREÇOS (6 tabelas)
    # =========================================================================
    t("T13", 2, "uf_estado", "id_uf", [("codigo_pais", "pais", "codigo_iso2")], [
        ("id_uf", "INTEGER", "PK", "ID da unidade federativa/estado"),
        ("codigo_pais", "CHAR(2)", "FK NOT NULL", "País (ex.: BR)"),
        ("sigla", "VARCHAR(6)", "NOT NULL", "Ex.: SP, RJ, MG"),
        ("nome", "VARCHAR(60)", "NOT NULL", "Ex.: São Paulo"),
    ], "3FN: Remove dependência transitiva estado → país da tabela de endereços."),
    t("T14", 2, "cidade", "id_cidade", [("id_uf", "uf_estado", "id_uf")], [
        ("id_cidade", "INTEGER", "PK", "ID da cidade"),
        ("id_uf", "INTEGER", "FK NOT NULL", "UF pertencente"),
        ("nome", "VARCHAR(90)", "NOT NULL", "Ex.: São Paulo"),
        ("regiao_frete", "VARCHAR(30)", "NOT NULL", "Ex.: Sudeste, Norte (para Frete Grátis)"),
    ], "3FN: Evita repetição de cidade/região em cada endereço."),
    t("T15", 2, "bairro", "id_bairro", [("id_cidade", "cidade", "id_cidade")], [
        ("id_bairro", "INTEGER", "PK", "ID do bairro"),
        ("id_cidade", "INTEGER", "FK NOT NULL", "Cidade"),
        ("nome", "VARCHAR(80)", "NOT NULL", "Ex.: Centro"),
    ], "3FN: Normaliza hierarquia bairro → cidade → UF → país."),
    t("T16", 2, "cep_faixa", "cep_codigo", [("id_bairro", "bairro", "id_bairro")], [
        ("cep_codigo", "CHAR(8)", "PK", "CEP sem hífen (ex.: 01001000)"),
        ("id_bairro", "INTEGER", "FK NOT NULL", "Bairro correspondente"),
        ("logradouro_padrao", "VARCHAR(120)", "NOT NULL", "Ex.: Rua João Paulo Marconi"),
    ], "3FN/BCNF: CEP determina logradouro/bairro sem duplicar no endereço do cliente."),
    t("T17", 2, "endereco", "id_endereco", [("cep_codigo", "cep_faixa", "cep_codigo")], [
        ("id_endereco", "UUID", "PK", "ID do endereço físico"),
        ("cep_codigo", "CHAR(8)", "FK NOT NULL", "CEP base"),
        ("numero", "VARCHAR(15)", "NOT NULL", "Ex.: 698"),
        ("complemento", "VARCHAR(60)", "NULL", "Apto, bloco, referência"),
    ], "3FN/4FN: Endereço atômico reutilizável por usuários e entregas."),
    t("T18", 2, "usuario_endereco", "id_usuario, id_endereco", [("id_usuario", "usuario", "id_usuario"), ("id_endereco", "endereco", "id_endereco")], [
        ("id_usuario", "UUID", "PK, FK", "Usuário"),
        ("id_endereco", "UUID", "PK, FK", "Endereço associado"),
        ("nome_destinatario", "VARCHAR(120)", "NOT NULL", "Ex.: Jairo Bittencourt Lauzem"),
        ("apelido", "VARCHAR(30)", "NOT NULL", "Casa, Trabalho"),
        ("principal", "BOOLEAN", "NOT NULL", "Exibido no cabeçalho"),
    ], "4FN: Permite múltiplos endereços por usuário e compartilhamento entre contas."),

    # =========================================================================
    # DOMÍNIO 3: VENDEDORES & REPUTAÇÃO (5 tabelas)
    # =========================================================================
    t("T19", 3, "nivel_reputacao", "id_nivel", [], [
        ("id_nivel", "SMALLINT", "PK", "ID do nível"),
        ("codigo", "VARCHAR(20)", "UNIQUE NOT NULL", "BRONZE, PRATA, OURO"),
        ("titulo_selo", "VARCHAR(30)", "NOT NULL", "NÍVEL OURO"),
        ("nota_minima", "DECIMAL(3,2)", "NOT NULL", "Ex.: 4.50"),
    ], "3FN: Elimina dependência transitiva vendedor → nível → nota_minima."),
    t("T20", 3, "vendedor", "id_vendedor", [("id_usuario", "usuario", "id_usuario"), ("id_nivel", "nivel_reputacao", "id_nivel"), ("codigo_pais_sede", "pais", "codigo_iso2")], [
        ("id_vendedor", "UUID", "PK", "ID do vendedor"),
        ("id_usuario", "UUID", "FK UNIQUE NOT NULL", "Conta proprietária"),
        ("nome_fantasia", "VARCHAR(80)", "NOT NULL", "Ex.: PalmierVert, KOROVA"),
        ("id_nivel", "SMALLINT", "FK NOT NULL", "Nível de reputação atual"),
        ("codigo_pais_sede", "CHAR(2)", "FK NOT NULL", "País de origem"),
        ("nota_media", "DECIMAL(3,2)", "NOT NULL", "Ex.: 4.80"),
        ("total_votos", "INTEGER", "NOT NULL", "Ex.: 95"),
    ], "3FN/4FN: Dados unitários do vendedor sem listas multivaloradas."),
    t("T21", 3, "vendedor_selo", "id_vendedor, codigo_selo", [("id_vendedor", "vendedor", "id_vendedor")], [
        ("id_vendedor", "UUID", "PK, FK", "Vendedor"),
        ("codigo_selo", "VARCHAR(30)", "PK", "FAIR_TRADE, CARBON_NEUTRAL, IBD"),
        ("concedido_em", "DATE", "NOT NULL", "Data da conquista"),
    ], "4FN: Elimina MVD vendedor ↠ selos."),
    t("T22", 3, "vendedor_idioma", "id_vendedor, codigo_idioma", [("id_vendedor", "vendedor", "id_vendedor"), ("codigo_idioma", "idioma", "codigo_bcp47")], [
        ("id_vendedor", "UUID", "PK, FK", "Vendedor"),
        ("codigo_idioma", "VARCHAR(10)", "PK, FK", "Idioma de atendimento"),
    ], "4FN: Elimina MVD vendedor ↠ idioma | pais_atuacao."),
    t("T23", 3, "vendedor_pais_atuacao", "id_vendedor, codigo_pais", [("id_vendedor", "vendedor", "id_vendedor"), ("codigo_pais", "pais", "codigo_iso2")], [
        ("id_vendedor", "UUID", "PK, FK", "Vendedor"),
        ("codigo_pais", "CHAR(2)", "PK, FK", "País onde entrega (15+ países)"),
    ], "4FN: Fato multivalorado independente de vendedor_idioma (critério estrito da 4FN)."),

    # =========================================================================
    # DOMÍNIO 4: CATÁLOGO, TEMAS & SEO (10 tabelas)
    # =========================================================================
    t("T24", 4, "categoria_tema", "id_tema", [], [
        ("id_tema", "SMALLINT", "PK", "ID do tema visual"),
        ("slug_tema", "VARCHAR(20)", "UNIQUE NOT NULL", "default, moda, casa, saude"),
        ("cor_header_hex", "CHAR(7)", "NOT NULL", "#003461, #F26522, #FCAF17, #00AFAD"),
        ("cor_texto_hex", "CHAR(7)", "NOT NULL", "#FFFFFF ou #003461 (WCAG AA)"),
    ], "3FN: Desacopla regras cromáticas do Design System da hierarquia de categorias."),
    t("T25", 4, "categoria", "id_categoria", [("id_tema", "categoria_tema", "id_tema"), ("id_categoria_pai", "categoria", "id_categoria")], [
        ("id_categoria", "INTEGER", "PK", "ID da categoria"),
        ("slug_seo", "VARCHAR(80)", "UNIQUE NOT NULL", "moda-e-acessorios"),
        ("id_tema", "SMALLINT", "FK NOT NULL", "Tema aplicado no TopAppBar"),
        ("id_categoria_pai", "INTEGER", "FK NULL", "Auto-relacionamento hierárquico"),
        ("ordem_exibicao", "SMALLINT", "NOT NULL", "Posição no carrossel de categorias"),
    ], "3FN/4FN: Hierarquia limpa de categorias com tema vinculado."),
    t("T26", 4, "categoria_traducao", "id_categoria, codigo_idioma", [("id_categoria", "categoria", "id_categoria"), ("codigo_idioma", "idioma", "codigo_bcp47")], [
        ("id_categoria", "INTEGER", "PK, FK", "Categoria"),
        ("codigo_idioma", "VARCHAR(10)", "PK, FK", "Idioma"),
        ("nome", "VARCHAR(60)", "NOT NULL", "RECOMENDADOS, MODA E ACESSÓRIOS..."),
        ("meta_title_seo", "VARCHAR(70)", "NOT NULL", "Title SEO"),
    ], "4FN: Separa localização por idioma da estrutura de categoria."),
    t("T27", 4, "produto", "id_produto", [("id_vendedor", "vendedor", "id_vendedor")], [
        ("id_produto", "UUID", "PK", "ID único do produto"),
        ("sku", "VARCHAR(40)", "UNIQUE NOT NULL", "Código SKU"),
        ("slug_seo", "VARCHAR(120)", "UNIQUE NOT NULL", "kit-de-hortifruti-organico"),
        ("id_vendedor", "UUID", "FK NOT NULL", "Vendedor ofertante"),
        ("nota_media", "DECIMAL(3,2)", "NOT NULL", "Ex.: 4.80"),
        ("total_votos", "INTEGER", "NOT NULL", "Ex.: 95"),
        ("secao_destaque", "VARCHAR(30)", "NOT NULL", "PRINCIPAIS_BUSCAS ou ULTIMAS_BUSCAS"),
        ("estoque_disponivel", "INTEGER", "NOT NULL", "Quantidade em estoque"),
        ("ativo", "BOOLEAN", "NOT NULL", "Publicado no catálogo"),
    ], "3FN/4FN: Entidade núcleo sem descrições traduzidas, preços multimoeda ou listas de mídia."),
    t("T28", 4, "produto_traducao", "id_produto, codigo_idioma", [("id_produto", "produto", "id_produto"), ("codigo_idioma", "idioma", "codigo_bcp47")], [
        ("id_produto", "UUID", "PK, FK", "Produto"),
        ("codigo_idioma", "VARCHAR(10)", "PK, FK", "Idioma"),
        ("titulo_h1", "VARCHAR(120)", "NOT NULL", "Kit de Hortifruti Orgânico"),
        ("resumo_card", "VARCHAR(180)", "NOT NULL", "Texto curto exibido no Product Card"),
        ("descricao_completa", "TEXT", "NOT NULL", "Descrição técnica detalhada"),
        ("meta_description_seo", "VARCHAR(160)", "NOT NULL", "Meta tag SEO"),
    ], "4FN: Fato dependente de (produto, idioma)."),
    t("T29", 4, "produto_categoria", "id_produto, id_categoria", [("id_produto", "produto", "id_produto"), ("id_categoria", "categoria", "id_categoria")], [
        ("id_produto", "UUID", "PK, FK", "Produto"),
        ("id_categoria", "INTEGER", "PK, FK", "Categoria"),
        ("principal", "BOOLEAN", "NOT NULL", "Categoria canônica para breadcrumb SEO"),
    ], "4FN: Elimina MVD produto ↠ categoria."),
    t("T30", 4, "produto_midia", "id_midia", [("id_produto", "produto", "id_produto")], [
        ("id_midia", "UUID", "PK", "ID da imagem/vídeo"),
        ("id_produto", "UUID", "FK NOT NULL", "Produto"),
        ("url_recurso", "VARCHAR(255)", "NOT NULL", "Caminho da imagem 1:1 WebP"),
        ("alt_seo", "VARCHAR(140)", "NOT NULL", "Atributo alt obrigatório para SEO"),
        ("ordem", "SMALLINT", "NOT NULL", "Ordem na galeria (dots)"),
    ], "4FN: Múltiplas mídias independentes de idiomas e tags."),
    t("T31", 4, "produto_tag_logistica", "id_produto, codigo_tag", [("id_produto", "produto", "id_produto")], [
        ("id_produto", "UUID", "PK, FK", "Produto"),
        ("codigo_tag", "VARCHAR(30)", "PK", "FRETE_GRATIS, COMPRA_INTERNACIONAL"),
        ("regiao_aplicavel", "VARCHAR(60)", "NULL", "Ex.: Norte e Sudeste / Todo o Brasil"),
    ], "4FN: Elimina MVD produto ↠ tag_logistica | especificacao."),
    t("T32", 4, "produto_especificacao", "id_produto, codigo_idioma, chave", [("id_produto", "produto", "id_produto"), ("codigo_idioma", "idioma", "codigo_bcp47")], [
        ("id_produto", "UUID", "PK, FK", "Produto"),
        ("codigo_idioma", "VARCHAR(10)", "PK, FK", "Idioma"),
        ("chave", "VARCHAR(50)", "PK", "Volume, Embalagem, Tecnologia"),
        ("valor", "VARCHAR(200)", "NOT NULL", "5kg (personalizável via app Trevo)"),
    ], "4FN: Pares chave-valor normalizados por idioma sem colunas genéricas."),
    t("T33", 4, "produto_preco_moeda", "id_produto, codigo_moeda", [("id_produto", "produto", "id_produto"), ("codigo_moeda", "moeda", "codigo_iso4217")], [
        ("id_produto", "UUID", "PK, FK", "Produto"),
        ("codigo_moeda", "CHAR(3)", "PK, FK", "Moeda (BRL, USD...)"),
        ("preco_original", "DECIMAL(12,2)", "NULL", "Preço riscado (ex.: 299.90)"),
        ("preco_atual", "DECIMAL(12,2)", "NOT NULL", "Preço vigente (ex.: 239.00)"),
        ("percentual_off", "SMALLINT", "NULL", "Ex.: 20, 35"),
    ], "4FN: Suporta precificação multi-moeda independente das especificações e mídias."),

    # =========================================================================
    # DOMÍNIO 5: BLOCKCHAIN & SUSTENTABILIDADE (4 tabelas)
    # =========================================================================
    t("T34", 5, "rede_blockchain", "id_rede", [], [
        ("id_rede", "SMALLINT", "PK", "ID da rede"),
        ("nome", "VARCHAR(40)", "UNIQUE NOT NULL", "Ethereum, Bitcoin"),
        ("api_origem", "VARCHAR(60)", "NOT NULL", "API Provenance"),
    ], "3FN: Catálogo de redes blockchain usadas em rastreio e pagamento."),
    t("T35", 5, "certificacao_eco", "id_certificacao", [], [
        ("id_certificacao", "SMALLINT", "PK", "ID do selo ambiental"),
        ("sigla", "VARCHAR(20)", "UNIQUE NOT NULL", "IBD, USDA_ORGANIC, FAIR_TRADE"),
        ("nome_completo", "VARCHAR(80)", "NOT NULL", "Instituto Biodinâmico / USDA Organic"),
    ], "3FN: Domínio de certificações ecológicas."),
    t("T36", 5, "produto_certificacao", "id_produto, id_certificacao", [("id_produto", "produto", "id_produto"), ("id_certificacao", "certificacao_eco", "id_certificacao")], [
        ("id_produto", "UUID", "PK, FK", "Produto"),
        ("id_certificacao", "SMALLINT", "PK, FK", "Certificação"),
        ("codigo_registro", "VARCHAR(60)", "NOT NULL", "Número do certificado"),
    ], "4FN: Elimina MVD produto ↠ certificacao_eco."),
    t("T37", 5, "rastreio_provenance", "id_rastreio", [("id_produto", "produto", "id_produto"), ("id_rede", "rede_blockchain", "id_rede")], [
        ("id_rastreio", "UUID", "PK", "ID do registro on-chain"),
        ("id_produto", "UUID", "FK NOT NULL", "Produto rastreado"),
        ("id_rede", "SMALLINT", "FK NOT NULL", "Rede blockchain"),
        ("emissao_co2_kg", "DECIMAL(8,3)", "NOT NULL", "Emissões de CO₂ por produto"),
        ("distancia_km", "DECIMAL(8,2)", "NOT NULL", "Distância de transporte"),
        ("qr_hash_tx", "VARCHAR(128)", "NOT NULL", "Hash verificável via QR Code"),
    ], "3FN/4FN: Dados imutáveis de rastreamento de carbono por lote/produto."),

    # =========================================================================
    # DOMÍNIO 6: CARRINHO, VOUCHERS & SEGUROS (7 tabelas)
    # =========================================================================
    t("T38", 6, "voucher", "codigo_voucher", [], [
        ("codigo_voucher", "VARCHAR(24)", "PK", "Ex.: TREVO35"),
        ("percentual_desconto", "DECIMAL(5,2)", "NOT NULL", "Ex.: 35.00"),
        ("ativo", "BOOLEAN", "NOT NULL", "Disponível para uso"),
        ("valido_ate", "TIMESTAMP", "NULL", "Expiração promocional"),
    ], "3FN: Entidade pura de cupons promocionais."),
    t("T39", 6, "voucher_regra_pagamento", "codigo_voucher, codigo_meio", [("codigo_voucher", "voucher", "codigo_voucher"), ("codigo_meio", "meio_pagamento", "codigo_meio")], [
        ("codigo_voucher", "VARCHAR(24)", "PK, FK", "Voucher"),
        ("codigo_meio", "VARCHAR(24)", "PK, FK", "Meio elegível (ex.: CARTAO_CREDITO)"),
    ], "4FN: Elimina MVD voucher ↠ meio_pagamento | categoria."),
    t("T40", 6, "voucher_categoria", "codigo_voucher, id_categoria", [("codigo_voucher", "voucher", "codigo_voucher"), ("id_categoria", "categoria", "id_categoria")], [
        ("codigo_voucher", "VARCHAR(24)", "PK, FK", "Voucher"),
        ("id_categoria", "INTEGER", "PK, FK", "Categoria elegível"),
    ], "4FN: Fato multivalorado independente de voucher_regra_pagamento."),
    t("T41", 6, "tipo_seguro", "id_seguro", [], [
        ("id_seguro", "SMALLINT", "PK", "ID da opção de seguro"),
        ("codigo", "VARCHAR(20)", "UNIQUE NOT NULL", "COMPLETO, BASICO, SEM_SEGURO"),
        ("titulo", "VARCHAR(40)", "NOT NULL", "Seguro Completo / Seguro Básico / Sem Seguro"),
        ("descricao", "VARCHAR(220)", "NOT NULL", "Cobertura avarias, perdas, atrasos (48h)"),
        ("percentual_taxa", "DECIMAL(5,2)", "NOT NULL", "5.00, 3.00 ou 0.00"),
    ], "3FN: Domínio de seguros evitando duplicação de taxa e texto nos pedidos."),
    t("T42", 6, "carrinho", "id_carrinho", [("id_usuario", "usuario", "id_usuario"), ("id_seguro", "tipo_seguro", "id_seguro"), ("codigo_moeda", "moeda", "codigo_iso4217")], [
        ("id_carrinho", "UUID", "PK", "ID do carrinho"),
        ("id_usuario", "UUID", "FK NOT NULL", "Dono do carrinho"),
        ("id_seguro", "SMALLINT", "FK NULL", "Seguro selecionado na Etapa 1"),
        ("codigo_moeda", "CHAR(3)", "FK NOT NULL", "Moeda da sessão"),
        ("atualizado_em", "TIMESTAMP", "NOT NULL", "Última alteração"),
    ], "3FN/4FN: Cabeçalho do carrinho sem itens embutidos."),
    t("T43", 6, "carrinho_item", "id_carrinho, id_produto", [("id_carrinho", "carrinho", "id_carrinho"), ("id_produto", "produto", "id_produto")], [
        ("id_carrinho", "UUID", "PK, FK", "Carrinho"),
        ("id_produto", "UUID", "PK, FK", "Produto adicionado"),
        ("quantidade", "INTEGER", "NOT NULL", "Qtd >= 1"),
        ("preco_unitario_snap", "DECIMAL(12,2)", "NOT NULL", "Preço capturado no momento"),
    ], "2FN/3FN/4FN: Cada atributo depende da chave composta completa (id_carrinho, id_produto)."),
    t("T44", 6, "carrinho_voucher_aplicado", "id_carrinho, codigo_voucher", [("id_carrinho", "carrinho", "id_carrinho"), ("codigo_voucher", "voucher", "codigo_voucher")], [
        ("id_carrinho", "UUID", "PK, FK", "Carrinho"),
        ("codigo_voucher", "VARCHAR(24)", "PK, FK", "Cupom aplicado"),
        ("aplicado_em", "TIMESTAMP", "NOT NULL", "Momento da aplicação"),
    ], "4FN: Desacopla aplicação de cupons dos itens do carrinho."),

    # =========================================================================
    # DOMÍNIO 7: CHECKOUT, FRETE & ENTREGA (5 tabelas)
    # =========================================================================
    t("T45", 7, "janela_entrega", "id_janela", [], [
        ("id_janela", "SMALLINT", "PK", "ID da faixa horária"),
        ("descricao", "VARCHAR(40)", "NOT NULL", "8:00 às 18:00 horas"),
        ("hora_inicio", "TIME", "NOT NULL", "08:00:00"),
        ("hora_fim", "TIME", "NOT NULL", "18:00:00"),
    ], "3FN: Domínio de janelas de agendamento (Etapa 3)."),
    t("T46", 7, "modalidade_frete", "id_modalidade", [], [
        ("id_modalidade", "SMALLINT", "PK", "ID da modalidade"),
        ("codigo", "VARCHAR(30)", "UNIQUE NOT NULL", "EXPRESSO_ECO, PADRAO"),
        ("nome", "VARCHAR(50)", "NOT NULL", "Entrega Sustentável Amanhã"),
        ("prazo_dias_uteis", "SMALLINT", "NOT NULL", "Ex.: 1"),
    ], "3FN: Regras logísticas reutilizáveis."),
    t("T47", 7, "cotacao_frete", "id_cotacao", [("cep_destino", "cep_faixa", "cep_codigo"), ("id_modalidade", "modalidade_frete", "id_modalidade")], [
        ("id_cotacao", "UUID", "PK", "ID da simulação de frete"),
        ("cep_destino", "CHAR(8)", "FK NOT NULL", "CEP consultado na Tela de Produto"),
        ("id_modalidade", "SMALLINT", "FK NOT NULL", "Modalidade logistica"),
        ("valor_frete", "DECIMAL(10,2)", "NOT NULL", "Valor calculado"),
        ("impostos_estimados", "DECIMAL(10,2)", "NOT NULL", "Impostos internacionais/locais"),
        ("data_prevista", "DATE", "NOT NULL", "Ex.: 2025-03-27"),
    ], "3FN/4FN: Histórico de cotações por CEP sem redundância no pedido."),
    t("T48", 7, "pedido", "id_pedido", [
        ("id_usuario", "usuario", "id_usuario"),
        ("id_endereco_entrega", "endereco", "id_endereco"),
        ("id_janela_entrega", "janela_entrega", "id_janela"),
        ("id_seguro", "tipo_seguro", "id_seguro"),
        ("codigo_voucher", "voucher", "codigo_voucher"),
        ("codigo_moeda", "moeda", "codigo_iso4217"),
    ], [
        ("id_pedido", "UUID", "PK", "ID único do pedido (ex.: #TD-8941)"),
        ("id_usuario", "UUID", "FK NOT NULL", "Comprador"),
        ("id_endereco_entrega", "UUID", "FK NOT NULL", "Endereço selecionado na Etapa 2"),
        ("id_janela_entrega", "SMALLINT", "FK NOT NULL", "Horário selecionado na Etapa 3"),
        ("data_entrega_prevista", "DATE", "NOT NULL", "Data confirmada (Etapa 3)"),
        ("id_seguro", "SMALLINT", "FK NOT NULL", "Seguro selecionado"),
        ("codigo_voucher", "VARCHAR(24)", "FK NULL", "TREVO35"),
        ("codigo_moeda", "CHAR(3)", "FK NOT NULL", "BRL"),
        ("valor_original", "DECIMAL(12,2)", "NOT NULL", "R$ 394,70 (Valor + Frete e Impostos)"),
        ("valor_desconto", "DECIMAL(12,2)", "NOT NULL", "- R$ 138,15 (35%)"),
        ("valor_seguro", "DECIMAL(12,2)", "NOT NULL", "+ R$ 19,74"),
        ("valor_total_final", "DECIMAL(12,2)", "NOT NULL", "R$ 269,39"),
        ("nota_embalagem", "VARCHAR(160)", "NOT NULL", "Embalagem retornável e biodegradável"),
        ("status_pedido", "VARCHAR(25)", "NOT NULL", "AGUARDANDO, PAGO, ERRO_PAGTO, ENTREGUE"),
        ("criado_em", "TIMESTAMP", "NOT NULL", "Data da compra"),
    ], "3FN/4FN: Snapshot financeiro completo sem listas de itens ou dados de cartão."),
    t("T49", 7, "pedido_item", "id_pedido, id_produto", [("id_pedido", "pedido", "id_pedido"), ("id_produto", "produto", "id_produto")], [
        ("id_pedido", "UUID", "PK, FK", "Pedido"),
        ("id_produto", "UUID", "PK, FK", "Produto comprado"),
        ("quantidade", "INTEGER", "NOT NULL", "Quantidade"),
        ("preco_unitario", "DECIMAL(12,2)", "NOT NULL", "Valor unitário congelado"),
    ], "2FN/3FN/4FN: Itens do pedido isolados por chave composta."),

    # =========================================================================
    # DOMÍNIO 8: PAGAMENTOS, CARTÕES, PIX & BITCOIN (11 tabelas)
    # =========================================================================
    t("T50", 8, "meio_pagamento", "codigo_meio", [], [
        ("codigo_meio", "VARCHAR(24)", "PK", "PIX, BITCOIN, BOLETO, TRANSFERENCIA, CARTAO_CREDITO, CARTAO_DEBITO"),
        ("nome_exibicao", "VARCHAR(50)", "NOT NULL", "Pagamento via PIX / Bitcoin / Cartão"),
        ("taxa_fixa_usd", "DECIMAL(8,2)", "NOT NULL", "Ex.: 0.05 para Bitcoin"),
    ], "3FN: Domínio único dos meios exibidos na Etapa 4."),
    t("T51", 8, "bandeira_cartao", "codigo_bandeira", [], [
        ("codigo_bandeira", "VARCHAR(20)", "PK", "VISA, MASTERCARD, ELO, AMEX, HIPERCARD"),
        ("nome", "VARCHAR(30)", "NOT NULL", "Nome da bandeira"),
        ("max_parcelas_sem_juros", "SMALLINT", "NOT NULL", "Ex.: 5"),
    ], "3FN: Evita repetir regras de bandeira em cada cartão salvo."),
    t("T52", 8, "cartao_salvo", "id_cartao", [("id_usuario", "usuario", "id_usuario"), ("codigo_bandeira", "bandeira_cartao", "codigo_bandeira")], [
        ("id_cartao", "UUID", "PK", "Token interno do cartão"),
        ("id_usuario", "UUID", "FK NOT NULL", "Titular"),
        ("codigo_bandeira", "VARCHAR(20)", "FK NOT NULL", "MasterCard, Visa, Elo..."),
        ("tipo_cartao", "VARCHAR(10)", "NOT NULL", "CREDITO ou DEBITO"),
        ("nome_no_cartao", "VARCHAR(80)", "NOT NULL", "Ex.: Meu Cartão MasterCard"),
        ("ultimos_4_digitos", "CHAR(4)", "NOT NULL", "Ex.: 1111 (PCI mascarado •••• 1111)"),
        ("validade_mm_aa", "CHAR(5)", "NOT NULL", "Ex.: 08/30"),
        ("token_gateway", "VARCHAR(128)", "NOT NULL", "Token seguro (CVV nunca armazenado)"),
    ], "3FN/PCI-DSS: Armazena apenas token + 4 dígitos finais."),
    t("T53", 8, "tabela_parcelamento", "numero_parcelas", [], [
        ("numero_parcelas", "SMALLINT", "PK", "1 a 11"),
        ("com_juros", "BOOLEAN", "NOT NULL", "False (1x–5x) / True (6x–11x)"),
        ("juros_total_fixo_brl", "DECIMAL(10,2)", "NOT NULL", "0.00 (1–5x), 13.47 (6x)... 58.00 (11x)"),
    ], "3FN: Parametrização das regras de parcelamento sem código duplicado."),
    t("T54", 8, "transacao_pagamento", "id_transacao", [("id_pedido", "pedido", "id_pedido"), ("codigo_meio", "meio_pagamento", "codigo_meio")], [
        ("id_transacao", "UUID", "PK", "ID da tentativa de pagamento"),
        ("id_pedido", "UUID", "FK NOT NULL", "Pedido associado (1:N para suportar retry)"),
        ("codigo_meio", "VARCHAR(24)", "FK NOT NULL", "Meio escolhido"),
        ("valor_cobrado", "DECIMAL(12,2)", "NOT NULL", "269.39"),
        ("status_transacao", "VARCHAR(20)", "NOT NULL", "PENDENTE, APROVADA, FALHOU"),
        ("criada_em", "TIMESTAMP", "NOT NULL", "Timestamp da tentativa"),
    ], "3FN/4FN: Supertipo limpo permitindo múltiplas tentativas (ex.: erro BTC → retry)."),
    t("T55", 8, "pagamento_cartao", "id_transacao", [("id_transacao", "transacao_pagamento", "id_transacao"), ("id_cartao", "cartao_salvo", "id_cartao"), ("numero_parcelas", "tabela_parcelamento", "numero_parcelas")], [
        ("id_transacao", "UUID", "PK, FK", "Subtipo 1:1 de transacao_pagamento"),
        ("id_cartao", "UUID", "FK NOT NULL", "Cartão utilizado"),
        ("numero_parcelas", "SMALLINT", "FK NOT NULL", "Parcelamento selecionado (ex.: 5x)"),
        ("valor_parcela", "DECIMAL(10,2)", "NOT NULL", "R$ 53,88"),
    ], "4FN (Subtipo ISA): Isola atributos exclusivos de cartão sem NULLs em PIX/BTC."),
    t("T56", 8, "pagamento_pix", "id_transacao", [("id_transacao", "transacao_pagamento", "id_transacao")], [
        ("id_transacao", "UUID", "PK, FK", "Subtipo 1:1 de transacao_pagamento"),
        ("codigo_copia_cola", "TEXT", "NOT NULL", "00020126580014BR.GOV.BCB.PIX..."),
        ("expira_em", "TIMESTAMP", "NOT NULL", "Expiração do QR PIX"),
    ], "4FN (Subtipo ISA): Campos exclusivos de PIX."),
    t("T57", 8, "pagamento_bitcoin", "id_transacao", [("id_transacao", "transacao_pagamento", "id_transacao"), ("id_rede", "rede_blockchain", "id_rede")], [
        ("id_transacao", "UUID", "PK, FK", "Subtipo 1:1 de transacao_pagamento"),
        ("id_rede", "SMALLINT", "FK NOT NULL", "Rede Bitcoin"),
        ("endereco_carteira", "VARCHAR(90)", "NOT NULL", "bc1q...x8z3c"),
        ("valor_btc", "DECIMAL(16,8)", "NOT NULL", "0.08200000"),
        ("cotacao_conversao", "DECIMAL(14,2)", "NOT NULL", "Taxa em tempo real"),
    ], "4FN (Subtipo ISA): Campos exclusivos de Bitcoin."),
    t("T58", 8, "pagamento_boleto", "id_transacao", [("id_transacao", "transacao_pagamento", "id_transacao")], [
        ("id_transacao", "UUID", "PK, FK", "Subtipo 1:1"),
        ("linha_digitavel", "VARCHAR(60)", "NOT NULL", "Código de barras"),
        ("vencimento", "DATE", "NOT NULL", "Até 3 dias úteis"),
    ], "4FN (Subtipo ISA): Campos exclusivos de Boleto."),
    t("T59", 8, "pagamento_transferencia", "id_transacao", [("id_transacao", "transacao_pagamento", "id_transacao")], [
        ("id_transacao", "UUID", "PK, FK", "Subtipo 1:1"),
        ("banco_codigo", "VARCHAR(10)", "NOT NULL", "Código bancário"),
        ("conta_destino", "VARCHAR(30)", "NOT NULL", "Conta institucional Trevo Digital"),
    ], "4FN (Subtipo ISA): Campos exclusivos de Transferência Bancária."),
    t("T60", 8, "erro_pagamento_log", "id_erro", [("id_transacao", "transacao_pagamento", "id_transacao")], [
        ("id_erro", "UUID", "PK", "ID do erro registrado"),
        ("id_transacao", "UUID", "FK NOT NULL", "Transação que falhou"),
        ("codigo_motivo", "VARCHAR(40)", "NOT NULL", "SALDO_INSUFICIENTE, ENDERECO_INVALIDO, REDE_BLOCKCHAIN"),
        ("mensagem_usuario", "VARCHAR(200)", "NOT NULL", "Texto do modal 'Pagamento com Bitcoin Não Concluído'"),
        ("registrado_em", "TIMESTAMP", "NOT NULL", "Momento da falha"),
    ], "4FN: Múltiplas causas de erro registradas independentemente da transação."),

    # =========================================================================
    # DOMÍNIO 9: AVALIAÇÕES (DIFERENCIAL 2) & PROVA SOCIAL (5 tabelas)
    # =========================================================================
    t("T61", 9, "tag_avaliacao", "id_tag", [], [
        ("id_tag", "SMALLINT", "PK", "ID da tag rápida do Modal Desktop"),
        ("slug", "VARCHAR(30)", "UNIQUE NOT NULL", "embalagem-sustentavel, entrega-prazo, blockchain"),
        ("rotulo", "VARCHAR(50)", "NOT NULL", "Embalagem Sustentável, Entrega no Prazo..."),
    ], "3FN: Domínio padronizado dos chips de destaque no Modal de Avaliação Desktop."),
    t("T62", 9, "avaliacao_produto", "id_avaliacao", [("id_produto", "produto", "id_produto"), ("id_usuario", "usuario", "id_usuario"), ("id_pedido", "pedido", "id_pedido")], [
        ("id_avaliacao", "UUID", "PK", "ID da avaliação"),
        ("id_produto", "UUID", "FK NOT NULL", "Produto avaliado"),
        ("id_usuario", "UUID", "FK NOT NULL", "Comprador avaliador"),
        ("id_pedido", "UUID", "FK NOT NULL", "Garante compra verificada"),
        ("nota_estrelas", "SMALLINT", "NOT NULL", "1 a 5 estrelas"),
        ("comentario", "VARCHAR(500)", "NOT NULL", "Feedback exibido na Tela de Produto"),
        ("criada_em", "TIMESTAMP", "NOT NULL", "Data da avaliação"),
    ], "3FN/4FN: Fato unitário da avaliação sem listas de tags ou fotos."),
    t("T63", 9, "avaliacao_tag_selecionada", "id_avaliacao, id_tag", [("id_avaliacao", "avaliacao_produto", "id_avaliacao"), ("id_tag", "tag_avaliacao", "id_tag")], [
        ("id_avaliacao", "UUID", "PK, FK", "Avaliação"),
        ("id_tag", "SMALLINT", "PK, FK", "Tag selecionada no modal"),
    ], "4FN: Elimina MVD avaliacao_produto ↠ tag | foto (razão clássica da 4ª Forma Normal)."),
    t("T64", 9, "avaliacao_foto", "id_foto", [("id_avaliacao", "avaliacao_produto", "id_avaliacao")], [
        ("id_foto", "UUID", "PK", "ID da foto anexada"),
        ("id_avaliacao", "UUID", "FK NOT NULL", "Avaliação"),
        ("url_imagem", "VARCHAR(255)", "NOT NULL", "Foto enviada no Modal Desktop"),
        ("ordem", "SMALLINT", "NOT NULL", "Ordem de exibição"),
    ], "4FN: Fato multivalorado independente de avaliacao_tag_selecionada."),
    t("T65", 9, "avaliacao_voto_util", "id_avaliacao, id_usuario", [("id_avaliacao", "avaliacao_produto", "id_avaliacao"), ("id_usuario", "usuario", "id_usuario")], [
        ("id_avaliacao", "UUID", "PK, FK", "Avaliação votada"),
        ("id_usuario", "UUID", "PK, FK", "Usuário que marcou como útil"),
        ("votado_em", "TIMESTAMP", "NOT NULL", "Timestamp"),
    ], "4FN: Impede voto duplicado por usuário."),

    # =========================================================================
    # DOMÍNIO 10: TREVOBOT, NOTIFICAÇÕES & AUDITORIA (6 tabelas)
    # =========================================================================
    t("T66", 10, "bot_intencao", "id_intencao", [("codigo_voucher_sugerido", "voucher", "codigo_voucher")], [
        ("id_intencao", "SMALLINT", "PK", "ID da intenção do TrevoBot"),
        ("codigo", "VARCHAR(40)", "UNIQUE NOT NULL", "DESCONTO_CARTAO, DUVIDA_ENTREGA"),
        ("template_resposta", "TEXT", "NOT NULL", "Sim! Use o voucher 'TREVO35' para 35%..."),
        ("codigo_voucher_sugerido", "VARCHAR(24)", "FK NULL", "TREVO35"),
    ], "3FN: Base de conhecimento estruturada do assistente TrevoBot."),
    t("T67", 10, "bot_sessao", "id_bot_sessao", [("id_usuario", "usuario", "id_usuario"), ("id_carrinho", "carrinho", "id_carrinho")], [
        ("id_bot_sessao", "UUID", "PK", "ID da conversa"),
        ("id_usuario", "UUID", "FK NOT NULL", "Usuário"),
        ("id_carrinho", "UUID", "FK NULL", "Contexto do checkout"),
        ("iniciada_em", "TIMESTAMP", "NOT NULL", "Abertura do chat"),
    ], "3FN/4FN: Separa cabeçalho da conversa das mensagens."),
    t("T68", 10, "bot_mensagem", "id_mensagem", [("id_bot_sessao", "bot_sessao", "id_bot_sessao"), ("id_intencao", "bot_intencao", "id_intencao")], [
        ("id_mensagem", "UUID", "PK", "ID da mensagem"),
        ("id_bot_sessao", "UUID", "FK NOT NULL", "Sessão do chat"),
        ("remetente", "VARCHAR(10)", "NOT NULL", "BOT ou USER"),
        ("conteudo", "TEXT", "NOT NULL", "Texto da bolha"),
        ("id_intencao", "SMALLINT", "FK NULL", "Intenção detectada"),
        ("enviada_em", "TIMESTAMP", "NOT NULL", "Ordem cronológica"),
    ], "4FN: Histórico ordenado de mensagens."),
    t("T69", 10, "notificacao_tipo", "codigo_tipo", [], [
        ("codigo_tipo", "VARCHAR(30)", "PK", "PEDIDO_APROVADO, ERRO_BTC, PROMO_VOUCHER"),
        ("titulo_padrao", "VARCHAR(80)", "NOT NULL", "Título exibido no sininho do header"),
    ], "3FN: Catálogo de tipos de notificação."),
    t("T70", 10, "notificacao_usuario", "id_notificacao", [("id_usuario", "usuario", "id_usuario"), ("codigo_tipo", "notificacao_tipo", "codigo_tipo")], [
        ("id_notificacao", "UUID", "PK", "ID da notificação"),
        ("id_usuario", "UUID", "FK NOT NULL", "Destinatário"),
        ("codigo_tipo", "VARCHAR(30)", "FK NOT NULL", "Tipo"),
        ("mensagem", "VARCHAR(200)", "NOT NULL", "Resumo da notificação"),
        ("lida", "BOOLEAN", "NOT NULL", "Badge do ícone sino"),
        ("criada_em", "TIMESTAMP", "NOT NULL", "Data"),
    ], "3FN/4FN: Caixa de entrada de alertas do usuário."),
    t("T71", 10, "auditoria_acesso", "id_evento", [("id_usuario", "usuario", "id_usuario"), ("id_permissao", "permissao", "id_permissao")], [
        ("id_evento", "UUID", "PK", "ID do log de acesso"),
        ("id_usuario", "UUID", "FK NULL", "Usuário ou NULL para Visitante"),
        ("id_permissao", "SMALLINT", "FK NOT NULL", "Recurso/ação avaliada"),
        ("canal", "VARCHAR(20)", "NOT NULL", "MOBILE_KIVY ou WEB_DESKTOP"),
        ("permitido", "BOOLEAN", "NOT NULL", "Resultado da checagem RBAC"),
        ("registrado_em", "TIMESTAMP", "NOT NULL", "Timestamp do evento"),
    ], "3FN/4FN: Trilha de auditoria imutável para segurança e conformidade."),
]


def generate_sql_ddl() -> str:
    lines = [
        "-- =============================================================================",
        "-- TREVO DIGITAL — SCHEMA RELACIONAL NORMALIZADO NA 4ª FORMA NORMAL (4FN)",
        f"-- Total: {len(TABLES_4FN)} tabelas em 10 domínios funcionais",
        "-- Referência estrutural do modelo relacional (persistido localmente em JSON)",
        "-- =============================================================================",
        "",
    ]
    for tbl in TABLES_4FN:
        lines.append(f"-- [{tbl['code']}] Domínio {tbl['domain']} — {tbl['nf4_note']}")
        lines.append(f"CREATE TABLE {tbl['name']} (")
        col_defs = []
        for cname, ctype, ccons, cdesc in tbl["cols"]:
            null_or_nn = "NOT NULL" if "NOT NULL" in ccons else ("NULL" if "NULL" in ccons else "")
            col_defs.append(f"  {cname} {ctype}" + (f" {null_or_nn}" if null_or_nn else ""))
        pk_cols = tbl["pk"]
        col_defs.append(f"  PRIMARY KEY ({pk_cols})")
        for fk_col, ref_tbl, ref_col in tbl["fks"]:
            col_defs.append(f"  FOREIGN KEY ({fk_col}) REFERENCES {ref_tbl}({ref_col})")
        lines.append(",\n".join(col_defs))
        lines.append(");\n")
    return "\n".join(lines)
