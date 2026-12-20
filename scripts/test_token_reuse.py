
from sqlalchemy import select

from backend.app.db.session import SessionLocal
from backend.app.models.user import User
from backend.app.models.refresh_token import RefreshToken

from backend.app.core.security import hash_refresh_token

from backend.app.services.token_service import (
    create_refresh_token,
    rotate_refresh_token,
    validate_refresh_token
)


db = SessionLocal()

try:
    # 1. Find our test customer
    user = db.scalar(
        select(User).where(
            User.email == "test_customer_02@example.com"
        )
    )

    if user is None:
        raise RuntimeError("Test customer not found")

    # 2. Generate R1
    token_1 = create_refresh_token(db, user)

    print("\nTEST 1: Initial token generated")
    print("R1 generated:", bool(token_1))

    # 3. Rotate R1 into R2
    result = rotate_refresh_token(db, token_1)

    if result is None:
        raise RuntimeError("Initial rotation failed")

    refreshed_user, token_2 = result

    print("\nTEST 2: Token rotation")
    print("R2 generated:", bool(token_2))

    # 4. Retrieve both token records
    record_1 = db.scalar(
        select(RefreshToken).where(
            RefreshToken.token_hash == hash_refresh_token(token_1)
        )
    )

    record_2 = db.scalar(
        select(RefreshToken).where(
            RefreshToken.token_hash == hash_refresh_token(token_2)
        )
    )

    print("\nTEST 3: Token family")
    print("Same family:", record_1.family_id == record_2.family_id)

    # 5. Reuse old token R1
    reuse_result = rotate_refresh_token(db, token_1)

    print("\nTEST 4: Reuse detection")
    print("Old token rejected:", reuse_result is None)

    # 6. Check whether R2 was revoked
    db.refresh(record_2)

    print("\nTEST 5: Family-wide revocation")
    print("R2 revoked:", record_2.revoked_at is not None)

    # 7. Try validating R2
    result = validate_refresh_token(db, token_2)

    print("\nTEST 6: New token rejection")
    print("R2 rejected:", result is None)

finally:
    db.close()
