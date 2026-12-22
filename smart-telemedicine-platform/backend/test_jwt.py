
import jwt

from app.core.security import decode_access_token

try:
    decode_access_token("invalid.token.value")
    print("ERROR: Invalid token accepted")

except jwt.InvalidTokenError:
    print("PASS: Invalid token rejected")
