
import uuid

from app.security.jwt_handler import (
    create_access_token,
    create_refresh_token,
    decode_access_token,
    decode_refresh_token,
)

user_id = uuid.uuid4()

# Access token test
access_token = create_access_token(
    user_id=user_id,
    roles=["patient"],
)

access_data = decode_access_token(access_token)

assert access_data["sub"] == str(user_id)
assert access_data["roles"] == ["patient"]
assert access_data["type"] == "access"

print("PASS: Access token created and verified")

# Refresh token test
refresh_token = create_refresh_token(user_id)

refresh_data = decode_refresh_token(refresh_token)

assert refresh_data["sub"] == str(user_id)
assert refresh_data["type"] == "refresh"

print("PASS: Refresh token created and verified")
