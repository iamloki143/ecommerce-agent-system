
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models.user import User
from backend.app.schemas.auth import UserRegister
from backend.app.core.security import (
    hash_password,
    verify_password
)


def register_user(
    db: Session,
    user_data: UserRegister
) -> User:

    # 1. Check whether the email already exists
    existing_email = db.scalar(
        select(User).where(
            User.email == user_data.email
        )
    )

    if existing_email:
        raise ValueError("Email already registered")

    # 2. Check whether the username already exists
    existing_username = db.scalar(
        select(User).where(
            User.username == user_data.username
        )
    )

    if existing_username:
        raise ValueError("Username already taken")

    # 3. Hash the customer's password
    hashed_password = hash_password(user_data.password)

    # 4. Create a new customer object
    new_user = User(
        username=user_data.username,
        email=user_data.email,
        phone_number=user_data.phone_number,
        hashed_password=hashed_password,
        role="customer",
        is_active=True
    )

    # 5. Save the customer in PostgreSQL
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user

def authenticate_user(
    db: Session,
    email: str,
    password: str
) -> User | None:

    # 1. Find the customer using email
    user = db.scalar(
        select(User).where(
            User.email == email
        )
    )

    # 2. Check whether the user exists
    if user is None:
        return None

    # 3. Verify the entered password
    if not verify_password(
        password,
        user.hashed_password
    ):
        return None

    # 4. Check whether account is active
    if not user.is_active:
        return None

    return user
