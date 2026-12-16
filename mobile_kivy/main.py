"""
Trevo Digital — Entrypoint do App Mobile Kivy (.kv customizado + JSON Local 4FN)
Fiel às telas criadas em assets/, WCAG 2.2 Level AAA, Modo Claro/Escuro e Assistente TrevoBot.
Execução: python -m mobile_kivy.main
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from kivy.app import App
from kivy.graphics import Color, RoundedRectangle
from kivy.lang import Builder
from kivy.metrics import dp
from kivy.properties import ListProperty, StringProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.modalview import ModalView
from kivy.uix.screenmanager import Screen, ScreenManager
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput

from data.repository import LocalJsonRepository
from mobile_kivy.controller import MobileController
from mobile_kivy.theme import ThemeManager, hex_to_rgba

STATIC_IMG_DIR = ROOT / "web_desktop" / "static" / "img"


class SplashScreen(Screen):
    pass


class LoginScreen(Screen):
    pass


class HomeScreen(Screen):
    pass


class ProductDetailScreen(Screen):
    pass


class CheckoutScreen(Screen):
    pass


class AdminScreen(Screen):
    pass


class TrevoMobileApp(App):
    color_mode = StringProperty("light")
    mode_label = StringProperty("Modo Escuro")
    header_bg = ListProperty([0.0, 0.204, 0.380, 1.0])
    header_fg = ListProperty([1.0, 1.0, 1.0, 1.0])
    canvas_bg = ListProperty([0.9333, 0.9490, 0.9647, 1.0])
    surface_bg = ListProperty([1.0, 1.0, 1.0, 1.0])
    surface_subtle_bg = ListProperty([0.9725, 0.9804, 0.9882, 1.0])
    border_color = ListProperty([0.3922, 0.4549, 0.5451, 1.0])
    text_primary = ListProperty([0.0588, 0.0902, 0.1647, 1.0])
    text_secondary = ListProperty([0.2, 0.2549, 0.3333, 1.0])
    link_fg = ListProperty([0.0, 0.3059, 0.5373, 1.0])
    action_bg = ListProperty([0.0, 0.3059, 0.5373, 1.0])
    action_fg = ListProperty([1.0, 1.0, 1.0, 1.0])

    # Caminhos dos assets reais extraídos de assets/
    logo_img = StringProperty(str(STATIC_IMG_DIR / "logo-trevo.png"))
    bot_img = StringProperty(str(STATIC_IMG_DIR / "trevobot.png"))
    gold_badge_img = StringProperty(str(STATIC_IMG_DIR / "selo-nivel-ouro.png"))
    banner_hero_img = StringProperty(str(STATIC_IMG_DIR / "banner-hero.png"))
    banner_promo_img = StringProperty(str(STATIC_IMG_DIR / "banner-promo.png"))
    banner_mid_img = StringProperty(str(STATIC_IMG_DIR / "banner-mid.png"))
    selected_product_img = StringProperty(str(STATIC_IMG_DIR / "kit-hortifruti.png"))
    selected_seller_name = StringProperty("PalmierVert")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        store_path = (
            Path(self.user_data_dir) / "store.json"
            if hasattr(self, "user_data_dir")
            else ROOT / "data" / "store.json"
        )
        self.theme = ThemeManager()
        self.repo = LocalJsonRepository(store_path=store_path)
        self.ctrl = MobileController(repo=self.repo, theme=self.theme)
        self._bot_modal: ModalView | None = None
        self._bot_history: list[tuple[str, str]] = [
            ("bot", "Olá! Precisa de ajuda com o pagamento ou dúvidas sobre o produto?")
        ]
        self._sync_theme_properties()

    def _sync_theme_properties(self) -> None:
        self.color_mode = self.theme.color_mode
        self.mode_label = "Modo Claro" if self.theme.color_mode == "dark" else "Modo Escuro"
        self.header_bg = list(self.theme.header_bg)
        self.header_fg = list(self.theme.header_fg)
        self.canvas_bg = list(self.theme.canvas)
        self.surface_bg = list(self.theme.surface)
        self.surface_subtle_bg = list(self.theme.surface_subtle)
        self.border_color = list(self.theme.border)
        self.text_primary = list(self.theme.text_primary)
        self.text_secondary = list(self.theme.text_secondary)
        self.link_fg = list(self.theme.link)
        self.action_bg = list(self.theme.action_bg)
        self.action_fg = list(self.theme.action_fg)

    def _resolve_local_image(self, imagem_url: str | None) -> str:
        if not imagem_url:
            return str(STATIC_IMG_DIR / "kit-hortifruti.png")
        filename = Path(imagem_url).name
        candidate = STATIC_IMG_DIR / filename
        return str(candidate) if candidate.exists() else str(STATIC_IMG_DIR / "kit-hortifruti.png")

    def cat_bg(self, slug: str) -> list[float]:
        cats = self.theme.raw["color"]["modes"][self.color_mode]["categories"]
        return list(hex_to_rgba(cats.get(slug, cats["recomendados"])["bg"]))

    def cat_fg(self, slug: str) -> list[float]:
        cats = self.theme.raw["color"]["modes"][self.color_mode]["categories"]
        return list(hex_to_rgba(cats.get(slug, cats["recomendados"])["fg"]))

    def toggle_color_mode(self) -> None:
        self.theme.toggle_color_mode()
        self._sync_theme_properties()
        if hasattr(self, "sm") and self.sm.current == "home":
            self._render_home_grid()

    def open_trevobot(self) -> None:
        """Abre o Assistente Digital TrevoBot em qualquer tela (como na assets/cONVERSA COM O ROBO.png)."""
        modal = ModalView(size_hint=(0.94, 0.78), auto_dismiss=True)
        root_box = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(8))
        with root_box.canvas.before:
            Color(*self.surface_bg)
            rect = RoundedRectangle(pos=root_box.pos, size=root_box.size, radius=[dp(10)])
        root_box.bind(
            pos=lambda inst, _v, r=rect: setattr(r, "pos", inst.pos),
            size=lambda inst, _v, r=rect: setattr(r, "size", inst.size),
        )

        hdr = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(8))
        hdr.add_widget(Image(source=self.bot_img, size_hint_x=None, width=dp(42)))
        hdr.add_widget(Label(text="Assistente Digital TrevoBot", bold=True, color=self.text_primary))
        close_btn = Button(text="Fechar", size_hint_x=None, width=dp(76), background_normal="", background_color=self.action_bg, color=self.action_fg)
        close_btn.bind(on_release=lambda *_a: modal.dismiss())
        hdr.add_widget(close_btn)
        root_box.add_widget(hdr)

        scroll = ScrollView()
        msg_box = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(8), padding=dp(6))
        msg_box.bind(minimum_height=msg_box.setter("height"))

        def refresh_msgs() -> None:
            msg_box.clear_widgets()
            for role, text in self._bot_history:
                bg = self.header_bg if role == "bot" else self.surface_subtle_bg
                fg = self.header_fg if role == "bot" else self.text_primary
                lbl = Label(
                    text=text,
                    size_hint_y=None,
                    halign="left" if role == "bot" else "right",
                    color=fg,
                    padding=[dp(10), dp(8)],
                )
                lbl.bind(width=lambda inst, w: setattr(inst, "text_size", (max(w - dp(20), dp(120)), None)))
                lbl.bind(texture_size=lambda inst, ts: setattr(inst, "height", ts[1] + dp(18)))
                with lbl.canvas.before:
                    Color(*bg)
                    r = RoundedRectangle(pos=lbl.pos, size=lbl.size, radius=[dp(8)])
                lbl.bind(
                    pos=lambda inst, _v, rr=r: setattr(rr, "pos", inst.pos),
                    size=lambda inst, _v, rr=r: setattr(rr, "size", inst.size),
                )
                msg_box.add_widget(lbl)

        refresh_msgs()
        scroll.add_widget(msg_box)
        root_box.add_widget(scroll)

        inp_row = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(8))
        inp = TextInput(
            text="Tem desconto para pagamento no cartão?",
            multiline=False,
            background_normal="",
            background_color=self.surface_subtle_bg,
            foreground_color=self.text_primary,
        )

        def send_msg(*_a) -> None:
            q = inp.text.strip()
            if not q:
                return
            self._bot_history.append(("user", q))
            reply = self.ctrl.ask_trevobot(q)
            self._bot_history.append(("bot", reply["resposta"]))
            if reply.get("voucher_sugerido"):
                try:
                    self.sm.get_screen("checkout").ids.voucher_input.text = reply["voucher_sugerido"]
                except Exception:
                    pass
            inp.text = ""
            refresh_msgs()

        send_btn = Button(
            text="ENVIAR",
            size_hint_x=None,
            width=dp(96),
            bold=True,
            background_normal="",
            background_color=self.action_bg,
            color=self.action_fg,
        )
        send_btn.bind(on_release=send_msg)
        inp_row.add_widget(inp)
        inp_row.add_widget(send_btn)
        root_box.add_widget(inp_row)

        modal.add_widget(root_box)
        self._bot_modal = modal
        modal.open()

    def build(self):
        Builder.load_file(str(ROOT / "mobile_kivy" / "kv" / "trevo.kv"))
        sm = ScreenManager()
        sm.add_widget(SplashScreen(name="splash"))
        sm.add_widget(LoginScreen(name="login"))
        sm.add_widget(HomeScreen(name="home"))
        sm.add_widget(ProductDetailScreen(name="product"))
        sm.add_widget(CheckoutScreen(name="checkout"))
        sm.add_widget(AdminScreen(name="admin"))
        self.sm = sm
        return sm

    def go_screen(self, name: str) -> None:
        if name == "admin":
            if not self.ctrl.can_access_admin():
                return
            snap = self.ctrl.get_admin_snapshot()
            kpis = snap["kpis"]
            self.sm.get_screen("admin").ids.admin_kpi_label.text = (
                f"Usuários: {kpis['total_usuarios']} | Pedidos Pagos: {kpis['pedidos_pagos']} | "
                f"Receita: R$ {kpis['receita_total_brl']:.2f} | Erros BTC: {kpis['pedidos_erro']} | "
                f"Auditoria: {kpis['total_eventos_auditoria']} eventos"
            )
        self.sm.current = name
        if name == "home":
            self._render_home_grid()
        elif name == "product":
            self._render_product_detail()
        elif name == "checkout":
            self._refresh_checkout_label()

    def do_login(self, email: str, password: str) -> None:
        if self.ctrl.login(email, password):
            self.go_screen("home")
        else:
            self.sm.get_screen("login").ids.login_error.text = "Credenciais inválidas."

    def do_biometric_login(self, email: str) -> None:
        if self.ctrl.login_biometric(email):
            self.go_screen("home")

    def do_oauth_login(self, provider: str) -> None:
        if self.ctrl.login_biometric("jairo.msd@hotmail.com"):
            self.go_screen("home")

    def filter_category(self, slug: str) -> None:
        res = self.ctrl.load_home_products(category_slug=slug)
        self._sync_theme_properties()
        self._populate_grid(res["items"])

    def search_products(self, query: str) -> None:
        res = self.ctrl.load_home_products(query=query)
        self._populate_grid(res["items"])

    def _render_home_grid(self) -> None:
        res = self.ctrl.load_home_products()
        self._sync_theme_properties()
        self._populate_grid(res["items"])

    def _populate_grid(self, items) -> None:
        grid = self.sm.get_screen("home").ids.product_grid
        grid.clear_widgets()
        for p in items:
            card = BoxLayout(orientation="vertical", size_hint_y=None, height=dp(260), padding=dp(8), spacing=dp(4))
            with card.canvas.before:
                Color(*self.surface_bg)
                bg_rect = RoundedRectangle(pos=card.pos, size=card.size, radius=[dp(8)])
            card.bind(
                pos=lambda inst, _v, r=bg_rect: setattr(r, "pos", inst.pos),
                size=lambda inst, _v, r=bg_rect: setattr(r, "size", inst.size),
            )
            card.add_widget(Image(source=self._resolve_local_image(p.imagem_url), size_hint_y=None, height=dp(110), fit_mode="contain"))
            title_lbl = Label(text=p.titulo_h1, bold=True, color=self.text_primary, font_size="12sp", halign="left", valign="top")
            title_lbl.bind(width=lambda inst, w: setattr(inst, "text_size", (w, None)))
            card.add_widget(title_lbl)
            card.add_widget(Label(text=f"{p.nota_media:.1f} ★ ({p.total_votos})", color=self.link_fg, font_size="11sp", size_hint_y=None, height=dp(20)))
            card.add_widget(Label(text=f"{p.simbolo_moeda} {p.preco_atual:.2f}", bold=True, color=self.text_primary, font_size="15sp", size_hint_y=None, height=dp(24)))
            btn = Button(
                text="VER PRODUTO",
                size_hint_y=None,
                height=dp(44),
                bold=True,
                background_normal="",
                background_color=self.action_bg,
                color=self.action_fg,
            )
            btn.bind(on_release=lambda *_a, slug=p.slug_seo: self._open_product(slug))
            card.add_widget(btn)
            grid.add_widget(card)

    def _open_product(self, slug: str) -> None:
        self.ctrl.selected_product_slug = slug
        self.go_screen("product")

    def _render_product_detail(self) -> None:
        data = self.ctrl.get_selected_product()
        prod = data.get("product", {})
        self.selected_product_img = self._resolve_local_image(prod.get("imagem_url"))
        self.selected_seller_name = prod.get("vendedor_nome", "PalmierVert")
        scr = self.sm.get_screen("product")
        scr.ids.pd_title.text = prod.get("titulo_h1", "")
        scr.ids.pd_price.text = f"R$ {prod.get('preco_atual', 0.0):.2f}".replace(".", ",")
        scr.ids.pd_desc.text = prod.get("descricao_completa", "")

    def apply_voucher(self, code: str) -> None:
        try:
            self.ctrl.apply_voucher(code)
        except Exception:
            pass
        self._refresh_checkout_label()

    def _refresh_checkout_label(self) -> None:
        summary = self.ctrl.get_checkout_summary()
        total = summary["totals"]["valor_total_final"]
        self.sm.get_screen("checkout").ids.checkout_total_label.text = f"Total Final: R$ {total:.2f}".replace(".", ",")

    def finish_checkout(self) -> None:
        summary = self.ctrl.get_checkout_summary()
        self.sm.get_screen("checkout").ids.checkout_total_label.text = (
            f"Compra Concluída! Total: R$ {summary['totals']['valor_total_final']:.2f}".replace(".", ",")
        )


if __name__ == "__main__":
    TrevoMobileApp().run()
