-- =============================================================================
-- TREVO DIGITAL — SCHEMA RELACIONAL NORMALIZADO NA 4ª FORMA NORMAL (4FN)
-- Total: 71 tabelas em 10 domínios funcionais
-- Referência estrutural do modelo relacional (persistido localmente em JSON)
-- =============================================================================

-- [T01] Domínio 1 — 3FN/4FN: Domínio geográfico independente sem repetição em usuário ou endereço.
CREATE TABLE pais (
  codigo_iso2 CHAR(2),
  nome_oficial VARCHAR(80) NOT NULL,
  ddi VARCHAR(6) NOT NULL,
  ativo BOOLEAN NOT NULL,
  PRIMARY KEY (codigo_iso2)
);

-- [T02] Domínio 1 — 3FN/4FN: Tabela de domínio i18n isolada para traduções sem MVD.
CREATE TABLE idioma (
  codigo_bcp47 VARCHAR(10),
  nome_nativo VARCHAR(50) NOT NULL,
  direcao_texto CHAR(3) NOT NULL,
  PRIMARY KEY (codigo_bcp47)
);

-- [T03] Domínio 1 — 3FN/4FN: Evita dependência transitiva símbolo/precisão em produto e pedido.
CREATE TABLE moeda (
  codigo_iso4217 CHAR(3),
  simbolo VARCHAR(6) NOT NULL,
  casas_decimais SMALLINT NOT NULL,
  taxa_cambio_usd DECIMAL(18,8) NOT NULL,
  PRIMARY KEY (codigo_iso4217)
);

-- [T04] Domínio 1 — 3FN/4FN: Separa dados cadastrais de credenciais, provedores OAuth e perfis.
CREATE TABLE usuario (
  id_usuario UUID,
  nome_completo VARCHAR(120) NOT NULL,
  email_principal VARCHAR(160) NOT NULL,
  avatar_url VARCHAR(255) NULL,
  codigo_idioma_pref VARCHAR(10) NOT NULL,
  codigo_moeda_pref CHAR(3) NOT NULL,
  criado_em TIMESTAMP NOT NULL,
  PRIMARY KEY (id_usuario),
  FOREIGN KEY (codigo_idioma_pref) REFERENCES idioma(codigo_bcp47),
  FOREIGN KEY (codigo_moeda_pref) REFERENCES moeda(codigo_iso4217)
);

-- [T05] Domínio 1 — BCNF/4FN: Isola segredos de autenticação da entidade usuario (segurança e 1:0..1).
CREATE TABLE credencial_local (
  id_usuario UUID,
  senha_hash VARCHAR(255) NOT NULL,
  biometria_habilitada BOOLEAN NOT NULL,
  tentativas_falhas SMALLINT NOT NULL,
  atualizada_em TIMESTAMP NOT NULL,
  PRIMARY KEY (id_usuario),
  FOREIGN KEY (id_usuario) REFERENCES usuario(id_usuario)
);

-- [T06] Domínio 1 — 3FN: Domínio fechado dos provedores exibidos na tela de Login.
CREATE TABLE provedor_oauth (
  id_provedor SMALLINT,
  slug VARCHAR(20) NOT NULL,
  nome_exibicao VARCHAR(40) NOT NULL,
  PRIMARY KEY (id_provedor)
);

-- [T07] Domínio 1 — 4FN: Elimina MVD usuario ↠ provedor_oauth sem misturar com credenciais locais.
CREATE TABLE usuario_oauth (
  id_usuario UUID,
  id_provedor SMALLINT,
  subject_externo VARCHAR(128) NOT NULL,
  vinculado_em TIMESTAMP NOT NULL,
  PRIMARY KEY (id_usuario, id_provedor),
  FOREIGN KEY (id_usuario) REFERENCES usuario(id_usuario),
  FOREIGN KEY (id_provedor) REFERENCES provedor_oauth(id_provedor)
);

-- [T08] Domínio 1 — 3FN/4FN: Tabela mestre de papéis RBAC.
CREATE TABLE perfil_acesso (
  id_perfil SMALLINT,
  codigo VARCHAR(30) NOT NULL,
  descricao VARCHAR(140) NOT NULL,
  PRIMARY KEY (id_perfil)
);

-- [T09] Domínio 1 — 3FN/4FN: Granularidade atômica recurso + ação (1FN).
CREATE TABLE permissao (
  id_permissao SMALLINT,
  recurso VARCHAR(60) NOT NULL,
  acao VARCHAR(20) NOT NULL,
  PRIMARY KEY (id_permissao)
);

-- [T10] Domínio 1 — 4FN: Decomposição pura N:M entre papéis e permissões.
CREATE TABLE perfil_permissao (
  id_perfil SMALLINT,
  id_permissao SMALLINT,
  PRIMARY KEY (id_perfil, id_permissao),
  FOREIGN KEY (id_perfil) REFERENCES perfil_acesso(id_perfil),
  FOREIGN KEY (id_permissao) REFERENCES permissao(id_permissao)
);

