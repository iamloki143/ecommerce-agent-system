"""
Seed TechStore with the bundled demo catalogue.
Run from project root: python scripts/seed_products.py
"""
import json
from pathlib import Path
from decimal import Decimal

from backend.app.db.session import SessionLocal
from backend.app.models.category import Category
from backend.app.models.product import Product
from backend.app.models.inventory import Inventory

ROOT = Path(__file__).resolve().parents[1]
CATALOG_FILE = ROOT / "product_catalog.json"
IMAGE_DIR = ROOT / "uploads" / "products"

def main():
    data = json.loads(CATALOG_FILE.read_text(encoding="utf-8"))
    db = SessionLocal()
    created_products = updated_products = created_inventory = 0
    try:
        category_map = {}
        for name in data["categories"]:
            category = db.query(Category).filter(Category.name == name).first()
            if category is None:
                category = Category(name=name, description=f"TechStore {name} catalogue")
                db.add(category)
                db.flush()
            category_map[name] = category.id

        for item in data["products"]:
            image_path = f"/uploads/products/{item['image_filename']}"
            product = db.query(Product).filter(Product.sku == item["sku"]).first()
            values = dict(
                name=item["name"],
                description=item["description"],
                price=Decimal(str(item["price"])),
                brand=item["brand"],
                category_id=category_map[item["category"]],
                image_url=image_path if (IMAGE_DIR / item["image_filename"]).is_file() else None,
                is_active=True,
            )
            if product is None:
                product = Product(sku=item["sku"], **values)
                db.add(product)
                db.flush()
                created_products += 1
            else:
                for key, value in values.items():
                    setattr(product, key, value)
                updated_products += 1

            inventory = db.query(Inventory).filter(Inventory.product_id == product.id).first()
            if inventory is None:
                db.add(Inventory(product_id=product.id, quantity=item["initial_quantity"], reserved_quantity=0))
                created_inventory += 1

        db.commit()
        print("Catalogue seeding completed.")
        print(f"Products created: {created_products}")
        print(f"Products updated: {updated_products}")
        print(f"Inventory rows created: {created_inventory}")
        missing = sum(not (IMAGE_DIR / p["image_filename"]).is_file() for p in data["products"])
        print(f"Product images missing: {missing} / {len(data['products'])}")
        if missing:
            print("Run: python scripts/download_images.py")
            print("Then rerun: python scripts/seed_products.py")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    main()
