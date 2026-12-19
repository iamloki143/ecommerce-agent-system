from backend.app.schemas.auth import (
    UserRegister,
    UserLogin
)

# Test registration data
registration = UserRegister(
    username="loki123",
    email="loki@example.com",
    phone_number="9876543210",
    password="MyPassword123"
)

print("REGISTRATION DATA")
print(registration.model_dump(exclude={"password"}))


# Test login data
login = UserLogin(
    email="loki@example.com",
    password="MyPassword123"
)

print("\nLOGIN DATA")
print(login.model_dump(exclude={"password"}))