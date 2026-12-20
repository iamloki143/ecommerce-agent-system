
import os
import uuid
from datetime import datetime, timedelta, timezone

from dotenv import load_dotenv
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from backend.app.models.refresh_token import RefreshToken
from backend.app.models.user import User

from backend.app.core.security import (
    generate_refresh_token,
    hash_refresh_token
)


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

    # 3. Generate unique session family ID
    family_id = str(uuid.uuid4())

    # 4. Calculate expiry date
    expires_at = datetime.now(timezone.utc) + timedelta(
        days=REFRESH_TOKEN_EXPIRE_DAYS
    )

    # 5. Create database record
    refresh_token_record = RefreshToken(
        user_id=user.id,
        token_hash=token_hash,
        family_id=family_id,
        expires_at=expires_at
    )

    db.add(refresh_token_record)
    db.commit()

    return raw_token


def validate_refresh_token(
    db: Session,
    raw_token: str
) -> User | None:

    token_hash = hash_refresh_token(raw_token)

    token_record = db.scalar(
        select(RefreshToken).where(
            RefreshToken.token_hash == token_hash,
            RefreshToken.revoked_at.is_(None),
            RefreshToken.expires_at > datetime.now(timezone.utc)
        )
    )

    if token_record is None:
        return None

    user = db.get(User, token_record.user_id)

    if user is None or not user.is_active:
        return None

    return user


def revoke_refresh_token(
    db: Session,
    raw_token: str
) -> bool:

    token_hash = hash_refresh_token(raw_token)

    token_record = db.scalar(
        select(RefreshToken).where(
            RefreshToken.token_hash == token_hash,
            RefreshToken.revoked_at.is_(None)
        )
    )

    if token_record is None:
        return False

    token_record.revoked_at = datetime.now(timezone.utc)

    db.commit()

    return True


def rotate_refresh_token(
    db: Session,
    raw_token: str
) -> tuple[User, str] | None:

    token_hash = hash_refresh_token(raw_token)

    # 1. Find the token and lock its database row
    token_record = db.scalar(
        select(RefreshToken)
        .where(RefreshToken.token_hash == token_hash)
        .with_for_update()
    )

    if token_record is None:
        return None

    # 2. Detect reuse of a revoked token
    if token_record.revoked_at is not None:

        # Revoke every active token in this family
        if token_record.family_id is not None:
            db.execute(
                update(RefreshToken)
                .where(
                    RefreshToken.family_id == token_record.family_id,
                    RefreshToken.revoked_at.is_(None)
                )
                .values(
                    revoked_at=datetime.now(timezone.utc)
                )
            )

        db.commit()
        return None

    # 3. Check expiry
    if token_record.expires_at <= datetime.now(timezone.utc):
        db.commit()
        return None

    # 4. Find associated user
    user = db.get(User, token_record.user_id)

    if user is None or not user.is_active:
        db.commit()
        return None

    # 5. Revoke old token
    token_record.revoked_at = datetime.now(timezone.utc)

    # 6. Generate replacement token
    new_raw_token = generate_refresh_token()

    new_token_record = RefreshToken(
        user_id=user.id,
        token_hash=hash_refresh_token(new_raw_token),
        family_id=token_record.family_id,
        expires_at=datetime.now(timezone.utc) + timedelta(
            days=REFRESH_TOKEN_EXPIRE_DAYS
        )
    )

    db.add(new_token_record)

    # 7. Save both changes atomically
    db.commit()

    return user, new_raw_token
