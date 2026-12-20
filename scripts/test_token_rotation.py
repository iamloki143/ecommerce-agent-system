
from sqlalchemy import select

from backend.app.db.session import SessionLocal
from backend.app.models.user import User

from backend.app.services.token_service import (
    create_refresh_token,
    validate_refresh_token,
    rotate_refresh_token,
    revoke_refresh_token
)


db = SessionLocal()

try:
    # 1. Find existing test customer
    user = db.scalar(
        select(User).where(
            User.email == "test_customer_02@example.com"
        )
    )

    if user is None:
        raise RuntimeError("Test customer not found")

    # 2. Generate initial token R1
    refresh_token_1 = create_refresh_token(db, user)

    print("\nTEST 1: Initial token generated")
    print("R1 generated:", bool(refresh_token_1))

    # 3. Rotate R1 into R2
    result = rotate_refresh_token(db, refresh_token_1)

    print("\nTEST 2: Token rotation")

    if result is None:
        raise RuntimeError("Token rotation failed")

    refreshed_user, refresh_token_2 = result

    print("R1 rotated successfully:", bool(refresh_token_2))
    print("User ID:", refreshed_user.id)

    # 4. Try reusing R1
    old_token_user = validate_refresh_token(
        db,
        refresh_token_1
    )

    print("\nTEST 3: Old token rejection")
    print("R1 rejected:", old_token_user is None)

    # 5. Validate R2
    new_token_user = validate_refresh_token(
        db,
        refresh_token_2
    )

    print("\nTEST 4: New token validation")
    print("R2 accepted:", new_token_user is not None)

    # 6. Revoke R2
    revoked = revoke_refresh_token(db, refresh_token_2)

    print("\nTEST 5: New token revocation")
    print("R2 revoked:", revoked)

finally:
    db.close()
