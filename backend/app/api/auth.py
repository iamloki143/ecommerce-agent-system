
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.db.dependencies import get_db
from backend.app.schemas.auth import (
    UserRegister,
     UserResponse,
     UserLogin,
     TokenResponse
     )
from backend.app.services.auth_service import (register_user, authenticate_user)
from backend.app.core.security import create_access_token
from backend.app.services.token_service import (create_refresh_token, rotate_refresh_token)

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register(
    user_data: UserRegister,
    db: Session = Depends(get_db)
):
    try:
        new_user = register_user(db, user_data)
        return new_user

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error)
        )




@router.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK
)
def login(
    user_data: UserLogin,
    db: Session = Depends(get_db)
):
    # 1. Authenticate customer
    user = authenticate_user(
        db,
        user_data.email,
        user_data.password
    )

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    # 2. Generate access token
    access_token = create_access_token(
        data={
            "sub": str(user.id),
            "role": user.role
        }
    )

    # 3. Generate and store refresh token
    refresh_token = create_refresh_token(db, user)

    # 4. Return both tokens
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }



@router.post(
    "/refresh",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK
)
def refresh_access_token(
    refresh_token: str,
    db: Session = Depends(get_db)
):

    # 1. Validate and rotate refresh token
    result = rotate_refresh_token(
        db,
        refresh_token
    )

    # 2. Reject invalid, expired or reused token
    if result is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token"
        )

    user, new_refresh_token = result

    # 3. Generate new access token
    new_access_token = create_access_token(
        data={
            "sub": str(user.id),
            "role": user.role
        }
    )

    # 4. Return both new tokens
    return {
        "access_token": new_access_token,
        "refresh_token": new_refresh_token,
        "token_type": "bearer"
    }
