
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models.refresh_token import RefreshToken
from backend.app.models.user import User

from backend.app.core.security import (
    generate_refresh_token,
    hash_refresh_token
)

from dotenv import load_dotenv
import os

load_dotenv()

REFRESH_TOKEN_EXPIRE_DAYS = int(
    os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7")
)


def create_refresh_token(
    db: Session,
    user: User
) -> str:

    # 1. Generate original refresh token
    raw_token = generate_refresh_token()

    # 2. Hash the token
    token_hash = hash_refresh_token(raw_token)

    # 3. Calculate expiry date
    expires_at = datetime.now(timezone.utc) + timedelta(
        days=REFRESH_TOKEN_EXPIRE_DAYS
    )

    # 4. Create database record
    refresh_token_record = RefreshToken(
        user_id=user.id,
        token_hash=token_hash,
        expires_at=expires_at
    )

    # 5. Save record
    db.add(refresh_token_record)
    db.commit()

    # Return original token to the customer
    return raw_token


def validate_refresh_token(
    db: Session,
    raw_token: str
) -> User | None:

    # 1. Hash the incoming token
    token_hash = hash_refresh_token(raw_token)

    # 2. Find matching active token
    token_record = db.scalar(
        select(RefreshToken).where(
            RefreshToken.token_hash == token_hash,
            RefreshToken.revoked_at.is_(None),
            RefreshToken.expires_at > datetime.now(timezone.utc)
        )
    )

    # 3. Reject invalid token
    if token_record is None:
        return None

    # 4. Retrieve associated user
    user = db.get(User, token_record.user_id)

    if user is None or not user.is_active:
        return None

    return user


def revoke_refresh_token(
    db: Session,
    raw_token: str
) -> bool:

    # 1. Hash incoming token
    token_hash = hash_refresh_token(raw_token)

    # 2. Find token record
    token_record = db.scalar(
        select(RefreshToken).where(
            RefreshToken.token_hash == token_hash,
            RefreshToken.revoked_at.is_(None)
        )
    )

    if token_record is None:
        return False

    # 3. Revoke token
    token_record.revoked_at = datetime.now(timezone.utc)

    db.commit()

    return True
