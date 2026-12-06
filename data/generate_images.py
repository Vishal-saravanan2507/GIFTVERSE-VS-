import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
from app.image_service import generate_product_image

root = Path(__file__).parent
products = json.loads((root / "products.json").read_text(encoding="utf-8"))
count = 0
for product in products:
    generate_product_image(product["id"], product["name"], product["category"], product.get("diet_tags", ["veg"]))
    count += 1
print(f"Generated {count} illustrated product images")
