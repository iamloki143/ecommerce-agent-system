from datetime import timedelta

from backend.app.core.security import (
    create_access_token,
    decode_access_token
)

# 1. Test a valid token
print("TEST 1: Valid token")

token = create_access_token({
    "sub": "1",
    "role": "customer"
})

print("Decoded:", decode_access_token(token))


# 2. Test an expired token
print("\nTEST 2: Expired token")

expired_token = create_access_token(
    {
        "sub": "1",
        "role": "customer"
    },
    expires_delta=timedelta(seconds=-1)
)

try:
    decode_access_token(expired_token)
except Exception as error:
    print("Rejected:", type(error).__name__)


# 3. Test a tampered token
print("\nTEST 3: Tampered token")

tampered_token = token[:-5] + "abcde"

try:
    decode_access_token(tampered_token)
except Exception as error:
    print("Rejected:", type(error).__name__)