-- [T11] Domínio 1 — 4FN: Elimina MVD usuario ↠ perfil_acesso independente de provedores OAuth.
CREATE TABLE usuario_perfil (
  id_usuario UUID,
  id_perfil SMALLINT,
  concedido_em TIMESTAMP NOT NULL,
  PRIMARY KEY (id_usuario, id_perfil),
  FOREIGN KEY (id_usuario) REFERENCES usuario(id_usuario),
  FOREIGN KEY (id_perfil) REFERENCES perfil_acesso(id_perfil)
);

-- [T12] Domínio 1 — 3FN/4FN: Rastreia múltiplos dispositivos simultâneos por usuário.
CREATE TABLE sessao_dispositivo (
  id_sessao UUID,
  id_usuario UUID NOT NULL,
  canal VARCHAR(20) NOT NULL,
  token_hash VARCHAR(128) NOT NULL,
  expira_em TIMESTAMP NOT NULL,
  revogada BOOLEAN NOT NULL,
  PRIMARY KEY (id_sessao),
  FOREIGN KEY (id_usuario) REFERENCES usuario(id_usuario)
);

-- [T13] Domínio 2 — 3FN: Remove dependência transitiva estado → país da tabela de endereços.
CREATE TABLE uf_estado (
  id_uf INTEGER,
  codigo_pais CHAR(2) NOT NULL,
  sigla VARCHAR(6) NOT NULL,
  nome VARCHAR(60) NOT NULL,
  PRIMARY KEY (id_uf),
  FOREIGN KEY (codigo_pais) REFERENCES pais(codigo_iso2)
);

-- [T14] Domínio 2 — 3FN: Evita repetição de cidade/região em cada endereço.
CREATE TABLE cidade (
  id_cidade INTEGER,
  id_uf INTEGER NOT NULL,
  nome VARCHAR(90) NOT NULL,
  regiao_frete VARCHAR(30) NOT NULL,
  PRIMARY KEY (id_cidade),
  FOREIGN KEY (id_uf) REFERENCES uf_estado(id_uf)
);

-- [T15] Domínio 2 — 3FN: Normaliza hierarquia bairro → cidade → UF → país.
CREATE TABLE bairro (
  id_bairro INTEGER,
  id_cidade INTEGER NOT NULL,
  nome VARCHAR(80) NOT NULL,
  PRIMARY KEY (id_bairro),
  FOREIGN KEY (id_cidade) REFERENCES cidade(id_cidade)
);

-- [T16] Domínio 2 — 3FN/BCNF: CEP determina logradouro/bairro sem duplicar no endereço do cliente.
CREATE TABLE cep_faixa (
  cep_codigo CHAR(8),
  id_bairro INTEGER NOT NULL,
  logradouro_padrao VARCHAR(120) NOT NULL,
  PRIMARY KEY (cep_codigo),
  FOREIGN KEY (id_bairro) REFERENCES bairro(id_bairro)
);

-- [T17] Domínio 2 — 3FN/4FN: Endereço atômico reutilizável por usuários e entregas.
CREATE TABLE endereco (
  id_endereco UUID,
  cep_codigo CHAR(8) NOT NULL,
  numero VARCHAR(15) NOT NULL,
  complemento VARCHAR(60) NULL,
  PRIMARY KEY (id_endereco),
  FOREIGN KEY (cep_codigo) REFERENCES cep_faixa(cep_codigo)
);

-- [T18] Domínio 2 — 4FN: Permite múltiplos endereços por usuário e compartilhamento entre contas.
CREATE TABLE usuario_endereco (
  id_usuario UUID,
  id_endereco UUID,
  nome_destinatario VARCHAR(120) NOT NULL,
  apelido VARCHAR(30) NOT NULL,
  principal BOOLEAN NOT NULL,
  PRIMARY KEY (id_usuario, id_endereco),
  FOREIGN KEY (id_usuario) REFERENCES usuario(id_usuario),
  FOREIGN KEY (id_endereco) REFERENCES endereco(id_endereco)
);

-- [T19] Domínio 3 — 3FN: Elimina dependência transitiva vendedor → nível → nota_minima.
CREATE TABLE nivel_reputacao (
  id_nivel SMALLINT,
  codigo VARCHAR(20) NOT NULL,
  titulo_selo VARCHAR(30) NOT NULL,
  nota_minima DECIMAL(3,2) NOT NULL,
  PRIMARY KEY (id_nivel)
);

