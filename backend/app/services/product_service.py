
from sqlalchemy.orm import Session

from backend.app.models.product import Product
from backend.app.models.category import Category
from backend.app.schemas.product import ProductCreate, ProductUpdate


def create_product(db: Session, product_data: ProductCreate):
    product = Product(
        name=product_data.name,
        description=product_data.description,
        sku=product_data.sku,
        price=product_data.price,
        brand=product_data.brand,
        category_id=product_data.category_id,
        image_url=product_data.image_url,
    )

    db.add(product)
    db.commit()
    db.refresh(product)

    return product


def get_products(db: Session, skip: int = 0, limit: int = 100):
    return (
        db.query(Product)
        .filter(Product.is_active.is_(True))
        .offset(skip)
        .limit(limit)
        .all()
    )


def get_product_by_id(db: Session, product_id: int):
    return (
        db.query(Product)
        .filter(
            Product.id == product_id,
            Product.is_active.is_(True)
        )
        .first()
    )


def update_product(
    db: Session,
    product: Product,
    product_data: ProductUpdate
):
    update_data = product_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(product, field, value)

    db.commit()
    db.refresh(product)

    return product


def deactivate_product(db: Session, product: Product):
    product.is_active = False

    db.commit()
    db.refresh(product)

    return product
