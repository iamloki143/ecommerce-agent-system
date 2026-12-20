
from sqlalchemy import select

from backend.app.db.session import SessionLocal
from backend.app.models.user import User
from backend.app.schemas.auth import UserRegister
from backend.app.services.auth_service import register_user


# Create a database session
db = SessionLocal()

try:
    # Customer registration information
    user_data = UserRegister(
        username="test_customer_01",
        email="test_customer_01@example.com",
        phone_number="9876543210",
        password="TestPassword123"
    )

    # Register the customer
    new_user = register_user(db, user_data)

    print("\nCUSTOMER REGISTERED SUCCESSFULLY!")
    print("User ID:", new_user.id)
    print("Username:", new_user.username)
    print("Email:", new_user.email)
    print("Role:", new_user.role)
    print("Active:", new_user.is_active)

    # Verify that the password was hashed
    print(
        "Password is hashed:",
        new_user.hashed_password != user_data.password
    )

except ValueError as error:
    print("Registration failed:", error)

finally:
    db.close()