-- [T20] Domínio 3 — 3FN/4FN: Dados unitários do vendedor sem listas multivaloradas.
CREATE TABLE vendedor (
  id_vendedor UUID,
  id_usuario UUID NOT NULL,
  nome_fantasia VARCHAR(80) NOT NULL,
  id_nivel SMALLINT NOT NULL,
  codigo_pais_sede CHAR(2) NOT NULL,
  nota_media DECIMAL(3,2) NOT NULL,
  total_votos INTEGER NOT NULL,
  PRIMARY KEY (id_vendedor),
  FOREIGN KEY (id_usuario) REFERENCES usuario(id_usuario),
  FOREIGN KEY (id_nivel) REFERENCES nivel_reputacao(id_nivel),
  FOREIGN KEY (codigo_pais_sede) REFERENCES pais(codigo_iso2)
);

-- [T21] Domínio 3 — 4FN: Elimina MVD vendedor ↠ selos.
CREATE TABLE vendedor_selo (
  id_vendedor UUID,
  codigo_selo VARCHAR(30),
  concedido_em DATE NOT NULL,
  PRIMARY KEY (id_vendedor, codigo_selo),
  FOREIGN KEY (id_vendedor) REFERENCES vendedor(id_vendedor)
);

-- [T22] Domínio 3 — 4FN: Elimina MVD vendedor ↠ idioma | pais_atuacao.
CREATE TABLE vendedor_idioma (
  id_vendedor UUID,
  codigo_idioma VARCHAR(10),
  PRIMARY KEY (id_vendedor, codigo_idioma),
  FOREIGN KEY (id_vendedor) REFERENCES vendedor(id_vendedor),
  FOREIGN KEY (codigo_idioma) REFERENCES idioma(codigo_bcp47)
);

-- [T23] Domínio 3 — 4FN: Fato multivalorado independente de vendedor_idioma (critério estrito da 4FN).
CREATE TABLE vendedor_pais_atuacao (
  id_vendedor UUID,
  codigo_pais CHAR(2),
  PRIMARY KEY (id_vendedor, codigo_pais),
  FOREIGN KEY (id_vendedor) REFERENCES vendedor(id_vendedor),
  FOREIGN KEY (codigo_pais) REFERENCES pais(codigo_iso2)
);

-- [T24] Domínio 4 — 3FN: Desacopla regras cromáticas do Design System da hierarquia de categorias.
CREATE TABLE categoria_tema (
  id_tema SMALLINT,
  slug_tema VARCHAR(20) NOT NULL,
  cor_header_hex CHAR(7) NOT NULL,
  cor_texto_hex CHAR(7) NOT NULL,
  PRIMARY KEY (id_tema)
);

-- [T25] Domínio 4 — 3FN/4FN: Hierarquia limpa de categorias com tema vinculado.
CREATE TABLE categoria (
  id_categoria INTEGER,
  slug_seo VARCHAR(80) NOT NULL,
  id_tema SMALLINT NOT NULL,
  id_categoria_pai INTEGER NULL,
  ordem_exibicao SMALLINT NOT NULL,
  PRIMARY KEY (id_categoria),
  FOREIGN KEY (id_tema) REFERENCES categoria_tema(id_tema),
  FOREIGN KEY (id_categoria_pai) REFERENCES categoria(id_categoria)
);

-- [T26] Domínio 4 — 4FN: Separa localização por idioma da estrutura de categoria.
CREATE TABLE categoria_traducao (
  id_categoria INTEGER,
  codigo_idioma VARCHAR(10),
  nome VARCHAR(60) NOT NULL,
  meta_title_seo VARCHAR(70) NOT NULL,
  PRIMARY KEY (id_categoria, codigo_idioma),
  FOREIGN KEY (id_categoria) REFERENCES categoria(id_categoria),
  FOREIGN KEY (codigo_idioma) REFERENCES idioma(codigo_bcp47)
);

-- [T27] Domínio 4 — 3FN/4FN: Entidade núcleo sem descrições traduzidas, preços multimoeda ou listas de mídia.
CREATE TABLE produto (
  id_produto UUID,
  sku VARCHAR(40) NOT NULL,
  slug_seo VARCHAR(120) NOT NULL,
  id_vendedor UUID NOT NULL,
  nota_media DECIMAL(3,2) NOT NULL,
  total_votos INTEGER NOT NULL,
  secao_destaque VARCHAR(30) NOT NULL,
  estoque_disponivel INTEGER NOT NULL,
  ativo BOOLEAN NOT NULL,
  PRIMARY KEY (id_produto),
  FOREIGN KEY (id_vendedor) REFERENCES vendedor(id_vendedor)
);

-- [T28] Domínio 4 — 4FN: Fato dependente de (produto, idioma).
CREATE TABLE produto_traducao (
  id_produto UUID,
  codigo_idioma VARCHAR(10),
  titulo_h1 VARCHAR(120) NOT NULL,
  resumo_card VARCHAR(180) NOT NULL,
  descricao_completa TEXT NOT NULL,
  meta_description_seo VARCHAR(160) NOT NULL,
  PRIMARY KEY (id_produto, codigo_idioma),
  FOREIGN KEY (id_produto) REFERENCES produto(id_produto),
  FOREIGN KEY (codigo_idioma) REFERENCES idioma(codigo_bcp47)
);

