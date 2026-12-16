"""
Trevo Digital — Aplicação Unificada FastAPI (Web Desktop SSR + APIs REST v1)
Roda com: uvicorn web_desktop.app:app --reload --port 8000
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import Body, Depends, FastAPI, Form, Query, Request
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from api.app import create_api_app
from api.dependencies import get_repo
from api.routers.cart_checkout import _build_cart_summary
from core.models import AccessDeniedError, DomainValidationError
from core.services import (
    AccessControlGuard,
    PricingService,
    SeoProjectionService,
    ShippingService,
    TrevoBotService,
)
from data.repository import LocalJsonRepository

ROOT = Path(__file__).resolve().parents[1]
STATIC_DIR = ROOT / "web_desktop" / "static"
TEMPLATES_DIR = ROOT / "web_desktop" / "templates"
TOKENS_CSS_PATH = ROOT / "design-system" / "tokens" / "tokens.css"

templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


def _resolve_web_user(request: Request, repo: LocalJsonRepository) -> dict[str, Any]:
    uid = request.cookies.get("td_user_id", "usr-jairo-001")
    return repo.get_user_by_id(uid) or repo.get_user_by_id("usr-jairo-001")  # type: ignore[return-value]


def _resolve_color_mode(request: Request) -> str:
    q_mode = request.query_params.get("mode")
    if q_mode in ("light", "dark"):
        return q_mode
    c_mode = request.cookies.get("td_color_mode")
    if c_mode in ("light", "dark"):
        return c_mode
    return "light"


def create_web_app() -> FastAPI:
    app = FastAPI(
        title="Trevo Digital — E-commerce Web Desktop & APIs REST",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/api/v1/openapi.json",
    )
    create_api_app(app)

    @app.get("/static/tokens.css", include_in_schema=False)
    def serve_tokens_css() -> FileResponse:
        return FileResponse(TOKENS_CSS_PATH, media_type="text/css")

    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

    @app.get("/", response_class=HTMLResponse, include_in_schema=False)
    def web_home(
        request: Request,
        cat: str | None = Query(default=None),
        q: str | None = Query(default=None),
        page: int = Query(default=1, ge=1),
        repo: LocalJsonRepository = Depends(get_repo),
    ) -> HTMLResponse:
        user = _resolve_web_user(request, repo)
        categories = repo.list_categories()
        active_theme = "default"
        heading = "Principais Buscas & Catálogo Sustentável"
        if cat:
            matched = next((c for c in categories if c.slug_seo == cat), None)
            if matched:
                active_theme = matched.slug_tema
                heading = matched.nome
        if q:
            heading = f"Resultados para: {q}"

        pagination = repo.list_products(category_slug=cat, query=q, page=page, per_page=8)
        recent_products = (
            repo.list_products(page=2, per_page=4)["items"]
            if page == 1 and not cat and not q
            else []
        )
        cart_state = repo.get_cart_state(user["id_usuario"])
        cart_count = sum(i["quantidade"] for i in cart_state["itens"])

        return templates.TemplateResponse(
            request,
            "home.html",
            {
                "user": user,
                "categories": categories,
                "pagination": pagination,
                "recent_products": recent_products,
                "active_theme": active_theme,
                "current_cat": cat,
                "search_query": q or "",
                "heading_title": heading,
                "cart_count": cart_count,
                "color_mode": _resolve_color_mode(request),
                "page_title": f"{heading} — Trevo Digital",
            },
        )

    @app.get("/produto/{slug}", response_class=HTMLResponse, include_in_schema=False)
    def web_product_detail(
        request: Request,
        slug: str,
        review_saved: int = Query(default=0),
        repo: LocalJsonRepository = Depends(get_repo),
    ) -> HTMLResponse:
        user = _resolve_web_user(request, repo)
        product = repo.get_product(slug)
        if not product:
            return HTMLResponse("<h1>Produto não encontrado</h1>", status_code=404)
        reviews = repo.list_product_reviews(product.id_produto)
        review_tags = repo.list_review_tags()
        cart_state = repo.get_cart_state(user["id_usuario"])
        cart_count = sum(i["quantidade"] for i in cart_state["itens"])
        return templates.TemplateResponse(
            request,
            "product.html",
            {
                "user": user,
                "product": product,
                "reviews": reviews,
                "review_tags": review_tags,
                "review_saved": bool(review_saved),
                "active_theme": product.tema_slug,
                "cart_count": cart_count,
                "json_ld": SeoProjectionService.product_json_ld(product),
                "color_mode": _resolve_color_mode(request),
                "page_title": f"{product.titulo_h1} — Trevo Digital",
                "meta_description": product.resumo_card,
            },
        )

    @app.post("/produto/{slug}/avaliar", include_in_schema=False)
    async def web_submit_review(
        request: Request,
        slug: str,
        repo: LocalJsonRepository = Depends(get_repo),
    ) -> RedirectResponse:
        user = _resolve_web_user(request, repo)
        product = repo.get_product(slug)
        if not product:
            return RedirectResponse("/", status_code=303)
        form = await request.form()
        nota = int(form.get("nota_estrelas", 5))
        comentario = str(form.get("comentario", "")).strip()
        tag_ids = [int(t) for t in form.getlist("tag_ids")]

        store = repo._read_store()
        user_order = next(
            (o for o in reversed(store["pedido"]) if o["id_usuario"] == user["id_usuario"] and o["status_pedido"] in ("PAGO", "ENTREGUE")),
            None,
        )
        if user_order and comentario:
            repo.submit_review(
                id_usuario=user["id_usuario"],
                id_produto=product.id_produto,
                id_pedido=user_order["id_pedido"],
                nota_estrelas=nota,
                comentario=comentario,
                tag_ids=tag_ids,
            )
        return RedirectResponse(f"/produto/{slug}?review_saved=1#avaliacoes", status_code=303)

    @app.get("/login", response_class=HTMLResponse, include_in_schema=False)
    def web_login_page(request: Request, repo: LocalJsonRepository = Depends(get_repo)) -> HTMLResponse:
        return templates.TemplateResponse(
            request,
            "login.html",
            {"user": None, "cart_count": 0, "error_msg": None, "color_mode": _resolve_color_mode(request)},
        )

    @app.post("/login", response_class=HTMLResponse, include_in_schema=False)
    def web_login_submit(
        request: Request,
        email: str = Form(...),
        password: str = Form(...),
        repo: LocalJsonRepository = Depends(get_repo),
    ) -> Any:
        auth = repo.authenticate_local(email, password, canal="WEB_DESKTOP")
        if not auth:
            return templates.TemplateResponse(
                request,
                "login.html",
                {
                    "user": None,
                    "cart_count": 0,
                    "error_msg": "E-mail ou senha incorretos.",
                    "color_mode": _resolve_color_mode(request),
                },
                status_code=401,
            )
        resp = RedirectResponse("/", status_code=303)
        resp.set_cookie("td_user_id", auth["usuario"]["id_usuario"], httponly=True)
        return resp

    @app.post("/login/biometric", include_in_schema=False)
    def web_biometric_submit(email: str = Form(...), repo: LocalJsonRepository = Depends(get_repo)) -> RedirectResponse:
        auth = repo.authenticate_biometric(email, canal="WEB_DESKTOP")
        resp = RedirectResponse("/", status_code=303)
        if auth:
            resp.set_cookie("td_user_id", auth["usuario"]["id_usuario"], httponly=True)
        return resp

    @app.post("/login/oauth/{provider}", include_in_schema=False)
    def web_oauth_submit(
        provider: str,
        repo: LocalJsonRepository = Depends(get_repo),
    ) -> RedirectResponse:
        email = "jairo.msd@hotmail.com" if provider in ("google", "apple", "microsoft") else "jairo.msd@hotmail.com"
        auth = repo.authenticate_biometric(email, canal="WEB_DESKTOP")
        resp = RedirectResponse("/", status_code=303)
        if auth:
            resp.set_cookie("td_user_id", auth["usuario"]["id_usuario"], httponly=True)
        return resp

    @app.post("/trevobot/ask", include_in_schema=False)
    def web_trevobot_ask(
        request: Request,
        payload: dict[str, Any] = Body(...),
        repo: LocalJsonRepository = Depends(get_repo),
    ) -> JSONResponse:
        user = _resolve_web_user(request, repo)
        mensagem = str(payload.get("mensagem", "")).strip() or "Olá"
        cart = repo.get_cart_state(user["id_usuario"])
        reply = TrevoBotService(repo).reply(user["id_usuario"], cart["carrinho"]["id_carrinho"], mensagem)
        return JSONResponse(reply)

    @app.post("/checkout/add", include_in_schema=False)
    def web_add_to_cart(
        request: Request,
        id_produto: str = Form(...),
        go_checkout: str = Form("1"),
        repo: LocalJsonRepository = Depends(get_repo),
    ) -> RedirectResponse:
        user = _resolve_web_user(request, repo)
        repo.add_to_cart(user["id_usuario"], id_produto, 1)
        if go_checkout == "1":
            return RedirectResponse("/checkout", status_code=303)
        prod = repo.get_product(id_produto)
        return RedirectResponse(f"/produto/{prod.slug_seo}" if prod else "/", status_code=303)

    def _checkout_ctx(
        request: Request,
        repo: LocalJsonRepository,
        active_step: int = 1,
        voucher_error: str | None = None,
        order_result: dict | None = None,
        bot_user_msg: str | None = None,
        bot_reply: dict | None = None,
    ) -> dict[str, Any]:
        user = _resolve_web_user(request, repo)
        summary = _build_cart_summary(repo, user["id_usuario"])
        total_final = summary["totais"]["valor_total_final"]
        return {
            "user": user,
            "cart_count": sum(i["quantidade"] for i in summary["itens"]),
            "cart_summary": summary,
            "insurances": repo.list_insurances(),
            "addresses": repo.get_user_addresses(user["id_usuario"]),
            "installments": PricingService.calculate_installments(total_final, repo.list_installment_table()),
            "btc_amount": PricingService.convert_brl_to_btc(total_final),
            "active_step": active_step,
            "voucher_error": voucher_error,
            "order_result": order_result,
            "bot_user_msg": bot_user_msg,
            "bot_reply": bot_reply,
            "color_mode": _resolve_color_mode(request),
            "page_title": "Pagamento — Trevo Digital",
        }

    @app.get("/checkout", response_class=HTMLResponse, include_in_schema=False)
    def web_checkout(request: Request, repo: LocalJsonRepository = Depends(get_repo)) -> HTMLResponse:
        return templates.TemplateResponse(request, "checkout.html", _checkout_ctx(request, repo, active_step=1))

    @app.post("/checkout/voucher", response_class=HTMLResponse, include_in_schema=False)
    def web_apply_voucher(
        request: Request,
        codigo_voucher: str = Form(...),
        repo: LocalJsonRepository = Depends(get_repo),
    ) -> HTMLResponse:
        user = _resolve_web_user(request, repo)
        err = None
        try:
            repo.apply_cart_voucher(user["id_usuario"], codigo_voucher)
        except DomainValidationError as exc:
            err = str(exc)
        return templates.TemplateResponse(request, "checkout.html", _checkout_ctx(request, repo, active_step=2, voucher_error=err))

    @app.post("/checkout/bot", response_class=HTMLResponse, include_in_schema=False)
    def web_checkout_bot(
        request: Request,
        mensagem: str = Form(...),
        repo: LocalJsonRepository = Depends(get_repo),
    ) -> HTMLResponse:
        user = _resolve_web_user(request, repo)
        cart = repo.get_cart_state(user["id_usuario"])
        reply = TrevoBotService(repo).reply(user["id_usuario"], cart["carrinho"]["id_carrinho"], mensagem)
        return templates.TemplateResponse(
            request, "checkout.html", _checkout_ctx(request, repo, active_step=1, bot_user_msg=mensagem, bot_reply=reply)
        )

    @app.post("/checkout/pay", response_class=HTMLResponse, include_in_schema=False)
    def web_checkout_pay(
        request: Request,
        codigo_seguro: str = Form("COMPLETO"),
        id_endereco: str = Form("end-jairo-001"),
        codigo_meio: str = Form("CARTAO_CREDITO"),
        numero_parcelas: int = Form(5),
        simulate_btc_error: str | None = Form(None),
        repo: LocalJsonRepository = Depends(get_repo),
    ) -> HTMLResponse:
        user = _resolve_web_user(request, repo)
        repo.set_cart_insurance(user["id_usuario"], codigo_seguro)
        summary = _build_cart_summary(repo, user["id_usuario"])
        tot = summary["totais"]
        valor_final = tot["valor_total_final"]

        pay_data: dict[str, Any] = {}
        if codigo_meio == "CARTAO_CREDITO":
            insts = PricingService.calculate_installments(valor_final, repo.list_installment_table())
            chosen = next((i for i in insts if i.numero_parcelas == numero_parcelas), insts[0])
            pay_data = {"id_cartao": "card-master-002", "numero_parcelas": chosen.numero_parcelas, "valor_parcela": chosen.valor_parcela}
        elif codigo_meio == "PIX":
            pay_data = {"codigo_copia_cola": "00020126580014BR.GOV.BCB.PIX*TREVO*5204123456"}
        elif codigo_meio == "BITCOIN":
            pay_data = {"endereco_carteira": "bc1qtrevodigital9x8z3c", "valor_btc": PricingService.convert_brl_to_btc(valor_final), "cotacao_conversao": 3285.24}

        ship = ShippingService.estimate_by_cep("01001000")
        res = repo.save_order_and_payment(
            id_usuario=user["id_usuario"],
            id_endereco=id_endereco,
            id_janela=1,
            data_entrega_prevista=ship["data_prevista"],
            id_seguro=summary["seguro"]["id_seguro"],
            codigo_voucher=summary["codigo_voucher"],
            itens=summary["itens"],
            valores=tot,
            codigo_meio=codigo_meio,
            payment_payload=pay_data,
            simulate_btc_error=bool(simulate_btc_error),
        )
        return templates.TemplateResponse(request, "checkout.html", _checkout_ctx(request, repo, active_step=6, order_result=res))

    def _render_admin_or_403(
        request: Request,
        repo: LocalJsonRepository,
        notice: str | None = None,
    ) -> HTMLResponse:
        user = _resolve_web_user(request, repo)
        guard = AccessControlGuard(repo)
        color_mode = _resolve_color_mode(request)
        try:
            guard.require(user["id_usuario"], "painel_admin", "ACCESS", "WEB_DESKTOP")
        except AccessDeniedError:
            return HTMLResponse(
                f"""<!DOCTYPE html><html lang='pt-BR' data-color-mode='{color_mode}'><head><meta charset='UTF-8'/><title>403 Acesso Negado</title>
                <link rel='stylesheet' href='/static/tokens.css'/><link rel='stylesheet' href='/static/app.css'/></head>
                <body><div class='container' style='max-width:600px; margin:60px auto;'>
                <div class='td-alert-error'><h1>403 — Acesso Restrito ao Nível Administrador / Auditoria</h1>
                <p>Usuário atual: <strong>{user['nome_completo']}</strong> ({user['email_principal']}). Esta tentativa foi registrada na tabela <code>auditoria_acesso</code> (T71).</p>
                <a href='/login' class='td-btn td-btn-primary'>Entrar como Administrador (L5)</a>
                <a href='/' class='td-btn td-btn-outlined' style='margin-left:8px;'>Voltar à Vitrine</a></div></div></body></html>""",
                status_code=403,
            )

        perms = repo.get_user_permissions(user["id_usuario"])
        users_list = repo.list_users_with_roles()
        cur_roles = next((u["perfis"] for u in users_list if u["id_usuario"] == user["id_usuario"]), [])
        cart_state = repo.get_cart_state(user["id_usuario"])
        return templates.TemplateResponse(
            request,
            "admin.html",
            {
                "user": user,
                "user_roles": cur_roles,
                "cart_count": sum(i["quantidade"] for i in cart_state["itens"]),
                "kpis": repo.get_admin_dashboard_metrics(),
                "users_list": users_list,
                "vouchers": repo.list_all_vouchers(),
                "sellers": repo.list_sellers_with_levels(),
                "payment_errors": repo.list_payment_errors(),
                "reviews_list": repo.list_all_reviews(),
                "audit_events": repo.list_audit_events(25),
                "can_manage_users": ("usuarios", "MANAGE") in perms,
                "can_manage_vouchers": ("vouchers", "MANAGE") in perms,
                "can_moderate_reviews": ("avaliacoes", "MODERATE") in perms,
                "admin_notice": notice,
                "color_mode": color_mode,
                "page_title": "Painel Administrativo — Trevo Digital",
            },
        )

    @app.get("/admin", response_class=HTMLResponse, include_in_schema=False)
    def web_admin(request: Request, repo: LocalJsonRepository = Depends(get_repo)) -> HTMLResponse:
        return _render_admin_or_403(request, repo)

    @app.post("/admin/users/roles", response_class=HTMLResponse, include_in_schema=False)
    def web_admin_set_roles(
        request: Request,
        id_usuario: str = Form(...),
        role_code: str = Form(...),
        repo: LocalJsonRepository = Depends(get_repo),
    ) -> HTMLResponse:
        user = _resolve_web_user(request, repo)
        try:
            AccessControlGuard(repo).require(user["id_usuario"], "usuarios", "MANAGE", "WEB_DESKTOP")
        except AccessDeniedError:
            return HTMLResponse("403 Forbidden — Somente ADMIN (L5)", status_code=403)
        repo.set_user_roles(id_usuario, [role_code])
        return _render_admin_or_403(request, repo, notice=f"Perfil atualizado para {role_code}.")

    @app.post("/admin/vouchers", response_class=HTMLResponse, include_in_schema=False)
    def web_admin_voucher(
        request: Request,
        codigo_voucher: str = Form(...),
        percentual_desconto: float = Form(...),
        repo: LocalJsonRepository = Depends(get_repo),
    ) -> HTMLResponse:
        user = _resolve_web_user(request, repo)
        try:
            AccessControlGuard(repo).require(user["id_usuario"], "vouchers", "MANAGE", "WEB_DESKTOP")
        except AccessDeniedError:
            return HTMLResponse("403 Forbidden — Somente ADMIN (L5)", status_code=403)
        repo.upsert_voucher(codigo_voucher, percentual_desconto, True)
        return _render_admin_or_403(request, repo, notice=f"Voucher {codigo_voucher.upper()} salvo ({percentual_desconto:.0f}% OFF).")

    @app.post("/admin/sellers/level", response_class=HTMLResponse, include_in_schema=False)
    def web_admin_seller_level(
        request: Request,
        id_vendedor: str = Form(...),
        nivel_codigo: str = Form(...),
        repo: LocalJsonRepository = Depends(get_repo),
    ) -> HTMLResponse:
        user = _resolve_web_user(request, repo)
        try:
            AccessControlGuard(repo).require(user["id_usuario"], "vendedores", "MODERATE", "WEB_DESKTOP")
        except AccessDeniedError:
            return HTMLResponse("403 Forbidden — Somente ADMIN (L5)", status_code=403)
        repo.update_seller_level(id_vendedor, nivel_codigo)
        return _render_admin_or_403(request, repo, notice=f"Nível do vendedor atualizado para {nivel_codigo}.")

    @app.post("/admin/reviews/delete", response_class=HTMLResponse, include_in_schema=False)
    def web_admin_delete_review(
        request: Request,
        id_avaliacao: str = Form(...),
        repo: LocalJsonRepository = Depends(get_repo),
    ) -> HTMLResponse:
        user = _resolve_web_user(request, repo)
        try:
            AccessControlGuard(repo).require(user["id_usuario"], "avaliacoes", "MODERATE", "WEB_DESKTOP")
        except AccessDeniedError:
            return HTMLResponse("403 Forbidden — Somente ADMIN (L5)", status_code=403)
        repo.delete_review(id_avaliacao)
        return _render_admin_or_403(request, repo, notice=f"Avaliação {id_avaliacao} removida.")

    return app


app = create_web_app()
