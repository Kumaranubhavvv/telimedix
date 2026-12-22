
from argon2 import PasswordHasher
from argon2.exceptions import (
    VerifyMismatchError,
    VerificationError,
    InvalidHashError,
)


# Create password hasher object
password_hasher = PasswordHasher()


# Hash password using Argon2id
def hash_password(password: str) -> str:
    return password_hasher.hash(password)


# Verify password
def verify_password(
    plain_password: str,
    hashed_password: str,
) -> bool:
    try:
        return password_hasher.verify(
            hashed_password,
            plain_password,
        )

    except (
        VerifyMismatchError,
        VerificationError,
        InvalidHashError,
    ):
        return False