-- [T29] Domínio 4 — 4FN: Elimina MVD produto ↠ categoria.
CREATE TABLE produto_categoria (
  id_produto UUID,
  id_categoria INTEGER,
  principal BOOLEAN NOT NULL,
  PRIMARY KEY (id_produto, id_categoria),
  FOREIGN KEY (id_produto) REFERENCES produto(id_produto),
  FOREIGN KEY (id_categoria) REFERENCES categoria(id_categoria)
);

-- [T30] Domínio 4 — 4FN: Múltiplas mídias independentes de idiomas e tags.
CREATE TABLE produto_midia (
  id_midia UUID,
  id_produto UUID NOT NULL,
  url_recurso VARCHAR(255) NOT NULL,
  alt_seo VARCHAR(140) NOT NULL,
  ordem SMALLINT NOT NULL,
  PRIMARY KEY (id_midia),
  FOREIGN KEY (id_produto) REFERENCES produto(id_produto)
);

-- [T31] Domínio 4 — 4FN: Elimina MVD produto ↠ tag_logistica | especificacao.
CREATE TABLE produto_tag_logistica (
  id_produto UUID,
  codigo_tag VARCHAR(30),
  regiao_aplicavel VARCHAR(60) NULL,
  PRIMARY KEY (id_produto, codigo_tag),
  FOREIGN KEY (id_produto) REFERENCES produto(id_produto)
);

-- [T32] Domínio 4 — 4FN: Pares chave-valor normalizados por idioma sem colunas genéricas.
CREATE TABLE produto_especificacao (
  id_produto UUID,
  codigo_idioma VARCHAR(10),
  chave VARCHAR(50),
  valor VARCHAR(200) NOT NULL,
  PRIMARY KEY (id_produto, codigo_idioma, chave),
  FOREIGN KEY (id_produto) REFERENCES produto(id_produto),
  FOREIGN KEY (codigo_idioma) REFERENCES idioma(codigo_bcp47)
);

-- [T33] Domínio 4 — 4FN: Suporta precificação multi-moeda independente das especificações e mídias.
CREATE TABLE produto_preco_moeda (
  id_produto UUID,
  codigo_moeda CHAR(3),
  preco_original DECIMAL(12,2) NULL,
  preco_atual DECIMAL(12,2) NOT NULL,
  percentual_off SMALLINT NULL,
  PRIMARY KEY (id_produto, codigo_moeda),
  FOREIGN KEY (id_produto) REFERENCES produto(id_produto),
  FOREIGN KEY (codigo_moeda) REFERENCES moeda(codigo_iso4217)
);

-- [T34] Domínio 5 — 3FN: Catálogo de redes blockchain usadas em rastreio e pagamento.
CREATE TABLE rede_blockchain (
  id_rede SMALLINT,
  nome VARCHAR(40) NOT NULL,
  api_origem VARCHAR(60) NOT NULL,
  PRIMARY KEY (id_rede)
);

-- [T35] Domínio 5 — 3FN: Domínio de certificações ecológicas.
CREATE TABLE certificacao_eco (
  id_certificacao SMALLINT,
  sigla VARCHAR(20) NOT NULL,
  nome_completo VARCHAR(80) NOT NULL,
  PRIMARY KEY (id_certificacao)
);

-- [T36] Domínio 5 — 4FN: Elimina MVD produto ↠ certificacao_eco.
CREATE TABLE produto_certificacao (
  id_produto UUID,
  id_certificacao SMALLINT,
  codigo_registro VARCHAR(60) NOT NULL,
  PRIMARY KEY (id_produto, id_certificacao),
  FOREIGN KEY (id_produto) REFERENCES produto(id_produto),
  FOREIGN KEY (id_certificacao) REFERENCES certificacao_eco(id_certificacao)
);

-- [T37] Domínio 5 — 3FN/4FN: Dados imutáveis de rastreamento de carbono por lote/produto.
CREATE TABLE rastreio_provenance (
  id_rastreio UUID,
  id_produto UUID NOT NULL,
  id_rede SMALLINT NOT NULL,
  emissao_co2_kg DECIMAL(8,3) NOT NULL,
  distancia_km DECIMAL(8,2) NOT NULL,
  qr_hash_tx VARCHAR(128) NOT NULL,
  PRIMARY KEY (id_rastreio),
  FOREIGN KEY (id_produto) REFERENCES produto(id_produto),
  FOREIGN KEY (id_rede) REFERENCES rede_blockchain(id_rede)
);

