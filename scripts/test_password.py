from backend.app.core.security import (
    hash_password,
    verify_password
)

password = "MySecret123"

# Generate password hash
hashed = hash_password(password)

print("Original password:", password)
print("Generated hash:", hashed)

# Test correct password
print(
    "Correct password:",
    verify_password(password, hashed)
)

# Test incorrect password
print(
    "Wrong password:",
    verify_password("WrongPassword123", hashed)
)