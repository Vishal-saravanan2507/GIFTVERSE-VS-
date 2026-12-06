from pathlib import Path
from html import escape
import hashlib

DATA = Path(__file__).resolve().parents[2] / "data"
PRODUCT_DIR = DATA / "images" / "products"
HAMPER_DIR = DATA / "images" / "hampers"
REAL_DIR = DATA / "images" / "real"
PRODUCT_DIR.mkdir(parents=True, exist_ok=True)
HAMPER_DIR.mkdir(parents=True, exist_ok=True)

CATEGORIES = {
    "millets": ("MILLET", "#c79a50"),
    "organic": ("ORGANIC", "#829579"),
    "snacks": ("SNACK", "#a66d4a"),
    "coffee": ("COFFEE", "#6f4e37"),
    "tea": ("TEA", "#6f8f69"),
    "spices": ("SPICE", "#b85c38"),
    "bamboo": ("BAMBOO", "#7e9465"),
    "steel": ("STEEL", "#73827d"),
    "stationery": ("PAPER", "#a9b79a"),
    "plants": ("PLANT", "#557a46"),
    "handloom": ("HANDLOOM", "#a66d4a"),
}
PALETTE = ["#2f4a36", "#829579", "#a66d4a", "#c79a50", "#d8c596", "#6f8066"]


def category_icon(category: str) -> str:
    return CATEGORIES.get(category, ("GIFT", "#829579"))[0]


def category_color(category: str) -> str:
    return CATEGORIES.get(category, ("GIFT", "#829579"))[1]


def product_image_path(sku_id: str) -> Path:
    for ext in ("jpg", "png"):
        real = REAL_DIR / f"{sku_id}.{ext}"
        if real.exists():
            return real
    for ext in ("svg", "webp"):
        generated = PRODUCT_DIR / f"{sku_id}.{ext}"
        if generated.exists():
            return generated
    return generate_product_image(sku_id, "Gift Product", "organic", ["veg"])


def generate_product_image(sku_id: str, name: str, category: str, diet_tags=None) -> Path:
    diet_tags = diet_tags or ["veg"]
    seed = int(hashlib.sha256(sku_id.encode()).hexdigest()[:8], 16)
    accent = PALETTE[seed % len(PALETTE)]
    base = category_color(category)
    badge = next((tag for tag in diet_tags if tag in ("veg", "vegan", "gluten-free")), "veg")
    pattern = seed % 5
    icon = category_icon(category)
    safe_name = escape(name)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="600" height="600" viewBox="0 0 600 600">
<rect width="600" height="600" rx="34" fill="#f7f3e8"/>
<circle cx="500" cy="95" r="82" fill="#d8c596" opacity=".75"/>
<rect x="58" y="58" width="484" height="484" rx="28" fill="#eee6d3" stroke="{base}" stroke-width="7"/>
<path d="M58 430 Q180 360 300 430 T542 430 V542 H58Z" fill="{accent}" opacity=".24"/>
<g transform="translate(300 275)">
<ellipse rx="145" ry="155" fill="{base}" opacity=".95"/>
<circle cx="-58" cy="-42" r="34" fill="#f7f3e8" opacity=".88"/>
<circle cx="48" cy="-18" r="{58 if pattern % 2 else 46}" fill="#eee6d3" opacity=".96"/>
<path d="M-155 100 Q0 25 155 100" fill="none" stroke="#2f4a36" stroke-width="10" opacity=".7"/>
</g>
<rect x="88" y="470" width="424" height="64" rx="32" fill="#fffdf7"/>
<text x="300" y="493" text-anchor="middle" font-family="Georgia,serif" font-size="22" fill="#263229">{safe_name[:28]}</text>
<text x="300" y="522" text-anchor="middle" font-family="Arial,sans-serif" font-size="14" font-weight="700" fill="#6e766d">{icon}  •  {category.upper()}</text>
<g transform="translate(438 82)"><rect width="104" height="34" rx="17" fill="#2f4a36"/><text x="52" y="23" text-anchor="middle" font-family="Arial,sans-serif" font-size="13" fill="#fffdf7">{escape(badge)}</text></g>
</svg>"""
    path = PRODUCT_DIR / f"{sku_id}.svg"
    path.write_text(svg, encoding="utf-8")
    try:
        from PIL import Image
        webp = PRODUCT_DIR / f"{sku_id}.webp"
        import cairosvg
        cairosvg.svg2png(bytestring=svg.encode(), write_to=str(PRODUCT_DIR / f"{sku_id}.png"))
        Image.open(PRODUCT_DIR / f"{sku_id}.png").save(webp, "WEBP")
        (PRODUCT_DIR / f"{sku_id}.png").unlink(missing_ok=True)
    except Exception:
        pass
    return path


def generate_hamper_image(option_id: str, name: str, items: list) -> Path:
    colors = ["#829579", "#a66d4a", "#c79a50", "#6f8066", "#d8c596"]
    boxes = []
    count = min(max(len(items), 3), 6)
    for i in range(count):
        item = items[i] if i < len(items) else {}
        label = escape(str(item.get("name", f"Gift {i+1}"))[:18])
        x = 75 + i * 72
        y = 260 + (i % 2) * 18
        boxes.append(f'<rect x="{x}" y="{y}" width="58" height="110" rx="10" fill="{colors[i%len(colors)]}" stroke="#2f4a36" stroke-width="4"/><text x="{x+29}" y="{y+125}" text-anchor="middle" font-family="Arial" font-size="9" fill="#263229">{label}</text>')
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="800" height="600" viewBox="0 0 800 600">
<rect width="800" height="600" rx="34" fill="#f7f3e8"/>
<rect x="60" y="360" width="680" height="150" rx="20" fill="#b58a62" stroke="#2f4a36" stroke-width="8"/>
<path d="M60 360 L400 220 L740 360Z" fill="#e5d2ad" stroke="#2f4a36" stroke-width="8"/>
<rect x="370" y="220" width="60" height="290" fill="#c79a50"/>
<rect x="60" y="360" width="680" height="150" rx="20" fill="none" stroke="#2f4a36" stroke-width="8"/>
{"".join(boxes)}
<rect x="225" y="72" width="350" height="76" rx="38" fill="#fffdf7" stroke="#d8c596" stroke-width="4"/>
<text x="400" y="120" text-anchor="middle" font-family="Georgia,serif" font-size="28" fill="#263229">{escape(name)}</text>
</svg>"""
    path = HAMPER_DIR / f"{option_id}.svg"
    path.write_text(svg, encoding="utf-8")
    return path