-- [T38] Domínio 6 — 3FN: Entidade pura de cupons promocionais.
CREATE TABLE voucher (
  codigo_voucher VARCHAR(24),
  percentual_desconto DECIMAL(5,2) NOT NULL,
  ativo BOOLEAN NOT NULL,
  valido_ate TIMESTAMP NULL,
  PRIMARY KEY (codigo_voucher)
);

-- [T39] Domínio 6 — 4FN: Elimina MVD voucher ↠ meio_pagamento | categoria.
CREATE TABLE voucher_regra_pagamento (
  codigo_voucher VARCHAR(24),
  codigo_meio VARCHAR(24),
  PRIMARY KEY (codigo_voucher, codigo_meio),
  FOREIGN KEY (codigo_voucher) REFERENCES voucher(codigo_voucher),
  FOREIGN KEY (codigo_meio) REFERENCES meio_pagamento(codigo_meio)
);

-- [T40] Domínio 6 — 4FN: Fato multivalorado independente de voucher_regra_pagamento.
CREATE TABLE voucher_categoria (
  codigo_voucher VARCHAR(24),
  id_categoria INTEGER,
  PRIMARY KEY (codigo_voucher, id_categoria),
  FOREIGN KEY (codigo_voucher) REFERENCES voucher(codigo_voucher),
  FOREIGN KEY (id_categoria) REFERENCES categoria(id_categoria)
);

-- [T41] Domínio 6 — 3FN: Domínio de seguros evitando duplicação de taxa e texto nos pedidos.
CREATE TABLE tipo_seguro (
  id_seguro SMALLINT,
  codigo VARCHAR(20) NOT NULL,
  titulo VARCHAR(40) NOT NULL,
  descricao VARCHAR(220) NOT NULL,
  percentual_taxa DECIMAL(5,2) NOT NULL,
  PRIMARY KEY (id_seguro)
);

-- [T42] Domínio 6 — 3FN/4FN: Cabeçalho do carrinho sem itens embutidos.
CREATE TABLE carrinho (
  id_carrinho UUID,
  id_usuario UUID NOT NULL,
  id_seguro SMALLINT NULL,
  codigo_moeda CHAR(3) NOT NULL,
  atualizado_em TIMESTAMP NOT NULL,
  PRIMARY KEY (id_carrinho),
  FOREIGN KEY (id_usuario) REFERENCES usuario(id_usuario),
  FOREIGN KEY (id_seguro) REFERENCES tipo_seguro(id_seguro),
  FOREIGN KEY (codigo_moeda) REFERENCES moeda(codigo_iso4217)
);

-- [T43] Domínio 6 — 2FN/3FN/4FN: Cada atributo depende da chave composta completa (id_carrinho, id_produto).
CREATE TABLE carrinho_item (
  id_carrinho UUID,
  id_produto UUID,
  quantidade INTEGER NOT NULL,
  preco_unitario_snap DECIMAL(12,2) NOT NULL,
  PRIMARY KEY (id_carrinho, id_produto),
  FOREIGN KEY (id_carrinho) REFERENCES carrinho(id_carrinho),
  FOREIGN KEY (id_produto) REFERENCES produto(id_produto)
);

-- [T44] Domínio 6 — 4FN: Desacopla aplicação de cupons dos itens do carrinho.
CREATE TABLE carrinho_voucher_aplicado (
  id_carrinho UUID,
  codigo_voucher VARCHAR(24),
  aplicado_em TIMESTAMP NOT NULL,
  PRIMARY KEY (id_carrinho, codigo_voucher),
  FOREIGN KEY (id_carrinho) REFERENCES carrinho(id_carrinho),
  FOREIGN KEY (codigo_voucher) REFERENCES voucher(codigo_voucher)
);

-- [T45] Domínio 7 — 3FN: Domínio de janelas de agendamento (Etapa 3).
CREATE TABLE janela_entrega (
  id_janela SMALLINT,
  descricao VARCHAR(40) NOT NULL,
  hora_inicio TIME NOT NULL,
  hora_fim TIME NOT NULL,
  PRIMARY KEY (id_janela)
);

-- [T46] Domínio 7 — 3FN: Regras logísticas reutilizáveis.
CREATE TABLE modalidade_frete (
  id_modalidade SMALLINT,
  codigo VARCHAR(30) NOT NULL,
  nome VARCHAR(50) NOT NULL,
  prazo_dias_uteis SMALLINT NOT NULL,
  PRIMARY KEY (id_modalidade)
);

-- [T47] Domínio 7 — 3FN/4FN: Histórico de cotações por CEP sem redundância no pedido.
CREATE TABLE cotacao_frete (
  id_cotacao UUID,
  cep_destino CHAR(8) NOT NULL,
  id_modalidade SMALLINT NOT NULL,
  valor_frete DECIMAL(10,2) NOT NULL,
  impostos_estimados DECIMAL(10,2) NOT NULL,
  data_prevista DATE NOT NULL,
  PRIMARY KEY (id_cotacao),
  FOREIGN KEY (cep_destino) REFERENCES cep_faixa(cep_codigo),
  FOREIGN KEY (id_modalidade) REFERENCES modalidade_frete(id_modalidade)
);

