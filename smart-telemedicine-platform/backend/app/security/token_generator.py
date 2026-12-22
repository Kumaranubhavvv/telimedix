
import secrets


# Generate secure password reset token
def generate_reset_token() -> str:

    token = secrets.token_urlsafe(32)

    return token
