"""
Gera imagens PNG nítidas (400x400) para produtos, logo e TrevoBot em web_desktop/static/img/
para uso compartilhado entre Web Desktop (HTML) e Mobile Kivy (Image).
"""

from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
IMG_DIR = ROOT / "web_desktop" / "static" / "img"


def _draw_card_art(path: Path, bg: tuple[int, int, int], accent: tuple[int, int, int], title: str, badge: str) -> None:
    img = Image.new("RGB", (400, 400), bg)
    draw = ImageDraw.Draw(img)
    # Soft geometric eco circles
    draw.ellipse((60, 55, 340, 335), fill=accent)
    draw.ellipse((110, 105, 290, 285), fill=(255, 255, 255))
    draw.ellipse((150, 145, 250, 245), fill=accent)
    # Bottom ribbon
    draw.rectangle((0, 332, 400, 400), fill=(0, 52, 97))
    try:
        font_lg = ImageFont.truetype("arialbd.ttf", 22)
        font_sm = ImageFont.truetype("arial.ttf", 14)
    except Exception:
        font_lg = ImageFont.load_default()
        font_sm = ImageFont.load_default()
    draw.text((20, 344), title[:28], fill=(255, 255, 255), font=font_lg)
    draw.text((20, 372), badge, fill=(0, 175, 173), font=font_sm)
    img.save(path, format="PNG")


def main() -> None:
    IMG_DIR.mkdir(parents=True, exist_ok=True)
    specs = [
        ("smart-planter.png", (230, 244, 234), (78, 184, 20), "Smart Planter Ivy", "IoT • Jardim Inteligente"),
        ("streetwear.png", (235, 245, 252), (0, 131, 202), "Streetwear Sustentavel", "Plastico Oceanico Reciclado"),
        ("luminaria-solar.png", (255, 248, 225), (252, 175, 23), "Luminaria Solar 10W", "Energia Limpa Modular"),
        ("kit-hortifruti.png", (230, 244, 234), (91, 191, 33), "Kit Hortifruti Organico", "Certificado IBD • Blockchain"),
        ("fones-solar.png", (255, 241, 235), (242, 101, 34), "Fones Carga Solar", "Bluetooth 5.3 • 35% OFF"),
        ("garrafa-vegana.png", (224, 247, 247), (0, 175, 173), "Garrafa Biodegradavel", "Cana-de-acucar • BPA Free"),
        ("roupa-termica.png", (241, 245, 249), (71, 85, 105), "Moletom Termico PET", "28 Garrafas Recicladas"),
        ("bone-solar.png", (235, 245, 252), (0, 52, 97), "Bone Carregador Solar", "Fair Trade • Saida USB-C"),
        ("avatar-jairo.png", (0, 52, 97), (0, 175, 173), "Jairo Bittencourt", "Cliente Verificado"),
    ]
    for fname, bg, acc, title, badge in specs:
        _draw_card_art(IMG_DIR / fname, bg, acc, title, badge)
    print(f"[IMG] Generated {len(specs)} PNG assets in {IMG_DIR.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
