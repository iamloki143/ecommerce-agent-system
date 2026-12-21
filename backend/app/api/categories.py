
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.db.dependencies import get_db
from backend.app.core.dependencies import (
    get_current_user,
    require_roles
)
from backend.app.models.user import User
from backend.app.schemas.category import (
    CategoryCreate,
    CategoryUpdate,
    CategoryResponse
)
from backend.app.services import category_service


router = APIRouter(
    prefix="/categories",
    tags=["Categories"]
)


# 1. Create a new category (Admin only)
@router.post(
    "/",
    response_model=CategoryResponse,
    status_code=status.HTTP_201_CREATED
)
def create_category(
    category_data: CategoryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin"))
):

    try:
        return category_service.create_category(
            db,
            category_data
        )

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A category with this name already exists"
        )


# 2. Get all active categories
@router.get(
    "/",
    response_model=list[CategoryResponse]
)
def get_categories(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return category_service.get_categories(
        db,
        skip,
        limit
    )


# 3. Get a category by ID
@router.get(
    "/{category_id}",
    response_model=CategoryResponse
)
def get_category(
    category_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    category = category_service.get_category_by_id(
        db,
        category_id
    )

    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )

    return category


# 4. Update a category (Admin only)
@router.patch(
    "/{category_id}",
    response_model=CategoryResponse
)
def update_category(
    category_id: int,
    category_data: CategoryUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin"))
):

    category = category_service.get_category_by_id(
        db,
        category_id
    )

    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )

    try:
        return category_service.update_category(
            db,
            category,
            category_data
        )

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A category with this name already exists"
        )


# 5. Deactivate a category (Admin only)
@router.delete(
    "/{category_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def deactivate_category(
    category_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin"))
):

    category = category_service.get_category_by_id(
        db,
        category_id
    )

    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )

    category_service.deactivate_category(
        db,
        category
    )

    return None
