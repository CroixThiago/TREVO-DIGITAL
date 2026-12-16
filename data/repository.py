"""
Trevo Digital — LocalJsonRepository (Motor de Dados Local Alinhado à 4FN)
Persistência em arquivo JSON único (data/store.json) com seed automático,
escrita atômica (tmp -> os.replace), validação de integridade referencial
das 71 tabelas 4FN e projeções de leitura para Mobile Kivy e Web FastAPI.
"""

from __future__ import annotations

import hashlib
import json
import os
import threading
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from core.models import (
    CartaoSalvoView,
    CategoriaView,
    DomainValidationError,
    EnderecoView,
    ProductCardView,
)
from data.seed_builder import build_seed_data

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_STORE_PATH = ROOT / "data" / "store.json"
DEFAULT_SEED_PATH = ROOT / "data" / "seed.json"
DEFAULT_DICT_PATH = ROOT / "data" / "schema" / "data_dictionary_4fn.json"


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _hash_password(raw: str) -> str:
    salt = "trevo_digital_salt_v1"
    return "sha256$" + hashlib.sha256(f"{salt}:{raw}".encode("utf-8")).hexdigest()


class LocalJsonRepository:
    """Repositório local 100% Python sem servidor de banco de dados."""

    def __init__(
        self,
        store_path: Path | str = DEFAULT_STORE_PATH,
        seed_path: Path | str = DEFAULT_SEED_PATH,
        dict_path: Path | str = DEFAULT_DICT_PATH,
    ) -> None:
        self.store_path = Path(store_path)
        self.seed_path = Path(seed_path)
        self.dict_path = Path(dict_path)
        self._lock = threading.RLock()
        self.ensure_seed()

    def ensure_seed(self) -> None:
        with self._lock:
            if self.store_path.exists():
                return
            self.store_path.parent.mkdir(parents=True, exist_ok=True)
            if self.seed_path.exists():
                data = json.loads(self.seed_path.read_text(encoding="utf-8"))
            else:
                data = build_seed_data()
            self._write_atomic(data)

    def _read_store(self) -> dict[str, list[dict[str, Any]]]:
        with self._lock:
            self.ensure_seed()
            return json.loads(self.store_path.read_text(encoding="utf-8"))

    def _write_atomic(self, payload: dict[str, Any]) -> None:
        with self._lock:
            self.store_path.parent.mkdir(parents=True, exist_ok=True)
            tmp_path = self.store_path.with_suffix(".tmp")
            tmp_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
            os.replace(tmp_path, self.store_path)

    # =========================================================================
    # VALIDAÇÃO DE INTEGRIDADE REFERENCIAL 4FN (71 TABELAS)
    # =========================================================================
    def validate_integrity(self) -> list[str]:
        """Valida presença das 71 tabelas, unicidade de PK e todas as FKs."""
        errors: list[str] = []
        if not self.dict_path.exists():
            return [f"Dicionário 4FN ausente em {self.dict_path}"]

        schema_def = json.loads(self.dict_path.read_text(encoding="utf-8"))
        store = self._read_store()

        pk_index: dict[str, set[tuple[Any, ...]]] = {}
        pk_cols_map: dict[str, list[str]] = {}

        for tbl in schema_def["tables"]:
            tname = tbl["name"]
            pk_cols = [c.strip() for c in tbl["pk"].split(",")]
            pk_cols_map[tname] = pk_cols
            if tname not in store:
                errors.append(f"Tabela ausente no store.json: {tname}")
                pk_index[tname] = set()
                continue
            seen: set[tuple[Any, ...]] = set()
            for row_idx, row in enumerate(store[tname]):
                key = tuple(row.get(col) for col in pk_cols)
                if any(v is None for v in key):
                    errors.append(f"{tname}[{row_idx}] possui PK nula: {key}")
                if key in seen:
                    errors.append(f"{tname}[{row_idx}] possui PK duplicada: {key}")
                seen.add(key)
            pk_index[tname] = seen

        for tbl in schema_def["tables"]:
            tname = tbl["name"]
            rows = store.get(tname, [])
            for fk_col, ref_tbl, _ in tbl["fks"]:
                valid_keys = pk_index.get(ref_tbl, set())
                for row_idx, row in enumerate(rows):
                    val = row.get(fk_col)
                    if val is not None and (val,) not in valid_keys:
                        errors.append(f"FK quebrada em {tname}[{row_idx}].{fk_col}={val!r} -> {ref_tbl}")
        return errors

    # =========================================================================
    # IDENTIDADE, AUTENTICAÇÃO, SESSÃO & RBAC
    # =========================================================================
    def get_user_by_email(self, email: str) -> dict[str, Any] | None:
        store = self._read_store()
        target = email.strip().lower()
        return next((u for u in store["usuario"] if u["email_principal"].lower() == target), None)

    def get_user_by_id(self, id_usuario: str) -> dict[str, Any] | None:
        store = self._read_store()
        return next((u for u in store["usuario"] if u["id_usuario"] == id_usuario), None)

    def authenticate_local(self, email: str, raw_password: str, canal: str = "MOBILE_KIVY") -> dict[str, Any] | None:
        store = self._read_store()
        user = next((u for u in store["usuario"] if u["email_principal"].lower() == email.strip().lower()), None)
        if not user:
            return None
        cred = next((c for c in store["credencial_local"] if c["id_usuario"] == user["id_usuario"]), None)
        if not cred:
            return None
        if cred["senha_hash"] != _hash_password(raw_password):
            cred["tentativas_falhas"] += 1
            self._write_atomic(store)
            return None
        cred["tentativas_falhas"] = 0
        session = self._create_session_in_store(store, user["id_usuario"], canal)
        self._write_atomic(store)
        return {"usuario": user, "sessao": session}

    def authenticate_biometric(self, email: str, canal: str = "MOBILE_KIVY") -> dict[str, Any] | None:
        store = self._read_store()
        user = next((u for u in store["usuario"] if u["email_principal"].lower() == email.strip().lower()), None)
        if not user:
            return None
        cred = next((c for c in store["credencial_local"] if c["id_usuario"] == user["id_usuario"]), None)
        if not cred or not cred.get("biometria_habilitada"):
            return None
        session = self._create_session_in_store(store, user["id_usuario"], canal)
        self._write_atomic(store)
        return {"usuario": user, "sessao": session}

    def _create_session_in_store(self, store: dict[str, Any], id_usuario: str, canal: str) -> dict[str, Any]:
        raw_token = uuid.uuid4().hex
        expira = (datetime.now(timezone.utc) + timedelta(days=7)).strftime("%Y-%m-%dT%H:%M:%SZ")
        sess = {
            "id_sessao": f"ses-{uuid.uuid4().hex[:12]}",
            "id_usuario": id_usuario,
            "canal": canal,
            "token_hash": hashlib.sha256(raw_token.encode("utf-8")).hexdigest(),
            "expira_em": expira,
            "revogada": False,
        }
        store["sessao_dispositivo"].append(sess)
        return {**sess, "raw_token": raw_token}

    def get_user_permissions(self, id_usuario: str | None) -> set[tuple[str, str]]:
        store = self._read_store()
        if id_usuario is None:
            perfil_ids = {p["id_perfil"] for p in store["perfil_acesso"] if p["codigo"] == "VISITANTE"}
        else:
            perfil_ids = {up["id_perfil"] for up in store["usuario_perfil"] if up["id_usuario"] == id_usuario}
        perm_ids = {pp["id_permissao"] for pp in store["perfil_permissao"] if pp["id_perfil"] in perfil_ids}
        return {(p["recurso"], p["acao"]) for p in store["permissao"] if p["id_permissao"] in perm_ids}

    def record_access_audit(
        self,
        id_usuario: str | None,
        recurso: str,
        acao: str,
        canal: str,
        permitido: bool,
    ) -> dict[str, Any]:
        store = self._read_store()
        perm = next((p for p in store["permissao"] if p["recurso"] == recurso and p["acao"] == acao), None)
        if not perm:
            raise DomainValidationError(f"Permissão desconhecida: ({recurso}, {acao})")
        event = {
            "id_evento": f"evt-{uuid.uuid4().hex[:12]}",
            "id_usuario": id_usuario,
            "id_permissao": perm["id_permissao"],
            "canal": canal,
            "permitido": permitido,
            "registrado_em": _utc_now_iso(),
        }
        store["auditoria_acesso"].append(event)
        self._write_atomic(store)
        return event

    # =========================================================================
    # CATEGORIAS, CATÁLOGO & PROJEÇÕES DE LEITURA (SEO + KIVY)
    # =========================================================================
    def list_categories(self, lang: str = "pt-BR") -> list[CategoriaView]:
        store = self._read_store()
        temas = {t["id_tema"]: t for t in store["categoria_tema"]}
        trads = {(tr["id_categoria"], tr["codigo_idioma"]): tr for tr in store["categoria_traducao"]}
        result: list[CategoriaView] = []
        for cat in sorted(store["categoria"], key=lambda c: c["ordem_exibicao"]):
            tema = temas[cat["id_tema"]]
            tr = trads.get((cat["id_categoria"], lang)) or trads[(cat["id_categoria"], "pt-BR")]
            result.append(
                CategoriaView(
                    id_categoria=cat["id_categoria"],
                    slug_seo=cat["slug_seo"],
                    nome=tr["nome"],
                    slug_tema=tema["slug_tema"],
                    cor_header_hex=tema["cor_header_hex"],
                    cor_texto_hex=tema["cor_texto_hex"],
                    ordem_exibicao=cat["ordem_exibicao"],
                )
            )
        return result

    def _build_product_view(
        self,
        store: dict[str, Any],
        prod: dict[str, Any],
        lang: str = "pt-BR",
        currency: str = "BRL",
    ) -> ProductCardView:
        pid = prod["id_produto"]
        vend = next(v for v in store["vendedor"] if v["id_vendedor"] == prod["id_vendedor"])
        nivel = next(n for n in store["nivel_reputacao"] if n["id_nivel"] == vend["id_nivel"])
        trad = next(
            (t for t in store["produto_traducao"] if t["id_produto"] == pid and t["codigo_idioma"] == lang),
            None,
        ) or next(t for t in store["produto_traducao"] if t["id_produto"] == pid)

        price_row = next(
            (pr for pr in store["produto_preco_moeda"] if pr["id_produto"] == pid and pr["codigo_moeda"] == currency),
            None,
        ) or next(pr for pr in store["produto_preco_moeda"] if pr["id_produto"] == pid)
        moeda = next(m for m in store["moeda"] if m["codigo_iso4217"] == price_row["codigo_moeda"])

        midia = next((m for m in sorted(store["produto_midia"], key=lambda x: x["ordem"]) if m["id_produto"] == pid), None)
        tags = [t["regiao_aplicavel"] or t["codigo_tag"] for t in store["produto_tag_logistica"] if t["id_produto"] == pid]
        specs = [
            {"chave": s["chave"], "valor": s["valor"]}
            for s in store["produto_especificacao"]
            if s["id_produto"] == pid and s["codigo_idioma"] == lang
        ]
        cat_rel = next(
            (pc for pc in store["produto_categoria"] if pc["id_produto"] == pid and pc["principal"]),
            None,
        ) or next(pc for pc in store["produto_categoria"] if pc["id_produto"] == pid)
        cat_row = next(c for c in store["categoria"] if c["id_categoria"] == cat_rel["id_categoria"])
        tema = next(t for t in store["categoria_tema"] if t["id_tema"] == cat_row["id_tema"])

        rastreio = next((r for r in store["rastreio_provenance"] if r["id_produto"] == pid), None)
        certs_map = {c["id_certificacao"]: c["sigla"] for c in store["certificacao_eco"]}
        certs = [certs_map[pc["id_certificacao"]] for pc in store["produto_certificacao"] if pc["id_produto"] == pid]

        preco_atual = float(price_row["preco_atual"])
        parcelas = 5 if preco_atual >= 90 else 2
        if preco_atual >= 200:
            parcelas = 10

        return ProductCardView(
            id_produto=pid,
            sku=prod["sku"],
            slug_seo=prod["slug_seo"],
            titulo_h1=trad["titulo_h1"],
            resumo_card=trad["resumo_card"],
            descricao_completa=trad["descricao_completa"],
            vendedor_nome=vend["nome_fantasia"],
            vendedor_nivel=nivel["titulo_selo"],
            nota_media=float(prod["nota_media"]),
            total_votos=int(prod["total_votos"]),
            preco_original=float(price_row["preco_original"]) if price_row["preco_original"] is not None else None,
            preco_atual=preco_atual,
            percentual_off=int(price_row["percentual_off"]) if price_row["percentual_off"] is not None else None,
            simbolo_moeda=moeda["simbolo"],
            codigo_moeda=moeda["codigo_iso4217"],
            parcelas_sem_juros=parcelas,
            valor_parcela_sem_juros=round(preco_atual / parcelas, 2),
            imagem_url=midia["url_recurso"] if midia else "",
            alt_seo=midia["alt_seo"] if midia else trad["titulo_h1"],
            tags_logistica=tags,
            secao_destaque=prod["secao_destaque"],
            categoria_principal_slug=cat_row["slug_seo"],
            tema_slug=tema["slug_tema"],
            especificacoes=specs,
            rastreio_blockchain=rastreio,
            certificacoes=certs,
        )

    def list_products(
        self,
        category_slug: str | None = None,
        query: str | None = None,
        section: str | None = None,
        page: int = 1,
        per_page: int = 8,
        lang: str = "pt-BR",
        currency: str = "BRL",
    ) -> dict[str, Any]:
        store = self._read_store()
        views = [
            self._build_product_view(store, p, lang=lang, currency=currency)
            for p in store["produto"]
            if p["ativo"]
        ]

        if category_slug and category_slug != "recomendados":
            cat = next((c for c in store["categoria"] if c["slug_seo"] == category_slug), None)
            if cat:
                valid_pids = {pc["id_produto"] for pc in store["produto_categoria"] if pc["id_categoria"] == cat["id_categoria"]}
                views = [v for v in views if v.id_produto in valid_pids]

        if section:
            views = [v for v in views if v.secao_destaque == section]

        if query:
            q = query.strip().lower()
            views = [
                v for v in views
                if q in v.titulo_h1.lower() or q in v.resumo_card.lower() or q in v.vendedor_nome.lower()
            ]

        total = len(views)
        page = max(1, page)
        total_pages = max(1, (total + per_page - 1) // per_page)
        page = min(page, total_pages)
        start = (page - 1) * per_page
        end = start + per_page

        return {
            "items": views[start:end],
            "page": page,
            "per_page": per_page,
            "total": total,
            "total_pages": total_pages,
            "has_prev": page > 1,
            "has_next": page < total_pages,
        }

    def get_product(self, identifier: str, lang: str = "pt-BR", currency: str = "BRL") -> ProductCardView | None:
        store = self._read_store()
        prod = next(
            (p for p in store["produto"] if p["id_produto"] == identifier or p["slug_seo"] == identifier),
            None,
        )
        if not prod:
            return None
        return self._build_product_view(store, prod, lang=lang, currency=currency)

    # =========================================================================
    # ENDEREÇOS, CARTÕES SALVOS (PCI-MASKED) & CARRINHO
    # =========================================================================
    def get_user_addresses(self, id_usuario: str) -> list[EnderecoView]:
        store = self._read_store()
        links = [ue for ue in store["usuario_endereco"] if ue["id_usuario"] == id_usuario]
        ceps = {c["cep_codigo"]: c for c in store["cep_faixa"]}
        bairros = {b["id_bairro"]: b for b in store["bairro"]}
        cidades = {c["id_cidade"]: c for c in store["cidade"]}
        ufs = {u["id_uf"]: u for u in store["uf_estado"]}
        ends = {e["id_endereco"]: e for e in store["endereco"]}

        out: list[EnderecoView] = []
        for lk in sorted(links, key=lambda x: not x["principal"]):
            e = ends[lk["id_endereco"]]
            cep = ceps[e["cep_codigo"]]
            br = bairros[cep["id_bairro"]]
            cid = cidades[br["id_cidade"]]
            uf = ufs[cid["id_uf"]]
            out.append(
                EnderecoView(
                    id_endereco=e["id_endereco"],
                    nome_destinatario=lk["nome_destinatario"],
                    apelido=lk["apelido"],
                    logradouro=cep["logradouro_padrao"],
                    numero=e["numero"],
                    complemento=e["complemento"],
                    bairro=br["nome"],
                    cidade=cid["nome"],
                    uf=uf["sigla"],
                    cep_codigo=e["cep_codigo"],
                    principal=lk["principal"],
                )
            )
        return out

    def get_user_cards(self, id_usuario: str) -> list[CartaoSalvoView]:
        store = self._read_store()
        bandeiras = {b["codigo_bandeira"]: b["nome"] for b in store["bandeira_cartao"]}
        out: list[CartaoSalvoView] = []
        for c in store["cartao_salvo"]:
            if c["id_usuario"] != id_usuario:
                continue
            out.append(
                CartaoSalvoView(
                    id_cartao=c["id_cartao"],
                    codigo_bandeira=c["codigo_bandeira"],
                    bandeira_nome=bandeiras[c["codigo_bandeira"]],
                    tipo_cartao=c["tipo_cartao"],
                    nome_no_cartao=c["nome_no_cartao"],
                    numero_mascarado=f"•••• {c['ultimos_4_digitos']}",
                    ultimos_4_digitos=c["ultimos_4_digitos"],
                    validade_mm_aa=c["validade_mm_aa"],
                )
            )
        return out

    def list_insurances(self) -> list[dict[str, Any]]:
        return self._read_store()["tipo_seguro"]

    def list_payment_methods(self) -> list[dict[str, Any]]:
        return self._read_store()["meio_pagamento"]

    def list_installment_table(self) -> list[dict[str, Any]]:
        return sorted(self._read_store()["tabela_parcelamento"], key=lambda r: r["numero_parcelas"])

    def get_cart_state(self, id_usuario: str) -> dict[str, Any]:
        store = self._read_store()
        cart = next((c for c in store["carrinho"] if c["id_usuario"] == id_usuario), None)
        if not cart:
            cart = {
                "id_carrinho": f"cart-{uuid.uuid4().hex[:10]}",
                "id_usuario": id_usuario,
                "id_seguro": 1,
                "codigo_moeda": "BRL",
                "atualizado_em": _utc_now_iso(),
            }
            store["carrinho"].append(cart)
            self._write_atomic(store)

        items = [it for it in store["carrinho_item"] if it["id_carrinho"] == cart["id_carrinho"]]
        v_applied = next(
            (cv["codigo_voucher"] for cv in store["carrinho_voucher_aplicado"] if cv["id_carrinho"] == cart["id_carrinho"]),
            None,
        )
        seguro = next((s for s in store["tipo_seguro"] if s["id_seguro"] == cart["id_seguro"]), store["tipo_seguro"][0])
        return {"carrinho": cart, "itens": items, "codigo_voucher": v_applied, "seguro": seguro}

    def add_to_cart(self, id_usuario: str, id_produto: str, quantidade: int = 1) -> dict[str, Any]:
        if quantidade < 1:
            raise DomainValidationError("Quantidade deve ser >= 1.")
        store = self._read_store()
        prod = next((p for p in store["produto"] if p["id_produto"] == id_produto), None)
        if not prod:
            raise DomainValidationError(f"Produto inexistente: {id_produto}")
        price = next(pr for pr in store["produto_preco_moeda"] if pr["id_produto"] == id_produto and pr["codigo_moeda"] == "BRL")
        cart = next((c for c in store["carrinho"] if c["id_usuario"] == id_usuario), None)
        if not cart:
            cart = {
                "id_carrinho": f"cart-{uuid.uuid4().hex[:10]}",
                "id_usuario": id_usuario,
                "id_seguro": 1,
                "codigo_moeda": "BRL",
                "atualizado_em": _utc_now_iso(),
            }
            store["carrinho"].append(cart)
        existing = next(
            (it for it in store["carrinho_item"] if it["id_carrinho"] == cart["id_carrinho"] and it["id_produto"] == id_produto),
            None,
        )
        if existing:
            existing["quantidade"] += quantidade
        else:
            store["carrinho_item"].append({
                "id_carrinho": cart["id_carrinho"],
                "id_produto": id_produto,
                "quantidade": quantidade,
                "preco_unitario_snap": float(price["preco_atual"]),
            })
        cart["atualizado_em"] = _utc_now_iso()
        self._write_atomic(store)
        return self.get_cart_state(id_usuario)

    def set_cart_insurance(self, id_usuario: str, codigo_seguro: str) -> dict[str, Any]:
        store = self._read_store()
        seg = next((s for s in store["tipo_seguro"] if s["codigo"] == codigo_seguro), None)
        if not seg:
            raise DomainValidationError(f"Seguro inválido: {codigo_seguro}")
        cart = next((c for c in store["carrinho"] if c["id_usuario"] == id_usuario), None)
        if not cart:
            raise DomainValidationError("Carrinho não encontrado.")
        cart["id_seguro"] = seg["id_seguro"]
        cart["atualizado_em"] = _utc_now_iso()
        self._write_atomic(store)
        return self.get_cart_state(id_usuario)

    def apply_cart_voucher(self, id_usuario: str, codigo_voucher: str) -> dict[str, Any]:
        store = self._read_store()
        code = codigo_voucher.strip().upper()
        v = next((vc for vc in store["voucher"] if vc["codigo_voucher"] == code and vc["ativo"]), None)
        if not v:
            raise DomainValidationError(f"Voucher inválido ou expirado: {code}")
        cart = next((c for c in store["carrinho"] if c["id_usuario"] == id_usuario), None)
        if not cart:
            raise DomainValidationError("Carrinho não encontrado.")
        store["carrinho_voucher_aplicado"] = [
            cv for cv in store["carrinho_voucher_aplicado"] if cv["id_carrinho"] != cart["id_carrinho"]
        ]
        store["carrinho_voucher_aplicado"].append({
            "id_carrinho": cart["id_carrinho"],
            "codigo_voucher": code,
            "aplicado_em": _utc_now_iso(),
        })
        self._write_atomic(store)
        return v

    # =========================================================================
    # PEDIDOS, TRANSAÇÕES DE PAGAMENTO (PIX / BTC / CARTÃO) & ERRO/RETRY
    # =========================================================================
    def save_order_and_payment(
        self,
        id_usuario: str,
        id_endereco: str,
        id_janela: int,
        data_entrega_prevista: str,
        id_seguro: int,
        codigo_voucher: str | None,
        itens: list[dict[str, Any]],
        valores: dict[str, float],
        codigo_meio: str,
        payment_payload: dict[str, Any],
        simulate_btc_error: bool = False,
    ) -> dict[str, Any]:
        store = self._read_store()
        order_id = f"TD-{uuid.uuid4().hex[:6].upper()}"
        tx_id = f"tx-{uuid.uuid4().hex[:10]}"

        status_pedido = "ERRO_PAGTO" if (codigo_meio == "BITCOIN" and simulate_btc_error) else "PAGO"
        status_tx = "FALHOU" if status_pedido == "ERRO_PAGTO" else "APROVADA"

        order_row = {
            "id_pedido": order_id,
            "id_usuario": id_usuario,
            "id_endereco_entrega": id_endereco,
            "id_janela_entrega": id_janela,
            "data_entrega_prevista": data_entrega_prevista,
            "id_seguro": id_seguro,
            "codigo_voucher": codigo_voucher,
            "codigo_moeda": "BRL",
            "valor_original": valores["valor_original"],
            "valor_desconto": valores["valor_desconto"],
            "valor_seguro": valores["valor_seguro"],
            "valor_total_final": valores["valor_total_final"],
            "nota_embalagem": "Seu kit será entregue em embalagem retornável e biodegradável.",
            "status_pedido": status_pedido,
            "criado_em": _utc_now_iso(),
        }
        store["pedido"].append(order_row)
        for it in itens:
            store["pedido_item"].append({
                "id_pedido": order_id,
                "id_produto": it["id_produto"],
                "quantidade": it["quantidade"],
                "preco_unitario": it["preco_unitario_snap"],
            })

        tx_row = {
            "id_transacao": tx_id,
            "id_pedido": order_id,
            "codigo_meio": codigo_meio,
            "valor_cobrado": valores["valor_total_final"],
            "status_transacao": status_tx,
            "criada_em": _utc_now_iso(),
        }
        store["transacao_pagamento"].append(tx_row)

        if codigo_meio in ("CARTAO_CREDITO", "CARTAO_DEBITO"):
            store["pagamento_cartao"].append({
                "id_transacao": tx_id,
                "id_cartao": payment_payload["id_cartao"],
                "numero_parcelas": payment_payload["numero_parcelas"],
                "valor_parcela": payment_payload["valor_parcela"],
            })
        elif codigo_meio == "PIX":
            store["pagamento_pix"].append({
                "id_transacao": tx_id,
                "codigo_copia_cola": payment_payload["codigo_copia_cola"],
                "expira_em": (datetime.now(timezone.utc) + timedelta(minutes=30)).strftime("%Y-%m-%dT%H:%M:%SZ"),
            })
        elif codigo_meio == "BITCOIN":
            store["pagamento_bitcoin"].append({
                "id_transacao": tx_id,
                "id_rede": 2,
                "endereco_carteira": payment_payload["endereco_carteira"],
                "valor_btc": payment_payload["valor_btc"],
                "cotacao_conversao": payment_payload["cotacao_conversao"],
            })

        erros: list[str] = []
        if status_tx == "FALHOU":
            erros = [
                "Saldo insuficiente na sua carteira.",
                "Endereço de Bitcoin inválido ou incorreto.",
                "Problemas de conexão com a rede blockchain.",
            ]
            for motivo, msg in [
                ("SALDO_INSUFICIENTE", erros[0]),
                ("ENDERECO_INVALIDO", erros[1]),
                ("REDE_BLOCKCHAIN", erros[2]),
            ]:
                store["erro_pagamento_log"].append({
                    "id_erro": f"err-{uuid.uuid4().hex[:10]}",
                    "id_transacao": tx_id,
                    "codigo_motivo": motivo,
                    "mensagem_usuario": msg,
                    "registrado_em": _utc_now_iso(),
                })
        else:
            store["notificacao_usuario"].append({
                "id_notificacao": f"notif-{uuid.uuid4().hex[:10]}",
                "id_usuario": id_usuario,
                "codigo_tipo": "PEDIDO_APROVADO",
                "mensagem": f"Pedido {order_id} confirmado! Valor Total: R$ {valores['valor_total_final']:.2f}",
                "lida": False,
                "criada_em": _utc_now_iso(),
            })

        self._write_atomic(store)
        return {"pedido": order_row, "transacao": tx_row, "erros": erros}

    # =========================================================================
    # AVALIAÇÕES (DIFERENCIAL 2) — NORMALIZADO EM 4FN (TAGS + FOTOS INDEPENDENTES)
    # =========================================================================
    def list_review_tags(self) -> list[dict[str, Any]]:
        return self._read_store()["tag_avaliacao"]

    def list_product_reviews(self, id_produto: str) -> list[dict[str, Any]]:
        store = self._read_store()
        tags_map = {t["id_tag"]: t["rotulo"] for t in store["tag_avaliacao"]}
        users_map = {u["id_usuario"]: u["nome_completo"] for u in store["usuario"]}
        out = []
        for av in store["avaliacao_produto"]:
            if av["id_produto"] != id_produto:
                continue
            aid = av["id_avaliacao"]
            sel_tags = [tags_map[at["id_tag"]] for at in store["avaliacao_tag_selecionada"] if at["id_avaliacao"] == aid]
            fotos = [af["url_imagem"] for af in sorted(store["avaliacao_foto"], key=lambda x: x["ordem"]) if af["id_avaliacao"] == aid]
            out.append({
                **av,
                "autor_nome": users_map.get(av["id_usuario"], "Comprador Verificado"),
                "tags": sel_tags,
                "fotos": fotos,
            })
        return out

    def submit_review(
        self,
        id_usuario: str,
        id_produto: str,
        id_pedido: str,
        nota_estrelas: int,
        comentario: str,
        tag_ids: list[int] | None = None,
        photo_urls: list[str] | None = None,
    ) -> dict[str, Any]:
        if not (1 <= nota_estrelas <= 5):
            raise DomainValidationError("Nota deve estar entre 1 e 5 estrelas.")
        if not comentario.strip() or len(comentario) > 500:
            raise DomainValidationError("Comentário obrigatório com até 500 caracteres.")

        store = self._read_store()
        order = next(
            (p for p in store["pedido"] if p["id_pedido"] == id_pedido and p["id_usuario"] == id_usuario),
            None,
        )
        if not order or order["status_pedido"] not in ("PAGO", "ENTREGUE"):
            raise DomainValidationError("Avaliação permitida apenas para pedidos pagos ou entregues do usuário.")

        prod = next((p for p in store["produto"] if p["id_produto"] == id_produto), None)
        if not prod:
            raise DomainValidationError("Produto inválido.")

        aval_id = f"aval-{uuid.uuid4().hex[:10]}"
        row = {
            "id_avaliacao": aval_id,
            "id_produto": id_produto,
            "id_usuario": id_usuario,
            "id_pedido": id_pedido,
            "nota_estrelas": int(nota_estrelas),
            "comentario": comentario.strip(),
            "criada_em": _utc_now_iso(),
        }
        store["avaliacao_produto"].append(row)

        for tid in set(tag_ids or []):
            store["avaliacao_tag_selecionada"].append({"id_avaliacao": aval_id, "id_tag": tid})

        for idx, purl in enumerate(photo_urls or [], start=1):
            store["avaliacao_foto"].append({
                "id_foto": f"foto-{uuid.uuid4().hex[:10]}",
                "id_avaliacao": aval_id,
                "url_imagem": purl,
                "ordem": idx,
            })

        # Recalculate aggregate product rating
        prod_reviews = [a["nota_estrelas"] for a in store["avaliacao_produto"] if a["id_produto"] == id_produto]
        prod["total_votos"] = max(prod["total_votos"] + 1, len(prod_reviews))
        prod["nota_media"] = round(sum(prod_reviews) / len(prod_reviews), 2)

        self._write_atomic(store)
        return row

    # =========================================================================
    # TREVOBOT CHAT PERSISTENCE
    # =========================================================================
    def log_bot_interaction(
        self,
        id_usuario: str,
        id_carrinho: str | None,
        user_text: str,
        bot_reply: str,
        id_intencao: int | None,
    ) -> dict[str, Any]:
        store = self._read_store()
        sess = next((s for s in store["bot_sessao"] if s["id_usuario"] == id_usuario), None)
        if not sess:
            sess = {
                "id_bot_sessao": f"bot-{uuid.uuid4().hex[:10]}",
                "id_usuario": id_usuario,
                "id_carrinho": id_carrinho,
                "iniciada_em": _utc_now_iso(),
            }
            store["bot_sessao"].append(sess)

        now = _utc_now_iso()
        store["bot_mensagem"].append({
            "id_mensagem": f"msg-{uuid.uuid4().hex[:10]}",
            "id_bot_sessao": sess["id_bot_sessao"],
            "remetente": "USER",
            "conteudo": user_text,
            "id_intencao": id_intencao,
            "enviada_em": now,
        })
        store["bot_mensagem"].append({
            "id_mensagem": f"msg-{uuid.uuid4().hex[:10]}",
            "id_bot_sessao": sess["id_bot_sessao"],
            "remetente": "BOT",
            "conteudo": bot_reply,
            "id_intencao": id_intencao,
            "enviada_em": now,
        })
        self._write_atomic(store)
        return sess

    # =========================================================================
    # OPERAÇÕES ADMINISTRATIVAS (NÍVEL ADMIN L5 & AUDITORIA L4)
    # =========================================================================
    def get_admin_dashboard_metrics(self) -> dict[str, Any]:
        store = self._read_store()
        pedidos_pagos = [p for p in store["pedido"] if p["status_pedido"] in ("PAGO", "ENTREGUE")]
        pedidos_erro = [p for p in store["pedido"] if p["status_pedido"] == "ERRO_PAGTO"]
        receita_total = round(sum(float(p["valor_total_final"]) for p in pedidos_pagos), 2)
        return {
            "total_usuarios": len(store["usuario"]),
            "total_produtos": len(store["produto"]),
            "total_vendedores": len(store["vendedor"]),
            "pedidos_pagos": len(pedidos_pagos),
            "pedidos_erro": len(pedidos_erro),
            "receita_total_brl": receita_total,
            "total_avaliacoes": len(store["avaliacao_produto"]),
            "total_eventos_auditoria": len(store["auditoria_acesso"]),
            "total_erros_pagamento": len(store["erro_pagamento_log"]),
        }

    def list_users_with_roles(self) -> list[dict[str, Any]]:
        store = self._read_store()
        perfis_map = {p["id_perfil"]: p["codigo"] for p in store["perfil_acesso"]}
        out = []
        for u in store["usuario"]:
            roles = [
                perfis_map[up["id_perfil"]]
                for up in store["usuario_perfil"]
                if up["id_usuario"] == u["id_usuario"]
            ]
            out.append({**u, "perfis": roles})
        return out

    def set_user_roles(self, id_usuario: str, role_codes: list[str]) -> dict[str, Any]:
        store = self._read_store()
        user = next((u for u in store["usuario"] if u["id_usuario"] == id_usuario), None)
        if not user:
            raise DomainValidationError(f"Usuário inexistente: {id_usuario}")
        perfis_by_code = {p["codigo"]: p["id_perfil"] for p in store["perfil_acesso"]}
        for rc in role_codes:
            if rc not in perfis_by_code:
                raise DomainValidationError(f"Perfil RBAC inválido: {rc}")

        store["usuario_perfil"] = [up for up in store["usuario_perfil"] if up["id_usuario"] != id_usuario]
        now = _utc_now_iso()
        for rc in dict.fromkeys(role_codes):
            store["usuario_perfil"].append({
                "id_usuario": id_usuario,
                "id_perfil": perfis_by_code[rc],
                "concedido_em": now,
            })
        self._write_atomic(store)
        return {**user, "perfis": list(dict.fromkeys(role_codes))}

    def list_all_vouchers(self) -> list[dict[str, Any]]:
        return self._read_store()["voucher"]

    def upsert_voucher(self, codigo_voucher: str, percentual_desconto: float, ativo: bool = True) -> dict[str, Any]:
        code = codigo_voucher.strip().upper()
        if not code or not (0 < percentual_desconto <= 90):
            raise DomainValidationError("Voucher inválido: informe código e desconto entre 1% e 90%.")
        store = self._read_store()
        existing = next((v for v in store["voucher"] if v["codigo_voucher"] == code), None)
        if existing:
            existing["percentual_desconto"] = round(float(percentual_desconto), 2)
            existing["ativo"] = bool(ativo)
            row = existing
        else:
            row = {
                "codigo_voucher": code,
                "percentual_desconto": round(float(percentual_desconto), 2),
                "ativo": bool(ativo),
                "valido_ate": "2027-12-31T23:59:59Z",
            }
            store["voucher"].append(row)
        self._write_atomic(store)
        return row

    def list_sellers_with_levels(self) -> list[dict[str, Any]]:
        store = self._read_store()
        niveis = {n["id_nivel"]: n for n in store["nivel_reputacao"]}
        return [
            {
                **v,
                "nivel_codigo": niveis[v["id_nivel"]]["codigo"],
                "titulo_selo": niveis[v["id_nivel"]]["titulo_selo"],
            }
            for v in store["vendedor"]
        ]

    def update_seller_level(self, id_vendedor: str, nivel_codigo: str) -> dict[str, Any]:
        store = self._read_store()
        vend = next((v for v in store["vendedor"] if v["id_vendedor"] == id_vendedor), None)
        if not vend:
            raise DomainValidationError(f"Vendedor inexistente: {id_vendedor}")
        nivel = next((n for n in store["nivel_reputacao"] if n["codigo"] == nivel_codigo.upper()), None)
        if not nivel:
            raise DomainValidationError(f"Nível inválido: {nivel_codigo}")
        vend["id_nivel"] = nivel["id_nivel"]
        self._write_atomic(store)
        return {**vend, "nivel_codigo": nivel["codigo"], "titulo_selo": nivel["titulo_selo"]}

    def list_payment_errors(self) -> list[dict[str, Any]]:
        store = self._read_store()
        return store["erro_pagamento_log"][-50:]

    def list_all_reviews(self) -> list[dict[str, Any]]:
        store = self._read_store()
        prods = {p["id_produto"]: p["slug_seo"] for p in store["produto"]}
        return [{**av, "produto_slug": prods.get(av["id_produto"], "")} for av in store["avaliacao_produto"]]

    def delete_review(self, id_avaliacao: str) -> None:
        store = self._read_store()
        before = len(store["avaliacao_produto"])
        store["avaliacao_produto"] = [a for a in store["avaliacao_produto"] if a["id_avaliacao"] != id_avaliacao]
        if len(store["avaliacao_produto"]) == before:
            raise DomainValidationError(f"Avaliação inexistente: {id_avaliacao}")
        store["avaliacao_tag_selecionada"] = [t for t in store["avaliacao_tag_selecionada"] if t["id_avaliacao"] != id_avaliacao]
        store["avaliacao_foto"] = [f for f in store["avaliacao_foto"] if f["id_avaliacao"] != id_avaliacao]
        store["avaliacao_voto_util"] = [v for v in store["avaliacao_voto_util"] if v["id_avaliacao"] != id_avaliacao]
        self._write_atomic(store)

    def list_audit_events(self, limit: int = 100) -> list[dict[str, Any]]:
        store = self._read_store()
        perms = {p["id_permissao"]: f"{p['recurso']}:{p['acao']}" for p in store["permissao"]}
        users = {u["id_usuario"]: u["email_principal"] for u in store["usuario"]}
        return [
            {
                **ev,
                "permissao_nome": perms.get(ev["id_permissao"], str(ev["id_permissao"])),
                "usuario_email": users.get(ev["id_usuario"], "VISITANTE (Anônimo)"),
            }
            for ev in reversed(store["auditoria_acesso"][-limit:])
        ]
