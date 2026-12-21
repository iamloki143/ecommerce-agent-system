
from sqlalchemy.orm import Session

from backend.app.models.category import Category
from backend.app.schemas.category import CategoryCreate, CategoryUpdate


def create_category(
    db: Session,
    category_data: CategoryCreate
) -> Category:

    category = Category(
        name=category_data.name,
        description=category_data.description
    )

    db.add(category)
    db.commit()
    db.refresh(category)

    return category


def get_categories(
    db: Session,
    skip: int = 0,
    limit: int = 100
) -> list[Category]:

    return (
        db.query(Category)
        .filter(Category.is_active == True)
        .offset(skip)
        .limit(limit)
        .all()
    )


def get_category_by_id(
    db: Session,
    category_id: int
) -> Category | None:

    return (
        db.query(Category)
        .filter(
            Category.id == category_id,
            Category.is_active == True
        )
        .first()
    )


def update_category(
    db: Session,
    category: Category,
    category_data: CategoryUpdate
) -> Category:

    update_data = category_data.model_dump(
        exclude_unset=True
    )

    for field, value in update_data.items():
        setattr(category, field, value)

    db.commit()
    db.refresh(category)

    return category


def deactivate_category(
    db: Session,
    category: Category
) -> Category:

    category.is_active = False

    db.commit()
    db.refresh(category)

    return category
