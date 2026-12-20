
from sqlalchemy import select

from backend.app.db.session import SessionLocal
from backend.app.models.user import User

from backend.app.services.token_service import (
    create_refresh_token,
    validate_refresh_token,
    revoke_refresh_token
)


db = SessionLocal()

try:
    # 1. Find our existing test customer
    user = db.scalar(
        select(User).where(
            User.email == "test_customer_02@example.com"
        )
    )

    if user is None:
        raise RuntimeError("Test customer not found")

    # 2. Generate refresh token
    token = create_refresh_token(db, user)

    print("\nTEST 1: Refresh token generated")
    print("Token generated:", bool(token))

    # 3. Validate refresh token
    validated_user = validate_refresh_token(db, token)

    print("\nTEST 2: Refresh token validation")
    print("User authenticated:", validated_user is not None)

    # 4. Revoke refresh token
    revoked = revoke_refresh_token(db, token)

    print("\nTEST 3: Refresh token revocation")
    print("Token revoked:", revoked)

    # 5. Try using revoked token
    validated_user = validate_refresh_token(db, token)

    print("\nTEST 4: Reuse revoked token")
    print("Token rejected:", validated_user is None)

finally:
    db.close()