-- [T48] Domínio 7 — 3FN/4FN: Snapshot financeiro completo sem listas de itens ou dados de cartão.
CREATE TABLE pedido (
  id_pedido UUID,
  id_usuario UUID NOT NULL,
  id_endereco_entrega UUID NOT NULL,
  id_janela_entrega SMALLINT NOT NULL,
  data_entrega_prevista DATE NOT NULL,
  id_seguro SMALLINT NOT NULL,
  codigo_voucher VARCHAR(24) NULL,
  codigo_moeda CHAR(3) NOT NULL,
  valor_original DECIMAL(12,2) NOT NULL,
  valor_desconto DECIMAL(12,2) NOT NULL,
  valor_seguro DECIMAL(12,2) NOT NULL,
  valor_total_final DECIMAL(12,2) NOT NULL,
  nota_embalagem VARCHAR(160) NOT NULL,
  status_pedido VARCHAR(25) NOT NULL,
  criado_em TIMESTAMP NOT NULL,
  PRIMARY KEY (id_pedido),
  FOREIGN KEY (id_usuario) REFERENCES usuario(id_usuario),
  FOREIGN KEY (id_endereco_entrega) REFERENCES endereco(id_endereco),
  FOREIGN KEY (id_janela_entrega) REFERENCES janela_entrega(id_janela),
  FOREIGN KEY (id_seguro) REFERENCES tipo_seguro(id_seguro),
  FOREIGN KEY (codigo_voucher) REFERENCES voucher(codigo_voucher),
  FOREIGN KEY (codigo_moeda) REFERENCES moeda(codigo_iso4217)
);

-- [T49] Domínio 7 — 2FN/3FN/4FN: Itens do pedido isolados por chave composta.
CREATE TABLE pedido_item (
  id_pedido UUID,
  id_produto UUID,
  quantidade INTEGER NOT NULL,
  preco_unitario DECIMAL(12,2) NOT NULL,
  PRIMARY KEY (id_pedido, id_produto),
  FOREIGN KEY (id_pedido) REFERENCES pedido(id_pedido),
  FOREIGN KEY (id_produto) REFERENCES produto(id_produto)
);

-- [T50] Domínio 8 — 3FN: Domínio único dos meios exibidos na Etapa 4.
CREATE TABLE meio_pagamento (
  codigo_meio VARCHAR(24),
  nome_exibicao VARCHAR(50) NOT NULL,
  taxa_fixa_usd DECIMAL(8,2) NOT NULL,
  PRIMARY KEY (codigo_meio)
);

-- [T51] Domínio 8 — 3FN: Evita repetir regras de bandeira em cada cartão salvo.
CREATE TABLE bandeira_cartao (
  codigo_bandeira VARCHAR(20),
  nome VARCHAR(30) NOT NULL,
  max_parcelas_sem_juros SMALLINT NOT NULL,
  PRIMARY KEY (codigo_bandeira)
);

-- [T52] Domínio 8 — 3FN/PCI-DSS: Armazena apenas token + 4 dígitos finais.
CREATE TABLE cartao_salvo (
  id_cartao UUID,
  id_usuario UUID NOT NULL,
  codigo_bandeira VARCHAR(20) NOT NULL,
  tipo_cartao VARCHAR(10) NOT NULL,
  nome_no_cartao VARCHAR(80) NOT NULL,
  ultimos_4_digitos CHAR(4) NOT NULL,
  validade_mm_aa CHAR(5) NOT NULL,
  token_gateway VARCHAR(128) NOT NULL,
  PRIMARY KEY (id_cartao),
  FOREIGN KEY (id_usuario) REFERENCES usuario(id_usuario),
  FOREIGN KEY (codigo_bandeira) REFERENCES bandeira_cartao(codigo_bandeira)
);

-- [T53] Domínio 8 — 3FN: Parametrização das regras de parcelamento sem código duplicado.
CREATE TABLE tabela_parcelamento (
  numero_parcelas SMALLINT,
  com_juros BOOLEAN NOT NULL,
  juros_total_fixo_brl DECIMAL(10,2) NOT NULL,
  PRIMARY KEY (numero_parcelas)
);

-- [T54] Domínio 8 — 3FN/4FN: Supertipo limpo permitindo múltiplas tentativas (ex.: erro BTC → retry).
CREATE TABLE transacao_pagamento (
  id_transacao UUID,
  id_pedido UUID NOT NULL,
  codigo_meio VARCHAR(24) NOT NULL,
  valor_cobrado DECIMAL(12,2) NOT NULL,
  status_transacao VARCHAR(20) NOT NULL,
  criada_em TIMESTAMP NOT NULL,
  PRIMARY KEY (id_transacao),
  FOREIGN KEY (id_pedido) REFERENCES pedido(id_pedido),
  FOREIGN KEY (codigo_meio) REFERENCES meio_pagamento(codigo_meio)
);

