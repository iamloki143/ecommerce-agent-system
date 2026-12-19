
from pwdlib import PasswordHash

# Create an Argon2 password hashing configuration
password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """
    Convert a plain-text password into a secure Argon2 hash.
    """
    return password_hash.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:
    """
    Check whether the entered password matches the stored hash.
    """
    return password_hash.verify(
        plain_password,
        hashed_password
    )
