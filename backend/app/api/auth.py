
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.db.dependencies import get_db

from backend.app.schemas.auth import (
    UserRegister,
    UserResponse,
    UserLogin,
    TokenResponse,
    RefreshTokenRequest
)

from backend.app.services.auth_service import (
    register_user,
    authenticate_user
)

from backend.app.core.security import create_access_token

from backend.app.services.token_service import (
    create_refresh_token,
    rotate_refresh_token,
    revoke_refresh_token
)
from backend.app.core.dependencies import get_current_user
from backend.app.models.user import User
from backend.app.core.dependencies import require_roles


# Create authentication router
router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


# --------------------------------------------------
# 1. CUSTOMER REGISTRATION
# --------------------------------------------------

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


# --------------------------------------------------
# 2. CUSTOMER LOGIN
# --------------------------------------------------

@router.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK
)
def login(
    user_data: UserLogin,
    db: Session = Depends(get_db)
):
    # Authenticate customer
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

    # Generate access token
    access_token = create_access_token(
        data={
            "sub": str(user.id),
            "role": user.role
        }
    )

    # Generate and store refresh token
    refresh_token = create_refresh_token(db, user)

    # Return both tokens
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }


# --------------------------------------------------
# 3. REFRESH ACCESS TOKEN
# --------------------------------------------------

@router.post(
    "/refresh",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK
)
def refresh_access_token(
    token_data: RefreshTokenRequest,
    db: Session = Depends(get_db)
):
    # Validate and rotate refresh token
    result = rotate_refresh_token(
        db,
        token_data.refresh_token
    )

    # Reject invalid, expired or reused token
    if result is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token"
        )

    user, new_refresh_token = result

    # Generate new access token
    new_access_token = create_access_token(
        data={
            "sub": str(user.id),
            "role": user.role
        }
    )

    # Return both new tokens
    return {
        "access_token": new_access_token,
        "refresh_token": new_refresh_token,
        "token_type": "bearer"
    }


# --------------------------------------------------
# 4. CUSTOMER LOGOUT
# --------------------------------------------------

@router.post(
    "/logout",
    status_code=status.HTTP_200_OK
)
def logout(
    token_data: RefreshTokenRequest,
    db: Session = Depends(get_db)
):
    # Revoke the refresh token
    revoked = revoke_refresh_token(
        db,
        token_data.refresh_token
    )

    if not revoked:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or already revoked refresh token"
        )

    return {
        "message": "Successfully logged out"
    }

# --------------------------------------------------
# 5. GET CURRENT LOGGED-IN USER
# --------------------------------------------------

@router.get(
    "/me",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK
)
def get_me(
    current_user: User = Depends(get_current_user)
):
    return current_user

# --------------------------------------------------
# 6. ADMIN-ONLY TEST ENDPOINT
# --------------------------------------------------

@router.get("/admin-test")
def admin_test(
    current_user: User = Depends(require_roles("admin"))
):
    return {
        "message": "Admin access granted!",
        "username": current_user.username,
        "role": current_user.role
    }


# --------------------------------------------------
# 7. SUPPORT AND ADMIN TEST ENDPOINT
# --------------------------------------------------

@router.get("/support-test")
def support_test(
    current_user: User = Depends(
        require_roles("support", "admin")
    )
):
    return {
        "message": "Support access granted!",
        "username": current_user.username,
        "role": current_user.role
    }