-- [T55] Domínio 8 — 4FN (Subtipo ISA): Isola atributos exclusivos de cartão sem NULLs em PIX/BTC.
CREATE TABLE pagamento_cartao (
  id_transacao UUID,
  id_cartao UUID NOT NULL,
  numero_parcelas SMALLINT NOT NULL,
  valor_parcela DECIMAL(10,2) NOT NULL,
  PRIMARY KEY (id_transacao),
  FOREIGN KEY (id_transacao) REFERENCES transacao_pagamento(id_transacao),
  FOREIGN KEY (id_cartao) REFERENCES cartao_salvo(id_cartao),
  FOREIGN KEY (numero_parcelas) REFERENCES tabela_parcelamento(numero_parcelas)
);

-- [T56] Domínio 8 — 4FN (Subtipo ISA): Campos exclusivos de PIX.
CREATE TABLE pagamento_pix (
  id_transacao UUID,
  codigo_copia_cola TEXT NOT NULL,
  expira_em TIMESTAMP NOT NULL,
  PRIMARY KEY (id_transacao),
  FOREIGN KEY (id_transacao) REFERENCES transacao_pagamento(id_transacao)
);

-- [T57] Domínio 8 — 4FN (Subtipo ISA): Campos exclusivos de Bitcoin.
CREATE TABLE pagamento_bitcoin (
  id_transacao UUID,
  id_rede SMALLINT NOT NULL,
  endereco_carteira VARCHAR(90) NOT NULL,
  valor_btc DECIMAL(16,8) NOT NULL,
  cotacao_conversao DECIMAL(14,2) NOT NULL,
  PRIMARY KEY (id_transacao),
  FOREIGN KEY (id_transacao) REFERENCES transacao_pagamento(id_transacao),
  FOREIGN KEY (id_rede) REFERENCES rede_blockchain(id_rede)
);

-- [T58] Domínio 8 — 4FN (Subtipo ISA): Campos exclusivos de Boleto.
CREATE TABLE pagamento_boleto (
  id_transacao UUID,
  linha_digitavel VARCHAR(60) NOT NULL,
  vencimento DATE NOT NULL,
  PRIMARY KEY (id_transacao),
  FOREIGN KEY (id_transacao) REFERENCES transacao_pagamento(id_transacao)
);

-- [T59] Domínio 8 — 4FN (Subtipo ISA): Campos exclusivos de Transferência Bancária.
CREATE TABLE pagamento_transferencia (
  id_transacao UUID,
  banco_codigo VARCHAR(10) NOT NULL,
  conta_destino VARCHAR(30) NOT NULL,
  PRIMARY KEY (id_transacao),
  FOREIGN KEY (id_transacao) REFERENCES transacao_pagamento(id_transacao)
);

-- [T60] Domínio 8 — 4FN: Múltiplas causas de erro registradas independentemente da transação.
CREATE TABLE erro_pagamento_log (
  id_erro UUID,
  id_transacao UUID NOT NULL,
  codigo_motivo VARCHAR(40) NOT NULL,
  mensagem_usuario VARCHAR(200) NOT NULL,
  registrado_em TIMESTAMP NOT NULL,
  PRIMARY KEY (id_erro),
  FOREIGN KEY (id_transacao) REFERENCES transacao_pagamento(id_transacao)
);

-- [T61] Domínio 9 — 3FN: Domínio padronizado dos chips de destaque no Modal de Avaliação Desktop.
CREATE TABLE tag_avaliacao (
  id_tag SMALLINT,
  slug VARCHAR(30) NOT NULL,
  rotulo VARCHAR(50) NOT NULL,
  PRIMARY KEY (id_tag)
);

-- [T62] Domínio 9 — 3FN/4FN: Fato unitário da avaliação sem listas de tags ou fotos.
CREATE TABLE avaliacao_produto (
  id_avaliacao UUID,
  id_produto UUID NOT NULL,
  id_usuario UUID NOT NULL,
  id_pedido UUID NOT NULL,
  nota_estrelas SMALLINT NOT NULL,
  comentario VARCHAR(500) NOT NULL,
  criada_em TIMESTAMP NOT NULL,
  PRIMARY KEY (id_avaliacao),
  FOREIGN KEY (id_produto) REFERENCES produto(id_produto),
  FOREIGN KEY (id_usuario) REFERENCES usuario(id_usuario),
  FOREIGN KEY (id_pedido) REFERENCES pedido(id_pedido)
);

