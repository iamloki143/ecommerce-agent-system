
from datetime import timedelta

from backend.app.core.security import create_access_token

# Generate a genuine JWT that expired one minute ago.
expired_token = create_access_token(
    data={"sub": "1"},
    expires_delta=timedelta(minutes=-1)
)

print("\nExpired JWT generated successfully.")
print("Token:", expired_token)

print("\nNow test this token using curl:")
print(
    f'curl -i -H "Authorization: Bearer {expired_token}" '
    'http://127.0.0.1:8000/auth/me'
)
