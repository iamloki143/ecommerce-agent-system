"""
Download product image assets into uploads/products.
Images are sourced from DummyJSON's public demo catalogue where possible.
This script uses category-matched real product images and maps them to the
TechStore demo products. Some source images may be reused when a category
has fewer source images than the TechStore catalogue.
Run from project root: python scripts/download_images.py
"""
import json
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((ROOT / "product_catalog.json").read_text(encoding="utf-8"))
OUT = ROOT / "uploads" / "products"
OUT.mkdir(parents=True, exist_ok=True)

CATEGORY_MAP = {
    "Smartphones": ["smartphones"],
    "Laptops": ["laptops"],
    "Headphones & Earbuds": ["mobile-accessories"],
    "Smartwatches": ["mens-watches", "womens-watches"],
    "Tablets": ["tablets"],
    "Monitors": ["laptops"],
    "Keyboards & Mice": ["mobile-accessories"],
    "Speakers": ["mobile-accessories"],
    "Cameras": ["mobile-accessories"],
    "Accessories & Storage": ["mobile-accessories"],
}

def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "TechStoreDemoSeeder/1.0"})
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))

def main():
    sources = {}
    for categories in CATEGORY_MAP.values():
        for category in categories:
            if category not in sources:
                try:
                    result = get_json(f"https://dummyjson.com/products/category/{category}?limit=0")
                    sources[category] = [p for p in result.get("products", []) if p.get("images")]
                except Exception as exc:
                    print(f"Could not fetch {category}: {exc}")
                    sources[category] = []

    downloaded = skipped = failed = 0
    category_offsets = {}
    for item in CATALOG["products"]:
        target = OUT / item["image_filename"]
        if target.exists() and target.stat().st_size > 1000:
            skipped += 1
            continue
        source_categories = CATEGORY_MAP[item["category"]]
        pool = []
        for cat in source_categories:
            pool.extend(sources.get(cat, []))
        if not pool:
            print(f"NO SOURCE IMAGE: {item['name']}")
            failed += 1
            continue
        offset = category_offsets.get(item["category"], 0)
        product = pool[offset % len(pool)]
        category_offsets[item["category"]] = offset + 1
        image_url = (product.get("images") or [product.get("thumbnail")])[0]
        try:
            req = urllib.request.Request(image_url, headers={"User-Agent": "TechStoreDemoSeeder/1.0"})
            with urllib.request.urlopen(req, timeout=30) as response:
                content = response.read()
            if len(content) < 1000:
                raise ValueError("Image response was unexpectedly small")
            target.write_bytes(content)
            downloaded += 1
            print(f"Downloaded {target.name}")
        except Exception as exc:
            print(f"FAILED {item['name']}: {exc}")
            failed += 1
        time.sleep(0.05)

    print(f"\nImages downloaded: {downloaded}; already present: {skipped}; failed: {failed}")
    print("Note: category images may be reused; verify product-image correspondence before a public launch.")

if __name__ == "__main__":
    main()