-- [T63] Domínio 9 — 4FN: Elimina MVD avaliacao_produto ↠ tag | foto (razão clássica da 4ª Forma Normal).
CREATE TABLE avaliacao_tag_selecionada (
  id_avaliacao UUID,
  id_tag SMALLINT,
  PRIMARY KEY (id_avaliacao, id_tag),
  FOREIGN KEY (id_avaliacao) REFERENCES avaliacao_produto(id_avaliacao),
  FOREIGN KEY (id_tag) REFERENCES tag_avaliacao(id_tag)
);

-- [T64] Domínio 9 — 4FN: Fato multivalorado independente de avaliacao_tag_selecionada.
CREATE TABLE avaliacao_foto (
  id_foto UUID,
  id_avaliacao UUID NOT NULL,
  url_imagem VARCHAR(255) NOT NULL,
  ordem SMALLINT NOT NULL,
  PRIMARY KEY (id_foto),
  FOREIGN KEY (id_avaliacao) REFERENCES avaliacao_produto(id_avaliacao)
);

-- [T65] Domínio 9 — 4FN: Impede voto duplicado por usuário.
CREATE TABLE avaliacao_voto_util (
  id_avaliacao UUID,
  id_usuario UUID,
  votado_em TIMESTAMP NOT NULL,
  PRIMARY KEY (id_avaliacao, id_usuario),
  FOREIGN KEY (id_avaliacao) REFERENCES avaliacao_produto(id_avaliacao),
  FOREIGN KEY (id_usuario) REFERENCES usuario(id_usuario)
);

-- [T66] Domínio 10 — 3FN: Base de conhecimento estruturada do assistente TrevoBot.
CREATE TABLE bot_intencao (
  id_intencao SMALLINT,
  codigo VARCHAR(40) NOT NULL,
  template_resposta TEXT NOT NULL,
  codigo_voucher_sugerido VARCHAR(24) NULL,
  PRIMARY KEY (id_intencao),
  FOREIGN KEY (codigo_voucher_sugerido) REFERENCES voucher(codigo_voucher)
);

-- [T67] Domínio 10 — 3FN/4FN: Separa cabeçalho da conversa das mensagens.
CREATE TABLE bot_sessao (
  id_bot_sessao UUID,
  id_usuario UUID NOT NULL,
  id_carrinho UUID NULL,
  iniciada_em TIMESTAMP NOT NULL,
  PRIMARY KEY (id_bot_sessao),
  FOREIGN KEY (id_usuario) REFERENCES usuario(id_usuario),
  FOREIGN KEY (id_carrinho) REFERENCES carrinho(id_carrinho)
);

-- [T68] Domínio 10 — 4FN: Histórico ordenado de mensagens.
CREATE TABLE bot_mensagem (
  id_mensagem UUID,
  id_bot_sessao UUID NOT NULL,
  remetente VARCHAR(10) NOT NULL,
  conteudo TEXT NOT NULL,
  id_intencao SMALLINT NULL,
  enviada_em TIMESTAMP NOT NULL,
  PRIMARY KEY (id_mensagem),
  FOREIGN KEY (id_bot_sessao) REFERENCES bot_sessao(id_bot_sessao),
  FOREIGN KEY (id_intencao) REFERENCES bot_intencao(id_intencao)
);

-- [T69] Domínio 10 — 3FN: Catálogo de tipos de notificação.
CREATE TABLE notificacao_tipo (
  codigo_tipo VARCHAR(30),
  titulo_padrao VARCHAR(80) NOT NULL,
  PRIMARY KEY (codigo_tipo)
);

-- [T70] Domínio 10 — 3FN/4FN: Caixa de entrada de alertas do usuário.
CREATE TABLE notificacao_usuario (
  id_notificacao UUID,
  id_usuario UUID NOT NULL,
  codigo_tipo VARCHAR(30) NOT NULL,
  mensagem VARCHAR(200) NOT NULL,
  lida BOOLEAN NOT NULL,
  criada_em TIMESTAMP NOT NULL,
  PRIMARY KEY (id_notificacao),
  FOREIGN KEY (id_usuario) REFERENCES usuario(id_usuario),
  FOREIGN KEY (codigo_tipo) REFERENCES notificacao_tipo(codigo_tipo)
);

-- [T71] Domínio 10 — 3FN/4FN: Trilha de auditoria imutável para segurança e conformidade.
CREATE TABLE auditoria_acesso (
  id_evento UUID,
  id_usuario UUID NULL,
  id_permissao SMALLINT NOT NULL,
  canal VARCHAR(20) NOT NULL,
  permitido BOOLEAN NOT NULL,
  registrado_em TIMESTAMP NOT NULL,
  PRIMARY KEY (id_evento),
  FOREIGN KEY (id_usuario) REFERENCES usuario(id_usuario),
  FOREIGN KEY (id_permissao) REFERENCES permissao(id_permissao)
);
